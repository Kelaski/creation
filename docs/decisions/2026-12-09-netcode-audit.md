# Netcode audit: packed inputs, one pack per tick

User, 2026-12-09: "net code also needs to be scanned through and optimized".

## Measured first (crowd runs, ENet, one PC, temporary counters removed again)

4 players, no lag (32.6 s run, ~26 s of play):

| what | number |
|---|---|
| server upload | 139 KB/s (46 KB/s per joiner) |
| of it: each player's own full state, to its owner | 45% (269 bytes, every tick) |
| of it: view states to the others | 31% (98 bytes, every second tick) |
| of it: diff states | 13% (252 bytes each: no smaller than a full state) |
| owner states that fell back from diff to full | 95%; each one costs a reliable ack from the joiner |
| **joiner upload** | **~80 KB/s each**: one input message a tick, ~615 bytes (17 values x 6 ticks of redundancy) |
| server netfox time per frame | median 3.55 ms: unpacking states 25%, packing 14% |
| packs per simulated player per tick on the server | 12: 4 to record, 4 again in the transmit step (unused), 4 for the view state |

6 players, 75 ms delay and 5% loss per joiner: the server received more than it sent (10.2 MB in,
9.6 MB out), ran 15.7 rollback ticks a frame, netfox median 9.8 ms and p99 61 ms; unpacking 23%.

## Built (no change to what the game simulates)

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| A tick's input | **One packed value, `PlayerInput.net_input`, 31 bytes**: move as two 32-bit floats, yaw and pitch at their full 64 bits, 12 buttons as bits, view_tick as 32 bits, strafe_turn as a byte | Nothing is rounded, so host and joiner still simulate the same numbers; netfox handles 1 input property instead of 17 | a new sent field: add it to INPUT_PROPS and net_input (`player_input_check`) |
| The transmit step's own copy of the state | **Taken from the tick's recorded history** (`[creation patch]` in `rollback-history-transmitter.gd`) | It read every packed component from the node again, a second pack; what goes on the wire already came from the history | - |

Measured after, 4 players: joiner upload ~80 -> 26.5 KB/s (-68%); server netfox median 3.55 ->
3.21 ms (-10%), packs 138.7k -> 83.2k per run; server upload unchanged (139 KB/s); no stalls or
jumps. Checks: `player_input_check`, `combat`, `combat-lag`, `server`, `lobby small` pass.

## Built next (user, 2026-12-10: "just do whatever is necessary to make the netcode smoother and better, without desync issues")

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| A player's own state, to its owner | **The whole state every second tick, with no diffs and no acks** (`RollbackSynchronizer.owner_state_interval = 2`, `owner_plain_states`, a `[creation patch]` RPC `_submit_plain_state`). Overrides "the own game still gets the full or diff state every tick" of `2026-12-03-steam-sending.md` | 95% of diffs fell back to a full state, each with a reliable ack. A state that matches the prediction vouches for the ticks since the last one; one that differs starts the replay there, at most one tick (8 ms) later than before | corrections feel late (back to 1) |
| Packing and unpacking a component | **Generated code in each component** (`_pack_state`, `_unpack_state`, `_pack_view`, `_unpack_view`, between `#region generated` and `#endregion`) that reads and writes the fields directly; same bytes as `PackedState` | Benchmark, 52 mixed fields: pack 17.8 -> 2.8 us, unpack 18.6 -> 2.0 us | - |
| Keeping it in step | **`packed_codegen_check`**: fails when a STATE_PROPS or VIEW_PROPS list changed without regenerating (`-- --write` writes it), and compares the generated code with `PackedState` over random values | A stale generated block would desync silently | - |
| Rejected: the server runs each tick once, behind (lead 2 of `2026-12-03-steam-sending.md`) | Not built | Everyone's state would wait for the slowest player; the changes above already cut the server's time under lag | hosts with laggy friends still struggle |

Measured, start of the audit against now (crowd runs, ENet, one PC):

| | 4 players, before | now | 6 players with lag, before | now |
|---|---|---|---|---|
| server upload | 139 KB/s | 96 KB/s (-31%) | 257 KB/s | 197 KB/s (-23%) |
| joiner upload | ~80 KB/s | 25 KB/s (-69%) | 82 KB/s | 25 KB/s |
| server netfox per frame, median / p99 | 3.55 / 5.4 ms | 2.70 / 4.2 ms | 9.8 / 61 ms | 7.7 / 38 ms |
| joiner netfox per frame, median | 1.5-1.6 ms | 1.2-1.4 ms | 2.0 ms | 1.9-2.0 ms |
| server frame, median | 8.3 ms | 8.3 ms | 11.1 ms | 8.3 ms |

Corrections after the clock settled: 0 in `combat`, `combat-lag`, `door-lag`, `dead-join`. Others'
movement: stalls at most 0.2% of moving frames. Checks: those four, `server`, `lobby small`,
`packed_codegen_check`, `player_input_check`, `movement_check`, `life_check`, `ability_check`,
`weapon_check`, `combat_check`, `replay_skip_check` pass. Not yet run: a real Steam match between two PCs.

## Leads, not built

1. Join the six redundant inputs of a message into one byte array (estimate: 25 -> ~20 KB/s).
2. The server runs each tick once, a little behind (rejected for now, above).
