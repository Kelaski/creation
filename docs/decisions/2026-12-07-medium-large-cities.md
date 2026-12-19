# Medium and large cities — decisions

**2026-12-19: the large map described here was removed and the medium one is now "large"**
(`2026-12-19-two-maps.md`). Below, "medium" means today's large map and "large" the removed one.

User, 2026-12-07: build out the medium and large arenas (both still CSG greybox), with placement
rules, edge blockers, indoor and outdoor spawns, and a wider mix of building styles so the cities
"don't feel repetitive and like upscaled clones of one another". The user asked for this pass by
name, which lifts the "small map first" priority for this work.

Picks up `2026-11-18-building-models.md` ("Scope and order": small, then medium, then large).
**Reopens**:
- The 2026-12-05 "repeat types are variants of small's generators" call (drafted as
  `2026-12-05-medium-large-buildings.md`, never merged into the repo): replaced by "Building styles" below.
- `2026-11-18-building-models.md` rows "Roof access" (anchor plus one other per arena) and the
  "every roof stays flat-standable" rule, for medium and large only. Small keeps exactly 2 roof
  accesses (school, library) and flat roofs.
- `2026-12-05-indoor-markers.md` "Small arena only": indoor markers extend to medium and large.

Everything else stands: unique type-shaped models from Python generators, ~4 m storeys, every
building enterable, lit interiors behind every hole, the decay theme and Poopville signs, arena
radii (medium 52 m, large 73 m), the border fence and gates, and the map fairness rules.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Build order | **Design both rosters and layouts together, then build medium first** (blockout, user playtest, detail), then large the same way | User, 2026-12-07 (Q1 A, as recommended): the two cities differ on purpose, and one map is proven before the bigger one | medium's playtest changes the rules for large |
| Large arena | **Built in one pass: blockout, then full detail, in one PR.** The user plays it before the merge. It was set aside on 2026-12-07 ("set the large map aside, lets just finish the medium map"). Rejected: a separate blockout playtest first (the user was away and asked for the finished map) | User, 2026-12-08: "Now texture the Large Map", and "use recommended settings for all questions" | the playtest asks for layout changes |
| Building styles | **Three new style generators: brutalist (Soviet-era blocks), Roman (tall columns), modern angular (slide slopes). Only houses and corner stores stay variants of small's generators.** Each city has its own character: medium is a civic and modern district, large is a brutalist downtown. Styles still mix within a map. Rejected: keeping five small-map types as variants on each map (reads as clones); everything new (houses and corner stores are fine as small background pieces) | User (Q2 A, as recommended) | a city still reads as a copy in playtest |
| Slide slopes and roof access | **Slopes run from a low roof (two storeys at most) down to the ground or a terrace, and each counts as a roof access. Medium has 3 accesses (anchor, library, one slope building); large has 4 (anchor, library, two slope buildings).** Taller roofs stay stair-limited. Every slope top passes the perch and sightline checks. Slopes collide as smooth ramps, like stair flights (`2026-12-05-stairs-slide-as-slopes.md`) | User (Q3 A, as recommended). Rejected: ability-only slopes (most loadouts never use them); ground-level wedges only (no rooftop flow) | slope roofs become dominant perches |
| Edge blockers | **None.** Built on medium (eight obstacles along the fence that stopped ground laps and fence wall-runs) and **removed the same day after the user's playtest**: "remove all the edge blockers". The fence stays a clear lane and a clear wall-run on every arena; the large arena gets none either | User, 2026-12-07, after playing the medium blockout. Earlier the same day: asked for them, ground only, then also against wall-runs | laps along the fence become a problem in play |
| Rim domes on medium | **Moved inward so each leaves 1.6 m to the fence** (they stood 0.35 to 0.85 m off it and blocked the lane like edge blockers). The fence gap rule (sealed or >= 1.5 m) now covers rim domes on medium, in `arena_contract_check`. SpawnC, which had sat against the east dome's wall, moved to (39.2, 28.5): no long sightline onto it. Rejected: leaving them (five player-proof gaps); removing them (the rim loses its domed buildings) | User, 2026-12-07 (decision card, as recommended) | the domes get their model pass |
| Gap rule | **Between two buildings: a street of at least 2.5 m**, the rule `arena_contract_check` already enforces on all three arenas (`MIN_STREET_GAP`). **Between a building and the fence: sealed or at least 1.5 m** (`_check_fence_gaps`): the building either meets the fence (0.2 m or less) or leaves room to run and turn. The player capsule is 0.67 m wide | User, 2026-12-07: "two buildings shouldn't be so close that a player cannot fit between them"; a sealed fence gap is the "building close enough so that you can't squeeze through" | 1.5 m feels cramped in playtest |
| Spawns | **Indoor and outdoor on both maps**, by small's indoor rule (`2026-12-05-indoor-markers.md`): a lit ground-floor room, floor and ceiling, 0.5 m off walls, a `tod_interior` light within 10 m. About a third of spawns indoors. Every spawn passes the sightline diff and `ffa_spawns_check` | User, 2026-12-07: "create indoor and outdoor spawns" | spawn kills in playtest |

## Rosters (confirmed by the user, 2026-12-07)

Building counts stay at today's 10 and 15. Signs are Poopville-tone proposals.

### Medium: civic and modern district (10)

