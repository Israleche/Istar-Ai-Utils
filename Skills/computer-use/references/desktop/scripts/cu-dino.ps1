# cu-dino.ps1 — juega chrome://dino sin vision: calibra por pixeles y salta por deteccion
param([int]$Seconds = 40)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing

function Get-Shot { param($path)
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($b.X, $b.Y, 0, 0, $bmp.Size); $g.Dispose()
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
}
function Count-Dark { param($bmp, $x0, $x1, $y0, $y1)
  $n = 0; for ($y = $y0; $y -le $y1; $y += 2) { for ($x = $x0; $x -le $x1; $x += 2) { $p = $bmp.GetPixel($x, $y); if ($p.R -lt 100 -and $p.G -lt 100 -and $p.B -lt 100) { $n++ } } }
  return $n
}

# 1. asegurar pagina del juego
$w = New-Object -ComObject WScript.Shell
[void]$w.AppActivate("Chrome"); Start-Sleep -Milliseconds 600
$w.SendKeys("^l"); Start-Sleep -Milliseconds 300
$w.SendKeys("chrome://dino{ENTER}"); Start-Sleep -Milliseconds 1500

# 2. calibracion: buscar la linea del suelo (run horizontal oscuro mas largo)
Get-Shot "$env:TEMP\dino-cal.png"
$bmp = [System.Drawing.Bitmap]::FromFile("$env:TEMP\dino-cal.png")
$bW = $bmp.Width; $bH = $bmp.Height
$bestY = 0; $bestRun = 0; $gx0 = 0; $gx1 = 0
for ($y = 200; $y -lt ($bH - 100); $y += 3) {
  $run = 0; $maxRun = 0; $sx = 0; $bx0 = 0; $bx1 = 0
  for ($x = 0; $x -lt $bW; $x += 2) {
    $p = $bmp.GetPixel($x, $y)
    if ($p.R -lt 100) { if ($run -eq 0) { $sx = $x }; $run++ } else { if ($run -gt $maxRun) { $maxRun = $run; $bx0 = $sx; $bx1 = $x }; $run = 0 }
  }
  if ($maxRun -gt $bestRun -and $maxRun -gt 200) { $bestRun = $maxRun; $bestY = $y; $gx0 = $bx0; $gx1 = $bx1 }
}
if ($bestY -eq 0) { $bmp.Dispose(); throw "no se encontro el suelo del juego (¿Chrome visible con el dino?)" }
# 3. dino: cluster oscuro a la izquierda del area (saltando el borde), sobre el suelo
$dinoX = 0
for ($x = ($gx0 + 25); $x -lt ($gx0 + 400); $x += 3) {
  if ((Count-Dark $bmp $x ($x+6) ($bestY-110) ($bestY-5)) -gt 25) { $dinoX = $x; break }
}
$bmp.Dispose()
"CALIB: suelo y=$bestY area x=$gx0..$gx1 dinoX=$dinoX run=$bestRun"
if ($dinoX -eq 0) { throw "dino no encontrado" }

# 4. click en el juego + SPACE para empezar
Add-Type @"
using System; using System.Runtime.InteropServices;
public class DK { [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint a,uint b,uint c,UIntPtr d); public static void Click(int x,int y){SetCursorPos(x,y);System.Threading.Thread.Sleep(80);mouse_event(0x02,0,0,0,UIntPtr.Zero);System.Threading.Thread.Sleep(60);mouse_event(0x04,0,0,0,UIntPtr.Zero);} }
"@
[void]$w.AppActivate("Chrome"); Start-Sleep -Milliseconds 400
[DK]::Click([int](($gx0 + $gx1) / 2), ($bestY - 60)); Start-Sleep -Milliseconds 400
$w.SendKeys(" "); Start-Sleep -Milliseconds 500

# 5. loop reactivo
$zx0 = $dinoX + 70; $zy0 = $bestY - 115; $zy1 = $bestY - 3
$jumps = 0; $t0 = Get-Date; $lock = (Get-Date).AddSeconds(-1)
"JUGANDO ${Seconds}s (zona x=$zx0..$($zx0+260) y=$zy0..$zy1)..."
while (((Get-Date) - $t0).TotalSeconds -lt $Seconds) {
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $fr = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($fr)
  $g.CopyFromScreen($b.X, $b.Y, 0, 0, $fr.Size); $g.Dispose()
  $n = 0
  for ($y = $zy0; $y -le $zy1; $y += 2) { for ($x = $zx0; $x -le ($zx0 + 260); $x += 2) { $p = $fr.GetPixel($x, $y); if ($p.R -lt 100 -and $p.G -lt 100 -and $p.B -lt 100) { $n++ } } }
  $fr.Dispose()
  if ($n -gt 35 -and (Get-Date) -gt $lock) { $w.SendKeys(" "); $jumps++; $lock = (Get-Date).AddMilliseconds(500) }
  Start-Sleep -Milliseconds 80
}
"FIN: $jumps saltos en ${Seconds}s"
Get-Shot "$env:TEMP\dino-final.png"
"captura final: $env:TEMP\dino-final.png"
