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
    Encoding       : pure ASCII (BOM optional)
.EXAMPLE
    .\Test-RepoDocs.ps1
#>

[CmdletBinding()] param()

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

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
    'ENCYCLOPEDIA_WEB.md', 'Stack-Web.md',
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
    (Join-Path 'Skills' 'README.md'),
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
    (Join-Path 'Skills' 'README.md'),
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
    (Join-Path 'Skills' 'README.md'),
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
    Where-Object { $_.FullName -notmatch '[\\/]\.git[\\/]' }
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
        $_.Extension -in '.py', '.ps1', '.cjs', '.js', '.html', '.css' -and
        $_.Name -ne 'Test-RepoDocs.ps1' -and
        $_.FullName -notmatch '[\\/]\.(git|omo)[\\/]'
    }
Test-Check 'legacy-code: none' {
    $null -eq ($codeFiles | Select-String -Pattern $legacyPatterns -SimpleMatch)
}.GetNewClosure()

# --- 10. Docs carry no BOM (only .ps1 is UTF-8 with BOM, per AGENTS.md §3) --
$docFiles = Get-ChildItem -LiteralPath $RepoRoot -Recurse -File |
    Where-Object {
        $_.Extension -in '.md', '.txt', '.csv', '.json', '.html', '.css', '.js' -and
        $_.FullName -notmatch '[\\/]\.(git|omo)[\\/]'
    }
foreach ($f in $docFiles) {
    $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
    $hasBom = ($bytes.Count -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    Test-Check ("no-bom: " + $f.Name) { -not $hasBom }.GetNewClosure()
}

# --- 11. Local skills carry usable SKILL.md frontmatter -------------------
$skillDirs = Get-ChildItem -LiteralPath (Join-Path $RepoRoot 'Skills') -Directory |
    Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') }
Test-Check 'skills: 20 indexed folders' { $skillDirs.Count -eq 20 }
foreach ($dir in $skillDirs) {
    $skillFile = Join-Path $dir.FullName 'SKILL.md'
    $head = Get-Content -LiteralPath $skillFile -TotalCount 30
    Test-Check ("skill frontmatter: " + $dir.Name) {
        ($head[0] -eq '---') -and
        ($head -match '^name:\s*\S') -and
        ($head -match '^description:')
    }.GetNewClosure()
}

# --- 12. Relative Markdown links in the web catalog resolve locally --------
# Only these maintained indexes are in scope; external URLs, anchors, and
# paths outside this checkout are not checked.
$webIndexes = @(
    (Join-Path 'Web' 'README.md'),
    (Join-Path 'Web' 'LOCAL-RESOURCES.md'),
    (Join-Path 'Web' 'MCP-TOOLS.md'),
    (Join-Path 'Proyectos-Web-de-Ejemplo' 'README.md')
)
$repoPrefix = [System.IO.Path]::GetFullPath($RepoRoot).TrimEnd('\', '/') +
    [System.IO.Path]::DirectorySeparatorChar
foreach ($rel in $webIndexes) {
    $indexFile = Join-Path $RepoRoot $rel
    Test-Check "web links: $rel" {
        $content = Get-Content -LiteralPath $indexFile -Raw -Encoding UTF8
        $missing = @()
        foreach ($match in [regex]::Matches($content, '\]\(([^)\s]+)\)')) {
            $target = $match.Groups[1].Value
            if ($target -match '^(#|/|[a-zA-Z][a-zA-Z0-9+.-]*:)' -or
                $target -match '^\\\\') { continue }
            $path = [System.Uri]::UnescapeDataString(($target -split '[?#]', 2)[0])
            if (-not $path) { continue }
            $full = [System.IO.Path]::GetFullPath((Join-Path (Split-Path -Parent $indexFile) $path))
            if (-not $full.StartsWith($repoPrefix, [System.StringComparison]::OrdinalIgnoreCase)) { continue }
            if (-not (Test-Path -LiteralPath $full)) { $missing += $target }
        }
        if ($missing.Count -gt 0) {
            throw ("missing local links: " + ($missing -join ', '))
        }
        $true
    }.GetNewClosure()
}

# --- Summary ---------------------------------------------------------------
Write-Host ''
Write-Host ("  Passed: $($Script:Passed)  Failed: $($Script:Failed)") -ForegroundColor White
if ($Script:Failed -gt 0) { exit 1 }
exit 0