| # | Building | Style | Floors | Roof access | Movement idea |
|---|---|---|---|---|---|
| 1 | Mall (anchor) | Modern angular | 4 | stairs | atrium with crossing walkways, slanted glass front |
| 2 | Library | Roman | 2 | stairs | columned portico, rotunda reading room |
| 3 | Theater | Roman | 2 | no | colonnade to wall-run between, balcony inside |
| 4 | Bank | Roman | 2 | no | tall columns, vault with a blown-out wall |
| 5 | Nightclub | Modern angular | 2 | **slope** | wedge roof you slide from the top to the street |
| 6 | Arcade | Modern angular | 2 | no | folded facade, angled canopy to bounce off |
| 7 | Parking garage | Brutalist | 3 | no | open decks joined by ramps you can slide down |
| 8-9 | House x2 | Variants of small's | 2 / 1 | no | |
| 10 | Corner store | Variant of small's | 1 | no | |

### Large: brutalist downtown (15)

| # | Building | Style | Floors | Roof access | Movement idea |
|---|---|---|---|---|---|
| 1 | Office tower (anchor) | Brutalist | 7 | stairs | core stair, cantilevered floors as ledges |
| 2 | Housing slab | Brutalist | 5 | no | long balcony rows to run along |
| 3 | Stepped housing block | Brutalist | 4 | no | ziggurat terraces, each a mantle up |
| 4 | School | Brutalist | 3 | no | concrete breezeways and a raised walkway |
| 5 | Nightclub | Brutalist | 2 | no | bunker with a sunken dance floor |
| 6 | Casino | Roman | 4 | no | palace front with giant columns, domed gaming floor |
| 7 | Courthouse | Roman | 3 | no | grand stair and portico, open courtyard |
| 8 | Library | Roman | 2 | stairs | long colonnade on two sides |
| 9 | Museum | Modern angular | 2 | **slope** | one long roof slope down to a plaza |
| 10 | Sports hall | Modern angular | 2 | **slope** | folded roof with two short slopes meeting in a valley |
| 11 | Arcade | Modern angular | 1 | no | tilted box with a ramp canopy |
| 12-14 | House x3 | Variants of small's | 2 / 1 / 2 | no | |
| 15 | Corner store | Variant of small's | 1 | no | |

Compared with today's greybox rosters: medium loses its School and one House and gains a Bank and
a Parking garage; large loses the Mall, the Theater, one House, one Corner store and one Arcade,
and gains two Housing blocks, a Courthouse, a Museum and a Sports hall. Anchors keep the tallest
standable roof (medium Mall 16 m, large Office 28 m).

## Medium blockout (2026-12-07)

- Buildings keep the greybox lots, streets, park and rim. The two houses and the corner store are
  small's models placed again (new signs); the house and the bungalow swapped lots to keep 2.5 m
  streets. The library faces north and the garage's car entrance faces west: their south sides are
  3 m alleys.
- Spawns: 9 (was 6). Outdoor A to F (C and D moved off new sightlines), indoor G (parking garage,
  behind the entrance baffle), H (a mall shop), I (nightclub, under the mezzanine). Blockout models
  carry plain room lights so the indoor rule holds before the detail pass.
- Edge blockers: built, then removed after the playtest (see the table). Their generators, models and `edge_blockers_check` are gone.
- Long sightlines (`tests/tools/sightline_probe`, greybox against blockout): 11,244 before, 10,395
  after. Worse than greybox: TagSpotA 1,531 to 1,848, TagSpotB 1,234 to 1,450, SpawnA 117 to 170,
  TeamZoneC 2 to 39, TeamZoneB 8 to 19. The rest are equal or better.
- Tools: `tools/maps/medium_blockout.py` (roster and spawns into the scene),
  `tests/tools/arena_shots` (screenshots).

## Large arena (2026-12-08)

The user was away and asked for open questions to be noted and settled as recommended. Their reply to
the five asked up front was "use recommended settings for all questions":

- Roster: the 15 above, as drafted. Streets, park and lots stay; buildings moved only for the gap rules.
- Spawns: 12, 4 of them indoors. `SPAWNS` in `tools/maps/large_blockout.py` holds the spots.
- Rim domes moved inward to leave about 1.6 m to the fence, as on medium. No edge blockers.

Settled while building:

- The library's south door stands between two columns, not behind one, and every doorway has the clear
  corridor `door_clearance_check` asks for.
- The nightclub has no windows on purpose (a bunker), so `openings_check` does not ask it for glass.
- Boarded panes are not recorded as glass.
- Eleven new furniture pieces: bed, card table, court pew, cubicle, display case, judge's bench,
  sculpture, server rack, slot machine, vending machine, weight bench.
- Neon and lit signs throw `tod_neon` light without shadows. Every building has `tod_interior` light.
- References: photos of many different buildings per style, so none copies one building. They are in the
  private reference repo, never in this one.
- `openings_check`, `art_audit_check` and `time_of_day_check` cover the large arena. `zfight_check` still
  only lists it.
- Long sightlines (`tests/tools/sightline_probe`, greybox against finished): 23,344 to 22,135 at offset 0,
  25,556 to 25,304 at offset 0.5. Worse than greybox at offset 0: Spawn0 637 to 816, TagSpot72 1,827 to
  1,955, TagSpot288 1,347 to 1,386, TeamZone90 399 to 429. New spawns with the most: SpawnStore 666,
  SpawnOffice 546.
- Draw cost (`frame_time_probe -- --arena=large`, RTX 3060, 1600x900, no players): 410 to 560 fps average,
  586 to 2,162 draw calls, at most 2.8 million primitives. No occlusion, LOD or draw distances added. A
  weaker GPU has not been measured.

## Open / deferred
- Exact footprints, positions, blocker spots and marker counts: settled in each map's blockout.
- Large on a weaker GPU and in a full match: not measured; occlusion or LOD if it is over budget there.
