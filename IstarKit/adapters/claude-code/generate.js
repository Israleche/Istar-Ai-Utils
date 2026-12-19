const fs = require("fs")
const path = require("path")

// IstarKit -> Claude Code adapter.
// Reads ONLY the canonical MANIFEST.json and emits generated review artifacts
// into dist/. Never writes to a live app config (.claude/ or .mcp.json).
const kitDir = path.resolve(__dirname, "..", "..")
const manifestPath = path.join(kitDir, "MANIFEST.json")
const outDir = path.join(__dirname, "dist")

const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"))

// Atomic write: a failed/interrupted run never leaves a truncated artifact.
const writeAtomic = (file, content) => {
  fs.mkdirSync(path.dirname(file), { recursive: true })
  const tmp = `${file}.tmp`
  try {
    fs.writeFileSync(tmp, content, "utf8")
    fs.renameSync(tmp, file)
  } catch (error) {
    try { fs.unlinkSync(tmp) } catch { /* tmp may not exist */ }
    throw new Error(`Failed to write ${file}: ${error.message}`)
  }
}

// Claude Code interpolates ${VAR} in MCP entries; IstarKit records {env:VAR}.
const toClaudeEnv = (value) =>
  typeof value === "string" ? value.replace(/\{env:([A-Za-z0-9_]+)\}/g, "${$1}") : value

const agents = manifest.agents.ids.map((id) => ({
  id,
  hidden: manifest.agents.hidden.includes(id),
  disabled: manifest.agents.disabled.includes(id),
  source: `{file:${manifest.agents.canonical_distribution}}`,
}))

const skills = [
  ...manifest.skills.curated.map((id) => ({ id, enabled: true, source: `{file:${manifest.skills.sources.hub}/${id}}` })),
  ...manifest.skills.hidden_local.map((id) => ({ id, enabled: false, source: `{file:${manifest.skills.sources.global}/${id}}` })),
]

const toolFor = { read: "Read", edit: "Edit", write: "Write", execute: "Bash" }
const denyRules = manifest.permissions.deny.map((rule) => `${toolFor[rule.action] || rule.action}(${rule.resource})`)

// Native .claude/settings.json: documented keys only. No model id is written:
// manifest model ids are OpenCode-only and Claude Code uses its own aliases.
const settings = { permissions: { deny: denyRules } }
writeAtomic(path.join(outDir, ".claude", "settings.json"), JSON.stringify(settings, null, 2) + "\n")

// Native .mcp.json (project scope). A remote entry with a url MUST declare
// type: "http"; a stdio entry is inferred when type is absent.
const claudeServers = {}
for (const name of manifest.mcp.always_on) {
  const def = manifest.mcp.runtime[name]
  if (!def) continue
  if (def.url) {
    const server = { type: "http", url: toClaudeEnv(def.url) }
    if (def.headers) server.headers = Object.fromEntries(Object.entries(def.headers).map(([key, value]) => [key, toClaudeEnv(value)]))
    claudeServers[name] = server
  } else if (Array.isArray(def.command) && def.command.length) {
    const [command, ...args] = def.command.map(toClaudeEnv)
    const server = { command, args }
    if (def.args) server.args = server.args.concat(def.args)
    if (def.environment && Object.keys(def.environment).length) {
      server.env = Object.fromEntries(Object.entries(def.environment).map(([key, value]) => [key, toClaudeEnv(value)]))
    }
    claudeServers[name] = server
  }
}
writeAtomic(path.join(outDir, ".mcp.json"), JSON.stringify({ mcpServers: claudeServers }, null, 2) + "\n")

// Native .claude/agents/*.md: Markdown plus YAML frontmatter. Only name and
// description are required; the body is the subagent system prompt.
for (const agent of agents) {
  const body = [
    "---",
    `name: ${agent.id}`,
    `description: IstarKit agent ${agent.id}. Use when the task matches this specialist.`,
    "---",
    "",
    `Canonical source: ${agent.source}`,
    agent.hidden ? "Hidden in the OpenCode setup; invoke explicitly." : "",
    agent.disabled ? "Disabled in the OpenCode setup." : "",
  ].filter(Boolean).join("\n") + "\n"
  writeAtomic(path.join(outDir, ".claude", "agents", `${agent.id}.md`), body)
}

// Native .claude/rules/istarkit.md: loaded alongside AGENTS.md at launch.
const rules = [
  "# IstarKit rules",
  "",
  "Canonical instructions (read in this order):",
  ...manifest.instructions.map((p) => `- ${p}`),
  "",
].join("\n")
writeAtomic(path.join(outDir, ".claude", "rules", "istarkit.md"), rules)

// Review artifact: IstarKit metadata plus the native-shaped subset. It is not
// a Claude Code settings file and is never applied automatically.
const permissions = manifest.permissions.deny.map((rule) => ({ ...rule, effect: "deny" }))
const models = { default: manifest.models.default, title: manifest.models.title, available: manifest.models.alive }
const config = {
  $comment: "IstarKit/Claude Code generated review artifact. Native files are dist/.claude/ and dist/.mcp.json; never applied automatically.",
  model: models.default,
  default_agent: manifest.default_agent,
  permissions: { base: manifest.permissions.base, deny: permissions },
  instructions: manifest.instructions.map((p) => `{file:${p}}`),
  agents: agents,
  skills: skills,
  mcpServers: Object.fromEntries(Object.keys(claudeServers).map((name) => [name, { enabled: true }])),
  presets: manifest.mcp.presets,
  models: models,
}

writeAtomic(path.join(outDir, "claude-code.json"), JSON.stringify(config, null, 2) + "\n")

console.log(`IstarKit/Claude Code fragment: ${path.join(outDir, "claude-code.json")}`)
console.log(`native review: ${path.join(outDir, ".claude")} + ${path.join(outDir, ".mcp.json")}`)
console.log(`agents=${agents.length} skills=${manifest.skills.curated.length} mcp=${Object.keys(claudeServers).length}`)
