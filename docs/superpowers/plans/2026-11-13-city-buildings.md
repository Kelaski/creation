# City Buildings (Set-Maps Redesign) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Redesign the three set-maps arenas in place — doubled radius (4x area), walkable multi-story buildings (varied footprint/story-count archetypes: school, mall, house, etc.), a park, and the same lobby/selection system unchanged. Renamed `arena_<size>_01.tscn` now that each size will eventually hold more than one map.

**Architecture:** Every building is the same CSG recipe (a hollow exterior shell, floor slabs with aligned stairwell holes, a ramp through each hole, an open walkable roof) at different dimensions. Buildings and the park are placed by a rule (angular slots, an anchor near a tag spot, an open through-core, no overlaps) that a human or a future task can repeat for a second map per size — not fixed coordinates. One marker per arena moves onto a rooftop. The sky barrier's ceiling height is recomputed from the tallest roof, not the ground.

**Tech Stack:** Godot 4.7.2, typed GDScript, Jolt, godot-ai MCP.

**Spec:** `docs/decisions/2026-11-13-city-buildings.md` (decisions, including the reopened rows of `2026-11-13-set-maps.md`), plus the approved design in this conversation (the CSG recipe, the placement rule, summarized below).

## Global Constraints
- Strict static typing; `@onready`/`@export`/composition/signals-in-code (CLAUDE.md). Scripts/scenes via the godot-ai MCP, saved via MCP; filesystem scan after a new `class_name`, before any headless run.
- Renamed files: `maps/arena_small.tscn` → `maps/arena_small_01.tscn`, `arena_medium.tscn` → `arena_medium_01.tscn`, `arena_large.tscn` → `arena_large_01.tscn`. `NetTestMap.ARENA_SCENES` keeps its `Dictionary[String, PackedScene]` shape (size → one scene) — just repoint the three values to the renamed files. **Do not** build a size → list-of-maps system in this plan; there's nothing to pick between yet.
- New radii (doubled, 4x area): small 14→28 m, medium 22→44 m, large 30→60 m. `Boundary`/`BoundaryHole` follow the same +1/-0 m pattern as today (outer = radius+1, inner = radius). `Floor` height/sides/`y=-0.5`/`collision_layer 16` unchanged; `Boundary` height 8/`y=4`/`collision_layer 16`; `BoundaryHole` `operation=2` (SUBTRACTION), height 9.
- **The Building CSG recipe** (every building, any archetype):
  ```
  Building<N> (Node3D)
  ├── Shell (CSGBox3D, UNION): size = (footprint_x, total_height, footprint_z), y = total_height/2,
  │     collision_layer = 2 (L_WALL), material = res://maps/grid_wall.tres
  │   ├── ShellHollow (CSGBox3D, SUBTRACTION): size = (footprint_x - 0.6, total_height + 1.0, footprint_z - 0.6),
  │   │     y = 0 (relative to Shell) — 0.3 m wall thickness each side, 0.5 m taller than Shell so it punches both caps
  │   ├── DoorCutout (CSGBox3D, SUBTRACTION): a 2.0 m wide x 2.4 m tall x (wall_thickness + 0.4 m) deep box, centered on
  │   │     one exterior face at ground level (y spanning 0 to 2.4 relative to Shell's base), so the opening reaches the floor
  │   └── Window<story><side> (CSGBox3D, SUBTRACTION): one or more per story (at least one per story above ground),
  │         1.2 m wide x 1.4 m tall, centered at that story's mid-height, on any exterior face
  ├── Floor<story> (CSGBox3D, UNION), one per story above the ground floor (so a 2-story building has one Floor2,
  │     a 3-story building has Floor2 and Floor3): size = (footprint_x - 0.6, 0.3, footprint_z - 0.6) (the interior
  │     clear span), y = (story - 1) * story_height, **collision_layer = 1 (L_FLOOR** — "interior floors and roofs,
  │     Phantom can drop through", `player/motor/motor.gd` — this is interior content, not the outdoor/ground-level
  │     `Floor`/`Boundary`, which stay on L_SOLID (16) as already built**)**, material = res://maps/grid_floor.tres
  │   └── Stairwell<story> (CSGBox3D, SUBTRACTION): a 2.0 x 0.4 x 3.0 m hole, same (x, z) on every floor of this
  │         building (pick one consistent interior corner), so the stairs line up
  ├── Stairs<flight> (CSGBox3D, UNION), **exactly `stories` flights per building** (flight 1: ground→Floor2 or,
  │     for a 1-story building, ground straight to the Roof; flight k for k < stories: Floor<k>→Floor<k+1>; the
  │     final flight stories: the top floor (or ground, if stories=1) up to the Roof — **every building, including
  │     every 1-story one, needs a way onto its own roof**): a sloped ramp through the Stairwell hole above it,
  │     spanning from this flight's floor height to the next, collision_layer = 1 (L_FLOOR, same reasoning as Floor<story>),
  │     material = res://maps/grid_floor.tres (its rotation/size are this task's own judgment — a ramp steep enough to
  │     fit the stairwell footprint but shallow enough to walk up at normal speed, per `player/motor/move_tuning.gd`'s
  │     `mantle_max`/gravity — a slope under ~50° is safe)
  └── Roof (CSGBox3D, UNION): size = (footprint_x, 0.3, footprint_z) (the FULL footprint, no wall-thickness inset — a
        real roof overhangs slightly), y = total_height, collision_layer = 1 (L_FLOOR, same reasoning as Floor<story>),
        material = res://maps/grid_floor.tres
      └── StairwellRoof (CSGBox3D, SUBTRACTION): **always present** (every building's top flight reaches the Roof
        through a hole, not just multi-story ones) — same (x, z) as the stairwell below
  ```
  `story_height = 4.0 m` for every archetype in this plan; `total_height = stories * 4.0`.
