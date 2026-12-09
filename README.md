# wt-skin-kit

Make War Thunder aircraft skins with an AI agent. You say what you want in plain words. The agent writes
the design, shows you a 3D preview, and builds the skin files. You never paint a texture by hand.

This guide assumes you know nothing about War Thunder skins, Python or Blender. Follow it top to bottom.

## 1. What this is, what you get, and what it cannot do

### What it is

A set of Python scripts and a guide for an AI agent (Claude Code or another agent that reads
[SKILL.md](SKILL.md)). The scripts read the plane's 3D model from your War Thunder install, paint your
design onto it, and write a skin folder the game can load.

### What you get

- A **user skin**: a folder of texture files (`.tga`) and one `.blk` text file, in the game's `UserSkins`
  folder. You pick it in game under Customization.
- One look on every plane you add, fitted to each plane's own wings, fin and cockpit.
- A paint job on the stores too: missiles, bombs, rockets, drop tanks, pods, pylons and launchers.
- A fast 3D preview you open in your browser, and a set of proof pictures for every build.

### What it cannot do

These limits come from the game. Details and sources are in [docs/skin-options.md](docs/skin-options.md).

- **Only you see your skin.** A user skin is local to your PC. Other players see your plane in its normal
  paint. The only way others see a skin is if Gaijin accepts it through WT Live, which is a separate
  process with its own rules.
- **Only paint.** A skin carries color, smoothness, metalness and the game's own surface detail. No glow, no
  animation, no color shift, no new shapes.
- **No glass.** Canopy glass and some small parts have no texture, so they cannot be painted.
- **Aircraft only.** No tanks or ships.
- **No camouflage patterns yet.** The base is one color. The kit stops with a message on a patterned base or
  a fade.
- **No DDS output.** The kit writes TGA files. They are bigger but the game reads them.
- **Windows only**, with War Thunder installed through Steam in the default folder.
- **No game decals.** The kit paints its markings into the texture. Whether game decals still work on top
  is not confirmed.

## 2. What you need

| What | Why | Install |
|---|---|---|
| War Thunder on Windows (Steam) | The planes and their textures. The kit only reads it, except `UserSkins` | Steam. The kit expects `C:\Program Files (x86)\Steam\steamapps\common\War Thunder` |
| Git for Windows | Git Bash, the shell all commands below run in | `winget install Git.Git` |
| Python 3 | Runs the scripts | `winget install Python.Python.3.13` |
| Python packages | Math, images, mesh tools, browser control | `python -m pip install numpy scipy pillow pyfqmr websocket-client` |
| Rust | Builds `wt-unpack`, the tool that reads the game's packed files | `winget install Rustlang.Rustup` |
| Blender 5.0 | Draws the proof pictures. Runs in the background, no window | Download 5.0 from blender.org and install it to the default folder, `C:\Program Files\Blender Foundation\Blender 5.0` |
| Chrome or Edge | Draws the design and the preview, in the background, no window | Edge comes with Windows. Or `winget install Google.Chrome` |
| An AI agent | Turns your words into a design and runs the commands | Claude Code: in PowerShell, `irm https://claude.ai/install.ps1 \| iex` |

Then get this repo and build `wt-unpack` once (about a minute):

```sh
git clone <this repo's URL> wt-skin-kit
cd wt-skin-kit
cargo install --git https://github.com/patodois/wt-unpack --rev e2ef494 --locked --root tools/wt-unpack wt-unpack
```

This puts `wt-unpack.exe` in `tools/wt-unpack/bin/`. Do not download the wt-unpack source into this repo.

All commands in this guide run from the repo folder in Git Bash. In PowerShell, put `& ` in front of a
quoted program path.

## 3. Make the template in game

The game makes a starting folder for each plane, called a template. The kit needs it once per plane.

1. Start War Thunder and go to the hangar.
2. Pick the plane you want to skin.
3. Click **Customization** in the hangar.
4. Open the skin panel on the side of the screen, where the plane's skins are listed.
5. Click the button that creates a user skin template. The wiki calls it **Create Camouflage Example**; the
   label can differ a little between game versions.
6. Close the game. You are done in game until it is time to pick the finished skin.

The game writes the template to:

```
C:\Program Files (x86)\Steam\steamapps\common\War Thunder\UserSkins\template_<plane>
```

The folder name gives the plane name the kit uses: it is everything after `template_`. For example
`UserSkins\template_mig-21_bison` means the plane is `mig-21_bison`. The inside `.blk` file has the same
name (`mig-21_bison.blk`).

Never change or delete anything inside a `template_` folder. The kit copies it and leaves it alone.
Clicking the button again overwrites it.

## 4. The workflow

Each plane goes through five steps. You talk to the agent; it runs the commands.

1. **Set up the plane.** Copy its template, pull its 3D model and its stores out of the game, and write
   its plane file (`planes/<plane>.json`). Once per plane. See [docs/new-plane.md](docs/new-plane.md).
2. **Design.** Tell the agent what you want. It writes `designs/<design>/design.json`, the art as SVG, and a
   `DECISIONS.md` log of every choice. See [docs/new-design.md](docs/new-design.md) and
   [docs/design-file.md](docs/design-file.md).
