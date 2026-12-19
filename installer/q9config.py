#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        q9config.py
#
# Description: Helper of q9install.sh: reads the Q9 installer menu (Kconfig) and the choice
#              (.config, KCONFIG_CONFIG) with Kconfiglib.
#              q9config.py defconfig FILE   apply a profile (configs/*) and write the .config
#              q9config.py summary          print the choice and what the installer will set up
#              q9config.py plan             the same as machine-readable lines (KIND VALUE)
#              q9config.py env [--remove]   enter the environment: q9env.sh and the folder of
#                                           the command q9 (<installation folder>/bin) in the
#                                           start file of the shell, settings of the choice in
#                                           ~/.config/q9/env.sh (each a marked block only)
#              The table PACKAGES says which packages a cross system or emulator needs on each
#              host; the menu offers a cross system only where this table has an entry, and
#              the summary names what a development computer cannot get (gaps).
#              q9config.py hosts           that table per development computer (to check it)
# Owner:       afoe
# Version:     0.5
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version: defconfig, summary, plan                          afoe
#   2  2026-12-18  env: q9env.sh in the shell start file, settings in env.sh         afoe
#   3  2026-12-18  Development computers: this one native, others prepared         afoe
#   4  2026-12-18  env writes the launcher q9 into <installation folder>/bin        afoe
#   5  2026-12-18  Summary as agreed for the wizard; gaps per development computer;
#                  two Microware compilers, their installation found by find_mwos  afoe
#-------------------------------------------------------------------------------------------------
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'kconfiglib'))
import kconfiglib  # noqa: E402  (bundled copy, ISC license)

TARGETS = [  # symbol, name, port folder in Q9/, emulator symbol
    ('TARGET_CB030', '68K CB030', '68K/PORTS/68030/CB030', 'CB030_EMULATOR'),
    ('TARGET_PIZERO', 'ARM32 Pi Zero', 'ARM32/PORTS/ARM1176/PIZERO', 'PIZERO_EMULATOR'),
    ('TARGET_PI400', 'ARM64 Pi 400', 'ARM64/PORTS/CORTEX-A72/PI400', 'PI400_EMULATOR'),
    ('TARGET_ARM64_VIRT', 'ARM64 VIRT', 'ARM64/PORTS/CORTEX-A72/VIRT', 'ARM64_VIRT_EMULATOR'),
    ('TARGET_X86_PC', 'X86 PC', 'X86/PORTS/386/PC', 'X86_PC_EMULATOR'),
    ('TARGET_RV64_VIRT', 'RV64 VIRT', 'RV64/PORTS/RV64IMA/VIRT', 'RV64_VIRT_EMULATOR'),
    ('TARGET_ESP32', 'XTENSA ESP32', 'XTENSA/PORTS/LX6/ESP32', 'ESP32_EMULATOR'),
]

HOSTS = ['MACOS_ARM64', 'MACOS_X86_64', 'LINUX_X86_64', 'LINUX_ARM64', 'WINDOWS']

