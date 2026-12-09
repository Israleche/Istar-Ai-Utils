import { appendFileSync, constants, copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, realpathSync, renameSync, rmdirSync, statSync, unlinkSync, writeFileSync } from "node:fs"
import { randomUUID } from "node:crypto"
import { dirname } from "node:path"
import { redactSecrets, scanLiteralSecrets } from "../secret-guard.ts"
import { assertTopic, validateCapture, validatePromote } from "./gates.ts"
import { ARCHIVE_DIR, GLOBAL_MEMORY_DIR, INBOX_DIR, layerOf, listEntries, MEMORY_INDEX_PATH, normalizePath, pathKey, PROJECT_MEMORY_DIR, type Layer } from "./layers.ts"

export type MemoryFileStatus = {
  path: string
  layer: Layer
  exists: boolean
  lines: number
  bytes: number
  ageDays: number
  secretWarnings: number
}

export type SearchHit = {
  path: string
  layer: Layer
  line: number
  text: string
}

export type InboxItem = {
  topic: string
  path: string
  lines: number
  bytes: number
  ageDays: number
  why: string
}

export function parseIndex(text: string): string[] {
  return text
    .split("\n")
    .map((line) => line.trim())
    .filter((line) => line.startsWith("- ") && line.endsWith(".md"))
    .map((line) => normalizePath(line.slice(2).trim()))
}

export function formatIndex(paths: string[]): string {
  return ["# Istar memory index", "", "Keep this file under 200 lines / 25 KB.", "", ...paths.map((p) => `- ${normalizePath(p)}`), ""].join("\n")
}

function indexedEntries(): ReturnType<typeof listEntries> {
  const defaults = listEntries()
  const entries = readIndex().flatMap((path) => {
    const canonical = pathKey(path)
    const known = defaults.find((entry) => pathKey(entry.path) === canonical)
    if (known) return [known]
    const globalPrefix = `${pathKey(GLOBAL_MEMORY_DIR)}/`
    const projectPrefix = `${pathKey(PROJECT_MEMORY_DIR)}/`
    const prefix = canonical.startsWith(globalPrefix) ? globalPrefix : canonical.startsWith(projectPrefix) ? projectPrefix : ""
    const name = canonical.slice(prefix.length).replace(/\.md$/, "")
    if (!prefix || !canonical.endsWith(".md") || !/^[a-z0-9][a-z0-9-]{0,39}$/.test(name)) return []
    const layer: Layer = prefix === globalPrefix
      ? (existsSync(path) && readFileSync(path, "utf8").split("\n").includes("Layer: user") ? "user" : "machine")
      : "project"
    return [{ path, name, layer }]
  })
  return [...entries, ...defaults.filter((entry) => !entries.some((item) => pathKey(item.path) === pathKey(entry.path)))]
}

function archiveCopy(path: string, prefix: string): string {
  mkdirSync(ARCHIVE_DIR, { recursive: true })
  const archived = `${ARCHIVE_DIR}/${prefix}-${randomUUID()}.md`
  copyFileSync(path, archived, constants.COPYFILE_EXCL)
  pruneArchive(prefix)
  return archived
}

// Backups accumulate on every mutation; keep the newest per prefix.
const ARCHIVE_BACKUPS_PER_PREFIX = 20

function pruneArchive(prefix: string): void {
  try {
    const backups = readdirSync(ARCHIVE_DIR)
      .filter((name) => name.startsWith(`${prefix}-`) && name.endsWith(".md"))
      .map((name) => ({ name, time: statSync(`${ARCHIVE_DIR}/${name}`).mtimeMs }))
      .sort((a, b) => b.time - a.time)
    for (const old of backups.slice(ARCHIVE_BACKUPS_PER_PREFIX)) {
      unlinkSync(`${ARCHIVE_DIR}/${old.name}`)
    }
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error
  }
}

function assertNotIndex(path: string): void {
  if (pathKey(path) === pathKey(MEMORY_INDEX_PATH)) throw new Error("topic path identifies the memory index")
  if (existsSync(path) && existsSync(MEMORY_INDEX_PATH)) {
    const a = statSync(path)
    const b = statSync(MEMORY_INDEX_PATH)
    if (pathKey(realpathSync(path)) === pathKey(realpathSync(MEMORY_INDEX_PATH)) || (a.ino !== 0 && a.ino === b.ino && a.dev === b.dev)) {
      throw new Error("topic path identifies the memory index")
    }
  }
}

