# Border fence and roads past the border Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the arena border a see-through fence with gates that you can wall-ride like any
other wall, and run every rim-reaching road through the rim band, through a gate, and ~60m past
the border.

**Architecture:** Fix the wall-run so it follows curving walls (motor), and replace each arena's
`Boundary` ring + `SkyBarrier` side walls with one shared `@tool` `ArenaBorder` node that builds a
smooth `L_SOLID` collision ring from the ground to the sky ceiling, the visible fence, and gates
where `CityStreets` roads cross it. `CityStreets` gains an outward extension: roads reaching the
rim run to the border (with collision, inside the Floor) and on past it (visual only) over a
visual outer ground ring. Built at `_ready`, never saved, deterministic — same as `CityStreets`.

**Tech Stack:** Godot 4.7.2, GDScript (strict typing), godot-ai MCP, Blender MCP (fence kit).

**Spec:** `docs/decisions/2026-11-16-border-fence.md`; still binding: `docs/decisions/2026-11-15-city-streets.md` (except its road-cap row, reopened), `2026-11-15-city-only.md`, `2026-11-14-tagrush-scale.md`, `2026-11-13-city-buildings.md`.

## Global Constraints

- Radii unchanged: small **39m**, medium **52m**, large **73m**. Sky ceiling height formula unchanged.
- Border collision: one surface from y=0 to the ceiling, layer `Motor.L_SOLID` (16), mask 0, inner face at the Floor radius, at least **96 segments** around (≤3.75° per facet). The old `Boundary`/`BoundaryHole` collision and the 12 `SkyBarrier` side walls are removed; the `SkyBarrier` ceiling stays on `Motor.L_SKY`.
- Wall-riding the border must keep speed like a flat wall: over a quarter lap at wall-run speed, horizontal speed never drops more than **5%** below a flat-wall run of the same length, and the run doesn't end early by losing the wall.
- Flat-wall wall-run behaviour must not change (existing motor/ability/net tests stay green; net prediction stays deterministic — no new randomness, no frame-rate dependence beyond what exists).
- Fence: see-through (bars/mesh with gaps), visible height **≥5m**, Blender `.glb` kit in `res://assets/models/street/` (`fence_panel`, `fence_post`, `gate`) wrapped in `res://props/street/*.tscn`, **no collision of their own** (the `ArenaBorder` ring is the collision). Gate opening spans road + both sidewalks (**12m**).
- Roads: every road with a rim end continues with no cap through the rim band to the border (collision as today, inside the Floor) and **60m** past it (visual only, no collision) with sidewalks and lamps every 28m; outer ground ring is visual only. Roads without a rim end (T ends, short caps) are unchanged.
- Rim band: nothing solid (Buildings/Rim/solid props) on a road or sidewalk through the rim band; rim pieces move out of road lines first, roster buildings only if unavoidable (document why).
- Fairness must still pass with props on and off (farthest spawn pairs, zone sightlines, every marker played). No Cover; never move a spawn for the net-check bot.
- Never hand-edit `.tscn`/`.gd`; godot-ai MCP. Never edit `project.godot`.

## Review Focus

