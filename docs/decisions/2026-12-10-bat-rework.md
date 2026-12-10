# Bat rework — decisions

keter, 2026-12-09 (evening): a spec written with ChatGPT ("expect it to be stupid and have errors,
ask any questions ... if we have any existing variables that do that same exact thing just use
those"). Grilled in three questions; keter answered 1 b, 2 b, 3 a.

Builds on `2026-11-11-combat.md` (host decides hits, lag compensation),
`2026-12-05-speed-cap-sniper-headshot.md` (22 m/s horizontal cap) and `2026-12-10-dev-balancing.md`.

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Swing movement | Each swing takes your whole speed (vertical included), adds `boost` (5 m/s) without passing `boost_cap` (15 m/s), and points all of it where you aim. Already at or above the cap: speed kept, still redirected. Once per swing | — | keter's playtest |
| Aiming up (Q1) | **Full redirect, straight up included** (keter picked b). From 15 m/s that is about 7 m of height, from 22 m/s about 15 m (estimates, gravity 16), so a bat player can reach roofs. This knowingly goes past the "exactly 2 roof accesses" map rule for the bat | Limiting the upward part to a tunable 8 m/s (recommended); horizontal only | roofs become a problem in playtests |
| What the bat keeps (Q2) | **The thrown gun only** (keter picked b). Health 150 to 100 and run speed x1.1 to x1.0, now that the swing is a dash | Keeping all three (recommended); removing all three | the bat feels too fragile |
| Other moves (Q3) | **The redirect works everywhere** (ground, air, slide, wall run). It ends a wall run; a slide carries on in the new direction, or ends if the swing lifts you off the ground. During a mantle or window vault the swing hits but does not redirect; a grapple keeps reeling | Redirect only in the air and on foot | — |
| Hit detection | A box in front of the eye (`reach` 1 m long, `box_width` 0.5, `box_height` 0.5), live for the whole swing (`swing_time` 0.25 s). It follows you but keeps the aim of the swing's first tick. Each enemy is hurt once per swing. The host tests it every tick against the lag-compensated body parts (same rewind rules as shots) and it does not hit through walls | The old one-tick rays | — |
| Damage | `dmg + max(0, speed - dmg_speed_min) * dmg_per_mps` (25, 12 m/s, 12.5), speed in 3D at the tick of the hit as the host sees it: 25 at 12 m/s, 62.5 at 15, 100 at 18, 250 at 30. The weapon's existing `max_damage` (300) stays as a tunable ceiling. Bat hits are never headshots | The old x1.1 per m/s curve above sprint speed; no ceiling at all (the spec) | — |
| Timing | `swing_time` 0.25 s, then `swing_cooldown` 1.25 s (the spec's "reload": the bat has no ammo), so one swing every 1.5 s (was 0.44 s). `rps` is not used by the bat and is hidden for it | Deriving the cooldown from `rps` | — |
| Global speed cap | Unchanged: the 22 m/s horizontal cap (32 with Unstoppable) trims a redirected fall. Vertical stays uncapped | A bat exception | — |
| Aiming down on the ground | The swing sends you along the ground (as Warp does) | Losing the speed into the floor | — |

## Reused values (keter: use existing variables)
- `BatStats.dmg` is the spec's `base_damage`, `BatStats.reach` its `hitbox_length`,
  `WeaponStats.max_damage` the ceiling, `WeaponStats.max_hp` / `speed_mult` the health and speed.
- New on `BatStats`: `box_width`, `box_height`, `swing_time`, `swing_cooldown`, `boost`,
  `boost_cap`, `dmg_speed_min`, `dmg_per_mps`. Removed: `speed_factor`, `speed_slack` (unused).
- All of them show in Dev Balancing with names and tooltips.

## Open / deferred
- Reloader still skips the bat (as before); whether a kill should reset the swing cooldown.

Updated 2026-12-10 (`2026-12-10-playtest-tweaks.md`): after a playtest keter set `swing_time` **0.5 s**, the box **3 x 2 x 2 m** (`reach`, `box_width`, `box_height`) and `thrown_damage` **300**.
