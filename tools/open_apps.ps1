# Opens the Godot editor and/or Blender on this PC if they aren't already open, and waits until their MCP
# connection is up. For agents about to use the godot-ai or blender MCP tools; safe to run every time.
#   powershell -ExecutionPolicy Bypass -File tools\open_apps.ps1 godot|blender|all
# It never closes or restarts anything. Exit code 0 = every app asked for is ready.
# GODOT and BLENDER environment variables override the executable paths.
param(
	[ValidateSet("godot", "blender", "all")] [string]$App = "all",
	[string]$Project = "",
	[int]$TimeoutSec = 120
)
$ErrorActionPreference = "Stop"
if (-not $Project) { $Project = Split-Path -Parent $PSScriptRoot }
$Project = (Resolve-Path $Project).Path.TrimEnd('\')

$GodotExe = if ($env:GODOT) { $env:GODOT } else { "$env:USERPROFILE\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe" }
$BlenderExe = if ($env:BLENDER) { $env:BLENDER } else { "$env:ProgramFiles\Blender Foundation\Blender 5.2\blender.exe" }
$GodotWsPort = 9500   # the godot-ai plugin connects here from inside the editor
$BlenderPort = 9876   # the Blender MCP add-on listens here

# Editor windows on this project. Headless runs (tests, imports) and the running game don't count.
function Get-GodotEditors {
	$wanted = $Project.Replace('\', '/').ToLower()
	Get-CimInstance Win32_Process -Filter "Name LIKE 'Godot%'" | Where-Object {
		$line = "$($_.CommandLine)".Replace('\', '/').ToLower()
		$isEditor = $line -match '\s(--editor|-e)(\s|$)' -or $line -match 'project\.godot'
		$names = $line -match '\s--path\s' -or $line -match 'project\.godot'
		$ours = $line -match ([regex]::Escape($wanted) + '(/project\.godot|/)?("|\s|$)')
		$isEditor -and $line -notmatch '--headless' -and ($ours -or -not $names)
	}
}

# Blender windows. --background runs (the generators) don't count.
function Get-Blenders {
	Get-CimInstance Win32_Process -Filter "Name = 'blender.exe'" |
		Where-Object { "$($_.CommandLine)" -notmatch '\s(--background|-b)(\s|$)' }
}

function Test-GodotReady {
	$ids = @(Get-GodotEditors | ForEach-Object { [int]$_.ProcessId })
	if ($ids.Count -eq 0) { return $false }
	$links = Get-NetTCPConnection -RemotePort $GodotWsPort -State Established -ErrorAction SilentlyContinue
	return [bool]($links | Where-Object { $ids -contains [int]$_.OwningProcess })
}

function Test-BlenderReady {
	return [bool](Get-NetTCPConnection -LocalPort $BlenderPort -State Listen -ErrorAction SilentlyContinue)
}

function Open-App([string]$Name, [scriptblock]$Ready, [scriptblock]$Running, [string]$Exe, [string[]]$ExeArgs, [string]$Hint) {
	if (& $Ready) { Write-Host "${Name}: already open and connected."; return $true }
	# One launcher at a time, so two threads asking together don't open two copies.
	$lock = New-Object System.Threading.Mutex($false, "creation-open-$Name")
	try { [void]$lock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
	try {
		if (@(& $Running).Count -gt 0) {
			Write-Host "${Name}: already open, waiting for its MCP connection..."
		} else {
			if (-not (Test-Path $Exe)) { Write-Host "${Name}: FAILED, no executable at $Exe"; return $false }
			Write-Host "${Name}: opening..."
			if ($ExeArgs) { Start-Process -FilePath $Exe -ArgumentList $ExeArgs } else { Start-Process -FilePath $Exe }
		}
		$clock = [System.Diagnostics.Stopwatch]::StartNew()
		while ($clock.Elapsed.TotalSeconds -lt $TimeoutSec) {
			if (& $Ready) { Write-Host "${Name}: ready after $([int]$clock.Elapsed.TotalSeconds) s."; return $true }
			Start-Sleep -Seconds 2
		}
		Write-Host "${Name}: NOT ready after $TimeoutSec s. $Hint"
		return $false
	} finally {
		$lock.ReleaseMutex()
		$lock.Dispose()
	}
}

$ok = $true
if ($App -ne "blender") {
	$ok = (Open-App "godot" { Test-GodotReady } { Get-GodotEditors } $GodotExe @("--editor", "--path", "`"$Project`"") `
		"Check that the editor finished loading and the Godot AI plugin is enabled.") -and $ok
}
if ($App -ne "godot") {
	$ok = (Open-App "blender" { Test-BlenderReady } { Get-Blenders } $BlenderExe @() `
		"Ask the user to press Connect in Blender (N panel, MCP tab); don't close their Blender.") -and $ok
}
if ($ok) { exit 0 } else { exit 1 }
