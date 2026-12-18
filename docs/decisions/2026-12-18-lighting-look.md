# Lighting look — decisions

keter, 2026-12-18, shown three sketched looks on the small map (day and dusk, beside the old lighting): "go A".
Builds the lighting rows of `2026-12-13-art-direction.md`; the presets and the cycle stay as in
`2026-11-26-visual-pass.md` and `2026-12-08-day-night-cycle.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| The look | **A, the agreed recipe**: a bluer sky with a warm horizon, a warmer and stronger sun, brighter signs and rooms, more glow, richer colors; dusk about halfway there | keter | playtests |
| Rejected: B, warm sun and cool shade | Not built | shaded streets got darker and bluer | — |
| Rejected: C, neon town | Not built | its dusk went past "less colored wash on walls", and lamps on by day cost about 0.5 to 1.5 ms of GPU | — |
| The other times of day | **Golden hour, night and overcast get the same treatment, milder** (overcast least: it is weather) | one look across the whole day; the cycle blends between them | — |
| Saturation and contrast | **Part of each time-of-day preset** (`TimeOfDay.saturation`, `contrast`), blended by the cycle, the same on every quality preset. Night keeps contrast at 1 | fair: no setting changes how players stand out; more contrast would darken night's shadows | — |
| Bloom | **Stronger glow on lit fixtures only**, still no haze over bright walls | keeps the earlier lights decision (`light_pop_check`) | — |
| Godot 4.8 contact shadows | **Off.** Barely visible here, about 0.2 to 0.3 ms of GPU by day, up to about 1.5 ms at dusk (RTX 5060 Ti, 1080p) | recommended with the sketches | a scene where small props visibly float |
| Godot 4.8 multi-bounce ambient occlusion | **Off.** Barely visible; its cost by day was too small to measure. Does nothing on Low (no ambient occlusion there) | recommended with the sketches | — |

The cartoon shader for weapons, the other half of the roadmap item, shipped with the weapon rebuilds
(`2026-12-13-weapon-rebuilds.md`, "Crisp").

Pictures of every time of day: `tests/tools/tod_shots.tscn`.
