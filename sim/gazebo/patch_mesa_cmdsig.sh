#!/usr/bin/env bash
# Make a private copy of Ubuntu's Mesa 25.2.8 gallium library with Mesa's command-signature fix applied, for the
# Gazebo window only (reopen_window.sh --patched-mesa). The system's Mesa is not touched.
#
# The bug (Mesa issue 16690, fixed upstream by commit 3a2cd129 on 2026-11-07, in Mesa 26.2.7, 26.2.8 and 26.3.1):
# d3d12_get_cmd_signature() looks up its cache with `&key` instead of `key`, so every lookup misses and a new
# ID3D12CommandSignature is created on every indirect draw and never released. In the machine code the lookup's
# key argument is built with `lea -0x88(%rbp),%rsi` (the address of the stack slot holding the pointer); the fix
# loads the pointer itself, `mov -0x88(%rbp),%rsi`: the same 7 bytes with opcode 0x8d changed to 0x8b.
#
#   bash sim/gazebo/patch_mesa_cmdsig.sh     # writes ~/mesa-cmdsig-fix/<library>
set -euo pipefail

LIBNAME=libgallium-25.2.8-0ubuntu0.24.04.5.so
SRC=/usr/lib/x86_64-linux-gnu/$LIBNAME
DEST_DIR=$HOME/mesa-cmdsig-fix
VADDR=0xd83032                               # found by tools in this script's history; checked below
EXPECT="48 8d b5 78 ff ff ff"                # lea -0x88(%rbp),%rsi
FIXED="48 8b b5 78 ff ff ff"                 # mov -0x88(%rbp),%rsi

[ -f "$SRC" ] || { echo "Ubuntu's $LIBNAME is not installed (Mesa was updated?); this patch is only for that build." >&2; exit 1; }

# file offset of VADDR from the loadable segment that contains it
OFF=$(readelf -lW "$SRC" | awk -v v=$((VADDR)) '$1=="LOAD" { off=strtonum($2); va=strtonum($3); sz=strtonum($5);
        if (v >= va && v < va + sz) { printf "%d", v - va + off; exit } }')
[ -n "$OFF" ] || { echo "address not in a loadable segment" >&2; exit 1; }

GOT=$(od -An -tx1 -j "$OFF" -N 7 "$SRC" | xargs)
[ "$GOT" = "$EXPECT" ] || { echo "unexpected bytes at $VADDR: '$GOT' (expected '$EXPECT'); not patching" >&2; exit 1; }

# the instruction before must store the key there, and the next call is the hash-table lookup
objdump -d --no-show-raw-insn --start-address=$((VADDR - 0x20)) --stop-address=$((VADDR + 0x20)) "$SRC" \
  | grep -qE "mov +%rsi,-0x88\(%rbp\)" || { echo "context check failed; not patching" >&2; exit 1; }

mkdir -p "$DEST_DIR"
cp -p "$SRC" "$DEST_DIR/$LIBNAME"
printf '\x8b' | dd of="$DEST_DIR/$LIBNAME" bs=1 seek=$((OFF + 1)) conv=notrunc status=none
echo "patched copy: $DEST_DIR/$LIBNAME (file offset $OFF): $(od -An -tx1 -j "$OFF" -N 7 "$DEST_DIR/$LIBNAME" | xargs)"
