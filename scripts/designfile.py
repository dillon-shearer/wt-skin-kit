import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DESIGNS = ROOT / "designs"
BUILTIN_SVG = HERE / "builtin.svg"

FINISHES = ("matte", "satin", "gloss", "metallic", "chrome", "candy")
FONTS = ("Bahnschrift", "Bahnschrift Condensed", "Castellar", "Engravers MT", "Old English Text MT", "Stencil", "Impact",
         "Algerian", "Georgia", "Arial Black", "Oswald", "Barlow Condensed", "Roboto Slab")
PANEL_LINES = {"hidden": "hidden", "faint": "faint", "light": "current", "strong": "strong", "inked": "inked"}
FRAMES = {"none": "none", "shield": "shield", "shield_labyrinth": "shield_lab", "shield_labyrinth_open": "shield_lab_open",
          "disc": "disc", "disc_labyrinth": "disc_lab"}
WING_BUILTINS = ("seraph",)
SURFACES = ("wings", "canards", "tailplanes")
RESERVED_IDS = ("preview", "zero", "pitchfork", "jet", "kill", "emblem", "slash")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
PATH_TOKEN = re.compile(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?|[\s,]+")
PATH_COMMANDS = set("MLHVCQZ")
SKIN_NAME = re.compile(r"^[A-Za-z0-9_-]*\{plane\}[A-Za-z0-9_-]*$")


class DesignError(Exception):
    pass


def num(lo, hi, whole=False):
    def f(v, key):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or (whole and not isinstance(v, int)):
            raise DesignError(f"{key}: expected {'a whole number' if whole else 'a number'} from {lo} to {hi}, got {v!r}")
        if not lo <= v <= hi:
            raise DesignError(f"{key}: {v} is outside {lo} to {hi}")
    return f


def one_of(*opts):
    def f(v, key):
        if v not in opts:
            raise DesignError(f"{key}: {v!r} is not one of {', '.join(map(str, opts))}")
    return f


def text(v, key):
    if not isinstance(v, str) or not v.strip():
        raise DesignError(f"{key}: expected text, got {v!r}")
    if any(ord(c) > 127 for c in v):
        raise DesignError(f"{key}: ASCII letters only")


def flag(v, key):
    if not isinstance(v, bool):
        raise DesignError(f"{key}: expected true or false, got {v!r}")


def color(v, key):
    if not isinstance(v, str) or not HEX.match(v):
        raise DesignError(f"{key}: expected a color like \"#9e1b22\", got {v!r}")


def color_or(*words):
    def f(v, key):
        if v in words:
            return
        if not isinstance(v, str) or not HEX.match(v):
            raise DesignError(f"{key}: expected a color like \"#9e1b22\" or {' or '.join(repr(w) for w in words)}, got {v!r}")
    return f


def art_ref(v, key):
    if not isinstance(v, str) or not re.match(r"^[A-Za-z0-9_.-]+\.svg#[A-Za-z][A-Za-z0-9_-]*$", v):
        raise DesignError(f"{key}: expected \"<file>.svg#<id>\", got {v!r}")


def wing_art(v, key):
    if v in WING_BUILTINS:
        return
    if not isinstance(v, str) or "#" not in v:
        raise DesignError(f"{key}: expected a built-in ({', '.join(WING_BUILTINS)}) or \"<file>.svg#<id>\", got {v!r}")
    art_ref(v, key)


def lettering_text(v, key):
    if isinstance(v, str):
        text(v, key)
        return
    if not isinstance(v, list) or not 1 <= len(v) <= 2:
        raise DesignError(f"{key}: expected text or a list of one or two lines, got {v!r}")
    for i, line in enumerate(v):
        text(line, f"{key}[{i}]")


def surfaces(v, key):
    if not isinstance(v, list) or not v or len(set(v)) != len(v):
        raise DesignError(f"{key}: expected a list of {', '.join(SURFACES)} without repeats, got {v!r}")
    for s in v:
        if s not in SURFACES:
            raise DesignError(f"{key}: {s!r} is not one of {', '.join(SURFACES)}")
    if "wings" not in v:
        raise DesignError(f"{key}: must include \"wings\"")


WING_KEYS = {
    "art": wing_art,
    "color": color,
    "finish": one_of(*FINISHES),
    "fill": one_of("solid", "ghost"),
    "line_color": color_or("off"),
    "line_width": num(0, 8),
    "surfaces": surfaces,
}

STORE_TYPES = ("missile", "bomb", "rocket", "drop_tank", "countermeasure_pod", "gun_pod", "targeting_pod", "pylon", "launcher")
NOSE_LENGTH = 0.14

STORE_LOOK = {
    "color": color_or("base"),
    "finish": one_of(*FINISHES),
    "nose_color": color_or("off"),
    "nose_finish": one_of(*FINISHES),
    "nose_length": num(0.05, 0.5),
}

SLOTS = {
    "base": {
        "color": color,
        "finish": one_of(*FINISHES),
        "panel_lines": one_of(*PANEL_LINES),
        "weathering": num(0, 1),
    },
    "fin": {
        "art": art_ref,
        "color": color,
        "finish": one_of(*FINISHES),
        "style": one_of("fill", "outline", "both"),
        "size": num(0.5, 2.2),
        "frame": one_of(*FRAMES),
        "frame_color": color,
        "frame_width": num(0, 9),
        "field": color_or("base"),
        "faces": one_of("both", "left", "right"),
    },
    "side": {
        "lettering": {
            "text": lettering_text,
            "font": one_of(*FONTS),
            "size": num(0.6, 2.2),
            "color": color,
            "finish": one_of(*FINISHES),
            "slashed_zero": flag,
        },
        "kill_marks": {
            "art": art_ref,
            "count": num(0, 30, whole=True),
        },
    },
    "wing_top": WING_KEYS,
    "wing_underside": WING_KEYS,
    "leading_edges": {
        "color": color,
        "style": one_of("solid", "labyrinth"),
    },
    "wing_tips": color_or("off"),
    "tailplane_tips": color_or("off"),
    "nose_cone": color_or("off"),
    "pitot": color_or("off"),
    "exhaust_nozzle": color_or("off"),
    "motto": {
        "text": text,
        "place": one_of("wings", "fin", "side", "wings_fin"),
        "font": one_of(*FONTS),
        "size": num(0.5, 1.6),
        "color": color,
        "finish": one_of(*FINISHES),
        "cut": flag,
    },
    "stencils": {
        "set": one_of("few", "full"),
        "color": color_or("grey"),
    },
    "stores": {t: STORE_LOOK for t in ("default",) + STORE_TYPES},
}

TOP = {
    "name": text,
    "version": num(1, 10 ** 6, whole=True),
    "skin_name": None,
}

REQUIRED = {
    "base": ("color", "finish"),
    "fin": ("art", "color"),
    "side.lettering": ("text", "color"),
    "side.kill_marks": ("art", "count"),
    "wing_top": ("art",),
    "leading_edges": ("color",),
    "motto": ("text", "color"),
    "stencils": ("set",),
    "stores": (),
    **{f"stores.{t}": ("color",) for t in ("default",) + STORE_TYPES},
}


def design_dir(name):
    p = Path(name)
    if p.suffix == ".json":
        return p.resolve().parent
    if p.is_dir():
        return p.resolve()
    return DESIGNS / name


def check_keys(obj, spec, key, folder, arts):
    if not isinstance(obj, dict):
        raise DesignError(f"{key}: expected an object of keys, or \"off\"")
    for k, v in obj.items():
        full = f"{key}.{k}"
        if k not in spec:
            raise DesignError(f"unknown key {full!r} (allowed: {', '.join(spec)})")
        if isinstance(spec[k], dict):
            if v == "off":
                continue
            check_keys(v, spec[k], full, folder, arts)
        else:
            spec[k](v, full)
            if spec[k] in (art_ref, wing_art) and v not in WING_BUILTINS:
                arts.append((full, v))
    for req in REQUIRED.get(key, ()):
        if req not in obj:
            raise DesignError(f"{key}.{req}: missing")


def path_problem(d):
    pos = 0
    while pos < len(d):
        m = PATH_TOKEN.match(d, pos)
        if not m:
            return f"cannot read {d[pos:pos + 12]!r}"
        tok = m.group(0)
        if tok.isalpha() and tok not in PATH_COMMANDS:
            return f"unsupported path command {tok!r} (use absolute M L H V C Q Z only)"
        pos = m.end()
    return None


def svg_ids(path):
    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        raise DesignError(f"{path.name}: not a readable SVG ({e})")
    ids = {}
    for el in tree.iter():
        tag = el.tag.split("}")[-1]
        if tag == "path":
            bad = path_problem(el.get("d", ""))
            if bad:
                where = el.get("id") or next((p.get("id") for p in tree.iter() if el in list(p)), None) or "a path"
                raise DesignError(f"{path.name}#{where}: {bad}")
        if el.get("id"):
            ids[el.get("id")] = tag
    return ids


def check_art(folder, arts):
    files = {}
    for svg in sorted(folder.glob("*.svg")):
        files[svg.name] = svg_ids(svg)
    for key, ref in arts:
        fname, eid = ref.split("#", 1)
        if fname not in files:
            raise DesignError(f"{key}: art file {fname!r} not found in {folder.name}/")
        if eid not in files[fname]:
            raise DesignError(f"{key}: {fname} has no element with id {eid!r}")
        if files[fname][eid] not in ("g", "path"):
            raise DesignError(f"{key}: {fname}#{eid} must be a <g> or a <path>")
        if eid in RESERVED_IDS:
            raise DesignError(f"{key}: the id {eid!r} is reserved by the tools; rename it")
    seen = {eid: "the built-in " + BUILTIN_SVG.name for eid in svg_ids(BUILTIN_SVG)}
    for fname, ids in files.items():
        for eid in ids:
            if eid in seen and eid != "preview":
                raise DesignError(f"{fname}: id {eid!r} is also used in {seen[eid]}")
            seen[eid] = fname


def check(d):
    folder = d["_folder"]
    for k in d:
        if k.startswith("_"):
            continue
        if k not in SLOTS and k not in TOP:
            raise DesignError(f"unknown slot {k!r} (allowed: {', '.join(list(TOP) + list(SLOTS))})")
    for k in TOP:
        if k not in d:
            raise DesignError(f"{k}: missing")
    TOP["name"](d["name"], "name")
    TOP["version"](d["version"], "version")
    if not isinstance(d["skin_name"], str) or not SKIN_NAME.match(d["skin_name"]):
        raise DesignError(f"skin_name: expected letters, digits, - and _ with {{plane}} in it, got {d['skin_name']!r}")
    if d["skin_name"].lower().startswith("template_"):
        raise DesignError("skin_name: must not start with template_")
    if "base" not in d:
        raise DesignError("base: missing")
    arts = []
    for k, spec in SLOTS.items():
        if k not in d or d[k] == "off":
            continue
        if callable(spec):
            spec(d[k], k)
        else:
            check_keys(d[k], spec, k, folder, arts)
    if d.get("base") == "off":
        raise DesignError("base: cannot be off")
    side = d.get("side")
    if isinstance(side, dict) and side.get("kill_marks", "off") != "off" and side.get("lettering", "off") == "off":
        raise DesignError("side.kill_marks: needs side.lettering (the marks take its color and sit above it)")
    top, under = d.get("wing_top", "off"), d.get("wing_underside", "off")
    if top != "off" and top.get("fill", "solid") == "solid" and "color" not in top:
        raise DesignError("wing_top.color: missing (needed when fill is solid)")
    if under != "off":
        if top == "off":
            raise DesignError("wing_underside: needs wing_top (the tools draw the same art on both)")
        for k, v in under.items():
            if k == "fill":
                if v != top.get("fill", "solid") and v != "ghost":
                    raise DesignError("wing_underside.fill: must match wing_top.fill or be \"ghost\"")
            elif v != top.get(k, wing_default(k)):
                raise DesignError(f"wing_underside.{k}: must match wing_top.{k} (the tools draw the same art on both)")
    so = d.get("stores", "off")
    if so != "off":
        for t, look in so.items():
            if look != "off" and "nose_length" in look and look.get("nose_color", "off") == "off":
                raise DesignError(f"stores.{t}.nose_length: needs stores.{t}.nose_color")
    check_art(folder, arts)
    if not (folder / "DECISIONS.md").exists():
        raise DesignError(f"DECISIONS.md: missing in {folder.name}/")


def wing_default(k):
    return {"finish": "satin", "fill": "solid", "line_color": "off", "line_width": 1, "surfaces": ["wings"]}.get(k)


def load(name):
    folder = design_dir(name)
    path = folder / "design.json"
    if not path.exists():
        raise DesignError(f"no design file {path}")
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise DesignError(f"{path.name}: not valid JSON ({e})")
    if not isinstance(d, dict):
        raise DesignError(f"{path.name}: expected an object of slots")
    d["_folder"] = folder
    check(d)
    return d


def art(d):
    out = {}
    for svg in [BUILTIN_SVG] + sorted(d["_folder"].glob("*.svg")):
        out[svg.stem if svg != BUILTIN_SVG else "_builtin"] = svg.read_text(encoding="utf-8").replace(' xmlns="http://www.w3.org/2000/svg"', "")
    return out


def paint(c, fin):
    return f"{c}:{fin}"


def selections(d):
    S = {
        "base.color": "custom", "base.custom": "#101012", "base.finish": "gloss", "base.texture": "none", "base.texture_look": "gloss",
        "base.texture_scale": 1.6, "base.texture_strength": 0.3, "base.fade": "none", "base.fade_color": "oxblood", "base.fade_custom": "#c83241",
        "base.fade_strength": 0.2, "base.panel_lines": "current", "base.weathering": 0,
        "palette.main": "devil", "palette.main_custom": "#9e1b22", "palette.main_finish": "satin", "palette.accent": "blood",
        "palette.accent_custom": "#5e0d12", "palette.accent_finish": "candy", "palette.trim": "main", "palette.trim_custom": "#9e1b22",
        "palette.trim_finish": "inherit",
        "emblem.design": "", "emblem.frame": "none", "emblem.zero": "none", "emblem.style": "fill", "emblem.color": "white",
        "emblem.field": "black", "emblem.outline_color": "white", "emblem.outline": 0, "emblem.finish": "inherit",
        "shape.style": "none", "shape.art": "", "shape.anatomy": "real", "shape.bones": "quiet", "shape.head": "wedge", "shape.horns": "curled",
        "shape.tail_end": "trident",
        "coverage.span": "full", "coverage.body": "none", "coverage.fin_tail": "off", "coverage.canards": "off", "coverage.tailplanes": "off",
        "coverage.underside": "none", "coverage.sides": "none",
        "pose.pose": "fitted",
        "fill.fill": "solid", "fill.color": "white", "fill.color2": "accent", "fill.finish": "inherit", "fill.edge": "none", "fill.edge_width": 1,
        "fill.eye": "none",
        "fin.emblem": "none", "fin.size": 1, "fin.position": "fit", "fin.faces": "both", "fin.tip": "none", "fin.tip_height": 0.3, "fin.band": "none",
        "fin.number": "none", "fin.number_text": "00", "fin.number_color": "white",
        "pilot.wording": "custom", "pilot.custom_text": "", "pilot.lettering": "pilot", "pilot.slashed": "no", "pilot.font": "Bahnschrift",
        "pilot.size": 1, "pilot.color": "white", "pilot.finish": "inherit", "pilot.kills": 0, "pilot.kill_style": "star", "pilot.position": "canopy",
        "tips.wing": "off", "tips.wing_color": "white", "tips.wing_width": 1, "tips.wing_pattern": "solid",
        "tips.tail": "off", "tips.tail_color": "white", "tips.tail_width": 1, "tips.tail_pattern": "solid",
        "tips.nose": "off", "tips.nose_color": "white", "tips.nose_width": 1, "tips.nose_pattern": "solid",
        "tips.pitot": "off", "tips.pitot_color": "white", "tips.nozzle": "off", "tips.nozzle_color": "white",
        "extras.cheatline": "none", "extras.cheatline_style": "tapered", "extras.antiglare": "none", "extras.le_stripe": "none",
        "extras.le_style": "solid", "extras.intake": "none", "extras.stencils": "none", "extras.stencil_color": "grey",
        "extras.motto": "none", "extras.motto_text": "", "extras.motto_place": "wings", "extras.motto_font": "Castellar", "extras.motto_cross": "cut",
        "extras.motto_size": 1, "extras.motto_color": "white",
        "stores.style": "plain", "stores.color": "white", "stores.body": "black",
        "scope.planes": "all", "scope.first": "gripen", "scope.mode": "second", "scope.name": d["skin_name"],
    }
    b = d["base"]
    S["base.custom"] = b["color"]
    S["base.finish"] = b["finish"]
    S["base.panel_lines"] = PANEL_LINES[b.get("panel_lines", "light")]
    S["base.weathering"] = b.get("weathering", 0)

    f = d.get("fin", "off")
    if f != "off":
        fin = f.get("finish", "satin")
        S["fin.emblem"] = "emblem"
        S["emblem.design"] = f["art"].split("#", 1)[1]
        S["emblem.color"] = paint(f["color"], fin)
        S["emblem.finish"] = fin
        S["emblem.style"] = f.get("style", "fill")
        S["emblem.frame"] = FRAMES[f.get("frame", "none")]
        S["emblem.outline_color"] = paint(f.get("frame_color", f["color"]), fin)
        S["emblem.outline"] = f.get("frame_width", 2.5)
        field = f.get("field", "base")
        S["emblem.field"] = "black" if field == "base" else paint(field, fin)
        S["fin.size"] = f.get("size", 1)
        S["fin.faces"] = f.get("faces", "both")

    side = d.get("side", "off")
    lt = side.get("lettering", "off") if side != "off" else "off"
    if lt != "off":
        lines = lt["text"] if isinstance(lt["text"], list) else [lt["text"]]
        S["pilot.custom_text"] = "\n".join(lines)
        S["pilot.font"] = lt.get("font", "Bahnschrift")
        S["pilot.size"] = lt.get("size", 1)
        S["pilot.color"] = paint(lt["color"], lt.get("finish", "satin"))
        S["pilot.slashed"] = "yes" if lt.get("slashed_zero", False) else "no"
        km = side.get("kill_marks", "off")
        if km != "off":
            S["pilot.kills"] = km["count"]
            S["pilot.kill_style"] = km["art"].split("#", 1)[1]

    top = d.get("wing_top", "off")
    if top != "off":
        a = top["art"]
        if a in WING_BUILTINS:
            S["shape.style"] = a
        else:
            S["shape.style"] = "svg"
            S["shape.art"] = a.split("#", 1)[1]
        S["fill.fill"] = top.get("fill", "solid")
        S["fill.color"] = paint(top.get("color", b["color"]), top.get("finish", "satin"))
        S["fill.finish"] = top.get("finish", "satin")
        lc = top.get("line_color", "off")
        S["fill.edge"] = "none" if lc == "off" else paint(lc, "satin")
        S["fill.edge_width"] = top.get("line_width", 1)
        surf = top.get("surfaces", ["wings"])
        S["coverage.canards"] = "on" if "canards" in surf else "off"
        S["coverage.tailplanes"] = "on" if "tailplanes" in surf else "off"
        under = d.get("wing_underside", "off")
        if under != "off":
            S["coverage.underside"] = "ghost" if under.get("fill", top.get("fill", "solid")) == "ghost" else "same"

    le = d.get("leading_edges", "off")
    if le != "off":
        S["extras.le_stripe"] = paint(le["color"], "satin")
        S["extras.le_style"] = le.get("style", "solid")

    for slot, key in (("wing_tips", "wing"), ("tailplane_tips", "tail"), ("nose_cone", "nose"), ("pitot", "pitot"), ("exhaust_nozzle", "nozzle")):
        v = d.get(slot, "off")
        if v != "off":
            S[f"tips.{key}"] = "on"
            S[f"tips.{key}_color"] = paint(v, "satin")

    m = d.get("motto", "off")
    if m != "off":
        S["extras.motto"] = "custom"
        S["extras.motto_text"] = m["text"]
        S["extras.motto_place"] = m.get("place", "wings")
        S["extras.motto_font"] = m.get("font", "Castellar")
        S["extras.motto_size"] = m.get("size", 1)
        S["extras.motto_color"] = paint(m["color"], m.get("finish", "satin"))
        S["extras.motto_cross"] = "cut" if m.get("cut", True) else "over"

    st = d.get("stencils", "off")
    if st != "off":
        S["extras.stencils"] = st["set"]
        c = st.get("color", "grey")
        S["extras.stencil_color"] = "grey" if c == "grey" else paint(c, "satin")

    so = d.get("stores", "off")
    if so != "off" and so.get("default", "off") != "off":
        dl = so["default"]
        c = dl.get("color", "base")
        if c != "base" or "finish" in dl:
            S["stores.body"] = paint(b["color"] if c == "base" else c, dl.get("finish", b["finish"]))
        nc = dl.get("nose_color", "off")
        if nc != "off":
            S["stores.style"] = "noses"
            S["stores.color"] = paint(nc, dl.get("nose_finish", "satin"))
    return S


def store_look(d, kind):
    b = d["base"]
    so = d.get("stores", "off")
    look = "off"
    if so != "off":
        look = so.get(kind, "off") if kind in so else so.get("default", "off")
    if look == "off":
        look = {"color": "base"}
    c = look.get("color", "base")
    nc = look.get("nose_color", "off")
    return {
        "color": b["color"] if c == "base" else c,
        "base_color": c == "base" and "finish" not in look,
        "finish": look.get("finish", b["finish"]),
        "nose_color": None if nc == "off" else nc,
        "nose_finish": look.get("nose_finish", "satin"),
        "nose_length": look.get("nose_length", NOSE_LENGTH),
    }
