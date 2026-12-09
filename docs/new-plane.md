# Add a plane

How to add a plane to the kit, step by step. The [README](../README.md) worked example does the same for
the MiG-21 Bison, whose plane file is already in the repo. Plane names below are written `<plane>`: the
template name after `template_`, for example `mig-21_bison`.

All commands run from the repo folder in Git Bash, with the game folder set:

```sh
WT="C:/Program Files (x86)/Steam/steamapps/common/War Thunder"
```

Coordinates are model meters: X toward the nose, Y across, Z up. Boxes are `min` and `max`
corners as [X, Y, Z]; spots are [X, Z] on the side of the plane.

## 1. Template

Make the template in game (README section 3), then copy it. Never write in the game's template folder.

```sh
mkdir -p templates/<plane>
cp "$WT/UserSkins/template_<plane>/"* templates/<plane>/
```

Open `templates/<plane>/<plane>.blk` in a text editor. It has two `replace_tex` lines, for example:

```
replace_tex{ from:t="mig_21_bison_c*" to:t="mig_21_bison.tga" }
replace_tex{ from:t="mig_21_bison_n*" to:t="mig_21_bison_n.tga" }
```

- The color line's `from` name without `_c*` is the **prefix** (`mig_21_bison`).
- If the normal line's name is not `<prefix>_n`, note it: it is the **normal** key (Gripen C:
  `saab_jas39c_n`).
- Note the size of the template's color `.tga` (Windows shows it in the file's Properties, Details). If it is
  small (64 x 64 on the Gripen C), set `"size": [4096, 4096]`.

## 2. Mesh

The plane models are in packs in `$WT/content/base/res/aircrafts/`. List the models in a pack:

```sh
tools/wt-unpack/bin/wt-unpack.exe grp "$WT/content/base/res/aircrafts/ussr_mig_21.grp"
```

The model name is the one without a `_char`, `_skeleton`, `_anim` or `_animtree` ending. Many planes are in
`air.grp`; others in a pack named for their family. Then extract it (about a minute):

```sh
tools/wt-unpack/bin/wt-unpack.exe model "$WT/content/base/res/aircrafts/ussr_mig_21.grp" mig_21_bison --game "$WT" -o models/mig_21_bison
```

This writes `models/<model>/<model>.gltf` and every texture the model uses as PNG, the stock paint included
(`<prefix>_c.png`). Check that `<prefix>_c.png` is there: if not, you have the wrong model.

## 3. Plane file

Write `planes/<plane>.json` with the keys you know so far. Start from
[mig-21_bison.json](../planes/mig-21_bison.json):

```json
{
  "model": "mig_21_bison",
  "prefix": "mig_21_bison",
  "design": "devil-company",
  "fin_badge": {"center": [-4.80, 1.65], "height": 0.5, "max_offset": 0.2},
  "lettering": {"center": [3.6, 0.2], "height": 0.14, "max_offset": 0.7},
  "kill_marks": {"count": 5, "start": [3.9, 0.38], "height": 0.09, "gap": 0.03, "max_offset": 0.7},
  "accents": [],
  "keep": [],
  "parts": []
}
```

