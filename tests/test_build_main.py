import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build


class BuildMainTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        (self.tmp / "planes").mkdir()
        (self.tmp / "planes" / "a_plane.json").write_text(json.dumps({"design": "unused"}), encoding="utf-8")
        shutil.copytree(ROOT / "designs" / "example", self.tmp / "example")
        dest = self.tmp / "skin"
        dest.mkdir()
        (dest / "a.tga").write_bytes(b"abc")
        self.design = mock.Mock()
        self.design.build.return_value = (dest, "Skin", {"prefix": "A"})
        self.design.livery.template_files.return_value = (None, Path("a.tga"), None)
        self.record = mock.Mock()
        for patch in (mock.patch.dict(sys.modules, {"design": self.design}),
                      mock.patch.object(build, "ROOT", self.tmp),
                      mock.patch.object(build, "BUILT", self.tmp / "planes" / "built.json"),
                      mock.patch.object(build, "record", self.record),
                      mock.patch("builtins.print")):
            patch.start()
            self.addCleanup(patch.stop)

    def run_build(self, *extra):
        build.main(["a_plane", "--design", str(self.tmp / "example"), *extra])

    def test_a_build_records_the_color_tga_and_does_not_install(self):
        self.run_build()
        entry = self.record.call_args.args[0]
        self.assertEqual((entry["plane"], entry["design"]), ("a_plane", "example"))
        self.assertEqual(entry["sha256"], "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.design.render.assert_called_once()
        self.design.livery.install.assert_not_called()

    def test_install_only_when_asked(self):
        self.run_build("--install", "--no-render")
        self.design.livery.install.assert_called_once_with(self.tmp / "skin", "Skin")
        self.design.render.assert_not_called()

    def test_a_failed_render_records_nothing(self):
        self.design.render.side_effect = SystemExit("blender failed")
        with self.assertRaises(SystemExit):
            self.run_build("--install")
        self.record.assert_not_called()
        self.design.livery.install.assert_not_called()


if __name__ == "__main__":
    unittest.main()
