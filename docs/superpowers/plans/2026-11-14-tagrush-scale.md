# Match TagRush's scale Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rescale the three city-buildings arenas (`arena_small_01`, `arena_medium_01`,
`arena_large_01`) so their map size, building footprints, floor counts, and construction
dimensions match TagRush's own numbers, at TagRush's dense-city building count instead of the
previous "a few large anchors" layout.

**Architecture:** No new systems or scripts. Each arena scene is rebuilt in place with the same
building CSG recipe this project already uses (Shell/ShellHollow/door+window cutouts/Floor+
Stairwell/Stairs/Roof+StairwellRoof/Parapet), just at new per-archetype footprint/floor-count
ranges, new construction dimensions, a bigger boundary radius, and far more buildings laid out
in loose street-like rows instead of a ring of anchors around an open core. `Arena.gd`,
`NetTestMap`, `Lobby`, and the swap/selection system are untouched — this only changes scene
content and the test file that asserts it.

**Tech Stack:** Godot 4.7.2, GDScript, CSG primitives (CSGBox3D/CSGCylinder3D), the godot-ai MCP
for every scene/script edit.

**Spec:** `docs/decisions/2026-11-14-tagrush-scale.md` (this pass's decisions) and
`docs/decisions/2026-11-13-city-buildings.md` (everything it doesn't reopen: interiors walkable,
real stairs always, open rooftops, markers never inside a room, naming, rooftop-marker rule,
sky-barrier formula).

## Global Constraints

- Radii: small **32m**, medium **46m**, large **65m** (CSGCylinder3D `radius` on each arena's
  `Boundary`/`BoundaryHole`/`Floor`, and the matching `SkyBarrier` wall geometry).
- Construction dimensions (all buildings, all arenas): wall thickness **0.35m** (ShellHollow
  inset), door cutout **1.7m × 2.45m**, stair ramp width **2.0m**, parapet height **0.5m**. Story
  height stays **~4m** (unchanged).
- Story height per floor: `stories * 4.0` for a building's Shell height; Roof slab 0.3m as before.
- Placement: buildings fill most of the arena interior in loose street-like rows (dense), not an
  outer ring with an open core. Clear the boundary fence, the sky barrier walls, and every
  TagSpots/TeamZones/Spawns marker's immediate footprint (no overlap — `_check_markers_outside_buildings`
  must stay green).
- Exactly one building per arena is the "anchor": `buildings[0]` in the roster, the biggest
  building, placed at the same angle from the arena center as one TagSpots marker (existing
  `_check_anchor_near_tagspot` rule) and carrying the one rooftop TagSpots marker (existing
  `_check_rooftop_marker` rule). Both checks already exist in `arena_contract_check.gd` and need
  no code change — only new roster data and new building placement.
- TagSpots/TeamZones/Spawns counts per arena are unchanged from the current contract: small
  3/3/5, medium 4/4/6, large 5/6/8 (`blocked_opposites = true` for large only).
- Sky barrier height formula is unchanged: tallest standable surface (the tallest building's
  total height, or the ground if no building in that arena is taller than the margin needs) + 41m.
  Recompute the actual numbers per arena from whatever story counts you pick within each
  building's range.
- `min_zone_dist` starting targets (adjust only if the real marker layout forces it, and record
  why if you do): small **12.0**, medium **17.0**, large **24.0**.
