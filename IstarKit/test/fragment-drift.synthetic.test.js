const assert = require("assert")
const fs = require("fs")
const path = require("path")

// Importing manifest.test.js is side-effect free: it only defines and
// exports the normalization helpers at module top level, and its
// live-config checks run solely under the `require.main === module`
// guard at the end of that file. This synthetic imports ONLY those
// exported helpers; it reads the tracked MANIFEST.json and the tracked
// generated fragment, never the live opencode config.
// SYNC: collapseUserSegments and the instruction-entry normalization
// below are copied from the drift gate in manifest.test.js ("mcp runtime
// drift vs generated fragment is zero and instructions match") because
// they are not exported; keep the copies in sync with that gate.
const { normalizeDriftValue, normalizeServerForDrift } = require("./manifest.test.js")

const kitDir = path.resolve(__dirname, "..")
const hubRoot = path.resolve(kitDir, "..")
const manifestPath = path.join(kitDir, "MANIFEST.json")
const fragmentPath = path.join(kitDir, "adapters", "opencode", "dist", "opencode.fragment.json")

assert.ok(fs.existsSync(manifestPath), "MANIFEST.json missing")
assert.ok(
  fs.existsSync(fragmentPath),
  "tracked generated fragment missing (adapters/opencode/dist/opencode.fragment.json)"
)
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"))
const fragment = JSON.parse(fs.readFileSync(fragmentPath, "utf8"))

// Copied from the manifest.test.js drift gate (keep in sync, see header).
const collapseUserSegments = (value) => {
  if (typeof value === "string") return value.replace(/([A-Za-z]:[\\/]Users[\\/])[^\\/]+/g, "$1<USER>")
  if (Array.isArray(value)) return value.map(collapseUserSegments)
  if (value !== null && typeof value === "object") {
    const collapsed = {}
    for (const key of Object.keys(value)) collapsed[key] = collapseUserSegments(value[key])
    return collapsed
  }
  return value
}

const runtime = collapseUserSegments(manifest.mcp.runtime || {})
const servers = collapseUserSegments((fragment.mcp && fragment.mcp.servers) || {})
const names = [...new Set([...Object.keys(runtime), ...Object.keys(servers)])].sort()
const diffs = []
for (const name of names) {
  const fromManifest = normalizeServerForDrift(runtime[name])
  const fromFragment = normalizeServerForDrift(servers[name])
  const fields = [...new Set([...Object.keys(fromManifest), ...Object.keys(fromFragment)])].sort()
  const differing = fields.filter((field) => JSON.stringify(fromManifest[field]) !== JSON.stringify(fromFragment[field]))
  if (differing.length > 0) diffs.push({ name, differing })
}
assert.deepStrictEqual(diffs, [], `runtime drift: ${diffs.map((d) => `${d.name} [${d.differing.join(", ")}]`).join("; ")}`)

// Copied from the manifest.test.js drift gate (keep in sync, see header).
const normalizeDriftString = (value) => normalizeDriftValue(String(value))
const hubPrefix = normalizeDriftString(hubRoot)
const normalizeInstructionEntry = (entry) => {
  const text = typeof entry === "string" ? normalizeDriftString(entry) : JSON.stringify(normalizeDriftValue(entry))
  if (text.toLowerCase().startsWith(`${hubPrefix.toLowerCase()}/`)) return text.slice(hubPrefix.length + 1)
  return text
}
const manifestInstructions = [...new Set((manifest.instructions || []).map(normalizeInstructionEntry))].sort()
const fragmentInstructions = [...new Set((fragment.instructions || []).map(normalizeInstructionEntry))].sort()
assert.deepStrictEqual(fragmentInstructions, manifestInstructions, "instructions differ between manifest and fragment")

console.log(`fragment drift synthetic: compared ${names.length} servers, drift 0, instructions match`)
console.log("fragment drift synthetic checks passed")
