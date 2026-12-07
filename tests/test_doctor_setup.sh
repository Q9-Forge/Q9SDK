#!/bin/sh
#--------------------------------------------------------------------------------------------------
# File:        test_doctor_setup.sh
#
# Description: Smoke test for q9doctor.sh and q9setup.sh: verifies POSIX sh syntax (sh -n),
#              --help output, diagnostic run, and safe --dry-run execution of devtools and x86.
# Owner:       gud / afoe
# Version:     0.11
#
# This file is part of the Q9-Forge repository. See https://github.com/Q9-Forge.
#
# Edition History
#---------+-----+--------------------------------------------------------------------------+------
# Date    | Ver.| Description                                                              | By
#---------+-----+--------------------------------------------------------------------------+------
# 26-12-07| 0.10| Initial version                                                          | gud
# 26-12-07| 0.11| Verify --dry-run devtools plans all 4 ARM64 host DEVTOOLS                | gud
#---------+-----+--------------------------------------------------------------------------+------
set -eu

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
sdk=$(CDPATH= cd -- "$here/.." && pwd)

# 1. POSIX shell syntax checks.
sh -n "$sdk/q9doctor.sh"
sh -n "$sdk/q9setup.sh"
sh -n "$sdk/q9env.sh"

# 2. --help exits 0 and prints usage.
out=$("$sdk/q9doctor.sh" --help)
printf '%s\n' "$out" | grep -q "Usage: ./q9doctor.sh"

out=$("$sdk/q9setup.sh" --help)
printf '%s\n' "$out" | grep -q "Usage: ./q9setup.sh"

# 3. Diagnostic doctor run exits 0 and prints summary.
out=$("$sdk/q9doctor.sh")
printf '%s\n' "$out" | grep -q "=== Q9SDK Doctor ==="
printf '%s\n' "$out" | grep -q "Summary: OK="

# 4. Safe --dry-run for devtools and x86 (with synthetic mock repos dir so test works standalone).
tmp=$(mktemp -d "${TMPDIR:-/tmp}/q9sdk-setup-test.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/Q9-QCC/Q9-Make/src" \
    "$tmp/Q9-QCC/Q9-BACKEND-ARM64/include" \
    "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qirarm64/src" \
    "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qoarm64/src" \
    "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qrarm64/src" \
    "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qlarm64/src" \
    "$tmp/Q9-OS/tools/image/x86"
: > "$tmp/Q9-QCC/Q9-Make/src/qmake.c"
: > "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qirarm64/src/qcc_arm64_backend_c.cpp"
: > "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qoarm64/src/qoarm64.c"
: > "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qrarm64/src/qrarm64.c"
: > "$tmp/Q9-QCC/Q9-BACKEND-ARM64/q9-qlarm64/src/qlarm64.c"
: > "$tmp/Q9-OS/tools/image/x86/mk_x86_image.sh"

out=$("$sdk/q9setup.sh" --dry-run --repos-dir "$tmp" devtools)
printf '%s\n' "$out" | grep -q "\[dry-run\]"
printf '%s\n' "$out" | grep -q "qmake"
printf '%s\n' "$out" | grep -q "qirarm64"
printf '%s\n' "$out" | grep -q "qoarm64"
printf '%s\n' "$out" | grep -q "qrarm64"
printf '%s\n' "$out" | grep -q "qlarm64"

out=$("$sdk/q9setup.sh" --dry-run --repos-dir "$tmp" x86)
printf '%s\n' "$out" | grep -q "\[dry-run\]"
printf '%s\n' "$out" | grep -q "mk_x86_image.sh"

echo "q9doctor/q9setup test: OK"
