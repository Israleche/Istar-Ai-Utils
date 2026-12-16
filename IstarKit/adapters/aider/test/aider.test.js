const fs = require("fs")
const path = require("path")
const assert = require("assert")
const test = require("node:test")
const os = require("os")
const { execFileSync } = require("child_process")

const kitDir = path.resolve(__dirname, "..", "..", "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(path.resolve(__dirname, ".."), "dist", "aider.json")
// Regenerate dist/ from MANIFEST first: it is gitignored and may be stale.
execFileSync(process.execPath, [path.join(path.resolve(__dirname, ".."), "generate.js")])
const text = fs.readFileSync(outPath, "utf8")
const out = JSON.parse(text)

test("generated output parses as JSON", () => {
  assert.ok(out && typeof out === "object")
  assert.strictEqual(out.model, manifest.models.default)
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

test("native .aider.conf.yml uses portable models and does not override environment", () => {
  const text = fs.readFileSync(path.join(path.resolve(__dirname, ".."), "dist", ".aider.conf.yml"), "utf8")
  assert.ok(text.includes("model: openrouter/openai/o3-mini"))
  assert.ok(text.includes("weak-model: openrouter/openai/o3-mini"))
  assert.ok(!text.includes(`model: ${manifest.models.default}`))
  assert.ok(!text.includes("set-env:"))
  assert.ok(!text.includes("mcpServers"))
})

test("generation does not overwrite a live Aider config", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-aider-"))
  try {
    const adapter = path.join(tmp, "kit", "adapters", "aider")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(path.join(__dirname, "..", "generate.js"), path.join(adapter, "generate.js"))
    fs.writeFileSync(path.join(tmp, "kit", "MANIFEST.json"), JSON.stringify(manifest))
    const live = path.join(tmp, ".aider.conf.yml")
    fs.writeFileSync(live, "model: existing\n")
    execFileSync(process.execPath, [path.join(adapter, "generate.js")], { cwd: tmp })
    assert.strictEqual(fs.readFileSync(live, "utf8"), "model: existing\n")
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
})

test("no literal credential patterns", () => {
  assert.ok(!/Bearer\s+(?!\{)/.test(text))
  assert.ok(!/sk-[A-Za-z0-9]{16,}/.test(text))
  assert.ok(!/BEGIN [A-Z ]*PRIVATE KEY/.test(text))
})
