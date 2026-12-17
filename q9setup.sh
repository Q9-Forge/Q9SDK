#!/bin/sh
#--------------------------------------------------------------------------------------------------
# File:        q9setup.sh
#
# Description: Safe entry-point and bootstrap helper for the Q9 SDK on macOS and Linux. Supports
#              environment diagnostics (check), building host DEVTOOLS (devtools), building and
#              booting the pure Q9 x86 image (x86, run-x86, test-x86), and running quick SDK tests
#              (test). Performs no downloads, never uses sudo, and contains no hard-coded user paths.
# Owner:       gud / afoe
# Version:     0.12
#
# This file is part of the Q9-Forge repository. See https://github.com/Q9-Forge.
#
# Edition History
#---------+-----+--------------------------------------------------------------------------+------
# Date    | Ver.| Description                                                              | By
#---------+-----+--------------------------------------------------------------------------+------
# 26-12-07| 0.10| Initial version                                                          | gud
# 26-12-07| 0.11| Build ARM64 host DEVTOOLS (qirarm64, qoarm64, qrarm64, qlarm64) in       | gud
#         |     | devtools command directly into $Q9SDK/DEVTOOLS/$Q9_HOSTDIR/BIN/          |
# 26-12-18| 0.12| env: q9env.sh into the shell start file (q9install.sh env)                | afoe
#---------+-----+--------------------------------------------------------------------------+------
#
# Usage: ./q9setup.sh [--dry-run] [--repos-dir DIR] <check|env|devtools|x86|run-x86|test-x86|test>
set -eu

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
Q9SDK=${Q9SDK:-$here}
export Q9SDK

dry_run=0
repos_dir=${Q9_REPOS_DIR:-}
cmd=""

usage() {
    cat <<'HELP'
Usage: ./q9setup.sh [options] <command>

Commands:
  check       Run ./q9doctor.sh to inspect host tools, repos, DEVTOOLS and targets
  env         Enter q9env.sh into the shell start file (.zshrc, .bashrc ...) and the
              settings of the installer choice into ~/.config/q9/env.sh; env --remove
              takes both out (./q9install.sh env)
  devtools    Build host DEVTOOLS (qmake, Q9-QCC 68k + ARM64 toolchains, host Q9-Tools)
              into $Q9SDK/DEVTOOLS/$Q9_HOSTDIR/BIN/
  x86         Build the pure Q9 x86 image (q9kernel.elf, bootfile, disk.img) into
              $Q9SDK/DIST/x86/ (zero third-party binaries)
  run-x86     Boot $Q9SDK/DIST/x86/ interactively in qemu-system-i386
  test-x86    Run the automated 42-check pure Q9 x86 QEMU smoke test
  test        Run available SDK quick checks (q9env, doctor/setup, optional host tools)

Options:
  -n, --dry-run     Print commands that would be executed without modifying files
  --repos-dir DIR   Directory containing Q9-OS, Q9-QCC, Q9-Tools, Q9-Flux
  -h, --help        Show this help text
HELP
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        -n|--dry-run)
            dry_run=1
            shift ;;
        --repos-dir)
            [ "$#" -ge 2 ] || { echo "q9setup: missing argument for --repos-dir" >&2; exit 2; }
            repos_dir=$2
            shift 2 ;;
        -h|--help)
            usage
            exit 0 ;;
        check|env|devtools|x86|run-x86|test-x86|test)
            cmd=$1
            shift
            break ;;
        *)
            echo "q9setup: unknown option or command '$1' (try --help)" >&2
            exit 2 ;;
    esac
done

[ -n "$cmd" ] || { usage; exit 2; }

[ -d /opt/homebrew/bin ] && PATH="/opt/homebrew/bin:$PATH"
[ -d /opt/homebrew/opt/llvm/bin ] && PATH="$PATH:/opt/homebrew/opt/llvm/bin"

detect_host() {
    os=$(uname -s 2>/dev/null)
    cpu=$(uname -m 2>/dev/null)
    case "$os:$cpu" in
        Darwin:arm64)                Q9_HOST=A; Q9_HOSTDIR=MACOS_ARM64;  Q9_HOST_CFG=ACA ;;
        Darwin:x86_64)               Q9_HOST=I; Q9_HOSTDIR=MACOS_X86_64; Q9_HOST_CFG=ICI ;;
        Linux:x86_64)                Q9_HOST=L; Q9_HOSTDIR=LINUX_X86_64; Q9_HOST_CFG=LGL ;;
        Linux:aarch64|Linux:arm64)   Q9_HOST=R; Q9_HOSTDIR=LINUX_ARM64;  Q9_HOST_CFG=RGR ;;
        Linux:armv7l|Linux:armv6l)   Q9_HOST=H; Q9_HOSTDIR=LINUX_ARM32;  Q9_HOST_CFG=HGH ;;
        *)
            echo "q9setup: unsupported host $(uname -s) $(uname -m)" >&2
            exit 1 ;;
    esac
    export Q9_HOST Q9_HOSTDIR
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

