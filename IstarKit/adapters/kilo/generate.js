const fs = require("fs")
const path = require("path")

// IstarKit -> Kilo Code adapter.
// Reads ONLY the canonical MANIFEST.json and emits a generated review artifact
// into dist/. Never writes to a live app config (.kilo/kilo.json).
const kitDir = path.resolve(__dirname, "..", "..")
const manifestPath = path.join(kitDir, "MANIFEST.json")
const outPath = path.join(__dirname, "dist", "kilo.json")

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
for (const name of manifest.mcp.always_on) mcpServers[name] = { enabled: true, token: `{env:${envName(name)}}` }
for (const name of manifest.mcp.configured_off) mcpServers[name] = { enabled: false, token: `{env:${envName(name)}}` }

const permissions = manifest.permissions.deny.map((rule) => ({ ...rule, effect: "deny" }))
const models = { default: manifest.models.default, title: manifest.models.title, available: manifest.models.alive }

// Local Kilo config (Istar-VSCode-Setup/configs/project-kilo.json) documents
// that Kilo accepts $schema, mcp, permission and instructions as string[].
const config = {
  $comment: "IstarKit/Kilo generated review artifact. Never applied to .kilo/kilo.json automatically.",
  $schema: "https://app.kilo.ai/config.json",
  model: models.default,
  default_agent: manifest.default_agent,
  instructions: manifest.instructions.map((p) => `{file:${p}}`),
  agents: agents,
  skills: skills,
  permission: { base: manifest.permissions.base, deny: permissions },
  mcp: { servers: mcpServers },
  presets: manifest.mcp.presets,
  models: models,
}

fs.mkdirSync(path.dirname(outPath), { recursive: true })
fs.writeFileSync(outPath, JSON.stringify(config, null, 2) + "\n", "utf8")

console.log(`IstarKit/Kilo fragment: ${outPath}`)
console.log(`agents=${agents.length} skills=${manifest.skills.curated.length} mcp=${Object.keys(mcpServers).length}`)
