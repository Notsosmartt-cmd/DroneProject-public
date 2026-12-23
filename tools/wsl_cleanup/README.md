# WSL disk cleanup

Simulation runs fill Ubuntu's disk with PX4 logs, and the disk file on C: never shrinks by itself. This moves the logs to B: and compacts the file.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\wsl_cleanup\wsl_cleanup.ps1 status
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\wsl_cleanup\wsl_cleanup.ps1 run
```

`status` says whether a cleanup is due (10 GB of logs older than 2 days, or 20 GB of empty space in the disk file). `run`:

1. refuses if WSL is in use (an open `wsl` command, a process of the Linux user, or Docker Desktop);
2. moves `.ulg` logs older than 2 days to `B:\DroneProject-SimLogs\`, deleting each original only after the copy's sha256 matches: those of `~/PX4-Autopilot` to `px4_sitl_default-rootfs-log\<date>\`, those of `~/PX4-gpsnoise` (flights with GPS noise, covered since 2026-12-22) to `px4_gpsnoise-rootfs-log\<date>\`;
3. runs `fstrim`, shuts WSL down and starts the `DroneWslCompact` task;
4. waits, checks that Ubuntu starts again and prints the size before and after.

## The task that avoids the admin prompt

Compacting needs administrator rights. `install.ps1` was run once, as administrator, to register `DroneWslCompact`: it runs as SYSTEM, has no schedule, and only compacts this one disk file. The owner's account can start it but not change it, and its files in `C:\ProgramData\DroneWslCompact\` are writable by administrators only. diskpart's output is in `last.log` there.

To install it again (new PC, or the distro was re-created and the disk file path changed; fix the path in both scripts first):

```powershell
Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',"$PWD\tools\wsl_cleanup\install.ps1",'-UserSid',([Security.Principal.WindowsIdentity]::GetCurrent().User.Value)
```

To remove it, in an administrator PowerShell:

```powershell
Unregister-ScheduledTask -TaskName DroneWslCompact -Confirm:$false; Remove-Item C:\ProgramData\DroneWslCompact -Recurse
```
