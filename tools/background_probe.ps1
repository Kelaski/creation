# Checks that a background test copy of the game (BackgroundRun) leaves the PC alone: starts one,
# watches it for a few seconds, then ends it (only the process it started).
#   powershell -ExecutionPolicy Bypass -File tools\background_probe.ps1 [-Scene res://maps/test_arena.tscn] [-Seconds 10] [-Mode 1|onscreen|0]
# Prints PASS/FAIL lines and exits 0 when the game never took the foreground window and never
# confined or captured the mouse. -Mode 0 runs a normal copy (it WILL grab the mouse) to see the
# probe catch it.
param(
	[string]$Scene = "res://maps/test_arena.tscn",
	[int]$Seconds = 10,
	[string]$Mode = "1",
	[string]$Godot = "$HOME\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe"
)
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class BgProbe {
	[StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
	[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
	[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
	[DllImport("user32.dll")] public static extern bool GetClipCursor(out RECT r);
	[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
	public static uint ForegroundPid() { uint p; GetWindowThreadProcessId(GetForegroundWindow(), out p); return p; }
	public static string Clip() { RECT r; GetClipCursor(out r); return r.L + "," + r.T + "," + r.R + "," + r.B; }
	public static string Rect(IntPtr h) { RECT r; GetWindowRect(h, out r); return r.L + "," + r.T + "," + r.R + "," + r.B; }
}
"@
$clip0 = [BgProbe]::Clip()
$fg0 = [BgProbe]::ForegroundPid()
if ($Mode -eq "0") { Remove-Item Env:CREATION_BACKGROUND -ErrorAction SilentlyContinue } else { $env:CREATION_BACKGROUND = $Mode }
$p = Start-Process -FilePath $Godot -ArgumentList @("--path", "`"$project`"", $Scene) -PassThru
$stolen = 0; $grabbed = 0; $rect = ""
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end -and -not $p.HasExited) {
	if ([BgProbe]::ForegroundPid() -eq $p.Id) { $stolen++ }
	if ([BgProbe]::Clip() -ne $clip0) { $grabbed++ }
	$p.Refresh()
	if ($p.MainWindowHandle -ne [IntPtr]::Zero) { $rect = [BgProbe]::Rect($p.MainWindowHandle) }
	Start-Sleep -Milliseconds 100
}
$alive = -not $p.HasExited
if ($alive) { Stop-Process -Id $p.Id -Force }
Write-Output "INFO mode=$Mode foreground_before_pid=$fg0 clip_before=$clip0 game_window=$rect game_ran_whole_time=$alive"
$fail = 0
if ($stolen -gt 0) { Write-Output "FAIL the game held the foreground window in $stolen samples"; $fail = 1 } else { Write-Output "PASS the game never took the foreground window" }
if ($grabbed -gt 0) { Write-Output "FAIL the mouse was confined in $grabbed samples"; $fail = 1 } else { Write-Output "PASS the mouse was never confined or captured" }
if (-not $alive) { Write-Output "FAIL the game exited early (exit $($p.ExitCode))"; $fail = 1 }
exit $fail
