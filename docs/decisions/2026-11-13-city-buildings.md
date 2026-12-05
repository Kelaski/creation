# City buildings (set-maps redesign) — decisions

A redesign of the three set-maps arenas (small/medium/large), discovered during the first
playtest of `feature/set-maps`. **Reopens** two rows of `2026-11-13-set-maps.md`:
- "Shape" (was: a round floor with a boundary wall and flat greybox cover, not an empty disc)
- The size table (radii 14/22/30 m)

Both are superseded below. Everything else in `2026-11-13-set-maps.md` stands: the three named
sizes, the selection system (host-set lobby setting, `NetTestMap.configure()` swap), the
unconfigured `test_arena` path untouched, markers (`TagSpots`/`TeamZones`/`Spawns`) per arena,
greybox-only art for this pass.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Theme | Post-apocalyptic abandoned city. Structural greybox only this pass (plain boxes); no decay/rubble dressing | The Models/Blender pass is where the theme gets realized; mixing fake rubble into greybox now risks throwaway work | the Models pass |
| Scope | Redesign the same three arenas in place. Same selection system, same names, only the arena scenes' content changes | No reason to touch the swap/lobby/selection code already built and reviewed | — |
| Scale | **Reopened and superseded by `2026-11-14-tagrush-scale.md`** (radii set from TagRush's own map area: small 32m, medium 46m, large 65m). Was: radius doubled for all three: small 14→28 m, medium 22→44 m, large 30→60 m (4x area, same relative ratios) | User decision, 2026-11-13 | — |
| How the extra area is spent | The **old** radius's area is the open street/plaza budget (unchanged from the original arenas' feel); the **new** area beyond that (3x the old) is where buildings go, as a handful of large anchors — not a dense city grid filling the whole extra space | User decision: "use the area of the old maps and add buildings that would fit" | — |
| Building count / footprint / stories (derived numbers, for the design) | **Reopened and superseded by `2026-11-14-tagrush-scale.md`** (dense, TagRush-scale: 6 / 10 / 16 buildings, footprints and floor counts from TagRush's own archetype ranges). Was: superseded by the "Building variety" row below (3 / 5 / 7 buildings), itself derived from: Small: 2 buildings, ~12×12 m, 2 stories. Medium: 3 buildings, ~14×14 m, 2 stories. Large: 4 buildings, ~16×16 m, 3 stories | Computed from the old-area/extra-area split above, each building using a fraction of its size's extra-area budget, keeping real open street between them | playtest says more/fewer/bigger |
| Interiors | **Walkable**: floor slabs per story, with window/door cutouts in the exterior walls (CSG subtraction, same technique as the boundary ring) and a real interior stairwell | User decision, 2026-11-13. Rejected: solid exterior-only blocks (much less complex, but doesn't deliver "real buildings... have to fit in the map") | — |
| Vertical circulation | A real interior staircase (CSG ramp through a stairwell cutout) always exists, walkable at normal speed, no ability required. An exterior window/floor-hole can be an ability-based shortcut on top of it | Every loadout needs a guaranteed way up; abilities are a shortcut, not the only path | — |
| Rooftops | Open and walkable, sky visible | Fits the movement kit (27 m grapple, 8 m rocket jump) and TF2-style rooftop play | — |
| Story height | ~4 m per story, from the movement system's own numbers: mantle climbs ledges up to 4 m unassisted (so one story is reachable bare-handed); rocket jump (8 m) covers two stories; grapple (27 m reach) can reach any story on any size | Fact-derived from existing ability tuning, not a taste call | — |
| Building placement vs. the objective | At least one of each round's tag spots/zones sits near a building, so the interior/verticality matters to the core fight | User decision. Rejected: placing buildings purely for city layout, independent of where markers land — would make them decorative | — |
| Markers vs. buildings | **Reopened and superseded by `2026-12-05-indoor-markers.md`** (the small arena adds lit ground-floor markers inside buildings). Was: `TagSpots`/`TeamZones`/`Spawns` stay at street level or on rooftops; never inside a room | `tag_spawns.gd`'s line-of-sight and clearance checks assume open-air rays; an indoor spot adds real risk there for no settled benefit this pass | a later pass wants indoor objectives |

| Building variety | Buildings vary in footprint, story count and height within an arena (a mall isn't a school) — same CSG recipe throughout, only dimensions differ. Roster for this pass: School, Corner store, Arcade (small); + Mall, House, Library, Nightclub (medium); + Office, Casino, Theater (large) — see the design's placement table | User decision. "Mall/school/house/etc." are descriptive names for footprint+story-count archetypes, not an art/theme choice | — |
| Park | A new, non-building open area: low street-level props (a perimeter wall/hedge, benches, a fountain centerpiece), no shell/floors/stairs/roof. One per arena, sized to whatever space is left after buildings are placed (not a fixed footprint like the buildings) | User decision, 2026-11-13 | — |
| Naming, now that "small/medium/large" will each get more than one map over time | Build these three as `arena_small_01.tscn` / `arena_medium_01.tscn` / `arena_large_01.tscn`. `NetTestMap.ARENA_SCENES` stays a plain size → one scene mapping for this pass | User pointed out more maps per size are coming later; naming now avoids a rename/migration later. Picking among several maps *within* a size is real future work, not built now — nothing to select between yet (YAGNI) | a second map for any size is built — then `ARENA_SCENES` becomes size → list, with a pick rule |
| Building placement | **Reopened and superseded by `2026-11-14-tagrush-scale.md`**'s dense layout (buildings fill most of the arena in loose street-like rows, not an outer ring with an open core). Was: angular slots (one per building + the park, sized to each footprint) around the circle; the anchor building sits at the same angle as one `TagSpots` marker, farther out ("near the objective"); the innermost ~40% of the radius stays mostly open as a through-core, as a guideline not a hard boundary | User-approved design (brainstorming step in this conversation) | a layout plays badly |
| Rooftop markers | One `TagSpots` or `TeamZones` marker per arena (not all) moves onto the anchor building's roof (`y = building height + 0.2`: the Roof slab's top face is at height + 0.15, plus the 0.05 m street markers keep above their floor) instead of street level | Real vertical variety without moving every marker or complicating every pick | — |
| Sky barrier height | `tallest building's height + 41 m` (the exact margin the original ground-level barrier already used — see the final set-maps review — now measured from the highest standable surface instead of from the ground) | A rooftop launch (grapple/rocket-jump/warp) must not clear the barrier either | — |

## Open / deferred
- Exact building interior layout (room count/shape beyond "shell + hollow + door + windows + floor slabs + stairwell + roof"): for the implementation plan, not a grill decision — bounded, not exact, per building.
- Exact per-map building/park coordinates: for the implementation plan, following the placement rule above.
- Apocalyptic dressing, rubble, decay art: the later Models/Blender pass.
- A second map per size, and the size → list-of-maps selection this will eventually need: later, when it's actually built.
