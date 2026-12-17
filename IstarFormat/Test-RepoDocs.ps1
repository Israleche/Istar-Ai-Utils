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

# --- 1b. Every path entry in llms.txt exists on disk -----------------------
# llms.txt routes are derived from the file itself at runtime (no hard-
# coded list). Only the two real path-entry shapes are extracted, con-
# servatively: markdown link targets on bullet lines ("- [x](path):")
# and a leading backtick path token on bullet lines ("- `path`:").
# URLs/schemes, anchors, absolute paths, <> conceptual routes, $vars,
# tokens with spaces (prose commands) and bare words are ignored, as is
# any prose mention that is not one of those bullet entries. Resolved
# under this repo root (IstarFormat/); ../Archive/... style targets
# resolve through Join-Path the same way. Failures list missing routes
# only (public path names, never file content).
$llmsFile = Join-Path $RepoRoot 'llms.txt'
Test-Check 'llms: every llms.txt path entry exists on disk' {
    if (-not (Test-Path -LiteralPath $llmsFile -PathType Leaf)) { throw 'llms.txt not found' }
    $pathEntries = [System.Collections.Generic.List[string]]::new()
    foreach ($line in @(Get-Content -LiteralPath $llmsFile -Encoding UTF8)) {
        $entry = $null
        if ($line -match '^\s*-\s+\[[^\]]*\]\(([^)\s]+)\)') { $entry = $Matches[1] }
        elseif ($line -match '^\s*-\s+`([^`]+)`\s*:') { $entry = $Matches[1] }
        if (-not $entry) { continue }
        if ($entry -match '^(#|/|[a-zA-Z][a-zA-Z0-9+.-]*:)') { continue }
        if ($entry -match '[<>$]') { continue }
        if ($entry -match '\s') { continue }
        if (($entry -notmatch '/') -and ($entry -notmatch '\.')) { continue }
        $pathEntries.Add($entry)
    }
    if ($pathEntries.Count -eq 0) { throw 'no path entries extracted from llms.txt (fail-closed floor)' }
    $missing = @()
    foreach ($pathEntry in @($pathEntries | Sort-Object -Unique)) {
        $full = Join-Path $RepoRoot ([System.Uri]::UnescapeDataString($pathEntry))
        if (-not (Test-Path -LiteralPath $full)) { $missing += $pathEntry }
    }
    if ($missing.Count -gt 0) {
        throw ("llms.txt path entries missing on disk: " + ($missing -join ', '))
    }
    $true
}.GetNewClosure()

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
# Section 9 additionally guards the bare spaced folder name (AGENTS.md §5).
# Kept out of $legacyPatterns because section 3 also scans the historical
# CHANGELOG.md, which legitimately records that old name.
$legacyCodePatterns = @($legacyPatterns + 'Proyectos de Ejemplo')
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
# Fail-closed floor for the shared .ps1 list feeding sections 5/15/16:
# an empty enumeration must FAIL here instead of silently shrinking
# every per-file check below to zero.
Test-Check 'ps1: at least one .ps1 file found (fail-closed floor)' {
    @($ps1Files).Count -ge 1
}.GetNewClosure()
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
    $null -eq ($codeFiles | Select-String -Pattern $legacyCodePatterns -SimpleMatch)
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
    if ($hexes.Count -eq 0) {
        throw 'DESIGN.md hex set is empty (fail-closed floor: no hex colours extracted)'
    }
    $missing = @($hexes | Where-Object {
        $hexPattern = '(?i)(?<![0-9a-fA-F])' + [regex]::Escape($_) + '(?![0-9a-fA-F])'
        $sharedContent -notmatch $hexPattern
    })
    if ($missing.Count -gt 0) {
        throw ("missing in shared tokens.css: " + ($missing -join ', '))
    }
    $true
}.GetNewClosure()

