# Style kit: how Creation's models should look

Read this before modeling anything (buildings, street props, interiors, weapons, abilities,
characters). Decisions behind it: `docs/decisions/2026-12-08-style-kit.md`.

The look is **cartoony and stylized, like Team Fortress 2**: readable silhouettes, chunky shapes
with soft bevels, flat painted colors with soft painted light, no photo textures, no ink outlines.

## The kit files
- `assets/source/style/palette.json`: the named swatches (79, in families; the cap is 80). Blender Base
  Color values (linear), the same space as `lib.py` COLORS.
- `assets/source/style/style_kit.py`: exec it after `lib.py`, then call `use_palette()`.
  - `swatch(name)`, `trim_for(wall)`, `contrast(a, b)`, `on_palette(color)`
  - `BEVEL`, `bevel_width(cls, dims)`, `add_bevel(ob, cls)`, `apply_modifiers(ob)`
  - `paint(ob, ground_z)`: flat `bk_*` colors become vertex colors on `vcol_flat`, then
    `shade()` bakes the painted light into them. Call it on a finished, joined mesh.
    Painted faces that lie on each other get one even shade, so they don't flicker.
  - `roles({role: swatch})`: lets a generator keep its own material names
    (`COLORS.update(roles({"car_red": "red"}))`) while the color comes from the palette.
  - Detail helpers (Godot coordinates, built from `lib.py` pieces): `spaced`, `column`
    (roman / brutalist / modern), `railing` (steel / stone / concrete), `window_frame`,
    `window_grid`, `trim_band`, plus `join(objs, name)`.
- `assets/source/style/use_kit.py`: puts a generator built on `lib.py` on the kit in one line. It
  runs the kit in its own namespace (`STYLE`) and gives you `roles` and `flatten_colors(o, ground_z)`,
  which is `paint()`. `kit.py`, `detail.py`, `cars.py`, `props.py` and `signs.py` already come
  through it and paint on export: don't call `paint()` or `shade()` on their meshes again.
- `assets/source/style/style_sample.py`: builds the sample sheet (every swatch, every helper) and
  exports `assets/models/style/style_sample.glb`. `tests/headless/style_kit_check` checks it;
  `tests/tools/style_shots` photographs it.
  Its `.import` uses `street_post_import.gd`, which swaps `vcol_flat` for the shared vertex-color
  material. A model in a new folder needs an import script that does the same, or its painted
  colors import white.
- `assets/source/style/test_style_kit.py`: plain-Python checks
  (`python3 -m unittest assets/source/style/test_style_kit.py`).

## Palette rules
- Pick colors **by name** from the palette. A new color goes into `palette.json` (in a family),
  not into a generator's own `COLORS.update`.
- `art_audit_check` **fails** on a flat color off the palette anywhere in the small or medium arena.
  Guns and ability models only get a WARN line: they keep their own accent color per item.
- Saturation: accents are strong but never pure (no 1.0/0.0 channels outside the glow family).
  Big surfaces (walls, ground, roofs) stay muted; save the strong accents for small parts, signs and
  things players should notice.
- Glow swatches are for lights only (bulbs, neon, screens, exit signs) and every glowing fixture
  gets a real light (`tod_interior` / `tod_street` / `tod_neon`).
- Player body colors stay `PlayerColors.PALETTE` (decided in `2026-12-03-player-colors.md`).

## Painted light (vertex shading)
`shade()` multiplies a gray value into each face corner:
- a darker **foot** (the bottom 0.6 m fades from 72% up to full),
- a soft **top-to-bottom falloff** (90% at the bottom of the object, 100% at the top),
- darker **creases** and **undersides**, lighter **convex edges** (a painted highlight).

It costs nothing at runtime and leaves time-of-day lighting alone. It shows on flat-painted
(`vcol_flat`) surfaces. Textured `city_*` surfaces don't draw vertex color yet.

## Bevels
Every visible edge is softened. One size per asset class, never more than a quarter of the
piece's thinnest side:

| Class | Bevel |
|---|---|
| building (walls, slabs, columns, cornices) | 3 cm |
| prop (street props, furniture, signs) | 1.2 cm |
| character | 5 mm |
| weapon body / carved-in detail | 6 mm / 1.5 mm |
| ability segment | 0.8 mm |

