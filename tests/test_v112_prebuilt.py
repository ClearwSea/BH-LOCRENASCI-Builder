"""V1.1.2 compatibility and prebuilt-host contract tests."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import builder_host as host
import distribution as dist


class BuilderV112Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = self.root / 'app'
        self.app.mkdir()
        (self.app / 'launch_gui.py').write_text('pass', encoding='utf-8')
        self.current = 'windows-x64-0000000000000002'
        self.base = dict(
            format='BH2017-base', base_version='1.1.2', schema=1, host_api=1,
            toolchain_id=self.current, compatible_toolchain_ids=[host.LEGACY_TOOLCHAIN],
            supported_abis=list(host.ABIS),
            x86_files={'missing.so': hashlib.sha256(b'x86').hexdigest()},
        )
        host.write(self.root / 'base-manifest.json', self.base)

    def test_v112_legacy_arm_compat(self):
        old_zip = self.root / 'old.zip'
        dist.main_package(self.app, old_zip, '0.3.2', host.LEGACY_TOOLCHAIN, fmt='BH2017-main')
        ident = host.import_main(self.root, old_zip)
        host.verify_installed(self.root, ident)

    def test_prebuilt_skips_x86_gradle_wheel_check(self):
        pb_zip = self.root / 'pb.zip'
        dist.main_package(self.app, pb_zip, '0.5.2', self.current, fmt='BH2017-main',
                          supported_abis=host.ABIS, host_mode='prebuilt')
        ident = host.import_main(self.root, pb_zip)
        _, manifest = host.verify_installed(self.root, ident)
        self.assertEqual(manifest['host_mode'], 'prebuilt')

    def test_source_mode_enforces_x86_files_with_short_path_hint(self):
        src_zip = self.root / 'src.zip'
        dist.main_package(self.app, src_zip, '0.5.0', self.current, fmt='BH2017-main',
                          supported_abis=host.ABIS)
        with self.assertRaisesRegex(ValueError, r'C:\\B\\构建器\.exe'):
            host.import_main(self.root, src_zip)

    def test_invalid_host_mode_rejected(self):
        bad_zip = self.root / 'bad.zip'
        dist.main_package(self.app, bad_zip, '0.5.2', self.current, fmt='BH2017-main',
                          supported_abis=host.ABIS, host_mode='prebuilt')
        with zipfile.ZipFile(bad_zip) as z:
            m = json.loads(z.read('main-manifest.json'))
            files = {n: z.read(n) for n in z.namelist() if n != 'main-manifest.json'}
        m['host_mode'] = 'unknown'
        bad2 = self.root / 'bad2.zip'
        with zipfile.ZipFile(bad2, 'w') as z:
            for n, d in files.items():
                z.writestr(n, d)
            z.writestr('main-manifest.json', json.dumps(m))
        with self.assertRaisesRegex(ValueError, '未知宿主模式'):
            host.import_main(self.root, bad2)


if __name__ == '__main__':
    unittest.main()
