# Small arena buildings Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the small arena's greybox buildings and rim pieces with Blender-modelled, type-shaped, decayed buildings (enterable, signed, dressed), proven first as collision-final blockouts.

**Architecture:** Each building is one Blender `.glb` (visible mesh, `-col`/`-convcol` collision, named empties) wrapped in a `props/buildings/<name>.tscn` scene with a shared `Building` script. Blockouts come first and pass the fairness suite plus a user playtest; detailed models then replace only the visible mesh. The arena contract check learns to read `Building` nodes; medium and large keep their CSG greybox and checks.

**Tech Stack:** Godot 4.7.2 (Jolt), GDScript (strict typing), godot-ai MCP, Blender MCP.

**Spec:** `docs/superpowers/specs/2026-11-18-small-arena-buildings-design.md`; decisions `docs/decisions/2026-11-18-building-models.md` (still binding: `2026-11-13-city-buildings.md`, `2026-11-14-tagrush-scale.md`, `2026-11-15-city-streets.md`, `2026-11-16-border-fence.md`, `2026-11-16-edge-billboards.md` where not reopened).

## Global Constraints

- Only the small arena (`maps/arena_small_01.tscn`) changes; medium and large stay greybox and must keep passing every check.
- Small stays radius 39m; roads unchanged (`maps/streets/small_streets.tres`); the border ring, fence and gates untouched.
- Storeys ~4m (`STORY_HEIGHT` in the contract check). House roofs pitched ≤ 30°.
- Collision layers by mesh-name prefix: `Floor…`/`Roof…` → `Motor.L_FLOOR` (1), `Ground…` → `Motor.L_SOLID` (16), everything else → `Motor.L_WALL` (2); mask 0. Furniture: car-sized and larger solid on `L_WALL`, small clutter no collision; the `no_wallrun` meta rule from `street_post_import.gd` applies to furniture.
- Every roster building enterable; **exactly two** have a stair route to the roof: the school (anchor) and the library. Every roof flat-standable.
- The school stays the tallest standable building; one TagSpot on its classroom-wing roof; sky barrier = tallest standable surface + 41m.
- Markers never inside a room; fairness must pass: farthest spawn pairs blocked, zone sightlines, every marker played and walkable out, no new perch over a spawn (20m rule).
- Sign texts exactly: `POOPVILLE ELEMENTARY`, `FARTCADE`, `THE STINKERSONS`, `FOR SALE – CHEAP!`, `STINKY'S CORNER MART`, `POOPVILLE PUBLIC LIBRARY – SHHH!`, `POOPVILLE PLANETARIUM`, `DOME DEPOT`, `THE ROUND BUN`.
- `.glb` into `res://assets/models/buildings/` and `res://assets/models/interior/`; scenes into `res://props/buildings/` and `res://props/interior/`; shared textures `res://assets/textures/city/`.
- godot-ai MCP for every `.gd`/`.tscn` edit; never edit `project.godot`; check the editor log for parse errors after `.gd` edits. Origins need not be grid-aligned.
- Subagents: Opus for design-heavy tasks (layout, models), Sonnet for scripted/test tasks; never Fable.

## Review Focus

- A broken window or decay gap that opens a new long sightline onto a spawn or zone (the old greybox had fewer openings) — Task 3's fairness run covers it; the reviewer checks each new opening.
- A stair route that a real player can't walk (a step over `slide_step_max`, a ceiling too low to stand at 1.8m, a landing too short) — Task 2's route walk.
- Collision that doesn't match the visible model after Task 5–7 (an invisible wall where a window looks open, or a hole where a wall looks solid) — each model task diffs collision against Task 3's blockout.
- A roof reachable by stairs on a building other than the school and library (an awning or rubble ramp counts only if it ends below the roof) — Task 2 asserts the roof-access count.
- Furniture that boxes a player in or blocks the only door of a room — Task 5–6 walk-out check per room.

---

### Task 1: Building contract (script, import, check)

**Files:**
- Create: `props/buildings/building.gd`, `assets/models/buildings/building_post_import.gd`, `assets/models/buildings/test_block.glb` (Blender: a 10×10m two-floor box with a door, one open and one boarded window, a stair ramp, a roof hole, `Stair0..Stair3`, `RoofAccess`, `Sign` empties), `props/buildings/test_block.tscn`
- Test: `tests/headless/building_contract_check.gd` + `.tscn`

**Interfaces:**
- Produces: `class_name Building extends Node3D` (`@tool`) with `@export var building_type: StringName`, `@export var sign_text: String`, `@export var sign_color: Color`, `@export var text_color: Color`, `@export var floors: int`, `@export var roof_access: bool`; `func footprint() -> PackedVector2Array` (world XZ convex outline of its collision), `func roof_height() -> float` (highest standable top, world y), `func stair_route() -> PackedVector3Array` (world positions of `Stair0..N` in order), `func roof_exit() -> Vector3` (`RoofAccess`, or `Vector3.INF` without one), `func sign_label() -> Label3D`.
- Produces: post-import naming → layer rule from Global Constraints; keeps empties as `Marker3D`.

Skills: `godot-prompter:assets-pipeline`, `godot-prompter:physics-system`, `godot-prompter:godot-testing`, `blender-modeler:blender-modeler`, `export-pipeline:export-pipeline`

- [ ] RED: `building_contract_check` on `test_block.tscn` — collision bodies' layers per prefix (`Floor`/`Roof` = 1, `Ground` = 16, walls = 2, masks 0); `stair_route().size() == 4` in order; `roof_exit()` at the roof; `footprint()` ≈ 10×10 (±0.1); `roof_height()` ≈ 8.0 (±0.1); `sign_label().text == sign_text`, facing the sign empty's −Z; the open window passes a ray, the boarded one blocks it.
- [ ] Blender test block + export; post-import script; `Building` script → GREEN; editor suite; commit.

