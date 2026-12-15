# Keep the WSL disk small: move old PX4 simulation logs to B:, then compact Ubuntu's disk file.
#   wsl_cleanup.ps1 status   say whether a cleanup is due
#   wsl_cleanup.ps1 run      move the logs and compact (no admin prompt; needs install.ps1 run once)
# How it works and how to remove it: README.md in this folder.
param([Parameter(Mandatory)][ValidateSet('status', 'run')][string]$Command)

$ErrorActionPreference = 'Stop'
$env:WSL_UTF8 = '1'
$distro = 'Ubuntu-24.04'
$linuxUser = 'user'
$taskName = 'DroneWslCompact'
$vhdx = 'C:\Users\you\AppData\Local\wsl\{496ed131-b906-494c-bc72-25056995e41a}\ext4.vhdx'
$mover = '/mnt/' + $PSScriptRoot.Substring(0, 1).ToLower() + ($PSScriptRoot.Substring(2) -replace '\\', '/') + '/move_logs.sh'
$dueLogsGB = 10
$dueSlackGB = 20

function Get-VhdxGB { (Get-Item -LiteralPath $vhdx).Length / 1GB }
function Stop-WithReason([string]$why, [int]$code) { Write-Output "Not run: $why"; exit $code }

function Get-BusyReason {
    if (Get-Process wsl -ErrorAction SilentlyContinue) { return 'a wsl.exe command is open (another session or a terminal is using WSL)' }
    # No 2>$null on wsl here: under 'Stop', PowerShell 5.1 turns redirected stderr into a fatal error.
    $running = @(wsl -l --running -q | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    if ($running -contains 'docker-desktop') { return 'Docker Desktop is running, and compacting shuts down all of WSL' }
    if ($running -contains $distro) {
        $procs = @(wsl -d $distro -u root -- env COLUMNS=200 ps -u $linuxUser -o comm= |
            ForEach-Object { $_.Trim() } |
            Where-Object { $_ -and $_ -notmatch '^(systemd|\(sd-pam\)|dbus-daemon|bash)$' })
        if ($procs.Count) { return "processes are running in Ubuntu: $(($procs | Select-Object -Unique) -join ', ')" }
    }
    return $null
}

if ($Command -eq 'status') {
    $logsGB = [double](wsl -d $distro -u $linuxUser -- bash $mover size) / 1GB
    $usedGB = [double]((wsl -d $distro -u root -- df -B1 --output=used /) | Select-Object -Last 1) / 1GB
    $slackGB = [math]::Max(0, (Get-VhdxGB) - $usedGB)
    '{0,6:N1} GB  simulation logs older than 2 days (due at {1})' -f $logsGB, $dueLogsGB
    '{0,6:N1} GB  empty space in the disk file (due at {1})' -f $slackGB, $dueSlackGB
    '{0,6:N1} GB  disk file on C:, {1:N0} GB free on C:' -f (Get-VhdxGB), ((Get-PSDrive C).Free / 1GB)
    if ($logsGB -ge $dueLogsGB -or $slackGB -ge $dueSlackGB) { 'A cleanup is due.' } else { 'No cleanup is due.' }
    exit 0
}

$svc = New-Object -ComObject Schedule.Service
$svc.Connect()
try { $task = $svc.GetFolder('\').GetTask($taskName) } catch { Stop-WithReason "the $taskName task is not installed (see README.md)" 2 }
if (-not (Test-Path 'B:\DroneProject-SimLogs')) { Stop-WithReason 'B:\DroneProject-SimLogs is not there' 2 }
$busy = Get-BusyReason
if ($busy) { Stop-WithReason "$busy. Try again when it has finished." 3 }

$before = Get-VhdxGB
wsl -d $distro -u $linuxUser -- bash $mover move
if ($LASTEXITCODE -ne 0) { Stop-WithReason 'the log move reported a problem (above); nothing was compacted' 4 }

$busy = Get-BusyReason
if ($busy) { Stop-WithReason "logs were moved, but $busy. Run it again later to compact." 3 }

wsl -d $distro -u root -- fstrim /
wsl --shutdown
Start-Sleep -Seconds 8

$null = $task.Run($null)
$deadline = (Get-Date).AddMinutes(45)
do {
    Start-Sleep -Seconds 5
    $task = $svc.GetFolder('\').GetTask($taskName)
} while ($task.State -in 2, 4 -and (Get-Date) -lt $deadline)   # 2 queued, 4 running

if ($task.State -in 2, 4) { Stop-WithReason "the compact task is still running after 45 minutes; don't start WSL until it ends" 5 }
if ($task.LastTaskResult -ne 0) {
    Get-Content 'C:\ProgramData\DroneWslCompact\last.log' -ErrorAction SilentlyContinue | Select-Object -Last 15
    Stop-WithReason "diskpart failed (result $($task.LastTaskResult), log above)" 6
}

wsl -d $distro -u $linuxUser -- true
if ($LASTEXITCODE -ne 0) { Stop-WithReason 'compacted, but Ubuntu did not start afterwards' 7 }
'Done. Disk file {0:N1} GB -> {1:N1} GB, {2:N0} GB free on C:' -f $before, (Get-VhdxGB), ((Get-PSDrive C).Free / 1GB)
