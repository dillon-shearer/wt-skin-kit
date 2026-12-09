import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import livery


class MarkerTrisTest(unittest.TestCase):
    def test_tiny_face_over_whole_texture_is_a_marker(self):
        P = np.array([[[0, 0, 0], [0.01, 0, 0], [0, 0.01, 0]]], float)
        U = np.array([[[0, 0], [1, 0], [0, 1]]], float)
        self.assertTrue(livery.marker_tris(P, U)[0])

    def test_big_panel_over_whole_texture_is_kept(self):
        P = np.array([[[0, 0, 0], [2, 0, 0], [0, 2, 0]]], float)
        U = np.array([[[0, 0], [1, 0], [0, 1]]], float)
        self.assertFalse(livery.marker_tris(P, U)[0])

    def test_tiny_face_on_a_few_texels_is_kept(self):
        P = np.array([[[0, 0, 0], [0.01, 0, 0], [0, 0.01, 0]]], float)
        U = np.array([[[0.5, 0.5], [0.501, 0.5], [0.5, 0.501]]], float)
        self.assertFalse(livery.marker_tris(P, U)[0])


if __name__ == "__main__":
    unittest.main()
