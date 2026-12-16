#Requires -Version 5.1
<#
.SYNOPSIS
    Self-check for the Istar-Format repo (docs + examples consistency).
.DESCRIPTION
    Validates what an AI agent relies on: frontmatter on entry docs, zero
    legacy paths in strict docs, PS1 files that parse, ABECEDARIO anchors
    cited by the agent note, and contiguous ENCYCLOPEDIA_TUI/WEB sections.
    Exit code 0 = all green, 1 = at least one failure.
.NOTES
    File Name      : Test-RepoDocs.ps1
    Prerequisite   : PowerShell 5.1+
    Encoding       : ASCII-safe, but house checker requires UTF-8 BOM
.EXAMPLE
    .\Test-RepoDocs.ps1
#>

[CmdletBinding()] param()

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$HubRoot = Split-Path -Parent $RepoRoot
# Frozen skills snapshot archived (Option A, 2026-12-09): former
# IstarFormat/Skills now lives in the hub root at
# Archive/IstarFormat-Skills-frozen-2026. $SkillsFrozenRel is relative
# to this repo root (IstarFormat/); $SkillsFrozenRoot is absolute.
$SkillsFrozenRel = Join-Path '..' (Join-Path 'Archive' 'IstarFormat-Skills-frozen-2026')
$SkillsFrozenRoot = [System.IO.Path]::GetFullPath(
    (Join-Path $HubRoot (Join-Path 'Archive' 'IstarFormat-Skills-frozen-2026')))

$Script:Passed = 0
$Script:Failed = 0

function Write-Pass {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    $Script:Passed++
    Write-Host ("  [PASS] $Text") -ForegroundColor Green
}

function Write-Fail {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    $Script:Failed++
    Write-Host ("  [FAIL] $Text") -ForegroundColor Red
}

function Test-Check {
    [CmdletBinding()] param(
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][scriptblock]$Test
    )
    try {
        if (& $Test) { Write-Pass $Name } else { Write-Fail $Name }
    } catch {
        Write-Fail ("$Name (" + $_.Exception.Message + ")")
    }
}

# --- 1. Required files exist ---------------------------------------------
$required = @(
    'AGENTS.md', 'README.md', 'CHANGELOG.md', 'llms.txt',
    'Code Format Standards.md', 'ENCYCLOPEDIA_TUI.md', 'ENCYCLOPEDIA_STACK.md',
    'ENCYCLOPEDIA_WEB.md', 'Stack-Web.md', 'AUDITORIA-2026-12-03.md',
    (Join-Path 'Web' 'README.md'),
    (Join-Path 'Web' 'LOCAL-RESOURCES.md'),
    (Join-Path 'Web' 'MCP-TOOLS.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo' 'README.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\IstarCloud-Design-System' 'README.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\HTML-Presentation-Starter' 'README.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\IstarCloud-Design-System' 'index.html'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\IstarCloud-Design-System' 'styles.css'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\IstarCloud-Design-System' 'theme.js'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\IstarCloud-Design-System' 'tokens.css'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\HTML-Presentation-Starter' 'index.html'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\HTML-Presentation-Starter' 'styles.css'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\HTML-Presentation-Starter' 'slides.js'),
    (Join-Path 'Frontend' 'README.md'),
    (Join-Path 'Frontend\docs' 'WEB-DESIGN-SYSTEM.md'),
    (Join-Path 'Frontend\web\shared' 'tokens.css'),
    'ABECEDARIO_ASCII.txt', 'DESIGN_STACKS.md', 'Stack-IstarClaw.md',
    '.kilorules', '.editorconfig', '.gitattributes', '.gitignore',
    (Join-Path $SkillsFrozenRel 'README.md'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'README.md'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'Istar-Pack.ps1'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'Spicetify_Manager.ps1'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'Mini-Tui-Starter.ps1'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'Agent-Tui.ps1'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'Istar-Ecosystem.ps1')
)
foreach ($rel in $required) {
    $full = Join-Path $RepoRoot $rel
    Test-Check "exists: $rel" { Test-Path -LiteralPath $full }.GetNewClosure()
}

