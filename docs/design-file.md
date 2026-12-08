# The design file

A skin design lives in one folder: `designs/<design>/`. It holds:

- `design.json`: every decision about the look, in fixed slots (below). The tools read this and nothing
  else.
- `DECISIONS.md`: one dated line per change, newest first: the version, what changed and who asked.
- Its SVG art, referenced from `design.json` as `"<file>.svg#<id>"`.

Where things go on each plane (lettering spot, nose box, fin badge spot, parts) is not in the design: it is
in `planes/<plane>.json`, so one design fits every plane.

Examples: [designs/example/](../designs/example/) (the smallest useful design) and
[designs/devil-company/](../designs/devil-company/) (every slot in use).

## Commands

```sh
python scripts/design.py --check <design>          # exit 0: good; exit 1: prints the bad slot or key
python scripts/build.py <plane> --design <design> --no-render
python scripts/stores.py <plane>                     # find the plane's stores and pylons, write their types
python scripts/picker.py --design <design>          # the 3D picker, starting from this design
```

`<design>` is a folder name in `designs/`, or a path to a design folder or its `design.json`. Without
`--design`, `build.py` builds the design named by `design` in `planes/<plane>.json`. The skin folder is
`out/skins/<skin_name with {plane} filled in>/`.

## Changing a design

A design change is three edits, always together:

1. Edit `design.json`.
2. Raise `version` by one.
3. Add a line at the top of the changes in `DECISIONS.md`: date, version, what changed, who asked.

Then run `--check`. A design that changes the look of finished planes needs the operator's yes first.

## Values used everywhere

| Value | Form |
|---|---|
| color | `"#rrggbb"`, for example `"#9e1b22"` |
| finish | `matte`, `satin`, `gloss`, `metallic`, `chrome`, `candy` (see below). Default `satin` |
| art | `"<file>.svg#<id>"`: an element with that `id` in an SVG file in the design folder |
| `"off"` | Any slot except `base` can be `"off"` or left out; both mean nothing is painted for it |

Finishes are smoothness and metalness, the only two things besides color a War Thunder skin can carry
([skin-options.md](skin-options.md), section 2): matte (rough 0.85, metal 0), satin (0.55, 0), gloss (0.12,
0), metallic (0.3, 1), chrome (0.05, 1), candy (0.1, 0.55). No glow, no animation, no color shift.

Fonts: `Bahnschrift`, `Bahnschrift Condensed`, `Castellar`, `Engravers MT`, `Old English Text MT`,
`Stencil`, `Impact`, `Algerian`, `Georgia`, `Arial Black`, `Oswald`, `Barlow Condensed`, `Roboto Slab`.
The text is drawn with the fonts installed on the PC that builds the skin. Text is ASCII only.

### SVG art

- An art id names a `<g>` (all its `<path>` children) or a single `<path>`. A path with `class="cut"` in
  a `<g>` is cut out of the figure (filled with the field or base color).
- Only the `d` attribute of each path is read: fills, strokes and `transform` attributes are ignored, so
  draw the coordinates where they belong.
- Path data may use only absolute `M L H V C Q Z` commands. Lower case (relative) commands, `S`, `T` and
  `A` are refused by `--check`; most editors can convert to absolute paths.
- Fin art and kill marks are drawn in a box 100 wide and 120 tall (x 0 to 100, y 0 to 120, center 50, 60);
  a viewBox of `0 0 100 120` makes that easy.
- Wing art uses a box 100 by 100 per wing: x from the wing root (0) to the tip (100), y from the leading
  edge (0) to the trailing edge (100). The box is stretched to each wing's outline and mirrored on the
  left wing.
- Ids must be unique across the design's SVG files. The ids `preview`, `zero`, `pitchfork`, `jet`, `kill`,
  `emblem`, `slash` and `shield` are taken by the tools.

## Top keys

| Key | Required | What |
|---|---|---|
| `name` | yes | The design's name, for people |
| `version` | yes | A whole number, 1 or more. Raised by one with every change |
| `skin_name` | yes | The skin folder name, with `{plane}` where the plane's name goes. Letters, digits, `-` and `_` only; must not start with `template_`. Example `"O0PS-Devil-Company-{plane}"` |

Any other top key is refused as an unknown slot.

## Slots

### `base` (required)

The paint over the whole plane, and over every store whose look in `stores` is `base`.

| Key | Values | Default |
|---|---|---|
| `color` | color (required) | |
| `finish` | finish (required) | |
| `panel_lines` | `hidden`, `faint`, `light` (+5), `strong`, `inked` (dark): how the game's own panel lines show | `light` |
| `weathering` | 0 to 1: fine grime taken from the game's own texture, numbers and roundels masked out | 0 |

### `fin`

Art on each side of the fin, fitted inside the fin outline.

