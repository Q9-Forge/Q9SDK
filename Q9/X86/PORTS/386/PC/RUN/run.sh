#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        run.sh
#
# Description: Starts the Q9 X86 PC distribution in qemu-system-i386 (machine pc): the Multiboot
#              loader q9boot.elf with the boot stream q9boot, and the RBF disk disk.img as the
#              first IDE drive (/dd). Works in the unpacked ZIP file and in the distribution folder
#              (RUN/ next to BOOT/ and MEDIA/). Looks for qemu-system-i386 in EMU/, in
#              $Q9SDK/DEVTOOLS/<host>/BIN and in PATH. Options: --memory SIZE (default 64M),
#              --readonly (changes to the disk are discarded). Ctrl-A then X ends QEMU.
# Owner:       afoe / cla
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-16  First version                                                    cla
#-------------------------------------------------------------------------------------------------
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ -f "$here/../BOOT/q9boot.elf" ]; then
    boot=$here/../BOOT
    disk=$here/../MEDIA/disk.img
    emu=$here/../EMU
else
    boot=$here
    disk=$here/disk.img
    emu=$here/EMU
fi
memory=64M
snapshot=off
while [ "$#" -gt 0 ]; do
    case "$1" in
        --memory) [ "$#" -ge 2 ] || { echo "--memory needs a size, e.g. 128M" >&2; exit 2; }
                  memory=$2; shift 2 ;;
        --readonly) snapshot=on; shift ;;
        *) echo "Unknown option: $1 (allowed: --memory SIZE, --readonly)" >&2; exit 2 ;;
    esac
done
[ -f "$disk" ] || { echo "disk image not found: $disk" >&2; exit 2; }

case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) host=MACOS_ARM64 ;;
    Darwin/x86_64) host=MACOS_X86_64 ;;
    Linux/x86_64) host=LINUX_X86_64 ;;
    Linux/aarch64) host=LINUX_ARM64 ;;
    *) host=unknown ;;
esac
qemu=
for candidate in "$emu/qemu-system-i386" "${Q9SDK:+$Q9SDK/DEVTOOLS/$host/BIN/qemu-system-i386}" \
        "$(command -v qemu-system-i386 || true)"; do
    if [ -n "$candidate" ] && [ -x "$candidate" ]; then
        qemu=$candidate
        break
    fi
done
if [ -z "$qemu" ]; then
    echo "qemu-system-i386 not found: install QEMU (e.g. brew install qemu, apt install qemu-system-x86)" >&2
    exit 2
fi
exec "$qemu" -machine pc -cpu qemu32 -m "$memory" -kernel "$boot/q9boot.elf" -initrd "$boot/q9boot" \
    -drive "file=$disk,format=raw,if=ide,index=0,snapshot=$snapshot" -nographic -no-reboot
