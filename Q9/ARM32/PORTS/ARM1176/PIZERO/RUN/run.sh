#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        run.sh
#
# Description: Starts the Q9 ARM32 PIZERO distribution in the Pi Zero model of Q9-Flux (flux-pizero
#              --q9, add-on package flux): the loader q9zero.img and an SD card image with the
#              files of the SD card root (boot files and MIN layer). The Q9 shell is on this
#              terminal (serial console), WinMan in a window. Works in the distribution folder (RUN/ next to
#              BOOT/ and MEDIA/, uses MEDIA/sd.img) and in the unpacked ZIP file (SD card root;
#              builds a temporary SD image with fat). Looks for flux-pizero and fat in EMU/, in
#              $Q9SDK/DEVTOOLS/<host>/BIN and in PATH. Other options go to flux-pizero (e.g.
#              --display none --monitor-socket PATH). SD writes are discarded.
# Owner:       afoe
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version                                                    afoe
#-------------------------------------------------------------------------------------------------
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ -f "$here/../BOOT/q9zero.img" ]; then
    kernel=$here/../BOOT/q9zero.img
    sd=$here/../MEDIA/sd.img
    root1=$here/../BOOT
    root2=$here/../MEDIA/MIN
    emu=$here/../EMU
else
    kernel=$here/q9zero.img
    sd=
    root1=$here
    root2=
    emu=$here/EMU
fi
[ -f "$kernel" ] || { echo "loader not found: $kernel" >&2; exit 2; }

case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) host=MACOS_ARM64 ;;
    Darwin/x86_64) host=MACOS_X86_64 ;;
    Linux/x86_64) host=LINUX_X86_64 ;;
    Linux/aarch64) host=LINUX_ARM64 ;;
    *) host=unknown ;;
esac
find_tool() {
    for candidate in "$emu/$1" "${Q9SDK:+$Q9SDK/DEVTOOLS/$host/BIN/$1}" "$(command -v "$1" || true)"; do
        if [ -n "$candidate" ] && [ -x "$candidate" ]; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}
flux=$(find_tool flux-pizero) || {
    echo "flux-pizero not found: unpack the add-on package flux into EMU/ or run qmake flux and" >&2
    echo "qmake install in \$Q9SDK/DEVTOOLS" >&2
    exit 2
}

if [ -z "$sd" ] || [ ! -f "$sd" ]; then
    fat=$(find_tool fat) || { echo "fat (SD image tool) not found, see flux-pizero" >&2; exit 2; }
    work=$(mktemp -d "${TMPDIR:-/tmp}/q9pizero.XXXXXX")
    trap 'rm -rf "$work"' EXIT
    mkdir "$work/sd"
    for root in "$root1" "$root2"; do
        [ -n "$root" ] || continue
        for f in "$root"/* "$root"/.[!.]*; do
            [ -e "$f" ] || continue
            case "${f##*/}" in EMU|RUN|run.sh|README*|INSTALL*|SHA256SUMS|BUILD.txt) continue ;; esac
            cp -R "$f" "$work/sd/"
        done
    done
    "$fat" create "$work/sd.img" --size 4G --label Q9ZERO --tree "$work/sd" >/dev/null
    sd=$work/sd.img
    "$flux" --q9 "$sd" --kernel "$kernel" "$@"
else
    exec "$flux" --q9 "$sd" --kernel "$kernel" "$@"
fi
