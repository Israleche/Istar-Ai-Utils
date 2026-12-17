#Requires -Version 7.0
<#
.SYNOPSIS
    Runs the Istar AI Utils hub verification suite.
.DESCRIPTION
    Single local entrypoint, symmetric to CI (.github/workflows/ci.yml).
    Equivalence local <-> CI by level:

      (no -Only, no -Full)  Legacy fast default, unchanged plus the Agents
                            portability scan: Agents kernel sync, IstarKit
                            contract tests, Skills validation, IstarFormat
                            self-check, PowerShell parse sweep, Secret
                            pattern sweep, Agents portability scan
                            (7 checks).
      -Only hub             Legacy fast default minus the IstarFormat
                            self-check (6 checks): that self-check belongs
                            to the istarformat level below.
      -Only istarformat     Mirrors the CI job `istarformat` in its order:
                            Test-RepoDocs.ps1, validate-skills.ps1,
                            sync-web-assets.mjs --check,
                            Design Lab `npm run check`, IstarFormat Python
                            lint (errors only), skills pytest,
                            tui-testing pytest (7 checks). The IstarKit
                            contract tests are deliberately absent here:
                            they assert against the live opencode config,
                            the gitignored generated fragment and the
                            global hidden skills, so they run only in the
                            local levels (default, hub, -Full). The
                            tui-testing
                            check is an explicit SKIP, not coverage, when
                            pywinpty/pyte are absent: it counts as PASS and
                            SKIPs the same way in CI, matching ci.yml's
                            deliberate exclusion (needs a real desktop
                            session). When both deps are installed locally
                            it runs the real tests and passes/fails on them.
                            Locally it prefers the skill-local venv at
                            Archive/IstarFormat-Skills-frozen-2026/tui-testing/.venv (gitignored,
                            recreatable with `py -3.12 -m venv
                            Archive/IstarFormat-Skills-frozen-2026/tui-testing/.venv` then
                            `.venv\Scripts\python -m pip install pywinpty pyte
                            pytest`); in CI that venv does not exist, so it
                            SKIPs there exactly as before.
      -Only istaroc         Plugins/IstarOC typecheck + tests (CI `istaroc`).
      -Only istarkit        Isolated synthetic generator regression tests,
                            plus the IstarKit adapter tests
                            (`IstarKit/adapters/*/test/*.test.js` via
                            `node --test`, inside this same check after the
                            synthetics; the contract check in
                            default/hub/-Full runs them after
                            manifest.test.js). Still 1 check; totals at
                            every level are unchanged. Does not run live
                            IstarKit contract tests.
                            Tests the worktree generate.js (not the staged
                            blob) and is not part of default/hub/-Full.
                            When the pinned deps are installed locally
                            (IstarKit/node_modules from `npm ci --prefix
                            IstarKit`, plus the vendored schemas in
                            IstarKit/test/schemas/) the generator regression
                            also runs against the real pinned schemas/AJV;
                            CI installs the pin before this level, so the
                            CI gate is real. The same check also runs a
                            second regression against the v2.4.1-era pin
                            set (IstarKit/test/schemas-v2.4.1/,
                            "v2.4.1 schema gate") and
                            fragment-drift.synthetic.test.js (tracked
                            MANIFEST.json vs tracked fragment, no live
                            config). Without local deps it falls
                            back to the simulated validator with an explicit
                            message. Verify never installs anything.
      -Only istar-control   MCPs/Istar-Control compileall + ruff +
                            pytest (CI `istar-control` compile/lint/tests
                            steps; compileall already runs locally and
                            in CI via -Only).
      -Only istar-control-panel
                            Plugins/istar-control-panel typecheck + tests
                            (CI `istar-control-panel` on ubuntu with a
                            fresh `npm install`; locally on Windows with
                            dependencies assumed already installed, as
                            for istaroc).
      -Only editors-tools   Read-only checks that DO signal failure
                            (2 checks): Aider installer syntax (output-
                            content gate - test_syntax.ps1 never exits
                            nonzero, so the check passes only when its
                            captured output contains both
                            `INSTALLER SYNTAX OK` and
                            `CONFIGURATOR SYNTAX OK`; the captured
                            output is shown in the failure message)
                            and FreeAI role separation
                            (`npm --prefix Tools/FreeAI-Reference run
                            validate:roles`, from the hub root).
                            Each check is an explicit SKIP counting as
                            PASS (like tui-testing above) when its nested
                            repo is absent from this checkout
                            (`Editors/Istar-Aider-Installer/` resp.
                            `Tools/FreeAI-Reference/`); when present, it
                            runs exactly as described.
                            Deliberately excluded: FreeAI
                            `validate:security` (Atomic Edit Integrity:
                            flags any change in the nested repo as
                            suspicious, so it fails by design on a dirty
                            worktree), FreeAI `validate` and
                            `generate:comparison` (both write reports
                            into the repo, so they are not read-only),
                            and Editors/Istar-VSCode-Setup
                            `validate-kilo-configs.ps1` (validates the
                            user-profile configs, e.g. ~/.config/kilo,
                            scans Documents\GitHub by default, and never
                            exits nonzero: machine/user scope, not a
                            repo gate).
      -Only neuron          Research/Neuron tests via its declared dev
                            extra (`uv run --extra dev ... pytest`, in
                            Research/Neuron; 1 check). Standalone only,
                            like istaroc/istar-control-panel: a project
                            with its own/heavy dependencies, deliberately
                            NOT part of -Full.
      -Full                 Legacy default + IstarOC + Istar-Control +
                            istar-control-panel + editors-tools + the
                            istarformat checks the legacy default never
                            ran: web assets sync, Design Lab check,
                            IstarFormat Python lint (errors only), skills
                            pytest, tui-testing pytest (21 checks). The Agents
                            portability scan enters -Full via the legacy
                            default; neuron does not (standalone, above).

    The Agents kernel sync check also gates the Istar agent BODY
    single-source rule read-only via node: `scripts/sync-istar-agent.js`
    `loadBody()` must reproduce exactly the body extracted from
    `Agents/agents/istar.md` and embed no copy of it.

    Agents portability scan scope: distribution files only
    (`Agents/agents/*.md` and `Agents/skills/**/SKILL.md`).
    `Agents/AGENTS.md` is deliberately excluded: it documents the
    prohibited machine-specific literals itself.

    Lint (V2) equivalence: covered ONLY at error level in IstarFormat
    Python (`uvx ruff check --select E9,F821,F822,F823
    Archive/IstarFormat-Skills-frozen-2026`: syntax errors / undefined names). Style in the
    frozen IstarFormat snapshots is deliberately not gated.

    Deliberate divergence, kept on purpose: on the legacy default/-Full
    path the IstarFormat self-check runs under Windows PowerShell 5.1
    (`powershell`), exactly as before this unification. Do not switch it
    to `pwsh` without evidence it behaves identically there. The
    `-Only istarformat` level instead matches CI and runs it under `pwsh`.

    When -Only and -Full are given together, -Only wins: the run is
    exactly the filtered level.

    Local prerequisites: CI installs dependencies before each job
    (npm install, uv sync, `python -m pip install pytest`); locally this
    script assumes the user environment already has them and fails the
    affected check with a clear message instead of installing silently.
    Heavy local invocations (uv/uvx, npm, python) can still wait on
    tool downloads or network; callers should bound the whole run with a
    runner-level timeout (e.g. kill the verify.ps1 PID after N seconds)
    rather than waiting unbounded.

    Exit code 0 means every check in the selected level passed.
