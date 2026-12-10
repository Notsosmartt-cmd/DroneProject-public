#!/bin/bash
# Backups of the drone's Pi 4 SD card to this PC (run from Git Bash on the PC; the Pi on its direct cable).
#
#   bash tools/pi_backup/pi_backup.sh full      # card image shrunk to the used space (.img.gz; Imager and balenaEtcher)
#   bash tools/pi_backup/pi_backup.sh diff      # every file changed, added or removed since the last full image
#   bash tools/pi_backup/pi_backup.sh status    # last backups, their age and size, and whether one is due
#   bash tools/pi_backup/pi_backup.sh verify    # check every file on the backup drive against its checksum
#   bash tools/pi_backup/pi_backup.sh list      # every backup file
#   bash tools/pi_backup/pi_backup.sh export img     # the newest image uncompressed (.img), for any flasher
#
# Full: fstrim, then the root file system is frozen (fsfreeze) and /boot/firmware made read-only while the whole card
# (partition table and both partitions) is read with dd and compressed with zstd on the Pi (fast enough on the Pi's CPU
# to keep the freeze short); the stream lands in a temporary file on the PC. A watchdog on the Pi unfreezes after 30
# minutes whatever happens, and the script unfreezes on any exit. While frozen, GNU tar records the file list of that
# moment (base.snar) so later differentials are measured against the image. Then shrink_image.sh (in WSL) shrinks the
# root file system to its minimum plus 1 GiB, cuts the image after it and writes the kept image as .img.gz; the
# temporary whole-card stream is deleted. After flashing, grow the root partition to the card (RESTORE.md).
#
# Diff: GNU tar --listed-incremental against a copy of base.snar, so each differential holds everything changed since
# the full image (restore = full image + the newest differential). Owners, permissions, ACLs and extended attributes
# are kept. Taken live (no freeze): a file being written during the run may be caught half-written. The boot partition
# (FAT, about 50 MB compressed) is in every differential whole: FAT gives tar no stable file numbers to compare.
# tar's "different filesystem; not dumped" lines for /dev, /proc, /run, /sys and /boot/firmware are expected: the boot
# partition is archived from its own argument.
#
# Tracking: every run appends one line to $DEST/backup_log.csv (start, end, type, folder, file, bytes, seconds,
# entries, result, sha256, note) and keeps its full console output in $DEST/logs/<time>_<type>.log, including failed
# runs. Restore steps: tools/pi_backup/RESTORE.md. Environment: DEST (default /b/DronePi-Backups), PI, KEY.
set -euo pipefail
MODE=${1:-}
DEST=${DEST:-/b/DronePi-Backups}
PI=${PI:-drone@192.168.50.2}
KEY=${KEY:-$HOME/.ssh/drone_pi}
SSH=(ssh -i "$KEY" -o ConnectTimeout=10 -o ServerAliveInterval=15 -o ServerAliveCountMax=8 "$PI")
STAMP=$(date +%Y-%m-%d_%H%M)
PIDIR=/var/backups/drone-pi
CSV="$DEST/backup_log.csv"
# When one is due (status): a full image after this many days, a differential after this many days, and a new full
# image once the newest differential passes this size (each differential holds everything since its image).
FULL_EVERY_DAYS=30
DIFF_EVERY_DAYS=7
DIFF_MAX_MB=2000
# Left out of the differentials (and of the base file list): swap, package downloads, pip downloads, temporary files.
EXCLUDES="--exclude=/var/swap --exclude=/var/cache/apt/archives/*.deb --exclude=/home/*/.cache/pip --exclude=/var/tmp/* --exclude=/lost+found"

say() { echo "[$(date +%H:%M:%S)] $*"; }

# ---- tracking -------------------------------------------------------------------------------------------------------
T0=$(date +%s)
STARTED=$(date '+%Y-%m-%d %H:%M:%S')
R_FOLDER="" R_FILE="" R_ENTRIES="" R_NOTE="" DONE=0
start_log() {  # $1 = type; console output also goes to the run's log file
  mkdir -p "$DEST/logs"
  LOG="$DEST/logs/${STAMP}_$1.log"
  exec > >(tee -a "$LOG") 2>&1
  say "pi_backup $1 started; log $LOG"
  [ -f "$CSV" ] || echo "started,finished,type,folder,file,bytes,seconds,entries,result,sha256,note" > "$CSV"
  trap 'record $?' EXIT
}
record() {  # one CSV line per run, written on any exit (nothing in here may stop it)
  local rc=$1 result bytes="" sum=""
  set +e +o pipefail
  if [ "$DONE" = 1 ] && [ "$rc" = 0 ]; then result=ok; else result="failed (exit $rc)"; fi
  if [ -n "$R_FILE" ] && [ -f "$R_FOLDER/$R_FILE" ]; then
    bytes=$(stat -c %s "$R_FOLDER/$R_FILE")
    # sha256sum lines are "<hash> *<name>" in Git Bash, "<hash>  <name>" elsewhere
    if [ "$result" = ok ]; then sum=$(grep -E "[ *]$R_FILE\$" "$R_FOLDER/SHA256SUMS" 2>/dev/null | tail -1 | cut -d' ' -f1); fi
  fi
  echo "$STARTED,$(date '+%Y-%m-%d %H:%M:%S'),$MODE,$(basename "${R_FOLDER:-none}"),$R_FILE,$bytes,$(($(date +%s) - T0)),$R_ENTRIES,$result,$sum,$R_NOTE" >> "$CSV"
  say "recorded in $CSV: $result"
}

