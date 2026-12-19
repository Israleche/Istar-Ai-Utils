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

- Commit contract (Conventional Commits, ≤72 chars, `git status` + `git diff --cached` before committing, new commit over `--amend`, never commit secrets/`.env`): follow the global agent rules (AGENTS.md §7) and `references/commits/SKILL.md` for message generation. One logical change per commit; do not mix formatting with behavior.

## Safety

- Git-specific delta: ask before deleting a branch with unpushed work; inspect before destructive commands and prefer `--dry-run` where available; preserve unrelated changes in the working tree. Destructive/publish actions (`push --force`, `reset --hard`, publish/deploy) follow the global ask-first rule in AGENTS.md §7.

## References

- `references/operations/` — advanced git operations.
- `references/workflow/` — branch and history workflows.
- `references/commits/` — Conventional Commits generator.

