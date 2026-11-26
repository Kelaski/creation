# Border fence, roads past the border, border wall-ride — decisions

Builds on `2026-11-15-city-streets.md` (street grid, rim band, radii small 39 / medium 52 /
large 73m). Reopens that record's rule that roads end in a capped dead end at `street_radius`:
roads that reach the rim now continue to the border and beyond.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Fence look | *Reopened 2026-11-26 by `2026-11-26-ground-park-fence.md`: the fence becomes solid.* **Tall see-through fence** (iron/chain-link style) replacing the solid Boundary ring, with a **closed gate** wherever a road meets it | User, 2026-11-16 (Q1, as recommended): players see the roads carry on toward the distant city | the skybox city lands and the look needs tuning |
| Border collision | **One wall-rideable wall from the ground up to the sky ceiling** (see-through above the visible fence), on the never-passable layer `L_SOLID`; replaces both the 8m Boundary ring and the 12 `SkyBarrier` side walls. The ceiling stays `L_SKY` | User (Q2, as recommended): "it should be like any other wall" wherever you touch it | — |
| Border wall-ride bug | Root cause (from code): `Motor._run_on_wall` keeps the wall normal from the start of a run, so on the curved border a run heads along a straight chord into the next facet and is clipped every facet; above 8m only the `L_SKY` walls exist, which `MotorProbe.side_wall` doesn't treat as walls; a `SkyBarrier` wall pokes ~0.12m inside the ring in places. Fix: wall runs follow a curving wall (re-sample the wall normal while running) and the border is one smooth rideable surface | User: the border "decreases speed heavily when wall riding it" | — |
| Roads through the rim | **Every road that reaches the rim continues through the rim band to a gate**; rim pieces in the way move (roster buildings only if unavoidable) | User (Q3, as recommended): inside and outside read as one street | a map can't clear a road line without moving roster buildings |
| Outside the fence | **Roads, sidewalks and lamps continue ~60m past the border over flat ground**, visual only (no collision — nobody can get there), then the sky. No buildings outside | User (Q4, as recommended): the skybox city carries the skyline; outside blocks would cost rendering for nothing reachable | the skybox city lands |
| Skybox city | **Deferred** to a separate pass | User (Q5, as recommended) | — |

## Open / deferred
- Skybox distant-city art — later pass.
