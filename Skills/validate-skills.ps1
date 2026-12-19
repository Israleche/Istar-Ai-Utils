#Requires -Version 7.0
<#
.SYNOPSIS
Validates every skill in this directory: frontmatter, unique names, and reference paths.
#>
[CmdletBinding()]
param(
    [string]$Path = $PSScriptRoot
)

$ErrorActionPreference = 'Stop'
$errors = [System.Collections.Generic.List[string]]::new()
$warnings = [System.Collections.Generic.List[string]]::new()
$names = @{}
$dirs = Get-ChildItem -LiteralPath $Path -Directory | Sort-Object Name
$yamlCheck = @'
import pathlib, sys
try:
    import yaml
except ImportError:
    print("PyYAML is required to validate skill frontmatter", file=sys.stderr)
    sys.exit(2)
errors = 0
for directory in pathlib.Path(sys.argv[1]).iterdir():
    file = directory / "SKILL.md"
    if not file.is_file():
        continue
    text = file.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    try:
        if len(parts) != 3 or parts[0].strip():
            raise ValueError("missing or unclosed frontmatter")
        data = yaml.safe_load(parts[1])
        if not isinstance(data, dict) or not isinstance(data.get("description"), str) or not isinstance(data.get("name"), str):
            raise ValueError("name and description must be YAML strings")
        if data["name"] != directory.name:
            raise ValueError(f"name {data['name']!r} does not match folder")
        if "--" in data["name"]:
            raise ValueError("name contains consecutive hyphens")
        if len(data["description"]) > 1024:
            raise ValueError(f"description is {len(data['description'])} chars (max 1024)")
    except (yaml.YAMLError, ValueError) as error:
        print(f"FAIL {directory.name}: invalid YAML: {error}", file=sys.stderr)
        errors += 1
sys.exit(1 if errors else 0)
'@
$yamlCheck | python - $Path
if ($LASTEXITCODE -ne 0) {
    $errors.Add('YAML validation failed or PyYAML is unavailable')
}

foreach ($dir in $dirs) {
    $skill = Join-Path $dir.FullName 'SKILL.md'
    if (-not (Test-Path -LiteralPath $skill)) {
        $errors.Add("$($dir.Name): missing SKILL.md")
        continue
    }

    $raw = Get-Content -LiteralPath $skill -Raw
    if ($raw -notmatch '(?s)\A---\r?\n(.*?)\r?\n---(?:\r?\n|\z)') {
        $errors.Add("$($dir.Name): missing or unclosed frontmatter")
        continue
    }
    $frontmatter = $Matches[1]

    $name = if ($frontmatter -match '(?m)^name:[ \t]*(.+)$') { $Matches[1].Trim().Trim('"', "'") } else { '' }
    $desc = if ($frontmatter -match '(?m)^description:[ \t]*(.+)$') { $Matches[1].Trim().Trim('"', "'") } else { '' }

    if ($name -ne $dir.Name) { $errors.Add("$($dir.Name): name '$name' does not match folder") }
    if (-not $desc) { $errors.Add("$($dir.Name): missing description") }
    if ($desc.Length -gt 1024) { $errors.Add("$($dir.Name): description exceeds 1024 characters") }
    $lineCount = @(Get-Content -LiteralPath $skill).Count
    if ($lineCount -gt 500) { $warnings.Add("$($dir.Name): SKILL.md is $lineCount lines (spec recommends <= 500)") }
    if ($names.ContainsKey($name)) { $errors.Add("$($dir.Name): duplicate name '$name'") } else { $names[$name] = $true }

    foreach ($match in [regex]::Matches($raw, '(?<=`)references/[A-Za-z0-9._/-]+(?=`)')) {
        $ref = $match.Value
        # Cross-skill possessive: `other-skill`'s `references/...` names another
        # skill's file, not this skill's. The opening backtick is at Index - 1.
        $prefix = $raw.Substring(0, $match.Index - 1)
        if ($prefix -match '[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+`?''s[ \t]*$') { continue }
        if (-not (Test-Path -LiteralPath (Join-Path $dir.FullName $ref))) {
            $errors.Add("$($dir.Name): missing reference '$ref'")
        }
    }
}

