# War Thunder skin options

What War Thunder lets a user skin change on an aircraft, and what this kit does with it today. Written for
someone who has never made a War Thunder skin. Checked December 2026.

## How to read the sources

Every claim names where it comes from:

- [Wiki] is Gaijin's own page, https://wiki.warthunder.com/Custom_skins (dated 17 April 2024, read
  2026-12-08). The URL https://wiki.warthunder.com/creation_camo returns the same text. Most of the page is
  about tanks; where it says something only for tanks, this file says so.
- [Old wiki] is https://old-wiki.warthunder.com/PBR_texture_compliance. It returned HTTP 401 when fetched on
  2026-12-08, so only a search engine summary of it was read. Treat it as weak.
- [Forum] is the community thread https://forum.warthunder.com/t/help-user-skins/199787 (not Gaijin staff).
- [DWD] is the DWD repo's notes, now in [lessons.md](lessons.md): what the operator saw in game while building the Dragon
  Crew and Devil Company skins in the DWD repo.
- "Tested locally" means a command run on this PC against the installed game, read only. The commands use
  these names:

  ```sh
  WT="C:/Program Files (x86)/Steam/steamapps/common/War Thunder"
  W=tools/wt-unpack/bin/wt-unpack.exe   # wt-unpack v0.5.1, rev e2ef494, built as in the README
  ```

  "The local UserSkins survey" means the 61 `.blk` files and 539 textures in the 37 folders of
  `$WT/UserSkins` on this PC: 9 game templates, the operator's own skins and the rest downloaded from WT
  Live. It was read with `find "$WT/UserSkins" -name '*.blk'`, `grep` over those files, and Python reading
  each texture header: TGA width and height at byte 12, bits at byte 16; DDS height and width at byte 12,
  compression code at byte 84.

  "Channel test" means, for each RGBA channel of a texture, its mean and its mean absolute step between
  neighbouring texels across (dx) and down (dy) the image, run as
  `python -c "import sys,numpy as n;from PIL import Image;a=n.asarray(Image.open(sys.argv[1])).astype(float);[print(c,a[...,i].mean(),abs(n.diff(a[...,i],axis=1)).mean(),abs(n.diff(a[...,i],axis=0)).mean()) for i,c in enumerate('RGBA')]" <file.tga>`.

Nothing was launched in game for this file. Where a claim could only be confirmed in game and was not, it
says "not confirmed in game".

## 1. What a user skin is and who sees it

