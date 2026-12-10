---
name: autonomous-workflow
description: "Run a non-trivial coding task end to end: inspect, plan, implement, verify, correct, and confirm, with a failure ladder and exit criteria. Use for multi-step features, refactors, migrations, or bug fixes that need unsupervised iteration."
---

# Autonomous workflow

The loop for work that spans more than one edit: inspect, plan, execute, verify, correct, confirm. Do not stop at the first tool error and do not declare success without evidence.

## Route by task

| Task | Read |
|---|---|
| Full autonomous loop, verification levels, failure ladder | `references/autonomous-vibe/SKILL.md` |
| Compact end-to-end checklist for features, fixes, refactors | `references/codex-workflow/SKILL.md` |

## Loop

1. **Inspect** — shape, patterns, tests, and contracts. Never assume structure.
2. **Plan** — one step in progress at a time; each step gets a verification criterion.
3. **Execute** — smallest scoped edit, following the file's conventions.
4. **Verify** — syntax, lint, tests, typecheck, build, smoke, in that order where applicable.
5. **Correct** — read the actual error, fix the cause, rerun the full affected suite.
6. **Confirm** — diff against scope; implementation and docs agree; report what actually ran.

## Failure ladder

- Command missing: find the platform equivalent and continue.
- Test fails: read the error, fix, rerun the suite.
- Timeout: narrow scope or raise the timeout; report the exact command if still blocked.
- Same approach fails three times: change strategy or delegate.
- Missing credential: look in env/config; if absent, stop and ask for that one thing.

## Exit criteria

- Every changed executable or config file parses.
- The relevant test suite passes, or the absence of tests is stated explicitly.
- The final diff contains only the requested scope.
- Documentation touched by the change is consistent.

## Non-negotiables

- Never weaken a test to make it pass.
- Never claim a check passed unless it actually ran.
- Ask before irreversible actions that were not requested.