.EXAMPLE
    pwsh -File scripts/verify.ps1
.EXAMPLE
    pwsh -File scripts/verify.ps1 -Full
.EXAMPLE
    pwsh -File scripts/verify.ps1 -Only istarformat
#>
[CmdletBinding()]
param(
    [switch]$Full,
    [ValidateSet('', 'istarformat', 'istarkit', 'istaroc', 'istar-control', 'istar-control-panel', 'hub', 'neuron', 'editors-tools')]
    [string]$Only = ''
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
# Single source for the frozen snapshot layout: every path into the Archive is
# derived from this root (see Archive/README.md), never repeated as a literal.
$skillsFrozenRoot = Join-Path $root 'Archive/IstarFormat-Skills-frozen-2026'
$results = [System.Collections.Generic.List[object]]::new()

function Invoke-Check {
    param(
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][scriptblock]$Action
    )
    $started = Get-Date
    Write-Host ("[{0}] START {1}" -f $started.ToString('HH:mm:ss'), $Name)
    $global:LASTEXITCODE = 0
    try {
        $output = & $Action
        if ($LASTEXITCODE -ne 0) { throw "exit code $LASTEXITCODE" }
        # A body that returns a boolean $false without throwing must fail the
        # check: silence is not success. Other output objects stay ignored.
        if (@($output | Where-Object { $_ -is [bool] -and -not $_ }).Count -gt 0) {
            throw 'check body returned $false'
        }
        $results.Add([pscustomobject]@{
            Check   = $Name
            Status  = 'PASS'
            Seconds = [Math]::Round(((Get-Date) - $started).TotalSeconds, 1)
        })
    } catch {
        $results.Add([pscustomobject]@{
            Check   = $Name
            Status  = 'FAIL'
            Seconds = [Math]::Round(((Get-Date) - $started).TotalSeconds, 1)
        })
        Write-Host ("  FAIL {0}: {1}" -f $Name, $_.Exception.Message) -ForegroundColor Red
    }
}

# Shared helpers: one message per condition, one place to change it.
function Assert-Uv {
    param([ValidateSet('uv', 'uvx')][string]$Tool = 'uv')
    if (Get-Command $Tool -ErrorAction SilentlyContinue) { return }
    if ($Tool -eq 'uvx') {
        throw 'uvx not found on PATH (ruff runs via uvx, as in CI) - install uv (https://docs.astral.sh/uv/getting-started/installation/) and retry; local runs assume the uv that CI provides via astral-sh/setup-uv'
    }
    throw 'uv not found on PATH - install uv (https://docs.astral.sh/uv/getting-started/installation/) and retry; local runs assume the uv that CI provides via astral-sh/setup-uv'
}

# Gate the last native exit code with context: two native calls in one check
# body would otherwise let the second one mask the first one's failure.
function Assert-LastExit {
    param([Parameter(Mandatory)][string]$What)
    if ($LASTEXITCODE -ne 0) { throw "$What failed (exit code $LASTEXITCODE)" }
}

# Run a block with bytecode/cache writes disabled, restoring the previous value.
function Invoke-WithoutBytecode {
    param([Parameter(Mandatory)][scriptblock]$Action)
    $previous = $env:PYTHONDONTWRITEBYTECODE
    $env:PYTHONDONTWRITEBYTECODE = '1'
    try { & $Action } finally { $env:PYTHONDONTWRITEBYTECODE = $previous }
}

