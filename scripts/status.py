import argparse
import json
import sys
from pathlib import Path

import designfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILT = ROOT / "planes" / "built.json"


def find(rows, plane, d):
    for key, want in (("design", d["_folder"].name), ("name", d["name"])):
        hit = [r for r in rows if r.get("plane") == plane and r.get(key) == want]
        if hit:
            return hit[0]
    return None


def rows_for(planes_dir, built, design=None):
    out = []
    for f in sorted(planes_dir.glob("*.json")):
        if f.name == BUILT.name:
            continue
        plane = f.stem
        try:
            cfg = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            out.append((plane, "-", "-", "-", f"bad plane file: {e}"))
            continue
        names = [design] if design else sorted({n for n in [cfg.get("design")] + [r["design"] for r in built if r.get("plane") == plane] if n})
        if not names:
            out.append((plane, "-", "-", "-", "no design"))
        for name in names:
            try:
                d = designfile.load(name)
            except designfile.DesignError as e:
                out.append((plane, name, "-", "-", f"design error: {e}"))
                continue
            r = find(built, plane, d)
            if r is None:
                state, have = "not built", "-"
            else:
                have = str(r["version"])
                state = "current" if r["version"] == d["version"] else "behind"
            out.append((plane, d["_folder"].name, have, str(d["version"]), state))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(prog="status.py", description="Show, for each plane file and design, the design version it was built from and the design's current version. Builds nothing.")
    p.add_argument("--design", help="compare against this design (a name in designs/, or a folder or design.json path) instead of each plane's own")
    a = p.parse_args(argv)
    try:
        built = json.loads(BUILT.read_text(encoding="utf-8")) if BUILT.exists() else []
    except json.JSONDecodeError as e:
        print(f"{BUILT.name}: not valid JSON ({e}); showing every plane as not built")
        built = []
    rows = [("plane", "design", "built", "current", "state")] + rows_for(ROOT / "planes", built, a.design)
    widths = [max(len(r[i]) for r in rows) for i in range(4)]
    for r in rows:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)) + "  " + r[4])
    return 0


if __name__ == "__main__":
    sys.exit(main())
