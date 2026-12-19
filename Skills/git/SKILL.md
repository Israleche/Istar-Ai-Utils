---
name: git
description: "Non-trivial git: branch hygiene, merge vs rebase decisions, conflicts with rerere, rebase --onto, range-diff, cherry-pick, automated bisect, stash and reflog recovery, worktrees, maintenance and Conventional Commits. Use when a git operation spans more than one commit or branch, when history must be rewritten or recovered, or when writing or fixing a commit message. Not for ordinary add/commit/push, for debugging a bug whose cause is unknown (debug-loop), for authoring shell scripts around git (shell), or for building a feature end to end (autonomous-workflow)."
---

# Git

One entry point for non-trivial git work and for commit messages.

## Route by task

| Task | Read |
|---|---|
| Safe preflight, branch hygiene, merge vs rebase, conflicts + rerere, rebase `--onto`, range-diff, stash, reflog recovery, worktrees, bisect automation, maintenance, destructive-command guardrails | `references/operations/SKILL.md` |
| Feature branch, syncing with main, PR loop with `gh`, hotfix/release, cherry-pick | `references/workflow/SKILL.md` |
| Conventional Commits, trailers, staging, fixup commits | `references/commits/SKILL.md` |

## Commit contract

Follow the global rules (AGENTS.md §7) and `references/commits/SKILL.md`: `git status` and `git diff --cached` before committing, one logical change per commit, a new commit over `--amend` once pushed, never commit secrets or `.env`.

## Safety

Git-specific delta on top of the global ask-first rule (AGENTS.md §7):

- Inspect first (`git status`, `git diff`, `git log`), then act; use `--dry-run`/`-n` where offered.
- `push --force`, `reset --hard`, `branch -D`, history rewrites and `worktree remove --force` require explicit user intent, never inferred.
- Rewriting a pushed branch: `--force-with-lease --force-if-includes` only, never plain `--force`.
- Lost work is usually still in `git reflog`: recover before running `gc --prune=now` or `reflog expire`.

## References

- `references/operations/` - advanced git operations and recovery.
- `references/workflow/` - branch and PR workflows.
- `references/commits/` - Conventional Commits generator.
