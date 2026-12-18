# Backing up and rolling back the RadioMaster Pocket

The radio: Pocket with the CC2500 module, factory EdgeTX build `1fdb58ba` of 2023-07-27 (made between 2.9.0-rc1 and 2.9.0-rc2). Photographed 2026-12-15.

## Back up (the radio is only read)

Once: the radio was set to connect as a joystick without asking (found 2026-12-15). SYS, page 3 of 7 (RADIO SETUP), **USB mode**: from "Joyst" to "Ask". This is the one setting changed before the first backup.

1. Radio on. Unplug its USB cable and plug it in again (top USB-C port).
2. On the radio's screen choose **USB Storage (SD)**, not USB Joystick.
3. `python -I tools/radio_backup/radio_backup.py`. It copies the whole card to `B:/DroneRadio-Backups/<date_time>/card/` and checks every file by SHA-256.
4. Eject the drive in Windows, then unplug.

Take one before anything is written to the radio (H12). `--compare` lists what has changed on the radio since the newest backup.

| In the backup | Not in the backup |
|---|---|
| `RADIO/radio.yml`: stick calibration, switch and general settings | The firmware as read from the radio. The card does carry the factory file of the same build, `FIRMWARE/POCKET-V2.9.0-PROD-2023.7.27-C.bin` (contains `1fdb58ba`) |
| `MODELS/`: every model, with its channels, switches, trims and receiver number | What is stored in the receiver: its side of the pairing, its failsafe |
| Sounds, scripts, everything else on the card | The radio module's own firmware |

## Rules for changing the radio

- **A checked, timestamped backup before every change or batch of changes** (the owner, 2026-12-15: with that, writing needs no separate yes). Run `radio_backup.py`, see "backed up and checked", then write, then `--compare`: only the files meant to change may be listed. Name the backup folder in the note of the change.
- No backup, no change. Propellers off and the drone's battery unplugged while the radio is written to; the owner is told what changed.
- **The firmware is not updated.** It works now. The factory file on the card could probably put this build back, but that has not been tried.
- The take-off logic goes into a **copy** of the model in use, in a free slot. The present model is never edited. Since 2026-12-18 TAKEOFF is in slot 1 (`model00.yml`), the one the radio loads, and POCKET is in slot 5 (`model04.yml`); backups from before have them the other way round, so put back both or neither. The copy keeps its protocol and receiver number, so it talks to the same receiver.
- `RADIO/radio.yml` is never replaced by a file from the PC, except its own backup.
- Files from EdgeTX Companion 2.12 are not written to this radio: its format is newer. The files on the radio say format 2.10.0.

First backup: `B:/DroneRadio-Backups/2026-12-15_201141/`, 1,095 files, checked. Model in use: `model00.yml` (POCKET); the other three are the factory's examples. Windows calls the card "dirty" (unplugged once without ejecting); every file read the same twice. Not repaired.

## Roll back

1. **The usual case:** on the radio, choose the old model again (model list). Nothing is copied.
2. **A model or a setting was damaged:** USB Storage, then copy back from the backup only what is wrong: its `MODELS/modelNN.yml`, or `RADIO/radio.yml` for the calibration and general settings. Eject, unplug, switch the radio off and on.
3. `--compare` then shows no difference in those files.
4. Before a flight: propellers off, look at all the channels in QGroundControl, try the kill switch, and switch the radio off to see the failsafe.

Never delete anything in `B:/DroneRadio-Backups/`.
