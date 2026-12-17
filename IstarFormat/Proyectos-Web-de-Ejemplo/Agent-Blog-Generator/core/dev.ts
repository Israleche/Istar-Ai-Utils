#!/usr/bin/env bun

import { spawn } from "child_process"
import { watch } from "fs"

// Serve draft posts when running locally
process.env.INCLUDE_DRAFTS = "true"

// Debounce rapid saves, and serialize builds: one in flight, the next queued.
let rebuildTimeout: NodeJS.Timeout | null = null
let buildInFlight = false
let queuedRebuild: string | null = null

const runBuild = async (filename: string) => {
  if (buildInFlight) {
    queuedRebuild = filename
    return
  }
  buildInFlight = true
  console.log(`\n📝 Change detected: ${filename}`)
  console.log("🔄 Rebuilding...")
  try {
    await Bun.$`bun run build`
    console.log("✅ Rebuild complete!")
  } catch (err) {
    console.error("❌ Rebuild failed:", err)
  } finally {
    buildInFlight = false
    const next = queuedRebuild
    queuedRebuild = null
    if (next) await runBuild(next)
  }
}

const debounceRebuild = (filename: string) => {
  if (rebuildTimeout) {
    clearTimeout(rebuildTimeout)
  }

  rebuildTimeout = setTimeout(() => {
    rebuildTimeout = null
    void runBuild(filename)
  }, 300) // Wait 300ms before rebuilding
}

// Initial build
console.log("🔨 Building site...")
await Bun.$`bun run build`

console.log("🚀 Starting dev server...")
console.log("👀 Watching for changes...")

// Start the server with watch mode
const serverProcess = spawn("bun", ["--watch", "core/server.ts"], {
  stdio: "inherit",
})

// Watch content (markdown) and site (presentation) for changes
const watchers = ["./content", "./site"].map((dir) =>
  watch(dir, { recursive: true }, (eventType, filename) => {
    if (!filename) return
    if (dir === "./content" && !filename.endsWith(".md")) return
    debounceRebuild(filename)
  })
)

// Handle cleanup
process.on("SIGINT", () => {
  console.log("\n🛑 Shutting down...")
  if (rebuildTimeout) clearTimeout(rebuildTimeout)
  serverProcess.kill()
  watchers.forEach((watcher) => watcher.close())
  process.exit(0)
})

// Wait for processes
await new Promise(() => {})
