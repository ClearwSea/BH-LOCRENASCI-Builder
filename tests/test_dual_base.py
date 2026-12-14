"""Contract tests use temporary packages without a developer tool cache."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import builder_host as host
import distribution as dist


class DualBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = self.root / 'app'
        self.app.mkdir()
        (self.app / 'launch_gui.py').write_text('pass')
        self.tool = self.root / 'tools/test.so'
        self.tool.parent.mkdir()
        self.tool.write_bytes(b'x86')
        self.current = 'windows-x64-0000000000000001'
        self.base = dict(format='BH2017-base', base_version='1.1.0', schema=1, host_api=1,
                         toolchain_id=self.current, compatible_toolchain_ids=[host.LEGACY_TOOLCHAIN],
                         supported_abis=list(host.ABIS),
                         x86_files={'test.so': hashlib.sha256(b'x86').hexdigest()})
        host.write(self.root / 'base-manifest.json', self.base)

    def package(self, name, identity, abis=None, fmt='BH2017-main'):
        path = self.root / (name + '.zip')
        dist.main_package(self.app, path, '0.1.0', identity, fmt=fmt,
                          supported_abis=abis, project='bh3-2018')
        return path

    def test_legacy_arm_dual_and_rollback(self):
        old = host.import_main(self.root, self.package('old', host.LEGACY_TOOLCHAIN))
        new = host.import_main(self.root, self.package('new', self.current, host.ABIS, 'BH-LOCRENASCI-main'))
        self.assertNotEqual(old, new)
        host.rollback(self.root)
        self.assertEqual(host.read(host.state_path(self.root))['current'], old)
        self.assertEqual(len(host.list_installed(self.root)), 2)

    def test_retry_interrupted_import_preserves_previous_selection(self):
        old = host.import_main(self.root, self.package('old', host.LEGACY_TOOLCHAIN))
        archive = self.package('new', self.current, host.ABIS)
        with zipfile.ZipFile(archive) as z:
            raw = z.read('main-manifest.json')
        key = host.compute_identity(json.loads(raw), raw)
        target = host.package_dir(self.root, key)
        replace = host.os.replace

        def interrupt(src, dst):
            if Path(dst) == target:
                raise PermissionError("interrupted publish")
            return replace(src, dst)

        with patch.object(host.os, 'replace', interrupt), self.assertRaises(PermissionError):
            host.import_main(self.root, archive)
        self.assertEqual(host.read(host.state_path(self.root))['current'], old)
        self.assertFalse(target.exists())
        # Simulate an abandoned directory from the older two-step importer.
        orphan = target.with_name('.ready-' + key)
        orphan.mkdir(exist_ok=True)
        (orphan / 'marker').write_bytes(b'untouched')
        self.assertEqual(host.import_main(self.root, archive), key)
        self.assertEqual((orphan / 'marker').read_bytes(), b'untouched')
        self.assertEqual(host.import_main(self.root, archive), key)
        host.rollback(self.root)
        self.assertEqual(host.read(host.state_path(self.root))['current'], old)

    def test_missing_or_corrupt_extras_leave_arm_available(self):
        old = host.import_main(self.root, self.package('old', host.LEGACY_TOOLCHAIN))
        dual = self.package('dual', self.current, host.ABIS)
        self.tool.write_bytes(b'bad')
        with self.assertRaises(ValueError):
            host.import_main(self.root, dual)
        self.tool.unlink()
        with self.assertRaises(ValueError):
            host.import_main(self.root, dual)
        self.assertEqual(host.read(host.state_path(self.root))['current'], old)
        host.verify_installed(self.root, old)

    def test_invalid_targets_and_cross_id_rejected(self):
        for i, (identity, targets) in enumerate([
                (host.LEGACY_TOOLCHAIN, ['x86']), ('unknown', None),
                (self.current, []), (self.current, ['arm64-v8a']),
                (self.current, ['x86', 'x86'])]):
            with self.subTest(i=i), self.assertRaises(ValueError):
                host.import_main(self.root, self.package(str(i), identity, targets))
        self.assertFalse(host.state_path(self.root).exists())

    def test_overlay_requires_pinned_source(self):
        fake = self.root / 'unverified.zip'
        fake.write_bytes(b'other')
        with self.assertRaisesRegex(ValueError, 'pinned'):
            dist._dual_overlay(fake, self.root)

    def test_combined_build_inherits_actual_base_id(self):
        # The calculated ZIP identity can differ from the inherited legacy ID.
        src = self.root / 'old.zip'
        with zipfile.ZipFile(src, 'w') as z:
            z.writestr('suite/base-manifest.json', json.dumps(dict(toolchain_id=host.LEGACY_TOOLCHAIN)))
            for tool in ('python/python.exe', 'ffmpeg/ffmpeg.exe', 'zig/zig.exe'):
                z.writestr('suite/tools/' + tool, b'tool')
        self.assertNotEqual(dist.toolchain_id(src), host.LEGACY_TOOLCHAIN)
        out = self.root / 'output'
        argv = ['distribution.py', '--tools-from', str(src), '--output', str(out),
                '--app', str(self.app), '--version', '0.1.0', '--format', 'BH2017-main',
                '--host', str(host.__file__), '--launcher', str(self.tool)]
        with patch.object(sys, 'argv', argv), patch('builtins.print'):
            dist.main()
        with zipfile.ZipFile(next(out.glob('*Main*.zip'))) as z:
            self.assertEqual(json.loads(z.read('main-manifest.json'))['toolchain_id'], host.LEGACY_TOOLCHAIN)

