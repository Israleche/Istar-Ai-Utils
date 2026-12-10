const fs = require("fs")
const path = require("path")

// IstarKit -> Cursor adapter.
// Reads ONLY the canonical MANIFEST.json and emits a generated review artifact
// into dist/. Never writes to a live app config (.cursor/mcp.json / rules).
const kitDir = path.resolve(__dirname, "..", "..")
const manifestPath = path.join(kitDir, "MANIFEST.json")
const outPath = path.join(__dirname, "dist", "cursor.json")

const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"))

const envName = (name) => name.replace(/[^A-Za-z0-9]/g, "_").toUpperCase() + "_API_KEY"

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

const mcpServers = {}
for (const name of manifest.mcp.always_on) mcpServers[name] = { enabled: true, env: { TOKEN: `{env:${envName(name)}}` } }
for (const name of manifest.mcp.configured_off) mcpServers[name] = { enabled: false, env: { TOKEN: `{env:${envName(name)}}` } }

const permissions = manifest.permissions.deny.map((rule) => ({ ...rule, effect: "deny" }))
const models = { default: manifest.models.default, title: manifest.models.title, available: manifest.models.alive }

const config = {
  $comment: "IstarKit/Cursor generated review artifact. Never applied to .cursor/mcp.json automatically.",
  model: models.default,
  default_agent: manifest.default_agent,
  mcpServers: mcpServers,
  rules: manifest.instructions.map((p) => `{file:${p}}`),
  agents: agents,
  skills: skills,
  permissions: { base: manifest.permissions.base, deny: permissions },
  presets: manifest.mcp.presets,
  models: models,
}

fs.mkdirSync(path.dirname(outPath), { recursive: true })
fs.writeFileSync(outPath, JSON.stringify(config, null, 2) + "\n", "utf8")

// Native review artifacts. Cursor expects .cursor/mcp.json with a transport for
// every server, .cursor/rules/*.mdc and .cursor/agents/*.md. Nothing is written
// to a live project.
const nativeDir = path.join(__dirname, "dist", ".cursor")
const rulesDir = path.join(nativeDir, "rules")
const agentsDir = path.join(nativeDir, "agents")
fs.mkdirSync(rulesDir, { recursive: true })
fs.mkdirSync(agentsDir, { recursive: true })

const substitute = (value) => typeof value === "string" ? value.replace(/\{env:([A-Z0-9_]+)\}/g, "${env:$1}") : value
const nativeServers = {}
for (const [name, server] of Object.entries(manifest.mcp.runtime ?? {})) {
  if (server.disabled) continue
  if (server.url) {
    nativeServers[name] = { type: "http", url: substitute(server.url) }
    if (server.headers) nativeServers[name].headers = Object.fromEntries(Object.entries(server.headers).map(([key, value]) => [key, substitute(value)]))
  } else if (server.command?.length) {
    nativeServers[name] = { type: "stdio", command: substitute(server.command[0]), args: server.command.slice(1).map(substitute) }
    if (server.env) nativeServers[name].env = Object.fromEntries(Object.entries(server.env).map(([key, value]) => [key, substitute(value)]))
  }
}
fs.writeFileSync(path.join(nativeDir, "mcp.json"), JSON.stringify({ mcpServers: nativeServers }, null, 2) + "\n", "utf8")

const rules = ["---", "description: IstarKit canonical instructions", "alwaysApply: true", "---", "", ...manifest.instructions.map((p) => `- Read ${p}`)].join("\n") + "\n"
fs.writeFileSync(path.join(rulesDir, "istarkit.mdc"), rules, "utf8")
for (const agent of agents) {
  const body = [
    "---",
    `name: ${agent.id}`,
    `description: IstarKit agent ${agent.id}`,
    `readonly: ${agent.disabled || agent.hidden}`,
    "is_background: true",
    "---",
    "",
    `Canonical source: ${agent.source}`,
  ].join("\n") + "\n"
  fs.writeFileSync(path.join(agentsDir, `${agent.id}.md`), body, "utf8")
}

console.log(`IstarKit/Cursor fragment: ${outPath}`)
console.log(`native review: ${path.join(nativeDir, "mcp.json")}`)
console.log(`agents=${agents.length} skills=${manifest.skills.curated.length} mcp=${Object.keys(nativeServers).length}`)
