# cu-screenshot.ps1 — captura DPI-aware CON cursor visible
param([string]$OutPath = "$env:TEMP\cu-shot.png")
$ErrorActionPreference = "Stop"
Add-Type @"
using System.Runtime.InteropServices;
public class DpiHelper { [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }
"@
[void][DpiHelper]::SetProcessDPIAware()
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
$s = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $s.Width, $s.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($s.X, $s.Y, 0, 0, $bmp.Size)
# dibujar el cursor (CopyFromScreen no lo incluye)
$cur = [System.Windows.Forms.Cursor]::Position
[System.Windows.Forms.Cursor]::Current.Draw($g, [System.Drawing.Rectangle]::new($cur.X - $s.X, $cur.Y - $s.Y, [System.Windows.Forms.Cursor]::Current.Size.Width, [System.Windows.Forms.Cursor]::Current.Size.Height))
$g.Dispose()
$bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
[PSCustomObject]@{ ok = $true; path = $OutPath; width = $s.Width; height = $s.Height; cursorX = $cur.X; cursorY = $cur.Y }
