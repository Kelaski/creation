# Playtest movement fixes (2026-12-01)

The user's playtest feedback on the small arena, and the answers they picked (all recommendations).

| Topic | Decision |
|---|---|
| Mouse-only air strafe | **Removed 2026-12-11** (`2026-12-11-no-forward-needed.md`). Was: an option (`PlayerInput.mouse_strafe`, off by default). While airborne at run speed or faster, turning the mouse counts as holding A or D toward the turn when neither is held. The gain is the same as A/D. Turns slower than `mouse_strafe_deadzone` (30 deg/s) don't count. The turn is sent as input (`strafe_turn`), so rollback replays match. |
| No wall runs indoors | A wall run never starts with a building floor or roof (`L_FLOOR`) within `wallrun_roof_check` (6 m) above a point 1.5 m out from the wall. An eave or porch roof (up to 1.2 m deep) over an outside wall doesn't count. Rejected: per-building interior volumes, because they need authoring. |
| Hitting an object while wall running | If the run's move hits a face turned back against the run (more than about 15 degrees off the wall's plane), horizontal speed goes to zero and the run ends: you drop beside the wall with no sideways deflection. The usual short wall-jump window after a run still applies. |

Side effect: wall jumps come only from wall runs, so there are no wall jumps indoors either.
