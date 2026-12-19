const fs = require("fs")
const path = require("path")
const assert = require("assert")
const test = require("node:test")
const os = require("os")
const { execFileSync } = require("child_process")

const kitDir = path.resolve(__dirname, "..", "..", "..")
const adapterDir = path.resolve(__dirname, "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(adapterDir, "dist", "claude-code.json")
// Regenerate dist/ from MANIFEST first: it is gitignored and may be stale.
execFileSync(process.execPath, [path.join(adapterDir, "generate.js")])
const text = fs.readFileSync(outPath, "utf8")
const out = JSON.parse(text)
const read = (...parts) => fs.readFileSync(path.join(adapterDir, "dist", ...parts), "utf8")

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

test("native settings.json only carries valid permission rules", () => {
  const settings = JSON.parse(read(".claude", "settings.json"))
  assert.deepStrictEqual(Object.keys(settings), ["permissions"])
  assert.deepStrictEqual(Object.keys(settings.permissions), ["deny"])
  assert.strictEqual(settings.permissions.deny.length, manifest.permissions.deny.length)
  for (const rule of settings.permissions.deny) assert.match(rule, /^[A-Z][A-Za-z]*\(.+\)$/)
  assert.ok(!JSON.stringify(settings).includes('"*"'), "wildcard allow/deny rule is not a valid Claude rule")
  assert.ok(!("model" in settings), "OpenCode model id must not be written to native settings")
})

test("native .mcp.json declares a type for every remote server", () => {
  const mcp = JSON.parse(read(".mcp.json"))
  assert.deepStrictEqual(Object.keys(mcp), ["mcpServers"])
  for (const name of manifest.mcp.always_on) assert.ok(mcp.mcpServers[name], `always-on server ${name} missing`)
  for (const [name, server] of Object.entries(mcp.mcpServers)) {
    if (server.url) assert.strictEqual(server.type, "http", `${name} has a url without type`)
    else assert.ok(server.command, `${name} has neither url nor command`)
    assert.ok(!/(?<!\$)\{env:/.test(JSON.stringify(server)), `${name} keeps an unresolved {env:} placeholder`)
    assert.ok(!/\{file:/.test(JSON.stringify(server)), `${name} keeps a {file:} placeholder`)
  }
})

test("native agent files use only documented frontmatter", () => {
  for (const id of manifest.agents.ids) {
    const body = read(".claude", "agents", `${id}.md`)
    const match = /^---\r?\n([\s\S]*?)\r?\n---\r?\n/.exec(body)
    assert.ok(match, `agent ${id} has no frontmatter`)
    const keys = match[1].split(/\r?\n/).map((line) => line.split(":")[0])
    assert.deepStrictEqual(keys, ["name", "description"], `agent ${id} has unexpected frontmatter fields`)
  }
})

test("native rules file lists the manifest instructions", () => {
  const rules = read(".claude", "rules", "istarkit.md")
  for (const instruction of manifest.instructions) assert.ok(rules.includes(instruction), `instruction ${instruction} missing`)
})

test("generation creates no live .claude/ or .mcp.json in the working directory", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-claude-"))
  try {
    const adapter = path.join(tmp, "kit", "adapters", "claude-code")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(path.join(adapterDir, "generate.js"), path.join(adapter, "generate.js"))
    fs.writeFileSync(path.join(tmp, "kit", "MANIFEST.json"), JSON.stringify(manifest))
    execFileSync(process.execPath, [path.join(adapter, "generate.js")], { cwd: tmp })
    assert.ok(!fs.existsSync(path.join(tmp, ".claude")), "live .claude/ was created")
    assert.ok(!fs.existsSync(path.join(tmp, ".mcp.json")), "live .mcp.json was created")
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
