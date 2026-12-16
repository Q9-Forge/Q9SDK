#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        run.sh
#
# Description: Starts the Q9 ARM64 VIRT distribution in QEMU with the Q9 device models (add-on
#              package flux). Works in the unpacked ZIP file (this directory is /dd) and in the
#              distribution folder (RUN/ next to BOOT/ and MEDIA/MIN/). Looks for the launcher
#              flux-q9-arm64 in EMU/, in $Q9SDK/DEVTOOLS/<host>/BIN, in $Q9_FLUX and in PATH.
#              Arguments go to the launcher, e.g. --memory 512M or --readonly.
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
    image=$here/../BOOT/q9boot.elf
    root=$here/../MEDIA/MIN
else
    image=$here/q9boot.elf
    root=$here
fi

case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) host=MACOS_ARM64 ;;
    Darwin/x86_64) host=MACOS_X86_64 ;;
    Linux/x86_64) host=LINUX_X86_64 ;;
    Linux/aarch64) host=LINUX_ARM64 ;;
    *) host=unknown ;;
esac

launcher=
for candidate in "$here/EMU/flux-q9-arm64" "$here/../EMU/flux-q9-arm64" \
        "${Q9SDK:+$Q9SDK/DEVTOOLS/$host/BIN/flux-q9-arm64}" \
        "${Q9_FLUX:+$Q9_FLUX/Q9-Flux-PI400/bin/flux-q9-arm64}" \
        "$(command -v flux-q9-arm64 || true)"; do
    if [ -n "$candidate" ] && [ -x "$candidate" ]; then
        launcher=$candidate
        break
    fi
done
if [ -z "$launcher" ]; then
    echo "flux-q9-arm64 not found: unpack the add-on package q9-flux-<host> into EMU/," >&2
    echo "or set Q9_FLUX to a Q9-Flux checkout with a built Q9-Flux-PI400." >&2
    exit 2
fi
exec "$launcher" --root "$root" --image "$image" "$@"
