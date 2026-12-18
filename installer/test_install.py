#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        test_install.py
#
# Description: Tests of the Q9 installer menu (Kconfig) and of q9config.py: host defaults,
#              levels, cross systems only where the host has a compiler, the Microware path,
#              the profiles in configs/ and the package plan per host, the wizard (its pages
#              and answers, without a screen), gaps per development computer, the search for
#              a Microware installation. Runs without a terminal.
#              Usage: python3 installer/test_install.py
# Owner:       afoe
# Version:     0.9
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version                                                    afoe
#   2  2026-12-17  q9get.sh: fetch, refresh, foreign folders, archives without SDK  afoe
#   3  2026-12-17  Q9_INSTALL_HOST/Q9_INSTALL_CONFIG apart from q9env.sh            afoe
#   4  2026-12-18  env: start file per shell, settings, enter twice, remove         afoe
#   5  2026-12-18  Help text on every line, a comment atop every menu, key hints     afoe
#   6  2026-12-18  Development computers: native always, prepared ones; comment width afoe
#   7  2026-12-18  The command q9: launcher, PATH, q9 sdk/help, removed again        afoe
#   8  2026-12-18  Native computer first and fixed, others below, none ticked       afoe
#   9  2026-12-18  Wizard pages and answers, gaps, find_mwos, new summary           afoe
#-------------------------------------------------------------------------------------------------
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'kconfiglib'))
import kconfiglib  # noqa: E402
import q9config  # noqa: E402


def menu(host, *settings):
    """The menu for a host with some CONFIG_ settings applied (like a defconfig)."""
    os.environ['Q9_INSTALL_HOST'] = host
    os.environ['Q9_INSTALL_HOST_NAME'] = q9config.HOST_NAMES.get(host, host)
    kconf = kconfiglib.Kconfig(str(HERE / 'Kconfig'), warn_to_stderr=False)
    with tempfile.NamedTemporaryFile('w', suffix='.config', delete=False) as f:
        f.write('\n'.join(settings) + '\n')
    try:
        kconf.load_config(f.name)
    finally:
        os.unlink(f.name)
    return kconf


def on(kconf, name):
    return kconf.syms[name].str_value == 'y'