function protectedMutation<T>(target: string, action: () => T, restoreExtra?: () => void, extraBackup?: string, indexMutable = true): T {
  assertNotIndex(target)
  const targetBackup = existsSync(target) ? archiveCopy(target, "backup-target") : null
  const indexBackup = indexMutable && existsSync(MEMORY_INDEX_PATH) ? archiveCopy(MEMORY_INDEX_PATH, "backup-index") : null
  try {
    return action()
  } catch (error) {
    const failures: string[] = []
    const restore = (label: string, fn: () => void) => {
      try { fn() } catch (failure) { failures.push(`${label}: ${failure instanceof Error ? failure.message : String(failure)}`) }
    }
    restore("target", () => {
      if (targetBackup) writeFileSync(target, readFileSync(targetBackup))
      else if (existsSync(target)) unlinkSync(target)
    })
    if (indexMutable) restore("index", () => {
      if (indexBackup) writeFileSync(MEMORY_INDEX_PATH, readFileSync(indexBackup))
      else if (existsSync(MEMORY_INDEX_PATH)) unlinkSync(MEMORY_INDEX_PATH)
    })
    if (restoreExtra) restore("inbox", restoreExtra)
    const backups = [targetBackup && `target=${targetBackup}`, indexBackup && `index=${indexBackup}`, extraBackup && `inbox=${extraBackup}`].filter(Boolean).join(", ")
    throw new Error(`mutation failed: ${error instanceof Error ? error.message : String(error)}; rollback ${failures.length ? `incomplete (${failures.join("; ")})` : "completed"}; backups: ${backups || "none (files did not exist)"}`)
  }
}

// All cooperating writers use the same atomic directory lock. It is never stolen.
export function isMemoryLockBusy(): boolean {
  return existsSync(`${PROJECT_MEMORY_DIR}/.istar-memory.lock`)
}

async function withMemoryLock<T>(action: () => T | Promise<T>): Promise<T> {
  mkdirSync(PROJECT_MEMORY_DIR, { recursive: true })
  const lock = `${PROJECT_MEMORY_DIR}/.istar-memory.lock`
  const deadline = Date.now() + 5000
  for (;;) {
    try {
      mkdirSync(lock)
      break
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "EEXIST") throw error
      if (Date.now() >= deadline) throw new Error(`memory lock busy: ${lock}; no lock was removed`)
      // Async wait: a sync wait here would freeze the server's event loop.
      await new Promise((wait) => setTimeout(wait, 25))
    }
  }
  try {
    return await action()
  } finally {
    rmdirSync(lock)
  }
}

export function statusOfFiles(): MemoryFileStatus[] {
  return indexedEntries().map((entry) => {
    if (!existsSync(entry.path)) {
      return { path: entry.path, layer: entry.layer, exists: false, lines: 0, bytes: 0, ageDays: -1, secretWarnings: 0 }
    }
    const raw = readFileSync(entry.path, "utf8")
    const stats = statSync(entry.path)
    return {
      path: entry.path,
      layer: entry.layer,
      exists: true,
      lines: raw.split("\n").length,
      bytes: stats.size,
      ageDays: Math.floor((Date.now() - stats.mtimeMs) / 86_400_000),
      secretWarnings: scanLiteralSecrets(raw, entry.path).length,
    }
  })
}

export function formatStatus(): string {
  const files = statusOfFiles()
  const indexed = existsSync(MEMORY_INDEX_PATH) ? parseIndex(readFileSync(MEMORY_INDEX_PATH, "utf8")) : []
  const expected = listEntries().map((e) => pathKey(e.path))
  const missing = expected.filter((path) => !indexed.some((entry) => pathKey(entry) === path))
  const stale = indexed.filter((path) => !existsSync(path))
  const lines = ["# IstarMemory status", ""]
  for (const file of files) {
    lines.push(
      `- ${file.layer} ${file.path} — ${file.exists ? `${file.lines} lines, ${file.bytes} B, ${file.ageDays}d old` : "missing"}${file.secretWarnings ? `, ${file.secretWarnings} secret warning(s)` : ""}`,
    )
  }
  lines.push("", `index: ${indexed.length} entries, ${missing.length} missing, ${stale.length} stale`)
  const ttl = files.filter((f) => f.ageDays > 540)
  lines.push(`ttl candidates (>18 months): ${ttl.length ? ttl.map((f) => f.path).join(", ") : "none"}`)
  lines.push(`inbox: ${listInbox().length} candidate(s)`)
  return lines.join("\n")
}