# What a cross system or emulator needs, per host family: (kind, package).
# kind: brew (formula), cask (Homebrew cask, needs the administrator password), apt,
# release (from the Q9 release), sdk (built from the SDK sources), manual (installed by hand).
# Lookup: the exact host, else its family (MACOS, LINUX, WINDOWS), else '*'; entries under '+'
# are added on every host.
PACKAGES = {
    'CROSS_68K': {'*': [('sdk', 'QCC 68k tools (qcc, qr68k, ql68k ...)')]},
    'CROSS_ARM64': {'MACOS': [('brew', 'llvm'), ('brew', 'lld')],
                    'LINUX': [('apt', 'clang'), ('apt', 'lld'), ('apt', 'llvm')],
                    '+': [('sdk', 'QCC ARM64 tools')]},
    'CROSS_X86': {'MACOS': [('brew', 'llvm'), ('brew', 'lld')],
                  'LINUX': [('apt', 'clang'), ('apt', 'lld'), ('apt', 'llvm')]},
    'CROSS_RV64': {'MACOS': [('brew', 'llvm'), ('brew', 'lld')],
                   'LINUX': [('apt', 'clang'), ('apt', 'lld'), ('apt', 'llvm')]},
    'CROSS_ARM32': {'MACOS': [('cask', 'gcc-arm-embedded')],
                    'LINUX': [('apt', 'gcc-arm-none-eabi'), ('apt', 'libnewlib-arm-none-eabi')],
                    'WINDOWS': [('manual', 'Arm GNU Toolchain (developer.arm.com)')]},
    'CROSS_XTENSA': {'MACOS': [('manual', 'Espressif ESP-IDF toolchain (xtensa-esp32-elf)')],
                     'LINUX': [('manual', 'Espressif ESP-IDF toolchain (xtensa-esp32-elf)')]},
    'FLUX': {'MACOS_ARM64': [('release', 'q9-flux (Q9-Flux emulators, no Homebrew)')],
             '*': [('sdk', 'q9-flux built from SRC/Q9-Flux (qmake flux)')]},
    'X86_PC_EMULATOR': {'MACOS': [('brew', 'qemu')], 'LINUX': [('apt', 'qemu-system-x86')]},
    'RV64_VIRT_EMULATOR': {'MACOS': [('brew', 'qemu')], 'LINUX': [('apt', 'qemu-system-misc')]},
    'ESP32_EMULATOR': {'MACOS': [('manual', 'QEMU of Espressif (qemu-system-xtensa)')],
                       'LINUX': [('manual', 'QEMU of Espressif (qemu-system-xtensa)')]},
}
FLUX_EMULATORS = ['CB030_EMULATOR', 'PIZERO_EMULATOR', 'PI400_EMULATOR', 'ARM64_VIRT_EMULATOR']
TARGET_CROSS = {'TARGET_CB030': 'CROSS_68K', 'TARGET_PIZERO': 'CROSS_ARM32',
                'TARGET_PI400': 'CROSS_ARM64', 'TARGET_ARM64_VIRT': 'CROSS_ARM64',
                'TARGET_X86_PC': 'CROSS_X86', 'TARGET_RV64_VIRT': 'CROSS_RV64',
                'TARGET_ESP32': 'CROSS_XTENSA'}
NATIVE_DEV_TARGETS = ['TARGET_CB030', 'TARGET_PI400', 'TARGET_ARM64_VIRT']  # with a DEV layer
CROSS = [('CROSS_68K', '68K'), ('CROSS_ARM32', 'ARM32'), ('CROSS_ARM64', 'ARM64'),
         ('CROSS_X86', 'X86'), ('CROSS_RV64', 'RV64'), ('CROSS_XTENSA', 'XTENSA')]


#-------------------------------------------------------------------------------------------------
# Function:    load
# Description: Read the menu and, if it exists, the .config of KCONFIG_CONFIG.
# Parameter:   none
# Return:      kconfiglib.Kconfig                    the menu with the current choice
#-------------------------------------------------------------------------------------------------
def load():
    kconf = kconfiglib.Kconfig(str(HERE / 'Kconfig'), warn_to_stderr=False)
    config = os.environ.get('KCONFIG_CONFIG', '.config')
    if os.path.exists(config):
        kconf.load_config(config, replace=True)
    return kconf


def on(kconf, name):
    return kconf.syms[name].str_value == 'y'


HOST_NAMES = {'MACOS_ARM64': 'macOS, Apple silicon', 'MACOS_X86_64': 'macOS, Intel',
              'LINUX_X86_64': 'Linux x86_64', 'LINUX_ARM64': 'Linux arm64',
              'WINDOWS': 'Windows'}
DEVTOOLS_DIR = {'WINDOWS': 'WINDOWS_X86_64'}  # folder below DEVTOOLS, as q9env.sh names it


def host(kconf):
    """This computer (native), as q9install.sh detected it."""
    for h in HOSTS:
        if on(kconf, 'HOST_IS_' + h):
            return h
    return 'UNKNOWN'


def prepared_hosts(kconf):
    """Other development computers that get their Q9 tools as well."""
    native = host(kconf)
    return [h for h in HOSTS if h != native and on(kconf, 'HOST_' + h)]


def packages(name, host_name):
    """Packages of one table entry for a host: exact host, else family, else '*'; plus '+'."""
    table = PACKAGES.get(name, {})
    family = host_name.split('_')[0]
    result = list(table.get(host_name, table.get(family, table.get('*', []))))
    result += [p for p in table.get('+', []) if p not in result]
    return result


