const fs = require("fs")
const path = require("path")

// IstarKit -> Cursor adapter.
// Reads ONLY the canonical MANIFEST.json and emits generated review artifacts
// into dist/. Never writes to a live app config (.cursor/mcp.json / rules).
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

// Cursor interpolates ${env:NAME}; IstarKit records {env:NAME}.
const substitute = (value) =>
  typeof value === "string" ? value.replace(/\{env:([A-Za-z0-9_]+)\}/g, "${env:$1}") : value

const alwaysOn = new Set(manifest.mcp.always_on)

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

const permissions = manifest.permissions.deny.map((rule) => ({ ...rule, effect: "deny" }))
const models = { default: manifest.models.default, title: manifest.models.title, available: manifest.models.alive }

// Review artifact: IstarKit metadata plus the native-shaped subset. Not a
// Cursor config file; the native artifacts live under dist/.cursor/.
const config = {
  $comment: "IstarKit/Cursor generated review artifact. Native files are under dist/.cursor/ and dist/AGENTS.md; never applied automatically.",
  model: models.default,
  default_agent: manifest.default_agent,
  mcpServers: Object.fromEntries(
    Object.keys(manifest.mcp.runtime ?? {}).map((name) => [name, { enabled: alwaysOn.has(name) }]),
  ),
  rules: manifest.instructions.map((p) => `{file:${p}}`),
  agents: agents,
  skills: skills,
  permissions: { base: manifest.permissions.base, deny: permissions },
  presets: manifest.mcp.presets,
  models: models,
}

writeAtomic(path.join(outDir, "cursor.json"), JSON.stringify(config, null, 2) + "\n")

// Native review artifacts. Cursor expects .cursor/mcp.json, .cursor/rules/*.mdc
// and .cursor/agents/*.md; AGENTS.md is the plain-markdown alternative.
const nativeDir = path.join(outDir, ".cursor")
const rulesDir = path.join(nativeDir, "rules")
const agentsDir = path.join(nativeDir, "agents")
fs.mkdirSync(rulesDir, { recursive: true })
fs.mkdirSync(agentsDir, { recursive: true })

const nativeServers = {}
for (const [name, server] of Object.entries(manifest.mcp.runtime ?? {})) {
  if (!alwaysOn.has(name)) continue
  if (server.url) {
    // Official docs show remote entries as url + headers (no type field).
    nativeServers[name] = { url: substitute(server.url) }
    if (server.headers) nativeServers[name].headers = Object.fromEntries(Object.entries(server.headers).map(([key, value]) => [key, substitute(value)]))
  } else if (Array.isArray(server.command) && server.command.length) {
    // stdio entries require an explicit type.
    nativeServers[name] = { type: "stdio", command: substitute(server.command[0]), args: server.command.slice(1).map(substitute) }
    if (server.environment) nativeServers[name].env = Object.fromEntries(Object.entries(server.environment).map(([key, value]) => [key, substitute(value)]))
  }
}
writeAtomic(path.join(nativeDir, "mcp.json"), JSON.stringify({ mcpServers: nativeServers }, null, 2) + "\n")

const rules = ["---", "description: IstarKit canonical instructions", "alwaysApply: true", "---", "", ...manifest.instructions.map((p) => `- Read ${p}`)].join("\n") + "\n"
writeAtomic(path.join(rulesDir, "istarkit.mdc"), rules)

for (const agent of agents) {
  // Documented subagent frontmatter is exactly name, description, model,
  // readonly and is_background. Defaults (model: inherit, readonly: false,
  // is_background: false) are omitted rather than invented.
  const body = [
    "---",
    `name: ${agent.id}`,
    `description: IstarKit agent ${agent.id}. Use when the task matches this specialist.`,
    "model: inherit",
    "---",
    "",
    `Canonical source: ${agent.source}`,
    agent.hidden ? "Hidden in the OpenCode setup; invoke explicitly." : "",
    agent.disabled ? "Disabled in the OpenCode setup." : "",
  ].filter(Boolean).join("\n") + "\n"
  writeAtomic(path.join(agentsDir, `${agent.id}.md`), body)
}

writeAtomic(path.join(outDir, "AGENTS.md"), [
  "# AGENTS.md",
  "",
  "Generated by IstarKit/Cursor. Cursor reads AGENTS.md at the project root and in subdirectories.",
  "",
  "Canonical instructions (read in this order):",
  ...manifest.instructions.map((p) => `- ${p}`),
  "",
].join("\n"))

console.log(`IstarKit/Cursor fragment: ${path.join(outDir, "cursor.json")}`)
console.log(`native review: ${path.join(nativeDir, "mcp.json")} + AGENTS.md`)
console.log(`agents=${agents.length} skills=${manifest.skills.curated.length} mcp=${Object.keys(nativeServers).length}`)
