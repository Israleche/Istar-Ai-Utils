const fs = require("fs")
const path = require("path")

// IstarKit -> Claude Code adapter.
// Reads ONLY the canonical MANIFEST.json and emits a generated review artifact
// into dist/. Never writes to a live app config (.claude/settings.json).
const kitDir = path.resolve(__dirname, "..", "..")
const manifestPath = path.join(kitDir, "MANIFEST.json")
const outPath = path.join(__dirname, "dist", "claude-code.json")

const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"))

const envName = (name) => name.replace(/[^A-Za-z0-9]/g, "_").toUpperCase() + "_API_KEY"
const toolFor = { read: "Read", edit: "Edit", write: "Write", execute: "Bash" }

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

const denyRules = manifest.permissions.deny.map((rule) => `${toolFor[rule.action] || rule.action}(${rule.resource})`)

const models = { default: manifest.models.default, title: manifest.models.title, available: manifest.models.alive }

// Plausible Claude Code settings.json shape: model, permissions.allow/deny,
// $schema — confirmed from the official settings docs.
const config = {
  $comment: "IstarKit/Claude Code generated review artifact. Never applied to .claude/settings.json automatically.",
  $schema: "https://json.schemastore.org/claude-code-settings.json",
  model: models.default,
  default_agent: manifest.default_agent,
  permissions: { allow: ["*"], deny: denyRules },
  instructions: manifest.instructions.map((p) => `{file:${p}}`),
  agents: agents,
  skills: skills,
  mcpServers: mcpServers,
  presets: manifest.mcp.presets,
  models: models,
}

fs.mkdirSync(path.dirname(outPath), { recursive: true })
fs.writeFileSync(outPath, JSON.stringify(config, null, 2) + "\n", "utf8")

console.log(`IstarKit/Claude Code fragment: ${outPath}`)
console.log(`agents=${agents.length} skills=${manifest.skills.curated.length} mcp=${Object.keys(mcpServers).length}`)
