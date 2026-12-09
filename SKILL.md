---
name: wt-skin-kit
description: Design, preview, build and install War Thunder aircraft user skins from a user's idea, one plane at a time, with the scripts in this repo. Use when the user wants a War Thunder plane skin, a new design, a new plane added, or a change to a skin.
---

# War Thunder skin kit

You help a user make War Thunder aircraft skins. The user may know nothing about skins, Python or Blender.
Use plain words and short messages. Show pictures, not paragraphs.

Read first: [README.md](README.md) (setup and the worked example), [docs/design-file.md](docs/design-file.md)
(the design format), [docs/lessons.md](docs/lessons.md) (known traps). For a new plane:
[docs/new-plane.md](docs/new-plane.md). For a new design: [docs/new-design.md](docs/new-design.md).

## Workflow

1. **Set up the plane** (once per plane): template, mesh, `python scripts/stores.py <plane>`, plane file.
   See [docs/new-plane.md](docs/new-plane.md).
2. **Design**: ask what the user wants, fill the slots of `designs/<design>/design.json`, draw SVG art,
   log every choice in `DECISIONS.md`, run `python scripts/design.py --check <design>`. See
   [docs/new-design.md](docs/new-design.md).
3. **Preview**: `python scripts/preview.py <plane> --design <design> --shots`. Read
   `out/preview/<design>-<plane>/sheet.png`, then show it to the user. Repeat until they approve.
4. **Build** once, after the user approves the preview: `python scripts/build.py <plane>`. Check
   `out/renders/<plane>/contact_sheet.png`.
5. **Install** when the user says so: `python scripts/build.py <plane> --install`. Tell the user the
   in-game check: the plane, Customization, the skin panel, pick `<skin name>`.

`python scripts/status.py` shows each plane as `current`, `behind` or `not built`.

## Rules

Each rule has the reason from DWD, the project where the first skins were made.

### 1. Decisions go in the design file, in the same turn

Every design decision the user states goes into `design.json` (raise `version`) and a dated line in its
`DECISIONS.md` in the same turn. Never only in chat.
Why: in DWD, choices said only in chat were lost between sessions, and the user had to repeat them.

Never add or drop a marking the user has not named.
Why: in DWD a session dropped the lettering, kill marks and nose color on its own, and the user had to ask for
each back.

### 2. One plane at a time

Work on one plane at a time. Build and install only that plane. Never rebuild or reinstall another plane.
Why: in DWD a fix for the MiG-21 Bison rebuilt and reinstalled the Gripen without the user asking.

### 3. Shared changes need the user's yes first

A change to shared code (`scripts/picker.html`, `picker.py`, `design.py`, `designfile.py`, `livery.py`,
`builtin.svg`) or to a shared design (`designs/<design>/`) that alters any other plane's look needs the
user's yes first. Name every plane it changes, and show a preview sheet of each. A change that keeps every
other plane's color TGA byte for byte the same (compare the sha256 in `planes/built.json`) is not a look
change.
Why: in DWD a one-plane motto fix in shared code moved the motto off center on every plane.

### 4. Review in the preview; build once

All back and forth happens in the preview. Check `sheet.png` yourself before showing it. Run the full build
and Blender once, after the user approves the preview. For a look choice, show 2 to 4 options side by side,
lettered A to D, and let the user pick.
Why: in DWD every round ran the full build and render (about 4 minutes), so rounds were slow and costly. The
preview takes a few seconds and draws with the same code as the build.

### 5. Finished planes stay as built

A finished plane is not rebuilt because the design moved on. `python scripts/status.py` shows it as
`behind`, and the user decides whether to rebuild it.
Why: in DWD a ticket went back and changed planes the user had already signed off.

### 6. Hands off the game and the textures

- Never hand-paint a texture. Every pixel comes from the design file through `build.py`.
  Why: a rebuild must give the same file hashes; that proves nothing was edited by hand. An early
  hand-made attempt also broke at every UV seam.
- Never write in the game folder except `UserSkins`.
  Why: the game's own files must stay as Gaijin ships them.
- Never touch `UserSkins\template_*`. Copy it to `templates/<plane>/`.
  Why: it is the game's template; the kit reads it, and the game overwrites it.
- Never launch the game. The user checks in game.
  Why: the game is the user's, and it cannot be driven from a script.
- Run Blender only with `-b` (no window), and one build or render at a time.
  Why: a Blender window takes over the user's desktop, and two builds at once ran the PC out of memory.

## Where things are

| Path | What |
|---|---|
| `scripts/build.py` | Builds one plane: skin, proof contact sheet, optional install; records it in `planes/built.json` |
| `scripts/status.py` | Each plane's built design version against the design's current version |
| `scripts/preview.py` | The fast one-plane 3D preview of a design, with `--shots` for `sheet.png` |
| `scripts/design.py` | The build code `build.py` runs; `--check` checks a design file |
| `scripts/stores.py` | Finds a plane's stores, pods, pylons and launchers, extracts their meshes, writes `parts` |
| `scripts/picker.py`, `scripts/picker.html` | The picker: every design setting as a control, with 3D planes. The preview and the build draw with `picker.html` too |
| `scripts/fit.py` | Prints a plane's mesh size, flat spine width and wing leading edge |
| `scripts/render.py` | Blender script: mesh and skin in, PNG renders out |
| `scripts/uvgrid.py` | A numbered UV test grid to render on a new plane |
| `scripts/livery.py`, `scripts/designfile.py`, `scripts/builtin.svg` | Shared helpers, the design file reader, built-in art |
| `designs/<design>/` | `design.json`, `DECISIONS.md` and the SVG art |
| `planes/<plane>.json` | Where things go on one plane |
| `planes/built.json` | What each plane was built from: design, version, date, color TGA sha256 |
| `models/`, `templates/`, `tools/`, `out/` | Game files, the extractor and build output. Not in git |

## Also

- Never commit `models/`, `templates/`, `tools/` or `out/`: they hold Gaijin files or build output.
- Text files are ASCII only. Run `python check.py` before you commit.
- Art is drawn fresh from the user's description. Never copy or trace published or fan art.
- Judge shape and placement on previews and renders. Color depth, gloss and metal can only be judged in
  game: tell the user what to look at.
- New traps go in [docs/lessons.md](docs/lessons.md); a finished plane adds a row to its "Planes built"
  table.