- **The roster** (exact per arena — name is descriptive only, same recipe, no theme art):
  | Size | Building | footprint_x × footprint_z | stories | total_height |
  |---|---|---|---|---|
  | small | School | 14 × 10 | 2 | 8 |
  | small | Corner store | 9 × 9 | 1 | 4 |
  | small | Arcade | 10 × 8 | 1 | 4 |
  | medium | Mall | 20 × 14 | 1 | 4 |
  | medium | School | 14 × 12 | 2 | 8 |
  | medium | House | 9 × 9 | 1 | 4 |
  | medium | Library | 12 × 10 | 2 | 8 |
  | medium | Nightclub | 11 × 11 | 1 | 4 |
  | large | Mall | 24 × 16 | 2 | 8 |
  | large | School | 16 × 14 | 3 | 12 |
  | large | Office | 12 × 12 | 2 | 8 |
  | large | House | 9 × 9 | 1 | 4 |
  | large | Casino | 18 × 14 | 2 | 8 |
  | large | Theater | 16 × 12 | 1 | 4 |
  | large | Arcade | 10 × 8 | 1 | 4 |
- **The placement rule** (for the builder of each arena to follow, not a fixed coordinate list):
  1. Divide 360° into one angular slot per building + the park, sized roughly proportional to footprint area (a bigger building's slot is wider).
  2. Place each building's center at whatever radius clears the arena edge (its footprint's half-diagonal + 2 m margin ≤ the arena's `Floor` radius) while keeping the innermost ~40% of the radius mostly open as a through-core — a guideline to keep clear for movement/grapple flow, not a hard boundary; it's fine for a building to dip into it if the footprint genuinely needs the room.
  3. The **anchor building** (School for small; Mall for medium and large) is placed at the same angle as one of the arena's `TagSpots` markers, at a larger radius than that marker — "near the objective," not overlapping it.
  4. The **park** fills whichever angular gap is left largest, sized to fit comfortably in it (starting point: ~10×10 small, ~14×14 medium, ~18×18 large, adjusted to what the actual leftover gap allows).
  5. No two buildings' (or a building's and the park's) bounding circles (half-diagonal + 2 m) may overlap.
- **Park contents** (same every arena, scaled to its footprint): a low perimeter wall or hedge line (CSGBox3D strips, ~0.6 m tall, `collision_layer` 2), 2–4 bench-sized boxes (~1.5×0.5×0.5 m, `collision_layer` 2), one fountain-shaped centerpiece (a `CSGCylinder3D`, ~1.5 m radius, ~1 m tall, `collision_layer` 16 so it's walkable-adjacent cover, not a wall) — all `material = res://maps/grid_wall.tres` except the fountain base, which uses `grid_floor.tres`. No shell/floor/stairs/roof.
- **Rooftop marker:** exactly one `TagSpots` or `TeamZones` marker per arena (the builder's choice which) is positioned at `(anchor_building.x, anchor_building.total_height + 0.2, anchor_building.z)` instead of street level — `+0.2` clears the 0.3 m-thick `Roof` slab's top surface (`total_height + 0.15`) by the same 0.05 m the street markers sit above the ground `Floor`'s top surface; `+0.05` alone would embed the marker inside the slab — on the anchor's roof footprint, reachable by its stairs.
- **Sky barrier:** `Ceiling`'s y becomes `tallest_building.total_height + 41.0` (the existing ground-level margin, now measured from the highest standable surface). The 12 `Wall<N>` collision boxes keep their existing radius/width formula (`2*(R+1)*tan(15°)+0.4` wide, at 30° steps, inner face at the arena's `Floor` radius) but their height/y must now span from the ground up to the new ceiling height (not the old 42 m span) — i.e., each wall's `y` center and `BoxShape3D.size.y` change to cover `[-1, ceiling_y]`.
- Naming inside each arena: `Buildings` (Node3D, groups every `Building<N>`), `Park` (Node3D). Both are new siblings of `Floor`/`Boundary`/`Cover`/`TagSpots`/`TeamZones`/`Spawns`/`Sun`/`SkyBarrier` under the `Arena` root.

## Review Focus
1. **A building's bounding circle crosses the arena's outer edge or swallows the whole through-core**, because its footprint didn't actually fit the slot it was given. Test in Tasks 3–5 (a per-building radial-clearance assertion in the contract check).
2. **Two buildings (or a building and the park) overlap**, stacking collision and making a dead zone. Test in Tasks 3–5 (pairwise bounding-circle distance check, same spirit as the existing Cover-overlap check).
3. **A stairwell hole doesn't line up between floors**, leaving a floor with no way up (or down) from the one below. Test in Tasks 3–5 (sample points along each `Stairs<flight>` ramp; each must have floor-below within a small tolerance, confirming a continuous walkable path from ground to roof).
4. **The sky barrier doesn't clear a rooftop launch** on the tallest building, letting a player escape from up there even though ground-level escapes are blocked. Test in Task 6 (recompute the probe heights used by `_check_sky_barrier` relative to the new, taller ceiling, and add a probe starting from the tallest building's roof height, not just from the arena's middle).
5. **The rooftop marker fails the existing floor-below / out-of-Cover checks** because the contract check's helpers assume street-level `y=0.05` and a nearby floor slab at `y≈0`, not a roof at `y=building height`. Test in Task 6 (confirm `_check_markers`' floor-below ray still finds the Roof slab correctly below a rooftop marker; adjust the ray's search distance if the existing 1 m isn't enough now that it's checking against a roof far above street level).

---

### Task 1: Rename the three arenas to `_01`, update every reference
Model: **Haiku**. Skills: `godot-prompter:scene-organization`

**Files:**
- Rename (via the godot-ai MCP filesystem tools, or git mv + MCP re-scan): `maps/arena_small.tscn` → `maps/arena_small_01.tscn` (and its `.tscn.uid` if one exists), same for medium/large.
- Modify: `maps/net_test_map.gd` (`ARENA_SCENES`'s three preload paths), `tests/headless/arena_contract_check.gd` (its three `check(...)` calls' `arena_path` argument).

**Interfaces:** No behavioral change — `ARENA_SCENES`'s keys (`"small"`/`"medium"`/`"large"`) and every other symbol are untouched; only the three file paths change.

- [ ] **Step 1:** Rename the three files (and their `.uid` siblings if present) via the MCP filesystem tools. Filesystem scan after.
- [ ] **Step 2:** Update the two files listed above to the new paths.
- [ ] **Step 3:** Run `bash tests/tools/run_headless.sh arena_contract_check`, `match_flow_check`, `tag_check`, `lobby_check`, `main_check`. Expected: RESULT: PASS each (no behavior changed, only paths).
- [ ] **Step 4:** Commit `chore: rename arena scenes to _01, one of several maps per size to come`.

### Task 2: Extend the contract check for buildings, the park, and the rooftop marker
Model: **Opus** (new test infrastructure several later tasks depend on; getting the assertions right matters more than the arenas' own content).
Skills: `godot-prompter:godot-testing`, `godot-prompter:physics-system`

**Files:**
- Modify: `tests/headless/arena_contract_check.gd`

**Interfaces:**
- `check(...)` gains parameters describing what to expect, e.g. `buildings: Array[Dictionary]` (one entry per building: `{"footprint": Vector2, "stories": int}`), `park_center_hint: bool = true` (just "a Park node exists with at least one of each prop kind"), `anchor_index: int` (which building in the array is the anchor, for the near-a-tag-spot check), `rooftop_group: String` (`"TagSpots"` or `"TeamZones"`, whichever this arena promoted). Tasks 3–5 will each pass their own roster from the Global Constraints table.
- New checks, each following the existing `_check(ok, what)` pattern:
  - `_check_buildings(arena, buildings, size_name) -> Array[Node]` (returns each `Building<N>` node): for every expected building, a `Buildings/Building<N>` node exists with a `Shell` (CSGBox3D, collision_layer 2), a `Roof` (CSGBox3D, collision_layer 16) at `y ≈ stories*4.0`, and `(stories - 1)` `Floor<k>` nodes (collision_layer 16) at the expected heights. No building's bounding circle (half-diagonal of its footprint + 2 m, centered on `Shell`'s global x/z) overlaps another's or the Park's (Review Focus 2).
  - `_check_stairs_reachable(building_node, stories) -> void` (Review Focus 3): for each story transition, sample 3 points along that `Stairs<flight>` node's global extent and confirm each has floor (the ramp itself, or the floor above/below it) within 1 m, using the same ray technique `_check_markers` already uses.
  - `_check_park(arena, size_name) -> void`: a `Park` node exists with at least one CSGBox3D (collision_layer 2, for the wall/hedge or a bench) and at least one `CSGCylinder3D` (collision_layer 16, the fountain), and its bounding area doesn't overlap any building's.
  - `_check_anchor_near_tagspot(buildings_nodes, anchor_index, tag_spots, size_name) -> void`: the anchor building's (x, z) and some `TagSpots` marker's (x, z) share the same angle from the arena center within a few degrees (confirms "near the objective" rather than checking an exact distance).
  - `_check_rooftop_marker(arena, rooftop_group, anchor_building, size_name) -> void`: exactly one marker in the named group has `y` within 0.1 m of the anchor building's roof height (the rest stay at street `y≈0.05`); that marker's floor-below ray (reused from `_check_markers`, widened if needed per Review Focus 5) finds the anchor's `Roof` slab.
- Keep every existing check (`_check_cover_props`, `_check_light`, `_check_sky_barrier`, `_check_materials`, `_check_markers`, `_check_opposite_spawns_blocked`) working exactly as today — Tasks 3–5 still call `check(...)` the same way, just with the new parameters added.

- [ ] **Step 1: Write the failing calls.** Extend `_ready()`'s three `check(...)` calls with the new parameters, using the roster table above (this will fail — the arenas don't have `Buildings`/`Park` nodes yet, since Task 1 only renamed files).
- [ ] **Step 2:** Run `bash tests/tools/run_headless.sh arena_contract_check`. Expected: FAIL on every new assertion (building/park/anchor/rooftop checks), existing assertions (Cover, light, sky barrier, materials, markers, min_zone_dist) still PASS.
- [ ] **Step 3:** Implement the new `_check_*` functions and the `check(...)` signature change.
- [ ] **Step 4:** This task's own run will still show the new building/park assertions failing (the arenas don't have buildings yet) — that's expected and correct for now; confirm the *existing* assertions (Cover, light, sky barrier, materials, old marker counts) still pass unchanged, and that the new assertions fail with a clear message (not a script error) naming what's missing. This proves the check is a real, working contract for Tasks 3–5 to build against.
- [ ] **Step 5:** Commit `test: arena contract check covers buildings, the park, the anchor and the rooftop marker`.

