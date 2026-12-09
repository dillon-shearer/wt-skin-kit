import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import picker

OUTLINE = {"wing": {"root": 2.0, "tip": 7.0, "st": [[2.0, 2.0, -2.0], [7.0, -1.0, -5.0]]}}
CFG = {"model": "m", "prefix": "m"}


def te(y):
    return -2.0 - 0.6 * (y - 2.0)


def prims(*quads):
    out = []
    for pts in quads:
        p = np.array(pts, float)
        out.append(("m_c", None, p, None, None, np.arange(len(p))))
    return out


class WingFlapsSweptTest(unittest.TestCase):
    def flaps(self, *quads):
        with mock.patch.object(picker, "gltf_prims", return_value=prims(*quads)):
            return picker.wing_flaps(CFG, OUTLINE)

    def test_unswept_flap_keeps_one_entry(self):
        flap = [[te(3.0), 3.0, 0], [te(3.0) + 0.8, 3.0, 0], [te(3.0), 3.5, 0], [te(3.0) + 0.8, 3.5, 0]]
        out = self.flaps(flap)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0][:2], [3.0, 3.5])

    def test_swept_flaperon_is_found_in_slices_along_the_hinge(self):
        flap = [[te(2.2), 2.2, 0], [te(2.2) + 1.3, 2.2, 0], [te(5.3), 5.3, 0], [te(5.3) + 1.3, 5.3, 0]]
        out = self.flaps(flap)
        self.assertGreater(len(out), 1)
        self.assertAlmostEqual(out[0][0], 2.2, places=3)
        self.assertAlmostEqual(out[-1][1], 5.3, places=3)
        for a, b, x in out:
            self.assertAlmostEqual(x, te(b) + 1.3, places=2)

    def test_part_off_the_trailing_edge_is_not_a_flap(self):
        slat = [[te(3.0) + 3.0, 3.0, 0], [te(3.0) + 3.5, 3.0, 0], [te(5.0) + 3.0, 5.0, 0], [te(5.0) + 3.5, 5.0, 0]]
        self.assertEqual(self.flaps(slat), [])

    def test_swept_part_with_a_deep_chord_is_not_a_flap(self):
        wing = [[te(2.2), 2.2, 0], [te(2.2) + 2.0, 2.2, 0], [te(5.3), 5.3, 0], [te(5.3) + 2.0, 5.3, 0]]
        self.assertEqual(self.flaps(wing), [])


if __name__ == "__main__":
    unittest.main()