# Starter palette subset: every hex literal in the HTML-Presentation-Starter
# styles.css must appear (by value, regardless of variable name) in shared
# tokens.css. Measured set is a strict subset of the shared palette.
$starterStylesFile = Join-Path $RepoRoot 'Proyectos-Web-de-Ejemplo\HTML-Presentation-Starter\styles.css'
Test-Check 'tokens: HTML-Presentation-Starter styles.css hexes present in shared tokens.css' {
    $starterContent = Get-Content -LiteralPath $starterStylesFile -Raw -Encoding UTF8
    $sharedContent = (Get-Content -LiteralPath $sharedTokensFile -Raw -Encoding UTF8).ToLowerInvariant()
    $hexes = @([regex]::Matches($starterContent, '#[0-9a-fA-F]{6}(?![0-9a-fA-F])') |
        ForEach-Object { $_.Value.ToLowerInvariant() } | Sort-Object -Unique)
    if ($hexes.Count -eq 0) {
        throw 'HTML-Presentation-Starter styles.css hex set is empty (fail-closed floor: no hex colours extracted)'
    }
    $missing = @($hexes | Where-Object {
        $hexPattern = '(?i)(?<![0-9a-fA-F])' + [regex]::Escape($_) + '(?![0-9a-fA-F])'
        $sharedContent -notmatch $hexPattern
    })
    if ($missing.Count -gt 0) {
        throw ("missing in shared tokens.css: " + ($missing -join ', '))
    }
    $true
}.GetNewClosure()

# Lab identity primitives vs shared accent (Lab README token mapping rows
# --sage-200/--sage-800). The Lab hex set is NOT a subset of shared tokens.css
# (separate universes by design), so only the two sage<->accent identity pairs
# are gated, by variable name within its CSS block. Values are read from the
# CSS files themselves, never hardcoded here:
#   Lab :root --sage-200 == shared :root --accent       (dark identity)
#   Lab :root --sage-800 == shared html.light --accent  (light identity)
$labTokensFile = Join-Path $RepoRoot (Join-Path 'Proyectos-Web-de-Ejemplo\Istar-Design-Lab' 'tokens.css')
Test-Check 'tokens: Lab sage primitives match shared accent (dark/light)' {
    $labCss = Get-Content -LiteralPath $labTokensFile -Raw -Encoding UTF8
    $sharedCss = Get-Content -LiteralPath $sharedTokensFile -Raw -Encoding UTF8
    $labRoot = [regex]::Match($labCss, '(?s):root\s*\{(?<body>.*?)\n\}')
    $sharedRoot = [regex]::Match($sharedCss, '(?s):root\s*\{(?<body>.*?)\n\}')
    $sharedLight = [regex]::Match($sharedCss, '(?s)html\.light\s*\{(?<body>.*?)\n\}')
    if (-not ($labRoot.Success -and $sharedRoot.Success -and $sharedLight.Success)) {
        throw 'CSS block not found (:root / html.light)'
    }
    $identityPairs = @(
        @{ Label = 'dark'; LabVar = '--sage-200'; LabBody = $labRoot.Groups['body'].Value; SharedVar = '--accent'; SharedBody = $sharedRoot.Groups['body'].Value },
        @{ Label = 'light'; LabVar = '--sage-800'; LabBody = $labRoot.Groups['body'].Value; SharedVar = '--accent'; SharedBody = $sharedLight.Groups['body'].Value }
    )
    foreach ($pair in $identityPairs) {
        $labMatch = [regex]::Match($pair.LabBody, [regex]::Escape($pair.LabVar) + '\s*:\s*(#[0-9a-fA-F]{6})(?![0-9a-fA-F])')
        $sharedMatch = [regex]::Match($pair.SharedBody, [regex]::Escape($pair.SharedVar) + '\s*:\s*(#[0-9a-fA-F]{6})(?![0-9a-fA-F])')
        if (-not ($labMatch.Success -and $sharedMatch.Success)) {
            throw ("identity pair not found ($($pair.Label)): Lab $($pair.LabVar) / shared $($pair.SharedVar)")
        }
        $labHex = $labMatch.Groups[1].Value.ToLowerInvariant()
        $sharedHex = $sharedMatch.Groups[1].Value.ToLowerInvariant()
        if ($labHex -ne $sharedHex) {
            throw ("identity mismatch ($($pair.Label)): Lab $($pair.LabVar) $labHex != shared $($pair.SharedVar) $sharedHex")
        }
    }
    $true
}.GetNewClosure()

