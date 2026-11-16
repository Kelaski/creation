# City streets, park and street props Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the three circular arenas into a gridded city — roads with sidewalks, crosswalks and
signals, a park the size of a full block, a mixed rim (facades, round/domed buildings, nature
patches, lots) that fills the empty edge, and a Blender-made street prop kit (cars, hydrants, news
boxes, bus stops, trash cans, lamps, signs, benches, trees…).

**Architecture:** One shared `@tool` street builder (`CityStreets`) reads a per-arena
`CityStreetSpec` Resource and the arena's `Floor` radius, and rebuilds roads/sidewalks/curbs/
crosswalks/lane marks/lamps/signals at `_ready` (editor and game) — never saved into the `.tscn`,
deterministic so every peer builds identical streets with no sync. Buildings move onto the
spec's blocks; rim pieces, the park and props are hand-placed via MCP as instanced prop scenes.
Tests read the same spec.

**Tech Stack:** Godot 4.7.2, GDScript (strict typing), godot-ai MCP for every scene/script edit,
Blender MCP for the prop kit (`.glb` export).

**Spec:** `docs/decisions/2026-11-15-city-streets.md` (this pass). Still binding and unreopened:
`2026-11-15-city-only.md` (no abstract Cover, radii 36/52/73m — small since grown to 39m, see below), `2026-11-14-tagrush-scale.md`
(building rosters: footprints, floor counts, anchor tallest), `2026-11-13-city-buildings.md`
(walkable interiors, real stairs ≤40°, open rooftops, markers never inside a room).

## Global Constraints

- Arenas stay circular: radius small **36m**, medium **52m**, large **73m**. Floor/Boundary/SkyBarrier untouched.
  *Amended (user decision, 2026-11-15, decision record row "Small arena radius"):* small grew **36 → 39m** to fit an intersection and a park block of its own — Floor/BoundaryHole 39m, Boundary 40m, SkyBarrier scaled by 39/36. Medium and large are unchanged.
- Street dimensions (TagRush `map_rules.gd`): road **6m**, sidewalk **3m**, alley **3.4–4.9m**, lot depth **12.6–39.8m**, block **≤62.4m**, street lamp every **28m**.
- Sidewalks are raised **0.15m** with a beveled edge on **both** sides; every bevel ≤ **20°** (the player has no step-up; a square lip acts as a wall).
- Road and sidewalk collision on `Motor.L_SOLID` (16). Solid props on `Motor.L_WALL` (2, "walls and furniture" — in `Combat.MASK_WALLS`, so they block bullets and grapple). Clutter props (hydrant, trash can, small sign) have **no collision**.
- Solid props: cars, bus stop shelter, news box, signal pole, street lamp, bench, planter, tree trunk, fountain, rock. Clutter: hydrant, trash can, street sign.
- Fairness (blocked spawn pairs, zone sightlines, every marker played) must pass **with all prop collision disabled** — props are bonus cover, never load-bearing. No abstract Cover boxes, under any name.
- Buildings keep their roster footprints and floor counts; they move onto blocks and rotate only in 90° steps. Rim pieces (`Rim/*`) are not in building rosters and not counted in roster/anchor checks.
- Park: one full block, lawn at least **20×20m** small, **26×26m** medium, **34×34m** large, with paths, trees, benches and a central fountain or statue.
- Props: `.glb` in `res://assets/models/street/`, collision meshes suffixed `-col`/`-convcol`, origins grid-aligned at the base centre, TF2-style low-noise topology; each wrapped in `res://props/street/<name>.tscn`.
- Never hand-edit `.tscn`/`.gd`; use godot-ai MCP. Never edit `project.godot`.

## Review Focus

- A prop or rim piece that silently carries fairness: the props-off fairness run is the guard — check it really disables every prop's collision (including instanced children), not just the top node.
- Curbs: a bevel that is walkable on the road side but square on the block side (or at a corner where two sidewalks meet) stops the player dead. The slope probe must sample corners, not just straight runs.
- Clipping at the circle: roads that end in a dead-end stub against the fence, or a signal placed at an "intersection" where one road was clipped away.
- Determinism: the builder must not use unseeded randomness or depend on node order that differs editor vs export — two peers must build identical colliders.
- Parked cars blocking a whole road or a building's only door; markers or spawns left on a road surface after the layout moved.

---

### Task 1: Street prop kit (Blender)

**Files:**
- Create: `assets/models/street/{car_a,car_b,car_c,hydrant,news_box,bus_stop,trash_can,traffic_signal,street_sign,street_lamp,bench,tree,planter,fountain,rock,shrub}.glb`
- Create: `props/street/<same names>.tscn` — root `Node3D` named after the prop, the imported model as child; solid props keep the importer-generated `StaticBody3D` from `-col`/`-convcol` and set it to layer `L_WALL` (2), mask 0; clutter and shrub have no collision body.
- Create: `props/street/traffic_signal.gd` — `class_name TrafficSignal extends Node3D`, `@export var cycle_s: float = 6.0`, `@export var phase_offset: float = 0.0`; a local `Timer` cycles green→amber→red emissive on three lamp meshes. Cosmetic only, no RPC.
- Test: `tests/headless/street_props_check.gd/.tscn`

