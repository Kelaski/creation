# Animation redo for the new guns — decisions

keter, 2026-12-15, round 1: "all recommended, but i want other players to see the same animations that a
player in first person would see". Builds on `2026-12-14-view-model-hold.md` (its fix list at the end is
part of this), `2026-12-08-player-animations.md` and `2026-12-03-view-hands.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope | **Everything, in two PRs**: first the guns (hold, sprint pose, firing, reloads, hands, in your own view and on other players), then every body clip. Rejected: the guns only | keter (recommended). The body is a placeholder, but its clips come from a script | — |
| Style | **Fast and punchy with some character, like The Finals**, in your own view. Reload times don't change. Rejected: goofy and exaggerated (big gestures block the fight); realistic and restrained | keter (recommended) | playtests |
| What others see | **The same gun animations you see**: same action, parts, hands and timing, the sprint carry, the draw, the inspect and the bat's twirl included. Body movement clips keep the exaggerated style of 12-08. Rejected: the gun's own, different poses in third person (today the shotgun's reload tilt is cut to 30%, the sprint carry and twirl don't show, and the bat rests and swings differently) | keter | — |
| New animations | **A draw when you spawn, and an inspect key.** Firing, aiming or reloading cancels either at once; neither ever delays a shot. Rejected: the draw only; neither | keter (recommended) | — |
| Hands in first person | **Simple cartoon mitts with a thumb and a closed grip**, replacing the balls of `2026-12-03-view-hands.md` (still in your color, still no arms). Rejected: smaller balls; the same balls (they cover the bolt, the grenade and the charging handle in reloads) | keter, round 2: "all recommended" | the player character pass |
| Which mitt | **C, the slim scrapyard work glove**: three fingers and a thumb in your color, leather strap, knuckle pads and cuff. Rejected: A, plain mitten; B, plain glove; the first, thicker sketches | keter: "the mitts look quite bulky", then "lets try C then" | keter sees it in play |
| Inspect key | **V, rebindable.** Rejected: holding Reload (could start a reload by accident). On the bat, Reload keeps doing the twirl | keter (recommended) | — |
| Order | **One gun per round, a clip for keter to approve before the next**: launcher, rifle, shotgun, sniper, bat. Rejected: all five, then one review | keter (recommended) | — |
| How hard reloads hit (launcher round 2) | keter: "i want the reloads and overall animations to feel more immersive and impactful, THE FINALS had some really good reload animations". The whole gun is thrown about: drum flung open, gun tipped up so the empties fall out, slammed down, a hard shove per round, flung shut. Fast moves into dead stops. **Carries over to the other guns** | keter | a gun's own round |
| Launcher reload | **One grenade at a time, stoppable by a shot at any point; from empty, all at once.** The empty reload takes 3.0 grenades' time (3.6 s, against 4.8 s one at a time, the shotgun's 75%) and, like the shotgun's, can't be broken off. Rejected: always the whole drum | keter: "A, but we should also add a tactical which reloads all at once when the player runs out of ammo". The time is mine | playtests |
| Arms | **None "for now"**: gloves only | keter | the player character pass |
| The view in a reload | **A small tilt and bump (1 to 2 degrees) as things hit**, scaled by Camera motion. The aim never moves, and a shot steadies the view first (`PlayerCamera.bump`) | keter (recommended) | — |
| Handling sounds | **One per action** (opening, empties falling, each shove, flung shut...), on the same clock as the motion (`WeaponModel.BEATS`), also heard by others. Each gun gets its own in its round. The heavy ones are at the handling level (-17); clicks, rattles and the draw are 5 dB softer (`handling_soft`, -22, gone by 22 m) | keter (recommended); the soft level is mine | a mix pass |
| What the drum shows | **Each chamber keeps what is in it**: a fired can stays in its chamber, burnt black, until a reload drops it; then the chamber is empty until a grenade goes in. The same open or shut, inspected or not, in both views (`WeaponModel.chambers`) | keter: "inspecting shows the 2 empty chambers from the bullets fired, but after that they magically refill". Fired cans rather than holes, because the reload drops them | keter sees it |
| How the left hand turns | **Its cuff always points back at your left elbow** (low, beside you), within 45 degrees, in every pose on screen; fingers close on what they hold. Checked by `launcher_reload_check`; the other guns get the same check in their round | keter: "make sure the hand orientation makes sense and looks right, to me reloading the ammo doesnt look right" | arms are added |
| Loading one grenade | **Into the near left chamber, held from behind**: palm on its base, fingers over, thumb under, in at an angle from the left, then shoved home with an open palm. Rejected: the top chamber (the hand reached across the drum) | keter: "hand placement for loading the grenade individually doesnt look right". Call of Duty: Ghosts, Payday 2 and Far Cry 2 all do it this way | keter sees it |
| Drum chambers | **6 chambers stay, with 4 grenades held**; a full gun shows 6 cans. Rejected for now: a 4-chamber drum, or 6 grenades | keter: "leave it as is, i think we will eventually give the grenade launcher 6 shots" | the launcher gets 6 shots |

## Open / deferred

- What body clips change: settled when the guns are done.
