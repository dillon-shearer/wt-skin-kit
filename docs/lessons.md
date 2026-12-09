# Lessons

Every trap found so far, one short entry each: what you see, why, and what to do. Most came from the DWD
repo, where the first two planes were built. When a plane ticket finds a new one, add it here, and add the
plane to "Planes built" at the end.

## Look and paint

**Letters missing a stroke ("CRATOR" for "ORATOR").**
Why: the letter sits on the gap between a flap and an aileron.
Do: nothing per plane. The motto is placed ahead of the hinge line (`wing_flaps` in `picker.py`,
`drawWingMotto` in `picker.html`). Never slide one half of the motto to dodge a gap: the halves then sit in
different spots on each wing.

**The motto sits on a swept flaperon (Su-30MKK).**
Why: `wing_flaps` first looked only for flaps less than 1.2 m long in X, and a swept flaperon spans about 2 m.
Do: nothing per plane. `wing_flaps` also finds a swept flap whose aft edge is on the trailing edge and whose
chord is under 1.5 m, in 0.25 m slices. Check in the top view that the motto sits ahead of the hinge line.

**Motto halves of different sizes, or one running off the wing.**
Why: the two halves have different lengths.
Do: nothing. Both halves now share the smaller size and stay inside the wing.

**A doubled pattern: a second, dull red feather layer.**
Why: a "ghost" fill writes only smoothness and metalness, not color, so lines under it still show in the
color map.
Do: the seraph fills now erase the color under them. On any doubled pattern, look at both
`out/design/<plane>/<layer>_c.png` and `_m.png`.

**The leading-edge stripe zigzags at the tip or at a dogtooth.**
Why: the wing outline measured from the mesh has jags there.
Do: use the smoothed edge (`geo.LEs` in `picker.html`) and stop short of the tip.

**V-shaped kinks in the leading-edge stripe.**
Why: panel seams, fences and pylon roots leave one-row notches in the measured outline.
Do: nothing. `clean_stations` in `fit.py` replaces rows more than 0.05 m off a 9-row median, on wings,
canards and tailplanes.

