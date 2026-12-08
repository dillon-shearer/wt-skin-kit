import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path

import designfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILT = ROOT / "planes" / "built.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_built(path=BUILT):
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def record(entry, path=BUILT):
    rows = [r for r in load_built(path) if (r["plane"], r["design"]) != (entry["plane"], entry["design"])]
    rows.append(entry)
    rows.sort(key=lambda r: (r["plane"], r["design"]))
    text = "[\n" + ",\n".join("  " + json.dumps(r) for r in rows) + "\n]\n"
    path.write_text(text, encoding="ascii", newline="\n")


def main(argv=None):
    p = argparse.ArgumentParser(prog="build.py", description="Build one plane: the skin textures and one Blender proof sheet, optionally installed. Records the build in planes/built.json.")
    p.add_argument("plane", nargs="+", help="one plane name: planes/<plane>.json and templates/<plane>/")
    p.add_argument("--design", help="a design name in designs/, or a folder or design.json path; default the plane file's design")
    p.add_argument("--install", action="store_true", help="also copy the skin to War Thunder's UserSkins")
    p.add_argument("--no-render", action="store_true", help="build the skin only, no proof sheet")
    p.add_argument("--out", default=str(ROOT / "out" / "skins"), help="parent folder for the skin")
    p.add_argument("--renders", default=str(ROOT / "out" / "renders"), help="parent folder for the renders and contact sheet")
    a = p.parse_args(argv)
    if len(a.plane) != 1:
        raise SystemExit(f"build.py builds one plane at a time, got {len(a.plane)}: {' '.join(a.plane)}")
    plane = a.plane[0]
    if plane.lower().startswith("template_"):
        raise SystemExit(f"refusing {plane}: template_* folders are the game's templates, not planes")
    cfg_path = ROOT / "planes" / f"{plane}.json"
    if not cfg_path.exists():
        raise SystemExit(f"no plane file {cfg_path}")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    name = a.design or cfg.get("design")
    if not name:
        raise SystemExit(f"planes/{plane}.json names no design; pass --design")
    import design
    try:
        d = designfile.load(name)
        dest, skin, cfg = design.build(plane, name, Path(a.out).resolve(), ROOT / "out" / "design")
    except designfile.DesignError as e:
        raise SystemExit(f"{name}: {e}")
    if not a.no_render:
        design.render(cfg, dest, Path(a.renders).resolve() / plane)
    if a.install:
        design.livery.install(dest, skin)
    _, color, _ = design.livery.template_files(ROOT / "templates" / plane, cfg["prefix"].lower(), cfg.get("normal"))
    tga = dest / color.name
    entry = {"plane": plane, "design": d["_folder"].name, "name": d["name"], "version": d["version"],
             "date": datetime.date.today().isoformat(), "sha256": sha256(tga)}
    record(entry)
    print(f"recorded {plane} {entry['design']} version {entry['version']} color {tga.name} sha256 {entry['sha256']} in {BUILT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
