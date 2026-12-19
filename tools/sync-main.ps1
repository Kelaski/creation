# Keeps this PC's creation checkout on the latest main from GitHub, so both PCs stay in step.
#   -Repo <path>  the main checkout (install-sync-task.ps1 passes it)
#   -Install      registers the per-user scheduled task that runs this script
# Without -Install: one run. It always fetches origin. It fast-forwards only when the checkout
# is on main, and only with `git merge --ff-only origin/main`. It skips (and changes nothing) when
# the checkout is on another branch, is mid-merge or rebase, or has uncommitted changes to a file
# the incoming commits also change. Other uncommitted edits (local-only files) are carried along
# untouched. It never resets, stashes or touches other branches and worktrees.
# An untracked file where the incoming commits add one also blocks git. It is replaced only when it
# holds the same text, or is a .uid file (Godot makes those up by itself); any other one stays.
# Whenever main can't move, or GitHub wasn't reached for a day, a Windows notice says why. It stays up
# until dismissed and comes back every 4 hours until main moves again.
# Next to this script: last-run.log (last result) and sync.log (updates, problems, replaced files).
#   -NoticeFile <path>  writes notices there instead of showing them (tests/tools/sync_main_check.sh)
param([string]$Repo = "", [switch]$Install, [string]$NoticeFile = "",
	[string]$TaskName = "creation main sync")
$ErrorActionPreference = "Stop"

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
		-StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 25)
	$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
	Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $triggers -Settings $settings `
		-Principal $principal -Description "git fetch + fast-forward main in $Repo" -Force | Out-Null
	Write-Output "registered: $TaskName ($Repo)"
	exit 0
}

$log = Join-Path $PSScriptRoot "last-run.log"
$env:GIT_TERMINAL_PROMPT = "0"   # never ask for a sign-in from the background
$env:GCM_INTERACTIVE = "never"

$history = Join-Path $PSScriptRoot "sync.log"
$noticeState = Join-Path $PSScriptRoot "notice-shown"   # exists while a problem is open: what was last shown
$lastFetch = Join-Path $PSScriptRoot "last-fetch"       # its time is the last time GitHub was reached

function Save-Result([string]$text) {
	"$(Get-Date -Format s)  $text" | Out-File -Encoding utf8 $log
}

function Add-History([string]$text) {
	$lines = @()
	if (Test-Path $history) { $lines = @(Get-Content -Encoding utf8 $history | Select-Object -Last 500) }
	$lines + "$(Get-Date -Format s)  $text" | Out-File -Encoding utf8 $history
}

# A Windows notice. A sticky one stays on screen until dismissed (and is in the notification center).
function Show-Notice([string]$kind, [string]$title, [string]$text) {
	if ($NoticeFile) { "$kind $title | $text" | Out-File -Append -Encoding utf8 $NoticeFile; return }
	try {
		[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
		[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
		$sticky = ""
		$buttons = ""
		if ($kind -eq "NOTICE") {
			$sticky = ' scenario="reminder"'
			$buttons = '<actions><action activationType="system" arguments="dismiss" content="OK"/></actions>'
		}
		$xml = New-Object Windows.Data.Xml.Dom.XmlDocument
		$xml.LoadXml("<toast$sticky><visual><binding template=`"ToastGeneric`"><text>$([Security.SecurityElement]::Escape($title))</text>" +
			"<text>$([Security.SecurityElement]::Escape($text))</text></binding></visual>$buttons</toast>")
		$toast = New-Object Windows.UI.Notifications.ToastNotification $xml
		$toast.Tag = "main-sync"   # a new one replaces the old one
		$app = "{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"
		[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show($toast)
	} catch {
		Add-History "could not show a notice: $($_.Exception.Message)"
	}
}

# Main can't move. $problem names what is in the way; $detail is the rest of the log line.
function Save-Problem([string]$problem, [string]$detail = "") {
	Save-Result "fetched; skipped: $problem$detail"
	$shown = $null
	if (Test-Path $noticeState) { $shown = Get-Item $noticeState }
	if ($shown -and (Get-Content -Raw -Encoding utf8 $noticeState).Trim() -eq $problem -and
		$shown.LastWriteTime -gt (Get-Date).AddHours(-4)) { return }
	$problem | Out-File -Encoding utf8 $noticeState
	Add-History "PROBLEM: $problem$detail"
	Show-Notice "NOTICE" "creation: main is not updating" $problem
}

function Save-Good([string]$text) {
	Save-Result $text
	if (Test-Path $noticeState) {
		Remove-Item $noticeState
		Add-History "FIXED: $text"
		Show-Notice "FIXED" "creation: main is updating again" $text
	}
}