# Check bodies: one definition each, reused by every level below so the
# legacy default, -Full and each -Only level cannot drift apart.
$checkKernel = {
    $kernelSource = Join-Path $root 'Agents/agents/istar-code.md'
    $kernelCopy = Join-Path $root 'Agents/istar-code.md'
    foreach ($kernelPath in @($kernelSource, $kernelCopy)) {
        if (-not (Test-Path -LiteralPath $kernelPath -PathType Leaf)) {
            throw "missing kernel file $kernelPath - run: pwsh -File Agents/scripts/sync-kernel.ps1"
        }
    }
    $sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $kernelSource).Hash
    $copyHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $kernelCopy).Hash
    if ($sourceHash -ne $copyHash) {
        throw "Agents kernel copies diverge (agents/istar-code.md SHA256 $sourceHash != istar-code.md SHA256 $copyHash) - run: pwsh -File Agents/scripts/sync-kernel.ps1"
    }
    Write-Host ("    Agents kernel copies match (SHA256 {0})" -f $sourceHash)
    # BODY single-source gate (read-only, node): scripts/sync-istar-agent.js
    # must load the Istar agent body from Agents/agents/istar.md, not carry
    # an embedded copy. Independently re-extracts the expected body
    # (post-frontmatter, CRLF->LF, separator blank lines stripped, exactly
    # one trailing newline) and compares it byte-for-byte with the loader's
    # output, then checks the longest body line never appears in the sync
    # script source. node is already guaranteed at this level (the
    # IstarKit contract check beside this one runs under node).
    $bodyGateScript = @'