def level_of(kconf):
    return 'sdk' if on(kconf, 'LEVEL_SDK') else 'dev' if on(kconf, 'LEVEL_DEV') else 'try'


def emulator_key(emulator):
    return 'FLUX' if emulator in FLUX_EMULATORS else emulator


#-------------------------------------------------------------------------------------------------
# Function:    gaps
# Description: What a development computer cannot get for the chosen targets: the compilers
#              and emulators the table PACKAGES has no entry for on that computer.
# Parameter:   kconfiglib.Kconfig kconf              the menu with the choice
#              str host_name                         a computer of HOSTS
# Return:      list                                  texts such as "no XTENSA compiler"
#-------------------------------------------------------------------------------------------------
def gaps(kconf, host_name):
    no_cc, no_emu = [], []
    for sym, name, _, emulator in TARGETS:
        if not on(kconf, sym):
            continue
        cross = TARGET_CROSS[sym]
        label = dict(CROSS)[cross]
        if not packages(cross, host_name) and label not in no_cc:
            no_cc.append(label)
        if not packages(emulator_key(emulator), host_name):
            no_emu.append(name)
    result = [f'no {", ".join(no_cc)} compiler'] if no_cc else []
    if no_emu:
        result.append(f'no emulator for {", ".join(no_emu)}')
    return result


#-------------------------------------------------------------------------------------------------
# Function:    find_mwos
# Description: Look for a Microware installation (MWOS): MWOS_HOST, xcc in PATH (its folder
#              DOS/BIN lies in MWOS), Wine drive M:, then the usual places, also Wine and WSL.
# Parameter:   bool xcc                              the installation must have XCC
#              list places                           folders to try (tests); None: the usual
# Return:      str                                   the folder, or '' when none was found
#-------------------------------------------------------------------------------------------------
def find_mwos(xcc=False, places=None):
    import shutil

    def fits(folder):
        folder = Path(folder)
        if not (folder / 'OS9').is_dir():
            return False
        return not xcc or any((folder / 'DOS' / 'BIN' / n).is_file()
                              for n in ('xcc.exe', 'XCC.EXE', 'xcc'))

    if places is None:
        home = Path(os.environ.get('HOME', str(Path.home())))
        places = [os.environ.get('MWOS_HOST', '')]
        for name in ('xcc', 'xcc.exe'):
            found = shutil.which(name)
            if found:
                places.append(str(Path(found).resolve().parents[2]))
        # Wine drive M: is the usual place of MWOS for XCC (EXT_DRIVE=M, MWOS='M:')
        places += [home / '.wine' / 'dosdevices' / 'm:', home / 'MWOS', '/opt/MWOS', '/usr/local/MWOS',
                   home / '.wine' / 'drive_c' / 'MWOS', '/c/MWOS', '/mnt/c/MWOS', 'C:/MWOS',
                   # drive M: itself on Windows (Git Bash /m, WSL /mnt/m)
                   'M:/', '/m', '/mnt/m']
    for place in places:
        if place and fits(place):
            return str(Path(place).resolve())
    return ''


#-------------------------------------------------------------------------------------------------
# Environment: q9install.sh enters q9env.sh into the start file of the login shell, so that
# every new shell has Q9SDK and the tools in PATH. Settings that follow from the choice (llvm
# of Homebrew, the Microware path) go to ~/.config/q9/env.sh, which q9env.sh reads. Both
# files get one marked block; everything else in them stays as it is.
#-------------------------------------------------------------------------------------------------
BLOCK_BEGIN = '# >>> Q9 installer >>>'
BLOCK_END = '# <<< Q9 installer <<<'
BREW_LLVM = ['CROSS_ARM64', 'CROSS_X86', 'CROSS_RV64']
LAUNCHER_MARK = '# Launcher of the command q9, written by q9install.sh env'
LAUNCHER = """#!/bin/sh
{mark}; the command itself is
# installer/q9.sh of the SDK below, so it is updated with the SDK.
Q9SDK="{sdk}"
export Q9SDK
exec sh "$Q9SDK/installer/q9.sh" "$@"
"""


def shell_start_file(home, shell, system):
    """The start file an interactive shell reads: zsh .zshrc, bash .bashrc (.bash_profile on
    macOS, whose Terminal starts login shells), else .profile."""
    name = os.path.basename(shell or '')
    if name == 'zsh':
        return Path(home, '.zshrc')
    if name == 'bash':
        return Path(home, '.bash_profile' if system == 'Darwin' else '.bashrc')
    return Path(home, '.profile')