# --- 18. Verbatim PS1 blocks stay identical across examples ------------------
# Anchors are function/variable names, never line numbers. Normalization
# before hashing: CRLF/CR -> LF and trailing whitespace trimmed per line;
# nothing else (content must match byte for byte after that).
# Helpers: the contiguous Write-Step/Write-Ok/Write-Warn/Write-Err/Write-Info
# block (from "function Write-Step" to the closing brace of Write-Info) is
# identical in Mini-Tui-Starter.ps1, Istar-Pack.ps1 and Spicetify_Manager.ps1.
# ECO note (real state): the DECLARED ECO blocks are not whole-block identical
# to Istar-Ecosystem.ps1 -- Mini carries a read-only subset
# (Update-PaletteFromEcosystem, no Get/Set) and Pack resolves against
# $Script:Themes with its own $NoPersist guard in Set-IstarEcosystemTheme.
# So this gate covers the sub-blocks actually copied verbatim:
#   * $Script:IstarEcosystemAliases hashtable (Ecosystem == Mini == Pack)
#   * Get-IstarEcosystemTheme function (Ecosystem == Pack; absent in Mini)
#   * $IstarEcosystemDir/File/Default trio (Ecosystem == Pack; Mini differs)
# Failure messages name files and 8-char SHA-256 prefixes only, never content.
function Get-NormalizedLines {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Path)
    $raw = Get-Content -LiteralPath $Path -Raw -Encoding UTF8
    $raw = ($raw -replace "`r`n", "`n") -replace "`r", "`n"
    return @($raw -split "`n" | ForEach-Object { $_.TrimEnd() })
}

function Find-AnchorLine {
    [CmdletBinding()] param(
        [AllowEmptyString()][Parameter(Mandatory)][string[]]$Lines,
        [Parameter(Mandatory)][string]$Pattern,
        [int]$From = 0
    )
    for ($i = $From; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i] -match $Pattern) { return $i }
    }
    return -1
}

function Get-BlockHash {
    [CmdletBinding()] param(
        [AllowEmptyString()][Parameter(Mandatory)][string[]]$Lines,
        [Parameter(Mandatory)][int]$Start,
        [Parameter(Mandatory)][int]$End
    )
    $text = ($Lines[$Start..$End] -join "`n")
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hashBytes = $sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($text))
    } finally {
        $sha.Dispose()
    }
    return ([System.BitConverter]::ToString($hashBytes) -replace '-', '').ToLowerInvariant()
}

$ps1ExamplesDir = Join-Path $RepoRoot 'Proyectos-PS1-de-Ejemplo'
$miniPs1 = Join-Path $ps1ExamplesDir 'Mini-Tui-Starter.ps1'
$packPs1 = Join-Path $ps1ExamplesDir 'Istar-Pack.ps1'
$spicetifyPs1 = Join-Path $ps1ExamplesDir 'Spicetify_Manager.ps1'
$ecosystemPs1 = Join-Path $ps1ExamplesDir 'Istar-Ecosystem.ps1'

Test-Check 'parity: Write-Step..Write-Info helpers identical (Mini/Pack/Spicetify)' {
    $helperFiles = @(
        @{ Name = 'Mini-Tui-Starter.ps1'; Path = $miniPs1 },
        @{ Name = 'Istar-Pack.ps1'; Path = $packPs1 },
        @{ Name = 'Spicetify_Manager.ps1'; Path = $spicetifyPs1 }
    )
    $infos = @()
    foreach ($entry in $helperFiles) {
        $lines = @(Get-NormalizedLines -Path $entry.Path)
        $start = Find-AnchorLine -Lines $lines -Pattern '^function Write-Step\b'
        $infoStart = -1
        if ($start -ge 0) { $infoStart = Find-AnchorLine -Lines $lines -Pattern '^function Write-Info\b' -From $start }
        $end = -1
        if ($infoStart -ge 0) { $end = Find-AnchorLine -Lines $lines -Pattern '^\}' -From $infoStart }
        if ($start -lt 0 -or $infoStart -lt 0 -or $end -lt 0) {
            throw ("helpers anchors not found in $($entry.Name)")
        }
        $infos += [PSCustomObject]@{ Name = $entry.Name; Hash = (Get-BlockHash -Lines $lines -Start $start -End $end) }
    }
    if (@($infos.Hash | Select-Object -Unique).Count -gt 1) {
        $detail = ($infos | ForEach-Object { "$($_.Name)=$($_.Hash.Substring(0, 8))" }) -join ', '
        throw ("Write-Step..Write-Info helpers drift: $detail")
    }
    $true
}.GetNewClosure()

