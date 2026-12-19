---
name: powershell-best-practices
description: "Apply PowerShell 7 best practices when writing or reviewing .ps1/.psm1 code: parameter design, approved verbs, terminating vs non-terminating errors, ShouldProcess/WhatIf, object output, JSON depth, encoding and cross-platform paths. Use when generating, fixing or linting PowerShell scripts or modules. Not for bash/POSIX scripts (see references/shell/SKILL.md), Istar house PS1/TUI formatting (use istar-code-format), or Windows administration itself (use system-admin)."
---

# PowerShell Best Practices

Target PowerShell 7.4+ (7.6 is current). Add `#Requires -Version 7.0` when the script uses 7-only syntax.

## Naming
- Functions: `<ApprovedVerb>-<Noun>` (`Get-Verb`), noun singular PascalCase.
- Script scope `$PascalCase`, local `$camelCase`, constants `$SCREAMING_SNAKE`. No `$temp`/`$foo`.
- Params PascalCase, singular/plural for arrays, booleans start with a verb (`$Force`, `$Recurse`).
- Public names fully spelled out; abbreviations only inside tiny local scopes.

## Standard Skeleton
```powershell
#Requires -Version 7.0
<#
.SYNOPSIS
    Brief one-line description.
.DESCRIPTION
    Longer description.
.PARAMETER Path
    Description.
.EXAMPLE
    PS> .\MyScript.ps1 -Path .\data
.NOTES
    Author: Istar
    Created: 2026-08-09
    Requires: PowerShell 7+
#>
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'Medium')]
[OutputType([pscustomobject])]
param(
    [Parameter(Mandatory, ValueFromPipeline, ValueFromPipelineByPropertyName)]
    [ValidateNotNullOrEmpty()]
    [string]$Path,

    [Parameter()]
    [switch]$Force
)

begin {
    Set-StrictMode -Version 3.0
    $ErrorActionPreference = 'Stop'
    $PSNativeCommandUseErrorActionPreference = $true   # 7.4+: non-zero exit obeys EAP
    if (-not (Test-Path -LiteralPath $Path)) { throw "Path not found: $Path" }
}

process {
    try {
        foreach ($item in Get-ChildItem -LiteralPath $Path -Force:$Force) {
            [PSCustomObject]@{
                Name     = $item.Name
                Size     = if ($item.PSIsContainer) { $null } else { $item.Length }
                Modified = $item.LastWriteTime
            }
        }
    }
    catch {
        $PSCmdlet.ThrowTerminatingError($_)
    }
}
```

- `Set-StrictMode` applies to the current scope and its children; `Latest` is the newest version (3.0 today) - `-Version 3.0` is explicit and stable.
- `Mandatory` prompts interactively when the parameter is missing; in unattended runs pass every parameter or set `$PSDefaultParameterValues`.

## Parameters
- Use attributes, not prose: `[Parameter(Mandatory, ValueFromPipelineByPropertyName)]`, `[ValidateSet('Development','Staging','Production')]` (case-insensitive), `[ValidateRange(1,65535)]`, `[ValidateNotNullOrEmpty()]`, `[ValidatePattern('^[a-z0-9-]+$')]`, `[ValidateCount(1,10)]`, `[Alias('p')]`.
- `[ValidateScript({ Test-Path $_ -PathType Leaf })]` runs in its own scope, is slow and reports a generic message; when the error text matters, validate in `begin` and `throw` a precise message.
- Defaults come from `$PSScriptRoot`, not the current directory: `[string]$ConfigPath = Join-Path $PSScriptRoot 'config.json'`.
- Splat many parameters: `$params = @{ Path = $Path; Force = $true }; Invoke-Thing @params`. `$PSBoundParameters` tells you what the caller actually passed.
- `[switch]` for flags; pass `-Force:$false` to override a default.
- `[OutputType([pscustomobject])]` documents the contract (it does not enforce it).

## Errors: terminating vs non-terminating
| Kind | Raised by | Caller controls |
|---|---|---|
| Non-terminating | `Write-Error`, `$PSCmdlet.WriteError($_)`, most cmdlet errors | `-ErrorAction`, `$ErrorActionPreference` |
| Terminating | `throw`, `$PSCmdlet.ThrowTerminatingError($_)`, `-ErrorAction Stop` | always stops the statement |

