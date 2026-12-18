#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        q9menu.py
#
# Description: Starts the menu of the Q9 installer: Kconfiglib's menuconfig (unchanged copy in
#              kconfiglib/) with key hints of our own at the bottom, in plain words, and
#              comments as bold headings (no *** frame), empty comments ("") as empty
#              lines, and no "(NEW)" marks.
#              Usage (by q9install.sh): KCONFIG_CONFIG=.config python3 q9menu.py Kconfig
# Owner:       afoe
# Version:     0.3
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-18  First version: own key hints                                     afoe
#   2  2026-12-18  An empty comment shows as an empty line; no (NEW) marks          afoe
#   3  2026-12-18  Comments as bold headings, without the *** frame                 afoe
#-------------------------------------------------------------------------------------------------
import curses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'kconfiglib'))
import kconfiglib  # noqa: E402
import menuconfig  # noqa: E402

HEADING = '\x01'  # marks a comment line between node_str and add_str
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
    if node.item == kconfiglib.COMMENT:
        # Kconfiglib frames comments with *** ... ***; here they are headings in bold,
        # marked for add_str below, so that one sees they are text, not a choice
        text = text.replace(' *** ', ' ', 1)
        return HEADING + (text[:-4] if text.endswith(' ***') else text)
    return text.replace(' (NEW)', '', 1)


def add_str(win, *args, _orig=menuconfig._safe_addstr):
    """Draw a line; a heading (comment) in bold unless the cursor is on it."""
    args = list(args)
    for k, arg in enumerate(args):
        if isinstance(arg, str) and arg.startswith(HEADING):
            args[k] = arg[len(HEADING):]
            if k + 1 < len(args) and args[k + 1] != menuconfig._style.get('selection'):
                args[k + 1] = args[k + 1] | curses.A_BOLD
    _orig(win, *args)


def main():
    menuconfig._MAIN_HELP_LINES = KEY_HINTS
    menuconfig._node_str = node_str
    menuconfig._safe_addstr = add_str
    kconf = kconfiglib.Kconfig(sys.argv[1] if len(sys.argv) > 1 else 'Kconfig')
    menuconfig.menuconfig(kconf)


if __name__ == '__main__':
    main()
