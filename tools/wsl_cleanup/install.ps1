# Run once, as administrator. Registers the DroneWslCompact task: an on-demand task (no schedule)
# that runs as SYSTEM, compacts one fixed disk file and does nothing else. The given user may start it
# but not change it, and the files it runs are writable by administrators only.
param([Parameter(Mandatory)][ValidatePattern('^S-1-5-21-[\d-]+$')][string]$UserSid)

$ErrorActionPreference = 'Stop'
$dir = 'C:\ProgramData\DroneWslCompact'
$vhdx = 'C:\Users\you\AppData\Local\wsl\{496ed131-b906-494c-bc72-25056995e41a}\ext4.vhdx'

if (Test-Path $dir) {
    if ((Get-Item $dir -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "$dir is a link; remove it first" }
    Remove-Item $dir -Recurse -Force
}
New-Item -ItemType Directory $dir | Out-Null
icacls $dir /setowner '*S-1-5-32-544' | Out-Null
icacls $dir /inheritance:r /grant:r '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-32-545:(OI)(CI)RX' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'could not lock down the folder' }

Set-Content "$dir\compact.diskpart" -Encoding ascii -Value @(
    "select vdisk file=`"$vhdx`"", 'attach vdisk readonly', 'compact vdisk', 'detach vdisk')
Set-Content "$dir\detach.diskpart" -Encoding ascii -Value @(
    "select vdisk file=`"$vhdx`"", 'detach vdisk noerr')
Set-Content "$dir\compact.cmd" -Encoding ascii -Value @(
    '@echo off',
    "C:\Windows\System32\diskpart.exe /s $dir\compact.diskpart > $dir\last.log 2>&1",
    'if not errorlevel 1 exit /b 0',
    "C:\Windows\System32\diskpart.exe /s $dir\detach.diskpart >> $dir\last.log 2>&1",
    'exit /b 1')

$action = New-ScheduledTaskAction -Execute 'C:\Windows\System32\cmd.exe' -Argument "/d /c $dir\compact.cmd"
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 1) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName 'DroneWslCompact' -Action $action -Settings $settings -User 'SYSTEM' -RunLevel Highest -Force `
    -Description 'Compacts the Ubuntu-24.04 WSL disk file. On demand only. See G:\DroneProject\tools\wsl_cleanup\README.md' | Out-Null

$svc = New-Object -ComObject Schedule.Service
$svc.Connect()
$svc.GetFolder('\').GetTask('DroneWslCompact').SetSecurityDescriptor("D:(A;;FA;;;SY)(A;;FA;;;BA)(A;;GRGX;;;$UserSid)", 0)
