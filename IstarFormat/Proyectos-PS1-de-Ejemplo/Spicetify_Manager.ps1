#Requires -Version 5.1
<#
.SYNOPSIS
    Spicetify Manager — Interactive control panel for Spicetify + Spotify Desktop.

.DESCRIPTION
    Comprehensive wrapper around Spicetify CLI with modern TUI. Manage themes,
    extensions, Marketplace, Spotify Desktop installation, backups, and repairs
    through an elegant interactive menu system.

    Designed as a single-file deliverable: download the .ps1, run it,
    pick an action, done. No manual steps. Persistent settings survive
    across sessions in $HOME/.spicetify-manager/.

.NOTES
    File Name      : Spicetify_Manager.ps1
    Project        : Spicetify Manager
     Version        : 2.4.0
    Author         : Israleche
    License        : MIT
    Prerequisite   : PowerShell 5.1+ (Windows 10/11)
    Encoding       : UTF-8 with BOM (required for box-drawing chars on PS 5.1)

.EXAMPLE
    .\Spicetify_Manager.ps1
    Launches the interactive main menu.

.EXAMPLE
    .\Spicetify_Manager.ps1 -Silent
    Runs the full auto-flow non-interactively.

.EXAMPLE
    .\Spicetify_Manager.ps1 -NoPersist
    Runs without loading or saving the settings JSON file.
#>

[CmdletBinding()]
param(
    [switch]$Silent,
    [int]$ShowProgress = -1,
    [int]$EnableDebug  = -1,
    [int]$AutoFix      = -1,
    [int]$AutoOpen     = -1,
    [switch]$NoPersist,
    [switch]$ShowAbout,
    [switch]$Update,
    [string]$ProfileName
)

# ============================================================================
# 1. BOOTSTRAP: Encoding, error preferences, version detection
# ============================================================================
$ErrorActionPreference = 'Stop'
$ProgressPreference    = 'SilentlyContinue'

# Force UTF-8 on the console layer. The .ps1 file itself is saved as
# UTF-8 with BOM so that Windows PowerShell 5.1 parses box-drawing chars
# correctly (without BOM, PS 5.1 falls back to ANSI and corrupts them).
try {
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [Console]::OutputEncoding = $utf8
    [Console]::InputEncoding  = $utf8
    $OutputEncoding = $utf8
    $null = & chcp.com 65001 2>$null
} catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
$PSDefaultParameterValues['Out-File:Encoding'] = 'utf8'
try { $Host.UI.RawUI.WindowTitle = 'Spicetify Manager' } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }

# Detect PowerShell version (used for graceful feature toggling later)
$Script:PSVersion = $PSVersionTable.PSVersion
$Script:IsPS7     = $Script:PSVersion.Major -ge 7
$Script:IsCore    = $Script:PSVersion.PSEdition -eq 'Core'

# ============================================================================
# 2. METADATA & PATHS
# ============================================================================
$Script:AppName      = 'Spicetify Manager'
$Script:AppVersion   = '2.4.0'
$Script:AppAuthor    = 'Israleche'
$Script:ScriptDir    = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Script:ScriptDir) { $Script:ScriptDir = $PWD.Path }
$Script:SelfPath     = $MyInvocation.MyCommand.Path

# Config lives at the USER'S ROOT ($HOME), not next to the script. This way
# settings survive even if the .ps1 is moved or re-downloaded. A hidden
# .spicetify-manager folder keeps the home directory tidy.
$Script:AppDir       = Join-Path $HOME '.spicetify-manager'
$Script:SettingsFile = Join-Path $Script:AppDir 'settings.json'
$Script:BackupDir    = Join-Path $Script:AppDir 'backups'

# Structured logs: one JSON object per line, written to a daily file.
# Machine-parseable (time/level/message) and always on, independent of settings.
$Script:LogDir   = Join-Path $Script:AppDir 'logs'
$Script:LogFile  = Join-Path $Script:LogDir ('spicetify-manager-' + (Get-Date).ToString('yyyy-MM-dd') + '.log')

# Self-update source: raw script on the default branch.
# Repository: Israleche/Istar-SpicetifyManager (primary).
# UpdateUrl must match the live GitHub repo or Invoke-SelfUpdate will 404.
$Script:UpdateUrl = 'https://raw.githubusercontent.com/Israleche/Istar-SpicetifyManager/main/Spicetify_Manager.ps1'

# Named configuration profiles live here as individual JSON files.
$Script:ProfilesDir = Join-Path $Script:AppDir 'profiles'

# Spicetify external URLs and paths
$Script:SpicetifyInstallUrl   = 'https://raw.githubusercontent.com/spicetify/cli/main/install.ps1'
$Script:MarketplaceInstallUrl = 'https://raw.githubusercontent.com/spicetify/marketplace/main/resources/install.ps1'
$Script:SpotifyInstallerUrl   = 'https://download.scdn.co/SpotifySetup.exe'
$Script:UserDir               = Join-Path $env:APPDATA 'spicetify'

# ============================================================================
# 3. SETTINGS MANAGEMENT (JSON persistence)
# ============================================================================
$Script:Settings = [ordered]@{
    ShowProgress      = $true
    DebugMode         = $false
    AutoFixSpotify    = $true
    AutoOpenSpotify   = $true
    AutoBackup        = $true
    Theme             = 'GardensDream'
    LastUsed          = $null
}

function Import-Settings {
    [CmdletBinding()] param()
    if ($NoPersist) { return }
    if (-not (Test-Path -LiteralPath $Script:SettingsFile)) { return }
    try {
        $json = Get-Content -LiteralPath $Script:SettingsFile -Raw -Encoding UTF8 |
            ConvertFrom-Json
        if ($null -ne $json.ShowProgress)    { $Script:Settings.ShowProgress    = [bool]$json.ShowProgress }
        if ($null -ne $json.DebugMode)       { $Script:Settings.DebugMode       = [bool]$json.DebugMode }
        if ($null -ne $json.AutoFixSpotify)  { $Script:Settings.AutoFixSpotify  = [bool]$json.AutoFixSpotify }
        if ($null -ne $json.AutoOpenSpotify) { $Script:Settings.AutoOpenSpotify = [bool]$json.AutoOpenSpotify }
        if ($null -ne $json.AutoBackup)      { $Script:Settings.AutoBackup      = [bool]$json.AutoBackup }
        if ($null -ne $json.Theme)           { $Script:Settings.Theme           = [string]$json.Theme }
        if ($null -ne $json.LastUsed)        { $Script:Settings.LastUsed        = [string]$json.LastUsed }
    } catch {
        Write-Debug "Settings load failed: $($_.Exception.Message)"
    }
}

function Export-Settings {
    [CmdletBinding()] param()
    if ($NoPersist) { return }
    try {
        # Make sure $HOME/.spicetify-manager exists before we try to write into it.
        $parent = Split-Path -Parent $Script:SettingsFile
        if ($parent -and -not (Test-Path -LiteralPath $parent)) {
            New-Item -ItemType Directory -Path $parent -Force | Out-Null
        }
        $obj = [PSCustomObject]@{
            ShowProgress    = $Script:Settings.ShowProgress
            DebugMode       = $Script:Settings.DebugMode
            AutoFixSpotify  = $Script:Settings.AutoFixSpotify
            AutoOpenSpotify = $Script:Settings.AutoOpenSpotify
            AutoBackup      = $Script:Settings.AutoBackup
            Theme           = $Script:Settings.Theme
            LastUsed        = $Script:Settings.LastUsed
        }
        $obj | ConvertTo-Json -Depth 5 |
            Set-Content -LiteralPath $Script:SettingsFile -Encoding UTF8
    } catch {
        Write-Debug "Settings save failed: $($_.Exception.Message)"
    }
    Set-IstarEcosystemTheme -ThemeKey $Script:Settings.Theme
}

# Load settings at startup
Import-Settings

# Apply parameter overrides (allow runtime to override persisted settings)
if ($ShowProgress -ge 0) { $Script:Settings.ShowProgress = [bool]$ShowProgress }
if ($EnableDebug  -ge 0) { $Script:Settings.DebugMode    = [bool]$EnableDebug }
if ($AutoFix      -ge 0) { $Script:Settings.AutoFixSpotify      = [bool]$AutoFix }
if ($AutoOpen     -ge 0) { $Script:Settings.AutoOpenSpotify     = [bool]$AutoOpen }

# ============================================================================
# 4. COLOR PALETTE & BOX-DRAWING GLYPHS
# ============================================================================
# Single source of truth for every color and border glyph used in the UI.
# Tweak these tables to re-skin the whole script without touching rendering
# functions. Box borders use code points; the banner art below is literal
# block art (file saved as UTF-8 with BOM, required on PS 5.1).

# Theme definitions: canonical Istar ecosystem set (Istar-Pack rules).
# TUI-only palettes; Spicetify community themes are managed separately.
$Script:Themes = @{
    'GardensDream' = @{
        Name        = 'Garden''s Dream'
        Logo        = 'Green'
        Primary     = 'White'
        Muted       = 'DarkGray'
        Accent      = 'Green'
        On          = 'Green'
        Off         = 'DarkGray'
        Success     = 'Green'
        Warning     = 'Yellow'
        Danger      = 'Red'
        Info        = 'Cyan'
        Prompt      = 'White'
    }
    'MidnightCyber' = @{
        Name        = 'Midnight Cyber'
        Logo        = 'Cyan'
        Primary     = 'White'
        Muted       = 'DarkGray'
        Accent      = 'Cyan'
        On          = 'Green'
        Off         = 'DarkGray'
        Success     = 'Green'
        Warning     = 'Yellow'
        Danger      = 'Red'
        Info        = 'Cyan'
        Prompt      = 'White'
    }
    'SakuraBloom' = @{
        Name        = 'Sakura Bloom'
        Logo        = 'Magenta'
        Primary     = 'White'
        Muted       = 'DarkGray'
        Accent      = 'Magenta'
        On          = 'Green'
        Off         = 'DarkGray'
        Success     = 'Green'
        Warning     = 'Yellow'
        Danger      = 'Red'
        Info        = 'Cyan'
        Prompt      = 'White'
    }
    'SolarFlare' = @{
        Name        = 'Solar Flare'
        Logo        = 'Yellow'
        Primary     = 'White'
        Muted       = 'DarkGray'
        Accent      = 'Yellow'
        On          = 'Green'
        Off         = 'DarkGray'
        Success     = 'Green'
        Warning     = 'Yellow'
        Danger      = 'Red'
        Info        = 'Cyan'
        Prompt      = 'White'
    }
    'MonoSlate' = @{
        Name        = 'Mono Slate'
        Logo        = 'DarkGray'
        Primary     = 'White'
        Muted       = 'DarkGray'
        Accent      = 'DarkGray'
        On          = 'Green'
        Off         = 'DarkGray'
        Success     = 'Green'
        Warning     = 'Yellow'
        Danger      = 'Red'
        Info        = 'Cyan'
        Prompt      = 'White'
    }
    'DraculaReborn' = @{
        Name        = 'Dracula Reborn'
        Logo        = 'Magenta'
        Primary     = 'White'
        Muted       = 'DarkGray'
        Accent      = 'DarkCyan'
        On          = 'Green'
        Off         = 'DarkGray'
        Success     = 'Green'
        Warning     = 'Yellow'
        Danger      = 'Red'
        Info        = 'Cyan'
        Prompt      = 'White'
    }
}

# Legacy names from previous releases resolve to canonical keys.
$Script:ThemeAliases = @{
    'GardenDream' = 'GardensDream'
    'Dracula'     = 'DraculaReborn'
    'Default'     = 'GardensDream'
    'Nord'        = 'MidnightCyber'
    'TokyoNight'  = 'MidnightCyber'
}

# Current theme (loaded from settings)
$Script:CurrentThemeName = 'GardensDream'

function Update-PaletteFromTheme {
    $theme = $Script:Themes[$Script:CurrentThemeName]
    if ($null -eq $theme) { $theme = $Script:Themes['GardensDream'] }
    $Script:Palette = @{
        Logo    = $theme.Logo
        Primary = $theme.Primary
        Muted   = $theme.Muted
        Accent  = $theme.Accent
        On      = $theme.On
        Off     = $theme.Off
        Success = $theme.Success
        Warning = $theme.Warning
        Danger  = $theme.Danger
        Info    = $theme.Info
        Prompt  = $theme.Prompt
    }
}

function Resolve-EcosystemThemeKey {
    <#.SYNOPSIS Maps any known theme name (canonical or legacy) to canonical.#>
    [CmdletBinding()] param([string]$Name)
    if ([string]::IsNullOrWhiteSpace($Name)) { return '' }
    $key = $Name.Trim()
    if ($Script:Themes.Keys -contains $key) { return $key }
    if ($Script:ThemeAliases.Keys -contains $key) { return $Script:ThemeAliases[$key] }
    return ''
}

$Script:IstarEcosystemDir = Join-Path $HOME '.istar'
$Script:IstarEcosystemFile = Join-Path $Script:IstarEcosystemDir 'ecosystem.json'

function Get-IstarEcosystemTheme {
    <#.SYNOPSIS Reads the shared theme key (canonical) or '' when unset.#>
    [CmdletBinding()] param()
    if ($NoPersist) { return '' }
    if (-not (Test-Path -LiteralPath $Script:IstarEcosystemFile)) { return '' }
    try {
        $json = Get-Content -LiteralPath $Script:IstarEcosystemFile -Raw -Encoding UTF8 |
            ConvertFrom-Json
        return (Resolve-EcosystemThemeKey -Name ([string]$json.SelectedTheme))
    } catch {
        Write-Debug "Ecosystem theme load failed: $($_.Exception.Message)"
        return ''
    }
}

function Set-IstarEcosystemTheme {
    <#.SYNOPSIS Publishes a theme key to the shared file (alias-safe).#>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$ThemeKey)
    if ($NoPersist) { return }
    $resolved = Resolve-EcosystemThemeKey -Name $ThemeKey
    if (-not $resolved) { return }
    try {
        if (-not (Test-Path -LiteralPath $Script:IstarEcosystemDir)) {
            New-Item -ItemType Directory -Path $Script:IstarEcosystemDir -Force | Out-Null
        }
        [PSCustomObject]@{
            SelectedTheme = $resolved
            UpdatedBy     = 'Spicetify-Manager'
            UpdatedAt     = (Get-Date).ToString('o')
        } | ConvertTo-Json -Depth 5 |
            Set-Content -LiteralPath $Script:IstarEcosystemFile -Encoding UTF8
    } catch {
        Write-Debug "Ecosystem theme save failed: $($_.Exception.Message)"
    }
}

# Apply theme: ecosystem file wins, then local settings (alias-safe).
$Script:CurrentThemeName = Resolve-EcosystemThemeKey -Name $Script:Settings.Theme
if (-not $Script:CurrentThemeName) { $Script:CurrentThemeName = 'GardensDream' }
$ecoTheme = Get-IstarEcosystemTheme
if ($ecoTheme) {
    $Script:CurrentThemeName = $ecoTheme
    $Script:Settings.Theme = $ecoTheme
}
Update-PaletteFromTheme

# Modern curved box-drawing set (compatible with L2/L3 terminals).
# Stored as [string] (not [char]) so the '*' repeat operator works directly.
$Script:Box = @{
    TopLeft  = [string][char]0x256D   # ╭
    TopRight = [string][char]0x256E   # ╮
    BotLeft  = [string][char]0x2570   # ╰
    BotRight = [string][char]0x256F   # ╯
    H        = [string][char]0x2500   # ─
    V        = [string][char]0x2502   # │
    CrossL   = [string][char]0x251C   # ├
    CrossR   = [string][char]0x2524   # ┤
    Bullet   = [string][char]0x25BA   # ►
}

# ============================================================================
# 5. UI HELPERS: Inline status markers
# ============================================================================
# Convention: every status helper indents 2 spaces and uses a 3-char bracket
# marker so visual scanning is consistent across the whole script.
function Write-Step {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    Write-Host ("  > $Text") -ForegroundColor $Script:Palette.Muted
}

function Write-Ok {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    Write-Host ("  [+] $Text") -ForegroundColor $Script:Palette.Success
}

function Write-Warn {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    Write-Host ("  [!] $Text") -ForegroundColor $Script:Palette.Warning
}

