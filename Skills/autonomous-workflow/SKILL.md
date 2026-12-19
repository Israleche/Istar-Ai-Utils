---
name: autonomous-workflow
description: "Runs a non-trivial coding task end to end (inspect, plan, implement, verify, correct, confirm) as a meta-workflow only when no specific skill owns the task. Use for multi-step features, refactors, or bug fixes needing unsupervised iteration. Not for unclear bug cause (→debug-loop), stack migration (→project-lifecycle), review-only work (→code-review), or trivial one-edit tasks."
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
4. **Verify** — per the global agent rules (verification levels V1–V6 in AGENTS.md §3); do not declare done without evidence that the check actually ran.
5. **Correct** — read the actual error, fix the cause, rerun the full affected suite.
6. **Confirm** — diff against scope; implementation and docs agree; report what actually ran.

## Failure ladder

Follow the global agent rules for verification and recovery (AGENTS.md §3, §5): change strategy or delegate after three failures with the same approach, and stop to ask only for a missing credential. The loop-specific delta is step 5 above: fix the cause, then rerun the full affected suite.

## Exit criteria

- Every changed executable or config file parses.
- The relevant test suite passes, or the absence of tests is stated explicitly.
- The final diff contains only the requested scope.
- Documentation touched by the change is consistent.

## Non-negotiables

- Never weaken a test to make it pass.
- Never claim a check passed unless it actually ran.
- Ask before irreversible actions that were not requested.

