import runpy
import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
configure = runpy.run_path(str(ROOT / 'scripts/configure-media-windows'))['configure']


class MediaWindows(unittest.TestCase):
    def test_rules_preserve_touch_and_unrelated_windows_and_are_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'rc.xml'
            path.write_text('''<openbox_config xmlns="http://openbox.org/3.4/rc">
              <touch deviceName="ADS7846 Touchscreen" mapToOutput="SPI-1"/>
              <windowRules><windowRule identifier="Kodi" serverDecoration="yes"/></windowRules>
            </openbox_config>''')
            configure(path)
            first = path.read_bytes()
            configure(path)
            self.assertEqual(path.read_bytes(), first)
            ns = {'c': 'http://openbox.org/3.4/rc'}
            root = ET.parse(path)
            self.assertEqual(root.find('c:touch', ns).get('mapToOutput'), 'SPI-1')
            self.assertIsNotNone(root.find("c:windowRules/c:windowRule[@identifier='Kodi']", ns))
            vlc = root.find("c:windowRules/c:windowRule[@identifier='vlc']", ns)
            self.assertEqual(vlc.get('title'), '*VLC media player*')
            image = root.find("c:windowRules/c:windowRule[@identifier='imv']", ns)
            self.assertEqual(image.get('ignoreConfigureRequest'), 'yes')
            self.assertEqual([a.get('name') for a in image], ['UnMaximize', 'ResizeTo', 'AutoPlace', 'Maximize'])
            self.assertEqual(len(list(Path(directory).glob('*.before-media-windows-*'))), 1)
