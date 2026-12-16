/**
 * Real bridge from the IstarOC plugin to the configured `memory` MCP graph
 * server (local command `npx -y @modelcontextprotocol/server-memory`).
 *
 * The module owns the stdio transport lifecycle: `connectGraph` returns a
 * `close` handle that always shuts the transport down, and any failure during
 * connection also tears the transport down before the error is rethrown.
 *
 * No secret or raw environment value is ever logged or returned. Tool text is
 * trimmed to `MAX_GRAPH_OUTPUT` characters before it leaves this module.
 */

import { Client } from "@modelcontextprotocol/sdk/client/index.js"
import { StdioClientTransport, getDefaultEnvironment } from "@modelcontextprotocol/sdk/client/stdio.js"
import { isAbsolute } from "node:path"
import { redactSecrets, scanLiteralSecrets } from "./secret-guard.ts"

export type GraphConfig = {
  command: string
  args: string[]
  env?: Record<string, string>
}

/** Hard ceiling for any text this module returns from a tool call. */
export const MAX_GRAPH_OUTPUT = 6000

/** Configuration matching the global OpenCode `memory` MCP server entry. */
export function defaultGraphConfig(memoryFilePath?: string): GraphConfig {
  if (!memoryFilePath || !isAbsolute(memoryFilePath)) {
    throw new Error("memory MCP requires an explicit absolute MEMORY_FILE_PATH shared with the configured server")
  }
  return {
    command: "npx",
    args: ["-y", "@modelcontextprotocol/server-memory"],
    env: { MEMORY_FILE_PATH: memoryFilePath },
  }
}

/**
 * Spawn the graph server over stdio and connect an MCP client to it.
 *
 * An empty `config.env` means "inherit only the SDK's curated safe default
 * environment" (PATH/HOME/...), which keeps `npx` runnable without pulling the
 * whole process environment — and therefore without exposing secrets — into
 * the child. Explicit entries override the defaults, never the other way round.
 */
export async function connectGraph(config: GraphConfig): Promise<{ client: Client; close: () => Promise<void> }> {
  const env: Record<string, string> = { ...getDefaultEnvironment(), ...(config.env ?? {}) }
  const transport = new StdioClientTransport({
    command: config.command,
    args: config.args,
    env,
  })
  const client = new Client({ name: "istaroc-memory-bridge", version: "0.1.0" })

  try {
    await client.connect(transport)
  } catch (error) {
    // Always close the transport on error, then rethrow the original failure.
    await quietly(() => transport.close())
    await quietly(() => client.close())
    throw error
  }

  let closed = false
  const close = async (): Promise<void> => {
    if (closed) return
    closed = true
    try {
      await client.close()
    } finally {
      await quietly(() => transport.close())
    }
  }

  return { client, close }
}

async function quietly(fn: () => Promise<unknown>): Promise<void> {
  try {
    await fn()
  } catch {
    // Secondary cleanup failures must not mask the primary error.
  }
}

/** Names of the tools exposed by the connected memory server. */
export async function listGraphTools(client: Client): Promise<string[]> {
  const result = await client.listTools()
  const tools = (result as { tools?: unknown }).tools
  if (!Array.isArray(tools)) return []
  return tools
    .map((tool) => (tool && typeof tool === "object" ? (tool as { name?: unknown }).name : undefined))
    .filter((name): name is string => typeof name === "string")
}

async function hasTool(client: Client, name: string): Promise<boolean> {
  try {
    return (await listGraphTools(client)).includes(name)
  } catch {
    return false
  }
}

/** Extract and join the text parts of a `callTool` result (empty safe). */
export function formatToolText(result: unknown): string {
  if (!result || typeof result !== "object") return ""
  const content = (result as { content?: unknown }).content
  if (!Array.isArray(content)) return ""
  const parts: string[] = []
  for (const item of content) {
    if (!item || typeof item !== "object") continue
    if ((item as { type?: unknown }).type !== "text") continue
    const text = (item as { text?: unknown }).text
    if (typeof text === "string") parts.push(text)
  }
  return parts.join("\n")
}

/**
 * Validate an entity `name`/`entityType` label before it reaches the graph
 * server: a non-empty string of at most 200 characters, with no control
 * characters and no literal-secret forms. Returns an error message, or null
 * when the label is acceptable.
 */
