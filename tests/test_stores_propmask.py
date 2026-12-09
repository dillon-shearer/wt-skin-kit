import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import stores


class PropmaskTest(unittest.TestCase):
    def test_prop_blur_masks_are_not_parts(self):
        with tempfile.TemporaryDirectory() as tmp:
            models = Path(tmp)
            (models / "jet").mkdir()
            names = ["jet_c", "jet_pylon_c", "prop_propmask_c"]
            g = {"materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": i}}} for i in range(len(names))],
                 "textures": [{"source": i} for i in range(len(names))],
                 "images": [{"uri": f"{n}.png"} for n in names]}
            (models / "jet" / "jet.gltf").write_text(json.dumps(g), encoding="utf-8")
            found, unclassified, skipped, *_ = stores.find({"model": "jet", "prefix": "jet"}, None, 'model:t="jet"\n', models, log=lambda m: None)
        self.assertEqual(list(found), ["jet_pylon"])
        self.assertEqual(unclassified, [])
        self.assertEqual(skipped, ["prop_propmask_c"])


if __name__ == "__main__":
    unittest.main()
