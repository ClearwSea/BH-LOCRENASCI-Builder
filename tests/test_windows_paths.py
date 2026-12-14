"""Windows offline-cache regression, including operation without long-path opt-in."""
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import builder_host as host


class Paths(unittest.TestCase):
    def test_drive_unc_and_already_extended(self):
        for path, expected in [
            ('C:/中文 目录/cache', r'\\?\C:\中文 目录\cache'),
            (r'\\server\share\cache', r'\\?\UNC\server\share\cache'),
        ]:
            self.assertEqual(host.extended_path(path), expected)
            self.assertEqual(host.extended_path(expected), expected)
        with self.assertRaises(ValueError):
            host.extended_path('relative/cache')

    def test_launch_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            with patch.object(host, 'verify_installed', return_value=(base, {})):
                for ident in (host.B24_LONG_PATH_MAIN, 'another-main'):
                    cmd, _, _, _ = host.build_launch_command(base, ident)
                    self.assertEqual('--b24-long-paths' in cmd,
                                     os.name == 'nt' and ident == host.B24_LONG_PATH_MAIN)

    @unittest.skipUnless(os.name == 'nt', 'Windows filesystem')
    def test_gradle_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / 'gradle-user/caches'
            dst = Path(folder) / 'output-bh2018/B24-20261214-184020-509272/X86/_intermediate/gradle-home/caches'
            item = Path('modules-2/files-2.1/com.android.tools.utp') / ('p' * 65) / ('f' * 40) / ('p' * 68 + '.jar')
            src_file = Path(host.extended_path(src / item))
            src_file.parent.mkdir(parents=True)
            src_file.write_bytes(b'offline artifact')
            (src / 'gc.properties').touch()
            (src / 'busy.lock').touch()
            self.assertGreater(len(str(dst / item)), 260)
            def limited(a, b):
                if len(str(b)) >= 260 and not str(b).startswith('\\\\?\\'):
                    raise OSError(206, 'legacy path limit')
                return shutil.copy2(a, b)
            options = dict(ignore=shutil.ignore_patterns('*.lock', 'gc.properties'),
                           copy_function=limited)
            with self.assertRaises(shutil.Error):
                shutil.copytree(src, dst, **options)
            shutil.rmtree(host.extended_path(dst))
            self.assertEqual(host.WindowsBuildFiles().copytree(src, dst, **options), dst)
            self.assertEqual(Path(host.extended_path(dst / item)).read_bytes(), b'offline artifact')
            self.assertFalse((dst / 'gc.properties').exists())
            self.assertFalse((dst / 'busy.lock').exists())
            shutil.rmtree(host.extended_path(src))
            shutil.rmtree(host.extended_path(dst))
