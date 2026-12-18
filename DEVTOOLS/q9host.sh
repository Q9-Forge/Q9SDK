#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        q9host.sh
#
# Description: Builds what a development computer needs, for that computer: the host tools
#              (devtools: QCC, qmake ... into DEVTOOLS/<HOST>/BIN) and the add-on package flux
#              (QEMU with the Q9 device models, the launchers, Q9-Flux-68k, fat).
#              The Mac is the master builder (Andreas, 2026-12-18): it builds for itself, for
#              Intel Macs under Rosetta (Intel Homebrew in /usr/local), and for Linux in a
#              container (DEVTOOLS/q9host-linux.Dockerfile, Docker). The same script runs inside;
#              there the host is its own.
#              Usage: q9host.sh flux|devtools HOST|all [VERSION]
#                HOST: MACOS_ARM64 MACOS_X86_64 LINUX_X86_64 LINUX_ARM64 (WINDOWS_X86_64 later)
#              Called by DEVTOOLS/q9makefile: qmake [-DHOST=...] flux | devtools | flux-all ...
#              Output of flux: $Q9_DIST/ADDONS/flux-<host> and ZIP/q9-flux-<host>-<VERSION>.zip.
#              Environment: Q9SDK, Q9_FLUX, Q9_TOOLS, Q9_DIST (defaults beside this SDK).
# Owner:       afoe / cla
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-18  First version: the flux recipe of q9makefile (macOS arm64) moved  afoe
#                  here; macOS x86_64 under Rosetta, Linux x86_64/arm64 in Docker
#-------------------------------------------------------------------------------------------------
set -eu

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
Q9SDK=${Q9SDK:-$(dirname "$here")}
Q9_FLUX=${Q9_FLUX:-$Q9SDK/SRC/Q9-Flux}
Q9_TOOLS=${Q9_TOOLS:-$Q9SDK/SRC/Q9-Tools}
Q9_DIST=${Q9_DIST:-$(cd "$Q9SDK/.." && pwd)/Q9-Dist}
export Q9SDK Q9_FLUX Q9_TOOLS Q9_DIST
HOSTS="MACOS_ARM64 MACOS_X86_64 LINUX_X86_64 LINUX_ARM64"

what=${1:-}
host=${2:-}
version=${3:-dev}
case "$what" in
    flux|devtools) ;;
    *) echo "usage: q9host.sh flux|devtools HOST|all [VERSION]   (HOST: $HOSTS)" >&2; exit 2 ;;
esac

this_host() {
    case "$(uname -s)/$(uname -m)" in
        Darwin/arm64) echo MACOS_ARM64 ;;
        Darwin/x86_64) echo MACOS_X86_64 ;;
        Linux/x86_64) echo LINUX_X86_64 ;;
        Linux/aarch64|Linux/arm64) echo LINUX_ARM64 ;;
        *) echo UNKNOWN ;;
    esac
}

if [ "$host" = all ]; then
    for h in $HOSTS; do
        echo "=== $what for $h"
        sh "$here/q9host.sh" "$what" "$h" "$version" || { echo "q9host: $what for $h failed" >&2; exit 1; }
    done
    exit 0
fi
case " $HOSTS " in
    *" $host "*) ;;
    *) echo "q9host: unknown host '$host' (one of: $HOSTS, all)" >&2; exit 2 ;;
esac
host_file=$(echo "$host" | tr 'A-Z' 'a-z')
PI400=$Q9_FLUX/Q9-Flux-PI400

#-------------------------------------------------------------------------------------------------
# Sources: the QEMU submodule and the Q9 overlays are prepared on the computer that starts the
# build (it has git and the network); the container only configures and compiles.
#-------------------------------------------------------------------------------------------------
prepare_sources() {
    test -f "$PI400/third_party/qemu/configure" || git -C "$Q9_FLUX" submodule update --init Q9-Flux-PI400/third_party/qemu
    (cd "$Q9_FLUX" && python3 Q9-Flux-Devices/DHF/qemu/setup.py >/dev/null && python3 Q9-Flux-PI400/qemu/setup.py >/dev/null)
}

