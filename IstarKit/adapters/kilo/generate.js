const fs = require("fs")
const path = require("path")

// IstarKit -> Kilo Code adapter.
// Reads ONLY the canonical MANIFEST.json and emits generated review artifacts
// into dist/. Never writes to a live app config (.kilo/kilo.json).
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

const alwaysOn = new Set(manifest.mcp.always_on)
const configuredOff = new Set(manifest.mcp.configured_off)

// permission is a tool -> action map (or tool -> pattern map). Rules evaluate in
// order and the last match wins, so the catch-all goes first and deny patterns
// after it.
const permission = {}
if (manifest.permissions.base) permission["*"] = manifest.permissions.base
for (const rule of manifest.permissions.deny) {
  permission[rule.action] = permission[rule.action] || { "*": manifest.permissions.base }
  permission[rule.action][rule.resource] = "deny"
}

// mcp uses the OpenCode-family server shapes: local needs type + command,
// remote needs type + url; enabled replaces the runtime disabled flag.
const mcp = {}
for (const [name, def] of Object.entries(manifest.mcp.runtime ?? {})) {
  const enabled = alwaysOn.has(name) ? true : configuredOff.has(name) ? false : !def.disabled
  if (def.url) {
    const server = { type: "remote", url: def.url, enabled }
    if (def.headers) server.headers = def.headers
    if (def.oauth !== undefined) server.oauth = def.oauth
    mcp[name] = server
  } else if (Array.isArray(def.command) && def.command.length) {
    const server = { type: "local", command: def.command, enabled }
    if (def.environment && Object.keys(def.environment).length) server.environment = def.environment
    if (def.cwd) server.cwd = def.cwd
    mcp[name] = server
  }
}

// agent.<id> holds only documented fields: hidden (subagent menu) and disable.
const agent = {}
for (const id of manifest.agents.hidden) agent[id] = { hidden: true }
for (const id of manifest.agents.disabled) agent[id] = { disable: true }

// No model id is written: manifest model ids are OpenCode-only and Kilo
// resolves its own provider/model ids per machine.
const native = {
  $schema: "https://app.kilo.ai/config.json",
  instructions: [".kilo/rules/istarkit.md"],
  permission,
  mcp,
  skills: { paths: [manifest.skills.sources.hub] },
  ...(Object.keys(agent).length ? { agent } : {}),
}

writeAtomic(path.join(outDir, ".kilo", "kilo.json"), JSON.stringify(native, null, 2) + "\n")
writeAtomic(path.join(outDir, "kilo.json"), JSON.stringify({
  $comment: "IstarKit/Kilo generated review artifact. Same content as dist/.kilo/kilo.json; never applied automatically.",
  ...native,
}, null, 2) + "\n")

writeAtomic(path.join(outDir, ".kilo", "rules", "istarkit.md"), [
  "# IstarKit rules",
  "",
  "Canonical instructions (read in this order):",
  ...manifest.instructions.map((p) => `- ${p}`),
  "",
  `Curated skills: ${manifest.skills.sources.hub}`,
  "",
].join("\n"))

console.log(`IstarKit/Kilo fragment: ${path.join(outDir, "kilo.json")}`)
console.log(`native review: ${path.join(outDir, ".kilo")}`)
console.log(`agents=${manifest.agents.ids.length} skills=${manifest.skills.curated.length} mcp=${Object.keys(mcp).length}`)
