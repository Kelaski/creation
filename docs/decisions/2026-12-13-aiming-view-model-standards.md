# Aiming and view models, closer to common practice — decisions

keter, 2026-12-13: "I think we should mostly use industry standards for everything, like how is FOV
handled when aiming down, view models, etc." A read-only review compared the project with common
shooter practice; these are the changes agreed (round 1: "recommended but lets keep our FOV
vertical", "Yes", "Yes", "No"; round 2: "Yes, but still keep them somewhat quick", "Yes", "Yes").
Built: the aiming rows (sensitivity, aim-in time, aimed gun FOV, sprint toggle). Still to build: the
view / world model split, with the redone weapons.

Builds on `2026-12-03-fov.md`, `2026-12-02-weapon-models.md` and `2026-12-03-view-hands.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How far "industry standard" reaches | **Player-facing feel and settings** (aiming, FOV behavior, view models, sensitivity). The Python generator pipeline, date tags and local release builds stay. Rejected: rebuilding the pipeline around hand-modeled, textured assets (every model redone for no player-visible gain; binary `.blend` edits can't be reviewed or merged across threads; style changes and audits would stop being one regenerate) | keter (recommended) | keter wants to hand-model an asset: allow it as a named exception |
| FOV number *(replaced by `2026-12-14-fov-horizontal.md`)* | **Stays vertical** (80-120, default 100); `2026-12-03-fov.md` is not reopened | keter: "it makes the game feel much better" | the user asks |
| ADS sensitivity | **Scaled by zoom automatically**: aimed turn speed is the hip speed divided by the weapon's zoom (blended with `ads_t`), and the existing ADS sensitivity slider multiplies on top (default 1.0). Rejected: today's unscaled multiplier (the sniper's 2.5x feels 2.5x faster on screen) and a Call of Duty style monitor-distance coefficient setting (too fiddly) | keter (recommended). Counter-Strike and Call of Duty's default mode both scale aimed sensitivity by the zoom | players ask for a coefficient |
| View and world models | **Split, from the same generator**: full detail for the gun in your hands, a lighter export (fewer bevel segments, no detail only the holder can see) for the gun others see. The muzzle, hand holds and moving-part names are shared. Rejected: separate hand-made models (two sources drift; the seen gun reuses the first-person reload tables) | keter (recommended). The AK is about 29k triangles for every player holding one | — |
| Aim-in time | **A stat per weapon** instead of one shared `PlayerWeapon.ADS_RATE`, all kept quick: shotgun fastest, rifle in the middle, launcher slower, sniper slowest. Starting values are Claude's estimates for playtesting: shotgun 0.12 s, rifle 0.15 s, launcher 0.20 s, sniper 0.25 s (today every gun takes about 0.14 s). The bat still cannot aim. Rejected: one shared speed | keter: "Yes, but still keep them somewhat quick as it's a fast paced game" | playtests |
| Gun FOV while aiming | **One fixed aimed FOV per weapon**: as you aim, the gun's own projection blends from the Weapon FOV slider's value to that weapon's aimed value, so every player gets the same sight picture; the slider only changes the hip view. No new setting. Rejected: leaving the slider in charge when aimed (sights can't be tuned for every slider position) | keter (recommended). Narrows `2026-12-03-fov.md`'s Weapon FOV row to the hip; the reverted Call of Duty style ADS FOV *setting* stays reverted | — |
| Sprint FOV widening | **A toggle, on by default**; off keeps the FOV steady while sprinting and sliding. Rejected: removing the widening (loses the sense of speed) | keter (recommended). A common motion-sickness option | — |
| First-person hands | Unchanged: the ball hands of `2026-12-03-view-hands.md` | Already decided | the player character pass |

## Kept as it is (already common practice)
- The gun drawn with its own FOV and depth range (`player/view_model.gdshader`), the zoom as a true tangent ratio (`ViewModel.target_fov`).
- Host-decided hits with a capped rewind, 128 Hz, a fixed learnable recoil pattern.
- Hitboxes from the stand and crouch poses only (`2026-12-08-player-animations.md`): left until playtests show unfair misses.

## Open / deferred
- Order of the model split against the weapon rebuilds (PR 93 shotgun, PR 94 sniper): keter expects every weapon model to be redone after the art direction review, so the rebuilds stay paused and the split is built with the redone weapons, not before.
- Art direction and in-game style: its own grill, next.

## As built
- Mouse speed: `PlayerInput.add_look` multiplies by the aim slider and divides by `PlayerWeapon.zoom_now()`, both blended in with `ads_t`; the camera zooms by the same `zoom_now()`. While aim is held but blocked (the sniper cycling, the bat), the mouse turns at hip speed.
- Aim-in time: `WeaponStats.aim_time` in each weapon's `.tres`, so dev builds can tune it in the balancing panel.
- Aimed gun FOV: `WeaponModel.ADS_FOV`, beside the other per-gun aim values. Every gun starts at 100, the picture players on the default Weapon FOV already had; the redone weapons tune their own.
- Sprint widening: the `sprint_fov` setting, Video > Display > View, "Widen the view while sprinting and sliding".
