# Small map total redesign — decisions

keter, 2026-12-10: "I want a small map total redesign": every building unique, the area in and
around the buildings developed, no texture, prop, placement or alignment issues, no asset reused
unless reuse is its purpose (class desks yes, building signs no), a map that flows, lights that
pop and really come from their fixtures. And: "I want this to feel like a real abandoned city,
make sure buildings have their proper destruction like open windows, destroyed corners, caved in
roofs, and so on."

**Reopens** `2026-11-18-building-models.md` rows "Scope and order" (the small roster) and
"Building signs" (shared carriers with editable text), and `2026-11-26-visual-pass.md` row
"Interior lights" (off in daylight).

Stands: the 39 m arena, border ring and fence; every building enterable; ~4 m storeys; holes open
into lit interiors; glass blocks players and bullets; labeled rooms and windows; the map fairness
rules; lights out of rollback; generators only.

## Round 1 (2026-12-10)

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope (Q1) | **C: new buildings, a new street layout and building positions, and a new roster** (building types may be swapped). Rejected by keter: keeping the six types and road skeleton (recommended), or new layout with the same roster | keter's pick: a total redesign | — |
| Unique signs (Q2) | **A: a one-of-a-kind modeled sign per small-map building, built in that building's own generator. Medium and large get a quick fix now: every building gets a different sign shape so the library's wall plaque stops repeating; their bespoke signs wait for their art pass** | As recommended. 16 buildings never set `sign_style` and fell back to `wall` | the medium/large art pass |
| Lights (Q3) | **A: indoor lights always on (softer by day, full at dusk and night); street lamps, signs and neon on from golden hour to dawn. Every bulb, tube and lens glows with bloom; each light sits exactly in its modeled fixture; lamps that point become real cones aimed where the fixture points, with shadows on the key ones.** Rejected: indoor lights off by day; visible light beams in the air | As recommended: lights read as on at every hour and holes always open into lit rooms | frame time on a weaker GPU |
| PRs (Q4) | **A: several PRs, each playable on its own**: lights and signs; audit fixes; the buildings; park, rim and street dressing | As recommended: playtest and steer after each step | — |
| Destruction | **A real abandoned city**: open windows, destroyed corners, caved-in roofs and the like on the buildings | keter, 2026-12-10 | — |

## Round 2 (2026-12-10)

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Roster (Q5) | **A: an abandoned small-town main street sharing no building type with medium or large: fire station (anchor, hose tower, direct roof access), motel (two floors, balcony walkway, direct roof access), diner, gas station with a repair garage, laundromat with apartments above, small-town cinema.** Rejected: keeping the school and library; keter naming six | As recommended. The old small generators (school, library, arcade, houses, corner store) stay for medium and large, which reuse the houses and corner store | a type plays badly |
| Layout (Q6) | **A: a main street crossing a side street, a small overgrown town square where they meet, buildings facing the streets, back alleys and yards behind as flank routes.** A top-down plan goes to keter before building | As recommended | the plan review |
| Ruins and roofs (Q7, revised) | **A: ruins help you onto other roofs only with a movement move** (a rubble pile to mantle from, a leaning slab to wall-run, a caved roof to jump and climb out through). No plain walk-up ramp: only the fire station and motel are direct. Every reachable roof passes the perch check | As recommended; follows the reworded roof rule below | — |
| Rim (Q8) | **A: new one-of-a-kind backdrop pieces: a water tower, a collapsed highway overpass, a grain silo with a rail siding, a junkyard lot.** keter: "Domes are fine, just make sure they fit properly and are unique": read as, a dome may stay on the rim if it is redesigned to fit the town and is not medium's dome | As recommended, with keter's note | — |

## Open / deferred
- The top-down plan: exact streets, lots, footprints, markers. Shown to keter before building.
- Sign names for the six buildings: in the build, Poopville tone.

## Roof access rule reworded (keter, 2026-12-10)
"only on the small map there are 2 direct buildings that give you access onto the roofs, and each
map size scales how many buildings. Other than that anything is allowed to get players onto the
other roofs". So: the small map has exactly 2 buildings with direct roof access (medium 3, large
4, as built), and anything else (abilities, wall-runs, ruins) may get players onto the other
roofs. Replaces the "exactly 2 roof accesses" wording in CLAUDE.md and the project rules. The
no-new-perch and sightline rules still apply to every roof.

