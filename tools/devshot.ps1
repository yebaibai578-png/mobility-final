# Helper: capture / click inside the already-open WeChat DevTools window.
# Must be DPI-aware: on a 2560x1600 screen a DPI-unaware process only captures
# the top-left 1280x800 quadrant.
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class DevShot {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int n);
  [DllImport("user32.dll")] public static extern void SwitchToThisWindow(IntPtr hWnd, bool alt);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string cls, string title);
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, System.Text.StringBuilder sb, int n);
  public static IntPtr FindByTitle(string needle) {
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, l) => {
      if (!IsWindowVisible(h)) return true;
      var sb = new System.Text.StringBuilder(256);
      GetWindowText(h, sb, 256);
      if (sb.ToString().Contains(needle)) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint flags, uint dx, uint dy, uint data, UIntPtr extraInfo);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
"@
[DevShot]::SetProcessDPIAware() | Out-Null

function Get-DevWindow {
  $p = Get-Process | Where-Object { $_.ProcessName -match 'devtools|微信' -and $_.MainWindowTitle -ne '' } | Select-Object -First 1
  if ($p) { return $p }
  # 有时进程的主窗口标题为空，按窗口标题找
  $h = [DevShot]::FindByTitle("kaoqi")
  if ($h -ne [IntPtr]::Zero) {
    return [pscustomobject]@{ MainWindowHandle = $h; ProcessName = '微信开发者工具' }
  }
  throw 'DevTools window not found'
}

function Focus-Dev {
  $p = Get-DevWindow
  $h = $p.MainWindowHandle
  [DevShot]::ShowWindow($h, 9) | Out-Null
  [DevShot]::SetForegroundWindow($h) | Out-Null
  [DevShot]::SwitchToThisWindow($h, $true)
  Start-Sleep -Milliseconds 500
}

function Capture-Full([string]$out) {
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen(0, 0, 0, 0, (New-Object System.Drawing.Size $b.Width, $b.Height))
  $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
}

# Simulator phone area in 2560x1600 screen coordinates (a little margin around it)
$script:SimBox = @{ X = 1490; Y = 140; W = 740; H = 1190 }

function Capture-Sim([string]$out) {
  Focus-Dev
  $full = Join-Path $env:TEMP 'dev_full_tmp.png'
  Capture-Full $full
  $src = [System.Drawing.Image]::FromFile($full)
  $rect = New-Object System.Drawing.Rectangle($script:SimBox.X, $script:SimBox.Y, $script:SimBox.W, $script:SimBox.H)
  $crop = New-Object System.Drawing.Bitmap($script:SimBox.W, $script:SimBox.H)
  $g = [System.Drawing.Graphics]::FromImage($crop)
  $g.DrawImage($src, (New-Object System.Drawing.Rectangle(0, 0, $script:SimBox.W, $script:SimBox.H)), $rect, [System.Drawing.GraphicsUnit]::Pixel)
  $crop.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $crop.Dispose(); $src.Dispose()
}

function Click([int]$x, [int]$y, [int]$waitMs = 800) {
  [DevShot]::SetCursorPos($x, $y) | Out-Null
  Start-Sleep -Milliseconds 150
  [DevShot]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
  Start-Sleep -Milliseconds 70
  [DevShot]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
  Start-Sleep -Milliseconds $waitMs
}
