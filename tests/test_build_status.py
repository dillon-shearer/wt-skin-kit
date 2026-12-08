import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build
import status


class BuildStatusTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.planes = self.tmp / "planes"
        self.planes.mkdir()
        for name in ("a_plane", "b_plane"):
            (self.planes / f"{name}.json").write_text(json.dumps({"design": "example"}), encoding="utf-8")
        self.design = self.tmp / "example"
        shutil.copytree(ROOT / "designs" / "example", self.design)
        self.version = json.loads((self.design / "design.json").read_text(encoding="utf-8"))["version"]

    def entry(self, plane, version, sha="0" * 64):
        return {"plane": plane, "design": "example", "name": "x", "version": version, "date": "2026-12-08", "sha256": sha}

    def test_more_than_one_plane_is_refused(self):
        with self.assertRaises(SystemExit) as e:
            build.main(["a_plane", "b_plane"])
        self.assertIn("one plane", str(e.exception))

    def test_template_names_are_refused(self):
        with self.assertRaises(SystemExit) as e:
            build.main(["template_mig-21_bison"])
        self.assertIn("template_", str(e.exception))

    def test_a_rebuild_replaces_its_entry(self):
        path = self.planes / "built.json"
        build.record(self.entry("b_plane", 1), path)
        build.record(self.entry("a_plane", 1), path)
        build.record(self.entry("a_plane", 2, "1" * 64), path)
        rows = json.loads(path.read_text(encoding="ascii"))
        self.assertEqual([(r["plane"], r["version"]) for r in rows], [("a_plane", 2), ("b_plane", 1)])

    def test_status_shows_current_behind_and_not_built(self):
        built = [self.entry("a_plane", self.version)]
        rows = status.rows_for(self.planes, built, str(self.design))
        self.assertEqual([(r[0], r[4]) for r in rows], [("a_plane", "current"), ("b_plane", "not built")])
        path = self.design / "design.json"
        d = json.loads(path.read_text(encoding="utf-8"))
        d["version"] += 1
        path.write_text(json.dumps(d), encoding="utf-8")
        rows = status.rows_for(self.planes, built, str(self.design))
        self.assertEqual(rows[0], ("a_plane", "example", str(self.version), str(self.version + 1), "behind"))

    def test_status_skips_the_build_log(self):
        (self.planes / "built.json").write_text("[]", encoding="utf-8")
        rows = status.rows_for(self.planes, [], str(self.design))
        self.assertEqual([r[0] for r in rows], ["a_plane", "b_plane"])


if __name__ == "__main__":
    unittest.main()
