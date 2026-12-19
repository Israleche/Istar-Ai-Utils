---
name: autonomous-workflow
description: "Runs a non-trivial coding task end to end as a meta-workflow (specify, plan, implement, verify, correct, converge) only when no specific skill owns the task. Use for multi-step features, refactors, or bug fixes needing unsupervised iteration. Not for unclear bug cause (→debug-loop), stack migration (→project-lifecycle), review-only work (→code-review), planning without implementation, or trivial one-edit tasks."
---

# Autonomous workflow

The loop for work that spans more than one edit: specify, plan, execute, verify, correct, converge. Do not stop at the first tool error and do not declare success without evidence.

## Precedence

System and user instructions outrank project conventions, which outrank this skill, which outranks its references. When two conflict, follow the higher one and name it in the report. Hub conventions (verification V1–V6, delegation, context, git) live in `AGENTS.md`; this skill only adds the loop-specific delta. Istar format surfaces (web, TUI, tokens) → istarformat.

## Route by task

| Task | Read |
|---|---|
| Full autonomous loop, verification commands per stack, failure ladder | `references/autonomous-vibe/SKILL.md` |
| Compact end-to-end checklist for features, fixes, refactors | `references/codex-workflow/SKILL.md` |

If the task is really a near-miss, hand it to the owning skill instead of looping here: unclear bug cause → debug-loop, stack migration or bootstrap → project-lifecycle, review-only → code-review.

## Specify before coding

Turn the request into a short contract and keep it in the conversation or a scratch note, not as a new repo file:

- **Goal** — the outcome in one sentence.
- **Acceptance criteria** — observable and testable (Given/When/Then, or WHEN … SHALL …), one per behavior.
- **Out of scope** — what must not change.
- **Definition of done** — the evidence that proves it: command, test name, expected output.
- **Open questions** — resolve from the repo and context first; ask only under "When to stop".

A task is not done because the code is written; it is done when the acceptance criteria are observed to pass.

## Todo discipline

The todo list is the plan's external memory. Use it for any task with 3+ steps.

- Each item: the action, the file(s) it touches, and its verification criterion.
- One item in progress at a time; mark it completed only after its criterion actually passes.
- Order by dependency: setup → tests first (when tests exist or are requested, prove they fail) → core → integration → polish. Checkpoint after each phase and validate that phase independently before starting the next.
- Independent items may run in parallel (reads, searches); never two edits to the same file.
- Re-plan explicitly when new information invalidates the plan; never drift silently.

## Loop

1. **Inspect** — shape, patterns, tests, and contracts. Never assume structure.
2. **Plan** — the todo list above; every step gets a verification criterion before you edit.
3. **Execute** — smallest scoped edit, following the file's conventions.
4. **Verify** — per the global agent rules (`AGENTS.md` §3); do not declare done without evidence that the check actually ran.
5. **Correct** — read the actual error, fix the cause, rerun the full affected suite.
6. **Converge** — compare the implementation against the contract; anything missing becomes a new todo item, not a footnote. Then confirm: diff against scope, implementation and docs agree, report what actually ran.

## When to stop and ask

Ask only when one of these holds:

- The next action is irreversible or destructive and was not requested (commit, push, deploy, publish, delete, force).
- A credential, access, or permission is missing.
- A decision materially changes the result and cannot be resolved from the repo or context; state the options and your default.
- Three attempts on the same approach failed, or the same failure survived the full ladder.
- Two higher-priority instructions conflict.

Otherwise pick the sensible default, state the assumption, and continue. Never ask "shall I continue?".

## Failure ladder

The detailed ladder is in `references/autonomous-vibe/SKILL.md`. Its shape: retry once → change tool or model → bypass the failing tool → restart the server → compact context → re-plan. Never try the same broken thing a fourth time, and never report a failure without saying what you tried.

## Delegation

Delegate only independent, large subtasks, never trivial work or work already in context (rules in `AGENTS.md` §5).

- The prompt must be self-contained: goal, scope, constraints, return format.
- One bounded task per agent; one writer per file; integrate the findings yourself.
- Do not repeat the delegated work. Maximum nesting depth: 2.

## Context discipline

Progressive disclosure per `AGENTS.md` §9: glob → grep → read with a limit → full read only when necessary; batch independent calls.

- Keep decisions and findings in the todo list or a short note, not in re-read files.
- Summarize long tool output; never paste a whole log back.
- When context passes ~70% or a section is closed, compact it and keep only what the next step needs.
- If the task may continue in another session, leave a compact handoff: done, next, blockers.

## Exit criteria

- Every planned change is implemented and every item's criterion was observed to pass.
- Every changed executable or config file parses.
- The relevant test suite passes, or the absence of tests is stated explicitly. A skipped test is not a check.
- No previously passing test broke.
- The final diff contains only the requested scope.
- Documentation touched by the change is consistent.
- The report states what was verified, how, and what was not.

## Non-negotiables

- Never weaken, skip, or delete a test to make it pass.
- Never claim a check passed unless it actually ran; never fabricate tool output.
- Never announce the next step instead of doing it.
- No refactoring outside the requested scope.
- No commit, push, or publish without an explicit request.
