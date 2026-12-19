---
name: security
description: "Security-testing workflow that audits, pentests, remediates, or gates an application with Strix: source code, web app, API, OWASP Top 10, CI/CD, and managed cloud scans. Use when the user asks to security-review, pentest, find vulnerabilities, add security scanning, or fix validated findings. Not for general code review checklists (use code-review), UI or copy slop audits (use antislop), or researching security topics on the web (use web-research)."
---

# Security

Prove reachable vulnerabilities with working exploits, not static-analysis alerts. Scope the surface, pick the matching workflow, and report only what was demonstrated.

## Authorization and scope first

Nothing runs until this is settled, and it is re-checked whenever the target changes:

- **Authorization is mandatory**: test only systems the user owns or has written permission to test. A public URL is not permission. If authorization is unclear, stop and ask.
- **Write the scope down**: targets (URL, repo, domain, IP, API spec), environment, test accounts, out-of-scope paths, stop conditions, and who to contact if something breaks.
- **Prefer staging over production.** Agents send real exploit payloads and can create or modify data. Production needs explicit approval and a narrow scope.
- **No destructive payloads** (DROP, mass delete, resource exhaustion, real email sends) without explicit approval.
- **Credentials** go through `--instruction-file` or environment variables, never into shell history, committed files, or the final report.

## Route by surface

| Surface | Read |
|---|---|
| Source code, repository, or pull request (white box) | `references/find-in-code/SKILL.md` |
| Running web app, staging URL, or local dev server | `references/web-app/SKILL.md` |
| REST, GraphQL, or gRPC API | `references/api/SKILL.md` |
| OWASP Top 10:2025, API Top 10, LLM Top 10, ASVS, or WSTG mapping | `references/owasp/SKILL.md` |
| General pentest across app, API, repo, URL, domain, or IP | `references/pentest/SKILL.md` |
| CI/CD pre-merge gate, SARIF, PR comments | `references/ci/SKILL.md` |
| Managed cloud scan on app.strix.ai | `references/managed/SKILL.md` |
| Fix and re-verify validated findings | `references/remediation/SKILL.md` |
| AppSec program across multiple assets | `references/appsec/SKILL.md` |

## Engagement workflow

1. **Authorize and scope** (above).
2. **Recon**: enumerate the attack surface from the schema, routes, source, or crawling. List entry points, auth boundaries, tenants, and assets.
3. **Threat model**: for each entry point, name the attacker (unauthenticated, user, cross-tenant, admin), the trust boundary crossed, and the impact if it fails. That ordering decides what to test first.
4. **Test**: attempt the exploit for each candidate, not just the payload. Use two accounts in different tenants plus one privileged account when the app supports it.
5. **Evidence-backed finding**: title, asset, severity, exact request/response or file:line chain, a reproducible PoC, and the business impact.
6. **Severity**: rate demonstrated impact (rubric below), not the scanner label.
7. **Remediation and verification**: fix the root cause, then re-run the same PoC and the scan that found it.

## Severity rubric

Rate what the PoC demonstrated: reachability × privileges required × data or actions affected. State uncertainty instead of rounding up.

| Severity | Demonstrated impact |
|---|---|
| Critical | Unauthenticated RCE or auth bypass to admin; cross-tenant read/write of all data; full credential compromise |
| High | Privilege escalation or cross-tenant data access as a normal user; SSRF into internal services; stored XSS reaching admins |
| Medium | Limited data exposure; IDOR of one low-sensitivity object; CSRF on a sensitive action; reflected XSS |
| Low | Minor leak or hardening gap with a demonstrated but small impact |
| Info | Observation without demonstrated impact |

Do not inflate a finding to justify a scan, and do not downgrade one to keep a report clean. A finding without a PoC is a hypothesis, not a vulnerability.

## False-positive discipline

- Every finding must reproduce from its PoC on a clean state. Replay it yourself before reporting.
- For authorization findings, confirm the response contains another tenant's data, not an empty `200` or a generic error.
- Deduplicate by root cause; one issue often surfaces in both the code review and the live test.
- Static-only findings are **unconfirmed** until exploited. Label them that way.
- If you cannot confirm or dismiss a finding, report it as needing review with the evidence you have.

## Secrets handling

- Never print, log, or commit a secret found during a scan. Report the location and a redacted fingerprint.
- Credentials and tokens belong in `--instruction-file` or environment variables.
- If a secret was exposed, rotation is required. Removing it from code alone does not fix it.

## CI gating

The AI pentest gate complements, and does not replace, SAST, dependency/SCA scanning, secret scanning, and DAST. Run a `quick` Strix scan on pull requests with `--fail-on high` (or stricter), keep the budget/completion guard from `references/ci/SKILL.md`, and schedule `standard` nightly and `deep` before releases.

## References

- `references/find-in-code/` — white-box source review with Strix.
- `references/web-app/` — black-box web app pentest.
- `references/api/` — API-specific OWASP API Top 10 testing.
- `references/owasp/` — OWASP Top 10:2025, API Top 10, LLM Top 10, ASVS and WSTG mapping.
- `references/pentest/` — general Strix pentest workflow.
- `references/ci/` — CI/CD integration and SARIF.
- `references/managed/` — app.strix.ai managed scans.
- `references/remediation/` — triage, patch, and re-verify.
- `references/appsec/` — whole-product AppSec planning.
