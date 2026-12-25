"""Publisher hints must never turn the optional B24 module into a Base dependency."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import distribution


class EngineeringReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = Path(tmp.name) / "app"
        self.root = self.app / "src/packager24"
        self.root.mkdir(parents=True)
        (self.app / "launch_gui.py").write_bytes(b"")
        self.output = self.app.parent / "main.zip"
        self.log = StringIO()

    def publish(self, game="bh3-2018"):
        with redirect_stderr(self.log):
            distribution.main_package(self.app, self.output, "0.2.8", "sample", project=game)

    def test_base_note_does_not_read_modules(self):
        with redirect_stderr(self.log):
            distribution.release_reminder()
        self.assertIn("user-data", self.log.getvalue())

    def test_historical_main_is_still_supported(self):
        self.publish()
        self.assertTrue(self.output.exists())
        self.assertIn("旧版", self.log.getvalue())

    def test_different_project_unaffected(self):
        self.publish("bh3-other")
        self.assertEqual("", self.log.getvalue())

    def test_partial_export_rejected_before_zip(self):
        for name in ("build.py", "desktop.py", "__main__.py"):
            (self.root / name).write_bytes(b"magichand")
            with self.assertRaisesRegex(ValueError, "Incomplete B24"):
                self.publish()
            self.assertFalse(self.output.exists())
        (self.root / "observation").mkdir()
        (self.root / "observation/__init__.py").write_bytes(b"")
        self.publish()
        self.assertIn("工程模式", self.log.getvalue())
        with ZipFile(self.output) as z:
            self.assertIn("app/src/packager24/observation/__init__.py", z.namelist())
            self.assertNotIn("module.json", z.namelist())
