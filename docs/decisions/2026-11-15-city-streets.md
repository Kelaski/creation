# City streets, park and street props — decisions

Reopens the "Building positions" row of `2026-11-15-city-only.md` (positions are no longer
frozen: buildings move onto a street grid). Everything else in `2026-11-15-city-only.md`,
`2026-11-14-tagrush-scale.md` and `2026-11-13-city-buildings.md` stands (building footprints and
floor counts, true-area radii 36/52/73m, interiors walkable, real stairs, open rooftops, no
abstract Cover boxes).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Street layout | **Grid of city blocks.** Buildings are re-laid onto blocks separated by straight roads with sidewalks and intersections | User, 2026-11-15 (Q1 A): reads as a real city; gives signals, crosswalks and bus stops a natural home | a map needs a diagonal avenue or plaza the grid can't give |
| Cars | **Static** parked/abandoned cars, no moving traffic | User (Q2 A): moving traffic is a separate networked hazard system | a traffic-hazard mode is wanted |
| Prop collision | **Car-sized and larger props are solid** (cars, bus stops, news boxes, signal poles, benches, planters); **small clutter has no collision** (hydrants, cans, small signs) so movement stays smooth. Spawn/zone fairness guarantees must still hold with **buildings alone** — props are bonus cover, never load-bearing | User (Q3, as recommended): city props are fine as cover, unlike the removed abstract Cover boxes; keeping fairness on buildings means a prop can be moved or cut without breaking fairness | props start blocking movement routes in playtests |
| Prop assets | **Blender-modelled `.glb` kit** in `res://assets/models/`, `-col`/`-convcol` collision meshes, grid-aligned origins, TF2-style low-noise topology. Kit: car (2–3 body variants), hydrant, news box, bus stop shelter, trash can, traffic signal, street sign, street lamp, bench, tree, planter | User (Q4, as recommended): matches the CLAUDE.md asset pipeline; one kit reused across all three arenas | — |
| Roads and sidewalks | **Godot-side geometry** (CSG/mesh), not Blender assets. **Curbs have a sloped (beveled) edge** — the player has no step-up, so a square 0.15m curb would act as a wall | Fact: player capsule has no step-up mechanic (`player/motor/move_tuning.gd`) | a step-up mechanic is added |
| Traffic signals | Lights **cycle cosmetically** (no gameplay effect) | Cheap life in the scene | — |
| Park | **One full city block per arena** — about 20×20m small, 26×26m medium, 34×34m large — with paths, trees, benches and a central fountain or statue | User (Q5, as recommended): the current park reads tiny against TagRush-scale buildings | — |
| Map shape | **Arenas stay circular** (radii 36/52/73m unchanged). The street grid is clipped to the circle | User, 2026-11-15 (approach B, over rectangular TagRush-exact maps) | — |
| Map edges | **Grid continues to the boundary, with a mixed rim.** Rim lots are a mix of: non-enterable facade buildings hiding the fence, **round or domed buildings** that follow the curve, **grass/nature patches** (trees, rocks, shrubs), plus a few parking lots and alleys | User (Q6 as recommended, refined with approach B): round/dome/nature rim pieces absorb the circle's curved edge instead of forcing wedge-shaped blocks | facades cost too much to render |
| Buildings in the rim band | **Roster buildings may extend into the rim band.** Roads, intersections and road caps stay inside `street_radius` (rim ≥ 10m for roads); outer blocks run out to the Floor edge, and roster buildings on them may reach the existing boundary rule. Rim pieces (facades, round/domed buildings, green patches, lots) fill the arcs between them, and roster buildings count toward rim coverage | User, 2026-11-15: small's 6 buildings + 20×20m park need ~2157 m² vs 2124 m² inside a 26m street circle — infeasible otherwise. Chosen over growing the maps (keeps the TagRush area match) | a map still can't fit its roster |
| Street dimensions | TagRush's values: road **6m**, sidewalk **3m**, alley **3.4–4.9m**, lot depth **12.6–39.8m**, block **≤62.4m**, street lamp every **28m** | Fact: `TagRush/scripts/map/map_rules.gd` | TagRush's numbers change |
| Street geometry source | **One shared `@tool` street builder** driven by a per-arena spec Resource; rebuilds roads/sidewalks/curbs/crosswalks/lane marks and lamp/signal/bus-stop anchors at `_ready` (editor and game), not saved into the `.tscn`. Buildings, rim pieces and props stay hand-placed via MCP | Deterministic from the spec, so every peer builds identical streets with no network sync; tests read the same spec. Rejected: hand-drawn road geometry per arena (3× work, no shared spec for tests) | the builder's output needs per-arena hand tweaks the spec can't express |

## Open / deferred
- Block dimensions, road/sidewalk widths and which buildings sit on which block — design pass (brainstorming/plan), derived from TagRush-scale footprints and the 36/52/73m radii.
- Whether facade buildings count toward each arena's building roster/area-coverage checks — design pass.
- Moving traffic — deferred (see Cars).
