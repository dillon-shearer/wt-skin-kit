import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\War Thunder")
TOOL = ROOT / "tools" / "wt-unpack" / "bin" / "wt-unpack.exe"
PACKS = ("content/base/res/aces.grp", "content/base/res/aircrafts/air.grp")
TYPES = ("missile", "bomb", "rocket", "drop_tank", "countermeasure_pod", "gun_pod", "targeting_pod", "pylon", "launcher")
AIRFRAME = ("interior", "inside", "cockpit", "seat", "glass", "flame", "gunfire", "rottex", "pilot", "_dmg")
WORDS = (
    ("pylon", ("pylon",)),
    ("countermeasure_pod", ("aso", "bol_", "chaff", "flare", "phimat", "ale_", "sps_", "ecm", "jammer")),
    ("targeting_pod", ("litening", "lantirn", "sniper", "damocles", "atlis", "pave_", "targeting", "flir", "tgp")),
    ("gun_pod", ("gsh", "gunpod", "gun_pod", "gpu_", "gau_", "upk_", "spps", "cannon")),
    ("drop_tank", ("drop_tank", "fuel_tank")),
    ("launcher", ("launcher", "apu_", "aku_", "lau_", "rail", "adapter", "bru", "rack", "lavett", "mbd", "_mer", "_ter")),
    ("missile", ("missile",)),
    ("rocket", ("rocket",)),
    ("bomb", ("bomb",)),
)
BLK_REF = re.compile(r'blk:t="(gamedata/(?:weapons|flightmodels/weaponpresets)/[^"]+\.blk)"', re.I)
NODE = re.compile(r'^\s*node:t="([^"]+)"', re.M)
MESH = re.compile(r'^mesh:t="([^"]+)"', re.M)


class Game:
    def __init__(self, game, tool):
        self.game, self.tool, self.cache = Path(game), Path(tool), {}
        if not self.tool.exists():
            raise SystemExit(f"no wt-unpack at {self.tool}; build it as in docs/notes-from-dwd.md")
        if not (self.game / "aces.vromfs.bin").exists():
            raise SystemExit(f"no War Thunder install at {self.game}; pass --game")

    def cat(self, path):
        path = path.lower()
        if path not in self.cache:
            r = subprocess.run([str(self.tool), "cat", f"{self.game / 'aces.vromfs.bin'}:{path}"], capture_output=True, text=True, errors="replace")
            self.cache[path] = r.stdout if r.returncode == 0 and not r.stdout.startswith("Error") else None
        return self.cache[path]

    def extract(self, model, dest):
        for pack in PACKS:
            r = subprocess.run([str(self.tool), "model", str(self.game / pack), model, "--game", str(self.game), "-o", str(dest)],
                               capture_output=True, text=True, errors="replace")
            if r.returncode == 0 and (dest / f"{model}.gltf").exists():
                return pack
        return None


def word_type(name):
    n = name.lower()
    for t, words in WORDS:
        if any(w in n for w in words):
            return t
    return None


def weapon_type(path, text, inner):
    folder = path.lower().split("/")[-2]
    name = path.lower().rsplit("/", 1)[-1]
    if folder == "drop_tank":
        return "drop_tank"
    if folder == "bombguns":
        return "bomb"
    if "countermeasure" in name:
        return "countermeasure_pod"
    if folder == "rocketguns":
        return "missile" if "guidanceType" in text else "rocket"
    if folder == "containers":
        kinds = set(inner)
        if "countermeasure_pod" in kinds:
            return "countermeasure_pod"
        if "gun_pod" in kinds:
            return "gun_pod"
        if kinds and kinds <= {"rocket"}:
            return "rocket"
        if kinds:
            return "launcher"
        return word_type(name)
    if folder == "equipment":
        return word_type(name) or "targeting_pod"
    if re.search(r"^cannon:b=yes", text, re.M) or name.startswith("cannon"):
        return "gun_pod"
    return word_type(name)


