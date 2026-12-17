# Weapon rebuilds, one at a time (2026-12-13)

keter: recreate all the weapon models individually, so each gets a really good model.

- One weapon per round: rebuild, show first-person and third-person shots, take feedback, then the next.
- Proposed order (Claude's, open to change): shotgun, sniper, grenade launcher with its grenade, bat, AK.
- Bar: the photo statue (2026-12-11-selfie-statue.md). Parts flush, rounded edges, worn paint, no floating or clipping parts.
- Kept for every gun: muzzle, sight line, moving parts' pivots, grip, so animations and aiming don't change.
- How: each rebuilt gun has its own file in `assets/source/weapons/weapons_py/` built on `gunkit.py`, and is listed in
  `REBUILT` in `weapons.py`. Colors and wear are vertex colors on `vcol_gun` / `vcol_gun_metal`, switched on at import by
  `weapon_post_import.gd`. `audit.py` finds gaps, floating parts, clipping and z-fighting; up to 100,000 triangles a gun.

## Hollow parts (keter, 2026-12-14)

"I would like hollow parts to actually be hollow, and just look at how other games handle that (like weapon barrels)". Barrels, muzzles, launcher chambers and tubes get a real wall and an inside surface on every gun. Check how other games model them before building each gun.

## Look and wear, every gun (keter, 2026-12-14: "go all recommended")

| Topic | Decision | Not chosen |
|---|---|---|
| Cartoon shader | **Crisp**: a clear line between light and shade, a brighter band, a cool shadow side, a thin rim, a painted highlight on steel | the two softer / stronger sketches |
| Wear | **Medium**, placed by the generator: edges, grips, round screws and ports | light, heavy |
| Shotgun shape | **Refine the shape from PR 93** | a new silhouette |

- Shader: `player/gun_paint.gdshaderinc`, shared by your own gun (`view_model.gdshader`) and the ones others hold
  (`gun_paint.gdshader`). Hands and held items keep plain light.
- Two exports per gun from one generator: `assets/models/weapons/<id>.glb` (yours, up to 100,000 triangles) and
  `assets/models/weapons/world/<id>.glb` (what others see, up to 16,000; `LITE` in `gunkit.py`).
- Shots for each round: `tests/tools/weapon_map_shots` (small map, day / dusk / night), `look_test/gun_sketch` (close-ups).

## Model only for now (keter, 2026-12-14)

"for these models dont worry about animations or hand placement, just model and we can update it later". Rounds don't fix or tune animations, hand holds or the third-person front hand; those are updated after the models. Keep the muzzle, sight line and moving-part names so the guns still work in game.

## Every gun made individually (keter, 2026-12-14)

"lets make sure everything is individually made so everything good equally good and high quality". Every model, gun and effect gets its own hand-tuned work and its own quality check, not one shared generic setup. For the guns: hold, aim, wear spots, details and triangle budget are tuned and looked at per gun. Shared code (`gunkit.py`, the crisp shader) stays as tools, never as the finished look.

## Sniper shape (keter, 2026-12-14)

**B, pipe frame**: a short painted steel frame, bent-pipe stock, slotted tube round the barrel, a bigger magazine, a wide two-chamber muzzle brake. Not chosen: A (carved thumbhole stock), C (hunting rifle with an oil-can silencer).

## Every part named and labeled (keter, 2026-12-15)

"also make sure every part is categorized and labeled, so for animations they know what would move". Every rebuilt gun is split into named parts: `Fixed_*` never moves, any other name moves and has its origin at its pivot; each says how in its custom properties. List and rules: `docs/art/weapon-parts.md`.

## Launcher shape and grenade (keter, 2026-12-15: "build B")

**B, pipe launcher**: a welded plate box, a drum of six pipes on a swing-out arm, drain-pipe barrel with bolted flanges, hammer-handle front grip, shovel-handle stock. Its grenade is a **tin can bomb**. Not chosen: A (riot revolver with fat shells), C (blunderbuss with iron ball bombs).

## Bat shape (keter, 2026-12-15: "go B")

**B, saw blade**: the wooden bat with a circular saw blade let into a slot in its barrel, turning on a bolt between two bent steel cheeks, a clamp at each end of the slot, leather strap. Not chosen: A (nails and barbed wire), C (sawn-open metal bat with rebar spikes).

## Rifle shape (keter, 2026-12-15: "go B")

**B, scrapyard rifle**: a stamped AK receiver, vented blue sheet-steel hand guard with a hose clamp, plate-steel skeleton stock with a wrapped comb and a tire-rubber pad, pronged muzzle, two magazines taped together (one since 2026-12-15, `2026-12-15-animation-redo.md`). It keeps the clean red dot (`2026-12-10-ak-red-dot.md`): same sight line, in an open frame with two horns since the same day. Not chosen: A (refined classic with full blue stock), C (heavy rifle with a drum and wooden front grip).
