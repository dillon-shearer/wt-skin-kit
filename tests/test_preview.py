import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import designfile
import preview


def embedded(html, name):
    start = html.index(f"window.{name} = ") + len(f"window.{name} = ")
    return json.JSONDecoder().raw_decode(html, start)[0]


class PreviewPageTest(unittest.TestCase):
    def page(self, data):
        d = designfile.load("example")
        with mock.patch.object(preview.picker, "plane_data", return_value=data):
            return d, preview.page_html("mig-21_bison", d)

    def test_page_carries_the_design_the_build_reads(self):
        d, html = self.page({"id": "mig-21_bison"})
        self.assertEqual(embedded(html, "PLANES"), [{"id": "mig-21_bison"}])
        self.assertEqual(embedded(html, "START"), designfile.selections(d))
        self.assertEqual(embedded(html, "ART"), designfile.art(d))
        info = embedded(html, "PREVIEW")
        self.assertEqual((info["design"], info["name"], info["version"], info["plane"]),
                         ("example", d["name"], d["version"], "mig-21_bison"))
        self.assertEqual(info["slots"], list(designfile.SLOTS))
        self.assertEqual(info["used"], [k for k in designfile.SLOTS if k in d])

    def test_page_with_a_network_address_is_refused(self):
        for url in ("http://example.invalid/a.png", "https://example.invalid/a.png"):
            with self.assertRaises(SystemExit):
                self.page({"id": "mig-21_bison", "source": url})


if __name__ == "__main__":
    unittest.main()