# --- 2. Frontmatter (first line ---) on entry docs ------------------------
$frontmatter = @(
    'README.md', 'CHANGELOG.md', 'Code Format Standards.md',
    'ENCYCLOPEDIA_TUI.md', 'ENCYCLOPEDIA_STACK.md', 'ENCYCLOPEDIA_WEB.md',
    'DESIGN_STACKS.md', 'Stack-IstarClaw.md', 'Stack-Web.md',
    (Join-Path 'Web' 'README.md'),
    (Join-Path 'Web' 'LOCAL-RESOURCES.md'),
    (Join-Path 'Web' 'MCP-TOOLS.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo' 'README.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\IstarCloud-Design-System' 'README.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo\HTML-Presentation-Starter' 'README.md'),
    (Join-Path 'Frontend' 'README.md'),
    (Join-Path $SkillsFrozenRel 'README.md'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'README.md')
)
foreach ($rel in $frontmatter) {
    $full = Join-Path $RepoRoot $rel
    Test-Check "frontmatter: $rel" {
        (Get-Content -LiteralPath $full -TotalCount 1) -eq '---'
    }.GetNewClosure()
}

# --- 3. No legacy refs in strict docs -------------------------------------
$strict = @(
    'README.md', 'ENCYCLOPEDIA_TUI.md', 'ENCYCLOPEDIA_STACK.md',
    'ENCYCLOPEDIA_WEB.md', 'Stack-Web.md',
    'DESIGN_STACKS.md', 'Stack-IstarClaw.md', 'CHANGELOG.md', 'llms.txt',
    '.kilorules',
    (Join-Path $SkillsFrozenRel 'README.md'),
    (Join-Path 'Proyectos-PS1-de-Ejemplo' 'README.md')
)
$legacyPatterns = @(
    "Istar's Format Example", 'Ejemplo_De_Formato', 'Format Example.ps1',
    'Proyectos PS1 de Ejemplo'
)
foreach ($rel in $strict) {
    $full = Join-Path $RepoRoot $rel
    Test-Check "no-legacy: $rel" {
        $hits = Select-String -LiteralPath $full -Pattern $legacyPatterns -SimpleMatch
        $null -eq $hits
    }.GetNewClosure()
}

# --- 4. Every .ps1 parses with zero errors --------------------------------
$ps1Files = Get-ChildItem -LiteralPath $RepoRoot -Filter '*.ps1' -Recurse |
    Where-Object {
        $_.FullName -notmatch '[\\/]\.git[\\/]' -and
        $_.FullName -notmatch '[\\/](node_modules|__pycache__|\.pytest_cache|\.venv)[\\/]'
    }
foreach ($f in $ps1Files) {
    $tokens = $null; $errs = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile(
        $f.FullName, [ref]$tokens, [ref]$errs)
    Test-Check ("parse: " + $f.Name) { $errs.Count -eq 0 }.GetNewClosure()
}