#-------------------------------------------------------------------------------------------------
# Another computer: Linux in a container, Intel macOS under Rosetta
#-------------------------------------------------------------------------------------------------
run_elsewhere() {
    case "$host" in
        LINUX_*)
            command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1 || {
                echo "q9host: building for $host needs Docker (start Docker Desktop)" >&2; exit 2; }
            platform=linux/amd64
            [ "$host" = LINUX_ARM64 ] && platform=linux/arm64
            sum=$(cksum < "$here/q9host-linux.Dockerfile" | cut -d' ' -f1)
            image=q9sdk-build-linux:$sum-$host_file
            docker image inspect "$image" >/dev/null 2>&1 ||
                docker build -q --platform "$platform" -t "$image" - < "$here/q9host-linux.Dockerfile" >/dev/null
            mkdir -p "$Q9_DIST"
            # every folder at the same path inside, so that the paths in the build stay valid
            mounts=
            for dir in "$Q9SDK" "$Q9_FLUX" "$Q9_TOOLS" "$Q9_DIST"; do
                real=$(cd "$dir" && pwd -P)
                case " $mounts " in *" -v $real:$real "*) ;; *) mounts="$mounts -v $real:$real" ;; esac
            done
            # shellcheck disable=SC2086
            exec docker run --rm --platform "$platform" --user "$(id -u):$(id -g)" -e HOME=/tmp -e Q9_IN_CONTAINER=1 -e Q9_FLUX_DESCRIBE \
                -e Q9SDK="$(cd "$Q9SDK" && pwd -P)" -e Q9_FLUX="$(cd "$Q9_FLUX" && pwd -P)" \
                -e Q9_TOOLS="$(cd "$Q9_TOOLS" && pwd -P)" -e Q9_DIST="$(cd "$Q9_DIST" && pwd -P)" \
                $mounts "$image" sh "$(cd "$here" && pwd -P)/q9host.sh" "$what" "$host" "$version"
            ;;
        MACOS_X86_64)
            [ "$(this_host)" = MACOS_ARM64 ] || { echo "q9host: $host is built on a Mac" >&2; exit 2; }
            arch -x86_64 /usr/bin/true 2>/dev/null || {
                echo "q9host: Rosetta is missing: softwareupdate --install-rosetta" >&2; exit 2; }
            test -x /usr/local/bin/brew || {
                echo "q9host: $host needs the Intel Homebrew in /usr/local:" >&2
                echo '  arch -x86_64 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"' >&2
                echo '  arch -x86_64 /usr/local/bin/brew install python ninja meson pkg-config glib pixman capstone libslirp sdl2 zip' >&2
                exit 2; }
            exec arch -x86_64 /usr/bin/env PATH="/usr/local/bin:/usr/local/sbin:/usr/bin:/bin:/usr/sbin:/sbin" \
                sh "$here/q9host.sh" "$what" "$host" "$version"
            ;;
    esac
    echo "q9host: cannot build for $host on $(this_host)" >&2
    exit 2
}

if [ "$host" != "$(this_host)" ]; then
    if [ "$what" = flux ]; then
        prepare_sources
        # the container does not see the Git folders of worktrees: name the version here
        Q9_FLUX_DESCRIBE=$(git -C "$Q9_FLUX" describe --always --dirty 2>/dev/null || echo unknown)
        export Q9_FLUX_DESCRIBE
    fi
    run_elsewhere
fi

#-------------------------------------------------------------------------------------------------
# Here: this computer is the host
#-------------------------------------------------------------------------------------------------
if [ "$what" = devtools ]; then
    exec sh "$Q9SDK/q9setup.sh" devtools
fi

