const fs = require("fs")
const path = require("path")
const assert = require("assert")
const test = require("node:test")
const os = require("os")
const { execFileSync } = require("child_process")

const kitDir = path.resolve(__dirname, "..", "..", "..")
const adapterDir = path.resolve(__dirname, "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(adapterDir, "dist", "cursor.json")
// Regenerate dist/ from MANIFEST first: it is gitignored and may be stale.
execFileSync(process.execPath, [path.join(adapterDir, "generate.js")])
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

test("native Cursor artifacts declare transports, rules, agents and AGENTS.md", () => {
  const root = path.join(adapterDir, "dist", ".cursor")
  const native = JSON.parse(fs.readFileSync(path.join(root, "mcp.json"), "utf8"))
  assert.deepStrictEqual(Object.keys(native), ["mcpServers"])
  for (const [name, server] of Object.entries(native.mcpServers)) {
    if (server.command) assert.strictEqual(server.type, "stdio", `${name}: stdio needs an explicit type`)
    else {
      assert.ok(server.url, `${name}: remote entry needs a url`)
      assert.ok(!("type" in server), `${name}: docs show remote entries without a type field`)
    }
    assert.ok(!/(?<!\$)\{env:/.test(JSON.stringify(server)), `${name}: unresolved {env:} placeholder`)
  }
  const rule = fs.readFileSync(path.join(root, "rules", "istarkit.mdc"), "utf8")
  assert.ok(rule.includes("alwaysApply: true"))
  assert.ok(!rule.includes("globs: **/*"))
  const agent = fs.readFileSync(path.join(root, "agents", `${manifest.agents.ids[0]}.md`), "utf8")
  const frontmatter = /^---\r?\n([\s\S]*?)\r?\n---\r?\n/.exec(agent)
  assert.ok(frontmatter, "agent has no frontmatter")
  const keys = frontmatter[1].split(/\r?\n/).map((line) => line.split(":")[0])
  assert.deepStrictEqual(keys, ["name", "description", "model"], "only documented frontmatter fields")
  assert.ok(fs.existsSync(path.join(adapterDir, "dist", "AGENTS.md")))
})

test("generation preserves live config and interpolates header and environment values", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-cursor-"))
  try {
    const adapter = path.join(tmp, "kit", "adapters", "cursor")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(path.join(adapterDir, "generate.js"), path.join(adapter, "generate.js"))
    const fixture = structuredClone(manifest)
    fixture.mcp.always_on = ["remote", "local"]
    fixture.mcp.configured_off = []
    fixture.mcp.runtime = {
      remote: { type: "remote", url: "https://example.test/mcp", headers: { Authorization: "Bearer {env:TEST_TOKEN}" } },
      local: { type: "local", command: ["node", "server.js"], environment: { API_KEY: "{env:TEST_KEY}" } },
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
    assert.strictEqual(native.mcpServers.local.type, "stdio")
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
