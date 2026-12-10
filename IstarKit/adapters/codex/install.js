const fs = require("fs")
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
const user = process.env.USERPROFILE
const codexHome = process.env.CODEX_HOME || path.join(user, ".codex")
const agentsSrc = process.env.ISTAR_AGENTS_SRC || path.join(user, ".config/opencode/agents")
const skillsLocal = path.join(user, ".config/opencode/skills")
const skillsRepo = path.join(repoDir, "Skills")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))

const put = (file, content) => {
  if (dryRun) { console.log(`[dry-run] ${file}`); return }
  fs.mkdirSync(path.dirname(file), { recursive: true })
  fs.writeFileSync(file, content, "utf8")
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

const commandsSrc = path.join(path.dirname(agentsSrc), "command")
const promptsDest = path.join(codexHome, "prompts")
if (fs.existsSync(commandsSrc)) {
  fs.mkdirSync(promptsDest, { recursive: true })
  for (const file of fs.readdirSync(commandsSrc).filter((f) => f.endsWith(".md"))) {
    if (dryRun) console.log(`[dry-run] ${path.join(promptsDest, file)}`)
    else fs.copyFileSync(path.join(commandsSrc, file), path.join(promptsDest, file))
  }
}

const helper = path.join(codexHome, "bin/tavily-headers.ps1")
put(helper, [
  "$keyPath = Join-Path $env:USERPROFILE '.config\\opencode\\secrets\\tavily.key'",
  "if (-not (Test-Path -LiteralPath $keyPath)) { throw 'Tavily key not found' }",
  "$token = (Get-Content -LiteralPath $keyPath -Raw).Trim()",
  "[Console]::Write('{\"Authorization\":\"Bearer ' + $token + '\"}')",
  "",
].join("\n"))

const configFile = path.join(codexHome, "config.toml")
let config = fs.readFileSync(configFile, "utf8")
if (model && !/^model\s*=/m.test(config)) {
  const firstTable = config.search(/^\[/m)
  const at = firstTable === -1 ? config.length : firstTable
  config = config.slice(0, at) + "model = " + basic(model) + "\n\n" + config.slice(at)
}
const marker = "# ---- Istar setup"
const markerAt = config.indexOf(marker)
if (markerAt >= 0) config = config.slice(0, markerAt)
{
  let block = marker + " (generated from IstarKit/MANIFEST.json) ----\n"
  const alwaysOn = new Set(manifest.mcp.always_on)
  for (const [name, def] of Object.entries(manifest.mcp.runtime)) {
    block += "\n[mcp_servers." + name + "]\n"
    if (def.command) {
      const cmd = (Array.isArray(def.command) ? def.command : [def.command]).map(resolvePath)
      block += "command = " + basic(cmd[0]) + "\n"
      if (cmd.length > 1) block += "args = " + array(cmd.slice(1)) + "\n"
      if (def.args) block += "args = " + array(def.args) + "\n"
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
  config = config.replace(/\s*$/, "\n") + "\n" + block
}
put(configFile, config)

console.log(JSON.stringify({ ...stats, dryRun, codexHome, agentsSrc, instructions, configFile }, null, 2))