Test-Check 'parity: ECO verbatim sub-blocks match Istar-Ecosystem.ps1' {
    # Aliases hashtable: Ecosystem == Mini == Pack.
    $aliasInfos = @()
    $aliasFiles = @(
        @{ Name = 'Istar-Ecosystem.ps1'; Path = $ecosystemPs1 },
        @{ Name = 'Mini-Tui-Starter.ps1'; Path = $miniPs1 },
        @{ Name = 'Istar-Pack.ps1'; Path = $packPs1 }
    )
    foreach ($entry in $aliasFiles) {
        $lines = @(Get-NormalizedLines -Path $entry.Path)
        $start = Find-AnchorLine -Lines $lines -Pattern '^\$Script:IstarEcosystemAliases\s*=\s*@\{'
        $end = -1
        if ($start -ge 0) { $end = Find-AnchorLine -Lines $lines -Pattern '^\}' -From $start }
        if ($start -lt 0 -or $end -lt 0) { throw ("ECO aliases anchors not found in $($entry.Name)") }
        $aliasInfos += [PSCustomObject]@{ Name = $entry.Name; Hash = (Get-BlockHash -Lines $lines -Start $start -End $end) }
    }
    if (@($aliasInfos.Hash | Select-Object -Unique).Count -gt 1) {
        $detail = ($aliasInfos | ForEach-Object { "$($_.Name)=$($_.Hash.Substring(0, 8))" }) -join ', '
        throw ("ECO aliases drift: $detail")
    }
    # Get-IstarEcosystemTheme + paths trio: Ecosystem == Pack (Mini subset lacks both).
    $packLines = @(Get-NormalizedLines -Path $packPs1)
    $ecoLines = @(Get-NormalizedLines -Path $ecosystemPs1)
    $getPacked = Find-AnchorLine -Lines $packLines -Pattern '^function Get-IstarEcosystemTheme\b'
    $getEco = Find-AnchorLine -Lines $ecoLines -Pattern '^function Get-IstarEcosystemTheme\b'
    $getPackEnd = -1
    $getEcoEnd = -1
    if ($getPacked -ge 0) { $getPackEnd = Find-AnchorLine -Lines $packLines -Pattern '^\}' -From $getPacked }
    if ($getEco -ge 0) { $getEcoEnd = Find-AnchorLine -Lines $ecoLines -Pattern '^\}' -From $getEco }
    if ($getPacked -lt 0 -or $getPackEnd -lt 0 -or $getEco -lt 0 -or $getEcoEnd -lt 0) {
        throw 'ECO Get-IstarEcosystemTheme anchors not found (Pack/Ecosystem)'
    }
    $getPackHash = Get-BlockHash -Lines $packLines -Start $getPacked -End $getPackEnd
    $getEcoHash = Get-BlockHash -Lines $ecoLines -Start $getEco -End $getEcoEnd
    if ($getPackHash -ne $getEcoHash) {
        throw ("ECO Get-IstarEcosystemTheme drift: Istar-Ecosystem.ps1=$($getEcoHash.Substring(0, 8)), Istar-Pack.ps1=$($getPackHash.Substring(0, 8))")
    }
    $trioPacked = Find-AnchorLine -Lines $packLines -Pattern '^\$Script:IstarEcosystemDir\s*='
    $trioEco = Find-AnchorLine -Lines $ecoLines -Pattern '^\$Script:IstarEcosystemDir\s*='
    if ($trioPacked -lt 0 -or $trioEco -lt 0 -or
        $packLines[$trioPacked + 1] -notmatch '^\$Script:IstarEcosystemFile\s*=' -or
        $packLines[$trioPacked + 2] -notmatch '^\$Script:IstarEcosystemDefault\s*=' -or
        $ecoLines[$trioEco + 1] -notmatch '^\$Script:IstarEcosystemFile\s*=' -or
        $ecoLines[$trioEco + 2] -notmatch '^\$Script:IstarEcosystemDefault\s*=') {
        throw 'ECO paths trio anchors not found (Pack/Ecosystem)'
    }
    $trioPackHash = Get-BlockHash -Lines $packLines -Start $trioPacked -End ($trioPacked + 2)
    $trioEcoHash = Get-BlockHash -Lines $ecoLines -Start $trioEco -End ($trioEco + 2)
    if ($trioPackHash -ne $trioEcoHash) {
        throw ("ECO paths trio drift: Istar-Ecosystem.ps1=$($trioEcoHash.Substring(0, 8)), Istar-Pack.ps1=$($trioPackHash.Substring(0, 8))")
    }
    $true
}.GetNewClosure()

