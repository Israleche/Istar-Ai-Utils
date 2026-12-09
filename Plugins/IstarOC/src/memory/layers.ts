import { homedir } from "node:os"
import { resolve } from "node:path"
import { fileURLToPath } from "node:url"

export type Layer = "user" | "machine" | "project" | "session" | "task"

export type MemoryEntry = {
  layer: Layer
  name: string
  path: string
}

function envPath(name: string): string | undefined {
  const value = process.env[name]
  if (!value || !value.trim()) return undefined
  return value.trim().replace(/\\/g, "/").replace(/\/+$/, "")
}

// Resolve from the environment or the running install, never from a fixed
// machine path: the plugin may run from any checkout or from an npm install.
const HOME = homedir().replace(/\\/g, "/")
export const GLOBAL_MEMORY_DIR =
  envPath("ISTAROC_GLOBAL_MEMORY_DIR") ?? `${HOME}/.config/opencode/memory`
export const PROJECT_MEMORY_DIR =
  envPath("ISTAROC_PROJECT_MEMORY_DIR") ??
  fileURLToPath(new URL("../../../../IstarKit/memory", import.meta.url))
    .replace(/\\/g, "/")
    .replace(/\/+$/, "")
export const MEMORY_INDEX_PATH = `${PROJECT_MEMORY_DIR}/MEMORY.md`
export const INBOX_DIR = `${PROJECT_MEMORY_DIR}/inbox`
export const ARCHIVE_DIR = `${PROJECT_MEMORY_DIR}/archive`

export function normalizePath(value: string): string {
  return value.replace(/\\/g, "/")
}

// One canonical spelling for path comparisons; Windows paths are
// case-insensitive, so two spellings of the same file must compare equal.
export function pathKey(value: string): string {
  const absolute = normalizePath(resolve(value))
  return process.platform === "win32" ? absolute.toLowerCase() : absolute
}

export function listEntries(): MemoryEntry[] {
  return [
    { layer: "user", name: "user_preferences", path: `${GLOBAL_MEMORY_DIR}/user_preferences.md` },
    { layer: "machine", name: "machine_toolchain", path: `${GLOBAL_MEMORY_DIR}/machine_toolchain.md` },
    { layer: "project", name: "conventions", path: `${GLOBAL_MEMORY_DIR}/conventions.md` },
    { layer: "project", name: "decisions_log", path: `${GLOBAL_MEMORY_DIR}/decisions_log.md` },
    { layer: "project", name: "failures_log", path: `${GLOBAL_MEMORY_DIR}/failures_log.md` },
    { layer: "project", name: "istarkit", path: `${PROJECT_MEMORY_DIR}/istarkit.md` },
  ]
}

export function layerOf(path: string): Layer {
  const normalized = normalizePath(path)
  if (normalized.startsWith(GLOBAL_MEMORY_DIR) && normalized.endsWith("user_preferences.md")) return "user"
  return "project"
}

export function isWritableTopic(path: string): boolean {
  const normalized = normalizePath(path)
  return normalized.startsWith(`${PROJECT_MEMORY_DIR}/`) && normalized.endsWith(".md") && !normalized.endsWith("/MEMORY.md") && !normalized.includes("/inbox/") && !normalized.includes("/archive/")
}

export function isInboxTopic(path: string): boolean {
  const normalized = normalizePath(path)
  return normalized.startsWith(`${INBOX_DIR}/`) && normalized.endsWith(".md")
}