class InstallerMenuTest(unittest.TestCase):
    def test_no_warnings(self):
        os.environ['Q9_INSTALL_HOST'] = 'MACOS_ARM64'
        kconf = kconfiglib.Kconfig(str(HERE / 'Kconfig'), warn_to_stderr=False)
        self.assertEqual(kconf.warnings, [])

    def test_every_line_explained(self):
        # Every line one can choose has a help text; every menu starts with a comment
        kconf = menu('MACOS_ARM64')
        for item in list(kconf.unique_defined_syms) + list(kconf.unique_choices):
            for node in item.nodes:
                if node.prompt:
                    self.assertTrue(node.help, f'no help: {item.name}')
        node = kconf.top_node.list
        while node:
            if node.is_menuconfig and node.item == kconfiglib.MENU:
                self.assertEqual(node.list.item, kconfiglib.COMMENT, node.prompt[0])
            node = node.next
        self.assertEqual(kconf.top_node.list.item, kconfiglib.COMMENT)
        # comments fit an 80 column terminal ("*** " + text + " ***", indented in menus)
        for node in kconf.node_iter():
            if node.item == kconfiglib.COMMENT:
                self.assertLessEqual(len(node.prompt[0]), 66, node.prompt[0])

    def test_q9menu_key_hints(self):
        sys.path.insert(0, str(HERE))
        import q9menu
        self.assertTrue(any('[?] explain' in line for line in q9menu.KEY_HINTS))
        self.assertTrue(all(len(line) <= 80 for line in q9menu.KEY_HINTS))
        kconf = menu('MACOS_ARM64')
        q9menu.menuconfig._show_name = False   # set by the menu when it runs
        texts = [q9menu.node_str(n) for n in kconf.node_iter() if n.item == kconfiglib.COMMENT]
        self.assertTrue(texts and not any('***' in t for t in texts))
        self.assertTrue(all(t == '' or t.startswith(q9menu.HEADING) for t in texts))
        self.assertIn('', texts)

    def test_host_defaults_to_the_detected_one(self):
        for host in q9config.HOSTS:
            kconf = menu(host)
            self.assertTrue(on(kconf, 'HOST_' + host), host)
            self.assertEqual(q9config.host(kconf), host)
            # this computer comes first and cannot be switched off (-*-); the others are
            # offered below it, none ticked
            native = kconf.syms['HOST_' + host]
            self.assertEqual(native.assignable, (2,))
            self.assertTrue(native.nodes[0].prompt and kconfiglib.expr_value(native.nodes[0].prompt[1]))
            self.assertIn('(this computer)', native.nodes[0].prompt[0])
            for other in q9config.HOSTS:
                if other != host:
                    sym = kconf.syms['HOST_' + other]
                    self.assertFalse(on(kconf, 'HOST_' + other))
                    self.assertEqual(sym.visibility, 2)
                    self.assertFalse(kconfiglib.expr_value(sym.nodes[0].prompt[1]))
            # native entries come before the others in the menu
            names = [n.item.name for n in kconf.node_iter()
                     if isinstance(n.item, kconfiglib.Symbol) and n.item.name.startswith('HOST_')
                     and n.prompt and kconfiglib.expr_value(n.prompt[1])]
            self.assertEqual(names[0], 'HOST_' + host)

    def test_prepared_hosts(self):
        kconf = menu('MACOS_ARM64', 'CONFIG_HOST_LINUX_X86_64=y', 'CONFIG_HOST_WINDOWS=y',
                     '# CONFIG_HOST_MACOS_ARM64 is not set')
        self.assertTrue(on(kconf, 'HOST_NATIVE_DEVTOOLS'))
        self.assertEqual(q9config.host(kconf), 'MACOS_ARM64')
        self.assertTrue(on(kconf, 'HOST_MACOS_ARM64'))
        self.assertEqual(q9config.prepared_hosts(kconf), ['LINUX_X86_64', 'WINDOWS'])
        steps = q9config.plan(kconf)
        self.assertIn(('prepare', 'LINUX_X86_64'), steps)
        # packages and cross systems still follow this computer only
        self.assertEqual(dict(steps)['host'], 'MACOS_ARM64')
        # the same .config on Linux: Linux is native there, the Mac is prepared
        linux = menu('LINUX_X86_64', 'CONFIG_HOST_LINUX_X86_64=y', 'CONFIG_HOST_MACOS_ARM64=y')
        self.assertEqual(q9config.host(linux), 'LINUX_X86_64')
        self.assertEqual(q9config.prepared_hosts(linux), ['MACOS_ARM64'])

    def test_try_offers_no_tools(self):
        kconf = menu('MACOS_ARM64', 'CONFIG_LEVEL_TRY=y', 'CONFIG_TARGET_PIZERO=y',
                     'CONFIG_TARGET_ESP32=y')
        for sym, _ in q9config.CROSS:
            self.assertFalse(on(kconf, sym), sym)
        self.assertFalse(on(kconf, 'NATIVE_DEV'))
        self.assertEqual(kconf.syms['MICROWARE_PATH'].visibility, 0)

    def test_cross_follows_targets(self):
        kconf = menu('MACOS_ARM64', 'CONFIG_LEVEL_DEV=y', 'CONFIG_TARGET_PIZERO=y',
                     '# CONFIG_TARGET_CB030 is not set', '# CONFIG_TARGET_PI400 is not set')
        self.assertTrue(on(kconf, 'CROSS_ARM32'))
        self.assertFalse(on(kconf, 'CROSS_68K'))
        self.assertFalse(on(kconf, 'CROSS_ARM64'))

    def test_cross_only_with_a_compiler_on_the_host(self):
        for host, offered in (('MACOS_ARM64', True), ('LINUX_X86_64', True), ('WINDOWS', False)):
            kconf = menu(host, 'CONFIG_LEVEL_DEV=y', 'CONFIG_TARGET_ESP32=y')
            self.assertEqual(on(kconf, 'CROSS_XTENSA'), offered, host)

    def test_flux_emulators_need_a_package_or_a_build(self):
        self.assertTrue(on(menu('MACOS_ARM64', 'CONFIG_LEVEL_TRY=y'), 'PI400_EMULATOR'))
        self.assertFalse(on(menu('LINUX_X86_64', 'CONFIG_LEVEL_TRY=y'), 'PI400_EMULATOR'))
        self.assertTrue(on(menu('LINUX_X86_64', 'CONFIG_LEVEL_DEV=y'), 'PI400_EMULATOR'))

    def test_sdk_selects_every_target(self):
        kconf = menu('MACOS_ARM64', 'CONFIG_LEVEL_SDK=y', '# CONFIG_TARGET_CB030 is not set')
        for sym, *_ in q9config.TARGETS:
            self.assertTrue(on(kconf, sym), sym)
        self.assertTrue(on(kconf, 'NATIVE_DEV'))

    def test_native_dev_only_where_a_dev_layer_exists(self):
        kconf = menu('MACOS_ARM64', 'CONFIG_LEVEL_DEV=y', '# CONFIG_TARGET_CB030 is not set',
                     '# CONFIG_TARGET_PI400 is not set', 'CONFIG_TARGET_X86_PC=y',
                     'CONFIG_NATIVE_DEV=y')
        self.assertFalse(on(kconf, 'NATIVE_DEV'))

    def test_microware_path_only_for_cb030_development(self):
        kconf = menu('MACOS_ARM64', 'CONFIG_LEVEL_DEV=y', 'CONFIG_MICROWARE_XCC=y',
                     'CONFIG_MICROWARE_PATH="/opt/mwos"')
        self.assertEqual(kconf.syms['MICROWARE_PATH'].str_value, '/opt/mwos')
        steps = q9config.plan(kconf)
        self.assertIn(('microware', 'XCC:/opt/mwos'), steps)
        self.assertFalse([s for s in steps if s[0] == 'package' and 'mwos' in s[1].lower()])
        kconf = menu('MACOS_ARM64', 'CONFIG_LEVEL_DEV=y', '# CONFIG_TARGET_CB030 is not set',
                     'CONFIG_MICROWARE_XCC=y', 'CONFIG_MICROWARE_PATH="/opt/mwos"')
        self.assertFalse(on(kconf, 'MICROWARE_XCC'))
        self.assertEqual(kconf.syms['MICROWARE_PATH'].str_value, '')

    def test_plan_packages_per_host(self):
        settings = ('CONFIG_LEVEL_DEV=y', 'CONFIG_TARGET_PIZERO=y')
        mac = [v for k, v in q9config.plan(menu('MACOS_ARM64', *settings)) if k == 'package']
        linux = [v for k, v in q9config.plan(menu('LINUX_X86_64', *settings)) if k == 'package']
        self.assertIn('cask:gcc-arm-embedded', mac)
        self.assertIn('release:q9-flux (Q9-Flux emulators, no Homebrew)', mac)
        self.assertNotIn('sdk:q9-flux built from SRC/Q9-Flux (qmake flux)', mac)
        self.assertIn('apt:libnewlib-arm-none-eabi', linux)
        self.assertIn('sdk:q9-flux built from SRC/Q9-Flux (qmake flux)', linux)
        self.assertEqual(len(mac), len(set(mac)))

    def test_profiles(self):
        for profile in sorted((HERE / 'configs').iterdir()):
            with self.subTest(profile=profile.name):
                with tempfile.TemporaryDirectory() as tmp:
                    env = dict(os.environ, Q9_INSTALL_HOST='MACOS_ARM64', KCONFIG_CONFIG=f'{tmp}/.config')
                    subprocess.run([sys.executable, str(HERE / 'q9config.py'), 'defconfig',
                                    str(profile)], check=True, capture_output=True, env=env)
                    out = subprocess.run([sys.executable, str(HERE / 'q9config.py'), 'summary'],
                                         check=True, capture_output=True, text=True, env=env)
                    self.assertIn('This computer:  macOS, Apple silicon', out.stdout)
                    self.assertIn('You get:', out.stdout)

    def test_q9install_script(self):
        root = HERE.parent
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, Q9_INSTALL_CONFIG=f'{tmp}/.config')
            env.pop('Q9_INSTALL_HOST', None)
            run = lambda *a: subprocess.run(['sh', str(root / 'q9install.sh'), *a],
                                            capture_output=True, text=True, env=env)
            self.assertIn(run('host').stdout.strip(), q9config.HOSTS + ['UNKNOWN'])
            self.assertEqual(run('defconfig', 'sdk').returncode, 0)
            self.assertIn('SDK (all sources', run('summary').stdout)
            self.assertEqual(run('defconfig', 'nothing').returncode, 2)
            self.assertEqual(run('bogus').returncode, 2)
            self.assertIn('try_all', run('profiles').stdout)
            # q9env.sh sets Q9_HOST (a letter) and Q9_CONFIG (a build configuration):
            # the installer must not take them for its own host and choice file
            env.update(Q9_HOST='A', Q9_CONFIG='AQQ')
            self.assertIn(run('host').stdout.strip(), q9config.HOSTS + ['UNKNOWN'])
            self.assertIn('SDK (all sources', run('summary').stdout)
            self.assertFalse((HERE / 'AQQ').exists())

    @unittest.skipUnless(shutil.which('curl') or shutil.which('wget'), 'no curl or wget')
    def test_q9get_script(self):
        import tarfile
        root = HERE.parent
        with tempfile.TemporaryDirectory() as tmp:
            # An archive like GitHub's: one top folder with the SDK files the installer needs
            archive = Path(tmp, 'sdk.tar.gz')
            with tarfile.open(archive, 'w:gz') as tar:
                for name in ('q9install.sh', 'q9get.sh', 'installer'):
                    tar.add(root / name, f'Q9SDK-main/{name}',
                            filter=lambda i: None if '__pycache__' in i.name else i)
            empty = Path(tmp, 'empty.tar.gz')
            with tarfile.open(empty, 'w:gz') as tar:
                tar.add(root / 'installer' / 'Kconfig', 'Q9SDK-main/Kconfig')

            def get(target, url=archive):
                return subprocess.run(['sh', str(root / 'q9get.sh'), '--url', f'file://{url}',
                                       '--dir', str(target), '--no-run'],
                                      capture_output=True, text=True)

            sdk = Path(tmp, 'Q9', 'Q9SDK')
            self.assertEqual(get(sdk).returncode, 0)
            self.assertTrue(os.access(sdk / 'q9install.sh', os.X_OK))
            host = subprocess.run([str(sdk / 'q9install.sh'), 'host'],
                                  capture_output=True, text=True).stdout.strip()
            self.assertIn(host, q9config.HOSTS + ['UNKNOWN'])
            # A second run refreshes the SDK and keeps the choice
            (sdk / '.config').write_text('CONFIG_LEVEL_TRY=y\n')
            self.assertEqual(get(sdk).returncode, 0)
            self.assertEqual((sdk / '.config').read_text(), 'CONFIG_LEVEL_TRY=y\n')
            # A folder with other things in it is left alone
            other = Path(tmp, 'other')
            other.mkdir()
            (other / 'mine.txt').write_text('x')
            self.assertEqual(get(other).returncode, 2)
            self.assertEqual(os.listdir(other), ['mine.txt'])
            # An archive without a Q9 SDK is refused
            self.assertEqual(get(Path(tmp, 'new'), empty).returncode, 2)
            self.assertFalse((Path(tmp, 'new') / 'Kconfig').exists())