**Wing art stops well short of the wingtip.**
Why: the outline was trimmed at the wingtip launch rail.
Do: do not trim the outline at a rail. The operator rejected it on the Gripen (ticket #11).

**A flat red part next to metallic black looks like crayon.**
Why: a flat finish next to a shiny one.
Do: red parts that stand alone (nose cone, nozzle) take the base finish.

**A marking renders grey and cannot be painted.**
Why: it sits on glass or an untextured part (empty texture, a `*glass*` material). A skin cannot reach them.
Do: move the marking in the plane file. Look for glass under every marking.

**The contact sheet shows launch rails but no missiles.**
Why: missiles, bombs and tanks are separate models. The sheet loads only the plane.
Do: render one store on its own (see "Check a store" in [new-plane.md](new-plane.md)).

**A colored ring around the MiG-21 intake.**
Why: a plain nose box around the intake shock cone also catches the intake lip.
Do: set `"whole": true` on the `nose cone` box. It paints only parts fully inside the box.

**Stock numbers or roundels show as dark ghosts.**
Why: weathering is taken from the stock texture, which carries them.
Do: nothing. `design.py` masks strong edges. If one still shows, lower `weathering`.

**Lettering reads backwards on one side, or gets paint from both sides.**
Why: mirrored UVs. Parts of a plane share texture space, so one texel shows on both sides (on the Bison: the
nose sides ahead of X 4.75 and pieces of the spine).
Do: `design.py` leaves up to 2% shared texels plain under side markings and stops above that. Then move the
marking. Under the canopy has worked on every plane so far.

**A guided bomb gets a red nose only on its seeker.**
Why: the seeker is its own texture.
Do: nothing. Expected.

**Metallic black looks grey in the render, and the canopy has a white streak.**
Why: the studio light. Metallic black reflects the light dome at grazing angles, and any dielectric black
reads as dark grey (about 50 of 255). The canopy reflects the light along its frame.
Do: nothing. That is not paint. Judge shape and placement on renders; judge color, gloss and metal in game.

**Feather detail hard to see in game sunlight.**
Why: metallic black and red both reflect a lot.
Do: change tones only with the operator's yes, from a preview sheet of 3 or 4 options. Version 3 and 4 of
Devil Company did this.

## Templates and textures

**The template is one flat grey, or 64 x 64 pixels.**
Why: the game's template color is a flat grey (RGB 80, 82, 80) or a small blurred dump of the stock camo
(Gripen C, Su-30MKK). Its normal map is flat.
Do: nothing in the code: the skin is built from the game's own textures and never smaller than the game's
`<prefix>_c`. Set `"size": [4096, 4096]` in the plane file when the template is small. Never ship the
template's flat normal map: it erases the panel lines in game.

**The normal map name is not `<prefix>_n`.**
Why: some templates replace a normal map shared with another version of the plane (F-5E FCU: color
`f_5e_fcu_thailand_c*`, normal `f_5e_aidc_n*`).
Do: set `normal` in the plane file to that name.

**A part texture does not end in `_c`.**
Why: some textures end in `_a` (an alpha cut-out), like `f_5a_inside_a`.
Do: give the part a `tex` key with the full name.

**Stock grey shows at control-surface gaps.**
Why: inner-structure textures are separate and not in the template.
Do: add them to `parts` by hand (`saab_jas39a_inside` on the Gripen). `stores.py` leaves them out.

**Pylons, pods or tanks keep the stock camo next to the black skin.**
Why: each has its own texture, and the template does not cover them.
Do: list every one in `parts`. `python scripts/stores.py <plane>` does this. The operator confirmed in game
that stores and drop tanks pick up the skin this way.

**Gear doors show stock grey on the underside.**
Why: a `keep` box around the whole landing gear also keeps the doors.
Do: box only the tyres.

**One nozzle red, the other left stock (twin engines).**
Why: the build and the preview paint only the first `keep` box whose `what` holds "nozzle".
Do: one box around both nozzles (Su-30MKK: X -6.9 to -5.6, Y -1.85 to 1.85).

**No wheels in the stock render, so no spot for the tyre `keep` boxes.**
Why: some meshes hold the gear stowed in its bays (F-16A Netz). `keep` keeps only primitives fully inside a
box, so a guess catches nothing or the wrong part.
Do: list the mesh primitives with their bounds (glTF is X, Z up as Y, side as Z) and box the tyre primitives,
found by their dark stock color. The preview also skips `_inside` textures, so speed brakes there show
stock grey; the build paints them.

**The build runs out of memory: "Unable to allocate ... GiB" right after the fragments line (Su-33).**
Why: the model holds tiny marker cubes (1 cm) whose every face is mapped over the whole texture, so each
face covers all texels. The log shows far more fragments than texels.
Do: nothing per plane. The main skin bake drops triangles under 0.01 m2 that cover a tenth of the texture or
more (`marker_tris` in `livery.py`). Part textures keep them, so built parts stay as built.

**The nozzle color shows only inside the tailpipe (F-5E FCU).**
Why: `keep` takes whole mesh parts. On the F-5E the outer nozzle ring is part of the large tail part, so only
the inner petals are separate parts the nozzle box can catch.
Do: nothing. Box the petals; the ring keeps the base paint.

**Side lettering runs into a probe or fairing on one side only (F-5E FCU).**
Why: the refuelling probe fairing is on the left side only, under the canopy.
Do: move `lettering` and `kill_marks` below it, at the same height on both sides.

**`wt-unpack model` says a store is not found.**
Why: some stores are not in `aces.grp` but in `aircrafts/air.grp` (`alkan_tsc`, `us_bru61`, `b_8m`).
Do: `stores.py` looks in both. By hand, try `air.grp`.

**`wt-unpack cat` says "not found in archive".**
Why: archive paths are lower case, but flight model files write some in mixed case.
Do: lower-case the whole path.

**`check.py` fails on non-ASCII text after you set up wt-unpack.**
Why: `check.py` scans ignored folders too, and the wt-unpack sources hold non-ASCII text.
Do: install it with `cargo install --root tools/wt-unpack`, as in the README. Never clone its source into
the repo.

## Tools and process

**An odd render you cannot explain.**
Why: unknown.
Do: test, do not guess. Rebuild with one layer zeroed (patch `design.apply_layers` in a scratch script
outside the repo) and compare.

**Blender exits 0 although the script failed.**
Why: `--python-exit-code 1` came after `-P` (`--python`).
Do: put `--python-exit-code 1` before `-P`.

**The PC runs out of memory.**
Why: two builds or renders at once.
Do: one build or render at a time.

**A fresh checkout cannot build.**
Why: `models/`, `templates/`, `tools/` and `out/` are not in git: they hold game files or build output.
Do: build wt-unpack, copy the template, extract the plane and run `stores.py` (it extracts the stores), as in
the README's worked example.

**`stores.py` changed the plane file.**
Why: it rewrites the `parts` list. Parts already there keep their place and keys; new ones are added.
Do: if you only wanted the meshes, `git checkout planes/<plane>.json` afterwards.

**The build refuses: "template_* folders are the game's templates".**
Why: you passed `template_<plane>` instead of `<plane>`.
Do: drop the `template_` part.

**A design decision was lost between sessions.**
Why: it was only said in chat.
Do: write it into `design.json` and its `DECISIONS.md` in the same turn.

**A finished plane changed when another plane was being worked on.**
Why: a one-plane fix went into shared code, and the other plane was rebuilt and reinstalled without asking.
Do: see the rules in [SKILL.md](../SKILL.md). One plane per ticket; shared look changes need the user's yes.

**Many slow review rounds.**
Why: each round ran the full build and Blender (about 4 minutes).
Do: review in the preview (a few seconds) and read `sheet.png`. Build once, after the user approves.

**Markings disappeared between rounds.**
Why: an agent dropped markings the user never asked to drop.
Do: never add or drop a marking the user has not named. Compare each new sheet with the last approved one.

**Two names that look alike: "0OPS" and "O0PS".**
Why: Devil Company's lettering on the plane reads "0OPS" (zero first); its skin folder name is "O0PS" (letter
O first). It was asked three times in DWD.
Do: settle a name once, write it in `DECISIONS.md`, and copy it from there.