| Key | What | How to find it |
|---|---|---|
| `model` | The model folder name in `models/` | Step 2 |
| `prefix` | The texture prefix | Step 1 |
| `normal` | Only when the normal map is not `<prefix>_n` | Step 1 |
| `size` | Only when the template is small: [4096, 4096] | Step 1 |
| `design` | The design folder name in `designs/` | The user's design |
| `fin_badge` | `center` [X, Z] on the fin, `height` (0.5 on a fighter), `max_offset` (0.2) | Middle of the fin side. The kit fits the badge inside the fin outline, so a rough spot is enough |
| `lettering` | `center` [X, Z] under the canopy, `height` 0.14, `max_offset` 0.7 | Start 0.9 m forward of the canopy's rear edge and 0.25 m below the canopy sill. Then check the preview's left and right views. If a probe, fairing or strake sits there on either side, move the whole group below it, at the same height on both sides |
| `kill_marks` | `start` [X, Z], `count`, `height` 0.09, `gap` 0.03, `max_offset` 0.7 | 0.3 m forward and 0.18 m up from the lettering |
| `accents` | Boxes whose `what` text holds `nose cone` or `pitot` | The radome seam on the stock texture (step 7), and the pitot boom at its real height. Add `"whole": true` to paint only parts fully inside the box |
| `keep` | Boxes of parts left unpainted: tyres, and the exhaust nozzle petals (a `what` holding "nozzle" gets the design's nozzle color) | Box the tyres only, not the whole gear. A box keeps only mesh parts that lie fully inside it, so list the parts with their bounds (see "Find a part's box" below). Gear stowed in the mesh still needs its tyres boxed: in game it comes down |
| `parts` | Every store, pylon, launcher, pod and inner-structure texture | Step 4 |
| `wingtips`, `emblems` | Optional. Tip boxes and an emblem box for the picker's fit data | Leave out unless a design needs them |

**Find a part's box.** The stock paint render (step 7) shows where things are, but not in meters. For exact
boxes, list the mesh parts that use the color texture with their bounds, in a scratch script outside the repo:
`livery.load_mesh(Path("models/<model>/<model>.gltf"), "<prefix>_c")` returns the triangles `P` (X, Y, Z) and
the part id of each triangle; print each part's min and max. Tyres are the round parts (the same size in two
axes), nozzle petals the small dark parts at the tail.

Get the mesh's size and wing edge:

```sh
python scripts/fit.py <plane>
```

It prints the mesh's X, Y and Z range, the flat spine width along X, and the wing leading edge by Y
station, and writes a top view to `out/fit/<plane>_top.png` (nose to the right, dark is flat top). Use the
X range with the stock paint render (step 7) to find the nose, canopy and fin.

## 4. Stores

```sh
python scripts/stores.py <plane>
```

It reads the plane's loadouts from the game, pulls every store model it needs into `models/`, and writes
`parts` with a `type` on each (missile, bomb, rocket, drop_tank, countermeasure_pod, gun_pod,
targeting_pod, pylon, launcher). Add `--dry-run` to print without writing. About a minute or two.

Then add by hand:

- inner-structure textures (`models/<model>/` PNGs with `inside` in the name, such as
  `saab_jas39a_inside_c.png`): `{"name": "saab_jas39a_inside", "model": "saab_jas39c"}`. Without them stock
  grey shows at control-surface gaps;
- `"store": false` on a sensor pod with glass windows (a red nose looks wrong on it);
- `"tex": "<name>_a"` on a part whose texture does not end in `_c` (F-5E FCU:
  `{"name": "f_5a_inside", "model": "f_5e_fcu_thailand", "tex": "f_5a_inside_a"}`).

`stores.py` may print `could not classify (kept without a type, painted as plain base)`. The part stays in
`parts` and gets the base paint, like a pylon. Add a `type` only if the design paints that kind differently.

## 5. Preview

```sh
python scripts/preview.py <plane> --shots
```

Read `out/preview/<design>-<plane>/sheet.png`, then each view on its own in the same folder (`left.png`,
`right.png`, `fin.png`, ...): on the sheet a view is only about 530 pixels wide, too small to see a marking
touch a probe or a seam. Check every marking: on the plane, off glass, not cut by a
seam, reading the right way on both sides. Move a spot in the plane file and run it again. It takes a few
seconds.

Plane file keys place things; they never change the look. If the look itself looks wrong on this plane,
that is a shared change: see the rules in [SKILL.md](../SKILL.md).

## 6. Build

When the user approves the preview:

```sh
python scripts/build.py <plane>
```

It builds the skin in `out/skins/<skin name>/`, keeps the paint layers in `out/design/<plane>/`, renders
the plane with Blender and writes `out/renders/<plane>/contact_sheet.png`. About 2 minutes plus 2 to
render. Options: `--design <design>` builds another design, `--no-render` skips Blender, `--out` and
`--renders` pick other folders. The same inputs give the same file hashes, so a rebuild proves nothing was
edited by hand.