# Runs git with a timeout. Returns @{code; out; err}; throws only on a timeout.
function Invoke-Git([string]$arguments, [int]$seconds) {
	$info = New-Object System.Diagnostics.ProcessStartInfo
	$info.FileName = "git.exe"
	$info.Arguments = "-C `"$Repo`" -c core.quotepath=off $arguments"
	$info.StandardOutputEncoding = [System.Text.Encoding]::UTF8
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
	$fetched = $null
	# Long enough for a big download on a slow line: a killed fetch starts over and leaves its partial pack.
	try { $fetched = Invoke-Git "fetch --quiet origin" 1200 } catch { $fetched = @{ code = 1; err = $_.Exception.Message } }
	if ($fetched.code -ne 0) {
		# Offline for a while is normal. Without a file yet, the day starts now.
		if (-not (Test-Path $lastFetch)) { New-Item -ItemType File $lastFetch | Out-Null }
		if ((Get-Item $lastFetch).LastWriteTime -lt (Get-Date).AddDays(-1)) {
			Save-Problem "GitHub could not be reached for over a day" ": $($fetched.err)"
		}
		Save-Result "error: fetch failed: $($fetched.err)"
		exit 1
	}
	Get-Date -Format s | Out-File -Encoding utf8 $lastFetch

	$branch = (Invoke-Git "symbolic-ref --short -q HEAD" 30).out
	if ($branch -ne "main") { Save-Problem "the creation folder is on '$branch', not main"; exit 0 }
	$gitDir = Get-GitOutput "rev-parse --absolute-git-dir"
	foreach ($marker in @("MERGE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD")) {
		if (Test-Path (Join-Path $gitDir $marker)) { Save-Problem "a $marker is in progress"; exit 0 }
	}

	$behind = [int](Get-GitOutput "rev-list --count HEAD..origin/main")
	if ($behind -eq 0) { Save-Good "fetched; main is up to date"; exit 0 }
	$ahead = [int](Get-GitOutput "rev-list --count origin/main..HEAD")
	if ($ahead -gt 0) { Save-Problem "local main has $ahead commit(s) not on GitHub"; exit 0 }

	# Uncommitted edits to a file the incoming commits also change: leave everything as is.
	$dirty = (Get-Lines (Get-GitOutput "diff --name-only HEAD")) + (Get-Lines (Get-GitOutput "diff --name-only --cached"))
	$incoming = Get-Lines (Get-GitOutput "diff --name-only HEAD origin/main")
	$clash = @($dirty | Sort-Object -Unique | Where-Object { $incoming -contains $_ })
	if ($clash.Count -gt 0) {
		Save-Problem "GitHub changes files you have edited here: $($clash -join ', ')" " ($behind commit(s) behind)"
		exit 0
	}

	# Files here that the incoming commits add (so they are untracked, or ignored): sort out which may go.
	$replace = @()
	$keep = @()
	foreach ($file in (Get-Lines (Get-GitOutput "diff --name-only --no-renames --diff-filter=A HEAD origin/main"))) {
		$path = Join-Path $Repo $file
		if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { continue }
		# hash-object applies the line-ending rules, so CRLF against LF still counts as the same text.
		$same = (Get-GitOutput "hash-object -- `"$file`"") -eq (Get-GitOutput "rev-parse `"origin/main:$file`"")
		$text = [string](Get-Content -Raw -LiteralPath $path)
		if ($same) { $replace += @{ path = $path; note = "$file (same text)" } }
		elseif ($file -like "*.uid" -and $text.Trim() -match '^uid://[a-z0-9]+$') {
			$replace += @{ path = $path; note = "$file (was $($text.Trim()))" }
		} else { $keep += $file }
	}
	if ($keep.Count -gt 0) {
		Save-Problem "GitHub adds files that already exist here with other contents: $($keep -join ', ')" " ($behind commit(s) behind)"
		exit 0
	}

	# Renamed next to themselves first, so they come back if git still refuses.
	$aside = ".sync-aside"
	$moved = @()
	try {
		foreach ($item in $replace) {
			Move-Item -LiteralPath $item.path -Destination ($item.path + $aside)
			$moved += $item.path
		}
		$merge = Invoke-Git "merge --ff-only --no-overwrite-ignore --quiet origin/main" 120
	} finally {
		foreach ($path in $moved) {
			if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath ($path + $aside) }
			else { Move-Item -LiteralPath ($path + $aside) -Destination $path }
		}
	}
	if ($merge.code -ne 0) { Save-Problem "git refused the update" ": $($merge.err)"; exit 0 }
	foreach ($item in $replace) { Add-History "replaced by GitHub's copy: $($item.note)" }
	$done = "ok: fast-forwarded main by $behind commit(s) to $(Get-GitOutput 'rev-parse --short HEAD')"
	Add-History $done
	Save-Good $done
} catch {
	Save-Problem "the sync script failed: $($_.Exception.Message)"
	exit 1
}
