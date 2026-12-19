---
name: git-commit-helper
description: Generate conventional commit messages following the Conventional Commits 1.0.0 specification. Use this skill when the user asks to "commit", "write a commit message", "stage changes", or invokes the /commit command. Produces properly formatted commit messages with type, scope, subject, body, and footer.
version: 1.0.0
author: Istar
tags: [git, commit, conventional-commits, vcs]
---

# Git Commit Helper

## Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

Spec (conventionalcommits.org 1.0.0): type + optional scope + optional `!` + `: ` + description; body one blank line later; footers one blank line after that. `feat` = MINOR, `fix` = PATCH, `BREAKING CHANGE` (or `!`) = MAJOR in SemVer terms.

## Types

| Type | When to use |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only changes |
| `style` | Changes that do not affect the meaning of the code (white-space, formatting, missing semi-colons, etc.) |
| `refactor` | A code change that neither fixes a bug nor adds a feature |
| `perf` | A code change that improves performance |
| `test` | Adding missing tests or correcting existing tests |
| `build` | Changes that affect the build system or external dependencies |
| `ci` | Changes to CI configuration files and scripts |
| `chore` | Other changes that don't modify src or test files |
| `revert` | Reverts a previous commit |

## Rules

### Subject Line
- Imperative, present tense: "change" not "changed" nor "changes"
- Lowercase by convention (the spec allows any casing; be consistent)
- No period (.) at the end
- Maximum 72 characters (50 is better)
- Scope is a noun: `auth`, `api`, `parser`; omit it when the change is repo-wide

### Body
- Explain **what** and **why** (not how)
- Wrap at 72 characters
- Imperative, present tense
- One blank line between paragraphs
- Bullet points use `-` (not `*`)

### Footer
- Trailers follow the git trailer convention: `Token: value` or `Token #value`
- Reference issues: `Closes #123`, `Fixes #456`, `Refs: #789`
- Breaking changes: `BREAKING CHANGE: <description>` on its own line, uppercase token (`BREAKING-CHANGE` is synonymous)
- Multiple footer lines are allowed: `Reviewed-by:`, `Co-authored-by:`, `Signed-off-by:`

Trailers can be written mechanically:

```pwsh
git commit -m "fix(api): reject null token" \
  --trailer "Fixes: #287" --trailer "Reviewed-by: AB"
# or on an existing message:
git interpret-trailers --in-place --trailer "Refs: #123" .git/COMMIT_EDITMSG
```

## Staging and crafting

```pwsh
git add -p                  # stage per hunk
git restore --staged <f>     # unstage without losing the edit
git diff --cached           # review exactly what will be committed
git commit -v              # editor shows the staged diff while you write
```

- One logical change per commit; split formatting from behavior.
- Fixing an earlier commit in the same branch: `git commit --fixup=<sha>` (or `--squash=<sha>`), then `git rebase -i --autosquash origin/main`.
- `git commit --amend` only for unpushed commits; once pushed, prefer a new commit or a fixup + force-with-lease.
- Sign when the repo requires it (`git commit -S` or `commit.gpgsign=true`).

## Scope Examples

Common scopes by project type:

| Project type | Example scopes |
|--------------|----------------|
| Web app | `auth`, `api`, `ui`, `db`, `config` |
| CLI tool | `parser`, `renderer`, `commands`, `cli` |
| Library | `core`, `utils`, `types`, `stream` |
| Mobile app | `ios`, `android`, `shared`, `navigation` |

## Examples

### Feature
```
feat(auth): add OAuth2 login with Google

Implements the full OAuth2 PKCE flow for Google sign-in. Adds token
refresh logic and persists sessions in localStorage with a 7-day
expiry. Falls back to email/password if OAuth fails.

Closes #142
```

### Bug fix
```
fix(api): handle null user_id in /me endpoint

The /me endpoint was returning 500 when the JWT contained a null
user_id (rare but possible for service accounts). Now returns 401
with a clear error message instead.

Fixes #287
```

### Breaking change
```
feat(api)!: change user response shape

The `user` object now nests under `data` instead of being at the
root. This aligns with the new API response envelope standard.

BREAKING CHANGE: clients reading `response.user` must now read
`response.data.user`. Migration guide in docs/migrating-to-v2.md
```

### Revert
```
revert: never speak of the noodle incident

This reverts commit 676104e, which broke the exporter on empty
input.

Refs: 676104e
```

### Documentation
```
docs(readme): update installation steps for macOS

Adds Homebrew tap installation method and clarifies the Python 3.11+
requirement. Removes outdated virtualenv instructions.
```

## Self-Validation Checklist

Before presenting the commit message:
- [ ] Subject <= 72 characters
- [ ] Subject is imperative, no trailing period
- [ ] Type is valid (feat, fix, docs, etc.)
- [ ] Scope is present and meaningful (not "misc" or "stuff")
- [ ] Body wraps at 72 chars
- [ ] Body explains what + why, not how
- [ ] Footer references issues if applicable
- [ ] BREAKING CHANGE footer (or `!`) if breaking
- [ ] Trailers use `Token: value` format

## Anti-Patterns (Never Do)

- `Update stuff` -- vague subject, no type
- `Fixed the bug.` -- past tense, period
- `feat: Added new feature` -- capitalized "Added"
- Subject > 72 chars
- Body that explains how (the commit message is not a tutorial)
- Multiple unrelated changes in one commit (split them)
- `BREAKING CHANGE` buried in the body instead of the footer