export function formatDigest(maxChars = 2400): string {
  const lines = ["# IstarMemory digest", "Durable facts from previous sessions. Verify against current files before acting."]
  let used = lines.join("\n").length
  for (const entry of indexedEntries()) {
    if (!existsSync(entry.path)) continue
    const first = readFileSync(entry.path, "utf8")
      .split("\n")
      .map((line) => line.trim())
      .find((line) => line.length > 2 && !line.startsWith("#") && !line.startsWith(">") && !line.startsWith("Layer:"))
    if (!first) continue
    const line = `- ${entry.layer}: ${redactSecrets(first).slice(0, 160)}`
    if (used + line.length > maxChars) break
    lines.push(line)
    used += line.length
  }
  return lines.join("\n")
}

export function searchMemory(query: string, max = 5): SearchHit[] {
  const needle = query.trim().toLowerCase()
  if (!needle) return []
  const hits: SearchHit[] = []
  for (const entry of indexedEntries()) {
    if (!existsSync(entry.path)) continue
    const lines = readFileSync(entry.path, "utf8").split("\n")
    lines.forEach((line, index) => {
      if (hits.length >= max) return
      const trimmed = line.trim()
      if (!trimmed || trimmed.startsWith("#") || trimmed.startsWith("<!--")) return
      if (trimmed.toLowerCase().includes(needle)) {
        hits.push({ path: entry.path, layer: entry.layer, line: index + 1, text: redactSecrets(trimmed).slice(0, 240) })
      }
    })
  }
  return hits
}

function readIndex(): string[] {
  return existsSync(MEMORY_INDEX_PATH) ? parseIndex(readFileSync(MEMORY_INDEX_PATH, "utf8")) : []
}

function writeIndex(paths: string[]): void {
  mkdirSync(dirname(MEMORY_INDEX_PATH), { recursive: true })
  const temporary = `${MEMORY_INDEX_PATH}.${process.pid}.${randomUUID()}.tmp`
  try {
    writeFileSync(temporary, formatIndex(paths), "utf8")
    renameSync(temporary, MEMORY_INDEX_PATH)
  } finally {
    if (existsSync(temporary)) unlinkSync(temporary)
  }
}

export function listInbox(): InboxItem[] {
  if (!existsSync(INBOX_DIR)) return []
  return readdirSync(INBOX_DIR)
    .filter((name) => name.endsWith(".md"))
    .map((name) => {
      const path = `${INBOX_DIR}/${name}`
      const raw = readFileSync(path, "utf8")
      const why = redactSecrets(raw.split("\n").find((line) => line.startsWith("Why:"))?.slice(4).trim() ?? "")
      const stats = statSync(path)
      return {
        topic: name.replace(/\.md$/, ""),
        path,
        lines: raw.split("\n").length,
        bytes: stats.size,
        ageDays: Math.floor((Date.now() - stats.mtimeMs) / 86_400_000),
        why,
      }
    })
}

export async function captureMemory(layer: string, topic: string, content: string, why: string): Promise<string> {
  const gate = validateCapture(layer, topic, content, why)
  if (!gate.ok) throw new Error(gate.errors.join("; "))
  return withMemoryLock(() => captureMemoryLocked(layer, topic, content, why))
}

function captureMemoryLocked(layer: string, topic: string, content: string, why: string): string {
  mkdirSync(INBOX_DIR, { recursive: true })
  const path = `${INBOX_DIR}/${topic}.md`
  assertNotIndex(path)
  const body = content.trim().split("\n").filter((line) => line.trim()).map((line) => `- ${line.trim()}`).join("\n") + "\n"
  const header = `# ${topic}\n\nLayer: ${layer}\nWhy: ${why.trim()}\n\n`
  if (existsSync(path)) {
    const layers = readFileSync(path, "utf8").split("\n").filter((line) => line.startsWith("Layer: "))
    if (layers.length !== 1 || layers[0] !== `Layer: ${layer}`) throw new Error("inbox topic has a different or invalid layer")
    const existing = readFileSync(path, "utf8").split("\n").filter((line) => line.startsWith("- ")).map((line) => line.slice(2))
    const combinedGate = validateCapture(layer, topic, [...existing, content].join("\n"), why)
    if (!combinedGate.ok) throw new Error(combinedGate.errors.join("; "))
  }
  return protectedMutation(path, () => {
    if (existsSync(path)) appendFileSync(path, `\n${body}`, "utf8")
    else writeFileSync(path, `${header}${body}`, "utf8")
    return path
  }, undefined, undefined, false)
}

