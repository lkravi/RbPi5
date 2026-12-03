import importlib.machinery
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('display', str(ROOT / 'scripts/display-wayland'))
spec = importlib.util.spec_from_loader(loader.name, loader)
display = importlib.util.module_from_spec(spec)
loader.exec_module(display)


class BootConfiguration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.boot = self.root / 'boot/firmware/config.txt'
        self.rc = self.root / 'etc/xdg/labwc/rc.xml'
        self.boot.parent.mkdir(parents=True)
        self.rc.parent.mkdir(parents=True)
        self.boot.write_text('dtoverlay=vc4-kms-v3d\n[pi5]\ndtoverlay=nospi10\n')
        self.rc.write_text('<openbox_config><keyboard><default/></keyboard></openbox_config>')

    def configure(self):
        return subprocess.run(['python3', str(ROOT / 'scripts/configure-touch'), str(self.root)], capture_output=True, text=True)

    def test_idempotent_preserves_kms_and_other_settings(self):
        for _ in range(2):
            self.assertEqual(self.configure().returncode, 0)
        self.assertEqual(self.boot.read_text().count('dtoverlay=piscreen,'), 1)
        self.assertIn('dtoverlay=vc4-kms-v3d\n', self.boot.read_text())
        self.assertIn('[all]\n# Tritone', self.boot.read_text())
        tree = ET.parse(self.rc)
        self.assertIsNotNone(tree.find('keyboard/default'))
        self.assertEqual(len(tree.findall('touch')), 1)
        self.assertEqual(len(tree.findall('libinput/device')), 1)
        self.assertTrue(list(self.boot.parent.glob('*.before-tritone-*')))

    def test_conflicting_overlay_is_not_overwritten(self):
        self.boot.write_text(self.boot.read_text()+'dtoverlay=piscreen,rotate=180\n')
        before = self.boot.read_bytes(), self.rc.read_bytes()
        self.assertNotEqual(self.configure().returncode, 0)
        self.assertEqual(before, (self.boot.read_bytes(), self.rc.read_bytes()))

    def test_disabled_kms_is_rejected(self):
        self.boot.write_text('#dtoverlay=vc4-kms-v3d\n')
        self.assertNotEqual(self.configure().returncode, 0)

    def test_real_labwc_namespace_preserves_existing_configuration(self):
        ns = 'http://openbox.org/3.4/rc'
        self.rc.write_text(f'<openbox_config xmlns="{ns}"><keyboard><default/></keyboard></openbox_config>')
        self.assertEqual(self.configure().returncode, 0)
        tree = ET.parse(self.rc)
        self.assertIsNotNone(tree.find(f'{{{ns}}}keyboard/{{{ns}}}default'))
        self.assertEqual(tree.find(f'{{{ns}}}touch').get('mapToOutput'), 'SPI-1')


class BuildEntryPoint(unittest.TestCase):
    def test_plain_build_dispatches_to_official_without_vendor_image(self):
        with tempfile.TemporaryDirectory() as temp:
            scripts = Path(temp) / 'scripts'
            scripts.mkdir()
            build = scripts / 'build'
            build.write_bytes((ROOT / 'scripts/build').read_bytes())
            official = scripts / 'build-official'
            official.write_text('#!/bin/sh\nprintf "official-entrypoint\\n"\n')
            official.chmod(0o755)
            env = dict(os.environ)
            env.pop('TRITONE_PROFILE', None)
            result = subprocess.run(['bash', str(build)], env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), 'official-entrypoint')


