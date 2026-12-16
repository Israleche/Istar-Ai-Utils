const fs = require("fs")
const path = require("path")
const assert = require("assert")
const test = require("node:test")
const { execFileSync } = require("child_process")

const kitDir = path.resolve(__dirname, "..", "..", "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(path.resolve(__dirname, ".."), "dist", "codex.json")
// Regenerate dist/ from MANIFEST first: it is gitignored and may be stale.
execFileSync(process.execPath, [path.join(path.resolve(__dirname, ".."), "generate.js")])
const text = fs.readFileSync(outPath, "utf8")
const plan = JSON.parse(text)

test("plan parses and names the real Codex targets", () => {
  assert.ok(plan && typeof plan === "object")
  assert.match(plan.targets.instructions, /\.codex\/AGENTS\.md$/)
  assert.match(plan.targets.agents, /\.codex\/agents\//)
  assert.match(plan.targets.skills, /\.agents\/skills\//)
  assert.match(plan.targets.config, /\.codex\/config\.toml$/)
})

test("plan is not a Codex config file", () => {
  assert.match(plan.$comment, /install plan/)
  for (const key of ["mcp_servers", "instruction_files", "agent_settings", "permissions"]) {
    assert.ok(!(key in plan), `stale config key ${key} present`)
  }
})

test("no dead model ids or OpenCode-only model keys", () => {
  for (const id of manifest.models.dead) assert.ok(!text.includes(id), `dead model ${id} present`)
  assert.ok(!text.includes(manifest.models.default), "OpenCode default model leaked into plan")
})

test("all manifest agent ids and hidden flags match the manifest", () => {
  assert.deepStrictEqual(plan.agents.ids, manifest.agents.ids)
  assert.deepStrictEqual(plan.agents.hidden, manifest.agents.hidden)
})

test("curated skills and all 17 MCP servers are present", () => {
  assert.deepStrictEqual(plan.skills, manifest.skills.curated)
  assert.deepStrictEqual(plan.mcp.always_on, manifest.mcp.always_on)
  assert.deepStrictEqual(plan.mcp.configured_off, manifest.mcp.configured_off)
})

test("no literal credentials or machine paths", () => {
  assert.ok(!/Bearer\s+(?!\{)/.test(text))
  assert.ok(!/sk-[A-Za-z0-9]{16,}/.test(text))
  assert.ok(!/BEGIN [A-Z ]*PRIVATE KEY/.test(text))
  assert.ok(!/[A-Z]:[\\/]/.test(text), "absolute machine path present")
})
