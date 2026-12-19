const fs = require("fs")
const os = require("os")
const path = require("path")

// IstarKit -> Codex installer. Applies the canonical MANIFEST.json to the live
// Codex home (~/.codex) and global skills dir (~/.agents/skills).
// Usage: node install.js [--dry-run] [--model <id>]
const args = process.argv.slice(2)
const dryRun = args.includes("--dry-run")
const modelIndex = args.indexOf("--model")
const model = modelIndex >= 0 ? args[modelIndex + 1] : null

const kitDir = path.resolve(__dirname, "..", "..")
const repoDir = path.resolve(kitDir, "..")
const user = process.env.USERPROFILE || process.env.HOME || os.homedir()
const codexHome = process.env.CODEX_HOME || path.join(user, ".codex")
const agentsSrc = process.env.ISTAR_AGENTS_SRC || path.join(user, ".config/opencode/agents")
const skillsLocal = path.join(user, ".config/opencode/skills")
const skillsRepo = path.join(repoDir, "Skills")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))

const put = (file, content) => {
  if (dryRun) { console.log(`[dry-run] ${file}`); return }
  fs.mkdirSync(path.dirname(file), { recursive: true })
  // Atomic write: a failure never leaves the previous file truncated.
  const tmp = file + ".tmp"
  try {
    fs.writeFileSync(tmp, content, "utf8")
    fs.renameSync(tmp, file)
  } catch (error) {
    try { fs.unlinkSync(tmp) } catch { /* tmp may not exist */ }
    throw new Error(`Failed to write ${file}: ${error.message}`)
  }
}

// Atomic write for the live config: back up a changed original, write a sibling
// .tmp and rename it over the target, so a failure never leaves it truncated.
const putConfig = (file, content) => {
  if (dryRun) { console.log(`[dry-run] ${file}`); return }
  fs.mkdirSync(path.dirname(file), { recursive: true })
  if (fs.existsSync(file)) {
    const original = fs.readFileSync(file, "utf8")
    if (original === content) return
    fs.copyFileSync(file, file + ".bak")
  }
  const tmp = file + ".tmp"
  try {
    fs.writeFileSync(tmp, content, "utf8")
    fs.renameSync(tmp, file)
  } catch (error) {
    try { fs.unlinkSync(tmp) } catch { /* tmp may not exist */ }
    throw new Error(`Failed to write ${file}: ${error.message}`)
  }
}

const basic = (s) => JSON.stringify(String(s))
const multi = (s) => '"""\n' + String(s).replace(/\r\n/g, "\n").replace(/\r/g, "\n").replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '\n"""'
const array = (a) => "[" + a.map(basic).join(", ") + "]"
const map = (o) => "{ " + Object.entries(o).map(([k, v]) => k + " = " + basic(v)).join(", ") + " }"
const resolvePath = (p) => String(p)
  .replace(/\{env:USERPROFILE\}/gi, user)
  .replace(/(C:)[\\/]Users[\\/][^\\/]+[\\/]/gi, (_m, drive) => drive + "\\Users\\" + path.basename(user) + "\\")

function frontmatter(md) {
  const m = /^﻿?---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/.exec(md)
  if (!m) return { description: "", body: md }
  const d = /^description:\s*(.+)$/m.exec(m[1])
  let description = d ? d[1].trim() : ""
  if ((description.startsWith('"') && description.endsWith('"')) ||
      (description.startsWith("'") && description.endsWith("'"))) description = description.slice(1, -1)
  return { description, body: m[2] }
}

const stats = { agents: 0, skills: 0, mcp: Object.keys(manifest.mcp.runtime).length, missingAgents: [], missingSkills: [] }
const hidden = new Set(manifest.agents.hidden)

const instructions = path.join(codexHome, "AGENTS.md")
if (fs.existsSync(instructions)) {
  console.log(`[skip] ${instructions} (exists; not overwritten)`)
} else {
  put(instructions, fs.readFileSync(path.join(__dirname, "instructions/AGENTS.md"), "utf8"))
}

for (const id of manifest.agents.ids) {
  const source = path.join(agentsSrc, id + ".md")
  if (!fs.existsSync(source)) { stats.missingAgents.push(id); continue }
  const { description, body } = frontmatter(fs.readFileSync(source, "utf8"))
  const out = [
    "# Generated from IstarKit/MANIFEST.json. Do not edit by hand.",
    hidden.has(id) ? "# Hidden in the OpenCode setup; invoke explicitly." : "",
    "name = " + basic(id),
    "description = " + basic(description),
    "developer_instructions = " + multi(body.trim()),
  ].filter(Boolean).join("\n") + "\n"
  put(path.join(codexHome, "agents", id + ".toml"), out)
  stats.agents++
}

for (const id of manifest.skills.curated) {
  const source = [path.join(skillsRepo, id), path.join(skillsLocal, id)]
    .find((p) => fs.existsSync(path.join(p, "SKILL.md")))
  if (!source) { stats.missingSkills.push(id); continue }
  if (dryRun) { console.log(`[dry-run] ${path.join(user, ".agents/skills", id)}`); }
  else fs.cpSync(source, path.join(user, ".agents/skills", id), { recursive: true, force: true })
  stats.skills++
}

// Custom prompts (~/.codex/prompts) were removed from Codex CLI in 0.118.0
// (March 2026) and replaced by skills; the deprecated surface is not installed.

