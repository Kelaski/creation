# Grippy ground movement (experimental): decisions

keter, 2026-12-09: "Movement has been feeling quite slippery, for example when landing from
moving in the air it will slide you forward with no choice of direction. Make this an
experimental test that can be easily reverted if it doesn't feel right." keter picked the
recommendation on questions 1-4 and a tuning flag in a test build on question 5.

Measured before (tests/headless/landing_control_check, sprint-speed fall from 1.2 m, forward
held in the air, a new direction from the landing tick): pressing right carried you on 1.98 m
for 0.4 s at 7.4 m/s, 3.69 m at 13 m/s; sprint then right on flat ground, 1.21 m. Causes: the
0.5 s landing arc (turning capped at 5 rad/s), the 0.12 s friction-free hop window whatever
you steer, and above run speed the ground kept your speed and only eased your direction round.

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Scope | **Landings and all ground movement above run speed**: momentum not along your keys dies at ground acceleration (`accel`, 60 m/s2); speed along your keys bleeds at overspeed_friction as before. No landing arc | Landings only (sprint-then-strafe would still drift) | keter's playtest |
| Hop window (land_grace, 0.12 s) | **Kept only while you hold within 45 degrees of your motion** (`grip_grace_deg`) | As is; removed (only a buffered jump would keep speed) | — |
| Straight-line speed after landing | **Unchanged** (8 m/s2 to run speed) | Bleed twice as fast | — |
| Slides, crouch landings, mantle/vault boosts | **Untouched**: `_slide_along` is a separate path | Grip on crouch landings | — |
| Switch | **`MoveTuning.grippy_ground`** (Experimental group, on), tried in a test build. Off runs the old code exactly (checked). Revert: set it false, or delete `_grip_ground` and the flag | A Settings checkbox sent with inputs | — |

After: landing at 7.4 m/s then right, 0.57 m; at 13 m/s, 1.30 m (stopping 13 m/s at 60 m/s2
takes 1.4 m at best); sprint then right, 0.40 m. Bhops and crouch-landing slides unchanged.
