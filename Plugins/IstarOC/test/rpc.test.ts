import assert from "node:assert/strict"
import { test } from "node:test"
import plugin from "../src/index.ts"

type Handler = (input: { topic: string; reason?: string }) => Promise<{ text: string }>

test("RPC writes honor the disabled option and reject traversal", async () => {
  for (const disabled of [true, false]) {
    let handlers: Record<string, Handler> = {}
    const context = {
      options: { memoryWritesEnabled: !disabled },
      rpc: { register: async (_definition: unknown, registered: Record<string, Handler>) => {
        handlers = registered
        return { dispose: () => undefined }
      } },
      tool: { transform: async (fn: (editor: unknown) => void) => fn({ namespace: () => undefined, add: () => undefined }) },
    }
    await plugin.setup!(context as unknown as Parameters<NonNullable<typeof plugin.setup>>[0])
    const promote = await handlers.promote({ topic: "../outside", reason: "a sufficiently long reason" })
    const discard = await handlers.discard({ topic: "../outside" })
    const expected = disabled ? /writes disabled/ : /topic must/
    assert.match(promote.text, expected)
    assert.match(discard.text, expected)
  }
})

test("RPC and tool promotion reject the same unsafe reason", async () => {
  let handlers: Record<string, Handler> = {}
  const tools = new Map<string, (input: unknown) => Promise<unknown>>()
  const context = {
    options: {},
    rpc: { register: async (_definition: unknown, registered: Record<string, Handler>) => {
      handlers = registered
      return { dispose: () => undefined }
    } },
    tool: { transform: async (fn: (editor: unknown) => void) => fn({
      namespace: () => undefined,
      add: (tool: { name: string; execute: (input: unknown) => Promise<unknown> }) => tools.set(tool.name, tool.execute),
    }) },
  }
  await plugin.setup!(context as unknown as Parameters<NonNullable<typeof plugin.setup>>[0])
  const input = { topic: "example", reason: "stable reason\n- injected" }
  assert.match((await handlers.promote(input)).text, /control/)
  assert.match(JSON.stringify(await tools.get("promote")!(input)), /control/)
})