function tokens(text: string): Set<string> {
  return new Set(text.toLowerCase().split(/[^a-z0-9áéíóúüñ]+/).filter((word) => word.length > 3))
}

function similarFacts(left: string, right: string): boolean {
  if (left.trim().toLowerCase() === right.trim().toLowerCase()) return true
  const candidate = tokens(left)
  const other = tokens(right)
  if (!candidate.size || !other.size) return false
  let shared = 0
  for (const word of candidate) if (other.has(word)) shared++
  return shared / Math.max(candidate.size, other.size) >= 0.7
}

export function findDuplicate(content: string): string | null {
  if (!content.trim()) return null
  for (const entry of indexedEntries()) {
    if (!existsSync(entry.path)) continue
    for (const line of readFileSync(entry.path, "utf8").split("\n")) {
      if (similarFacts(content, line.replace(/ \(promoted: .*?\)$/, "").replace(/^- /, ""))) return redactSecrets(line.trim()).slice(0, 160)
    }
  }
  return null
}

export async function promoteMemory(topic: string, reason: string): Promise<{ path: string; duplicate: string | null; archivedInbox: string }> {
  assertTopic(topic)
  const reasonGate = validatePromote(reason)
  if (!reasonGate.ok) throw new Error(reasonGate.errors.join("; "))
  return withMemoryLock(() => promoteMemoryLocked(topic, reason))
}

function promoteMemoryLocked(topic: string, reason: string): { path: string; duplicate: string | null; archivedInbox: string } {
  const inboxPath = `${INBOX_DIR}/${topic}.md`
  assertNotIndex(inboxPath)
  if (!existsSync(inboxPath)) throw new Error(`inbox item ${topic} not found`)
  const raw = readFileSync(inboxPath, "utf8")
  if (/[\u0000-\u0009\u000b-\u001f\u007f-\u009f\u2028\u2029]/.test(raw)) throw new Error("inbox contains control characters")
  const lines = raw.split("\n")
  if (lines.some((line, index) => index === 0 ? line !== `# ${topic}` : line !== "" && !line.startsWith("Layer: ") && !line.startsWith("Why: ") && !line.startsWith("- ")) ||
      lines.filter((line) => line.startsWith("Layer: ")).length !== 1 ||
      lines.filter((line) => line.startsWith("Why: ")).length !== 1) throw new Error("invalid inbox format")
  const facts = raw.split("\n").filter((line) => line.startsWith("- ")).map((line) => line.slice(2).trim()).filter(Boolean)
  const storedLayer = raw.split("\n").find((line) => line.startsWith("Layer:"))?.slice(6).trim() ?? ""
  const why = raw.split("\n").find((line) => line.startsWith("Why:"))?.slice(4).trim() ?? ""
  const gate = validateCapture(storedLayer, topic, facts.join("\n"), why)
  if (!gate.ok) throw new Error(gate.errors.join("; "))
  const duplicate = facts.map(findDuplicate).find((value) => value !== null) ?? null
  if (duplicate) throw new Error(`similar fact already indexed — ${duplicate}`)
  if (facts.some((fact, index) => facts.slice(0, index).some((earlier) => similarFacts(fact, earlier)))) {
    throw new Error("similar fact already present in inbox candidate")
  }

  const target = storedLayer === "user" || storedLayer === "machine" ? `${GLOBAL_MEMORY_DIR}/${topic}.md` : `${PROJECT_MEMORY_DIR}/${topic}.md`
  assertNotIndex(target)
  if (existsSync(target)) {
    const targetLayers = readFileSync(target, "utf8").split("\n").filter((line) => line.startsWith("Layer: ")).map((line) => line.slice(7))
    const known = listEntries().find((entry) => pathKey(entry.path) === pathKey(target))
    const targetLayer = targetLayers.length === 1 ? targetLayers[0] : targetLayers.length === 0 ? known?.layer : undefined
    if (targetLayer !== storedLayer) throw new Error("curated topic has a different or unknown layer")
  }
  mkdirSync(dirname(target), { recursive: true })
  const body = facts.map((fact) => `- ${fact} (promoted: ${reason.trim()})`).join("\n") + "\n"
  const indexed = readIndex()
  const normalized = normalizePath(target)
  const archivedInbox = archiveCopy(inboxPath, `inbox-${topic}`)
  return protectedMutation(target, () => {
    if (existsSync(target)) appendFileSync(target, `\n${body}`, "utf8")
    else writeFileSync(target, `# ${topic}\n\nLayer: ${storedLayer}\n\n${body}`, "utf8")
    if (!indexed.includes(normalized)) {
      writeIndex([...indexed, normalized])
    }
    unlinkSync(inboxPath)
    return { path: target, duplicate, archivedInbox }
  }, () => {
    if (!existsSync(inboxPath)) copyFileSync(archivedInbox, inboxPath, constants.COPYFILE_EXCL)
  }, archivedInbox)
}

