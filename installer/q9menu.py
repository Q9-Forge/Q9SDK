#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        q9menu.py
#
# Description: Starts the menu of the Q9 installer: Kconfiglib's menuconfig (unchanged copy in
#              kconfiglib/) with key hints of our own at the bottom, in plain words.
#              Usage (by q9install.sh): KCONFIG_CONFIG=.config python3 q9menu.py Kconfig
# Owner:       afoe
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-18  First version: own key hints                                     afoe
#-------------------------------------------------------------------------------------------------
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'kconfiglib'))
import kconfiglib  # noqa: E402
import menuconfig  # noqa: E402

KEY_HINTS = """
[Up/Down] move   [Enter] open or choose   [Space] switch on/off   [Esc] back
[?] explain this line            [F] explanations here all the time
[/] search                       [Q] quit (asks whether to save)
"""[1:-1].split("\n")


def main():
    menuconfig._MAIN_HELP_LINES = KEY_HINTS
    kconf = kconfiglib.Kconfig(sys.argv[1] if len(sys.argv) > 1 else 'Kconfig')
    menuconfig.menuconfig(kconf)


if __name__ == '__main__':
    main()
