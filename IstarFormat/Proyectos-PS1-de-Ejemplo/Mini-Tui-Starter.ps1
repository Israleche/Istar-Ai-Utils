#Requires -Version 5.1
<#
.SYNOPSIS
    Mini TUI Starter - house-style PowerShell TUI skeleton (Istar Format).
.DESCRIPTION
    Minimal single-file starter: bootstrap, palette/box tables, status
    helpers, adaptive box panel, progress bar, Write-Question, numbered menu
    and JSON settings. Copy this file and build your tool on top of it.
    Contract: ENCYCLOPEDIA_TUI.md Sec 12-13. Full dual-mode menu, spinners
    and themes live in Istar-Pack.ps1 - copy them over only if you need them.
    Pure ASCII on purpose: every glyph is a [char]0x code (ASCII-safe,
    but house checker requires UTF-8 BOM).
.NOTES
    File Name      : Mini-Tui-Starter.ps1
    Prerequisite   : PowerShell 5.1+ (PS 7+ features used when available)
    Encoding       : pure ASCII (ASCII-safe, but house checker requires UTF-8 BOM)
.EXAMPLE
    .\Mini-Tui-Starter.ps1
    Launches the interactive demo menu.
.EXAMPLE
    "3" | .\Mini-Tui-Starter.ps1 -NoPersist
    Runs non-interactively (option 3 = Exit), skipping settings persistence.
#>

[CmdletBinding()]
param(
    [switch]$NoPersist,
    [ValidateSet('Auto', 'L1', 'L2', 'L3')][string]$Level = 'Auto'
)

# ============================================================================
# 1. BOOTSTRAP: Encoding, error preferences, version detection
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

