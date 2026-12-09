import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import fit


class FitMissingEmblemTest(unittest.TestCase):
    def test_missing_emblem_svg_still_writes_top_view(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "planes").mkdir()
        cfg = {"model": "m", "prefix": "m", "emblems": [{"svg": "gone", "center": [0, 0], "length": 1}]}
        (root / "planes" / "a_plane.json").write_text(json.dumps(cfg), encoding="utf-8")
        P = np.array([[[0, 0, 0], [2, 0, 0], [0, 2, 0]]], float)
        N = np.array([[[0, 0, 1]] * 3], float)
        with mock.patch.object(fit, "ROOT", root), \
                mock.patch.object(fit.livery, "load_mesh", return_value=(P, N, None, None, None)), \
                mock.patch.object(sys, "argv", ["fit.py", "a_plane", "--out", str(root / "out")]), \
                mock.patch("builtins.print") as out:
            fit.main()
        self.assertTrue((root / "out" / "a_plane_top.png").exists())
        self.assertIn("no emblem preview", " ".join(str(c.args[0]) for c in out.call_args_list if c.args))


if __name__ == "__main__":
    unittest.main()
