---
name: git
description: "Git operations beyond add/commit/push: conventional commits, feature branches, merge conflicts, interactive rebase and squash, cherry-pick, bisect, stash, reflog recovery and worktrees. Use for any non-trivial git work, and whenever writing or fixing a commit message."
license: MIT
---

# Git

One skill for the whole git surface: history that stays readable and work that
never gets lost.

## Commit format (Conventional Commits)

```
<type>(<scope>): <subject>        # <=72 chars, imperative, no trailing period

<body: what and why, wrapped at 72>          # optional

<footer: BREAKING CHANGE: ... | Closes #123> # optional
```

Types: `feat` (new behavior) · `fix` (bug) · `refactor` (no behavior change) ·
`docs` · `test` · `chore` · `perf` · `style` (formatting only) · `build` · `ci`.

- Imperative present: "Add", "Fix", "Refactor" — not "Added", "Fixes".
- Scope is optional but useful: `feat(api): add rate limiting`.
- The body explains what changed and why, never how.
- One commit per coherent logical change, not per file.
- Breaking change goes in the footer, and the `!` form is also valid: `feat(api)!: drop v1`.

## Before every commit

```pwsh
git status
git diff --cached
git log --oneline -5
```

Never commit secrets, API keys, tokens, `.env`, `node_modules/`, `dist/`,
`build/`, `__pycache__/` or `.venv/`. Never commit changes outside the scope of
the commit — make a second commit instead.

## Feature branch

```pwsh
git switch -c feat/my-feature
git add -p                  # stage per hunk, review as you go
git commit -m "feat(module): add X"
git push -u origin feat/my-feature
gh pr create --fill
```

## Merge conflicts

```pwsh
git status                  # files in conflict
# resolve each: keep one side or combine, delete the <<<<<<< ======= >>>>>>> markers
git add <file>
git commit                  # no -m: git proposes the merge message
```

Read both sides before deciding. A trivial conflict (both added different lines)
is combined; a logical conflict (both changed the same logic) needs a decision,
not a winner. Run the tests after resolving. `git merge --abort` only after you
have actually tried.

## Rebase and squash

```pwsh
git rebase -i HEAD~N        # pick / squash / reword / drop / edit
git rebase --continue       # after resolving each conflict
git rebase --abort          # bail out, nothing lost
git push --force-with-lease # after rewriting a pushed branch
```

`--force-with-lease` refuses if the remote moved. Use it instead of `--force`
always; never force-push a shared branch without explicit human confirmation.

## Cherry-pick

```pwsh
git log --oneline <branch>
git cherry-pick <sha>       # resolve conflicts as in a merge
git cherry-pick --continue  # or --abort
```

## Bisect

```pwsh
git bisect start
git bisect bad              # current commit is broken
git bisect good <sha>       # last known good
# test the checked-out commit, then:
git bisect good | git bisect bad
git bisect reset            # back to where you started
```

Automate it when a command can decide:

```pwsh
git bisect run npm test
```

## Stash

```pwsh
git stash -m "wip: refactor X"
git stash list
git stash pop               # apply and drop
git stash apply stash@{1}   # apply and keep
git stash drop stash@{0}
```

## Recovery

`ref.log` is the safety net. After a bad `reset --hard`, a lost branch or a
dropped stash:

```pwsh
git reflog                  # every HEAD position, with shas
git reset --hard <sha>      # go back to that state
git cherry-pick <sha>       # or reapply only that commit
git fsck --lost-found       # dangling commits, last resort
```

## Worktrees

```pwsh
git worktree add ../project-feature feature/xyz
git worktree list
git worktree remove ../project-feature
```

Use a worktree instead of stashing when two branches need to be open at once.

## Safety rules

- Check `git status` before any operation that can discard work.
- Stash or commit before anything destructive.
- Never `reset --hard` with uncommitted changes you want.
- Never force-push `main`/`master`/`develop` without explicit approval.
- If something looks unrecoverable, stop: reflog almost always has it.
