# Horizontal field of view — decisions

keter, 2026-12-14, after comparing other shooters: "I believe we should switch to horizontal, but just
improve our camera effects to really make the game feel fast". Replaces the "what the FOV number means"
row of `2026-12-03-fov.md` and the "FOV number" row of `2026-12-13-aiming-view-model-standards.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What the FOV number means | **Horizontal degrees at 16:9** (`GameSettings.fov`; the camera takes `GameSettings.vertical_fov`). Wider screens see more to the sides. Rejected: vertical degrees (few fast shooters show them); horizontal at 4:3 as Source and Apex label it (doesn't match the screens people have) | keter: horizontal | — |
| Range and default | **90 to 130, default 120** (88.5 vertical; the old default, 100 vertical, is 129). **Assumed**, told to keter 2026-12-14 | Most shooters stop near 120 at 16:9; 130 keeps the old default reachable | keter answers, playtests |
| Settings saved before | Vertical values convert once to the same view, above 130 clamped (`fov` read, `fov_horizontal` written) | Nobody's view jumps | — |
| Camera movement | **Nothing attached to the head** (as VHOLUME does when turning) | keter | — |

## Open / deferred
- Asked 2026-12-14, waiting for keter: Weapon FOV in horizontal degrees (90 to 130, default 110); speed widening that grows with speed; camera effects for speed (lean in slides, strafes and wall runs, a firmer landing dip, wind streaks and sound at high speed, one "Camera motion" slider).
