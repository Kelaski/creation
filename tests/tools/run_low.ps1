# Runs one headless test copy of the game so it never disturbs work on the PC it runs on:
# below-normal CPU priority, headless (no window, no focus, no sound), its own Godot user-data
# folder (APPDATA points at a temp folder, so the player's real saves and settings are never read
# or written), a hard time limit, and at most 4 test copies at once (it waits for a free slot).
# Only the copy it started is ever stopped.
#   powershell -ExecutionPolicy Bypass -File tests/tools/run_low.ps1 [-Import] -Scene res://tests/tools/steam_scrapyard_pair.tscn -Wait 600 -Log host.log -GameArgs "--role=host --friend=<id>"
# Run it from the project folder (a worktree of the branch, never the main checkout in use).
# Steam checks need steam_appid.txt there (local only, never committed): -AppId writes it if missing.
param(
	[Parameter(Mandatory = $true)][string]$Scene,
	[int]$Wait = 600,
	[string]$Log = "run_low.log",
	[string]$Godot = "$HOME\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe",
	[int]$AppId = 480,
	[int]$MaxCopies = 4,
	[string]$GameArgs = "",  # the game's own arguments, after its "--"
	[switch]$Import  # first import the project (a fresh worktree has no .godot cache yet)
)
$ErrorActionPreference = "Stop"
$project = (Get-Location).Path
if (-not (Test-Path (Join-Path $project "project.godot"))) { Write-Output "FAIL run it from the project folder"; exit 2 }
if (-not (Test-Path $Godot)) { Write-Output "FAIL no Godot at $Godot (pass -Godot)"; exit 2 }
if (-not (Test-Path (Join-Path $project "steam_appid.txt"))) { Set-Content -Path (Join-Path $project "steam_appid.txt") -Value $AppId -Encoding ascii }

# At most $MaxCopies headless test copies at once.
$deadline = (Get-Date).AddSeconds(300)
while (@(Get-CimInstance Win32_Process -Filter "Name like 'Godot%'" | Where-Object { $_.CommandLine -match '--headless' }).Count -ge $MaxCopies) {
	if ((Get-Date) -gt $deadline) { Write-Output "FAIL $MaxCopies test copies still running after 5 minutes"; exit 3 }
	Start-Sleep -Seconds 5
}

$userData = Join-Path $env:TEMP "creation-test-userdata"
New-Item -ItemType Directory -Force $userData | Out-Null

if ($Import) {
	$ip = Start-Process -FilePath $Godot -ArgumentList @("--headless", "--path", "`"$project`"", "--import") -WorkingDirectory $project -WindowStyle Hidden -PassThru
	$ip.PriorityClass = [System.Diagnostics.ProcessPriorityClass]::BelowNormal
	if (-not $ip.WaitForExit(600000)) { $ip.Kill(); Write-Output "FAIL the import took over 10 minutes"; exit 4 }
	Write-Output "STEP imported"
}
$cmdArgs = @("--headless", "--path", $project, $Scene, "--") + @($GameArgs -split '\s+' | Where-Object { $_ -ne "" })
$out = [System.IO.Path]::GetFullPath((Join-Path $project $Log))
$err = "$out.err"
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $Godot
$psi.Arguments = ($cmdArgs | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join " "
$psi.WorkingDirectory = $project
$psi.UseShellExecute = $false
$psi.CreateNoWindow = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.EnvironmentVariables["APPDATA"] = $userData
$p = [System.Diagnostics.Process]::Start($psi)
$p.PriorityClass = [System.Diagnostics.ProcessPriorityClass]::BelowNormal
$stdout = $p.StandardOutput.ReadToEndAsync()
$stderr = $p.StandardError.ReadToEndAsync()
if (-not $p.WaitForExit($Wait * 1000)) {
	$p.Kill()
	$p.WaitForExit(10000) | Out-Null
	"FAIL stopped after $Wait s" | Add-Content -Path $err
}
Set-Content -Path $out -Value $stdout.Result
Add-Content -Path $err -Value $stderr.Result
Get-Content $out | Select-String -Pattern '^(STEP|PASS|FAIL|RESULT)'
exit $p.ExitCode
