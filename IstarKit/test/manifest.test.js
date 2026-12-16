const fs = require("fs")
const path = require("path")
const assert = require("assert")

// Compare actual values, normalizing only object key order.
const normalizeDriftValue = (value) => {
  if (Array.isArray(value)) return value.map(normalizeDriftValue)
  if (value !== null && typeof value === "object") {
    const normalized = {}
    for (const key of Object.keys(value).sort()) normalized[key] = normalizeDriftValue(value[key])
    return normalized
  }
  return value
}
// OAuth equivalence (checked 2026-12-13): pinned schema
// IstarKit/test/schemas/opencode-schema.json:1684-1696 types `oauth` as
// McpOAuthConfig | false ("Set to false to disable OAuth auto-detection"),
// and McpOAuthConfig (:1631-1658) has no required properties, so {} sets no
// overrides. Docs https://opencode.ai/docs/mcp-servers/ : "OAuth is enabled
// for remote servers unless oauth is false" — absent and {} both mean
// enabled with no overrides, so they collapse; false (disabled) and
// non-empty objects stay distinct.
const normalizeServerForDrift = (definition) => {
  const normalized = normalizeDriftValue(definition || {})
  const oauth = normalized.oauth
  if (oauth !== null && typeof oauth === "object" && !Array.isArray(oauth) && Object.keys(oauth).length === 0) {
    delete normalized.oauth
  }
  return normalized
}
module.exports = { normalizeDriftValue, normalizeServerForDrift }