run_step() {
    if [ "$dry_run" -eq 1 ]; then
        printf '[dry-run] %s\n' "$*"
        return 0
    fi
    printf '+ %s\n' "$*"
    "$@"
}

detect_host
host_bin="$Q9SDK/DEVTOOLS/$Q9_HOSTDIR/BIN"

case "$cmd" in
    env)
        if [ "$dry_run" -eq 1 ]; then
            printf '[dry-run] %s\n' "sh $here/q9install.sh env $*"
            exit 0
        fi
        exec sh "$here/q9install.sh" env "$@" ;;

    check)
        if [ -n "$repos_dir" ]; then
            exec sh "$here/q9doctor.sh" --repos-dir "$repos_dir" "$@"
        else
            exec sh "$here/q9doctor.sh" "$@"
        fi ;;

    devtools)
        repo_qcc=$(find_repo Q9-QCC || true)
        repo_tools=$(find_repo Q9-Tools || true)
        [ -n "$repo_qcc" ] || { echo "q9setup: Q9-QCC repository not found (use --repos-dir DIR)" >&2; exit 1; }
        cc_bin=${CC:-cc}

        echo "Building host DEVTOOLS into $host_bin (host=$Q9_HOSTDIR, config=$Q9_HOST_CFG)"
        run_step mkdir -p "$host_bin"

        # 1. Bootstrap qmake from Q9-Make if not present or always refresh.
        if [ -f "$repo_qcc/Q9-Make/src/qmake.c" ]; then
            run_step "$cc_bin" -std=c99 -O2 -I"$repo_qcc/Q9-Make/src" \
                "$repo_qcc/Q9-Make/src/qmake.c" "$repo_qcc/Q9-Make/src/platform_posix.c" \
                -o "$host_bin/qmake"
        else
            echo "q9setup: Q9-Make/src/qmake.c not found under $repo_qcc" >&2
            exit 1
        fi

        # 2. Build Q9-QCC frontend, driver, optimizer and 68k host DEVTOOLS directly into $host_bin
        #    (portable across macOS/Linux and writes zero intermediate files into Q9-QCC).
        c89_extra=""
        case "$Q9_HOST" in
            A|I) c89_extra="-Wno-builtin-requires-header" ;;
        esac
        [ -f "$repo_qcc/Q9-QCC/src/qcc.c" ] && \
            run_step "$cc_bin" -std=c89 -O2 -Wall -Wextra \
                -o "$host_bin/qcc" "$repo_qcc/Q9-QCC/src/qcc.c"
        [ -f "$repo_qcc/Q9-FRONTEND-C/q9-qcpp/src/qcpp.c" ] && \
            run_step "$cc_bin" -std=c89 -O2 -Wall -Wextra $c89_extra \
                -o "$host_bin/qcpp" "$repo_qcc/Q9-FRONTEND-C/q9-qcpp/src/qcpp.c"
        [ -f "$repo_qcc/Q9-FRONTEND-C/q9-qcir/data/qcc_p.c" ] && \
            run_step "$cc_bin" -std=c89 -O2 -Wall -Wextra \
                -o "$host_bin/qcir" "$repo_qcc/Q9-FRONTEND-C/q9-qcir/data/qcc_p.c"
        [ -f "$repo_qcc/Q9-BACKEND-68K/q9-qir68k/src/qcc_backend_c.cpp" ] && \
            run_step "$cc_bin" -x c -std=c11 -O2 -Wall -Wextra \
                -o "$host_bin/qir68k" "$repo_qcc/Q9-BACKEND-68K/q9-qir68k/src/qcc_backend_c.cpp"
        [ -f "$repo_qcc/Q9-BACKEND-68K/q9-qo68k/src/main.c" ] && \
            run_step "$cc_bin" -std=c89 -O2 -Wall -Wextra \
                -o "$host_bin/qo68k" "$repo_qcc/Q9-BACKEND-68K/q9-qo68k/src/main.c"
        [ -f "$repo_qcc/Q9-OPTIMIZER/q9-qost/src/qost.c" ] && \
            run_step "$cc_bin" -std=c89 -O2 -Wall -Wextra \
                -o "$host_bin/qost" "$repo_qcc/Q9-OPTIMIZER/q9-qost/src/qost.c"
        [ -f "$repo_qcc/Q9-BACKEND-68K/q9-qr68k/src/qr68.c" ] && \
            run_step "$cc_bin" -std=c89 -O2 -Wall -Wextra $c89_extra \
                -o "$host_bin/qr68k" "$repo_qcc/Q9-BACKEND-68K/q9-qr68k/src/qr68.c"
        [ -f "$repo_qcc/Q9-BACKEND-68K/q9-ql68k/src/ql68.c" ] && \
            run_step "$cc_bin" -std=c89 -O2 -Wall -Wextra $c89_extra \
                -o "$host_bin/ql68k" "$repo_qcc/Q9-BACKEND-68K/q9-ql68k/src/ql68.c"

        # 3. Build Q9-QCC ARM64 host DEVTOOLS directly into $host_bin (zero writes in Q9-QCC).
        arm64_dir="$repo_qcc/Q9-BACKEND-ARM64"
        if [ -d "$arm64_dir" ]; then
            [ -f "$arm64_dir/q9-qirarm64/src/qcc_arm64_backend_c.cpp" ] && \
                run_step "$cc_bin" -x c -std=c11 -O2 -Wall -Wextra \
                    -o "$host_bin/qirarm64" "$arm64_dir/q9-qirarm64/src/qcc_arm64_backend_c.cpp"
            [ -f "$arm64_dir/q9-qoarm64/src/qoarm64.c" ] && \
                run_step "$cc_bin" -std=c11 -O2 -Wall -Wextra \
                    -o "$host_bin/qoarm64" "$arm64_dir/q9-qoarm64/src/qoarm64.c"
            [ -f "$arm64_dir/q9-qrarm64/src/qrarm64.c" ] && \
                run_step "$cc_bin" -std=c11 -O2 -Wall -Wextra -I"$arm64_dir/include" \
                    -o "$host_bin/qrarm64" "$arm64_dir/q9-qrarm64/src/qrarm64.c"
            [ -f "$arm64_dir/q9-qlarm64/src/qlarm64.c" ] && \
                run_step "$cc_bin" -std=c11 -O2 -Wall -Wextra -I"$arm64_dir/include" \
                    -o "$host_bin/qlarm64" "$arm64_dir/q9-qlarm64/src/qlarm64.c"
        else
            echo "q9setup: Q9-BACKEND-ARM64 not found under $repo_qcc; skipped ARM64 host tools"
        fi

        # 4. Build Q9-Tools host utilities (iso2kr, kr2iso, xiz) if Q9-Tools is available.
        if [ -n "$repo_tools" ]; then
            [ -f "$repo_tools/DEVELOPMENT/iso2kr/iso2kr.c" ] && \
                run_step "$cc_bin" -std=c99 -O2 "$repo_tools/DEVELOPMENT/iso2kr/iso2kr.c" -o "$host_bin/iso2kr"
            [ -f "$repo_tools/DEVELOPMENT/kr2iso/kr2iso.c" ] && \
                run_step "$cc_bin" -std=c99 -O2 "$repo_tools/DEVELOPMENT/kr2iso/kr2iso.c" -o "$host_bin/kr2iso"
            [ -f "$repo_tools/DEVELOPMENT/xiz/xiz.c" ] && \
                run_step "$cc_bin" -std=c11 -O2 "$repo_tools/DEVELOPMENT/xiz/xiz.c" -o "$host_bin/xiz"
        else
            echo "q9setup: Q9-Tools not found; skipped host utilities (iso2kr, kr2iso, xiz)"
        fi
        echo "Host DEVTOOLS step complete." ;;

    x86)
        repo_os=$(find_repo Q9-OS || true)
        [ -n "$repo_os" ] && [ -f "$repo_os/tools/image/x86/mk_x86_image.sh" ] || {
            echo "q9setup: Q9-OS x86 image builder not found (use --repos-dir DIR)" >&2
            exit 1
        }
        out_x86="$Q9SDK/DIST/x86"
        run_step mkdir -p "$out_x86"
        run_step sh "$repo_os/tools/image/x86/mk_x86_image.sh" "$out_x86"
        echo "Pure Q9 x86 image ready in $out_x86" ;;

    run-x86)
        repo_os=$(find_repo Q9-OS || true)
        [ -n "$repo_os" ] && [ -f "$repo_os/tools/image/x86/run_x86_qemu.sh" ] || {
            echo "q9setup: Q9-OS x86 QEMU runner not found (use --repos-dir DIR)" >&2
            exit 1
        }
        run_step sh "$repo_os/tools/image/x86/run_x86_qemu.sh" "$Q9SDK/DIST/x86" ;;

    test-x86)
        repo_os=$(find_repo Q9-OS || true)
        [ -n "$repo_os" ] && [ -f "$repo_os/tools/image/x86/test_x86_image.sh" ] || {
            echo "q9setup: Q9-OS x86 smoke test not found (use --repos-dir DIR)" >&2
            exit 1
        }
        run_step sh "$repo_os/tools/image/x86/test_x86_image.sh" ;;

    test)
        run_step sh "$here/tests/q9env_test.sh"
        if [ -f "$here/tests/test_doctor_setup.sh" ]; then
            run_step sh "$here/tests/test_doctor_setup.sh"
        fi
        if [ -n "$repos_dir" ]; then
            run_step sh "$here/q9doctor.sh" --repos-dir "$repos_dir"
        else
            run_step sh "$here/q9doctor.sh"
        fi
        repo_tools=$(find_repo Q9-Tools || true)
        if [ -n "$repo_tools" ] && [ -f "$repo_tools/tools/tests/run_tool_tests.sh" ]; then
            run_step sh "$repo_tools/tools/tests/run_tool_tests.sh" --target host
        fi
        echo "Q9SDK quick tests passed." ;;
esac
