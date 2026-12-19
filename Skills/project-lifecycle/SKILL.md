---
name: project-lifecycle
description: "Bootstrap a new project or migrate an existing one across many files: layout, configs, CI, conventions, and framework, major-version, library or JS-to-TS migrations. Use when starting from scratch or changing the stack across a repo. Not for a single-file change (use debug-loop), not for finishing a feature end to end (use autonomous-workflow), and not for Istar repo conventions themselves, which live in AGENTS.md."
---

# Project lifecycle

Two entry points: start a project with the right skeleton, or move an existing project to a new stack without breaking compatibility.

## Route by situation

| Situation | Read |
|---|---|
| New project from scratch | `references/bootstrap/SKILL.md` |
| Framework change, major upgrade, JS to TS, library swap, architecture refactor | `references/migration/SKILL.md` |

## Decide first

Confirm the stack from evidence before proposing anything: existing manifests and lockfiles, CI config, the repo's `AGENTS.md`, and sibling packages. Never assume a language, package manager or test runner; ask only when the repo gives no signal.

## Bootstrap in short

1. Pick the runtime, package manager and test runner the project will actually use; pin the package manager and commit the lockfile.
2. Create the minimum layout: source, tests, config, CI, README, `.gitignore`, `.env.example`.
3. Make the first test, lint and build pass before adding features.
4. Add conventions only when they prevent a real class of error.
5. Run locally the same checks CI will run, at the verification levels V1–V6 of the global agent rules.

Details, per-stack defaults and the CI starter: `references/bootstrap/SKILL.md`.

## Migration in short

1. Read the official migration guide and changelog, and confirm the current and target versions from the repo.
2. Inventory every affected file, dependency and public interface.
3. Characterize current behaviour with tests before touching code; they must pass on the old code.
4. Choose a strategy: big bang only for small, well-tested projects; incremental or strangler fig otherwise, with the old and new paths behind an adapter or flag.
5. Move in small batches; keep the suite green after each one and compare old against new outputs where correctness matters.
6. Keep a rehearsed rollback: flag, branch or tag. A kill switch is not a data rollback.
7. Delete the old path, its dependencies and flags, and update the docs in the same change.

Details, codemods, rollback and worked examples: `references/migration/SKILL.md`.

## Rules

- Never mix a migration with unrelated feature work.
- Do not add a dependency without a demonstrated need.
- Every phase ends in a runnable state.
- Keep documentation and code consistent in the same change.