Skills: `blender-director:blender-director`, `blender-modeler:blender-modeler`, `environment-artist:environment-artist`, `asset-optimization:asset-optimization`, `export-pipeline:export-pipeline`, `godot-prompter:assets-pipeline`, `godot-prompter:physics-system`

Rough sizes (metres, W×D×H): car 1.9×4.4×1.5, bus stop 3.5×1.6×2.6, news box 0.5×0.45×1.1, hydrant 0.4×0.4×0.8, trash can 0.6×0.6×1.0, signal pole 0.3 dia × 5.0 with a 3m arm, lamp 0.3 dia × 6.0, bench 1.8×0.6×0.85, tree trunk 0.5 dia (canopy 4m dia, canopy has no collision), planter 1.2×1.2×0.6, fountain 6 dia × 2.5, rock 1–2m.

- [ ] **Step 1: Write `street_props_check`**: for every prop scene, instantiate and assert: solid props have exactly one `StaticBody3D` with `collision_layer == 2` and `collision_mask == 0`; clutter props have no `CollisionObject3D`; the AABB base sits at y=0 (±0.02) and is centred on the origin in XZ (±0.05); the AABB size matches the rough size above within ±30%; `TrafficSignal` cycles colour after `cycle_s`.
- [ ] **Step 2: Run** `tests/tools/run_headless.sh street_props_check` → FAIL (scenes missing).
- [ ] **Step 3: Model, collide and export each prop**; build the wrapper scenes and `traffic_signal.gd` via MCP.
- [ ] **Step 4: Run the check** → `TEST PASS`; take one editor screenshot of all props lined up and attach it to the report.
- [ ] **Step 5: Commit.**

### Task 2: Street builder

**Files:**
- Create: `world/city/city_street_spec.gd` — `class_name CityStreetSpec extends Resource` with
  `@export var x_roads: PackedFloat32Array` (road centre-line x positions, north–south roads),
  `@export var z_roads: PackedFloat32Array` (east–west roads), `@export var road_width: float = 6.0`,
  `@export var sidewalk_width: float = 3.0`, `@export var curb_height: float = 0.15`,
  `@export var bevel_run: float = 0.45`, `@export var street_radius: float` (roads clipped to this circle; the band from here to the Floor radius is the rim, at least 10m deep),
  `@export var park_block: Vector2i` (index of the block between roads),
  `@export var lamp_spacing: float = 28.0`.
- Create: `world/city/city_streets.gd` — `@tool class_name CityStreets extends Node3D`;
  `@export var spec: CityStreetSpec`; `signal streets_built`;
  `func road_rects() -> Array[Rect2]` (XZ road surfaces after clipping),
  `func sidewalk_rects() -> Array[Rect2]`, `func block_rects() -> Array[Rect2]` (lots inside the sidewalks, clipped to `street_radius`),
  `func intersections() -> PackedVector2Array` (only where both roads survive clipping),
  `func is_on_road(p: Vector2) -> bool`.
  `_ready` (and spec `changed` in the editor) frees its generated children and rebuilds: road slabs, sidewalks with both-side bevels and corner bevels, crosswalk stripes and lane dashes (visual, no collision), `TrafficSignal` at each intersection corner pair, `street_lamp` every `lamp_spacing` along sidewalks. Roads that clip to the rim end in a sidewalk-capped end, not a bare stub. No randomness. Generated nodes use `owner = null` so they are never saved.
- Test: `tests/headless/city_streets_check.gd/.tscn` (scratch scene: a 52m Floor + `CityStreets` with a 3×3-road spec)

Skills: `godot-prompter:procedural-generation`, `godot-prompter:addon-development` (`@tool` lifecycle), `godot-prompter:physics-system`, `godot-prompter:3d-essentials`, `godot-prompter:resource-pattern`, `godot-prompter:godot-testing`

- [ ] **Step 1: Write `city_streets_check`** asserting: `streets_built` emitted; every road rect width == 6.0; sidewalks 3.0 wide either side of every road; no road rect extends past `street_radius`; `intersections()` count matches the expected crossings for the test spec; a downward ray grid (0.1m steps) across every sidewalk edge **and every corner** finds no height change steeper than 20° between neighbouring samples; a player capsule (`player.tscn`) walked straight across a sidewalk at walk speed is not stopped (horizontal speed stays > 80%); two `CityStreets` built from the same spec produce identical collider transforms; road/sidewalk bodies are on layer 16; the scene file saved after a build contains no generated nodes.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement the spec Resource and the builder** via MCP.
- [ ] **Step 4: Run** → `TEST PASS`; editor screenshot of the scratch scene.
- [ ] **Step 5: Commit.**