# Global crash trap: never close the window without showing the error.
# Prints message + failing line, waits for a key, exits 1. Uses only
# built-ins so it works even if a helper is what broke.
trap {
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
# 1b. TERMINAL CAPABILITIES (VT-gated, L3 - ENCYCLOPEDIA_TUI.md Sec 16.1)
# Every helper below is a no-op where the host lacks support, so PS 5.1
# conhost and CI stay clean. Detection: $Host.UI.SupportsVirtualTerminal
# (MS about_Special_Characters) and $env:WT_SESSION (Windows Terminal).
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

function Set-TaskbarProgress {
    [CmdletBinding()] param(
        [ValidateRange(0, 100)][int]$Percent = 0,
        [ValidateSet(0, 1, 2, 3, 4)][int]$State = 1
    )
    # OSC 9;4: Windows Terminal tab ring + taskbar bar. States: 0 clear,
    # 1 normal, 2 error, 3 indeterminate, 4 warning. No-op outside WT.
    if (-not (Test-WindowsTerminal)) { return }
    Write-Host -NoNewline ([string][char]27 + "]9;4;$State;$Percent" + [string][char]7)
}

function Clear-TaskbarProgress {
    [CmdletBinding()] param()
    Set-TaskbarProgress -State 0 -Percent 0
}

$Script:BoxAscii = @{
    TopLeft = '+'; TopRight = '+'; BotLeft = '+'; BotRight = '+'
    H = '-'; V = '|'; CrossL = '+'; CrossR = '+'
    # The L1 fallback replaces $Script:Box wholesale (:763), so every key the
    # Unicode box uses must exist here: a missing Bullet dropped the
    # selected-row marker entirely on ASCII-only terminals.
    Bullet = '>'
}

function Get-TerminalLevel {
    [CmdletBinding()] param()
    if ($script:Level -ne 'Auto') { return $script:Level }
    if (Test-WindowsTerminal) { return 'L3' }
    if (Test-VirtualTerminal) { return 'L2' }
    return 'L1'
}

# ============================================================================
# 2. METADATA & PATHS (config lives in $HOME, never next to the script)
# ============================================================================
$Script:AppName      = 'Mini Tool'
$Script:AppVersion   = '0.1.0'
# NOTE: no $Script:Level init here - the -Level param default ('Auto') is the
# storage until Start-App resolves it. Initializing would clobber -Level L1.
$Script:AppDir       = Join-Path $HOME '.mini-tool'
$Script:SettingsFile = Join-Path $Script:AppDir 'settings.json'

# ============================================================================
# 3. SETTINGS MANAGEMENT (JSON persistence)
# ============================================================================
$Script:Settings = [ordered]@{
    UserName = ''
    LastRun  = $null
}

function Import-Settings {
    [CmdletBinding()] param()
    if ($NoPersist) { return }
    if (-not (Test-Path -LiteralPath $Script:SettingsFile)) { return }
    try {
        $json = Get-Content -LiteralPath $Script:SettingsFile -Raw -Encoding UTF8 |
            ConvertFrom-Json
        if ($null -ne $json.UserName) { $Script:Settings.UserName = [string]$json.UserName }
        if ($null -ne $json.LastRun)  { $Script:Settings.LastRun  = [string]$json.LastRun }
    } catch {
        Write-Debug "Settings load failed: $($_.Exception.Message)"
    }
    # Istar ecosystem (follow mode): a theme picked in any sibling tool
    # recolors this starter on next launch. See ENCYCLOPEDIA_TUI.md Sec 14.1.
    Update-PaletteFromEcosystem
}

function Export-Settings {
    [CmdletBinding()] param()
    if ($NoPersist) { return }
    try {
        $parent = Split-Path -Parent $Script:SettingsFile
        if ($parent -and -not (Test-Path -LiteralPath $parent)) {
            New-Item -ItemType Directory -Path $parent -Force | Out-Null
        }
        [PSCustomObject]@{
            UserName = $Script:Settings.UserName
            LastRun  = $Script:Settings.LastRun
        } | ConvertTo-Json -Depth 5 |
            Set-Content -LiteralPath $Script:SettingsFile -Encoding UTF8
    } catch {
        Write-Debug "Settings save failed: $($_.Exception.Message)"
    }
}

# ============================================================================
# 4. COLOR PALETTE & BOX-DRAWING GLYPHS (codes, not literals - Sec 12)
# ============================================================================
$Script:Palette = @{
    Primary = 'White'
    Muted   = 'DarkGray'
    Accent  = 'Cyan'
    Success = 'Green'
    Warning = 'Yellow'
    Danger  = 'Red'
    Info    = 'Cyan'
    Prompt  = 'White'
}

$Script:Box = @{
    TopLeft  = [string][char]0x256D   # curved (
    TopRight = [string][char]0x256E   # curved )
    BotLeft  = [string][char]0x2570   # curved (
    BotRight = [string][char]0x256F   # curved )
    H        = [string][char]0x2500   # -
    V        = [string][char]0x2502   # |
    CrossL   = [string][char]0x251C   # |-
    CrossR   = [string][char]0x2524   # -|
    Bullet   = [string][char]0x25BA   # > (selected-row marker)
}

# ============================================================================
# 4b. ISTAR ECOSYSTEM THEME (follow mode — Sec 14.1)
# Shared file $HOME/.istar/ecosystem.json, canonical set = 6 Istar-Pack
# themes. This starter has no theme menu: it follows whatever theme the
# ecosystem holds. Copied verbatim from Istar-Ecosystem.ps1 (subset).
# ============================================================================
$Script:IstarEcosystemFile = Join-Path $HOME (Join-Path '.istar' 'ecosystem.json')
$Script:IstarEcosystemAccents = @{
    'GardensDream'  = 'Green'
    'MidnightCyber' = 'Cyan'
    'SakuraBloom'   = 'Magenta'
    'SolarFlare'    = 'Yellow'
    'MonoSlate'     = 'DarkGray'
    'DraculaReborn' = 'DarkCyan'
}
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

function Update-PaletteFromEcosystem {
    <#.SYNOPSIS Recolors $Script:Palette.Accent from the shared ecosystem theme.#>
    [CmdletBinding()] param()
    if ($NoPersist) { return }
    if (-not (Test-Path -LiteralPath $Script:IstarEcosystemFile)) { return }
    try {
        $json = Get-Content -LiteralPath $Script:IstarEcosystemFile -Raw -Encoding UTF8 |
            ConvertFrom-Json
        $key = ([string]$json.SelectedTheme).Trim()
        if ($Script:IstarEcosystemAliases.Keys -contains $key) { $key = $Script:IstarEcosystemAliases[$key] }
        if ($Script:IstarEcosystemAccents.Keys -contains $key) {
            $Script:Palette.Accent = $Script:IstarEcosystemAccents[$key]
        }
    } catch {
        Write-Debug "Ecosystem theme load failed: $($_.Exception.Message)"
    }
}

# ============================================================================
# 5. UI HELPERS: Inline status markers (L1 brackets - Sec 13)
# ============================================================================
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

function Write-Question {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    Write-Host ("  [?] $Text") -ForegroundColor $Script:Palette.Warning
}

# ============================================================================
# 6. BOX RENDERING: Curved borders with adaptive width
# ============================================================================
$Script:BoxWidth = 62

function Update-BoxWidth {
    [CmdletBinding()] param()
    $width = 62
    try {
        $cw = $Host.UI.RawUI.WindowSize.Width
        if ($cw -gt 40 -and $cw -lt 200) { $width = [Math]::Min(80, $cw - 4) }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    if ($width -lt 50) { $width = 50 }
    $Script:BoxWidth = $width
}

function Write-BoxTop {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Title)
    Update-BoxWidth
    $inner = $Script:BoxWidth - 2
    $label = " $Title "
    if ($label.Length -gt $inner) { $label = $label.Substring(0, $inner) }
    $fill  = $inner - $label.Length
    $left  = [Math]::Floor($fill / 2)
    $right = $fill - $left
    $bar   = $Script:Box.TopLeft + ($Script:Box.H * $left) + $label + ($Script:Box.H * $right) + $Script:Box.TopRight
    Write-Host $bar -ForegroundColor $Script:Palette.Accent
}

function Write-BoxLine {
    [CmdletBinding()] param([string]$Text = '')
    $inner = $Script:BoxWidth - 2
    $line  = ' ' + [string]$Text
    if ($line.Length -gt $inner) { $line = $line.Substring(0, $inner) }
    Write-Host ($Script:Box.V + $line.PadRight($inner) + $Script:Box.V) -ForegroundColor $Script:Palette.Primary
}

function Write-BoxSeparator {
    [CmdletBinding()] param()
    $inner = $Script:BoxWidth - 2
    Write-Host ($Script:Box.CrossL + ($Script:Box.H * $inner) + $Script:Box.CrossR) -ForegroundColor $Script:Palette.Muted
}

function Write-BoxBottom {
    [CmdletBinding()] param()
    $inner = $Script:BoxWidth - 2
    Write-Host ($Script:Box.BotLeft + ($Script:Box.H * $inner) + $Script:Box.BotRight) -ForegroundColor $Script:Palette.Accent
}

# ============================================================================
# 7. PROGRESS BAR (Blocks/Arrow shipped - Sec 2.4)
# ============================================================================
function Write-ProgressBar {
    [CmdletBinding()] param(
        [Parameter(Mandatory)][int]$Percent,
        [ValidateSet('Blocks', 'Arrow')][string]$Style = 'Blocks',
        [int]$Width = 30,
        [string]$Label,
        [switch]$Live
    )
    if ($Percent -lt 0)   { $Percent = 0 }
    if ($Percent -gt 100) { $Percent = 100 }
    $filled = [int][Math]::Floor(($Percent / 100) * $Width)
    $empty  = $Width - $filled
    $eff = $Style
    if ($Script:Level -eq 'L1' -and $eff -ne 'Arrow') { $eff = 'Arrow' }
    if ($eff -eq 'Arrow') {
        if ($filled -gt 0) { $bar = ('=' * ($filled - 1)) + '>' + ('.' * $empty) }
        else               { $bar = '.' * $Width }
    } else {
        $bar = ([string][char]0x2588 * $filled) + ([string][char]0x2591 * $empty)
    }
    $pctStr   = ('{0,3}%' -f $Percent)
    $labelStr = if ($Label) { "  $Label" } else { '' }
    $text = "  [$bar] $pctStr$labelStr"
    if ($Live) {
        # Live rewrite: carriage return + pad to full width erases the
        # previous frame in place (L1-safe, no ANSI, no scroll). Caller
        # releases the line with Write-Host '' when done.
        $consoleW = 80
        try { $consoleW = $Host.UI.RawUI.WindowSize.Width } catch { Write-Verbose 'Host sin RawUI: usar el valor por defecto.' }
        $frame = $text
        if ($frame.Length -lt ($consoleW - 1)) { $frame = $frame.PadRight($consoleW - 1) }
        Write-Host -NoNewline ("`r" + $frame) -ForegroundColor $Script:Palette.Accent
    } else {
        Write-Host $text -ForegroundColor $Script:Palette.Accent
    }
}

# ============================================================================
# 7b. SPINNER (indeterminate, repaint-in-place - ported from Istar-Pack §8)
# Braille auto-degrades to Classic on L1. CursorTop guarded: headless/CI
# must not die (canonical omits the guard: interactive-only scripts).
# ============================================================================
function New-Spinner {
    [CmdletBinding()] param(
        [string]$Label = 'Working',
        [ValidateSet('Braille', 'Block', 'Classic', 'Geometric')][string]$Style = 'Braille'
    )
    if ($Script:Level -eq 'L1' -and $Style -eq 'Braille') { $Style = 'Classic' }
    $frames = switch ($Style) {
        'Braille'   { @(([char]0x280B), ([char]0x2819), ([char]0x2839), ([char]0x2838), ([char]0x283C), ([char]0x2834)) }
        'Block'     { @(([char]0x2596), ([char]0x2598), ([char]0x259D), ([char]0x2592)) }
        'Classic'   { @('|', '/', '-', '\') }
        'Geometric' { @(([char]0x25E4), ([char]0x25E5), ([char]0x25E2), ([char]0x25E3)) }
    }
    $top = 0
    try { $top = [Console]::CursorTop } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
    return [PSCustomObject]@{ Frames = $frames; Index = 0; Label = $Label; Top = $top }
}

function Update-Spinner {
    [CmdletBinding()] param([Parameter(Mandatory)]$Spinner)
    $frame = $Spinner.Frames[$Spinner.Index]
    $Spinner.Index = ($Spinner.Index + 1) % $Spinner.Frames.Count
    try { [Console]::SetCursorPosition(0, $Spinner.Top) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
    $line = "  $frame $($Spinner.Label)...   "
    Write-Host -NoNewline $line -ForegroundColor $Script:Palette.Accent
}

function Complete-Spinner {
    [CmdletBinding()] param(
        [Parameter(Mandatory)]$Spinner,
        [string]$FinalMessage,
        [switch]$Success
    )
    $clearW = 80
    try { $clearW = $Host.UI.RawUI.WindowSize.Width } catch { Write-Verbose 'Host sin RawUI: usar el valor por defecto.' }
    if ($clearW -lt 40) { $clearW = 80 }
    try { [Console]::SetCursorPosition(0, $Spinner.Top) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
    Write-Host -NoNewline (' ' * $clearW)
    try { [Console]::SetCursorPosition(0, $Spinner.Top) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
    if ($FinalMessage) {
        if ($Success) { Write-Host ("  [+] $FinalMessage") -ForegroundColor $Script:Palette.Success }
        else          { Write-Host ("  [-] $FinalMessage") -ForegroundColor $Script:Palette.Danger }
    } else {
        Write-Host ''
    }
}

# ============================================================================
# 8. MENU (dual-mode: arrow-key navigation when interactive, numbered
# fallback otherwise - ported from Istar-Pack.ps1 Read-MenuSelection)
# ============================================================================
function Read-AnyKey {
    [CmdletBinding()] param([string]$Prompt = 'Press any key to continue...')
    Write-Host -NoNewline "  $Prompt " -ForegroundColor $Script:Palette.Muted
    try {
        $null = [Console]::ReadKey($true)
        Write-Host ''
    } catch {
        $null = Read-Host
    }
}

function Test-InteractiveConsole {
    [CmdletBinding()] param()
    try {
        $null = [Console]::KeyAvailable
        return $true
    } catch {
        return $false
    }
}

function Read-MenuSelection {
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Title,
        [Parameter(Mandatory)][string[]]$Options,
        [int]$DefaultIndex = 0,
        [string]$Footer
    )
    $selected = if ($DefaultIndex -ge 0 -and $DefaultIndex -lt $Options.Count) { $DefaultIndex } else { 0 }

    if (-not (Test-InteractiveConsole)) {
        Write-Banner
        Write-BoxTop -Title $Title
        for ($i = 0; $i -lt $Options.Count; $i++) {
            Write-BoxLine ("[{0}] {1}" -f ($i + 1), $Options[$i])
        }
        if ($Footer) { Write-BoxSeparator; Write-BoxLine $Footer }
        Write-BoxBottom
        while ($true) {
            Write-Host -NoNewline '  Select an option: ' -ForegroundColor $Script:Palette.Prompt
            $c = (Read-Host).Trim()
            if ($c -match '^\d+$') {
                $n = [int]$c
                if ($n -ge 1 -and $n -le $Options.Count) { return ($n - 1) }
            }
            Write-Warn 'Invalid option.'
        }
    }

    # Interactive: arrow-key navigation with in-place repaint.
    # The banner + box top/bottom are drawn ONCE; only the option rows are
    # repainted on each key press (using SetCursorPosition). This eliminates
    # the flicker / scroll-flood caused by Clear-Host + full redraw.
    Update-BoxWidth
    Write-Banner
    Write-BoxTop -Title $Title
    # Capture the cursor row of the FIRST option line so we can jump back to it.
    $menuTop = [Console]::CursorTop
    # Scroll compensation: every skeleton newline printed while the cursor
    # sits on the last buffer row scrolls the screen up, so absolute rows
    # captured here go stale (short windows: empty placeholders, missing
    # separator). Newlines after this capture: placeholders(n) + separator
    # + footer placeholder + bottom + hint. Shift menuTop back by the
    # scrolls so repaints hit the real rows. See ENCYCLOPEDIA_TUI.md Sec 15.
    try {
        $bufH = [Console]::BufferHeight
        $scrolls = ($menuTop + $Options.Count + 4) - ($bufH - 1)
        if ($scrolls -gt 0) { $menuTop = [Math]::Max(0, $menuTop - $scrolls) }
    } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    for ($i = 0; $i -lt $Options.Count; $i++) { Write-BoxLine '' }   # placeholders
    if ($Footer) {
        Write-BoxSeparator
        Write-BoxLine ''
    }
    Write-BoxBottom
    # NOTE: $footerRow is assigned AFTER the hint print below, not here: any
    # newline between capture and paint (including the hint) scrolls short
    # windows and stales the target row.

    # Starter geometry (no indent): EVERY row is exactly $Script:BoxWidth
    # chars as V + <inner> + V. Repaints MUST reuse this shape - row math
    # copied from another geometry (e.g. the indented canonical one) is
    # what overflows the panel. See ENCYCLOPEDIA_TUI.md Sec 15.
    $inner = $Script:BoxWidth - 2

    $drawOption = {
        param($index, $isSelected)
        $row = $menuTop + $index
        try { [Console]::SetCursorPosition(0, $row) } catch { return }
        $opt  = $Options[$index]
        $marker = if ($isSelected) { $Script:Box.Bullet } else { ' ' }
        $text = " $marker  $opt"
        if ($text.Length -gt $inner) { $text = $text.Substring(0, $inner) }
        $text = $text.PadRight($inner)
        $v = $Script:Box.V
        if ($isSelected) {
            Write-Host -NoNewline ($v) -ForegroundColor $Script:Palette.Muted
            Write-Host -NoNewline $text -ForegroundColor $Script:Palette.Accent
            Write-Host -NoNewline ($v) -ForegroundColor $Script:Palette.Muted
        } else {
            Write-Host -NoNewline ($v) -ForegroundColor $Script:Palette.Muted
            Write-Host -NoNewline $text -ForegroundColor $Script:Palette.Primary
            Write-Host -NoNewline ($v) -ForegroundColor $Script:Palette.Muted
        }
    }

    $drawFooter = {
        if ($Footer) {
            try { [Console]::SetCursorPosition(0, $footerRow - 1) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
            $t = $Footer
            if ($t.Length -gt ($inner - 2)) { $t = $t.Substring(0, $inner - 2) }
            $decoLen  = $inner - $t.Length - 2
            $sideLen  = [int][Math]::Floor($decoLen / 2)
            $rightLen = $decoLen - $sideLen
            $core = ($Script:Box.H * $sideLen) + ' ' + $t + ' ' + ($Script:Box.H * $rightLen)
            if ($core.Length -gt $inner) { $core = $core.Substring(0, $inner) }
            else { $core = $core.PadRight($inner) }
            Write-Host -NoNewline ($Script:Box.V + $core + $Script:Box.V) -ForegroundColor $Script:Palette.Accent
        }
    }

    Write-Host "  Use up/down arrows to navigate, ENTER to select, ESC to cancel" -ForegroundColor $Script:Palette.Muted
    $hintRow = [Console]::CursorTop - 1
    # Bottom row = cursor - 2 (hint sits between). Fresh capture: paints below
    # emit no newlines, so this target cannot go stale.
    $footerRow = [Console]::CursorTop - 2

    # Initial paint of all options, then footer
    for ($i = 0; $i -lt $Options.Count; $i++) {
        & $drawOption $i ($i -eq $selected)
    }
    & $drawFooter

    # Position cursor somewhere harmless so it doesn't blink on an option
    try { [Console]::SetCursorPosition(0, $hintRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }

    while ($true) {
        $key = [Console]::ReadKey($true)
        $oldSelected = $selected
        switch ($key.Key) {
            'UpArrow'   { $selected = ($selected - 1 + $Options.Count) % $Options.Count }
            'DownArrow' { $selected = ($selected + 1) % $Options.Count }
            'Home'      { $selected = 0 }
            'End'       { $selected = $Options.Count - 1 }
            'Enter'     {
                # Move cursor below the menu before returning so subsequent
                # output starts on a fresh line.
                try { [Console]::SetCursorPosition(0, $hintRow + 1) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                Write-Host ''
                return $selected
            }
            'Escape'    {
                try { [Console]::SetCursorPosition(0, $hintRow + 1) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                Write-Host ''
                return -1
            }
            default {
                $dk = $key.KeyChar
                if ($dk -match '^\d$') {
                    $n = [int]$dk.ToString()
                    if ($n -ge 1 -and $n -le $Options.Count) {
                        try { [Console]::SetCursorPosition(0, $hintRow + 1) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
                        Write-Host ''
                        return ($n - 1)
                    }
                }
            }
        }
        # Only repaint the two rows that changed (old and new selected)
        if ($selected -ne $oldSelected) {
            & $drawOption $oldSelected $false
            & $drawOption $selected   $true
            try { [Console]::SetCursorPosition(0, $hintRow) } catch { Write-Verbose 'Sin cursor: salida redirigida.' }
        }
    }
}

# ============================================================================
# 8b. PERMISSIONS + DIFF (absorbed from opencode + Claude Code - Sec 17)
# Three outcomes like both TUIs: Allow once (default, least privilege) /
# Allow for session (memory-only, never persisted) / Deny. Read-only
# checks (Test-*) never ask; only actions (Invoke-*/Install-*/Write-*) gate.
# ============================================================================
$Script:SessionAllowed = @()

function Request-Permission {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Action)
    if ($Script:SessionAllowed -contains $Action) { return 'Always' }
    # Canonical sub-picker: an arrow-navigated menu (like theme/settings
    # pickers), not a custom Read-Host loop. Clears via its own banner.
    $sel = Read-MenuSelection -Title 'Permission required' -Options @(
        'Allow once (default)',
        'Allow for session',
        'Deny'
    ) -DefaultIndex 0 -Footer "Action: $Action"
    if ($sel -eq 1) { $Script:SessionAllowed += $Action; return 'Always' }
    if ($sel -eq 2 -or $sel -eq -1) { return 'Deny' }  # Esc = deny
    return 'Once'
}

function Write-DiffLine {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Line)
    $color = $Script:Palette.Muted
    if ($Line.StartsWith('+') -and -not $Line.StartsWith('+++')) {
        $color = $Script:Palette.Success
    } elseif ($Line.StartsWith('-') -and -not $Line.StartsWith('---')) {
        $color = $Script:Palette.Danger
    } elseif ($Line.StartsWith('@@')) {
        $color = $Script:Palette.Info
    }
    Write-Host ("  $Line") -ForegroundColor $color
}

function Show-SettingsDiff {
    [CmdletBinding()] param()
    $defaults = [ordered]@{ UserName = ''; LastRun = $null }
    Write-BoxTop -Title 'Settings diff (defaults vs current)'
    foreach ($key in $defaults.Keys) {
        $old = [string]$defaults[$key]
        $new = [string]$Script:Settings[$key]
        if ($old -ne $new) {
            Write-DiffLine "- $key = '$old'"
            Write-DiffLine "+ $key = '$new'"
        } else {
            Write-DiffLine "  $key = '$new'"
        }
    }
    Write-BoxBottom
}

# ============================================================================
# 9. BANNER (Clear-Host when interactive = live-app redraw; skipped piped/CI)
# ============================================================================
function Write-FadeIn {
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string[]]$Lines,
        [int]$DelayMs = 40,
        [string]$Color = 'Cyan'
    )
    foreach ($line in $Lines) {
        Write-Host $line -ForegroundColor $Color
        if ($DelayMs -gt 0) { Start-Sleep -Milliseconds $DelayMs }
    }
}

function Write-Banner {
    [CmdletBinding()] param()
    # Live-app feel (like Istar-Pack.ps1): every menu entry redraws from a
    # clean screen instead of scrolling. Skipped when piped/CI (no console),
    # so non-interactive runs keep working.
    if (Test-InteractiveConsole) {
        try { Clear-Host } catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
    }
    Write-Host ''
    # 6-line ANSI Shadow art (ABECEDARIO_ASCII.txt); text fallback on narrow
    # consoles. Trailing spaces are structural - see ENCYCLOPEDIA_TUI Sec 10.1.
    $wide = $true
    try { if ($Host.UI.RawUI.WindowSize.Width -lt 78) { $wide = $false } } catch { Write-Verbose 'Host sin RawUI: usar el valor por defecto.' }
    if ($wide) {
        $bannerLines = @(
            '  ███╗   ███╗ ██╗ ███╗   ██╗ ██╗     ████████╗  ██████╗   ██████╗  ██╗     '
            '  ████╗ ████║ ██║ ████╗  ██║ ██║     ╚══██╔══╝ ██╔═══██╗ ██╔═══██╗ ██║     '
            '  ██╔████╔██║ ██║ ██╔██╗ ██║ ██║        ██║    ██║   ██║ ██║   ██║ ██║     '
            '  ██║╚██╔╝██║ ██║ ██║╚██╗██║ ██║        ██║    ██║   ██║ ██║   ██║ ██║     '
            '  ██║ ╚═╝ ██║ ██║ ██║ ╚████║ ██║        ██║    ╚██████╔╝ ╚██████╔╝ ███████╗'
            '  ╚═╝     ╚═╝ ╚═╝ ╚═╝  ╚═══╝ ╚═╝        ╚═╝     ╚═════╝   ╚═════╝  ╚══════╝'
        )
        $delay = 0
        if (Test-InteractiveConsole) { $delay = 25 }
        Write-FadeIn -Lines $bannerLines -DelayMs $delay -Color $Script:Palette.Accent
    } else {
        Write-Host ("  " + $Script:AppName.ToUpper()) -ForegroundColor $Script:Palette.Accent
    }
    Write-Host ("  v$($Script:AppVersion)") -ForegroundColor $Script:Palette.Muted
    Write-Host ''
}

# ============================================================================
# 10. DEMO FLOW + ENTRY POINT
# ============================================================================
function Invoke-DemoProgress {
    [CmdletBinding()] param()
    Write-Step 'Running demo task...'
    Hide-Cursor
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    try {
        # Phase 1: indeterminate work (spinner with live step label).
        $spin = New-Spinner -Label 'Preparing demo task'
        try {
            for ($i = 0; $i -lt 8; $i++) { Update-Spinner $spin; Start-Sleep -Milliseconds 120 }
        } finally {
            Complete-Spinner $spin -FinalMessage 'Prepared.' -Success
        }
        # Phase 2: determinate work (live bar + elapsed + taskbar).
        for ($p = 0; $p -le 100; $p += 20) {
            $elapsed = '{0:N1}s' -f $sw.Elapsed.TotalSeconds
            Write-ProgressBar -Percent $p -Style Blocks -Live -Label "Demo task  $elapsed"
            Set-TaskbarProgress -Percent $p
            Start-Sleep -Milliseconds 250
        }
    } finally {
        $sw.Stop()
        Show-Cursor
        Clear-TaskbarProgress
    }
    Write-Host ''
    $total = '{0:N1}s' -f $sw.Elapsed.TotalSeconds
    Write-Ok "Done: 6 steps, $total, 0 errors."
}

function Show-MainMenu {
    [CmdletBinding()] param()
    $options = @('Say hello', 'Run demo progress', 'Show settings diff', 'Exit')
    while ($true) {
        # The menu draws the banner itself (both modes) - don't draw it here.
        $sel = Read-MenuSelection -Title "$($Script:AppName) v$($Script:AppVersion)" -Options $options -Footer 'Arrows navigate - ENTER selects - ESC exits'
        if ($sel -eq -1) { $sel = 3 }
        switch ($sel) {
            0 {
                $name = $Script:Settings.UserName
                if (-not $name) { $name = 'Istar' }
                Write-Banner
                Write-BoxTop -Title 'Hello'
                Write-BoxLine ("Hello, $name. This panel is Write-BoxTop/Line/Bottom.")
                Write-BoxBottom
                Read-AnyKey 'Press any key to return to the menu...'
            }
            1 {
                $decision = Request-Permission -Action 'Run demo progress'
                if ($decision -eq 'Deny') { Write-Warn 'Skipped by user.' }
                else { Invoke-DemoProgress }
                Read-AnyKey 'Press any key to return to the menu...'
            }
            2 {
                Write-Banner
                Show-SettingsDiff
                Read-AnyKey 'Press any key to return to the menu...'
            }
            3 { Write-Info 'Bye.'; return }
        }
    }
}

function Start-App {
    [CmdletBinding()] param()
    Import-Settings
    $Script:Level = Get-TerminalLevel
    if ($Script:Level -eq 'L1') { $Script:Box = $Script:BoxAscii }
    try {
        Show-MainMenu
    } finally {
        $Script:Settings.LastRun = (Get-Date).ToString('o')
        Export-Settings
    }
}

Start-App