| Key | Values | Default |
|---|---|---|
| `art` | art (required) | |
| `color` | color of the figure (required) | |
| `finish` | finish of the figure, frame and field | `satin` |
| `style` | `fill`, `outline`, `both` (fill with an outline in the frame color) | `fill` |
| `size` | 0.5 to 2.2, times the plane file's `fin_badge.height`; still kept inside the fin outline | 1 |
| `frame` | `none`, `shield`, `shield_labyrinth`, `shield_labyrinth_open` (labyrinth on the sides and base, no top band), `disc`, `disc_labyrinth` | `none` |
| `frame_color` | color of the frame line | the figure color |
| `frame_width` | 0 to 9, frame line width | 2.5 |
| `field` | color, or `base`: the inside of the frame | `base` |
| `faces` | `both`, `left`, `right`: which sides get the art. On twin fins, the outer face of that side's fin; the inner faces cannot be reached | `both` |

The labyrinth border is a built-in drawn in the figure color.

### `side`

Markings under the canopy on both sides, at the plane file's `lettering` and `kill_marks` spots.

`side.lettering`:

| Key | Values | Default |
|---|---|---|
| `text` | text, or a list of two lines (the second drawn smaller under the first) (required) | |
| `font` | font | `Bahnschrift` |
| `size` | 0.6 to 2.2, times the plane file's `lettering.height` | 1 |
| `color` | color (required) | |
| `finish` | finish | `satin` |
| `slashed_zero` | `true` draws a slash through every `0` | `false` |

A single line longer than six letters is drawn at 0.6 of the size.

`side.kill_marks` (needs `side.lettering`; the marks take its color and size):

| Key | Values | Default |
|---|---|---|
| `art` | art (required) | |
| `count` | whole number 0 to 30 (required) | |

### `wing_top` and `wing_underside`

Art on the lifting surfaces only (wings, canards, tailplanes), never on the fuselage.

| Key | Values | Default |
|---|---|---|
| `art` | `seraph` (built-in feathers fitted to each wing, stopping behind the leading edge and short of the tip) or art (required on `wing_top`) | |
| `color` | fill color (required when `fill` is `solid`) | |
| `finish` | finish of the fill | `satin` |
| `fill` | `solid` (the color), or `ghost` (the base color with a different gloss: gloss on a matte, satin or metallic base, matte on a gloss, chrome or candy base) | `solid` |
| `line_color` | color of the outlines (and feather shafts), or `off` | `off` |
| `line_width` | 0 to 8, in cm | 1 |
| `surfaces` | list of `wings`, `canards`, `tailplanes`; must include `wings` | `["wings"]` |

`wing_underside` draws the same art underneath. Keys left out are taken from `wing_top`; a key given must
match `wing_top`, except `fill`, which may be `ghost` while the top is solid.

### `leading_edges`

A stripe along each wing leading edge, top and bottom, ending before the tip.

| Key | Values | Default |
|---|---|---|
| `color` | color (required) | |
| `style` | `solid`, `labyrinth` (built-in Greek key) | `solid` |

### `wing_tips`, `tailplane_tips`, `nose_cone`, `pitot`, `exhaust_nozzle`

Each is a color or `"off"`. Example: `"nose_cone": "#9e1b22"`.

- `wing_tips`: a band of the plane file's `wingtips` box (or one worked out from the mesh), satin.
- `tailplane_tips`: the same on the tailplanes, or the canards on a plane with no tailplanes, satin.
- `nose_cone`: the plane file's `nose cone` accent box, in the base finish.
- `pitot`: the plane file's `pitot` accent box, satin.
- `exhaust_nozzle`: the plane file's `keep` box whose `what` holds `nozzle`, in the base finish.

A plane file without the box leaves that part unpainted.

### `motto`

| Key | Values | Default |
|---|---|---|
| `text` | text (required). On the wings it splits after the first comma (or in the middle): first half on the left wing, second on the right | |
| `place` | `wings` (on the wing backs, ahead of the flap hinge line, both halves the same size), `fin` (under the fin art), `side` (under the lettering), `wings_fin` | `wings` |
| `font` | font | `Castellar` |
| `size` | 0.5 to 1.6, wing motto size | 1 |
| `color` | color (required) | |
| `finish` | finish | `satin` |
| `cut` | `true` cuts the motto, with a halo, out of the wing art under it | `true` |

### `stencils`

Small service markings: NO STEP on the wings, RESCUE by the canopy; `full` adds DANGER, FUEL, JET INTAKE.

| Key | Values | Default |
|---|---|---|
| `set` | `few`, `full` (required) | |
| `color` | color, or `grey` (built-in light grey `#9a9da3`, rough 0.5) | `grey` |

### `stores`

Missiles, bombs, rockets, drop tanks, pods, pylons and launchers: every part in the plane file's `parts`
list. Each part has a `type` there (written by `python scripts/stores.py <plane>`, see below), and each
type takes its own look. The slot holds one key per type; `default` is used for every type not named.

