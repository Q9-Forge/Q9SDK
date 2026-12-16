#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        run.sh
#
# Description: Starts the Q9 XTENSA ESP32 distribution in the QEMU of Espressif (machine esp32)
#              with the 4 MiB flash image q9esp32-flash.bin; the console is UART0 on this terminal.
#              Works in the unpacked ZIP file and in the distribution folder (RUN/ next to MEDIA/).
#              Looks for a qemu-system-xtensa that knows the machine esp32 in EMU/, in $Q9E_QEMU,
#              in $Q9SDK/DEVTOOLS/<host>/BIN, in ~/.local/esp-qemu/qemu/bin and in PATH (a stock
#              QEMU lacks the machine). Option: --readonly (changes to the flash are discarded).
#              Ctrl-A then X ends QEMU.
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
if [ -f "$here/../MEDIA/q9esp32-flash.bin" ]; then
    flash=$here/../MEDIA/q9esp32-flash.bin
    emu=$here/../EMU
else
    flash=$here/q9esp32-flash.bin
    emu=$here/EMU
fi
snapshot=off
while [ "$#" -gt 0 ]; do
    case "$1" in
        --readonly) snapshot=on; shift ;;
        *) echo "Unknown option: $1 (allowed: --readonly)" >&2; exit 2 ;;
    esac
done
[ -f "$flash" ] || { echo "flash image not found: $flash" >&2; exit 2; }

case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) host=MACOS_ARM64 ;;
    Darwin/x86_64) host=MACOS_X86_64 ;;
    Linux/x86_64) host=LINUX_X86_64 ;;
    Linux/aarch64) host=LINUX_ARM64 ;;
    *) host=unknown ;;
esac
qemu=
for candidate in "$emu/qemu-system-xtensa" "${Q9E_QEMU:-}" \
        "${Q9SDK:+$Q9SDK/DEVTOOLS/$host/BIN/qemu-system-xtensa}" \
        "$HOME/.local/esp-qemu/qemu/bin/qemu-system-xtensa" "$(command -v qemu-system-xtensa || true)"; do
    if [ -n "$candidate" ] && [ -x "$candidate" ] && "$candidate" -machine help 2>/dev/null | grep -q '^esp32 '; then
        qemu=$candidate
        break
    fi
done
if [ -z "$qemu" ]; then
    echo "no qemu-system-xtensa with the machine esp32: install the QEMU of Espressif" >&2
    echo "(github.com/espressif/qemu releases) and set Q9E_QEMU to its qemu-system-xtensa." >&2
    exit 2
fi
exec "$qemu" -M esp32 -nographic -drive "file=$flash,if=mtd,format=raw,snapshot=$snapshot"
