#Requires -Version 5.1
<#
.SYNOPSIS
    Istar Ecosystem Theme - shared theme contract for all Istar PS1 tools.
.DESCRIPTION
    Single source of truth for the active theme across every Istar script:
    $HOME/.istar/ecosystem.json ({ SelectedTheme, UpdatedBy, UpdatedAt }).
    Canonical set = the 6 Istar-Pack themes. Every other script keeps its
    own settings file AND syncs the ecosystem file, so picking a theme in
    one tool recolors all the others on their next start.
    Single-file pattern: copy the ECO block below verbatim into your .ps1
    (do not dot-source it). Contract: ENCYCLOPEDIA_TUI.md Sec 14.1.
    Pure ASCII on purpose: every string is plain ASCII (ASCII-safe,
    but house checker requires UTF-8 BOM).
.NOTES
    File Name      : Istar-Ecosystem.ps1
    Prerequisite   : PowerShell 5.1+ (PS 7+ features used when available)
    Encoding       : pure ASCII (ASCII-safe, but house checker requires UTF-8 BOM)
.EXAMPLE
    .\Istar-Ecosystem.ps1
    Prints the current ecosystem theme (or the default when no file exists).
#>

[CmdletBinding()]
param(
    [switch]$NoPersist
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

# ============================================================================
# ECO-0. PATHS (shared file lives in $HOME, never next to a script)
# ============================================================================
$Script:IstarEcosystemDir = Join-Path $HOME '.istar'
$Script:IstarEcosystemFile = Join-Path $Script:IstarEcosystemDir 'ecosystem.json'
$Script:IstarEcosystemDefault = 'GardensDream'

# ============================================================================
# ECO-1. CANONICAL CATALOG (the 6 Istar-Pack themes rule the ecosystem)
# ============================================================================
$Script:IstarEcosystemThemes = [ordered]@{
    'GardensDream'  = 'Garden''s Dream'
    'MidnightCyber' = 'Midnight Cyber'
    'SakuraBloom'   = 'Sakura Bloom'
    'SolarFlare'    = 'Solar Flare'
    'MonoSlate'     = 'Mono Slate'
    'DraculaReborn' = 'Dracula Reborn'
}

# Legacy names from sibling scripts resolve here (old settings keep working).
$Script:IstarEcosystemAliases = @{
    'GardenDream' = 'GardensDream'
    'Dracula'     = 'DraculaReborn'
    'Default'     = 'GardensDream'
    'Nord'        = 'MidnightCyber'
    'TokyoNight'  = 'MidnightCyber'
    'opencode'    = 'MidnightCyber'
    'light'       = 'MonoSlate'
    'mono'        = 'MonoSlate'
}

# Per-theme TUI accents (plain 16-color console names, PS 5.1 conhost safe).
$Script:IstarEcosystemAccents = @{
    'GardensDream'  = @{ Primary = 'Green';   Accent = 'DarkGreen';   Banner = 'Green'   }
    'MidnightCyber' = @{ Primary = 'Cyan';    Accent = 'DarkCyan';    Banner = 'Cyan'    }
    'SakuraBloom'   = @{ Primary = 'Magenta'; Accent = 'DarkMagenta'; Banner = 'Magenta' }
    'SolarFlare'    = @{ Primary = 'Yellow';  Accent = 'DarkYellow';  Banner = 'Yellow'  }
    'MonoSlate'     = @{ Primary = 'White';   Accent = 'DarkGray';    Banner = 'DarkGray' }
    'DraculaReborn' = @{ Primary = 'Magenta'; Accent = 'DarkCyan';    Banner = 'Magenta' }
}

# ============================================================================
# ECO-2. HELPERS (copy verbatim; no dependencies beyond built-ins)
# ============================================================================
function Resolve-IstarEcosystemKey {
    <#.SYNOPSIS Maps any known theme name (canonical or legacy) to canonical.#>
    [CmdletBinding()] param([string]$Name)
    if ([string]::IsNullOrWhiteSpace($Name)) { return '' }
    $key = $Name.Trim()
    if ($Script:IstarEcosystemThemes.Keys -contains $key) { return $key }
    if ($Script:IstarEcosystemAliases.Keys -contains $key) { return $Script:IstarEcosystemAliases[$key] }
    return ''
}

function Get-IstarEcosystemAccent {
    <#.SYNOPSIS Returns the accent hashtable for a canonical theme key.#>
    [CmdletBinding()] param([string]$ThemeKey)
    $resolved = Resolve-IstarEcosystemKey -Name $ThemeKey
    if (-not $resolved) { $resolved = $Script:IstarEcosystemDefault }
    $acc = $Script:IstarEcosystemAccents[$resolved]
    if (-not $acc) { $acc = $Script:IstarEcosystemAccents[$Script:IstarEcosystemDefault] }
    return $acc
}

function Get-IstarEcosystemTheme {
    <#.SYNOPSIS Reads the shared theme key (canonical) or '' when unset.#>
    [CmdletBinding()] param()
    if (-not (Test-Path -LiteralPath $Script:IstarEcosystemFile)) { return '' }
    try {
        $json = Get-Content -LiteralPath $Script:IstarEcosystemFile -Raw -Encoding UTF8 |
            ConvertFrom-Json
        return (Resolve-IstarEcosystemKey -Name ([string]$json.SelectedTheme))
    } catch {
        Write-Debug "Ecosystem theme load failed: $($_.Exception.Message)"
        return ''
    }
}

function Set-IstarEcosystemTheme {
    <#.SYNOPSIS Publishes a theme key to the shared file (alias-safe).#>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$ThemeKey, [string]$UpdatedBy = '')
    $noPersist = $false
    try { $noPersist = [bool](Get-Variable -Name NoPersist -ValueOnly -ErrorAction SilentlyContinue) } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    if ($noPersist) { return }
    $resolved = Resolve-IstarEcosystemKey -Name $ThemeKey
    if (-not $resolved) { return }
    try {
        if (-not (Test-Path -LiteralPath $Script:IstarEcosystemDir)) {
            New-Item -ItemType Directory -Path $Script:IstarEcosystemDir -Force | Out-Null
        }
        [PSCustomObject]@{
            SelectedTheme = $resolved
            UpdatedBy     = $UpdatedBy
            UpdatedAt     = (Get-Date).ToString('o')
        } | ConvertTo-Json -Depth 5 |
            Set-Content -LiteralPath $Script:IstarEcosystemFile -Encoding UTF8
    } catch {
        Write-Debug "Ecosystem theme save failed: $($_.Exception.Message)"
    }
}

# When run directly, report the active theme (no writes, no side effects).
if ($MyInvocation.InvocationName -ne '.') {
    $active = Get-IstarEcosystemTheme
    if (-not $active) { $active = $Script:IstarEcosystemDefault }
    Write-Host ("  Istar ecosystem theme: $active") -ForegroundColor Cyan
}