| Key | What |
|---|---|
| `default` | The look of every store type not named below |
| `missile` | Air-to-air and guided air-to-ground missiles |
| `bomb` | Bombs, guided bombs (the seeker is often its own texture, so a nose color lands on the seeker only) and bomb fuzes |
| `rocket` | Unguided rockets and rocket pods |
| `drop_tank` | Drop tanks |
| `countermeasure_pod` | BOL rails, chaff and flare pods, flare dispensers, jammer pods |
| `gun_pod` | Gun pods and gun fairings |
| `targeting_pod` | Targeting and sensor pods |
| `pylon` | Pylons |
| `launcher` | Missile rails, rocket and bomb launchers, bomb racks |

Each type is an object of these keys, or `"off"` (the base paint):

| Key | Values | Default |
|---|---|---|
| `color` | color, or `base` (the base color) (required) | |
| `finish` | finish of the body | the base finish |
| `nose_color` | color of the front of the part, or `off` | `off` |
| `nose_finish` | finish of the nose | `satin` |
| `nose_length` | 0.05 to 0.5: how much of the part's length, from the front, takes the nose color. Needs `nose_color` | 0.14 |

A slot without `default` gives unnamed types the base paint; no `stores` slot at all gives every part the
base paint. The nose is measured along the part's own model from its front; on a part that is a texture of
the plane model (pylons, launchers, most pods), along every piece of the plane that uses that texture.

Plane file parts:

- `type` is one of the slot keys above except `default`. `stores.py` sets it; a hand-set `type` is kept.
- A part without a `type` (inner structure, fairings) takes the base paint, unless it is a separate model
  (not the plane's own `model`) or has `"store": true`: then it takes the `default` look.
- `"store": false` always gives the base paint, whatever the type.

Devil Company:

```json
"stores": {
  "default": {"color": "base", "nose_color": "#9e1b22", "nose_finish": "satin"},
  "countermeasure_pod": {"color": "base"},
  "gun_pod": {"color": "base"},
  "targeting_pod": {"color": "base"},
  "pylon": {"color": "base"},
  "launcher": {"color": "base"}
}
```

#### Finding a plane's stores

```sh
python scripts/stores.py <plane>              # or a path to a plane file; --dry-run prints only
```

It reads `gamedata/flightmodels/<plane>.blk` (or the plane file's `flight_model` name) and every weapon
file it names from `aces.vromfs.bin` with `wt-unpack`, follows containers to the weapons inside them, and
extracts each store mesh missing under `models/` from `aces.grp`, or `aircrafts/air.grp`. Every texture of
those meshes, and every texture of the plane model that is not the main skin, the cockpit, the seat, the
inner structure, glass or flame, becomes a part with a type. It prints each part with its type and source,
the textures it could not classify (written without a type, so they take the base paint) and the textures
it left out. Parts already in the plane file stay in place and keep their keys; new parts are added after
them. It needs the game installed and `tools/wt-unpack` built (see [notes-from-dwd.md](notes-from-dwd.md)),
and it only reads the game folder.

## What `--check` refuses

It exits 1 and prints the first problem, naming the slot or key:

- an unknown slot or an unknown key in a slot;
- a missing required key, a value of the wrong kind or outside its range;
- an art file that is not in the design folder, or an id not in it;
- an SVG path using a command other than absolute `M L H V C Q Z`, in any SVG of the folder;
- an `id` used twice across the folder's SVG files, or one the tools have taken;
- `wing_underside` that differs from `wing_top` in anything but `fill`;
- kill marks without lettering;
- a store type with `nose_length` but no `nose_color`;
- no `DECISIONS.md` in the folder.

## Example

```json
{
  "name": "Example",
  "version": 1,
  "skin_name": "Example-{plane}",
  "base": {"color": "#4a5560", "finish": "satin"},
  "fin": {"art": "fin.svg#arrow", "color": "#f0c419", "size": 1.2},
  "side": {
    "lettering": {"text": "EXAMPLE", "font": "Bahnschrift", "color": "#f0f0f0"}
  },
  "wing_tips": "#f0c419",
  "tailplane_tips": "#f0c419"
}
```

`fin.svg`:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 120">
  <path id="arrow" d="M 50 8 L 88 108 L 50 84 L 12 108 Z"/>
</svg>
```

## How the tools use it

`scripts/designfile.py` loads and checks the file and turns the slots into the settings of the drawing
code in `scripts/picker.html`. `design.py` runs that page in headless Chrome to draw the art layers and
projects them onto the game texture; `picker.py` builds the same page with 3D planes to look at. Built-in
art (the seraph feathers, the labyrinth, the fin shield in `scripts/builtin.svg`) is available to every
design.