class WizardTest(unittest.TestCase):
    """q9wizard.py: the pages agreed on 2026-12-18 and what they write into the .config."""

    def wizard(self, host='MACOS_ARM64', *settings):
        import q9wizard
        return q9wizard.Wizard(menu(host, *settings))

    def walk(self, w):
        pages = []
        w.page = 'level'
        while True:
            pages.append(w.page)
            if w.page == 'summary':
                return pages
            w.go(1)

    def test_pages_per_level(self):
        w = self.wizard()
        self.assertEqual(w.level, 'try')
        self.assertEqual(self.walk(w), ['level', 'targets', 'extras', 'summary'])
        w.set_level('dev')
        self.assertEqual(self.walk(w), ['level', 'targets', 'hosts', 'extras', 'summary'])
        w.set_level('sdk')
        self.assertEqual(self.walk(w), ['level', 'hosts', 'microware', 'extras', 'summary'])
        self.assertEqual(w.step(), (5, 5))

    def test_try_defaults_and_save(self):
        w = self.wizard()
        self.assertEqual(w.targets, {'TARGET_CB030', 'TARGET_PI400'})
        self.assertEqual(w.extras, {'EXTRA_MANPAGES'})
        w.page = 'targets'
        w.toggle('TARGET_ESP32')
        with tempfile.TemporaryDirectory() as tmp:
            w.save(f'{tmp}/.config')
            text = Path(tmp, '.config').read_text()
        self.assertIn('CONFIG_LEVEL_TRY=y', text)
        self.assertIn('CONFIG_TARGET_ESP32=y', text)
        self.assertIn('# CONFIG_TARGET_X86_PC is not set', text)
        for sym, _ in q9config.CROSS:
            self.assertNotIn(f'CONFIG_{sym}=y', text)

    def test_at_least_one_target(self):
        w = self.wizard()
        w.page = 'targets'
        w.toggle('TARGET_CB030')
        w.toggle('TARGET_PI400')
        self.assertTrue(w.can_go_on())

    def test_develop_hosts(self):
        w = self.wizard('MACOS_ARM64')
        w.set_level('dev')
        w.page = 'hosts'
        title, items, _ = w.content()
        self.assertEqual(items[0][:3], ('MACOS_ARM64', 'macOS, Apple silicon   (this computer)',
                                        'fixed'))
        self.assertTrue(all(not item[3] for item in items[1:] if item[2] == 'check'))
        w.toggle('MACOS_ARM64')                       # this computer cannot be taken out
        w.toggle('WINDOWS')
        w.toggle('NATIVE_DEV')
        w.apply()
        self.assertTrue(on(w.kconf, 'HOST_MACOS_ARM64'))
        self.assertEqual(q9config.prepared_hosts(w.kconf), ['WINDOWS'])
        self.assertTrue(on(w.kconf, 'NATIVE_DEV'))
        self.assertTrue(on(w.kconf, 'CROSS_68K') and on(w.kconf, 'CROSS_ARM64'))
        # "Also on Q9 itself" only where a DEV layer exists
        w.page = 'targets'
        w.toggle('TARGET_CB030')
        w.toggle('TARGET_PI400')
        w.toggle('TARGET_X86_PC')
        w.page = 'hosts'
        self.assertNotIn('NATIVE_DEV', [item[0] for item in w.content()[1]])

    def test_sdk_presets_and_back(self):
        w = self.wizard()
        w.set_level('sdk')
        self.assertTrue(w.native_dev)
        self.assertEqual(w.extras, {sym for sym, _ in __import__('q9wizard').EXTRAS})
        w.apply()
        for sym, *_ in q9config.TARGETS:
            self.assertTrue(on(w.kconf, sym), sym)
        w.set_level('dev')
        self.assertFalse(w.native_dev)
        self.assertEqual(w.extras, {'EXTRA_MANPAGES'})

    def test_microware_found_or_asked(self):
        with tempfile.TemporaryDirectory() as tmp:
            mwos = Path(tmp, 'MWOS')
            (mwos / 'OS9').mkdir(parents=True)
            self.assertEqual(q9config.find_mwos(places=['', mwos]), str(mwos.resolve()))
            self.assertEqual(q9config.find_mwos(xcc=True, places=[mwos]), '')
            (mwos / 'DOS' / 'BIN').mkdir(parents=True)
            (mwos / 'DOS' / 'BIN' / 'xcc.exe').write_text('')
            self.assertEqual(q9config.find_mwos(xcc=True, places=[mwos]), str(mwos.resolve()))
            # Wine drive M: is a link to the folder: the real folder is entered
            drive = Path(tmp, 'm:')
            drive.symlink_to(mwos)
            self.assertEqual(q9config.find_mwos(places=[drive]), str(mwos.resolve()))
            old = os.environ.get('MWOS_HOST')
            old_home, old_path = os.environ['HOME'], os.environ['PATH']
            os.environ['HOME'] = tmp          # no Wine drive M: or ~/MWOS of this computer
            os.environ['PATH'] = '/usr/bin:/bin'
            try:
                # found: no page for the folder, the path goes into the .config
                os.environ['MWOS_HOST'] = str(mwos)
                w = self.wizard()
                w.set_level('sdk')
                w.page = 'microware'
                w.toggle('MICROWARE_NATIVE_CC')
                w.toggle('MICROWARE_XCC')
                self.assertNotIn('mwpath', w.pages())
                w.apply()
                steps = q9config.plan(w.kconf)
                self.assertIn(('microware', f'native cc:{mwos.resolve()}'), steps)
                self.assertIn(('microware', f'XCC:{mwos.resolve()}'), steps)
                # not found: the folder is asked, and the page stays while one types
                os.environ['MWOS_HOST'] = str(Path(tmp, 'none'))
                w = self.wizard()
                w.set_level('sdk')
                w.microware = {'MICROWARE_XCC'}
                w.page = 'mwpath'
                self.assertIn('mwpath', w.pages())
                w.mw_path = tmp
                self.assertIn('mwpath', w.pages())
                self.assertEqual(w.step()[0], 4)
            finally:
                os.environ['HOME'], os.environ['PATH'] = old_home, old_path
                if old is None:
                    os.environ.pop('MWOS_HOST', None)
                else:
                    os.environ['MWOS_HOST'] = old

    def test_gaps_in_the_summary(self):
        w = self.wizard('MACOS_ARM64')
        w.set_level('dev')
        w.targets = {'TARGET_ESP32', 'TARGET_X86_PC', 'TARGET_PI400'}
        w.hosts = {'WINDOWS'}
        w.page = 'summary'
        lines = w.content()[2]
        text = '\n'.join(lines)
        self.assertIn('This computer:  macOS, Apple silicon', text)
        self.assertIn('Windows               no X86, XTENSA compiler\n', text)
        self.assertIn('no emulator for X86 PC, XTENSA ESP32', text)
        self.assertIn('all there', text)
        self.assertEqual(q9config.gaps(w.kconf, 'MACOS_ARM64'), [])
        steps = q9config.plan(w.kconf)
        self.assertIn(('missing', 'WINDOWS:no X86, XTENSA compiler'), steps)
        # Try: no devtools; targets without an emulator here are named
        w = self.wizard('WINDOWS')
        w.targets = {'TARGET_X86_PC'}
        w.page = 'summary'
        text = '\n'.join(w.content()[2])
        self.assertNotIn('devtools', text)
        self.assertIn('no emulator  X86 PC', text)

    def test_screen_texts(self):
        import q9wizard
        self.assertTrue(all(len(h) <= 78 for h in q9wizard.HINTS.values()))
        self.assertEqual(dict(q9wizard.EXTRAS)['EXTRA_DRIVEWIRE'], 'DriveWire server')
        w = self.wizard()
        for page in ('level', 'targets', 'hosts', 'microware', 'mwpath', 'extras'):
            w.page = page
            title, items, note = w.content()
            for line in [title, *note, *(item[1] for item in items)]:
                self.assertLessEqual(len(line) + 8, 80, line)


