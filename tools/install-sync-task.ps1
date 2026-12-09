# Registers the "creation main sync" scheduled task on this PC: at sign-in and every 30 minutes,
# with no window, it fetches GitHub and fast-forwards the creation checkout's main (see sync-main.ps1).
#   powershell -ExecutionPolicy Bypass -File <clone>\tools\install-sync-task.ps1
# Works from the main checkout or any of its worktrees: the task always targets the main checkout.
# The task runs a copy kept outside the clone, so a fast-forward never rewrites the running script.
# Safe to rerun: it refreshes the copy and re-registers the task. Last result:
# %LOCALAPPDATA%\creation-main-sync\last-run.log
$ErrorActionPreference = "Stop"
$common = & git.exe -C $PSScriptRoot rev-parse --path-format=absolute --git-common-dir
if ($LASTEXITCODE -ne 0) { throw "not inside a git clone: $PSScriptRoot" }
$repo = Split-Path -Parent ($common.Trim() -replace "/", "\")
$dest = Join-Path $env:LOCALAPPDATA "creation-main-sync"
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item -Force (Join-Path $PSScriptRoot "sync-main.ps1") $dest
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dest "sync-main.ps1") -Repo $repo -Install
if ($LASTEXITCODE -ne 0) { throw "registering the task failed" }
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dest "sync-main.ps1") -Repo $repo
Write-Output ("first run: " + (Get-Content (Join-Path $dest "last-run.log") -Raw).Trim())