const fs = require("fs")
const path = require("path")
const root = process.argv[1]
if (!root) { console.error("BODY gate: hub root argument missing"); process.exit(1) }
const agentPath = path.join(root, "Agents", "agents", "istar.md")
const syncPath = path.join(root, "scripts", "sync-istar-agent.js")
const lines = fs.readFileSync(agentPath, "utf8").split(/\r?\n/)
if (lines[0] !== "---") { console.error("BODY gate: Agents/agents/istar.md has no frontmatter"); process.exit(1) }
let close = -1
for (let i = 1; i < lines.length; i++) if (lines[i] === "---") { close = i; break }
if (close === -1) { console.error("BODY gate: Agents/agents/istar.md frontmatter is not closed"); process.exit(1) }
const expected = lines.slice(close + 1).join("\n").replace(/^\n+/, "").replace(/\n+$/, "") + "\n"
if (!expected.trim()) { console.error("BODY gate: Agents/agents/istar.md body is empty"); process.exit(1) }
const mod = require(syncPath)
if (typeof mod.loadBody !== "function") { console.error("BODY gate: sync-istar-agent.js does not export loadBody()"); process.exit(1) }
if (mod.loadBody() !== expected) { console.error("BODY gate: loadBody() output diverges from the body extracted from Agents/agents/istar.md"); process.exit(1) }
const distinctive = expected.split("\n").filter((l) => l.trim().length > 0).reduce((a, b) => (b.length > a.length ? b : a), "")
if (distinctive.length < 80) { console.error("BODY gate: no distinctive long body line found in Agents/agents/istar.md"); process.exit(1) }
if (fs.readFileSync(syncPath, "utf8").includes(distinctive)) { console.error("BODY gate: sync-istar-agent.js embeds a copy of the istar.md body instead of loading it"); process.exit(1) }
console.log("    Istar agent BODY loads from Agents/agents/istar.md (no embedded copy in sync-istar-agent.js)")
'@
    node -e $bodyGateScript -- $root
    if ($LASTEXITCODE -ne 0) { throw 'Istar agent BODY gate failed: scripts/sync-istar-agent.js must load its body from Agents/agents/istar.md via loadBody() and embed no copy of it' }
}
# Adapter tests (IstarKit/adapters/*/test/*.test.js): each test regenerates
# its adapter dist/ before asserting, so a stale gitignored dist/ cannot
# pose as coverage. Runs inside the existing synthetic (-Only istarkit) and
# contract (default/hub/-Full) checks after their current tests; no new
# check is added and totals stay unchanged.
$checkAdapterTests = {
    $adaptersRoot = Join-Path $root 'IstarKit/adapters'
    $adapterTests = @(Get-ChildItem -LiteralPath $adaptersRoot -Directory -ErrorAction Stop | ForEach-Object {
            $testDir = Join-Path $_.FullName 'test'
            if (Test-Path -LiteralPath $testDir -PathType Container) {
                Get-ChildItem -LiteralPath $testDir -Filter '*.test.js' -File
            }
        } | Sort-Object FullName | ForEach-Object { $_.FullName })
    if ($adapterTests.Count -eq 0) { throw "no adapter tests found under $adaptersRoot (expected IstarKit/adapters/*/test/*.test.js)" }
    # Inverse adapter<->test gate, inside this same check (no new check,
    # totals unchanged): every adapter directory carrying a generate.js
    # must own at least one test/*.test.js (same glob as collected above),
    # except the documented unique exception 'opencode', which is covered
    # by the synthetic tests instead of an adapter test file.
    $adaptersWithoutTests = @()
    foreach ($adapterDir in @(Get-ChildItem -LiteralPath $adaptersRoot -Directory -ErrorAction Stop)) {
        if ($adapterDir.Name -eq 'opencode') { continue }
        if (-not (Test-Path -LiteralPath (Join-Path $adapterDir.FullName 'generate.js') -PathType Leaf)) { continue }
        $adapterTestDir = Join-Path $adapterDir.FullName 'test'
        $ownTests = @()
        if (Test-Path -LiteralPath $adapterTestDir -PathType Container) {
            $ownTests = @(Get-ChildItem -LiteralPath $adapterTestDir -Filter '*.test.js' -File -ErrorAction Stop)
        }
        if ($ownTests.Count -eq 0) { $adaptersWithoutTests += $adapterDir.Name }
    }
    if ($adaptersWithoutTests.Count -gt 0) {
        throw ("adapter(s) with generate.js but no test/*.test.js (only exception: opencode, covered by synthetics): " + ($adaptersWithoutTests -join ', '))
    }
    Write-Host ("    Running {0} IstarKit adapter test file(s) via node --test" -f $adapterTests.Count)
    node --test @adapterTests
    if ($LASTEXITCODE -ne 0) { throw "IstarKit adapter tests failed (exit $LASTEXITCODE)" }
}
$checkManifest = {
    node IstarKit/test/manifest.test.js
    if ($LASTEXITCODE -ne 0) { throw 'IstarKit contract tests failed: manifest.test.js' }
    & $checkAdapterTests
}
$checkIstarKitSynthetic = {
    # Pinned real-schema gate: when IstarKit/node_modules (ajv/ajv-formats,
    # `npm ci --prefix IstarKit`) is present, ISTARKIT_TEST_SCHEMA_DIR points
    # at the vendored IstarKit/test/schemas/ and IstarKit/node_modules is
    # prepended to NODE_PATH, so the generator regression validates against
    # the real pinned schemas/AJV (CI installs the pin first). Verify itself
    # installs nothing and needs no network. Without local deps the env vars
    # stay cleared and the test falls back to its simulated validator with
    # an explicit "official schema and AJV not tested" message.
    $names = @('ISTARKIT_TEST_SCHEMA_DIR', 'NODE_PATH', 'NODE_OPTIONS')
    $saved = @{}
    foreach ($name in $names) {
        $saved[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
        [Environment]::SetEnvironmentVariable($name, $null, 'Process')
    }
    try {
        node (Join-Path $root 'IstarKit/test/safety.synthetic.test.js')
        if ($LASTEXITCODE -ne 0) { throw 'synthetic test failed: safety.synthetic.test.js' }
        $schemaDir = Join-Path $root 'IstarKit/test/schemas'
        $pinnedNodeModules = Join-Path $root 'IstarKit/node_modules'
        $depsPresent = (Test-Path -LiteralPath (Join-Path $pinnedNodeModules 'ajv/dist/2020.js') -PathType Leaf) -and
            (Test-Path -LiteralPath (Join-Path $pinnedNodeModules 'ajv-formats/package.json') -PathType Leaf) -and
            (Test-Path -LiteralPath (Join-Path $schemaDir 'opencode-schema.json') -PathType Leaf) -and
            (Test-Path -LiteralPath (Join-Path $schemaDir 'model-schema.json') -PathType Leaf)
        if ($depsPresent) {
            [Environment]::SetEnvironmentVariable('ISTARKIT_TEST_SCHEMA_DIR', $schemaDir, 'Process')
            $nodePathValue = $pinnedNodeModules
            if ($saved['NODE_PATH']) {
                $nodePathValue = $pinnedNodeModules + [IO.Path]::PathSeparator + $saved['NODE_PATH']
            }
            [Environment]::SetEnvironmentVariable('NODE_PATH', $nodePathValue, 'Process')
            Write-Host ("    IstarKit pinned schema gate: schemas={0} ajv={1}" -f $schemaDir, $pinnedNodeModules)
        } else {
            Write-Host '    IstarKit pinned schema/AJV deps not installed locally (run: npm ci --prefix IstarKit); falling back to simulated validator'
        }
        node (Join-Path $root 'IstarKit/test/generator-regression.synthetic.test.js')
        if ($LASTEXITCODE -ne 0) { throw 'synthetic test failed: generator-regression.synthetic.test.js' }
        if ($depsPresent) {
            $v241SchemaDir = Join-Path $root 'IstarKit/test/schemas-v2.4.1'
            if (-not ((Test-Path -LiteralPath (Join-Path $v241SchemaDir 'opencode-schema.json') -PathType Leaf) -and
                    (Test-Path -LiteralPath (Join-Path $v241SchemaDir 'model-schema.json') -PathType Leaf))) {
                throw 'v2.4.1 schema gate: vendored schemas missing under IstarKit/test/schemas-v2.4.1/'
            }
            [Environment]::SetEnvironmentVariable('ISTARKIT_TEST_SCHEMA_DIR', $v241SchemaDir, 'Process')
            Write-Host ("    v2.4.1 schema gate: schemas={0} ajv={1}" -f $v241SchemaDir, $pinnedNodeModules)
            node (Join-Path $root 'IstarKit/test/generator-regression.synthetic.test.js') --require-schema
            if ($LASTEXITCODE -ne 0) { throw 'synthetic test failed: generator-regression.synthetic.test.js (v2.4.1 schema gate)' }
        } else {
            Write-Host '    v2.4.1 schema gate skipped: pinned deps not installed locally (see above)'
        }
        node (Join-Path $root 'IstarKit/test/fragment-drift.synthetic.test.js')
        if ($LASTEXITCODE -ne 0) { throw 'synthetic test failed: fragment-drift.synthetic.test.js' }
        & $checkAdapterTests
    } finally {
        foreach ($name in $names) {
            [Environment]::SetEnvironmentVariable($name, $saved[$name], 'Process')
        }
    }
}
$checkSkills = { pwsh -NoProfile -File Skills/validate-skills.ps1 }
# Legacy default only: Windows PowerShell 5.1 (deliberate, see header).
$checkIstarFormatLegacy = {
    powershell -NoProfile -ExecutionPolicy Bypass -File IstarFormat/Test-RepoDocs.ps1
}
# -Only istarformat: same script under pwsh, exactly as CI runs it.
$checkIstarFormatPwsh = { pwsh -NoProfile -File IstarFormat/Test-RepoDocs.ps1 }
$checkParse = {
    # Enumeration/read errors fail the check instead of silently
    # shrinking the sweep: a file that cannot be listed or read must
    # never look like a file that parsed fine.
    $sweepErrors = [System.Collections.Generic.List[string]]::new()
    try {
        $files = @(Get-ChildItem -LiteralPath $root -Recurse -Filter '*.ps1' -ErrorAction Stop |
            Where-Object { $_.FullName -notmatch '[\\/](node_modules|\.git|\.venv|Archive)[\\/]' })
    } catch {
        $sweepErrors.Add($_.Exception.Message)
        $files = @()
    }
    foreach ($file in $files) {
        $tokens = $null
        $errors = $null
        try {
            [void][System.Management.Automation.Language.Parser]::ParseFile($file.FullName, [ref]$tokens, [ref]$errors)
        } catch {
            $sweepErrors.Add("$($file.FullName): $($_.Exception.Message)")
            continue
        }
        if ($errors.Count -gt 0) { throw "parse error in $($file.FullName): $($errors[0].Message)" }
    }
    if ($sweepErrors.Count -gt 0) {
        throw ("parse sweep enumeration/read errors: " + ($sweepErrors -join '; '))
    }
    Write-Host ("    {0} PowerShell files parse" -f $files.Count)
}
$checkSecret = {
    # Reports file names only: a match is never printed, so no secret
    # value can leak into the log. Enumeration/read errors fail the
    # check instead of silently shrinking the sweep.
    $patterns = 'sk-[A-Za-z0-9]{20,}|nvapi-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----'
    # Documented fake fixtures, never real credentials: the IstarOC
    # test fake and the published AWS documentation example key (used
    # as a synthetic sentinel in IstarKit/test/safety.synthetic.test.js).
    $knownFakes = @('sk-abcdefghijklmnopqrstuvwxyz', 'AKIAIOSFODNN7EXAMPLE')
    $scopes = @('Skills', 'Agents', 'Plugins', 'MCPs', 'IstarKit', 'Editors', 'docs', 'IstarFormat', 'Tools', 'scripts', '.github', 'Research')
    $extensions = '.md', '.json', '.ts', '.tsx', '.js', '.py', '.ps1', '.toml', '.yml', '.yaml', '.txt', '.sh', '.jsx', '.mjs', '.cjs', '.xml', '.ini'
    $targets = @()
    foreach ($scope in $scopes) {
        $target = Join-Path $root $scope
        if (-not (Test-Path -LiteralPath $target)) { continue }
        $targets += , @{ Path = $target; Recurse = $true; Label = $scope }
    }
    # Root files (non-recursive) were a blind spot before this sweep
    # covered only named subdirectories.
    $targets += , @{ Path = $root; Recurse = $false; Label = 'root' }
    $sweepErrors = [System.Collections.Generic.List[string]]::new()
    $files = [System.Collections.Generic.List[object]]::new()
    foreach ($target in $targets) {
        try {
            if ($target['Recurse']) {
                $items = @(Get-ChildItem -LiteralPath $target['Path'] -Recurse -File -ErrorAction Stop)
            } else {
                $items = @(Get-ChildItem -LiteralPath $target['Path'] -File -ErrorAction Stop)
            }
        } catch {
            $sweepErrors.Add("$($target['Label']): $($_.Exception.Message)")
            continue
        }
        foreach ($item in $items) {
            if ($item.FullName -match '[\\/](node_modules|\.git|\.venv|Archive|dist)[\\/]') { continue }
            # Real env files only: .env, .env.* (including the legitimate
            # tracked .env.example), .envrc and *.env. A name merely
            # containing "env" (e.g. verify_env.sh, *-environments.md)
            # is scanned like any other file.
            if ($item.Name -match '^(\.env(\..+)?|\.envrc)$' -or $item.Name -match '\.env$') { continue }
            if ($item.Extension -notin $extensions) { continue }
            $files.Add($item)
        }
    }
    $hits = [System.Collections.Generic.List[string]]::new()
    foreach ($file in $files) {
        try {
            $sweepMatches = @(Select-String -LiteralPath $file.FullName -Pattern $patterns -ErrorAction Stop)
        } catch {
            $sweepErrors.Add("$($file.FullName): $($_.Exception.Message)")
            continue
        }
        foreach ($match in $sweepMatches) {
            # Suppress only when EVERY matched value is exactly a documented
            # fake: a line that merely contains a known fake must still fail
            # for any other secret-shaped value co-located on it. Re-run the
            # regex on the line: Select-String's MatchInfo.Matches can expose
            # only the first match of a line.
            $unknown = @([regex]::Matches($match.Line, $patterns) | Where-Object { $knownFakes -notcontains $_.Value })
            if ($unknown.Count -eq 0) { continue }
            $hits.Add($match.Path)
        }
    }
    if ($sweepErrors.Count -gt 0) {
        throw ("secret sweep enumeration/read errors: " + ($sweepErrors -join '; '))
    }
    # Fail-closed floor on the TOTAL scanned (per-scope skip above for a
    # missing scope stays): 0 files scanned means the sweep never ran.
    if ($files.Count -eq 0) {
        throw "secret sweep scanned 0 files (fail-closed floor; expected >0 files across scopes: $($scopes -join ', '), root)"
    }
    $hits = @($hits | Sort-Object -Unique)
    if ($hits.Count -gt 0) { throw ("possible secret in: " + ($hits -join ', ')) }
    Write-Host ("    no secret-like patterns found in scanned scopes ({0} files)" -f $files.Count)
}
$checkAgentsPortability = {
    # Distribution files only: Agents/AGENTS.md is deliberately excluded
    # (it documents the prohibited literals itself). Hits are reported as
    # path:line; the offending line is included so the hit can be fixed
    # in the owning file (this check never edits distribution files).
    # Fail-closed floor (same pattern as the parse/secret sweeps): enumera-
    # tion/read errors and a zero-file scan FAIL instead of passing as
    # "0 files free". Baseline on this machine: 21 distribution files.
    $distributionFiles = @()
    $sweepErrors = [System.Collections.Generic.List[string]]::new()
    $agentsDir = Join-Path $root 'Agents/agents'
    try {
        $distributionFiles += @(Get-ChildItem -LiteralPath $agentsDir -Filter '*.md' -File -ErrorAction Stop)
    } catch {
        $sweepErrors.Add("Agents/agents: $($_.Exception.Message)")
    }
    $agentsSkillsDir = Join-Path $root 'Agents/skills'
    try {
        $distributionFiles += @(Get-ChildItem -LiteralPath $agentsSkillsDir -Recurse -Filter 'SKILL.md' -File -ErrorAction Stop)
    } catch {
        $sweepErrors.Add("Agents/skills: $($_.Exception.Message)")
    }
    $patterns = 'S:\\|S:/|C:\\Users|C:/Users'
    $hits = @()
    try {
        $hits = @($distributionFiles | Select-String -Pattern $patterns -ErrorAction Stop |
            ForEach-Object { '{0}:{1}: {2}' -f $_.Path, $_.LineNumber, $_.Line.Trim() })
    } catch {
        $sweepErrors.Add($_.Exception.Message)
    }
    if ($sweepErrors.Count -gt 0) {
        throw ("Agents portability scan enumeration/read errors: " + ($sweepErrors -join '; '))
    }
    if ($hits.Count -gt 0) { throw ("machine-specific path literal in Agents distribution files: " + ($hits -join '; ')) }
    if ($distributionFiles.Count -eq 0) {
        throw "Agents portability scan found 0 distribution files (fail-closed floor; expected Agents/agents/*.md and Agents/skills/**/SKILL.md)"
    }
    Write-Host ("    {0} Agents distribution files free of machine-specific path literals" -f $distributionFiles.Count)
}
$checkIstarOCTypecheck = { npm --prefix Plugins/IstarOC run typecheck }
$checkIstarOCTests = { npm --prefix Plugins/IstarOC test }
# CI job `istar-control-panel` (ubuntu) runs a fresh `npm install` first;
# locally this level assumes node_modules is already present in
# Plugins/istar-control-panel and fails loudly (npm error) if it is not -
# same assumption as the istaroc checks above, no silent install.
$checkIstarControlPanelTypecheck = { npm --prefix Plugins/istar-control-panel run typecheck }
$checkIstarControlPanelTests = { npm --prefix Plugins/istar-control-panel test }
$checkIstarControlCompileall = {
    Assert-Uv
    Push-Location (Join-Path $root 'MCPs/Istar-Control')
    try { uv run python -m compileall -q istar_control } finally { Pop-Location }
}
$checkIstarControlLint = {
    Assert-Uv 'uvx'
    Push-Location (Join-Path $root 'MCPs/Istar-Control')
    try { uvx ruff check . } finally { Pop-Location }
}
$checkIstarControlTests = {
    Assert-Uv
    Push-Location (Join-Path $root 'MCPs/Istar-Control')
    try { uv run --extra test --extra wgc python -m pytest -q } finally { Pop-Location }
}
$checkIstarFormatSync = { node IstarFormat/Frontend/scripts/sync-web-assets.mjs --check }
$checkIstarFormatLab = {
    Push-Location (Join-Path $root 'IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab')
    try { npm run check } finally { Pop-Location }
}
$checkIstarFormatLint = {
    # V2 at error level only (E9/F821/F822/F823: syntax / undefined names)
    # in IstarFormat skills Python; frozen snapshot style is deliberately
    # not gated. Same uvx ruff pattern as the istar-control lint check.
    Assert-Uv 'uvx'
    Push-Location $root
    try { uvx ruff check --select E9,F821,F822,F823 $skillsFrozenRoot } finally { Pop-Location }
}
$checkIstarFormatPytest = {
    # Same four routes as the CI `istarformat` job, locally without writing
    # bytecode/cache. CI pip-installs pytest first; locally the user
    # environment is assumed to provide it, so fail loudly if it does not.
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        throw 'python not found on PATH - CI uses setup-python before this step; install Python (and pytest: python -m pip install pytest) and retry'
    }
    Invoke-WithoutBytecode {
        & python -m pytest --version *> $null
        if ($LASTEXITCODE -ne 0) {
            throw 'pytest is not available for the python on PATH - CI installs it with `python -m pip install pytest` before this step; install it the same way and retry'
        }
        # Derived from $skillsFrozenRoot (single layout source) with an explicit
        # guard: a moved Archive path fails with its name instead of a cryptic
        # pytest ENOENT.
        $frozenPyTests = @(
            (Join-Path $skillsFrozenRoot 'ui-ux-pro-max/scripts/tests'),
            (Join-Path $skillsFrozenRoot 'ui-styling/scripts/tests'),
            (Join-Path $skillsFrozenRoot 'design-system/scripts/tests/test_validate_tokens.py'),
            (Join-Path $skillsFrozenRoot 'brand/scripts/tests/test_sync_brand_to_tokens.py')
        )
        foreach ($frozenTest in $frozenPyTests) {
            if (-not (Test-Path -LiteralPath $frozenTest)) { throw "missing frozen test path $frozenTest - the Archive layout may have moved; see Archive/README.md" }
        }
        python -m pytest -q -p no:cacheprovider @frozenPyTests
        # Two pytest calls in one body: gate each, or the second would mask
        # a failure of the first through the shared $LASTEXITCODE.
        Assert-LastExit 'Archive pytest'
        # The live hub copies of the design-system tests: byte-identical test
        # logic, but they run against the CURRENT layout, so a reorganized
        # directory fails here instead of passing unnoticed in the Archive.
        python -m pytest -q -p no:cacheprovider Skills/design-system/references/tokens/scripts/tests Skills/design-system/references/brand/scripts/tests Skills/design-system/references/styling/scripts/tests Skills/claude-api/shared/preserved-thinking-migration/test_prefix_diff.py Skills/webapp-testing/scripts/tests/test_with_server.py Skills/antislop-human/tests/test_contrast_check.py Skills/antislop-pixel/tests/test_stdlib_scripts.py Skills/antislop-pixel/tests/test_doctor_and_freeze.py Skills/mcp/references/builder/scripts/tests/test_evaluation.py Skills/claude-api/shared/preserved-thinking-migration/test_drop_block_probe.py Skills/visual-artifacts/references/slack-gif/core/tests/test_gif_builder.py
        Assert-LastExit 'live pytest'
    }
}
$checkIstarFormatTuiPytest = {
    # Optional local coverage: tui-testing needs pywinpty/pyte on a real
    # desktop session (excluded in CI - see ci.yml). The pywinpty package
    # imports as `winpty` (as tui_driver.py imports it), pyte as `pyte`.
    # Absent deps are an explicit SKIP that counts as PASS, never silence:
    # CI istarformat SKIPs the same way. Present deps run the real tests.
    # Preferred interpreter: the skill-local venv
    # (Archive/IstarFormat-Skills-frozen-2026/tui-testing/.venv, gitignored, recreatable with
    # `py -3.12 -m venv Archive/IstarFormat-Skills-frozen-2026/tui-testing/.venv` then
    # `.venv\Scripts\python -m pip install pywinpty pyte pytest`) when it
    # exists; otherwise the system python on PATH. In CI the venv does not
    # exist, so the check SKIPs there exactly as before.
    $skillVenvPython = Join-Path $skillsFrozenRoot 'tui-testing/.venv/Scripts/python.exe'
    if (Test-Path -LiteralPath $skillVenvPython -PathType Leaf) {
        $tuiPython = $skillVenvPython
    }
    elseif (Get-Command python -ErrorAction SilentlyContinue) {
        $tuiPython = 'python'
    }
    else {
        Write-Host '    SKIP: tui-testing deps missing (pywinpty, pyte) — install locally to run'
        return
    }
    Invoke-WithoutBytecode {
        & $tuiPython -c "import winpty, pyte" *> $null
        if ($LASTEXITCODE -ne 0) {
            Write-Host '    SKIP: tui-testing deps missing (pywinpty, pyte) — install locally to run'
            $global:LASTEXITCODE = 0
            return
        }
        & $tuiPython -m pytest -q -p no:cacheprovider (Join-Path $skillsFrozenRoot 'tui-testing/tests')
    }
}
$checkNeuronTests = {
    # Research/Neuron declares pytest in its `dev` extra (pyproject.toml);
    # its pytest config sets testpaths/pythonpath/addopts (-q), and the
    # README verifies with `pytest tests -q`. `uv run` syncs the project's
    # own .venv (as CI/local normally would); nothing installed globally.
    Assert-Uv
    Invoke-WithoutBytecode {
        Push-Location (Join-Path $root 'Research/Neuron')
        try { uv run --extra dev python -m pytest -p no:cacheprovider } finally { Pop-Location }
    }
}
$checkAiderSyntax = {
    # Editors/Istar-Aider-Installer/test_syntax.ps1 never exits nonzero,
    # so gating on its exit code would be vacuous: capture its output
    # and pass only when BOTH OK markers are present. On failure the
    # captured output is included in the message (same throw pattern
    # as the kernel-sync check above).
    $aiderTest = Join-Path $root 'Editors/Istar-Aider-Installer/test_syntax.ps1'
    if (-not (Test-Path -LiteralPath $aiderTest -PathType Leaf)) {
        # Nested repo absent from this checkout: explicit SKIP that
        # counts as PASS (same convention as tui-testing), never silence.
        Write-Host '    SKIP: nested repo not present in this checkout (Editors/Istar-Aider-Installer/ missing)'
        $global:LASTEXITCODE = 0
        return
    }
    $output = & pwsh -NoProfile -File $aiderTest 2>&1 | ForEach-Object { "$_" }
    $text = $output -join "`n"
    foreach ($line in $output) { Write-Host ("    {0}" -f $line) }
    $missing = @()
    if ($text -notmatch 'INSTALLER SYNTAX OK') { $missing += 'INSTALLER SYNTAX OK' }
    if ($text -notmatch 'CONFIGURATOR SYNTAX OK') { $missing += 'CONFIGURATOR SYNTAX OK' }
    if ($missing.Count -gt 0) {
        throw ("Aider syntax test did not emit OK marker(s): {0}. Output:`n{1}" -f ($missing -join ', '), $text)
    }
    # Content gate passed; the inner script's exit code carries no
    # signal, so clear it for Invoke-Check's exit-code test.
    $global:LASTEXITCODE = 0
}
$checkFreeAIRoles = {
    # Read-only: Tools/FreeAI-Reference `validate:roles` only reads the
    # role configs/matrix. `validate:security` (dirty-worktree failure by
    # design) and `validate`/`generate:comparison` (write reports) are
    # deliberately excluded - see the header of this script.
    if (-not (Test-Path -LiteralPath (Join-Path $root 'Tools/FreeAI-Reference') -PathType Container)) {
        # Nested repo absent from this checkout: explicit SKIP that
        # counts as PASS (same convention as tui-testing), never silence.
        Write-Host '    SKIP: nested repo not present in this checkout (Tools/FreeAI-Reference/ missing)'
        $global:LASTEXITCODE = 0
        return
    }
    Push-Location $root
    try { npm --prefix Tools/FreeAI-Reference run validate:roles } finally { Pop-Location }
}

