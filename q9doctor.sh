#!/bin/sh
#--------------------------------------------------------------------------------------------------
# File:        q9doctor.sh
#
# Description: Diagnostic check for a Q9 SDK host environment on macOS and Linux. Inspects host
#              platform detection, required/optional build and emulation tools, Q9 repositories,
#              host DEVTOOLS binaries and bootable target images/runners across x86, ARM64 and 68k.
# Owner:       gud / afoe
# Version:     0.10
#
# This file is part of the Q9-Forge repository. See https://github.com/Q9-Forge.
#
# Edition History
#---------+-----+--------------------------------------------------------------------------+------
# Date    | Ver.| Description                                                              | By
#---------+-----+--------------------------------------------------------------------------+------
# 26-12-07| 0.10| Initial version                                                          | gud
#---------+-----+--------------------------------------------------------------------------+------
#
# Usage: ./q9doctor.sh [--repos-dir DIR] [--strict] [--help]
set -u

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
Q9SDK=${Q9SDK:-$here}
repos_dir=${Q9_REPOS_DIR:-}
strict=0

usage() {
    cat <<'HELP'
Usage: ./q9doctor.sh [--repos-dir DIR] [--strict] [--help]

Check host prerequisites, Q9 repositories, host DEVTOOLS and target runners
for all three Q9 CPU architectures (x86, ARM64, 68k).

Options:
  --repos-dir DIR   Base directory containing sibling Q9 repositories
                    (default: $Q9_REPOS_DIR, $Q9SDK/SRC, or parent of $Q9SDK)
  --strict          Exit with status 1 if any core host tool is missing
  -h, --help        Show this help text
HELP
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        --repos-dir)
            [ "$#" -ge 2 ] || { echo "q9doctor: missing argument for --repos-dir" >&2; exit 2; }
            repos_dir=$2
            shift 2 ;;
        --strict)
            strict=1
            shift ;;
        -h|--help)
            usage
            exit 0 ;;
        *)
            echo "q9doctor: unknown option '$1' (try --help)" >&2
            exit 2 ;;
    esac
done

# Standard Homebrew locations on macOS (non-login shells).
[ -d /opt/homebrew/bin ] && PATH="/opt/homebrew/bin:$PATH"
[ -d /opt/homebrew/opt/llvm/bin ] && PATH="$PATH:/opt/homebrew/opt/llvm/bin"

ok_count=0
warn_count=0
miss_count=0
core_miss=0

say_ok()   { ok_count=$((ok_count + 1));   printf '  [OK]   %-22s %s\n' "$1" "$2"; }
say_warn() { warn_count=$((warn_count + 1)); printf '  [WARN] %-22s %s\n' "$1" "$2"; }
say_miss() { miss_count=$((miss_count + 1)); printf '  [MISS] %-22s %s\n' "$1" "$2"; }

detect_host() {
    os=$(uname -s 2>/dev/null)
    cpu=$(uname -m 2>/dev/null)
    case "$os:$cpu" in
        Darwin:arm64)                Q9_HOST=A; Q9_HOSTDIR=MACOS_ARM64 ;;
        Darwin:x86_64)               Q9_HOST=I; Q9_HOSTDIR=MACOS_X86_64 ;;
        Linux:x86_64)                Q9_HOST=L; Q9_HOSTDIR=LINUX_X86_64 ;;
        Linux:aarch64|Linux:arm64)   Q9_HOST=R; Q9_HOSTDIR=LINUX_ARM64 ;;
        Linux:armv7l|Linux:armv6l)   Q9_HOST=H; Q9_HOSTDIR=LINUX_ARM32 ;;
        MINGW*:*|MSYS*:*|CYGWIN*:*)  Q9_HOST=W; Q9_HOSTDIR=WINDOWS_X86_64 ;;
        *)                           Q9_HOST=?; Q9_HOSTDIR=UNKNOWN ;;
    esac
}

find_repo() {
    name=$1
    if [ -n "$repos_dir" ] && [ -d "$repos_dir/$name" ]; then
        printf '%s' "$repos_dir/$name"
        return 0
    fi
    for cand in \
        "$Q9SDK/SRC/$name" \
        "$Q9SDK/SRC/SYSTEM/$name" \
        "$Q9SDK/../$name"
    do
        if [ -d "$cand" ] && [ -n "$(ls -A "$cand" 2>/dev/null)" ]; then
            printf '%s' "$cand"
            return 0
        fi
    done
    # Also check sibling of the common git repository when invoked from a worktree.
    common=$(git -C "$here" rev-parse --git-common-dir 2>/dev/null || true)
    if [ -n "$common" ]; then
        cdir=$(CDPATH= cd -- "$here/$common/../.." 2>/dev/null && pwd || true)
        if [ -n "$cdir" ] && [ -d "$cdir/$name" ]; then
            printf '%s' "$cdir/$name"
            return 0
        fi
    fi
    return 1
}

check_cmd() {
    label=$1
    cmd=$2
    required=$3
    if p=$(command -v "$cmd" 2>/dev/null); then
        say_ok "$label" "$p"
    elif [ "$required" -eq 1 ]; then
        say_miss "$label" "not found in PATH"
        core_miss=$((core_miss + 1))
    else
        say_warn "$label" "optional tool not found in PATH"
    fi
}

detect_host
host_bin="$Q9SDK/DEVTOOLS/$Q9_HOSTDIR/BIN"

echo "=== Q9SDK Doctor ==="
echo "Host platform:"
if [ "$Q9_HOST" != "?" ]; then
    say_ok "platform" "Q9_HOST=$Q9_HOST  Q9_HOSTDIR=$Q9_HOSTDIR"
