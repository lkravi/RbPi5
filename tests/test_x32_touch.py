import ast
from pathlib import Path
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'scripts/x32-touch'
module = ast.parse(SOURCE.read_text())
seed = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == 'seed_preferences')
namespace = {}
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
