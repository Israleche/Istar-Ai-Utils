import assert from "node:assert/strict"
import { test } from "node:test"
import { cpSync, linkSync, mkdtempSync, readFileSync, rmSync, writeFileSync, mkdirSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { pathToFileURL } from "node:url"

import { formatFindings, inspectConfig } from "../src/config-doctor.ts"
import { formatInventory, normalizeTopic } from "../src/inventory.ts"
import { formatRuntimeContext } from "../src/runtime-context.ts"
import { checkGitignore, gitignorePathFor, redactSecrets, scanLiteralSecrets } from "../src/secret-guard.ts"
import { uptimeHours } from "../src/system-info.ts"
import { archiveMemory, discardInbox, formatIndex, parseIndex, promoteMemory, statusOfFiles } from "../src/memory/memory-index.ts"
import { validateCapture, validatePromote, validateWrite } from "../src/memory/gates.ts"
import { isWritableTopic, layerOf, GLOBAL_MEMORY_DIR, PROJECT_MEMORY_DIR } from "../src/memory/layers.ts"
import { delegateAdvisor, formatContextBudget, formatMcpPresetStatus, formatMemoryLint, suggestMemory, worktreeHelper } from "../src/p1.ts"

const manifest = {
  version: "1.0.0",
  default_agent: "IstarCode",
  models: { default: "opencode/hy4-flash-free", title: "opencode/mimo-v2.6-flash-free", alive: ["opencode/hy4-flash-free"], dead: ["opencode/nemotron-3-ultra-free"] },
  agents: { ids: ["IstarCode", "explore"], hidden: ["explore"], disabled: ["build"], canonical_distribution: "./Agents/agents" },
  skills: { curated: ["git"], hidden_local: ["opencode-cli"], sources: {} },
  permissions: { deny: [{ action: "read", resource: "*.env*" }, { action: "edit", resource: "**/secrets/*" }] },
  plugins: ["opencode-token-tracker@2.0.0"],
}

test("memory mutations reject topic traversal before filesystem access", async () => {
  for (const topic of ["../outside", "..\\outside", "/absolute", "a/b", ""]) {
    await assert.rejects(async () => promoteMemory(topic, "a sufficiently long reason"), /topic must/)
    await assert.rejects(async () => discardInbox(topic), /topic must/)
    await assert.rejects(async () => archiveMemory(topic), /topic must/)
  }
})

test("config doctor flags deprecated fields, numeric timeouts and dead model", () => {
  const config = {
    autoupdate: "notify",
    model: "opencode/nemotron-3-ultra-free",
    agents: { title: { model: "opencode/mimo-v2.6-flash-free" } },
    mcp: {
      firecrawl: { type: "remote", url: "https://mcp.firecrawl.dev/mcp" },
      servers: { context7: { type: "local", command: ["npx"], timeout: 120000 } },
    },
    compaction: { reserved: 15000 },
    permissions: [{ action: "*", resource: "*", effect: "allow" }],
    plugins: [],
  }
  const findings = inspectConfig(config, JSON.stringify(config, null, 2), manifest, "config.json")
  const codes = findings.map((f) => f.code)
  for (const code of ["deprecated-field", "legacy-mcp", "deprecated-compaction", "numeric-timeout", "dead-default-model", "missing-deny"]) {
    assert.ok(codes.includes(code), `missing code ${code}`)
  }
  assert.match(formatFindings(findings), /summary:/)
})

test("config doctor reports ok for a clean config", () => {
  const config = {
    model: "opencode/hy4-flash-free",
    agents: { title: { model: "opencode/mimo-v2.6-flash-free" } },
    mcp: { servers: { context7: { type: "local", command: ["npx"], timeout: { catalog: 1000 } } } },
    permissions: [
      { action: "*", resource: "*", effect: "allow" },
      { action: "read", resource: "*.env*", effect: "deny" },
      { action: "edit", resource: "**/secrets/*", effect: "deny" },
    ],
    plugins: ["opencode-token-tracker@2.0.0"],
  }
  const findings = inspectConfig(config, JSON.stringify(config), manifest, "config.json")
  assert.deepEqual(findings.map((f) => f.code), ["ok"])
})

test("config doctor reports a load error instead of ok when manifest/config were not read", () => {
  const findings = inspectConfig({}, "", {}, "config.json", "ENOENT: no such file or directory, open 'config.json'")
  const load = findings.find((f) => f.code === "config-load-error")
  assert.ok(load, "expected a config-load-error finding")
  assert.equal(load.severity, "error")
  assert.equal(load.location, "config.json")
  assert.match(load.message, /ENOENT/)
  assert.ok(!findings.some((f) => f.code === "ok"), "a failed load must not look like a healthy config")
})

test("secret guard ignores substitution strings and flags literals", () => {
  const safe = 'Authorization": "Bearer {file:C:/secrets/tavily.key}"\napiKey": "{env:TAVILY_KEY}"'
  assert.deepEqual(scanLiteralSecrets(safe, "config.json"), [])
  const unsafe = 'Authorization": "Bearer sk-abcdefghijklmnopqrstuvwxyz"\nkey": "sk-abcdefghijklmnopqrstuvwxyz"'
  assert.ok(scanLiteralSecrets(unsafe, "config.json").length >= 1)
  assert.equal(scanLiteralSecrets('other: "{env:VAR}" Authorization: "Bearer sk-abcdefghijklmnopqrstuvwxyz"', "config.json").length, 1)
  assert.ok(!redactSecrets('API_KEY="abcdefghijklmnop"').includes("abcdefghijklmnop"))
  assert.equal(scanLiteralSecrets("API_KEY=abcdefghijklmnop", "config").length, 1)
  assert.ok(!redactSecrets("API_KEY=abcdefghijklmnop").includes("abcdefghijklmnop"))
  assert.equal(scanLiteralSecrets("api_key=abc#resto12345", "config").length, 1)
  assert.ok(!redactSecrets("api_key=abc#resto12345").includes("abc#resto12345"))
  assert.equal(scanLiteralSecrets("api_key=abc#resto", "config").length, 1)
  assert.ok(!redactSecrets("api_key=abc#resto").includes("abc#resto"))
  assert.ok(!redactSecrets("api_key=abcdefghijklmnop#sufijo-secreto").includes("sufijo-secreto"))
  assert.deepEqual(checkGitignore("node_modules/\nsecrets/\n", ".gitignore").map((f) => f.severity), ["info"])
  assert.deepEqual(checkGitignore("node_modules/\n", ".gitignore").map((f) => f.severity), ["warn"])
})

test("secret guard covers password/token/userinfo/basic/jwt forms and spares prose and placeholders", () => {
  const forms: Array<[string, string]> = [
    ["password=synthetic-password-value1", "synthetic-password-value1"],
    ["token: synthetic-token-value-123", "synthetic-token-value-123"],
    ['"client_secret": "synthetic-client-secret-1"', "synthetic-client-secret-1"],
    ["access_token=synthetic-access-value-9", "synthetic-access-value-9"],
    ["postgres://user:synthetic-pass-value@db.example.test/app", "synthetic-pass-value"],
    ["Authorization: Basic c3ludGV0aWMtYmFzaWMtdmFsdWU=", "c3ludGV0aWMtYmFzaWMtdmFsdWU="],
    [
      "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzeW50aGV0aWMifQ.signaturepart123",
      "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzeW50aGV0aWMifQ.signaturepart123",
    ],
  ]
  for (const [line, value] of forms) {
    assert.equal(scanLiteralSecrets(line, "config").length, 1, `expected one finding for: ${line}`)
    assert.ok(!redactSecrets(line).includes(value), `redaction leaked value in: ${line}`)
  }
  // Negative controls: the word alone without an assignment, and exact
  // {env:...}/{file:...} placeholders, must not be flagged or rewritten.
  assert.deepEqual(scanLiteralSecrets("the token bucket refills over time", "config"), [])
  assert.deepEqual(scanLiteralSecrets("passwords are hashed with a strong KDF", "config"), [])
  const placeholders =
    'url=https://{env:U}:{env:P}@example.test password="{env:DB_PASS}" Authorization: Basic {env:BASIC} token={env:API_TOKEN}'
  assert.deepEqual(scanLiteralSecrets(placeholders, "config.json"), [])
  assert.ok(redactSecrets(placeholders).includes("{env:DB_PASS}"))
  assert.ok(redactSecrets(placeholders).includes("{env:API_TOKEN}"))
})

test("inventory normalizes topics and renders the requested section", () => {
  assert.equal(normalizeTopic("MCP"), "mcp")
  assert.equal(normalizeTopic("unknown"), "all")
  assert.match(formatInventory(manifest, "agents"), /default agent: IstarCode/)
  assert.match(formatInventory(manifest, "mcp"), /always on/)
})

test("runtime context includes laptop, network, git and inventory facts", () => {
  const output = formatRuntimeContext({
    version: "2.0.27",
    directory: "S:/Proyectos/Istar-Ai-Utils",
    agent: "IstarCode",
    model: "opencode/hy4-flash-free",
    mcpConnected: ["context7"],
    system: {
      platform: "win32",
      release: "10.0.19045",
      arch: "x64",
      cpu: "AMD Ryzen 9 5900X",
      cores: 12,
      memoryTotalGb: 32,
      memoryFreeGb: 12.5,
      hostname: "ISTAR-PC",
      user: "isral",
      shell: "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
      timezone: "America/Bogota",
      uptimeHours: 14,
      disks: ["C:\\ 40/500 GB", "S:\\ 120/2000 GB"],
      git: "main (dirty 3)",
    },
    network: { online: true, latencyMs: 120, target: "https://opencode.ai/" },
    inventory: { plugins: 6, skills: 11, agents: 33, hiddenAgents: 12 },
  })
  assert.match(output, /system: win32 10\.0\.19045 x64 · 12 cores/)
  assert.match(output, /memory: 12\.5\/32 GB free · uptime 14h · ISTAR-PC · isral/)
  assert.match(output, /disk: C:\\ 40\/500 GB · S:\\ 120\/2000 GB/)
  assert.match(output, /network: online \(opencode\.ai 120 ms\)/)
  assert.match(output, /git: main \(dirty 3\)/)
  assert.match(output, /inventory: plugins 6 · skills 11 curated · agents 33 \(12 hidden\)/)
  assert.ok(!output.includes("undefined"))
})

test("memory index parses and formats the same paths", () => {
  const paths = [`${GLOBAL_MEMORY_DIR}/user_preferences.md`, `${PROJECT_MEMORY_DIR}/istarkit.md`]
  assert.deepEqual(parseIndex(formatIndex(paths)), paths)
  assert.ok(statusOfFiles().length >= 6)
  assert.equal(layerOf(paths[0]), "user")
  assert.equal(layerOf(paths[1]), "project")
})

test("memory write gates reject session, bad topics, long content and secrets", () => {
  assert.equal(validateWrite("session", "note", "fact").ok, false)
  assert.equal(validateWrite("project", "Bad Topic", "fact").ok, false)
  assert.equal(validateWrite("project", "note", Array.from({ length: 6 }, (_, i) => `line ${i}`).join("\n")).ok, false)
  assert.equal(validateWrite("project", "note", "Bearer sk-abcdefghijklmnopqrstuvwxyz").ok, false)
  assert.equal(validateWrite("user", "my-preference", "Prefer Spanish replies").ok, true)
  assert.equal(isWritableTopic(`${PROJECT_MEMORY_DIR}/note.md`), true)
  assert.equal(isWritableTopic(`${PROJECT_MEMORY_DIR}/MEMORY.md`), false)
})

test("capture and promotion require an explicit reason", () => {
  assert.equal(validateCapture("project", "stable-fact", "Default model is hy4-flash-free", "x").ok, false)
  assert.equal(validateCapture("project", "stable-fact", "Default model is hy4-flash-free", " verified twice in logs ").ok, true)
  assert.equal(validatePromote("because").ok, false)
  assert.equal(validatePromote("stable preference observed twice").ok, true)
  assert.equal(validateCapture("project", "stable-fact", "A durable fact", "verified twice\n- injected fact").ok, false)
  assert.equal(validateCapture("project", "stable-fact", "A durable fact", "Bearer sk-abcdefghijklmnopqrstuvwxyz").ok, false)
  assert.equal(validatePromote("stable reason\n- injected fact").ok, false)
  assert.equal(validatePromote("Bearer sk-abcdefghijklmnopqrstuvwxyz").ok, false)
})

test("isolated capture promotion recall digest duplicates and archival safety", async () => {
  const root = mkdtempSync(join(tmpdir(), "istar-memory-test-"))
  try {
    const src = join(root, "src")
    mkdirSync(src)
    cpSync(new URL("../src/memory", import.meta.url), join(src, "memory"), { recursive: true })
    cpSync(new URL("../src/secret-guard.ts", import.meta.url), join(src, "secret-guard.ts"))
    const global = join(root, "global").replaceAll("\\", "/")
    const project = join(root, "project").replaceAll("\\", "/")
    process.env.ISTAROC_GLOBAL_MEMORY_DIR = global
    process.env.ISTAROC_PROJECT_MEMORY_DIR = project
    const memory = await import(pathToFileURL(join(src, "memory", "memory-index.ts")).href)
    mkdirSync(project, { recursive: true })
    const indexPath = join(project, "MEMORY.md")
    writeFileSync(indexPath, "original index contents")
    await assert.rejects(async () => memory.archiveMemory("memory"), /reserved|index/i)
    assert.equal(readFileSync(indexPath, "utf8"), "original index contents")
    await assert.rejects(async () => memory.captureMemory("project", "memory", "an ordinary persistent fact", "verified across multiple sessions"), /reserved|index/i)
    const aliasPath = join(project, "alias.md")
    linkSync(indexPath, aliasPath)
    await assert.rejects(async () => memory.archiveMemory("alias"), /identifies the memory index/)
    assert.equal(readFileSync(indexPath, "utf8"), "original index contents")
    const fact = "quartz badger maintains durable navigation preference"
    await memory.captureMemory("project", "limit", "one fact\ntwo facts\nthree facts", "verified across multiple sessions")
    const limitPath = join(project, "inbox", "limit.md")
    const beforeLimit = readFileSync(limitPath, "utf8")
    await assert.rejects(async () => memory.captureMemory("project", "limit", "four facts\nfive facts\nsix facts", "verified across multiple sessions"), /at most 5/)
    assert.equal(readFileSync(limitPath, "utf8"), beforeLimit)
    await memory.captureMemory("project", "example", fact, "verified across multiple sessions")
    const first = await memory.promoteMemory("example", "stable preference verified twice")
    assert.match(memory.searchMemory("quartz badger")[0].text, /quartz badger/)
    assert.match(memory.formatDigest(), /quartz badger/)
    assert.ok(memory.findDuplicate(fact))
    await memory.captureMemory("project", "second", `${fact}\nanother entirely different durable preference`, "verified across multiple sessions")
    await assert.rejects(async () => memory.promoteMemory("second", "stable preference verified twice"), /similar fact/)
    assert.ok(readFileSync(join(project, "inbox", "second.md"), "utf8"))
    await memory.captureMemory("project", "example", "different otter persistence convention", "verified across multiple sessions")
    const second = await memory.promoteMemory("example", "stable convention verified twice")
    assert.notEqual(first.archivedInbox, second.archivedInbox)
    assert.match(readFileSync(first.archivedInbox, "utf8"), /quartz badger/)
    assert.match(readFileSync(second.archivedInbox, "utf8"), /different otter/)
    const archivedFirst = await memory.archiveMemory("example")
    await memory.captureMemory("project", "example", "sapphire otter winter convention", "verified across multiple sessions")
    await memory.promoteMemory("example", "stable convention verified twice")
    const archivedSecond = await memory.archiveMemory("example")
    assert.notEqual(archivedFirst.archivePath, archivedSecond.archivePath)
    assert.match(readFileSync(archivedFirst.archivePath, "utf8"), /quartz badger/)
    assert.match(readFileSync(archivedSecond.archivePath, "utf8"), /sapphire otter/)
    await memory.captureMemory("project", "discard", "first discard record", "verified across multiple sessions")
    const discardedFirst = await memory.discardInbox("discard")
    await memory.captureMemory("project", "discard", "second discard record", "verified across multiple sessions")
    const discardedSecond = await memory.discardInbox("discard")
    assert.notEqual(discardedFirst, discardedSecond)
    assert.match(readFileSync(discardedFirst, "utf8"), /first discard/)
    await memory.captureMemory("project", "tampered", "safe durable content", "verified across multiple sessions")
    writeFileSync(join(project, "inbox", "tampered.md"), "# tampered\n\nLayer: project\nWhy: verified twice\n\n- Bearer sk-abcdefghijklmnopqrstuvwxyz\n")
    await assert.rejects(async () => memory.promoteMemory("tampered", "stable convention verified twice"), /credential/)
    await assert.rejects(async () => memory.promoteMemory("tampered", "stable reason\n- injected"), /control/)
  } finally {
    delete process.env.ISTAROC_GLOBAL_MEMORY_DIR
    delete process.env.ISTAROC_PROJECT_MEMORY_DIR
    rmSync(root, { recursive: true, force: true })
  }
})

test("layer isolation, intra-candidate duplicates and failed promotion rollback", async () => {
  const root = mkdtempSync(join(tmpdir(), "istar-memory-fault-"))
  const fault = globalThis as typeof globalThis & { memoryFault?: string }
  try {
    const src = join(root, "src")
    mkdirSync(src)
    cpSync(new URL("../src/memory", import.meta.url), join(src, "memory"), { recursive: true })
    cpSync(new URL("../src/secret-guard.ts", import.meta.url), join(src, "secret-guard.ts"))
    const global = join(root, "global").replaceAll("\\", "/")
    const project = join(root, "project").replaceAll("\\", "/")
    process.env.ISTAROC_GLOBAL_MEMORY_DIR = global
    process.env.ISTAROC_PROJECT_MEMORY_DIR = project
    const modulePath = join(src, "memory", "memory-index.ts")
    const original = readFileSync(modulePath, "utf8")
    writeFileSync(modulePath, original.replace('from "node:fs"', 'from "../fault-fs.ts"'))
    writeFileSync(join(src, "fault-fs.ts"), `
import * as fs from "node:fs"
export * from "node:fs"
function fail(kind: string, path: fs.PathLike) {
  const state = globalThis as typeof globalThis & { memoryFault?: string }
  if (state.memoryFault === kind && String(path).includes(kind === "index" ? "/MEMORY.md" : "/fault.md")) {
    delete state.memoryFault
    if (kind === "index") fs.writeFileSync(path, "partially written index")
    else fs.unlinkSync(path)
    throw new Error("injected " + kind)
  }
}
export const writeFileSync: typeof fs.writeFileSync = ((path: fs.PathOrFileDescriptor, ...args: unknown[]) => {
  const state = globalThis as typeof globalThis & { memoryFault?: string }
  if (state.memoryFault === "archive-index-rollback" && String(path).includes("/MEMORY.md")) {
    fs.writeFileSync(path, "truncated index")
    throw new Error("injected persistent index failure")
  }
  if (state.memoryFault === "target-rollback" && String(path).endsWith("/recovery.md")) {
    fs.writeFileSync(path, "truncated target")
    throw new Error("injected target rollback failure")
  }
  if (state.memoryFault === "capture-rollback" && String(path).endsWith("/capture-failure.md")) {
    fs.writeFileSync(path, "truncated inbox")
    throw new Error("injected capture rollback failure")
  }
  if (typeof path !== "number") fail("index", path)
  return (fs.writeFileSync as (...args: unknown[]) => void)(path, ...args)
}) as typeof fs.writeFileSync
export const appendFileSync: typeof fs.appendFileSync = ((path: fs.PathOrFileDescriptor, ...args: unknown[]) => {
  const state = globalThis as typeof globalThis & { memoryFault?: string }
  if ((state.memoryFault === "capture-partial" || state.memoryFault === "capture-rollback") && String(path).endsWith("/capture-failure.md")) {
    if (state.memoryFault === "capture-partial") delete state.memoryFault
    fs.appendFileSync(path, "partial write")
    throw new Error("injected capture append failure")
  }
  if (state.memoryFault === "target-rollback" && String(path).endsWith("/recovery.md")) {
    fs.writeFileSync(path, "partially written target")
    throw new Error("injected target append failure")
  }
  return (fs.appendFileSync as (...args: unknown[]) => void)(path, ...args)
}) as typeof fs.appendFileSync
export const unlinkSync: typeof fs.unlinkSync = (path) => { fail("unlink", path); fs.unlinkSync(path) }
`)
    const memory = await import(pathToFileURL(modulePath).href)
    const why = "verified across multiple sessions"
    const reason = "stable convention verified twice"
    await memory.captureMemory("project", "capture-failure", "original verified inbox fact", why)
    const capturePath = join(project, "inbox", "capture-failure.md")
    const originalCapture = readFileSync(capturePath, "utf8")
    fault.memoryFault = "capture-partial"
    await assert.rejects(async () => memory.captureMemory("project", "capture-failure", "another durable captured fact", why), /injected capture append/)
    assert.equal(readFileSync(capturePath, "utf8"), originalCapture)
    fault.memoryFault = "capture-rollback"
    let captureError = ""
    try { await memory.captureMemory("project", "capture-failure", "another durable captured fact", why) } catch (error) { captureError = String(error) }
    delete fault.memoryFault
    assert.match(captureError, /rollback incomplete/)
    const captureBackup = captureError.match(/target=([^,;]+)/)?.[1]
    assert.ok(captureBackup)
    assert.equal(readFileSync(captureBackup, "utf8"), originalCapture)
    await memory.captureMemory("user", "shared", "aquamarine user navigation preference", why)
    await assert.rejects(async () => memory.captureMemory("machine", "shared", "different machine toolchain convention", why), /layer/i)
    await memory.promoteMemory("shared", reason)
    await memory.captureMemory("machine", "shared", "different machine toolchain convention", why)
    await assert.rejects(async () => memory.promoteMemory("shared", reason), /layer/i)
    await memory.captureMemory("project", "internal-duplicates", "luminous sparrow navigation protocol\nluminous sparrow navigation protocol", why)
    await assert.rejects(async () => memory.promoteMemory("internal-duplicates", reason), /similar fact/i)
    for (const kind of ["index", "unlink"]) {
      if (kind === "unlink") {
        await memory.captureMemory("project", "fault", "original steadfast pelican configuration", why)
        await memory.promoteMemory("fault", reason)
      }
      await memory.captureMemory("project", "fault", `unique ${kind} failure recovery invariant`, why)
      const inbox = join(project, "inbox", "fault.md")
      const index = join(project, "MEMORY.md")
      const target = join(project, "fault.md")
      const beforeInbox = readFileSync(inbox, "utf8")
      const beforeIndex = readFileSync(index, "utf8")
      const beforeTarget = kind === "unlink" ? readFileSync(target, "utf8") : null
      fault.memoryFault = kind
      await assert.rejects(async () => memory.promoteMemory("fault", reason), /injected/)
      assert.equal(readFileSync(inbox, "utf8"), beforeInbox)
      assert.equal(readFileSync(index, "utf8"), beforeIndex)
      if (beforeTarget !== null) assert.equal(readFileSync(target, "utf8"), beforeTarget)
      assert.equal(memory.searchMemory(`unique ${kind} failure recovery invariant`).length, 0)
      await memory.discardInbox("fault")
    }
    await memory.captureMemory("project", "recovery", "original sapphire meadow convention", why)
    await memory.promoteMemory("recovery", reason)
    await memory.captureMemory("project", "recovery", "distinct granite walrus preference", why)
    const targetPath = join(project, "recovery.md")
    const indexPath = join(project, "MEMORY.md")
    const originalTarget = readFileSync(targetPath, "utf8")
    const originalIndex = readFileSync(indexPath, "utf8")
    fault.memoryFault = "target-rollback"
    let promotionError = ""
    try { await memory.promoteMemory("recovery", reason) } catch (error) { promotionError = String(error) }
    delete fault.memoryFault
    assert.match(promotionError, /rollback incomplete/)
    const promotionTargetBackup = promotionError.match(/target=([^,;]+)/)?.[1]
    const promotionIndexBackup = promotionError.match(/index=([^,;]+)/)?.[1]
    assert.ok(promotionTargetBackup && promotionIndexBackup)
    assert.equal(readFileSync(promotionTargetBackup, "utf8"), originalTarget)
    assert.equal(readFileSync(promotionIndexBackup, "utf8"), originalIndex)
    writeFileSync(targetPath, originalTarget)
    fault.memoryFault = "archive-index-rollback"
    let archiveError = ""
    try { await memory.archiveMemory("recovery") } catch (error) { archiveError = String(error) }
    delete fault.memoryFault
    assert.match(archiveError, /rollback incomplete/)
    const archiveIndexBackup = archiveError.match(/index=([^,;]+)/)?.[1]
    const archiveTargetBackup = archiveError.match(/target=([^,;]+)/)?.[1]
    assert.ok(archiveIndexBackup && archiveTargetBackup)
    assert.equal(readFileSync(archiveIndexBackup, "utf8"), originalIndex)
    assert.equal(readFileSync(archiveTargetBackup, "utf8"), originalTarget)
  } finally {
    delete fault.memoryFault
    delete process.env.ISTAROC_GLOBAL_MEMORY_DIR
    delete process.env.ISTAROC_PROJECT_MEMORY_DIR
    rmSync(root, { recursive: true, force: true })
  }
})

test("context budget and MCP preset status render counts", () => {
  assert.match(formatContextBudget({ skills: 11, mcp: 5, agents: 33, tools: 45 }), /rough per-step catalog cost: ~\d+ tokens/)
  assert.match(formatMcpPresetStatus(manifest, { mcp: { servers: {} } }), /MCP preset status/)
})

test("advisor, worktree and memory lint helpers render guidance", () => {
  assert.match(delegateAdvisor("hay un bug y necesito causa raíz"), /debugger/)
  assert.match(worktreeHelper("feature-x"), /git worktree add/)
  assert.match(formatMemoryLint("indexed files: 6\ninbox entries: 2", 25), /WARN/)
})

test("memory suggestions and machine layer gates work", () => {
  assert.match(suggestMemory("solo progreso de esta sesión", "temporal", null), /DISCARD/)
  assert.match(suggestMemory("la ruta del SDK de Android es C:/Users/isral/Android/Sdk", "verificado dos veces", null), /KEEP/)
  assert.equal(validateCapture("machine", "toolchain-fact", "cargo en .cargo/bin", "ruta verificada").ok, true)
})

test("runtime context stays compact and caps the MCP list", () => {
  const output = formatRuntimeContext({
    version: "2.0.27",
    directory: "S:/Proyectos/Istar-Ai-Utils",
    agent: "IstarCode",
    model: "opencode/hy4-flash-free",
    mcpConnected: ["a", "b", "c", "d", "e", "f", "g", "h", "i"],
  })
  assert.match(output, /runtime: OpenCode 2\.0\.27/)
  assert.match(output, /mcp: 8 connected/)
  assert.ok(!output.includes(", i"))
})

test("uptime converts seconds to hours and the gitignore sits next to json or jsonc", () => {
  assert.equal(uptimeHours(0), 0)
  assert.equal(uptimeHours(7200), 2)
  assert.equal(uptimeHours(3599), 1)
  assert.equal(gitignorePathFor("C:/cfg/opencode.json"), "C:/cfg/.gitignore")
  assert.equal(gitignorePathFor("C:/cfg/opencode.jsonc"), "C:/cfg/.gitignore")
  assert.equal(gitignorePathFor("opencode.json"), ".gitignore")
  assert.equal(gitignorePathFor("C:/cfg/other.json"), "")
})