function main() {
const kitDir = path.resolve(__dirname, "..")
const hubRoot = path.resolve(kitDir, "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const userHome = process.env.USERPROFILE.replace(/\\/g, "/")
const resolveIstar = (p) => String(p).replace(/C:\/Users\/[^/]+/gi, userHome)
const live = JSON.parse(fs.readFileSync(resolveIstar(manifest.mcp.source_of_definitions), "utf8"))
const fragmentPath = path.join(kitDir, "adapters", "opencode", "dist", "opencode.fragment.json")

let passed = 0
function check(name, fn) {
  fn()
  passed++
  console.log(`ok - ${name}`)
}

check("manifest has a version and a default agent", () => {
  assert.ok(manifest.version)
  assert.strictEqual(manifest.default_agent, "IstarCode")
})

check("agent ids are unique and hidden ids are a subset", () => {
  assert.strictEqual(new Set(manifest.agents.ids).size, manifest.agents.ids.length)
  for (const id of manifest.agents.hidden) assert.ok(manifest.agents.ids.includes(id), `hidden agent ${id} missing`)
  for (const id of manifest.agents.disabled) assert.ok(!manifest.agents.ids.includes(id), `${id} must not be in ids`)
})

check("canonical agent distribution exists", () => {
  const dir = path.resolve(hubRoot, manifest.agents.canonical_distribution)
  const files = fs.readdirSync(dir).filter((f) => f.endsWith(".md"))
  assert.ok(files.length >= 20, `expected >=20 agents, got ${files.length}`)
})

check("curated skills resolve to a SKILL.md", () => {
  assert.strictEqual(new Set(manifest.skills.curated).size, manifest.skills.curated.length)
  const sources = [path.join(hubRoot, "Skills")]
  for (const id of manifest.skills.curated) {
    const found = sources.some((src) => fs.existsSync(path.join(src, id, "SKILL.md")))
    assert.ok(found, `curated skill ${id} has no SKILL.md`)
  }
})

// Inverse of the check above: every Skills/<name>/SKILL.md on disk must
// also be in the curated inventory (this direction previously let stray
// skill directories pass with everything green). Names only, no values.
check("on-disk skill directories match the curated inventory", () => {
  const skillsDir = path.join(hubRoot, "Skills")
  const onDisk = fs.readdirSync(skillsDir, { withFileTypes: true })
    .filter((entry) => entry.isDirectory() && fs.existsSync(path.join(skillsDir, entry.name, "SKILL.md")))
    .map((entry) => entry.name)
    .sort()
  const curated = [...manifest.skills.curated].sort()
  const onlyOnDisk = onDisk.filter((name) => !curated.includes(name))
  const onlyInInventory = curated.filter((name) => !onDisk.includes(name))
  assert.deepStrictEqual(onlyOnDisk, [], `Skills/*/SKILL.md not in curated inventory: ${onlyOnDisk.join(", ")}`)
  assert.deepStrictEqual(onlyInInventory, [], `curated skills without Skills/<name>/SKILL.md: ${onlyInInventory.join(", ")}`)
})

check("vendored IstarFormat component resolves", () => {
  const root = path.resolve(hubRoot, manifest.format.path)
  for (const file of [manifest.format.entry, manifest.format.examples, manifest.format.verification, manifest.format.frontend]) {
    assert.ok(fs.existsSync(path.join(root, file)), `IstarFormat missing ${file}`)
  }
  assert.ok(manifest.skills.curated.includes(manifest.format.skill))
})

check("hidden local skills exist and carry autoinvoke false", () => {
  const globalSkills = resolveIstar(manifest.skills.sources.global)
  for (const id of manifest.skills.hidden_local) {
    const file = path.join(globalSkills, id, "SKILL.md")
    assert.ok(fs.existsSync(file), `hidden skill ${id} missing`)
    assert.ok(fs.readFileSync(file, "utf8").includes("opencode/autoinvoke: false"), `${id} not hidden`)
  }
})

check("MCP names are unique and match the live config", () => {
  const all = [...manifest.mcp.always_on, ...manifest.mcp.configured_off]
  assert.strictEqual(new Set(all).size, all.length)
  assert.strictEqual(all.length, 17)
  for (const name of all) assert.ok(live.mcp.servers[name], `MCP ${name} missing in live config`)
})

const normalizeName = (value) => String(value).toLowerCase().replace(/[^a-z0-9]/g, "")
const hubName = normalizeName(path.basename(hubRoot))

check("MCP presets only use configured-off servers and point to real directories", () => {
  const off = new Set(manifest.mcp.configured_off)
  for (const [project, servers] of Object.entries(manifest.mcp.presets)) {
    const segments = String(project).split(/[\\/]+/).filter(Boolean)
    const isInternal = segments.length > 0 && normalizeName(segments[0]) === hubName
    const base = isInternal ? hubRoot : path.dirname(hubRoot)
    const relative = isInternal ? segments.slice(1).join(path.sep) : project
    const dir = relative ? path.join(base, relative) : base
    assert.ok(fs.existsSync(dir), `project directory ${project} missing`)
    for (const name of servers) assert.ok(off.has(name), `${project}: ${name} is not a preset server`)
  }
})

check("model defaults are alive, title matches live config", () => {
  const alive = new Set(manifest.models.alive)
  for (const id of manifest.models.dead) assert.ok(!alive.has(id), `${id} is both dead and alive`)
  assert.ok(alive.has(manifest.models.default), "default model not in alive list")
  assert.ok(alive.has(manifest.models.title), "title model not in alive list")
  assert.strictEqual(live.model.split("#")[0], manifest.models.default)
  const title = live.agents.title.model
  const titleRef = typeof title === "string" ? title : `${title.providerID}/${title.model}`
  assert.strictEqual(titleRef, manifest.models.title)
})

check("manifest contains no literal secrets", () => {
  const text = fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8")
  assert.ok(!/Bearer\s+(?!\{)/.test(text))
  assert.ok(!/sk-[A-Za-z0-9]{16,}/.test(text))
  assert.ok(!/BEGIN [A-Z ]*PRIVATE KEY/.test(text))
})

check("generated fragment matches the manifest", () => {
  assert.ok(fs.existsSync(fragmentPath), "run generate.js first")
  const fragment = JSON.parse(fs.readFileSync(fragmentPath, "utf8"))
  assert.strictEqual(fragment.model, manifest.models.default)
  assert.strictEqual(fragment.default_agent, manifest.default_agent)
  assert.strictEqual(Object.keys(fragment.mcp.servers).length, 17)
  for (const name of manifest.mcp.always_on) assert.strictEqual(fragment.mcp.servers[name].disabled, false)
  for (const name of manifest.mcp.configured_off) assert.strictEqual(fragment.mcp.servers[name].disabled, true)
})

check("live config keeps .env and secrets denies", () => {
  const denies = live.permissions.filter((r) => r.effect === "deny")
  for (const rule of manifest.permissions.deny) {
    assert.ok(denies.some((d) => d.action === rule.action && d.resource === rule.resource), `deny ${rule.action}:${rule.resource} missing`)
  }
})

check("distribution_ids match the hub agent distribution files", () => {
  assert.ok(Array.isArray(manifest.agents.distribution_ids), "agents.distribution_ids missing")
  assert.strictEqual(new Set(manifest.agents.distribution_ids).size, manifest.agents.distribution_ids.length, "distribution_ids are not unique")
  const dir = path.resolve(hubRoot, manifest.agents.canonical_distribution)
  const files = fs.readdirSync(dir).filter((f) => f.endsWith(".md")).map((f) => f.replace(/\.md$/, "")).sort()
  assert.deepStrictEqual([...manifest.agents.distribution_ids].sort(), files, "distribution_ids differ from Agents/agents/*.md")
  if (manifest.agents.distribution_path) assert.strictEqual(manifest.agents.distribution_path, manifest.agents.canonical_distribution, "distribution_path differs from canonical_distribution")
  assert.ok(manifest.agents.ids_source, "agents.ids_source missing: ids are the global live set, not the distribution")
})

check("instructions entries exist relative to the hub root", () => {
  assert.ok(Array.isArray(manifest.instructions) && manifest.instructions.length > 0, "instructions missing")
  for (const entry of manifest.instructions) {
    assert.ok(fs.existsSync(path.resolve(hubRoot, entry)), `instruction ${entry} missing on disk`)
  }
})

check("project-local MCP servers are recorded and present in opencode.json", () => {
  const local = manifest.mcp.local_project
  assert.ok(local && typeof local === "object", "mcp.local_project missing")
  const names = Object.keys(local)
  assert.ok(names.includes("istar-control"), "istar-control missing from mcp.local_project")
  const configured = new Set([...manifest.mcp.always_on, ...manifest.mcp.configured_off])
  for (const name of names) {
    assert.ok(!configured.has(name), `${name} is project-local but also in always_on/configured_off`)
    const configPath = path.resolve(hubRoot, local[name].config)
    assert.ok(fs.existsSync(configPath), `${name}: config ${local[name].config} missing`)
    const projectConfig = JSON.parse(fs.readFileSync(configPath, "utf8"))
    assert.ok(projectConfig.mcp && projectConfig.mcp.servers && projectConfig.mcp.servers[name], `${name} missing in ${local[name].config}`)
  }
})

// Gross-drift sanity: runtime names/disabled match the lists and the fragment.
check("mcp runtime names and disabled flags match the lists and the fragment", () => {
  const runtime = manifest.mcp.runtime
  assert.ok(runtime && typeof runtime === "object", "mcp.runtime missing")
  const listed = [...manifest.mcp.always_on, ...manifest.mcp.configured_off]
  assert.deepStrictEqual(Object.keys(runtime).sort(), [...listed].sort(), "mcp.runtime names differ from always_on + configured_off")
  for (const name of manifest.mcp.always_on) assert.strictEqual(runtime[name].disabled, false, `${name} is always_on but disabled in mcp.runtime`)
  for (const name of manifest.mcp.configured_off) assert.strictEqual(runtime[name].disabled, true, `${name} is configured_off but enabled in mcp.runtime`)
  const fragment = JSON.parse(fs.readFileSync(fragmentPath, "utf8"))
  assert.deepStrictEqual(Object.keys(fragment.mcp.servers).sort(), Object.keys(runtime).sort(), "mcp.runtime names differ from generated fragment servers")
})

// Runtime<->fragment drift is diagnostic while real inputs remain incomplete.
// Report field names and counts, never values.
if (!fs.existsSync(fragmentPath)) {
  console.log("drift-report: fragment not present, skipped")
} else {
  try {
    const fragment = JSON.parse(fs.readFileSync(fragmentPath, "utf8"))
    const runtime = manifest.mcp.runtime || {}
    const servers = (fragment.mcp && fragment.mcp.servers) || {}
    const names = [...new Set([...Object.keys(runtime), ...Object.keys(servers)])].sort()
    const diffs = []
    for (const name of names) {
      const fromManifest = normalizeServerForDrift(runtime[name])
      const fromFragment = normalizeServerForDrift(servers[name])
      const fields = [...new Set([...Object.keys(fromManifest), ...Object.keys(fromFragment)])].sort()
      const differing = fields.filter((field) => JSON.stringify(fromManifest[field]) !== JSON.stringify(fromFragment[field]))
      if (differing.length > 0) diffs.push({ name, differing })
    }
    console.log(`drift-report: compared ${names.length} servers, ${diffs.length} with drift`)
    for (const diff of diffs) console.log(`drift-report: ${diff.name} differs in [${diff.differing.join(", ")}]`)
    const normalizeDriftString = (value) => normalizeDriftValue(String(value))
    const hubPrefix = normalizeDriftString(hubRoot)
    const normalizeInstructionEntry = (entry) => {
      const text = typeof entry === "string" ? normalizeDriftString(entry) : JSON.stringify(normalizeDriftValue(entry))
      if (text.toLowerCase().startsWith(`${hubPrefix.toLowerCase()}/`)) return text.slice(hubPrefix.length + 1)
      return text
    }
    const manifestInstructions = new Set((manifest.instructions || []).map(normalizeInstructionEntry))
    const fragmentInstructions = new Set((fragment.instructions || []).map(normalizeInstructionEntry))
    const onlyInFragment = [...fragmentInstructions].filter((entry) => !manifestInstructions.has(entry)).sort()
    const onlyInManifest = [...manifestInstructions].filter((entry) => !fragmentInstructions.has(entry)).sort()
    const namedRelative = (entries) =>
      entries.filter((entry) => !/^[A-Za-z][A-Za-z0-9+.-]*:/.test(entry) && !entry.startsWith("/") && !entry.startsWith("<USER>") && !entry.startsWith("{"))
    const namedInFragment = namedRelative(onlyInFragment)
    const namedInManifest = namedRelative(onlyInManifest)
    console.log(
      `drift-report: instructions: ${onlyInFragment.length} only in fragment${namedInFragment.length > 0 ? ` (${namedInFragment.join(", ")})` : ""}, ${onlyInManifest.length} only in manifest${namedInManifest.length > 0 ? ` (${namedInManifest.join(", ")})` : ""}`
    )
  } catch {
    console.log("drift-report: skipped (comparison unavailable)")
  }
}

// Drift gate: fail if runtime<->fragment drift or instructions differ
// under the adopted normalization (oauth via normalizeServerForDrift plus
// username path-segment collapse on both sides). The fragment is now a
// tracked generated artifact, and CI gates manifest<->fragment drift via
// the synthetic fragment-drift test in the istarkit level; this
// manifest.test.js itself stays local-only because it reads the live config.
check("mcp runtime drift vs generated fragment is zero and instructions match", () => {
  assert.ok(fs.existsSync(fragmentPath), "run generate.js first")
  const fragment = JSON.parse(fs.readFileSync(fragmentPath, "utf8"))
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
})

console.log(`\n${passed} contract checks passed`)
}

if (require.main === module) main()
