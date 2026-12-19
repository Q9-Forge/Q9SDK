#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        q9.sh
#
# Description: The command q9: one entry point to the Q9 SDK from any folder. q9install.sh env
#              puts a small launcher "q9" into <installation folder>/bin (default ~/Q9/bin),
#              enters that folder into PATH and lets the launcher run this file with Q9SDK set
#              to the SDK it was installed from.
#                q9 menu [--expert] the installer, step by step (--expert: every option)
#                q9 summary         what is chosen and what will be set up
#                q9 install         set up the choice (q9setup.sh apply)
#                q9 doctor [...]    check this computer (q9doctor.sh)
#                q9 setup [...]     the SDK helper (q9setup.sh)
#                q9 emu [ARCH/NAME] list the emulators, or start one (DEVTOOLS/q9emu)
#                q9 update          fetch the newest SDK (git pull, or q9get.sh for an archive)
#                q9 env [--remove]  enter (or take out) the environment and this command
#                q9 sdk             print the folder of the SDK, e.g. cd "$(q9 sdk)"
#                q9 help            this text (also: q9 without a command, q9 -?)
# Owner:       afoe
# Version:     0.3
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-18  First version                                                    afoe
#   2  2026-12-18  Help with the SDK folder; also for q9 without a command, q9 -?   afoe
#   3  2026-12-18  q9 menu: the wizard; q9 menu --expert: the whole menu            afoe
#-------------------------------------------------------------------------------------------------
set -eu

if [ -z "${Q9SDK:-}" ]; then
    Q9SDK=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
fi
export Q9SDK
[ -f "$Q9SDK/q9install.sh" ] || { echo "q9: no Q9 SDK in $Q9SDK" >&2; exit 2; }

usage() {
    sed -n 's/^#                q9 /  q9 /p' "$Q9SDK/installer/q9.sh"
}

command=${1:-help}
[ "$#" -gt 0 ] && shift
case "$command" in
    menu)
        case "${1:-}" in
            "") exec sh "$Q9SDK/q9install.sh" ;;
            --expert) exec sh "$Q9SDK/q9install.sh" expert ;;
            *) echo "usage: q9 menu [--expert]" >&2; exit 2 ;;
        esac ;;
    summary)
        exec sh "$Q9SDK/q9install.sh" summary ;;
    env)
        exec sh "$Q9SDK/q9install.sh" env "$@" ;;
    install)
        if grep -q '|apply|' "$Q9SDK/q9setup.sh" 2>/dev/null; then
            exec sh "$Q9SDK/q9setup.sh" apply "$@"
        fi
        echo "q9: installing the choice (q9setup.sh apply) is not there yet; what it will set up:"
        exec sh "$Q9SDK/q9install.sh" summary ;;
    doctor)
        exec sh "$Q9SDK/q9doctor.sh" "$@" ;;
    setup)
        exec sh "$Q9SDK/q9setup.sh" "$@" ;;
    emu)
        exec sh "$Q9SDK/DEVTOOLS/q9emu" "$@" ;;
    update)
        if [ -e "$Q9SDK/.git" ] && command -v git >/dev/null 2>&1; then
            echo "q9: git pull in $Q9SDK"
            exec git -C "$Q9SDK" pull --ff-only
        fi
        exec sh "$Q9SDK/q9get.sh" --dir "$Q9SDK" --no-run "$@" ;;
    sdk)
        echo "$Q9SDK" ;;
    help|-h|--help|-\?)
        echo "q9 - the Q9 SDK from any folder (SDK: $Q9SDK)"
        echo
        echo "usage: q9 <command> [arguments]"
        usage ;;
    *)
        echo "q9: unknown command $command" >&2
        usage >&2
        exit 2 ;;
esac
