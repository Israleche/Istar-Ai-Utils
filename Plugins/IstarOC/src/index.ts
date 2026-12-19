import { readFileSync } from "node:fs"
import { fileURLToPath } from "node:url"
import { Plugin } from "@opencode/plugin"
import { inspectConfig, formatFindings } from "./config-doctor.ts"
import { formatRuntimeContext } from "./runtime-context.ts"
import { formatInventory } from "./inventory.ts"
import { checkGitignore, gitignorePathFor, scanLiteralSecrets } from "./secret-guard.ts"
import { networkSnapshot, systemSnapshot } from "./system-info.ts"
import { IstarOC } from "./rpc.ts"
import { archiveMemory, captureMemory, discardInbox, findDuplicate, formatDigest, formatStatus, isMemoryLockBusy, listInbox, promoteMemory, searchMemory, staleTopics } from "./memory/memory-index.ts"
import { delegateAdvisor, formatContextBudget, formatMcpPresetStatus, formatMemoryLint, suggestMemory, suggestMemorySemantic, worktreeHelper } from "./p1.ts"
import { connectGraph, defaultGraphConfig, graphAddObservation, graphCreateEntity, graphLabelError, graphSearch, listGraphTools } from "./mcp-graph.ts"
import { validateCapture, validatePromote } from "./memory/gates.ts"

type Json = Record<string, any>

const MANIFEST_PATH = fileURLToPath(new URL("../../../IstarKit/MANIFEST.json", import.meta.url))

function readJson(file: string): Json {
  return JSON.parse(readFileSync(file, "utf8")) as Json
}

function text(content: string) {
  return { content }
}

function modelRef(value: unknown): string {
  if (typeof value === "string") return value
  if (value && typeof value === "object") {
    const wrapper = value as Json
    const model = (wrapper.data && typeof wrapper.data === "object" ? wrapper.data : wrapper) as Json
    return `${model.providerID ?? ""}/${model.id ?? model.model ?? model.modelID ?? ""}`
  }
  return ""
}

function count(value: unknown): number {
  if (Array.isArray(value)) return value.length
  if (value && typeof value === "object" && Array.isArray((value as Json).data)) return (value as Json).data.length
  return 0
}

function asArrayText(value: unknown): string {
  return Array.isArray(value) ? value.map(String).join(" | ") : ""
}

async function withGraph<T>(memoryFilePath: string | undefined, run: (client: Awaited<ReturnType<typeof connectGraph>>["client"]) => Promise<T>): Promise<T> {
  const graph = await connectGraph(defaultGraphConfig(memoryFilePath))
  try {
    return await run(graph.client)
  } finally {
    await graph.close()
  }
}

function mcpNames(value: unknown): string[] {
  if (Array.isArray(value)) {
    return value
      .map((item) => (item && typeof item === "object" ? String((item as Json).name ?? (item as Json).id ?? "") : String(item)))
      .filter(Boolean)
  }
  if (value && typeof value === "object") return mcpNames((value as Json).data)
  return []
}

function recallText(query: string, max: number): string {
  const capped = Math.min(50, Math.max(1, Math.trunc(Number.isFinite(max) ? max : 5)))
  const hits = searchMemory(query, capped)
  return hits.length ? hits.map((h) => `[${h.layer}] ${h.path}:${h.line} — ${h.text}`).join("\n") : "no matching memory entries"
}

function inboxText(): string {
  const items = listInbox()
  return items.length
    ? items.map((item) => `- ${item.topic} (${item.lines} lines, ${item.ageDays}d) — ${item.why || "no reason recorded"}`).join("\n")
    : "inbox is empty"
}

/**
 * IstarOC: OpenCode utilities backed by the IstarKit manifest. Writes go to a
 * low-trust inbox; only `memory_promote` moves a fact into the injected index.
 */
