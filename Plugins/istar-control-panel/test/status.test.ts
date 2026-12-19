import assert from "node:assert/strict"
import { mkdtempSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { test } from "node:test"

import { describe, isControlStatus, readStatus, statusPath } from "../src/status.ts"

const STATUS_ENV = "ISTAR_CONTROL_STATUS_PATH"
const XDG_ENV = "XDG_DATA_HOME"

/** Set an env var for one test and restore whatever was there before. */
function withEnv(name: string, value: string | undefined): () => void {
  const previous = process.env[name]
  if (value === undefined) delete process.env[name]
  else process.env[name] = value
  return () => {
    if (previous === undefined) delete process.env[name]
    else process.env[name] = previous
  }
}

function withStatusFile(contents: string | null): () => void {
  const directory = mkdtempSync(join(tmpdir(), "istar-control-status-"))
  const path = join(directory, "status.json")
  const restoreEnv = withEnv(STATUS_ENV, path)
  if (contents !== null) writeFileSync(path, contents, "utf8")
  return () => {
    restoreEnv()
    rmSync(directory, { recursive: true, force: true })
  }
}

test("missing status file reads as idle", () => {
  const restore = withStatusFile(null)
  try {
    const status = readStatus()
    assert.equal(status.state, "idle")
    assert.equal(status.stale, true)
  } finally {
    restore()
  }
})

test("published status is read with an age", () => {
  const now = 1_000_000
  const restore = withStatusFile(
    JSON.stringify({
      server: "Istar-Control",
      state: "active",
      action: "click",
      operation: "click",
      hwnd: 42,
      title: "Istar SM63 (DEBUG)",
      pid: 7,
      updated_at: now - 5,
    }),
  )
  try {
    const status = readStatus(now)
    assert.equal(status.state, "active")
    assert.equal(status.hwnd, 42)
    assert.equal(status.pid, 7)
    assert.equal(status.title, "Istar SM63 (DEBUG)")
    assert.equal(status.stale, false)
    assert.equal(status.age_seconds, 5)
  } finally {
    restore()
  }
})

test("malformed json reads as idle", () => {
  const restore = withStatusFile("{not json")
  try {
    assert.equal(readStatus().state, "idle")
  } finally {
    restore()
  }
})

test("old status is reported as stale", () => {
  const restore = withStatusFile(
    JSON.stringify({ server: "Istar-Control", state: "active", updated_at: 1 }),
  )
  try {
    const status = readStatus(100_000)
    assert.equal(status.stale, true)
  } finally {
    restore()
  }
})

test("non-finite timestamp is stale, never fresh", () => {
  // JSON.parse turns 1e999 into Infinity, which must not read as "just now".
  const restore = withStatusFile('{"state":"active","updated_at":1e999}')
  try {
    const status = readStatus(1_000_000)
    assert.equal(status.updated_at, null)
    assert.equal(status.age_seconds, null)
    assert.equal(status.stale, true)
  } finally {
    restore()
  }
})

test("negative timestamp is stale", () => {
  const restore = withStatusFile(JSON.stringify({ state: "active", updated_at: -5 }))
  try {
    const status = readStatus(1_000_000)
    assert.equal(status.updated_at, null)
    assert.equal(status.stale, true)
  } finally {
    restore()
  }
})

test("non-integer or non-positive handles are rejected", () => {
  const restore = withStatusFile(
    JSON.stringify({ state: "active", hwnd: 42.5, pid: -7, updated_at: 1 }),
  )
  try {
    const status = readStatus(1_000_000)
    assert.equal(status.hwnd, null)
    assert.equal(status.pid, null)
  } finally {
    restore()
  }
})

test("unknown state is reported as unknown", () => {
  const restore = withStatusFile(JSON.stringify({ state: "hacked", updated_at: 1 }))
  try {
    assert.equal(readStatus(1_000_000).state, "unknown")
  } finally {
    restore()
  }
})

test("oversized status file reads as idle", () => {
  // Just over the plugin's 64 KiB read cap, but valid JSON otherwise.
  const restore = withStatusFile(
    JSON.stringify({ state: "active", updated_at: 1_000_000, pad: "x".repeat(64 * 1024) }),
  )
  try {
    assert.equal(readStatus(1_000_000).state, "idle")
  } finally {
    restore()
  }
})

test("describe returns a short summary", () => {
  const restore = withStatusFile(
    JSON.stringify({
      server: "Istar-Control",
      state: "completed",
      action: "key",
      title: "Istar SM63 (DEBUG)",
      updated_at: Date.now() / 1000,
    }),
  )
  try {
    const text = describe(readStatus())
    assert.match(text, /Istar-Control: completed key/)
    assert.match(text, /Istar SM63 \(DEBUG\)/)
  } finally {
    restore()
  }
})

test("describe shows stale status as idle", () => {
  const restore = withStatusFile(JSON.stringify({ state: "active", updated_at: 1 }))
  try {
    assert.equal(describe(readStatus(100_000)), "Istar-Control: idle")
  } finally {
    restore()
  }
})

test("crafted status text is sanitized and capped on read", () => {
  const now = 1_000_000
  const restore = withStatusFile(
    JSON.stringify({
      server: "Istar-Control\u001b[31m",
      state: "active",
      action: "cli\u0007ck",
      operation: "click\n  now",
      title: "A\u001bB\u202e" + "y".repeat(250) + "\u200f  spaced",
      pid: 7,
      updated_at: now - 5,
    }),
  )
  try {
    const status = readStatus(now)
    assert.equal(status.title?.length, 200)
    assert.ok(status.title?.startsWith("AB"))
    assert.ok(!/[\u0000-\u001F\u007F-\u009F\u202A-\u202E\u2066-\u2069\u200E\u200F]/.test(status.title ?? ""), "title kept a control/bidi character")
    assert.ok(!status.title?.includes("  "))
    assert.equal(status.action, "click")
    assert.equal(status.operation, "click now")
    assert.ok(!status.server.includes("\u001b"))
    assert.ok(!/[\u0000-\u001F\u007F-\u009F\u202A-\u202E\u2066-\u2069\u200E\u200F]/.test(describe(status)), "describe() kept a control/bidi character")
  } finally {
    restore()
  }
})

test("isControlStatus accepts a real status and rejects malformed values", () => {
  const restore = withStatusFile(JSON.stringify({ state: "active", updated_at: 1 }))
  try {
    assert.equal(isControlStatus(readStatus(1_000_000)), true)
  } finally {
    restore()
  }
  assert.equal(isControlStatus(null), false)
  assert.equal(isControlStatus({}), false)
  assert.equal(isControlStatus({ ...readStatus(), state: "hacked" }), false)
  assert.equal(isControlStatus({ ...readStatus(), stale: "yes" }), false)
})

test("status path honours the environment override", () => {
  const restore = withStatusFile(null)
  try {
    assert.equal(statusPath(), process.env[STATUS_ENV])
  } finally {
    restore()
  }
})

test("status path falls back to XDG_DATA_HOME", () => {
  const restoreOverride = withEnv(STATUS_ENV, undefined)
  const restoreXdg = withEnv(XDG_ENV, join(tmpdir(), "istar-control-xdg"))
  try {
    assert.equal(
      statusPath(),
      join(tmpdir(), "istar-control-xdg", "opencode", "istar-control", "status.json"),
    )
  } finally {
    restoreXdg()
    restoreOverride()
  }
})
