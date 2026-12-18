#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        test_install.py
#
# Description: Tests of the Q9 installer menu (Kconfig) and of q9config.py: host defaults,
#              levels, cross systems only where the host has a compiler, the Microware path,
#              the profiles in configs/ and the package plan per host. Runs without a terminal.
#              Usage: python3 installer/test_install.py
# Owner:       afoe
# Version:     0.8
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
                    self.assertIn('This computer: macOS, Apple silicon (native)', out.stdout)
                    self.assertIn('Targets:', out.stdout)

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
