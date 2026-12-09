#Requires -Version 5.1
<#
.SYNOPSIS
    Agent-Tui - opencode-style agent chat TUI in a single PowerShell file.
.DESCRIPTION
    Elm-style loop (Model + Update + View) composing house primitives:
    arrow-navigated pickers, triple permission dialog, spinner, live
    progress, box panels, JSON sessions, live-switchable themes.
    Fake streaming agent (deterministic demo brain); bring your own
    Invoke-RestMethod to wire a real model. Interactive console required
    (like any real agent TUI); refuses cleanly when piped.
    Contract: ENCYCLOPEDIA_TUI.md Sec 12-13, 17 (patterns), 18 (map).
    Pure ASCII source; glyphs are [char]0x codes (ASCII-safe, but
    house checker requires UTF-8 BOM).
.NOTES
    File Name      : Agent-Tui.ps1
    Prerequisite   : PowerShell 5.1+ in an interactive console (Windows Terminal)
    Encoding       : UTF-8 with BOM
.EXAMPLE
    .\Agent-Tui.ps1
    Starts the chat loop in the current directory.
.EXAMPLE
    $env:AGENT_TUI_HOME = "$env:TEMP\agent-tui-test"; .\Agent-Tui.ps1 -NoPersist
    Isolated data dir, no session/config writes (for tests).
#>

[CmdletBinding()]
param(
    [switch]$NoPersist,
    [ValidateSet('Auto', 'L1', 'L2', 'L3')][string]$Level = 'Auto'
)

# ============================================================================
# 1. BOOTSTRAP: encoding, error prefs, crash trap, interactive gate
# ============================================================================
$ErrorActionPreference = 'Stop'
$ProgressPreference    = 'SilentlyContinue'
try {
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [Console]::OutputEncoding = $utf8
    [Console]::InputEncoding  = $utf8
    $OutputEncoding = $utf8
    $null = & chcp.com 65001 2>$null
} catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }

trap {
    try { Exit-AltScreen } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    try { Write-Host '' } catch { Write-Verbose 'El trap no debe fallar mientras reporta el error.' }
    try {
        Write-Host ("  [x] " + $_.Exception.Message) -ForegroundColor Red
        $pos = $_.InvocationInfo.PositionMessage
        if ($pos) { Write-Host ("  " + (($pos -split "`n")[0])) -ForegroundColor DarkGray }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    Write-Host -NoNewline '  Press any key to exit... ' -ForegroundColor DarkGray
    try { $null = [Console]::ReadKey($true) } catch { $null = Read-Host }
    Write-Host ''
    exit 1
}

# ============================================================================
# 2. MODEL (Elm state: everything renderable lives here)
# ============================================================================
$Script:AppName    = 'Agent-Tui'
$Script:AppVersion = '0.1.0'
$Script:DataDir    = if ($env:AGENT_TUI_HOME) { $env:AGENT_TUI_HOME } else { Join-Path $HOME '.agent-tui' }
$Script:ConfigFile = Join-Path $Script:DataDir 'config.json'

$Script:Model       = 'sonnet'
$Script:Models      = @('sonnet', 'opus', 'haiku')
$Script:Messages    = @()   # @{role='user'|'agent'|'tool'; text='...'; meta=''}
$Script:History     = @()
$Script:SessionAllowed = @()
$Script:TurnCount   = 0

# Fullscreen engine state (Sec 6)
$Script:Transcript  = @()   # rendered rows (may carry ANSI); viewport = tail
$Script:Input       = @{ Buf = ''; Cur = 0; HistIdx = -1; Saved = '' }
$Script:KeyQueue    = @()   # typeahead overflow + pushed-back keys
$Script:Work        = $null # @{Kind='think'|'stream'; ...} or $null
$Script:WorkLine    = ''    # transient spinner/status row under transcript
$Script:Scr         = @{ W = 100; H = 30; Prev = @(); Alt = $false }
$Script:Dirty       = $true
$Script:Quit        = $false
$Script:CompleteMatches = @()
$Script:InputCol    = 0

$Script:ThemeSets = [ordered]@{
    'opencode' = [ordered]@{ Display = 'Opencode Dark'; Primary = 'White'; Accent = 'Cyan'; Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'; Info = 'Cyan'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'Cyan' }
    'light'    = [ordered]@{ Display = 'Light'; Primary = 'Black'; Accent = 'DarkBlue'; Success = 'DarkGreen'; Warning = 'DarkYellow'; Danger = 'DarkRed'; Info = 'DarkCyan'; Muted = 'DarkGray'; Prompt = 'Black'; Logo = 'DarkBlue' }
    'mono'     = [ordered]@{ Display = 'Mono Slate'; Primary = 'White'; Accent = 'Gray'; Success = 'White'; Warning = 'Gray'; Danger = 'White'; Info = 'Gray'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'White' }
    'GardensDream' = [ordered]@{ Display = 'Garden''s Dream'; Primary = 'White'; Accent = 'Green'; Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'; Info = 'Cyan'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'Green' }
    'MidnightCyber' = [ordered]@{ Display = 'Midnight Cyber'; Primary = 'White'; Accent = 'Cyan'; Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'; Info = 'Cyan'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'Cyan' }
    'SakuraBloom' = [ordered]@{ Display = 'Sakura Bloom'; Primary = 'White'; Accent = 'Magenta'; Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'; Info = 'Cyan'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'Magenta' }
    'SolarFlare' = [ordered]@{ Display = 'Solar Flare'; Primary = 'White'; Accent = 'Yellow'; Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'; Info = 'Cyan'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'Yellow' }
    'MonoSlate' = [ordered]@{ Display = 'Mono Slate (eco)'; Primary = 'White'; Accent = 'DarkGray'; Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'; Info = 'Cyan'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'DarkGray' }
    'DraculaReborn' = [ordered]@{ Display = 'Dracula Reborn'; Primary = 'White'; Accent = 'DarkCyan'; Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'; Info = 'Cyan'; Muted = 'DarkGray'; Prompt = 'White'; Logo = 'Magenta' }
}
# Legacy short names resolve to ecosystem canonical keys (Sec 14.1).
$Script:EcosystemAliases = @{
    'GardenDream' = 'GardensDream'
    'Dracula'     = 'DraculaReborn'
    'Default'     = 'GardensDream'
    'Nord'        = 'MidnightCyber'
    'TokyoNight'  = 'MidnightCyber'
}
$Script:IstarEcosystemDir = Join-Path $HOME '.istar'
$Script:IstarEcosystemFile = Join-Path $Script:IstarEcosystemDir 'ecosystem.json'
$Script:Theme = 'opencode'

$Script:Palette = @{
    Primary = 'White'; Muted = 'DarkGray'; Accent = 'Cyan'
    Success = 'Green'; Warning = 'Yellow'; Danger = 'Red'
    Info = 'Cyan'; Prompt = 'White'; Logo = 'Cyan'
}


# ============================================================================
# 3. CONSOLE CAPABILITIES + HELPERS (status, box, width, cursor, taskbar)
# ============================================================================
function Test-VirtualTerminal {
    [CmdletBinding()] param()
    if ($Script:Level -eq 'L1') { return $false }
    try { return [bool]$Host.UI.SupportsVirtualTerminal } catch { return $false }
}

function Test-WindowsTerminal {
    [CmdletBinding()] param()
    return (-not [string]::IsNullOrEmpty($env:WT_SESSION))
}

function Hide-Cursor {
    [CmdletBinding()] param()
    if (Test-VirtualTerminal) { Write-Host -NoNewline ([string][char]27 + '[?25l') }
}

function Show-Cursor {
    [CmdletBinding()] param()
    if (Test-VirtualTerminal) { Write-Host -NoNewline ([string][char]27 + '[?25h') }
}

function Test-InteractiveConsole {
    [CmdletBinding()] param()
    try { $null = [Console]::KeyAvailable; return $true } catch { return $false }
}

function Get-TerminalLevel {
    [CmdletBinding()] param()
    if ($script:Level -ne 'Auto') { return $script:Level }
    if (Test-WindowsTerminal) { return 'L3' }
    if (Test-VirtualTerminal) { return 'L2' }
    return 'L1'
}









# ============================================================================
# 4. OVERLAY MENU + OPENCODE LOOK (borderless dialog, full-row highlight)
# No box borders: depth via indent + bg wash. Title row carries a muted
# right hint (esc). Selected row = full-width highlight. Esc cancels (-1).
# ============================================================================
function Get-ContentPad {
    [CmdletBinding()] param([int]$Width = 76)
    $cw = 100
    try { $cw = $Host.UI.RawUI.WindowSize.Width } catch { Write-Verbose 'Host sin RawUI: usar el valor por defecto.' }
    return [Math]::Max(0, [int][Math]::Floor(($cw - $Width) / 2))
}

function Get-StatusRow {
    [CmdletBinding()] param()
    $cw = 100
    try { $cw = $Host.UI.RawUI.WindowSize.Width } catch { Write-Verbose 'Host sin RawUI: usar el valor por defecto.' }
    $left = (Get-Location).Path
    $right = 'tab complete   /help'
    $maxLeft = $cw - $right.Length - 4
    if ($maxLeft -lt 10) { $maxLeft = 10 }
    if ($left.Length -gt $maxLeft) { $left = '...' + $left.Substring($left.Length - $maxLeft + 3) }
    $gap = $cw - $left.Length - $right.Length - 2
    if ($gap -lt 1) { $gap = 1 }
    return ("  " + $left + (' ' * $gap) + $right)
}

$Script:LogoMap = @{
    'o' = @(' ███ ', '█   █', '█   █', '█   █', ' ███ ')
    'p' = @('████ ', '█  █ ', '████ ', '█    ', '█    ')
    'e' = @('█████', '█    ', '███  ', '█    ', '█████')
    'n' = @('█   █', '██  █', '█ █ █', '█  ██', '█   █')
    'c' = @(' ████', '█    ', '█    ', '█    ', ' ████')
    'd' = @('   ██', '   █ ', ' ████', ' █  █', ' ████')
}

$Script:Tips = @(
    'Type /help to see every command.',
    'Attach files with @name + Tab to ground the reply.',
    '!commands always ask permission first.'
)

# True opencode dark palette (internal/tui/theme/opencode.go). 24-bit when
# VT-capable, transparent/degraded to 16 names otherwise (L1 stays clean).
$Script:OpencodeHex = [ordered]@{
    SelectionBg = '#fab283'; SelectionFg = '#212121'
    AccentBar   = '#5c9cf5'; Provider = '#9d7cd8'
    Muted       = '#6a6a6a'; Text = '#e0e0e0'
    PanelBg     = '#252525'; Emph = '#e5c07b'
    TipDot      = '#f5a742'; Success = '#7fd88f'; Danger = '#e06c75'
    Info        = '#56b6c2'; Warning     = '#f5a742'
}
$Script:OpencodeFallback = @{
    SelectionBg = 'DarkYellow'; SelectionFg = 'Black'
    AccentBar = 'Blue'; Provider = 'Magenta'
    Muted = 'DarkGray'; Text = 'White'
    Emph = 'Yellow'; TipDot = 'DarkYellow'
    Success = 'Green'; Danger = 'Red'
}

function Convert-HexToRgb {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Hex)
    $h = $Hex.TrimStart('#')
    return @([Convert]::ToInt32($h.Substring(0, 2), 16),
             [Convert]::ToInt32($h.Substring(2, 2), 16),
             [Convert]::ToInt32($h.Substring(4, 2), 16))
}

function Style-Text {
    [CmdletBinding()] param(
        [string]$Text = '',
        [string]$Fg = '',
        [string]$Bg = '',
        [string]$Fallback = 'White',
        [string]$FallbackBg = ''
    )
    if ((Test-VirtualTerminal) -and ($Fg -ne '' -or $Bg -ne '')) {
        $e = [string][char]27
        $seq = ''
        if ($Fg -ne '') { $c = Convert-HexToRgb $Fg; $seq += "$e[38;2;$($c[0]);$($c[1]);$($c[2])m" }
        if ($Bg -ne '') { $c = Convert-HexToRgb $Bg; $seq += "$e[48;2;$($c[0]);$($c[1]);$($c[2])m" }
        return ($seq + $Text + "$e[0m")
    }
    return $Text
}

function Write-Styled {
    [CmdletBinding()] param(
        [string]$Text = '',
        [string]$Fg = '',
        [string]$Bg = '',
        [string]$Fallback = 'White',
        [string]$FallbackBg = '',
        [switch]$NoNewline
    )
    $styled = Style-Text -Text $Text -Fg $Fg -Bg $Bg
    $splat = @{ ForegroundColor = $Fallback }
    if ($FallbackBg -ne '') { $splat['BackgroundColor'] = $FallbackBg }
    if ($NoNewline) { Write-Host -NoNewline $styled @splat }
    else { Write-Host $styled @splat }
}

function Show-OverlayMenu {
    # Modal wrapper: direct absolute-row paints invalidate the fullscreen
    # frame diff, so force a full repaint when the dialog closes.
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Title,
        [Parameter(Mandatory)][string[]]$Options,
        [int]$DefaultIndex = 0,
        [string]$Footer = 'enter select · esc cancel',
        [string]$TitleRight = 'esc',
        [int]$Width = 60
    )
    try {
        return (Show-OverlayMenuInner -Title $Title -Options $Options -DefaultIndex $DefaultIndex -Footer $Footer -TitleRight $TitleRight -Width $Width)
    } finally {
        $Script:Scr.Prev = @()
        $Script:Dirty = $true
    }
}

function Show-OverlayMenuInner {
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Title,
        [Parameter(Mandatory)][string[]]$Options,
        [int]$DefaultIndex = 0,
        [string]$Footer = 'enter select · esc cancel',
        [string]$TitleRight = 'esc',
        [int]$Width = 60
    )
    $selected = if ($DefaultIndex -ge 0 -and $DefaultIndex -lt $Options.Count) { $DefaultIndex } else { 0 }

    # Fullscreen-only: Start-App gates interactive VT consoles, so no
    # numbered fallback is needed (retired with the scrolling renderer).

    $cw = 100
    try { $cw = $Host.UI.RawUI.WindowSize.Width } catch { Write-Verbose 'Host sin RawUI: usar el valor por defecto.' }
    $ow = $Width
    if ($ow -gt ($cw - 4)) { $ow = $cw - 4 }
    if ($ow -lt 30) { $ow = 30 }
    $pad = ' ' * [Math]::Max(0, [int][Math]::Floor(($cw - $ow) / 2))

    $titleRow = $Title
    $tr = [string]$TitleRight
    $gap = $ow - $titleRow.Length - $tr.Length
    if ($gap -lt 1) {
        $titleRow = $titleRow.Substring(0, [Math]::Max(1, $ow - $tr.Length - 1))
        $gap = $ow - $titleRow.Length - $tr.Length
    }
    $leftSeg = ($titleRow + (' ' * $gap)).PadRight($ow - $tr.Length)
    Write-Host -NoNewline $pad
    Write-Styled -Text $leftSeg -Fg $Script:OpencodeHex.Text -Bg $Script:OpencodeHex.PanelBg -Fallback 'White' -NoNewline
    Write-Styled -Text $tr -Fg $Script:OpencodeHex.Muted -Bg $Script:OpencodeHex.PanelBg -Fallback 'DarkGray'
    $menuTop = 0
    try { $menuTop = [Console]::CursorTop } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
    try {
        $bufH = [Console]::BufferHeight
        $scrolls = ($menuTop + $Options.Count + 1) - ($bufH - 1)
        if ($scrolls -gt 0) { $menuTop = [Math]::Max(0, $menuTop - $scrolls) }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    for ($i = 0; $i -lt $Options.Count; $i++) { Write-Host '' }
    $footSeg = ([string]$Footer)
    if ($footSeg.Length -gt $ow) { $footSeg = $footSeg.Substring(0, $ow) }
    $footSeg = $footSeg.PadRight($ow)
    Write-Host -NoNewline $pad
    Write-Styled -Text $footSeg -Fg $Script:OpencodeHex.Muted -Bg $Script:OpencodeHex.PanelBg -Fallback 'DarkGray'
    $endRow = 0
    try { $endRow = [Console]::CursorTop } catch { Write-Verbose 'Sin cursor: salida redirigida.' }

    $drawItem = {
        param($index, $isSelected)
        $row = $menuTop + $index
        try { [Console]::SetCursorPosition(0, $row) } catch { return }
        $text = $Options[$index]
        $maxT = $ow - 4
        if ($text.Length -gt $maxT) { $text = $text.Substring(0, $maxT) }
        Write-Host -NoNewline $pad
        if ($isSelected) {
            $seg = ("● " + $text).PadRight($ow)
            Write-Styled -Text $seg -Fg $Script:OpencodeHex.SelectionFg -Bg $Script:OpencodeHex.SelectionBg -Fallback 'Black' -FallbackBg $Script:OpencodeFallback.SelectionBg -NoNewline
        } else {
            $seg = ("  " + $text).PadRight($ow)
            Write-Styled -Text $seg -Fg $Script:OpencodeHex.Text -Bg $Script:OpencodeHex.PanelBg -Fallback 'White' -NoNewline
        }
    }

    for ($i = 0; $i -lt $Options.Count; $i++) {
        & $drawItem $i ($i -eq $selected)
    }
    try { [Console]::SetCursorPosition(0, $endRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }

    while ($true) {
        $key = [Console]::ReadKey($true)
        $oldSelected = $selected
        switch ($key.Key) {
            'UpArrow'   { $selected = ($selected - 1 + $Options.Count) % $Options.Count }
            'DownArrow' { $selected = ($selected + 1) % $Options.Count }
            'Home'      { $selected = 0 }
            'End'       { $selected = $Options.Count - 1 }
            'Enter'     {
                try { [Console]::SetCursorPosition(0, $endRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                Write-Host ''
                return $selected
            }
            'Escape'    {
                try { [Console]::SetCursorPosition(0, $endRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                Write-Host ''
                return -1
            }
            default {
                $dk = $key.KeyChar
                if ($dk -match '^\d$') {
                    $n = [int]$dk.ToString()
                    if ($n -ge 1 -and $n -le $Options.Count) {
                        try { [Console]::SetCursorPosition(0, $endRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                        Write-Host ''
                        return ($n - 1)
                    }
                }
            }
        }
        if ($selected -ne $oldSelected) {
            & $drawItem $oldSelected $false
            & $drawItem $selected   $true
            try { [Console]::SetCursorPosition(0, $endRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
        }
    }
}

function Request-Permission {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Action)
    if ($Script:SessionAllowed -contains $Action) { return 'Always' }
    $sel = Show-OverlayMenu -Title 'Permission required' -Options @(
        'Allow once (default)',
        'Allow for session',
        'Deny'
    ) -DefaultIndex 0 -Footer "Action: $Action"
    if ($sel -eq 1) { $Script:SessionAllowed += $Action; return 'Always' }
    if ($sel -eq 2 -or $sel -eq -1) { return 'Deny' }
    return 'Once'
}

# ============================================================================
# 5. SPINNER + BANNER
# ============================================================================





# ============================================================================
# 6. VIEW (Elm render: transcript replay + input prompt prefix)
# ============================================================================

# ============================================================================
# 7. UPDATE (Elm input: readline with history, arrows, tab-complete, quit)
# ============================================================================
function Complete-InputToken {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Buffer)
    if ($Buffer -match '(?<=^| )(/[A-Za-z]*)$') {
        $prefix = $Matches[1]
        $cmds = @('/help', '/themes', '/models', '/sessions', '/compact', '/clear', '/new', '/exit', '/quit')
        $hits = @($cmds | Where-Object { $_ -like "$prefix*" })
        if ($hits.Count -eq 0) { return @{ Text = $Buffer; Matches = @() } }
        $newBuf = $Buffer.Substring(0, $Buffer.Length - $prefix.Length) + $hits[0]
        if ($hits.Count -eq 1) { return @{ Text = $newBuf; Matches = @() } }
        return @{ Text = $newBuf; Matches = @($hits | Select-Object -First 7) }
    }
    if ($Buffer -match '@([^\s]*)$') {
        $prefix = $Matches[1]
        $files = @(Get-ChildItem -LiteralPath (Get-Location) -File -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like "*$prefix*" } |
            Select-Object -ExpandProperty Name -First 7)
        if ($files.Count -eq 0) { return @{ Text = $Buffer; Matches = @() } }
        $token = '@' + $prefix
        $newBuf = $Buffer.Substring(0, $Buffer.Length - $token.Length) + '@' + $files[0]
        if ($files.Count -eq 1) { return @{ Text = $newBuf; Matches = @() } }
        return @{ Text = $newBuf; Matches = @($files) }
    }
    return @{ Text = $Buffer; Matches = @() }
}


# ============================================================================
# 6b. FULLSCREEN ENGINE (screen buffer + diff + alt-screen)
# The frame is H rows repainted only where changed. Transcript scrolls in a
# viewport; prompt box (3 rows) + statusbar (1 row) pin the bottom.
# NOTHING else in this file may Write-Host, except: the frame painter,
# modal dialogs (they invalidate the diff on return via the wrapper),
# OSC sequences, and the exit transcript. Violating this corrupts the grid.
# ============================================================================
function Enter-AltScreen {
    [CmdletBinding()] param()
    Write-Host -NoNewline ([string][char]27 + '[?1049h')
    $Script:Scr.Alt = $true
    $Script:Scr.Prev = @()
    Sync-ScreenSize
    $Script:Dirty = $true
}

function Exit-AltScreen {
    [CmdletBinding()] param()
    Write-Host -NoNewline ([string][char]27 + '[?1049l')
    $Script:Scr.Alt = $false
}

function Sync-ScreenSize {
    [CmdletBinding()] param()
    try {
        $w = [Console]::WindowWidth
        $h = [Console]::WindowHeight
        if ($w -lt 40) { $w = 40 }
        if ($h -lt 14) { $h = 14 }
        if ($w -ne $Script:Scr.W -or $h -ne $Script:Scr.H) {
            $Script:Scr.W = $w
            $Script:Scr.H = $h
            $Script:Scr.Prev = @()
            $Script:Dirty = $true
        }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
}

function Remove-Ansi {
    [CmdletBinding()] param([string]$Text = '')
    # NOTE: uses [regex]::Replace, not the -replace operator. Certain
    # inline-concat operand shapes misbehave under -replace (silently
    # returning the input); the static .NET call has no such parsing.
    $e = [string][char]27
    $b = [string][char]7
    $osc = $e + '\][^' + $b + ']*' + $b
    $sgr = $e + '\[[0-9;?]*[A-Za-z]'
    $t = [regex]::Replace($Text, $osc, '')
    return ([regex]::Replace($t, $sgr, ''))
}

function Get-VisibleLength {
    [CmdletBinding()] param([string]$Text = '')
    return (Remove-Ansi $Text).Length
}

function Get-ContentMetrics {
    [CmdletBinding()] param()
    $W = $Script:Scr.W
    $cw = $W - 4
    if ($cw -gt 76) { $cw = 76 }
    if ($cw -lt 20) { $cw = 20 }
    $pad = ' ' * [Math]::Max(0, [int][Math]::Floor(($W - $cw) / 2))
    return @{ Width = $cw; Pad = $pad }
}

function Wrap-Text {
    [CmdletBinding()] param([string]$Text = '', [int]$Width = 72, [string]$ContPrefix = '  ')
    $words = @($Text -split '\s+' | Where-Object { $_ -ne '' })
    $lines = @()
    $cur = ''
    foreach ($w in $words) {
        $plain = Remove-Ansi $w
        while ($plain.Length -gt $Width) {
            if ($cur -ne '') { $lines += $cur; $cur = '' }
            $cut = $Width - $ContPrefix.Length
            if ($cut -lt 10) { $cut = 10 }
            $lines += $ContPrefix + $plain.Substring(0, $cut)
            $plain = $plain.Substring($cut)
            $w = $plain
        }
        $trial = if ($cur -eq '') { $plain } else { $cur + ' ' + $plain }
        if ($trial.Length -gt $Width -and $cur -ne '') {
            $lines += $cur
            $cur = $ContPrefix + $plain
        } else {
            $cur = $trial
        }
    }
    if ($cur -ne '') { $lines += $cur }
    if ($lines.Count -eq 0) { $lines = @('') }
    return $lines
}

function Fit-Row {
    [CmdletBinding()] param([string]$Row = '')
    $W = $Script:Scr.W
    $vis = Get-VisibleLength $Row
    if ($vis -lt $W) { return ($Row + (' ' * ($W - $vis))) }
    return $Row
}

function Add-TranscriptLines {
    [CmdletBinding()] param([string[]]$Lines = @(''))
    $Script:Transcript += $Lines
    if ($Script:Transcript.Count -gt 500) {
        $Script:Transcript = @($Script:Transcript[($Script:Transcript.Count - 500)..($Script:Transcript.Count - 1)])
    }
    $Script:Dirty = $true
}

function Add-InfoLine {
    [CmdletBinding()] param([string]$Text = '', [string]$Kind = 'info')
    $marks = @{ ok = ' [+] '; warn = ' [!] '; err = ' [x] '; info = ' [i] ' }
    $cols = @{ ok = 'Success'; warn = 'Warning'; err = 'Danger'; info = 'Info' }
    if (-not $marks.ContainsKey($Kind)) { $Kind = 'info' }
    $m = Get-ContentMetrics
    $full = $marks[$Kind] + $Text
    foreach ($ln in (Wrap-Text -Text $full -Width ($m.Width) -ContPrefix '      ')) {
        $fb = $Script:OpencodeFallback[$cols[$Kind]]
        Add-TranscriptLines -Lines ($m.Pad + (Style-Text -Text $ln -Fg $Script:OpencodeHex[$cols[$Kind]] -Fallback $fb))
    }
}

function Format-UserLines {
    [CmdletBinding()] param([string]$Text = '')
    $m = Get-ContentMetrics
    $out = @()
    $first = $true
    foreach ($ln in (Wrap-Text -Text $Text -Width ($m.Width - 2) -ContPrefix '  ')) {
        if ($first) {
            $out += ($m.Pad + (Style-Text -Text '│ ' -Fg $Script:OpencodeHex.AccentBar -Fallback 'Blue') + (Style-Text -Text $ln -Fg $Script:OpencodeHex.Text -Fallback 'White'))
            $first = $false
        } else {
            $out += ($m.Pad + '  ' + (Style-Text -Text $ln -Fg $Script:OpencodeHex.Text -Fallback 'White'))
        }
    }
    return $out
}

function Format-AgentLines {
    [CmdletBinding()] param([string]$Text = '', [string]$Meta = '')
    $m = Get-ContentMetrics
    $out = @()
    foreach ($ln in (Wrap-Text -Text $Text -Width $m.Width -ContPrefix '')) {
        $out += ($m.Pad + (Style-Text -Text $ln -Fg $Script:OpencodeHex.Text -Fallback 'White'))
    }
    if ($Meta -ne '') {
        $out += ($m.Pad + '  ' + (Style-Text -Text $Meta -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
    }
    return $out
}

function Format-ToolLines {
    [CmdletBinding()] param([string]$Title = '', [string]$Text = '')
    $m = Get-ContentMetrics
    $out = @()
    $out += ($m.Pad + (Style-Text -Text '│ ' -Fg $Script:OpencodeHex.AccentBar -Fallback 'Blue') + (Style-Text -Text $Title -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
    $lines = ([string]$Text -split "`n")
    $n = 0
    foreach ($ln in $lines) {
        if ($n -ge 12) {
            $out += ($m.Pad + '  ' + (Style-Text -Text ("... (" + ($lines.Count - 12) + " more lines)") -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
            break
        }
        foreach ($w in (Wrap-Text -Text ([string]$ln) -Width ($m.Width - 2) -ContPrefix '  ')) {
            $out += ($m.Pad + '  ' + (Style-Text -Text $w -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
        }
        $n++
    }
    return $out
}

function Get-LogoRows {
    [CmdletBinding()] param()
    $rows = @('', '', '', '', '')
    foreach ($ch in 'opencode'.ToCharArray()) {
        $g = $Script:LogoMap[[string]$ch]
        for ($r = 0; $r -lt 5; $r++) {
            if ($rows[$r] -ne '') { $rows[$r] += ' ' }
            $rows[$r] += $g[$r].PadRight(5)
        }
    }
    $pad = ' ' * (Get-ContentPad -Width 76)
    $innerPad = ' ' * [Math]::Max(0, [int][Math]::Floor((76 - $rows[0].Length) / 2))
    $colors = @('White', 'White', 'Gray', 'Gray', 'DarkGray')
    $out = @()
    for ($r = 0; $r -lt 5; $r++) {
        $out += ($pad + $innerPad + (Style-Text -Text $rows[$r] -Fg $Script:OpencodeHex.Text -Fallback $colors[$r]))
    }
    return $out
}

function Get-TipRow {
    [CmdletBinding()] param()
    $i = (Get-Date).DayOfYear % $Script:Tips.Count
    $pad = ' ' * (Get-ContentPad -Width 76)
    return ($pad + '  ' + (Style-Text -Text '● ' -Fg $Script:OpencodeHex.TipDot -Fallback 'DarkYellow') + (Style-Text -Text 'Tip  ' -Fg $Script:OpencodeHex.Emph -Fallback 'Yellow') + (Style-Text -Text $Script:Tips[$i] -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
}

function Seed-EmptyTranscript {
    [CmdletBinding()] param()
    $topPad = 0
    try { $topPad = [Math]::Max(0, [int][Math]::Floor(([Console]::WindowHeight - 16) / 2)) } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    for ($i = 0; $i -lt $topPad; $i++) { Add-TranscriptLines -Lines '' }
    foreach ($ln in (Get-LogoRows)) { Add-TranscriptLines -Lines $ln }
    Add-TranscriptLines -Lines ''
    Add-TranscriptLines -Lines (Get-TipRow)
    Add-TranscriptLines -Lines ''
    Add-TranscriptLines -Lines (' ' * (Get-ContentPad -Width 76) + (Style-Text -Text 'Type /help for commands, !cmd for shell, @file for context. Ctrl+D quits.' -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
}

function Get-PromptRows {
    [CmdletBinding()] param()
    $m = Get-ContentMetrics
    $bar = $Script:OpencodeHex.AccentBar
    $mut = $Script:OpencodeHex.Muted
    $txt = $Script:OpencodeHex.Text
    $buf = $Script:Input.Buf
    $cur = $Script:Input.Cur
    $avail = $m.Width - 2
    if ($avail -lt 10) { $avail = 10 }
    $disp = $buf
    $dcur = $cur
    if ($buf.Length -gt $avail) {
        $start = $cur - $avail + 8
        if ($start -lt 0) { $start = 0 }
        if ($start + $avail -gt $buf.Length) { $start = $buf.Length - $avail }
        $disp = $buf.Substring($start, $avail)
        $dcur = $cur - $start
    }
    $ghost = $false
    if ($disp -eq '' -and $buf -eq '') { $disp = 'Ask anything...'; $ghost = $true }
    $row1 = $m.Pad + (Style-Text -Text '│ ' -Fg $bar -Fallback 'Blue')
    if ($ghost) { $row1 += (Style-Text -Text $disp -Fg $mut -Fallback 'DarkGray') }
    else { $row1 += (Style-Text -Text $disp -Fg $txt -Fallback 'White') }
    $meta = "$($Script:Model) · $($Script:Messages.Count) msgs"
    $row2 = $m.Pad + (Style-Text -Text '│ ' -Fg $bar -Fallback 'Blue') + (Style-Text -Text $meta -Fg $mut -Fallback 'DarkGray')
    $row3 = $m.Pad + '  ' + (Style-Text -Text 'tab complete   ↑↓ history   /help' -Fg $mut -Fallback 'DarkGray')
    $Script:InputCol = $m.Pad.Length + 2 + $dcur
    return @($row1, $row2, $row3)
}

function Get-CompleteRows {
    [CmdletBinding()] param()
    $out = @()
    $list = @($Script:CompleteMatches)
    if ($list.Count -eq 0) { return $out }
    $m = Get-ContentMetrics
    $n = 0
    foreach ($name in $list) {
        if ($n -ge 6) { break }
        $t = ([string]$name)
        if ($t.Length -gt ($m.Width - 4)) { $t = $t.Substring(0, ($m.Width - 4)) }
        if ($n -eq 0) {
            $out += ($m.Pad + '  ' + (Style-Text -Text $t.PadRight($m.Width - 2) -Fg $Script:OpencodeHex.SelectionFg -Bg $Script:OpencodeHex.SelectionBg -Fallback 'Black' -FallbackBg $Script:OpencodeFallback.SelectionBg))
        } else {
            $out += ($m.Pad + '  ' + (Style-Text -Text $t -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
        }
        $n++
    }
    return $out
}

function Get-FrameRows {
    [CmdletBinding()] param()
    $W = $Script:Scr.W
    $H = $Script:Scr.H
    $prompt = Get-PromptRows
    $drop = Get-CompleteRows
    $status = Style-Text -Text (Get-StatusRow) -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'
    $viewN = $H - 3 - 1 - $drop.Count
    if ($viewN -lt 1) { $viewN = 1 }
    $t = @($Script:Transcript)
    if ($t.Count -gt $viewN) { $t = $t[($t.Count - $viewN)..($t.Count - 1)] }
    $rows = @()
    for ($i = 0; $i -lt ($viewN - $t.Count); $i++) { $rows += '' }
    $rows += $t
    if ($Script:WorkLine -ne '') {
        $rows += $Script:WorkLine
        $rows = @($rows[($rows.Count - $viewN)..($rows.Count - 1)])
    }
    $rows += $drop
    $rows += ''
    $rows += $prompt
    $rows += $status
    $out = @()
    foreach ($r in $rows) { $out += (Fit-Row -Row ([string]$r)) }
    return $out
}

function Render-Frame {
    [CmdletBinding()] param()
    Sync-ScreenSize
    $rows = Get-FrameRows
    $prev = $Script:Scr.Prev
    $full = ($prev.Count -ne $rows.Count)
    # ONE host write per frame: cursor jumps are inline CUP sequences.
    # (40x Write-Host per frame was the main lag source on ConPTY.)
    $e = [string][char]27
    $out = ''
    for ($i = 0; $i -lt $rows.Count; $i++) {
        if ($full -or $prev[$i] -ne $rows[$i]) {
            $out += "$e[$($i + 1);1H" + $rows[$i]
        }
    }
    if ($out -ne '') {
        try { Write-Host -NoNewline $out } catch { return }
    }
    $Script:Scr.Prev = $rows
    try { [Console]::SetCursorPosition($Script:InputCol, ($Script:Scr.H - 5)) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
    $Script:Dirty = $false
}

function Write-DebugLog {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    if ([string]::IsNullOrEmpty($env:AGENT_TUI_DEBUG)) { return }
    try {
        $log = Join-Path ([System.IO.Path]::GetTempPath()) 'agent-tui-debug.log'
        Add-Content -LiteralPath $log -Value ("[{0:HH:mm:ss.fff}] {1}" -f (Get-Date), $Text) -Encoding UTF8
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
}

function Read-KeyOrQueue {
    [CmdletBinding()] param()
    if ($Script:KeyQueue.Count -gt 0) {
        $k = $Script:KeyQueue[0]
        if ($Script:KeyQueue.Count -eq 1) { $Script:KeyQueue = @() }
        else { $Script:KeyQueue = @($Script:KeyQueue[1..($Script:KeyQueue.Count - 1)]) }
        return $k
    }
    try {
        if ([Console]::KeyAvailable) { return ([Console]::ReadKey($true)) }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    return $null
}

function Update-ChatInput {
    [CmdletBinding()] param($Key)
    $st = $Script:Input
    if (($Key.Modifiers -band [System.ConsoleModifiers]::Control) -ne 0 -and ($Key.Key -eq 'D')) {
        return 'quit'
    }
    switch ($Key.Key) {
        'Enter' {
            if ($st.Buf -eq '') { return '' }
            return 'submit'
        }
        'Backspace' { if ($st.Cur -gt 0) { $st.Buf = $st.Buf.Remove($st.Cur - 1, 1); $st.Cur--; $st.HistIdx = -1 } }
        'Delete' { if ($st.Cur -lt $st.Buf.Length) { $st.Buf = $st.Buf.Remove($st.Cur, 1); $st.HistIdx = -1 } }
        'LeftArrow' { if ($st.Cur -gt 0) { $st.Cur-- } }
        'RightArrow' { if ($st.Cur -lt $st.Buf.Length) { $st.Cur++ } }
        'Home' { $st.Cur = 0 }
        'End' { $st.Cur = $st.Buf.Length }
        'UpArrow' {
            if ($Script:History.Count -gt 0 -and $st.HistIdx -lt ($Script:History.Count - 1)) {
                if ($st.HistIdx -eq -1) { $st.Saved = $st.Buf }
                $st.HistIdx++
                $st.Buf = $Script:History[$Script:History.Count - 1 - $st.HistIdx]
                $st.Cur = $st.Buf.Length
            }
        }
        'DownArrow' {
            if ($st.HistIdx -gt 0) {
                $st.HistIdx--
                $st.Buf = $Script:History[$Script:History.Count - 1 - $st.HistIdx]
                $st.Cur = $st.Buf.Length
            } elseif ($st.HistIdx -eq 0) {
                $st.HistIdx = -1
                $st.Buf = $st.Saved
                $st.Cur = $st.Buf.Length
            }
        }
        'Escape' { $st.Buf = ''; $st.Cur = 0; $st.HistIdx = -1; $Script:CompleteMatches = @() }
        'Tab' {
            $res = Complete-InputToken -Buffer $st.Buf
            $Script:CompleteMatches = @($res.Matches)
            if ($res.Text -ne $st.Buf) { $st.Buf = $res.Text; $st.Cur = $st.Buf.Length; $st.HistIdx = -1 }
        }
        default {
            $Script:CompleteMatches = @()
            $ch = $Key.KeyChar
            if ($ch -and -not [char]::IsControl($ch)) {
                $st.Buf = $st.Buf.Insert($st.Cur, $ch)
                $st.Cur++
                $st.HistIdx = -1
            }
        }
    }
    $Script:Dirty = $true
    return ''
}

function Start-ThinkWork {
    [CmdletBinding()] param([string]$Text = '', [string]$Context = '')
    $Script:TurnCount++
    Write-DebugLog -Text 'think start'
    Hide-Cursor
    $Script:Work = @{
        Kind = 'think'; Tick = 0; Text = $Text; Context = $Context
        Sw = [System.Diagnostics.Stopwatch]::StartNew()
    }
    $Script:Dirty = $true
}

# Ready-made animation chart (sources: cli-spinners MIT, Charm bubbles,
# Spectre reference). Every frame MUST be exactly 1 column (see headless
# test). Interval = reference ms/frame; the 50ms tick advances one frame.
$Script:SpinnerSets = [ordered]@{
    dots      = @{ Interval = 80;  Frames = @('⠋','⠙','⠹','⠸','⠼','⠴','⠦','⠧','⠇','⠏') }
    line      = @{ Interval = 100; Frames = @('-','\','|','/') }
    arc       = @{ Interval = 100; Frames = @('◐','◓','◑','◒') }
    circle    = @{ Interval = 120; Frames = @('○','◎','●','◎') }
    pulse     = @{ Interval = 120; Frames = @('·','•','●','•') }
    bounce    = @{ Interval = 100; Frames = @('⠁','⠂','⠄','⡀','⠄','⠂') }
    box       = @{ Interval = 100; Frames = @('▖','▘','▝','▗') }
}
$Script:SpinnerStyle = 'dots'

function Update-Work {
    [CmdletBinding()] param()
    $w = $Script:Work
    if ($null -eq $w) { return }
    if ($w.Kind -eq 'think') {
        $w.Tick++
        $style = $Script:SpinnerStyle
        if ($Script:Level -eq 'L1') { $style = 'line' }
        $frames = $Script:SpinnerSets[$style].Frames
        $f = $frames[$w.Tick % $frames.Count]
        $m = Get-ContentMetrics
        $Script:WorkLine = ($m.Pad + (Style-Text -Text ("  " + $f + " Thinking...   ") -Fg $Script:OpencodeHex.Provider -Fallback 'Magenta'))
        $Script:Dirty = $true
        if ($w.Tick -ge 4) { Start-StreamWork }
        return
    }
    if ($w.Kind -eq 'stream') {
        $take = 5
        while ($take -gt 0 -and $w.Index -lt $w.Words.Count) {
            $w.Text += $w.Words[$w.Index] + ' '
            $w.Index++
            $take--
        }
        Refresh-StreamLines
        $Script:Dirty = $true
        if ($w.Index -ge $w.Words.Count) { Finish-StreamWork }
    }
}

function Start-StreamWork {
    [CmdletBinding()] param()
    $w = $Script:Work
    $thinkSecs = '{0:N1}s' -f $w.Sw.Elapsed.TotalSeconds
    $m = Get-ContentMetrics
    Add-TranscriptLines -Lines ($m.Pad + '  ' + (Style-Text -Text ("Thought · " + $thinkSecs) -Fg $Script:OpencodeHex.Emph -Fallback 'Yellow'))
    $reply = Get-AgentReply -Text $w.Text -Context $w.Context
    Write-DebugLog -Text ("stream start words=" + @($reply -split ' ').Count)
    $Script:Work = @{
        Kind = 'stream'; Words = @($reply -split ' ' | Where-Object { $_ -ne '' })
        Index = 0; Text = ''; Full = $reply; TurnText = $w.Text
        LineStart = $Script:Transcript.Count; Sw = $w.Sw
    }
    $Script:WorkLine = ''
    Refresh-StreamLines
    $Script:Dirty = $true
}

function Refresh-StreamLines {
    [CmdletBinding()] param()
    $w = $Script:Work
    $rows = Format-AgentLines -Text ($w.Text.TrimEnd()) -Meta ''
    $head = @()
    if ($w.LineStart -gt 0) { $head = @($Script:Transcript[0..($w.LineStart - 1)]) }
    $Script:Transcript = @($head + $rows)
}

function Finish-StreamWork {
    [CmdletBinding()] param([switch]$Interrupted)
    $w = $Script:Work
    $w.Sw.Stop()
    $total = '{0:N1}s' -f $w.Sw.Elapsed.TotalSeconds
    Write-DebugLog -Text ("finish interrupted=" + $Interrupted)
    if ($Interrupted) {
        $meta = "» $($Script:Model) · interrupted"
        $text = $w.Text.TrimEnd() + " …(interrupted)"
        Add-InfoLine -Text 'Interrupted by user.' -Kind 'warn'
    } else {
        $meta = "» $($Script:Model) · $total · #$($Script:TurnCount)"
        $text = $w.Full
    }
    $rows = Format-AgentLines -Text $text -Meta $meta
    $head = @()
    if ($w.LineStart -gt 0) { $head = @($Script:Transcript[0..($w.LineStart - 1)]) }
    $Script:Transcript = @($head + $rows)
    $Script:Messages += @{ role = 'agent'; text = $text; meta = $meta }
    Add-TranscriptLines -Lines ''
    $Script:Work = $null
    $Script:WorkLine = ''
    Show-Cursor
    $Script:Dirty = $true
}

function Abort-Work {
    [CmdletBinding()] param()
    if ($null -eq $Script:Work) { return }
    if ($Script:Work.Kind -eq 'think') {
        $Script:Work.Sw.Stop()
        $Script:Work = $null
        $Script:WorkLine = ''
        Show-Cursor
        Add-InfoLine -Text 'Interrupted by user.' -Kind 'warn'
        $Script:Messages += @{ role = 'agent'; text = '(interrupted)'; meta = "▫ $($Script:Model) · interrupted" }
    } else {
        Finish-StreamWork -Interrupted
    }
    $Script:Dirty = $true
}

function Write-ExitTranscript {
    [CmdletBinding()] param()
    $t = @($Script:Transcript)
    $n = 40
    if ($t.Count -gt $n) { $t = $t[($t.Count - $n)..($t.Count - 1)] }
    foreach ($ln in $t) { Write-Host $ln }
    Write-Host '  Bye.' -ForegroundColor DarkGray
}

# ============================================================================
# 8. AGENT (deterministic demo brain: replace with Invoke-RestMethod)
# ============================================================================
function Resolve-FileContext {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    $out = @()
    foreach ($m in [regex]::Matches($Text, '@([^\s]+)')) {
        $name = $m.Groups[1].Value.TrimEnd(',', '.', ';', ':', '!', '?')
        $file = Get-ChildItem -LiteralPath (Get-Location) -File -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -eq $name -or $_.Name -like "$name*" } |
            Select-Object -First 1
        if ($file) {
            $head = (Get-Content -LiteralPath $file.FullName -TotalCount 30) -join "`n"
            $out += "@" + $file.Name + " (" + $file.Length + " bytes, head):`n" + $head
        } else {
            $out += "@" + $name + ": not found in " + (Get-Location).Path
        }
    }
    return ($out -join "`n`n")
}

function Get-AgentReply {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text, [string]$Context = '')
    $fc = @(Get-ChildItem -LiteralPath (Get-Location) -File -ErrorAction SilentlyContinue).Count
    $words = @($Text -split '\s+' | Where-Object { $_ -ne '' }).Count
    $reply = "On it. Your message has $words words and this workspace holds $fc files. "
    if ($Context -ne '') {
        $reply += "I pulled the @file context you attached and grounded the plan in it. "
    } else {
        $reply += "Tip: attach a file with @name plus Tab to ground me in real code. "
    }
    $reply += "Plan: first reproduce or locate, then change the smallest surface, then verify with the repo self-check. "
    $reply += "Say 'run' with a !command and I will ask permission before touching anything."
    return $reply
}




function Start-AgentTurn {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    foreach ($ln in (Format-UserLines -Text $Text)) { Add-TranscriptLines -Lines $ln }
    $Script:Messages += @{ role = 'user'; text = $Text }
    if ($Text -match '(?i)\b(delete|remove|rm\s|format|drop|destroy)\b') {
        $decision = Request-Permission -Action ("Agent turn: $Text")
        if ($decision -eq 'Deny') {
            $msg = 'Understood, skipped. Nothing was touched.'
            Add-InfoLine -Text $msg -Kind 'warn'
            $Script:Messages += @{ role = 'agent'; text = $msg }
            return
        }
    }
    $context = Resolve-FileContext -Text $Text
    if ($context -ne '') {
        $Script:Messages += @{ role = 'tool'; title = 'file context'; text = $context }
        foreach ($ln in (Format-ToolLines -Title 'file context' -Text $context)) { Add-TranscriptLines -Lines $ln }
    }
    Start-ThinkWork -Text $Text -Context $context
}

function Invoke-ShellSync {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Command, [Parameter(Mandatory)][string]$Raw)
    foreach ($ln in (Format-UserLines -Text $Raw)) { Add-TranscriptLines -Lines $ln }
    $Script:Messages += @{ role = 'user'; text = $Raw }
    $decision = Request-Permission -Action ("Run: $Command")
    if ($decision -eq 'Deny') {
        Add-InfoLine -Text 'Skipped by user.' -Kind 'warn'
        return
    }
    $out = ''
    try {
        # Local-command-runner exception (see IstarFormat/AGENTS.md): runs the user-confirmed local command typed in the TUI (Request-Permission above; no remote download).
        $out = (Invoke-Expression $Command 2>&1 | Out-String).Trim()
    } catch {
        $out = 'ERROR: ' + $_.Exception.Message
    }
    if ([string]::IsNullOrWhiteSpace($out)) { $out = '(no output)' }
    $Script:Messages += @{ role = 'tool'; title = 'bash'; text = $out }
    foreach ($ln in (Format-ToolLines -Title 'bash' -Text $out)) { Add-TranscriptLines -Lines $ln }
    Add-TranscriptLines -Lines ''
}

# ============================================================================
# 9. SLASH COMMANDS + SESSIONS + THEMES
# ============================================================================
function Save-Session {
    [CmdletBinding()] param()
    if ($NoPersist) { return $null }
    try {
        if (-not (Test-Path -LiteralPath $Script:DataDir)) {
            New-Item -ItemType Directory -Path $Script:DataDir -Force | Out-Null
        }
        $file = Join-Path $Script:DataDir ('session-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.json')
        [PSCustomObject]@{
            saved    = (Get-Date).ToString('o')
            model    = $Script:Model
            theme    = $Script:Theme
            messages = @($Script:Messages)
        } | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $file -Encoding UTF8
        return $file
    } catch {
        Write-Debug ("Session save failed: " + $_.Exception.Message)
        return $null
    }
}

function Save-Config {
    [CmdletBinding()] param()
    if ($NoPersist) { return }
    try {
        if (-not (Test-Path -LiteralPath $Script:DataDir)) {
            New-Item -ItemType Directory -Path $Script:DataDir -Force | Out-Null
        }
        [PSCustomObject]@{ theme = $Script:Theme; model = $Script:Model } |
            ConvertTo-Json | Set-Content -LiteralPath $Script:ConfigFile -Encoding UTF8
    } catch {
        Write-Debug ("Config save failed: " + $_.Exception.Message)
    }
    Set-IstarEcosystemTheme -ThemeKey $Script:Theme
}

function Import-Config {
    [CmdletBinding()] param()
    if ($NoPersist) { return }
    if (-not (Test-Path -LiteralPath $Script:ConfigFile)) { return }
    try {
        $json = Get-Content -LiteralPath $Script:ConfigFile -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($null -ne $json.theme -and $Script:ThemeSets.Keys -contains $json.theme) {
            Set-Theme -Name ([string]$json.theme)
        }
        if ($null -ne $json.model -and $Script:Models -contains $json.model) {
            $Script:Model = [string]$json.model
        }
    } catch {
        Write-Debug ("Config load failed: " + $_.Exception.Message)
    }
    # Ecosystem file wins: a theme picked in any sibling tool applies here.
    $ecoTheme = Get-IstarEcosystemTheme
    if ($ecoTheme -and ($Script:ThemeSets.Keys -contains $ecoTheme)) {
        Set-Theme -Name $ecoTheme
    }
}

function Set-Theme {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Name)
    if (-not ($Script:ThemeSets.Keys -contains $Name)) { return }
    $Script:Theme = $Name
    foreach ($k in $Script:ThemeSets[$Name].Keys) {
        if ($k -eq 'Display') { continue }
        $Script:Palette[$k] = $Script:ThemeSets[$Name][$k]
    }
}

function Resolve-EcosystemThemeKey {
    <#.SYNOPSIS Maps any known theme name (legacy or canonical) to a ThemeSets key.#>
    [CmdletBinding()] param([string]$Name)
    if ([string]::IsNullOrWhiteSpace($Name)) { return '' }
    $key = $Name.Trim()
    if ($Script:ThemeSets.Keys -contains $key) { return $key }
    if ($Script:EcosystemAliases.Keys -contains $key) { return $Script:EcosystemAliases[$key] }
    return ''
}

function Get-IstarEcosystemTheme {
    <#.SYNOPSIS Reads the shared theme key from $HOME/.istar/ecosystem.json.#>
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
    <#.SYNOPSIS Publishes the active theme to $HOME/.istar/ecosystem.json.#>
    [CmdletBinding()] param([Parameter(Mandatory)][string]$ThemeKey)
    if ($NoPersist) { return }
    # Legacy Agent names publish their canonical equivalent (Sec 14.1).
    $legacyMap = @{ 'opencode' = 'MidnightCyber'; 'light' = 'MonoSlate'; 'mono' = 'MonoSlate' }
    if ($legacyMap.Keys -contains $ThemeKey) { $canonical = $legacyMap[$ThemeKey] }
    else { $canonical = Resolve-EcosystemThemeKey -Name $ThemeKey }
    if (-not $canonical) { return }
    try {
        if (-not (Test-Path -LiteralPath $Script:IstarEcosystemDir)) {
            New-Item -ItemType Directory -Path $Script:IstarEcosystemDir -Force | Out-Null
        }
        [PSCustomObject]@{
            SelectedTheme = $canonical
            UpdatedBy     = 'Agent-Tui'
            UpdatedAt     = (Get-Date).ToString('o')
        } | ConvertTo-Json -Depth 5 |
            Set-Content -LiteralPath $Script:IstarEcosystemFile -Encoding UTF8
    } catch {
        Write-Debug "Ecosystem theme save failed: $($_.Exception.Message)"
    }
}

function Show-SessionPicker {
    [CmdletBinding()] param()
    $files = @(Get-ChildItem -LiteralPath $Script:DataDir -Filter 'session-*.json' -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 10)
    if ($files.Count -eq 0) {
        Add-InfoLine -Text 'No saved sessions.' -Kind 'warn'
        return
    }
    $opts = @($files | ForEach-Object { $_.BaseName }) + @('(Back)')
    $sel = Show-OverlayMenu -Title 'Sessions' -Options $opts -DefaultIndex 0 -Footer "$($files.Count) saved · enter select · esc cancel"
    if ($sel -lt 0 -or $sel -ge $files.Count) { return }
    try {
        $data = Get-Content -LiteralPath $files[$sel].FullName -Raw -Encoding UTF8 | ConvertFrom-Json
        $Script:Messages = @($data.messages)
        if ($null -ne $data.model) { $Script:Model = [string]$data.model }
        $Script:Transcript = @()
        foreach ($m in $Script:Messages) {
            $role = [string]$m.role
            if ($role -eq 'user') {
                foreach ($ln in (Format-UserLines -Text ([string]$m.text))) { Add-TranscriptLines -Lines $ln }
            } elseif ($role -eq 'tool') {
                foreach ($ln in (Format-ToolLines -Title ([string]$m.title) -Text ([string]$m.text))) { Add-TranscriptLines -Lines $ln }
            } else {
                foreach ($ln in (Format-AgentLines -Text ([string]$m.text) -Meta ([string]$m.meta))) { Add-TranscriptLines -Lines $ln }
            }
        }
        Add-InfoLine -Text ("Resumed " + $files[$sel].BaseName) -Kind 'ok'
    } catch {
        Add-InfoLine -Text ("Cannot load session: " + $_.Exception.Message) -Kind 'err'
    }
}

function Invoke-SlashCommand {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    $parts = $Text -split '\s+', 2
    switch ($parts[0].ToLower()) {
        '/help' {
            $m = Get-ContentMetrics
            Add-TranscriptLines -Lines ($m.Pad + (Style-Text -Text '│ Commands' -Fg $Script:OpencodeHex.AccentBar -Fallback 'Blue'))
            foreach ($l in @('/help this panel', '/models switch model', '/themes switch theme', '/sessions list & resume', '/compact summarize context', '/clear clear screen', '/new new session (saves)', '/exit quit (saves)', '!cmd run shell (asks permission)', '@file attach file context + Tab')) {
                Add-TranscriptLines -Lines ($m.Pad + '  ' + (Style-Text -Text $l -Fg $Script:OpencodeHex.Muted -Fallback 'DarkGray'))
            }
            return 'continue'
        }
        '/models' {
            $opts = @($Script:Models | ForEach-Object { if ($_ -eq $Script:Model) { $_ + '  (active)' } else { $_ } })
            $sel = Show-OverlayMenu -Title 'Select model' -Options $opts -DefaultIndex 0 -Footer 'enter select · esc cancel'
            if ($sel -ge 0) {
                $Script:Model = $Script:Models[$sel]
                Save-Config
                Add-InfoLine -Text ("Model: " + $Script:Model) -Kind 'ok'
            }
            return 'continue'
        }
        '/themes' {
            $keys = @($Script:ThemeSets.Keys)
            $opts = @($keys | ForEach-Object { $Script:ThemeSets[$_]['Display'] })
            $sel = Show-OverlayMenu -Title 'Select theme' -Options $opts -DefaultIndex 0 -Footer 'enter select · esc cancel'
            if ($sel -ge 0) {
                Set-Theme -Name $keys[$sel]
                Save-Config
                Add-InfoLine -Text ("Theme: " + $Script:ThemeSets[$keys[$sel]]['Display']) -Kind 'ok'
            }
            return 'continue'
        }
        '/sessions' { Show-SessionPicker; return 'continue' }
        '/compact' {
            $n = $Script:Messages.Count
            $Script:Messages = @(@{ role = 'agent'; text = "(compacted $n messages into working summary)" })
            $Script:Transcript = @()
            foreach ($ln in (Format-AgentLines -Text "(compacted $n messages into working summary)" -Meta '')) { Add-TranscriptLines -Lines $ln }
            Add-InfoLine -Text "Compacted $n messages." -Kind 'ok'
            return 'continue'
        }
        '/clear'   { $Script:Transcript = @(); $Script:Dirty = $true; return 'continue' }
        '/new'     {
            $f = Save-Session
            $Script:Messages = @()
            $Script:Transcript = @()
            Seed-EmptyTranscript
            if ($f) { Add-InfoLine -Text ("Saved " + (Split-Path -Leaf $f)) -Kind 'info' }
            return 'continue'
        }
        { $_ -in '/exit', '/quit', '/q' } { return 'exit' }
        default {
            Add-InfoLine -Text ("Unknown command: " + $parts[0] + "  (/help)") -Kind 'warn'
            return 'continue'
        }
    }
}

# ============================================================================
# 10. APP LOOP (Elm tick: poll keys + work slices + diff render)
# ============================================================================
function Submit-CurrentLine {
    [CmdletBinding()] param()
    $line = $Script:Input.Buf
    $Script:Input.Buf = ''
    $Script:Input.Cur = 0
    $Script:Input.HistIdx = -1
    $Script:CompleteMatches = @()
    if ([string]::IsNullOrWhiteSpace($line)) { $Script:Dirty = $true; return }
    $Script:History += $line
    if ($line.StartsWith('/')) {
        $action = Invoke-SlashCommand -Text $line
        if ($action -eq 'exit') {
            Save-Session | Out-Null
            Save-Config
            $Script:Quit = $true
        }
        return
    }
    if ($line.StartsWith('!')) {
        $cmd = $line.Substring(1).Trim()
        if ($cmd -eq '') { Add-InfoLine -Text 'Empty command.' -Kind 'warn'; return }
        Invoke-ShellSync -Command $cmd -Raw $line
        return
    }
    Start-AgentTurn -Text $line
}

function Start-App {
    [CmdletBinding()] param()
    if (-not (Test-InteractiveConsole)) {
        Write-Host '  [!] Agent-Tui needs an interactive console (like any real agent TUI).'
        Write-Host '  [!] Run it in Windows Terminal, not piped.'
        exit 2
    }
    if (-not (Test-VirtualTerminal)) {
        Write-Host '  [!] Agent-Tui fullscreen needs a VT-capable terminal (Windows Terminal).'
        exit 2
    }
    $Script:Level = Get-TerminalLevel
    Import-Config
    Enter-AltScreen
    Seed-EmptyTranscript
    $Script:Dirty = $true
    try {
        while (-not $Script:Quit) {
            Sync-ScreenSize
            $key = Read-KeyOrQueue
            if ($null -ne $key) {
                if ($null -ne $Script:Work -and $key.Key -eq 'Escape') {
                    Abort-Work
                } else {
                    $action = Update-ChatInput $key
                    if ($action -eq 'quit') {
                        Save-Session | Out-Null
                        Save-Config
                        $Script:Quit = $true
                    } elseif ($action -eq 'submit') {
                        Submit-CurrentLine
                    }
                }
            }
            Update-Work
            if ($Script:Dirty) { Render-Frame }
            Start-Sleep -Milliseconds 50
        }
    } finally {
        Exit-AltScreen
        Write-ExitTranscript
    }
}

Start-App

