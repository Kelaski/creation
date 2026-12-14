# Horizontal field of view — decisions

keter, 2026-12-14, after comparing other shooters: "I believe we should switch to horizontal, but just
improve our camera effects to really make the game feel fast". Replaces the "what the FOV number means"
row of `2026-12-03-fov.md` and the "FOV number" row of `2026-12-13-aiming-view-model-standards.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What the FOV number means | **Horizontal degrees at 16:9** (`GameSettings.fov`; the camera takes `GameSettings.vertical_fov`). Wider screens see more to the sides. Rejected: vertical degrees (few fast shooters show them); horizontal at 4:3 as Source and Apex label it (doesn't match the screens people have) | keter: horizontal | — |
| Range and default | **90 to 130, default 120** (88.5 vertical; the old default, 100 vertical, is 129). **Assumed**, told to keter 2026-12-14 | Most shooters stop near 120 at 16:9; 130 keeps the old default reachable | keter answers, playtests |
| Settings saved before | Vertical values convert once to the same view, above 130 clamped (`fov` read, `fov_horizontal` written) | Nobody's view jumps | — |
| Weapon FOV (hip) *(range and default replaced by `2026-12-14-view-model-hold.md`)* | **Horizontal too: 100 to 130, default 110** (77.5 vertical; before, 100 vertical). The lowest was 92 for a day; keter after playing it, 2026-12-14: "cut the weapon FOV to a minimum of 100". Inside the game `GameSettings.weapon_fov` stays the vertical degrees the gun is drawn with; `weapon_fov_h` is the setting. In older files an untouched 100 takes the new default, any other value keeps its look. Rejected: keeping the old size (stretched, small gun); no slider | keter: "all recommended" | the redone weapons |
| Widening with speed | **+6 vertical degrees at a sprint and in any slide, growing to +20 at the speed cap** (+10 until "Selling the speed" below), in the air too (`ViewModel.speed_fov_add`). The "Widen the view with speed" switch covers all of it. Rejected: the flat +6 | keter: "all recommended" | playtests |
| Camera movement | **Leans and dips, never the aim**: a roll away from the wall in wall runs (0.21 rad, 12 degrees; was 0.08), to the side in slides (0.10, 6 degrees), into strafes faster than a walk (up to 0.045), and a firmer landing dip on drops (up to 0.32 m, was 0.25). The roll turns about the line of sight. **Nothing attached to the head** (as VHOLUME does when turning). Rejected: FOV only | keter: "all recommended"; "lets not do anything like that" about the head | playtests |
| Gun movement | **The gun leans further than the view** at the hip: it rolls, hangs to the low side and swings into the lean, and **jolts as a slide or wall run starts** (`ViewModel._lean_and_jolt`). Softer while carried at the chest, none aimed. Rejected for now: dust on slides and landings, and Ultrakill's short flash of lines at a slide jump | keter, 2026-12-14: "A" (lean harder, nothing drawn over the screen), after clips of Ultrakill (lines only for about 0.15 s at a dash or slide jump), Titanfall 2 (view and gun lean hard) and Neon White | playtests; dust and the flash can go on top |
| Wind streaks and wind sound | **Neither.** No lines at the screen's edges while moving fast, and no wind sound | keter, 2026-12-14: "I dont think any games use those anymore", "Also don't use any wind sounds" | — |
| How much of it | **One "Camera motion" slider, 0 to 100%, default 100%**, for the leans, the gun's movement with them and the dip | keter: "all recommended". A common motion-sickness option | — |

## Selling the speed

keter, 2026-12-14: "we have to sell the speed now", then, of three looks shown as clips (A grit and dust
ahead of you, B camera, C both): "I think B is the best, but you can very clearly see the camera snapping
positions".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Slides sit lower | **Eye height 0.62 m in a slide** (`MoveTuning.eye_slide`; crouching stays 0.898), so the ground rushes past. Your shots start there too | keter: B | playtests |
| View kick | **Only as a slide starts** at a sprint or faster: the view pushes about 9 degrees wider for half a second, once per run of slide hops (`ViewModel.kick_fov_slide`, `kick_fov_rest`). Scaled by Camera motion, off with "Widen the view with speed", none while aiming. Tried for an hour and dropped: a kick on every jump, tuned per kind | keter after playing it: "The camera jump while moving and jumping is quite annoying and clunky, it makes it feel like youre going slower" (the view coming back in reads as slowing down) | playtests |
| Hopping at speed | **The view stays steady**: a plain jump's landing barely dips it (dips grow past a 7.5 m/s fall, `PlayerCamera.land_dip_from`), and out of a slide your eyes rise slowly with the jump (`MoveTuning.eye_ease_air`) | same | playtests |
| No snapping | **Every camera move eases in and out** (`SmoothDamp`): eye height, landing dip, kick, field of view. `camera_smooth_check` holds each to a small change per frame | keter: "you can very clearly see the camera snapping positions" | — |
| Where shots start | **At the eased eye height, in the movement state** (`Motor.eye_drop`), so the crosshair stays true while the view moves. Rejected: easing only the picture, which left shots up to half a meter off the view for a moment (the old way) | Source games do the same for crouching | — |

Not picked: grit and dust while sliding (A, C).

## Open / deferred
- Hearing your own slide, louder with speed: asked 2026-12-14, not answered, so it stays silent
  (`2026-12-04-hud-sounds-minimap.md`).
- The range and default of the FOV, marked assumed above.
