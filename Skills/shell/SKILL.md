---
name: shell
description: "Write robust shell scripts in PowerShell or bash: parameters, approved verbs, error handling, logging, object output, pipelines, and cross-platform behavior. Use for .ps1 or .sh files and system automation."
---

# Shell scripting

Choose the shell the environment actually runs, then write a script that fails loudly and returns objects, not decorated strings.

## Route by shell

| Shell | Read |
|---|---|
| PowerShell (`.ps1`, Windows automation) | `references/powershell/SKILL.md` |
| Bash or POSIX shell, cross-platform pipelines | `references/shell/SKILL.md` |

## Workflow

1. Identify the target shell and OS. Do not assume bash on Windows or PowerShell on Linux.
2. Define parameters with validation and defaults.
3. Fail fast: strict mode, explicit error handling, no empty `catch`.
4. Log to stderr or a file; return data on stdout.
5. Make destructive operations opt-in and idempotent where possible.
6. Test the happy path, the empty input, the missing tool, and the permission error.

## Rules

- PowerShell: `CmdletBinding`, approved verbs, `[Parameter()]`, `try/catch`, object output, no aliases in scripts.
- Bash: `set -euo pipefail`, quote variables, `trap` for cleanup, `printf` over `echo` for data.
- Avoid parsing human-readable output when a structured mode exists.
- Global shell/security rules (`workdir` over `cd`, absolute paths, no `Invoke-Expression` on external input, no hard-coded secrets, no empty `catch {}`): follow the global agent rules (AGENTS.md §6, §8); the bullets above are the PowerShell/bash-specific delta.

## References

- `references/powershell/` — PowerShell conventions and anti-patterns.
- `references/shell/` — robust PowerShell and bash patterns.