Curved pieces shade smooth (`lib.py smooth_round`, decided in `2026-12-06-art-audit.md`).

## Outlines and trim
- **No ink outlines** (no inverted hulls, no screen-space edges). Shapes read through
  silhouette and value contrast.
- Every building gets a **darker trim band** at the roof edge and the base, and a frame or
  surround around openings (`trim_band`, `window_frame`).
- Neighboring surfaces differ in value: a wall and its trim are at least 0.15 apart in luminance
  (`MIN_TRIM_CONTRAST`); `trim_for(wall)` gives the default partner.
- Keep a clear silhouette: a varied roofline, chunky overhangs and sills, no thin fussy detail
  that turns into noise at range.

## Style notes
These notes are written so a thread can model from them without photos. Photo boards are in
`reference/` (see below).

### Small city (the small arena): run-down, lived-in
- Shapes: two- and three-story blocks, stepped parapets, awnings, fire escapes, boarded windows,
  rubble. Slightly crooked details (a tilted sign, a sagging gutter) but square main volumes.
- Palette: the wall family (cream, sky, terracotta, sage, mauve, mustard), brick, wood trims;
  rust and grime as accents; neon pink and cyan at night.
- Trim: white or brown window frames, dark base bands, cornices on the older buildings.

### Brutalist (Soviet civic)
- Shapes: massive cast concrete blocks, deep window recesses in a strict grid, heavy cantilevers,
  chamfered square piers (`column(..., "brutalist")`), big repeated fins and panels. Few, deep
  openings; strong cast shadows.
- Palette: `concrete`, `concrete_dk`, `stone_dk`; one bold accent per building (a red or teal
  mosaic panel, mustard doors); rust streaks under ledges.
- Trim: a recessed shadow gap instead of a raised band; parapets (`railing(..., "concrete")`).

### Roman columned (classical civic)
- Shapes: porticoes with columns (`column(..., "roman")`: plinth, tapered fluted shaft, capital),
  a triangular pediment, wide steps, arched windows, a balustrade along the roof
  (`railing(..., "stone")`). Symmetry around the entrance.
- Palette: `stone`, `stone_dk`, `plaster_white`, `wall_cream`; bronze/patina doors and statues;
  `roof` or terracotta for roofs.
- Trim: a cornice and a frieze band under the roof, string courses between floors, window
  surrounds with lintels.

### Modern angular
- Shapes: sloped and slanted planes, slide slopes on low roofs, big glass areas in thin steel
  frames, cantilevered boxes, thin round columns (`column(..., "modern")`).
- Palette: `plaster_white`, `steel_lt`, `steel_dk`, `concrete`; one saturated accent color per
  building (orange, teal, blue); `tube_cool` interior light.
- Trim: thin dark steel edges (`trim_charcoal`), steel railings (`railing(..., "steel")`).

### Characters, weapons, abilities
- Characters: chunky TF2-like proportions (big hands and boots, short legs, readable head),
  `character` bevel, skin and cloth from the palette's neutral/accent/wood families; body color
  per player from `PlayerColors.PALETTE`. MPFB2 is installed in Blender as a base for later
  character work; a kit helper for it comes with the next character job.
- Weapons and abilities: keep `weapons.py` / `abilities.py` accent colors per item; carve details
  into one flush surface (`2026-12-02-weapon-models.md`).

## Reference photos (`reference/`)
- `reference/` at the repo root is a separate **private** repo,
  `Kelaski/creation-reference`, cloned on each PC; the game repo ignores it.
- Folders: `brutalist/`, `roman/`, `modern-angular/`, `small-city/`, `characters/`, `props/`.
  Each photo stays under about 5 MB.
- Sync: commit and push from inside `reference`, then `git pull` there on the other PC.
- Photos are for looking at only: never copy them into the game repo, never use them as textures.
  Cloud threads can read them only after the repo is attached to the session.

## What is on the kit
The small and medium maps: buildings, rim, street props, cars, signs and interior furniture. Not yet:
weapons and abilities (their accents are per item). To move another generator over: exec
`use_kit.py` after `lib.py`, turn its `COLORS.update` / `EMIT.update` values into `roles({...})`, and
call `flatten_colors()` on its joined meshes before export, exporting the active vertex colors.
`add_bevel` is for new models; migrating changes colors and shading, not shapes.