### Task 2: Arena contract check reads `Building` nodes

**Files:**
- Modify: `tests/headless/arena_contract_check.gd` (building section: `Building` nodes take the contract path, CSG `Building<N>` keep today's checks; small's roster entry becomes `{type, floors, roof_access}`)
- Create: `tests/headless/building_route_check.gd` + `.tscn` (walks every `Building` in an arena along its stair route)

**Interfaces:**
- Consumes: Task 1's `Building` API.

Skills: `godot-prompter:godot-testing`, `godot-prompter:player-controller`

- [ ] Contract-path checks: footprints don't overlap (`MIN_STREET_GAP` 2.5m) and stay off roads and sidewalks; inside the Floor; base at y = 0; anchor tallest by `roof_height()`; rooftop TagSpot on the anchor within its footprint at `roof_height() + 0.2`; sky barrier ≥ tallest + 41; exactly two `roof_access` buildings, each `roof_exit()` reached; no other roof reachable by walking (rays from every decay ramp/awning end stay below `roof_height() - 1`).
- [ ] Route walk: a real player steered waypoint to waypoint (sprint, mantle allowed, no abilities) reaches each `Stair*` in turn within 6 s per leg, then the roof exit where there is one; test on `test_block` first (RED by removing a waypoint's floor), then GREEN.
- [ ] Medium and large unchanged and passing; commit.

### Task 3: Small arena blockout (playtest gate)

**Files:**
- Create: blockout `.glb` + scene for `school`, `arcade`, `house_north`, `corner_store`, `library`, `bungalow` under `assets/models/buildings/` / `props/buildings/`; rim `planetarium_dome`, `dome_depot`, `round_bun`; `Rim/Lot` reshaped
- Modify: `maps/arena_small_01.tscn` (swap `Buildings/Building1..6` for the instances at the spec's targets, move the lot, re-place markers), `docs/notes/2026-combat-feel-check.md`

Skills: `blender-director:blender-director`, `blender-modeler:blender-modeler`, `environment-artist:environment-artist`, `export-pipeline:export-pipeline`, `godot-prompter:3d-essentials`, `godot-prompter:physics-system`

- [ ] Blockouts: plain boxes but final shape and collision — floors, stairs, the two roof routes, every open/boarded window, every decay route from the spec, interior walls; furniture as placeholder boxes in the building scenes (sized like the real pieces).
- [ ] Swap into the arena; re-place markers; full fairness run (`arena_contract_check`, `tag_spawns_check`, `building_route_check`, `border_smooth_check`, `city_streets_check`, `street_props_check`), full headless suite, editor suite, `run_net_check.sh lan` and `lobby small`.
- [ ] Screenshots (street level at each building, the schoolyard, both roofs) to the user; commit.
- [ ] **STOP: user playtest.** Fix what the playtest finds before Task 4.

### Task 4: Shared city textures and interior furniture kit

**Files:**
- Create: `assets/textures/city/{brick,plaster,boards,concrete,grime,cracks}.png` (hand-painted, ≤ 1024px, tiling), shared materials in `assets/materials/city/`; furniture `.glb`s in `assets/models/interior/` (lockers, bleachers, teacher_desk, school_desk, arcade_cabinet, shelf, counter, sofa, fridge, wardrobe, bookcase, kitchen_counter) and scenes in `props/interior/`; `assets/models/interior/interior_post_import.gd`
- Test: extend `tests/headless/street_props_check.gd` (or a new `interior_props_check`) — solid pieces on layer 2 mask 0, `school_desk` and other clutter without collision, `no_wallrun` set per the size rule.

Skills: `texture-workflow:texture-workflow`, `blender-modeler:blender-modeler`, `asset-optimization:asset-optimization`, `export-pipeline:export-pipeline`, `godot-prompter:assets-pipeline`

- [ ] RED check → textures, materials, kit → GREEN; lineup render to the user; commit.

### Task 5: Detail models — school and library

**Files:**
- Modify: `assets/models/buildings/{school,library}.glb` (visible mesh only; collision unchanged from Task 3 unless a fix is approved), their scenes (real furniture, sign colours)

Skills: `blender-director:blender-director`, `environment-artist:environment-artist`, `texture-workflow:texture-workflow`, `asset-optimization:asset-optimization`, `export-pipeline:export-pipeline`, `godot-prompter:3d-essentials`

- [ ] Model to the spec (type shape, decay, overgrowth, boarded/broken windows); collision diff against the blockout (same shapes ±0.05m); walk-out check from every room with the real furniture; signs; full fairness run; screenshots; commit.

### Task 6: Detail models — arcade, corner store, north house, bungalow

Same files pattern and steps as Task 5 for the four buildings; the arcade and bungalow read fairly intact, the store looted, the north house run down. Skills as Task 5.

### Task 7: Rim pieces and the lot

**Files:**
- Modify: `assets/models/buildings/{planetarium_dome,dome_depot,round_bun}.glb`, their scenes, `Rim/Lot` (cracked asphalt, faded bays, weeds, one wrecked car — reuse `car_*` with a wreck variant if needed), grass patches dressed with existing `tree`/`rock`/`shrub` props

Skills as Task 5, plus `godot-prompter:3d-essentials`.

- [ ] Models, signs, rim coverage still honest in `arena_contract_check`; screenshots; commit.

### Task 8: Whole-branch review and fix wave

Skills: `godot-prompter:godot-code-review`

- [ ] Full headless suite, editor suite, `run_net_check.sh lan|lag`, `lobby small|medium|large`; draw-call/triangle budget check of the small arena against greybox (report numbers); Opus whole-branch review; one fix wave; commit.