**Which extractor.**
`wt-unpack` (https://github.com/patodois/wt-unpack, rev `e2ef494`, v0.5.1) built cleanly, reads the packs in
place, exports glTF with correct UVs and writes the game's textures as PNG. Other tools were not needed. It
exports every plane with the nose to +X and the top to +Z, which `render.py` expects.

## Planes built

Plane tickets add a row here.

| Plane | Template | Size | Model and pack | Normal | Fin badge | Lettering, kill marks | Nose cone | Pitot | Nozzle | Wing root, tip | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gripen C (South Africa), `saab_jas39c_south_africa` | 64 x 64 | [4096, 4096] | `saab_jas39c`, `aircrafts/air.grp` | `saab_jas39c_n` | [-3.95, 1.75], height 0.5 | [5.139, -0.118], [5.439, 0.062]: 0.15 m aft of the first spot so "DEVIL COMPANY" clears a glass light strip (X 5.6 to 5.79, Z -0.26 to -0.21) | Radome seam X 6.58 | X 8.2 to 9.26, Z -0.45 | X -5.9 to -5.0 | 1.116 m, 4.316 m; canards 1.116 to 2.296 m | Delta with canards: canards take the wing art. Tyres main X 0.75 to 1.42, nose X 3.55 to 3.93. Litening pod plain (`"store": false`). 23 store models, all in `aces.grp` except `alkan_tsc` and `us_bru61` (`aircrafts/air.grp`) |
| MiG-21 Bison, `mig-21_bison` | 4096 | template | `mig_21_bison`, `aircrafts/ussr_mig_21.grp` | `<prefix>_n` | [-4.80, 1.65], height 0.5 | [3.6, 0.2], [3.9, 0.38] | Intake shock cone, `whole` box X 6.2 to 7.8 | X 6.95 to 8.6, Z 0.3 to 0.45 | Petals X -5.1 to -4.7 | 0.573 m, 3.573 m | Delta with tailplanes: tailplanes plain black. Flap hinge about 0.75 m ahead of the trailing edge. Mirrored UVs on the nose sides ahead of X 4.75 and spine pieces |
| F-16A Block 10 Netz, `f_16a_block_10_netz_mod` | 4096 | template | `f_16a_block_10_netz_mod`, `aircrafts/usa_f_16.grp` | `<prefix>_n` | [-5.0, 2.0], height 0.5 | [4.23, 0.29], [4.53, 0.47] | Radome seam X 6.28 | X 8.0 to 8.54, Z -0.28 to -0.15 | Petals X -6.3 to -5.25 | 1.091 m, 4.691 m | Wingtip AIM-9 rails typed `launcher`, plain black; outline not trimmed. Gear stowed in the mesh: tyres main X 0.01 to 0.68, nose X 1.72 to 2.2. Centerline 300 gal tank (tank and pylon in one texture) typed `drop_tank`. `f_16a_block_10_inside` added by hand. 24 parts |
| Su-30MKK, `su_30mkk` | 64 x 64 | [4096, 4096] | `su_30mkk`, `aircrafts/air.grp` | `<prefix>_n` | [-4.4, 2.2], `y` 2.19, height 0.5: outer face of each fin | [5.8, 0.55], [6.1, 0.73]: under the rear cockpit, canopy glass from X 4.91 | Radome seam X 10.32 | X 12.95 to 13.85, Z -0.65 to -0.4 | One box round both engines, X -6.9 to -5.6 | 2.076 m, 7.236 m | Twin fins and twin engines. Swept flaperon Y 2.16 to 5.34, chord about 1.3 m. Nose wheels X 6.8 to 7.46 kept; the main gear on the skin texture is doors and struts. 55 parts: `su_27sm_inside` added by hand; cockpit textures (`su_30mk2v_venezuela_blister`, `su_30sm_1`) and propeller masks left out. Stores in `aces.grp` except `b_13`, `b_8m`, `mbd3_u6_68` (`aircrafts/air.grp`) |
| F-5E FCU (Thailand), `f-5e_fcu_thailand` | 4096 | template | `f_5e_fcu_thailand`, `aircrafts/usa_f_5.grp` | `f_5e_aidc_n` | [-4.75, 1.35], height 0.5: the kit fits it to the upper fin | [3.2, 0.08], [3.5, 0.26]: below the left-only refuelling probe fairing (bottom Z 0.34) on both sides | Radome seam X 6.6 | X 7.9 to 8.3, Z -0.13 to -0.10 | Petals of both engines, X -6.0 to -5.8; the outer ring is part of the tail and stays base | 0.8 m, 3.9 m (wing parts end at Y 3.91) | Wingtip launch rails are on the main texture (Y 3.88 to 4.0), not wing; the outline stops at them, so they stay plain black. Gear stowed in the mesh: main tyres X -1.14 to -0.59 lying flat, nose tyre X 4.95 to 5.34. `f_5a_inside` (`tex` `f_5a_inside_a`) added by hand; `aero_5a` racks unclassified, plain base. 21 parts, stores in `aces.grp` except `aero_7a` and `lau_10a` (`aircrafts/air.grp`). One preview round, one build |
| Su-33, `su_33` | 4096 | template | `su_33`, `aircrafts/air.grp` | `<prefix>_n` | [-4.4, 2.2], `y` 2.19, height 0.5: outer face of each fin, as on the Su-30MKK | [7.4, 0.58], [7.7, 0.76]: under the single canopy, glass X 6.51 to 9.83, sill Z 0.83 | Radome seam X 10.25 | X 13.0 to 13.85, Z -0.6 to -0.3 | One box round both engines, X -6.9 to -5.6 | 2.075 m, 7.235 m; canard tips 3.215 m | Canards take the wing art. Template is full size (game `su_33_c` is 2048). Gear stowed in the mesh: nose wheels the only round primitive, X 7.11 to 7.73. Four 1 cm marker cubes mapped over the whole texture broke the bake (see above). 31 parts: `su_33_inside` added by hand. Stores in `aces.grp` except `b_13`, `b_8m`, `mbd3_u6_68` (`aircrafts/air.grp`) |
