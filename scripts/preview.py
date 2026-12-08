import argparse
import base64
import io
import json
import re
import time
from pathlib import Path

from PIL import Image

import design as build
import designfile
import picker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SHOTS = [
    ("top", "window.picker.setView('Top')"),
    ("bottom", "window.picker.setView('Bottom')"),
    ("left", "window.picker.setView('Left')"),
    ("right", "window.picker.setView('Right')"),
    ("fin", "window.picker.closeView('Fin')"),
    ("rear-three-quarter", "window.picker.setView('3/4 rear')"),
]
SHOT_W, SHOT_H = 800, 500
SHEET_W = 1600


def store_legend(cfg, d):
    kinds = []
    for part in cfg.get("parts", []):
        part = {"name": part, "model": cfg["model"]} if isinstance(part, str) else dict(part, model=part.get("model", cfg["model"]))
        kinds.append(build.part_kind(part, cfg))
    rows = []
    for kind in dict.fromkeys(k for k in kinds if k is not None):
        look = designfile.store_look(d, kind)
        nose = look["nose_color"] is not None
        rows.append({
            "type": "other stores" if kind == "default" else kind.replace("_", " "),
            "color": look["color"],
            "finish": look["finish"],
            "base": look["base_color"],
            "nose_color": look["nose_color"],
            "nose_finish": look["nose_finish"] if nose else None,
            "nose_length": look["nose_length"] if nose else None,
            "parts": kinds.count(kind),
        })
    return rows


def page_html(plane, d):
    spec = next((p for p in picker.PLANES if p["id"] == plane), {"id": plane, "name": plane})
    data = picker.plane_data(spec)
    plane_file = ROOT / "planes" / f"{plane}.json"
    cfg = json.loads(plane_file.read_text(encoding="utf-8")) if plane_file.exists() else {"model": plane, "parts": []}
    info = {
        "design": d["_folder"].name,
        "name": d["name"],
        "version": d["version"],
        "plane": plane,
        "slots": list(designfile.SLOTS),
        "used": [k for k in designfile.SLOTS if k in d],
        "stores": store_legend(cfg, d),
    }
    html = (HERE / "picker.html").read_text(encoding="utf-8")
    blob = ("window.PLANES = " + json.dumps([data], separators=(",", ":")) + ";\nwindow.ART = " + json.dumps(designfile.art(d))
            + ";\nwindow.START = " + json.dumps(designfile.selections(d)) + ";\nwindow.PREVIEW = " + json.dumps(info) + ";")
    html = html.replace("window.PLANES = [];\nwindow.ART = null;", blob, 1)
    if re.search(r"https?://", html):
        raise SystemExit("the preview must not load anything over http or https")
    return html


def shots(page, folder):
    folder.mkdir(parents=True, exist_ok=True)
    ready = "document.readyState === 'complete' && !!window.picker && window.picker.ready && window.picker.linesReady"
    tiles = []
    with build.headless_page(page, page.parent, ready) as (ev, call):
        call("Emulation.setDeviceMetricsOverride", {"width": SHOT_W, "height": SHOT_H, "deviceScaleFactor": 1, "mobile": False})
        ev("document.body.classList.add('shot')")
        msg = ev("document.getElementById('msg').textContent")
        if msg and msg.startswith("Error"):
            raise SystemExit(f"the preview page says: {msg}")
        for name, js in SHOTS:
            n = ev(f"{js}; window.picker.frames()")
            t0 = time.time()
            while ev("window.picker.frames()") <= n:
                if time.time() - t0 > 30:
                    raise SystemExit(f"{name}: the view did not draw")
                time.sleep(0.05)
            raw = base64.b64decode(call("Page.captureScreenshot", {"format": "png"})["data"])
            img = Image.open(io.BytesIO(raw)).convert("RGB")
            if img.width > SHOT_W:
                img = img.resize((SHOT_W, round(img.height * SHOT_W / img.width)), Image.LANCZOS)
            img.save(folder / f"{name}.png")
            tiles.append(img)
            print(f"  {name}.png {img.width}x{img.height}", flush=True)
    cols = 3
    tw = SHEET_W // cols
    th = round(tiles[0].height * tw / tiles[0].width)
    sheet = Image.new("RGB", (tw * cols, th * ((len(tiles) + cols - 1) // cols)), (40, 40, 44))
    for i, img in enumerate(tiles):
        sheet.paste(img.resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
    sheet.save(folder / "sheet.png")
    print(f"  sheet.png {sheet.width}x{sheet.height}", flush=True)


def main():
    t0 = time.perf_counter()
    p = argparse.ArgumentParser(prog="preview.py", description="Write a fast offline HTML preview of one design on one plane, drawn by the same layer code as the build. With --shots, also write fixed views as PNG and one sheet.png.")
    p.add_argument("plane", help="plane name: planes/<plane>.json")
    p.add_argument("--design", help="a design name in designs/, or a folder or design.json path; default the plane file's design")
    p.add_argument("--shots", action="store_true", help="also write top, bottom, left, right, fin and rear three-quarter PNGs and sheet.png with headless Chrome or Edge")
    a = p.parse_args()
    plane_file = ROOT / "planes" / f"{a.plane}.json"
    if not plane_file.exists():
        raise SystemExit(f"no plane file {plane_file}")
    name = a.design or json.loads(plane_file.read_text(encoding="utf-8")).get("design")
    if not name:
        raise SystemExit(f"planes/{a.plane}.json names no design; pass --design")
    try:
        d = designfile.load(name)
    except designfile.DesignError as e:
        raise SystemExit(f"{name}: {e}")
    print(f"{d['name']} version {d['version']} on {a.plane}", flush=True)
    out = ROOT / "out" / "preview" / f"{d['_folder'].name}-{a.plane}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page_html(a.plane, d), encoding="ascii", newline="\n")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)", flush=True)
    if a.shots:
        folder = out.with_suffix("")
        shots(out, folder)
        print(f"wrote {folder}", flush=True)
    print(f"took {time.perf_counter() - t0:.1f} s")


if __name__ == "__main__":
    main()
