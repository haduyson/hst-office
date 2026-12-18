param(
    [string]$Root = 'D:\hst-test\autocorrect-opt',
    [string]$Msi = '',
    [string]$Before = 'C:\Program Files\HSTOffice\program\soffice.exe',
    [string]$Scales = '100,125,150',
    [string]$Letter = '',
    [string]$ButtonXY = '',
    [string]$TabXY = ''
)
# HST Office AutoCorrect switches and the AutoCorrect Options button: real screenshots in the console session.
# The new build runs from an administrative image (msiexec /a, nothing installed) with its own profile; only the
# soffice processes started here are stopped (by PID). The display returns to 100 % at the end.
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class HstAcWin32 {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, IntPtr extra);
  public static void AltTap() { keybd_event(0x12, 0, 0, IntPtr.Zero); System.Threading.Thread.Sleep(80); keybd_event(0x12, 0, 2, IntPtr.Zero); }
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, IntPtr e);
  [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
  [StructLayout(LayoutKind.Sequential)] public struct LUID { public uint Low; public int High; }
  [StructLayout(LayoutKind.Sequential)] public struct Hdr { public int type; public uint size; public LUID adapter; public uint id; }
  [StructLayout(LayoutKind.Sequential)] public struct GetScale { public Hdr h; public int min; public int cur; public int max; }
  [StructLayout(LayoutKind.Sequential)] public struct SetScale { public Hdr h; public int rel; }
  [DllImport("user32.dll")] public static extern int GetDisplayConfigBufferSizes(uint f, out uint p, out uint m);
  [DllImport("user32.dll")] public static extern int QueryDisplayConfig(uint f, ref uint p, byte[] pa, ref uint m, byte[] ma, IntPtr t);
  [DllImport("user32.dll")] public static extern int DisplayConfigGetDeviceInfo(ref GetScale g);
  [DllImport("user32.dll")] public static extern int DisplayConfigSetDeviceInfo(ref SetScale s);
  static readonly int[] Steps = {100,125,150,175,200,225,250,300,350,400,450,500};
  public static string Scale(int percent) {
    uint np, nm; if (GetDisplayConfigBufferSizes(2, out np, out nm) != 0) return "buffer sizes failed";
    byte[] pa = new byte[72 * np]; byte[] ma = new byte[64 * nm];
    if (QueryDisplayConfig(2, ref np, pa, ref nm, ma, IntPtr.Zero) != 0) return "query failed";
    LUID a; a.Low = BitConverter.ToUInt32(pa, 0); a.High = BitConverter.ToInt32(pa, 4); uint src = BitConverter.ToUInt32(pa, 8);
    GetScale g = new GetScale(); g.h.type = -3; g.h.size = (uint)Marshal.SizeOf(typeof(GetScale)); g.h.adapter = a; g.h.id = src;
    if (DisplayConfigGetDeviceInfo(ref g) != 0) return "get failed";
    int rec = Array.IndexOf(Steps, 100) - g.min; int want = Array.IndexOf(Steps, percent) - rec;
    if (want < g.min || want > g.max) return "out of range";
    SetScale s = new SetScale(); s.h.type = -4; s.h.size = (uint)Marshal.SizeOf(typeof(SetScale)); s.h.adapter = a; s.h.id = src; s.rel = want;
    return DisplayConfigSetDeviceInfo(ref s) == 0 ? "ok" : "set failed";
  }
}
'@
[HstAcWin32]::SetProcessDpiAwarenessContext([IntPtr](-4)) | Out-Null  # per-monitor v2: real pixels in shots

