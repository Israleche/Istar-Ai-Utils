export type Topic = "agents" | "skills" | "mcp" | "models" | "plugins" | "instructions" | "rules" | "all"

const TOPICS: Topic[] = ["agents", "skills", "mcp", "models", "plugins", "instructions", "rules", "all"]

export function normalizeTopic(input: unknown): Topic {
  const value = typeof input === "string" ? input.toLowerCase() : "all"
  return TOPICS.includes(value as Topic) ? (value as Topic) : "all"
}

type Json = Record<string, unknown>

function asArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : []
}

function summarize(manifest: Json, topic: Topic): string[] {
  const models = (manifest.models ?? {}) as Json
  const agents = (manifest.agents ?? {}) as Json
  const skills = (manifest.skills ?? {}) as Json
  const mcp = (manifest.mcp ?? {}) as Json
  const rules = (manifest.verification ?? {}) as Json

  switch (topic) {
    case "agents":
      return [
        `default agent: ${String(manifest.default_agent ?? "unknown")}`,
        `canonical distribution: ${String(agents.canonical_distribution ?? "unknown")}`,
        `ids: ${asArray(agents.ids).length}`,
        `hidden: ${asArray(agents.hidden).join(", ")}`,
        `disabled: ${asArray(agents.disabled).join(", ")}`,
      ]
    case "skills":
      return [
        `curated (${asArray(skills.curated).length}): ${asArray(skills.curated).join(", ")}`,
        `hidden local (${asArray(skills.hidden_local).length}): ${asArray(skills.hidden_local).join(", ")}`,
        `sources: ${JSON.stringify(skills.sources ?? {})}`,
      ]
    case "mcp": {
      const presets = (mcp.presets ?? {}) as Json
      const lines = [
        `always on: ${asArray(mcp.always_on).join(", ")}`,
        `configured off: ${asArray(mcp.configured_off).join(", ")}`,
        "presets:",
      ]
      for (const [name, servers] of Object.entries(presets)) lines.push(`  ${name}: ${asArray(servers).join(", ") || "(none)"}`)
      return lines
    }
    case "models":
      return [
        `default: ${String(models.default ?? "unknown")}`,
        `title: ${String(models.title ?? "unknown")}`,
        `alive (${asArray(models.alive).length}): ${asArray(models.alive).join(", ")}`,
        `dead (${asArray(models.dead).length}): ${asArray(models.dead).join(", ")}`,
      ]
    case "plugins":
      return [`plugins (${asArray(manifest.plugins).length}):`, ...asArray(manifest.plugins).map((p) => `  ${String(p)}`)]
    case "instructions":
      return ["instructions:", ...asArray(manifest.instructions).map((i) => `  ${String(i)}`)]
    case "rules":
      return [
        `verification levels: ${asArray(rules.levels).join(" | ")}`,
        `minimum: ${asArray(rules.minimum).join(", ")}`,
        ...asArray(rules.rules).map((r) => `- ${String(r)}`),
      ]
    default:
      return [
        `IstarKit ${String(manifest.version ?? "unknown")}`,
        ...Object.keys(manifest).filter((k) => k !== "$schema"),
      ]
  }
}

export function formatInventory(manifest: Json, input: unknown): string {
  const topic = normalizeTopic(input)
  const topics: Topic[] = topic === "all" ? TOPICS.filter((t) => t !== "all") : [topic]
  const lines: string[] = []
  for (const t of topics) {
    lines.push(`# ${t}`)
    lines.push(...summarize(manifest, t))
    lines.push("")
  }
  return lines.join("\n").trimEnd()
}