case "$host" in
    MACOS_*)
        # The cocoa window (PI400 screen), pixman, capstone (-d in_asm), slirp; nothing else.
        # apple-gfx (pvg) does not build with the macOS 27 SDK.
        display="--disable-pvg --enable-cocoa --disable-sdl --disable-sdl-image"
        ;;
    LINUX_*)
        # An SDL window (X11/Wayland, also WSLg) instead of cocoa.
        display="--enable-sdl --disable-sdl-image"
        ;;
esac
options="--target-list=aarch64-softmmu,arm-softmmu $display --disable-gnutls --disable-nettle --disable-gcrypt --disable-png --disable-vnc --disable-curl --disable-libssh --disable-libusb --disable-curses --disable-auth-pam --disable-zstd --disable-bzip2 --disable-gtk --disable-opengl --disable-spice --disable-dbus-display --disable-lzo --disable-snappy --disable-libcbor --disable-smartcard --disable-u2f --disable-libiscsi --disable-libnfs --disable-rbd --disable-virglrenderer --disable-blkio --disable-guest-agent --disable-tools"
# macOS arm64 keeps the folders it always had; every other host has its own below them
if [ "$host" = MACOS_ARM64 ]; then
    qemu_build=$PI400/build
    flux68k_dir=macos
else
    qemu_build=$PI400/build/$host_file
    flux68k_dir=$host_file
fi
qemu=$qemu_build/qemu-system-aarch64
qemu_arm=$qemu_build/qemu-system-arm
flux68k=$Q9_FLUX/Q9-Flux-68k/build/$flux68k_dir/q9.exe
work=$Q9_DIST/.work/ADDONS/flux-$host_file
out=$Q9_DIST/ADDONS/flux-$host_file
zip=$Q9_DIST/ZIP/q9-flux-$host_file-$version.zip

# QEMU: rebuilt when it is missing, lacks a Q9 model or the options changed
[ "$host" = "$(this_host)" ] && [ -z "${Q9_IN_CONTAINER:-}" ] && prepare_sources
mkdir -p "$qemu_build"
echo "$options" > "$qemu_build/q9-qemu-options.want"
if test -x "$qemu" && test -x "$qemu_arm" && "$qemu" -device help | grep -q q9-dhf &&
   "$qemu" -machine raspi4b,help | grep -q pi400= &&
   cmp -s "$qemu_build/q9-qemu-options.want" "$qemu_build/q9-qemu-options.txt"; then
    :
else
    (cd "$qemu_build" && rm -f q9-qemu-options.txt &&
     "$PI400/third_party/qemu/configure" --disable-docs $options &&
     mv q9-qemu-options.want q9-qemu-options.txt)
fi
(cd "$qemu_build" && ninja qemu-system-aarch64 qemu-system-arm)
"$qemu" -device help | grep -q q9-dhf || { echo "$qemu lacks the device q9-dhf" >&2; exit 1; }
"$qemu" -machine raspi4b,help | grep -q pi400= || { echo "$qemu lacks the Q9 Pi 400 model" >&2; exit 1; }

# Q9-Flux-68k (Musashi)
if [ "$host" = MACOS_ARM64 ]; then
    (cd "$Q9_FLUX/Q9-Flux-68k" && make native)
else
    (cd "$Q9_FLUX/Q9-Flux-68k" && make native PLATFORM_DIR="$flux68k_dir")
fi

rm -rf "$work" "$out"
mkdir -p "$work" "$out"
cp "$qemu" "$qemu_arm" "$PI400/bin/flux-q9-arm64" "$PI400/bin/flux-pi400" "$PI400/bin/flux-pizero" "$flux68k" "$out/"
cp "$Q9_TOOLS/DEVELOPMENT/fat/fat" "$out/fat"
chmod +x "$out/fat"
cp "$here/ADDON_FLUX.md" "$here/ADDON_FLUX_de.md" "$out/"
programs="qemu-system-aarch64 qemu-system-arm q9.exe"

