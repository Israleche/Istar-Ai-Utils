import { lineOf, redactSecrets, scanLiteralSecrets } from "./secret-guard.ts"

export type Finding = {
  severity: "error" | "warn" | "info"
  code: string
  location: string
  message: string
}

type Json = Record<string, any>

function asArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : []
}

export function inspectConfig(config: Json, raw: string, manifest: Json, label: string, loadError?: string): Finding[] {
  const findings: Finding[] = []
  if (loadError) {
    findings.push({ severity: "error", code: "config-load-error", location: label, message: `manifest/config could not be loaded: ${redactSecrets(loadError)}` })
  }
  const models = (manifest.models ?? {}) as Json
  const dead = new Set(asArray(models.dead).map(String))
  const agents = (config.agents ?? {}) as Json

  const deprecated: Array<[string, string]> = [
    ["autoupdate", "use update"],
    ["snapshot", "use snapshots"],
    ["provider", "use providers"],
  ]
  for (const [key, advice] of deprecated) {
    if (Object.hasOwn(config, key)) {
      findings.push({ severity: "warn", code: "deprecated-field", location: `${label}:${lineOf(raw, `"${key}"`)}`, message: `${key}: ${advice}` })
    }
  }

  const legacyMcp = Object.keys(config.mcp ?? {}).filter((key) => key !== "servers" && key !== "timeout")
  if (legacyMcp.length) {
    findings.push({ severity: "warn", code: "legacy-mcp", location: `${label}:${lineOf(raw, `"mcp"`)}`, message: `top-level MCP entries: ${legacyMcp.join(", ")}` })
  }

  const reserved = (config.compaction ?? {}) as Json
  if (Object.hasOwn(reserved, "reserved")) {
    findings.push({ severity: "warn", code: "deprecated-compaction", location: `${label}:${lineOf(raw, `"reserved"`)}`, message: "compaction.reserved: use buffer" })
  }

  for (const [name, server] of Object.entries((config.mcp?.servers ?? {}) as Json)) {
    const timeout = (server as Json)?.timeout
    if (typeof timeout === "number") {
      findings.push({ severity: "error", code: "numeric-timeout", location: `${label}:${lineOf(raw, `"${name}"`)}`, message: `${name}: timeout must be an object` })
    }
  }

  const defaultModel = typeof config.model === "string" ? config.model : ""
  if (dead.has(defaultModel)) {
    findings.push({ severity: "error", code: "dead-default-model", location: `${label}:${lineOf(raw, `"model"`)}`, message: `${defaultModel} is in the manifest dead list` })
  }

  const titleModel = (agents.title as Json | undefined)?.model
  const titleRef = typeof titleModel === "string" ? titleModel : `${titleModel?.providerID ?? ""}/${titleModel?.model ?? ""}`
  if (dead.has(titleRef)) {
    findings.push({ severity: "error", code: "dead-title-model", location: `${label}:${lineOf(raw, `"title"`)}`, message: `${titleRef} is in the manifest dead list` })
  }

  const denies = asArray(config.permissions).filter((rule) => (rule as Json).effect === "deny") as Json[]
  const requiredDenies = asArray((manifest.permissions as Json)?.deny) as Json[]
  for (const rule of requiredDenies) {
    if (!denies.some((d) => d.action === rule.action && d.resource === rule.resource)) {
      findings.push({ severity: "warn", code: "missing-deny", location: label, message: `missing ${rule.action} deny for ${rule.resource}` })
    }
  }

  const pinned = new Set(asArray(manifest.plugins).map(String))
  for (const plugin of asArray(config.plugins)) {
    const ref = typeof plugin === "string" ? plugin : String((plugin as Json).package ?? "")
    if (ref && !pinned.has(ref)) {
      findings.push({ severity: "info", code: "plugin-drift", location: `${label}:${lineOf(raw, ref)}`, message: `${ref} not in manifest` })
    }
  }

  for (const finding of scanLiteralSecrets(raw, label)) {
    findings.push({ severity: finding.severity, code: "literal-secret", location: finding.location, message: finding.message })
  }

  if (!findings.some((f) => f.severity !== "info")) {
    findings.push({ severity: "info", code: "ok", location: label, message: "no deprecated fields, dead models or missing denies found" })
  }
  return findings
}

export function formatFindings(findings: Finding[]): string {
  const counts = { error: 0, warn: 0, info: 0 }
  const lines = findings.map((f) => {
    counts[f.severity]++
    return `[${f.severity.toUpperCase()}] ${f.code} @ ${f.location} — ${f.message}`
  })
  lines.push(`summary: ${counts.error} error, ${counts.warn} warn, ${counts.info} info`)
  return lines.join("\n")
}
