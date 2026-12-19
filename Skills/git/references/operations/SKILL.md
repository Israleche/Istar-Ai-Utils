---
name: git-operations
description: "Advanced git operations: safe preflight, branch hygiene, merge vs rebase decisions, conflicts and rerere, rebase --onto, range-diff review, stash, reflog recovery, worktrees, automated bisect, maintenance and destructive-command guardrails. Use when a git operation spans commits or branches, rewrites history or must recover lost work."
license: MIT
---

# Git operations

History that stays readable and work that never gets lost.

## Safe preflight

Before anything that commits, rewrites, merges or deletes:

```pwsh
git status --short --branch   # dirty files + ahead/behind
git diff                      # unstaged
git diff --cached             # staged
git log --oneline -5
git fetch --prune             # know where origin actually is
```

- Dirty tree + history rewrite = stash or commit first.
- Before a destructive command, read its dry run when it has one: `git clean -n`, `git push --dry-run`, `git worktree prune -n`.
- If the command can discard work, snapshot first: `git stash push -u -m "pre-<op>"` or a throwaway branch `git branch backup/<op> HEAD`.

## Branch hygiene

```pwsh
git switch -c feat/<topic>       # create + switch (switch, not checkout)
git push -u origin feat/<topic>   # set upstream once
git branch -vv                   # local branches, upstream, gone markers
git branch --merged main         # list branches safe to delete
git branch -d feat/<topic>       # refuses if unmerged
git fetch --prune                # drop stale origin/* refs
```

- Delete with `-d`. Use `-D` only after `git log main..feat/<topic>` shows commits that are truly disposable.
- One topic per branch. After a PR merges, stop working on that branch: switch to main, pull, recreate.
- `git switch` / `git restore` over `checkout`: `restore` for files, `switch` for branches.

## Merge vs rebase

| Situation | Choice |
|---|---|
| Local topic branch, not pushed | rebase onto `origin/main` -> linear history |
| Branch already pushed and shared | merge (or merge `origin/main` into it), never rebase |
| Long-lived branch, context matters | `git merge --no-ff` |
| PR full of WIP commits | clean with `rebase -i`, or squash-merge the PR |
| Pulling | `git pull --ff-only` by default; `--rebase` on topic branches |

Repo defaults: `git config pull.ff only`, `git config pull.rebase true` for topic-heavy repos. Never rewrite a branch someone else pulled.

## Rebase beyond the basics

```pwsh
git rebase origin/main                 # replay current branch on fresh main
git rebase --onto main old-base feat   # move feat commits off old-base onto main
git rebase -i --autosquash origin/main # fold fixup!/squash! commits
git rebase -i --update-refs origin/main # move stacked branches with their commits
git rebase --rebase-merges origin/main # keep merge topology
git rebase --continue | --skip | --abort
```

`--onto` fixes "I branched from the wrong branch" and drops already-merged commits. After rewriting a pushed branch: `git push --force-with-lease --force-if-includes`; never plain `--force`.

## Review a rewrite: range-diff

`git range-diff` compares two versions of the same patch series, showing what a rebase actually changed:

```pwsh
git range-diff origin/main feat@{1} feat   # base, old tip, new tip
git range-diff main..feat@{1} main..feat   # equivalent two-range form
git range-diff origin/main...feat          # compare a branch against its base
```

Before force-pushing, confirm with range-diff that no patch disappeared or got mangled.

## Conflicts

```pwsh
git status                    # "both modified" files
git diff                      # combined conflict view
# edit: understand both sides, remove <<<<<<< ======= >>>>>>>
git add <file>
git merge --continue          # or rebase --continue / cherry-pick --continue
# run tests now
git merge --abort             # only after you actually tried
```

- Trivial conflict (both added different lines): combine.
- Logical conflict (both changed the same logic): decide with tests and intent, not "mine wins".
- Whole-side choice for binary or generated files: `git checkout --ours <file>` / `--theirs`. During a rebase, ours is the upstream base and theirs is your replayed commit; verify with `git status`.
- `git mergetool` for gnarly files.

### rerere: resolve once, reuse

Enable per machine: `git config --global rerere.enabled true`.

Rerere records each conflict and its manual resolution; when the same conflict reappears (rebased again, merged later) it re-applies your resolution to the working tree. It does not stage the result: review, `git add`, continue. Rebase and merge invoke it automatically.

