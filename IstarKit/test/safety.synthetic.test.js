const assert = require("assert")
const fs = require("fs")
const os = require("os")
const path = require("path")
const { spawnSync } = require("child_process")
const { redactServerDefinition } = require("../adapters/opencode/generate")
const { normalizeServerForDrift } = require("./manifest.test")

const sentinel = "synthetic-private-value"
for (const key of ["Authorization", "X-Api-Key", "Proxy-Authorization"]) {
  const input = { headers: { [key]: `prefix {env:FAKE} ${sentinel}` } }
  const result = redactServerDefinition(input, "fixture")
  assert.ok(!JSON.stringify(result).includes(sentinel), "mixed placeholder must not leak")
  assert.ok(/^\{env:[^}]+\}$/.test(result.headers[key]), "sensitive header must be replaced")
}
const preserved = redactServerDefinition({ headers: { Authorization: "{env:FAKE}" } }, "fixture")
assert.strictEqual(preserved.headers.Authorization, "{env:FAKE}")
assert.deepStrictEqual(
  redactServerDefinition({ command: ["app", `--token=${sentinel}`, "--password", sentinel] }, "fixture").command,
  ["app", "--token={env:FIXTURE_TOKEN}", "--password", "{env:FIXTURE_PASSWORD}"]
)
for (const field of ["env", "environment"]) {
  const result = redactServerDefinition({ [field]: { DB_PASSWD: sentinel } }, "fixture")
  assert.strictEqual(result[field].DB_PASSWD, "{env:FIXTURE_DB_PASSWD}")
}
assert.throws(
  () => redactServerDefinition({ command: ["app", "--token", "--verbose"] }, "fixture"),
  /Missing value for sensitive command flag/
)

const unsafeUrls = [
  `https://example.test/mcp?token=${sentinel}`,
  `https://example.test/mcp?%74oken=${sentinel}`,
  `https://example.test/mcp?%61ccess%5Ftoken=${sentinel}`,
  `https://example.test/mcp?%2570assword=${sentinel}`,
  `https://example.test/mcp?api%5Fkey=prefix%7Benv%3AFAKE%7D${sentinel}`,
  `https://example.test/mcp?access_token={env:FAKE}&token=${sentinel}`,
  `https://example.test/mcp?%2574oken=${sentinel}`,
  `https://user:${sentinel}@example.test/mcp`,
  `https://${sentinel}@example.test/mcp`,
  `https://%75ser%3A${sentinel}@example.test/mcp`,
  `https://%7Benv%3AUSER%7D:${sentinel}@example.test/`,
  `https://example.test/#access_token=${sentinel}`,
  "https://example.test/mcp#overview",
  "https://example.test/mcp#section-2",
  "https://example.test/mcp#%6Fverview",
  `https://example.test/?token=%ZZ${sentinel}`,
  `not a URL ${sentinel}`,
]
for (const key of [
  "api_key", "api-key", "apiKey", "apikey", "access_token", "accessToken", "accesstoken",
  "password", "passwd", "credential", "credentials", "client_secret", "auth_token",
  "signature", "sig", "x-signature", "authorization", "%61pi%5Fkey", "%61ccess%54oken", "%70assword",
]) unsafeUrls.push(`https://example.test/?${key}=${sentinel}`)
for (const url of unsafeUrls) {
  assert.throws(() => redactServerDefinition({ url }, "fixture"), (error) => {
    assert.strictEqual(error.message, "Unsafe or invalid server URL")
    assert.ok(!error.message.includes(sentinel))
    assert.ok(!error.message.includes(url))
    return true
  })
}
for (const url of [
  "https://example.test/?design=compact",
  "https://example.test/?designMode=compact&assignment=1&monkey=2&compass=north",
  "https://example.test/mcp?mode=read&limit=2",
  "https://example.test/mcp?token={env:FAKE}",
  "https://example.test/mcp?api_key=%7Bfile%3A%2Ffake%7D",
  "https://%7Benv%3AUSER%7D:%7Benv%3APASS%7D@example.test/",
  "https://example.test/#{env:FRAGMENT}",
  "https://example.test/mcp#",
  "{env:SERVER_URL}",
]) {
  assert.strictEqual(redactServerDefinition({ url }, "fixture").url, url)
}

