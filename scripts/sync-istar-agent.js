#!/usr/bin/env node
// Idempotent: replace the BODY of the Istar agent in every copy, preserving each
// file's own frontmatter (model/mode/options) and the codex .toml wrapper.
// This keeps the merged Istar operating prompt in lockstep across:
//   ~/.claude/agents, the istar-pack plugin, the repo canonical, opencode, codex.
// Usage: node sync-istar-agent.js [--check]
// The opencode config dir defaults to ~/.config/opencode; set
// ISTAR_SYNC_CONFIG_DIR to point it at an alternate opencode config dir
// (the directory that contains agents/), e.g. a synced config folder.
const fs = require("fs")
const os = require("os")
const path = require("path")
const user = process.env.USERPROFILE || os.homedir()
const repo = path.resolve(__dirname, "..")
const opencodeConfigDir =
  process.env.ISTAR_SYNC_CONFIG_DIR || path.join(user, ".config", "opencode")

// Single source of truth for the shared operating body: the canonical agent
// file in this repo (Agents/agents/istar.md). The body is everything after
// its frontmatter, normalized to LF, with the separator blank line removed
// and exactly one trailing newline (the bytes the old embedded BODY wrote).
const CANONICAL_AGENT = path.join(repo, "Agents", "agents", "istar.md")

function loadBody(file = CANONICAL_AGENT) {
  if (!fs.existsSync(file)) {
    throw new Error(
      `canonical istar agent not found: ${file} (expected the repo file Agents/agents/istar.md)`
    )
  }
  const lines = fs.readFileSync(file, "utf8").split(/\r?\n/)
  if (lines[0] !== "---") {
    throw new Error(`canonical istar agent has no frontmatter: ${file}`)
  }
  let close = -1
  for (let i = 1; i < lines.length; i++) if (lines[i] === "---") { close = i; break }
  if (close === -1) {
    throw new Error(`canonical istar agent frontmatter is not closed: ${file}`)
  }
  const body = lines.slice(close + 1).join("\n").replace(/^\n+/, "").replace(/\n+$/, "")
  if (!body.trim()) {
    throw new Error(`canonical istar agent body is empty: ${file}`)
  }
  return body + "\n"
}

const BODY = loadBody()

// Replace the body (after the frontmatter-closing `---`) with BODY, keeping
// the frontmatter exactly. Returns new content or null if no frontmatter.
function replaceBody(content) {
  const lines = content.split(/\r?\n/)
  if (lines[0] !== "---") return null
  let close = -1
  for (let i = 1; i < lines.length; i++) if (lines[i] === "---") { close = i; break }
  if (close === -1) return null
  return lines.slice(0, close + 1).join("\n") + "\n\n" + BODY
}

// Codex .toml: rewrite the developer_instructions block with BODY (TOML-escape).
function tomlEscape(s) {
  return s.replace(/\r\n/g, "\n").replace(/\\/g, "\\\\").replace(/"/g, '\\"')
}
function replaceToml(content) {
  const lines = content.split(/\r?\n/)
  let start = -1, end = -1
  for (let i = 0; i < lines.length; i++) {
    if (/^developer_instructions\s*=\s*"""/.test(lines[i]) && start === -1) { start = i }
    else if (lines[i].trim() === '"""' && start !== -1) { end = i; break }
  }
  if (start === -1 || end === -1) return null
  const out = [
    ...lines.slice(0, start),
    'developer_instructions = """',
    tomlEscape(BODY.trim()),
    '"""',
    ...lines.slice(end + 1),
  ]
  return out.join("\n")
}

// Only the CLI entrypoint touches target files (including --check reads);
// requiring this module just loads BODY, so tests can exercise the loader
// without writing anywhere.
if (require.main === module) {
  const targets = [
    { file: path.join(user, ".claude", "agents", "Istar.md"), kind: "md" },
    { file: path.join(user, ".claude", "local-marketplace", "plugins", "istar-pack", "agents", "Istar.md"), kind: "md" },
    { file: path.join(repo, "Agents", "agents", "istar.md"), kind: "md" },
    { file: path.join(opencodeConfigDir, "agents", "Istar.md"), kind: "md", optional: true },
    { file: path.join(user, ".codex", "agents", "Istar.toml"), kind: "toml" },
  ]

  const checkOnly = process.argv.includes("--check")
  let changed = 0, missing = 0
  for (const t of targets) {
    if (!fs.existsSync(t.file)) { if (t.optional) { console.log(`[skip] ${t.file} (not found)`); missing++; continue } console.log(`[MISSING] ${t.file}`); process.exit(1) }
    const cur = fs.readFileSync(t.file, "utf8")
    const next = t.kind === "md" ? replaceBody(cur) : replaceToml(cur)
    if (next === null) { console.log(`[NO-FRONTMATTER] ${t.file}`); process.exit(2) }
    if (next === cur) { console.log(`[unchanged] ${t.file}`); continue }
    if (checkOnly) { console.log(`[would change] ${t.file}`); changed++; continue }
    fs.writeFileSync(t.file, next, "utf8")
    console.log(`[updated] ${t.file}`); changed++
  }
  console.log(checkOnly ? `\n--check: ${changed} would change, ${missing} optional-missing.` : `\nDone: ${changed} updated, ${missing} optional-missing.`)
  if (checkOnly && (changed > 0 || missing > 0)) process.exitCode = 1
}

module.exports = { loadBody, replaceBody, replaceToml, BODY, CANONICAL_AGENT }
