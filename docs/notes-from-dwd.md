# Notes from DWD

Everything the DWD repo (`warthunder/README.md`, `liveries/dragon-crew/MODEL.md`,
`liveries/dragon-crew/DEVIL-COMPANY.md` and the `dragon-crew-skin` agent skill, at DWD commit `dfbdc9e`)
says that applies to the Devil Company path, with paths changed to this repo. A later step turns this into
the real guide. The Dragon Crew design and its rules stay in DWD.

## Layout

| Path | What |
|---|---|
| `scripts/build.py` | Builds one plane: skin, proof contact sheet, optional install; records it in `planes/built.json` |
| `scripts/status.py` | Shows each plane's built design version against the design's current version |
| `scripts/design.py` | The build code `build.py` runs (picker design projected onto the game texture); `--check` checks a design file |
| `scripts/picker.py`, `scripts/picker.html` | Builds the design picker: one offline HTML file with a 3D preview of the planes |
| `scripts/preview.py` | Builds the fast one-plane preview of a design file, with optional screenshots and a legend of the plane's store types |
| `scripts/stores.py` | Finds a plane's stores, pods, pylons and launchers in the game files, extracts their meshes and writes the plane file's `parts` with a type on each |
| `scripts/render.py` | Blender script: mesh + skin textures in, PNG renders out |
| `scripts/uvgrid.py` | Writes a numbered, colored UV test grid to use as a skin texture |
| `scripts/fit.py` | Prints a plane's flat spine width and wing leading edge and draws an emblem on its top view |
| `scripts/livery.py` | Mesh, texture and install helpers that `design.py` and `picker.py` import |
| `designs/devil-company/` | The locked Devil Company design `design.json`, its decisions log `DECISIONS.md` and its art `devil.svg` (format: [design-file.md](design-file.md)) |
| `planes/<plane>.json` | Per-plane placement file |
| `planes/built.json` | One entry per plane and design: the design version it was built from, the date and the color TGA sha256 |
| `tools/wt-unpack/bin/` | The extractor, installed by cargo (not committed) |
| `models/<model>/` | Extracted glTF with UVs and the game's own textures as PNG (not committed) |
| `templates/<plane>/` | Copy of the game's template from `UserSkins` (not committed) |
| `out/` | Skins, renders, picker and preview HTML (not committed) |

`models/`, `templates/`, `out/` and `tools/` hold Gaijin assets, a downloaded tool or build output and are
in `.gitignore`. Never commit them. Text files are ASCII only (`python check.py`).

`<plane>` is the template name the game uses, from `UserSkins/template_<plane>`. The plane file name must
match it.

## Needs

- War Thunder installed: `C:\Program Files (x86)\Steam\steamapps\common\War Thunder`. The tools only read
  it. Never write inside it, except under `UserSkins`, and never touch `UserSkins/template_*`.
- Blender 5.0: `C:\Program Files\Blender Foundation\Blender 5.0\blender.exe`. Always run it with `-b`.
- Chrome or Edge (used headless by `design.py`, no window).
- Rust (`cargo`) to build the extractor.
- Python 3 with numpy, scipy, Pillow, pyfqmr and `websocket-client`.
- Never launch the game. Never run two builds at once.