else
    say_miss "platform" "unsupported host ($(uname -s) $(uname -m))"
    core_miss=$((core_miss + 1))
fi
say_ok "Q9SDK" "$Q9SDK"

echo ""
echo "Host build and emulation tools:"
if command -v clang >/dev/null 2>&1; then
    say_ok "cc / clang" "$(command -v clang)"
elif command -v cc >/dev/null 2>&1; then
    say_ok "cc / clang" "$(command -v cc)"
else
    say_miss "cc / clang" "no C compiler found"
    core_miss=$((core_miss + 1))
fi
check_cmd "clang++" "clang++" 0
check_cmd "make" "make" 1
check_cmd "python3" "python3" 1
check_cmd "git" "git" 1
check_cmd "ld.lld" "ld.lld" 0
check_cmd "llvm-readelf" "llvm-readelf" 0
check_cmd "llvm-objcopy" "llvm-objcopy" 0
check_cmd "qemu-system-i386" "qemu-system-i386" 0
check_cmd "qemu-system-aarch64" "qemu-system-aarch64" 0
check_cmd "expect" "expect" 0

echo ""
echo "Q9 repositories:"
repo_os=$(find_repo Q9-OS || true)
repo_qcc=$(find_repo Q9-QCC || true)
repo_tools=$(find_repo Q9-Tools || true)
repo_flux=$(find_repo Q9-Flux || true)
for pair in "Q9-OS:$repo_os" "Q9-QCC:$repo_qcc" "Q9-Tools:$repo_tools" "Q9-Flux:$repo_flux"; do
    rname=${pair%%:*}
    rpath=${pair#*:}
    if [ -n "$rpath" ]; then
        say_ok "$rname" "$rpath"
    else
        say_warn "$rname" "not found (use --repos-dir DIR or git submodule update)"
    fi
done

echo ""
echo "SDK host DEVTOOLS ($host_bin):"
devtools_missing=0
for tool in qmake qcc qcpp qcir qir68k qo68k qost qr68k ql68k \
            qirarm64 qoarm64 qrarm64 qlarm64 iso2kr kr2iso xiz; do
    if [ -x "$host_bin/$tool" ]; then
        say_ok "$tool" "$host_bin/$tool"
    else
        say_warn "$tool" "not built yet"
        devtools_missing=$((devtools_missing + 1))
    fi
done

echo ""
echo "Target images and runners (x86 / ARM64 / 68k):"
if [ -n "$repo_os" ] && [ -x "$repo_os/tools/image/x86/mk_x86_image.sh" ]; then
    say_ok "x86 builder" "$repo_os/tools/image/x86/mk_x86_image.sh"
else
    say_warn "x86 builder" "Q9-OS x86 image builder not found"
fi
if [ -f "$Q9SDK/DIST/x86/q9kernel.elf" ] && [ -f "$Q9SDK/DIST/x86/bootfile" ]; then
    say_ok "x86 DIST image" "$Q9SDK/DIST/x86"
else
    say_warn "x86 DIST image" "not built yet (run: ./q9setup.sh x86)"
fi

arm64_runner=""
if [ -n "$repo_flux" ] && [ -x "$repo_flux/Q9-Flux-PI400/bin/flux-q9-arm64" ]; then
    arm64_runner="$repo_flux/Q9-Flux-PI400/bin/flux-q9-arm64"
fi
if [ -n "$arm64_runner" ]; then
    say_ok "ARM64 runner" "$arm64_runner"
else
    say_warn "ARM64 runner" "Q9-Flux-PI400/bin/flux-q9-arm64 not found"
fi
if [ -f "$Q9SDK/DIST/ARM64/Pi400/q9boot.elf" ]; then
    say_ok "ARM64 DIST image" "$Q9SDK/DIST/ARM64/Pi400/q9boot.elf"
else
    say_warn "ARM64 DIST image" "not present in $Q9SDK/DIST/ARM64/Pi400"
fi

flux68k_bin=""
if [ -n "$repo_flux" ]; then
    for cand in "$repo_flux/Q9-Flux-68k/build/macos/q9.exe" "$repo_flux/Q9-Flux-68k/build/q9"; do
        [ -x "$cand" ] && flux68k_bin=$cand && break
    done
fi
if [ -n "$flux68k_bin" ]; then
    say_ok "68k emulator" "$flux68k_bin"
else
    say_warn "68k emulator" "Q9-Flux-68k binary not built yet"
fi
if [ -d "$Q9SDK/Q9/68K/CMDS_BY/AQQ" ]; then
    n68=$(ls -1 "$Q9SDK/Q9/68K/CMDS_BY/AQQ" 2>/dev/null | wc -l | tr -d ' ')
    say_ok "68k CMDS_BY/AQQ" "$n68 tool binaries"
else
    say_warn "68k CMDS_BY/AQQ" "no built 68k tools directory yet"
fi

echo ""
echo "Summary: OK=$ok_count  WARN=$warn_count  MISS=$miss_count"
echo "Next steps:"
echo "  1. Load SDK environment:  . ./q9env.sh"
if [ "$devtools_missing" -gt 0 ]; then
    echo "  2. Build host DEVTOOLS:   ./q9setup.sh devtools"
fi
echo "  3. Build pure Q9 x86:     ./q9setup.sh x86"
echo "  4. Run x86 QEMU smoke:    ./q9setup.sh test-x86"
echo "  5. See full guide:        DOC/QUICKSTART.md (or DOC/QUICKSTART_de.md)"

if [ "$strict" -eq 1 ] && [ "$core_miss" -gt 0 ]; then
    echo "q9doctor: --strict failed ($core_miss core host tool(s) missing)" >&2
    exit 1
fi
exit 0
