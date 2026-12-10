# cu-act.ps1 — acciones de mouse/teclado sobre Windows
# Uso: pwsh cu-act.ps1 -Action click -X 500 -Y 300
#       pwsh cu-act.ps1 -Action dclick -X 500 -Y 300
#       pwsh cu-act.ps1 -Action rclick -X 500 -Y 300
#       pwsh cu-act.ps1 -Action drag -X 200 -Y 300 -X2 600 -Y2 300
#       pwsh cu-act.ps1 -Action move -X 500 -Y 300
#       pwsh cu-act.ps1 -Action type -Text "hola mundo"
#       pwsh cu-act.ps1 -Action key -Text "^s"        (ctrl+s, ver docs SendKeys)
param(
  [Parameter(Mandatory)][ValidateSet("click","dclick","rclick","drag","move","type","key")][string]$Action,
  [int]$X = 0, [int]$Y = 0, [int]$X2 = 0, [int]$Y2 = 0,
  [string]$Text = "", [string]$Window = ""
)
$ErrorActionPreference = "Stop"
Add-Type @"
using System; using System.Runtime.InteropServices;
public class CuMouse {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint data, UIntPtr e);
  public const uint LD = 0x02, LU = 0x04, RD = 0x08, RU = 0x10;
  public static void Click(int x, int y) { SetCursorPos(x, y); System.Threading.Thread.Sleep(80); mouse_event(LD,0,0,0,UIntPtr.Zero); System.Threading.Thread.Sleep(60); mouse_event(LU,0,0,0,UIntPtr.Zero); }
  public static void DClick(int x, int y) { Click(x,y); System.Threading.Thread.Sleep(100); Click(x,y); }
  public static void RClick(int x, int y) { SetCursorPos(x,y); System.Threading.Thread.Sleep(80); mouse_event(RD,0,0,0,UIntPtr.Zero); System.Threading.Thread.Sleep(60); mouse_event(RU,0,0,0,UIntPtr.Zero); }
  public static void Drag(int x1,int y1,int x2,int y2) { SetCursorPos(x1,y1); System.Threading.Thread.Sleep(80); mouse_event(LD,0,0,0,UIntPtr.Zero); System.Threading.Thread.Sleep(150); SetCursorPos(x2,y2); System.Threading.Thread.Sleep(150); mouse_event(LU,0,0,0,UIntPtr.Zero); }
}
"@
if ($Window) { $wshell = New-Object -ComObject WScript.Shell; [void]$wshell.AppActivate($Window); Start-Sleep -Milliseconds 400 }
switch ($Action) {
  "click"  { [CuMouse]::Click($X, $Y) }
  "dclick" { [CuMouse]::DClick($X, $Y) }
  "rclick" { [CuMouse]::RClick($X, $Y) }
  "drag"   { [CuMouse]::Drag($X, $Y, $X2, $Y2) }
  "move"   { [CuMouse]::SetCursorPos($X, $Y) }
  "type"   { $ws = New-Object -ComObject WScript.Shell; $ws.SendKeys($Text) }
  "key"    { $ws = New-Object -ComObject WScript.Shell; $ws.SendKeys($Text) }
}
Start-Sleep -Milliseconds 400   # delay para que la UI responda (regla Anthropic)
[PSCustomObject]@{ ok = $true; action = $Action; x = $X; y = $Y }
