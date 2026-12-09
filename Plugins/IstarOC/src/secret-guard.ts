export type SecretFinding = {
  severity: "warn" | "info"
  location: string
  message: string
}

const LITERAL_PATTERNS: RegExp[] = [
  /["']?api[_-]?key["']?\s*[:=]\s*(?!["'{])[^\s,;{}\]#]+#[^\s,;{}\]]+/i,
  /["']?api[_-]?key["']?\s*[:=]\s*["'][^"'{}]{12,}["']/i,
  /["']?api[_-]?key["']?\s*[:=]\s*(?!["'{])[^\s,;{}\]#]{12,}/i,
  /Bearer\s+(?!\{)[A-Za-z0-9._-]{8,}/,
  /sk-[A-Za-z0-9]{16,}/,
  /ghp_[A-Za-z0-9]{20,}/,
  /BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY/,
]

export function redactSecrets(text: string): string {
  let result = text
  for (const pattern of LITERAL_PATTERNS) result = result.replace(new RegExp(pattern.source, `${pattern.flags}g`), "[REDACTED]")
  return result
}

export function lineOf(text: string, needle: string): number {
  const index = text.indexOf(needle)
  if (index < 0) return 0
  return text.slice(0, index).split("\n").length
}

export function scanLiteralSecrets(text: string, label: string): SecretFinding[] {
  const findings: SecretFinding[] = []
  const lines = text.split("\n")
  lines.forEach((line, index) => {
    const withoutReferences = line.replace(/\{(?:env|file):[^{}\r\n]*\}/g, "")
    if (LITERAL_PATTERNS.some((pattern) => pattern.test(withoutReferences))) {
      findings.push({
        severity: "warn",
        location: `${label}:${index + 1}`,
        message: "possible literal credential; use {env:VAR} or {file:path}",
      })
    }
  })
  return findings
}

export function checkGitignore(text: string, label: string): SecretFinding[] {
  if (text.split("\n").some((line) => line.trim() === "secrets/")) {
    return [{ severity: "info", location: label, message: "secrets/ is ignored" }]
  }
  return [{ severity: "warn", location: label, message: "secrets/ is not ignored" }]
}