# --- 19. Lab serve/check parity: own JS served == own JS checked ----------
# Real Lab structure (adapted to it, Lab not redesigned): serve.js builds
# its whitelist as a Map of [name, mime] entries. Two .js keys in that
# Map (gsap.min.js, ScrollTrigger.min.js) are backed by node_modules/
# gsap/dist/ via the "name === '...'" remap in serve.js, so they are
# vendored files, not own JS. package.json scripts.check syntax-checks
# the six served own files plus serve.js itself (the server bootstrap,
# not a served asset). Gate: served own JS == checked JS minus serve.js,
# and serve.js must be present in scripts.check. Failures list file
# names only.
$labDir = Join-Path $RepoRoot 'Proyectos-Web-de-Ejemplo\Istar-Design-Lab'
$labServeFile = Join-Path $labDir 'serve.js'
$labPackageFile = Join-Path $labDir 'package.json'
Test-Check 'lab: served own JS matches checked own JS (serve/check parity)' {
    $serveContent = Get-Content -LiteralPath $labServeFile -Raw -Encoding UTF8
    $mapMatch = [regex]::Match($serveContent, '(?s)new\s+Map\s*\(\s*\[(?<body>.*?)\]\s*\)')
    if (-not $mapMatch.Success) { throw 'serve.js whitelist Map not found' }
    $vendoredNames = @([regex]::Matches($serveContent, "name\s*===\s*'([^']+\.js)'") |
        ForEach-Object { $_.Groups[1].Value })
    $servedOwn = @([regex]::Matches($mapMatch.Groups['body'].Value, "'([A-Za-z0-9_.\-/]+\.js)'") |
        ForEach-Object { [System.IO.Path]::GetFileName(($_.Groups[1].Value -replace '\\', '/')) } |
        Where-Object { $_ -notin $vendoredNames } | Sort-Object -Unique)
    $package = Get-Content -LiteralPath $labPackageFile -Raw -Encoding UTF8 | ConvertFrom-Json
    $checkCommand = $package.scripts.check
    if (-not $checkCommand) { throw 'package.json scripts.check not found' }
    $checkedAll = @([regex]::Matches($checkCommand, '([A-Za-z0-9_.\-/\\]+\.js)') |
        ForEach-Object { [System.IO.Path]::GetFileName(($_.Groups[1].Value -replace '\\', '/')) } |
        Sort-Object -Unique)
    if ('serve.js' -notin $checkedAll) {
        throw 'serve.js (server bootstrap) not present in package.json check'
    }
    $checkedOwn = @($checkedAll | Where-Object { $_ -ne 'serve.js' })
    if ($servedOwn.Count -eq 0 -or $checkedOwn.Count -eq 0) {
        throw 'served/checked own-JS set is empty (fail-closed floor)'
    }
    $onlyServed = @($servedOwn | Where-Object { $_ -notin $checkedOwn })
    $onlyChecked = @($checkedOwn | Where-Object { $_ -notin $servedOwn })
    if ($onlyServed.Count -gt 0 -or $onlyChecked.Count -gt 0) {
        throw ("serve/check parity mismatch; served-not-checked: {0}; checked-not-served: {1}" -f ($onlyServed -join ', '), ($onlyChecked -join ', '))
    }
    $true
}.GetNewClosure()

# --- Summary ---------------------------------------------------------------
Write-Host ''
Write-Host ("  Passed: $($Script:Passed)  Failed: $($Script:Failed)") -ForegroundColor White
if ($Script:Failed -gt 0) { exit 1 }
exit 0