New-Item -ItemType Directory -Force -Path $Root | Out-Null
Set-Content -LiteralPath (Join-Path $Root '.hst-owner') -Value 'fullstack-developer feat/autocorrect-options-1.0.5' -Encoding UTF8
$Log = Join-Path $Root 'shots-log.txt'
$ShotDir = Join-Path $Root 'shots'
New-Item -ItemType Directory -Force -Path $ShotDir | Out-Null
function Log([string]$m) { Add-Content -LiteralPath $Log -Value ('{0} {1}' -f (Get-Date -Format 'HH:mm:ss'), $m) -Encoding UTF8 }
function Shot([string]$name) {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap($b.Width, $b.Height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $bmp.Save((Join-Path $ShotDir ($name + '.png')), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose(); Log "shot $name ($($b.Width)x$($b.Height))"
}
function Keys([string]$k, [int]$ms = 600) { [System.Windows.Forms.SendKeys]::SendWait($k); Start-Sleep -Milliseconds $ms }
$Desk = [System.Windows.Automation.AutomationElement]::RootElement
$TreeDesc = [System.Windows.Automation.TreeScope]::Descendants
$TreeChildren = [System.Windows.Automation.TreeScope]::Children
function Find-Name($scope, [string]$name) {
    $c = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $name)
    foreach ($e in $scope.FindAll($TreeDesc, $c)) { if (-not $e.Current.IsOffscreen) { return $e } }
    return $null
}
function Click-El($el) {
    $r = $el.Current.BoundingRectangle
    $x = [int]($r.X + $r.Width / 2); $y = [int]($r.Y + $r.Height / 2)
    [HstAcWin32]::SetCursorPos($x, $y) | Out-Null; Start-Sleep -Milliseconds 150
    [HstAcWin32]::mouse_event(2, 0, 0, 0, [IntPtr]::Zero); [HstAcWin32]::mouse_event(4, 0, 0, 0, [IntPtr]::Zero)
    Start-Sleep -Milliseconds 900
}
function Click-Name($scope, [string]$name) {
    $e = $null
    for ($i = 0; $i -lt 6 -and -not $e; $i++) { $e = Find-Name $scope $name; if (-not $e) { Start-Sleep -Seconds 1 } }
    if ($e) { Click-El $e; Log "clicked '$name'"; return $true }
    Log "NOT FOUND '$name'"; return $false
}
function Writer-Window([int]$procId) {
    for ($i = 0; $i -lt 90; $i++) {
        foreach ($w in $Desk.FindAll($TreeChildren, [System.Windows.Automation.Condition]::TrueCondition)) {
            if ($w.Current.ProcessId -eq $procId -and $w.Current.Name -match 'HST Writer') { return $w }
        }
        Start-Sleep -Seconds 2
    }
    return $null
}
function Start-Writer([string]$exe, [string]$profileDir) {
    $url = 'file:///' + ($profileDir -replace '\\', '/')
    $p = Start-Process -FilePath $exe -ArgumentList @("-env:UserInstallation=$url", '--norestore', '--nologo', '--writer') -PassThru
    Start-Sleep -Seconds 6
    $bin = $null
    for ($i = 0; $i -lt 30 -and -not $bin; $i++) {
        $bin = Get-CimInstance Win32_Process -Filter "Name='soffice.bin'" | Where-Object { $_.CommandLine -like "*$url*" } | Select-Object -First 1
        if (-not $bin) { Start-Sleep -Seconds 1 }
    }
    $procId = if ($bin) { [int]$bin.ProcessId } else { $p.Id }
    Start-Sleep -Seconds 4
    # first start of a profile: the welcome window
    foreach ($t in $Desk.FindAll($TreeChildren, [System.Windows.Automation.Condition]::TrueCondition)) {
        if ($t.Current.ProcessId -eq $procId) { Log ("top window: '" + $t.Current.Name + "'") }
        if ($t.Current.ProcessId -eq $procId -and $t.Current.Name -match 'chào đón') {
            [HstAcWin32]::SetForegroundWindow([IntPtr]$t.Current.NativeWindowHandle) | Out-Null
            Start-Sleep -Milliseconds 500; Keys '{ESC}' 1500; Log 'closed welcome'
        }
    }
    $w = Writer-Window $procId
    if ($w) {
        [HstAcWin32]::ShowWindow([IntPtr]$w.Current.NativeWindowHandle, 3) | Out-Null
        [HstAcWin32]::SetForegroundWindow([IntPtr]$w.Current.NativeWindowHandle) | Out-Null
        Start-Sleep -Seconds 3
    }
    if ($w) {
        for ($i = 0; $i -lt 10; $i++) {
            $wel = Find-Name $w 'HST Office chào đón bạn'
            if ($wel) {
                [HstAcWin32]::SetForegroundWindow([IntPtr]$wel.Current.NativeWindowHandle) | Out-Null
                Start-Sleep -Milliseconds 500; Keys '{ESC}' 2000; Log 'closed welcome'; break
            }
            Start-Sleep -Seconds 1
        }
        [HstAcWin32]::SetForegroundWindow([IntPtr]$w.Current.NativeWindowHandle) | Out-Null
        Start-Sleep -Seconds 3
    }
    Log "started $exe pid=$procId window=$([bool]$w)"
    return @{ Pid = $procId; Win = $w; Profile = $profileDir }
}
function Stop-Writer($s) {
    # close the window and answer "Không lưu" so the profile is written; stop the own PID only if it hangs
    if ($s.Win) { [HstAcWin32]::SetForegroundWindow([IntPtr]$s.Win.Current.NativeWindowHandle) | Out-Null }
    Keys '%{F4}' 2500
    $dlg = Find-Name $Desk 'Không lưu'
    if (-not $dlg) { $dlg = Find-Name $Desk "Don't Save" }
    if ($dlg) { Click-El $dlg }
    for ($i = 0; $i -lt 20; $i++) { if (-not (Get-Process -Id $s.Pid -ErrorAction SilentlyContinue)) { break }; Start-Sleep -Seconds 1 }
    if (Get-Process -Id $s.Pid -ErrorAction SilentlyContinue) { Stop-Process -Id $s.Pid -Force; Log "stopped own pid $($s.Pid)" }
    Start-Sleep -Seconds 2
}
function Dump-Names($el, [int]$max = 60) {
    $n = 0
    foreach ($e in $el.FindAll($TreeDesc, [System.Windows.Automation.Condition]::TrueCondition)) {
        if ($e.Current.Name) { Log ("  uia: " + $e.Current.ControlType.ProgrammaticName + " '" + $e.Current.Name + "'"); $n++ }
        if ($n -ge $max) { break }
    }
}
function Review-Menu($s, [string]$tag) {
    if (-not (Find-Name $s.Win 'Xem lại')) { Log 'uia names of the window:'; Dump-Names $s.Win }
    Click-Name $s.Win 'Xem lại' | Out-Null
    Shot "$tag-review-tab"
    Click-Name $s.Win 'Tự sửa' | Out-Null
    Start-Sleep -Milliseconds 800
    Shot "$tag-tu-sua-menu"
}

# ---- the build: administrative image ----
$Img = Join-Path $Root 'img'
$Exe = Get-ChildItem -Path $Img -Recurse -Filter soffice.exe -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $Exe -and $Msi) {
    $p = Start-Process msiexec.exe -ArgumentList @('/a', "`"$Msi`"", '/qn', "TARGETDIR=`"$Img`"") -Wait -PassThru
    Log "msiexec /a exit $($p.ExitCode)"
    $Exe = Get-ChildItem -Path $Img -Recurse -Filter soffice.exe -ErrorAction SilentlyContinue | Select-Object -First 1
}
if (-not $Exe) { Log 'no soffice.exe in the image'; exit 3 }
Log "new build: $($Exe.FullName)"

try {
    # ---- before: the installed rc build, 100 % ----
    Log ('scale 100: ' + [HstAcWin32]::Scale(100)); Start-Sleep -Seconds 4
    if (Test-Path -LiteralPath $Before) {
        $old = Join-Path $Root 'profile-before'
        Remove-Item -LiteralPath $old -Recurse -Force -ErrorAction SilentlyContinue
        $s = Start-Writer $Before $old
        if ($s.Win) {
            [HstAcWin32]::AltTap(); Start-Sleep -Milliseconds 900; Keys 'R' 1200; Shot 'before-100-review-tab'
            Keys '{ESC}' 500; Keys '{ESC}' 500; Keys '1. abc{ENTER}' 1500; Shot 'before-100-typed'
        }
        Stop-Writer $s
    }
    # ---- after: the new build, one profile for every scale (the switch must survive restarts) ----
    $prof = Join-Path $Root 'profile-after'
    Remove-Item -LiteralPath $prof -Recurse -Force -ErrorAction SilentlyContinue
    $first = $true
    $xy = @{}
    foreach ($pair in ($ButtonXY -split ';')) { if ($pair -match '^(\d+)=(\d+),(\d+)$') { $xy[$Matches[1]] = @([int]$Matches[2], [int]$Matches[3]) } }
    foreach ($pct in ($Scales -split ',')) {
        Log ("scale ${pct}: " + [HstAcWin32]::Scale([int]$pct)); Start-Sleep -Seconds 5
        $s = Start-Writer $Exe.FullName $prof
        if (-not $s.Win) { Stop-Writer $s; continue }
        # Xem lại by its KeyTip (R), as a keyboard user opens it
        Start-Sleep -Seconds 3
        # the previous instance was stopped by PID, so the next start asks to send an error report: "Không"
        Keys '{ESC}' 1500
        $txy = @{}
        foreach ($pair in ($TabXY -split ';')) { if ($pair -match '^(\d+)=(\d+),(\d+)$') { $txy[$Matches[1]] = @([int]$Matches[2], [int]$Matches[3]) } }
        if ($txy.ContainsKey($pct)) {
            [HstAcWin32]::SetCursorPos($txy[$pct][0], $txy[$pct][1]) | Out-Null; Start-Sleep -Milliseconds 300
            [HstAcWin32]::mouse_event(2, 0, 0, 0, [IntPtr]::Zero); [HstAcWin32]::mouse_event(4, 0, 0, 0, [IntPtr]::Zero)
            Start-Sleep -Seconds 1; Shot "after-$pct-review-tab"
        }
        [HstAcWin32]::AltTap(); Start-Sleep -Milliseconds 1800; Keys 'R' 2000
        Shot "after-$pct-review-keytips"
        if ($Letter) {
            Keys $Letter 2500
            Shot "after-$pct-tu-sua-menu"
            if ($first) { Keys '{UP}' 400; Keys '{ENTER}' 1200; Log 'turned lists on'; $first = $false } else { Keys '{ESC}' 600 }
        }
        Keys '{ESC}' 500; Keys '{ESC}' 500
        Keys '1. abc{ENTER}' 2000
        Shot "after-$pct-list-and-button"
        if ($xy.ContainsKey($pct)) {
            [HstAcWin32]::SetCursorPos($xy[$pct][0], $xy[$pct][1]) | Out-Null; Start-Sleep -Milliseconds 300
            [HstAcWin32]::mouse_event(2, 0, 0, 0, [IntPtr]::Zero); [HstAcWin32]::mouse_event(4, 0, 0, 0, [IntPtr]::Zero)
            Start-Sleep -Milliseconds 1500; Shot "after-$pct-button-menu"
            Keys '{DOWN}' 400; Keys '{ENTER}' 1500; Shot "after-$pct-undone"
        }
        Keys 'x' 800; Shot "after-$pct-typing-goes-on"
        Keys '{ENTER}- abc{ENTER}' 2000; Shot "after-$pct-bullets-button"
        Stop-Writer $s
    }
} finally {
    Log ('scale back to 100: ' + [HstAcWin32]::Scale(100))
}
Log 'done'