- `$ErrorActionPreference = 'Stop'` converts non-terminating cmdlet errors into terminating ones. It does not affect native programs (before `$PSNativeCommandUseErrorActionPreference`, 7.4+), .NET method exceptions (those already throw) or errors raised inside `catch`.
- In `catch`, use `throw` or `$PSCmdlet.ThrowTerminatingError($_)` (preserves the original error record). Never `Write-Error -ErrorAction Stop` inside `catch`: it replaces the original record and can re-enter the handler.
- Expected, non-fatal failure inside a function: `$PSCmdlet.WriteError($_)` (respects the caller's `-ErrorAction`) or `Write-Warning`. Never an empty `catch`.
- Details: `$_.Exception.Message`, `$_.Exception.HResult`, `$_.CategoryInfo.Category`, `$_.ScriptStackTrace`, `$_.ErrorDetails.Message` (native stderr).
- Aggregate with `-ErrorVariable errs`; `-ErrorAction SilentlyContinue` hides the message, `Ignore` does not even add to `$Error`.
- Native tools: check `$LASTEXITCODE` immediately (it survives unrelated cmdlets) or set `$PSNativeCommandUseErrorActionPreference = $true` on 7.4+. `$PSNativeCommandArgumentPassing` explains quoting differences (Windows default `Standard` since 7.3).
- `trap` is legacy; prefer `try/catch`.

## Output and streams
- Objects, not text: `[PSCustomObject]@{...}`, `[pscustomobject]`, enums, records. `Write-Host` only for direct UI.
- Never `Format-Table`/`Format-List` inside a script: formatting consumes and mutates the object. Format only at the end for a human (`| Format-Table | Out-Host`), or not at all.
- Streams: 1 success (stdout), 2 error, 3 warning, 4 verbose, 5 debug, 6 information.
- Logging: `Write-Verbose` diagnostics (`-Verbose`), `Write-Information` structured logs (stream 6, `$InformationPreference`), `Write-Warning` (3>), `Write-Progress` for long UI operations (set `$ProgressPreference = 'SilentlyContinue'` in non-interactive runs).
- To log to real stderr for native consumers: `[Console]::Error.WriteLine($msg)` or `$host.UI.WriteErrorLine($msg)`; redirecting `Write-Error` yields the error stream, not plain text.
- Discard without pipeline cost: `$null = ...` instead of `Out-Null`.
- `$PSStyle.OutputRendering = 'PlainText'` when stdout is redirected (7.2+).

## JSON and structured data
- `ConvertTo-Json` defaults to `-Depth 2` and silently turns deeper objects into strings (with a warning on 7.x). Pass `-Depth 20` (or more) for nested data, `-Compress` for transport, and round-trip with `ConvertFrom-Json` (depth 1024 by default).
- `ConvertFrom-Json -AsHashtable` for dictionary data or keys that are not identifiers; `-NoEnumerate` for a single-element array.
- `Test-Json -Json $text -Schema $schema` (or `-SchemaFile`) validates before parsing.
- Never hand-concatenate JSON: build objects and convert once.

## Encoding and paths
- PowerShell 7 reads and writes UTF-8 without BOM by default. Be explicit at boundaries: `Set-Content -Encoding utf8NoBOM` for data read by other tools, `utf8BOM` only for a Windows PowerShell 5.1 consumer (5.1 reads BOM-less `.ps1` as ANSI).
- `Get-Content -Raw -Encoding utf8` for whole files, `-AsByteStream` for binary. Never `>` for data (UTF-16LE in 5.1).
- Native interop: `$OutputEncoding` and `[Console]::OutputEncoding` must be UTF-8 (default in 7, set both in 5.1).
- Paths: `-LiteralPath` whenever a path may contain `[ ] * ?` (quoting handles spaces). `Join-Path`, `[IO.Path]::Combine`, `$PSScriptRoot`, `$env:TEMP`; never hardcode a drive letter. Linux and macOS filesystems are case-sensitive.

## Cross-platform
- `$IsWindows`/`$IsLinux`/`$IsMacOS` exist in 7+; for 5.1 compatibility use `$PSVersionTable.PSEdition -eq 'Desktop'`.
- Separator: `[IO.Path]::DirectorySeparatorChar`; never concatenate `\`.
- Executables: `Get-Command name -ErrorAction Stop`; extensions differ (`.exe` vs none).
- Line endings: `[Environment]::NewLine`; let git handle the rest (`.gitattributes`).

## Classes and enums
- `enum` and `class` are for data shapes shared across functions. Class methods get no common parameters, no `$PSCmdlet` and no pipeline; commands stay functions.
- Consumers need `using module` to see a class type across modules; a plain `Import-Module` may not resolve it.

## Performance
- `foreach` statement over `ForEach-Object` for large collections; `-Filter` before `Where-Object`; filter early in the pipeline.
- `[System.Collections.Generic.List[object]]` and `.Add()` instead of `+=` (which copies the array); `[System.Text.StringBuilder]` for concatenation in loops.
- Measure before optimizing: `Measure-Command { ... }`.

## Linting
- `Invoke-ScriptAnalyzer -Path . -Recurse -Severity Warning, Error` (PSScriptAnalyzer 1.25 current); tune with `PSScriptAnalyzerSettings.psd1`.
- High-value rules: `PSUseApprovedVerbs`, `PSAvoidUsingWriteHost`, `PSAvoidUsingInvokeExpression`, `PSUseShouldProcessForStateChangingFunctions`, `PSUseSingularNouns`, `PSUseDeclaredVarsMoreThanAssignments`, `PSAvoidUsingAliases`, `PSUseOutputTypeCorrectly`, `PSPossibleIncorrectComparisonWithNull`.
- Pin requirements: `#Requires -Version 7.0` and `#Requires -Modules @{ ModuleName = 'Pester'; ModuleVersion = '5.0' }`.

## Anti-Patterns (NUNCA)
- `Write-Host` for return values · no `CmdletBinding` · unapproved verbs (`Check-Status` -> `Test-Status`)
- Implicit `$ErrorActionPreference` Continue · silent catch · hardcoded paths
- Plain-text secrets (use `Read-Host -AsSecureString`) · **`Invoke-Expression`** (use `& $command @args`)
- Aliases in scripts (`gci`, `select`, `?` - full names)
- Backticks for line continuation (use splatting or parentheses) · `Get-WmiObject` (use `Get-CimInstance`)
- `+=` on arrays in loops · `Format-Table` before returning

## Self-Validation Checklist
- [ ] CmdletBinding · approved verbs · typed `param()` · `ErrorActionPreference` Stop · native exit codes covered
- [ ] try/catch in risky paths · objects not text · comment-based help · `ShouldProcess` around state changes
- [ ] No hardcoded paths · no aliases · no `Invoke-Expression` · JSON depth explicit
