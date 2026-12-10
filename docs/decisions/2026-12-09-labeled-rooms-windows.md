# Labeled rooms and windows: decisions

keter, 2026-12-09: wall-run checks need to be more accurate so you can't wall run while in a
building, and windows need to be labeled as windows so they trigger the vault assist. A scan of
the small arena (tests/tools/wallrun_indoor_probe) found the ceiling-overhead rule let a run
start at 74 of 1,932 indoor spots beside a runnable wall (house_north worst, 38) and blocked it
at about 140 outdoor spots (porches, rough count). keter picked every recommendation.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Knowing you're indoors | **Labeled room volumes** the building generators export (`interior()` boxes); a wall run never starts with you inside one. Replaces the ceiling-overhead guess (`under_roof`) from 2026-12-01-playtest-movement.md on labeled buildings. Rejected: more probes and tuning of the guess (still misjudges both ways) | The generators know every room; nothing hand-authored in Godot | — |
| Windows | **Labeled windows only**: the generators export every open window as a labeled volume, and only a labeled window vaults; other window-shaped gaps in labeled buildings don't. Reverses "Finding windows: shape probe" in 2026-12-08-window-vault.md. Rejected: labels plus the shape guess as a fallback | Exact, no surprise vaults | — |
| A run that carries indoors | **Ends** as soon as you're inside a room volume (a run that followed a wall through a wide doorway) | "No wall running in buildings" holds everywhere | — |
| Which buildings | **The small map's buildings** are regenerated with labels now; unlabeled buildings (medium and large maps until their art pass) keep the old guesses as the fallback | Small map first | the medium/large art pass |

## Facts decided (not asked)
- A labeled window needs room for a crouched body on the sill and just either side of the wall; one
  blocked by props (the corner store's shop windows: fridges behind one, a hanging door in front
  of the other) doesn't vault, so you never stick on its sill.
- Room boxes reach 0.6 m over a roof with a hatch (school, library), so the stair up to it is
  indoors; standing on the roof is outside them.
- Porches, awnings, arcades and roofs are outdoors: room volumes cover only enclosed rooms.
- Room and window volumes are Area3Ds on their own layers (`Motor.L_INTERIOR`, `Motor.L_WINDOW`);
  existing ray and shape queries skip areas, so shots and movement never meet them. The motor
  asks them as static geometry, so rollback replays match.
- A building's rooms (windows) count as labeled when its import found room (window) markers; its
  collision bodies then carry the `labeled_rooms` (`labeled_windows`) meta, which is how the motor
  picks the labels or the fallback guess. Rooms and windows are separate, so a building
  regenerated with windows but no rooms keeps the overhead guess for wall runs.
