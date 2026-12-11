# Reload ring, scope dot, hand color, sniper trail, Cooldown on Kill

keter, 2026-12-10: "Implement and option to have a reload and rechamber status as a circle that
surrounds your crosshair. [...] Make the player's first person hand color the same as the color their
player currently is. Entirely remove the cooldown from Kill cooldown so it refreshes with every kill.
[...] Add a small red dot in the center of the sniper's scope which can be toggled (like Valorant).
Make the bullet tracer from the sniper last a bit longer. Make sharpshooter do 2x weapon headshot
damage."

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Reload ring | `ReloadRing`: fills clockwise from the top over a reload (per round on the shotgun and launcher) or a re-chamber (`Weapons.RECHAMBER`), in the crosshair's color, just outside it. Shows while aiming too. Not on the bat (its bar is on the HUD) | Drawing it inside `Crosshair`, which hides while you aim | players want its size or color set apart |
| Ring options | See `2026-12-11-crosshair-pixels.md` | — | — |
| Ring default | **Off** (**assumed**: "an option to have"); Settings > Crosshair > Reload ring | On | keter says |
| Scope dot | 2.5 px radius, red, where the scope's lines cross; Settings > Crosshair > Sniper scope red dot. **On** by default (**assumed**) | Off | keter says |
| Share codes | Neither toggle is in the crosshair share code: old codes keep working | A longer code | — |
| Hand color | The body's color (`Player.body_color`): the lobby color, or the team's in Tag. Replaces the off-white glove of `2026-12-03-view-hands.md` | — | — |
| Sniper trail | The whole path stays 0.4 s after landing (`Effects.TRACER_LINGER`), thinning out while its tail runs up to the hit. Other guns are unchanged | Slowing the sniper's tracer down: it would look like a slow bullet and hang off the barrel | playtests |
| Cooldown on Kill | It had no cooldown of its own. What was left: a kill while **Phantom** was phasing or the **Grapple**'s hook was in the air still cooled down afterward. Both now end with no cooldown, so every kill counts (adds to `2026-12-09-cooldown-on-kill.md`) | — | — |
| Sharpshooter | Already 2x since `2026-12-10-playtest-tweaks.md` (AR and shotgun; a sniper headshot kills anyway). Nothing changed; a shotgun pellet check was added | — | — |
