#!/bin/bash
# Shrink a whole-card Pi image to the space the system uses, as PiShrink does, without sudo (runs in WSL on files):
# the root file system (the card's last partition, ext4) is shrunk with resize2fs to its minimum plus a margin, the image
# is cut after it, partition 2 in the partition table is set to the new size, and the result is gzip-compressed (a
# format both balenaEtcher and Raspberry Pi Imager read).
#
#   bash tools/pi_backup/shrink_image.sh <in: .img | .img.zst | .img.gz> <out: .img.gz> [margin MiB, default 1024]
#
# The shrunk image boots as it is, with the margin free. After flashing it to a larger card, grow the root partition to
# the card with `sudo raspi-config nonint do_expand_rootfs && sudo reboot` (RESTORE.md). Nothing in the file systems
# changes except the root file system's size: files, owners, permissions, PARTUUIDs and the boot partition are kept.
set -euo pipefail
IN=$1
OUT=$2
MARGIN_MIB=${3:-1024}
W=$HOME/pishrink_work
mkdir -p "$W"
trap 'rm -f "$W/card.img"' EXIT
say() { echo "[$(date +%H:%M:%S)] $*"; }
export PATH="$PATH:/sbin:/usr/sbin"

say "unpacking $IN (sparse)"
# The format from the file's first bytes, not its name: zstd 28 b5 2f fd, gzip 1f 8b, else a plain image
case "$(head -c 4 "$IN" | od -An -tx1 | tr -d ' ')" in
  28b52ffd) zstd -dc "$IN" ;;
  1f8b*) gzip -dc "$IN" ;;
  *) cat "$IN" ;;
esac | dd of="$W/card.img" bs=4M conv=sparse status=none
# Partition 2 (root): start sector from the image's own table
P2_START=$(sfdisk -d "$W/card.img" | awk -F'[=,]' '/card.img2/ {gsub(/ /,"",$2); print $2}')
P2_TYPE=$(sfdisk -d "$W/card.img" | grep 'card.img2' | grep -o 'type=[0-9a-fA-F]*')
[ -n "$P2_START" ] || { echo "no partition 2 in the image"; exit 1; }
say "root partition starts at sector $P2_START ($P2_TYPE)"

# Work on the root file system in place through a byte offset: resize2fs and e2fsck take "file?offset=" only in some
# versions, so the partition is copied out, shrunk, and copied back.
dd if="$W/card.img" of="$W/root.img" bs=4M iflag=skip_bytes skip=$((P2_START * 512)) conv=sparse status=none
e2fsck -fy "$W/root.img" > "$W/e2fsck1.log" 2>&1 || { rc=$?; [ $rc -le 1 ] || { cat "$W/e2fsck1.log"; exit 1; }; }
BS=$(dumpe2fs -h "$W/root.img" 2>/dev/null | awk -F: '/^Block size/ {gsub(/ /,"",$2); print $2}')
MIN=$(resize2fs -P "$W/root.img" 2>/dev/null | awk -F: '/minimum size/ {gsub(/ /,"",$2); print $2}')
NEW=$((MIN + MARGIN_MIB * 1048576 / BS))
OLD=$(dumpe2fs -h "$W/root.img" 2>/dev/null | awk -F: '/^Block count/ {gsub(/ /,"",$2); print $2}')
say "root: $OLD blocks of $BS bytes; minimum $MIN; shrinking to $NEW ($(( NEW * BS / 1048576 )) MiB)"
[ "$NEW" -lt "$OLD" ] || { echo "nothing to shrink"; exit 1; }
resize2fs "$W/root.img" "$NEW" > "$W/resize2fs.log" 2>&1 || { cat "$W/resize2fs.log"; exit 1; }
e2fsck -fn "$W/root.img" > "$W/e2fsck2.log" 2>&1 || { cat "$W/e2fsck2.log"; exit 1; }
ROOT_BYTES=$((NEW * BS))

# The shrunk card: everything before the root partition, then the shrunk root, then the table fixed
head -c $((P2_START * 512)) "$W/card.img" > "$W/shrunk.img"
head -c "$ROOT_BYTES" "$W/root.img" >> "$W/shrunk.img"
rm -f "$W/root.img" "$W/card.img"
echo "$P2_START,$((ROOT_BYTES / 512)),${P2_TYPE#type=}" | sfdisk --no-reread --no-tell-kernel -N 2 "$W/shrunk.img" > "$W/sfdisk.log" 2>&1 \
  || { cat "$W/sfdisk.log"; exit 1; }
sfdisk -l "$W/shrunk.img" | tail -3
SIZE=$(stat -c %s "$W/shrunk.img")
say "shrunk image $((SIZE / 1048576)) MiB; compressing to $OUT"
gzip -6 -c "$W/shrunk.img" > "$OUT.part"
mv "$OUT.part" "$OUT"
rm -f "$W/shrunk.img"
say "done: $(du -h "$OUT" | cut -f1) compressed, $((SIZE / 1048576)) MiB when written to a card"