All commands run from the repo root in Git Bash. In PowerShell, put `& ` in front of a quoted program path
and use a backtick instead of `\` at the end of a line.

## One-time setup: build the extractor

```sh
cargo install --git https://github.com/patodois/wt-unpack --rev e2ef494 --locked --root tools/wt-unpack wt-unpack
```

About a minute; puts only `wt-unpack.exe` under `tools/wt-unpack/bin/`. Tested at commit `e2ef494`
(v0.5.1). Do not clone the source into this repo: `check.py` scans ignored folders too and fails on
non-ASCII text in the wt-unpack sources.

Which extractor: `wt-unpack` (https://github.com/patodois/wt-unpack) was the first candidate. It built
cleanly, read the pack in place, exported glTF with correct UVs and wrote the game's textures as PNG, so
the other candidates (wt-asset-explorer, Dagor-Asset-Explorer, grp-blender-toolkit) were not tried.

## Get a plane's files

1. Template: the operator opens the plane in game, Customization, and makes a user skin template. The game
   writes `UserSkins/template_<plane>/`. Copy it and leave the original alone:
   ```sh
   mkdir -p templates/<plane>
   cp "C:/Program Files (x86)/Steam/steamapps/common/War Thunder/UserSkins/template_<plane>/"* templates/<plane>/
   ```
2. Mesh: the packs are `content/base/res/aircrafts/*.grp`. `wt-unpack grp <pack.grp>` lists the models;
   the model name is the one without a `_char`, `_skeleton`, `_anim` or `_animtree` suffix.
   ```sh
   WT="C:/Program Files (x86)/Steam/steamapps/common/War Thunder"
   tools/wt-unpack/bin/wt-unpack.exe model "$WT/content/base/res/aircrafts/ussr_mig_21.grp" mig_21_bison --game "$WT" -o models/mig_21_bison
   ```
   About a minute. Writes `models/mig_21_bison/mig_21_bison.gltf` (LOD 0, one UV set) and its `.bin`, plus
   every texture the model uses as PNG, the stock skin included (`mig_21_bison_c.png`).
3. Texture prefix: in the template's `.blk`, `replace_tex{ from:t="<prefix>_c*" }`. The normal map's name
   can differ from the prefix when the game shares it between versions (F-5E FCU: color
   `f_5e_fcu_thailand_c*`, normal `f_5e_aidc_n*`); then set `normal` in the plane file.
4. Stores: `python scripts/stores.py <plane>` does this step and writes `parts` with a type on each (see
   [design-file.md](design-file.md)). By hand: weapons are separate models. `gamedata/flightmodels/<plane>.blk` in `aces.vromfs.bin` lists the
   weapon blks, and each weapon blk names its `mesh`. Containers name further weapon blks; follow those too.
   Extract each mesh from `content/base/res/aces.grp`:
   ```sh
   tools/wt-unpack/bin/wt-unpack.exe cat "$WT/aces.vromfs.bin:gamedata/weapons/rocketguns/su_r_73e.blk"
   tools/wt-unpack/bin/wt-unpack.exe model "$WT/content/base/res/aces.grp" su_r_73 --game "$WT" -o models/su_r_73
   ```
   Some stores are not in `aces.grp`: if `model` says not found, look in `content/base/res/aircrafts/air.grp`.
5. LOD 0 holds every pylon and launcher at once. The PNG names in `models/<model>/` list the plane's other
   textures, for `parts`.
6. `render.py` assumes the nose points to +X and the top to +Z after import. wt-unpack exports every
   vehicle that way. Model meters: X to the nose, Y across, Z up; the `right` render looks at +Y.

Gripen C (South Africa): template `template_saab_jas39c_south_africa` (64x64), model `saab_jas39c` in
`aircrafts/air.grp`, normal `saab_jas39c_n`. 23 store models, all in `aces.grp` except `alkan_tsc` and
`us_bru61` in `aircrafts/air.grp`.

MiG-21 Bison: template `template_mig-21_bison` (4096), model `mig_21_bison` in `aircrafts/ussr_mig_21.grp`.
Stores `su_490l_drop_tank`, `su_r_73`, `su_r_27r_missile`, `su_r_27t_missile`, `su_r_77_missile`,
`su_s_24_rocket`, all in `aces.grp`.

## Devil Company skin: the look (set in stone 2026-12-08)

The operator signed off the final look on 2026-12-08 ("THATS THE STUFF ... set in stone") on the Gripen C
and the MiG-21 Bison. Every plane gets exactly this. Nothing here is added, dropped or changed without the
operator saying so, in words, on a ticket.

The colors of Hadrian Marlowe's Red Company ("Devil Company") from Christopher Ruocchio's Sun Eater
novels. Sources of truth, in order:

1. This look table and the rules below.
2. `designs/devil-company/design.json` and its `DECISIONS.md` (see [design-file.md](design-file.md)). Until
   ticket #7 this was the picker's own JSON, `devil-company.json`.
3. The shared code that draws it: `scripts/picker.html` (all art and placement), `scripts/picker.py`
   (per-plane mesh data, including the flap hinge lines), `scripts/design.py` (projects the picker layers
   onto the game texture and writes the skin).

### Settings table

| Item | Setting |
|---|---|
| Skin name | `O0PS-Devil-Company-<plane>` (letter O, then zero) |
| Planes | Every plane with a `UserSkins/template_*` folder. Built and installed: Gripen C, MiG-21 Bison |
| Base | Jet black `#050506`, metallic (roughness 0.3, metalness 1). No texture, no fade, no second shade |
| Panel lines, wear | The game's panel lines lightened a little (+5); weathering 0.12, fine grime only (stock numbers and roundels masked out) |
| Main color | Devil Company red `#9e1b22` |
| Accent | Dark blood red `#5e0d12`, candy (not used by any marking) |
| Wings | Hadrian's seraph wings: feathers in dark black `#0b0b0d`, satin, with lighter red `#dc3a40` outlines and shafts (2.5 cm; design versions 3 and 4, was ghost black with 1 cm `#9e1b22` lines), fitted to each wing outline, on canards too. One clean set of lines: a feather hides the lines under it. Feathers stop behind the leading-edge stripe and short of the wingtip, so the tip is clean black |
| Underside | The same seraph wings underneath, same look as the top |
| Leading edges | A lighter red `#dc3a40` labyrinth (Greek key) stripe along each wing leading edge, top and bottom, on a smoothed edge line, ending before the tip |
| Fin | The devil capering with a raised trident, solid red on black, in a shield with a labyrinth border on the sides and base and an open top, red frame 2.5. Size 1.55, fitted inside each fin outline. No slashed zero, no fin tip, no band, no number |
| By the pilot | "0OPS" (slashed zero) over "DEVIL COMPANY", Castellar, red, size 1.2, under the canopy, both sides, 5 red trident kill marks above. Decals are primary: nothing may sit on top of them |
| Motto | "THE SWORD," on the left wing back, "OUR ORATOR" on the right, Castellar, lighter red `#dc3a40`, size 1.35, cut out of the feathers with a black halo. Both halves the same letter size, mirror images, centered on their wing, and placed ahead of the flap/aileron/elevon hinge line so no letter is ever on a control surface. Shrinks to stay inside the wing; never touches the fuselage, tip, leading edge or a store |
| Nose cone | Red, whole cone, metallic like the body (not flat) |
| Pitot | Red |
| Exhaust nozzle | Red, metallic like the body, the petals in the plane file's `keep` box named "nozzle" |
| Tips | No wingtip and no tailplane bands; tailplanes plain black |
| Stencils | Full set (no step, rescue, danger, fuel, jet intake) in light grey |
| Stores | Missiles, bombs and tanks black with red noses (front 14% of the store model) |
| Sensor pods | Plain black (a pod with glass windows, like the Litening, looks wrong with a red nose) |
| Not painted | Canopy glass, tyres and wheels, glass lights |
| Nothing else | No cheat line, no anti-glare panel, no intake markings, no fuselage side art |

Dropped on the way, do not bring back without the operator: red dragon versions; the plumage pattern over
the whole top, its spine panels and its sword; the sketch-wing changes; the splinter texture and the
anti-glare patch; the slashed-zero shield on the fin; white trim; flat satin red on the cone and nozzle; a
motto slid, shrunk or respaced on one wing only.

Open request (operator, 2026-12-08): in game sunlight the metallic black and the red feathers reflect so
much that the feather detail is hard to see. The operator wants slightly different tones so the detail
separates, keeping the colors. Start with a preview sheet of 3-4 options and let the operator pick before
changing `design.json` or shared code.

### Rules

1. The look is the same on every plane. It is drawn by shared code fitted to each plane's own mesh (wing
   outline, fin outline, hinge lines), never by hand numbers.
2. A plane adds only `planes/<plane>.json`. Per-plane keys place things the mesh cannot tell (lettering
   spot, nose box, keep boxes, parts); they never change the look.
3. Consent: a change to shared code (`picker.html`, `picker.py`, `design.py`) or the design JSON that
   changes how any plane looks is a design change. Ask the operator first, name every plane it changes, and
   show pictures. Once the operator says "all planes", it goes in shared code, not per-plane keys.
4. A plane ticket builds and installs only its own plane. Other planes stay as installed until the operator
   asks.
5. A user skin carries color, smoothness, metalness and normal detail only. Glass and untextured parts
   cannot be painted: move the marking instead.
6. The pilot lettering reads "0OPS" (zero first); the skin name is `O0PS` (letter first).
7. Art is drawn in this repo from the books' description; no published or fan art is copied or traced.
8. Never hand-paint a texture.

## Preview

All review rounds happen in the preview; Blender runs once at the end as proof. One command, a few
seconds (MiG-21 Bison: 2.6 s without `--shots`, under 5 s with):

```sh
python scripts/preview.py <plane> [--design <design>] [--shots]
```

- Writes `out/preview/<design>-<plane>.html`: this plane only, the design from
  `designs/<design>/design.json` (default: the plane file's `design`), the placements from
  `planes/<plane>.json`. It opens by double click: no server, no network. Drag to orbit, wheel to zoom.
- The page shows the design name, its version and the plane name, on the panel and over the 3D view, so
  every screenshot says what it is.
- A notes box per design slot plus a general one. Copy notes gives them as JSON (design, version, plane and
  the non-empty notes); save it as a file and hand the file back instead of writing remarks in chat.
- `--shots` also writes `out/preview/<design>-<plane>/` with `top.png`, `bottom.png`, `left.png`,
  `right.png`, `fin.png` and `rear-three-quarter.png` (800 px wide) and `sheet.png` holding all six
  (at most 1600 px wide), with headless Chrome or Edge as `design.py` uses it. To check your own work, read
  `sheet.png` only: it keeps token use low.
- It never runs the texture build or a render. It is the picker page (`picker.html`, the same paint layers
  `design.py` projects onto the game texture) in preview mode: the controls are hidden and the design
  file's selections drive it, so what it shows is what the build paints.
- Needs `models/` for the plane, like the picker. Never commit the built files.

## Design picker

The picker (every choice as a control) is now only for exploring options the design file cannot express
yet or comparing many choices at once. Review a design with the preview above.

`scripts/picker.html` is the template of an offline design picker: one HTML file with every design choice,
a notes box per group, and a 3D view you can orbit of each plane. The template has no game meshes and is
committed; `picker.py` puts the meshes (decimated), the panel lines, the fit data and the design's SVG art
into one file:

```sh
python scripts/picker.py
```

It writes `out/picker/dragon-crew-picker.html` (`--out <file>` to write elsewhere, `--planes <id> ...` for
fewer planes). It needs `models/` for the planes in its `PLANES` list (MiG-21 Bison and Gripen C). The file
opens by double click: no server, no network. Never commit the built file: it holds game meshes.

The workflow:

1. Build the picker and open it. It starts from the design given with `--design` (default
   `devil-company`) and carries that design's art.
2. Choose, then press Copy selections. The JSON holds every selection, every note and a version number;
   pasting it back with Load restores the same view.
3. Write the chosen values into the design's `design.json` slots by hand, raise its version and add a
   `DECISIONS.md` line. Only with the operator's yes: it changes every plane.

A plane with a plane file takes its placements from it, so adding `planes/<plane>.json` changes that plane
in the built picker.

The picker reads its art by element id from `scripts/builtin.svg` (the fin shield, `shield`) and the
design's own `*.svg`; `devil.svg` carries the devil, devil head, trident and star. Picker options that need the
Dragon Crew art (the dragon emblem, the slashed-zero figure, the `kill` kill-mark style) have no art in this
repo.

## Build a plane (build.py)

```sh
python scripts/build.py <plane>
python scripts/build.py <plane> --install
```

It builds exactly one plane; there is no "all" option, and `template_*` names are refused. The first reads `planes/<plane>.json` (key `design` names the design folder), builds
`out/skins/O0PS-Devil-Company-<plane>/` (the name comes from the design's `skin_name`), renders it with
Blender (`-b -t 4`, `--sheet`) to `out/renders/<plane>/` and writes `contact_sheet.png` there. About 2
minutes to build plus 2 to render. The second also installs to `UserSkins/O0PS-Devil-Company-<plane>`.
On success it records the build in `planes/built.json` (commit it): plane, design, design name, design
version, date and the sha256 of the color TGA. A rebuild replaces that plane's entry for that design.

| Option | Meaning |
|---|---|
| `--design` | Another design: a folder name in `designs/`, or a folder or `design.json` path |
| `--no-render` | Build the skin only |
| `--install` | Also copy the skin to `UserSkins\<name>` (`template_*` names are refused) |
| `--out`, `--renders` | Other parent folders for the skin and the renders |

How: it packs this plane for the picker (`picker.py`), opens `picker.html` in headless Chrome (Chrome or
Edge, `--headless=new`, a throwaway profile, no window), loads the design and has the picker draw four paint
layers (top, bottom, left, right; color plus smoothness/metalness) at one pixel per texture texel. The
layers and `export.json` are kept in `out/design/<plane>/` to look at. The layers are projected onto the
game texture texel by texel as the picker's shader does (facing test per layer, topmost surface only); the
normal TGA carries the design's smoothness and metalness; every part in `parts` gets its own color and
normal TGA, added to the `.blk` with its own `replace_tex`. Picker settings it does not build yet (a base
texture, fades, patterned tips) stop it with a message.

Determinism: the same inputs give the same file hashes. Re-running the build must reproduce the installed
color TGA exactly; that is the proof that nothing was edited by hand.

The contact sheet loads only the plane. Missiles are separate models, so render one to check store noses:

```sh
"C:/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b --python-exit-code 1 --python scripts/render.py -- --mesh models/<store>/<store>.gltf --skin out/skins/O0PS-Devil-Company-<plane> --out <dir> --close
```

In game: the operator opens the plane, Customization, and picks the user skin
`O0PS-Devil-Company-<plane>`.

### Build keys (plane file)

| Key | What |
|---|---|
| `design` | `devil-company` |
| `model`, `prefix` | `models/<model>/<model>.gltf`, and the texture prefix from the template `.blk` |
| `normal` | Optional. The normal map's texture name from the template `.blk` (without `*`), when it is not `<prefix>_n` |
| `size` | Optional [W, H]: build the color and normal TGAs at this size instead of the template's. [4096, 4096] when the template is small. The skin is never built smaller than the game's own `<prefix>_c` texture |
| `fin_badge` | `center` [X, Z], `height` (0.5 m on a fighter), `max_offset`; the picker fits the badge inside the fin outline |
| `lettering`, `kill_marks` | `center` and `start` [X, Z] under the canopy: `fit.side_spot` (canopy rear + 0.9 m, sill - 0.25 m), kill marks +0.3 m X, +0.18 m Z from the lettering. Check no glass or untextured part sits over them |
| `accents` | Boxes (`min`, `max`): one named `nose cone` (the whole radome from its seam) and one named `pitot`. `whole` true paints only parts fully inside the box (needed when the box also holds an intake lip) |
| `keep` | Tyres and nozzle petals, as boxes holding those parts whole. The box whose `what` holds "nozzle" is painted red |
| `parts` | Every store, pylon, launcher, pod and inner texture: a texture name on the plane mesh, or `{name, model, type}`; `model` may be a list of models sharing the texture and defaults to the plane's model; `tex` names a texture not ending in `_c`. `type` picks the look from the design's `stores` slot; `scripts/stores.py` writes it. A part without a type on another model takes the `default` store look. `"store": false` keeps a part plain (racks, sensor pods); `"store": true` gives an untyped part on the plane's own model the `default` store look |
| `emblems`, `wingtips` | Read by `picker.py` for the picker's fit data (`emblems` sets its emblem box, `wingtips` its tip boxes). The Devil Company look draws no dragon and no tips |

### Plane values

Gripen C (South Africa): size [4096, 4096] (template 64x64). Fin badge [-3.95, 1.75] height 0.5; lettering
[5.139, -0.118], kill marks [5.439, 0.062] (moved 0.15 m aft of `side_spot` so "DEVIL COMPANY" clears a glass
light strip at X 5.6 to 5.79, Z -0.26 to -0.21); nose cone from the radome seam X 6.58; pitot X 8.2 to 9.26
at Z -0.45. Wing root 1.116 m, tip 4.316 m; canards 1.116 to 2.296 m. Tyres: main X 0.75 to 1.42, nose X
3.55 to 3.93; nozzle X -5.9 to -5.0. Litening pod plain (`"store": false`).

MiG-21 Bison: template 4096. Fin badge [-4.80, 1.65] height 0.5; lettering [3.6, 0.2], kill marks [3.9,
0.38]; nose cone the intake shock cone (`whole` box X 6.2 to 7.8); pitot X 6.95 to 8.6, Z 0.3 to 0.45;
nozzle petals X -5.1 to -4.7. Wing root 0.573 m, tip 3.573 m; flap hinge about 0.75 m ahead of the trailing
edge. Tailplanes plain black. 5 store models.

## Versions and rebuilds

Every finished plane records the design version it was built from in `planes/built.json`. See where each
plane stands (it builds nothing and always exits 0):

```sh
python scripts/status.py
python scripts/status.py --design <design>
```

One row per plane file and design: the built version, the design's current version and `current`,
`behind` or `not built`. `--design` compares every plane against that design (a name in `designs/`, or a
folder or `design.json` path, such as a scratch copy) instead of each plane's own.

The rule: a plane that is behind stays behind until the operator asks for its rebuild. Nothing is rebuilt
on its own, and no ticket goes back to redo a plane because the design or the guidance changed. When the
operator asks, rebuild that one plane and install it:

```sh
python scripts/build.py <plane> --install
```

## Render a skin (render.py)

```sh
"C:/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b --python-exit-code 1 --python scripts/render.py -- \
  --mesh models/mig_21_bison/mig_21_bison.gltf \
  --skin out/skins/O0PS-Devil-Company-mig-21_bison \
  --out out/renders/check --sheet
```

Writes `left`, `right`, `top`, `bottom`, `front`, `front_three_quarter` and `rear_three_quarter` PNGs
(1600x1000, Cycles on the CPU, mid-grey background, neutral light). About a minute. Exits 1 on any error.
`--python-exit-code 1` must come before `--python`, or Blender exits 0 when the script fails.

| Option | Meaning |
|---|---|
| `--color` | The skin color texture, TGA or PNG. Replaces the game texture `<prefix>_c` |
| `--skin` | A skin folder instead of `--color` and `--normal`: applies every `replace_tex` in its `.blk` |
| `--normal` | Optional. The skin's packed normal map (`<prefix>_n.tga`). Without it the mesh keeps the game's own |
| `--prefix` | Texture prefix. Default: the color file name, minus a trailing `_c` |
| `--hide` | Comma-separated texture name prefixes whose faces are removed. Default `apu_,aku_,su_apu_,gunfire,jet_flame` |
| `--width`, `--height`, `--samples` | Render size and Cycles samples (default 1600, 1000, 32) |
| `--close` | Also render five close-ups: both fin sides, nose, wing top, rear (`close_*.png`). Positions are in Bison meters |
| `--sheet` | Also write `contact_sheet.png`, every view at half size, four per row |

If no material uses `<prefix>_c`, the script stops and lists the textures the mesh does use.

Proof renders for a new plane: render `uvgrid.py`'s grid first, and the game's own stock texture to judge
where markings land:

```sh
python scripts/uvgrid.py out/uvgrid.tga
"C:/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b --python-exit-code 1 --python scripts/render.py -- --mesh models/mig_21_bison/mig_21_bison.gltf --color out/uvgrid.tga --prefix mig_21_bison --out out/proof/uvgrid
"C:/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b --python-exit-code 1 --python scripts/render.py -- --mesh models/mig_21_bison/mig_21_bison.gltf --color models/mig_21_bison/mig_21_bison_c.png --out out/proof/game_stock
```

Grid labels that read backwards mark mirrored UV islands; on the Bison these are the right side of the
fuselage and fin, both wing lower surfaces and one tailplane lower surface.

## Skin texture format

- Color (`<prefix>.tga`): RGBA TGA at the template's size (4096x4096 for the Bison), or the plane file's
  `size`. TGA origin (top or bottom) does not matter; Blender reads both.
- Normal (`<prefix>_n.tga`): Dagor's packed layout. R is smoothness, G is the normal's Y (DirectX, green
  down), B is metalness, A is the normal's X. A flat one is R 0, G 128, B 0, A 128.

## Gotchas

- Control-surface gaps: a letter on a flap/aileron gap loses a stroke ("CRATOR"). Fixed for good by placing
  the motto ahead of the hinge line (`picker.py` `wing_flaps`, `drawWingMotto` in `picker.html`). Never
  dodge gaps by sliding one half: it puts the halves in different spots on each wing.
- Two motto halves of different length used to get different letter sizes and overrun the wing back; both
  now share the smaller size and stay inside the line.
- "Ghost" paint writes only smoothness/metalness, not color. Lines under a ghost fill then still show in the
  color map as dull metallic red, a second feather layer. The seraph fills now erase the color under them.
  Check both `out/design/<plane>/<layer>_c.png` and `_m.png` when a render shows doubled patterns.
- The wing outline table has jags at the tip and at a dogtooth (Gripen). Anything following the raw leading
  edge zigzags there; use the smoothed edge `geo.LEs` and stop short of the tip.
- Wingtip rails are part of the plane mesh. The outline walk used to start at the outermost up-facing row, so
  on the Gripen the wing tip was read on the missile rail and the outer feathers were stretched onto it.
  Panel seams, fences and pylon roots also left one-row notches in the LE/TE table that put V kinks in the
  stripe. `fit.py` now drops rows past a jump of more than 0.25 m in the outer 15% of span (`trim_tip`) and
  replaces rows more than 0.05 m off a 9-row median (`clean_stations`), on the wing, canards and tailplanes.
- Flat red next to metallic black looks like crayon. Red parts that stand alone (cone, nozzle) take the base
  finish.
- Glass or untextured parts (empty texture, `*glass*` material) render grey and cannot be painted. Look for
  them under every decal.
- The contact sheet shows launch rails, not missiles; store noses need their own render.
- Intake shock cone (Bison): a plain nose box also catches the intake lip and paints it as a ring; use
  `whole` true.
- Weathering from the stock texture carries stock numbers and roundels; `design.py` masks strong edges.
- Mirrored UVs: parts of a plane share mirrored texture space, so one texel shows on both sides (on the
  Bison the nose sides ahead of X 4.75 and pieces of the spine). Text there reads backwards on one side.
  Under side markings `design.py` leaves up to 2% shared texels plain and stops above that; then move the
  marking.
- Guided bombs with a separate seeker texture get the red nose on the seeker part only. Expected.
- Render light: metallic black looks grey at grazing angles in the studio render, and any dielectric black
  reads as dark grey (about 50 of 255) because it reflects the white dome. The canopy glass shows a white
  reflection along its frame. None of that is paint. Gloss and metal are confirmed in game.
- Template textures lie: the game's template color is one flat grey (RGB 80,82,80) with a flat normal map,
  or a small blurred dump of the stock camo (Gripen and Su-30MKK templates are 64x64). The skin is built
  from the game's own textures and never smaller than the game's `<prefix>_c`; set `size` [4096, 4096] when
  the template is small. Shipping the template's flat normal map erases the panel lines in game.
- Normal map name: some templates replace a normal map shared with another version of the plane. Set
  `normal` in the plane file to that name.
- Textures not ending in `_c`: a store or part texture can be `<name>_a`. Cover inner-structure textures
  too, or stock grey shows at control surface gaps.
- Parts: pylons, launchers, gun pods and stores have their own game textures, which the template does not
  cover. Each must be listed in `parts` (`scripts/stores.py` lists them), or it keeps the stock camo next to
  the black skin. The operator
  confirmed in game that stores and drop tanks pick up the skin this way.
- Gear doors in `keep`: a box around the whole landing gear also keeps the gear doors, which then show stock
  grey on the underside. Keep only the tyres.
- Stores in another pack: some stores are not in `aces.grp` but in `aircrafts/air.grp`.
- To find the cause of an odd render, test it: rebuild with one layer zeroed (monkeypatch
  `design.apply_layers` in a scratch script) and compare, rather than guessing.
- Fresh checkout: `models/`, `tools/`, `templates/` are git-ignored. Build wt-unpack, extract the plane and
  every store model named in its `parts`, and copy the template before building.

## Review checklist

Build with `build.py` (contact sheet) and render one store, then check every view before installing:

- top: seraph feathers in each wing (and canards), one clean set of red outlines, stopping cleanly behind
  the leading-edge stripe and short of the tip; the labyrinth stripe smooth; "THE SWORD," left and "OUR
  ORATOR" right, same size, mirror images, ahead of the flaps, clear of fuselage, tip and stores; fuselage
  plain metallic black; cone, nozzle and pitot red and shiny;
- left and right: "0OPS" over "DEVIL COMPANY" with 5 tridents, nothing on top of them, reading right on
  both sides; grey stencils; no stock numbers or roundels;
- fin: the devil shield inside the fin outline, the same both sides; no fin tip, band or number;
- bottom: the same feathers as the top, one layer; cone and pitot red; no tip bands;
- stores: missiles and tanks with red noses (store render); pylons, launchers and sensor pods plain black;
  canopy glass and tyres unpainted.

Keep each round's renders in a numbered folder under `out/` with a short note of what changed.
