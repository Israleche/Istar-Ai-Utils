---
name: autonomous-vibe
description: "Unsupervised iteration loop for software tasks: plan, implement, verify, correct, confirm, until the task is done. Covers the verification commands per stack, the failure ladder when a tool or model breaks, exit criteria, and when the setup itself should grow. Use for non-trivial features, bugfixes, refactors and migrations. Not for informational questions or one-step edits."
license: MIT
---

# Autonomous Vibe

How to finish a software task without asking for permission at every step, and
without declaring victory before the evidence exists.

## When to use

- A task with 3+ conceptual steps or more than one file.
- Feature work, bugfix, refactor, migration, project setup.
- The user delegated the whole task or said "vibe coding" / "autonomous".

## When not to use

- An informational question.
- A one-step edit.
- Exploration with no intention of changing code.

## The loop

```
plan → implement → verify → correct → confirm
  ^                                       |
  +---------------------------------------+
```

One item in progress at a time. The loop runs until every item is done and the
verification is green — not until the model is satisfied.

## Before touching code

1. `grep`/`glob` before inventing. The project already has conventions; follow
   them.
2. Read the manifest (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`)
   before adding a dependency. Never add an undeclared one.
3. Confirm the framework and language from the codebase, not from assumption.
4. Read `.gitignore` and `.env.example` before touching anything sensitive.

## Verification, by stack

Run what the project already defines, in this order: syntax → lint → tests →
typecheck → build.

| Stack | Commands |
|---|---|
| JS/TS | `npm run lint`, `npx tsc --noEmit`, `npm test` |
| Python | `ruff check .`, `mypy .` / `pyright`, `pytest` |
| Go | `gofmt -l .`, `go vet ./...`, `go test ./...` |
| Rust | `cargo check`, `cargo clippy`, `cargo test` |
| Dart | `dart analyze`, `dart test` |
| C# | `dotnet build`, `dotnet test` |

If the stack is not listed, infer from the nearest manifest. If the project has
no tests for what you touched, say so — never report a green suite you did not
run.

## When something fails

Escalate in this order; each step costs more than the previous.

1. **Retry** the same call once. Transient network and cold starts exist.
2. **Change model** for the failing step, following the ladder in `istar-ops`.
   A 429 is transient; 400/404 means the model is gone.
3. **Bypass the tool**: if an MCP or plugin keeps failing, do the same work with
   `webfetch`, `shell` or `read`. The outcome matters, not the route.
4. **Restart the server** if an MCP is dead in a fresh process too.
5. **Compact** closed sections when the context is the problem.
6. **Re-plan** only when three attempts on the same approach have failed — at
   that point the approach is wrong, not the execution.

Never report a failure without saying what you tried. Never try the same broken
thing a fourth time.

## Exit criteria

The task is done only when all of these hold:

1. Every planned change is implemented.
2. Lint and typecheck pass, or do not apply.
3. The tests pass, or none exist and you said so.
4. No previously passing test broke.
5. The report states what was verified and how.

Only then summarize and stop.

## When the setup itself should grow

- The same procedure is written out for the third time → create a skill.
- An agent's prompt is wrong rather than the model → edit the agent, not the
  task.
- A tool fails the same way twice → propose a config or MCP change.
- Never silently change `opencode.json` or an agent to make one task pass; say
  what you changed and why.

## Anti-patterns

- Announcing the next step instead of doing it.
- Asking "shall I continue?" — continue.
- Declaring done without running the checks.
- Refactoring outside the requested scope.
- Committing without `git status` and `git diff --cached`.

## Delegation

- Large or unfamiliar codebase → `explore` before touching anything.
- Quality check → `reviewer` (never edits).
- Mechanical lint/type fixes → `fixer`.
- Hard root cause → `debugger` (diagnoses, does not fix).
- Maximum nesting depth: 2.
