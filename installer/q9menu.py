#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        q9menu.py
#
# Description: Starts the menu of the Q9 installer: Kconfiglib's menuconfig (unchanged copy in
#              kconfiglib/) with key hints of our own at the bottom, in plain words, and
#              empty comments ("") shown as empty lines, without "(NEW)" marks.
#              Usage (by q9install.sh): KCONFIG_CONFIG=.config python3 q9menu.py Kconfig
# Owner:       afoe
# Version:     0.2
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-18  First version: own key hints                                     afoe
#   2  2026-12-18  An empty comment shows as an empty line; no (NEW) marks          afoe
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


def node_str(node, _orig=menuconfig._node_str):
    """An empty comment is an empty line (space between two parts of a menu); no "(NEW)"
    marks, which only confuse on a first installation."""
    if node.item == kconfiglib.COMMENT and node.prompt and not node.prompt[0].strip():
        return ''
    text = _orig(node)
    return text.replace(' (NEW)', '') if text.endswith(' (NEW)') else text


def main():
    menuconfig._MAIN_HELP_LINES = KEY_HINTS
    menuconfig._node_str = node_str
    kconf = kconfiglib.Kconfig(sys.argv[1] if len(sys.argv) > 1 else 'Kconfig')
    menuconfig.menuconfig(kconf)


if __name__ == '__main__':
    main()