3. **Preview.** The agent builds a 3D preview in a few seconds. You look, say what to change, and it
   updates. All back and forth happens here.
4. **Build.** When you approve the preview, the agent builds the real skin once, with proof pictures.
5. **Install and pick it in game.** The agent copies the skin to `UserSkins`. In game: the plane,
   Customization, the skin panel, pick the user skin by its name.

The rules the agent follows are in [SKILL.md](SKILL.md). Problems found so far, and how to deal with them,
are in [docs/lessons.md](docs/lessons.md).

## 5. Worked example: Devil Company on the MiG-21 Bison

The repo ships one finished design, Devil Company (`designs/devil-company/`), and the plane file for the
MiG-21 Bison (`planes/mig-21_bison.json`). This example builds and installs that skin from a fresh copy of
the repo. Do section 2 first, and section 3 for the MiG-21 Bison.

Set the game folder once per shell:

```sh
WT="C:/Program Files (x86)/Steam/steamapps/common/War Thunder"
```

**Step 1: set up the plane.** Copy the template (the game's folder stays as it is):

```sh
mkdir -p templates/mig-21_bison
cp "$WT/UserSkins/template_mig-21_bison/"* templates/mig-21_bison/
```

Pull the plane's 3D model and textures out of the game (about 35 seconds):

```sh
tools/wt-unpack/bin/wt-unpack.exe model "$WT/content/base/res/aircrafts/ussr_mig_21.grp" mig_21_bison --game "$WT" -o models/mig_21_bison
```

Find the stores and pull their models out too (about a minute and a half). The plane file already lists
them, so it does not change:

```sh
python scripts/stores.py mig-21_bison
```

**Step 2: design.** Devil Company is already designed. Check the design file:

```sh
python scripts/design.py --check devil-company
```

It prints `devil-company: good, Devil Company version 5`.

**Step 3: preview** (a few seconds):

```sh
python scripts/preview.py mig-21_bison --shots
```

Open `out/preview/devil-company-mig-21_bison.html` by double click. Drag to turn the plane, use the wheel to
zoom. `out/preview/devil-company-mig-21_bison/sheet.png` shows six fixed views in one picture.

**Step 4: build** (about 2 minutes to build plus 2 to render):

```sh
python scripts/build.py mig-21_bison
```

The skin is in `out/skins/O0PS-Devil-Company-mig-21_bison/`. The proof picture is
`out/renders/mig-21_bison/contact_sheet.png`. The build is recorded in `planes/built.json`.

**Step 5: install and pick it in game.**

```sh
python scripts/build.py mig-21_bison --install
```

This builds again and copies the skin to `UserSkins\O0PS-Devil-Company-mig-21_bison`. Then start the game,
pick the MiG-21 Bison, click Customization, open the skin panel and pick `O0PS-Devil-Company-mig-21_bison`
under the user skins. If the game was running, use **Update custom camouflage list** in Customization
instead of restarting.

See where every plane stands:

```sh
python scripts/status.py
```

Each plane shows `current`, `behind` (the design changed since it was built) or `not built`.

## 6. Troubleshooting

| You see | Do this |
|---|---|
| `missing template folder templates/<plane>` | Copy the template as in step 1. If there is no `UserSkins\template_<plane>`, make it in game (section 3) |
| `missing mesh models/<model>/<model>.gltf` | Pull the model out with `wt-unpack` as in step 1 |
| `part <name>: missing mesh ...` | Run `python scripts/stores.py <plane>`; it pulls out the store models |
| `no wt-unpack at tools/wt-unpack/...` | Build it with the `cargo install` command in section 2 |
| `no War Thunder install at ...` | `stores.py` takes `--game <folder>` when the game is not in the default Steam folder |
| `no Chrome or Edge found` | Install Chrome or Edge in its default folder |
| `no Blender at ...` | Install Blender 5.0 in `C:\Program Files\Blender Foundation\Blender 5.0`, or use `--no-render` to build without proof pictures |
| `... shared by both sides (mirrored UVs) ...; move the marking` | The lettering sits where both sides of the plane share one texture. Move `lettering` in the plane file (see [docs/new-plane.md](docs/new-plane.md)) |
| `refusing ...: template_* folders are the game's templates` | Use the plane name without `template_` |
| `build.py builds one plane at a time` | Give exactly one plane name |
| A design error naming a slot or key | Fix that key in `design.json`. The format is in [docs/design-file.md](docs/design-file.md) |
| The skin is not in the game's list | Check the folder is `UserSkins\<skin name>` with the `.blk` and `.tga` files directly inside. Use Update custom camouflage list, or restart the game |
| Pylons, pods or tanks still in stock paint | Their textures are missing from `parts`. Run `python scripts/stores.py <plane>` and build again |
| Grey parts in the proof pictures | Glass or untextured parts. They cannot be painted |
| Metallic black looks grey in the proof pictures | Studio light, not paint. Judge color and shine in game |
| No missiles in the proof pictures | Missiles are separate models. See "Check a store" in [docs/new-plane.md](docs/new-plane.md) |
| `python check.py` fails | It names the file and line: a broken link or a non-ASCII character |

More in [docs/lessons.md](docs/lessons.md).