Push-Location $root
try {
    if ($Only -eq 'istarkit') {
        Invoke-Check 'IstarKit synthetic regressions' $checkIstarKitSynthetic
    } elseif ($Only -eq 'istarformat') {
        # CI job `istarformat`, in CI step order and with CI commands.
        Invoke-Check 'IstarFormat self-check' $checkIstarFormatPwsh
        Invoke-Check 'Skills validation' $checkSkills
        # No IstarKit contract tests here: manifest.test.js requires the
        # live opencode config, the gitignored fragment and global hidden
        # skills (see header). It still runs in default/hub/-Full locally.
        Invoke-Check 'IstarFormat web assets sync' $checkIstarFormatSync
        Invoke-Check 'IstarFormat Design Lab syntax check' $checkIstarFormatLab
        Invoke-Check 'IstarFormat Python lint (errors)' $checkIstarFormatLint
        Invoke-Check 'IstarFormat skills tests (pytest)' $checkIstarFormatPytest
        Invoke-Check 'IstarFormat tui-testing tests (pytest, optional)' $checkIstarFormatTuiPytest
    } elseif ($Only -eq 'istaroc') {
        Invoke-Check 'IstarOC typecheck' $checkIstarOCTypecheck
        Invoke-Check 'IstarOC tests' $checkIstarOCTests
    } elseif ($Only -eq 'istar-control') {
        Invoke-Check 'Istar-Control compileall' $checkIstarControlCompileall
        Invoke-Check 'Istar-Control lint' $checkIstarControlLint
        Invoke-Check 'Istar-Control tests' $checkIstarControlTests
    } elseif ($Only -eq 'istar-control-panel') {
        Invoke-Check 'Control panel typecheck' $checkIstarControlPanelTypecheck
        Invoke-Check 'Control panel tests' $checkIstarControlPanelTests
    } elseif ($Only -eq 'editors-tools') {
        Invoke-Check 'Aider installer syntax' $checkAiderSyntax
        Invoke-Check 'FreeAI role separation' $checkFreeAIRoles
    } elseif ($Only -eq 'neuron') {
        # Standalone only (see header): deliberately not part of -Full.
        Invoke-Check 'Neuron tests (uv run pytest)' $checkNeuronTests
    } elseif ($Only -eq 'hub') {
        # Hub checks only. The IstarFormat self-check is deliberately not
        # duplicated here: it belongs to the istarformat level (under pwsh,
        # as in CI); the legacy default below keeps it on PowerShell 5.1.
        Invoke-Check 'Agents kernel sync' $checkKernel
        Invoke-Check 'IstarKit contract tests' $checkManifest
        Invoke-Check 'Skills validation' $checkSkills
        Invoke-Check 'PowerShell parse sweep' $checkParse
        Invoke-Check 'Secret pattern sweep' $checkSecret
        Invoke-Check 'Agents portability scan' $checkAgentsPortability
    } elseif ($Only -ne '') {
        # Fail-closed dispatch: a future ValidateSet value added without a
        # branch above must fail here instead of silently running the
        # legacy default. '' (unset) falls through to the legacy else.
        throw "Unknown verify -Only level '$Only' (no dispatch branch)"
    } else {
        # Legacy default, unchanged: same checks, same order as before.
        Invoke-Check 'Agents kernel sync' $checkKernel
        Invoke-Check 'IstarKit contract tests' $checkManifest
        Invoke-Check 'Skills validation' $checkSkills
        Invoke-Check 'IstarFormat self-check' $checkIstarFormatLegacy
        Invoke-Check 'PowerShell parse sweep' $checkParse
        Invoke-Check 'Secret pattern sweep' $checkSecret
        Invoke-Check 'Agents portability scan' $checkAgentsPortability

        if ($Full) {
            Invoke-Check 'IstarOC typecheck' $checkIstarOCTypecheck
            Invoke-Check 'IstarOC tests' $checkIstarOCTests
            Invoke-Check 'Istar-Control compileall' $checkIstarControlCompileall
            Invoke-Check 'Istar-Control lint' $checkIstarControlLint
            Invoke-Check 'Istar-Control tests' $checkIstarControlTests
            Invoke-Check 'Control panel typecheck' $checkIstarControlPanelTypecheck
            Invoke-Check 'Control panel tests' $checkIstarControlPanelTests
            Invoke-Check 'Aider installer syntax' $checkAiderSyntax
            Invoke-Check 'FreeAI role separation' $checkFreeAIRoles
            # Checks the CI `istarformat` job runs but the legacy default
            # never did; their first three counterparts above (self-check
            # under PS 5.1, skills, manifest) are not duplicated here.
            Invoke-Check 'IstarFormat web assets sync' $checkIstarFormatSync
            Invoke-Check 'IstarFormat Design Lab syntax check' $checkIstarFormatLab
            Invoke-Check 'IstarFormat Python lint (errors)' $checkIstarFormatLint
            Invoke-Check 'IstarFormat skills tests (pytest)' $checkIstarFormatPytest
            Invoke-Check 'IstarFormat tui-testing tests (pytest, optional)' $checkIstarFormatTuiPytest
        }
    }
} finally {
    Pop-Location
}

Write-Host ''
$results | Format-Table -AutoSize
$failed = @($results | Where-Object Status -eq 'FAIL').Count
Write-Host ("  {0} checks, {1} failed" -f $results.Count, $failed) -ForegroundColor $(if ($failed) { 'Red' } else { 'Green' })
if ($failed -gt 0) { exit 1 }
exit 0
