const fs = require("fs")
const path = require("path")
const assert = require("assert")
const test = require("node:test")
const os = require("os")
const { execFileSync } = require("child_process")

const kitDir = path.resolve(__dirname, "..", "..", "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(path.resolve(__dirname, ".."), "dist", "cursor.json")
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

test("native Cursor artifacts declare transports, rules and agents", () => {
  const root = path.join(path.resolve(__dirname, ".."), "dist", ".cursor")
  const native = JSON.parse(fs.readFileSync(path.join(root, "mcp.json"), "utf8"))
  assert.deepStrictEqual(Object.keys(native), ["mcpServers"])
  for (const server of Object.values(native.mcpServers)) {
    assert.ok(server.type === "stdio" || server.type === "http")
    assert.ok(server.command || server.url)
    assert.ok(!/(?<!\$)\{env:/.test(JSON.stringify(server)))
  }
  assert.ok(fs.readFileSync(path.join(root, "rules", "istarkit.mdc"), "utf8").includes("alwaysApply: true"))
  assert.ok(!fs.readFileSync(path.join(root, "rules", "istarkit.mdc"), "utf8").includes("globs: **/*"))
  assert.ok(fs.existsSync(path.join(root, "agents", `${manifest.agents.ids[0]}.md`)))
})

test("generation preserves live config and interpolates header and environment values", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-cursor-"))
  try {
    const adapter = path.join(tmp, "kit", "adapters", "cursor")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(path.join(__dirname, "..", "generate.js"), path.join(adapter, "generate.js"))
    const fixture = structuredClone(manifest)
    fixture.mcp.runtime = {
      remote: { url: "https://example.test/mcp", headers: { Authorization: "Bearer {env:TEST_TOKEN}" } },
      local: { command: ["node", "server.js"], env: { API_KEY: "{env:TEST_KEY}" } },
    }
    fs.writeFileSync(path.join(tmp, "kit", "MANIFEST.json"), JSON.stringify(fixture))
    const live = path.join(tmp, ".cursor", "mcp.json")
    fs.mkdirSync(path.dirname(live))
    fs.writeFileSync(live, "user config")
    execFileSync(process.execPath, [path.join(adapter, "generate.js")], { cwd: tmp })
    assert.strictEqual(fs.readFileSync(live, "utf8"), "user config")
    const native = JSON.parse(fs.readFileSync(path.join(adapter, "dist", ".cursor", "mcp.json"), "utf8"))
    assert.strictEqual(native.mcpServers.remote.headers.Authorization, "Bearer ${env:TEST_TOKEN}")
    assert.strictEqual(native.mcpServers.local.env.API_KEY, "${env:TEST_KEY}")
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
})

test("no literal credential patterns", () => {
  assert.ok(!/Bearer\s+(?!\{)/.test(text))
  assert.ok(!/sk-[A-Za-z0-9]{16,}/.test(text))
  assert.ok(!/BEGIN [A-Z ]*PRIVATE KEY/.test(text))
})
