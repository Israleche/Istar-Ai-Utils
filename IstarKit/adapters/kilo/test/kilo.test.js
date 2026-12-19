const fs = require("fs")
const path = require("path")
const assert = require("assert")
const test = require("node:test")
const os = require("os")
const { execFileSync } = require("child_process")

const kitDir = path.resolve(__dirname, "..", "..", "..")
const adapterDir = path.resolve(__dirname, "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(adapterDir, "dist", "kilo.json")
// Regenerate dist/ from MANIFEST first: it is gitignored and may be stale.
execFileSync(process.execPath, [path.join(adapterDir, "generate.js")])
const text = fs.readFileSync(outPath, "utf8")
const out = JSON.parse(text)
const native = JSON.parse(fs.readFileSync(path.join(adapterDir, "dist", ".kilo", "kilo.json"), "utf8"))

test("review and native configs parse as JSON with the Kilo schema", () => {
  assert.ok(out && typeof out === "object")
  assert.strictEqual(out.$schema, "https://app.kilo.ai/config.json")
  assert.strictEqual(native.$schema, "https://app.kilo.ai/config.json")
  assert.strictEqual(native.instructions[0], ".kilo/rules/istarkit.md")
})

test("no model id is baked into the adapter output", () => {
  for (const id of [...manifest.models.alive, ...manifest.models.dead]) {
    assert.ok(!text.includes(id), `model ${id} present`)
  }
  assert.ok(!("model" in native))
})

test("instructions are real file paths, not placeholder strings", () => {
  for (const entry of native.instructions) {
    assert.strictEqual(typeof entry, "string")
    assert.ok(!entry.includes("{file:") && !entry.includes("{env:"))
  }
  const rule = fs.readFileSync(path.join(adapterDir, "dist", ".kilo", "rules", "istarkit.md"), "utf8")
  for (const instruction of manifest.instructions) assert.ok(rule.includes(instruction), `instruction ${instruction} missing`)
})

test("permission is a tool map with deny patterns after the catch-all", () => {
  assert.ok(!("base" in native.permission) && !("deny" in native.permission))
  for (const rule of manifest.permissions.deny) {
    const rules = native.permission[rule.action]
    assert.ok(rules, `no permission group for ${rule.action}`)
    assert.strictEqual(Object.keys(rules)[0], "*", "catch-all must come first")
    assert.strictEqual(rules[rule.resource], "deny")
  }
  assert.strictEqual(native.permission["*"], manifest.permissions.base)
})

test("mcp servers use the OpenCode-family shapes and desired enablement", () => {
  for (const [name, server] of Object.entries(native.mcp)) {
    assert.ok(server.type === "local" || server.type === "remote", `${name}: missing type`)
    assert.strictEqual(typeof server.enabled, "boolean", `${name}: enabled missing`)
    assert.ok(!("token" in server), `${name}: invented token field`)
    if (server.type === "local") assert.ok(Array.isArray(server.command) && server.command.length)
    else assert.ok(server.url)
    if (manifest.mcp.always_on.includes(name)) assert.strictEqual(server.enabled, true, `${name} should be on`)
    if (manifest.mcp.configured_off.includes(name)) assert.strictEqual(server.enabled, false, `${name} should be off`)
  }
})

test("skills paths point at the manifest hub and agent flags are documented fields", () => {
  assert.deepStrictEqual(native.skills.paths, [manifest.skills.sources.hub])
  for (const id of manifest.agents.hidden) assert.deepStrictEqual(native.agent[id], { hidden: true })
  for (const id of manifest.agents.disabled) assert.deepStrictEqual(native.agent[id], { disable: true })
})

test("generation creates no live .kilo/ in the working directory", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-kilo-"))
  try {
    const adapter = path.join(tmp, "kit", "adapters", "kilo")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(path.join(adapterDir, "generate.js"), path.join(adapter, "generate.js"))
    fs.writeFileSync(path.join(tmp, "kit", "MANIFEST.json"), JSON.stringify(manifest))
    execFileSync(process.execPath, [path.join(adapter, "generate.js")], { cwd: tmp })
    assert.ok(!fs.existsSync(path.join(tmp, ".kilo")), "live .kilo/ was created")
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
})

test("artifacts are written atomically (no .tmp left behind)", () => {
  const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) =>
    entry.isDirectory() ? walk(path.join(dir, entry.name)) : [entry.name])
  assert.ok(!walk(path.join(adapterDir, "dist")).some((name) => name.endsWith(".tmp")))
})

test("no literal credential patterns", () => {
  assert.ok(!/Bearer\s+(?!\{)/.test(text))
  assert.ok(!/sk-[A-Za-z0-9]{16,}/.test(text))
  assert.ok(!/BEGIN [A-Z ]*PRIVATE KEY/.test(text))
})
