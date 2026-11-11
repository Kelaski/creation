# Player Movement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A networked player that moves exactly like TagRush's player (sprint, jump, crouch, slide, air strafing, bunny hopping, wall-run, wall jump, mantle, plus movement abilities). The host decides where everyone is, each player predicts their own movement, and netfox handles rollback.

**Architecture:** `Player` (`CharacterBody3D`) is a thin root made of components. `PlayerInput` collects one tick of input. `Motor` runs TagRush's movement steps inside netfox's `_rollback_tick`. `AbilitySlots` holds `Ability` resources. `PlayerEvents` turns changes in the state that rolls back (counters and flags) into signals for sound and visuals. The host decides; netfox predicts and replays on each player's own game.

**Tech Stack:** Godot 4.7.2 (Forward+, Jolt), typed GDScript, netfox (core addon), ENet for local testing, godot-ai MCP for all editor work.

**Spec:** `docs/decisions/2026-11-11-player-movement.md`, plus the approved design (scene tree, signal map, tick flow) summarised below. Source code being ported: `~\Documents\TagRush` (read only).

## Global Constraints

- Godot **4.7.2**, Jolt Physics, strict static typing everywhere (`var speed: float = 5.0`), `@onready` for child nodes, `@export` for tuning, signals connected in code.
- **All editor work goes through the godot-ai MCP** (`node_create`, `script_create`/`script_patch`, `scene_save`, `resource_manage`, `project_manage`, `input_map_manage`, `test_run`, `logs_read`). Never edit `project.godot` by hand. After every `.gd` change, read `logs_read(source="editor")` for parse errors. Save every `.tscn`/`.tres` through MCP.
- Every TagRush tuning number is kept **unchanged**: `scripts/player/player_movement.gd:6-64` and `scripts/player/player_state.gd:8-12`.
- Tick rate is **60 Hz** (`netfox/time/tickrate = 60`), and physics also runs at 60 ticks per second.
- The host (peer 1) controls every `Player` node; the owning player's game controls its `PlayerInput`.
- **No collision between players.** The players' physics layer is never in a player's collision mask.
- Input broadcast is **off**: inputs go only to the host.
- Movement code never calls `Input`, sound, effects or RPCs. Only `PlayerInput` reads `Input`, and only `PlayerEvents` listeners play sound or animation.
- There is **no dash**.
- Godot executable for headless runs: `~\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe` (written `$GODOT` below).
- This project is **not a git repository yet**. Ask the user before running `git init`. If they decline, skip the commit steps.

## Review Focus

