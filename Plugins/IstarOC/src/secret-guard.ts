export type SecretFinding = {
  severity: "warn" | "info"
  location: string
  message: string
}

const LITERAL_PATTERNS: RegExp[] = [
  /["']?api[_-]?key["']?\s*[:=]\s*(?!["'{])[^\s,;{}\]#]+#[^\s,;{}\]]+/i,
  /["']?api[_-]?key["']?\s*[:=]\s*["'][^"'{}]{12,}["']/i,
  /["']?api[_-]?key["']?\s*[:=]\s*(?!["'{])[^\s,;{}\]#]{12,}/i,
  // Broad sensitive assignments (password/token/client_secret and kin):
  // same three shapes as api_key above. The (?!["'{]) lookaheads and the
  // placeholder stripping in scanLiteralSecrets keep {env:...}/{file:...}
  // references exempt; a bare word such as "token" without an assignment
  // does not match.
  /["']?(?:password|passwd|pwd|passphrase|client[_-]?secret|access[_-]?token|refresh[_-]?token|token)["']?\s*[:=]\s*(?!["'{])[^\s,;{}\]#]+#[^\s,;{}\]]+/i,
  /["']?(?:password|passwd|pwd|passphrase|client[_-]?secret|access[_-]?token|refresh[_-]?token|token)["']?\s*[:=]\s*["'][^"'{}]{8,}["']/i,
  /["']?(?:password|passwd|pwd|passphrase|client[_-]?secret|access[_-]?token|refresh[_-]?token|token)["']?\s*[:=]\s*(?!["'{])[^\s,;{}\]#]{8,}/i,
  // URL userinfo credentials: scheme://user:pass@ (placeholder userinfo
  // cannot match: "{" is excluded from both parts).
  /[A-Za-z][A-Za-z0-9+.-]*:\/\/(?!\{(?:env|file):)[^\s\/:@{}]+:[^\s\/@{}]+@/,
  /Bearer\s+(?!\{)[A-Za-z0-9._-]{8,}/,
  /Basic\s+(?!\{)[A-Za-z0-9+/=_-]{8,}/,
  /eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+/,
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

// The ignore file sits next to the config, which may be opencode.json or
// opencode.jsonc. Returns "" when the name is neither, so callers skip the read.
export function gitignorePathFor(configPath: string): string {
  const replaced = configPath.replace(/(^|[\\/])opencode\.jsonc?$/, "$1.gitignore")
  return replaced === configPath ? "" : replaced
}

export function checkGitignore(text: string, label: string): SecretFinding[] {
  if (text.split("\n").some((line) => line.trim() === "secrets/")) {
    return [{ severity: "info", location: label, message: "secrets/ is ignored" }]
  }
  return [{ severity: "warn", location: label, message: "secrets/ is not ignored" }]
}
