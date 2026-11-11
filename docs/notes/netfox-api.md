# netfox API notes (installed: v1.35.3, core + netfox.internals)

These notes were checked against `addons/netfox` source. Where the plan's text differs, this file wins.

## Setup
- Plugins enabled: `netfox`, `netfox.internals` (the user enabled them in Project Settings, since the MCP can't change plugin settings).
- Autoloads added by the plugin: `NetworkTime`, `NetworkTimeSynchronizer`, `NetworkRollback`, `NetworkEvents`, `NetworkPerformance`.
- `netfox/time/tickrate = 60` (set through MCP **after** enabling the plugin, because enabling it reset the value to 30).
- `netfox/time/sync_to_physics` = false (default): ticks run from `_process`.
- Offline (no peer): `NetworkTime.start()` still ticks and logs a warning ("offline peer"). Verified by `tests/headless/netfox_smoke.tscn`: 121 ticks in 2 s.
- The **editor** must be restarted once after enabling the plugin before scripts that reference `NetworkTime` parse inside the editor ("Identifier not found: NetworkTime"). Headless runs are unaffected.

## NetworkTime (`network-time.gd`)
- Signals: `before_tick_loop()`, `before_tick(delta, tick)`, `on_tick(delta, tick)`, `after_tick(delta, tick)`, `after_tick_loop()`.
- `NetworkTime.tickrate: int`, `NetworkTime.tick: int`, `NetworkTime.ticktime: float`, `NetworkTime.start()`.
- `NetworkTime.physics_factor`: `Engine.physics_ticks_per_second / tickrate` inside a physics frame, otherwise `ticktime / process_delta`. Rollback ticks run from `_process`, and `move_and_slide()` then uses the process delta. So **multiply `velocity` by `physics_factor` before `move_and_slide()`, and divide after**.

## RollbackSynchronizer (`rollback/rollback-synchronizer.gd`)
- Exports: `root: Node` (defaults to the parent), `enable_prediction: bool` (false), `state_properties: Array[String]`, `full_state_interval: int` (24), `diff_ack_interval: int` (0), `input_properties: Array[String]`, `enable_input_broadcast: bool` (**default true**; set it false).
- Property path format: `"NodePath:property"` relative to `root`, e.g. `":velocity"`, `":transform"`, `"Motor:coyote"`, `"PlayerInput:move"`.
- `process_settings()`: call after spawning and after setting authority. It collects **every node under `root` (and `root`) that has `_rollback_tick`**. So only `Player` defines `_rollback_tick(delta: float, tick: int, is_fresh: bool)`; Motor and AbilitySlots must **not** define it, or they'd be ticked twice and in no fixed order.
- `process_authority()`: call on all peers when authority changes.
- `is_predicting()`, `has_input()`, `get_input_age()`.
- Diff states: project setting `netfox/rollback/enable_diff_states`.
- Other settings: `netfox/rollback/history_limit`, `input_redundancy`, `display_offset`, `input_delay`.

## NetworkRollback
- `NetworkRollback.is_rollback() -> bool`, `is_simulated(node)`, `process_rollback(...)`.

## TickInterpolator
- Exists in core (`tick-interpolator.gd`). Its properties are checked in Task 4 when it's configured.

## Network condition simulation
- Not in core v1.35.3 (no latency or loss simulator found in `addons/netfox`). It may be in `netfox.extras`; this is decided in Task 8.