- Every arena's roster (archetype, footprint, floor range), for `arena_contract_check.gd`'s
  `SMALL_ROSTER`/`MEDIUM_ROSTER`/`LARGE_ROSTER` and for the scene itself — pick one concrete
  story count within each range, consistent with the building's place in the street layout
  (corner buildings read shorter, the anchor reads tallest):

  **Small (6 buildings):**
  | # | Archetype | Footprint (m) | Floors |
  |---|---|---|---|
  | 0 (anchor) | School | ~22×18 | 2-4 |
  | 1 | House | ~12×10 | 1-2 |
  | 2 | House | ~12×10 | 1-2 |
  | 3 | Corner store | ~12×12 | 1 |
  | 4 | Arcade | ~14×14 | 1-3 |
  | 5 | Library | ~16×14 | 1-3 |

  **Medium (10 buildings):**
  | # | Archetype | Footprint (m) | Floors |
  |---|---|---|---|
  | 0 (anchor) | Mall | ~30×26 | 2-4 |
  | 1 | School | ~24×20 | 2-4 |
  | 2 | Theater | ~22×20 | 1-3 |
  | 3 | House | ~12×10 | 1-2 |
  | 4 | House | ~12×10 | 1-2 |
  | 5 | House | ~12×10 | 1-2 |
  | 6 | Corner store | ~12×12 | 1 |
  | 7 | Arcade | ~15×15 | 1-3 |
  | 8 | Library | ~16×14 | 1-3 |
  | 9 | Nightclub | ~18×16 | 1-3 |

  **Large (16 buildings):**
  | # | Archetype | Footprint (m) | Floors |
  |---|---|---|---|
  | 0 (anchor) | Office | ~34×30 | 3-7 |
  | 1 | Casino | ~32×28 | 2-7 |
  | 2 | Mall | ~32×28 | 2-4 |
  | 3 | School | ~24×20 | 2-4 |
  | 4 | Theater | ~24×22 | 1-3 |
  | 5 | House | ~12×10 | 1-2 |
  | 6 | House | ~12×10 | 1-2 |
  | 7 | House | ~12×10 | 1-2 |
  | 8 | House | ~12×10 | 1-2 |
  | 9 | Corner store | ~12×12 | 1 |
  | 10 | Corner store | ~12×12 | 1 |
  | 11 | Arcade | ~15×15 | 1-3 |
  | 12 | Arcade | ~15×15 | 1-3 |
  | 13 | Library | ~16×14 | 1-3 |
  | 14 | Nightclub | ~18×16 | 1-3 |
  | 15 | (spare slot — drop to 15 buildings if the dense layout can't fit all 16 without overlap; record a Ruling if so) |

## Review Focus

- A building's bounding circle must stay inside its own Floor/Roof discs at every story
  (`_check_buildings` already asserts this) — easy to miss when footprints grow unevenly between
  the ground floor and upper floors; keep every story the same footprint as before.
- Denser packing risks two buildings' bounding circles overlapping, or a building clipping the
  new (bigger) sky barrier or boundary fence — check this explicitly per arena before moving on,
  not just via the existing per-building tests, since no test currently checks building-vs-building
  overlap directly: add one (`_check_buildings_dont_overlap`, pairwise bounding-circle distance)
  to `arena_contract_check.gd` in Task 1 and keep it green in every later task.
- The large arena's Office (up to 7 stories, ~28m) pushes the sky barrier and `FLOOR_DOWN` much
  higher than the last pass needed — verify `_check_rooftop_launch` and `_check_sky_barrier` both
  still pass at the real height, not just at the old 35m probe ceiling.
- `_check_cover_building_gaps` and `_check_markers_outside_buildings` must stay green even though
  nearly every building moves — a dense layout is far more likely to accidentally snag a cover
  block or embed a marker than the old sparse one.
- The park's leftover space is now much smaller at this density — if a size's leftover space is
  too small for any sensible park, say so and treat the park as optional for that size only
  (recording a Ruling), rather than forcing an unplayably tiny one; `expect_park` in the `check()`
  call can be set `false` for that size if genuinely dropped.

---

### Task 1: Small arena (`arena_small_01.tscn`)

**Files:**
- Modify: `maps/arena_small_01.tscn` (via the godot-ai MCP scene tools — `Boundary`/`BoundaryHole`/`Floor` radius to 32m, `SkyBarrier` resized, `Buildings/Building1..6` rebuilt to the small roster above using the existing CSG recipe at the new construction dimensions, `Park` resized/repositioned, `Cover` repositioned as needed, `TagSpots`/`TeamZones`/`Spawns` repositioned for the new layout at unchanged counts 3/3/5)
- Modify: `tests/headless/arena_contract_check.gd` — `SMALL_ROSTER` (6 entries matching what you actually built), the small `check(...)` call's `min_zone_dist`, and add `_check_buildings_dont_overlap` (new function: for every pair of `Buildings/Building<i>` nodes, their bounding-circle centers are at least the sum of their bounding radii apart; call it once per arena from `_check_city`)

**Interfaces:**
- Consumes: the existing CSG recipe (unchanged shape, new dimensions) and the existing
  `ArenaContractCheck.check(...)` signature (unchanged) from `arena_contract_check.gd`.
- Produces: `_check_buildings_dont_overlap(arena: Node, size_name: String) -> void`, called by
  every later task's arena, and this task's final `SMALL_ROSTER` values other tasks don't depend
  on but must not collide with the new shared function's name.

- [ ] **Step 1: Resize the small arena's Floor/Boundary/BoundaryHole to radius 32m** via the
  godot-ai MCP scene tools; save the scene.
- [ ] **Step 2: Rebuild `Buildings/Building1..6`** to the small roster table above: for each,
  pick one concrete story count within its range, build Shell (0.35m wall inset for
  ShellHollow)/door cutout (1.7×2.45m)/window cutouts/Floor+Stairwell per story/Stairs (2.0m
  wide ramps, one flight per story including the top)/Roof+StairwellRoof/Parapet (0.5m) near the
  roof exit — same recipe as the existing buildings, new numbers. Place all 6 in loose
  street-like rows across most of the 32m-radius interior, Building1 (School) as the anchor.
- [ ] **Step 3: Resize/reposition `Park`** to whatever space is left; reposition `Cover` boxes
  as needed for the new layout.
- [ ] **Step 4: Reposition `TagSpots`/`TeamZones`/`Spawns`** (3/3/5, unchanged counts) to fit the
  new layout: Building1 at the same angle as one TagSpots marker (no farther out), one TagSpots
  marker moved onto Building1's roof.
- [ ] **Step 5: Resize `SkyBarrier`** (Ceiling + 12 Wall CollisionShape3Ds) to the new radius and
  the real tallest-building height + 41m margin.
- [ ] **Step 6: Write `_check_buildings_dont_overlap` in `tests/headless/arena_contract_check.gd`**
  and call it from `_check_city` for every arena (so it applies to small now and to medium/large
  once their tasks run it too).
- [ ] **Step 7: Update `SMALL_ROSTER` and the small `check(...)` call's `min_zone_dist`** in
  `tests/headless/arena_contract_check.gd` to match what you actually built.
- [ ] **Step 8: Run the full headless suite and the small net check**

Run: `godot --headless --path . res://tests/headless/arena_contract_check.tscn`
Run: `godot --headless --path . res://tests/headless/lobby_net_check.tscn -- --map=small` (and
whatever other headless/net checks this project already runs for a map change — see
`docs/superpowers/plans/2026-11-13-city-buildings.md`'s own verification steps for the exact
commands if this one is incomplete)
Expected: TEST PASS on all of them.

- [ ] **Step 9: Commit**

```bash
git add maps/arena_small_01.tscn maps/arena_small_01.tscn.import tests/headless/arena_contract_check.gd
git commit -m "feat: rescale the small arena to TagRush's own building and map scale"
```

---

### Task 2: Medium arena (`arena_medium_01.tscn`)

**Files:**
- Modify: `maps/arena_medium_01.tscn` (radius 46m, `Buildings/Building1..10` rebuilt to the
  medium roster, `Park`/`Cover` repositioned, markers repositioned at unchanged counts 4/4/6)
- Modify: `tests/headless/arena_contract_check.gd` — `MEDIUM_ROSTER` and the medium `check(...)`
  call's `min_zone_dist`

**Interfaces:**
- Consumes: `_check_buildings_dont_overlap` from Task 1 (already wired into `_check_city` for
  every arena — nothing to add here).
- Produces: this task's final `MEDIUM_ROSTER` values.

- [ ] **Step 1: Resize the medium arena's Floor/Boundary/BoundaryHole to radius 46m.**
- [ ] **Step 2: Rebuild `Buildings/Building1..10`** to the medium roster table above, same
  recipe and construction dimensions as Task 1, Building1 (Mall) as the anchor, all 10 in loose
  street-like rows across the 46m-radius interior.
- [ ] **Step 3: Resize/reposition `Park`; reposition `Cover`.**
- [ ] **Step 4: Reposition `TagSpots`/`TeamZones`/`Spawns`** (4/4/6, unchanged counts), Building1
  near one TagSpots marker, one TagSpots marker on Building1's roof.
- [ ] **Step 5: Resize `SkyBarrier`** to the new radius and real tallest-building height + 41m.
- [ ] **Step 6: Update `MEDIUM_ROSTER` and the medium `check(...)` call's `min_zone_dist`.**
- [ ] **Step 7: Run the full headless suite and the medium net check**

Run: `godot --headless --path . res://tests/headless/arena_contract_check.tscn`
Run: `godot --headless --path . res://tests/headless/lobby_net_check.tscn -- --map=medium`
Expected: TEST PASS on all of them.

- [ ] **Step 8: Commit**

```bash
git add maps/arena_medium_01.tscn maps/arena_medium_01.tscn.import tests/headless/arena_contract_check.gd
git commit -m "feat: rescale the medium arena to TagRush's own building and map scale"
```

---

### Task 3: Large arena (`arena_large_01.tscn`)

**Files:**
- Modify: `maps/arena_large_01.tscn` (radius 65m, `Buildings/Building1..15or16` rebuilt to the
  large roster, `Park`/`Cover` repositioned, markers repositioned at unchanged counts 5/6/8,
  `blocked_opposites = true`)
- Modify: `tests/headless/arena_contract_check.gd` — `LARGE_ROSTER` and the large `check(...)`
  call's `min_zone_dist`

**Interfaces:**
- Consumes: `_check_buildings_dont_overlap` from Task 1 (already wired in).
- Produces: this task's final `LARGE_ROSTER` values (15 or 16 entries — see the roster table's
  note on slot 15).