pi_info() {  # what the card held at backup time
  "${SSH[@]}" "sudo fdisk -l /dev/mmcblk0; echo; df -h / /boot/firmware; echo; cat /etc/os-release | grep PRETTY; uname -a;
    echo; cat /sys/block/mmcblk0/device/name /sys/block/mmcblk0/device/date 2>/dev/null; echo; vcgencmd get_throttled;
    echo; dpkg-query -W -f='\${Package} \${Version}\n'" 2>/dev/null
}

latest_full() { ls -d "$DEST"/*_full 2>/dev/null | sort | tail -1; }

age_days() { echo $(( ($(date +%s) - $(stat -c %Y "$1")) / 86400 )); }

case "$MODE" in
full)
  mkdir -p "$DEST"
  start_log full
  OUT="$DEST/${STAMP}_full"
  mkdir -p "$OUT"
  RAW="$OUT/card_stream.tmp.img.zst"   # temporary: the whole card as read, removed once the shrunk image is made
  IMG="$OUT/drone-pi_${STAMP}_shrunk.img.gz"
  R_FOLDER=$OUT R_FILE=$(basename "$IMG")
  say "full image to $IMG"
  "${SSH[@]}" "sudo vcgencmd get_throttled" | grep -q "=0x0" || { say "WARNING: the Pi reports throttling or low voltage"; R_NOTE="throttled"; }
  pi_info > "$OUT/info.txt"
  # The script below runs on the Pi as root; the image is its only stdout.
  "${SSH[@]}" "sudo bash -s" > "$RAW" <<EOF
set -uo pipefail
mkdir -p $PIDIR
unfreeze() { fsfreeze -u / 2>/dev/null; mount -o remount,rw /boot/firmware 2>/dev/null; }
trap unfreeze EXIT HUP INT TERM PIPE
fstrim / >&2 || true
fstrim /boot/firmware >&2 || true
sync
mount -o remount,ro /boot/firmware
setsid sh -c 'sleep 1800; fsfreeze -u / 2>/dev/null; mount -o remount,rw /boot/firmware 2>/dev/null' </dev/null >/dev/null 2>&1 &
fsfreeze -f /
echo "frozen \$(date +%T)" >&2
# The file list of this moment, for the differentials (archive /dev/null: tar reads no file contents)
rm -f /dev/shm/base.snar
tar --create --file=/dev/null --listed-incremental=/dev/shm/base.snar --one-file-system $EXCLUDES / /boot/firmware 2>/dev/null
dd if=/dev/mmcblk0 bs=4M status=none | zstd -3 -T4 -q -c
rc=\$?
unfreeze
echo "unfrozen \$(date +%T), dd|zstd exit \$rc" >&2
cp /dev/shm/base.snar $PIDIR/base.snar
exit \$rc
EOF
  say "card read: $(du -h "$RAW" | cut -f1) compressed stream"
  "${SSH[@]}" "sudo cat $PIDIR/base.snar" > "$OUT/base.snar"
  say "checking the compressed stream"
  zstd -t -q "$RAW"
  say "shrinking to the used space (WSL)"
  wslpath() { echo "/mnt/$(echo "${1:1:1}" | tr 'A-Z' 'a-z')${1:2}"; }   # /b/x -> /mnt/b/x
  MSYS_NO_PATHCONV=1 wsl -e bash "$(wslpath "$(cd "$(dirname "$0")" && pwd)")/shrink_image.sh" "$(wslpath "$RAW")" "$(wslpath "$IMG")"
  gzip -t "$IMG"
  rm -f "$RAW"
  (cd "$OUT" && sha256sum "$(basename "$IMG")" base.snar > SHA256SUMS)
  DONE=1
  say "done: $OUT"
  ;;
diff)
  start_log diff
  BASE=$(latest_full)
  [ -n "$BASE" ] || { say "no full image in $DEST: run 'full' first"; exit 1; }
  # The Pi's base file list must be the one saved with that image
  pi_sum=$("${SSH[@]}" "sudo sha256sum $PIDIR/base.snar" | cut -d' ' -f1)
  pc_sum=$(sha256sum "$BASE/base.snar" | cut -d' ' -f1)
  [ "$pi_sum" = "$pc_sum" ] || { say "the Pi's base file list does not match $BASE (was a full image taken elsewhere?)"; exit 1; }
  OUT="$BASE/diff_${STAMP}.tar.zst"
  R_FOLDER=$BASE R_FILE=$(basename "$OUT")
  say "differential since $(basename "$BASE") to $OUT"
  "${SSH[@]}" "sudo bash -s" > "$OUT" <<EOF
set -uo pipefail
cp $PIDIR/base.snar /dev/shm/run.snar
tar --create --file=- --listed-incremental=/dev/shm/run.snar --one-file-system $EXCLUDES \
    --warning=no-file-changed --warning=no-file-removed --warning=no-file-ignored / /boot/firmware | zstd -3 -T4 -q -c
st=("\${PIPESTATUS[@]}")
rm -f /dev/shm/run.snar
# tar exit 1 = some file changed while it was read: the archive is still good
[ "\${st[0]}" -le 1 ] && [ "\${st[1]}" -eq 0 ]
EOF
  zstd -t -q "$OUT"
  R_ENTRIES=$(zstd -dc "$OUT" | tar -tf - | wc -l)
  (cd "$BASE" && sha256sum "$(basename "$OUT")" >> SHA256SUMS)
  DONE=1
  say "done: $(du -h "$OUT" | cut -f1), $R_ENTRIES entries"
  ;;
status)
  BASE=$(latest_full)
  if [ -z "$BASE" ]; then echo "no backups in $DEST"; exit 0; fi
  img=$(ls "$BASE"/*_shrunk.img.gz 2>/dev/null | head -1)
  [ -n "$img" ] || img=$(ls "$BASE"/*.img.zst | head -1)
  fa=$(age_days "$img")
  echo "newest full image: $(basename "$img"), $fa days old, $(du -h "$img" | cut -f1)"
  last=$(ls "$BASE"/diff_*.tar.zst 2>/dev/null | sort | tail -1 || true)
  if [ -n "$last" ]; then
    da=$(age_days "$last"); dmb=$(( $(stat -c %s "$last") / 1000000 ))
    echo "newest differential: $(basename "$last"), $da days old, $dmb MB ($(ls "$BASE"/diff_*.tar.zst | wc -l) since that image)"
  else
    da=$fa; dmb=0; echo "no differential since that image"
  fi
  echo "fulls kept: $(ls -d "$DEST"/*_full | wc -l); backup drive use: $(du -sh "$DEST" | cut -f1); free: $(df -h "$DEST" | awk 'NR==2 {print $4}')"
  [ -f "$CSV" ] && { echo "last runs (backup_log.csv):"; tail -5 "$CSV" | cut -d, -f1,3,6,7,9 | sed 's/^/  /'; }
  due=""
  [ "$fa" -ge "$FULL_EVERY_DAYS" ] && due="full (image $fa days old)"
  [ -z "$due" ] && [ "$dmb" -ge "$DIFF_MAX_MB" ] && due="full (differential has grown to $dmb MB)"
  [ -z "$due" ] && [ "$da" -ge "$DIFF_EVERY_DAYS" ] && due="diff (last backup $da days ago)"
  echo "due: ${due:-nothing}"
  ;;
verify)
  bad=0
  for d in $(ls -d "$DEST"/*_full 2>/dev/null | sort); do
    if (cd "$d" && sha256sum --quiet -c SHA256SUMS); then echo "ok      $(basename "$d")"; else echo "FAILED  $(basename "$d")"; bad=1; fi
  done
  exit $bad
  ;;
export)
  # The newest image uncompressed, for a flasher that reads only plain .img (Imager and balenaEtcher both read the
  # .img.gz as it is). Written beside it (or in the full folder given as $3).
  FMT=${2:-img}
  BASE=${3:-$(latest_full)}
  src=$(ls "$BASE"/*_shrunk.img.gz 2>/dev/null | head -1)
  [ -n "$src" ] || { echo "no shrunk .img.gz in $BASE"; exit 1; }
  case "$FMT" in
    img) dst=${src%.gz}; say "writing $dst"; gzip -dc "$src" > "$dst" ;;
    *) echo "export img [full folder]"; exit 2 ;;
  esac
  (cd "$BASE" && sha256sum "$(basename "$dst")" >> SHA256SUMS)
  say "done: $(du -h "$dst" | cut -f1). The newest differential is not in it: apply it after flashing (RESTORE.md step 3)."
  ;;
list)
  for d in $(ls -d "$DEST"/*_full 2>/dev/null | sort); do
    echo "$(basename "$d")"
    ls -la "$d" | awk 'NR>1 && $9 !~ /^\.\.?$/ {printf "   %10.1f MB  %s\n", $5/1e6, $9}'
  done
  ;;
*)
  sed -n '2,10p' "$0"
  exit 2
  ;;
esac
