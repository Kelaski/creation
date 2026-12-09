# Keeps this PC's creation checkout on the latest main from GitHub, so both PCs stay in step.
#   -Repo <path>  the main checkout (install-sync-task.ps1 passes it)
#   -Install      registers the per-user scheduled task that runs this script
# Without -Install: one run. It always fetches origin. It fast-forwards only when the checkout
# is on main, and only with `git merge --ff-only origin/main`. It skips (and changes nothing) when
# the checkout is on another branch, is mid-merge or rebase, or has uncommitted changes to a file
# the incoming commits also change. Other uncommitted edits (local-only files) are carried along
# untouched. It never resets, stashes, deletes or touches other branches and worktrees.
# The last result is in last-run.log next to this script.
param([string]$Repo = "", [switch]$Install)
$ErrorActionPreference = "Stop"
$TaskName = "creation main sync"

if (-not $Repo) { $Repo = Join-Path $env:USERPROFILE "Documents\creation" }
$Repo = (Resolve-Path $Repo).Path

if ($Install) {
	$user = "$env:USERDOMAIN\$env:USERNAME"
	# conhost --headless: no console window, not even a flash.
	$action = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\conhost.exe" `
		-Argument "--headless powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Repo `"$Repo`""
	$triggers = @(
		(New-ScheduledTaskTrigger -AtLogOn -User $user),
		(New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(30) -RepetitionInterval (New-TimeSpan -Minutes 30))
	)
	$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
		-StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 5)
	$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
	Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $triggers -Settings $settings `
		-Principal $principal -Description "git fetch + fast-forward main in $Repo" -Force | Out-Null
	Write-Output "registered: $TaskName ($Repo)"
	exit 0
}

$log = Join-Path $PSScriptRoot "last-run.log"
$env:GIT_TERMINAL_PROMPT = "0"   # never ask for a sign-in from the background
$env:GCM_INTERACTIVE = "never"

function Save-Result([string]$text) {
	"$(Get-Date -Format s)  $text" | Out-File -Encoding utf8 $log
}

# Runs git with a timeout. Returns @{code; out; err}; throws only on a timeout.
function Invoke-Git([string]$arguments, [int]$seconds) {
	$info = New-Object System.Diagnostics.ProcessStartInfo
	$info.FileName = "git.exe"
	$info.Arguments = "-C `"$Repo`" $arguments"
	$info.UseShellExecute = $false
	$info.CreateNoWindow = $true
	$info.RedirectStandardOutput = $true
	$info.RedirectStandardError = $true
	$process = [System.Diagnostics.Process]::Start($info)
	$out = $process.StandardOutput.ReadToEndAsync()
	$err = $process.StandardError.ReadToEndAsync()
	if (-not $process.WaitForExit($seconds * 1000)) {
		# Takes git's child processes (git-remote-https) with it.
		& taskkill.exe /PID $process.Id /T /F | Out-Null
		throw "git $arguments timed out after $seconds s"
	}
	return @{ code = $process.ExitCode; out = $out.Result.Trim(); err = $err.Result.Trim() }
}

function Get-GitOutput([string]$arguments, [int]$seconds = 30) {
	$r = Invoke-Git $arguments $seconds
	if ($r.code -ne 0) { throw "git $arguments failed: $($r.err)" }
	return $r.out
}

function Get-Lines([string]$text) {
	if (-not $text) { return @() }
	return @($text -split "`r?`n" | Where-Object { $_ })
}

try {
	if (-not (Test-Path (Join-Path $Repo ".git"))) { Save-Result "skipped: no clone at $Repo"; exit 0 }
	Get-GitOutput "fetch --quiet origin" 120 | Out-Null

	$branch = (Invoke-Git "symbolic-ref --short -q HEAD" 30).out
	if ($branch -ne "main") { Save-Result "fetched; skipped: checkout is on '$branch', not main"; exit 0 }
	$gitDir = Get-GitOutput "rev-parse --absolute-git-dir"
	foreach ($marker in @("MERGE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD")) {
		if (Test-Path (Join-Path $gitDir $marker)) { Save-Result "fetched; skipped: a $marker is in progress"; exit 0 }
	}

	$behind = [int](Get-GitOutput "rev-list --count HEAD..origin/main")
	if ($behind -eq 0) { Save-Result "fetched; main is up to date"; exit 0 }
	$ahead = [int](Get-GitOutput "rev-list --count origin/main..HEAD")
	if ($ahead -gt 0) { Save-Result "fetched; skipped: local main has $ahead commit(s) not on GitHub"; exit 0 }

	# Uncommitted edits to a file the incoming commits also change: leave everything as is.
	$dirty = (Get-Lines (Get-GitOutput "diff --name-only HEAD")) + (Get-Lines (Get-GitOutput "diff --name-only --cached"))
	$incoming = Get-Lines (Get-GitOutput "diff --name-only HEAD origin/main")
	$clash = @($dirty | Sort-Object -Unique | Where-Object { $incoming -contains $_ })
	if ($clash.Count -gt 0) {
		Save-Result "fetched; skipped: $behind new commit(s) change files with uncommitted edits: $($clash -join ', ')"
		exit 0
	}

	$merge = Invoke-Git "merge --ff-only --quiet origin/main" 120
	if ($merge.code -ne 0) { Save-Result "fetched; skipped: fast-forward refused: $($merge.err)"; exit 0 }
	Save-Result "ok: fast-forwarded main by $behind commit(s) to $(Get-GitOutput 'rev-parse --short HEAD')"
} catch {
	Save-Result "error: $($_.Exception.Message)"
	exit 1
}
