# Make a new design

How an agent turns a user's idea into a design. The format of every slot is in
[design-file.md](design-file.md); read it first. The rules in [SKILL.md](../SKILL.md) apply throughout.

## 1. Ask what they want

Ask short questions, a few at a time. Offer only what a skin can carry: colors, and finishes from matte to
gloss to metallic ([skin-options.md](skin-options.md)). Cover:

- the idea or theme, and a name for the design;
- the base color and finish;
- the fin: art, color, frame;
- by the pilot: lettering text, font, kill marks;
- the wings: art on top, underneath, which surfaces (wings, canards, tailplanes);
- leading edges, wing tips, tailplane tips, nose cone, pitot, exhaust nozzle;
- a motto and where it goes;
- stencils;
- stores: one look for all, or a look per type (missiles, tanks, pylons).

Things that are not possible (glow, a camouflage pattern, painting the canopy) get a plain "the game cannot
do that" and the nearest thing that works.

If the user cannot decide, show pictures: 2 to 4 options side by side in the preview (step 4), lettered A
to D.

## 2. Make the folder and fill the slots

```sh
mkdir -p designs/<design>
```

Write `designs/<design>/design.json`. Start from [designs/example/](../designs/example/) (small) or
[designs/devil-company/](../designs/devil-company/) (every slot). Fill only the slots the user asked for; a
slot left out paints nothing.

- `version` starts at 1.
- `skin_name` holds `{plane}`, for example `"My-Design-{plane}"`. Letters, digits, `-` and `_` only.
- Text is ASCII only.

Write `designs/<design>/DECISIONS.md` with a line for version 1: the date, what the design is, who asked.

## 3. Draw the art

Fin art, kill marks and wing art (other than the built-in `seraph`) are SVG files in the design folder,
referenced as `"<file>.svg#<id>"`.

- Draw from the user's description. Never copy or trace published or fan art.
- Use only absolute `M L H V C Q Z` path commands. No lower case (relative) commands, no `S`, `T` or `A`.
- Only each path's `d` is read. Fills, strokes and `transform` are ignored: write the real coordinates.
- A `<g>` with an id takes all its paths. A path with `class="cut"` is cut out of the figure.
- Fin art and kill marks: a box 100 wide and 120 tall (`viewBox="0 0 100 120"`).
- Wing art: a box 100 by 100 per wing, x from root (0) to tip (100), y from leading edge (0) to trailing edge
  (100). It is stretched to each wing and mirrored on the left.
- Ids must be unique across the folder and must not be one the tools use (`preview`, `zero`, `pitchfork`,
  `jet`, `kill`, `emblem`, `slash`, `shield`).
- Keep it simple. Thin lines and clear shapes read best at game distance.

Then check the design:

```sh
python scripts/design.py --check <design>
```

It exits 0 when good, or prints the slot or key that is wrong.

## 4. Preview

Set `design` in a plane file to the new design, or pass `--design`:

```sh
python scripts/preview.py <plane> --design <design> --shots
```

Read `out/preview/<design>-<plane>/sheet.png` yourself first: is every marking the user asked for there,
and nothing they did not ask for? Then show the user the sheet, and the HTML page
(`out/preview/<design>-<plane>.html`) if they want to turn the plane. The page has a notes box per slot;
the user can press Copy notes and hand back the JSON.

For options, copy the design to a scratch folder outside `designs/` per option, change one thing in each,
and preview each with `--design <folder>`. Show them lettered A to D.

For many choices at once, `python scripts/picker.py --design <design>` builds a page with a control for
every setting. Use it only when the design file cannot express what you want to compare.

## 5. Record every decision

Every time the user decides something, in the same turn:

1. edit `design.json`;
2. raise `version` by one;
3. add a dated line at the top of the changes in `DECISIONS.md`: the version, what changed, who asked.

Then run `--check` again. Never keep a decision only in chat.

Once a plane is built with this design, a change that alters its look needs the user's yes, naming every
built plane it changes. `python scripts/status.py --design <design>` lists them.

## 6. Build

When the user approves the preview, build the one plane they are working on (README step 4). Other planes
stay as they are until the user asks.
