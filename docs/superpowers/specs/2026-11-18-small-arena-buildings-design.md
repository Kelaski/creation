# Small arena buildings — design

Approved with the user on 2026-11-18. Decisions: `docs/decisions/2026-11-18-building-models.md`.

## Approach

- **Layout first, models second.** Each building is first a plain-box Blender blockout `.glb`
  that already follows the building contract below, final collision included. Fairness checks and
  the user's playtest run on it. The detailed model then replaces the visible mesh and keeps the
  proven collision. Rejected: modelling first (layout problems would rework finished models).
- **One `.glb` per building, collision inside it, wrapped in a building scene.** Rejected: Blender
  visuals with hand-placed Godot collision (two copies that drift); one `.glb` for the whole arena
  (no per-building iteration; tests can't find parts).

## Layout (small arena, radius 39m)

Roads unchanged (`maps/streets/small_streets.tres`: one road at x = -8, one at z = -8; +z is north).
Approximate targets; the blockout settles exact numbers so every check passes (sidewalks clear,
`MIN_STREET_GAP` 2.5m between buildings, inside the Floor):

| Piece | Where (x, z ranges, m) | Size | Floors |
|---|---|---|---|
| School classroom wing (anchor) | x -1..19, z 0..10 | 20 × 10 | 3 (12m), stairs to roof |
| School gym wing | x 9..19, z 10..20 | 10 × 10 | one 8m hall |
| Schoolyard (walled court, cover) | x -1..9, z 10..20 | 10 × 10 | — |
| Arcade | x 22..34, z -1..13 | 12 × 14 | 2 |
| North house | x -1..8, z 24..34 | 9 × 10 | 2, gable roof ≤ 30° |
| Corner store, on the intersection's SW corner | x -26..-14, z -26..-14 | 12 × 12 | 1 |
| Parking lot (rim), beside the store | x -32..-27, z -20..-14 | 5 × 6 | — |
| Library (second roof access) | x -1..15, z -32..-18 | 16 × 14 | 2, stairs to roof |
| South bungalow | x 18..27, z -25..-15 | 9 × 10 | 1, gable roof ≤ 30° |
| Park | unchanged, x -34..-14, z -2..18 | 20 × 20 | — |
| Rim: NE dome, NW dome, round building | unchanged positions | — | solid, not enterable |

Markers (`TagSpots` 3, `TeamZones` 3, `Spawns` 5) are re-placed after the blockout; one TagSpot sits
on the school's classroom-wing roof.

## Buildings

Storeys ~4m. House roofs pitched ≤ 30° (standable). Furniture: car-sized and larger solid, small
clutter (desks, books) no collision. Signs are `Label3D`, faded with missing letters.

| Building | Sign text | State | Shape and interior | Windows | Decay routes | Solid cover |
|---|---|---|---|---|---|---|
| School | `POOPVILLE ELEMENTARY` | run down | classroom wing: corridor on the yard side, 3 classrooms per floor, main stair at the west end to a roof hatch; gym: one tall hall | yard side mostly broken (open), street side boarded, gym high windows boarded | collapsed classroom floor (floor 3 → 2); blown-out gym wall into the yard | lockers, teacher's desk, bleachers |
| Arcade | `FARTCADE` (neon) | fairly intact | ground hall plus a balcony floor round the walls overlooking it | front glass shattered (open), sides boarded | caved-in skylight: roof → hall drop | cabinet rows |
| North house | `THE STINKERSONS` (mailbox) | run down | 2 floors, front porch, overgrown yard | mixed | collapsed garage = rubble ramp up to a 2nd-floor window | sofa, fridge, wardrobe |
| South bungalow | `FOR SALE – CHEAP!` (yard sign) | fairly intact | 1 floor | mostly intact glass is boarded/solid; a few open | blown-out back wall | sofa, kitchen counters |
| Corner store | `STINKY'S CORNER MART` | looted | 1 floor; awning on both road faces, low enough to mantle, leading to the roof | storefront shattered (open) | back stockroom wall blown out to the lot | shelf aisles, counter |
| Library | `POOPVILLE PUBLIC LIBRARY – SHHH!` | run down | 2 floors round a central atrium with a balcony; stairs to the roof | mixed | toppled bookcase ramp atrium → balcony; part of the roof caved in | book stacks |
| NE dome (rim) | `POOPVILLE PLANETARIUM` | cracked, overgrown | solid | — | — | — |
| NW dome (rim) | `DOME DEPOT` | run down | solid | — | — | — |
| Round building (rim) | `THE ROUND BUN` | run down, giant burger on the roof | solid | — | — | — |
| Parking lot (rim) | — | cracked asphalt, faded bays, weeds | one wrecked car (solid) | — | — | — |

## Detail bar

Raised by the user at the blockout playtest (ruling R14): the detail models (Tasks 5–7) must not
look basic. Every detail model is richly modelled — window frames, sills and lintels; trim and
cornices; door frames and steps; gutters and downpipes; chimneys; roof clutter (AC units, vents,
water tanks); facade setbacks; broken glass edges; planks nailed over boarded windows; rubble
piles; vines and weeds; interior detail. Collision stays the blockout's. The triangle count is
reported in Task 8, not capped. The sign carriers (ruling R15, `props/buildings/signs/`) are the
first assets built to this bar.

## Signs

Names stand on physical carriers, one style per building (`Building.sign_style`): school —
brick monument on the lawn; arcade — neon blade on the front corner; north house — mailbox at
the front path; bungalow — realtor yard sign on the lawn; corner store — awning fascia; library —
carved stone panel over the entrance; planetarium and Round Bun — pole signs; Dome Depot — big
letters on the roof edge. The `Sign` marker places the carrier; the `Label3D` is sized to the
carrier's face. Monument and pole carriers are solid (street-prop rule); the rest have no
collision.

## Building contract

- `res://assets/models/buildings/<name>.glb` (Blender): visible mesh (shared textures); collision
  meshes with the `-col` / `-convcol` suffix, layer by name prefix — `Floor…` / `Roof…` →
  `Motor.L_FLOOR`, `Ground…` → `Motor.L_SOLID`, anything else → `Motor.L_WALL`; boarded windows are
  solid, broken windows and decay routes are real gaps. Empties: `Stair0..StairN` (walkable route from
  the street to the top floor, in order), `RoofAccess` (school and library only: the roof exit),
  `Sign` (where the sign carrier stands or hangs, facing its local −Z).
- `res://props/buildings/<name>.tscn`: the `.glb` instance plus `props/buildings/building.gd`
  (`@tool class_name Building extends Node3D`) — exports the sign text and colours, type, floor
  count, roof access; builds the sign `Label3D`; answers the tests (footprint, roof height, stair
  route).
- Furniture kit: `res://props/interior/*.tscn` from `.glb`s with the street props' collision rule.
- Shared textures: `res://assets/textures/city/` (brick, plaster, boards, concrete, grime, cracks).
- Tests: the arena contract check reads `Building` nodes (medium and large keep their CSG greybox
  checks); a route walk drives a real player along each building's stair route; the existing
  fairness checks run unchanged against real collision.