```pwsh
git rerere status          # conflicts being tracked
git rerere diff            # current resolution vs original
git rerere remaining       # still unresolved
git rerere forget <path>   # discard a bad recorded resolution
git rerere clear           # drop current state after abort
```

## Stash

```pwsh
git stash push -u -m "wip: refactor X"  # -u includes untracked
git stash push -p                      # pick hunks
git stash list
git stash show -p stash@{1}
git stash pop                          # apply + drop
git stash apply stash@{1}              # apply + keep
git stash branch fix/wip stash@{0}     # new branch from the stash base
git stash drop stash@{0}
```

Stash is a temporary shelf, not backup: untracked files stay out unless `-u`, and a dropped stash is only recoverable through reflog or `fsck`. For work that must survive, use a WIP commit on a branch.

## Recovery

The reflog is the safety net for `reset --hard`, deleted branches, dropped stashes and bad rebases:

```pwsh
git reflog                    # HEAD moves with shas
git reflog show <branch>       # one branch's history
git reset --hard HEAD@{1}      # undo the last move (explicit intent)
git branch rescue <sha>        # park a found commit on a branch
git cherry-pick <sha>         # or reapply only that commit
git fsck --lost-found         # unreachable commits, last resort
```

Defaults: reachable entries expire after 90 days, unreachable after 30 (`gc.reflogExpire`, `gc.reflogExpireUnreachable`). Do not run `git gc --prune=now` or `git reflog expire` while recovering.

## Worktrees

Several branches checked out at once, one per directory, sharing one object database:

```pwsh
git worktree add ../repo-hotfix hotfix    # existing branch
git worktree add ../repo-feat -b feat/x   # new branch
git worktree add -d ../repo-try           # throwaway detached HEAD
git worktree list
git worktree remove ../repo-hotfix        # refuses dirty without --force
git worktree prune                       # after manual deletion
```

- Use it instead of stash when two branches must be open at once, or for a long bisect/build that must not disturb your edits.
- The same branch cannot be checked out in two worktrees.
- `lock --reason` for worktrees on removable or network drives; `repair` after moving one by hand.

## Bisect automation

Binary search for the commit that introduced a change:

```pwsh
git bisect start <bad> <good>   # e.g. HEAD v1.2.0
git bisect run npm test         # any command that can decide
git bisect reset               # always: back to where you started
```

`bisect run` exit codes: `0` = good, `1-127` except `125` = bad, `125` = skip (untestable, e.g. broken build), anything else aborts the bisect.

- Clean tree required: commit or stash first.
- `--first-parent` when the regression arrived through a merge: blames the merge instead of broken commits inside the merged branch.
- The test command must leave the tree pristine, or clean up itself.
- `git bisect log > bisect.txt` then `git bisect replay bisect.txt` to correct a mistaken good/bad.
- Custom terms for non-regressions: `git bisect start --term-old fast --term-new slow`.
- Culprit found: `git bisect reset <sha>` stays on it; inspect with `git show`.

## Maintenance

Git already runs `gc --auto` during ordinary commands; large repos benefit from scheduled maintenance:

```pwsh
git maintenance start       # register background maintenance (scheduled task on Windows)
git maintenance run --task=gc
git count-objects -vH       # loose/packed size
```

Never prune while recovering something (see Recovery).

## Destructive commands: guardrails

| Command | Risk | Required before running |
|---|---|---|
| `push --force` | overwrites remote history | explicit user request; prefer `--force-with-lease --force-if-includes` |
| `reset --hard` | discards index + working tree | clean tree or stash; confirm the target sha |
| `clean -fdx` | deletes untracked + ignored files | `git clean -ndx` first |
| `branch -D` | deletes unmerged commits | `git log main..<branch>` |
| `checkout .` / `restore .` | discards all local edits | stash or commit first |
| `rebase -i --root`, `filter-repo` | rewrites all history | backup branch/tag; force-push only with approval |
| `stash drop/clear`, `gc --prune=now`, `reflog expire` | removes recovery paths | nothing worth recovering |
| `worktree remove --force` | deletes a dirty worktree | inspect it first |

If the user did not explicitly ask for the destructive action, stop and ask. Global rule: AGENTS.md §7.
