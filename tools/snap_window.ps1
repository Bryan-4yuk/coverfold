# Capture one window (even if covered) to a PNG with PrintWindow(PW_RENDERFULLCONTENT). Dev/test helper.
param([int]$ProcessId, [string]$Out)
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class Snap {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  public struct RECT { public int L,T,R,B; } }
'@
[Snap]::SetProcessDPIAware() | Out-Null
$r = New-Object Snap+RECT
for ($i = 0; $i -lt 20; $i++) {   # wait for the real app window, not a tiny helper window
  $h = (Get-Process -Id $ProcessId).MainWindowHandle
  [Snap]::GetWindowRect($h, [ref]$r) | Out-Null
  if (($r.R - $r.L) -gt 600) { break }
  Start-Sleep -Milliseconds 500
}
$bmp = New-Object Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
$g = [Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc()
[Snap]::PrintWindow($h, $dc, 2) | Out-Null
$g.ReleaseHdc($dc); $g.Dispose(); $bmp.Save($Out); $bmp.Dispose()
"saved $Out ($($r.R - $r.L)x$($r.B - $r.T))"