## Standing art rule (keter, 2026-12-10)
"work on leaving no gaps in models and smoothing models out a lot more" (seen as two gaps on the
AK's new sight). For every model in this redesign: parts sit flush or are welded, with no visible
gap between pieces, and curved or rounded pieces get more segments and smooth shading.
keter, same day: "still make sure that it keeps the much grittier and tough artstyle of the
abandoned post apocalyptic yet cartoony theme we are going for". Smooth means no faceted curves
and no gaps, not clean or new: wear, grime, dents, rust and breakage stay.

## Lights, as built (first PR, 2026-12-10)
Facts decided, not asked:
- **Fixture glow** (`ArenaTimeOfDay`): every glowing material of a fixture follows its light
  group's level, its model strength x `glow_gain(level)`: 0.12 when off (dull glass) up to 3.2 at
  full, well over the glow threshold, so lit fixtures bloom. Displays with a picture (screens,
  marquees, a till) glow softly (0.8 to 1.3) so they never burn out. Materials are shared per
  model, so it is a handful of values per update. Rejected: a glow sprite or billboard per light
  (130 more draw calls, and it is not the fixture glowing). Bloom stays threshold-only: a general
  bloom put a haze on every bright wall by day.
- **Levels**: indoor 0.6 by day, 0.8 at golden hour and overcast, 1.0 at dusk and night; street
  lamps 0.7 from golden hour.
- **Lamp posts** (`LanternLight`): the light stands in the lantern (it stood 0.2 m beside it), is
  brighter (3.2, reach 15 m; park lamps 2.4, 10 m) and casts shadows within 30 m. The post's own
  model draws on render layer 11, which the lantern's shadows skip, or its tray and hood would
  shadow the whole street.
- **Desk lamps** are cones pointing down (`building_post_import`, kind "lamp"). Buildings imported
  before this need a reimport (their .glb did not change).
- Checks: `light_pop_check` (new); `time_of_day_check` and `prop_audit_check` updated for lights on
  by day and a lantern's light inside its own post.
- Cost at night with lamp shadows (`frame_time_probe -- --tod=night`, RTX 5060 Ti, 1600x900, no
  players): 400 to 480 fps average, 1% low 257 fps or better. A weaker GPU has not been measured.

## For the new layout: spawn scan (PR 75, not merged on 2026-12-10)
Spawn spots will come from a floor scan (`SpawnField`). The new map must keep: an Arena root with a
"Floor" CSGCylinder3D (its radius bounds the scan); Spawns markers on walkable floor (they seed the
walking reach); floors on L_FLOOR or L_SOLID, furniture and props on L_WALL. Spots not reachable
on foot from a marker are dropped, except open roofs of 12 m2 or more. `spawn_anywhere_check`
audits all three arenas.

## Edges stay open (keter, 2026-12-10)
"make sure none of the edges are blocked on the small map". Read as (my reading, to confirm): the
ground along the arena's outer edge stays walkable all the way round. No building, rim piece, rubble
or prop closes the perimeter path or makes a dead end against the rim; every street and alley that
reaches the edge joins the ring. The layout plan gets a check for it before any building is placed.
Context: keter tried edge blocker walls around the arenas on 2026-12-07 and had them all removed
(commit 3da3447); the standing rule is no edge blockers on any arena. So the new layout also adds no
invisible or blocking walls along the map edge.

## Rim and destruction notes (keter, 2026-12-10)
- Rim pieces are backdrops that fill the space around the edge, as the domes did; they are not
  obstacles in the play area. Leave one out if the map would get cluttered.
- Destruction: blown walls, some of them pathways through a building; a few smaller "secret" holes
  low in walls that a player can slide through.
- Enough open windows, placed so they flow with movement and feel random: mixed open and closed on
  every wall, never one wall all open and another all closed.
My reading: slide holes are sized to the slide capsule and proved by a check; every hole and blown
wall still opens into a lit interior (openings rule) and gets the sightline diff.

## Mounted things match their surface (keter, 2026-12-10)
"make sure that alignment and rotation are good, like a sign on a slanted one matches the wall".
Standing modeling rule: anything mounted on a surface lies in that surface's plane, flush, with no
gap. `lib.empty(..., lean_deg=)` leans a marker with its wall; `tests/headless/sign_mount_check`
measures every wall-mounted sign against its wall (tilt 3 cm, gap 5 cm). It found and fixed the tilt
arcade's sign (upright on a 25 degree leaning front) and the stepped block's (10 cm off its wall).

## Round 3 (keter, 2026-12-10: 1 A, 2 A, 3 A, 4 A)
| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Edges | No blocker or invisible walls along the map edge, and the edge ground stays walkable all the way round, no dead ends | keter removed edge blockers on 12-07; flow | the ring makes spawns unsafe |
| Rim | Three backdrop pieces outside the play area (water tower, fallen overpass, grain silo) plus one redesigned, unique dome; not enterable, no perches; junkyard dropped | fills the edge without clutter | the edge looks empty or cluttered in screenshots |
| Blown walls | Every building has at least one blown wall to run through; fire station, motel and laundromat have a full route in one side and out another | flow with cover left | buildings feel too open or too closed in playtests |
| Slide holes | Four or five across the map, slide only, hidden behind rubble, a dumpster or weeds, alley to interior; none faces a spawn or zone | secrets that reward movement | they are never found, or abused |
| Windows (assumed, not objected to) | About half open on every wall, mixed, open ones where a jump or wall-run lands | keter: random, flowing with movement | keter gives a different share |

Map building stays paused until keter says go (2026-12-10).

## Small-map signs match their building's theme (keter, 2026-12-10)
"make sure that signs match the buildings theme, and feel free to be creative with them, like neon
glow signs or new shapes". Applies to the small map only for now; the other maps are worked on
later. Each of the six new buildings gets a bespoke themed sign in its own generator (Q2), e.g.
fire station: enamel shield and bell; motel: neon arrow with VACANCY; diner: neon script and a
coffee cup; gas station: tall price pylon; laundromat: neon bubbles; cinema: vertical blade over a
marquee. Shapes are proposals; each lit by its own lamps or neon and checked by sign_mount_check.

## Doors swing fully both ways (keter, relayed by the coordinator 2026-12-10)
Every door on the rebuilt small map can swing fully open both ways: 90 degrees to each side, with
nothing in the building blocking the leaf (no furniture, wall return, step, rubble or prop inside
either swept quarter-circle). To build: keep both swept quarters clear when placing interiors and
destruction, and prove it with a headless check that sweeps each door leaf through -90 .. +90.
The rule itself lives in `docs/decisions/2026-12-10-direct-run-doors.md` (PR 78); the both-ways
sweep goes into the existing `door_check`, not a new check.

## Plan v5 (approved by keter 2026-12-10: "looks good")
`2026-12-10-small-map-plan.svg` (7 px per meter, north up). keter's changes on the way from v2:
- Routes through buildings need not run straight across: in by one blown wall, through an inner
  door, then find the next blown wall (fire station, laundromat, motel).
- The empty ground inside the fence gets fill, trimmed to pieces that fit where they stand: car
  wrecks and a bus wreck on the ends of Main Street, a fallen tree and a tanker on the ends of
  Mill Road, a bus shelter by the laundromat, dumpsters behind the motel. Cover to run around;
  the edge loop stays open (no blocker walls, no dead ends).
- The billboards and the welcome sign stay in; billboards may also stand on roofs (cinema and
  garage roofs, plus one freestanding in the cinema lot; the scrap lot's, right beside the
  welcome sign, was removed on 2026-12-10 at the user's word). Rooftop ones sit on roofs nobody can stand on.
  A board on a roof is the rooftop model (`billboard_roof`: a steel frame on ballasted skids, no
  masonry base, lower than the roadside board it replaced), never the roadside one lifted up
  there. It stands at the roof's edge, square to the building or across a roof corner, where the
  street it faces can read it: the cinema's over its west wall, the gas station's across its
  north-east corner (square over the forecourt, the pump canopy hid it). `billboard_roof_check`
  holds this. The model is slim (an 18 cm board box in a 13 cm border). Sightlines
  against the map before (roadside boards on the roofs, a board in the scrap lot): 72 added and
  104 removed at offset 0, 90 and 87 at offset 0.5. At ground level the added ones are 21 spots
  behind where the scrap lot board stood that now see TagSpotB, six at the south edge that see
  TagSpot0 over the gas station, and two spots that were inside the removed board's base (their
  lines to SpawnC and TeamZoneC already existed from the spots 1 m beside them). The rest start
  on the two roofs or the boards, which nobody can reach.
- Rim outside the fence: the three landmarks only (water tower, fallen overpass, grain silo).
  Assumed: the wrecked dome and extra outside fill are dropped (keter did not object when told).
- Buildings stay within 32.5 m of the center so the loop runs inside the 39 m fence; back alleys
  end on the loop; five slide holes; stars = fire station and motel (direct roof access).

## Build notes (2026-12-10, after plan v5)
Changes made while placing plan v5, each open to revisit:
- The tanker lies on Mill Road's north end and the fallen tree on its south end (plan v5 drew them the other way): the tanker shields the north spawn (long lines onto it 1,169 to 477).
- The bus shelter stands on the cinema side of Main Street; the southeast team zone moved into the motel court (13, 11).
- The fallen overpass stands 47.5 m south of the center so its standing span shows over the wall.
- `arena_contract_check` names the street-end wrecks (`ROAD_WRECKS`) as the only solid props allowed on a road, checks that a rooftop billboard stands wholly on its roof, and lets a `Landmarks/` piece stand on the road out of town.
- Only the west pile-up wreck blinks its hazards; the other wrecks use `car_wreck_dead` (no lights).
- The robots' navigation grid is snapped to whole meters, so a prop at the map's edge cannot shift routes through stairwells.