- [ ] **Step 1: Resize the large arena's Floor/Boundary/BoundaryHole to radius 65m.**
- [ ] **Step 2: Rebuild `Buildings/Building1..15(or 16)`** to the large roster table above, same
  recipe and construction dimensions, Building1 (Office, up to 7 stories) as the anchor, all
  buildings in loose street-like rows across the 65m-radius interior. If all 16 genuinely can't
  fit without overlap, drop to 15 (omit the spare slot) and record why in the task report.
- [ ] **Step 3: Resize/reposition `Park`; reposition `Cover`.** If the leftover space is too
  small for a sensible park at this density, drop it (`expect_park = false` in Step 6) and record
  why.
- [ ] **Step 4: Reposition `TagSpots`/`TeamZones`/`Spawns`** (5/6/8, unchanged counts,
  `blocked_opposites` stays true), Building1 near one TagSpots marker, one TagSpots marker on
  Building1's roof.
- [ ] **Step 5: Resize `SkyBarrier`** to the new radius and the real tallest-building height +
  41m — the Office at 7 stories (28m) likely makes this the tallest barrier of the three arenas;
  double check `_check_rooftop_launch`'s sweep actually reaches it.
- [ ] **Step 6: Update `LARGE_ROSTER` and the large `check(...)` call's `min_zone_dist` (and
  `expect_park` if dropped).**
