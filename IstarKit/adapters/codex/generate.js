const fs = require("fs")
const path = require("path")

// IstarKit -> Codex adapter. Reads only MANIFEST.json and emits a reviewable
// install PLAN. The live config is applied by install.js, never by this file.
const kitDir = path.resolve(__dirname, "..", "..")
const manifest = JSON.parse(fs.readFileSync(path.join(kitDir, "MANIFEST.json"), "utf8"))
const outPath = path.join(__dirname, "dist", "codex.json")

const plan = {
  $comment: "IstarKit -> Codex install plan. Apply with node install.js. Not a Codex config file.",
  targets: {
    instructions: "{env:USERPROFILE}/.codex/AGENTS.md",
    agents: "{env:USERPROFILE}/.codex/agents/*.toml",
    skills: "{env:USERPROFILE}/.agents/skills/",
    config: "{env:USERPROFILE}/.codex/config.toml",
  },
  agents: { ids: manifest.agents.ids, hidden: manifest.agents.hidden },
  skills: manifest.skills.curated,
  mcp: { always_on: manifest.mcp.always_on, configured_off: manifest.mcp.configured_off },
  model: {
    note: "Set at install time with --model to an ID available to the signed-in Codex account; manifest IDs are OpenCode-only.",
  },
}

fs.mkdirSync(path.dirname(outPath), { recursive: true })
fs.writeFileSync(outPath, JSON.stringify(plan, null, 2) + "\n", "utf8")
console.log(`IstarKit/Codex plan: ${outPath}`)
console.log(`agents=${plan.agents.ids.length} skills=${plan.skills.length} mcp=${plan.mcp.always_on.length + plan.mcp.configured_off.length}`)
