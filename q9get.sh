#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        q9get.sh
#
# Description: Start script of the Q9 installer (DOC/07_installer.md). Fetches the Q9 SDK as an
#              archive from GitHub (no git needed, no submodules), unpacks it into a folder
#              and starts q9install.sh there. Meant to be run straight from the web:
#                curl -fsSL https://raw.githubusercontent.com/Q9-Forge/Q9SDK/main/q9get.sh | sh
#              Debian/Ubuntu without curl:
#                sudo apt update && sudo apt install -y curl && curl -fsSL .../q9get.sh | sh
#              Options (after "sh -s --" when piped):
#                --dir DIR      folder for the SDK (default: ~/Q9/Q9SDK; ~/Q9 is the
#                               installation folder the menu offers)
#                --branch NAME  branch of Q9-Forge/Q9SDK (default: main)
#                --url URL      archive to unpack instead (.tar.gz; for tests)
#                --no-run       only fetch and unpack, do not start q9install.sh
#              A folder that already holds a Q9 SDK is refreshed in place; the choice made
#              there (.config) is kept. Any other folder that is not empty is left alone.
# Owner:       afoe
# Version:     0.2
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version                                                    afoe
#   2  2026-12-18  apt update before apt install curl (fresh Debian has no lists)   afoe
#-------------------------------------------------------------------------------------------------
set -eu

repo=Q9-Forge/Q9SDK
dir=${Q9_DIR:-$HOME/Q9/Q9SDK}
branch=main
url=
run=1

die() {
    echo "q9get: $*" >&2
    exit 2
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        --dir) [ "$#" -ge 2 ] || die "--dir needs a folder"; dir=$2; shift ;;
        --branch) [ "$#" -ge 2 ] || die "--branch needs a name"; branch=$2; shift ;;
        --url) [ "$#" -ge 2 ] || die "--url needs an address"; url=$2; shift ;;
        --no-run) run=0 ;;
        -h|--help)
            echo "usage: q9get.sh [--dir DIR] [--branch NAME] [--url URL] [--no-run]"
            echo "  piped: curl -fsSL .../q9get.sh | sh -s -- [options]"
            exit 0
            ;;
        *) die "unknown option $1 (see the head of q9get.sh)" ;;
    esac
    shift
done
[ -n "$url" ] || url=https://github.com/$repo/archive/refs/heads/$branch.tar.gz

# A program to download with: curl, else wget
if command -v curl >/dev/null 2>&1; then
    fetch() { curl -fsSL "$1" -o "$2"; }
elif command -v wget >/dev/null 2>&1; then
    fetch() { wget -q "$1" -O "$2"; }
else
    die "neither curl nor wget found. Debian/Ubuntu: sudo apt update && sudo apt install -y curl"
fi
command -v tar >/dev/null 2>&1 || die "tar not found"
command -v gzip >/dev/null 2>&1 || die "gzip not found"

# The target folder: new, empty, or an earlier Q9 SDK
if [ -d "$dir" ] && [ -n "$(ls -A "$dir" 2>/dev/null)" ] && [ ! -f "$dir/q9install.sh" ]; then
    die "$dir is not empty and holds no Q9 SDK; choose another folder with --dir"
fi
mkdir -p "$dir"
dir=$(CDPATH= cd -- "$dir" && pwd)

tmp=$(mktemp -d "${TMPDIR:-/tmp}/q9get.XXXXXX")
trap 'rm -rf "$tmp"' EXIT INT TERM
echo "q9get: fetching $url"
fetch "$url" "$tmp/q9sdk.tar.gz" || die "download failed: $url"
mkdir "$tmp/x"
gzip -dc "$tmp/q9sdk.tar.gz" | (cd "$tmp/x" && tar -xf -) || die "the archive could not be unpacked"
# GitHub archives hold one top folder (Q9SDK-<branch>)
set -- "$tmp"/x/*
[ "$#" -eq 1 ] && [ -f "$1/q9install.sh" ] || die "the archive holds no Q9 SDK"
(cd "$1" && tar -cf - .) | (cd "$dir" && tar -xf -)
chmod +x "$dir/q9install.sh" "$dir/q9get.sh" 2>/dev/null || true
echo "q9get: Q9 SDK ($branch) in $dir"
rm -rf "$tmp"
trap - EXIT INT TERM

[ "$run" = 1 ] || exit 0
# Piped from curl, stdin is the script itself: the menu reads the terminal instead
cd "$dir"
if [ -t 0 ]; then
    exec sh ./q9install.sh
elif (exec </dev/tty) 2>/dev/null; then
    exec sh ./q9install.sh </dev/tty
else
    echo "q9get: no terminal; start the installer with: cd $dir && ./q9install.sh"
fi
