---
name: security
description: "Audit, pentest, remediate, or gate an application with Strix: source code, web app, API, OWASP Top 10, CI/CD, and managed cloud scans. Use when the user asks to security-review, pentest, find vulnerabilities, add security scanning, or fix validated findings."
---

# Security

Use Strix to prove reachable vulnerabilities with working exploits, not to emit static-analysis alerts. Scope the surface, pick the matching workflow, and report only what was demonstrated.

## Route by surface

| Surface | Read |
|---|---|
| Source code, repository, or pull request (white box) | `references/find-in-code/SKILL.md` |
| Running web app, staging URL, or local dev server | `references/web-app/SKILL.md` |
| REST, GraphQL, or gRPC API | `references/api/SKILL.md` |
| OWASP Top 10 or OWASP API Top 10 mapping | `references/owasp/SKILL.md` |
| General pentest across app, API, repo, URL, domain, or IP | `references/pentest/SKILL.md` |
| CI/CD pre-merge gate, SARIF, PR comments | `references/ci/SKILL.md` |
| Managed cloud scan on app.strix.ai | `references/managed/SKILL.md` |
| Fix and re-verify validated findings | `references/remediation/SKILL.md` |
| AppSec program across multiple assets | `references/appsec/SKILL.md` |

## Workflow

1. Confirm authorization and define the target, environment, and rules of engagement. Never scan production without explicit approval.
2. Choose self-hosted CLI or managed cloud based on isolation, credentials, and runner constraints.
3. Enumerate the attack surface from the schema, routes, or source.
4. Exploit to prove each issue; capture the exact request/response or file:line chain.
5. Triage by reachability, impact, and exploitability; deduplicate.
6. Report severity, evidence, affected asset, and a minimal remediation.
7. After a fix, re-run the same proof and show that it now fails.

## Rules

- Test only systems the user owns or is authorized to test.
- No destructive payloads (DROP, mass delete, resource exhaustion) without explicit approval.
- Every finding needs a reproducible PoC; otherwise label it a hypothesis.
- Never print secrets found during a scan; report the location and redact the value.
- Prefer the smallest scope that proves the issue.
- Do not weaken a finding to make a report look clean, and do not inflate severity.

## References

- `references/find-in-code/` — white-box source review with Strix.
- `references/web-app/` — black-box web app pentest.
- `references/api/` — API-specific OWASP API Top 10 testing.
- `references/owasp/` — OWASP Top 10 mapping.
- `references/pentest/` — general Strix pentest workflow.
- `references/ci/` — CI/CD integration and SARIF.
- `references/managed/` — app.strix.ai managed scans.
- `references/remediation/` — triage, patch, and re-verify.
- `references/appsec/` — whole-product AppSec planning.