1. **A jump pressed between ticks** at 30 fps (two ticks per frame) or 240 fps (zero or one tick per frame) must happen exactly once. Test: Task 3, `test_press_latched_once`.
2. **Mouse look must turn the camera every rendered frame** on your own game, not in 60 Hz steps, or aiming feels laggy. Test: Task 3, `test_camera_yaw_updates_per_frame`.
3. **At 150 ms ping with 5% packet loss**, steady running and bunny hops should not rubber-band; corrections should stay small and rare. Test: Task 8, the latency check.
4. **Host-forced moves (Warp, Magnet, out-of-bounds reset)** must land a player's game in the new spot once, without fighting corrections. Test: Task 6 and Task 8, `warp_settles`.
5. **Standing up under a low ceiling during a replay** must not push the player into the ceiling (TagRush's `_can_stand`). Test: Task 4, `crouch_under_ceiling_stays_crouched`.

---

### Task 1: Install netfox, check it works on 4.7, and set up the project

**Files:**
- Create: `addons/netfox/` (from the latest netfox GitHub release; **ask the user before downloading**, stating the file name, source and size)
- Create: `addons/godotsteam/` (copied from `TagRush/addons/godotsteam`; not used in this plan, so it's ready for the lobby work)
- Create: `docs/notes/netfox-api.md`
- Test: `tests/headless/netfox_smoke.tscn` + `netfox_smoke.gd`

**Interfaces:**
- Produces: `docs/notes/netfox-api.md` recording the **actual** names in the installed netfox: the NetworkTime tick signals (expected `before_tick_loop`, `after_tick_loop`), `_rollback_tick(delta, tick, is_fresh)`, `RollbackSynchronizer` properties (`root`, `state_properties`, `input_properties`, `enable_input_broadcast`, `process_settings()`), `TickInterpolator` properties, `NetworkTime.physics_factor`, and how netfox simulates network conditions. Later tasks use these names; if any differ, this file wins.
- Produces, through MCP project settings:
  - Plugin enabled.
  - `netfox/time/tickrate = 60`.
  - Physics layer names: 1 `world`, 2 `walls`, 3 `players`, 4 `doors`, 5 `ground`, 6 `bounce_pads`, 7 `sky_barrier` (TagRush masks: `MASK_FULL = 1|2|8|16|64`).
  - Input actions copied from TagRush's `project.godot` key codes: `move_forward/back/left/right`, `jump`, `crouch` (Ctrl), `crouch_only` (C). TagRush's `addon` (E) is renamed `ability`.

- [ ] **Step 1:** Ask the user before downloading; then install netfox core only (`addons/netfox`), and copy `godotsteam` from TagRush.
- [ ] **Step 2:** Enable the plugin and set the settings above with `project_manage` / `input_map_manage`. Run `logs_read(source="editor")`. Expected: no errors from `addons/netfox`.
- [ ] **Step 3:** Write `netfox_smoke.gd`. It counts NetworkTime ticks for 2 s offline and prints `TEST PASS` if the count is 120 ± 2, then quits with 0 (or 1 on failure).
- [ ] **Step 4:** Run `"$GODOT" --headless --path . res://tests/headless/netfox_smoke.tscn`. Expected: `TEST PASS`, exit code 0. **If netfox fails on 4.7, stop and report to the user** (the record says to revisit netfox then).
- [ ] **Step 5:** Write `docs/notes/netfox-api.md` from the installed source.
- [ ] **Step 6:** Commit: `chore: add netfox and project settings for movement`.

Skills: `godot-prompter:godot-project-setup`, `godot-prompter:multiplayer-basics`, `godot-prompter:input-handling`

---

### Task 2: Tuning resource and pure movement math

**Files:**
- Create: `player/motor/move_tuning.gd` (`class_name MoveTuning extends Resource`)
- Create: `player/motor/move_tuning.tres` (default values)
- Create: `player/motor/move_math.gd` (`class_name MoveMath`, static functions only)
- Test: `tests/test_move_math.gd` (`extends McpTestSuite`, `suite_name() -> "move_math"`)

**Interfaces:**
- Produces `MoveTuning`: one `@export var` per TagRush constant, lowercase with the same name and value (`walk: float = 5.0`, `sprint: float = 7.4`, … `door_slam_speed: float = 5.5`, plus `stand_h = 1.8`, `crouch_h = 1.15`, `radius = 0.38`, `eye_stand = 1.62`, `eye_crouch = 1.02`). `mantle_reach` is a `PackedFloat32Array` set to `[0.15, 0.45]`. `bounce_v` is a function (`jump_v * 1.4142`), not a field.
- Produces `MoveMath`, ported from TagRush, with no node access:
  - `static func air_strafe(hvel: Vector3, wish: Vector3, side: Vector3, base: float, speed_mult: float, accel_mult: float, strafe_mult: float, t: MoveTuning, delta: float) -> Vector3`
  - `static func landing_bonus(fall: float, t: MoveTuning) -> float`
  - `static func wall_fatigue(wall_jumps: int, free: int, t: MoveTuning) -> float`
  - `static func fatigue_gravity(wall_jumps: int, free: int, t: MoveTuning) -> float`
  - `static func slide_boosted_speed(speed: float, speed_mult: float, fall_bonus: float, t: MoveTuning) -> float`, which implements `player_movement.gd:498`

- [ ] **Step 1:** Write failing tests with values computed from the TagRush formulas:
  - `test_air_strafe_below_run_speed_accelerates`: hvel 0, wish forward, base 7.4, delta 1/60 gives length ≈ 0.32 (19.2/60).
  - `test_air_strafe_straight_on_adds_nothing`: hvel (0,0,-10), wish (0,0,-1), side zero; result is unchanged.
  - `test_air_strafe_capped_at_limit`: speeds never go above `max(speed, 17.0)`.
  - `test_landing_bonus`: `landing_bonus(7.0) == 0.0`, `landing_bonus(11.0) ≈ 1.8`.
  - `test_wall_fatigue`: for wall_jumps 0..3 it's 1.0, 4 gives 0.75, 5 gives 0.5625.
  - `test_fatigue_gravity`: 3 gives 1.0, 4 gives 1.5, 50 gives 6.0.
  - `test_slide_boost_never_slows`: speed 25 gives 25; speed 6 gives 9.6.
- [ ] **Step 2:** `test_run(suite="move_math")`. Expected: FAIL (the classes don't exist yet).
- [ ] **Step 3:** Create `MoveTuning`, the `.tres` (through `resource_manage`) and `MoveMath`, using `script_create`. Run `filesystem_manage(op="scan")` to register the new `class_name` scripts.
- [ ] **Step 4:** `test_run(suite="move_math")`. Expected: all PASS.
- [ ] **Step 5:** Commit: `feat: movement tuning and math ported from TagRush`.

Skills: `godot-prompter:resource-pattern`, `godot-prompter:math-essentials`, `godot-prompter:godot-testing`

---

### Task 3: PlayerInput

**Files:**
- Create: `player/player_input.gd` (`class_name PlayerInput extends Node`)
- Test: `tests/test_player_input.gd` (`suite_name() -> "player_input"`)

**Interfaces:**
- Produces fields, which are netfox's input properties: `move: Vector2`, `yaw: float`, `pitch: float`, `jump_held: bool`, `jump_pressed: bool`, `crouch_held: bool`, `crouch_pressed: bool`, `crouch_only_pressed: bool`, `ability_pressed: bool`, `ability_held: bool`.
- Produces `const INPUT_PROPS: PackedStringArray` listing those field names.
- Produces `@export var toggle_crouch: bool = false`. Toggle crouch is resolved here, so `crouch_held` already reflects the toggle and Motor never sees settings.
- Produces `func add_look(rel: Vector2, sens: float) -> void`, which updates `yaw` and `pitch` immediately (pitch clamped to ±PI/2) so the camera reads them every frame.
- Behaviour: `_unhandled_input` and `_process` latch presses (true if pressed since the last tick). The gather hook (netfox's before-tick signal, named in `docs/notes/netfox-api.md`) copies the latches into the fields. The after-tick hook clears the `*_pressed` fields. Only the owning player's game gathers (`is_multiplayer_authority()`).

- [ ] **Step 1:** Write failing tests that call the latch, gather and clear methods directly with fake key states:
  - `test_press_latched_once`: press then release before a gather → `jump_pressed` is true for exactly one gather and false on the next.
  - `test_held_survives_gather`.
  - `test_toggle_crouch_flips_held`.
  - `test_camera_yaw_updates_per_frame`: `add_look` changes `yaw` straight away, without a gather.
  - `test_pitch_clamped`.
- [ ] **Step 2:** `test_run(suite="player_input")`. Expected: FAIL.
- [ ] **Step 3:** Implement. Put the latch logic in `func _latch(jump: bool, crouch: bool, crouch_only: bool, ability: bool) -> void`, called from `_process` with `Input.is_action_pressed(...)`, so tests can drive it.
- [ ] **Step 4:** `test_run(suite="player_input")`. Expected: PASS. `logs_read(source="editor")` shows no errors.
- [ ] **Step 5:** Commit: `feat: PlayerInput with latched presses for netfox`.

Skills: `godot-prompter:input-handling`, `godot-prompter:multiplayer-sync`

---

### Task 4: Motor, player scene, and test arena (offline)

**Files:**
- Create: `player/motor/motor.gd` (`class_name Motor extends Node`): the state and the tick steps
- Create: `player/motor/motor_probe.gd` (`class_name MotorProbe extends RefCounted`): world queries ported from TagRush (`_side_wall`, `_mantle_height`, `_check_bounce_pad`, `_slide_step`, `_ray_hits`, `_can_stand`)
- Create: `player/player.gd` (`class_name Player extends CharacterBody3D`), `player/player.tscn`
- Create: `maps/test_arena.tscn` (static boxes, built through MCP): floor, a 40 m wall for wall-runs, a parallel wall pair for wall-jump chains, 1.0 m and 1.6 m ledges, a 0.3 m sill, a 20° slope, a bounce pad on layer 6, a 1.0 m-high crawl gap
- Test: `tests/headless/movement_check.tscn` + `.gd` (port of `TagRush/tests/movement.gd`)

**Interfaces:**
- Consumes: `MoveTuning`, `MoveMath` (Task 2), `PlayerInput` (Task 3).
- Produces `Motor`:
  - `@export var tuning: MoveTuning`
  - Every TagRush movement variable from `player_movement.gd:71-118`, plus `yaw`, `pitch`, `crouching`, `sliding`, `sprinting` and `wallrunning`, as typed public fields. Private TagRush fields drop the leading underscore so netfox can address them.
  - Event fields: `jump_count: int`, `last_jump_kind: int`, `land_count: int`, `last_land_speed: float`, `bounce_count: int`, `mantle_count: int`, `wall_side: int`
  - `enum JumpKind { GROUND, WALL, DOUBLE, ROCKET }`
  - `const STATE_PROPS: PackedStringArray`: every field above
  - `var hvel: Vector3`
  - `func begin_tick(input: PlayerInput, delta: float) -> void` runs the steps of `player.gd:391-407` in order
  - `func finish_tick(delta: float) -> void` runs `_move_body`: speed cap, bounce pad, slide step-up, `move_and_slide` with `NetworkTime.physics_factor`, and the out-of-bounds reset to y = 2 below y = −25
  - Hooks Motor reads from `AbilitySlots`, with defaults while there are no abilities: `speed_mult() -> float`, `gravity_mult() -> float`, `air_accel_mult() -> float`, `air_strafe_mult() -> float`, `speed_cap_bonus() -> float`, `extra_wall_jumps() -> int`, `jump_speed(v: float) -> float` (rocket jump hooks in here), `try_air_jump(motor: Motor) -> bool` (double jump hooks in here). Motor holds `var slots: AbilitySlots` (null is allowed; null means the defaults above).
  - Dropped from TagRush, since they belong to other systems: weapon speed (1.0), aiming/ADS, door slam (a `TODO(doors)` comment at that call site), Phantom's masks (moved to Task 6).
- Produces `Player`: `@onready` refs `input: PlayerInput`, `motor: Motor`, `slots: AbilitySlots`, `events: PlayerEvents` (the last two may be absent until Tasks 5 and 7). `_rollback_tick(delta: float, _tick: int, _is_fresh: bool)` calls `motor.begin_tick`, then `slots.tick` (if present), then `motor.finish_tick`. Collision layer = 3 (`players`); collision mask = `1|2|8|16|64` (the players' layer 3, bit value 4, is not in it).
- For the offline test, `player.tscn` already contains its `RollbackSynchronizer`, with `state_properties` = `Player` transform and velocity plus `Motor:<each STATE_PROPS>`, and `input_properties` = `PlayerInput:<each INPUT_PROPS>`.

- [ ] **Step 1:** Write `movement_check.gd` with `_check(ok, what)` reporting, like TagRush. The player is driven by setting `PlayerInput` fields directly each tick. Checks:
  - `sprint_top_speed`: holding forward on flat ground settles at 7.4 ± 0.05 m/s.
  - `bhop_keeps_speed`: start at 12 m/s, jump on each landing for 5 hops; speed after is ≥ 11.5.
  - `air_strafe_gains`: strafe while turning yaw at 2 rad/s above 7.4 m/s for 1 s; speed rises and stays ≤ 17.0.
  - `slide_boost_once`: slide at sprint; speed peaks near 11.0 (7.4 + 3.6); a second slide within 2.0 s gets no boost.
  - `wallrun_starts_and_sinks`: run at the 40 m wall; `wallrunning` becomes true, horizontal speed rises toward 10.5, and the run ends by 1.75 s.
  - `wall_jump_fatigue`: chain kicks between the parallel walls; the 5th kick's outward speed ≈ 6.0 × 0.75².
  - `mantle_onto_1_6m`: holding jump into the 1.6 m ledge ends with feet on top within 0.6 s.
  - `bounce_pad_double_height`: landing on the pad gives an upward speed of 6.4 × 1.4142 ± 0.01.
  - `crouch_under_ceiling_stays_crouched`: release crouch inside the crawl gap; `crouching` stays true and the player doesn't move up.
  - `oob_reset`: falling below y = −25 puts you at y = 2 with zero velocity.
- [ ] **Step 2:** Run `"$GODOT" --headless --path . res://tests/headless/movement_check.tscn`. Expected: FAIL (no Player yet).
- [ ] **Step 3:** Build `player.tscn` through MCP following the approved tree: `CollisionShape3D` (capsule, radius 0.38, height 1.8), `PlayerInput`, `Motor`, `RollbackSynchronizer`, `TickInterpolator`, `Head` → `Camera3D`, and `Visuals` with a placeholder capsule mesh. Then `scene_save`.
- [ ] **Step 4:** Port `Motor` and `MotorProbe` from `player_movement.gd`. Replace `Input` and `Settings` with `PlayerInput` fields, `Addons.of(passive)` with the `slots` hooks, `Sfx` and `_on_moved` with the event counters, and `const` with `tuning.*`. After each file, check `logs_read(source="editor")`.
- [ ] **Step 5:** Build `test_arena.tscn` through MCP and `scene_save` it.
- [ ] **Step 6:** Run the headless check. Expected: `TEST PASS`, exit code 0.
- [ ] **Step 7:** Commit: `feat: Motor port of TagRush movement with netfox rollback tick`.

Skills: `godot-prompter:player-controller`, `godot-prompter:physics-system`, `godot-prompter:3d-essentials`, `godot-prompter:component-system`, `godot-prompter:multiplayer-sync`

---

### Task 5: AbilitySlots, Ability base, and passive movement abilities

**Files:**
- Create: `abilities/ability.gd` (`class_name Ability extends Resource`): the typed port of `TagRush/scripts/addons/addon.gd`, keeping only movement hooks
- Create: `player/ability_slots.gd` (`class_name AbilitySlots extends Node`)
- Create: `abilities/passive/{double_jump,wallhugger,aerodynamic,unstoppable,moonwalker,trackstar}.gd` + `.tres`, with values copied from `TagRush/assets/tuning/addons/*.tres`
- Create: `abilities/active/rocket_jump.gd` + `.tres`
- Test: `tests/headless/ability_check.tscn` + `.gd`

**Interfaces:**
- Consumes: `Motor` hooks (Task 4).
- Produces `Ability`:
  - `@export var display_name: String`
  - `@export var is_active: bool`
  - `func use(slots: AbilitySlots, motor: Motor) -> void`
  - `func tick(slots: AbilitySlots, motor: Motor, input: PlayerInput, delta: float) -> void`
  - The passive hooks with the same names and defaults as TagRush: `speed_mult(motor: Motor) -> float`, `gravity_mult() -> float`, `air_accel_mult() -> float`, `air_strafe_mult() -> float`, `speed_cap_bonus() -> float`, `extra_wall_jumps() -> int`
- Produces `AbilitySlots`:
  - `@export var active: Ability`, `@export var passive: Ability`
  - Rolled-back state: `active_cd: float`, `active_time: float`, `active_use_count: int`, `rocket_armed: bool`, `dj_ready: bool`
  - `const STATE_PROPS: PackedStringArray`
  - `func tick(input: PlayerInput, motor: Motor, delta: float) -> void`
  - The Motor hooks from Task 4, implemented by delegating to `passive`. `jump_speed()` holds the logic from `player_movement.gd:284-291`; `try_air_jump()` holds `:670-680`.
- Add `AbilitySlots:<STATE_PROPS>` to the RollbackSynchronizer state in `player.tscn`.

- [ ] **Step 1:** Write `ability_check.gd` checks:
  - `double_jump_redirects_to_camera`: one extra jump in the air, with all horizontal speed turned to face the yaw.
  - `double_jump_resets_on_land`.
  - `rocket_jump_height`: an armed jump reaches the `height` in `rocketjump.tres` ± 0.1 m, and its cooldown starts.
  - `wallhugger_extra_kicks`: fatigue starts after 3 + bonus kicks.
  - `unstoppable_raises_cap`.
  - `moonwalker_gravity`.
- [ ] **Step 2:** Run headless. Expected: FAIL.
- [ ] **Step 3:** Implement the base, the slots and the passives. Create the `.tres` files with `resource_manage`, then `filesystem_manage(op="scan")`.
- [ ] **Step 4:** Run headless, then also rerun `movement_check.tscn`. Expected: both `TEST PASS`.
- [ ] **Step 5:** Commit: `feat: ability slots and passive movement abilities`.

Skills: `godot-prompter:ability-system`, `godot-prompter:resource-pattern`, `godot-prompter:component-system`

---

### Task 6: Active movement abilities: grapple, warp, magnet, phantom

**Files:**
- Create: `abilities/active/{grapple,warp,magnet,phantom}.gd` + `.tres`, ported from `TagRush/scripts/addons/*.gd` and `player_addons.gd:200-410`
- Modify: `player/ability_slots.gd`, adding grapple state and the Phantom mask switching
- Test: extend `tests/headless/ability_check.gd`

**Interfaces:**
- Produces in `AbilitySlots`:
  - `enum GrappleState { NONE, FLYING, ATTACHED }`
  - Rolled-back state: `grapple_state: int`, `grapple_point: Vector3`, `grapple_t: float`, `hook_dist: float`, `phasing: float`, `floor_phase: float`
  - `func apply_grapple(motor: Motor, input: PlayerInput, delta: float) -> void`, which modifies `motor.hvel`
  - `func collision_mask_now() -> int`, which `Motor.finish_tick` uses. TagRush masks: full `1|2|8|16|64`, phase `1|16|64`, phase-down `16|64`.
- Warp and Magnet change position **only on the host** (`multiplayer.is_server()`), by writing `Player.global_position` / `Motor` state inside the tick. Rollback carries the change to everyone; TagRush's teleport grace period is not ported.
- Grappling enemies (TagRush's `yank`) is deferred until there's damage and team code. Leave a `TODO(combat)` comment.

- [ ] **Step 1:** Add checks:
  - `grapple_pulls_to_point`: hook a box 20 m away; you arrive within `max_time` and get `end_pop` upward speed.
  - `grapple_miss_cooldown`.
  - `warp_moves_once`: the position changes once, and the next 30 ticks drift less than 0.1 m from expected movement.
  - `phantom_drops_through_floor`: double-tap crouch while phasing.
- [ ] **Step 2:** Run headless. Expected: FAIL.
- [ ] **Step 3:** Implement, checking `logs_read(source="editor")` after each script.
- [ ] **Step 4:** Run `ability_check` and `movement_check`. Expected: both PASS.
- [ ] **Step 5:** Commit: `feat: grapple, warp, magnet and phantom abilities`.

Skills: `godot-prompter:ability-system`, `godot-prompter:physics-system`, `godot-prompter:multiplayer-sync`

---

### Task 7: PlayerEvents, visuals and camera feel

**Files:**
- Create: `player/player_events.gd` (`class_name PlayerEvents extends Node`)
- Create: `player/player_camera.gd` (on `Head`): yaw and pitch every frame from `PlayerInput`, eye height easing stand ↔ crouch (1.62 ↔ 1.02), wall-run tilt, land dip
- Modify: `player/player.gd` `_ready`, to connect the signals in code
- Test: `tests/test_player_events.gd` (`suite_name() -> "player_events"`)

**Interfaces:**
- Consumes: `Motor` event fields and flags (Task 4); `AbilitySlots.active_use_count` and `grapple_state` (Tasks 5–6).
- Produces signals exactly as approved:
  - `jumped(kind: int)`
  - `landed(fall_speed: float)`
  - `slide_started`, `slide_ended`
  - `wallrun_started(side: int)`, `wallrun_ended`
  - `mantle_started`
  - `bounced`
  - `crouch_changed(crouching: bool)`
  - `ability_used(slot: int, ability: Ability)`
  - `grapple_changed(state: int)`
- Produces `func poll() -> void`, called from `_process`: it compares the fields with the last values seen and emits.
- Sound is out of scope: no sound files exist in this project yet. Visuals react with a placeholder squash/tilt so the signals can be seen.

- [ ] **Step 1:** Write failing tests that set Motor fields directly and call `poll()`:
  - `test_jump_count_emits_once`: incrementing `jump_count` by 1 gives one `jumped`, and a second poll gives none.
  - `test_same_value_after_replay_emits_nothing`: a field changed then restored within one frame emits nothing.
  - `test_wallrun_flag_edges`.
  - `test_landed_carries_speed`.
- [ ] **Step 2:** `test_run(suite="player_events")`. Expected: FAIL.
- [ ] **Step 3:** Implement `PlayerEvents`, the camera script and the wiring. The camera is only `current` on your own player.
- [ ] **Step 4:** `test_run(suite="player_events")`. Expected: PASS. Rerun `movement_check`. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: PlayerEvents and camera feel`.

Skills: `godot-prompter:event-bus`, `godot-prompter:camera-system`, `godot-prompter:animation-system`

---

### Task 8: Network session, spawning and prediction under latency

**Files:**
- Create: `net/net_session.gd` (`class_name NetSession extends Node`), registered as the autoload `NetSession` **through MCP**
- Create: `maps/net_test.tscn`: `test_arena` + `MultiplayerSpawner` + a `Players` node
- Test: `tests/headless/net_check.gd` + `.tscn`

**Interfaces:**
- Consumes: `player.tscn` (Tasks 4–7).
- Produces `NetSession`:
  - `func host(port: int) -> Error`
  - `func join(address: String, port: int) -> Error`
  - Command-line parsing for `--host`, `--join=<addr>`, `--port=<n>` (default 27205), `--script-input=<name>`
  - `signal player_spawned(peer_id: int, player: Player)`
  - Spawning on the host: name the node `str(peer_id)`, set `set_multiplayer_authority(1)` on the root and `input.set_multiplayer_authority(peer_id)`, then call `RollbackSynchronizer.process_settings()`.
  - ENet only. The Steam peer comes in the lobby plan.
- `RollbackSynchronizer.enable_input_broadcast = false`. Use netfox's network simulation (see `docs/notes/netfox-api.md`) for latency and loss.

- [ ] **Step 1:** Write `net_check.gd`. The host instance runs the check; the client instance plays a scripted 10 s input track (sprint, bhop ×5, slide, wall-run, mantle, warp). Checks:
  - `client_spawned_with_authority`.
  - `positions_agree`: at the end, the client's predicted position for its own player is within 0.05 m of the host's.
  - `corrections_small_lan`: at 0 ms, the largest correction is < 0.05 m.
  - `corrections_small_150ms_5pct`: at 150 ms with 5% loss, the largest correction during steady running/bhop is < 0.25 m, and there are < 1 correction per second.
  - `warp_settles`: after a warp, no correction > 0.05 m within 1 s.
  - `players_pass_through`: two players walking into each other overlap without being pushed.
- [ ] **Step 2:** Run the host `"$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --host` in the background, and the client `"$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --join=127.0.0.1 --script-input=track1`. Expected: FAIL.
- [ ] **Step 3:** Implement `NetSession`, the spawner wiring and the synchronizer settings.
- [ ] **Step 4:** Rerun both. Expected: the host prints `TEST PASS`, exit code 0.
- [ ] **Step 5:** Commit: `feat: ENet session and host-decided player spawning`.

Skills: `godot-prompter:multiplayer-basics`, `godot-prompter:multiplayer-sync`, `godot-prompter:godot-testing`

---

### Task 9: Side-by-side feel check against TagRush (the user plays)

**Files:**
- Create: `docs/notes/2026-movement-feel-check.md`: the checklist plus the user's notes

- [ ] **Step 1:** Run `net_test.tscn` as two windowed instances (host + join) with `project_run` / `$GODOT`, plus TagRush's local match. **The user plays both** and compares: sprint, bhop chain, air strafing, slide-hop, wall-run → kick chains, mantles, grapple swing, double jump, rocket jump.
- [ ] **Step 2:** Record every difference the user reports. Fix only differences caused by the port (a wrong number or a wrong step order). Changing tuning is the user's call; log it in the decision record.
- [ ] **Step 3:** Rerun `movement_check`, `ability_check`, `net_check` and `test_run()` (all suites). Expected: everything passes.
- [ ] **Step 4:** Commit: `test: movement feel check vs TagRush`.

Skills: `godot-prompter:godot-debugging`, `godot-prompter:godot-code-review`

---

## Out of scope (other plans)

- Steam peer and lobby, party and matchmaking flow; host leaving.
- Weapons (speed multiplier, aim-down-sights), lag compensation, damage. Grapple yank on enemies.
- Doors (door-slam RPC), sound files and sound playback, the player model and animation tree, HUD cooldown bars.
- TagRush's non-movement addons (Hider, Bubble, UAV, Interlink, Reloader, Cooldown Kill, Juggernaut, Sharpshooter, Killstreak, Blast Shield).
