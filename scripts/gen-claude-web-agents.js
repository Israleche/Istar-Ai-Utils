#!/usr/bin/env node
// manual-only: su consumidor es la máquina del operador (fuera del repo); verify/CI no lo ejecutan.
// Idempotent generator: create/update the two Claude-side web agents from the
// OpenCode source, so the body stays byte-identical to what drift-check.js
// verifies, across both live locations:
//   ~/.claude/agents/<id>.md
//   ~/.claude/local-marketplace/plugins/istar-pack/agents/<id>.md
// Claude frontmatter: name + unquoted description + model: inherit (drops opencode's `mode:`).
// Usage: node scripts/gen-claude-web-agents.js [--check]
const fs = require("fs")
const path = require("path")
const user = process.env.USERPROFILE

// id -> Claude `description` line (matches the IstarCode/IstarSubCode pattern).
const AGENTS = [
  {
    id: "IstarWebCode",
    description: "Primary autonomous web-development agent. Builds and verifies websites, web apps, and web APIs while preserving project architecture, accessibility, and security.",
  },
  {
    id: "IstarSubWebCode",
    description: "Delegated web-development specialist. Implements assigned website, web-app, or web-API tasks and reports verified results and blockers to the parent.",
  },
]

const SRC = path.join(user, ".config", "opencode", "agents")
const TARGETS = [
  path.join(user, ".claude", "agents"),
  path.join(user, ".claude", "local-marketplace", "plugins", "istar-pack", "agents"),
]

// Body = everything after the CLOSING frontmatter `---`, normalized to LF.
function bodyOf(id) {
  const raw = fs.readFileSync(path.join(SRC, id + ".md"), "utf8")
  const openEnd = raw.indexOf("\n")
  const closeStart = raw.indexOf("---", openEnd + 1)
  return raw.slice(closeStart + 3).replace(/\r\n/g, "\n").replace(/\r/g, "\n").trim()
}

function render(id, description) {
  return `---\nname: ${id}\ndescription: ${description}\nmodel: inherit\n---\n\n${bodyOf(id)}\n`
}

const checkOnly = process.argv.includes("--check")
let wrote = 0, same = 0, missing = 0
for (const a of AGENTS) {
  const next = render(a.id, a.description)
  for (const dir of TARGETS) {
    const p = path.join(dir, a.id + ".md")
    if (!fs.existsSync(dir)) { console.log(`[MISSING-DIR] ${dir}`); missing++; continue }
    const cur = fs.existsSync(p) ? fs.readFileSync(p, "utf8") : null
    if (cur === next) { console.log(`[unchanged] ${p}`); same++; continue }
    if (checkOnly) { console.log(`[would ${cur === null ? "create" : "change"}] ${p}`); wrote++; continue }
    fs.writeFileSync(p, next, "utf8")
    console.log(`[${cur === null ? "created" : "updated"}] ${p}`)
    wrote++
  }
}
console.log(checkOnly ? `--check: ${wrote} would change, ${same} in sync, ${missing} missing-dirs.` : `Done: ${wrote} written, ${same} in sync, ${missing} missing-dirs.`)
if (checkOnly && (wrote > 0 || missing > 0)) process.exitCode = 1
