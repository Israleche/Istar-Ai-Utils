"""Headless unit tests for the render math (no console needed).

Runs the real functions from Agent-Tui.ps1 in-process and asserts ANSI
handling + row widths. Regression net for the chained `-replace`
precedence bug (comma binds tighter), which silently disabled all
stripping and left stale tails on short repainted rows.
"""

import os
import re
import shutil
import subprocess

# Frozen snapshot relocated (2026-12-09): walk up to the hub root (the
# ancestor containing IstarFormat/Proyectos-PS1-de-Ejemplo), then descend.
REPO = os.path.dirname(os.path.abspath(__file__))
while not os.path.isdir(os.path.join(REPO, "IstarFormat", "Proyectos-PS1-de-Ejemplo")):
    _parent = os.path.dirname(REPO)
    if _parent == REPO:
        break
    REPO = _parent
REPO = os.path.join(REPO, "IstarFormat")
SCRIPT = os.path.join(REPO, "Proyectos-PS1-de-Ejemplo", "Agent-Tui.ps1")

PWSH = shutil.which("pwsh") or os.path.expandvars(
    r"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
)

PROBE = r"""
$f = "__SCRIPT__"
$code = (Get-Content -LiteralPath $f | Where-Object { $_ -ne "Start-App" }) -join "`n"
Invoke-Expression $code
$fail = 0
function Check($name, $cond) {
    if ($cond) { Write-Output ("ok " + $name) }
    else { Write-Output ("FAIL " + $name); $script:fail++ }
}
$e = [string][char]27
$b = [string][char]7
Check "sgr-strip" ((Remove-Ansi ($e + "[38;2;92;156;245mX" + $e + "[0m")) -eq "X")
Check "osc-strip" ((Remove-Ansi ($e + "]9;4;1;50" + $b)) -eq "")
Check "plain-keeps" ((Remove-Ansi "hello") -eq "hello")
$Script:Scr.W = 100
$row = Fit-Row -Row ((Style-Text -Text "hi" -Fg "#5c9cf5" -Fallback "Blue"))
Check "fit-width" ((Get-VisibleLength $row) -eq 100)
Check "wrap-basic" ((Wrap-Text -Text "aa bb cc" -Width 5).Count -eq 2)
Check "wrap-plain" (((Wrap-Text -Text "hello world" -Width 80) -join "|") -eq "hello world")
Check "spinnersets" ($Script:SpinnerSets.Count -ge 7)
$fr = @(); foreach ($k in $Script:SpinnerSets.Keys) { $fr += $Script:SpinnerSets[$k].Frames }
Write-Output ("FRAMES:" + ($fr -join ""))
$logo = Get-LogoRows
$ws = @($logo | ForEach-Object { (Get-VisibleLength $_) })
Check "logorows" ($logo.Count -eq 5)
Write-Output ("LOGOW:" + (($ws | Select-Object -Unique) -join ","))
if ($fail -eq 0) { Write-Output "ALL-OK" } else { exit 1 }
""".replace("__SCRIPT__", SCRIPT)


def test_render_math_headless():
    proc = subprocess.run(
        [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", PROBE],
        capture_output=True,
        timeout=120,
    )
    out = proc.stdout.decode("utf-8", errors="replace") + proc.stderr.decode(
        "utf-8", errors="replace"
    )
    assert "ALL-OK" in out, out
    assert proc.returncode == 0, out
    m = re.search(r"^FRAMES:(.*)$", out, re.M)
    assert m and m.group(1), "no spinner frames captured"
    import unicodedata

    # Ambiguous (A) renders 1 col on Western terminals (conhost/WT) and is
    # allowed; Wide/Fullwidth (W/F) breaks columns and is rejected.
    for ch in m.group(1):
        assert unicodedata.east_asian_width(ch) != "W", ch
        assert unicodedata.east_asian_width(ch) != "F", ch
    lw = re.search(r"^LOGOW:(.*)$", out, re.M).group(1)
    assert "," not in lw, "logo rows differ in width: " + lw
