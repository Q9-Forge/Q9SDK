#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        q9wizard.py
#
# Description: The installer wizard: one question per page, as agreed with Andreas on
#              2026-12-18. It fills in the same menu (Kconfig) as the expert mode
#              (q9 menu --expert) and writes the same .config.
#                1 What do you want?            Try Q9 / Develop / SDK
#                2 Which computers should Q9 run on?        (Try, Develop; SDK: all)
#                3 Which computers do you develop on?       (Develop, SDK) + on Q9 itself
#                4 Which Microware compilers do you own?    (SDK; found by itself,
#                  the folder is asked only when it is not found)
#                5 Extras
#                6 Summary, Install now? [Y/n]   (n: back to page 1, choices kept)
#              Emulators and cross compilers follow from the targets, without a question.
#              Usage (by q9install.sh): KCONFIG_CONFIG=.config python3 q9wizard.py
#              Exit code 0: install (the .config is written), 1: quit without saving.
# Owner:       afoe
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-18  First version                                                    afoe
#-------------------------------------------------------------------------------------------------
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q9config  # noqa: E402
from q9config import on  # noqa: E402

LEVELS = [('try', 'LEVEL_TRY', 'Try Q9', 'ready-made images, start them',
           'in the emulator or on a board'),
          ('dev', 'LEVEL_DEV', 'Develop', 'write programs for Q9', 'on this computer'),
          ('sdk', 'LEVEL_SDK', 'SDK', 'all sources, all tools,', 'all targets (work on Q9 itself)')]
TARGET_LINES = {'TARGET_CB030': ('68K', 'CB030', 'MC68030 board'),
                'TARGET_PIZERO': ('ARM32', 'Pi Zero / Zero W', ''),
                'TARGET_PI400': ('ARM64', 'Pi 400', ''),
                'TARGET_ARM64_VIRT': ('ARM64', 'VIRT', 'emulator only'),
                'TARGET_X86_PC': ('X86', 'PC', ''),
                'TARGET_RV64_VIRT': ('RV64', 'VIRT', 'emulator only'),
                'TARGET_ESP32': ('XTENSA', 'ESP32', '')}
DEFAULT_TARGETS = ['TARGET_CB030', 'TARGET_PI400']
EXTRAS = [('EXTRA_MANPAGES', 'Manual pages EN/DE'), ('EXTRA_GAMES', 'Games'),
          ('EXTRA_DRIVEWIRE', 'DriveWire server')]
MICROWARE = [('MICROWARE_NATIVE_CC', 'Native Microware cc'),
             ('MICROWARE_XCC', 'XCC cross compiler')]