### Task 3: `arena_small_01.tscn` — doubled radius, 3 buildings, park, rooftop marker
Model: **Opus** (first building-bearing arena; establishes the pattern Tasks 4–5 copy).
Skills: `godot-prompter:scene-organization`, `godot-prompter:3d-essentials`, `godot-prompter:physics-system`

**Files:**
- Modify: `maps/arena_small_01.tscn` (via the godot-ai MCP): double `Floor`/`Boundary`/`BoundaryHole`'s radii (see the exact numbers in the note below); `SkyBarrier` per the Global Constraints formula; add `Buildings` (School 14×10×2, Corner store 9×9×1, Arcade 10×8×1, per the recipe) and `Park` (~10×10, scaled to its actual leftover slot) per the placement rule; promote one marker to the School's roof.
- Modify: `tests/headless/arena_contract_check.gd` (this arena's `check(...)` call: new radius-derived `min_zone_dist` stays 10.0 — unchanged, it's a separate tuning value, not tied to arena radius — plus the new building/park/anchor/rooftop arguments from Task 2, using the small roster).

**Note on the radius numbers:** "doubled" means the *arena's* radius (`Floor`=14→28, which makes `Boundary`=15→... the Boundary/BoundaryHole radii are `Floor.radius + 1` / `Floor.radius`, so `Boundary`=29, `BoundaryHole`=28) and the existing `TagSpots`/`TeamZones`/`Spawns` ring radii (currently 7/10.5/8.4) also double (14/21/16.8), keeping every marker's position proportionally the same within the bigger circle — but marker *angles* stay as they are today (0°/120°/240° etc.) unless the placement rule's anchor step needs a specific one reused for the building, in which case keep that angle and just place the building farther out along it.

