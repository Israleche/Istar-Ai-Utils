import assert from "node:assert/strict"
import { spawn } from "node:child_process"
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { test } from "node:test"
import { pathToFileURL } from "node:url"

test("separate processes serialize capture, promotion, and rollback", async () => {
  const root = mkdtempSync(join(tmpdir(), "istar-memory-concurrent-"))
  try {
    const src = join(root, "src")
    mkdirSync(src)
    cpSync(new URL("../src/memory", import.meta.url), join(src, "memory"), { recursive: true })
    cpSync(new URL("../src/secret-guard.ts", import.meta.url), join(src, "secret-guard.ts"))
    const project = join(root, "project").replaceAll("\\", "/")
    const global = join(root, "global").replaceAll("\\", "/")
    process.env.ISTAROC_GLOBAL_MEMORY_DIR = global
    process.env.ISTAROC_PROJECT_MEMORY_DIR = project
    const modulePath = join(src, "memory", "memory-index.ts")
    writeFileSync(modulePath, readFileSync(modulePath, "utf8").replace('from "node:fs"', 'from "../fault-fs.ts"'))
    writeFileSync(join(src, "fault-fs.ts"), `
import * as fs from "node:fs"
export * from "node:fs"
export const writeFileSync: typeof fs.writeFileSync = ((path: fs.PathOrFileDescriptor, ...args: unknown[]) => {
  if (process.env.FAIL_INDEX && String(path).includes("/MEMORY.md")) {
    delete process.env.FAIL_INDEX
    fs.writeFileSync(path, "partial index")
    if (process.send) process.send("locked")
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 800)
    throw new Error("injected index failure")
  }
  return (fs.writeFileSync as (...args: unknown[]) => void)(path, ...args)
}) as typeof fs.writeFileSync
`)
    const url = pathToFileURL(modulePath).href
    function worker(code: string, fail = false) {
      const child = spawn(process.execPath, ["--input-type=module", "--eval", `const m = await import(${JSON.stringify(url)}); ${code}`], {
        env: { ...process.env, ...(fail ? { FAIL_INDEX: "1" } : {}) },
        stdio: ["ignore", "pipe", "pipe", "ipc"],
      })
      let output = ""
      child.stderr?.on("data", (data: Buffer) => { output += data.toString() })
      const done = new Promise<void>((resolve, reject) => {
        child.on("error", reject)
        child.on("exit", (code) => code === 0 ? resolve() : reject(new Error(`worker exit ${code}: ${output}`)))
      })
      return { child, done }
    }
    const why = JSON.stringify("verified across multiple sessions")
    const reason = JSON.stringify("stable convention verified twice")
    const captures = Array.from({ length: 5 }, (_, i) => worker(`await m.captureMemory("project", "shared", "unique fact number ${i}", ${why})`))
    await Promise.all(captures.map((job) => job.done))
    const inbox = readFileSync(join(project, "inbox", "shared.md"), "utf8")
    for (let i = 0; i < 5; i++) assert.match(inbox, new RegExp(`unique fact number ${i}`))
    const jobs = Array.from({ length: 8 }, (_, i) => worker(`await m.captureMemory("project", "topic-${i}", "zebra${i} panda${i} otter${i}", ${why}); await m.promoteMemory("topic-${i}", ${reason})`))
    await Promise.all(jobs.map((job) => job.done))
    const indexBefore = readFileSync(join(project, "MEMORY.md"), "utf8")
    for (let i = 0; i < 8; i++) assert.match(indexBefore, new RegExp(`topic-${i}\\.md`))
    await worker(`await m.captureMemory("project", "failure", "luminous badger exploration", ${why}); await m.captureMemory("project", "survivor", "orange penguin persistence", ${why})`).done
    const failing = worker(`try { await m.promoteMemory("failure", ${reason}); process.exitCode = 1 } catch (e) { if (!String(e).includes("injected index failure")) throw e }`, true)
    await new Promise<void>((resolve, reject) => {
      failing.child.once("message", () => resolve())
      failing.child.once("exit", () => reject(new Error("failing worker exited before acquiring lock")))
    })
    assert.ok(existsSync(join(project, ".istar-memory.lock")))
    const survivor = worker(`await m.promoteMemory("survivor", ${reason})`)
    await Promise.all([failing.done, survivor.done])
    const indexAfter = readFileSync(join(project, "MEMORY.md"), "utf8")
    for (let i = 0; i < 8; i++) assert.match(indexAfter, new RegExp(`topic-${i}\\.md`))
    assert.match(indexAfter, /survivor\.md/)
    assert.doesNotMatch(indexAfter, /failure\.md/)
    assert.ok(existsSync(join(project, "inbox", "failure.md")))
    assert.ok(!existsSync(join(project, ".istar-memory.lock")))
    const lockPath = join(project, ".istar-memory.lock")
    const holder = worker(`const fs = await import("node:fs"); fs.mkdirSync(${JSON.stringify(lockPath)}); process.send("locked"); const guard = setTimeout(() => process.exit(3), 20000); await new Promise((resolve) => process.once("message", resolve)); clearTimeout(guard); fs.rmdirSync(${JSON.stringify(lockPath)})`)
    await new Promise<void>((resolve, reject) => {
      holder.child.once("message", () => resolve())
      holder.child.once("exit", () => reject(new Error("lock holder exited before acquiring lock")))
    })
    await worker(`try { await m.captureMemory("project", "blocked", "protected pending operation", ${why}); process.exitCode = 1 } catch (e) { if (!String(e).includes("memory lock busy")) throw e }`).done
    assert.ok(existsSync(lockPath), "busy timeout must not remove an active lock")
    holder.child.send("release")
    await holder.done
    assert.ok(!existsSync(lockPath))
  } finally {
    delete process.env.ISTAROC_GLOBAL_MEMORY_DIR
    delete process.env.ISTAROC_PROJECT_MEMORY_DIR
    rmSync(root, { recursive: true, force: true })
  }
})
