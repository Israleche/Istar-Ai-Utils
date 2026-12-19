import { execFileSync } from "node:child_process"
import { statfsSync } from "node:fs"
import os from "node:os"

export type SystemSnapshot = {
  platform: string
  release: string
  arch: string
  cpu: string
  cores: number
  memoryTotalGb: number
  memoryFreeGb: number
  hostname: string
  user: string
  shell: string
  timezone: string
  uptimeHours: number
  disks: string[]
  git: string
}

export type NetworkSnapshot = {
  online: boolean
  latencyMs?: number
  target?: string
}

export function gb(bytes: number): number {
  return Math.round((bytes / 1024 ** 3) * 10) / 10
}

/** Whole hours from an uptime in seconds (`os.uptime()` reports seconds). */
export function uptimeHours(seconds: number): number {
  return Math.round(seconds / 3600)
}

export function systemSnapshot(directory?: string): SystemSnapshot {
  let cpu = "unknown"
  try {
    cpu = os.cpus()[0]?.model ?? "unknown"
  } catch {
    cpu = "unknown"
  }

  const disks: string[] = []
  for (const drive of ["C:\\", "S:\\"]) {
    try {
      const stats = statfsSync(drive)
      disks.push(`${drive} ${gb(stats.bavail * stats.bsize)}/${gb(stats.blocks * stats.bsize)} GB`)
    } catch {
      // Drive may not exist on this machine.
    }
  }

  let git = ""
  if (directory) {
    try {
      const branch = execFileSync("git", ["-C", directory, "rev-parse", "--abbrev-ref", "HEAD"], {
        encoding: "utf8",
        timeout: 1500,
        stdio: ["ignore", "pipe", "ignore"],
      }).trim()
      const status = execFileSync("git", ["-C", directory, "status", "--porcelain"], {
        encoding: "utf8",
        timeout: 1500,
        stdio: ["ignore", "pipe", "ignore"],
      }).trim()
      git = status ? `${branch} (dirty ${status.split("\n").length})` : `${branch} (clean)`
    } catch {
      git = ""
    }
  }

  return {
    platform: os.platform(),
    release: os.release(),
    arch: os.arch(),
    cpu,
    cores: os.cpus().length,
    memoryTotalGb: gb(os.totalmem()),
    memoryFreeGb: gb(os.freemem()),
    hostname: os.hostname(),
    user: (() => {
      try {
        return os.userInfo().username
      } catch {
        return "unknown"
      }
    })(),
    shell: process.env.SHELL ?? process.env.ComSpec ?? "unknown",
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    uptimeHours: uptimeHours(os.uptime()),
    disks,
    git,
  }
}

export async function networkSnapshot(timeoutMs = 2000): Promise<NetworkSnapshot> {
  const target = "https://opencode.ai/"
  const start = Date.now()
  try {
    const response = await fetch(target, { method: "HEAD", signal: AbortSignal.timeout(timeoutMs) })
    return { online: response.status < 500, latencyMs: Date.now() - start, target }
  } catch {
    return { online: false, target }
  }
}
