import ast
import json
from pathlib import Path
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'scripts/x32-touch'
module = ast.parse(SOURCE.read_text())
seed = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == 'seed_preferences')
namespace = {"json": json}
exec(compile(ast.Module(body=[seed], type_ignores=[]), str(SOURCE), 'exec'), namespace)

class X32Preferences(unittest.TestCase):
    def test_zoom_has_complete_banks_and_preserves_existing_preferences(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            namespace['seed_preferences'](home)
            path = home / '.config/.X32-Edit/X32Edit.prefs'
            text = path.read_text()
            self.assertTrue(text.startswith('-guiprefs 0.700 '))
            banks = [line for line in text.splitlines() if '/channels ' in line]
            self.assertEqual(len(banks), 9)
            for line in banks:
                values = list(map(int, line.split()[1:]))
                self.assertEqual(len(values), 80)
                self.assertTrue(all(0 <= value < 80 for value in values))
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            path.write_text('existing user settings')
            namespace['seed_preferences'](home)
            self.assertEqual(path.read_text(), 'existing user settings')

for name in ('read_zoom', 'save_zoom'):
    node = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), 'exec'), namespace)

class ZoomPreferences(unittest.TestCase):
    def test_roundtrip_limits_and_invalid_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'settings/zoom.json'
            self.assertEqual(namespace['read_zoom'](path), 100)
            for requested, expected in [(80, 80), (0, 40), (500, 150)]:
                namespace['save_zoom'](path, requested)
                self.assertEqual(namespace['read_zoom'](path), expected)
            path.write_text('not json')
            self.assertEqual(namespace['read_zoom'](path), 100)
            self.assertFalse(path.with_suffix('.tmp').exists())
