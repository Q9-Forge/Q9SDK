#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        q9install.sh
#
# Description: Q9 installer (DOC/07_installer.md). Detects the host, then asks step by step
#              (installer/q9wizard.py: one question per page) and keeps the choice in a
#              .config file (Kconfig, read with the Kconfiglib copy in installer/kconfiglib).
#              Usage: q9install.sh [expert | menuconfig | summary | defconfig NAME | profiles
#                                   | env | host]
#              Without a command: the wizard; after "Install now? Y" env: q9env.sh is entered
#              into the start file of the shell (.zshrc, .bashrc ...), so new shells find the
#              tools; then q9setup.sh apply, once it exists. env --remove takes env out again.
#              expert: the whole menu (menuconfig) with every option, then summary and env.
#              Environment: Q9_INSTALL_CONFIG (default: .config beside this script), Q9_INSTALL_HOST (detected).
#              Needs Python 3 with curses; when it is missing the installer offers to set it
#              up (apt-get, dnf, zypper, pacman, apk, brew; sudo when not root). Q9_YES=1
#              answers such questions with yes. Start from the web: q9get.sh.
# Owner:       afoe
# Version:     0.7
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version: host detection, menuconfig, defconfig, summary    afoe
#   2  2026-12-17  Sets up a missing Python 3 (with curses) after asking            afoe
#   3  2026-12-17  Own names Q9_INSTALL_HOST/_CONFIG (q9env.sh uses Q9_HOST/_CONFIG) afoe
#   4  2026-12-18  env: q9env.sh into the shell start file, after the menu as well   afoe
#   5  2026-12-18  Menu through q9menu.py (key hints in plain words), a note first   afoe
#   6  2026-12-18  Q9_INSTALL_HOST_NAME for the menu (development computers)       afoe
#   7  2026-12-18  The wizard is the normal way; the menu is the expert mode        afoe
#-------------------------------------------------------------------------------------------------
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
install_dir=$here/installer
config=${Q9_INSTALL_CONFIG:-$here/.config}

detect_host() {
    case "$(uname -s)/$(uname -m)" in
        Darwin/arm64) echo MACOS_ARM64 ;;
        Darwin/x86_64) echo MACOS_X86_64 ;;
        Linux/x86_64) echo LINUX_X86_64 ;;
        Linux/aarch64|Linux/arm64) echo LINUX_ARM64 ;;
        MINGW*|MSYS*|CYGWIN*) echo WINDOWS ;;
        *) echo UNKNOWN ;;
    esac
}

python_ok() {
    # python3 that really runs (the macOS stub without Command Line Tools does not) and has curses
    command -v python3 >/dev/null 2>&1 && python3 -c 'import curses' >/dev/null 2>&1
}

ask_yes() {
    # Ask a yes/no question on the terminal; Q9_YES=1 answers yes, no terminal answers no
    [ "${Q9_YES:-0}" = 1 ] && return 0
    (: </dev/tty) 2>/dev/null || return 1
    printf '%s [Y/n] ' "$1" >/dev/tty 2>/dev/null
    read -r answer </dev/tty 2>/dev/null || return 1
    case "$answer" in ""|y|Y|yes|j|J|ja) return 0 ;; *) return 1 ;; esac
}

python_install_command() {
    # The command that installs Python 3 with curses on this host, or nothing
    sudo=
    if [ "$(id -u)" != 0 ]; then
        command -v sudo >/dev/null 2>&1 || return 0
        sudo='sudo '
    fi
    case "$Q9_INSTALL_HOST" in
        MACOS_*)
            command -v brew >/dev/null 2>&1 && echo "brew install python"
            return 0
            ;;
    esac
    if command -v apt-get >/dev/null 2>&1; then
        echo "${sudo}apt-get update && ${sudo}apt-get install -y python3"
    elif command -v dnf >/dev/null 2>&1; then
        echo "${sudo}dnf install -y python3"
    elif command -v zypper >/dev/null 2>&1; then
        echo "${sudo}zypper install -y python3 python3-curses"
    elif command -v pacman >/dev/null 2>&1; then
        echo "${sudo}pacman -S --needed --noconfirm python"
    elif command -v apk >/dev/null 2>&1; then
        echo "${sudo}apk add python3"
    fi
}

