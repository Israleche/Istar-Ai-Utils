---
name: powershell-best-practices
description: Apply PowerShell best practices when writing .ps1 scripts. Use when generating PowerShell code, creating scripts, or modifying existing .ps1 files. Enforces approved verbs, CmdletBinding, proper error handling, object output, and anti-patterns.
---

# PowerShell Best Practices

## Naming
- Functions: `<ApprovedVerb>-<Noun>` (Get-Verb), nouns singular PascalCase.
- Script scope `$PascalCase`, local `$camelCase`, constants `$SCREAMING_SNAKE`. No `$temp`/`$foo`.
- Params PascalCase, singular/plural for arrays, booleans start with verb (`$Force`, `$Recurse`).

## Standard Skeleton
```powershell
<#
.SYNOPSIS
    Brief one-line description.
.DESCRIPTION
    Longer description.
.PARAMETER Path
    Description.
.EXAMPLE
    PS> .\MyScript.ps1 -Path "C:\temp"
.NOTES
    Author: Istar
    Created: 2026-08-09
    Requires: PowerShell 7+
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory, ValueFromPipeline)]
    [string]$Path,
    [Parameter()]
    [switch]$Force
)

begin {
    $ErrorActionPreference = "Stop"
    Write-Verbose "Starting at $(Get-Date -Format 'o')"
    if (-not (Test-Path $Path)) { throw "Path not found: $Path" }
}

process {
    try {
        $items = Get-ChildItem -Path $Path -Force:$Force
        foreach ($item in $items) {
            [PSCustomObject]@{
                Name     = $item.Name
                Size     = $item.Length
                Modified = $item.LastWriteTime
            }
        }
    } catch {
        throw "Failed to process $Path : $($_.Exception.Message)"
    }
}

end {
    Write-Verbose "Finished at $(Get-Date -Format 'o')"
}
```

## Error Handling
- `$ErrorActionPreference = "Stop"` al inicio de todo script.
- Operaciones riesgosas en `try/catch`; `throw` para fatal, `Write-Warning` para no-fatal.
- **Nunca `Write-Error` en paths criticos** (no-terminating por defecto).
- Accede detalles: `$_.Exception.Message`, `$_.Exception.HResult`, `$_.CategoryInfo.Category`.

## Output
- **Objetos, no texto**: `[PSCustomObject]@{...}` en vez de `Write-Host "File: $name"`.
- `Write-Verbose` diagnostico, `Write-Warning` no-fatal, `throw` fatal, `Write-Host` SOLO UI directa.
- Pipeline: `[Parameter(Mandatory, ValueFromPipeline)]` + begin/process/end.

## Validation
```powershell
[ValidateScript({ Test-Path $_ -PathType Leaf })]
[ValidateSet("Development", "Staging", "Production")]
[ValidateRange(1, 65535)]
[ValidateNotNullOrEmpty()]
```

## Anti-Patterns (NUNCA)
- `Write-Host` para valores de retorno · sin `CmdletBinding` · verbos no aprobados (`Check-Status` → `Test-Status`)
- `$ErrorActionPreference` implicito Continue · catch silencioso · paths hardcodeados
- Secrets en texto plano (usa `Read-Host -AsSecureString`) · **`Invoke-Expression`** (usa `& $command $args`)
- Aliases en scripts (`gci`, `select`, `?` — nombres completos)

## Performance
- `foreach` sobre `ForEach-Object` en colecciones grandes. `-Filter` antes que `Where-Object`.
- Filtra temprano en el pipeline.

## Self-Validation Checklist
- [ ] CmdletBinding · verbos aprobados · param() tipado · ErrorActionPreference Stop
- [ ] try/catch en riesgos · objetos no texto · comment-based help
- [ ] Sin paths hardcodeados · sin aliases · sin Invoke-Expression