import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import design
import designfile
import preview
import stores

FM = '''model:t="jet"
weapon_presets{
  preset{
    blk:t="gamedata/flightModels/weaponPresets/jet_a.blk"
  }
  WeaponSlot{
    WeaponPreset{
      ShowNodes{
        node:t="pylon_l"
      }
      Weapon{
        blk:t="gamedata/weapons/rocketGuns/aam.blk"
      }
      Weapon{
        blk:t="gamedata/weapons/containers/pod.blk"
      }
    }
  }
}
'''
WEAPONS = {
    "gamedata/flightmodels/weaponpresets/jet_a.blk": 'Weapon{\n  blk:t="gamedata/weapons/drop_tank/tank.blk"\n}\n',
    "gamedata/weapons/rocketguns/aam.blk": 'rocketGun:b=yes\nmesh:t="aam_mesh"\nrocket{\n  guidanceType:t="ir"\n  horLandMesh{\n  }\n}\n',
    "gamedata/weapons/containers/pod.blk": 'container:b=yes\nmesh:t="pod_mesh"\nblk:t="gamedata/weapons/rocketGuns/ffar.blk"\n',
    "gamedata/weapons/rocketguns/ffar.blk": 'rocketGun:b=yes\nmesh:t="ffar_mesh"\n',
    "gamedata/weapons/drop_tank/tank.blk": 'mesh:t="tank_mesh"\n',
}


def gltf(folder, name, stems):
    folder.mkdir(parents=True, exist_ok=True)
    g = {"materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": i}}} for i in range(len(stems))],
         "textures": [{"source": i} for i in range(len(stems))],
         "images": [{"uri": f"{s}.png"} for s in stems]}
    (folder / f"{name}.gltf").write_text(json.dumps(g), encoding="utf-8")


class FakeGame:
    def __init__(self, models):
        self.models, self.extracted = models, []

    def cat(self, path):
        return WEAPONS.get(path.lower())

    def extract(self, model, dest):
        stems = {"aam_mesh": ["aam_c"], "pod_mesh": ["pod_c"], "ffar_mesh": ["ffar_c", "ffar_seeker_a"], "tank_mesh": ["tank_c"]}.get(model)
        if stems is None:
            return None
        gltf(dest, model, stems)
        self.extracted.append(model)
        return "content/base/res/aces.grp"


class StoresTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.models = self.tmp / "models"
        gltf(self.models / "jet", "jet", ["jet_c", "jet_pylon_c", "lau_7_c", "jet_inside_c", "jet_fairing_c", "gunfire"])
        self.cfg = {"model": "jet", "prefix": "jet"}

    def test_find_follows_presets_and_containers_and_types_each_texture(self):
        game = FakeGame(self.models)
        found, unclassified, skipped, failed, missing, nodes = stores.find(self.cfg, game, FM, self.models, log=lambda m: None)
        types = {k: v["type"] for k, v in found.items()}
        self.assertEqual(types, {"jet_pylon": "pylon", "lau_7": "launcher", "jet_fairing": None, "aam": "missile",
                                 "pod": "rocket", "ffar": "rocket", "ffar_seeker_a": "rocket", "tank": "drop_tank"})
        self.assertEqual(found["ffar_seeker_a"]["tex"], "ffar_seeker_a")
        self.assertEqual(sorted(game.extracted), ["aam_mesh", "ffar_mesh", "pod_mesh", "tank_mesh"])
        self.assertEqual(unclassified, ["jet_fairing"])
        self.assertEqual(skipped, ["jet_inside_c", "gunfire"])
        self.assertIn("pylon_l", nodes)

    def test_weapon_types(self):
        self.assertEqual(stores.weapon_type("gamedata/weapons/bombguns/x.blk", "", []), "bomb")
        self.assertEqual(stores.weapon_type("gamedata/weapons/containers/rack.blk", "", ["bomb"]), "launcher")
        self.assertEqual(stores.weapon_type("gamedata/weapons/containers/gun.blk", "", ["gun_pod"]), "gun_pod")
        self.assertEqual(stores.weapon_type("gamedata/weapons/rocketguns/countermeasure_pod.blk", "", []), "countermeasure_pod")
        self.assertEqual(stores.word_type("litening_2_pod"), "targeting_pod")
        self.assertEqual(stores.word_type("bol_451_container"), "countermeasure_pod")
        self.assertEqual(stores.word_type("aso2i_pylon"), "pylon")

    def test_merge_keeps_hand_set_keys_and_order(self):
        found = {"a": {"name": "a", "model": "jet", "tex": None, "type": "pylon"},
                 "b": {"name": "b", "model": "m", "tex": None, "type": "missile"},
                 "c": {"name": "c", "model": "n", "tex": "c_a", "type": "bomb"}}
        old = ["a", {"name": "b", "model": ["m", "m2"], "type": "rocket", "store": False}, {"name": "hand", "model": "jet"}]
        out = stores.merge(old, found, "jet")
        self.assertEqual(out, [{"name": "a", "model": "jet", "type": "pylon"},
                               {"name": "b", "model": ["m", "m2"], "type": "rocket", "store": False},
                               {"name": "hand", "model": "jet"},
                               {"name": "c", "model": "n", "tex": "c_a", "type": "bomb"}])

    def test_write_parts_replaces_only_the_parts_list(self):
        path = self.tmp / "jet.json"
        path.write_text('{\n  "model": "jet",\n  "keep": [{"what": "a ] b", "min": [1, 2]}],\n  "parts": [\n    "x",\n    {"name": "y", "model": ["p", "q"]}\n  ]\n}\n', encoding="utf-8")
        stores.write_parts(path, [{"name": "z", "type": "pylon"}])
        text = path.read_text(encoding="utf-8")
        self.assertIn('"keep": [{"what": "a ] b", "min": [1, 2]}],', text)
        self.assertEqual(json.loads(text)["parts"], [{"name": "z", "type": "pylon"}])
        path.write_text('{\n  "model": "jet"\n}\n', encoding="utf-8")
        stores.write_parts(path, [{"name": "z"}])
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"model": "jet", "parts": [{"name": "z"}]})

    def test_bison_plane_file_types_every_store(self):
        cfg = json.loads((ROOT / "planes" / "mig-21_bison.json").read_text(encoding="utf-8"))
        for p in cfg["parts"]:
            if p["name"] != "mig_21_bison_sidepods":
                self.assertIn(p.get("type"), stores.TYPES, p["name"])


class StoreLookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "copy"
        shutil.copytree(ROOT / "designs" / "example", self.folder)

    def load(self, stores_slot):
        path = self.folder / "design.json"
        d = json.loads(path.read_text(encoding="utf-8"))
        d["stores"] = stores_slot
        path.write_text(json.dumps(d), encoding="utf-8")
        return designfile.load(str(self.folder))

    def test_types_default_and_off(self):
        d = self.load({"default": {"color": "#111111", "nose_color": "#ff0000", "nose_length": 0.2},
                       "pylon": "off", "missile": {"color": "base", "finish": "gloss"}})
        self.assertEqual(designfile.store_look(d, "bomb"), {"color": "#111111", "base_color": False, "finish": "satin",
                                                           "nose_color": "#ff0000", "nose_finish": "satin", "nose_length": 0.2})
        self.assertEqual(designfile.store_look(d, "pylon")["color"], d["base"]["color"])
        self.assertTrue(designfile.store_look(d, "pylon")["base_color"])
        m = designfile.store_look(d, "missile")
        self.assertEqual((m["color"], m["base_color"], m["finish"], m["nose_color"]), (d["base"]["color"], False, "gloss", None))

    def test_no_default_means_base(self):
        d = self.load({"missile": {"color": "#ffffff"}})
        self.assertTrue(designfile.store_look(d, "bomb")["base_color"])
        self.assertEqual(designfile.store_look(d, "missile")["nose_length"], designfile.NOSE_LENGTH)

    def test_refused(self):
        for bad, word in (({"rocket_pod": {"color": "base"}}, "stores.rocket_pod"),
                          ({"missile": {"finish": "gloss"}}, "stores.missile.color"),
                          ({"missile": {"color": "base", "nose_length": 0.9, "nose_color": "#ffffff"}}, "stores.missile.nose_length"),
                          ({"missile": {"color": "base", "nose_length": 0.2}}, "needs stores.missile.nose_color"),
                          ({"color": "base"}, "stores.color")):
            with self.assertRaises(designfile.DesignError) as e:
                self.load(bad)
            self.assertIn(word, str(e.exception))

    def test_devil_company_keeps_its_store_look(self):
        d = designfile.load("devil-company")
        ex = {"base": {"hex": d["base"]["color"], "rough": 0.3, "metal": 1}}
        cfg = {"model": "jet"}
        for part, plain in (({"name": "m", "model": "m", "type": "missile"}, False), ({"name": "t", "model": "t", "type": "drop_tank"}, False),
                            ({"name": "b", "model": "b", "type": "bomb"}, False), ({"name": "r", "model": "r", "type": "rocket"}, False),
                            ({"name": "p", "model": "jet", "type": "pylon"}, True), ({"name": "l", "model": "jet", "type": "launcher"}, True),
                            ({"name": "g", "model": "jet", "type": "gun_pod"}, True), ({"name": "c", "model": "jet", "type": "countermeasure_pod"}, True),
                            ({"name": "x", "model": "x", "store": False, "type": "missile"}, True), ({"name": "u", "model": "u"}, False),
                            ({"name": "f", "model": "jet"}, True)):
            kind, body, nose, start = design.part_paint(part, cfg, ex, d)
            self.assertIs(body, ex["base"], part)
            if plain:
                self.assertIsNone(nose, part)
            else:
                self.assertEqual((nose["hex"], nose["rough"], nose["metal"], start), ("#9e1b22", 0.55, 0, 0.86), part)

    def test_unknown_part_type_stops_the_build(self):
        with self.assertRaises(SystemExit):
            design.part_kind({"name": "a", "model": "jet", "type": "rocket_pod"}, {"model": "jet"})

    def test_preview_legend_lists_each_type_on_the_plane(self):
        d = designfile.load("example")
        cfg = {"model": "jet", "parts": ["fairing", {"name": "a", "model": "a", "type": "missile"}, {"name": "b", "model": "b", "type": "missile"},
                                         {"name": "t", "model": "t", "type": "drop_tank"}, {"name": "p", "type": "pylon"}]}
        rows = preview.store_legend(cfg, d)
        self.assertEqual([(r["type"], r["parts"]) for r in rows], [("missile", 2), ("drop tank", 1), ("pylon", 1)])
        self.assertEqual((rows[0]["color"], rows[0]["nose_color"], rows[0]["nose_length"]), ("#f0f0f0", "#f0c419", 0.1))
        self.assertEqual(rows[1]["color"], "#f0c419")
        self.assertTrue(rows[2]["base"])


if __name__ == "__main__":
    unittest.main()
