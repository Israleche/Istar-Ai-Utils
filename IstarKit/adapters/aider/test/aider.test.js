const fs = require("fs")
const path = require("path")
const assert = require("assert")
const test = require("node:test")
const os = require("os")
const { execFileSync } = require("child_process")

const kitDir = path.resolve(__dirname, "..", "..", "..")
const adapterDir = path.resolve(__dirname, "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(adapterDir, "dist", "aider.json")
// Regenerate dist/ from MANIFEST first: it is gitignored and may be stale.
execFileSync(process.execPath, [path.join(adapterDir, "generate.js")])
const text = fs.readFileSync(outPath, "utf8")
const out = JSON.parse(text)
const nativeText = () => fs.readFileSync(path.join(adapterDir, "dist", ".aider.conf.yml"), "utf8")

test("generated output parses as JSON", () => {
  assert.ok(out && typeof out === "object")
  assert.ok(out.models && out.models.default === manifest.models.default)
})

test("no model id is committed or rendered without an explicit choice", () => {
  // The adapter ships no hardcoded model id: neither the manifest default
  // (an OpenCode-only id) nor any LiteLLM id appears in the native YAML.
  assert.ok(!("model" in out), "review artifact must not bake a model id")
  assert.ok(!nativeText().includes(manifest.models.default))
  assert.ok(!/^model:/m.test(nativeText()))
  assert.ok(!/^weak-model:/m.test(nativeText()))
})

test("an explicit --model is rendered into the native YAML", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-aider-model-"))
  try {
    const adapter = path.join(tmp, "kit", "adapters", "aider")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(path.join(adapterDir, "generate.js"), path.join(adapter, "generate.js"))
    fs.writeFileSync(path.join(tmp, "kit", "MANIFEST.json"), JSON.stringify(manifest))
    execFileSync(process.execPath, [path.join(adapter, "generate.js"), "--model", "openrouter/example/model"], { cwd: tmp })
    const yaml = fs.readFileSync(path.join(adapter, "dist", ".aider.conf.yml"), "utf8")
    assert.match(yaml, /^model: "openrouter\/example\/model"$/m)
    assert.match(yaml, /^weak-model: "openrouter\/example\/model"$/m)
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
})

test("no dead model ids appear", () => {
  for (const id of manifest.models.dead) assert.ok(!text.includes(id), `dead model ${id} present`)
})

test("all manifest agent ids are present", () => {
  assert.strictEqual(out.agents.length, manifest.agents.ids.length)
  for (const id of manifest.agents.ids) assert.ok(out.agents.some((a) => a.id === id), `agent ${id} missing`)
})

test("curated skills are present", () => {
  for (const id of manifest.skills.curated) assert.ok(out.skills.some((s) => s.id === id), `skill ${id} missing`)
})

test("native .aider.conf.yml reads the manifest instructions and never overrides environment", () => {
  const text = nativeText()
  for (const instruction of manifest.instructions) assert.ok(text.includes(JSON.stringify(instruction)), `read entry ${instruction} missing`)
  assert.ok(!text.includes("set-env:"))
  assert.ok(!text.includes("mcpServers"))
})

test("generation does not overwrite a live Aider config", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-aider-"))
  try {
    const adapter = path.join(tmp, "kit", "adapters", "aider")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(path.join(adapterDir, "generate.js"), path.join(adapter, "generate.js"))
    fs.writeFileSync(path.join(tmp, "kit", "MANIFEST.json"), JSON.stringify(manifest))
    const live = path.join(tmp, ".aider.conf.yml")
    fs.writeFileSync(live, "model: existing\n")
    execFileSync(process.execPath, [path.join(adapter, "generate.js")], { cwd: tmp })
    assert.strictEqual(fs.readFileSync(live, "utf8"), "model: existing\n")
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
})

test("artifacts are written atomically (no .tmp left behind)", () => {
  assert.ok(!fs.existsSync(outPath + ".tmp"))
  assert.ok(!fs.existsSync(path.join(adapterDir, "dist", ".aider.conf.yml.tmp")))
})

test("no literal credential patterns", () => {
  assert.ok(!/Bearer\s+(?!\{)/.test(text))
  assert.ok(!/sk-[A-Za-z0-9]{16,}/.test(text))
  assert.ok(!/BEGIN [A-Z ]*PRIVATE KEY/.test(text))
})