def env_lines(kconf):
    """Lines for ~/.config/q9/env.sh that follow from the choice."""
    lines = []
    h = host(kconf)
    if h.startswith('MACOS') and any(on(kconf, sym) for sym in BREW_LLVM):
        lines += ['# llvm of Homebrew is not in PATH by itself (keg-only)',
                  'for q9_llvm in /opt/homebrew/opt/llvm/bin /usr/local/opt/llvm/bin; do',
                  '    [ -d "$q9_llvm" ] && case ":$PATH:" in *":$q9_llvm:"*) ;; '
                  '*) PATH="$PATH:$q9_llvm" ;; esac',
                  'done',
                  'unset q9_llvm',
                  'export PATH']
    path = kconf.syms['MICROWARE_PATH'].str_value
    if (on(kconf, 'MICROWARE_NATIVE_CC') or on(kconf, 'MICROWARE_XCC')) and path:
        lines += ['# Microware installation (entered from the menu, not installed)',
                  f'MWOS_HOST="{path}"',
                  'export MWOS_HOST']
        if on(kconf, 'MICROWARE_XCC'):
            lines += ['EXT_ROOT=$MWOS_HOST',
                      'EXT_DRIVE=M',
                      'EXT_CC=$MWOS_HOST/DOS/BIN/xcc.exe',
                      'EXT_DEFS=$MWOS_HOST/OS9/SRC/DEFS',
                      'EXT_LIBS=$MWOS_HOST/OS9/68000/LIB',
                      "MWOS='M:'",
                      'export EXT_ROOT EXT_DRIVE EXT_CC EXT_DEFS EXT_LIBS MWOS']
    return lines


def set_block(path, lines):
    """Put lines as the marked block into a file (replacing an earlier block); no lines remove
    the block. Returns True when the file changed."""
    path = Path(path)
    old = path.read_text() if path.exists() else ''
    kept, inside = [], False
    for line in old.splitlines():
        if line.strip() == BLOCK_BEGIN:
            inside = True
        elif line.strip() == BLOCK_END:
            inside = False
        elif not inside:
            kept.append(line)
    while kept and not kept[-1].strip():
        kept.pop()
    text = '\n'.join(kept)
    if lines:
        text += ('\n\n' if text else '') + '\n'.join([BLOCK_BEGIN, *lines, BLOCK_END])
    text = text + '\n' if text else ''
    if text == old:
        return False
    if not text and not path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return True


#-------------------------------------------------------------------------------------------------
# Function:    enter_environment
# Description: Enter (or with remove take out) the Q9 blocks in the shell start file and in
#              the local settings file, and say what was done.
# Parameter:   kconfiglib.Kconfig kconf              the menu with the choice
#              bool remove                           take the blocks out
# Return:      int                                   0
#-------------------------------------------------------------------------------------------------
def enter_environment(kconf, remove=False):
    home = os.environ.get('HOME', str(Path.home()))
    start = shell_start_file(home, os.environ.get('SHELL', ''), os.uname().sysname)
    local = Path(os.environ.get('Q9_LOCAL_ENV') or Path(home, '.config', 'q9', 'env.sh'))
    sdk = HERE.parent
    q9env = sdk / 'q9env.sh'
    bindir = Path(os.path.expanduser(kconf.syms['INSTALL_DIR'].str_value or f'{home}/Q9'), 'bin')
    start_lines = [] if remove else [
        '# Q9 SDK: the command q9, Q9SDK, PATH and the settings of this machine (q9env.sh)',
        f'case ":$PATH:" in *":{bindir}:"*) ;; *) PATH="{bindir}:$PATH" ;; esac',
        'export PATH',
        '# zsh would take "q9 -?" for a file pattern',
        '[ -n "${ZSH_VERSION:-}" ] && alias q9="noglob q9"',
        '# Q9ENV_FILE: a plain sh (dash) cannot tell q9env.sh where it lies',
        f'[ -f "{q9env}" ] && Q9ENV_FILE="{q9env}" Q9ENV_QUIET=1 . "{q9env}"']
    settings = [] if remove else env_lines(kconf)
    for path, lines in ((start, start_lines), (local, settings)):
        changed = set_block(path, lines)
        what = 'removed from' if remove or not lines else 'entered in'
        if changed:
            print(f'Environment:   {what} {path}')
    launcher = bindir / 'q9'
    if remove:
        if launcher.exists() and LAUNCHER_MARK in launcher.read_text():
            launcher.unlink()
            print(f'Command q9:    removed {launcher}')
    else:
        text = LAUNCHER.format(mark=LAUNCHER_MARK, sdk=sdk)
        if not launcher.exists() or launcher.read_text() != text:
            bindir.mkdir(parents=True, exist_ok=True)
            launcher.write_text(text)
            launcher.chmod(0o755)
            print(f'Command q9:    {launcher}  (q9 help)')
        print(f'               a new shell has it; this one: . "{q9env}"')
        print('               take it out again: q9 env --remove')
    return 0