- [ ] **Step 7: Run the full headless suite and the large net check**

Run: `godot --headless --path . res://tests/headless/arena_contract_check.tscn`
Run: `godot --headless --path . res://tests/headless/lobby_net_check.tscn -- --map=large`
Expected: TEST PASS on all of them.

- [ ] **Step 8: Commit**

```bash
git add maps/arena_large_01.tscn maps/arena_large_01.tscn.import tests/headless/arena_contract_check.gd
git commit -m "feat: rescale the large arena to TagRush's own building and map scale"
```

---

### Task 4: Whole-branch review and fix wave

Same shape as the previous city-buildings pass's final review: one reviewer reads all three
tasks' diffs together (not each in isolation — the shared `_check_buildings_dont_overlap`
function and the roster/radius/min_zone_dist numbers only make sense read across all three
arenas), checks every Review Focus item above, re-runs the full headless suite plus all three
net checks, then one fix wave for everything found, then one scoped re-review of just the fix.

- [ ] **Step 1: Dispatch the whole-branch reviewer** over `maps/arena_small_01.tscn`,
  `arena_medium_01.tscn`, `arena_large_01.tscn`, and `tests/headless/arena_contract_check.gd`.
- [ ] **Step 2: One fix wave** for every finding, bundled together (per
  `superpowers:subagent-driven-development`'s "no second fix wave" rule).
- [ ] **Step 3: Scoped re-review of the fix wave only.**
- [ ] **Step 4: Run the full headless suite and all three net checks one more time.**

Expected: TEST PASS everywhere, reviewer verdict Approved.

- [ ] **Step 5: Update `docs/notes/2026-combat-feel-check.md`** with a short "TagRush-scale
  rebuild feel check" section (what changed, anything still open) and commit everything from the
  fix wave together.

---

## Addendum: Tasks 5-8 (added after Task 4's whole-branch review)

Task 4's review found that every arena's buildings had been quietly shrunk close to their
pre-rescale sizes, because the inherited bounding-circle overlap check can't fit the plan's
TagRush-sized footprints into these arenas (circles need far more clearance area than rectangles
do) — and that all three arenas dropped their Park as a symptom of the same squeeze. The user
chose to rework the check rather than accept the shrunk sizes, so the real "match TagRush's
scale" goal is still open. This also absorbs the independent bugs Task 4 found (stairs too
steep, medium's radius never actually changed, medium's anchor not tallest, floating parapets, a
duplicate check) via a separate bundled fix wave dispatched immediately, in parallel with writing
this addendum, since those are independent of the rectangle-gap rework.