function Write-Err {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    Write-Host ("  [x] $Text") -ForegroundColor $Script:Palette.Danger
}

function Write-Info {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    Write-Host ("  [i] $Text") -ForegroundColor $Script:Palette.Info
}

function Write-Log {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Text,
        [ValidateSet('DEBUG', 'INFO', 'WARN', 'ERROR')][string]$Level = 'INFO'
    )
    # Structured file log (JSON line, always on). UTF-8 without BOM so the
    # file stays clean for parsing tools.
    try {
        $entry = [PSCustomObject]@{
            time    = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
            level   = $Level
            message = $Text
        } | ConvertTo-Json -Compress
        $parent = Split-Path -Parent $Script:LogFile
        if ($parent -and -not (Test-Path -LiteralPath $parent)) {
            New-Item -ItemType Directory -Path $parent -Force | Out-Null
        }
        [System.IO.File]::AppendAllText(
            $Script:LogFile,
            $entry + [Environment]::NewLine,
            (New-Object System.Text.UTF8Encoding $false)
        )
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }

    # Console echo only in debug mode (preserves prior host behavior)
    if ($Script:Settings.DebugMode) {
        $ts = (Get-Date).ToString('HH:mm:ss')
        Write-Host ("  [LOG $ts] $Text") -ForegroundColor DarkGray
    }
}

# ============================================================================
# 6. BOX RENDERING: Modern curved borders with adaptive width
# ============================================================================

$Script:BoxWidth = 62

function Update-BoxWidth {
    $width = 62
    try {
        $cw = $Host.UI.RawUI.WindowSize.Width
        if ($cw -gt 40 -and $cw -lt 200) { $width = [Math]::Min(80, $cw - 4) }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    if ($width -lt 50) { $width = 50 }
    $Script:BoxWidth = $width
}

function Write-BoxTop {
    param([Parameter(Mandatory)][string]$Title)
    Update-BoxWidth
    $width = $Script:BoxWidth
    $title = [string]$Title
    $innerSpan = $width - 2
    if ($title.Length -gt ($innerSpan - 4)) { $title = $title.Substring(0, $innerSpan - 4) }
    $decoLen = $innerSpan - $title.Length - 2
    $sideLen = [int][Math]::Floor($decoLen / 2)
    $rightLen = $decoLen - $sideLen
    $line = $Script:Box.TopLeft + ($Script:Box.H * $sideLen) + ' ' + $title + ' ' + ($Script:Box.H * $rightLen) + $Script:Box.TopRight
    Write-Host ('  ' + $line) -ForegroundColor $Script:Palette.Muted
}

function Write-BoxLine {
    param([string]$Text = '')
    $width = $Script:BoxWidth
    $inner = $width - 4
    $t = if ($null -eq $Text) { '' } else { [string]$Text }
    while ($t.Length -gt $inner) {
        $chunk = $t.Substring(0, $inner)
        $lastSpace = $chunk.LastIndexOf(' ')
        if ($lastSpace -gt 20) { $chunk = $t.Substring(0, $lastSpace); $t = $t.Substring($lastSpace + 1) }
        else { $t = $t.Substring($inner) }
        $pad = $inner - $chunk.Length
        Write-Host (
            "  " + $Script:Box.V + " " + $chunk + (' ' * $pad) + " " + $Script:Box.V
        ) -ForegroundColor $Script:Palette.Primary
    }
    $pad = $inner - $t.Length
    Write-Host (
        "  " + $Script:Box.V + " " + $t + (' ' * $pad) + " " + $Script:Box.V
    ) -ForegroundColor $Script:Palette.Primary
}

function Write-BoxBottom {
    $width = $Script:BoxWidth
    $innerSpan = $width - 2
    $line = $Script:Box.BotLeft + ($Script:Box.H * $innerSpan) + $Script:Box.BotRight
    Write-Host ('  ' + $line) -ForegroundColor $Script:Palette.Muted
}

function Write-BoxSeparator {
    <#.SYNOPSIS Renders an internal horizontal divider: ├──...──┤#>
    [CmdletBinding()] param()
    $width     = $Script:BoxWidth
    $innerSpan = $width - 2
    $line = $Script:Box.CrossL + ($Script:Box.H * $innerSpan) + $Script:Box.CrossR
    Write-Host ('  ' + $line) -ForegroundColor $Script:Palette.Muted
}

function Write-BoxSubtitle {
    <#.SYNOPSIS Renders a centered subtitle inside a box: ── Section ──#>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Title)
    $width = $Script:BoxWidth
    $inner = $width - 4
    $t = [string]$Title
    if ($t.Length -gt ($inner - 6)) { $t = $t.Substring(0, $inner - 6) }
    $decoLen  = $inner - $t.Length - 2
    $sideLen  = [int][Math]::Floor($decoLen / 2)
    $rightLen = $decoLen - $sideLen
    $content = ($Script:Box.H * $sideLen) + ' ' + $t + ' ' + ($Script:Box.H * $rightLen)
    $pad = $inner - $content.Length
    if ($pad -lt 0) { $content = $content.Substring(0, $inner); $pad = 0 }
    Write-Host ("  " + $Script:Box.V + " " + $content + (' ' * $pad) + " " + $Script:Box.V) -ForegroundColor $Script:Palette.Accent
}

function Write-BoxKeyValue {
    <#
    .SYNOPSIS
        Renders a key-value row with dotted leader between them:
        │  Key...........Value │
    #>
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Key,
        [Parameter(Mandatory)][string]$Value,
        [string]$KeyColor,
        [string]$ValueColor
    )
    $width = $Script:BoxWidth
    $inner = $width - 4
    $k = [string]$Key
    $v = [string]$Value
    $keyPart = "  " + $k
    $minDots = 3
    $maxKeyLen = $inner - $minDots - 1
    if ($keyPart.Length -gt $maxKeyLen) {
        $keyPart = $keyPart.Substring(0, $maxKeyLen)
    }
    $availForValue = $inner - $keyPart.Length - $minDots
    if ($availForValue -lt 1) { $availForValue = 1 }
    if ($v.Length -gt $availForValue) { $v = $v.Substring(0, $availForValue) }
    $dotsCount = $inner - $keyPart.Length - $v.Length
    if ($dotsCount -lt 1) { $dotsCount = 1 }

    $kColor = if ($KeyColor)   { $KeyColor }   else { $Script:Palette.Accent  }
    $vColor = if ($ValueColor) { $ValueColor } else { $Script:Palette.Primary }

    Write-Host -NoNewline ("  " + $Script:Box.V + " ") -ForegroundColor $Script:Palette.Muted
    Write-Host -NoNewline $keyPart -ForegroundColor $kColor
    Write-Host -NoNewline ('.' * $dotsCount) -ForegroundColor $Script:Palette.Muted
    Write-Host -NoNewline $v -ForegroundColor $vColor
    Write-Host -NoNewline (" " + $Script:Box.V) -ForegroundColor $Script:Palette.Muted
    Write-Host ''
}

function Write-Box {
    <#
    .SYNOPSIS
        Convenience wrapper: renders a full titled box from an array of
        content lines. Useful for static dialogs without interactivity.
    .EXAMPLE
        Write-Box -Title 'HELLO' -Lines @('Welcome to the template.','')
    #>
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Title,
        [Parameter()][string[]]$Lines = @()
    )
    Write-BoxTop -Title $Title
    foreach ($l in $Lines) { Write-BoxLine -Text $l }
    Write-BoxBottom
}

function Write-SuccessBox {
    <#
    .SYNOPSIS
        Renders a celebratory success screen: summary + next steps bullets
        (Flipt DESIGN.md pattern: COMPLETE section + NEXT section).
    #>
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Title,
        [string[]]$Summary = @(),
        [string[]]$NextSteps = @()
    )
    Write-BoxTop $Title
    foreach ($l in $Summary) { Write-BoxLine $l }
    if ($NextSteps.Count -gt 0) {
        Write-BoxSeparator
        foreach ($l in $NextSteps) { Write-BoxLine ('› ' + $l) }
    }
    Write-BoxBottom
}

function Read-YesNo {
    param([string]$Prompt)
    $ans = (Read-Host $Prompt).Trim().ToLower()
    return ($ans -eq 'y' -or $ans -eq 'yes')
}

# ============================================================================
# 7. ADVANCED UI: Interactive input & progress indicators
# ============================================================================

function Read-AnyKey {
    param([string]$Prompt = '  Press any key to continue...')
    # Silent / non-interactive mode must never block waiting for a key.
    if ($Silent) { return }
    if (-not (Test-InteractiveConsole)) { return }
    Write-Host $Prompt -ForegroundColor $Script:Palette.Muted -NoNewline
    $null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
    Write-Host ''
}

function Test-InteractiveConsole {
    try {
        # Check if we have a valid console with cursor position support
        $null = [Console]::CursorTop
        $null = [Console]::KeyAvailable
        return $true
    } catch {
        return $false
    }
}