// F1/F2 regression forms (security review, synthetic sentinel only):
// every leaked spelling must throw the generic error or come out
// redacted, never carrying the sentinel.
const assertRedactedOrRejected = (definition) => {
  try {
    const result = redactServerDefinition(JSON.parse(JSON.stringify(definition)), "fixture")
    assert.ok(!JSON.stringify(result).includes(sentinel), "sentinel leaked into redacted output")
    return result
  } catch (error) {
    assert.ok(!error.message.includes(sentinel), "sentinel leaked into error message")
    return null
  }
}
const assertUrlRejected = (url) => {
  assert.throws(() => redactServerDefinition({ url }, "fixture"), (error) => {
    assert.strictEqual(error.message, "Unsafe or invalid server URL")
    assert.ok(!error.message.includes(sentinel))
    return true
  })
}
// F1: credential as a path segment + synonymous/concatenated query keys.
for (const url of [
  `https://example.test/${sentinel}/mcp`,
  `https://example.test/mcp/${sentinel}`,
  `https://example.test/mcp/token=${sentinel}`,
  `https://example.test/sk-${sentinel}`,
  `https://example.test/AKIAIOSFODNN7EXAMPLE${sentinel}`,
  `https://example.test/mcp?clientsecret=${sentinel}`,
  `https://example.test/mcp?mytoken=${sentinel}`,
  `https://example.test/mcp?pwd=${sentinel}`,
  `https://example.test/mcp?session_id=${sentinel}`,
  `https://example.test/mcp?passphrase=${sentinel}`,
  `https://example.test/mcp?cookie=${sentinel}`,
  `https://example.test/mcp?bearer=${sentinel}`,
]) assertUrlRejected(url)
// F1 false-positive controls: ordinary path segments/query keys and an
// exact placeholder segment stay untouched.
for (const url of [
  "https://example.test/mcp/monkey/compass/design",
  "https://example.test/{env:SEGMENT}/mcp",
  "https://example.test/mcp?passage=1&author=2&design=compact",
]) {
  assert.strictEqual(redactServerDefinition({ url }, "fixture").url, url)
}
// F2: flags beyond the old seven spellings (bare and --flag=value).
assert.deepStrictEqual(
  redactServerDefinition({ command: ["app", "--client-secret", sentinel] }, "fixture").command,
  ["app", "--client-secret", "{env:FIXTURE_CLIENT_SECRET}"]
)
assert.deepStrictEqual(
  redactServerDefinition({ command: ["app", `--api_key=${sentinel}`] }, "fixture").command,
  ["app", `--api_key={env:FIXTURE_API_KEY}`]
)
assert.deepStrictEqual(
  redactServerDefinition({ command: ["app", "--auth", sentinel] }, "fixture").command,
  ["app", "--auth", "{env:FIXTURE_AUTH}"]
)
assert.throws(
  () => redactServerDefinition({ command: ["app", "--client-secret"] }, "fixture"),
  /Missing value for sensitive command flag/
)
assert.deepStrictEqual(
  redactServerDefinition({ command: ["app", "--author", "fixture-name", "--verbose"] }, "fixture").command,
  ["app", "--author", "fixture-name", "--verbose"]
)
// F2: env names PASS / AUTHORIZATION / DB_PASS and friends; safe names
// (author/monkey/passage as single tokens) are left alone.
for (const [key, expected] of [
  ["PASS", "{env:FIXTURE_PASS}"],
  ["AUTHORIZATION", "{env:FIXTURE_AUTHORIZATION}"],
  ["DB_PASS", "{env:FIXTURE_DB_PASS}"],
  ["SESSION_ID", "{env:FIXTURE_SESSION_ID}"],
  ["CLIENT_SECRET", "{env:FIXTURE_CLIENT_SECRET}"],
  ["PWD", "{env:FIXTURE_PWD}"],
]) {
  for (const field of ["env", "environment"]) {
    assert.strictEqual(redactServerDefinition({ [field]: { [key]: sentinel } }, "fixture")[field][key], expected)
  }
}
for (const key of ["MONKEY", "PASSAGE", "AUTHOR"]) {
  assert.strictEqual(redactServerDefinition({ env: { [key]: "fixture-value" } }, "fixture").env[key], "fixture-value")
}
// F2: headers Cookie / X-Auth / Signature redact like Authorization.
for (const key of ["Cookie", "X-Auth", "Signature", "Authorization"]) {
  const result = redactServerDefinition({ headers: { [key]: sentinel } }, "fixture")
  assert.ok(!JSON.stringify(result).includes(sentinel), `${key} header leaked`)
  assert.ok(/^\{env:[^}]+\}$/.test(result.headers[key]), `${key} header must be replaced`)
}
assert.strictEqual(
  redactServerDefinition({ headers: { "X-Author": "fixture-value" } }, "fixture").headers["X-Author"],
  "fixture-value"
)
// F2: URLs embedded in command/environment/headers go through the URL
// check (credentials in userinfo/query/path reject generically); a safe
// credential-free URL value is preserved.
assert.strictEqual(assertRedactedOrRejected({ command: ["app", `https://user:${sentinel}@example.test/mcp`] }), null)
assert.strictEqual(assertRedactedOrRejected({ command: ["app", `--dsn=postgres://user:${sentinel}@db.example.test/app`] }), null)
assert.strictEqual(assertRedactedOrRejected({ env: { DATABASE_URL: `postgres://user:${sentinel}@db.example.test/app` } }), null)
assert.strictEqual(assertRedactedOrRejected({ env: { UPSTREAM_URL: `https://example.test/mcp?mytoken=${sentinel}` } }), null)
assert.strictEqual(assertRedactedOrRejected({ headers: { "X-Upstream": `https://example.test/${sentinel}` } }), null)
assert.strictEqual(
  assertRedactedOrRejected({ env: { DATABASE_URL: "postgres://db.example.test/app" } }).env.DATABASE_URL,
  "postgres://db.example.test/app"
)
assert.strictEqual(
  assertRedactedOrRejected({ command: ["app", "https://example.test/mcp?design=compact"] }).command[1],
  "https://example.test/mcp?design=compact"
)
// Idempotency: exact placeholders produced above pass through unchanged.
const once = redactServerDefinition(
  { command: ["app", "--auth", sentinel], env: { PASS: sentinel }, headers: { Cookie: sentinel } },
  "fixture"
)
assert.deepStrictEqual(redactServerDefinition(JSON.parse(JSON.stringify(once)), "fixture"), once)

