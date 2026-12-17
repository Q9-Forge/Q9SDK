#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        q9install.sh
#
# Description: Q9 installer (DOC/07_installer.md). Detects the host, then runs the menu
#              (Kconfig, read with the Kconfiglib copy in installer/kconfiglib) and keeps
#              the choice in a .config file. Step 1 of the installer: the menu, ready-made
#              profiles and a summary of the choice; installing (packages, sources, images,
#              emulators) follows in later steps.
#              Usage: q9install.sh [menuconfig | summary | defconfig NAME | profiles | host | help]
#              Without a command: menuconfig, then summary.
#              Environment: Q9_CONFIG (default: .config beside this script), Q9_HOST (detected).
#              Needs Python 3 with curses (macOS: Command Line Tools; Linux: python3).
# Owner:       afoe
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version: host detection, menuconfig, defconfig, summary    afoe
#-------------------------------------------------------------------------------------------------
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
install_dir=$here/installer
config=${Q9_CONFIG:-$here/.config}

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

need_python() {
    if ! command -v python3 >/dev/null 2>&1; then
        echo "q9install: Python 3 is needed for the menu." >&2
        case "$Q9_HOST" in
            MACOS_*) echo "  macOS: xcode-select --install   (Command Line Tools bring python3)" >&2 ;;
            LINUX_*) echo "  Linux: sudo apt-get install python3   (or the package manager of the system)" >&2 ;;
        esac
        exit 2
    fi
}

kconfig() {
    # Run a Kconfiglib tool with the Q9 menu and the .config file
    tool=$1
    shift
    KCONFIG_CONFIG=$config PYTHONPATH=$install_dir/kconfiglib Q9_HOST=$Q9_HOST \
        python3 "$install_dir/$tool" "$@"
}

Q9_HOST=${Q9_HOST:-$(detect_host)}
export Q9_HOST
command=${1:-}
case "$command" in
    help|-h|--help|-\?)
        sed -n 's/^# Description: //p; s/^#              //p' "$0" | sed -n '1,9p'
        ;;
    host)
        echo "$Q9_HOST"
        ;;
    menuconfig)
        need_python
        cd "$install_dir" && kconfig kconfiglib/menuconfig.py Kconfig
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
    "")
        need_python
        (cd "$install_dir" && kconfig kconfiglib/menuconfig.py Kconfig)
        cd "$install_dir" && kconfig q9config.py summary
        ;;
    *)
        echo "q9install: unknown command $command (help: q9install.sh help)" >&2
        exit 2
        ;;
esac