class Wizard:
    """The answers and the pages, without the screen (test_install.py drives this)."""

    def __init__(self, kconf):
        self.kconf = kconf
        self.native = q9config.host(kconf)
        self.level = q9config.level_of(kconf)
        names = [sym for sym, *_ in q9config.TARGETS]
        chosen = [sym for sym in names if on(kconf, sym)]
        if self.level == 'sdk' or not chosen:
            chosen = list(DEFAULT_TARGETS)   # SDK has them all anyway
        self.targets = set(chosen)
        self.hosts = set(q9config.prepared_hosts(kconf))
        self.native_dev = on(kconf, 'NATIVE_DEV')
        self.microware = {sym for sym, _ in MICROWARE if on(kconf, sym)}
        self.mw_path = kconf.syms['MICROWARE_PATH'].str_value
        self.extras = {sym for sym, _ in EXTRAS if on(kconf, sym)}
        self.page = 'level'
        self._mw_key = None      # the Microware choice the search was made for
        self._mw_ask = False     # not found: the folder page is shown

    # -- the pages ---------------------------------------------------------------------------
    def pages(self):
        pages = ['level']
        if self.level != 'sdk':
            pages.append('targets')
        if self.level != 'try':
            pages.append('hosts')
        if self.level == 'sdk':
            pages.append('microware')
            if self.need_mw_path():
                pages.append('mwpath')
        return pages + ['extras', 'summary']

    def step(self):
        pages = self.pages()
        if self.page not in pages:
            self.page = 'level'
        return pages.index(self.page) + 1, len(pages)

    def go(self, delta):
        pages = self.pages()
        k = pages.index(self.page) + delta if self.page in pages else 0
        if 0 <= k < len(pages):
            self.page = pages[k]

    def native_dev_possible(self):
        return self.level == 'sdk' or bool(self.targets & set(q9config.NATIVE_DEV_TARGETS))

    def set_level(self, level):
        if level == self.level:
            return
        if level == 'sdk':
            self.native_dev = True
            self.extras = {sym for sym, _ in EXTRAS}
        elif self.level == 'sdk':
            self.native_dev = False
            self.extras = {'EXTRA_MANPAGES'}
        self.level = level

    def need_mw_path(self):
        """Search once per Microware choice; the folder page stays while one types."""
        key = frozenset(self.microware)
        if key != self._mw_key:
            self._mw_key = key
            self._mw_ask = bool(self.microware) and not self.mw_found()
        return self._mw_ask

    def mw_found(self):
        """Look for the Microware installation once the page is left; '' when not found."""
        if self.mw_path and Path(self.mw_path).is_dir():
            return self.mw_path
        found = q9config.find_mwos(xcc='MICROWARE_XCC' in self.microware)
        if found:
            self.mw_path = found
        return found

    # -- what each page shows: (title, items, note); an item is (key, text, kind, value)
    #    kind: radio, check, fixed (ticked, cannot be changed), text, space ------------------
    def content(self):
        if self.page == 'level':
            items = []
            for key, _, name, line1, line2 in LEVELS:
                items.append((key, f'{name:10} {line1}', 'radio', self.level == key))
                items.append((None, f'{"":10} {line2}', 'space', None))
            return ('What do you want?', items,
                    ['Try Q9 is the quickest way to see Q9.'])
        if self.page == 'targets':
            items = []
            for sym, *_ in q9config.TARGETS:
                arch, name, note = TARGET_LINES[sym]
                items.append((sym, f'{arch:6} {name:17} {note}'.rstrip(), 'check',
                              sym in self.targets))
            return ('Which computers should Q9 run on?', items,
                    ['The emulator for each one comes with it,',
                     'if one exists for this computer.'])
        if self.page == 'hosts':
            items = []
            for h in [self.native] + [h for h in q9config.HOSTS if h != self.native]:
                name = q9config.HOST_NAMES.get(h, h)
                if h == self.native:
                    items.append((h, f'{name:22} (this computer)', 'fixed', True))
                else:
                    items.append((h, name, 'check', h in self.hosts))
            if self.native_dev_possible():
                items.append((None, '', 'space', None))
                items.append(('NATIVE_DEV', 'Also on Q9 itself', 'check', self.native_dev))
                items.append((None, '  (a compiler inside the Q9 image)', 'space', None))
            return ('Which computers do you develop on?', items,
                    ['The compilers for the chosen Q9 computers', 'come with it.'])
        if self.page == 'microware':
            items = [(sym, text, 'check', sym in self.microware) for sym, text in MICROWARE]
            return ('Which Microware compilers do you own?', items,
                    ['Q9 does not need them. Nothing ticked: none.',
                     'Their installation is looked for by itself.'])
        if self.page == 'mwpath':
            return ('Where is your Microware installation (MWOS)?',
                    [('mw_path', self.mw_path, 'text', self.mw_path)],
                    ['It was not found by itself. The folder with OS9/ in it',
                     '(for XCC also DOS/BIN/xcc.exe). Empty: enter it later.'])
        if self.page == 'extras':
            items = [(sym, text, 'check', sym in self.extras) for sym, text in EXTRAS]
            return ('Extras', items, [])
        self.apply()
        return ('Summary', [], q9config.summary_lines(self.kconf, setup=False, width=72))

    def toggle(self, key):
        """Space on a line (or Enter on a choice of page 1)."""
        if self.page == 'level':
            self.set_level(key)
        elif self.page == 'targets':
            self.targets ^= {key}
        elif self.page == 'hosts':
            if key == 'NATIVE_DEV':
                self.native_dev = not self.native_dev
            elif key != self.native:
                self.hosts ^= {key}
        elif self.page == 'microware':
            self.microware ^= {key}
        elif self.page == 'extras':
            self.extras ^= {key}

    def can_go_on(self):
        """None, or why Enter does not go on."""
        if self.page == 'targets' and not self.targets:
            return 'Tick at least one computer.'
        return None

    # -- the answers into the menu, and the .config -------------------------------------------
    def apply(self):
        syms = self.kconf.syms
        syms[dict((k, s) for k, s, *_ in LEVELS)[self.level]].set_value(2)
        for sym, *_ in q9config.TARGETS:
            syms[sym].set_value(2 if self.level == 'sdk' or sym in self.targets else 0)
        for h in q9config.HOSTS:
            if h != self.native:
                syms['HOST_' + h].set_value(2 if self.level != 'try' and h in self.hosts else 0)
        syms['NATIVE_DEV'].set_value(2 if self.native_dev and self.level != 'try' else 0)
        if self.level == 'sdk':
            for sym, _ in MICROWARE:
                syms[sym].set_value(2 if sym in self.microware else 0)
        syms['MICROWARE_PATH'].set_value(self.mw_path)
        for sym, _ in EXTRAS:
            syms[sym].set_value(2 if sym in self.extras else 0)

    def save(self, path):
        self.apply()
        return self.kconf.write_config(path)


#-------------------------------------------------------------------------------------------------
# The screen (curses)
#-------------------------------------------------------------------------------------------------
HINTS = {'radio': '[Up/Down] move   [Enter] choose and go on   [Esc] back   [Q] quit',
         'check': '[Up/Down] move   [Space] tick/untick   [Enter] go on   [Esc] back   [Q] quit',
         'text': 'Type the folder   [Enter] go on   [Esc] back',
         'summary': '[Y]/[Enter] install   [N] start again   [Esc] back   [Up/Down] scroll'}