# --- 5. .ps1 files carry UTF-8 BOM (PS 5.1 reads BOM-less as ANSI,
# turning box art into parse errors; PS 7 parses either way, hiding it) ---
foreach ($f in $ps1Files) {
    $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
    $hasBom = ($bytes.Count -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    Test-Check ("bom: " + $f.Name) { $hasBom }.GetNewClosure()
}

# --- 6. ABECEDARIO anchors cited by the agent note ------------------------
$abc = Join-Path $RepoRoot 'ABECEDARIO_ASCII.txt'
Test-Check 'abc: UPPERCASE header' {
    $null -ne (Select-String -LiteralPath $abc -Pattern '^UPPERCASE  A - Z$')
}.GetNewClosure()
Test-Check 'abc: NUMBERS header' {
    $null -ne (Select-String -LiteralPath $abc -Pattern '^NUMBERS  0 - 9$')
}.GetNewClosure()
Test-Check 'abc: SYMBOLS header' {
    $null -ne (Select-String -LiteralPath $abc -Pattern '^SYMBOLS$')
}.GetNewClosure()

# --- 7. ENCYCLOPEDIA_TUI sections are contiguous 1..N ----------------------
$tui = Join-Path $RepoRoot 'ENCYCLOPEDIA_TUI.md'
Test-Check 'tui: sections contiguous' {
    $nums = Select-String -LiteralPath $tui -Pattern '^## Section (\d+)' |
        ForEach-Object { [int]$_.Matches[0].Groups[1].Value } | Sort-Object -Unique
    $expected = 1..($nums | Measure-Object -Maximum | Select-Object -ExpandProperty Maximum)
    (@(Compare-Object $nums $expected).Count -eq 0) -and ($nums.Count -ge 13)
}.GetNewClosure()

# --- 8. ENCYCLOPEDIA_WEB sections are contiguous 1..N --------------------
$web = Join-Path $RepoRoot 'ENCYCLOPEDIA_WEB.md'
Test-Check 'web: sections contiguous' {
    $nums = Select-String -LiteralPath $web -Pattern '^## (\d+) ' |
        ForEach-Object { [int]$_.Matches[0].Groups[1].Value } | Sort-Object -Unique
    $expected = 1..($nums | Measure-Object -Maximum | Select-Object -ExpandProperty Maximum)
    (@(Compare-Object $nums $expected).Count -eq 0) -and ($nums.Count -ge 14)
}.GetNewClosure()

# --- 9. No legacy paths in code (the .py/.cjs blind spot: the folder was
# renamed to Proyectos-PS1-de-Ejemplo and tests kept pointing at the old
# name, so every tui-testing test failed while this self-check stayed green) ---
$codeFiles = Get-ChildItem -LiteralPath $RepoRoot -Recurse -File |
    Where-Object {
        $_.Extension -in '.py', '.ps1', '.cjs', '.js', '.html', '.css', '.ts', '.tsx', '.mjs', '.psm1', '.psd1' -and
        $_.Name -ne 'Test-RepoDocs.ps1' -and
        $_.FullName -notmatch '[\\/]\.(git|omo)[\\/]' -and
        $_.FullName -notmatch '[\\/](node_modules|__pycache__|\.pytest_cache|\.venv)[\\/]'
    }
# Frozen skills snapshot lives outside this repo root since the archive;
# sweep it too so coverage is not lost.
$codeFiles += Get-ChildItem -LiteralPath $SkillsFrozenRoot -Recurse -File |
    Where-Object {
        $_.Extension -in '.py', '.ps1', '.cjs', '.js', '.html', '.css', '.ts', '.tsx', '.mjs', '.psm1', '.psd1' -and
        $_.FullName -notmatch '[\\/]\.(git|omo)[\\/]' -and
        $_.FullName -notmatch '[\\/](node_modules|__pycache__|\.pytest_cache|\.venv)[\\/]'
    }
Test-Check 'legacy-code: none' {
    $null -eq ($codeFiles | Select-String -Pattern $legacyPatterns -SimpleMatch)
}.GetNewClosure()

# --- 10. Docs carry no BOM (only .ps1 is UTF-8 with BOM, per AGENTS.md §3) --
$docFiles = Get-ChildItem -LiteralPath $RepoRoot -Recurse -File |
    Where-Object {
        $_.Extension -in '.md', '.txt', '.csv', '.json', '.html', '.css', '.js' -and
        $_.FullName -notmatch '[\\/]\.(git|omo)[\\/]' -and
        $_.FullName -notmatch '[\\/](node_modules|__pycache__|\.pytest_cache|\.venv)[\\/]'
    }
# Frozen skills snapshot lives outside this repo root since the archive;
# sweep it too so the per-file no-BOM count (and coverage) is unchanged.
$docFiles += Get-ChildItem -LiteralPath $SkillsFrozenRoot -Recurse -File |
    Where-Object {
        $_.Extension -in '.md', '.txt', '.csv', '.json', '.html', '.css', '.js' -and
        $_.FullName -notmatch '[\\/]\.(git|omo)[\\/]' -and
        $_.FullName -notmatch '[\\/](node_modules|__pycache__|\.pytest_cache|\.venv)[\\/]'
    }
foreach ($f in $docFiles) {
    $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
    $hasBom = ($bytes.Count -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    Test-Check ("no-bom: " + $f.Name) { -not $hasBom }.GetNewClosure()
}

# --- 11. Local skills carry usable SKILL.md frontmatter -------------------
$skillDirs = Get-ChildItem -LiteralPath $SkillsFrozenRoot -Directory |
    Where-Object { $_.FullName -notmatch '[\\/]\.venv([\\/]|$)' -and (Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md')) }
Test-Check 'skills: 20 indexed folders' { $skillDirs.Count -eq 20 }
foreach ($dir in $skillDirs) {
    $skillFile = Join-Path $dir.FullName 'SKILL.md'
    $head = Get-Content -LiteralPath $skillFile -TotalCount 30
    Test-Check ("skill frontmatter: " + $dir.Name) {
        ($head[0] -eq '---') -and
        ($head -match '^name:\s*\S') -and
        ($head -match '^description:')
    }.GetNewClosure()
    Test-Check ("skill name matches folder: " + $dir.Name) {
        $nameLine = $head | Select-String -Pattern '^name:\s*(.+)$' | Select-Object -First 1
        ($null -ne $nameLine) -and
        ($nameLine.Matches[0].Groups[1].Value.Trim().Trim('"', "'") -eq $dir.Name)
    }.GetNewClosure()
    Test-Check ("skill body <= 500 lines: " + $dir.Name) {
        @(Get-Content -LiteralPath $skillFile).Count -le 500
    }.GetNewClosure()
}

# --- 12. Relative Markdown links resolve locally ---------------------------
# Scope: every maintained document here (root docs, skills, Frontend and web
# indexes). External URLs, anchors and paths outside this checkout are not
# checked; upstream snapshots under Proyectos-Web-de-Ejemplo/ keep their own
# links and are excluded on purpose.
$webIndexes = @(
    (Join-Path 'Web' 'README.md'),
    (Join-Path 'Web' 'LOCAL-RESOURCES.md'),
    (Join-Path 'Web' 'MCP-TOOLS.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo' 'README.md')
)
$linkFiles = @()
foreach ($rel in $webIndexes) { $linkFiles += (Join-Path $RepoRoot $rel) }
$linkFiles += (Get-ChildItem -LiteralPath $RepoRoot -Filter '*.md' -File).FullName
$linkFiles += (Get-ChildItem -LiteralPath $SkillsFrozenRoot -Recurse -Filter 'SKILL.md' -File | Where-Object { $_.FullName -notmatch '[\\/]\.venv[\\/]' }).FullName
$linkFiles += (Get-ChildItem -LiteralPath (Join-Path $RepoRoot 'Frontend\docs') -Filter '*.md' -File).FullName
$linkFiles = $linkFiles | Sort-Object -Unique
$repoPrefix = [System.IO.Path]::GetFullPath($RepoRoot).TrimEnd('\', '/') +
    [System.IO.Path]::DirectorySeparatorChar
# Archived frozen skills live outside $repoPrefix (hub Archive/ tree);
# without this second prefix their links would be silently skipped.
$skillsPrefix = [System.IO.Path]::GetFullPath($SkillsFrozenRoot).TrimEnd('\', '/') +
    [System.IO.Path]::DirectorySeparatorChar
foreach ($indexFile in $linkFiles) {
    if ($indexFile.StartsWith($skillsPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        $rel = Join-Path $SkillsFrozenRel $indexFile.Substring($skillsPrefix.Length)
    } else {
        $rel = $indexFile.Substring($RepoRoot.Length + 1)
    }
    Test-Check "links: $rel" {
        $content = Get-Content -LiteralPath $indexFile -Raw -Encoding UTF8
        $missing = @()
        foreach ($match in [regex]::Matches($content, '\]\(([^)\s]+)\)')) {
            $target = $match.Groups[1].Value
            if ($target -match '^(#|/|[a-zA-Z][a-zA-Z0-9+.-]*:)' -or
                $target -match '^\\\\') { continue }
            $path = [System.Uri]::UnescapeDataString(($target -split '[?#]', 2)[0])
            if (-not $path) { continue }
            $full = [System.IO.Path]::GetFullPath((Join-Path (Split-Path -Parent $indexFile) $path))
            if (-not $full.StartsWith($repoPrefix, [System.StringComparison]::OrdinalIgnoreCase) -and
                -not $full.StartsWith($skillsPrefix, [System.StringComparison]::OrdinalIgnoreCase)) { continue }
            if (-not (Test-Path -LiteralPath $full)) { $missing += $target }
        }
        if ($missing.Count -gt 0) {
            throw ("missing local links: " + ($missing -join ', '))
        }
        $true
    }.GetNewClosure()
}

# --- 13. Maintained docs carry no machine-specific paths -------------------
# Scope matches section 12's spirit: reusable docs must work on any machine.
# Evidence records (Web/RESEARCH-VISUAL-*) are excluded on purpose: they
# document where an observation happened.
# Test-RepoDocs.ps1 is deliberately NOT scanned here (portableDocs are .md
# only): this script contains the pattern literals below, so scanning .ps1
# files would self-trigger. Keep it that way if .ps1 scope is ever added.
$portableDocs = @()
$portableDocs += Get-ChildItem -LiteralPath $RepoRoot -Filter '*.md' -File
$portableDocs += Get-ChildItem -LiteralPath $SkillsFrozenRoot -Recurse -Filter 'SKILL.md' -File | Where-Object { $_.FullName -notmatch '[\\/]\.venv[\\/]' }
$portableDocs += Get-ChildItem -LiteralPath (Join-Path $RepoRoot 'Frontend\docs') -Filter '*.md' -File
$portableDocs += Get-ChildItem -LiteralPath (Join-Path $RepoRoot 'Web') -Filter '*.md' -File |
    Where-Object { $_.Name -notmatch '^RESEARCH-VISUAL' -and $_.Name -ne 'Test-RepoDocs.ps1' }
# Regex (not -SimpleMatch) so both slash styles are caught: S:/..., S:\...
$machinePatterns = @('C:\\Users', 'C:/Users', '~/.claude', '~/.opencode', '/Users/', 'S:[\\/]Proyectos', 'S:[\\/]GitHub', '/mnt/s')
foreach ($f in $portableDocs) {
    Test-Check ("portable path: " + $f.Name) {
        $null -eq (Select-String -LiteralPath $f.FullName -Pattern $machinePatterns)
    }.GetNewClosure()
}

# --- 14. ABECEDARIO glyph grid is complete --------------------------------
$abcLines = Get-Content -LiteralPath $abc
$abcLabels = @()
for ($i = 0; $i -lt $abcLines.Count; $i++) {
    if ($abcLines[$i] -match '^\S:$') { $abcLabels += $i }
}
Test-Check 'abc: A-Z and 0-9 glyphs present' {
    $names = $abcLabels | ForEach-Object { $abcLines[$_].Substring(0, 1) }
    $missing = @('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'.ToCharArray() |
        Where-Object { [string]$_ -notin $names })
    $missing.Count -eq 0
}.GetNewClosure()
Test-Check 'abc: every glyph has 6 rows and visible art' {
    foreach ($start in $abcLabels) {
        if ($start + 6 -ge $abcLines.Count) { return $false }
        $rows = $abcLines[($start + 1)..($start + 6)]
        if (-not ($rows | Where-Object { $_.Trim() })) { return $false }
    }
    $true
}.GetNewClosure()

# --- 15. No empty catch blocks in .ps1 -------------------------------------
# .ps1 only: prose (.md) may mention the forbidden pattern without failing.
# This script is excluded: it contains the forbidden pattern literal below.
# Scanned on the full file content (not per line) so a multi-line
# "catch {" followed by an empty "}" is also caught. Typed catches
# (e.g. "catch [System.IO.IOException] { }") are matched too. A catch
# carrying a comment (e.g. "catch { # probe ... }") still passes: the
# pattern requires only whitespace between the braces.
# This script's own exemption is by its exact path relative to this
# repo root (same calculation as section 16 below), never by basename:
# a same-named .ps1 elsewhere must not self-exempt.
$repoRelPrefix = [System.IO.Path]::GetFullPath($RepoRoot).TrimEnd('\', '/') +
    [System.IO.Path]::DirectorySeparatorChar
$securityPs1 = $ps1Files | Where-Object {
    $_.FullName.Substring($repoRelPrefix.Length).Replace('\', '/') -ne 'Test-RepoDocs.ps1'
}
foreach ($f in $securityPs1) {
    Test-Check ("no-empty-catch: " + $f.Name) {
        $content = Get-Content -LiteralPath $f.FullName -Raw -Encoding UTF8
        $catchMatch = [regex]::Match($content, '(?s)catch(?:\s*\[[^\]]*\])*\s*\{\s*\}')
        -not $catchMatch.Success
    }.GetNewClosure()
}

# --- 16. No remote code execution in .ps1 ----------------------------------
# Lines running Invoke-Expression / iex / [scriptblock]::Create(...) fail,
# except three narrow marked categories. A marker exempts ONLY the first
# hit after it, and only when that hit is within the next 4 lines: the
# exemption is consumed by that hit, so a second hit needs its own marker.
#   (a) official remote installers already present (Spicetify_Manager.ps1,
#       Istar-Pack.ps1) — see AGENTS.md §6;
#   (b) local init emitted into the generated profile (Istar-Pack.ps1
#       templates only: oh-my-posh/zoxide init text written to the profile,
#       not executed by this script);
#   (c) local command runner confirmed by the user (Agent-Tui.ps1 only:
#       the TUI runs the command the user typed after Request-Permission).
# Any other Invoke-Expression / iex / [scriptblock]::Create still fails.
# Scope note: this check does NOT inspect downloads (Invoke-WebRequest /
# Invoke-RestMethod / irm) or self-update replacement logic; download and
# validation handling in the examples above is by documented convention
# (see AGENTS.md §6), not verified here.
# This script is excluded: it contains the detection literals below.
$officialInstallerMarker = 'Official-installer exception (see IstarFormat/AGENTS.md):'
$localInitMarker = 'Local-init exception (see IstarFormat/AGENTS.md):'
$localCommandRunnerMarker = 'Local-command-runner exception (see IstarFormat/AGENTS.md):'
# Exemptions are keyed by path relative to this repo root (forward slashes),
# never by basename: a same-named .ps1 elsewhere must not self-exempt.
$exceptionByFile = @{
    'Proyectos-PS1-de-Ejemplo/Spicetify_Manager.ps1' = @($officialInstallerMarker)
    'Proyectos-PS1-de-Ejemplo/Istar-Pack.ps1'        = @($officialInstallerMarker, $localInitMarker)
    'Proyectos-PS1-de-Ejemplo/Agent-Tui.ps1'         = @($localCommandRunnerMarker)
}
# $repoRelPrefix is defined in section 15 above (same calculation).
$remoteExecPattern = '(Invoke-Expression|\biex\b|\[scriptblock\]::Create\s*\()'
foreach ($f in $securityPs1) {
    $relPath = $f.FullName.Substring($repoRelPrefix.Length).Replace('\', '/')
    Test-Check ("no-remote-exec: " + $f.Name) {
        $lines = @(Get-Content -LiteralPath $f.FullName)
        $allowedMarkers = $exceptionByFile[$relPath]
        # $pending maps marker -> last line index (0-based) it may exempt.
        $pending = @{}
        for ($i = 0; $i -lt $lines.Count; $i++) {
            if ($lines[$i] -match $remoteExecPattern) {
                $exempted = $false
                if ($allowedMarkers) {
                    foreach ($marker in $allowedMarkers) {
                        if ($pending.ContainsKey($marker) -and $i -le $pending[$marker]) {
                            # Consume: this marker exempts only this first hit.
                            [void]$pending.Remove($marker)
                            $exempted = $true
                            break
                        }
                    }
                }
                if (-not $exempted) {
                    throw ("remote execution at line " + ($i + 1) + ": " + $lines[$i].Trim())
                }
            }
            if ($allowedMarkers) {
                foreach ($marker in $allowedMarkers) {
                    if ($lines[$i] -match [regex]::Escape($marker)) {
                        $pending[$marker] = $i + 4
                    }
                }
            }
            # Drop expired markers so a stale one cannot exempt a later hit.
            foreach ($marker in @($pending.Keys)) {
                if ($i -ge $pending[$marker]) { [void]$pending.Remove($marker) }
            }
        }
        $true
    }.GetNewClosure()
}

# --- 17. DESIGN.md hex colours all present in shared tokens.css ------------
$designFile = Join-Path $RepoRoot 'DESIGN.md'
$sharedTokensFile = Join-Path $RepoRoot 'Frontend\web\shared\tokens.css'
Test-Check 'tokens: DESIGN.md hexes present in shared tokens.css' {
    $designContent = Get-Content -LiteralPath $designFile -Raw -Encoding UTF8
    $sharedContent = (Get-Content -LiteralPath $sharedTokensFile -Raw -Encoding UTF8).ToLowerInvariant()
    $hexes = @([regex]::Matches($designContent, '#[0-9a-fA-F]{6}(?![0-9a-fA-F])') |
        ForEach-Object { $_.Value.ToLowerInvariant() } | Sort-Object -Unique)
    $missing = @($hexes | Where-Object {
        $hexPattern = '(?i)(?<![0-9a-fA-F])' + [regex]::Escape($_) + '(?![0-9a-fA-F])'
        $sharedContent -notmatch $hexPattern
    })
    if ($missing.Count -gt 0) {
        throw ("missing in shared tokens.css: " + ($missing -join ', '))
    }
    $true
}.GetNewClosure()

# --- Summary ---------------------------------------------------------------
Write-Host ''
Write-Host ("  Passed: $($Script:Passed)  Failed: $($Script:Failed)") -ForegroundColor White
if ($Script:Failed -gt 0) { exit 1 }
exit 0