need_python() {
    # Python 3 with curses runs the menu: offer to set it up when it is missing
    python_ok && return 0
    echo "q9install: the menu needs Python 3 (with curses), which is missing here." >&2
    cmd=$(python_install_command)
    if [ -n "$cmd" ]; then
        if ask_yes "Set it up now with: $cmd ?"; then
            sh -c "$cmd" || { echo "q9install: setting up Python failed" >&2; exit 2; }
            python_ok && return 0
            echo "q9install: Python 3 is there now, but without curses" >&2
            exit 2
        fi
        echo "  set it up with: $cmd" >&2
    else
        case "$Q9_INSTALL_HOST" in
            MACOS_*)
                echo "  macOS: xcode-select --install   (Command Line Tools bring python3)" >&2 ;;
            LINUX_*)
                echo "  Linux: install python3 with the package manager of the system (as root)" >&2 ;;
            WINDOWS)
                echo "  Windows: python.org, then: py -m pip install windows-curses" >&2 ;;
        esac
    fi
    echo "  then start again: ./q9install.sh" >&2
    exit 2
}

kconfig() {
    # Run a Kconfiglib tool with the Q9 menu and the .config file
    tool=$1
    shift
    KCONFIG_CONFIG=$config PYTHONPATH=$install_dir/kconfiglib Q9_INSTALL_HOST=$Q9_INSTALL_HOST Q9_INSTALL_HOST_NAME="$Q9_INSTALL_HOST_NAME" \
        python3 "$install_dir/$tool" "$@"
}

Q9_INSTALL_HOST=${Q9_INSTALL_HOST:-$(detect_host)}
case "$Q9_INSTALL_HOST" in
    MACOS_ARM64) Q9_INSTALL_HOST_NAME="macOS, Apple silicon" ;;
    MACOS_X86_64) Q9_INSTALL_HOST_NAME="macOS, Intel" ;;
    LINUX_X86_64) Q9_INSTALL_HOST_NAME="Linux x86_64" ;;
    LINUX_ARM64) Q9_INSTALL_HOST_NAME="Linux arm64" ;;
    WINDOWS) Q9_INSTALL_HOST_NAME="Windows" ;;
    *) Q9_INSTALL_HOST_NAME="unknown ($(uname -s) $(uname -m))" ;;
esac
export Q9_INSTALL_HOST_NAME
export Q9_INSTALL_HOST
command=${1:-}
case "$command" in
    help|-h|--help|-\?)
        sed -n 's/^# Description: //p; s/^#              //p' "$0" | sed -n '1,14p'
        ;;
    host)
        echo "$Q9_INSTALL_HOST"
        ;;
    menuconfig)
        need_python
        cd "$install_dir" && kconfig q9menu.py Kconfig
        ;;
    defconfig)
        need_python
        [ "$#" -ge 2 ] || { echo "usage: q9install.sh defconfig NAME (see: q9install.sh profiles)" >&2; exit 2; }
        [ -f "$install_dir/configs/$2" ] || { echo "q9install: no profile $2" >&2; exit 2; }
        cd "$install_dir" && kconfig q9config.py defconfig "configs/$2"
        ;;
    profiles)
        ls "$install_dir/configs"
        ;;
    summary)
        need_python
        cd "$install_dir" && kconfig q9config.py summary
        ;;
    env)
        need_python
        shift
        cd "$install_dir" && kconfig q9config.py env "$@"
        ;;
    expert)
        need_python
        echo "Q9 installer, expert mode: the whole menu. Arrow keys move, Enter opens or"
        echo "chooses, [?] explains the selected line, Q quits and asks whether to save."
        [ -t 0 ] && [ "${Q9_YES:-0}" != 1 ] && { printf 'Press Enter to start ... '; read -r _; }
        (cd "$install_dir" && kconfig q9menu.py Kconfig)
        (cd "$install_dir" && kconfig q9config.py summary)
        [ -f "$config" ] || exit 0
        cd "$install_dir" && kconfig q9config.py env
        ;;
    "")
        need_python
        (cd "$install_dir" && kconfig q9wizard.py) || exit 0
        (cd "$install_dir" && kconfig q9config.py env)
        if grep -q '|apply|' "$here/q9setup.sh" 2>/dev/null; then
            exec sh "$here/q9setup.sh" apply
        fi
        echo
        echo "Your choice is saved in $config."
        echo "Setting it up (q9setup.sh apply) is the next step of the installer and not"
        echo "there yet; q9 summary shows the choice, q9 menu changes it."
        ;;
    *)
        echo "q9install: unknown command $command (help: q9install.sh help)" >&2
        exit 2
        ;;
esac
