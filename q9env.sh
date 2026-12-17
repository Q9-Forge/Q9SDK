#-------------------------------------------------------------------------------------------------
# File:        q9env.sh
#
# Description: Sets the environment of a shell for the Q9 SDK on macOS and Linux: Q9SDK (from the
#              place of this file), PATH, the host letter and folder of the development system,
#              and optionally a build configuration. Source it, do not run it:
#                  . ./q9env.sh [CONFIG | --list | --help]
#              Settings that belong to one machine (tool locations, Wine) are read from
#              ~/.config/q9/env.sh when that file exists; it is not part of any repository.
# Owner:       afoe / cla
# Version:     0.11
#
# This file is part of the Q9-Forge repository. See https://github.com/Q9-Forge.
#
# Edition History
#---------+-----+--------------------------------------------------------------------------+------
# Date    | Ver.| Description                                                              | By
#---------+-----+--------------------------------------------------------------------------+------
# 26-12-02| 0.10| Initial version                                                          | cla
# 26-12-18| 0.11| Q9ENV_QUIET=1: no status line (for the shell start file, q9install.sh) | afoe
#---------+-----+--------------------------------------------------------------------------+------
#
# Variables set
#   Q9SDK          root of the SDK
#   Q9_HOST        system letter of this machine (A, I, L, R, H or W)
#   Q9_HOSTDIR     folder below DEVTOOLS of this machine (for example MACOS_ARM64)
#   Q9_CONFIG      the configuration given on the command line (its first letter must be Q9_HOST)
#   Q9_LOCAL_ENV   local settings file to read (default ~/.config/q9/env.sh)

#-------------------------------------------------------------------------------------------------
# Function:    q9env_host
# Description: Detect the development system and set Q9_HOST and Q9_HOSTDIR.
# Parameter:   none
# Return:      0 if the system is known, 1 otherwise
#-------------------------------------------------------------------------------------------------
q9env_host() {
    q9env_os=$(uname -s 2>/dev/null)
    q9env_cpu=$(uname -m 2>/dev/null)
    case "$q9env_os:$q9env_cpu" in
        Darwin:arm64)                Q9_HOST=A; Q9_HOSTDIR=MACOS_ARM64 ;;
        Darwin:x86_64)               Q9_HOST=I; Q9_HOSTDIR=MACOS_X86_64 ;;
        Linux:x86_64)                Q9_HOST=L; Q9_HOSTDIR=LINUX_X86_64 ;;
        Linux:aarch64|Linux:arm64)   Q9_HOST=R; Q9_HOSTDIR=LINUX_ARM64 ;;
        Linux:armv7l|Linux:armv6l)   Q9_HOST=H; Q9_HOSTDIR=LINUX_ARM32 ;;
        MINGW*:*|MSYS*:*|CYGWIN*:*)  Q9_HOST=W; Q9_HOSTDIR=WINDOWS_X86_64 ;;
        *) return 1 ;;
    esac
    return 0
}

#-------------------------------------------------------------------------------------------------
# Function:    q9env_list
# Description: List the configurations of $Q9SDK/Q9/SYS/qmake.conf; those that start with the
#              letter of this machine come first.
# Parameter:   none
# Return:      0
#-------------------------------------------------------------------------------------------------
q9env_list() {
    q9env_conf="$Q9SDK/Q9/SYS/qmake.conf"
    if [ ! -f "$q9env_conf" ]; then
        echo "q9env: no $q9env_conf" >&2
        return 1
    fi
    echo "Configurations that start on this machine ($Q9_HOST):"
    grep -o '^\[[A-Z0-9][A-Z0-9][A-Z0-9]\]' "$q9env_conf" | tr -d '[]' | grep "^$Q9_HOST" | tr '\n' ' '
    echo
    echo "All configurations:"
    grep -o '^\[[A-Z0-9][A-Z0-9][A-Z0-9]\]' "$q9env_conf" | tr -d '[]' | tr '\n' ' '
    echo
    return 0
}

#-------------------------------------------------------------------------------------------------
# Function:    q9env_main
# Description: Do the work of the file (kept in a function so that no helper variables stay behind
#              in the shell more than necessary).
# Parameter:   $1                                      empty, a configuration name, --list or --help
# Return:      0 on success, 1 on error
#-------------------------------------------------------------------------------------------------
q9env_main() {
    if [ -n "${BASH_VERSION:-}" ]; then
        q9env_self=${BASH_SOURCE[0]}
    elif [ -n "${ZSH_VERSION:-}" ]; then
        # shellcheck disable=SC2296
        q9env_self=${(%):-%x}
    else
        q9env_self=${Q9ENV_FILE:-}
    fi
    if [ -n "$q9env_self" ] && [ -f "$q9env_self" ]; then
        Q9SDK=$(cd "$(dirname "$q9env_self")" && pwd)
    elif [ -z "${Q9SDK:-}" ]; then
        echo "q9env: cannot find its own place; set Q9SDK or Q9ENV_FILE first" >&2
        return 1
    fi
    export Q9SDK

    if ! q9env_host; then
        echo "q9env: unknown development system $(uname -s) $(uname -m)" >&2
        return 1
    fi
    export Q9_HOST Q9_HOSTDIR

    case "${1:-}" in
        -h|--help)
            echo "usage: . $Q9SDK/q9env.sh [CONFIG | --list | --help]"
            echo "  sets Q9SDK, PATH, Q9_HOST ($Q9_HOST) and Q9_HOSTDIR ($Q9_HOSTDIR)"
            echo "  CONFIG  a configuration of qmake.conf that starts with $Q9_HOST; sets Q9_CONFIG"
            echo "  --list  list the configurations"
            return 0 ;;
        --list)
            q9env_list
            return $? ;;
    esac

    # PATH: the tools of this system.
    q9env_dir="$Q9SDK/DEVTOOLS/$Q9_HOSTDIR/BIN"
    if [ -d "$q9env_dir" ]; then
        case ":$PATH:" in *":$q9env_dir:"*) ;; *) PATH="$q9env_dir:$PATH" ;; esac
    fi
    export PATH

    # Settings of this machine.
    Q9_LOCAL_ENV=${Q9_LOCAL_ENV:-$HOME/.config/q9/env.sh}
    export Q9_LOCAL_ENV
    # shellcheck disable=SC1090
    [ -f "$Q9_LOCAL_ENV" ] && . "$Q9_LOCAL_ENV"

    if [ -n "${1:-}" ]; then
        case "$1" in
            [A-Z0-9][A-Z0-9][A-Z0-9]) ;;
            *) echo "q9env: '$1' is not a configuration name (three capital letters)" >&2; return 1 ;;
        esac
        case "$1" in
            "$Q9_HOST"*) Q9_CONFIG=$1; export Q9_CONFIG ;;
            *) echo "q9env: configuration $1 does not start on this machine (system letter $Q9_HOST)" >&2
               return 1 ;;
        esac
    fi
    [ "${Q9ENV_QUIET:-0}" = 1 ] ||
        echo "Q9SDK=$Q9SDK host=$Q9_HOST ($Q9_HOSTDIR)${Q9_CONFIG:+ config=$Q9_CONFIG}"
    return 0
}

q9env_main "$@"
q9env_status=$?
unset -f q9env_host q9env_list q9env_main 2>/dev/null
unset q9env_os q9env_cpu q9env_self q9env_dir q9env_conf
# A sourced file ends with return, an executed one with exit.
(return 0 2>/dev/null) && return $q9env_status
exit $q9env_status