export function graphLabelError(field: string, value: unknown): string | null {
  if (typeof value !== "string") return `${field} must be a string`
  if (!value.trim()) return `${field} must not be empty`
  if (value.length > 200) return `${field} must be at most 200 characters`
  if (/[\u0000-\u001f\u007f-\u009f\u2028\u2029]/.test(value)) return `${field} must not contain control characters`
  if (scanLiteralSecrets(value, field).length || redactSecrets(value) !== value) return `${field} must not contain secrets`
  return null
}

/** Clamp any string to the module's output ceiling. */
export function boundOutput(text: string, limit: number = MAX_GRAPH_OUTPUT): string {
  if (typeof text !== "string") return ""
  const cap = Math.max(0, Math.min(limit, MAX_GRAPH_OUTPUT))
  if (text.length <= cap) return text
  return text.slice(0, Math.max(0, cap - 1)) + "…"
}

type GraphEntity = { name?: unknown; entityType?: unknown; observations?: unknown }
type GraphRelation = { from?: unknown; to?: unknown; relationType?: unknown }

/**
 * Turn a `search_nodes` tool result into a compact, bounded text summary of
 * the returned entities and relations. Non-JSON text is returned verbatim
 * (still bounded); an empty result yields `no matches`.
 */
export function summarizeSearchResult(result: unknown): string {
  const raw = formatToolText(result)
  if (!raw.trim()) return "no matches"

  let data: unknown
  try {
    data = JSON.parse(raw)
  } catch {
    return boundOutput(redactSecrets(raw))
  }

  const obj = data && typeof data === "object" ? (data as { entities?: unknown; relations?: unknown }) : {}
  const entities = Array.isArray(obj.entities) ? obj.entities : []
  const relations = Array.isArray(obj.relations) ? obj.relations : []

  const names = entities
    .filter((entity): entity is GraphEntity => !!entity && typeof entity === "object")
    .map((entity) => (typeof entity.name === "string" ? entity.name : "?"))

  const links = relations
    .filter((relation): relation is GraphRelation => !!relation && typeof relation === "object")
    .map((relation) => {
      const from = typeof relation.from === "string" ? relation.from : "?"
      const to = typeof relation.to === "string" ? relation.to : "?"
      const type = typeof relation.relationType === "string" ? relation.relationType : "?"
      return `${from} -${type}-> ${to}`
    })

  const lines = [`entities: ${entities.length}`, `relations: ${relations.length}`]
  if (names.length) lines.push(`names: ${names.join(", ")}`)
  if (links.length) lines.push(`links: ${links.join("; ")}`)
  return boundOutput(redactSecrets(lines.join("\n")))
}

/** Search the graph, degrading gracefully when `search_nodes` is unavailable. */
export async function graphSearch(client: Client, query: string): Promise<string> {
  if (!(await hasTool(client, "search_nodes"))) {
    return "search_nodes tool unavailable on memory server"
  }
  const result = await client.callTool({ name: "search_nodes", arguments: { query } })
  assertToolSuccess(result)
  return summarizeSearchResult(result)
}

/** Append observations to an existing entity. */
export async function graphAddObservation(client: Client, entityName: string, contents: string[]): Promise<string> {
  const result = await client.callTool({
    name: "add_observations",
    arguments: { observations: [{ entityName, contents }] },
  })
  assertToolSuccess(result)
  return boundOutput(formatToolText(result) || "observation added")
}

/** Create an entity when the server exposes `create_entities`. */
export async function graphCreateEntity(client: Client, name: string, entityType: string, observations: string[]): Promise<string> {
  if (!(await hasTool(client, "create_entities"))) {
    throw new Error("create_entities tool unavailable on memory server")
  }
  const result = await client.callTool({
    name: "create_entities",
    arguments: { entities: [{ name, entityType, observations }] },
  })
  assertToolSuccess(result)
  return boundOutput(formatToolText(result) || `entity created: ${name}`)
}

function assertToolSuccess(result: unknown): void {
  if (result && typeof result === "object" && (result as { isError?: unknown }).isError === true) {
    throw new Error(`memory MCP tool failed: ${boundOutput(redactSecrets(formatToolText(result)))}`)
  }
}