**Interfaces:**
- No new GDScript — this task is scene content only, following Task 1 and Task 2's established recipe and check.

- [ ] **Step 1: Write the failing check.** Update this arena's `check(...)` call in `arena_contract_check.gd` with the doubled radius expectations (if the check asserts radius — if not, skip; the min_zone_dist/counts stay the same) plus the small roster's buildings/park/anchor/rooftop arguments.
- [ ] **Step 2:** Run `bash tests/tools/run_headless.sh arena_contract_check`. Expected: FAIL on every small-arena building/park/anchor/rooftop assertion (the content doesn't exist yet), other arenas' assertions unaffected.
- [ ] **Step 3:** Double `Floor`/`Boundary`/`BoundaryHole`'s radii and the three marker rings' radii (keep angles). Build the 3 buildings and the park per the placement rule and the CSG recipe, via the godot-ai MCP. Promote one marker to the School's roof. Update `SkyBarrier` per the sky-barrier formula (tallest building here is the School at 8 m, so ceiling = 8 + 41 = 49 m; walls' height/y span adjusted to match).
- [ ] **Step 4:** Run `arena_contract_check`. Expected: RESULT: PASS (small arena's assertions; medium/large untouched by this task, still passing their own as before). Also run `tag_check`, `combat_check` to confirm nothing that reads this arena's markers broke.
- [ ] **Step 5:** Commit `feat: the small arena gets buildings, a park, and a doubled radius`.

### Task 4: `arena_medium_01.tscn` — doubled radius, 5 buildings, park, rooftop marker
Model: **Sonnet**. Skills: `godot-prompter:scene-organization`, `godot-prompter:3d-essentials`

**Files:** Same shape as Task 3, for the medium arena and its roster (Mall, School, House, Library, Nightclub — see the Global Constraints table). Tallest building here is the School/Library at 8 m, so sky barrier ceiling = 8 + 41 = 49 m — **except** check whether the Mall (4 m) or School/Library (8 m) is actually the tallest before computing; use the real tallest value.

- [ ] **Step 1:** Extend `arena_contract_check.gd`'s medium-arena call with its roster.
- [ ] **Step 2:** Run it. Expected: FAIL (content missing).
- [ ] **Step 3:** Double the radii; build the 5 buildings and park per the placement rule and Task 3's established CSG pattern; promote one marker; update the sky barrier.
- [ ] **Step 4:** Run `arena_contract_check`, `tag_check`, `combat_check`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: the medium arena gets buildings, a park, and a doubled radius`.

### Task 5: `arena_large_01.tscn` — doubled radius, 7 buildings, park, rooftop marker
Model: **Sonnet**. Skills: `godot-prompter:scene-organization`, `godot-prompter:3d-essentials`

**Files:** Same shape, for the large arena and its roster (Mall, School, Office, House, Casino, Theater, Arcade). Tallest building is the School at 12 m, so sky barrier ceiling = 12 + 41 = 53 m.

- [ ] **Step 1:** Extend `arena_contract_check.gd`'s large-arena call with its roster.
- [ ] **Step 2:** Run it. Expected: FAIL (content missing).
- [ ] **Step 3:** Double the radii; build the 7 buildings and park; promote one marker; update the sky barrier (ceiling 53 m).
- [ ] **Step 4:** Run `arena_contract_check`, `tag_check`, `combat_check`. Expected: PASS, all three arenas now fully green.
- [ ] **Step 5:** Commit `feat: the large arena gets buildings, a park, and a doubled radius`.

### Task 6: Sky-barrier rooftop-escape check, and the rooftop-marker check's floor search
Model: **Opus** (Review Focus 4 and 5 — both are "something an automated check must catch, that a purely-content task wouldn't think to add").
Skills: `godot-prompter:godot-testing`, `godot-prompter:physics-system`

**Files:**
- Modify: `tests/headless/arena_contract_check.gd` (`_check_sky_barrier`, `_check_markers` or `_check_rooftop_marker`).

**Interfaces:**
- `_check_sky_barrier` gains a probe starting from the tallest building's roof height (not just the arena's middle at street level): grapple (27 m reach + 6.5 m end_pop), rocket jump (8 m), and warp (~10 m) reach, all added on top of that roof height, must still be caught by the ceiling — assert no open ray upward from a point at `(anchor_building.x, anchor_building.total_height, anchor_building.z)` out to the ceiling height.
- `_check_markers`' floor-below ray (or a dedicated path for the rooftop marker) must actually reach the `Roof` slab now that one marker sits far above street level — if the existing ray's search distance (1 m) is too short relative to where the Roof slab sits, this task fixes that distance for the rooftop case specifically, without loosening the street-level case.

- [ ] **Step 1: Write the failing cases.** Add the rooftop-escape probe to each arena's `_check_sky_barrier` call; confirm the rooftop marker's floor-below assertion is real (not accidentally always passing — delete the marker's `y` offset locally in a throwaway test to confirm the check would fail without it, then restore).
- [ ] **Step 2:** Run `arena_contract_check`. Expected: these new assertions FAIL if Task 3/4/5's sky barriers or rooftop markers have any gap; PASS if they're already correct (if so, this task becomes a verification-only pass — say which).
- [ ] **Step 3:** Fix whichever arena's sky barrier or rooftop marker doesn't clear, in that arena's own `.tscn` file.
- [ ] **Step 4:** Run `arena_contract_check` again. Expected: RESULT: PASS, every arena.
- [ ] **Step 5:** Commit `test: sky barrier blocks a rooftop launch too; the rooftop marker's floor check is real`.

### Task 7: Full-stack regression and feel check
Model: **Opus**. Skills: `godot-prompter:godot-testing`, `godot-prompter:godot-debugging`

**Files:** Modify `docs/notes/2026-combat-feel-check.md` (a city-buildings section).

- [ ] **Step 1:** Run every headless check, the editor suite, and the net checks `lan`, `combat`, `tag`, and `lobby` (small, medium, and large — reusing the override from the original set-maps plan's Task 7 if it still exists in `tests/tools/run_net_check.sh`; add one if it doesn't). All must pass.
- [ ] **Step 2:** Fix anything the full-stack run finds that the unit-level checks missed, test-first, in the owning arena/file from Tasks 1–6.
- [ ] **Step 3:** Commit the notes `docs: city buildings feel check`.
