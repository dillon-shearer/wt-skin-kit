import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import designfile


class DesignFileTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "copy"
        shutil.copytree(ROOT / "designs" / "example", self.folder)

    def refused(self, name, change=None):
        if change:
            path = self.folder / "design.json"
            d = json.loads(path.read_text(encoding="utf-8"))
            change(d)
            path.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaises(designfile.DesignError) as e:
            designfile.load(str(self.folder))
        self.assertIn(name, str(e.exception))

    def test_shipped_designs_load(self):
        for name in ("devil-company", "example"):
            designfile.load(name)

    def test_unknown_slot(self):
        self.refused("paint_job", lambda d: d.update(paint_job={}))

    def test_unknown_key(self):
        self.refused("side.lettering.glow", lambda d: d["side"]["lettering"].update(glow=1))

    def test_missing_art_file(self):
        self.refused("nope.svg", lambda d: d["fin"].update(art="nope.svg#arrow"))

    def test_unsupported_path_command(self):
        path = self.folder / "fin.svg"
        path.write_text(path.read_text(encoding="utf-8").replace("L 88 108", "A 1 1 0 0 1 88 108"), encoding="utf-8")
        self.refused("'A'")

    def test_every_slot_and_key_is_documented(self):
        doc = (ROOT / "docs" / "design-file.md").read_text(encoding="utf-8")

        def names(spec):
            for key, value in spec.items():
                yield key
                if isinstance(value, dict):
                    yield from names(value)

        missing = [k for k in [*designfile.TOP, *names(designfile.SLOTS)] if f"`{k}`" not in doc and f".{k}`" not in doc]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
