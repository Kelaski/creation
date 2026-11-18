# Building models — decisions

The Models pass for the city's buildings, starting with the small arena. **Reopens**:
- `2026-11-13-city-buildings.md` row "Theme" (was: post-apocalyptic abandoned city), and its
  "Interiors" / "Vertical circulation" rows where they say every building has stairs to the roof.
- `2026-11-14-tagrush-scale.md` row "Footprint & floors" (fixed archetype footprints and floor
  counts) — buildings are now shaped by type.
- `2026-11-15-city-streets.md` rows "Street layout" / "Street geometry source" as far as positions
  go — roads, blocks and lots may move (the shared street builder and its spec stay the mechanism).
- `CLAUDE.md` 3D asset pipeline: the "origin points aligned to the grid for modular level
  generation" rule is removed (user, 2026-11-18).

Everything else in those records stands: walkable interiors, ~4m storeys, open standable rooftops,
markers never inside a room, sky barrier = tallest standable surface + 41m, the prop collision rule,
`-col`/`-convcol` collision meshes, `.glb` into `res://assets/models/`, TagRush-scale arena radii.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope and order | **Small arena first** (School, 2 Houses, Corner store, Arcade, Library, plus its rim pieces), playtested, then medium, then large | User, 2026-11-18 (Q1 C, small first): prove the look and the workflow on one map before 31 buildings | the small pass plays badly |
| Modelling approach | **A unique Blender model per building**, not a shared modular kit; origins need not sit on a grid | User (Q2 B): each building should look like its own type | building count makes unique models too slow |
| Building shape | **Shaped by its type**: footprint outline, wings, height, roofline and entrances follow what it is (an L-shaped school with a gym wing, a pitched-roof house). Storeys stay ~4m (mantle reach) | User (Q3 B) | — |
| Theme | **A newly abandoned city in the silly Poopville tone**: most buildings decayed and run down (boarded and broken windows, cracks, grime, rubble, overgrowth), a few still fairly intact; parody signs and ads stay | User (Q4 C): replaces the plain post-apocalyptic theme | — |
| Layout freedom | **Roads, blocks, lots, building positions, the park and markers can all move.** Fixed: the arena (small radius 39m), the border ring and fence; gates stay wherever a road meets the fence (they already follow the roads). Roads still come from the shared street builder's per-arena spec | User (Q5 B, Q11 B) | — |
| Interiors | **Every building enterable**, laid out for its type (classrooms, store aisles, arcade floor, library stacks) | User (Q6 C) | — |
| Roof access | **The anchor (school) plus one other building per arena** have a stair route to the roof. Every roof stays flat-standable, so abilities and wall-runs still reach the rest | User (Q12 A): one tag marker sits on the anchor's roof (recorded rule); a second stair-reachable roof stops that being the only high ground | — |
| Windows | **Broken-out windows are open gaps** (shoot and jump through); **boarded-up ones are solid** | User (Q7 B): sells the decay and gives each building deliberate sightlines | — |
| Playable decay | **A few real routes per building**: a blown-out wall section to walk through, a floor hole to drop down, a rubble ramp up to a window. Each must pass the spawn and sightline fairness checks | User (Q13 A): movement is the core of the game | — |
| Indoor dressing | **Furniture and debris for the room type**, by the street props' rule: car-sized and larger pieces solid (cover), small clutter no collision | User (Q8 B) | props start blocking routes in playtests |
| Surface look | **Flat colours plus a small shared set of hand-painted textures** (brick, plaster, wood boards, grime, cracks) reused by every building | User (Q9 B): decay needs grime and cracks; one shared set keeps 31 buildings consistent and cheap | — |
| Building signs | **A silly name sign per building** in the Poopville tone ("Poopville Elementary", "Stinky's Corner Mart"...), editable `Label3D` text like the billboards, faded and missing letters to match the decay | User (Q14) | — |
| Rim pieces | **Modelled in the same pass** for each arena (small: two domes, the round building, the parking lot; grass patches dressed with the existing nature props) | User (Q10) | — |

## Open / deferred
- The small arena's new block and lot layout, each building's floor plan, its decay routes, and
  which second building gets roof stairs — the design/plan, re-proved against the fairness checks
  (farthest spawn pairs, zone sightlines, every marker walkable out, no new perch over a spawn).
- Which buildings stay "fairly intact" versus run down — per building in the design.
- The exact sign names — in the build, same tone as the city name.
- Medium and large — after the small arena is playtested.
