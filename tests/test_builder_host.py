import json
import pathlib
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import builder_host
import distribution

REAL_V032_MAIN = pathlib.Path(
    r"G:\Platform\Hot-Repo\bh3 2017\release-v0.2.1\work\v032-release-20261207\BH2017-LOCRENASCI-Builder-Main-v0.3.2.zip"
)
TOOLCHAIN_ID = "windows-x64-6a5f8789cabcc3c4"


def make_base(tmp_path):
    base = pathlib.Path(tmp_path) / "suite"
    base.mkdir()
    (base / "base-manifest.json").write_text(
        json.dumps(
            {
                "format": "BH2017-base",
                "builder": "BH-LOCRENASCI-Builder",
                "supported_main_formats": ["BH2017-main", "BH-LOCRENASCI-main"],
                "schema": 1,
                "host_api": 1,
                "toolchain_id": TOOLCHAIN_ID,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (base / "tools" / "python").mkdir(parents=True)
    (base / "tools" / "python" / "pythonw.exe").write_bytes(b"stub")
    return base


class BuilderHostTests(unittest.TestCase):
    def test_real_v032_main_import_verify_and_launch_cmd(self):
        if not REAL_V032_MAIN.is_file():
            self.skipTest("V0.3.2 main package not present")
        with tempfile.TemporaryDirectory() as tmp:
            base = make_base(tmp)
            ident = builder_host.import_main(base, REAL_V032_MAIN)
            self.assertTrue(ident.startswith("0.3.2-"))
            path, manifest = builder_host.verify_installed(base, ident)
            self.assertEqual(manifest["format"], "BH2017-main")
            self.assertEqual(manifest["version"], "0.3.2")
            self.assertTrue((path / "app" / "launch_gui.py").is_file())
            cmd, cwd, env, _ = builder_host.build_launch_command(base, ident)
            self.assertEqual(cwd, path / "app")
            self.assertEqual(cmd[-1], str(base))
            self.assertEqual(env["PYTHONNOUSERSITE"], "1")

    def test_multi_version_coexistence_switch_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = make_base(tmp)
            app2018 = pathlib.Path(tmp) / "app2018"
            app2018.mkdir()
            (app2018 / "launch_gui.py").write_text("print('2018 ok')\n", encoding="utf-8")
            zip2018 = pathlib.Path(tmp) / "bh3-2018-Main-v0.1.0.zip"
            distribution.main_package(
                app2018,
                zip2018,
                "0.1.0",
                TOOLCHAIN_ID,
                fmt="BH-LOCRENASCI-main",
                project="bh3-2018",
                display_name="崩坏3·2018 (SEA 2.4)",
            )
            if REAL_V032_MAIN.is_file():
                id17 = builder_host.import_main(base, REAL_V032_MAIN)
            else:
                app17 = pathlib.Path(tmp) / "app17"
                app17.mkdir()
                (app17 / "launch_gui.py").write_text("print('2017 ok')\n", encoding="utf-8")
                zip17 = pathlib.Path(tmp) / "bh3-2017-Main-v0.3.2.zip"
                distribution.main_package(app17, zip17, "0.3.2", TOOLCHAIN_ID, fmt="BH2017-main")
                id17 = builder_host.import_main(base, zip17)

            id18 = builder_host.import_main(base, zip2018)
            self.assertTrue(id18.startswith("bh3-2018-0.1.0-"))
            installed = builder_host.list_installed(base)
            self.assertEqual({x["identity"] for x in installed}, {id17, id18})
            state = builder_host.read(builder_host.state_path(base))
            self.assertEqual(state["current"], id18)
            self.assertEqual(state["previous"], id17)

            builder_host.rollback(base)
            state2 = builder_host.read(builder_host.state_path(base))
            self.assertEqual(state2["current"], id17)
            self.assertEqual(state2["previous"], id18)

            builder_host.select_package(base, id18)
            state3 = builder_host.read(builder_host.state_path(base))
            self.assertEqual(state3["current"], id18)

    def test_rejects_mismatched_toolchain_and_tampered_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = make_base(tmp)
            app = pathlib.Path(tmp) / "app"
            app.mkdir()
            (app / "launch_gui.py").write_text("print('ok')\n", encoding="utf-8")
            bad_tc = pathlib.Path(tmp) / "bad_tc.zip"
            distribution.main_package(
                app, bad_tc, "0.1.0", "windows-x64-0000000000000000",
                fmt="BH-LOCRENASCI-main", project="bh3-2018"
            )
            with self.assertRaises(ValueError):
                builder_host.import_main(base, bad_tc)

            good = pathlib.Path(tmp) / "good.zip"
            distribution.main_package(
                app, good, "0.1.0", TOOLCHAIN_ID,
                fmt="BH-LOCRENASCI-main", project="bh3-2018"
            )
            ident = builder_host.import_main(base, good)
            # Tamper with installed file
            (builder_host.package_dir(base, ident) / "app" / "launch_gui.py").write_text("tampered", encoding="utf-8")
            with self.assertRaises(ValueError):
                builder_host.verify_installed(base, ident)

    def test_base_package_preserves_existing_toolchain_id(self) -> None:
        import distribution

        repo = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            src_zip = tmp / "old-base.zip"
            out_zip = tmp / "new-base.zip"
            old_manifest = {
                "format_version": 1,
                "host_api": 1,
                "toolchain_id": "windows-x64-6a5f8789cabcc3c4",
                "base_version": "0.1.7",
            }
            with zipfile.ZipFile(src_zip, "w", compression=zipfile.ZIP_STORED) as zf:
                zf.writestr("suite/base-manifest.json", json.dumps(old_manifest))
                zf.writestr("suite/tools/python/python.exe", b"py")
                zf.writestr("suite/tools/ffmpeg/ffmpeg.exe", b"ff")
                zf.writestr("suite/tools/zig/zig.exe", b"zg")
            launcher_bin = tmp / "BH-Builder.exe"; launcher_bin.write_bytes(b"MZ"); distribution.base_package(src_zip, out_zip, repo / "src" / "builder_host.py", launcher_bin)
            with zipfile.ZipFile(out_zip) as zf:
                new_manifest = json.loads(zf.read("suite/base-manifest.json").decode("utf-8"))
            self.assertEqual(new_manifest["toolchain_id"], "windows-x64-6a5f8789cabcc3c4")
            self.assertEqual(new_manifest["host_api"], 1)


if __name__ == "__main__":
    unittest.main()
