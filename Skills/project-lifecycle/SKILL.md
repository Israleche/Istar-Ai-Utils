---
name: project-lifecycle
description: "Bootstrap a new project or migrate an existing one: layout, configs, CI, conventions, and framework, major-version, or JS-to-TS migrations. Use when starting from scratch or changing the stack across many files."
---

# Project lifecycle

Two entry points: start a project with the right skeleton, or move an existing project to a new stack without breaking compatibility.

## Route by situation

| Situation | Read |
|---|---|
| New project from scratch | `references/bootstrap/SKILL.md` |
| Framework change, major upgrade, JS to TS, library swap, architecture refactor | `references/migration/SKILL.md` |

## Bootstrap

1. Choose the runtime, package manager, and test runner the project will actually use.
2. Create the minimum layout: source, tests, config, CI, README, `.gitignore`, `.env.example`.
3. Pin versions; commit the lockfile.
4. Make the first test and the first build pass before adding features.
5. Add conventions only when they prevent a real class of error.

## Migration

1. Define the compatibility boundary and the rollback path.
2. Inventory every affected file and public interface.
3. Introduce the new path behind an adapter or flag when possible.
4. Migrate in small batches; keep the suite green after each batch.
5. Remove the old path only after the new one is proven.
6. Record the decision and the verification commands.

## Rules

- Never mix a migration with unrelated feature work.
- Do not add a dependency without a demonstrated need.
- Every phase ends with a runnable state.

