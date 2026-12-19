const fs = require("fs")
const os = require("os")
const path = require("path")

const kitDir = path.resolve(__dirname, "..", "..")
const manifestPath = path.join(kitDir, "MANIFEST.json")
const outPath = path.join(__dirname, "dist", "opencode.fragment.json")
const configRoot = process.env.ISTAR_OC_CONFIG || path.join(os.homedir(), ".config", "opencode")

// Secret redaction for recognized fields; this is not a general secret scanner.
// URL credentials in recognized positions are rejected rather than rewritten.
// Sensitive command
// flags, environment variables and headers are replaced with {env:...}
// placeholders derived from the (normalized) server name. Values that
// already use {env:...}/{file:...} placeholders are left intact, which
// makes redaction idempotent. When the suffix already starts with the
// server prefix, the duplicated prefix is collapsed (e.g. server
// "github" with GITHUB_TOKEN stays GITHUB_TOKEN, not GITHUB_GITHUB_TOKEN).
// Shared sensitive-name detection for URL query keys, URL path segments,
// command flags, environment variables and headers. A name is sensitive
// when any token obtained by splitting on separators/camelCase (after
// normalizeIdentifier) is in SENSITIVE_TOKENS, when the compact
// separator-free spelling is a known compound (apikey, accesstoken...),
// or when it ends in a strong sensitive suffix (mytoken, clientsecret).
// KEY/PASS are only matched as whole tokens, never as substrings, so
// ordinary words such as "monkey", "compass", "passage" and "author"
// stay safe; likewise DESIGN must not trip on its inner "sign".
const SENSITIVE_TOKENS = new Set([
  "API", "KEY", "TOKEN", "SECRET", "PASSWORD", "PASSWD", "PASS", "PWD",
  "PASSPHRASE", "CREDENTIAL", "CREDENTIALS", "AUTH", "AUTHORIZATION",
  "AUTHENTICATION", "BEARER", "SESSION", "COOKIE", "SIGNATURE", "SIG",
  "PRIVATE", "DSN",
])
const COMPACT_SENSITIVE = new Set(["APIKEY", "ACCESSTOKEN", "AUTHTOKEN", "CLIENTSECRET"])
const STRONG_SENSITIVE_SUFFIXES = [
  "PASSPHRASE", "PASSWORD", "PASSWD", "CREDENTIALS", "CREDENTIAL",
  "AUTHORIZATION", "AUTHENTICATION", "SIGNATURE", "ACCESSTOKEN",
  "AUTHTOKEN", "CLIENTSECRET", "SECRETKEY", "ACCESSKEY", "APIKEY",
  "TOKEN", "SECRET", "BEARER", "COOKIE", "SESSION", "PWD",
]
const stripTrailingDigits = (token) => token.replace(/[0-9]+$/, "")
const normalizeIdentifier = (value) =>
  String(value)
    .replace(/([a-z0-9])([A-Z])/g, "$1_$2")
    .replace(/[^A-Za-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "")
    .replace(/_+/g, "_")
    .toUpperCase()
const isPlaceholder = (value) => typeof value === "string" && /^\{(env|file):[^}]*\}$/.test(value.trim())
// URL components must be exact placeholders, without the whitespace tolerated
// by the older header/flag policy. Never include the URL in an error.
const isUrlPlaceholder = (value) => /^\{(?:env|file):[^{}]+\}$/.test(value)
// Match complete identifier tokens, including common concatenated spellings.
// This avoids treating ordinary words such as "design" as signatures.
const isSensitiveName = (name) => {
  const normalized = normalizeIdentifier(name)
  if (!normalized) return false
  const tokens = normalized.split("_").filter(Boolean)
  if (tokens.some((token) => SENSITIVE_TOKENS.has(token) || SENSITIVE_TOKENS.has(stripTrailingDigits(token)))) return true
  const compact = stripTrailingDigits(tokens.join(""))
  if (COMPACT_SENSITIVE.has(compact)) return true
  return STRONG_SENSITIVE_SUFFIXES.some((suffix) => compact.length > suffix.length && compact.endsWith(suffix))
}
const isSensitiveUrlKey = isSensitiveName
// Credential shapes that must never appear as a URL path segment.
const PATH_CREDENTIAL_PATTERN = /(?:Bearer|sk-[A-Za-z0-9]|ghp_[A-Za-z0-9]|github_pat_[A-Za-z0-9]|AKIA[0-9A-Z]{8,}|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)/i
const rejectUrl = () => { throw new Error("Unsafe or invalid server URL") }
const decodeUrlPart = (value) => {
  try {
    return decodeURIComponent(value.replace(/\+/g, " "))
  } catch {
    return rejectUrl()
  }
}
const checkServerUrl = (value) => {
  if (typeof value !== "string") return
  if (isUrlPlaceholder(value)) return
  try {
    new URL(value)
  } catch {
    return rejectUrl()
  }
  const match = /^[A-Za-z][A-Za-z0-9+.-]*:\/\/([^/?#]*)([^#]*)(?:#(.*))?$/.exec(value)
  if (!match) return rejectUrl()
  const authority = match[1]
  if (authority.includes("@")) {
    const userinfo = decodeUrlPart(authority.slice(0, authority.lastIndexOf("@")))
    if (!/^\{(?:env|file):[^{}]+\}(?::\{(?:env|file):[^{}]+\})?$/.test(userinfo)) return rejectUrl()
  }
  // Inspect every decoded path segment with the same fail-closed logic:
  // a segment that is a sensitive name, contains ":" or "@", or carries a
  // known credential shape is rejected (exact {env:...}/{file:...}
  // placeholders are exempt).
  // Residual limit, honestly: an opaque arbitrary token as a single path
  // segment (no sensitive word, no separator, no known credential shape)
  // is indistinguishable from an ordinary opaque identifier such as a
  // UUID or slug, so it is NOT rejected here; rejecting every opaque
  // segment would cause unacceptable false positives. Such credentials
  // must be carried by a placeholder or a checked position instead.
  const pathPart = match[2].split("?")[0]
  for (const rawSegment of pathPart.split("/")) {
    if (rawSegment === "") continue
    const segment = decodeUrlPart(rawSegment)
    if (isUrlPlaceholder(segment)) continue
    if (segment.includes(":") || segment.includes("@")) return rejectUrl()
    if (PATH_CREDENTIAL_PATTERN.test(segment)) return rejectUrl()
    if (isSensitiveName(segment)) return rejectUrl()
  }
  const queryIndex = match[2].indexOf("?")
  if (queryIndex !== -1) {
    for (const pair of match[2].slice(queryIndex + 1).split(/[&;]/)) {
      const eq = pair.indexOf("=")
      const key = decodeUrlPart(eq === -1 ? pair : pair.slice(0, eq))
      const item = decodeUrlPart(eq === -1 ? "" : pair.slice(eq + 1))
      // Reject nested encodings in keys rather than guessing how a server decodes them.
      if (key.includes("%")) return rejectUrl()
      if (isSensitiveUrlKey(key) && !isUrlPlaceholder(item)) {
        return rejectUrl()
      }
    }
  }
  // An arbitrary fragment can be either a navigation anchor or a credential.
  // Fail closed instead of claiming that a heuristic can distinguish them.
  if (match[3] !== undefined && match[3] !== "" && !isUrlPlaceholder(decodeUrlPart(match[3]))) return rejectUrl()
}
// Apply checkServerUrl to every URL embedded in a command/env/header
// string (e.g. a DATABASE_URL value or a --dsn=... argument). Strings
// without "://" are left alone; a "://" with no parseable URL candidate
// fails closed. Errors stay generic and never echo values.
const URL_CANDIDATE_PATTERN = /[A-Za-z][A-Za-z0-9+.-]*:\/\/[^\s"'`<>\\]+/g
const checkEmbeddedUrls = (value) => {
  if (typeof value !== "string" || !value.includes("://")) return
  const candidates = value.match(URL_CANDIDATE_PATTERN)
  if (!candidates || candidates.length === 0) return rejectUrl()
  for (const candidate of candidates) {
    checkServerUrl(candidate.replace(/[,;]+$/, ""))
  }
}
const envPlaceholder = (serverPrefix, suffix) => {
  const normalized = normalizeIdentifier(suffix)
  const name = !normalized
    ? serverPrefix
    : serverPrefix && normalized !== serverPrefix && !normalized.startsWith(`${serverPrefix}_`)
      ? `${serverPrefix}_${normalized}`
      : normalized
  return `{env:${name}}`
}
const redactServerDefinition = (definition, serverName) => {
  checkServerUrl(definition.url)
  const serverPrefix = normalizeIdentifier(serverName)
  if (definition.oauth !== undefined && definition.oauth !== false) {
    const oauth = definition.oauth
    if (!oauth || typeof oauth !== "object" || Array.isArray(oauth)) {
      throw new Error("Unsafe or invalid OAuth configuration")
    }
    for (const [key, value] of Object.entries(oauth)) {
      if (["clientId", "clientSecret", "client_id", "client_secret"].includes(key)) {
        if (typeof value !== "string") throw new Error("Unsafe or invalid OAuth configuration")
        if (value !== "" && !isPlaceholder(value)) oauth[key] = envPlaceholder(serverPrefix, key)
      } else if (key === "scope") {
        if (typeof value !== "string") throw new Error("Unsafe or invalid OAuth configuration")
      } else if (key === "callbackPort" || key === "callback_port") {
        if (!Number.isInteger(value) || value < 1 || value > 65535) throw new Error("Unsafe or invalid OAuth configuration")
      } else if (["redirectUri", "redirect_uri", "auth_server_metadata_url"].includes(key)) {
        if (typeof value !== "string") throw new Error("Unsafe or invalid OAuth configuration")
        checkServerUrl(value)
      } else {
        throw new Error("Unsafe or invalid OAuth configuration")
      }
    }
  }
  if (Array.isArray(definition.command)) {
    for (let i = 0; i < definition.command.length; i++) {
      const arg = definition.command[i]
      if (typeof arg !== "string") continue
      checkEmbeddedUrls(arg)
      const eq = arg.indexOf("=")
      if (eq > 0 && arg.startsWith("--")) {
        const flag = arg.slice(0, eq)
        const value = arg.slice(eq + 1)
        if (isSensitiveName(flag.slice(2)) && value !== "" && !isPlaceholder(value)) {
          definition.command[i] = `${flag}=${envPlaceholder(serverPrefix, flag.slice(2))}`
        }
        continue
      }
      if (arg.startsWith("--") && isSensitiveName(arg.slice(2))) {
        const next = definition.command[i + 1]
        if (typeof next !== "string" || next === "" || next.startsWith("--")) {
          throw new Error(`Missing value for sensitive command flag: ${arg}`)
        }
        checkEmbeddedUrls(next)
        if (!isPlaceholder(next)) {
          definition.command[i + 1] = envPlaceholder(serverPrefix, arg.slice(2))
          i++
        }
      }
    }
  }
  for (const field of ["environment", "env"]) {
    const vars = definition[field]
    if (!vars || typeof vars !== "object" || Array.isArray(vars)) continue
    for (const [key, value] of Object.entries(vars)) {
      if (typeof value !== "string" || value === "") continue
      checkEmbeddedUrls(value)
      if (isPlaceholder(value)) continue
      if (isSensitiveName(key)) vars[key] = envPlaceholder(serverPrefix, key)
    }
  }
  const headers = definition.headers
  if (headers && typeof headers === "object" && !Array.isArray(headers)) {
    for (const [key, value] of Object.entries(headers)) {
      if (typeof value !== "string" || value === "") continue
      checkEmbeddedUrls(value)
      if (isPlaceholder(value)) continue
      const lowerKey = key.toLowerCase()
      if (lowerKey === "authorization" || lowerKey.endsWith("-authorization") || lowerKey.endsWith("_authorization")) {
        headers[key] = envPlaceholder(serverPrefix, "AUTHORIZATION")
        continue
      }
      if (isSensitiveName(key)) {
        headers[key] = envPlaceholder(serverPrefix, key)
      }
    }
  }
  return definition
}

module.exports = { redactServerDefinition }

function main() {
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"))
const liveConfigText = fs.readFileSync(manifest.mcp.source_of_definitions, "utf8")
let liveConfig
try {
  liveConfig = JSON.parse(liveConfigText)
} catch {
  throw new Error(`Invalid server definitions JSON: ${manifest.mcp.source_of_definitions}`)
}
const alwaysOn = new Set(manifest.mcp.always_on)
const configuredOff = new Set(manifest.mcp.configured_off)
const servers = {}
for (const [name, definition] of Object.entries(liveConfig.mcp.servers)) {
  if (!alwaysOn.has(name) && !configuredOff.has(name)) continue
  const copy = redactServerDefinition(JSON.parse(JSON.stringify(definition)), name)
  if (alwaysOn.has(name)) copy.disabled = false
  else if (configuredOff.has(name)) copy.disabled = true
  servers[name] = copy
}

const agents = { title: { model: manifest.models.title } }
// Agent overrides live in the config `agents` object; full definitions can also
// come from markdown files under the global/project agents/ directories.
for (const id of manifest.agents.hidden) agents[id] = { hidden: true }
for (const id of manifest.agents.disabled) agents[id] = { disabled: true }

const permissions = [{ action: "*", resource: "*", effect: "allow" }]
for (const rule of manifest.permissions.deny) {
  permissions.push({ ...rule, effect: "deny" })
}

if (manifest.settings && Object.prototype.hasOwnProperty.call(manifest.settings, "mcp")) {
  throw new Error("MCP settings must not override redacted server definitions")
}
const fragment = {
  $schema: "https://opencode.ai/config.json",
  model: manifest.models.default,
  default_agent: manifest.default_agent,
  agents,
  instructions: manifest.instructions,
  permissions,
  plugins: manifest.plugins,
  // Explicit skills config entries rank above every discovery directory
  // (built-in < .claude/skills < .agents/skills < global < project < config).
  // The path resolves relative to where the config is applied, so this
  // fragment belongs at the hub root (or the path must be adjusted).
  skills: ["./Skills"],
  mcp: { timeout: liveConfig.mcp.timeout, servers },
  ...manifest.settings,
}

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
  console.error("Generated fragment failed schema validation")
  process.exit(1)
}

fs.mkdirSync(path.dirname(outPath), { recursive: true })
// Atomic publish: write beside the destination and rename over it, so a
// failed/interrupted write never truncates the previous fragment. On
// error the tmp file is removed and the previous output stays intact.
const tmpPath = `${outPath}.tmp`
try {
  fs.writeFileSync(tmpPath, JSON.stringify(fragment, null, 2) + "\n", "utf8")
  fs.renameSync(tmpPath, outPath)
} catch (error) {
  try { fs.unlinkSync(tmpPath) } catch { /* tmp may not exist */ }
  throw error
}

const enabled = Object.values(servers).filter((s) => s.disabled === false).length
console.log(`IstarKit/OpenCode fragment: ${outPath}`)
console.log(`agents=${Object.keys(agents).length} skills=${manifest.skills.curated.length} mcp=${Object.keys(servers).length} (enabled=${enabled})`)
console.log("schema OK")
}

if (require.main === module) main()
