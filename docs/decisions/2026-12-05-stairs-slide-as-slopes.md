# Sliding up stairs works like a slope (2026-12-05)

From the user: "when a player slides up stairs it causes each step to count as a separate slide,
giving lots of speed, have stairs just as basic slopes so they function properly".

| Topic | Decision |
|---|---|
| Cause | Stair flights already collide as one smooth ramp (the visible steps have no collision). The slide's step-up (`MotorProbe.slide_step`, for planters and curbs) took the ramp for a ledge and lifted you about 0.4-0.55 m every few ticks, so a slide hopped up a flight: a landing per hop, and no uphill slowdown while in the air. |
| Fix | The slide's step-up only fires on a face too steep to walk on (steeper than the body's `floor_max_angle`, 45 degrees). A walkable slope, stair ramps included, is left to `move_and_slide`: the slide stays on it and slows going up like on any slope. Slides still ride up over planters and other low boxes (up to `slide_step_max`, 0.65 m). |
| Feel change | A slide from a sprint (about 7.6-8.8 m/s) now runs out partway up a 4 m flight (about 2 m up, measured) and you walk the rest; a fast slide (17 m/s) tops a flight at about 8 m/s instead of 16. |

Checked by `tests/headless/stair_slide_check`.

## Open / deferred
- Whether slides up stairs should lose less speed than this (gentler uphill drag on stair ramps only): user's call after playing.