const same = (a, b) => JSON.stringify(normalizeServerForDrift(a)) === JSON.stringify(normalizeServerForDrift(b))
assert.ok(!same({ cwd: "C:/Users/A/project" }, { cwd: "C:/Users/B/project" }))
assert.ok(!same({ cwd: "C:/Users/A/project" }, { cwd: "D:/Users/A/project" }))
assert.ok(!same({ timeout: 100 }, { timeout: 200 }))
assert.ok(!same({}, { timeout: 100 }))
assert.ok(!same({}, { oauth: false }))
// Deliberate change (2026-12-13): absent oauth and {} collapse — pinned
// schema McpOAuthConfig has no required properties and official docs say
// OAuth is enabled unless oauth is false, so both mean enabled with no
// overrides. false (disabled) and non-empty objects stay distinct.
assert.ok(same({}, { oauth: {} }))
assert.ok(!same({ oauth: false }, { oauth: {} }))
assert.ok(!same({}, { oauth: { scope: "fixture" } }))
assert.ok(!same({ oauth: false }, { oauth: { scope: "fixture" } }))
assert.ok(!same({ cwd: "S:/old/project" }, { cwd: "S:/new/project" }))
assert.ok(same({ b: 1, a: "fixture" }, { a: "fixture", b: 1 }))
assert.ok(!same({ argument: "a\\b" }, { argument: "a/b" }))

