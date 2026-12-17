#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        q9config.py
#
# Description: Helper of q9install.sh: reads the Q9 installer menu (Kconfig) and the choice
#              (.config, KCONFIG_CONFIG) with Kconfiglib.
#              q9config.py defconfig FILE   apply a profile (configs/*) and write the .config
#              q9config.py summary          print the choice and what the installer will set up
#              q9config.py plan             the same as machine-readable lines (KIND VALUE)
#              The table PACKAGES says which packages a cross system or emulator needs on each
#              host; the menu offers a cross system only where this table has an entry.
# Owner:       afoe
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version: defconfig, summary, plan                          afoe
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


def host(kconf):
    for h in HOSTS:
        if on(kconf, 'HOST_' + h):
            return h
    return 'UNKNOWN'


def packages(name, host_name):
    """Packages of one table entry for a host: exact host, else family, else '*'; plus '+'."""
    table = PACKAGES.get(name, {})
    family = host_name.split('_')[0]
    result = list(table.get(host_name, table.get(family, table.get('*', []))))
    result += [p for p in table.get('+', []) if p not in result]
    return result


#-------------------------------------------------------------------------------------------------
# Function:    plan
# Description: What the installer sets up for the current choice.
# Parameter:   kconfiglib.Kconfig kconf              the menu with the choice
# Return:      list                                  (kind, value) pairs, kind: level, host,
#                                                    target, image, build, native, package,
#                                                    microware, extra, dir, release
#-------------------------------------------------------------------------------------------------
def plan(kconf):
    h = host(kconf)
    level = 'sdk' if on(kconf, 'LEVEL_SDK') else 'dev' if on(kconf, 'LEVEL_DEV') else 'try'
    steps = [('host', h), ('level', level)]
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
    if on(kconf, 'MICROWARE_NATIVE_CC') or on(kconf, 'MICROWARE_XCC'):
        kind = 'native cc' if on(kconf, 'MICROWARE_NATIVE_CC') else 'XCC'
        steps.append(('microware', f'{kind}:{kconf.syms["MICROWARE_PATH"].str_value}'))
    for sym, name in (('EXTRA_GAMES', 'games'), ('EXTRA_DRIVEWIRE', 'drivewire'),
                      ('EXTRA_MANPAGES', 'manpages')):
        if on(kconf, sym):
            steps.append(('extra', name))
    steps.append(('dir', kconf.syms['INSTALL_DIR'].str_value))
    steps.append(('release', kconf.syms['RELEASE'].str_value))
    return steps


def summary(kconf):
    steps = plan(kconf)
    get = lambda kind: [v for k, v in steps if k == kind]
    level = {'try': 'Try Q9 (ready-made images)', 'dev': 'Development system',
             'sdk': 'SDK (all sources, all tools)'}[get('level')[0]]
    print(f'Host system:   {get("host")[0]}')
    print(f'Level:         {level}')
    print(f'Folder:        {get("dir")[0]}   (release {get("release")[0]})')
    print('Targets:')
    for sym, name, folder, emulator in TARGETS:
        if on(kconf, sym):
            how = 'build from the sources' if get('level')[0] != 'try' else 'ready-made image'
            emu = 'with emulator' if on(kconf, emulator) else 'without emulator'
            print(f'  {name:14} {how}, {emu}')
    cross = [label for sym, label in CROSS if on(kconf, sym)]
    if cross:
        print('Cross systems: ' + ', '.join(cross))
    if get('native'):
        print('Q9 native:     compiler on the Q9 system (layer DEV)')
    if get('microware'):
        kind, path = get('microware')[0].split(':', 1)
        print(f'Microware:     {kind} at {path or "(path missing)"}  (entered, not installed)')
    if get('extra'):
        print('Extras:        ' + ', '.join(get('extra')))
    if get('package'):
        print('To set up:')
        for value in get('package'):
            kind, package = value.split(':', 1)
            note = {'cask': '  (asks for the administrator password)',
                    'manual': '  (install by hand)'}.get(kind, '')
            print(f'  {kind:8} {package}{note}')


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
    elif command == 'plan':
        for kind, value in plan(kconf):
            print(kind, value)
    else:
        print(f'q9config.py: unknown command {command}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
