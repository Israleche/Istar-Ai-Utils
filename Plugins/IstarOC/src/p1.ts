type Json = Record<string, any>

function asArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : []
}

export function formatContextBudget(counts: { skills: number; mcp: number; agents: number; tools: number }): string {
  const estimated = counts.skills * 40 + counts.mcp * 30 + counts.agents * 20 + counts.tools * 15
  return [
    "# Context budget",
    `skills visible: ${counts.skills}`,
    `MCP servers visible: ${counts.mcp}`,
    `agents visible: ${counts.agents}`,
    `tools visible: ${counts.tools}`,
    `rough per-step catalog cost: ~${estimated} tokens`,
    "Hides: use autoinvoke:false on skills and disabled:true on MCP servers.",
  ].join("\n")
}

export function formatMcpPresetStatus(manifest: Json, live: Json): string {
  const presets = (manifest.mcp?.presets ?? {}) as Json
  const servers = (live.mcp?.servers ?? {}) as Json
  const alwaysOn = new Set(asArray(manifest.mcp?.always_on).map(String))
  const lines = ["# MCP preset status", `always on: ${[...alwaysOn].join(", ")}`, ""]
  for (const [project, names] of Object.entries(presets)) {
    const list = asArray(names).map(String)
    const state = list.length
      ? list.map((name) => `${name}=${servers[name] ? (servers[name].disabled !== true ? "on" : "off") : "not configured"}`).join(", ")
      : "no extra servers"
    lines.push(`- ${project}: ${state}`)
  }
  return lines.join("\n")
}

export function formatMemoryLint(status: string, inboxCount: number): string {
  const indexed = /index: (\d+) entries/.exec(status)?.[1] ?? "0"
  const lines = [
    "# Memory lint",
    `indexed files: ${indexed}`,
    `inbox entries: ${inboxCount}`,
    inboxCount > 20 ? "WARN: inbox large; promote or discard before it dilutes the digest" : "inbox size OK",
    "Review indexed files older than 90 days and call istarmemory.archive(topic) when stale.",
  ]
  return lines.join("\n")
}

export function delegateAdvisor(task: string): string {
  const t = task.toLowerCase()
  if (/bug|error|fallo|raíz|root cause/.test(t)) return "debugger — aísla causa raíz sin aplicar el fix"
  if (/test|prueba|regresión/.test(t)) return "test-engineer — escribe el test que falla primero"
  if (/investiga|explora|mapa|repo|busca/.test(t)) return "explore — mapeo de código sin escribir"
  if (/diseño|arquitectura|tradeoff/.test(t)) return "architect — diseño sin código"
  if (/revisa|review|audit/.test(t)) return "reviewer — revisión estricta sin editar"
  if (/docs|documentación|readme/.test(t)) return "doc-writer — documentación existente, sin crear archivos nuevos"
  if (/lint|typecheck|formato|import/.test(t)) return "fixer — correcciones mecánicas verificadas por el linter"
  return "IstarCode — tarea general con verificación V1-V6"
}

export function worktreeHelper(name: string): string {
  const safe = typeof name === "string" ? name.trim() : ""
  if (!/^[A-Za-z0-9._-]+$/.test(safe) || safe === "." || safe === "..") {
    return [
      "# Worktree helper",
      "rejected: name must match ^[A-Za-z0-9._-]+$ (no spaces or shell metacharacters)",
    ].join("\n")
  }
  return [
    "# Worktree helper",
    `name: ${safe}`,
    `git worktree add -b '${safe}' '../${safe}' HEAD`,
    "git worktree list",
    `git worktree remove '../${safe}'  # solo con confirmed cleanup`,
    "No ejecuta comandos: revisa la ruta destino antes de crear el worktree.",
  ].join("\n")
}

export async function suggestMemorySemantic(
  content: string,
  why: string,
  duplicate: string | null,
  generateText: (input: { prompt: string; model: { providerID: string; id: string } }) => Promise<{ text: string }>,
): Promise<string> {
  const fallback = suggestMemory(content, why, duplicate)
  if (duplicate) return fallback
  try {
    const result = await generateText({
      model: { providerID: "opencode", id: "mimo-v2.6-flash-free" },
      prompt: `Clasifica este recuerdo candidato para una memoria duradera. Responde solo KEEP, REVIEW o DISCARD y una razón corta.\nContenido: ${content}\nRazón: ${why}`,
    })
    const first = result.text.trim().split("\n")[0] ?? ""
    return /^(KEEP|REVIEW|DISCARD)/.test(first) ? first : fallback
  } catch {
    return fallback
  }
}

export function suggestMemory(content: string, why: string, duplicate: string | null): string {
  const lower = `${content} ${why}`.toLowerCase()
  if (duplicate) return `DISCARD — already indexed: ${duplicate}`
  if (/temporal|solo hoy|esta sesión|progreso|pendiente/.test(lower)) return "DISCARD — transient state, not durable"
  if (/prefiero|siempre|nunca|decidimos|convención|ruta|binario|sdk|herramienta|versión/.test(lower)) {
    return "KEEP — stable preference, decision or toolchain fact; capture then promote"
  }
  return "REVIEW — capture only if it will be useful in a different session"
}