class LiveProfiles(unittest.TestCase):
    def test_new_user_login_recreates_configuration_without_old_home(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            state = base / 'tritone'
            kanshi = base / 'kanshi/config'
            panel = base / 'wf-panel-pi/wf-panel-pi.ini'
            active = {
                'SPI-1': {'enabled': True, 'position': {'x': 0, 'y': 0}, 'transform': '90', 'scale': 1, 'modes': [{'width': 320, 'height': 480, 'refresh': 30, 'current': True}]},
                'HDMI-A-1': {'enabled': True, 'position': {'x': 480, 'y': 0}, 'transform': 'normal', 'scale': 1, 'modes': [{'width': 1920, 'height': 1200, 'current': True}]},
            }
            with patch.object(display, 'BASE', base), patch.object(display, 'STATE', state), patch.object(display, 'KANSHI', kanshi), patch.object(display, 'PANEL', panel), patch.object(display, 'outputs', return_value=active), patch.object(display, 'run', return_value=subprocess.CompletedProcess([], 0, stdout='')), patch.object(display, 'reload_kanshi'), patch.object(display.time, 'sleep'), patch.object(display.sys, 'argv', ['tritone-display', 'start']), patch.dict(os.environ, {'WAYLAND_DISPLAY': 'wayland-test'}), patch('builtins.print'):
                display.main()
            self.assertEqual((state / 'display-mode').read_text().strip(), 'touch')
            self.assertIn('tritone-touch-only', kanshi.read_text())
            self.assertIn('tritone-hdmi-only', kanshi.read_text())
            self.assertIn('monitor=HDMI-A-1', panel.read_text())
            self.assertIn('[dock]\nmonitor=SPI-1', panel.read_text())
            self.assertIn('layer=top', panel.read_text())
            self.assertIn('window.button.width: 36', (base / 'labwc/themerc-override').read_text())

    def test_every_mode_retains_both_connected_outputs(self):
        for mode in ('touch', 'hdmi', 'both'):
            args = display.command(mode, {'SPI-1': {}, 'HDMI-A-1': {}})
            self.assertNotIn('--off', args)
            self.assertEqual(args.count('--on'), 2)
            self.assertIn('1920x1200', args)
            self.assertIn('320x480@30Hz', args)
            self.assertIn('--custom-mode', args)
            self.assertIn('mode --custom 320x480@30Hz', display.profile(mode))
            self.assertIn('tritone-touch-only', display.profile(mode))
            self.assertIn('tritone-hdmi-only', display.profile(mode))

    def test_native_near_zero_refresh_is_not_accepted_as_working(self):
        output = {'enabled': True, 'position': {'x': 0, 'y': 0}, 'transform': '90', 'scale': 1,
                  'modes': [{'width': 320, 'height': 480, 'refresh': 0.007, 'current': True}]}
        self.assertFalse(display.matches('touch', {'SPI-1': output}))
        output['modes'][0]['refresh'] = 30
        self.assertTrue(display.matches('touch', {'SPI-1': output}))

    def test_single_display_origin_is_zero(self):
        for mode in ('touch', 'hdmi', 'both'):
            for output in ('SPI-1', 'HDMI-A-1'):
                args = display.command(mode, {output: {}})
                self.assertEqual(args[args.index('--pos')+1], '0,0')

    def test_apply_failure_restores_profile_and_enables_spi(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / 'config'
            config.write_text('previous configuration')
            calls = []
            def fake_run(args):
                calls.append(args)
                if '--dryrun' not in args and len(calls) == 2:
                    raise RuntimeError('simulated output apply failure')
            with patch.object(display, 'KANSHI', config), patch.object(display, 'outputs', return_value={'SPI-1': {}, 'HDMI-A-1': {}}), patch.object(display, 'backup'), patch.object(display, 'reload_kanshi'), patch.object(display, 'panel'), patch.object(display, 'run', side_effect=fake_run):
                with self.assertRaises(RuntimeError):
                    display.switch('hdmi')
            self.assertEqual(config.read_text(), 'previous configuration')
            self.assertEqual(calls[-1][1:4], ['--output', 'SPI-1', '--on'])
            self.assertFalse(any('--off' in call for call in calls))

    def test_matrix_includes_output_rotation(self):
        a,b,c,d,e,f = map(float, (ROOT / 'config/touch-matrix.txt').read_text().split())
        # The five calibration samples, compared after Wayland's 90 transform.
        for x,y,tx,ty in [(3708,505,24,24),(442.5,601,455,24),(443.5,3659.5,455,295),(3755,3591,24,295),(2082,2159,240,160)]:
            u, v = a*x/4095+b*y/4095+c, d*x/4095+e*y/4095+f
            self.assertLess(abs((1-v)*480-tx), 5)
            self.assertLess(abs(u*320-ty), 5)

    def test_panel_switch_preserves_full_layout_and_stays_above_desktop(self):
        import configparser
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            state = base / 'tritone'
            state.mkdir()
            panel = base / 'wf-panel-pi/wf-panel-pi.ini'
            panel.parent.mkdir()
            panel.write_text('[panel]\nmonitor=SPI-1\nwidgets_left=smenu\n')
            (state / 'panel-original.ini').write_text('[panel]\nwidgets_left=smenu launchers\nwidgets_right=clock tray\n')
            (state / 'theme-original.txt').write_text('')
            writes = []
            original_write = display.write
            def observe(path, content, **kwargs):
                if path == panel:
                    writes.append(content)
                original_write(path, content, **kwargs)
            with patch.object(display, 'BASE', base), patch.object(display, 'STATE', state), patch.object(display, 'PANEL', panel), patch.object(display, 'outputs', return_value={'SPI-1': {'enabled': True}, 'HDMI-A-1': {'enabled': True}}), patch.object(display, 'run', return_value=subprocess.CompletedProcess([], 0, stdout='123')), patch.object(display.os, 'kill'), patch.object(display.time, 'sleep'), patch.object(display, 'write', side_effect=observe):
                display.panel('HDMI-A-1')
            final = configparser.ConfigParser()
            final.read(panel)
            self.assertEqual(final['panel']['monitor'], 'HDMI-A-1')
            self.assertEqual(final['panel']['layer'], 'top')
            self.assertEqual(final['panel']['widgets_left'], 'smenu launchers')
            self.assertEqual(final['panel']['widgets_right'], 'clock tray')
            self.assertEqual(final['dock']['monitor'], 'SPI-1')
            self.assertEqual(final['dock']['position'], 'top')
            self.assertIn('nmenu', final['dock']['widgets_left'])
            self.assertEqual(final['nmenu']['hierarchic'], 'true')
            self.assertIn('widgets_left=\n', writes[0])

    def test_single_output_has_one_bar_and_spi_keeps_network_controls(self):
        import configparser
        for output in ('SPI-1', 'HDMI-A-1'):
            with self.subTest(output=output), tempfile.TemporaryDirectory() as temp:
                base = Path(temp)
                state = base / 'tritone'
                state.mkdir()
                panel = base / 'wf-panel-pi/wf-panel-pi.ini'
                with patch.object(display, 'BASE', base), patch.object(display, 'STATE', state), patch.object(display, 'PANEL', panel), patch.object(display, 'outputs', return_value={output: {'enabled': True}}), patch.object(display, 'run', return_value=subprocess.CompletedProcess([], 0, stdout='')), patch.object(display.time, 'sleep'):
                    display.panel('HDMI-A-1')
                final = configparser.ConfigParser()
                final.read(panel)
                self.assertEqual(final['panel']['monitor'], output)
                self.assertEqual(final['dock']['widgets_left'], '')
                self.assertEqual(final['dock']['widgets_right'], '')
                if output == 'SPI-1':
                    self.assertIn('nmenu', final['panel']['widgets_left'])
                    self.assertIn('bluetooth', final['panel']['widgets_right'])
                    self.assertIn('netman', final['panel']['widgets_right'])
                    self.assertNotIn('window-list', final['panel']['widgets_left'])


class ScrollableMenu(unittest.TestCase):
    def test_menu_patch_is_idempotent_and_keeps_scroll_adjustment_shared(self):
        with tempfile.TemporaryDirectory() as temp:
            ui = Path(temp) / 'usr/share/wf-panel-pi/ui/gmenu.ui'
            ui.parent.mkdir(parents=True)
            ui.write_text('''<interface><requires lib="gtk+" version="3.24"/>
              <object class="GtkWindow" id="gmenu"><child><object class="GtkBox">
                <property name="border-width">20</property>
                <child><object class="GtkScrolledWindow" id="scrollwin"><child>
                  <object class="GtkIconView" id="iconview"/>
                </child></object><packing><property name="position">1</property></packing></child>
                <child><object class="GtkSearchEntry" id="searchbar"/></child>
              </object></child></object></interface>''')
            for _ in range(2):
                result = subprocess.run(['python3', str(ROOT / 'scripts/configure-menu'), temp], text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            tree = ET.parse(ui)
            self.assertEqual(len(tree.findall(".//object[@id='tritone_menu_scrollbar']")), 1)
            scroll = tree.find(".//object[@id='scrollwin']")
            bar = tree.find(".//object[@id='tritone_menu_scrollbar']")
            self.assertEqual(scroll.find("property[@name='vadjustment']").text, bar.find("property[@name='adjustment']").text)
            self.assertLess(list(scroll).index(scroll.find("property[@name='vadjustment']")), list(scroll).index(scroll.find('child')))
            self.assertEqual(bar.find("property[@name='width-request']").text, '32')
            self.assertEqual(scroll.find("property[@name='width-request']").text, '400')
            self.assertEqual(len(tree.findall(".//object[@id='iconview']")), 1)
            self.assertTrue(list(ui.parent.glob('gmenu.ui.before-tritone-*')))

    def test_unknown_menu_layout_is_not_modified(self):
        with tempfile.TemporaryDirectory() as temp:
            ui = Path(temp) / 'usr/share/wf-panel-pi/ui/gmenu.ui'
            ui.parent.mkdir(parents=True)
            ui.write_text('<interface/>')
            result = subprocess.run(['python3', str(ROOT / 'scripts/configure-menu'), temp], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(ui.read_text(), '<interface/>')


if __name__ == '__main__':
    unittest.main()