function Initialize-ConsoleSize {
    [CmdletBinding()] param()
    # In pty-based terminals (Windows Terminal et al), growing the viewport
    # here is actively harmful: conpty GRANTS the extra rows even when the
    # window cannot physically show them (screen-clamped), so
    # [Console]::WindowHeight reports more rows than are visible and every
    # row address the menu computes points at invisible buffer rows — the
    # real root cause of the v2.2.x "missing/shifted options" reports.
    # Detect the pty by the console window class: PseudoConsoleWindow
    # (conpty) vs ConsoleWindowClass (legacy conhost). WT_SESSION alone is
    # NOT reliable: it is absent in explorer/handoff-launched sessions.
    try {
        if (-not ('SM.ConsoleNative' -as [type])) {
            Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Runtime.InteropServices;
namespace SM {
    public static class ConsoleNative {
        [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
        [DllImport("user32.dll")] public static extern int GetClassName(IntPtr hWnd, StringBuilder lpClassName, int nMaxCount);
    }
}
'@
        }
        $h = [SM.ConsoleNative]::GetConsoleWindow()
        if ($h -ne [IntPtr]::Zero) {
            $sb = New-Object System.Text.StringBuilder 256
            $null = [SM.ConsoleNative]::GetClassName($h, $sb, 256)
            if ($sb.ToString() -eq 'PseudoConsoleWindow') { return }
        }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    try {
        $raw = $Host.UI.RawUI
        if (-not $raw) { return }
        $desiredHeight = 50
        $bufferHeight  = 9999
        $maxH = $desiredHeight
        try {
            $phys = $raw.MaxPhysicalWindowSize
            if ($phys.Height -gt 0 -and $phys.Height -lt $maxH) { $maxH = $phys.Height }
        } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
        $curWin = $raw.WindowSize
        $curBuf = $raw.BufferSize
        $targetH = [Math]::Max($curWin.Height, $maxH)
        if ($targetH -lt 24) { $targetH = 24 }
        $newBufH = [Math]::Max($curBuf.Height, $bufferHeight)
        if ($newBufH -ge $targetH) {
            try { $raw.BufferSize = (New-Object System.Management.Automation.Host.Size $curBuf.Width, $newBufH) } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
        }
        if ($curWin.Height -lt $targetH) {
            try { $raw.WindowSize = (New-Object System.Management.Automation.Host.Size $curWin.Width, $targetH) } catch { Write-Verbose 'Host sin RawUI: usar el valor por defecto.' }
        }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
}

function Set-ConsoleCursorPosition {
    <#
    .SYNOPSIS
        Moves the console cursor with read-back verification and retry.
    .DESCRIPTION
        A bare cursor-positioning call occasionally lands on the wrong
        row in Windows Terminal (conpty/VT cursor-tracking divergences, see
        microsoft/terminal #8312 #17270), which corrupts in-place repaints
        (menu rows painted on the wrong lines: missing/duplicated options).
        This wrapper re-reads the position and retries, returning $true only
        when the cursor is confirmed where requested.
    #>
    [CmdletBinding()] param([int]$X, [int]$Y)
    for ($attempt = 0; $attempt -lt 3; $attempt++) {
        try { [Console]::SetCursorPosition($X, $Y) } catch { Start-Sleep -Milliseconds 30; continue }
        try {
            if ([Console]::CursorLeft -eq $X -and [Console]::CursorTop -eq $Y) { return $true }
        } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
        Start-Sleep -Milliseconds 30
    }
    try { [Console]::SetCursorPosition($X, $Y); return $true } catch { return $false }
}

function Clear-Console {
    <#
    .SYNOPSIS
        Clears the screen without crashing on redirected/invalid consoles.
    .DESCRIPTION
        Clear-Host throws "The handle is invalid" (Controlador no valido)
        when the script runs with redirected output or without a real
        console driver (pipes, CI, some launchers). Under conpty it may
        also erase WITHOUT homing the cursor, leaving the next draw
        starting wherever the cursor happened to be (non-deterministic
        misalignment). Erase AND force home, best-effort.
    #>
    try { Clear-Host } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    try { [Console]::SetCursorPosition(0, 0) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
}

function Test-MenuHeader {
    <#.SYNOPSIS True when a menu option is a non-selectable section header (starts with the box horizontal glyph '─').#>
    [CmdletBinding()] param([string]$Option)
    return $Option.StartsWith([string]$Script:Box.H)
}

function Show-NumberedMenu {
    <#
    .SYNOPSIS
        Numbered fallback menu (no cursor anchoring needed). Used when the
        console is non-interactive OR too short for the arrow-key frame.
    #>
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Title,
        [Parameter(Mandatory)][string[]]$Options,
        [string]$Footer
    )
    Write-Banner -Compact
    Write-BoxTop -Title $Title
    $n = 0
    for ($i = 0; $i -lt $Options.Count; $i++) {
        if (Test-MenuHeader $Options[$i]) { Write-BoxLine ('  ' + $Options[$i]) }
        else { $n++; Write-BoxLine ("[{0}] {1}" -f $n, $Options[$i]) }
    }
    if ($Footer) { Write-BoxSeparator; Write-BoxLine $Footer }
    Write-BoxBottom
    while ($true) {
        Write-Host -NoNewline '  Select an option: ' -ForegroundColor $Script:Palette.Prompt
        $c = (Read-Host).Trim()
        if ($c -match '^\d+$') {
            $n = [int]$c
            $pos = 0
            for ($i = 0; $i -lt $Options.Count; $i++) {
                if (Test-MenuHeader $Options[$i]) { continue }
                $pos++
                if ($pos -eq $n) { return $i }
            }
        }
        Write-Warn 'Invalid option.'
    }
}

function Read-MenuSelection {
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Title,
        [Parameter(Mandatory)][string[]]$Options,
        [int]$DefaultIndex = 0,
        [string]$Footer
    )
    # Options starting with the box H glyph ('─ Section ─') render as centered,
    # non-selectable section headers (lazygit/k9s-style grouping). Navigation
    # skips them; numeric selection maps to the n-th selectable item. The
    # return contract is unchanged: the array index of the selected option.
    $selected = if ($DefaultIndex -ge 0 -and $DefaultIndex -lt $Options.Count -and -not (Test-MenuHeader $Options[$DefaultIndex])) { $DefaultIndex } else { -1 }
    if ($selected -lt 0) {
        for ($i = 0; $i -lt $Options.Count; $i++) { if (-not (Test-MenuHeader $Options[$i])) { $selected = $i; break } }
    }
    if ($selected -lt 0) { $selected = 0 }

    if (-not (Test-InteractiveConsole)) {
        return (Show-NumberedMenu -Title $Title -Options $Options -Footer $Footer)
    }

    # Viewport fit-check: the arrow-key frame is drawn ONCE and repainted by
    # absolute row address. If the frame is taller than the viewport, conpty
    # scrolls mid-draw and every computed row anchor goes stale (the root
    # cause of the v2.2.x "missing/shifted options" bugs, microsoft/terminal
    # #8312 class). Full banner = 18 rows, compact banner = 8 rows; frame
    # adds options.Count + 4. Below the compact minimum, use the numbered
    # fallback, which needs no anchoring at all.
    $compact = $false
    try {
        $vh = [Console]::WindowHeight
        $frameRows = $Options.Count + 4
        if ($vh -ge (18 + $frameRows)) {
            $compact = $false
        }
        elseif ($vh -ge (8 + $frameRows)) {
            $compact = $true
        }
        else {
            return (Show-NumberedMenu -Title $Title -Options $Options -Footer $Footer)
        }
    } catch { $compact = $false }

    # Interactive: arrow-key navigation with in-place repaint (Istar-Pack style).
    # The banner + box frame are drawn ONCE; each key press repaints only the
    # two rows that changed (old + new selection), so navigation never flashes.
    # Row addresses are computed arithmetically from ONE stable cursor read
    # taken before the option rows are drawn — there are zero post-draw
    # CursorTop reads (those go stale in Windows Terminal / conpty, #8312).

    Update-PaletteFromTheme
    Update-BoxWidth
    Write-Banner -Compact:$compact
    Write-BoxTop -Title $Title
    # Stable read: repeat until two consecutive reads agree (conpty staleness).
    $menuTop = [Console]::CursorTop
    for ($r = 0; $r -lt 3; $r++) {
        $probe = [Console]::CursorTop
        if ($probe -eq $menuTop) { break }
        $menuTop = $probe
    }
    $inner = $Script:BoxWidth - 4
    for ($i = 0; $i -lt $Options.Count; $i++) { Write-BoxLine '' }   # placeholders
    $hasFooter = -not [string]::IsNullOrEmpty($Footer)
    if ($hasFooter) { Write-BoxSeparator; Write-BoxLine '' }
    Write-BoxBottom
    Write-Host (Center-Text '  ↑↓ navigate · Enter select · Esc back · 1-9 jump' $Script:BoxWidth) -ForegroundColor $Script:Palette.Muted
    # Deterministic layout — every helper above emits exactly one line, so all
    # rows derive from $menuTop with no further cursor reads:
    $footerRow = $menuTop + $Options.Count + 1
    $bottomExtra = if ($hasFooter) { 2 } else { 1 }
    $bottomRow = $menuTop + $Options.Count + $bottomExtra
    $hintRow   = $bottomRow + 1

    $drawOption = {
        param($index, $isSelected)
        $row = $menuTop + $index
        try { [Console]::SetCursorPosition(0, $row) } catch { return }
        $opt = $Options[$index]
        if (Test-MenuHeader $opt) {
            # Section header: centered muted divider, never selected.
            $t = $opt
            if ($t.Length -gt ($inner - 4)) { $t = $t.Substring(0, $inner - 4) }
            $deco = $inner - $t.Length
            $side = [int][Math]::Floor($deco / 2)
            $content = ($Script:Box.H * $side) + $t + ($Script:Box.H * ($deco - $side))
            $pad = $inner - $content.Length
            if ($pad -lt 0) { $content = $content.Substring(0, $inner); $pad = 0 }
            Write-Host -NoNewline ('  ' + $Script:Box.V + ' ' + (' ' * $inner) + ' ' + $Script:Box.V) -ForegroundColor $Script:Palette.Muted
            try { [Console]::SetCursorPosition(0, $row) } catch { return }
            Write-Host -NoNewline ('  ' + $Script:Box.V + ' ') -ForegroundColor $Script:Palette.Muted
            Write-Host -NoNewline ($content + (' ' * $pad)) -ForegroundColor $Script:Palette.Muted
            Write-Host -NoNewline (' ' + $Script:Box.V) -ForegroundColor $Script:Palette.Muted
            return
        }
        $marker = if ($isSelected) { $Script:Box.Bullet } else { ' ' }
        $line = " $marker  $opt"
        if ($line.Length -gt $inner) { $line = $line.Substring(0, $inner) }
        $pad = $inner - $line.Length
        $fg = if ($isSelected) { $Script:Palette.Accent } else { $Script:Palette.Primary }
        # Clear the row first (overwrite with spaces), then paint.
        Write-Host -NoNewline ('  ' + $Script:Box.V + ' ' + (' ' * $inner) + ' ' + $Script:Box.V) -ForegroundColor $Script:Palette.Muted
        try { [Console]::SetCursorPosition(0, $row) } catch { return }
        Write-Host -NoNewline ('  ' + $Script:Box.V + ' ') -ForegroundColor $Script:Palette.Muted
        Write-Host -NoNewline ($line + (' ' * $pad)) -ForegroundColor $fg
        Write-Host -NoNewline (' ' + $Script:Box.V) -ForegroundColor $Script:Palette.Muted
    }

    $drawFooter = {
        if ($hasFooter) {
            $t = $Footer
            if ($t.Length -gt ($inner - 6)) { $t = $t.Substring(0, $inner - 6) }
            $decoLen  = $inner - $t.Length - 2
            $sideLen  = [int][Math]::Floor($decoLen / 2)
            $rightLen = $decoLen - $sideLen
            $content = ($Script:Box.H * $sideLen) + ' ' + $t + ' ' + ($Script:Box.H * $rightLen)
            $pad = $inner - $content.Length
            if ($pad -lt 0) { $content = $content.Substring(0, $inner); $pad = 0 }
            try { [Console]::SetCursorPosition(0, $footerRow) } catch { return }
            Write-Host -NoNewline ('  ' + $Script:Box.V + ' ' + $content + (' ' * $pad) + ' ' + $Script:Box.V) -ForegroundColor $Script:Palette.Accent
        }
    }

    # Initial paint of all options + footer, then park the cursor on the hint.
    for ($i = 0; $i -lt $Options.Count; $i++) {
        & $drawOption $i ($i -eq $selected)
    }
    & $drawFooter
    try { [Console]::SetCursorPosition(0, $hintRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }

    while ($true) {
        $key = [Console]::ReadKey($true)
        $oldSelected = $selected
        switch ($key.Key) {
            'UpArrow'   {
                do { $selected = ($selected - 1 + $Options.Count) % $Options.Count }
                while ((Test-MenuHeader $Options[$selected]) -and $selected -ne $oldSelected)
            }
            'DownArrow' {
                do { $selected = ($selected + 1) % $Options.Count }
                while ((Test-MenuHeader $Options[$selected]) -and $selected -ne $oldSelected)
            }
            'Home'      { $selected = 0; while (Test-MenuHeader $Options[$selected]) { $selected++ } }
            'End'       { $selected = $Options.Count - 1; while (Test-MenuHeader $Options[$selected]) { $selected-- } }
            'Enter'     {
                try { [Console]::SetCursorPosition(0, $hintRow + 1) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                Write-Host ''; return $selected
            }
            'Escape'    {
                try { [Console]::SetCursorPosition(0, $hintRow + 1) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                Write-Host ''; return -1
            }
            default {
                $dk = $key.KeyChar
                if ($dk -match '^\d$') {
                    $n = [int]$dk.ToString()
                    if ($n -ge 1) {
                        # Numbers map to the n-th SELECTABLE item (headers excluded).
                        $pos = 0; $target = -1
                        for ($i = 0; $i -lt $Options.Count; $i++) {
                            if (Test-MenuHeader $Options[$i]) { continue }
                            $pos++
                            if ($pos -eq $n) { $target = $i; break }
                        }
                        if ($target -ge 0) {
                            try { [Console]::SetCursorPosition(0, $hintRow + 1) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                            Write-Host ''; return $target
                        }
                    }
                }
            }
        }
        # Only repaint the two rows that changed (old and new selected).
        if ($selected -ne $oldSelected) {
            & $drawOption $oldSelected $false
            & $drawOption $selected   $true
            try { [Console]::SetCursorPosition(0, $hintRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
        }
    }
}

# Progress bar with 4 styles: Blocks, Dots, Arrow, Solid
function Write-ProgressBar {
    param(
        [int]$Percent = 0,
        [int]$Width = 30,
        [ValidateSet('Blocks', 'Dots', 'Arrow', 'Solid')][string]$Style = 'Blocks',
        [string]$Label = ''
    )
    $Percent = [Math]::Min(100, [Math]::Max(0, $Percent))
    $filled = [int]($Width * $Percent / 100)
    $empty  = $Width - $filled
    
    $barChar   = switch ($Style) { 'Blocks' { '█' }; 'Dots' { '●' }; 'Arrow' { '▶' }; 'Solid' { '▓' } }
    $emptyChar = '░'
    
    $bar = ($barChar * $filled) + ($emptyChar * $empty)
    $display = if ($Label) { "$Label [$bar] $Percent%" } else { "[$bar] $Percent%" }
    Write-Host $display -ForegroundColor $Script:Palette.Accent
}

function New-Spinner {
    <#
    .SYNOPSIS
        Creates a spinner state object to be updated in a loop.
        Falls back gracefully when no interactive console is available
        (e.g. dot-sourced in tests or piped output).
    .PARAMETER Style
        Frame set: Braille, Block, Classic, Geometric.
    #>
    [CmdletBinding()] param(
        [string]$Label = 'Working',
        [ValidateSet('Braille','Block','Classic','Geometric')][string]$Style = 'Braille'
    )
    $frames = switch ($Style) {
        'Braille'   { @(([char]0x280B),([char]0x2819),([char]0x2839),([char]0x2838),([char]0x283C),([char]0x2834)) }
        'Block'     { @(([char]0x2596),([char]0x2598),([char]0x259D),([char]0x2592)) }
        'Classic'   { @('|','/','-','\') }
        'Geometric' { @(([char]0x25E4),([char]0x25E5),([char]0x25E2),([char]0x25E3)) }
    }
    $top = -1
    try { $top = [Console]::CursorTop } catch {
        try { $top = $Host.UI.RawUI.CursorPosition.Y } catch { $top = -1 }
    }
    return [PSCustomObject]@{
        Frames = $frames
        Index  = 0
        Label  = $Label
        Top    = $top
    }
}

function Update-Spinner {
    <#.SYNOPSIS Paints the next spinner frame in place.#>
    [CmdletBinding()] param([Parameter(Mandatory)]$Spinner)
    $frame = $Spinner.Frames[$Spinner.Index]
    $Spinner.Index = ($Spinner.Index + 1) % $Spinner.Frames.Count
    $null = Set-ConsoleCursorPosition -X 0 -Y $Spinner.Top
    $line = "  $frame $($Spinner.Label)...   "
    Write-Host -NoNewline $line -ForegroundColor $Script:Palette.Accent
}

function Complete-Spinner {
    <#.SYNOPSIS Clears the spinner line and prints a final status message.#>
    [CmdletBinding()] param(
        [Parameter(Mandatory)]$Spinner,
        [string]$FinalMessage,
        [switch]$Success
    )
    $null = Set-ConsoleCursorPosition -X 0 -Y $Spinner.Top
    Write-Host -NoNewline (' ' * 80)
    $null = Set-ConsoleCursorPosition -X 0 -Y $Spinner.Top
    if ($FinalMessage) {
        if ($Success) {
            Write-Host ("  [+] $FinalMessage") -ForegroundColor $Script:Palette.Success
        } else {
            Write-Host ("  [-] $FinalMessage") -ForegroundColor $Script:Palette.Danger
        }
    } else {
        Write-Host ''
    }
}

# ============================================================================
# 8a. SPICETIFY CONFIG: support both the new config.yaml and legacy .ini
# ============================================================================

function Get-SpicetifyConfigFile {
    $yaml = Join-Path $Script:UserDir 'config.yaml'
    if (Test-Path -LiteralPath $yaml) { return $yaml }
    $ini = Join-Path $Script:UserDir 'config-xpui.ini'
    if (Test-Path -LiteralPath $ini) { return $ini }
    return $yaml  # default to the new format path even if not yet created
}

function Read-SpicetifyConfigValue {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Key, [string]$Path)
    if (-not $Path) { $Path = Get-SpicetifyConfigFile }
    if (-not (Test-Path -LiteralPath $Path)) { return $null }
    $lines = Get-Content -LiteralPath $Path -Encoding UTF8
    $escapedKey = [regex]::Escape($Key)
    foreach ($l in $lines) {
        # Supports both YAML (key: value) and legacy INI (key = value) formats.
        if ($l -match "^\s*$escapedKey\s*[:=]\s*(.+?)\s*$") {
            return $Matches[1].Trim('"', "'")
        }
    }
    return $null
}

# ============================================================================
# 8b. SELF-UPDATE: pull the latest script from GitHub
# ============================================================================

function Test-NewerVersion {
    [CmdletBinding()]
    param([string]$Current, [string]$Candidate)
    try {
        $c = [version]($Current.TrimStart('vV'))
        $n = [version]($Candidate.TrimStart('vV'))
        return $n -gt $c
    } catch { Write-Verbose "Invalid version string: $_"; return $false }
}

# Official-installer exception (see IstarFormat/AGENTS.md): self-update downloads and replaces this script from the official repository URL.
function Invoke-SelfUpdate {
    [CmdletBinding()] param([switch]$Force)
    Write-Step 'Checking for updates...'
    $tmp = Join-Path $env:TEMP ('sm_update_' + [guid]::NewGuid().ToString() + '.ps1')
    try {
        # Official-installer exception (see IstarFormat/AGENTS.md): downloads the replacement script from $Script:UpdateUrl.
        Invoke-WebRequest -Uri $Script:UpdateUrl -OutFile $tmp -UseBasicParsing -ErrorAction Stop
    } catch {
        Write-Err ("Update check failed: " + $_.Exception.Message)
        return $false
    }
    $text = Get-Content -LiteralPath $tmp -Raw -Encoding UTF8
    $firstLine = (([string]$text -replace '^\uFEFF', '') -split "`r?`n")[0]
    if ([string]::IsNullOrWhiteSpace($text) -or $firstLine -notmatch '^#Requires') {
        Write-Warning 'Self-update aborted: downloaded file is empty or does not start with #Requires. The current script was not replaced.'
        Remove-Item $tmp -Force
        return $false
    }
    # Matches both the legacy '.VERSION x.y.z' marker and the standard
    # header line 'Version : x.y.z' used by this script.
    if ($text -notmatch '(?m)^\s*(?:\.VERSION|Version)\s*:?\s+v?([0-9]+\.[0-9]+\.[0-9]+)') {
        Write-Err 'Could not read the remote version.'
        Remove-Item $tmp -Force
        return $false
    }
    $remote = $Matches[1]
    if (-not $Force -and -not (Test-NewerVersion -Current $Script:AppVersion -Candidate $remote)) {
        Write-Ok "Already up to date (v$Script:AppVersion)."
        Remove-Item $tmp -Force
        return $false
    }
    # A download truncated after the header still passes the checks above;
    # refuse to replace this script unless the temp file parses cleanly.
    $updateTokens = $null; $updateErrors = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile(
        $tmp, [ref]$updateTokens, [ref]$updateErrors)
    if ($updateErrors.Count -gt 0) {
        Write-Warning 'Self-update aborted: downloaded file failed to parse. The current script was not replaced.'
        Remove-Item $tmp -Force
        return $false
    }
    Write-Step ("Updating v$Script:AppVersion -> v$remote...")
    if (-not (Test-Path -LiteralPath $Script:BackupDir)) {
        New-Item -ItemType Directory -Path $Script:BackupDir -Force | Out-Null
    }
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $bak = Join-Path $Script:BackupDir ("Spicetify_Manager-" + $Script:AppVersion + '-' + $stamp + '.ps1')
    Copy-Item -LiteralPath $Script:SelfPath -Destination $bak -Force
    Copy-Item -LiteralPath $tmp -Destination $Script:SelfPath -Force
    Write-Ok "Updated to v$remote. Restart the script to use the new version."
    Write-Log -Level INFO -Text ("Self-update: v$Script:AppVersion -> v$remote")
    Remove-Item $tmp -Force
    return $true
}

# ============================================================================
# 8c. PROFILES: named configuration snapshots
# ============================================================================

function Get-ProfilePath {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Name)
    $safe = $Name -replace '[^\w\-]', '_'
    return Join-Path $Script:ProfilesDir ($safe + '.json')
}

function Save-Profile {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Name)
    if (-not (Test-Path -LiteralPath $Script:ProfilesDir)) {
        New-Item -ItemType Directory -Path $Script:ProfilesDir -Force | Out-Null
    }
    $obj = [PSCustomObject]@{
        ShowProgress    = $Script:Settings.ShowProgress
        DebugMode       = $Script:Settings.DebugMode
        AutoFixSpotify  = $Script:Settings.AutoFixSpotify
        AutoOpenSpotify = $Script:Settings.AutoOpenSpotify
        AutoBackup      = $Script:Settings.AutoBackup
        Theme           = $Script:Settings.Theme
    }
    $obj | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Get-ProfilePath $Name) -Encoding UTF8
    Write-Log -Level INFO -Text ("Profile saved: $Name")
    return $true
}

function Load-Profile {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Name)
    $path = Get-ProfilePath $Name
    if (-not (Test-Path -LiteralPath $path)) { Write-Err "Profile '$Name' not found."; return $false }
    try {
        $json = Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($null -ne $json.Theme)           { $Script:Settings.Theme           = [string]$json.Theme }
        if ($null -ne $json.ShowProgress)    { $Script:Settings.ShowProgress    = [bool]$json.ShowProgress }
        if ($null -ne $json.DebugMode)       { $Script:Settings.DebugMode       = [bool]$json.DebugMode }
        if ($null -ne $json.AutoFixSpotify)  { $Script:Settings.AutoFixSpotify  = [bool]$json.AutoFixSpotify }
        if ($null -ne $json.AutoOpenSpotify) { $Script:Settings.AutoOpenSpotify = [bool]$json.AutoOpenSpotify }
        if ($null -ne $json.AutoBackup)      { $Script:Settings.AutoBackup      = [bool]$json.AutoBackup }
        $Script:Settings.LastUsed      = $Name
        $Script:CurrentThemeName = $Script:Settings.Theme
        Update-PaletteFromTheme
        Write-Log -Level INFO -Text ("Profile loaded: $Name")
        return $true
    } catch { Write-Err ("Load failed: " + $_.Exception.Message); return $false }
}

function Get-ProfileList {
    if (-not (Test-Path -LiteralPath $Script:ProfilesDir)) { return @() }
    return @(Get-ChildItem -LiteralPath $Script:ProfilesDir -Filter '*.json' -File | ForEach-Object { $_.BaseName })
}

# ============================================================================
# 8d. MARKETPLACE & ONLINE CATALOG (v2.4.0)
# ============================================================================
# The Marketplace itself is a Spotify sidebar app (best browsed inside
# Spotify), but everything it installs is just files + `spicetify config`
# + `spicetify apply` — which this script CAN do. These helpers bring the
# Marketplace catalog into the TUI using the same discovery mechanism the
# Marketplace app uses (GitHub topic tags + manifest.json per repo, see
# spicetify/marketplace wiki "Publishing to Marketplace"): browse online,
# download, enable, apply. CSS snippets are localStorage-only inside the
# Marketplace app and cannot be managed from the CLI (documented
# limitation, see TROUBLESHOOTING.md).

$Script:GitHubApiBase         = 'https://api.github.com'
$Script:GitHubRawBase         = 'https://raw.githubusercontent.com'
$Script:CommunityThemesRepo   = 'spicetify/spicetify-themes'
$Script:CommunityThemesBranch = 'master'

# Extensions that ship with the Spicetify CLI itself
# (spicetify.app/docs/customization/extensions). Always available offline.
$Script:BuiltinExtensions = @(
    @{ File = 'fullAppDisplay.js'; Label = 'Full App Display - fullscreen album art' }
    @{ File = 'bookmark.js';       Label = 'Bookmark - quick-save pages and tracks' }
    @{ File = 'trashbin.js';       Label = 'Trash Bin - auto-skip songs and artists' }
    @{ File = 'shuffle+.js';       Label = 'Shuffle+ - true Fisher-Yates shuffle' }
    @{ File = 'loopyLoop.js';      Label = 'Loopy Loop - loop a section of a track' }
)

function Get-GitHubApiJson {
    <#.SYNOPSIS GETs a GitHub API URL. Returns $null on any failure (offline / rate-limit).#>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Uri)
    try {
        return Invoke-RestMethod -Uri $Uri -Headers @{ 'User-Agent' = 'Istar-SpicetifyManager' } -TimeoutSec 20 -UseBasicParsing -ErrorAction Stop
    } catch {
        Write-Debug "GitHub API failed: $($_.Exception.Message)"
        return $null
    }
}

function Resolve-GitHubRawUrl {
    <#.SYNOPSIS Builds a raw.githubusercontent URL, passing absolute http(s) paths through untouched.#>
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Owner,
        [Parameter(Mandatory)][string]$Repo,
        [Parameter(Mandatory)][string]$Branch,
        [Parameter(Mandatory)][string]$Path
    )
    if ($Path -match '^https?://') { return $Path }
    return "$Script:GitHubRawBase/$Owner/$Repo/$Branch/$Path"
}

function ConvertFrom-ExtensionManifest {
    <#
    .SYNOPSIS
        Parses a Marketplace extension manifest.json (object or array) into catalog items.
    .DESCRIPTION
        Pure function (no network): returns one PSCustomObject per extension
        (Name/Description/Repo/Branch/Main/Stars). Entries missing name or
        main are skipped. A per-manifest "branch" overrides the repo default.
    #>
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$ManifestJson,
        [Parameter(Mandatory)][string]$RepoFullName,
        [string]$DefaultBranch = 'main',
        [int]$Stars = 0
    )
    $items = @()
    try { $manifest = $ManifestJson | ConvertFrom-Json -ErrorAction Stop } catch { Write-Verbose "Manifest parse failed: $_"; return @() }
    foreach ($entry in @($manifest)) {
        if (-not $entry.name -or -not $entry.main) { continue }
        $branch = if ($entry.branch) { [string]$entry.branch } else { $DefaultBranch }
        $items += [PSCustomObject]@{
            Name        = [string]$entry.name
            Description = if ($entry.description) { [string]$entry.description } else { '' }
            Repo        = $RepoFullName
            Branch      = $branch
            Main        = [string]$entry.main
            Stars       = $Stars
        }
    }
    return $items
}

function Get-MarketplaceExtensionCatalog {
    <#
    .SYNOPSIS
        Searches the Marketplace extension catalog (GitHub topic:spicetify-extensions, stars first).
    .DESCRIPTION
        Mirrors Marketplace discovery: topic search, then manifest.json per
        repo. Unauthenticated search API allows ~10 req/min: keep $Limit
        small. Returns catalog items or @() on failure (offline/rate-limit).
    #>
    [CmdletBinding()] param([string]$Search = '', [int]$Limit = 10)
    $q = 'topic:spicetify-extensions'
    if ($Search -and $Search.Trim()) { $q += ' ' + $Search.Trim() + ' in:name,description,readme' }
    $uri = $Script:GitHubApiBase + '/search/repositories?q=' + [uri]::EscapeDataString($q) + '&sort=stars&order=desc&per_page=' + $Limit
    $search = Get-GitHubApiJson -Uri $uri
    if ($null -eq $search -or $null -eq $search.items) { return @() }
    $catalog = @()
    foreach ($repo in @($search.items)) {
        $full = [string]$repo.full_name
        if (-not $full -or $full -notmatch '^([^/]+)/([^/]+)$') { continue }
        $owner = $Matches[1]; $name = $Matches[2]
        $branch = if ($repo.default_branch) { [string]$repo.default_branch } else { 'main' }
        $stars = if ($repo.stargazers_count) { [int]$repo.stargazers_count } else { 0 }
        $manifestUrl = Resolve-GitHubRawUrl -Owner $owner -Repo $name -Branch $branch -Path 'manifest.json'
        try {
            $resp = Invoke-WebRequest -UseBasicParsing -Uri $manifestUrl -Headers @{ 'User-Agent' = 'Istar-SpicetifyManager' } -TimeoutSec 20 -ErrorAction Stop
            $text = [string]$resp.Content
        } catch { Write-Verbose "Manifest fetch failed for ${full}: $_"; continue }
        $catalog += ConvertFrom-ExtensionManifest -ManifestJson $text -RepoFullName $full -DefaultBranch $branch -Stars $stars
        if ($catalog.Count -ge $Limit) { break }
    }
    return $catalog
}

function Enable-ExtensionByFile {
    <#
    .SYNOPSIS
        Enables one extension file (config + apply), skipping duplicates.
    #>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$File)
    $raw = Read-SpicetifyConfigValue -Key 'extensions'
    $enabled = @()
    if ($raw) { $enabled = @($raw -split '\|' | ForEach-Object { $_.Trim() } | Where-Object { $_ }) }
    if ($enabled -notcontains $File) {
        $null = Invoke-Spicetify -SpicetifyArgs @('config','extensions',$File) -AllowFailure
    }
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('apply')
    if ($res.Success) {
        Write-SuccessBox -Title 'EXTENSION ENABLED' -Summary @("$File is now active.") -NextSteps @(
            'Press Ctrl+Shift+R in Spotify if it does not show yet'
        )
        Start-SpotifyProcess
        return $true
    }
    Write-Warn 'Apply failed. Try Quick repair (option 2).'
    return $false
}

function Install-MarketplaceExtension {
    <#
    .SYNOPSIS
        Downloads a catalog extension into Extensions/ and enables it.
    #>
    [CmdletBinding()] param([Parameter(Mandatory)][PSCustomObject]$Item)
    Write-Banner
    Write-BoxTop 'INSTALL EXTENSION'
    Write-BoxLine $Item.Name
    if ($Item.Description) { Write-BoxLine $Item.Description }
    Write-BoxLine ("Repo: " + $Item.Repo)
    Write-BoxBottom
    Write-Warn 'Community code: Marketplace items are NOT validated by Spicetify.'
    if (-not (Read-YesNo '  Install it anyway? (y/n)')) { return $false }
    if ($Item.Repo -notmatch '^([^/]+)/([^/]+)$') { Write-Err 'Bad repo coordinates.'; return $false }
    $url  = Resolve-GitHubRawUrl -Owner $Matches[1] -Repo $Matches[2] -Branch $Item.Branch -Path $Item.Main
    $leaf = Split-Path -Leaf $Item.Main
    $destDir = Join-Path $Script:UserDir 'Extensions'
    try {
        if (-not (Test-Path -LiteralPath $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
        Write-Step ("Downloading $leaf ...")
        Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile (Join-Path $destDir $leaf) -ErrorAction Stop
        Write-Ok "Saved to Extensions/$leaf"
    } catch { Write-Err ("Download failed: " + $_.Exception.Message); return $false }
    return (Enable-ExtensionByFile -File $leaf)
}

function Get-CommunityThemeList {
    <#
    .SYNOPSIS
        Lists theme folders in the official spicetify/spicetify-themes repo.
    #>
    [CmdletBinding()] param()
    $uri = $Script:GitHubApiBase + '/repos/' + $Script:CommunityThemesRepo + '/contents/?ref=' + $Script:CommunityThemesBranch
    $entries = Get-GitHubApiJson -Uri $uri
    if ($null -eq $entries) { return @() }
    return @($entries |
        Where-Object { $_.type -eq 'dir' -and $_.name -notmatch '^(\.github|_Extra|text)$' } |
        ForEach-Object { [string]$_.name } |
        Sort-Object)
}

function Install-CommunityTheme {
    <#
    .SYNOPSIS
        Downloads color.ini + user.css (+theme.js best-effort) into Themes/ and applies the theme.
    #>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Name)
    if ($Name -notmatch '^[\w\-. ]+$') { Write-Err 'Invalid theme name.'; return $false }
    if ($Script:CommunityThemesRepo -notmatch '^([^/]+)/([^/]+)$') { Write-Err 'Bad themes repo.'; return $false }
    $owner = $Matches[1]; $repo = $Matches[2]
    $themeDir = Join-Path (Join-Path $Script:UserDir 'Themes') $Name
    try {
        if (-not (Test-Path -LiteralPath $themeDir)) { New-Item -ItemType Directory -Path $themeDir -Force | Out-Null }
        foreach ($file in @('color.ini','user.css')) {
            $url = Resolve-GitHubRawUrl -Owner $owner -Repo $repo -Branch $Script:CommunityThemesBranch -Path ("$Name/$file")
            Write-Step ("Downloading $Name/$file ...")
            Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile (Join-Path $themeDir $file) -ErrorAction Stop
        }
        try {
            $url = Resolve-GitHubRawUrl -Owner $owner -Repo $repo -Branch $Script:CommunityThemesBranch -Path ("$Name/theme.js")
            Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile (Join-Path $themeDir 'theme.js') -ErrorAction Stop
        } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
        Write-Ok "Theme '$Name' downloaded."
    } catch { Write-Err ("Download failed: " + $_.Exception.Message); return $false }
    $null = Invoke-Spicetify -SpicetifyArgs @('config','current_theme',$Name) -AllowFailure
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('apply')
    if ($res.Success) {
        Write-SuccessBox -Title 'THEME INSTALLED' -Summary @("Theme '$Name' is now active.") -NextSteps @(
            'Use "Color scheme" for theme variants (Dark, Light, ...)'
            'Press Ctrl+Shift+R in Spotify if colors look stale'
        )
        Start-SpotifyProcess
        return $true
    }
    Write-Warn 'Apply failed. Try Quick repair (option 2).'
    return $false
}

function Get-ThemeColorSchemes {
    <#
    .SYNOPSIS
        Returns the [Scheme] sections of a theme's color.ini (deduplicated).
    #>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$ThemeName)
    $ini = Join-Path (Join-Path (Join-Path $Script:UserDir 'Themes') $ThemeName) 'color.ini'
    if (-not (Test-Path -LiteralPath $ini)) { return @() }
    $schemes = @()
    foreach ($l in (Get-Content -LiteralPath $ini -Encoding UTF8)) {
        if ($l -match '^\s*\[(.+?)\]\s*$') { $schemes += $Matches[1].Trim() }
    }
    return @($schemes | Sort-Object -Unique)
}

function Test-MarketplaceInstalled {
    <#
    .SYNOPSIS
        Reports whether the Marketplace sidebar app is present AND enabled.
    #>
    [CmdletBinding()] param()
    $folder = Join-Path (Join-Path $Script:UserDir 'CustomApps') 'marketplace'
    $folderExists = Test-Path -LiteralPath $folder
    $enabled = $false
    $raw = Read-SpicetifyConfigValue -Key 'custom_apps'
    if ($raw) { $enabled = (@($raw -split '\|' | ForEach-Object { $_.Trim() }) -contains 'marketplace') }
    return [PSCustomObject]@{ FolderExists = [bool]$folderExists; Enabled = [bool]$enabled }
}

function Enable-MarketplaceApp {
    <#
    .SYNOPSIS
        Enables the already-downloaded Marketplace sidebar app (config + apply).
    #>
    [CmdletBinding()] param()
    $mp = Test-MarketplaceInstalled
    if (-not $mp.FolderExists) { Write-Err 'Marketplace files missing. Install it first.'; return $false }
    if ($mp.Enabled) { Write-Ok 'Marketplace already enabled.'; return $true }
    Write-Step 'Enabling the Marketplace sidebar app...'
    $null = Invoke-Spicetify -SpicetifyArgs @('config','custom_apps','marketplace') -AllowFailure
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('apply')
    if ($res.Success) { Write-Ok 'Marketplace enabled. Look for it in the Spotify sidebar.'; Start-SpotifyProcess; return $true }
    Write-Warn 'Apply failed. Try Quick repair (option 2).'
    return $false
}

function Show-OnlineExtensionsBrowser {
    Write-Banner
    $q = Read-Host '  Search extensions (ENTER = top starred)'
    Write-Step 'Querying the Marketplace catalog (GitHub)...'
    $spinner = New-Spinner 'Loading catalog...'
    $items = @(Get-MarketplaceExtensionCatalog -Search $q -Limit 10)
    Complete-Spinner $spinner -FinalMessage ("Found " + $items.Count + " extensions") -Success:($items.Count -gt 0)
    if ($items.Count -eq 0) {
        Write-Warn 'No results (offline or GitHub search rate-limit: ~10/min).'
        Write-Info 'See TROUBLESHOOTING.md - Marketplace catalog.'
        Read-AnyKey '  Press ENTER to continue...'
        return
    }
    $options = @($items | ForEach-Object { $_.Name + '  (stars: ' + $_.Stars + ')' }) + @('Back')
    $idx = Read-MenuSelection -Title 'MARKETPLACE EXTENSIONS' -Options $options -DefaultIndex 0 -Footer 'Top starred extensions'
    if ($idx -lt 0 -or $idx -ge $items.Count) { return }
    $null = Install-MarketplaceExtension -Item $items[$idx]
    Read-AnyKey '  Press ENTER to continue...'
}

function Show-CommunityThemesBrowser {
    Write-Banner
    Write-Step 'Listing official community themes (spicetify/spicetify-themes)...'
    $spinner = New-Spinner 'Loading themes...'
    $themes = @(Get-CommunityThemeList)
    Complete-Spinner $spinner -FinalMessage ("Found " + $themes.Count + " themes") -Success:($themes.Count -gt 0)
    if ($themes.Count -eq 0) {
        Write-Warn 'Could not reach GitHub (offline or rate-limited).'
        Read-AnyKey '  Press ENTER to continue...'
        return
    }
    $options = @($themes) + @('Back')
    $idx = Read-MenuSelection -Title 'COMMUNITY THEMES' -Options $options -DefaultIndex 0 -Footer 'Official theme collection'
    if ($idx -lt 0 -or $idx -ge $themes.Count) { return }
    $null = Install-CommunityTheme -Name $themes[$idx]
    Read-AnyKey '  Press ENTER to continue...'
}

function Show-BuiltinExtensionsMenu {
    $options = @($Script:BuiltinExtensions | ForEach-Object { $_['Label'] }) + @('Back')
    $idx = Read-MenuSelection -Title 'BUILT-IN EXTENSIONS' -Options $options -DefaultIndex 0 -Footer 'Ship with Spicetify - no download needed'
    if ($idx -lt 0 -or $idx -ge $Script:BuiltinExtensions.Count) { return }
    $null = Enable-ExtensionByFile -File $Script:BuiltinExtensions[$idx]['File']
    Read-AnyKey '  Press ENTER to continue...'
}

function Show-ColorSchemePicker {
    $theme = Read-SpicetifyConfigValue -Key 'current_theme'
    if (-not $theme) {
        Write-Warn 'No theme is active. Apply a theme first.'
        Read-AnyKey '  Press ENTER to continue...'
        return
    }
    $schemes = @(Get-ThemeColorSchemes -ThemeName $theme)
    if ($schemes.Count -eq 0) {
        Write-Warn "No color schemes found for '$theme' (missing color.ini?)."
        Read-AnyKey '  Press ENTER to continue...'
        return
    }
    $options = @($schemes) + @('Back')
    $idx = Read-MenuSelection -Title ("SCHEMES FOR $theme".ToUpper()) -Options $options -DefaultIndex 0
    if ($idx -lt 0 -or $idx -ge $schemes.Count) { return }
    $null = Invoke-Spicetify -SpicetifyArgs @('config','color_scheme',$schemes[$idx]) -AllowFailure
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('apply')
    if ($res.Success) {
        Write-Ok ("Scheme '" + $schemes[$idx] + "' applied to '$theme'.")
        Start-SpotifyProcess
    } else { Write-Warn 'Apply failed. Try Quick repair (option 2).' }
    Read-AnyKey '  Press ENTER to continue...'
}

function Show-MarketplaceStatus {
    Write-Banner
    $mp = Test-MarketplaceInstalled
    Write-BoxTop 'MARKETPLACE'
    $folderBadge  = if ($mp.FolderExists) { @('[ OK ]', $Script:Palette.Success) } else { @('[MISS]', $Script:Palette.Danger) }
    $enabledBadge = if ($mp.Enabled)      { @('[ OK ]', $Script:Palette.Success) } else { @('[WARN]', $Script:Palette.Warning) }
    Write-BoxKeyValue -Key 'files'   -Value $folderBadge[0]  -KeyColor $Script:Palette.Muted -ValueColor $folderBadge[1]
    Write-BoxKeyValue -Key 'enabled' -Value $enabledBadge[0] -KeyColor $Script:Palette.Muted -ValueColor $enabledBadge[1]
    Write-BoxLine ''
    Write-BoxLine 'Browse & install inside Spotify sidebar.'
    Write-BoxLine 'This manager mirrors it: online catalog,'
    Write-BoxLine 'community themes, built-in extensions.'
    Write-BoxBottom
    if ($mp.Enabled) { Write-Ok 'Marketplace is ready.'; Read-AnyKey '  Press ENTER to continue...'; return }
    if ($mp.FolderExists) {
        if (Read-YesNo '  Enable the Marketplace sidebar app? (y/n)') { $null = Enable-MarketplaceApp }
    } else {
        if (Read-YesNo '  Marketplace not installed. Install now? This executes remote code from the official Marketplace installer URL. (y/n)') { $null = Install-Marketplace }
    }
    Read-AnyKey '  Press ENTER to continue...'
}

function Invoke-SpicetifyRefresh {
    $scopeOptions = @(
        'Everything (plain refresh)'
        'Theme files only (-s)'
        'Extensions only (-e)'
        'Custom apps only (-a)'
        'Config only (-c)'
        'Back'
    )
    $idx = Read-MenuSelection -Title 'REFRESH SCOPE' -Options $scopeOptions -DefaultIndex 0
    $flagMap = @('', '-s', '-e', '-a', '-c')
    if ($idx -lt 0 -or $idx -ge 5) { return }
    Write-Banner
    Stop-SpotifyProcess
    if ($flagMap[$idx]) { $null = Invoke-Spicetify -SpicetifyArgs @('refresh',$flagMap[$idx]) -AllowFailure }
    else { $null = Invoke-Spicetify -SpicetifyArgs @('refresh') -AllowFailure }
    Write-Info 'Press Ctrl+Shift+R in Spotify to see the changes.'
    Start-SpotifyProcess
    Read-AnyKey '  Press ENTER to continue...'
}

function Restart-SpotifyClient {
    Write-Banner
    Write-Step 'Restarting Spotify...'
    $res = Invoke-Spicetify -SpicetifyArgs @('restart') -AllowFailure
    if (-not $res.Success) {
        Write-Warn 'spicetify restart did not respond. Restarting manually...'
        Stop-SpotifyProcess
        Start-SpotifyProcess
    } else { Write-Ok 'Spotify restarted.' }
    Read-AnyKey '  Press ENTER to continue...'
}

function Clear-SpicetifyBackupFiles {
    Write-Banner
    Write-Warn 'This deletes Spicetify backup files (spicetify clear).'
    if (-not (Read-YesNo '  Continue? (y/n)')) { return }
    $null = Invoke-Spicetify -SpicetifyArgs @('clear') -AllowFailure
    Write-Ok 'Backup files cleared. Run backup before the next apply.'
    Read-AnyKey '  Press ENTER to continue...'
}

function Start-SpicetifyWatch {
    $scopeOptions = @(
        'Everything (-l)'
        'Theme only (-s)'
        'Extensions only (-e)'
        'Custom apps only (-a)'
        'Back'
    )
    $idx = Read-MenuSelection -Title 'WATCH SCOPE' -Options $scopeOptions -DefaultIndex 0
    $flagMap = @('-l', '-s', '-e', '-a')
    if ($idx -lt 0 -or $idx -ge 4) { return }
    Write-Banner
    Write-Info 'Watching for file changes. Press Ctrl+C to stop and return.'
    # Blocking by design (spicetify watch runs until interrupted).
    $null = Invoke-Spicetify -SpicetifyArgs @('watch',$flagMap[$idx]) -AllowFailure
    Read-AnyKey '  Press ENTER to continue...'
}

function Toggle-SpicetifyConfigFlag {
    <#
    .SYNOPSIS
        Flips a 0/1 spicetify config key (inject_css, replace_colors) and re-applies.
    #>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Key)
    Write-Banner
    $cur = Read-SpicetifyConfigValue -Key $Key
    $new = if ($cur -eq '1') { '0' } else { '1' }
    Write-Step ("Setting $Key = $new ...")
    $null = Invoke-Spicetify -SpicetifyArgs @('config',$Key,$new) -AllowFailure
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('apply')
    if ($res.Success) { Write-Ok "$Key = $new (applied)."; Start-SpotifyProcess }
    else { Write-Warn 'Apply failed. Try Quick repair (option 2).' }
    Read-AnyKey '  Press ENTER to continue...'
}

# About screen
function Show-About {
    Clear-Console
    Write-BoxTop 'ABOUT'
    Write-BoxLine "Spicetify Manager v$Script:AppVersion"
    Write-BoxLine "Author: $Script:AppAuthor"
    Write-BoxLine ''
    Write-BoxLine 'Professional Spotify + Spicetify CLI wrapper'
    Write-BoxLine 'Manage themes, extensions, marketplace, & more'
    Write-BoxLine ''
    Write-BoxLine 'Modern TUI with persistent JSON settings'
    Write-BoxLine 'Settings saved to: $HOME\.spicetify-manager'
    Write-BoxLine ''
    Write-BoxLine 'GitHub: github.com/Israleche/Istar-SpicetifyManager'
    Write-BoxLine ''
    Write-BoxLine 'License: MIT'
    Write-BoxBottom
    Read-AnyKey
}

# Fade-in effect for banner lines (instant, no delay to avoid flickering)
function Write-FadeIn {
    param(
        [Parameter(Mandatory)][string[]]$Lines,
        [int]$DelayMs = 0,
        [string]$Color = 'Red'
    )
    foreach ($line in $Lines) {
        Write-Host $line -ForegroundColor $Color
        if ($DelayMs -gt 0) { Start-Sleep -Milliseconds $DelayMs }
    }
}

# Banner
function Center-Text {
    <#.SYNOPSIS Returns $Text with left padding so it is centered within $Width.#>
    [CmdletBinding()] param([string]$Text, [Parameter(Mandatory)][int]$Width)
    $t = if ($Text.Length -gt $Width) { $Text.Substring(0, $Width) } else { $Text }
    $left = [int][Math]::Floor(($Width - $t.Length) / 2)
    return ((' ' * $left) + $t)
}

function Write-Banner {
    <#
    .SYNOPSIS
        Renders the app banner, with every element centered on the box
        width. Full mode (block art + separators) is 18 rows; -Compact mode
        keeps the block art in an exact 8-row budget so the arrow-menu
        frame always fits real viewports (see Read-MenuSelection).
    #>
    [CmdletBinding()] param([switch]$Compact)

    # Clear-Console is fast and prevents leftover content from previous
    # renders; safe on redirected/invalid consoles (no handle crash)
    Clear-Console

    Update-BoxWidth
    $width = $Script:BoxWidth
    $bar = '  ' + ([string]$Script:Box.H * ($width - 2))
    $art = @(
        '███████╗██████╗ ██╗ ██████╗███████╗████████╗██╗███████╗██╗   ██╗',
        '██╔════╝██╔══██╗██║██╔════╝██╔════╝╚══██╔══╝██║██╔════╝╚██╗ ██╔╝',
        '███████╗██████╔╝██║██║     █████╗     ██║   ██║█████╗   ╚████╔╝',
        '╚════██║██╔═══╝ ██║██║     ██╔══╝     ██║   ██║██╔══╝    ╚██╔╝',
        '███████║██║     ██║╚██████╗███████╗   ██║   ██║██║        ██║',
        '╚══════╝╚═╝     ╚═╝ ╚═════╝╚══════╝   ╚═╝   ╚═╝╚═╝        ╚═╝'
    )

    $prog = if ($Script:Settings.ShowProgress) { 'ON' } else { 'OFF' }
    $fix  = if ($Script:Settings.AutoFixSpotify)      { 'ON' } else { 'OFF' }
    $open = if ($Script:Settings.AutoOpenSpotify)     { 'ON' } else { 'OFF' }
    $statusText = "  progress:$prog  autofix:$fix  autoopen:$open"

    $writeStatus = {
        $sLen = $statusText.Length - 2
        $pad = [Math]::Max(0, [int][Math]::Floor(($width - $sLen) / 2))
        Write-Host -NoNewline (' ' * $pad) -ForegroundColor $Script:Palette.Muted
        Write-Host -NoNewline 'progress:' -ForegroundColor $Script:Palette.Muted
        if ($prog -eq 'ON') { Write-Host -NoNewline $prog -ForegroundColor $Script:Palette.On }
        else { Write-Host -NoNewline $prog -ForegroundColor $Script:Palette.Off }
        Write-Host -NoNewline '  autofix:' -ForegroundColor $Script:Palette.Muted
        if ($fix -eq 'ON') { Write-Host -NoNewline $fix -ForegroundColor $Script:Palette.On }
        else { Write-Host -NoNewline $fix -ForegroundColor $Script:Palette.Off }
        Write-Host -NoNewline '  autoopen:' -ForegroundColor $Script:Palette.Muted
        if ($open -eq 'ON') { Write-Host -NoNewline $open -ForegroundColor $Script:Palette.On }
        else { Write-Host -NoNewline $open -ForegroundColor $Script:Palette.Off }
        Write-Host ''
    }

    if ($Compact) {
        # Block-centered: ONE pad for all lines so the letters stay
        # vertically aligned (per-line centering makes the art look crooked).
        $artMax = ($art | ForEach-Object { $_.Length } | Measure-Object -Maximum).Maximum
        $artPad = [Math]::Max(0, [int][Math]::Floor(($width - $artMax) / 2))
        foreach ($l in $art) { Write-Host ((' ' * $artPad) + $l) -ForegroundColor $Script:Palette.Logo }
        Write-Host (Center-Text "MANAGER  v$($Script:AppVersion)  ·  By Israleche" $width) -ForegroundColor $Script:Palette.Muted
        & $writeStatus
        return
    }

    $artMax = ($art | ForEach-Object { $_.Length } | Measure-Object -Maximum).Maximum
    $artPad = [Math]::Max(0, [int][Math]::Floor(($width - $artMax) / 2))
    Write-Host ''
    Write-Host $bar -ForegroundColor $Script:Palette.Muted
    Write-Host ''
    foreach ($l in $art) { Write-Host ((' ' * $artPad) + $l) -ForegroundColor $Script:Palette.Logo }
    Write-Host ''
    Write-Host (Center-Text "MANAGER  v$($Script:AppVersion)" $width) -ForegroundColor $Script:Palette.Muted
    Write-Host (Center-Text 'By Israleche' $width) -ForegroundColor $Script:Palette.Muted
    Write-Host ''
    Write-Host $bar -ForegroundColor $Script:Palette.Muted
    & $writeStatus
    Write-Host $bar -ForegroundColor $Script:Palette.Muted
    Write-Host ''
}

# Admin check
function Test-RunningAsAdmin {
    try {
        $id = [Security.Principal.WindowsIdentity]::GetCurrent()
        $pr = New-Object Security.Principal.WindowsPrincipal($id)
        return $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch { return $false }
}

function Test-PowerShellVersion {
    try {
        $v = $PSVersionTable.PSVersion
        if ($v.Major -lt 5) { return $false }
        if ($v.Major -eq 5 -and $v.Minor -lt 1) { return $false }
        return $true
    } catch { return $false }
}

# Spicetify detection
function Test-SpicetifyInstalled { return [bool](Get-Command spicetify -ErrorAction SilentlyContinue) }

function Get-SpicetifyVersion {
    if (-not (Test-SpicetifyInstalled)) { return '' }
    try { $r = & spicetify -v 2>$null; return ($r | Out-String).Trim() } catch { return '' }
}

# Spotify detection
function Get-SpotifyExeCandidates {
    $list = @(
        (Join-Path $env:APPDATA 'Spotify\Spotify.exe'),
        (Join-Path $env:LOCALAPPDATA 'Spotify\Spotify.exe'),
        (Join-Path $env:LOCALAPPDATA 'Programs\Spotify\Spotify.exe'),
        (Join-Path $env:ProgramFiles 'Spotify\Spotify.exe')
    )
    if (${env:ProgramFiles(x86)}) { $list += (Join-Path ${env:ProgramFiles(x86)} 'Spotify\Spotify.exe') }
    # Scoop-installed Spotify — filesystem check (avoids noisy "Could not find" from scoop)
    $scoopSpot = Join-Path $env:USERPROFILE 'scoop\apps\spotify\current\Spotify.exe'
    if (Test-Path $scoopSpot) { $list += $scoopSpot }
    return $list | Where-Object { $_ -and (Test-Path $_) }
}

function Get-SpotifyDirCandidates {
    $list = @(
        (Join-Path $env:APPDATA 'Spotify'),
        (Join-Path $env:LOCALAPPDATA 'Spotify'),
        (Join-Path $env:LOCALAPPDATA 'Programs\Spotify'),
        (Join-Path $env:ProgramFiles 'Spotify')
    )
    if (${env:ProgramFiles(x86)}) { $list += (Join-Path ${env:ProgramFiles(x86)} 'Spotify') }
    $scoopSpotDir = Join-Path $env:USERPROFILE 'scoop\apps\spotify\current'
    if (Test-Path $scoopSpotDir) { $list += $scoopSpotDir }
    return $list | Where-Object { $_ -and (Test-Path $_) }
}

function Get-SpotifyPrefsCandidates {
    $list = @(
        (Join-Path $env:APPDATA 'Spotify\prefs'),
        (Join-Path $env:LOCALAPPDATA 'Spotify\prefs')
    )
    return $list | Where-Object { $_ -and (Test-Path $_) }
}

function Test-SpotifyDesktopInstalled { return [bool](Get-SpotifyExeCandidates | Select-Object -First 1) }

function Test-SpotifyStoreInstalled {
    try { $pkg = Get-AppxPackage -Name 'SpotifyAB.SpotifyMusic' -ErrorAction SilentlyContinue; if ($pkg) { return $true } } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    $alias = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\Spotify.exe'
    if (Test-Path $alias) { if (-not (Test-SpotifyDesktopInstalled)) { return $true } }
    return $false
}

function Get-SpotifyState {
    if (Test-SpotifyDesktopInstalled) { return 'desktop' }
    if (Test-SpotifyStoreInstalled)   { return 'store' }
    return 'missing'
}

function Test-SpotifyHasBeenOpened { return [bool](Get-SpotifyPrefsCandidates | Select-Object -First 1) }

function Test-SpicetifyInjected {
    <#
    .SYNOPSIS
        Checks if Spicetify is properly injected into Spotify's XPUI.
    .DESCRIPTION
        Verifies that spicetify.css/js or spicetify-routes-* files exist
        in the XPUI directory, indicating a successful apply.
    #>
    [CmdletBinding()] param()
    $xpui = Join-Path $env:APPDATA 'Spotify\Apps\xpui'
    if (-not (Test-Path $xpui)) { return $false }
    $marker = Join-Path $xpui 'spicetify.css'
    $routes = @(Get-ChildItem $xpui -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -like 'spicetify-routes-*' })
    return (Test-Path $marker) -or ($routes.Count -gt 0)
}

function Get-SpicetifyInjectionStatus {
    <#
    .SYNOPSIS
        Returns detailed injection status for extensions and custom apps.
    #>
    [CmdletBinding()] param()
    $spicetifyDir = Join-Path $env:APPDATA 'spicetify'
    $xpui = Join-Path $env:APPDATA 'Spotify\Apps\xpui'

    $status = [PSCustomObject]@{
        Injected      = $false
        Extensions    = @()
        CustomApps    = @()
        MissingExt    = @()
        MissingApps   = @()
    }

    if (-not (Test-Path $xpui)) { return $status }

    # Read config — D2 fix: guard against $null/empty from spicetify -c
    $configPath = $null
    try { $configPath = spicetify -c 2>$null } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    if ($configPath -and (Test-Path -LiteralPath $configPath)) {
        $config = Get-Content -LiteralPath $configPath -Raw -ErrorAction SilentlyContinue
        # Config file may be YAML (key: value) or legacy INI (key = value).
        $extMatch = [regex]::Match($config, 'extensions\s*[:=]\s*([^\r\n]+)')
        $appMatch = [regex]::Match($config, 'custom_apps\s*[:=]\s*([^\r\n]+)')
        if ($extMatch.Success) {
            $status.Extensions = $extMatch.Groups[1].Value.Split('|') | Where-Object { $_.Trim() }
        }
        if ($appMatch.Success) {
            $status.CustomApps = $appMatch.Groups[1].Value.Split('|') | Where-Object { $_.Trim() }
        }
    }

    # Check physical files
    $extDir = Join-Path $spicetifyDir 'Extensions'
    foreach ($ext in $status.Extensions) {
        if (-not (Test-Path (Join-Path $extDir $ext))) {
            $status.MissingExt += $ext
        }
    }

    $appsDir = Join-Path $spicetifyDir 'CustomApps'
    foreach ($app in $status.CustomApps) {
        if (-not (Test-Path (Join-Path $appsDir $app))) {
            $status.MissingApps += $app
        }
    }

    $status.Injected = Test-SpicetifyInjected
    return $status
}

function Get-SpicetifyConfigRaw {
    <#
    .SYNOPSIS
        Reads the spicetify config file directly (without invoking spicetify -c).
        Useful when spicetify is not on PATH or the binary fails.
    #>
    [CmdletBinding()] param()
    $path = Get-SpicetifyConfigFile
    if ($path -and (Test-Path -LiteralPath $path)) {
        try { return Get-Content -LiteralPath $path -Raw -ErrorAction Stop } catch { Write-Verbose "Config read failed: $_"; return $null }
    }
    return $null
}

function Test-SpicetifyBackupExists {
    <#
    .SYNOPSIS
        Checks if spicetify has a backup of vanilla Spotify (required before first apply).
        The backup lives next to the Spotify exe as a .bak or in the spicetify backup folder.
        We infer it by checking if spicetify's backup command would be a no-op.
        Docs: "spicetify backup — creates a backup of vanilla Spotify, required before apply."
    #>
    [CmdletBinding()] param()
    # Most reliable: spicetify reports backup status via `spicetify backup` output
    # We do a cheap check: if prefs exists and xpui folder exists, backup is likely present
    # after at least one successful backup. Check for known backup markers.
    $xpuiBak = Join-Path $env:APPDATA 'Spotify\Apps\xpui.bak'
    $backupMarker = Join-Path $Script:UserDir '.backup'
    if ((Test-Path $xpuiBak) -or (Test-Path $backupMarker)) { return $true }
    # Fallback: if spicetify is not installed, we can't verify
    if (-not (Test-SpicetifyInstalled)) { return $false }
    # Ask spicetify directly — `spicetify backup` with existing backup is idempotent
    # We don't run it; we just check if the executable path is set correctly
    return (Test-SpotifyHasBeenOpened)
}

function Test-SpotifyProcessRunning {
    [CmdletBinding()] param()
    return [bool](Get-Process -Name Spotify -ErrorAction SilentlyContinue)
}

function Repair-SpicetifyInjection {
    <#
    .SYNOPSIS
        Re-attempts spicetify injection when missing files are detected.
        Calls Repair-SpicetifyPaths and then runs spicetify apply.
        Returns $true on success, $false on failure.
    #>
    [CmdletBinding()] param()
    $status = Get-SpicetifyInjectionStatus
    if ($status.Injected -and $status.MissingExt.Count -eq 0 -and $status.MissingApps.Count -eq 0) {
        Write-Ok 'All components already present. No repair needed.'
        return $true
    }
    if ($status.MissingExt.Count -gt 0) {
        Write-Warn "Missing extensions: $($status.MissingExt -join ', ')"
    }
    if ($status.MissingApps.Count -gt 0) {
        Write-Warn "Missing custom apps: $($status.MissingApps -join ', ')"
    }
    $null = Repair-SpicetifyPaths
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('apply')
    if ($res.Success) { Write-Ok 'Injection repaired.'; Start-SpotifyProcess; return $true }
    Write-Err 'Repair failed. Try Full Restore (option 2).'
    return $false
}

function Stop-SpotifyProcess {
    Write-Step 'Closing Spotify...'
    try { Get-Process -Name Spotify, SpotifyWebHelper -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    Start-Sleep -Milliseconds 800
}

function Start-SpotifyProcess {
    if (-not $Script:Settings.AutoOpenSpotify) { return }
    $exe = Get-SpotifyExeCandidates | Select-Object -First 1
    if ($exe) {
        Write-Step 'Opening Spotify...'
        try { Start-Process -FilePath $exe -ErrorAction Stop | Out-Null } catch { Write-Warn 'Could not open Spotify.' }
    }
}

# Spicetify invocation
function Backup-SpicetifyBeforeApply {
    [CmdletBinding()] param()
    if (-not $Script:Settings.AutoBackup) { return $null }
    $src = Get-SpicetifyConfigFile
    if (-not (Test-Path -LiteralPath $src)) { return $null }
    $stamp   = Get-Date -Format 'yyyyMMdd-HHmmss'
    $destDir = Join-Path $Script:BackupDir ('apply-' + $stamp)
    New-Item -ItemType Directory -Path $destDir -Force | Out-Null
    Copy-Item -LiteralPath $src -Destination (Join-Path $destDir (Split-Path -Leaf $src)) -Force
    Write-Log -Level INFO -Text ("Auto-backup before apply: $destDir")
    return $destDir
}

function Invoke-Spicetify {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string[]]$SpicetifyArgs,
        [switch]$AllowFailure,
        [switch]$Quiet
    )
    if ($SpicetifyArgs -contains 'apply') { $null = Backup-SpicetifyBeforeApply }
    $cmd = "spicetify $($SpicetifyArgs -join ' ')"
    if (-not $Quiet -and $Script:Settings.ShowProgress) {
        Write-Host "  > $cmd" -ForegroundColor $Script:Palette.Muted
    }
    try {
        # Capture output WITHOUT a PowerShell cmdlet in the pipeline so that
        # $LASTEXITCODE still belongs to the native spicetify process when we
        # read it on the next line. (A trailing '| Out-String' in the same
        # statement makes the exit code unreliable on PS 5.1.)
        $rawOut = & spicetify @SpicetifyArgs 2>&1
        $exitCode = $LASTEXITCODE
        $out = ($rawOut | Out-String)
        if (-not $Quiet -and $Script:Settings.ShowProgress -and $out.Trim()) {
            Write-Host $out -ForegroundColor DarkGray
        }
        # spicetify may not always set $LASTEXITCODE on Windows (it's a Go
        # binary, but PS sometimes loses the code through the pipeline).
        # Fall back to "no output" detection when the code is uninformative.
        $success = if ($null -ne $exitCode) { $exitCode -eq 0 } else { $true }
        if (-not $success -and -not $out.Trim()) {
            # Empty output + non-zero exit = real failure
            return @{ Success = $false; Output = ''; ExitCode = $exitCode }
        }
        return @{ Success = $success; Output = $out; ExitCode = $exitCode }
    } catch {
        if ($AllowFailure) { return @{ Success = $false; Output = $_.Exception.Message; ExitCode = -1 } }
        throw
    }
}

function Repair-SpicetifyPaths {
    Write-Step 'Repairing Spicetify paths...'
    $exe = Get-SpotifyExeCandidates | Select-Object -First 1
    if ($exe) {
        $null = Invoke-Spicetify -SpicetifyArgs @('config','spotify_path',$exe) -AllowFailure -Quiet
        Write-Ok "spotify_path = $exe"
    } else { Write-Warn 'No Spotify executable found.' }
    $prefs = Get-SpotifyPrefsCandidates | Select-Object -First 1
    if ($prefs) {
        $null = Invoke-Spicetify -SpicetifyArgs @('config','prefs_path',$prefs) -AllowFailure -Quiet
        Write-Ok "prefs_path = $prefs"
    } else { Write-Warn 'No prefs file. Open Spotify once.' }

    # Verify injection after path repair
    $status = Get-SpicetifyInjectionStatus
    if (-not $status.Injected) {
        Write-Warn 'Spicetify not injected. Run Apply to fix.'
    } elseif ($status.MissingExt.Count -gt 0 -or $status.MissingApps.Count -gt 0) {
        Write-Warn "Missing files: $($status.MissingExt -join ', ') $($status.MissingApps -join ', ')"
        Write-Step 'Run Apply to refresh.'
    } else {
        Write-Ok 'Spicetify injected and all components present.'
    }
}

function Test-SpicetifyComponents {
    <#
    .SYNOPSIS
        Verifies that all configured extensions and apps are physically present.
    #>
    [CmdletBinding()] param()
    $status = Get-SpicetifyInjectionStatus
    Write-BoxTop 'SPICETIFY STATUS'
    Write-BoxLine "Injected: $(if ($status.Injected) { 'YES' } else { 'NO' })"
    Write-BoxLine ''
    Write-BoxLine "Extensions ($($status.Extensions.Count)):"
    foreach ($ext in $status.Extensions) {
        $ok = -not ($status.MissingExt -contains $ext)
        Write-BoxLine "  $(if ($ok) { '[+]' } else { '[x]' }) $ext"
    }
    Write-BoxLine ''
    Write-BoxLine "Custom Apps ($($status.CustomApps.Count)):"
    foreach ($app in $status.CustomApps) {
        $ok = -not ($status.MissingApps -contains $app)
        Write-BoxLine "  $(if ($ok) { '[+]' } else { '[x]' }) $app"
    }
    Write-BoxBottom
    Read-AnyKey
}

# Install Spicetify
function Install-Spicetify {
    [CmdletBinding()] param()
    $spinner = New-Spinner 'Installing Spicetify CLI...'
    Write-Warning "About to execute remote code from the official Spicetify installer URL: $Script:SpicetifyInstallUrl"
    try {
        # Official-installer exception (see IstarFormat/AGENTS.md): executes the official Spicetify installer.
        $null = Invoke-WebRequest -UseBasicParsing -Uri $Script:SpicetifyInstallUrl | Invoke-Expression
        $env:PATH = [Environment]::GetEnvironmentVariable('PATH','Machine') + ';' + [Environment]::GetEnvironmentVariable('PATH','User')
        Complete-Spinner $spinner -FinalMessage 'Installed' -Success
        if (Test-SpicetifyInstalled) { Write-Ok 'Spicetify installed.'; return $true }
        else { Write-Err 'Installed but not on PATH.'; return $false }
    } catch { Write-Err $_.Exception.Message; return $false }
}

function Install-Marketplace {
    [CmdletBinding()] param()
    $spinner = New-Spinner 'Installing Marketplace...'
    Write-Warning "About to execute remote code from the official Spicetify Marketplace installer URL: $Script:MarketplaceInstallUrl"
    try {
        # Official-installer exception (see IstarFormat/AGENTS.md): executes the official Marketplace installer.
        $null = Invoke-WebRequest -UseBasicParsing -Uri $Script:MarketplaceInstallUrl | Invoke-Expression
        Complete-Spinner $spinner -FinalMessage 'Installed' -Success
        Write-Ok 'Marketplace installed.'; return $true
    } catch { Write-Err $_.Exception.Message; return $false }
}

# Install Spotify Desktop
function Install-SpotifyDesktop {
    [CmdletBinding()] param()
    Write-Step 'Removing Store Spotify alias...'
    try {
        $alias = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\Spotify.exe'
        if (Test-Path $alias) { Remove-Item $alias -Force -ErrorAction SilentlyContinue }
        Get-AppxPackage -Name 'SpotifyAB.SpotifyMusic' -ErrorAction SilentlyContinue |
            ForEach-Object { try { Remove-AppxPackage -Package $_.PackageFullName -ErrorAction SilentlyContinue } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' } }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }

    $spinner = New-Spinner 'Downloading Spotify Desktop...'
    # Official-installer exception (see IstarFormat/AGENTS.md): downloads the official Spotify Desktop installer; it is executed only after the Authenticode validation below.
    Write-Warning "About to execute remote code from the official Spotify installer URL: $Script:SpotifyInstallerUrl"
    $installer = Join-Path $env:TEMP ('SpotifySetup_' + [guid]::NewGuid().ToString('N') + '.exe')
    try { Invoke-WebRequest -UseBasicParsing -Uri $Script:SpotifyInstallerUrl -OutFile $installer -ErrorAction Stop }
    catch { Write-Err $_.Exception.Message; return $false }
    Complete-Spinner $spinner -FinalMessage 'Downloaded' -Success

    try {
        $installerFile = Get-Item -LiteralPath $installer -ErrorAction Stop
        if ($installerFile.Length -le 0) { throw 'downloaded installer is empty' }
        $signature = Get-AuthenticodeSignature -LiteralPath $installer -ErrorAction Stop
    } catch {
        Write-Err ("Spotify Desktop installer validation failed: " + $_.Exception.Message + ". Aborting install.")
        return $false
    }
    $signer = ''
    if ($signature.SignerCertificate) { $signer = $signature.SignerCertificate.Subject }
    if ([string]$signature.Status -ne 'Valid' -or $signer -notmatch 'Spotify') {
        Write-Err "Spotify Desktop installer Authenticode validation failed (Status: $($signature.Status), Signer: $signer). Aborting install."
        return $false
    }

    Write-Step 'Installing Spotify Desktop (this may take a while)...'
    try {
        $proc = Start-Process -FilePath $installer -Wait -PassThru -ErrorAction Stop
        if ($proc.ExitCode -ne 0 -and $proc.ExitCode -ne 3010) {
            Write-Warn "Installer exited with code $($proc.ExitCode)."
        }
    } catch { Write-Err $_.Exception.Message; return $false }

    $spinner = New-Spinner 'Verifying installation...'
    $maxWait = 60; $waited = 0
    while (-not (Test-SpotifyDesktopInstalled) -and $waited -lt $maxWait) { Start-Sleep -Seconds 2; $waited += 2 }
    if (-not (Test-SpotifyDesktopInstalled)) { Write-Err 'Spotify Desktop did not install.'; return $false }
    Complete-Spinner $spinner -FinalMessage 'Installed' -Success

    if (-not (Test-SpotifyHasBeenOpened)) {
        $spinner = New-Spinner 'Opening Spotify to initialize...'
        $exe = Get-SpotifyExeCandidates | Select-Object -First 1
        if ($exe) {
            try { Start-Process -FilePath $exe | Out-Null } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
            $maxWait = 30; $waited = 0
            while (-not (Test-SpotifyHasBeenOpened) -and $waited -lt $maxWait) { Start-Sleep -Seconds 2; $waited += 2 }
            if (Test-SpotifyHasBeenOpened) { Complete-Spinner $spinner -FinalMessage 'Initialized' -Success }
            else { Write-Warn 'Open Spotify manually, log in, close it, then re-run.' }
        }
    }
    return $true
}

# Core operations
function Invoke-AutoLaunch {
    Write-Banner
    Write-Step 'Running spicetify auto...'
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('auto')
    if ($res.Success) {
        Write-SuccessBox -Title 'AUTO COMPLETE' -Summary @('Backup, apply and launch finished.') -NextSteps @(
            'Spotify is launching with Spicetify injected'
            'If the theme does not show, press Ctrl+Shift+R in Spotify'
            'Verify components checks the injection state anytime'
        )
    }
    else { Write-Warn 'Auto had issues. Try Quick repair.' }
    Read-AnyKey '  Press ENTER to continue...'
}

function Invoke-QuickRepair {
    Write-Banner
    Write-Step 'Quick repair: backup apply...'
    Stop-SpotifyProcess
    $res = Invoke-Spicetify -SpicetifyArgs @('backup','apply')
    if ($res.Success) {
        Write-SuccessBox -Title 'QUICK REPAIR DONE' -Summary @('Fresh backup taken and applied to Spotify.') -NextSteps @(
            'Spotify is launching with the new build'
            'If themes look stale, press Ctrl+Shift+R in Spotify'
            'Still broken? Full restore rebuilds from scratch'
        )
        Start-SpotifyProcess
    }
    else { Write-Warn 'Quick repair had issues. Try Full restore.' }
    Read-AnyKey '  Press ENTER to continue...'
}

function Invoke-FullRestore {
    Write-Banner
    Write-Step 'Full restore + repair...'
    Stop-SpotifyProcess
    Write-Step '[1/3] spicetify restore backup...'
    $null = Invoke-Spicetify -SpicetifyArgs @('restore','backup') -AllowFailure
    Write-Step '[2/3] spicetify backup...'
    $res = Invoke-Spicetify -SpicetifyArgs @('backup')
    if (-not $res.Success) { Write-Warn 'Backup failed. Open Spotify once then re-run.'; Read-AnyKey '  Press ENTER to continue...'; return }
    Write-Step '[3/3] spicetify apply...'
    $res = Invoke-Spicetify -SpicetifyArgs @('apply')
    if ($res.Success) {
        Write-SuccessBox -Title 'FULL RESTORE DONE' -Summary @('Spotify restored, fresh backup, Spicetify re-applied.') -NextSteps @(
            'Spotify is launching with Spicetify injected'
            'If themes look stale, press Ctrl+Shift+R in Spotify'
            'Verify components checks the injection state anytime'
        )
        Start-SpotifyProcess
    }
    else { Write-Warn 'Apply failed.' }
    Read-AnyKey '  Press ENTER to continue...'
}

function Invoke-Upgrade {
    Write-Banner
    # Prefer `spicetify upgrade` (official self-update for script installs, per docs)
    # Fall back to manual install.ps1 if that fails or spicetify is not on PATH.
    $spinner = New-Spinner 'Upgrading Spicetify CLI...'
    $upgraded = $false
    if (Test-SpicetifyInstalled) {
        try {
            $res = Invoke-Spicetify -SpicetifyArgs @('upgrade') -AllowFailure -Quiet
            if ($res.Success) { $upgraded = $true }
        } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    }
    if (-not $upgraded) {
        Write-Warning "About to execute remote code from the official Spicetify installer URL: $Script:SpicetifyInstallUrl"
        try {
            # Official-installer exception (see IstarFormat/AGENTS.md): executes the official Spicetify installer.
            $null = Invoke-WebRequest -UseBasicParsing -Uri $Script:SpicetifyInstallUrl | Invoke-Expression
            $env:PATH = [Environment]::GetEnvironmentVariable('PATH','Machine') + ';' + [Environment]::GetEnvironmentVariable('PATH','User')
            $upgraded = $true
        } catch { Write-Err $_.Exception.Message; Complete-Spinner $spinner -FinalMessage 'Upgrade failed' -Success:$false; Read-AnyKey '  Press ENTER to continue...'; return }
    }
    $env:PATH = [Environment]::GetEnvironmentVariable('PATH','Machine') + ';' + [Environment]::GetEnvironmentVariable('PATH','User')
    Complete-Spinner $spinner -FinalMessage 'Upgraded' -Success
    $v = Get-SpicetifyVersion
    if ($v) { Write-Ok "Spicetify: $v" } else { Write-Warn 'Could not read version after upgrade.' }
    # After a package-manager upgrade, docs recommend `spicetify restore backup apply`
    Write-Info 'If Spotify was updated, run backup apply (option 3) to re-apply.'
    Read-AnyKey '  Press ENTER to continue...'
}

function Invoke-MarketplaceInstall {
    Write-Banner
    if (-not (Test-SpicetifyInstalled)) { Write-Warn 'Spicetify not installed.'; Read-AnyKey '  Press ENTER to continue...'; return }
    # Install-Marketplace already shows its own spinner; don't nest a second one.
    $null = Install-Marketplace
    Read-AnyKey '  Press ENTER to continue...'
}

# Themes menu
function Show-ThemesMenu {
    while ($true) {
        Write-Banner
        $h = [string]$Script:Box.H
        $themeOptions = @(
            'List installed themes'
            'Apply a theme by name'
            'Color scheme for current theme'
            'Browse & install community themes (online)'
            "$h Extensions $h"
            'List extensions'
            'Enable extension'
            'Disable extension (trailing -)'
            'Enable a built-in extension (offline)'
            'Browse & install online extensions (Marketplace catalog)'
            "$h Marketplace $h"
            'Marketplace status / enable sidebar app'
            'Install / repair Marketplace'
            'List custom apps'
            'Enable / Disable custom app'
            'Back'
        )
        $idx = Read-MenuSelection -Title 'THEMES / EXTENSIONS / APPS' -Options $themeOptions -DefaultIndex 0
        if ($idx -lt 0) { continue }
        try {
            switch ($idx) {
                0 { Write-Banner; $res = Invoke-Spicetify -SpicetifyArgs @('config','current_theme') -AllowFailure -Quiet; Write-Host $res.Output; Read-AnyKey '  Press ENTER to continue...' }
                1 { $name = Read-Host '  Theme name'; if ($name) { $null = Invoke-Spicetify -SpicetifyArgs @('config','current_theme',$name); Write-Ok "Theme set to $name. Run [1] Auto to apply." }; Read-AnyKey '  Press ENTER to continue...' }
                2 { Show-ColorSchemePicker }
                3 { Show-CommunityThemesBrowser }
                5 { Write-Banner; $null = Invoke-Spicetify -SpicetifyArgs @('config','extensions') -AllowFailure; Read-AnyKey '  Press ENTER to continue...' }
                6 { $name = Read-Host '  Extension name to ENABLE'; if ($name) { $null = Invoke-Spicetify -SpicetifyArgs @('config','extensions',$name) -AllowFailure; Write-Ok "$name enabled. Run apply." }; Read-AnyKey '  Press ENTER to continue...' }
                7 { $name = Read-Host '  Extension name to DISABLE'; if ($name) { $null = Invoke-Spicetify -SpicetifyArgs @('config','extensions',"$name-") -AllowFailure; Write-Ok "$name disabled. Run apply." }; Read-AnyKey '  Press ENTER to continue...' }
                8 { Show-BuiltinExtensionsMenu }
                9 { Show-OnlineExtensionsBrowser }
                11 { Show-MarketplaceStatus }
                12 { $null = Invoke-MarketplaceInstall }
                13 { Write-Banner; $null = Invoke-Spicetify -SpicetifyArgs @('config','custom_apps') -AllowFailure; Read-AnyKey '  Press ENTER to continue...' }
                14 { $name = Read-Host '  Custom app name (add - suffix to disable, e.g. reddit-)'; if ($name) { $null = Invoke-Spicetify -SpicetifyArgs @('config','custom_apps',$name) -AllowFailure; Write-Ok "Updated. Run apply." }; Read-AnyKey '  Press ENTER to continue...' }
                15 { return }
                default { Write-Warn 'Invalid.'; Start-Sleep -Milliseconds 400 }
            }
        } catch {
            Write-Host ''
            Write-Err ('Error: ' + $_.Exception.Message)
            Read-AnyKey '  Press ENTER to continue...'
        }
    }
}

# Status
function Show-Status {
    # Semantic badges (Flipt/k9s style): green [ OK ], amber [WARN], red [MISS].
    $okBadge      = { param($v) if ($v) { @('[ OK ]', $Script:Palette.Success) } else { @('[MISS]', $Script:Palette.Danger) } }
    $warnOkBadge  = { param($v) if ($v) { @('[ OK ]', $Script:Palette.Success) } else { @('[WARN]', $Script:Palette.Warning) } }
    Write-Banner
    Write-BoxTop 'STATUS & INFO'
    Write-BoxLine ''
    Write-BoxSubtitle 'SPICETIFY'
    $spOk = Test-SpicetifyInstalled
    $b = & $okBadge $spOk
    Write-BoxKeyValue -Key 'installed' -Value $b[0] -KeyColor $Script:Palette.Muted -ValueColor $b[1]
    Write-BoxKeyValue -Key 'version'   -Value (Get-SpicetifyVersion) -KeyColor $Script:Palette.Muted -ValueColor $Script:Palette.Primary
    # spicetify path info (per docs: path, path userdata, path spotify)
    if ($spOk) {
        try {
            $spPath = (Invoke-Spicetify -SpicetifyArgs @('path') -AllowFailure -Quiet).Output.Trim()
            if ($spPath) { Write-BoxKeyValue -Key 'path' -Value $spPath -KeyColor $Script:Palette.Muted -ValueColor $Script:Palette.Muted }
            $udPath = (Invoke-Spicetify -SpicetifyArgs @('path','userdata') -AllowFailure -Quiet).Output.Trim()
            if ($udPath) { Write-BoxKeyValue -Key 'userdata' -Value $udPath -KeyColor $Script:Palette.Muted -ValueColor $Script:Palette.Muted }
        } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    }
    $mp = Test-MarketplaceInstalled
    $mpBadge = if ($mp.Enabled) { @('[ OK ]', $Script:Palette.Success) } elseif ($mp.FolderExists) { @('[WARN]', $Script:Palette.Warning) } else { @('[MISS]', $Script:Palette.Danger) }
    Write-BoxKeyValue -Key 'marketplace' -Value $mpBadge[0] -KeyColor $Script:Palette.Muted -ValueColor $mpBadge[1]
    $curTheme = Read-SpicetifyConfigValue -Key 'current_theme'
    if (-not $curTheme) { $curTheme = '(default)' }
    Write-BoxKeyValue -Key 'theme' -Value $curTheme -KeyColor $Script:Palette.Muted -ValueColor $Script:Palette.Primary
    $curScheme = Read-SpicetifyConfigValue -Key 'color_scheme'
    if ($curScheme) { Write-BoxKeyValue -Key 'scheme' -Value $curScheme -KeyColor $Script:Palette.Muted -ValueColor $Script:Palette.Primary }
    Write-BoxLine ''
    Write-BoxSubtitle 'SPOTIFY'
    $state = Get-SpotifyState
    $stateBadge = switch ($state) {
        'desktop' { @('[ OK ]',  $Script:Palette.Success) }
        'store'   { @('[WARN]',  $Script:Palette.Warning) }
        default   { @('[MISS]',  $Script:Palette.Danger) }
    }
    Write-BoxKeyValue -Key 'state'   -Value $stateBadge[0] -KeyColor $Script:Palette.Muted -ValueColor $stateBadge[1]
    $b = & $okBadge (Test-SpotifyDesktopInstalled)
    Write-BoxKeyValue -Key 'desktop' -Value $b[0] -KeyColor $Script:Palette.Muted -ValueColor $b[1]
    $storeInstalled = Test-SpotifyStoreInstalled
    # Store detected is a warning for Spicetify; not installed is the good case.
    $b = if ($storeInstalled) { @('[WARN]', $Script:Palette.Warning) } else { @('[ OK ]', $Script:Palette.Success) }
    Write-BoxKeyValue -Key 'store'   -Value $b[0] -KeyColor $Script:Palette.Muted -ValueColor $b[1]
    $b = & $warnOkBadge (Test-SpotifyHasBeenOpened)
    Write-BoxKeyValue -Key 'opened'  -Value $b[0] -KeyColor $Script:Palette.Muted -ValueColor $b[1]
    $b = & $warnOkBadge (Test-SpicetifyBackupExists)
    Write-BoxKeyValue -Key 'backup'  -Value $b[0] -KeyColor $Script:Palette.Muted -ValueColor $b[1]
    Write-BoxLine ''
    Write-BoxLine 'Paths:'
    Write-BoxBottom
    $exes = Get-SpotifyExeCandidates
    if ($exes) { foreach ($e in $exes) { Write-Host "    $e" -ForegroundColor DarkGray } }
    $prefs = Get-SpotifyPrefsCandidates
    if ($prefs) { foreach ($p in $prefs) { Write-Host "    $p" -ForegroundColor DarkGray } }
    Write-Host ''
    Read-AnyKey
}

# Settings menu
function Show-SettingsMenu {
    while ($true) {
        Write-Banner
        $settingsOptions = @(
            'Toggle command output'
            'Toggle auto-fix Spotify'
            'Toggle auto-open Spotify'
            'Change theme'
            'Back'
        )
        $idx = Read-MenuSelection -Title 'SETTINGS' -Options $settingsOptions -DefaultIndex 0
        if ($idx -lt 0) { continue }
        try {
            switch ($idx) {
                0 { $Script:Settings.ShowProgress = -not $Script:Settings.ShowProgress; Write-Ok 'Toggled.'; Start-Sleep -Milliseconds 500 }
                1 { $Script:Settings.AutoFixSpotify = -not $Script:Settings.AutoFixSpotify; Write-Ok 'Toggled.'; Start-Sleep -Milliseconds 500 }
                2 { $Script:Settings.AutoOpenSpotify = -not $Script:Settings.AutoOpenSpotify; Write-Ok 'Toggled.'; Start-Sleep -Milliseconds 500 }
                3 { 
                    $themeOptions = $Script:Themes.Keys | Sort-Object
                    $themeIdx = Read-MenuSelection -Title 'SELECT THEME' -Options $themeOptions -DefaultIndex 0
                    if ($themeIdx -ge 0) {
                        $Script:Settings.Theme = $themeOptions[$themeIdx]
                        $Script:CurrentThemeName = $Script:Settings.Theme
                        Update-PaletteFromTheme
                        Export-Settings
                        Write-Ok "Theme changed to $($Script:Settings.Theme)"
                        Start-Sleep -Milliseconds 500
                    }
                }
                4 { return }
                default { Write-Warn 'Invalid.'; Start-Sleep -Milliseconds 400 }
            }
        } catch {
            Write-Host ''
            Write-Err ('Error: ' + $_.Exception.Message)
            Read-AnyKey '  Press ENTER to continue...'
        }
    }
}

# Advanced menu
function Show-AdvancedMenu {
    while ($true) {
        Write-Banner
        $advancedOptions = @(
            'spicetify restore backup'
            'spicetify backup'
            'spicetify apply'
            'spicetify update (hot-reload theme)'
            'spicetify refresh (CSS/JS/colors/assets)'
            'spicetify enable-devtools'
            'Restart Spotify client'
            'Clear Spicetify backup files'
            'Watch mode for development'
            'Toggle inject_css'
            'Toggle replace_colors'
            'Open Spicetify config folder'
            'Repair Spicetify paths'
            'Back'
        )
        $idx = Read-MenuSelection -Title 'ADVANCED' -Options $advancedOptions -DefaultIndex 0
        if ($idx -lt 0) { continue }
        try {
            switch ($idx) {
                0 { Write-Banner; Stop-SpotifyProcess; $null = Invoke-Spicetify -SpicetifyArgs @('restore','backup') -AllowFailure; Read-AnyKey '  Press ENTER to continue...' }
                1 { Write-Banner; Stop-SpotifyProcess; $null = Invoke-Spicetify -SpicetifyArgs @('backup'); Read-AnyKey '  Press ENTER to continue...' }
                2 { Write-Banner; Stop-SpotifyProcess; $null = Invoke-Spicetify -SpicetifyArgs @('apply'); Start-SpotifyProcess; Read-AnyKey '  Press ENTER to continue...' }
                3 { Write-Banner; Stop-SpotifyProcess; $null = Invoke-Spicetify -SpicetifyArgs @('update') -AllowFailure; Write-Info 'Press Ctrl+Shift+R in Spotify to see changes.'; Read-AnyKey '  Press ENTER to continue...' }
                4 { Invoke-SpicetifyRefresh }
                5 { Write-Banner; $null = Invoke-Spicetify -SpicetifyArgs @('enable-devtools') -AllowFailure; Write-Ok 'DevTools enabled. Use Ctrl+Shift+I in Spotify.'; Read-AnyKey '  Press ENTER to continue...' }
                6 { Restart-SpotifyClient }
                7 { Clear-SpicetifyBackupFiles }
                8 { Start-SpicetifyWatch }
                9 { Toggle-SpicetifyConfigFlag -Key 'inject_css' }
                10 { Toggle-SpicetifyConfigFlag -Key 'replace_colors' }
                11 {
                    Write-Banner
                    # Prefer `spicetify config-dir` (official command, per docs), fall back to manual
                    $opened = $false
                    try { $res = Invoke-Spicetify -SpicetifyArgs @('config-dir') -AllowFailure -Quiet; if ($res.Success) { $opened = $true } } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
                    if (-not $opened) {
                        try {
                            $res = Invoke-Spicetify -SpicetifyArgs @('-c') -AllowFailure -Quiet
                            $path = $res.Output.Trim()
                            if ($path -and (Test-Path $path)) { Invoke-Item (Split-Path -Parent $path); $opened = $true }
                            elseif (Test-Path $Script:UserDir) { Invoke-Item $Script:UserDir; $opened = $true }
                        } catch { Write-Err $_.Exception.Message }
                    }
                    if (-not $opened) { Write-Warn 'Could not open config folder.' }
                    Read-AnyKey '  Press ENTER to continue...'
                }
                12 { Write-Banner; $null = Repair-SpicetifyPaths; Read-AnyKey '  Press ENTER to continue...' }
                13 { return }
                default { Write-Warn 'Invalid.'; Start-Sleep -Milliseconds 400 }
            }
        } catch {
            Write-Host ''
            Write-Err ('Error: ' + $_.Exception.Message)
            Read-AnyKey '  Press ENTER to continue...'
        }
    }
}

# Help menu
function Show-HelpMenu {
    while ($true) {
        Write-Banner
        $helpOptions = @(
            'What is Spicetify?'
            'How this manager works'
            'First-time install guide'
            'Common problems & fixes'
            'Menu options explained'
            'Back'
        )
        $idx = Read-MenuSelection -Title 'HELP & DOCS' -Options $helpOptions -DefaultIndex 0
        if ($idx -lt 0) { continue }
        try {
            switch ($idx) {
                0 { Show-HelpTopic 'whatis' }
                1 { Show-HelpTopic 'how' }
                2 { Show-HelpTopic 'install' }
                3 { Show-HelpTopic 'problems' }
                4 { Show-HelpTopic 'menu' }
                5 { return }
                default { Write-Warn 'Invalid.'; Start-Sleep -Milliseconds 400 }
            }
        } catch {
            Write-Host ''
            Write-Err ('Error: ' + $_.Exception.Message)
            Read-AnyKey '  Press ENTER to continue...'
        }
    }
}

function Show-HelpTopic {
    param([string]$Topic)
    Write-Banner
    switch ($Topic) {
        'whatis' {
            Write-BoxTop 'WHAT IS SPICETIFY'
            Write-BoxLine 'Spicetify is a CLI tool that lets you customize the'
            Write-BoxLine 'Spotify desktop client: themes, extensions, custom'
            Write-BoxLine 'apps, and color schemes.'
            Write-BoxLine ''
            Write-BoxLine 'It works by patching Spotify files after a backup.'
            Write-BoxLine 'Revert with: spicetify restore backup'
            Write-BoxLine ''
            Write-BoxLine 'github.com/spicetify/cli'
            Write-BoxBottom
        }
        'how' {
            Write-BoxTop 'HOW THIS MANAGER WORKS'
            Write-BoxLine 'This is a PowerShell wrapper around spicetify CLI.'
            Write-BoxLine 'It runs spicetify commands for you and handles'
            Write-BoxLine 'the Spotify Desktop repair flow.'
            Write-BoxLine ''
            Write-BoxLine 'Settings persist in $HOME/.spicetify-manager/.'
            Write-BoxLine 'Use -NoPersist to run without saving.'
            Write-BoxBottom
        }
        'install' {
            Write-BoxTop 'FIRST-TIME INSTALL'
            Write-BoxLine '1. Have Spotify DESKTOP (not Store).'
            Write-BoxLine '   Use option [9] if unsure.'
            Write-BoxLine ''
            Write-BoxLine '2. Open Spotify ONCE and log in.'
            Write-BoxLine '   This generates the prefs file.'
            Write-BoxLine ''
            Write-BoxLine '3. Close Spotify completely.'
            Write-BoxLine ''
            Write-BoxLine '4. Run [1] Auto. Done.'
            Write-BoxBottom
        }
        'problems' {
            Write-BoxTop 'COMMON PROBLEMS'
            Write-BoxLine 'Black window: you ran as Administrator.'
            Write-BoxLine '  Fix: re-run as normal user.'
            Write-BoxLine ''
            Write-BoxLine '"no backup available"'
            Write-BoxLine '  Fix: open Spotify once, close, run [2].'
            Write-BoxLine ''
            Write-BoxLine 'Store Spotify detected'
            Write-BoxLine '  Fix: use option [9] to switch.'
            Write-BoxBottom
        }
        'menu' {
            Write-BoxTop 'MENU OPTIONS'
            Write-BoxLine '[1] Auto: backup + apply + open'
            Write-BoxLine '[2] Full restore: revert, backup, apply'
            Write-BoxLine '[3] Quick repair: backup apply'
            Write-BoxLine '[4] Manage themes/extensions/apps'
            Write-BoxLine '[5] Install/repair Marketplace'
            Write-BoxLine '[6] Upgrade Spicetify CLI'
            Write-BoxLine '[7] Open config folder'
            Write-BoxLine '[8] View status & info'
            Write-BoxLine '[9] Install/fix Spotify Desktop'
            Write-BoxLine '[S] Settings'
            Write-BoxLine '[A] Advanced'
            Write-BoxLine '[H] Help & docs'
            Write-BoxLine '[0] Exit'
            Write-BoxBottom
        }
    }
    Read-AnyKey '  Press ENTER to continue...'
}

# Main menu
function Show-MainMenu {
    while ($true) {
        $state = Get-SpotifyState
        if ($state -eq 'store') {
            Write-Warn 'Microsoft Store Spotify detected! Use option 9.'
            Write-Host ''
        }
        if ($state -eq 'desktop' -and -not (Test-SpotifyHasBeenOpened)) {
            Write-Warn 'Spotify never opened. Open it once before backup.'
            Write-Host ''
        }

        $h = [string]$Script:Box.H
        $menuOptions = @(
            'Auto (spicetify auto: backup/apply/launch)'
            'Quick repair (backup apply)'
            'Full restore & repair (restore + backup + apply)'
            'Upgrade Spicetify CLI'
            "$h Spotify $h"
            'Install / fix desktop Spotify'
            'Verify Spicetify components'
            "$h Customize $h"
            'Marketplace, themes, extensions & apps'
            'Install / repair Marketplace'
            "$h Info & Settings $h"
            'View status & info'
            'Open Spicetify config folder'
            'Settings'
            'Advanced options'
            'Help & documentation'
            'Exit'
        )
        $idx = Read-MenuSelection -Title 'MAIN MENU' -Options $menuOptions -DefaultIndex 0
        if ($idx -lt 0) { continue }
        try {
            switch ($idx) {
                0  { Invoke-AutoLaunch }
                1  { Invoke-QuickRepair }
                2  { Invoke-FullRestore }
                3  { Invoke-Upgrade }
                5 {
                    Write-Banner; Write-Step 'Checking Spotify...'; $null = Install-SpotifyDesktop; if (Test-SpicetifyInstalled) { $null = Repair-SpicetifyPaths }; Read-AnyKey '  Press ENTER to continue...'
                }
                6  { Test-SpicetifyComponents }
                8  { Show-ThemesMenu }
                9  { Invoke-MarketplaceInstall }
                11 { Show-Status }
                12 {
                    Write-Banner
                    $opened = $false
                    try { $res = Invoke-Spicetify -SpicetifyArgs @('config-dir') -AllowFailure -Quiet; if ($res.Success) { $opened = $true } } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
                    if (-not $opened) {
                        try { $res = Invoke-Spicetify -SpicetifyArgs @('-c') -AllowFailure -Quiet; $path = $res.Output.Trim(); if ($path -and (Test-Path $path)) { Invoke-Item (Split-Path -Parent $path); $opened = $true } elseif (Test-Path $Script:UserDir) { Invoke-Item $Script:UserDir; $opened = $true } } catch { Write-Err $_.Exception.Message }
                    }
                    if (-not $opened) { Write-Warn 'Could not open config folder.' }
                    Read-AnyKey '  Press ENTER to continue...'
                }
                13 { Show-SettingsMenu }
                14 { Show-AdvancedMenu }
                15 { Show-HelpMenu }
                16 { Write-Host ''; Write-Host '  Goodbye!' -ForegroundColor $Script:Palette.Success; Start-Sleep -Milliseconds 400; exit 0 }
                default { Write-Warn 'Invalid option.'; Start-Sleep -Milliseconds 500 }
            }
        } catch {
            Write-Host ''
            Write-Err ('Error: ' + $_.Exception.Message)
            Read-AnyKey '  Press ENTER to continue...'
        }
    }
}

# Entry point
function Start-App {
    Write-Log -Level INFO -Text ("Session started (v$($Script:AppVersion), Silent=$Silent)")
    if ($Update) { $null = Invoke-SelfUpdate; exit 0 }
    if ($ProfileName) { $null = Load-Profile $ProfileName }
    # Initialize console size first
    Initialize-ConsoleSize
    
    if ($ShowAbout) {
        Show-About
        exit 0
    }
    if (-not (Test-PowerShellVersion)) {
        Write-Err 'PowerShell 5.1+ required.'
        if (-not $Silent) { Read-Host '  ENTER' | Out-Null }
        exit 1
    }
    if (Test-RunningAsAdmin) {
        Write-Err 'Do NOT run as Administrator.'
        Write-Host 'Spicetify refuses admin and Spotify shows a black window.' -ForegroundColor $Script:Palette.Warning
        if (-not $Silent) { Read-Host '  ENTER' | Out-Null }
        exit 1
    }

    if (-not (Test-SpicetifyInstalled)) {
        if ($Silent) {
            Write-Step 'Silent mode: Installing Spicetify...'
            if (-not (Install-Spicetify)) { Write-Err 'Cannot continue.'; exit 1 }
        } else {
            Write-Banner
            Write-Warn 'Spicetify is not installed.'
            $ok = Read-YesNo '  Install it now? This executes remote code from the official Spicetify installer URL. (y/n)'
            if ($ok) { if (-not (Install-Spicetify)) { Write-Err 'Cannot continue.'; Read-Host '  ENTER' | Out-Null; exit 1 } }
            else { exit 0 }
        }
    }

    if ($Script:Settings.AutoFixSpotify) {
        $state = Get-SpotifyState
        if ($state -ne 'desktop') {
            if ($Silent) {
                Write-Step 'Silent mode: Fixing Spotify installation...'
                $null = Install-SpotifyDesktop
                if (Test-SpicetifyInstalled) { $null = Repair-SpicetifyPaths }
            } else {
                Write-Banner
                if ($state -eq 'store') { Write-Warn 'Store Spotify detected.' }
                else { Write-Warn 'Spotify not detected.' }
                $ok = Read-YesNo '  Install Desktop Spotify? (y/n)'
                if ($ok) { $null = Install-SpotifyDesktop; if (Test-SpicetifyInstalled) { $null = Repair-SpicetifyPaths } }
            }
        } elseif (-not (Test-SpotifyHasBeenOpened)) {
            if ($Silent) {
                Write-Step 'Silent mode: Initializing Spotify...'
                $exe = Get-SpotifyExeCandidates | Select-Object -First 1
                if ($exe) { try { Start-Process -FilePath $exe | Out-Null } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' } }
                $maxWait = 30; $waited = 0
                while (-not (Test-SpotifyHasBeenOpened) -and $waited -lt $maxWait) { Start-Sleep -Seconds 2; $waited += 2 }
                if (Test-SpotifyHasBeenOpened) { Write-Ok 'Initialized' }
            } else {
                Write-Banner
                Write-Warn 'Spotify never opened.'
                Write-Step 'Opening Spotify to initialize...'
                $exe = Get-SpotifyExeCandidates | Select-Object -First 1
                if ($exe) { try { Start-Process -FilePath $exe | Out-Null } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' } }
                $maxWait = 30; $waited = 0
                while (-not (Test-SpotifyHasBeenOpened) -and $waited -lt $maxWait) { Start-Sleep -Seconds 2; $waited += 2 }
                if (Test-SpotifyHasBeenOpened) { Write-Ok 'Initialized. Close it then continue.' }
                Read-AnyKey '  Press ENTER to continue...'
            }
        }
    }

    # Export settings before main menu
    Export-Settings

    if ($Silent) {
        Write-Step 'Silent mode: Running auto...'
        Invoke-AutoLaunch
        Write-Ok 'Done.'
        exit 0
    }

    Show-MainMenu
}

# Only auto-launch when the script is executed directly. When dot-sourced
# (e.g. for Pester tests) InvocationName is '.', so we skip the UI entirely.
if ($MyInvocation.InvocationName -ne '.') {
    try { Start-App }
    catch {
        Write-Host ''
        Write-Err ("FATAL: " + $_.Exception.Message)
        Write-Log -Level ERROR -Text $_.Exception.Message
        try { Write-Host $_.ScriptStackTrace -ForegroundColor DarkGray } catch { Write-Verbose 'El trap no debe fallar mientras reporta el error.' }
        # Silent / non-interactive sessions must never block on a key prompt,
        # even on the fatal path (same no-hang contract as Read-AnyKey).
        if (-not $Silent -and (Test-InteractiveConsole)) {
            Read-Host '  Press ENTER to exit' | Out-Null
        }
        exit 1
    }
}
