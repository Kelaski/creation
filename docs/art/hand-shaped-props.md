# Hand-shaped props: how the small map's models are redone

Started 2026-12-18 (`docs/decisions/2026-12-18-small-map-asset-redo.md`). Every asset is made on its own, to the same standard. `car_a` (the red sedan) is the benchmark: match its level of shape, detail and wear. Style rules: `docs/art/style-kit.md`.

## The steps, for each asset
1. **Look.** The current model in the map, its scene, its collision, every check that names it, and the photos in the private reference repo (`Documents/creation/reference/small-city/`). References are a guide, never a copy.
2. **Three sketches.** Three different shapes, quickly blocked out in Blender and rendered side by side (`tools/blender/model_shots.py`). Build the one that fits the rules best, keep the picture of all three so keter can swap.
3. **Build** in a generator (`tools/blender/gen_here.py` runs it against this checkout). Never edit a `.glb` or `.blend`.
4. **Look again,** from every side and close up, in Blender and then in the map by day and at night (`tests/tools/map_prop_shots.tscn`). Fix what you see. Two or three rounds are normal.
5. **Checks:** 0 `FLOAT` and 0 `ZFIGHT` lines from the build, then the headless checks that name it, `zfight_check`, `art_audit_check` and `prop_audit_check`.

## What good means
- One continuous skin for anything smooth (a lofted or swept shell with openings cut through it), not piled boxes and hulls. Round things have enough sides that no flats show: 8 for a bolt, 24 to 36 for a wheel or a lamp.
- Parts are separate where the real thing has a seam, and seams are real gaps with something dark behind them. No holes you can see through, no floating or clipping parts. Anything mounted on a surface follows its curve and slope.
- A clear silhouette with a cartoony push, the story in two or three big damages (a smashed window, a flat tire, a hanging bumper), small clutter only where an eye rests.
- Wear sits where it would: sun-faded on top, rust from edges, arches, seams and under drips, dust where it gathers. Regions have smooth curved edges (`paint_rules`). No even sprinkling.
- Vertex colors look much paler in the game than in the palette file. Judge colors in the map, and pick a darker swatch than you think.
- Our own names on signs and badges, US English, and no real brands.
- 20,000 to 70,000 triangles for a car-sized prop, 3,000 to 15,000 for small street furniture. Copies share one mesh, and Godot makes the distance versions.

## Lights
- A light sits inside its modeled fixture, never beside it or in the middle of the prop. A lamp that throws forward is a `SpotLight3D` with the real spread, a bare bulb is an `OmniLight3D`.
- Only the part that really glows uses a glow swatch (bulb, tube, lens), never the housing. Broken and dead lamps do not glow.
- Color and reach fit the fixture. Groups: `tod_interior`, `tod_street`, `tod_neon`.
- Check day and night pictures: the glow comes from the lens, and the pool of light starts at the fixture.

## Contract
Same outer size, origin, front (-Z) and collision as the model it replaces: no new perch, no new sightline, cover stays cover. Collision names end in `-colonly` or `-convcolonly`. Old meshes the code looks up by name keep their names.

## Tools
- `assets/source/street/bus_py/meshkit.py`: `loft_rings`, `revolve`, `sweep_tube`, `slab`, `plate`, `frame_ring`, `text_mesh`, `rrect`, `offset2d`, `thicken`, `paint_rules`, `N3` (noise).
- `assets/source/street/cars_py/carkit.py`: cars (`Car`, `car_skin`, `car_wheel`, `wear`, `glass_paint`), and for anything: `cut`, `opening` (cuts a hole along an outline and returns the piece), `panel_gap`, `hoop`, `densify`, `rusty`, `wrap_bar`, `trim_loop`.
- `assets/source/street/hand_py/`: one file per prop, run by `build.py` (`TRIS=20` in the environment prints where the triangles go). `handkit.py` has `skin` (any rings) and `shell`, `gap` (a panel gap), `dent`, `move`, `pipe` (really hollow), `text_on` (lettering on a curve), `blot` (a spill), `grime` and `rust_on` (wear), `fine` (before painting thin lines), `sub` and `world` (nested frames).
- `assets/source/street/cars_py/zfcheck.py`: prints flush faces as `ZFIGHT` lines instead of pushing them apart. Give two surfaces at least 6 mm, or bury one.
- `wrecks.py`: `rb` (rounded box), `bx` (turned box), `tb` (rod), `drum`, `at` (turn and move what follows).
- A palette swatch is renamed per model: `COLORS.update(roles({"b_paint": "blue"}))`.
