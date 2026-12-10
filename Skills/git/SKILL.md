---
name: git
description: "Non-trivial git: branches, rebase and squash, conflicts, cherry-pick, bisect, stash, reflog recovery, worktrees, and Conventional Commits. Use for any git work beyond add/commit/push, or when writing or fixing a commit message."
---

# Git

One entry point for non-trivial git work and for commit messages.

## Route by task

| Task | Read |
|---|---|
| Branching model, merge vs rebase, conflicts, squash, cherry-pick, bisect, stash, reflog, worktrees | `references/operations/SKILL.md` |
| Multi-branch workflow, conflict resolution, history cleanup | `references/workflow/SKILL.md` |
| Commit message format and staging | `references/commits/SKILL.md` |

## Commit contract

- Conventional Commits: `type(scope): imperative subject`, 72 characters or fewer, no trailing period.
- One logical change per commit; do not mix formatting with behavior.
- Before committing: `git status` and `git diff --cached`.
- Never commit secrets, `.env` files, credentials, or generated caches.
- New commit over `--amend` unless the user explicitly asks to amend.

## Safety

- Ask before `push --force`, `reset --hard`, deleting a branch with unpushed work, publishing, or deploying.
- Inspect before destructive commands; prefer `--dry-run` where available.
- Preserve unrelated changes in the working tree.

## References

- `references/operations/` — advanced git operations.
- `references/workflow/` — branch and history workflows.
- `references/commits/` — Conventional Commits generator.