#-------------------------------------------------------------------------------------------------
# Function:    plan
# Description: What the installer sets up for the current choice.
# Parameter:   kconfiglib.Kconfig kconf              the menu with the choice
# Return:      list                                  (kind, value) pairs, kind: level, host,
#                                                    prepare, target, image, build, native,
#                                                    package, microware, missing (HOST:text),
#                                                    extra, dir, release
#-------------------------------------------------------------------------------------------------
def plan(kconf):
    h = host(kconf)
    level = level_of(kconf)
    steps = [('host', h), ('level', level)]
    steps += [('prepare', other) for other in prepared_hosts(kconf)]
    wanted = []
    for sym, name, folder, emulator in TARGETS:
        if not on(kconf, sym):
            continue
        steps.append(('target', folder))
        steps.append(('build' if level != 'try' else 'image', folder))
        if on(kconf, emulator):
            wanted += ['FLUX'] if emulator in FLUX_EMULATORS else [emulator]
    for sym, _ in CROSS:
        if on(kconf, sym):
            wanted.append(sym)
    if on(kconf, 'NATIVE_DEV'):
        steps.append(('native', 'DEV layer'))
    seen = set()
    for name in wanted:
        for kind, package in packages(name, h):
            if (kind, package) not in seen:
                seen.add((kind, package))
                steps.append(('package', f'{kind}:{package}'))
    for sym, kind in (('MICROWARE_NATIVE_CC', 'native cc'), ('MICROWARE_XCC', 'XCC')):
        if on(kconf, sym):
            steps.append(('microware', f'{kind}:{kconf.syms["MICROWARE_PATH"].str_value}'))
    if level != 'try':
        for other in [h, *prepared_hosts(kconf)]:
            steps += [('missing', f'{other}:{gap}') for gap in gaps(kconf, other)]
    for sym, name in (('EXTRA_GAMES', 'games'), ('EXTRA_DRIVEWIRE', 'drivewire'),
                      ('EXTRA_MANPAGES', 'manpages')):
        if on(kconf, sym):
            steps.append(('extra', name))
    steps.append(('dir', kconf.syms['INSTALL_DIR'].str_value))
    steps.append(('release', kconf.syms['RELEASE'].str_value))
    return steps


LEVEL_NAMES = {'try': 'Try Q9 (ready-made images)', 'dev': 'Develop',
               'sdk': 'SDK (all sources, all tools, all targets)'}
EXTRA_NAMES = {'manpages': 'manual pages EN/DE', 'games': 'games',
               'drivewire': 'DriveWire server'}


