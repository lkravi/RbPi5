import io
from pathlib import Path
import runpy
import tarfile
import tempfile
import unittest

RECOVERY = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/recovery'))

class RecoveryTests(unittest.TestCase):
    def test_roundtrip_and_pre_restore_backup(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            config = home / '.config/labwc/rc.xml'
            config.parent.mkdir(parents=True)
            config.write_text('original')
            secret = home / '.config/rclone/rclone.conf'
            secret.parent.mkdir()
            secret.write_text('secret')
            archive = RECOVERY['backup'](home)
            preview = RECOVERY['restore'](archive, home)
            self.assertIn('.config/labwc/rc.xml', preview)
            self.assertNotIn('rclone', preview)
            config.write_text('changed')
            RECOVERY['restore'](archive, home, True)
            self.assertEqual(config.read_text(), 'original')
            self.assertEqual(len(list((home / 'Tritone Backups').glob('*.tar.gz'))), 2)
    def test_rejects_traversal_links_and_unexpected_paths(self):
        for name, kind in [('../escape', tarfile.REGTYPE), ('.config/labwc/link', tarfile.SYMTYPE), ('.config/rclone/rclone.conf', tarfile.REGTYPE)]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                path = Path(d) / 'bad.tar.gz'
                with tarfile.open(path, 'w:gz') as a:
                    info = tarfile.TarInfo(name)
                    info.type = kind
                    info.linkname = '/etc/passwd' if kind == tarfile.SYMTYPE else ''
                    a.addfile(info)
                with self.assertRaises(ValueError):
                    RECOVERY['restore'](path, Path(d), True)
    def test_rejects_symlink_destination(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            (home / '.config').mkdir()
            (home / 'elsewhere').mkdir()
            (home / '.config/labwc').symlink_to(home / 'elsewhere')
            archive = home / 'bad.tar.gz'
            with tarfile.open(archive, 'w:gz') as a:
                a.addfile(tarfile.TarInfo('.config/labwc/rc.xml'))
            with self.assertRaises(ValueError):
                RECOVERY['restore'](archive, home, True)