- A user skin is a folder of textures plus one `.blk` text file that tells the game which of the plane's
  own textures to swap for the files in the folder. [Wiki: "a skin consists of several .dds or .tga files,
  as well as the camouflage configuration file *vehicle_name*.blk"]
- It lives in `UserSkins` in the game's root folder: `<War Thunder>/UserSkins/<skin name>/`. [Wiki]
  Tested locally: `ls "$WT/UserSkins"` lists both templates and finished skins side by side.
- The folder name is the skin's name in the game's list. A zip does not work; unpack it into its own
  folder. [Forum: "it wont work if its still a .zip"]
- The `.blk` file is named after the plane's template, for example `mig-21_bison.blk`. Tested locally: every
  template folder holds `<plane>.blk`, where `<plane>` is the part after `template_`
  (`ls "$WT/UserSkins"/template_*`).
- Starting point: in the game, Customization, "Create Camouflage Example" writes
  `UserSkins/template_<plane>/` with the `.blk` and the textures it replaces. Pressing it again overwrites
  that folder. [Wiki] Never edit the template folder; copy it. [DWD]
- Loading: pick the skin under "User skin" in Customization. [Forum] After changing files, "Update custom
  camouflage list" reloads them without restarting the game. [Wiki]
- Who sees it: **only you.** "Custom camouflage will be set locally which means it is only visible to the
  player creating it themselves." [Wiki] Other players see your plane in its stock or bought paint.
- The only way for other players to see a skin is for Gaijin to accept it from WT Live into the market or a
  trophy; then "This camouflage will be visible to all players in battle", and players can still hide
  fictional camouflages in their settings. [Wiki] That is a separate review process with its own rules
  (section 4, market rules).

## 2. Textures and channels

### Which textures a skin can replace

Any texture the plane, or a store it carries, uses can be replaced by name with `replace_tex` (section 4).
The template only lists two of them. [DWD] Tested locally: exporting the Gripen C
(`$W model "$WT/content/base/res/aircrafts/air.grp" saab_jas39c --game "$WT" -o <dir>`) gives 17 textures
on the plane model alone; the template replaces two.

| Texture name ends in | What it is | Source |
|---|---|---|
| `<prefix>_c` | Color (albedo) of the airframe. The template names it `<prefix>_c*` | [Wiki], tested locally (template `.blk` files) |
| `<prefix>_n` | Packed normal map: smoothness, metalness and surface normal in one file | [Wiki], tested locally |
| `<other>_c`, `<other>_n` | Other parts with their own textures: pylons, launchers, pods, inner structure, seat, cockpit (`saab_jas39a_inside_c`, `lau_7_c`, `bol_451_container_c`, `litening_2_pod_c`, `saab_jas39a_seat_c` on the Gripen) | Tested locally (Gripen export above) |
| `<name>_a` | A color texture whose alpha is a cut-out mask (holes, mesh, grilles). The material is alpha-masked | Tested locally: the Gripen export's glTF marks `mesh1_a` and `saab_jas39a_inside` materials `alphaMode MASK`; `mesh1_a.png` alpha is half 0, half 255 |
| `<prefix>_c_dmg`, `<prefix>_n_dmg` | Damaged-state color and normal. For aircraft on PC these "have been replaced by damage decals" but "are still required for consoles" | [Wiki]. Local survey: 18 `_dmg` lines in downloaded skins (`grep -h 'from:t=' ... \| grep dmg`). Whether PC still shows them is not confirmed in game |
| `gunfire`, `jet_flame`, `jet_flame_diamonds` | Muzzle flash and afterburner flame | Tested locally: Gripen export, material `aces_weapon_fire`. Downloaded skins replace them (local survey). Market rules forbid changing the flame [Wiki]; a user skin is not checked |
| `*_rottex` | Propeller blur disc | Local survey: 3 downloaded skins replace a `_rottex` texture. Not confirmed in game |
| Glass (`empty_glass` and others) | Canopy and light glass | See section 6 |

### The color texture

- RGB is the paint color. [Wiki]
- Alpha: the game's own aircraft color textures are fully opaque. Tested locally: alpha is 255 on every
  texel of the Bison, AV-8B and Gripen templates and of the Gripen's stock `saab_jas39c_c` and
  `bol_451_container_c` (Python, `np.unique` on the alpha channel).
- On tanks the alpha of a `set_tex` texture is a mask over the scalable camouflage (black shows the camo,
  white covers it). [Wiki] What a part-transparent alpha does on an aircraft `_c` texture is not confirmed;
  keep it 255. On an `_a` texture the alpha cuts holes in the part (above).

### The packed normal map (`_n`)

One RGBA texture carries four things. Sources disagree on two channels:

| Channel | This kit and the local test | [Wiki] | [Old wiki] |
|---|---|---|---|
| R | Smoothness (white smooth, black rough) | Smoothness | Smoothness |
| G | Normal Y | Normal X | Normal Y |
| B | Metalness (255 is bare metal) | Metalness | Metalness |
| A | Normal X | Normal Y | Normal X |

- Tested locally (channel test): in the Bison template's real normal map (`template_mig-21_bison/mig_21_bison_n.tga`,
  4096), the A channel changes more across the image (mean step dx 1.05 against dy 0.78) and G more down it
  (dx 0.40 against dy 0.58). A normal's X follows sideways slopes and Y vertical ones, so A is X and G is Y.
  That matches the old wiki and this kit, not the current wiki text. The DWD skins built this way showed
  correct panel lines in game. [DWD]
- Normal Z is not stored; the shader works it out from X and Y. [Old wiki]
- A flat normal map is R 0, G 128, B 0, A 128. Tested locally: the AV-8B and Su-33 templates are exactly that
  (channel test: every channel constant).
