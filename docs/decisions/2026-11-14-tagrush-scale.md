# Match TagRush's scale — decisions

Reopens `2026-11-13-city-buildings.md`'s "Scale," "Building count / footprint / stories," and
"Building placement" rows, plus its radius/radial-slot approach. Numbers below are read directly
from TagRush's own rules, not invented: `TagRush/scripts/map/map_rules.gd` (lot/floor/construction
constants) and `TagRush/scripts/map/proc_gen.gd` (`PRESETS`: per-archetype floor ranges).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Map scale | Radius set from TagRush's own map area, not just regrown ad hoc: `radius = sqrt(w*h) / 2` for TagRush's small/medium/large (57×71, 91×95, 140×119) → **small 32m, medium 46m, large 65m** (up from 28/44/60) | Matches TagRush's actual footprint instead of a guessed multiplier; area-equivalent (not longest-edge) keeps the "open ground" framing the project already uses | TagRush's own map_rules.gd numbers change |
| Building density | **Dense**, not "a few large anchors." Reopens and replaces that earlier call: buildings fill most of the arena in loose street-like rows (hand-placed, not procedural — procedural generation stays scratched), not just an outer ring with an open core | User decision, 2026-11-14 | — |
| Building count | Small **6**, medium **10**, large **16** — scaled roughly with arena area or at this density | Derived to fit the new radii at TagRush-like lot sizes without overlap; see the design step for the roster | playtest says too packed/sparse |
| Footprint & floors | Per archetype, taken straight from TagRush's `PRESETS` floor ranges and its lot range (12.6–39.8m per side): small-tier archetypes (house, corner store, arcade, library, nightclub) get small-mid lots and TagRush's 1–3 floor themes; big-tier anchors (school, mall, office, casino, theater) get bigger lots and TagRush's 2–7 floor themes | "Same scale" means the same archetype-to-size mapping TagRush itself uses, not a guess | — |
| Construction dimensions | Adopt TagRush's own: wall thickness 0.35m (was 0.3m), door cutout 1.7×2.45m (was 2×2.5m), stair width 2.0m (unchanged), parapet height 0.5m (was 1m, still placed the same way near every roof exit) | User decision, 2026-11-14 — matching scale should include the construction language, not just footprints | — |
| Story height | Unchanged: ~4m per story (TagRush's own `min_floor_height` already matches what this project picked independently from its own movement tuning) | Already correct, confirmed against TagRush rather than coincidence | — |

## Open / deferred
- Exact per-building footprint, floor count, and position within each arena: for the design step (bounded by the ranges above), not a grill decision.
- Whether more than one TagSpots/TeamZones marker per arena should move to a rooftop now that there are more buildings: not asked; kept at one per arena unless the design step finds a reason to revisit.
- Recomputed sky barrier height, FLOOR_DOWN search distance, and min_zone_dist for the new radii/building heights: implementation-level, derived the same way the previous pass did.
- TagRush's street/road/alley system itself (roads, bridges, cranes): out of scope — this pass only matches building and map *scale*, not TagRush's procedural street layout.
