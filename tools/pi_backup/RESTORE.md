# Restoring the drone's Pi 4 from a backup on B:

Backups live in `B:\DronePi-Backups\`, one folder per full image (`<date>_<time>_full`), made by
`tools/pi_backup/pi_backup.sh`. Each folder holds:

| File | What it is |
|---|---|
| `drone-pi_<date>_shrunk.img.gz` | The SD card shrunk to the used space (partition table, boot partition, root partition with 1 GiB free), gzip |
| `diff_<date>.tar.zst` | Every file changed, added or removed since that full image (one per differential run) |
| `base.snar` | The file list at the moment of the image, which the differentials are measured against |
| `info.txt` | The card's partition table, free space, OS version and installed packages at backup time |
| `SHA256SUMS` | Checksums of the image, the file list and each differential |

To restore, use the newest full image, then the newest differential in the same folder. Each differential already
holds everything since its image, so you need only the newest one.

## 1. Flash the image
- **Card size:** the shrunk image needs a card of at least its size on a card (10.7 GB for the first one), so any 16 GB
  card or larger works. The rest of the card stays unused until the root partition is grown (step 4).
- **balenaEtcher:** choose **Flash from file**, pick the `_shrunk.img.gz`, choose the card, and flash. Etcher reads `.gz`.
- **Raspberry Pi Imager** (installed on this PC): **Choose OS → Use custom**, then the same file. Skip its "OS
  customisation" settings: the image already has the user, the SSH key and the fixed address.
- **Older whole-card `.img.zst` images** (taken before 2026-12-09 13:40) are 29.7 GB on a card and need a card at least
  that big (64 GB to be safe). Imager reads `.zst`; Etcher does not. `shrink_image.sh` turns one into a shrunk `.img.gz`.
- The result is a byte-for-byte copy of the card at the moment of the image: the same OS, packages, user, SSH key and
  host keys, fixed address, hostname and files. Do not run two cards from the same backup on the same network at
  once, because they share an address and identity.
- To check the file first, run in Git Bash: `cd /b/DronePi-Backups/<folder> && sha256sum -c SHA256SUMS`.

## 2. Boot it
Put the card in the Pi and power it as usual. It comes up as it was at the image: `drone@192.168.50.2` on the direct
cable, the same SSH key. Set the clock from the PC: `ssh ... "sudo date -s @$(date +%s)"`.

## 3. Apply the newest differential (if there is one newer than the image)
From Git Bash on the PC:

```bash
F=/b/DronePi-Backups/<folder>
D=$(ls $F/diff_*.tar.zst | sort | tail -1)
scp -i ~/.ssh/drone_pi "$D" drone@192.168.50.2:/home/drone/restore.tar.zst
ssh -i ~/.ssh/drone_pi drone@192.168.50.2 \
  'zstd -dc ~/restore.tar.zst | sudo tar -x --listed-incremental=/dev/null --preserve-permissions --same-owner \
     --xattrs --acls -C / && rm ~/restore.tar.zst && sudo reboot'
```

`--listed-incremental=/dev/null` makes tar also delete the files that had been removed since the image, so the card
ends up as it was at the differential. Files in use are replaced on disk; the reboot picks them up.

Space note: the differential is unpacked onto the card, so it needs that much free space. It is usually far smaller
than the free space.

## 4. Grow the root partition to the card
The shrunk image boots with 1 GiB free. To use the whole card:
`ssh -i ~/.ssh/drone_pi drone@192.168.50.2 'sudo raspi-config nonint do_expand_rootfs && sudo reboot'`. After the
reboot, `df -h /` shows the card's full size. Do this before applying a large differential.

## 5. Before trusting the restored card
- `ssh ... 'vcgencmd get_throttled; df -h /; ls ~/models ~/node_logs | head'`.
- Rebuild nothing: the node build, models and venvs are on the card. Then run the node's unit tests,
  `~/node_src/build/node/node_tests`, which should end with `0 failed`.

## If the backup drive itself is lost
The node's source, configs and tools are in this git repository; the Pi's setup steps are in `docs/SIM_SETUP.md`
(Phase 7 and the AI Camera section). A rebuild from scratch takes a few hours. The backup only saves that time.