def run(screen, wizard):
    import curses
    curses.curs_set(0)
    screen.keypad(True)
    cursor = {}          # page -> index of the line with the cursor
    scroll = 0           # summary: first line shown
    message = ''
    while True:
        title, items, note = wizard.content()
        page = wizard.page
        choosable = [k for k, item in enumerate(items) if item[2] in ('radio', 'check', 'text')]
        if page not in cursor:
            ticked = [k for k in choosable if items[k][2] == 'radio' and items[k][3]]
            cursor[page] = ticked[0] if ticked else (choosable[0] if choosable else 0)
        kind = ('summary' if page == 'summary' else 'text' if page == 'mwpath'
                else 'radio' if page == 'level' else 'check')
        height, width = screen.getmaxyx()

        def put(y, x, text, attr=0):
            if 0 <= y < height and x < width:
                try:
                    screen.addnstr(y, x, text, width - x - 1, attr)
                except curses.error:
                    pass

        screen.erase()
        step, steps = wizard.step()
        put(0, 2, f'Q9 installation   step {step} of {steps}', curses.A_DIM)
        put(2, 2, title, curses.A_BOLD)
        y = 4
        body = height - 4 - y   # lines left above the hints
        if page == 'summary':
            body -= 2           # the question stays below, always to be seen
            scroll = max(0, min(scroll, len(note) - body))
            for k, line in enumerate(note[scroll:scroll + body]):
                put(y + k, 4, line)
            if scroll + body < len(note):
                put(y + body, 4, '... more: [Down]', curses.A_DIM)
            put(height - 4, 4, 'Install now? [Y/n]', curses.A_BOLD)
        elif kind == 'text':
            curses.curs_set(1)
            put(y, 4, '> ' + wizard.mw_path, curses.A_REVERSE)
            for k, line in enumerate(note):
                put(y + 2 + k, 4, line)
            screen.move(min(y, height - 1), min(6 + len(wizard.mw_path), width - 1))
        else:
            curses.curs_set(0)
            for k, (key, text, what, value) in enumerate(items):
                mark = {'radio': '(*)' if value else '( )', 'check': '[x]' if value else '[ ]',
                        'fixed': '[x]', 'space': '   '}.get(what, '   ')
                attr = curses.A_REVERSE if k == cursor[page] else 0
                put(y + k, 4, f'{mark} {text}', attr)
            for k, line in enumerate(note):
                put(y + len(items) + 1 + k, 4, line)
        if message:
            put(height - 3, 4, message, curses.A_BOLD)
        put(height - 2, 2, HINTS[kind], curses.A_DIM)
        screen.refresh()

        key = screen.get_wch()
        message = ''
        if kind == 'text':
            if key in ('\n', '\r', curses.KEY_ENTER):
                wizard.go(1)
            elif key == '\x1b':
                wizard.go(-1)
            elif key in (curses.KEY_BACKSPACE, '\x7f', '\b'):
                wizard.mw_path = wizard.mw_path[:-1]
            elif isinstance(key, str) and key.isprintable():
                wizard.mw_path += key
            continue
        if key in ('q', 'Q'):
            put(height - 3, 4, 'Quit without saving? [y/N] ', curses.A_BOLD)
            screen.refresh()
            if screen.get_wch() in ('y', 'Y', 'j', 'J'):
                return 1
            continue
        if key == '\x1b':
            wizard.go(-1)
            scroll = 0
            continue
        if page == 'summary':
            if key in ('\n', '\r', 'y', 'Y', 'j', 'J', curses.KEY_ENTER):
                return 0
            if key in ('n', 'N'):
                wizard.page = 'level'
            elif key == curses.KEY_DOWN:
                scroll += 1
            elif key == curses.KEY_UP:
                scroll = max(0, scroll - 1)
            continue
        pos = choosable.index(cursor[page]) if cursor[page] in choosable else 0
        if key == curses.KEY_DOWN and choosable:
            cursor[page] = choosable[min(pos + 1, len(choosable) - 1)]
        elif key == curses.KEY_UP and choosable:
            cursor[page] = choosable[max(pos - 1, 0)]
        elif key == ' ' and choosable:
            wizard.toggle(items[cursor[page]][0])
        elif key in ('\n', '\r', curses.KEY_ENTER):
            if kind == 'radio':
                wizard.toggle(items[cursor[page]][0])
            message = wizard.can_go_on() or ''
            if not message:
                wizard.go(1)
                scroll = 0


def main():
    os.environ.setdefault('ESCDELAY', '25')   # Esc at once, not after a second
    import curses
    kconf = q9config.load()
    wizard = Wizard(kconf)
    try:
        code = curses.wrapper(run, wizard)
    except KeyboardInterrupt:
        code = 1
    if code == 0:
        print(wizard.save(os.environ.get('KCONFIG_CONFIG', '.config')))
    else:
        print('Nothing saved.')
    return code


if __name__ == '__main__':
    sys.exit(main())
