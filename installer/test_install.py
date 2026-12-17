#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        test_install.py
#
# Description: Tests of the Q9 installer menu (Kconfig) and of q9config.py: host defaults,
#              levels, cross systems only where the host has a compiler, the Microware path,
#              the profiles in configs/ and the package plan per host. Runs without a terminal.
#              Usage: python3 installer/test_install.py
# Owner:       afoe
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version                                                    afoe
#-------------------------------------------------------------------------------------------------
import os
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
    os.environ['Q9_HOST'] = host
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
        os.environ['Q9_HOST'] = 'MACOS_ARM64'
        kconf = kconfiglib.Kconfig(str(HERE / 'Kconfig'), warn_to_stderr=False)
        self.assertEqual(kconf.warnings, [])

    def test_host_defaults_to_the_detected_one(self):
        for host in q9config.HOSTS:
            self.assertTrue(on(menu(host), 'HOST_' + host), host)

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
                    env = dict(os.environ, Q9_HOST='MACOS_ARM64', KCONFIG_CONFIG=f'{tmp}/.config')
                    subprocess.run([sys.executable, str(HERE / 'q9config.py'), 'defconfig',
                                    str(profile)], check=True, capture_output=True, env=env)
                    out = subprocess.run([sys.executable, str(HERE / 'q9config.py'), 'summary'],
                                         check=True, capture_output=True, text=True, env=env)
                    self.assertIn('Host system:   MACOS_ARM64', out.stdout)
                    self.assertIn('Targets:', out.stdout)

    def test_q9install_script(self):
        root = HERE.parent
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, Q9_CONFIG=f'{tmp}/.config')
            env.pop('Q9_HOST', None)
            run = lambda *a: subprocess.run(['sh', str(root / 'q9install.sh'), *a],
                                            capture_output=True, text=True, env=env)
            self.assertIn(run('host').stdout.strip(), q9config.HOSTS + ['UNKNOWN'])
            self.assertEqual(run('defconfig', 'sdk').returncode, 0)
            self.assertIn('SDK (all sources', run('summary').stdout)
            self.assertEqual(run('defconfig', 'nothing').returncode, 2)
            self.assertEqual(run('bogus').returncode, 2)
            self.assertIn('try_all', run('profiles').stdout)


if __name__ == '__main__':
    unittest.main()
