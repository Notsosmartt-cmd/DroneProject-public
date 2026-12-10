# Backing up the drone's Pi 4 SD card

Backups go to `B:\DronePi-Backups\` on this PC over the Pi's direct Ethernet cable (`drone@192.168.50.2`). There is
no scheduled task: the Pi moves and is not always connected, so a backup is started by hand or by an agent. Restoring
is in [RESTORE.md](RESTORE.md).

## What to tell an agent
- **"Back up the Pi"** or **"run a Pi diff backup"**: a differential, quick (seconds to a minute), safe while the Pi is idle.
- **"Run a full Pi backup"**: a new image, about 20 minutes. The Pi's system is frozen for the first 14, while the card
  is read, so nothing else may run on the Pi then. The kept image is shrunk to the used space and needs WSL.
- **"Check the Pi backups"**: `status` and `verify`.

Agents may also start one without asking (the owner's standing permission, 2026-12-09; the rule is in the working rules)
when one is due, before a risky change to the Pi, or after a session that changed it.

## Commands (Git Bash, in the project folder)
| Command | What it does | Time |
|---|---|---|
| `bash tools/pi_backup/pi_backup.sh status` | Newest image and differential, their age and size, and whether one is due | instant |
| `bash tools/pi_backup/pi_backup.sh diff` | Everything changed, added or removed since the newest full image | 15-60 s |
| `bash tools/pi_backup/pi_backup.sh full` | A new image shrunk to the used space (`_shrunk.img.gz`), the base for later differentials | about 20 min |
| `bash tools/pi_backup/pi_backup.sh verify` | Every backup file checked against its checksum | a minute per image |
| `bash tools/pi_backup/pi_backup.sh list` | Every backup file and its size | instant |
| `bash tools/pi_backup/pi_backup.sh export img` | The newest image uncompressed (`.img`), for a flasher that reads only plain images | about 3 min |
| `wsl -e bash tools/pi_backup/shrink_image.sh IN OUT.img.gz` | Shrink any whole-card image (`.img`, `.img.zst`, `.img.gz`) to the used space | about 6 min |

## When one is due
`status` reports this automatically: a differential after 7 days, a full image after 30 days or once the newest
differential passes 2 GB.

| Situation | Backup |
|---|---|
| End of a session that changed the Pi (installs, node builds, settings, models) | diff |
| After a field day (the flight logs are on the Pi) | diff |
| Before an OS upgrade, a large install, a power experiment, or the Pi going onto the drone | full (or at least diff) |
| Monthly, or when a differential passes 2 GB | full |
| During a test, a flight or a node run on the Pi | **none**: a full image freezes the Pi |

## Before starting
1. The Pi answers: `ssh -i ~/.ssh/drone_pi -o ConnectTimeout=5 drone@192.168.50.2 true`. If it does not (moved,
   unplugged, on another network), skip the backup and say so.
2. Nothing of the project runs on it: `ssh ... 'pgrep -af "shirt_node|vision_replay|ffmpeg"'` prints nothing.
3. For a full image, the Pi stays powered for the whole 14 minutes.

## What is kept, and the log
- One folder per full image: `<date>_<time>_full\` with the image, its differentials, `base.snar` (the file list the
  differentials are measured against), `info.txt` (partitions, OS, installed packages) and `SHA256SUMS`.
- Every run, failed ones included, adds a line to `B:\DronePi-Backups\backup_log.csv` (start, end, type, file, size,
  seconds, entries, result, checksum, note), and its console output goes to `B:\DronePi-Backups\logs\`.
- Nothing is deleted automatically. A full set is about 2.5 GB plus its differentials (58 MB each at first). Only the
  newest differential of each set is needed for a restore; older ones can be deleted by hand.
- Left out of the differentials: the swap file, downloaded package files, pip's download cache, `/var/tmp`. The full
  image holds the whole card.

## How it works
- **Full:** `fstrim`, then the system partition is frozen (`fsfreeze`) and the boot partition made read-only while
  `dd` reads the whole card and zstd compresses it on the Pi; the PC writes the stream to a temporary file on B:.
  - zstd is used only for that trip because it is fast on the Pi's processor, which keeps the freeze short.
  - `shrink_image.sh` (WSL, no sudo) then shrinks the system file system to its minimum plus 1 GiB with `resize2fs`,
    cuts the image after it and fixes the partition table, as PiShrink does. The kept file is gzip (`.img.gz`), which
    Raspberry Pi Imager and balenaEtcher both read. The temporary whole-card stream is deleted.
  - A watchdog on the Pi unfreezes it after 30 minutes regardless, and the script unfreezes on any exit.
  - While frozen, GNU tar saves the file list of that moment (`base.snar`).
- **Diff:** GNU tar `--listed-incremental` against a copy of that list, compressed with zstd. Owners, permissions,
  ACLs and extended attributes are kept.
  - The whole boot partition (about 50 MB) is in every differential, because its FAT format gives tar nothing to
    compare.
  - tar's "different filesystem; not dumped" lines are expected.
- **Compression** happens after tar has chosen the files, so it changes only the size, never what a differential
  holds.

## First backup (2026-12-09)
- **Read:** the 29.7 GB card in 13.9 minutes. The system (ext4) and boot (FAT) partitions checked clean (`e2fsck -fn`,
  `fsck.vfat -n`).
- **Shrunk:** 10,680 MiB on a card instead of 29.7 GB, and 2.6 GB as `.img.gz`.
  - The system partition went from 29.2 GB to 9.9 GB: 7.1 GB of data plus filesystem bookkeeping and 1 GiB free.
  - The boot partition and the boot code are byte-for-byte the original. The system partition checks clean, with the
    same 131,169 files and the same filesystem UUID as the card.
- **Differentials:** 58 MB.
- That first set, a whole-card `.img.zst` taken before the shrink step existed, was deleted at the owner's request on 2026-12-09 (logged in `backup_log.csv`). The 13:51 set is the first one made entirely by the current script.
