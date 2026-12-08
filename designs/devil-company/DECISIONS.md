# Devil Company: decisions

Every design decision for this skin, newest first. One dated line per change: the version it made, what
changed and who asked. A change to the look means: edit `design.json`, raise its `version`, add a line
here. Nothing else holds design decisions. Nothing is added, dropped or changed without the operator
saying so, in words, on a ticket.

## Changes

- 2026-12-08, version 2: stores slot split by store type. Look unchanged: missiles, bombs, rockets and
  drop tanks black with red noses; pylons, launchers, gun pods, countermeasure pods and targeting pods plain
  black. The MiG-21 Bison color and store TGAs build to the same sha256 as version 1. Asked by the
  operator (ticket #10).
- 2026-12-08, version 1: moved from the picker JSON (`devil-company.json`, picker format 3) to
  `design.json`. Look unchanged: the color TGAs of the MiG-21 Bison and Gripen C build to the same sha256
  as before. Asked by the operator (ticket #7).

## Locked look (operator, 2026-12-08: "THATS THE STUFF ... set in stone", signed off on the Gripen C and MiG-21 Bison)

- 2026-12-08: every plane gets exactly this look; skin name `O0PS-Devil-Company-<plane>` (letter O, then
  zero).
- 2026-12-08: base jet black `#050506`, metallic; no texture, no fade, no second shade.
- 2026-12-08: game panel lines lightened a little (+5); weathering 0.12, fine grime only.
- 2026-12-08: main color Devil Company red `#9e1b22`, satin. The dark blood red accent `#5e0d12` is not
  used by any marking.
- 2026-12-08: wings carry Hadrian's seraph wings: feathers in ghost black with thin red outlines and shafts
  (1 cm), fitted to each wing outline, on the canards too. One clean set of lines: a feather hides the
  lines under it. Feathers stop behind the leading-edge stripe and short of the wingtip.
- 2026-12-08: the same seraph wings on the underside, same look as the top.
- 2026-12-08: a red labyrinth (Greek key) stripe along each wing leading edge, top and bottom, on the
  smoothed edge line, ending before the tip.
- 2026-12-08: fin: the devil capering with a raised trident, solid red on black, in a shield with a
  labyrinth border on the sides and base and an open top, red frame 2.5, size 1.55, fitted inside each fin
  outline. No slashed zero, no fin tip, no band, no number.
- 2026-12-08: by the pilot: "0OPS" (slashed zero) over "DEVIL COMPANY", Castellar, red, size 1.2, under the
  canopy on both sides, 5 red trident kill marks above. Decals are primary: nothing may sit on top of them;
  move lettering off glass or untextured parts in the plane file.
- 2026-12-08: motto "THE SWORD," on the left wing back and "OUR ORATOR" on the right, Castellar, red, size
  1.15, cut out of the feathers with a black halo. Both halves the same letter size, mirror images,
  centered on their wing, ahead of the flap, aileron or elevon hinge line; shrinks to stay inside the wing.
  Never slide or shrink one half alone.
- 2026-12-08: nose cone red, whole cone, metallic like the body (not flat); pitot red; exhaust nozzle red,
  metallic like the body.
- 2026-12-08: no wingtip and no tailplane bands; tailplanes plain black.
- 2026-12-08: stencils: full set (no step, rescue, danger, fuel, jet intake) in light grey.
- 2026-12-08: stores: missiles, bombs and tanks black with red noses (front 14% of the store model); sensor
  pods with glass windows (Litening) plain black, set per plane with `"store": false`.
- 2026-12-08: not painted: canopy glass, tyres and wheels, glass lights. No cheat line, no anti-glare
  panel, no intake markings, no fuselage side art.

## Dropped (do not bring back without the operator)

- Red dragon versions.
- The plumage pattern over the whole top, its spine panels and its sword.
- The sketch-wing changes.
- The splinter texture and the anti-glare patch.
- The slashed-zero shield on the fin.
- White trim.
- Flat satin red on the nose cone and nozzle.
- A motto slid, shrunk or respaced on one wing only.

## Open

- 2026-12-08, operator: in game sunlight the metallic black and the red feathers reflect so much that the
  feather detail is hard to see. Wanted: slightly different tones so the detail separates, keeping the
  colors. Start with a preview sheet of 3-4 options and let the operator pick before changing
  `design.json`.