- Smoothness is stored as "inverted roughness" since the Wind of Change update:
  `inverted roughness = 1 - (1 - 0.7 * smoothness)^3`. Market skins made after 2022 tick "inverted
  roughness". [Wiki] This kit writes R as plain smoothness scaled from the game's own map [DWD]; whether the
  formula matters for a user skin is not confirmed.
- Metalness uses the full 0 to 255 range; bare metal and chrome want 255. [Old wiki]
- What finishes this allows: flat, satin, gloss and metallic are all mixes of smoothness and metalness.
  Nothing else: no glow, no animation, no color shift. [DWD; brain row "A War Thunder skin carries only color,
  smoothness, metalness and normal detail"]
- Shipping a template's flat normal map erases the game's panel lines and rivets. [DWD]

## 3. File formats and sizes

- Formats: "Camouflage textures should be in .dds or .tga format. The dds format is recommended, as it is
  more compact." [Wiki] PNG is not mentioned. Local survey: 670 `to:` lines point at `.dds`, 307 at `.tga`,
  none at `.png`; the one PNG on disk is not referenced by its `.blk`.
- TGA: the game's own templates are uncompressed 32-bit RGBA TGA, bottom-left origin. Tested locally:
  every template `.tga` header reads type 2, 32 bits, origin bit clear (survey header read); file sizes
  67108882 = 4096 x 4096 x 4 + 18.
- DDS: [Wiki] recommends "DDS rgba 8 bpp interpolated alpha" (DXT5). Local survey of 257 DDS files:
  DXT5 (most), DXT3, DXT1 and uncompressed RGBA, with and without mipmaps.
- File name and extension must match the `.blk` line exactly. [Wiki] Market rules add: English letters and
  digits only, and names match in case. [Wiki]
- Template sizes vary and do not tell you the right size. Tested locally (`ls -la "$WT/UserSkins"/template_*`):
  most templates are 4096 x 4096; the Gripen C and Su-30MKK templates are 64 x 64 color with a 32 x 32
  normal map. The game's own Gripen `saab_jas39c_c` is 2048 x 2048 (Gripen export above).
- A size different from the template works. The Devil Company Gripen skin ships a 4096 color texture where
  the template is 64 x 64, and its look was signed off in game. [DWD] Part textures are shipped at the
  game's own size, many not square (`bol_451_container` 1024 x 512, `lau_7` 512 x 256). Tested locally: TGA
  headers in `$WT/UserSkins/O0PS-Devil-Company-saab_jas39c_south_africa`.
- Square and power of two: [Wiki] says camouflage textures must be square, 128 to 4096. That rule is for the
  tank scalable camouflage and the market. Game part textures are not square (above), and one downloaded
  skin uses 3000 x 3000 TGAs (local survey, `SLVIER_WYVERN`). Power-of-two sides are the safe choice; other
  sizes are not confirmed in game.
- Maximum: local survey found 20 DDS files of 8192 x 8192 in downloaded skins. [Wiki] market rules
  allow 8192 only for rank VI+ aircraft and bombers and recommend an archive of at most 70 MB for an aircraft.
  No hard limit for a user skin was found.
- Useful size: [Wiki] says main textures are "best executed in a resolution no lower than 2048px on the
  largest side". The DWD skins use 4096 for the airframe so small lettering stays sharp: at 2048 a 14 cm
  letter is about 16 texels tall. [DWD; brain row "War Thunder user-skin templates lie"]

## 4. .blk settings

The `.blk` is plain text. Each setting below is one the game reads in a user skin; the example line is what
goes in the file.

| Setting | What it does | Example | Source |
|---|---|---|---|
| `name` | Required header. The value is always `user` | `name:t="user"` | [Wiki: "It just has to be here"]; local survey: all 61 `.blk` files have exactly this line |
| `replace_tex` block | Swap one game texture for a file in the skin folder | `replace_tex{ from:t="mig_21_bison_c*" to:t="mig_21_bison.tga" }` | [Wiki]; every template |
| `from` (in `replace_tex` or `set_tex`) | The game texture name to replace. A trailing `*` matches the name with any suffix. Use the full name, including `_a`, `_n`, `_dmg` | `from:t="f_5a_inside_a*"` | [Wiki]; local survey: all 959 `from` lines end in `*` |
| `to` (in `replace_tex` or `set_tex`) | The file in the skin folder, `.tga` or `.dds`. File name only, no path | `to:t="f_5a_inside.tga"` | [Wiki]; local survey: no `to` line has a `/` |
| `set_tex` block | Fixed camouflage for the camouflage shader. On tanks it keeps decals working. Needs `param` | `set_tex{ from:t="m1a1_abrams_body_c*" to:t="m1a1_abrams_body.tga" param:t="camo_skin_tex" }` | [Wiki]. Not seen in any local aircraft skin; on aircraft not confirmed in game |
| `param` (in `set_tex`) | Which shader slot gets the texture. "Required parameter for set_tex, it won't work without it" | `param:t="camo_skin_tex"` | [Wiki] |

Notes:

- The scalable (tiling, rotatable) camouflage made with `replace_tex` on a camo texture is for tanks.
  "Aircraft: a scalable skin is impossible; only fixed." [Wiki] So on an aircraft every `replace_tex`
  replaces a whole UV-mapped texture.
- One folder can hold several `.blk` files, one per plane, sharing textures. Local survey: `MiG21J_blue`
  has 10 (`mig-21_bis.blk`, `j_7d.blk` and others) and `FG1` has 2. Market rules allow only one `.blk` per
  archive. [Wiki] Whether the game lists such a folder for every plane named is not confirmed in game.
- Several lines may point to one file. Local survey: `FG1/f-4k.blk` maps `f_4k_c_dmg*` to
  `f_4m_fgr2_c_dmg.dds`.
- No other keys (tiling, UV offset, color tint, decal slots) were found in [Wiki] or in any local `.blk`.

## 5. Parts and stores by type

How the game builds a loadout, tested locally with
`$W cat "$WT/aces.vromfs.bin:gamedata/flightmodels/saab_jas39c.blk"` and the weapon `.blk` files it names:

- Pylons, launchers and some pods are **nodes of the plane model**. The plane `.blk` hides them all
  (`HideNodes`) and each loadout shows the ones it needs (`ShowNodes`, for example `lavett_74_002_bol_451`,
  `pylon_lantirn`, `litening_2_pod`). Their textures are found by exporting the plane model.
- Missiles, bombs, rockets, drop tanks and containers are **separate models**. Each weapon `.blk` names one
  with `mesh:t=` (for example `drop_tank/sw_1100_gal_fuse_saab_jas39.blk` has
  `mesh:t="sw_1100l_drop_tank"`). Their textures are found by exporting that model from
  `content/base/res/aces.grp`, or `aircrafts/air.grp` when it is not there. [DWD]
- Either way the template does not list them: each needs its own `replace_tex` line and texture, or it keeps
  the stock paint next to the skin. [DWD]

| Store type | How its textures are found | Replacing confirmed? |
|---|---|---|
| Missiles | Separate model from the rocket gun `.blk` `mesh`. Tested locally: `rocketguns/swd_rb74.blk` has `mesh:t="us_aim_9l_sidewinder"`. Two missiles can share one texture (R-27R/T) [DWD] | Yes, in game [DWD: "stores and drop tanks pick up the skin"; this ticket's brief: "DWD confirmed in game that drop tanks and missiles pick up `replace_tex` entries"] |
| Bombs | Separate model from the bomb gun `.blk` `mesh`. Tested locally: `bombguns/us_1000lb_mk_83_ldgp.blk` has `mesh:t="us_1000lb_mk_83_ldgp"`. Guided bombs carry the seeker on its own texture [DWD] | Built and installed in the Devil Company Gripen skin (`grep us_1000lb "$WT/UserSkins/O0PS-Devil-Company-saab_jas39c_south_africa/"*.blk`); a bomb on its own not confirmed in game |
| Rockets | Unguided rockets: separate model from the rocket gun `.blk` (`su_s_24_rocket` [DWD]). Rocket pods: a container `.blk` with its own `mesh`; tested locally `containers/swd_arak_m70b.blk` has `mesh:t="rakkaps_m70"` | Rocket `su_s_24_rocket` is in the installed Devil Company Bison skin (`grep su_s_24_rocket "$WT/UserSkins/O0PS-Devil-Company-mig-21_bison/"*.blk`); not confirmed in game on its own |
| Drop tanks | Separate model from the `drop_tank/*.blk` `mesh` (tested locally, above) | Yes, in game [DWD] |
| Countermeasure pods (BOL, chaff, flare) | Three kinds. BOL rails: plane model nodes with their own texture (`bol_451_container` on the Gripen; tested locally, Gripen export). Pod stores: a container with its own `mesh`; tested locally `containers/us_an_ale37a_pod.blk` has `mesh:t="phimat_container"`. Built-in flare launchers: a rocket gun with no model of its own (`countermeasure_split_launcher_jet_bol.blk` has no `mesh` line, tested locally) | `bol_451_container` is in the installed Devil Company Gripen skin (local survey); not confirmed in game on its own. Pod stores not tried |
| Gun pods | Plane model nodes, not a separate model. Tested locally: the F-5E FCU loadout `gau_5a_gunpod` shows node `us_gpu_5a_pod_001` and fires `cannonGAU_13A.blk`, which has no `mesh`. Texture on the plane model (`us_gpu_5a_pod_c` on the F-5E, `mig_21_bison_gsh23l` on the Bison) | Built and installed for the F-5E and Bison (local survey, Dragon Crew F-5E `.blk`; `planes/mig-21_bison.json`); not confirmed in game on its own |
| Targeting pods | Plane model nodes. Tested locally: the Gripen loadout `litening_pod` shows `litening_2_pod`, and `equipment/gr_litening_pod_targeting_pod.blk` has `mesh:t="empty_mesh"`. Texture `litening_2_pod_c` on the plane model | Built and installed in the Devil Company Gripen skin (plain black; local survey, [DWD]); not confirmed in game on its own |
| Pylons and launchers | Mostly plane model nodes with their own textures (`saab_jas39c_pylon1`, `lau_7`, `lavett_71`, `lavett_75_launcher`; tested locally, Gripen export). Some racks are container models in other packs (`alkan_tsc`, `us_bru61` in `aircrafts/air.grp`) [DWD]; tested locally: `containers/sw_tcs_saab_jas39_500lb_mk_82.blk` has `mesh:t="alkan_tsc"` | Built and installed in the Devil Company Gripen and Bison skins (local survey); the operator signed off both skins in game [DWD], but pylons were not checked on their own |

Other airframe parts that need their own lines: inner structure seen through control-surface gaps (for
example `saab_jas39a_inside`, `f_5a_inside_a`), or stock grey shows there. [DWD]

## 6. What cannot be changed

| Item | Why | Source |
|---|---|---|
| Geometry (shape, parts, antennas, which pylons show) | A skin is only textures and a `.blk` that swaps textures; no key touches meshes or loadout nodes | [Wiki] (lists only textures and `.blk`); local survey: no other keys |
| Canopy and light glass | Most glass materials have no texture to replace (`dynamic_glass_chrome` with an empty texture slot); one light glass has `headlight_glass_c` | Tested locally: Gripen glTF materials (Python dump of `materials`); [DWD] "Glass and untextured parts cannot be painted". One downloaded skin replaces `empty_glass`; effect not confirmed in game |
| Untextured parts | Same: nothing to replace | [DWD]; tested locally (Gripen export, `dynamic_null` material) |
| How finish looks beyond the four channels | Only color, smoothness, metalness and normal detail. No glow, no animation, no color shift | [DWD; brain row 79] |
| Game decals (player-placed decals) | On tanks, a `replace_tex` skin "is impossible to use decals with it" and decals need `set_tex` with `camo_skin_tex` | [Wiki], tank context. For aircraft skins not confirmed in game |
| Tiling or rotating the camouflage | Aircraft skins are fixed only | [Wiki] |
| What other players see | A user skin is local only | [Wiki] |
| The pilot | The pilot is a separate character model named in the plane `.blk` (`model:t="usaf_pilot_1985_2011_jhmcs_char"` on the Gripen) and its textures are not in the template | Tested locally (`$W cat ... saab_jas39c.blk`). No source says whether `replace_tex` reaches it; not tried |
| Cockpit interior and engine flame for the market | "Not allowed" for market skins | [Wiki]. For a user skin they are ordinary textures (`saab_jas39a_interior_c`, `jet_flame`, tested locally) and downloaded skins replace the flame; not confirmed in game |

## 7. Option, Game allows it, Kit supports it today

"Kit" is `scripts/design.py` and `scripts/livery.py` at this commit. Rows marked no or partly are the gap
list for later work.

| Option | Game allows it | Kit supports it today |
|---|---|---|
| Airframe color texture (`<prefix>_c`) | Yes [Wiki] | Yes |
| Airframe packed normal map (`_n`) with own smoothness and metalness | Yes [Wiki] | Yes |
| Normal map named after another variant | Yes (template) | Yes (`normal` key in the plane file) |
| Size larger than the template | Yes [DWD] | Yes (`size` key) |
| Free choice of colors and finishes (any color, flat to gloss, metallic) | Yes [Wiki] | Partly: any color and finish per slot of the design file ([design-file.md](design-file.md)); no free per-area finish |
| Patterned base (camouflage, texture, fade) | Yes, any texture [Wiki] | No: `design.py` stops on a base texture or fade |
| Custom normal detail (new panel lines, rivets, raised art) | Yes, normal channels [Wiki] | Partly: keeps and lightens the game's own panel lines, adds none |
| TGA output | Yes [Wiki] | Yes |
| DDS output (smaller files) | Yes, recommended [Wiki] | No |
| Inverted roughness encoding in R | Required for the market [Wiki]; user skin not confirmed | No |
| `_a` textures (alpha cut-out) | Yes (local survey) | Yes (`tex` key on a part) |
| Damage textures (`_dmg`) | Yes, but replaced by damage decals on PC [Wiki] | No |
| Propeller disc (`_rottex`), gunfire, afterburner flame | Seen in downloaded skins; not confirmed in game | No |
| Inner structure and cockpit textures | Yes (same `replace_tex`) | Partly: inner structure yes, listed by hand in `parts`; cockpit and seat no |
| Missiles | Yes, confirmed in game [DWD] | Yes, found by `stores.py`; own look (`stores.missile`) |
| Bombs | Yes (same mechanism) | Yes, found by `stores.py`; own look |
| Rockets and rocket pods | Yes (same mechanism) | Yes, found by `stores.py` (rocket pod containers too); own look. Rocket pods not confirmed in game |
| Drop tanks | Yes, confirmed in game [DWD] | Yes, found by `stores.py`; own look |
| Countermeasure pods (BOL, chaff, flare) | Yes for textured pods | Yes, found by `stores.py`; own look. Separate pod stores not confirmed in game |
| Gun pods | Yes (plane model texture) | Yes, found by `stores.py`; own look |
| Targeting pods | Yes (plane model texture) | Yes, found by `stores.py`; own look (`"store": false` still forces plain) |
| Pylons and launchers | Yes | Yes, found by `stores.py`; own look each |
| Finding every part and store texture automatically | n/a | Yes for stores, pylons and pods (`scripts/stores.py`); inner structure is still listed by hand |
| Different look per store type (for example tanks one color, missiles another) | Yes, each texture is separate | Yes: color, finish, nose color and nose length per type ([design-file.md](design-file.md)) |
| `set_tex` with `camo_skin_tex` | Yes for tanks [Wiki]; aircraft not confirmed | No |
| Several planes in one skin folder (one `.blk` each) | Seen in downloaded skins; not confirmed in game | No |
| Game decals on top of a user skin | Not confirmed for aircraft | No (the kit paints its markings into the texture) |
| Visible to other players | No [Wiki] | No |
| Geometry, glass, untextured parts | No | No |
