#Requires -Version 7.0
<#
.SYNOPSIS
    Syncs the copy-ready Agents kernel file from its canonical source.
.DESCRIPTION
    Copies agents/istar-code.md (canonical) to istar-code.md at the Agents
    root, preserving bytes exactly, then verifies both SHA256 hashes match.
    Idempotent: when the destination already matches the source, no copy
    is made. Paths are derived from $PSScriptRoot, never from the cwd.
.EXAMPLE
    pwsh -File Agents/scripts/sync-kernel.ps1
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$agentsRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path $agentsRoot 'agents/istar-code.md'
$destination = Join-Path $agentsRoot 'istar-code.md'

if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
    throw "Canonical kernel file not found: $source"
}

$sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $source).Hash

if (Test-Path -LiteralPath $destination -PathType Leaf) {
    $beforeHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $destination).Hash
    if ($beforeHash -eq $sourceHash) {
        Write-Host 'Already in sync: istar-code.md matches agents/istar-code.md (SHA256 equal, no copy made).'
        exit 0
    }
    Write-Host "Diverged: destination SHA256 $beforeHash != source SHA256 $sourceHash - copying."
} else {
    Write-Host 'Destination missing: istar-code.md not found - copying.'
}

Copy-Item -LiteralPath $source -Destination $destination -Force

$destinationHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $destination).Hash
if ($destinationHash -ne $sourceHash) {
    throw "Sync verification failed: destination SHA256 $destinationHash != source SHA256 $sourceHash"
}

Write-Host "Synced: agents/istar-code.md -> istar-code.md (SHA256 $sourceHash)."
