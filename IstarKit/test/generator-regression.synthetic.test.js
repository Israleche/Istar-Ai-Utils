const assert = require("assert")
const fs = require("fs")
const os = require("os")
const path = require("path")
const { spawnSync } = require("child_process")
const { redactServerDefinition } = require("../adapters/opencode/generate")

if (process.argv.includes("--require-schema") && !process.env.ISTARKIT_TEST_SCHEMA_DIR) {
  console.error("Schema validation required: ISTARKIT_TEST_SCHEMA_DIR is not set")
  process.exit(1)
}

const secret = "fictional-oauth-secret"
const root = fs.mkdtempSync(path.join(os.tmpdir(), "istarkit-regression-"))
const put = (file, data) => {
  fs.mkdirSync(path.dirname(file), { recursive: true })
  fs.writeFileSync(file, data)
}
try {
  const adapter = path.join(root, "adapters", "opencode")
  const config = path.join(root, "config")
  const source = path.join(root, "source.json")
  const output = path.join(adapter, "dist", "opencode.fragment.json")
  put(path.join(adapter, "generate.js"), fs.readFileSync(path.join(__dirname, "../adapters/opencode/generate.js")))
  // Deliberately simulated validator: this is not official schema validation.
  put(path.join(config, "node_modules", "ajv", "dist", "2020.js"), `
    module.exports = class {
      addSchema() {}
      compile(schema) {
        const validate = () => {
          validate.errors = [{ instancePath: "/fictional-oauth-secret", message: "fictional-oauth-secret" }]
          return !schema.reject
        }
        return validate
      }
    }`)
  put(path.join(config, "node_modules", "ajv-formats", "index.js"), "module.exports = () => {}")
  const schema = path.join(config, "scripts", "schema", "opencode-schema.json")
  put(schema, JSON.stringify({ reject: true }))
  put(path.join(config, "scripts", "schema", "model-schema.json"), "{}")
  put(path.join(root, "MANIFEST.json"), JSON.stringify({
    mcp: { source_of_definitions: source, always_on: ["fictional"], configured_off: [] },
    models: { title: "fake/model", default: "fake/model" }, agents: { hidden: [], disabled: [] },
    permissions: { deny: [] }, skills: { curated: [] },
  }))
  put(source, JSON.stringify({ mcp: { servers: {
    fictional: { type: "remote", url: "https://example.test", oauth: { client_secret: secret } },
  } } }))
  const previous = "previous output must remain byte-identical\n"
  put(output, previous)
  // Simulated runs must not inherit NODE_PATH: a real AJV reachable via
  // NODE_PATH would be loaded by generate.js before the configRoot stub
  // and make the simulated-invalid case pass. Real-schema runs keep it.
  const run = (inheritNodePath = false) => {
    const env = { ...process.env, ISTAR_OC_CONFIG: config }
    if (!inheritNodePath) delete env.NODE_PATH
    return spawnSync(process.execPath, [path.join(adapter, "generate.js")], {
      env, encoding: "utf8",
    })
  }
  const invalid = run()
  assert.notStrictEqual(invalid.status, 0)
  assert.ok(!`${invalid.stdout}${invalid.stderr}`.includes(secret), "validation logs leaked input")
  assert.strictEqual(fs.readFileSync(output, "utf8"), previous, "validation failure changed existing output")
  put(source, `{"fictional-oauth-secret": invalid}`)
  const malformed = run()
  assert.notStrictEqual(malformed.status, 0)
  assert.ok(!`${malformed.stdout}${malformed.stderr}`.includes(secret), "JSON error leaked input")
  assert.strictEqual(fs.readFileSync(output, "utf8"), previous)
  put(source, JSON.stringify({ mcp: { servers: {
    fictional: { type: "remote", url: "https://example.test", oauth: { client_secret: secret } },
  } } }))
  put(schema, "{}")
  const valid = run()
  assert.strictEqual(valid.status, 0, valid.stderr)
  const fragment = fs.readFileSync(output, "utf8")
  assert.ok(!fragment.includes(secret), "OAuth credential leaked")
  assert.strictEqual(JSON.parse(fragment).mcp.servers.fictional.oauth.client_secret, "{env:FICTIONAL_CLIENT_SECRET}")
  assert.strictEqual(redactServerDefinition({ oauth: { clientSecret: secret } }, "fictional").oauth.clientSecret,
    "{env:FICTIONAL_CLIENT_SECRET}")
  assert.strictEqual(redactServerDefinition({ oauth: { client_id: "{env:CLIENT_ID}" } }, "fictional").oauth.client_id,
    "{env:CLIENT_ID}")
  assert.throws(() => redactServerDefinition({ oauth: { nested: { token: secret } } }, "fictional"))
  assert.throws(() => redactServerDefinition({ oauth: { clientSecret: { value: secret } } }, "fictional"))
  assert.throws(() => redactServerDefinition({ oauth: { redirect_uri: `https://example.test/?token=${secret}` } }, "fictional"))
  assert.strictEqual(redactServerDefinition({ oauth: false }, "fictional").oauth, false)
  fs.unlinkSync(schema)
  const missingSchema = run()
  assert.notStrictEqual(missingSchema.status, 0)
  assert.strictEqual(fs.readFileSync(output, "utf8"), fragment)
  console.log("synthetic regression checks passed (simulated validator)")

  const real = process.env.ISTARKIT_TEST_SCHEMA_DIR
  if (real) {
    // Prior isolated-fixture layout: schemas + node_modules in one directory.
    // Repo pin layout: schemas in IstarKit/test/schemas/, AJV in
    // IstarKit/node_modules (installed by `npm ci --prefix IstarKit`).
    const ajvBase = fs.existsSync(path.join(real, "node_modules", "ajv"))
      ? path.join(real, "node_modules", "ajv", "dist", "2020")
      : path.join(__dirname, "..", "node_modules", "ajv", "dist", "2020")
    const formatsBase = fs.existsSync(path.join(real, "node_modules", "ajv-formats"))
      ? path.join(real, "node_modules", "ajv-formats")
      : path.join(__dirname, "..", "node_modules", "ajv-formats")
    put(path.join(config, "node_modules", "ajv", "dist", "2020.js"),
      `module.exports = require(${JSON.stringify(ajvBase)})`)
    put(path.join(config, "node_modules", "ajv-formats", "index.js"),
      `module.exports = require(${JSON.stringify(formatsBase)})`)
    put(schema, fs.readFileSync(path.join(real, "opencode-schema.json")))
    put(path.join(config, "scripts", "schema", "model-schema.json"),
      fs.readFileSync(path.join(real, "model-schema.json")))
    const official = run(true)
    assert.strictEqual(official.status, 0, official.stderr)
    const before = fs.readFileSync(output, "utf8")
    assert.ok(!before.includes(secret))
    const manifestFile = path.join(root, "MANIFEST.json")
    const manifest = JSON.parse(fs.readFileSync(manifestFile, "utf8"))
    manifest.settings = { model: 123 }
    put(manifestFile, JSON.stringify(manifest))
    const rejected = run(true)
    assert.notStrictEqual(rejected.status, 0)
    assert.strictEqual(fs.readFileSync(output, "utf8"), before)
    console.log("supplied schema and AJV regression checks passed (provenance not verified)")
  } else {
    console.log("official schema and AJV not tested: ISTARKIT_TEST_SCHEMA_DIR not set")
  }
} finally {
  fs.rmSync(root, { recursive: true, force: true })
}
