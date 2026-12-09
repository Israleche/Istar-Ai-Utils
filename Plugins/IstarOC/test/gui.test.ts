import assert from "node:assert/strict"
import { test } from "node:test"
import { fileURLToPath } from "node:url"
import { runInNewContext } from "node:vm"
import { build } from "vite"

test("GUI registers /memory and its panel without memory pills or bottom status", async () => {
  const result = await build({ configFile: fileURLToPath(new URL("../vite.config.ts", import.meta.url)), build: { write: false }, logLevel: "silent" })
  const output = Array.isArray(result) ? result[0] : result
  assert.ok("output" in output)
  const chunk = output.output.find((item) => item.type === "chunk")
  assert.ok(chunk && chunk.type === "chunk")
  const code = chunk.code
  const commandToken = {}
  const panelToken = {}
  const composerToken = {}
  const slotToken = {}
  const modules: Record<string, unknown> = {
    "solid-js/web": { template: () => () => ({}) },
    "solid-js": {},
    "@opencode/plugin/gui": { Command: commandToken, Panel: panelToken, ComposerPill: composerToken, Slot: slotToken, Plugin: { define: (value: unknown) => value } },
    "@opencode/plugin/rpc": { Rpc: { define: (value: unknown) => value } },
  }
  const exports: { default?: { setup: (ctx: unknown) => void } } = {}
  runInNewContext(code, { exports, require: (name: string) => {
    assert.ok(name in modules, `unexpected module ${name}`)
    return modules[name]
  } })
  const registrations: Array<{ token: unknown; value: unknown }> = []
  const session = {}
  const opened: unknown[][] = []
  exports.default!.setup({
    id: "istaroc",
    t: (key: string) => key,
    sessions: { current: () => session },
    layout: { open: (...args: unknown[]) => opened.push(args) },
    add: (token: unknown, value: unknown) => registrations.push({ token, value }),
  })
  assert.deepEqual(registrations.map(({ token }) => token), [commandToken, panelToken])
  const command = (registrations[0].value as () => { slash: { name: string }; run: () => void })()
  assert.equal(command.slash.name, "memory")
  command.run()
  assert.deepEqual(opened, [["istaroc:memory", session]])
  const panel = registrations[1].value as { id: string; list: (input: { open: string[] }) => Array<{ id: string }>; render: unknown }
  assert.equal(panel.id, "memory")
  assert.equal(panel.list({ open: [] }).length, 0)
  assert.equal(panel.list({ open: ["other:memory"] }).length, 0)
  assert.equal(panel.list({ open: ["istaroc:memory"] })[0].id, "memory")
  assert.equal(typeof panel.render, "function")
})
