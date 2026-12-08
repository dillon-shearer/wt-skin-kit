import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import stores


class GameToolTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        (self.tmp / "aces.vromfs.bin").write_bytes(b"")
        (self.tmp / "tool.exe").write_bytes(b"")
        self.game = stores.Game(self.tmp, self.tmp / "tool.exe")

    def test_cat_asks_in_lower_case_and_treats_error_text_as_missing(self):
        done = subprocess.CompletedProcess([], 0, "Error: not found in archive", "")
        with mock.patch.object(stores.subprocess, "run", return_value=done) as run:
            self.assertIsNone(self.game.cat("gameData/Weapons/rocketGuns/X.blk"))
        self.assertTrue(run.call_args.args[0][-1].endswith("aces.vromfs.bin:gamedata/weapons/rocketguns/x.blk"))

    def test_extract_falls_back_to_the_aircraft_pack(self):
        dest = self.tmp / "b_8m"

        def run(cmd, **kw):
            if cmd[2].endswith("air.grp"):
                dest.mkdir()
                (dest / "b_8m.gltf").write_text("{}", encoding="ascii")
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return subprocess.CompletedProcess(cmd, 1, "", "")

        with mock.patch.object(stores.subprocess, "run", side_effect=run):
            self.assertEqual(self.game.extract("b_8m", dest), "content/base/res/aircrafts/air.grp")


class MainTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "jet.json"

    def run_main(self, cfg, *args):
        self.path.write_text(json.dumps(cfg), encoding="ascii")
        found = {"p": {"name": "p", "model": "jet", "tex": None, "type": "pylon", "from": "plane model"}}
        out = io.StringIO()
        with mock.patch.object(stores, "Game") as game, mock.patch.object(stores, "find", return_value=(found, [], [], [], [], set())):
            game.return_value.cat.return_value = ""
            with contextlib.redirect_stdout(out):
                code = stores.main([str(self.path), *args])
        return code, out.getvalue()

    def test_dry_run_prints_the_type_and_leaves_the_file(self):
        code, out = self.run_main({"model": "jet"}, "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("pylon", out)
        self.assertNotIn("parts", json.loads(self.path.read_text(encoding="ascii")))

    def test_unknown_hand_set_type_stops_before_writing(self):
        cfg = {"model": "jet", "parts": [{"name": "h", "type": "rocket_pod"}]}
        with self.assertRaises(SystemExit):
            self.run_main(cfg)
        self.assertEqual(json.loads(self.path.read_text(encoding="ascii")), cfg)


if __name__ == "__main__":
    unittest.main()
