const fs = require("fs")
const os = require("os")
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

// install.js tests run against a throwaway HOME/CODEX_HOME, never the real ~/.codex.
const installJs = path.join(path.resolve(__dirname, ".."), "install.js")

function tempHome() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "istar-codex-"))
}

function runInstall(home, args = []) {
  const codexHome = path.join(home, ".codex")
  execFileSync(process.execPath, [installJs, ...args], {
    env: { ...process.env, USERPROFILE: home, CODEX_HOME: codexHome, ISTAR_AGENTS_SRC: path.join(home, "agents") },
    stdio: "pipe",
  })
  return path.join(codexHome, "config.toml")
}

test("install preserves user config after a legacy managed block", () => {
  const home = tempHome()
  try {
    const codexHome = path.join(home, ".codex")
    fs.mkdirSync(codexHome, { recursive: true })
    const configFile = path.join(codexHome, "config.toml")
    fs.writeFileSync(configFile, [
      'model = "gpt-5"',
      "",
      "# ---- Istar setup (generated from IstarKit/MANIFEST.json) ----",
      "",
      "[mcp_servers.context7]",
      'command = "npx"',
      "enabled = true",
      "",
      "[user_settings]",
      'theme = "dark"',
      "",
    ].join("\n"))
    runInstall(home)
    const updated = fs.readFileSync(configFile, "utf8")
    assert.match(updated, /^model = "gpt-5"$/m)
    assert.match(updated, /^\[user_settings\]$/m)
    assert.match(updated, /^theme = "dark"$/m)
    assert.strictEqual(updated.match(/# ---- Istar setup/g).length, 1, "exactly one managed block")
    assert.match(updated, /# ---- end Istar setup ----/)
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})

test("install replaces only the region between start and end markers", () => {
  const home = tempHome()
  try {
    const codexHome = path.join(home, ".codex")
    fs.mkdirSync(codexHome, { recursive: true })
    const configFile = path.join(codexHome, "config.toml")
    fs.writeFileSync(configFile, [
      "[profile.work]",
      'approval_policy = "never"',
      "",
      "# ---- Istar setup (generated from IstarKit/MANIFEST.json) ----",
      "",
      "[mcp_servers.stale_server]",
      'command = "old"',
      "",
      "# ---- end Istar setup ----",
      "",
      "[user_settings]",
      "keep = true",
      "",
    ].join("\n"))
    runInstall(home)
    const updated = fs.readFileSync(configFile, "utf8")
    assert.match(updated, /^\[profile\.work\]$/m)
    assert.match(updated, /^\[user_settings\]$/m)
    assert.match(updated, /^keep = true$/m)
    assert.ok(!updated.includes("stale_server"), "old managed content replaced")
    assert.ok(updated.indexOf("[profile.work]") < updated.indexOf("# ---- Istar setup"))
    assert.ok(updated.indexOf("[user_settings]") > updated.indexOf("# ---- end Istar setup"))
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})

test("install creates config.toml when it is missing", () => {
  const home = tempHome()
  try {
    const configFile = runInstall(home)
    assert.ok(fs.existsSync(configFile))
    const text = fs.readFileSync(configFile, "utf8")
    assert.match(text, /# ---- Istar setup/)
    assert.match(text, /\[mcp_servers\.context7\]/)
    assert.ok(!fs.existsSync(configFile + ".bak"), "no backup when there was no original")
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})

test("install writes config.toml atomically with a .bak of the previous version", () => {
  const home = tempHome()
  try {
    const configFile = runInstall(home)
    const legacy = fs.readFileSync(configFile, "utf8").replace("# ---- end Istar setup ----\n", "")
    fs.writeFileSync(configFile, legacy)
    runInstall(home)
    assert.ok(!fs.existsSync(configFile + ".tmp"), ".tmp left behind")
    assert.strictEqual(fs.readFileSync(configFile + ".bak", "utf8"), legacy)
    assert.match(fs.readFileSync(configFile, "utf8"), /# ---- end Istar setup ----/)
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})

test("install --model survives a later install without --model", () => {
  const home = tempHome()
  try {
    const configFile = runInstall(home)                      // managed block already present
    runInstall(home, ["--model", "my-model"])                 // user picks a model
    assert.match(fs.readFileSync(configFile, "utf8"), /^model = "my-model"$/m)
    runInstall(home)                                          // later reinstall
    const config = fs.readFileSync(configFile, "utf8")
    assert.match(config, /^model = "my-model"$/m, "the user's model choice was dropped")
    // it must live OUTSIDE the managed region, or the next rewrite drops it again
    assert.ok(config.indexOf("model = ") < config.indexOf("# ---- Istar setup"))
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})

test("install hoists a model line trapped inside the managed block", () => {
  const home = tempHome()
  try {
    const configFile = runInstall(home)
    const config0 = fs.readFileSync(configFile, "utf8")
    // simulate a model line written INSIDE the managed region by an earlier installer
    const markerEnd = config0.indexOf("\n", config0.indexOf("# ---- Istar setup")) + 1
    fs.writeFileSync(configFile, config0.slice(0, markerEnd) + 'model = "trapped"\n' + config0.slice(markerEnd))
    runInstall(home)
    const config = fs.readFileSync(configFile, "utf8")
    assert.match(config, /^model = "trapped"$/m)
    assert.ok(config.indexOf("model = ") < config.indexOf("# ---- Istar setup"))
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})

test("install does not recreate the removed custom-prompts surface", () => {
  const home = tempHome()
  try {
    // A commands source exists, but ~/.codex/prompts was removed in Codex 0.118.0.
    fs.mkdirSync(path.join(home, "command"), { recursive: true })
    fs.writeFileSync(path.join(home, "command", "example.md"), "# example\n")
    runInstall(home)
    assert.ok(!fs.existsSync(path.join(home, ".codex", "prompts")), "deprecated prompts dir was created")
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})

test("install writes one args key per MCP table when command and args coexist", () => {
  const home = tempHome()
  try {
    const kit = path.join(home, "kit")
    const adapter = path.join(kit, "adapters", "codex")
    fs.mkdirSync(adapter, { recursive: true })
    fs.copyFileSync(installJs, path.join(adapter, "install.js"))
    fs.mkdirSync(path.join(adapter, "instructions"))
    fs.copyFileSync(
      path.join(path.resolve(__dirname, ".."), "instructions", "AGENTS.md"),
      path.join(adapter, "instructions", "AGENTS.md"),
    )
    const fixture = structuredClone(manifest)
    fixture.mcp.always_on = ["demo"]
    fixture.mcp.configured_off = []
    fixture.mcp.runtime = {
      demo: { type: "local", command: ["node", "server.js"], args: ["--port", "1"], environment: {}, disabled: false },
    }
    fs.writeFileSync(path.join(kit, "MANIFEST.json"), JSON.stringify(fixture))
    const codexHome = path.join(home, ".codex")
    execFileSync(process.execPath, [path.join(adapter, "install.js")], {
      env: { ...process.env, USERPROFILE: home, CODEX_HOME: codexHome, ISTAR_AGENTS_SRC: path.join(home, "agents") },
      stdio: "pipe",
    })
    const config = fs.readFileSync(path.join(codexHome, "config.toml"), "utf8")
    const block = config.slice(config.indexOf("[mcp_servers.demo]"), config.indexOf("# ---- end Istar setup"))
    assert.strictEqual(block.match(/^args = /gm).length, 1, "duplicate args key")
    assert.match(block, /^args = \["--port", "1"\]$/m, "def.args must win over the command tail")
    // no duplicate keys inside any managed table
    const tables = new Map()
    let table = "(root)"
    for (const line of config.split("\n")) {
      const header = /^\[([^\]]+)\]$/.exec(line.trim())
      if (header) { table = header[1]; tables.set(table, tables.get(table) || []) ; continue }
      const key = /^([A-Za-z0-9_]+)\s*=/.exec(line.trim())
      if (key) {
        const keys = tables.get(table) || []
        assert.ok(!keys.includes(key[1]), `duplicate key ${key[1]} in [${table}]`)
        keys.push(key[1])
        tables.set(table, keys)
      }
    }
  } finally {
    fs.rmSync(home, { recursive: true, force: true })
  }
})