case "$host" in
    MACOS_*)
        # The libraries of Homebrew into lib/ (q9bundle.py); sdl2-compat opens SDL3 itself
        sdl3="$(brew --prefix sdl3 2>/dev/null)/lib/libSDL3.0.dylib"
        # shellcheck disable=SC2086
        if [ -f "$sdl3" ] && otool -L "$out/qemu-system-aarch64" "$out/qemu-system-arm" "$out/q9.exe" | grep -q libSDL2; then
            python3 "$here/q9bundle.py" "$out" --extra "$sdl3=libSDL3.dylib" $programs
        else
            python3 "$here/q9bundle.py" "$out" $programs
        fi
        for c in "qemu-system-aarch64 --version" "qemu-system-arm --version" "q9.exe --q9-info"; do
            # shellcheck disable=SC2086
            if (cd "$out" && DYLD_PRINT_LIBRARIES=1 ./$c 2>&1) | grep -q -E "dyld.*(/opt/homebrew|/usr/local)"; then
                echo "$c: still loads Homebrew libraries" >&2
                exit 1
            fi
        done
        echo "The programs of flux need no Homebrew packages: their libraries are in lib/." > "$out/REQUIRES.txt"
        ;;
    LINUX_*)
        # Every library except the C library itself into lib/, found through RPATH $ORIGIN/lib;
        # SDL2 opens X11/Wayland itself at run time, from the system (WSLg has them).
        mkdir -p "$out/lib"
        # shellcheck disable=SC2086
        for p in $programs; do ldd "$out/$p"; done | awk '$2 == "=>" && $3 ~ /^\// {print $3}' | sort -u |
        while read -r lib; do
            case ${lib##*/} in
                libc.so*|libm.so*|libdl.so*|libpthread.so*|librt.so*|libresolv.so*|libutil.so*|ld-linux*) ;;
                *) cp -L "$lib" "$out/lib/" ;;
            esac
        done
        for p in $programs; do strip "$out/$p" && patchelf --set-rpath '$ORIGIN/lib' "$out/$p"; done
        for lib in "$out"/lib/*; do patchelf --set-rpath '$ORIGIN' "$lib"; done
        for p in $programs; do
            if ldd "$out/$p" | awk '$2 == "=>" {print $3}' | grep -v -e "^$out/lib/" -e '/libc\.so' -e '/libm\.so' \
                   -e '/libdl\.so' -e '/libpthread\.so' -e '/librt\.so' -e '/libresolv\.so' -e '/libutil\.so' | grep -q .; then
                echo "$p: loads libraries from outside the package:" >&2
                ldd "$out/$p" >&2
                exit 1
            fi
        done
        "$out/qemu-system-aarch64" --version | head -1
        "$out/q9.exe" --q9-info | head -1
        printf '%s\n' "The programs of flux need no packages but the C library (glibc 2.36 or newer);" \
            "their libraries are in lib/. The window uses X11 or Wayland (WSLg on Windows)." \
            "fat needs python3." > "$out/REQUIRES.txt"
        ;;
esac

{
    echo "add-on    flux $host"
    echo "version   $version"
    date -u "+date      %Y-%m-%d %H:%M:%S UTC"
    echo "Q9-Flux   ${Q9_FLUX_DESCRIBE:-$(git -C "$Q9_FLUX" describe --always --dirty 2>/dev/null || echo unknown)}"
    echo "QEMU      $("$qemu" --version | head -1)"
} > "$out/BUILD.txt"
if command -v shasum >/dev/null 2>&1; then sum="shasum -a 256"; else sum=sha256sum; fi
(cd "$out" && find . -type f ! -name SHA256SUMS | LC_ALL=C sort | xargs $sum) > "$work/sums"
mv "$work/sums" "$out/SHA256SUMS"
mkdir -p "$Q9_DIST/ZIP"
rm -f "$zip"
(cd "$out" && zip -qrX "$zip" .)
echo "Built $zip"