class InstallerEnvironmentTest(unittest.TestCase):
    """q9install.sh env: q9env.sh in the shell start file, choice settings in env.sh."""

    def run_env(self, home, shell, config, *args):
        env = dict(os.environ, HOME=str(home), SHELL=shell, Q9_INSTALL_CONFIG=str(config))
        env.pop('Q9_LOCAL_ENV', None)
        return subprocess.run(['sh', str(HERE.parent / 'q9install.sh'), 'env', *args],
                              capture_output=True, text=True, env=env)

    def test_start_file_per_shell(self):
        self.assertEqual(q9config.shell_start_file('/h', '/bin/zsh', 'Darwin').name, '.zshrc')
        self.assertEqual(q9config.shell_start_file('/h', '/bin/bash', 'Linux').name, '.bashrc')
        self.assertEqual(q9config.shell_start_file('/h', '/bin/bash', 'Darwin').name,
                         '.bash_profile')
        self.assertEqual(q9config.shell_start_file('/h', '/bin/dash', 'Linux').name, '.profile')

    def test_settings_follow_the_choice(self):
        kconf = menu('MACOS_ARM64', 'CONFIG_LEVEL_DEV=y', 'CONFIG_TARGET_CB030=y',
                     'CONFIG_CROSS_ARM64=y', 'CONFIG_TARGET_PI400=y', 'CONFIG_MICROWARE_XCC=y',
                     'CONFIG_MICROWARE_PATH="/Volumes/MW"')
        text = '\n'.join(q9config.env_lines(kconf))
        self.assertIn('/opt/homebrew/opt/llvm/bin', text)
        self.assertIn('MWOS_HOST="/Volumes/MW"', text)
        self.assertIn('EXT_CC=$MWOS_HOST/DOS/BIN/xcc.exe', text)
        linux = menu('LINUX_X86_64', 'CONFIG_LEVEL_DEV=y', 'CONFIG_CROSS_ARM64=y',
                     'CONFIG_TARGET_PI400=y')
        self.assertEqual(q9config.env_lines(linux), [])

    def test_enter_twice_and_remove(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            (home / '.zshrc').write_text('export MINE=1\n')
            local = home / '.config' / 'q9' / 'env.sh'
            local.parent.mkdir(parents=True)
            local.write_text('WINE=/my/wine\n')
            config = home / 'q9.config'
            config.write_text('CONFIG_LEVEL_DEV=y\nCONFIG_TARGET_CB030=y\n'
                              'CONFIG_MICROWARE_NATIVE_CC=y\nCONFIG_MICROWARE_PATH="/mw"\n')
            for _ in range(2):
                self.assertEqual(self.run_env(home, '/bin/zsh', config).returncode, 0)
            rc = (home / '.zshrc').read_text()
            self.assertTrue(rc.startswith('export MINE=1\n'))
            self.assertEqual(rc.count(q9config.BLOCK_BEGIN), 1)
            self.assertIn('Q9ENV_QUIET=1 . "' + str(HERE.parent / 'q9env.sh'), rc)
            settings = local.read_text()
            self.assertTrue(settings.startswith('WINE=/my/wine\n'))
            self.assertIn('MWOS_HOST="/mw"', settings)
            # A new shell has Q9SDK, says nothing, and keeps its own settings
            out = subprocess.run(['sh', '-c', f'. "{home}/.zshrc"; echo "$Q9SDK|$MWOS_HOST|$MINE"'],
                                 capture_output=True, text=True, env=dict(os.environ, HOME=str(home)))
            self.assertEqual(out.stdout.strip(), f'{HERE.parent}|/mw|1')
            self.assertEqual(out.stderr, '')
            # The command q9 in <installation folder>/bin, found from any folder
            launcher = home / 'Q9' / 'bin' / 'q9'
            self.assertTrue(os.access(launcher, os.X_OK))
            out = subprocess.run(['sh', '-c', f'. "{home}/.zshrc"; cd /; q9 sdk; q9 help'],
                                 capture_output=True, text=True, env=dict(os.environ, HOME=str(home)))
            self.assertTrue(out.stdout.startswith(f'{HERE.parent}\n'), out.stdout + out.stderr)
            self.assertIn('q9 emu', out.stdout)
            # without a command, and with -? (zsh: noglob alias in the start file)
            for args in ([], ['-?']):
                out = subprocess.run([str(launcher), *args], capture_output=True, text=True)
                self.assertEqual(out.returncode, 0)
                self.assertIn('usage: q9 <command>', out.stdout)
            if shutil.which('zsh'):
                # an interactive zsh reads ~/.zshrc (aliases count from the next line on)
                env = dict(os.environ, HOME=str(home))
                env.pop('ZDOTDIR', None)
                out = subprocess.run(['zsh', '-i', '-c', 'q9 -?'], capture_output=True,
                                     text=True, env=env, stdin=subprocess.DEVNULL)
                self.assertIn('usage: q9 <command>', out.stdout, out.stderr)
            self.assertEqual(subprocess.run([str(launcher), 'bogus'], capture_output=True).returncode, 2)
            self.assertEqual(self.run_env(home, '/bin/zsh', config, '--remove').returncode, 0)
            self.assertEqual((home / '.zshrc').read_text(), 'export MINE=1\n')
            self.assertEqual(local.read_text(), 'WINE=/my/wine\n')
            self.assertFalse(launcher.exists())
            self.assertEqual(self.run_env(home, '/bin/zsh', config, 'bogus').returncode, 2)


if __name__ == '__main__':
    unittest.main()