def read_weapons(game, fm_text):
    meshes, nodes, seen, missing = {}, set(NODE.findall(fm_text)), set(), []
    presets = [p for p in BLK_REF.findall(fm_text) if "weaponpresets" in p.lower()]
    refs = [p for p in BLK_REF.findall(fm_text) if "weaponpresets" not in p.lower()]
    for p in presets:
        t = game.cat(p)
        if t is None:
            missing.append(p)
            continue
        nodes |= set(NODE.findall(t))
        refs += [r for r in BLK_REF.findall(t) if "weaponpresets" not in r.lower()]

    def visit(path, depth=0):
        key = path.lower()
        if key in seen or depth > 6:
            return seen_types.get(key)
        seen.add(key)
        text = game.cat(path)
        if text is None:
            missing.append(path)
            return None
        inner = [visit(r, depth + 1) for r in BLK_REF.findall(text)]
        t = weapon_type(path, text, [i for i in inner if i])
        seen_types[key] = t
        for m in MESH.findall(text):
            if m != "empty_mesh":
                meshes.setdefault(m, (t, path))
        return t

    seen_types = {}
    for r in refs:
        visit(r)
    return meshes, nodes, missing


def textures(gltf):
    g = json.loads(gltf.read_text(encoding="utf-8"))
    out = []
    for mat in g.get("materials", []):
        t = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if not t:
            continue
        stem = Path(g["images"][g["textures"][t["index"]]["source"]]["uri"]).stem.lower()
        if stem not in out:
            out.append(stem)
    return out


def part_of(stem):
    if stem.endswith("_c"):
        return stem[:-2], None
    return stem, stem


def find(cfg, game, fm_text, models_root, log=print):
    meshes, nodes, missing = read_weapons(game, fm_text)
    model = cfg["model"]
    found, unclassified, skipped, failed = {}, [], [], []
    plane_gltf = models_root / model / f"{model}.gltf"
    if not plane_gltf.exists():
        raise SystemExit(f"missing mesh {plane_gltf}; extract the plane first (docs/notes-from-dwd.md)")
    main = f"{cfg['prefix'].lower()}_c"
    for stem in textures(plane_gltf):
        if stem == main:
            continue
        if any(w in stem for w in AIRFRAME):
            skipped.append(stem)
            continue
        name, tex = part_of(stem)
        t = word_type(name)
        found[name] = {"name": name, "model": model, "tex": tex, "type": t, "from": "plane model"}
        if t is None:
            unclassified.append(name)
    for mesh in sorted(meshes):
        t, src = meshes[mesh]
        g = models_root / mesh / f"{mesh}.gltf"
        if not g.exists():
            pack = game.extract(mesh, models_root / mesh)
            if pack is None:
                failed.append(mesh)
                continue
            log(f"extracted {mesh} from {pack}")
        for stem in textures(g):
            if any(w in stem for w in AIRFRAME):
                continue
            name, tex = part_of(stem)
            if name in found:
                p = found[name]
                models = p["model"] if isinstance(p["model"], list) else [p["model"]]
                if mesh not in models:
                    p["model"] = models + [mesh]
                continue
            kind = t or word_type(name) or word_type(mesh)
            found[name] = {"name": name, "model": mesh, "tex": tex, "type": kind, "from": src.rsplit("/", 1)[-1]}
            if kind is None:
                unclassified.append(name)
    return found, unclassified, skipped, failed, missing, nodes


def merge(old_parts, found, plane_model):
    out, done = [], set()
    for p in old_parts:
        entry = {"name": p, "model": plane_model} if isinstance(p, str) else dict(p)
        f = found.get(entry["name"])
        if f is not None and "type" not in entry and f["type"]:
            entry["type"] = f["type"]
        out.append(entry)
        done.add(entry["name"])
    for name in sorted(found):
        if name in done:
            continue
        f = found[name]
        entry = {"name": name, "model": f["model"]}
        if f["tex"]:
            entry["tex"] = f["tex"]
        if f["type"]:
            entry["type"] = f["type"]
        out.append(entry)
    return out


