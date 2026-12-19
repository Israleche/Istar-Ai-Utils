import { homedir } from "node:os"
import { join } from "node:path"
import { closeSync, fstatSync, openSync, readFileSync } from "node:fs"

/**
 * Local activity status published by the IstarSurf MCP server.
 *
 * The file is a status hint, not an authorization channel: any local process
 * can write it. It never carries typed text, screenshots or credentials.
 */
export interface ControlStatus {
  server: string
  state: "active" | "completed" | "failed" | "idle" | "unknown"
  action: string | null
  operation: string | null
  hwnd: number | null
  title: string | null
  updated_at: number | null
  pid: number | null
  /** Age of the status in seconds, or null when it is unknown. */
  age_seconds: number | null
  /** True when the status is too old to describe current activity. */
  stale: boolean
}

const MAX_BYTES = 64 * 1024
const STALE_AFTER_SECONDS = 120

const STATES = ["active", "completed", "failed", "idle"] as const
type KnownState = (typeof STATES)[number]

function isKnownState(value: unknown): value is KnownState {
  return typeof value === "string" && (STATES as readonly string[]).includes(value)
}

function finiteNumber(value: unknown): number | null {
  return typeof value === "number" && Number.isFinite(value) ? value : null
}

function positiveInteger(value: unknown): number | null {
  return typeof value === "number" && Number.isInteger(value) && value > 0 ? value : null
}

// C0/C1 controls (including ESC) and bidirectional controls: the status file
// is a hint any local process can write, so its text must never be able to
// steer a terminal or disguise what it says. Caps mirror what the publisher
// (bridge.py) writes: title 200, the allowlisted names well under 32.
const CONTROL_CHARS = /[\u0000-\u001F\u007F-\u009F\u202A-\u202E\u2066-\u2069\u200E\u200F\u2028\u2029]/g

function cleanText(value: unknown, limit: number): string | null {
  if (typeof value !== "string") return null
  const cleaned = value.replace(CONTROL_CHARS, "").replace(/\s+/g, " ").trim().slice(0, limit)
  return cleaned || null
}

const STATUS_ENV = "ISTAR_SURF_STATUS_PATH"
const LEGACY_STATUS_ENV = "ISTAR_CONTROL_STATUS_PATH"
const STATUS_DIR = "istar-surf"

export function statusPath(): string {
  // The current override wins; the pre-rename name stays honoured as a fallback.
  const override = process.env[STATUS_ENV] || process.env[LEGACY_STATUS_ENV]
  if (override) return override
  const base = process.env.XDG_DATA_HOME
  const root = base ? base : join(homedir(), ".local", "share")
  return join(root, "opencode", STATUS_DIR, "status.json")
}

function idleStatus(): ControlStatus {
  return {
    server: "Istar-Control",
    state: "idle",
    action: null,
    operation: null,
    hwnd: null,
    title: null,
    updated_at: null,
    pid: null,
    age_seconds: null,
    stale: true,
  }
}

/**
 * Read the status file once, bounded: the path is resolved a single time, only
 * a regular file smaller than MAX_BYTES is read, and the descriptor is always
 * closed. Any failure reads as "no status".
 */
function readStatusFile(path: string): string | null {
  let fd: number
  try {
    fd = openSync(path, "r")
  } catch {
    return null
  }
  try {
    const info = fstatSync(fd)
    if (!info.isFile() || info.size > MAX_BYTES) return null
    return readFileSync(fd, "utf8")
  } catch {
    return null
  } finally {
    try {
      closeSync(fd)
    } catch {
      // Closing a hint file must never escape as an error.
    }
  }
}

/** Read the published status. Missing, unreadable or malformed files are idle. */
export function readStatus(now: number = Date.now() / 1000): ControlStatus {
  const raw = readStatusFile(statusPath())
  if (raw === null) return idleStatus()
  let parsed: unknown
  try {
    parsed = JSON.parse(raw)
  } catch {
    return idleStatus()
  }
  if (typeof parsed !== "object" || parsed === null) return idleStatus()
  const data = parsed as Record<string, unknown>
  const timestamp = finiteNumber(data.updated_at)
  const updated = timestamp !== null && timestamp >= 0 ? timestamp : null
  const age = updated === null ? null : Math.max(0, now - updated)
  return {
    server: cleanText(data.server, 64) ?? "Istar-Control",
    state: isKnownState(data.state) ? data.state : "unknown",
    action: cleanText(data.action, 32),
    operation: cleanText(data.operation, 32),
    hwnd: positiveInteger(data.hwnd),
    title: cleanText(data.title, 200),
    updated_at: updated,
    pid: positiveInteger(data.pid),
    age_seconds: age,
    stale: age === null || age > STALE_AFTER_SECONDS,
  }
}

/**
 * Narrow an untrusted value (an RPC result decoded from JSON Schema, which
 * types as `unknown`) to a ControlStatus without trusting a cast.
 */
export function isSurfStatus(value: unknown): value is ControlStatus {
  if (typeof value !== "object" || value === null) return false
  const data = value as Record<string, unknown>
  return (
    typeof data.server === "string" &&
    (isKnownState(data.state) || data.state === "unknown") &&
    (data.action === null || typeof data.action === "string") &&
    (data.operation === null || typeof data.operation === "string") &&
    (data.hwnd === null || typeof data.hwnd === "number") &&
    (data.title === null || typeof data.title === "string") &&
    (data.updated_at === null || typeof data.updated_at === "number") &&
    (data.pid === null || typeof data.pid === "number") &&
    (data.age_seconds === null || typeof data.age_seconds === "number") &&
    typeof data.stale === "boolean"
  )
}

/** One-line summary for a status bar. */
export function describe(status: ControlStatus): string {
  if (status.stale) return "Istar-Control: idle"
  const target = status.title ? ` ${status.title}` : status.hwnd ? ` hwnd ${status.hwnd}` : ""
  const action = status.operation ? `${status.action}/${status.operation}` : status.action
  return `Istar-Control: ${status.state} ${action ?? "control"}${target}`
}
