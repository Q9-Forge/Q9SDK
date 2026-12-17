#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        run.sh
#
# Description: Starts the Q9 68K CB030 distribution in Q9-Flux-68k (q9.exe, add-on package flux):
#              the boot ROM q9rom.bin and the CompactFlash disk disk.img (/dd). Works in the
#              unpacked ZIP file and in the distribution folder (RUN/ next to BOOT/ and MEDIA/).
#              Looks for q9.exe in EMU/, in $Q9SDK/DEVTOOLS/<host>/BIN and in PATH. Option:
#              --readonly (the emulator works on a copy of the disk, changes are discarded).
#              q9.exe needs a terminal; Ctrl-] ends it.
# Owner:       afoe / cla
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version                                                    cla
#-------------------------------------------------------------------------------------------------
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ -f "$here/../BOOT/q9rom.bin" ]; then
    rom=$here/../BOOT/q9rom.bin
    disk=$here/../MEDIA/disk.img
    emu=$here/../EMU
else
    rom=$here/q9rom.bin
    disk=$here/disk.img
    emu=$here/EMU
fi
readonly_disk=no
while [ "$#" -gt 0 ]; do
    case "$1" in
        --readonly) readonly_disk=yes; shift ;;
        *) echo "Unknown option: $1 (allowed: --readonly)" >&2; exit 2 ;;
    esac
done
[ -f "$rom" ] || { echo "boot ROM not found: $rom" >&2; exit 2; }
[ -f "$disk" ] || { echo "disk image not found: $disk" >&2; exit 2; }

case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) host=MACOS_ARM64 ;;
    Darwin/x86_64) host=MACOS_X86_64 ;;
    Linux/x86_64) host=LINUX_X86_64 ;;
    Linux/aarch64) host=LINUX_ARM64 ;;
    *) host=unknown ;;
esac
flux=
for candidate in "$emu/q9.exe" "${Q9SDK:+$Q9SDK/DEVTOOLS/$host/BIN/q9.exe}" "$(command -v q9.exe || true)"; do
    if [ -n "$candidate" ] && [ -x "$candidate" ]; then
        flux=$candidate
        break
    fi
done
if [ -z "$flux" ]; then
    echo "q9.exe not found: unpack the add-on package flux into EMU/ or run qmake flux and" >&2
    echo "qmake install in \$Q9SDK/DEVTOOLS" >&2
    exit 2
fi

if [ "$readonly_disk" = yes ]; then
    work=$(mktemp -d "${TMPDIR:-/tmp}/q9cb030.XXXXXX")
    trap 'rm -rf "$work"' EXIT
    cp "$disk" "$work/disk.img"
    "$flux" --rom "$rom" --cf "$work/disk.img"
else
    exec "$flux" --rom "$rom" --cf "$disk"
fi