def parts_text(parts):
    return '"parts": [\n' + ",\n".join("    " + json.dumps(p) for p in parts) + "\n  ]"


def write_parts(path, parts):
    text = path.read_text(encoding="utf-8")
    m = re.search(r'"parts"\s*:\s*\[', text)
    if m:
        depth, i = 0, m.end() - 1
        while True:
            c = text[i]
            if c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    break
            elif c == '"':
                i = text.index('"', i + 1)
                while text[i - 1] == "\\":
                    i = text.index('"', i + 1)
            i += 1
        text = text[:m.start()] + parts_text(parts) + text[i + 1:]
    else:
        end = text.rstrip().rindex("}")
        head = text[:end].rstrip()
        text = head + ",\n  " + parts_text(parts) + "\n}\n"
    json.loads(text)
    path.write_text(text, encoding="ascii", newline="\n")


def plane_path(arg):
    p = Path(arg)
    if p.suffix == ".json":
        return p.resolve()
    return ROOT / "planes" / f"{arg}.json"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="stores.py", description="Find every store and pylon texture a plane can carry, extract the store meshes missing under models/, and write the plane file's parts list with a type on each.")
    ap.add_argument("plane", help="plane name (planes/<plane>.json) or a path to a plane file")
    ap.add_argument("--game", default=str(GAME), help="War Thunder folder, only read")
    ap.add_argument("--wt-unpack", default=str(TOOL), help="the wt-unpack program")
    ap.add_argument("--models", default=str(ROOT / "models"), help="folder of extracted models")
    ap.add_argument("--dry-run", action="store_true", help="print what was found, do not write the plane file")
    a = ap.parse_args(argv)
    path = plane_path(a.plane)
    if not path.exists():
        raise SystemExit(f"no plane file {path}")
    cfg = json.loads(path.read_text(encoding="utf-8"))
    game = Game(a.game, a.wt_unpack)
    fm = cfg.get("flight_model", path.stem)
    fm_text = game.cat(f"gamedata/flightmodels/{fm}.blk")
    if fm_text is None:
        raise SystemExit(f"no flight model gamedata/flightmodels/{fm}.blk in aces.vromfs.bin; set \"flight_model\" in {path.name}")
    print(f"{path.name}: flight model {fm}.blk, model {cfg['model']}")
    found, unclassified, skipped, failed, missing, _ = find(cfg, game, fm_text, Path(a.models))
    parts = merge(cfg.get("parts", []), found, cfg["model"])
    width = max([len(p["name"]) for p in parts] + [4])
    print(f"{len(parts)} parts:")
    for p in parts:
        models = p.get("model", cfg["model"])
        models = ", ".join(models) if isinstance(models, list) else models
        origin = found[p["name"]]["from"] if p["name"] in found else "kept from the plane file, not found in the game files"
        print(f"  {p['name']:<{width}}  {p.get('type', '-'):<18}  {models}  ({origin})")
    if unclassified:
        print("could not classify (kept without a type, painted as plain base): " + ", ".join(sorted(set(unclassified))))
    if skipped:
        print("left out as airframe, not stores: " + ", ".join(skipped))
    if failed:
        print("could not extract (not in " + " or ".join(PACKS) + "): " + ", ".join(failed))
    if missing:
        print("weapon files not found: " + ", ".join(sorted(set(missing))))
    bad = [p["name"] for p in parts if p.get("type") not in (None,) + TYPES]
    if bad:
        raise SystemExit("unknown type on " + ", ".join(bad) + "; use one of " + ", ".join(TYPES))
    if a.dry_run:
        print("dry run: plane file not written")
        return 0
    write_parts(path, parts)
    print(f"wrote {len(parts)} parts to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
