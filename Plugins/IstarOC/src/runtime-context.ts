import type { NetworkSnapshot, SystemSnapshot } from "./system-info.ts"

export type RuntimeInput = {
  version?: string
  directory?: string
  project?: string
  agent?: string
  model?: string
  mcpConnected?: string[]
  branch?: string
  dirty?: boolean
  system?: SystemSnapshot
  network?: NetworkSnapshot
  inventory?: {
    plugins?: number
    skills?: number
    agents?: number
    hiddenAgents?: number
  }
  git?: string
}

function clip(value: string, max: number): string {
  return value.length > max ? `${value.slice(0, max)}…` : value
}

export function formatRuntimeContext(input: RuntimeInput): string {
  const mcp = (input.mcpConnected ?? []).slice(0, 8)
  const lines = [
    `runtime: OpenCode ${input.version ?? "unknown"}`,
    `location: ${input.directory ?? "unknown"}${input.project ? ` (project ${input.project})` : ""}`,
    `agent/model: ${input.agent ?? "unknown"} / ${input.model ?? "unknown"}`,
    `mcp: ${mcp.length} connected${mcp.length ? ` — ${mcp.join(", ")}` : ""}`,
  ]

  const system = input.system
  if (system) {
    lines.push(
      `system: ${system.platform} ${system.release} ${system.arch} · ${system.cores} cores · ${clip(system.cpu, 48)}`,
      `memory: ${system.memoryFreeGb}/${system.memoryTotalGb} GB free · uptime ${system.uptimeHours}h · ${system.hostname} · ${system.user} · ${system.timezone}`,
    )
    if (system.disks.length) lines.push(`disk: ${system.disks.join(" · ")}`)
  }

  if (input.network) {
    const detail = input.network.online
      ? `online (${new URL(input.network.target ?? "https://unknown").host} ${input.network.latencyMs ?? "?"} ms)`
      : "offline / unreachable"
    lines.push(`network: ${detail}`)
  }

  const git = input.git ?? (input.branch ? `${input.branch}${input.dirty ? " (dirty)" : " (clean)"}` : (system?.git ?? ""))
  if (git) lines.push(`git: ${git}`)

  const inv = input.inventory
  if (inv) {
    lines.push(
      `inventory: plugins ${inv.plugins ?? "?"} · skills ${inv.skills ?? "?"} curated · agents ${inv.agents ?? "?"} (${inv.hiddenAgents ?? "?"} hidden)`,
    )
  }

  return lines.join("\n")
}

export function compact(value: unknown, max = 160): string {
  const text = typeof value === "string" ? value : JSON.stringify(value ?? "")
  return text.length > max ? `${text.slice(0, max)}…` : text
}
