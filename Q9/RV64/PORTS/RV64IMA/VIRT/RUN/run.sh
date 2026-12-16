#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        run.sh
#
# Description: Starts the Q9 RV64 VIRT distribution in qemu-system-riscv64 with /dd served by a
#              DriveWire server (add-on package drivewire). Works in the unpacked ZIP file (this
#              directory is /dd) and in the distribution folder (RUN/ next to BOOT/ and MEDIA/MIN/).
#              The server gets a temporary RFM root whose DD links to /dd.
#              Looks for qemu-system-riscv64 and drivewire-server in EMU/, in
#              $Q9SDK/DEVTOOLS/<host>/BIN and in PATH, the server also in $Q9_DRIVEWIRE (a
#              DriveWire checkout). Options: --memory SIZE (default 128M); Q9_DRIVEWIRE_PORT sets
#              the TCP port of the server (default 65508). Ctrl-A then X ends QEMU.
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
if [ -f "$here/../BOOT/q9riscv64.elf" ]; then
    image=$here/../BOOT/q9riscv64.elf
    root=$(CDPATH= cd -- "$here/../MEDIA/MIN" && pwd)
    emu=$here/../EMU
else
    image=$here/q9riscv64.elf
    root=$here
    emu=$here/EMU
fi
memory=128M
while [ "$#" -gt 0 ]; do
    case "$1" in
        --memory) [ "$#" -ge 2 ] || { echo "--memory needs a size, e.g. 256M" >&2; exit 2; }
                  memory=$2; shift 2 ;;
        *) echo "Unknown option: $1 (allowed: --memory SIZE)" >&2; exit 2 ;;
    esac
done
port=${Q9_DRIVEWIRE_PORT:-65508}

case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) host=MACOS_ARM64 ;;
    Darwin/x86_64) host=MACOS_X86_64 ;;
    Linux/x86_64) host=LINUX_X86_64 ;;
    Linux/aarch64) host=LINUX_ARM64 ;;
    *) host=unknown ;;
esac

#-------------------------------------------------------------------------------------------------
# Function:    find_tool
# Description: Print the first executable of a name in EMU/, DEVTOOLS, the extra directory, PATH.
# Parameter:   $1                                      program name
#              $2                                      extra directory (may be empty)
# Return:      0 and the path on stdout, 1 if not found
#-------------------------------------------------------------------------------------------------
find_tool() {
    for candidate in "$emu/$1" "${Q9SDK:+$Q9SDK/DEVTOOLS/$host/BIN/$1}" "${2:+$2/$1}" \
            "$(command -v "$1" || true)"; do
        if [ -n "$candidate" ] && [ -x "$candidate" ]; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

qemu=$(find_tool qemu-system-riscv64 "") || {
    echo "qemu-system-riscv64 not found: install QEMU (e.g. brew install qemu, apt install qemu-system-misc)" >&2
    exit 2
}
server=$(find_tool drivewire-server "${Q9_DRIVEWIRE:+$Q9_DRIVEWIRE/swift/.build/release}") || {
    echo "drivewire-server not found: unpack the add-on package q9-drivewire-<host> into EMU/," >&2
    echo "or set Q9_DRIVEWIRE to a DriveWire checkout with a release build." >&2
    exit 2
}

rfm=$(mktemp -d "${TMPDIR:-/tmp}/q9rv64rfm.XXXXXX")
ln -s "$root" "$rfm/DD"
"$server" --tcp-port "$port" --rfm-root "$rfm" > "$rfm.log" 2>&1 &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true; rm -rf "$rfm" "$rfm.log"' EXIT INT TERM
tries=0
until nc -z 127.0.0.1 "$port" 2>/dev/null; do
    tries=$((tries + 1))
    if [ "$tries" -gt 50 ] || ! kill -0 "$server_pid" 2>/dev/null; then
        echo "DriveWire server did not start on port $port:" >&2
        cat "$rfm.log" >&2
        exit 2
    fi
    sleep 0.1
done

"$qemu" -machine virt -cpu rv64 -m "$memory" -bios none -kernel "$image" -nographic \
    -global virtio-mmio.force-legacy=false -device virtio-serial-device \
    -chardev "socket,id=dw,host=127.0.0.1,port=$port" -device virtconsole,chardev=dw