export async function discardInbox(topic: string): Promise<string> {
  assertTopic(topic)
  return withMemoryLock(() => discardInboxLocked(topic))
}

function discardInboxLocked(topic: string): string {
  const inboxPath = `${INBOX_DIR}/${topic}.md`
  assertNotIndex(inboxPath)
  if (!existsSync(inboxPath)) throw new Error(`inbox item ${topic} not found`)
  const archived = archiveCopy(inboxPath, `discarded-${topic}`)
  unlinkSync(inboxPath)
  return archived
}

export function staleTopics(maxAgeDays = 90): string[] {
  const cutoff = Date.now() - maxAgeDays * 24 * 60 * 60 * 1000
  const projectPrefix = `${pathKey(PROJECT_MEMORY_DIR)}/`
  return indexedEntries()
    .filter((entry) => entry.layer === "project")
    .filter((entry) => pathKey(entry.path).startsWith(projectPrefix))
    .filter((entry) => {
      try {
        return statSync(entry.path).mtimeMs < cutoff
      } catch {
        return false
      }
    })
    .map((entry) => entry.name)
}

export async function archiveMemory(topic: string): Promise<{ archivePath: string; indexUpdated: boolean }> {
  assertTopic(topic)
  return withMemoryLock(() => archiveMemoryLocked(topic))
}

function archiveMemoryLocked(topic: string): { archivePath: string; indexUpdated: boolean } {
  const topicPath = `${PROJECT_MEMORY_DIR}/${topic}.md`
  assertNotIndex(topicPath)
  if (!existsSync(topicPath)) throw new Error(`curated topic ${topic} not found`)
  const archivePath = archiveCopy(topicPath, `curated-${topic}`)
  const indexed = readIndex()
  const normalized = normalizePath(topicPath)
  const remaining = indexed.filter((path) => path !== normalized)
  const indexUpdated = remaining.length !== indexed.length
  return protectedMutation(topicPath, () => {
    if (indexUpdated) writeIndex(remaining)
    unlinkSync(topicPath)
    return { archivePath, indexUpdated }
  })
}

export async function appendMemory(topic: string, content: string): Promise<{ topicPath: string; indexUpdated: boolean }> {
  assertTopic(topic)
  return withMemoryLock(() => appendMemoryLocked(topic, content))
}

function appendMemoryLocked(topic: string, content: string): { topicPath: string; indexUpdated: boolean } {
  const topicPath = `${PROJECT_MEMORY_DIR}/${topic}.md`
  assertNotIndex(topicPath)
  mkdirSync(dirname(topicPath), { recursive: true })
  const body = content.trim().split("\n").map((line) => `- ${line.trim()}`).join("\n") + "\n"
  const indexed = readIndex()
  const normalized = normalizePath(topicPath)
  return protectedMutation(topicPath, () => {
    if (existsSync(topicPath)) appendFileSync(topicPath, `\n${body}`, "utf8")
    else writeFileSync(topicPath, `# ${topic}\n\n${body}`, "utf8")
    if (!indexed.includes(normalized)) {
      writeIndex([...indexed, normalized])
      return { topicPath, indexUpdated: true }
    }
    return { topicPath, indexUpdated: false }
  })
}
