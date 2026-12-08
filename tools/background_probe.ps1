# Checks that a background test copy of the game (tools/run_background.sh) leaves the PC alone:
# starts one through the same hidden-desktop helper, watches it for a few seconds, then ends it
# (only the processes it started).
#   powershell -ExecutionPolicy Bypass -File tools\background_probe.ps1 [-Scene res://maps/test_arena.tscn] [-Seconds 10] [-Direct]
# Prints PASS/FAIL lines and exits 0 when the game never took the foreground window, never showed a
# window on your desktop and never confined the mouse. -Direct starts it the old way (no hidden
# desktop: it WILL pop up and may take focus) to see the probe catch that.
param(
	[string]$Scene = "res://maps/test_arena.tscn",
	[int]$Seconds = 10,
	[switch]$Direct,
	[string]$Godot = "$HOME\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe"
)
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
Add-Type @"
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public static class BgProbe {
	[StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
	public delegate bool EnumProc(IntPtr h, IntPtr p);
	[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
	[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
	[DllImport("user32.dll")] public static extern bool GetClipCursor(out RECT r);
	[DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr p);
	[DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
	public static uint ForegroundPid() { uint p; GetWindowThreadProcessId(GetForegroundWindow(), out p); return p; }
	public static string Clip() { RECT r; GetClipCursor(out r); return r.L + "," + r.T + "," + r.R + "," + r.B; }
	// Visible top-level windows on this (your) desktop that belong to one of the given processes.
	public static int VisibleWindows(uint[] pids) {
		int n = 0;
		HashSet<uint> set = new HashSet<uint>(pids);
		EnumWindows(delegate(IntPtr h, IntPtr p) { uint pid; GetWindowThreadProcessId(h, out pid); if (set.Contains(pid) && IsWindowVisible(h)) n++; return true; }, IntPtr.Zero);
		return n;
	}
}
"@
# Only the game this probe starts: the direct process, or the helper's child.
function OurPids($launcher, $direct) {
	if ($direct) { return @([uint32]$launcher.Id) }
	@(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($launcher.Id) and Name like 'Godot%'" | ForEach-Object { [uint32]$_.ProcessId })
}
$clip0 = [BgProbe]::Clip()
$env:CREATION_BACKGROUND = "1"
$gargs = @("--path", "`"$project`"", $Scene)
if ($Direct) {
	$p = Start-Process -FilePath $Godot -ArgumentList $gargs -PassThru
} else {
	$bash = (Get-Command bash -ErrorAction SilentlyContinue).Source
	if (-not $bash) { $bash = "$env:ProgramFiles\Git\bin\bash.exe" }
	& $bash "$project/tools/run_background.sh" --prepare
	if ($LASTEXITCODE -ne 0) { Write-Output "FAIL could not build the hidden-desktop helper"; exit 1 }
	$p = Start-Process -FilePath "$project\.superpowers\bin\HiddenDesktop.exe" -ArgumentList (@("`"$Godot`"") + $gargs) -PassThru -WindowStyle Hidden
}
$stolen = 0; $shown = 0; $grabbed = 0; $ours = @()
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end -and -not $p.HasExited) {
	if ($ours.Count -eq 0) { $ours = @(OurPids $p $Direct) }
	if ($ours.Count -gt 0) {
		if ($ours -contains [BgProbe]::ForegroundPid()) { $stolen++ }
		if ([BgProbe]::VisibleWindows([uint32[]]$ours) -gt 0) { $shown++ }
	}
	if ([BgProbe]::Clip() -ne $clip0) { $grabbed++ }
	Start-Sleep -Milliseconds 50
}
$alive = -not $p.HasExited
$started = $ours.Count -gt 0
foreach ($id in $ours) { Stop-Process -Id $id -Force -ErrorAction SilentlyContinue }
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
Write-Output "INFO direct=$Direct game_pids=$($ours -join ',') clip_before=$clip0 ran_whole_time=$alive"
$fail = 0
if (-not $started) { Write-Output "FAIL no game process appeared"; $fail = 1 }
if ($stolen -gt 0) { Write-Output "FAIL the game held the foreground window in $stolen samples"; $fail = 1 } else { Write-Output "PASS the game never took the foreground window" }
if ($shown -gt 0) { Write-Output "FAIL a game window was visible on your desktop in $shown samples"; $fail = 1 } else { Write-Output "PASS no game window ever showed on your desktop" }
if ($grabbed -gt 0) { Write-Output "FAIL the mouse was confined in $grabbed samples"; $fail = 1 } else { Write-Output "PASS the mouse was never confined or captured" }
if (-not $alive) { Write-Output "FAIL the game exited early"; $fail = 1 }
exit $fail