- Wall-run normal re-sampling must not let a run "wrap" around a convex building corner or jump to a different wall; check runs along a flat wall, around an outside corner, and along the border.
- The border ring must not leave a gap at the ground (players sliding out) or poke inside the Floor radius (catching runs); verify inner face radius per segment.
- Roads extended through the rim band may open new long sightlines along road axes toward rim spawns — re-run the spawn/zone probes.
- Extended roads past the border must have no collision and must not be raycast targets for markers/tests (a marker or check shouldn't see "road" outside the playable floor).
- Gates must line up with the roads in every arena; a road clipped by a T or short cap must not get a gate.

---

### Task 1: Border wall-ride fix and smooth border collision

**Files:**
- Modify: `player/motor/motor.gd` (`_run_on_wall`: while running, re-sample the wall with the side ray toward `-wall_normal`; adopt the hit normal when it is near-vertical (`|n.y| < 0.3`) and within **35°** of the current normal; keep the current behaviour otherwise)
- Create: `world/arena/arena_border.gd` — `@tool class_name ArenaBorder extends Node3D`; `@export var segments: int = 96`; reads the arena's `Floor` radius and the `SkyBarrier/Ceiling` height; builds (owner-less, at `_ready`) a `StaticBody3D` on layer 16 with `segments` box shapes whose inner faces sit exactly at the Floor radius from y=0 to the ceiling. `signal border_built`.
- Modify: the three arena scenes — add `Border` (`ArenaBorder`); remove `Boundary`'s collision (keep it as the visible fence until Task 3 replaces the visual) and remove `SkyBarrier/Wall0..11`.
- Modify: `tests/headless/arena_contract_check.gd` — the existing boundary/sky-wall checks (`_check_wall_orientation` and whatever asserts on `Boundary`/`SkyBarrier` walls) switch to asserting the `Border` ring: segment count ≥ 96, inner face radius = Floor radius ±0.01 for every segment, spans y 0 → ceiling, layer 16.
- Test: `tests/headless/border_wallrun_check.gd/.tscn`

Skills: `godot-prompter:player-controller`, `godot-prompter:physics-system`, `godot-prompter:godot-testing`, `godot-prompter:addon-development` (`@tool`)

- [ ] **Step 1: Write `border_wallrun_check`** — real `player.tscn` driven by scripted input in a scratch arena (Floor radius 52 + `Border` + a flat 40m test wall): (a) wall-run along the flat wall for 1.0s → record speed profile; (b) wall-run along the border for a quarter-lap distance at 2m and at 12m height → speed never drops >5% below (a), run doesn't end before `wallrun_time`; (c) wall-run along a building's outside corner → run ends at the corner (does not wrap); (d) the player can't leave the Floor anywhere around the ring (probe 360 directions at 3 heights).
- [ ] **Step 2: Run** `tests/tools/run_headless.sh border_wallrun_check` → FAIL (b) on the current code.
- [ ] **Step 3: Implement** the motor change and `ArenaBorder`; wire it into the three arenas; update the contract checks.
- [ ] **Step 4: Run** `border_wallrun_check`, `arena_contract_check`, `match_flow_check`, every motor/ability headless check (`air_turn_probe`, `ability_check`, `combat_check`, …), editor suite, and `tests/tools/run_net_check.sh lan`, `lag`, and `lobby small|medium|large` → all PASS.
- [ ] **Step 5: Commit.**

### Task 2: Fence kit (Blender)

**Files:**
- Create: `assets/models/street/{fence_panel,fence_post,gate}.glb` and `props/street/{fence_panel,fence_post,gate}.tscn` (no collision bodies).
- Modify: `tests/headless/street_props_check.gd` — add the three (no collision, base at y=0, sizes).

Sizes: panel 4.0m wide × 6.0m tall, see-through bars/mesh with a solid top rail; post 0.4×0.4×6.4m; gate 12.0m wide × 6.0m tall double gate, closed, same style. TF2 chunky, flat colours. Panel/gate origin at base centre, facing −Z.

Skills: `blender-director:blender-director`, `blender-modeler:blender-modeler`, `environment-artist:environment-artist`, `export-pipeline:export-pipeline`, `godot-prompter:assets-pipeline`

- [ ] Steps: RED check → model/export → wrappers → GREEN → lineup render → commit.

### Task 3: Roads past the border, fence and gates in every arena

**Files:**
- Modify: `world/city/city_street_spec.gd` (`@export var outer_length: float = 60.0`), `world/city/street_layout.gd` / `city_streets.gd` / `street_meshes.gd`: rim-end roads lose their cap and run to the Floor radius (collision as today) and on to Floor radius + `outer_length` (visual only, no collision), with sidewalks and lamps; a visual outer ground ring from the Floor radius to radius + `outer_length` + 10; new query `func gates() -> Array[Dictionary]` (`{"angle": float, "width": float}` for each road crossing the border). Existing queries (`road_rects`, `is_on_road`, …) keep returning the **playable** (inside-Floor) parts only.
- Modify: `world/arena/arena_border.gd` — builds the visible fence (`fence_panel`/`fence_post` instances around the ring) with a `gate` at each `Streets.gates()` entry; removes the need for the `Boundary` visual (delete `Boundary`/`BoundaryHole` from the three arenas).
- Modify: the three arenas — move rim pieces (and only if unavoidable, roster buildings) off the extended road lines through the rim band; keep rim coverage passing.
- Modify: `tests/headless/city_streets_check.gd` (rim-end roads uncapped and extended; outer parts have no collision; T/short-cap ends unchanged; gates() count matches rim ends) and `tests/headless/arena_contract_check.gd` (`_check_rim_filled` counts extended road bands only where the road actually runs through; nothing solid on extended roads/sidewalks in the rim band; every gate lines up with a road).

Skills: `godot-prompter:procedural-generation`, `godot-prompter:3d-essentials`, `godot-prompter:physics-system`, `environment-artist:environment-artist`, `godot-prompter:godot-testing`

- [ ] Steps: RED checks → builder extension → border fence/gates → arena rim edits → re-run the two-height spawn/zone probes props on/off in all three arenas → full headless suite, editor suite, `lobby small|medium|large` → overhead + street-level + outside-the-gate screenshots per arena → feel-check notes → commit.

### Task 4: Whole-branch review and fix wave

One reviewer over all task diffs; checks Review Focus explicitly; one fix wave; one scoped re-review; finish per `superpowers:finishing-a-development-branch`.

Skills: `godot-prompter:godot-code-review`