Check the contact sheet and one store render (step 7) before installing:

- top and bottom: wing art on each wing, inside the outline; no paint on the fuselage unless the design has
  it; nose cone, pitot and nozzle as the design says;
- left and right: the lettering and kill marks reading the right way on both sides, nothing on top of them,
  no stock numbers or roundels;
- fin: the badge inside the fin outline, the same on both sides;
- stores: the store look (store render); pylons and pods as the design says; glass and tyres unpainted.

Install when the user says so:

```sh
python scripts/build.py <plane> --install
```

Commit `planes/<plane>.json` and `planes/built.json`, and add the plane to "Planes built" in
[lessons.md](lessons.md).

## 7. Proof renders

These help find numbers and check a new plane. Blender runs with `-b`, so no window opens. Put
`--python-exit-code 1` before `-P` (short for `--python`), or Blender exits 0 when the script fails.

```sh
BLENDER="C:/Program Files/Blender Foundation/Blender 5.0/blender.exe"
```

**UV grid**: labels that read backwards show mirrored UVs (see below).

```sh
python scripts/uvgrid.py out/uvgrid.tga
"$BLENDER" -b --python-exit-code 1 -P scripts/render.py -- --mesh models/<model>/<model>.gltf --color out/uvgrid.tga --prefix <prefix> --out out/proof/uvgrid
```

**Stock paint**: shows the radome seam, the canopy and the panel layout.

```sh
"$BLENDER" -b --python-exit-code 1 -P scripts/render.py -- --mesh models/<model>/<model>.gltf --color models/<model>/<prefix>_c.png --out out/proof/game_stock
```

**Check a store**: the contact sheet shows only the plane. Render a missile or tank with the skin:

```sh
"$BLENDER" -b --python-exit-code 1 -P scripts/render.py -- --mesh models/<store>/<store>.gltf --skin out/skins/<skin name> --out out/proof/<store> --close
```

`render.py` options: `--sheet` adds `contact_sheet.png`; `--close` adds close-ups (fin, nose, wing, rear;
placed for the Bison, so check them on other planes); `--width`, `--height`, `--samples` set the size and
quality.

## Advice by plane shape

**Delta wing** (MiG-21, Gripen). The wing outline is measured from the mesh, so a dogtooth or a fence leaves
jags. The kit smooths them; do not trim the outline by hand. The flap or elevon hinge line sits close to
the trailing edge, and the wing motto goes ahead of it on its own.

**Canards** (Gripen). The design's `surfaces` list decides whether canards take the wing art (Devil Company:
yes). The plane file needs nothing for it. On a plane with canards and no tailplanes, `tailplane_tips`
paints the canard tips.

**Twin fins** (Su-30MKK). The fin art goes on the outer face of each fin, drawn as seen from its own
side, at the same height on both. The inner faces cannot be reached. Set `fin_badge` on one fin, with `y` the
fin's distance from the centerline; check both in the preview.

**Wingtip launch rails** (Gripen). The rail sits at the tip and has its own texture, typed `launcher`
by `stores.py`. Do not trim the wing outline at the rail: the art then stops well short of the tip, and the
user rejected that on the Gripen. Keep any tip box off the rail and check the build log for parts caught in
a box.

**Small templates** (Gripen C, Su-30MKK: 64 x 64). The template is a blurred dump, not a size to build at.
Set `"size": [4096, 4096]`. The kit builds from the game's own textures and never smaller than the game's
`<prefix>_c`.

**Mirrored UVs** (every plane so far). Parts of a plane share one piece of texture for both sides: on the
Bison the nose sides ahead of X 4.75 and pieces of the spine. Lettering there reads backwards on one side.
The build stops when more than 2% of a side marking's texels are shared; then move `lettering` and
`kill_marks`, usually aft, under the canopy. Render the UV grid first to see where they are.

More traps: [lessons.md](lessons.md).