const helper = path.join(codexHome, "bin/tavily-headers.ps1")
put(helper, [
  "$keyPath = Join-Path $env:USERPROFILE '.config\\opencode\\secrets\\tavily.key'",
  "if (-not (Test-Path -LiteralPath $keyPath)) { throw 'Tavily key not found' }",
  "$token = (Get-Content -LiteralPath $keyPath -Raw).Trim()",
  "[Console]::Write('{\"Authorization\":\"Bearer ' + $token + '\"}')",
  "",
].join("\n"))

const configFile = path.join(codexHome, "config.toml")
let config = fs.existsSync(configFile) ? fs.readFileSync(configFile, "utf8") : ""
if (model && !/^model\s*=/m.test(config)) {
  // Insert OUTSIDE the managed block: a model line placed before the first
  // table would land inside it (right after the start marker) and the next
  // rewrite of the block would silently drop the user's choice.
  const firstTable = config.search(/^\[/m)
  const markerAt = config.search(/^# ---- Istar setup/m)
  let at = firstTable === -1 ? config.length : firstTable
  if (markerAt !== -1 && markerAt < at) at = markerAt
  config = config.slice(0, at) + "model = " + basic(model) + "\n\n" + config.slice(at)
}
const marker = "# ---- Istar setup"
const endMarker = "# ---- end Istar setup"

// End line of the managed block. Uses the explicit end marker when present; a
// legacy block written before it existed is bounded by its own structure, so
// user content appended after it is never truncated.
function managedBlockEnd(lines, start) {
  for (let i = start + 1; i < lines.length; i++) {
    if (lines[i].trim().startsWith(endMarker)) return i
  }
  const knownServers = new Set(Object.keys(manifest.mcp.runtime))
  const knownKeys = new Set(["command", "args", "cwd", "env", "url", "http_headers", "http_headers_helper", "bearer_token_env_var", "enabled"])
  let end = start
  let inServer = false
  for (let i = start + 1; i < lines.length; i++) {
    const trimmed = lines[i].trim()
    if (trimmed === "") continue
    const table = /^\[mcp_servers\.([^\]]+)\]$/.exec(trimmed)
    if (table && knownServers.has(table[1])) { inServer = true; end = i; continue }
    const key = /^([A-Za-z0-9_]+)\s*=/.exec(trimmed)
    if (inServer && key && knownKeys.has(key[1])) { end = i; continue }
    break
  }
  return end
}

// Replace only the managed region, preserving everything before and after it.
function mergeManagedBlock(config, block) {
  const lines = config.split("\n")
  const start = lines.findIndex((line) => line.trim().startsWith(marker))
  if (start === -1) {
    const base = config.replace(/\s*$/, "")
    return base ? base + "\n\n" + block : block
  }
  const end = managedBlockEnd(lines, start)
  // A model line written inside the managed region by an earlier installer
  // would be dropped with it: hoist it out first so the user's choice survives.
  const beforeLines = lines.slice(0, start)
  const hasModel = beforeLines.some((line) => /^\s*model\s*=/.test(line))
  const hoisted = hasModel ? [] : lines.slice(start, end + 1).filter((line) => /^\s*model\s*=/.test(line))
  const before = beforeLines.concat(hoisted).join("\n").replace(/\s*$/, "")
  let after = lines.slice(end + 1).join("\n")
  if (after && !after.startsWith("\n")) after = "\n" + after
  return (before ? before + "\n\n" : "") + block + after
}
{
  let block = marker + " (generated from IstarKit/MANIFEST.json) ----\n"
  const alwaysOn = new Set(manifest.mcp.always_on)
  for (const [name, def] of Object.entries(manifest.mcp.runtime)) {
    block += "\n[mcp_servers." + name + "]\n"
    if (def.command) {
      const cmd = (Array.isArray(def.command) ? def.command : [def.command]).map(resolvePath)
      block += "command = " + basic(cmd[0]) + "\n"
      // Exactly one args key per table: def.args wins over command tail.
      const extraArgs = def.args || cmd.slice(1)
      if (extraArgs.length) block += "args = " + array(extraArgs) + "\n"
      if (def.cwd) block += "cwd = " + basic(resolvePath(def.cwd)) + "\n"
      if (def.environment) {
        const env = Object.fromEntries(Object.entries(def.environment).map(([k, v]) => [k, resolvePath(v)]))
        block += "env = " + map(env) + "\n"
      }
    }
    if (def.url) block += "url = " + basic(def.url) + "\n"
    if (def.headers) {
      for (const value of Object.values(def.headers)) {
        if (value.includes("{file:")) block += "http_headers_helper = " + basic("powershell -NoProfile -ExecutionPolicy Bypass -File " + helper) + "\n"
        else {
          const env = /\{env:([A-Za-z0-9_]+)\}/.exec(value)
          if (env) block += "bearer_token_env_var = " + basic(env[1]) + "\n"
          else block += "http_headers = " + map(def.headers) + "\n"
        }
      }
    }
    block += "enabled = " + (alwaysOn.has(name) ? "true" : "false") + "\n"
  }
  block += "\n" + endMarker + " ----\n"
  config = mergeManagedBlock(config, block)
}
putConfig(configFile, config)

console.log(JSON.stringify({ ...stats, dryRun, codexHome, agentsSrc, instructions, configFile }, null, 2))
