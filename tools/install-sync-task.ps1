# Registers the "creation main sync" scheduled task on this PC: at sign-in and every 30 minutes,
# with no window, it fetches GitHub and fast-forwards the creation checkout's main (see sync-main.ps1).
#   powershell -ExecutionPolicy Bypass -File <clone>\tools\install-sync-task.ps1
# Works from the main checkout or any of its worktrees: the task always targets the main checkout.
# The task runs a copy kept outside the clone, so a fast-forward never rewrites the running script.
# The copy is in the user folder, not AppData: a new AppData folder made from inside the Claude app is
# private to that app, so the task would not find the script (and conhost still reports success).
# Safe to rerun: it refreshes the copy, re-registers the task, then starts the task itself and fails
# unless that run writes its log. Last result: %USERPROFILE%\.creation-main-sync\last-run.log
#   -Repo, -Dest, -TaskName   for tests/tools/sync_install_check.sh only
param([string]$Repo = "", [string]$Dest = "", [string]$TaskName = "creation main sync")
$ErrorActionPreference = "Stop"
if (-not $Repo) {
	$common = & git.exe -C $PSScriptRoot rev-parse --path-format=absolute --git-common-dir
	if ($LASTEXITCODE -ne 0) { throw "not inside a git clone: $PSScriptRoot" }
	$Repo = Split-Path -Parent ($common.Trim() -replace "/", "\")
}
if (-not $Dest) { $Dest = Join-Path $env:USERPROFILE ".creation-main-sync" }
New-Item -ItemType Directory -Force $Dest | Out-Null
Copy-Item -Force (Join-Path $PSScriptRoot "sync-main.ps1") $Dest
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Dest "sync-main.ps1") -Repo $Repo -TaskName $TaskName -Install
if ($LASTEXITCODE -ne 0) { throw "registering the task failed" }

# The task's own exit code proves nothing (conhost returns 0 even when the script is missing): wait for its log.
$log = Join-Path $Dest "last-run.log"
if (Test-Path $log) { Remove-Item $log }
Start-ScheduledTask -TaskName $TaskName
$clock = [System.Diagnostics.Stopwatch]::StartNew()
$idle = 0
while (-not (Test-Path $log)) {
	Start-Sleep -Milliseconds 500
	# Finished (not merely not started yet) without a log: it never ran the script.
	if ((Get-ScheduledTask -TaskName $TaskName).State -eq "Running") { $idle = 0 } else { $idle++ }
	if ($idle -gt 20 -or $clock.Elapsed.TotalMinutes -gt 25) {
		throw "the task is registered, but its run wrote no log at $log, so it is NOT syncing"
	}
}
Start-Sleep -Milliseconds 200
Write-Output ("first run by the task: " + (Get-Content $log -Raw).Trim())
