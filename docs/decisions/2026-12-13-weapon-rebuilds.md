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