### Task 3: Small arena (`arena_small_01.tscn`)

**Files:**
- Create: `maps/streets/small_streets.tres` (`CityStreetSpec`)
- Modify: `maps/arena_small_01.tscn` — add `Streets` (`CityStreets`), move the 6 roster buildings onto blocks (90° rotations, a door facing a sidewalk), rebuild `Park` as a full block, add `Rim/*` pieces and `Props/*`, re-place `Spawns`/`TagSpots`/`TeamZones` off roads
- Modify: `tests/headless/arena_contract_check.gd` — new generic checks wired into `_check_city` (run for every arena that has a `Streets` node), and the small `check(...)` call's values

Skills: `godot-prompter:3d-essentials`, `godot-prompter:physics-system`, `environment-artist:environment-artist`, `godot-prompter:godot-testing`

New checks (written in this task, reused by Tasks 4–5):
- `_check_streets_layout`: `Streets` exists with a spec; `streets_built` fired; rim band (`Floor` radius − `street_radius`) ≥ 10m.
- `_check_nothing_on_roads`: every `Buildings/*`, `Rim/*` and solid `Props/*` footprint (via `_footprint_corners`/`_rect_gap`) has gap ≥ 0 from every sidewalk rect and every road rect — **except cars**, which may sit on a road only if their footprint is inside a road rect and within 0.3m of its edge (parked at the curb), and no road segment between intersections has cars on both edges at the same point (one lane always clear).
- `_check_markers_off_roads`: no `Spawns`/`TagSpots`/`TeamZones` marker has `is_on_road(xz) == true`.
- `_check_buildings_on_blocks`: every roster building footprint lies inside one `block_rects()` rect; its rotation is a multiple of 90°.
- `_check_park_block`: `Park/Lawn` is at least the size in Global Constraints and lies inside `block_rects()[park_block]`; the Park has ≥ 4 trees, ≥ 4 benches, 1 fountain/statue.
- `_check_rim_filled`: at the rim mid-radius, sample every 2°; no run of samples uncovered by a `Rim/*` piece's footprint (or a road end) longer than 12.6m of arc.
- `_check_fairness_without_props`: disable collision on every `CollisionObject3D` under `Props` (set layer 0, remember and restore), then re-run `_check_farthest_spawns_blocked` (where the arena uses it), `_check_every_marker_played` and the FFA/zone sightline checks; all must pass; restore.

- [ ] **Step 1: Write the new checks**, wire them, run `tests/tools/run_headless.sh arena_contract_check` → FAIL on small (no `Streets`).
- [ ] **Step 2: Author `small_streets.tres`**: pick road lines so the 6 roster buildings fit blocks with lot depths 12.6–39.8m and one block is the park.
- [ ] **Step 3: Lay out the arena**: Streets, buildings onto blocks, Park, Rim (mix of facades, round/domed buildings, green patches, a lot/alley), Props (cars at curbs, bus stop, news boxes, hydrants, trash cans by doors, benches, planters).
- [ ] **Step 4: Re-place markers** and fix any fairness failure by moving buildings/markers only.
- [ ] **Step 5: Run** the headless suite, `tests/tools/run_headless.sh match_flow_check`, the editor test suite, and `tests/tools/run_net_check.sh lobby small` → all PASS; editor screenshots from street level and overhead.
- [ ] **Step 6: Update** `docs/notes/2026-combat-feel-check.md` with a "City streets pass" section for small (coverage, what moved, any fairness fixes).
- [ ] **Step 7: Commit.**

### Task 4: Medium arena (`arena_medium_01.tscn`)

Same shape as Task 3 with `maps/streets/medium_streets.tres`, the 10 medium roster buildings, park lawn ≥ 26×26m, `run_net_check.sh lobby medium`. The checks already exist; only the medium `check(...)` values change.

Skills: same as Task 3.

### Task 5: Large arena (`arena_large_01.tscn`)

Same shape with `maps/streets/large_streets.tres`, the 16 large roster buildings, park lawn ≥ 34×34m, `run_net_check.sh lobby large`. Large has `blocked_opposites=true` and `_check_farthest_spawns_blocked`: the props-off fairness run is the one most likely to fail here — fix by moving buildings/markers only. Also re-check the documented open `Spawn90↔Spawn180` line; with a new layout it may close naturally — record either way.

Skills: same as Task 3.

### Task 6: Whole-branch review and fix wave

One reviewer reads all task diffs together, re-runs every headless suite, the editor suite and all three lobby net checks, and checks the Review Focus items explicitly (props-off run really disables everything; corner bevels; clipped road ends and signals; determinism; door-blocking cars; markers on roads). One bundled fix wave, one scoped re-review, then finish per `superpowers:finishing-a-development-branch`.

Skills: `godot-prompter:godot-code-review`
