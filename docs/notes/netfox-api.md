# netfox API notes (installed: v1.35.3, core + netfox.internals)

These notes were checked against `addons/netfox` source. Where the plan's text differs, this file wins.

## Setup
- Plugins enabled: `netfox`, `netfox.internals` (the user enabled them in Project Settings, since the MCP can't change plugin settings).
- Autoloads added by the plugin: `NetworkTime`, `NetworkTimeSynchronizer`, `NetworkRollback`, `NetworkEvents`, `NetworkPerformance`.
- `netfox/time/tickrate = 60` (set through MCP **after** enabling the plugin, because enabling it reset the value to 30).
- `netfox/time/sync_to_physics` = false (default): ticks run from `_process`.
- Offline (no peer): `NetworkTime.start()` still ticks and logs a warning ("offline peer"). Verified once by a netfox_smoke check (121 ticks in 2 s), since removed: every rollback check exercises it.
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

## Local patch (re-apply after updating netfox)
`addons/netfox/rollback/composite/rollback-history-transmitter.gd`, at the top of `transmit_state()`:
```gdscript
	if not _state_history.has(tick):
		return
```
**Why:** under packet loss, netfox's first clock sync can leave a joining player's clock up to ~0.5 s
behind the host's. The joining player's first inputs are then stamped with ticks from *before* the host
spawned its character. The host replays from the earliest input tick. Its recorder (correctly) records
nothing for those ticks, but the transmitter still sent them: the encoder writes `get_value()` of an
empty snapshot, so every value is `null`. The joining game applied `null` to `:transform`, which became
the identity transform, and the character snapped to the map origin (6–10 m corrections at spawn). Found
in `tests/tools/run_net_check.sh lag` (fail rate down from ~1 in 2 to ~1 in 10). Worth reporting
upstream (foxssake/netfox, v1.35.3).

**Still open:** about 1 run in 10 at 150 ms + 5% loss still has one correction episode (0.5–9 m) in the
first ~1.5 s after a player joins. Inputs match on both sides. It isn't caused by difference states
(still happens with `enable_diff_states` off). Only seen just after joining; running prediction is
within 0.0003 m.

**Cause found and fixed (Task 8d): ENet's packet throttle, not netfox.** Just after a connection
starts, ordinary RTT jitter (a busy machine, frame-quantized RTT) looks like congestion to ENet's adaptive
throttle. It falls to 2-8 of 32 for a whole 5 s throttle epoch, and the sender drops 70-94% of
unreliable packets (netfox's inputs and states), up to 13-31 in a row. netfox's input redundancy covers
4 ticks, so the host never gets some of the joiner's inputs and never simulates those ticks. Seen on LAN
too (ENet's loss statistic stayed 0), and on da5a87b, so it predates combat. Fix: `NetSession` calls
`throttle_configure(5000, 2, 0)` (deceleration 0) on every ENet peer, host and joiner. Test:
`tests/headless/net_session_check.tscn`. Task 8c's 8-19 tick state stall just after a join is probably the
same thing (same window and mechanism), but that wasn't measured separately. Check this again when Steam
networking replaces ENet.

**Still open, a separate cause (lag mode only):** after the fix, 1 of 9 `lag` runs had a 12 m
correction at the join. The joiner's clock started ~100 ticks behind the host's (the host logged
"Received data for 199, rejecting because older than 64 frames" at tick 303), so the host dropped the
joiner's first 64 ticks of input. That's netfox's first clock sync under packet loss (see the local
patch above), not ENet's throttle; the throttle stayed at 32 on both ends.

## Network condition simulation
- Not in core v1.35.3 (no latency or loss simulator found in `addons/netfox`). It may be in `netfox.extras`; this is decided in Task 8.
