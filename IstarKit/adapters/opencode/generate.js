const fs = require("fs")
const os = require("os")
const path = require("path")

const kitDir = path.resolve(__dirname, "..", "..")
const manifestPath = path.join(kitDir, "MANIFEST.json")
const outPath = path.join(__dirname, "dist", "opencode.fragment.json")
const configRoot = process.env.ISTAR_OC_CONFIG || path.join(os.homedir(), ".config", "opencode")

const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"))
const liveConfig = JSON.parse(fs.readFileSync(manifest.mcp.source_of_definitions, "utf8"))

const alwaysOn = new Set(manifest.mcp.always_on)
const configuredOff = new Set(manifest.mcp.configured_off)
const servers = {}
for (const [name, definition] of Object.entries(liveConfig.mcp.servers)) {
  if (!alwaysOn.has(name) && !configuredOff.has(name)) continue
  const copy = JSON.parse(JSON.stringify(definition))
  if (alwaysOn.has(name)) copy.disabled = false
  else if (configuredOff.has(name)) copy.disabled = true
  servers[name] = copy
}

const agents = { title: { model: manifest.models.title } }
for (const id of manifest.agents.hidden) agents[id] = { hidden: true }
for (const id of manifest.agents.disabled) agents[id] = { disabled: true }

const permissions = [{ action: "*", resource: "*", effect: "allow" }]
for (const rule of manifest.permissions.deny) {
  permissions.push({ ...rule, effect: "deny" })
}

const fragment = {
  $schema: "https://opencode.ai/config.json",
  model: manifest.models.default,
  default_agent: manifest.default_agent,
  agents,
  instructions: manifest.instructions,
  permissions,
  plugins: manifest.plugins,
  skills: ["./Skills"],
  mcp: { timeout: liveConfig.mcp.timeout, servers },
  ...manifest.settings,
}

fs.mkdirSync(path.dirname(outPath), { recursive: true })
fs.writeFileSync(outPath, JSON.stringify(fragment, null, 2) + "\n", "utf8")

// Validate the generated fragment against the installed schema.
// Resolution order: (a) local require('ajv') next to this script/IstarKit,
// (b) <configRoot>/node_modules/ajv (OpenCode global install), (c) clear error.
const loadValidator = () => {
  try {
    return { Ajv: require("ajv/dist/2020"), addFormats: require("ajv-formats") }
  } catch {
    // ajv not installed locally; fall through to the configRoot copy below.
  }
  const ajvDir = path.join(configRoot, "node_modules", "ajv")
  const formatsDir = path.join(configRoot, "node_modules", "ajv-formats")
  if (fs.existsSync(ajvDir) && fs.existsSync(formatsDir)) {
    return {
      Ajv: require(path.join(ajvDir, "dist", "2020")),
      addFormats: require(formatsDir),
    }
  }
  throw new Error(
    "Cannot load 'ajv'/'ajv-formats' for schema validation. " +
      "Install them locally in IstarKit (e.g. `npm install --prefix IstarKit ajv ajv-formats`) " +
      `or set ISTAR_OC_CONFIG to an OpenCode config directory containing node_modules/ajv (current configRoot: ${configRoot}).`,
  )
}
const { Ajv, addFormats } = loadValidator()
const schema = JSON.parse(fs.readFileSync(path.join(configRoot, "scripts", "schema", "opencode-schema.json"), "utf8"))
const modelSchema = JSON.parse(fs.readFileSync(path.join(configRoot, "scripts", "schema", "model-schema.json"), "utf8"))
const ajv = new Ajv({ allErrors: true, strict: false })
addFormats(ajv)
ajv.addSchema(modelSchema)
const validate = ajv.compile(schema)

if (!validate(fragment)) {
  const isModelPath = (p) => p === "/model" || p === "/agents/title/model" || p.endsWith("/model")
  const real = validate.errors.filter((e) => !(isModelPath(e.instancePath) && e.message.includes("allowed values")))
  const custom = validate.errors.filter((e) => isModelPath(e.instancePath) && e.message.includes("allowed values"))
  if (custom.length) console.log(`note: ${custom.length} custom model reference(s), allowed by the local validator`)
  for (const e of real) console.error(`  ${e.instancePath || "/"} ${e.message}`)
  if (real.length) process.exit(1)
}

const enabled = Object.values(servers).filter((s) => s.disabled === false).length
console.log(`IstarKit/OpenCode fragment: ${outPath}`)
console.log(`agents=${Object.keys(agents).length} skills=${manifest.skills.curated.length} mcp=${Object.keys(servers).length} (enabled=${enabled})`)
console.log("schema OK")
