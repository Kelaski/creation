# Horizontal field of view — decisions

keter, 2026-12-14, after comparing other shooters: "I believe we should switch to horizontal, but just
improve our camera effects to really make the game feel fast". Replaces the "what the FOV number means"
row of `2026-12-03-fov.md` and the "FOV number" row of `2026-12-13-aiming-view-model-standards.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What the FOV number means | **Horizontal degrees at 16:9** (`GameSettings.fov`; the camera takes `GameSettings.vertical_fov`). Wider screens see more to the sides. Rejected: vertical degrees (few fast shooters show them); horizontal at 4:3 as Source and Apex label it (doesn't match the screens people have) | keter: horizontal | — |
| Range and default | **90 to 130, default 120** (88.5 vertical; the old default, 100 vertical, is 129). **Assumed**, told to keter 2026-12-14 | Most shooters stop near 120 at 16:9; 130 keeps the old default reachable | keter answers, playtests |
| Settings saved before | Vertical values convert once to the same view, above 130 clamped (`fov` read, `fov_horizontal` written) | Nobody's view jumps | — |
| Weapon FOV (hip) | **Horizontal too: 92 to 130, default 110** (77.5 vertical; before, 100 vertical). 92 is the old lowest. Inside the game `GameSettings.weapon_fov` stays the vertical degrees the gun is drawn with; `weapon_fov_h` is the setting. In older files an untouched 100 takes the new default, any other value keeps its look. Rejected: keeping the old size (stretched, small gun); no slider | keter: "all recommended" | the redone weapons |
| Widening with speed | **+6 vertical degrees at a sprint and in any slide, growing to +10 at the speed cap**, in the air too (`ViewModel.speed_fov_add`). The "Widen the view with speed" switch covers all of it. Rejected: the flat +6 | keter: "all recommended" | playtests |
| Camera movement | **Leans and dips, never the aim**: a roll away from the wall in wall runs (0.12 rad, was 0.08), to the side in slides (0.05), into strafes faster than a walk (up to 0.045), and a firmer landing dip (up to 0.32 m, was 0.25). The roll turns about the line of sight. **Nothing attached to the head** (as VHOLUME does when turning). Rejected: FOV only | keter: "all recommended"; "lets not do anything like that" about the head | playtests |
| Wind sound | **In your own ears only, from 11 m/s up to the speed cap** (`SpeedWind`), a placeholder synth in its own quiet mix group | keter: "all recommended" | real sounds |
| How much of it | **One "Camera motion" slider, 0 to 100%, default 100%**, for the leans, the dip and the wind | keter: "all recommended". A common motion-sickness option | — |

## Open / deferred
- Wind streaks at the screen's edges at high speed: three looks shown 2026-12-14 (thin lines, chunky lines, edge blur), waiting for keter's pick.
- The range and default of the FOV, marked assumed above.
