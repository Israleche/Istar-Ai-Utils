---
name: git-commit-helper
description: Generate conventional commit messages following the Angular/Conventional Commits specification. Use this skill when the user asks to "commit", "write a commit message", "stage changes", or invokes the /commit command. Produces properly formatted commit messages with type, scope, subject, body, and footer.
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
- Use imperative, present tense: "change" not "changed" nor "changes"
- Don't capitalize first letter
- No period (.) at the end
- Maximum 72 characters
- Entirely lowercase (unless referencing a proper noun or acronym)

### Body
- Explain **what** and **why** (not how)
- Wrap at 72 characters
- Use imperative, present tense
- One blank line between paragraphs
- Bullet points use `-` (not `*`)

### Footer
- Reference issues: `Closes #123`, `Fixes #456`, `Ref #789`
- Breaking changes: `BREAKING CHANGE: <description>` on its own line
- Multiple footer lines are allowed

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

### Documentation
```
docs(readme): update installation steps for macOS

Adds Homebrew tap installation method and clarifies the Python 3.11+
requirement. Removes outdated virtualenv instructions.
```

### Chore
```
chore(deps): bump eslint from 8.45.0 to 8.50.0

Bumps [eslint](https://github.com/eslint/eslint) from 8.45.0 to 8.50.0.
- Release notes: https://github.com/eslint/eslint/releases/tag/v8.50.0
- Changelog: https://github.com/eslint/eslint/blob/main/CHANGELOG.md
```

## Self-Validation Checklist

Before presenting the commit message:
- [ ] Subject <= 72 characters
- [ ] Subject is imperative, lowercase, no trailing period
- [ ] Type is valid (feat, fix, docs, etc.)
- [ ] Scope is present and meaningful (not "misc" or "stuff")
- [ ] Body wraps at 72 chars
- [ ] Body explains what + why, not how
- [ ] Footer references issues if applicable
- [ ] BREAKING CHANGE footer if breaking

## Anti-Patterns (Never Do)

- [FAIL] `Update stuff` -- vague subject, no type
- [FAIL] `Fixed the bug.` -- past tense, period
- [FAIL] `feat: Added new feature` -- capitalized "Added"
- [FAIL] Subject > 72 chars
- [FAIL] Body that explains how (commit message is not a tutorial)
- [FAIL] Multiple unrelated changes in one commit (split them)

