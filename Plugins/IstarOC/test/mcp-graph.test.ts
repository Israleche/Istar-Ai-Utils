import assert from "node:assert/strict"
import { mkdtemp, rm } from "node:fs/promises"
import { tmpdir } from "node:os"
import { join, isAbsolute } from "node:path"
import { test } from "node:test"

import {
  MAX_GRAPH_OUTPUT,
  boundOutput,
  connectGraph,
  defaultGraphConfig,
  formatToolText,
  graphAddObservation,
  graphCreateEntity,
  graphSearch,
  listGraphTools,
  summarizeSearchResult,
} from "../src/mcp-graph.ts"

/** First parameter type shared by all the graph helpers (the MCP Client). */
type GraphClient = Parameters<typeof graphSearch>[0]

function clientWith(resultByTool: Record<string, unknown>, tools: string[] = Object.keys(resultByTool)) {
  const calls: Array<{ name: string; args?: unknown }> = []
  const client = {
    async listTools() {
      return { tools: tools.map((name) => ({ name })) }
    },
    async callTool(params: { name: string; arguments?: unknown }) {
      calls.push({ name: params.name, args: params.arguments })
      if (!(params.name in resultByTool)) throw new Error(`unexpected tool ${params.name}`)
      return resultByTool[params.name]
    },
  } as unknown as GraphClient
  return { client, calls }
}

test("defaultGraphConfig points at the configured memory MCP server", () => {
  assert.throws(() => defaultGraphConfig(), /absolute MEMORY_FILE_PATH/)
  const path = process.platform === "win32" ? "C:\\test\\memory.jsonl" : "/test/memory.jsonl"
  const config = defaultGraphConfig(path)
  assert.equal(config.command, "npx")
  assert.deepEqual(config.args, ["-y", "@modelcontextprotocol/server-memory"])
  assert.deepEqual(config.env, { MEMORY_FILE_PATH: path })
})

test("graph helpers reject MCP tool errors instead of reporting success", async () => {
  const failure = { isError: true, content: [{ type: "text", text: "denied" }] }
  const { client } = clientWith({ search_nodes: failure, create_entities: failure, add_observations: failure })
  await assert.rejects(graphSearch(client, "x"), /tool failed: denied/)
  await assert.rejects(graphCreateEntity(client, "x", "fact", []), /tool failed: denied/)
  await assert.rejects(graphAddObservation(client, "x", ["a"]), /tool failed: denied/)
})

test("formatToolText handles empty and populated tool results", () => {
  assert.equal(formatToolText({ content: [] }), "")
  assert.equal(formatToolText({}), "")
  assert.equal(formatToolText(null), "")
  assert.equal(
    formatToolText({
      content: [
        { type: "text", text: "first" },
        { type: "image", data: "ignored" },
        { type: "text", text: "second" },
      ],
    }),
    "first\nsecond",
  )
})

test("listGraphTools returns tool names only", async () => {
  const { client } = clientWith({}, ["search_nodes", "add_observations"])
  assert.deepEqual(await listGraphTools(client), ["search_nodes", "add_observations"])

  const { client: empty } = clientWith({})
  assert.deepEqual(await listGraphTools(empty), [])
})

test("boundOutput preserves short text and caps long text", () => {
  assert.equal(boundOutput("short"), "short")
  const long = "x".repeat(MAX_GRAPH_OUTPUT + 500)
  const out = boundOutput(long)
  assert.ok(out.length <= MAX_GRAPH_OUTPUT)
  assert.ok(out.endsWith("…"))
})

test("summarizeSearchResult handles empty and populated results", () => {
  assert.equal(summarizeSearchResult({ content: [] }), "no matches")

  const payload = {
    entities: [
      { name: "Ada", entityType: "person", observations: ["likes math"] },
      { name: "Grace", entityType: "person", observations: [] },
    ],
    relations: [{ from: "Ada", to: "Grace", relationType: "collaborated_with" }],
  }
  const summary = summarizeSearchResult({ content: [{ type: "text", text: JSON.stringify(payload) }] })
  assert.match(summary, /entities: 2/)
  assert.match(summary, /relations: 1/)
  assert.match(summary, /names: Ada, Grace/)
  assert.match(summary, /Ada -collaborated_with-> Grace/)

  const plain = summarizeSearchResult({ content: [{ type: "text", text: "raw text" }] })
  assert.equal(plain, "raw text")
})