#-------------------------------------------------------------------------------------------------
# Function:    summary_lines
# Description: The summary as agreed for the last page of the wizard: this computer, the
#              folder, what one gets, the gaps per development computer, what is set up.
# Parameter:   kconfiglib.Kconfig kconf              the menu with the choice
# Return:      list                                  the lines
#-------------------------------------------------------------------------------------------------
def summary_lines(kconf, setup=True, width=76):
    import textwrap
    steps = plan(kconf)
    get = lambda kind: [v for k, v in steps if k == kind]
    level = get('level')[0]
    native = get('host')[0]
    home = os.environ.get('HOME', '')
    folder = get('dir')[0]
    if home and folder.startswith(home + '/'):
        folder = '~' + folder[len(home):]
    names = lambda pick: ', '.join(name for sym, name, _, emu in TARGETS
                                   if on(kconf, sym) and pick(emu)) or 'none'
    lines = [f'This computer:  {HOST_NAMES.get(native, native)}',
             f'Level:          {LEVEL_NAMES[level]}',
             f'Install to:     {folder}   (release {get("release")[0]})',
             '',
             'You get:']

    def row(label, text, indent=14):
        indent = max(indent, len(label) + 4)
        lines.extend(textwrap.wrap(text, width, initial_indent=f'  {label:10}  ',
                                   subsequent_indent=' ' * indent) or [f'  {label}'])

    how = 'ready-made' if level == 'try' else 'built from the sources'
    row('images', f'{names(lambda emu: True)}  ({how})')
    row('emulators', names(lambda emu: on(kconf, emu)))
    if level != 'try':
        for other in [native, *get('prepare')]:
            missing = gaps(kconf, other) or ['all there']
            first = 'devtools' if other == native else ''
            for k, gap in enumerate(missing):
                name = HOST_NAMES.get(other, other) if k == 0 else ''
                row(first if k == 0 else '', f'{name:22}{gap}', 14 + 22)
        cross = [label for sym, label in CROSS if on(kconf, sym)]
        if cross:
            row('compilers', ', '.join(cross))
    if get('native'):
        row('on Q9', 'a compiler inside the Q9 image')
    if get('microware'):
        kinds = [v.split(':', 1)[0] for v in get('microware')]
        path = get('microware')[0].split(':', 1)[1]
        row('microware', f'{", ".join(kinds)} in {path or "(folder missing)"}'
                         '  (entered, not installed)')
    if get('extra'):
        row('extras', ', '.join(EXTRA_NAMES[e] for e in get('extra')))
    if level == 'try':
        without = [name for sym, name, _, emu in TARGETS if on(kconf, sym) and not on(kconf, emu)]
        if without:
            row('no emulator', ', '.join(without) + '  (ready-made only for macOS, Apple'
                ' silicon so far; Develop builds it here)')
    if setup and get('package'):
        lines += ['', 'To set up on this computer:']
        for value in get('package'):
            kind, package = value.split(':', 1)
            note = {'cask': '  (asks for the administrator password)',
                    'manual': '  (install by hand)'}.get(kind, '')
            lines.append(f'  {kind:8} {package}{note}')
    return lines


def summary(kconf):
    print('\n'.join(summary_lines(kconf)))


def hosts_table():
    """What each development computer can get, per target (the table PACKAGES): where it
    comes from (sdk, release, brew, cask, apt, manual) or '-' when there is nothing."""
    short = {'MACOS_ARM64': 'mac arm64', 'MACOS_X86_64': 'mac x86', 'LINUX_X86_64': 'linux x86',
             'LINUX_ARM64': 'linux arm64', 'WINDOWS': 'windows'}
    print(f'{"":24}' + ''.join(f'{short[h]:13}' for h in HOSTS))
    for sym, name, _, emulator in TARGETS:
        for kind, key in (('compiler', TARGET_CROSS[sym]), ('emulator', emulator_key(emulator))):
            cells = ['+'.join(dict.fromkeys(k for k, _ in packages(key, h))) or '-' for h in HOSTS]
            print(f'{name if kind == "compiler" else "":15}{kind:9}' + ''.join(f'{c:13}' for c in cells))


def main():
    if len(sys.argv) < 2:
        print(__doc__ or 'usage: q9config.py defconfig FILE | summary | plan', file=sys.stderr)
        return 2
    command = sys.argv[1]
    if command == 'defconfig':
        if len(sys.argv) != 3:
            print('usage: q9config.py defconfig FILE', file=sys.stderr)
            return 2
        kconf = kconfiglib.Kconfig(str(HERE / 'Kconfig'), warn_to_stderr=False)
        kconf.load_config(sys.argv[2])
        print(kconf.write_config(os.environ.get('KCONFIG_CONFIG', '.config')))
        return 0
    kconf = load()
    if command == 'summary':
        summary(kconf)
    elif command == 'hosts':
        hosts_table()
    elif command == 'plan':
        for kind, value in plan(kconf):
            print(kind, value)
    elif command == 'env':
        if sys.argv[2:] not in ([], ['--remove']):
            print('usage: q9config.py env [--remove]', file=sys.stderr)
            return 2
        return enter_environment(kconf, remove=sys.argv[2:] == ['--remove'])
    else:
        print(f'q9config.py: unknown command {command}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