# Recursive warnings for nested/vendored skills and relative links. These
# never fail validation and never affect the exit code: nested skills
# legitimately reuse names (e.g. design-system) and follow different
# conventions than the curated top-level set checked above.
$topSkillFiles = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
foreach ($dir in $dirs) { [void]$topSkillFiles.Add((Join-Path $dir.FullName 'SKILL.md')) }
$allSkillFiles = @(Get-ChildItem -LiteralPath $Path -Recurse -Filter 'SKILL.md' -File | Sort-Object FullName)

foreach ($skillFile in $allSkillFiles) {
    $relative = [System.IO.Path]::GetRelativePath($Path, $skillFile.FullName) -replace '\\', '/'
    $raw = Get-Content -LiteralPath $skillFile.FullName -Raw

    foreach ($match in [regex]::Matches($raw, '\]\(([^)]+)\)')) {
        $target = $match.Groups[1].Value.Trim()
        $skip = $target -match '^(https?:)?//' -or $target.StartsWith('#') -or $target.StartsWith('<') -or
            $target.StartsWith('/') -or $target.StartsWith('\') -or $target -match '^[A-Za-z]:' -or
            $target -match '^[A-Za-z][A-Za-z0-9+.-]*:' -or
            $target.Contains('*') -or $target.Contains('?') -or $target.Contains('[') -or $target.Contains('{')
        if ($skip) { continue }
        $linkPath = ($target -split '[#\s]')[0]
        if (-not $linkPath) { continue }
        try { $linkPath = [System.Uri]::UnescapeDataString($linkPath) } catch { continue }  # malformed %-escape: not a path we can check
        if (-not (Test-Path -LiteralPath (Join-Path $skillFile.DirectoryName $linkPath))) {
            $warnings.Add("${relative}: broken relative link ']($target)'")
        }
    }

    if (-not $topSkillFiles.Contains($skillFile.FullName)) {
        $bodyText = $raw
        if ($raw -match '(?s)\A---\r?\n(.*?)\r?\n---(?:\r?\n|\z)') {
            $frontmatterBlock = $Matches[0]
            $nestedFrontmatter = $Matches[1]
            $nestedName = if ($nestedFrontmatter -match '(?m)^name:[ \t]*(.+)$') { $Matches[1].Trim().Trim('"', "'") } else { '' }
            $nestedDesc = if ($nestedFrontmatter -match '(?m)^description:[ \t]*(.+)$') { $Matches[1].Trim().Trim('"', "'") } else { '' }
            if (-not $nestedName) { $warnings.Add("${relative}: nested SKILL.md missing name") }
            if ($nestedDesc.Length -gt 1024) { $warnings.Add("${relative}: nested description exceeds 1024 characters") }
            $bodyText = $raw.Substring($frontmatterBlock.Length)
        } else {
            $warnings.Add("${relative}: nested SKILL.md missing or unparseable frontmatter")
        }
        $bodyLineCount = @($bodyText -split '\r\n|\n|\r').Count
        if ($bodyText -match '(\r\n|\n|\r)\z') { $bodyLineCount-- }
        if ($bodyLineCount -gt 500) { $warnings.Add("${relative}: nested body is $bodyLineCount lines (spec recommends <= 500)") }
    }
}

if ($warnings.Count -gt 0) {
    $warnings | ForEach-Object { Write-Host "WARN $_" -ForegroundColor Yellow }
}
if ($errors.Count -gt 0) {
    $errors | ForEach-Object { Write-Host "FAIL $_" -ForegroundColor Red }
    Write-Host ("{0} skill(s), {1} error(s)" -f $dirs.Count, $errors.Count) -ForegroundColor Red
    exit 1
}

Write-Host ("{0} skills validated" -f $dirs.Count) -ForegroundColor Green