### Task 5: Rectangle-gap overlap check + small arena at true scale

**Files:**
- Modify: `tests/headless/arena_contract_check.gd` (replace bounding-circle overlap/clearance
  logic with a rectangle-gap check — reuse `_footprint_corners`/`_rect_gap` if they already exist
  in this file per the final review's reference, otherwise write them: minimum gap between any
  two rotated footprint rectangles, including building-vs-building, building-vs-Park, and
  building-vs-marker)
- Modify: `maps/arena_small_01.tscn` (rebuild all 6 buildings at the plan's original Global
  Constraints footprint targets: School ~22×18 2-4 floors, House ~12×10 1-2 floors ×2, Corner
  store ~12×12 1 floor, Arcade ~14×14 1-3 floors, Library ~16×14 1-3 floors; restore a real Park)
- Modify: `tests/headless/arena_contract_check.gd`'s `SMALL_ROSTER` and small `check(...)` call

**Interfaces:**
- Produces: the rectangle-gap check function(s), reused by Tasks 6 and 7 exactly as
  `_check_buildings_dont_overlap` was reused across Tasks 1-3.
- Consumes: the existing per-building CSG recipe and construction dimensions (unchanged from
  Tasks 1-3's fix wave), the existing marker/cover/sky-barrier conventions.

- [ ] **Step 1: Read `arena_small_01.tscn` and `arena_contract_check.gd`'s current overlap
  logic**, and the already-approved `arena_medium_01.tscn`/`arena_large_01.tscn` for the
  established recipe.
- [ ] **Step 2: Write/extend the rectangle-gap check** with a minimum walkable alley width (pick
  a concrete value, e.g. 2.5-3m, consistent with this project's player capsule and the plan's
  "loose street-like rows" framing) between any two footprints.
- [ ] **Step 3: Rebuild the small arena's 6 buildings** at the real target sizes above, using the
  "not a ring" density lesson from Tasks 1-3 (distinct radii bands from the start, not a single
  band) and the rectangle-gap check to verify spacing instead of circles.
- [ ] **Step 4: Restore a real Park** sized to whatever space is left once buildings use their
  real footprints.
- [ ] **Step 5: Update `SMALL_ROSTER` and the small `check(...)` call** (`expect_park=true`,
  recomputed `min_zone_dist` if needed).
- [ ] **Step 6: Run the full headless suite and the small net check.** Expected: TEST PASS.
- [ ] **Step 7: Commit.**

### Task 6: Medium arena at true scale (same rework, applied to `arena_medium_01.tscn`)

Same shape as Task 5: rebuild at the plan's real footprint targets using the rectangle-gap check
from Task 5, restore Park, update `MEDIUM_ROSTER`/call-site, run medium's net check + full suite,
commit.

### Task 7: Large arena at true scale (same rework, applied to `arena_large_01.tscn`)

Same shape, at the plan's real large-arena footprint targets (15-16 buildings), restore Park, run
large's net check + full suite, commit.

### Task 8: Second whole-branch review and fix wave

Scoped to Tasks 5-7's diff. One reviewer, one bundled fix wave if needed, one scoped re-review,
then finish per `superpowers:finishing-a-development-branch`.
