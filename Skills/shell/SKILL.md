---
name: shell
description: "Write robust shell scripts in PowerShell or bash: parameter design, approved verbs, terminating vs non-terminating errors, object output, logging to stderr, idempotent and dry-run destructive operations, quoting, encoding and cross-platform behavior. Use when writing or reviewing .ps1, .sh, .bash or .zsh scripts, pipelines or automation. Not for administering the machine itself (use system-admin), Istar house PS1/TUI formatting (use istar-code-format), or driving TUIs headlessly (use tui-testing)."
---

# Shell scripting

Choose the shell the environment actually runs, then write a script that fails loudly, cleans up after itself and returns structured data, not decorated strings.

## Route by shell

| Shell | Read |
|---|---|
| PowerShell (`.ps1`, `.psm1`, Windows automation) | `references/powershell/SKILL.md` |
| Bash, POSIX sh or zsh (Linux, macOS, WSL, CI) | `references/shell/SKILL.md` |

## Workflow

1. Identify the target shell, OS and minimum version. Do not assume bash on Windows or PowerShell on Linux; a `#!/bin/sh` script gets POSIX, not bash.
2. Define parameters with types, validation and defaults; accept pipeline input when it makes sense.
3. Fail fast: strict mode, explicit error handling, no empty `catch`.
4. Separate streams: data objects on stdout, logs and diagnostics on stderr.
5. Make destructive operations opt-in, idempotent and dry-runnable (`-WhatIf`/`ShouldProcess` in PowerShell, `--dry-run` in bash).
6. Pin quoting and encoding at every boundary (files, native tools, other languages).
7. Test the happy path, empty input, missing tool, permission error and, for mutating scripts, the dry run.

## Rules

- PowerShell: `[CmdletBinding()]`, approved verbs, typed `[Parameter()]`, `try/catch`, `[PSCustomObject]` output, no aliases in scripts. Native commands need a `$LASTEXITCODE` check or `$PSNativeCommandUseErrorActionPreference = $true` (7.4+).
- Bash: `set -Eeuo pipefail` with its exceptions understood, every expansion quoted, `trap` for cleanup, `printf` over `echo` for data. Lint with shellcheck.
- Quote and encode deliberately: UTF-8 without BOM for data and scripts consumed elsewhere; `-LiteralPath` (PowerShell) or `--` plus `"$var"` (bash) at every boundary.
- Do not parse human-readable output when a machine-readable mode exists (`--json`, `-OutputFormat`, `ConvertTo-Json`).
- Global shell and security rules (working directory, secrets, empty `catch`, `Invoke-Expression` on external input) live in AGENTS.md §6 and §8; this skill only adds the shell-specific delta.

## References

- `references/powershell/SKILL.md` - PowerShell 7 conventions: parameters, errors, streams, JSON, encoding and PSScriptAnalyzer.
- `references/shell/SKILL.md` - bash/POSIX/zsh strict mode, quoting, arrays, traps, shellcheck and portability.
