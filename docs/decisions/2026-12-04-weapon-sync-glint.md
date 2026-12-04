# Weapon swap seen by others, and the sniper glint — decisions

User, 2026-12-04: "Other players also don't show updated weapons when they die and switch, and add a sniper glint when a player scopes in"

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Swap on others' games (bug) | The host's respawn carries the loadout to every game. Where a player is only drawn (not the host, not their own game), `Player.set_view_loadout` holds it and swaps gun and abilities **when that respawn shows** (or at once if it already did) | Those games never run Life's respawn requests, so the old gun stayed. Swapping at the respawn means the body never shows the new gun while still dead | — |
| Glint: who sees it | **Everyone but the sniper**, while they're scoped in (aimed past the scope share, alive, not reloading or cycling the bolt). Teammates too | User (glint on scoping in); teammates **assumed** (simplest, and tells you where your own sniper is looking) | teammates find it noisy |
| Glint: look | A white-gold four-point star at the front of the scope, facing the camera, with a slight twinkle. **Brightest when you look down the scope's line** (you're the target), gone by about 35° off it, never from behind | Tells you that you're the one being aimed at. **Assumed**: the angle and color | it gives snipers away too easily, or too little |
| Glint: size | Grows with distance, so it's about the same size on screen near or far (still blocked by walls) | So it reads across the map, where snipers sit | — |
| Netcode | Render-only: it reads the weapon's view state (`ads_t`, which was already sent) and Life. Nothing new is sent or rolled back | CLAUDE.md: render-only stays out of rollback | — |