test("graphSearch calls search_nodes and summarizes its result", async () => {
  const payload = { entities: [{ name: "Ada", entityType: "person", observations: [] }], relations: [] }
  const { client, calls } = clientWith({
    search_nodes: { content: [{ type: "text", text: JSON.stringify(payload) }] },
  })
  const out = await graphSearch(client, "Ada")
  assert.equal(calls[0].name, "search_nodes")
  assert.deepEqual(calls[0].args, { query: "Ada" })
  assert.match(out, /entities: 1/)
  assert.match(out, /relations: 0/)
})

test("graphSearch degrades gracefully when search_nodes is missing", async () => {
  const { client, calls } = clientWith({}, ["read_graph"])
  assert.match(await graphSearch(client, "x"), /unavailable/)
  assert.equal(calls.length, 0)
})

test("graphAddObservation forwards entityName and contents", async () => {
  const { client, calls } = clientWith({
    add_observations: { content: [{ type: "text", text: "ok" }] },
  })
  const out = await graphAddObservation(client, "Ada", ["likes math"])
  assert.equal(calls[0].name, "add_observations")
  assert.deepEqual(calls[0].args, { observations: [{ entityName: "Ada", contents: ["likes math"] }] })
  assert.equal(out, "ok")
})

test("graphCreateEntity creates when available and skips when absent", async () => {
  const { client, calls } = clientWith({
    create_entities: { content: [{ type: "text", text: "created" }] },
  })
  const out = await graphCreateEntity(client, "Ada", "person", ["likes math"])
  assert.equal(calls[0].name, "create_entities")
  assert.deepEqual(calls[0].args, { entities: [{ name: "Ada", entityType: "person", observations: ["likes math"] }] })
  assert.equal(out, "created")

  const { client: without } = clientWith({}, ["search_nodes"])
  await assert.rejects(graphCreateEntity(without, "Ada", "person", []), /unavailable/)
})

test("graph helpers bound oversized tool output", async () => {
  const huge = "y".repeat(MAX_GRAPH_OUTPUT + 500)
  const { client } = clientWith({ add_observations: { content: [{ type: "text", text: huge }] } })
  const out = await graphAddObservation(client, "Ada", ["x"])
  assert.ok(out.length <= MAX_GRAPH_OUTPUT)
})

test("separate memory processes preserve concurrent writes to an isolated graph", {
  skip: !process.env.ISTAROC_MEMORY_SERVER_ENTRY,
  timeout: 120_000,
}, async () => {
  const entry = process.env.ISTAROC_MEMORY_SERVER_ENTRY!
  assert.ok(isAbsolute(entry))
  const dir = await mkdtemp(join(tmpdir(), "istaroc-graph-"))
  const config = { command: process.execPath, args: [entry], env: { MEMORY_FILE_PATH: join(dir, "graph.jsonl") } }
  let first: Awaited<ReturnType<typeof connectGraph>> | undefined
  let second: Awaited<ReturnType<typeof connectGraph>> | undefined
  try {
    first = await connectGraph(config)
    second = await connectGraph(config)
    const a = first.client
    const b = second.client
    await Promise.all(Array.from({ length: 16 }, (_, i) =>
      graphCreateEntity(i % 2 ? a : b, `isolated-${i}`, "test", [`observation-${i}`])))
    const result = await a.callTool({ name: "read_graph", arguments: {} })
    const graph = JSON.parse(formatToolText(result)) as { entities: Array<{ name: string }> }
    assert.equal(graph.entities.length, 16)
    assert.deepEqual(new Set(graph.entities.map((entity) => entity.name)),
      new Set(Array.from({ length: 16 }, (_, i) => `isolated-${i}`)))
    assert.match(await graphSearch(b, "isolated-7"), /names: isolated-7/)
  } finally {
    await first?.close()
    await second?.close()
    await rm(dir, { recursive: true, force: true })
  }
})