export default Plugin.define({
  id: "istaroc",
  async setup(ctx) {
    const options = ctx.options as Json | undefined
    let manifest: Json = {}
    let live: Json = {}
    let liveRaw = ""
    let gitignoreRaw = ""
    let loadError: string | undefined
    let configLabel = "global opencode.json"

    try {
      manifest = readJson(MANIFEST_PATH)
      configLabel = String(manifest.mcp?.source_of_definitions ?? configLabel)
      live = readJson(configLabel)
      liveRaw = readFileSync(configLabel, "utf8")
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error)
      loadError = message
      console.error(`[istaroc] manifest/config unavailable: ${message}`)
    }
    // A missing ignore file must not mark the loaded config as unavailable.
    const gitignorePath = gitignorePathFor(configLabel)
    if (gitignorePath) {
      try {
        gitignoreRaw = readFileSync(gitignorePath, "utf8")
      } catch {
        gitignoreRaw = ""
      }
    }
    const graphServer = live.mcp?.servers?.memory ?? live.mcp?.memory
    const graphCommand = graphServer?.command
    const supportedGraph = graphServer?.type === "local" && graphServer?.disabled !== true &&
      Array.isArray(graphCommand) && graphCommand.length === 3 &&
      graphCommand[0] === "npx" && graphCommand[1] === "-y" && graphCommand[2] === "@modelcontextprotocol/server-memory"
    const graphPath = supportedGraph ? graphServer?.environment?.MEMORY_FILE_PATH : undefined

    const registration = await ctx.rpc.register(IstarOC, {
      status: async () => ({ text: formatStatus() }),
      digest: async () => ({ text: formatDigest() }),
      recall: async (input) => {
        const args = input as Json
        return { text: recallText(String(args.query ?? ""), typeof args.max === "number" ? args.max : 5) }
      },
      inbox: async () => ({ text: inboxText() }),
      promote: async (input) => {
        if (options?.memoryWritesEnabled === false) return { text: "rejected: memory writes disabled by plugin options" }
        const args = input as Json
        const topic = String(args.topic ?? "")
        const reason = String(args.reason ?? "")
        const gate = validatePromote(reason)
        if (!gate.ok) return { text: `rejected: ${gate.errors.join("; ")}` }
        try {
          const result = await promoteMemory(topic, reason)
          return { text: `promoted ${result.path}; inbox archived at ${result.archivedInbox}` }
        } catch (error) {
          return { text: `rejected: ${error instanceof Error ? error.message : String(error)}` }
        }
      },
      discard: async (input) => {
        if (options?.memoryWritesEnabled === false) return { text: "rejected: memory writes disabled by plugin options" }
        const topic = String((input as Json).topic ?? "")
        try {
          const archived = await discardInbox(topic)
          return { text: `discarded ${topic} to ${archived}` }
        } catch (error) {
          return { text: `rejected: ${error instanceof Error ? error.message : String(error)}` }
        }
      },
    })
    const registrations: Array<{ dispose: () => Promise<void> }> = [registration]

    const toolRegistration = await ctx.tool.transform((editor) => {
      editor.namespace({ name: "istaroc", description: "IstarKit utilities: config health, runtime context, setup inventory and secret guard" })

      editor.add({
        name: "config_doctor",
        description: "Report deprecated config fields, dead model references, missing denies and literal secrets. Read-only.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async () => text(formatFindings(inspectConfig(live, liveRaw, manifest, configLabel, loadError))),
      })

      editor.add({
        name: "setup_inventory",
        description: "Answer where an IstarKit setting lives: agents, skills, mcp, models, plugins, instructions or rules.",
        input: {
          type: "object",
          properties: { topic: { type: "string", enum: ["agents", "skills", "mcp", "models", "plugins", "instructions", "rules", "all"] } },
          additionalProperties: false,
        },
        options: { namespace: "istaroc", codemode: true },
        execute: async (input) => text(formatInventory(manifest, (input as Json).topic)),
      })

      editor.add({
        name: "runtime_context",
        description: "Return a compact verified block: runtime version, location, laptop/disk/network state, active model and MCP servers.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async () => {
          const [model, servers] = await Promise.all([ctx.model.default().catch(() => undefined), ctx.mcp.list().catch(() => undefined)])
          const network = await networkSnapshot().catch(() => ({ online: false }))
          const location = ctx.location as Json
          const directory = location?.directory
          const agents = (manifest.agents ?? {}) as Json
          const skills = (manifest.skills ?? {}) as Json
          return text(
            formatRuntimeContext({
              version: ctx.app.version,
              directory,
              project: location?.project ? String((location.project as Json).canonical ?? (location.project as Json).id ?? "") : undefined,
              agent: String(manifest.default_agent ?? "unknown"),
              model: modelRef(model) || String(manifest.models?.default ?? "unknown"),
              mcpConnected: mcpNames(servers),
              system: systemSnapshot(directory),
              network,
              inventory: {
                plugins: count(manifest.plugins),
                skills: count(skills.curated),
                agents: count(agents.ids),
                hiddenAgents: count(agents.hidden),
              },
            }),
          )
        },
      })

      editor.add({
        name: "secret_guard",
        description: "Report literal credentials in versioned config and whether secrets/ is gitignored. Never prints values.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async () => {
          const findings = [...scanLiteralSecrets(liveRaw, configLabel), ...checkGitignore(gitignoreRaw, gitignorePath || ".gitignore")]
          return text(findings.map((f) => `[${f.severity.toUpperCase()}] ${f.location} — ${f.message}`).join("\n"))
        },
      })

      editor.add({
        name: "context_budget",
        description: "Report visible skills, MCP servers, agents and tools with a rough per-step catalog cost.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async () => {
          const [skills, agents, tools, servers] = await Promise.all([
            ctx.skill.list().catch(() => []),
            ctx.agent.list().catch(() => []),
            ctx.tool.list().catch(() => []),
            ctx.mcp.list().catch(() => []),
          ])
          return text(formatContextBudget({ skills: count(skills), agents: count(agents), tools: count(tools), mcp: count(servers) }))
        },
      })

      editor.add({
        name: "mcp_preset_status",
        description: "Report which per-project MCP presets are currently connected.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async () => text(formatMcpPresetStatus(manifest, live)),
      })

      editor.add({
        name: "verify",
        description: "Print the applicable V1-V6 verification checklist for this setup.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async () => {
          const rules = (manifest.verification ?? {}) as Json
          return text(
            [
              "# Verification checklist",
              `levels: ${asArrayText(rules.levels)}`,
              `minimum: ${asArrayText(rules.minimum)}`,
              ...asArrayText(rules.rules).split(" | ").map((rule) => `- ${rule}`),
            ].join("\n"),
          )
        },
      })

      editor.add({
        name: "handoff",
        description: "Produce a compact continuation summary with the memory digest and verification rules.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async () => {
          const rules = (manifest.verification ?? {}) as Json
          return text(["# Handoff", formatDigest(), "", "# Verification", asArrayText(rules.levels), asArrayText(rules.minimum)].join("\n"))
        },
      })

      editor.add({
        name: "delegate_advisor",
        description: "Recommend a subagent for a task description without launching it.",
        input: { type: "object", properties: { task: { type: "string" } }, required: ["task"], additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async (input) => text(delegateAdvisor(String((input as Json).task ?? ""))),
      })

      editor.add({
        name: "worktree_helper",
        description: "Print safe git worktree commands for a named branch; does not execute them.",
        input: { type: "object", properties: { name: { type: "string" } }, required: ["name"], additionalProperties: false },
        options: { namespace: "istaroc", codemode: true },
        execute: async (input) => text(worktreeHelper(String((input as Json).name ?? ""))),
      })

      editor.namespace({ name: "istarmemory", description: "IstarMemory: status, indexed recall, inbox capture and gated promotion" })

      editor.add({
        name: "status",
        description: "Report memory layers, index integrity, TTL candidates, inbox size and secret warnings. Read-only.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istarmemory", codemode: true },
        execute: async () => text(formatStatus()),
      })

      editor.add({
        name: "recall",
        description: "Search indexed memory files for a phrase and return redacted hits with source path and line.",
        input: {
          type: "object",
          properties: { query: { type: "string" }, max: { type: "integer" } },
          required: ["query"],
          additionalProperties: false,
        },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          const args = input as Json
          return text(recallText(String(args.query ?? ""), typeof args.max === "number" ? args.max : 5))
        },
      })

      editor.add({
        name: "capture",
        description: "Capture a candidate durable fact into the low-trust inbox. It is not injected until promoted.",
        input: {
          type: "object",
          properties: { layer: { type: "string", enum: ["user", "machine", "project"] }, topic: { type: "string" }, content: { type: "string" }, why: { type: "string" } },
          required: ["layer", "topic", "content", "why"],
          additionalProperties: false,
        },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          if (options?.memoryWritesEnabled === false) return text("rejected: memory writes disabled by plugin options")
          const args = input as Json
          const layer = String(args.layer ?? "")
          const topic = String(args.topic ?? "")
          const content = String(args.content ?? "")
          const why = String(args.why ?? "")
          const gate = validateCapture(layer, topic, content, why)
          if (!gate.ok) return text(`rejected: ${gate.errors.join("; ")}`)
          try {
            return text(`captured to inbox: ${await captureMemory(layer, topic, content, why)}`)
          } catch (error) {
            return text(`rejected: ${error instanceof Error ? error.message : String(error)}`)
          }
        },
      })

      editor.add({
        name: "list_inbox",
        description: "List untrusted memory candidates awaiting promotion.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istarmemory", codemode: true },
        execute: async () => text(inboxText()),
      })

      editor.add({
        name: "promote",
        description: "Promote a captured fact into the curated index after reason, duplicate and safety checks.",
        input: {
          type: "object",
          properties: { topic: { type: "string" }, reason: { type: "string" } },
          required: ["topic", "reason"],
          additionalProperties: false,
        },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          if (options?.memoryWritesEnabled === false) return text("rejected: memory writes disabled by plugin options")
          const args = input as Json
          const topic = String(args.topic ?? "")
          const reason = String(args.reason ?? "")
          const gate = validatePromote(reason)
          if (!gate.ok) return text(`rejected: ${gate.errors.join("; ")}`)
          try {
            const result = await promoteMemory(topic, reason)
            return text(`promoted ${result.path}; inbox archived at ${result.archivedInbox}`)
          } catch (error) {
            return text(`rejected: ${error instanceof Error ? error.message : String(error)}`)
          }
        },
      })

      editor.add({
        name: "discard",
        description: "Move an inbox candidate to archive without adding it to the injected index.",
        input: { type: "object", properties: { topic: { type: "string" } }, required: ["topic"], additionalProperties: false },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          if (options?.memoryWritesEnabled === false) return text("rejected: memory writes disabled by plugin options")
          try {
            return text(`discarded to ${await discardInbox(String((input as Json).topic ?? ""))}`)
          } catch (error) {
            return text(`rejected: ${error instanceof Error ? error.message : String(error)}`)
          }
        },
      })

      editor.add({
        name: "memory_lint",
        description: "Report memory index size, inbox size and stale-entry guidance.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istarmemory", codemode: true },
        execute: async () => {
          const inboxCount = listInbox().length
          return text(formatMemoryLint(formatStatus(), inboxCount))
        },
      })

      editor.add({
        name: "suggest",
        description: "Classify a candidate fact as KEEP, REVIEW or DISCARD before capturing it.",
        input: {
          type: "object",
          properties: { content: { type: "string" }, why: { type: "string" } },
          required: ["content", "why"],
          additionalProperties: false,
        },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          const args = input as Json
          const content = String(args.content ?? "")
          const why = String(args.why ?? "")
          const duplicate = findDuplicate(content)
          if (options?.semanticSuggest === true && !duplicate) {
            return text(await suggestMemorySemantic(content, why, duplicate, (input) => ctx.experimental.generate.text(input)))
          }
          return text(suggestMemory(content, why, duplicate))
        },
      })

      editor.add({
        name: "archive",
        description: "Move a curated topic to archive and remove it from the injected index.",
        input: { type: "object", properties: { topic: { type: "string" } }, required: ["topic"], additionalProperties: false },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          if (options?.memoryWritesEnabled === false) return text("rejected: memory writes disabled by plugin options")
          try {
            const result = await archiveMemory(String((input as Json).topic ?? ""))
            return text(`archived ${result.archivePath}; index ${result.indexUpdated ? "updated" : "unchanged"}`)
          } catch (error) {
            return text(`rejected: ${error instanceof Error ? error.message : String(error)}`)
          }
        },
      })

      editor.add({
        name: "graph_tools",
        description: "List the tools exposed by the configured memory MCP graph server.",
        input: { type: "object", properties: {}, additionalProperties: false },
        options: { namespace: "istarmemory", codemode: true },
        execute: async () => text((await withGraph(graphPath, (client) => listGraphTools(client))).join("\n")),
      })

      editor.add({
        name: "graph_search",
        description: "Search entities and relations in the memory graph MCP server.",
        input: { type: "object", properties: { query: { type: "string" } }, required: ["query"], additionalProperties: false },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => text(await withGraph(graphPath, (client) => graphSearch(client, String((input as Json).query ?? "")))),
      })

      editor.add({
        name: "graph_remember",
        description: "Create or extend an entity in the memory graph MCP server; requires an explicit reason.",
        input: {
          type: "object",
          properties: {
            name: { type: "string" },
            entityType: { type: "string" },
            content: { type: "string" },
            why: { type: "string" },
          },
          required: ["name", "content", "why"],
          additionalProperties: false,
        },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          if (options?.memoryWritesEnabled === false) return text("rejected: memory writes disabled by plugin options")
          const args = input as Json
          const why = String(args.why ?? "")
          const entityType = args.entityType === undefined || args.entityType === null ? "fact" : args.entityType
          const labelError = graphLabelError("name", args.name) ?? graphLabelError("entityType", entityType)
          if (labelError) return text(`rejected: ${labelError}`)
          const gate = validateCapture("project", "graph-entity", String(args.content ?? ""), why)
          if (!gate.ok) return text(`rejected: ${gate.errors.join("; ")}`)
          return text(await withGraph(graphPath, async (client) => {
            const name = String(args.name ?? "")
            const content = String(args.content ?? "")
            const type = String(entityType)
            const created = await graphCreateEntity(client, name, type, [])
            const added = await graphAddObservation(client, name, [`${content} (why: ${why})`])
            return `${created}\n${added}`
          }))
        },
      })

      // Backwards-compatible alias: remember now captures into the inbox.
      editor.add({
        name: "remember",
        description: "Alias of capture: stores a candidate in the inbox, never directly in the injected index.",
        input: {
          type: "object",
          properties: { layer: { type: "string", enum: ["user", "machine", "project"] }, topic: { type: "string" }, content: { type: "string" }, why: { type: "string" } },
          required: ["layer", "topic", "content", "why"],
          additionalProperties: false,
        },
        options: { namespace: "istarmemory", codemode: true },
        execute: async (input) => {
          if (options?.memoryWritesEnabled === false) return text("rejected: memory writes disabled by plugin options")
          const args = input as Json
          const gate = validateCapture(String(args.layer ?? ""), String(args.topic ?? ""), String(args.content ?? ""), String(args.why ?? ""))
          if (!gate.ok) return text(`rejected: ${gate.errors.join("; ")}`)
          try {
            return text(`captured to inbox: ${await captureMemory(String(args.layer), String(args.topic), String(args.content), String(args.why))}`)
          } catch (error) {
            return text(`rejected: ${error instanceof Error ? error.message : String(error)}`)
          }
        },
      })
    })
    registrations.push(toolRegistration)

    if (options?.memoryAutoInject === true) {
      registrations.push(await ctx.session.hook("prompt", async (event) => {
        const sessionID = (event as Json).sessionID
        if (!sessionID) return
        try {
          if (options?.memoryAutoTtl === true && options?.memoryWritesEnabled !== false) {
            for (const topic of staleTopics(90)) {
              // Do not wait on another writer's lock from the prompt path.
              if (isMemoryLockBusy()) break
              try {
                await archiveMemory(topic)
              } catch {
                // A stale entry that cannot be moved stays indexed rather than breaking the prompt.
              }
            }
          }
          await ctx.session.instructions.entry.put({
            sessionID: String(sessionID),
            key: "istarmemory",
            value: formatDigest(),
          })
        } catch (error) {
          // Memory must never block prompt admission.
          console.warn(`IstarMemory: prompt injection skipped: ${error instanceof Error ? error.message : String(error)}`)
        }
      }))
    }

    if (options?.injectContext === true) {
      registrations.push(await ctx.session.hook("context", (event) => {
        const typed = event as Json
        const system = Array.isArray(typed.system) ? (typed.system as Json[]) : []
        system.push({
          type: "text",
          text: formatRuntimeContext({
            version: ctx.app.version,
            agent: String(manifest.default_agent ?? "unknown"),
            model: String(manifest.models?.default ?? "unknown"),
            system: systemSnapshot(),
          }),
        })
      }))
    }

    return () => {
      for (const item of registrations) void item.dispose()
    }
  },
})