// Exercise the CLI in an isolated kit with a stub validator, never the host config.
const fixture = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-synthetic-"))
try {
  const adapter = path.join(fixture, "adapters", "opencode")
  const config = path.join(fixture, "config")
  const source = path.join(fixture, "source.json")
  const put = (file, contents) => {
    fs.mkdirSync(path.dirname(file), { recursive: true })
    fs.writeFileSync(file, contents)
  }
  put(path.join(adapter, "generate.js"), fs.readFileSync(path.join(__dirname, "../adapters/opencode/generate.js")))
  put(path.join(config, "node_modules", "ajv", "dist", "2020.js"),
    "module.exports = class { addSchema() {} compile() { return () => true } }")
  put(path.join(config, "node_modules", "ajv-formats", "index.js"), "module.exports = () => {}")
  put(path.join(config, "scripts", "schema", "opencode-schema.json"), "{}")
  put(path.join(config, "scripts", "schema", "model-schema.json"), "{}")
  put(path.join(fixture, "MANIFEST.json"), JSON.stringify({
    mcp: { source_of_definitions: source, always_on: ["fixture"], configured_off: [] },
    models: { title: "fake", default: "fake" }, agents: { hidden: [], disabled: [] },
    permissions: { deny: [] }, skills: { curated: [] },
  }))
  const run = (url) => {
    put(source, JSON.stringify({ mcp: { servers: { fixture: { url, headers: { Authorization: sentinel } } } } }))
    return spawnSync(process.execPath, [path.join(adapter, "generate.js")], {
      env: { ...process.env, ISTAR_OC_CONFIG: config }, encoding: "utf8",
    })
  }
  const safe = run("https://example.test/?design=compact")
  assert.strictEqual(safe.status, 0, safe.stderr)
  const output = path.join(adapter, "dist", "opencode.fragment.json")
  const fragment = fs.readFileSync(output, "utf8")
  assert.ok(!fragment.includes(sentinel))
  assert.strictEqual(JSON.parse(fragment).mcp.servers.fixture.url, "https://example.test/?design=compact")
  assert.strictEqual(JSON.parse(fragment).mcp.servers.fixture.headers.Authorization, "{env:FIXTURE_AUTHORIZATION}")
  // F9: publish is atomic via <out>.tmp + rename; no tmp remains after a
  // successful run, and a rejected run leaves the previous output intact.
  assert.ok(!fs.existsSync(`${output}.tmp`), "tmp fragment must not remain after success")
  const previousFragment = "previous fragment must remain intact\n"
  put(output, previousFragment)
  const rejectedWithExisting = run(`https://example.test/mcp?%74oken=${sentinel}`)
  assert.notStrictEqual(rejectedWithExisting.status, 0)
  assert.ok(!`${rejectedWithExisting.stdout}${rejectedWithExisting.stderr}`.includes(sentinel))
  assert.strictEqual(fs.readFileSync(output, "utf8"), previousFragment)
  assert.ok(!fs.existsSync(`${output}.tmp`), "tmp fragment must not remain after rejection")
  fs.unlinkSync(output)
  const rejected = run(`https://example.test/mcp?%74oken=${sentinel}`)
  assert.notStrictEqual(rejected.status, 0)
  assert.ok(rejected.stderr.includes("Unsafe or invalid server URL"))
  assert.ok(!rejected.stderr.includes(sentinel))
  assert.ok(!fs.existsSync(output))
} finally {
  fs.rmSync(fixture, { recursive: true, force: true })
}
console.log("synthetic safety checks passed")
