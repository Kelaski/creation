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

## Leads, not built (each changes netcode behavior or is a design call)

1. A player's own state to its owner every second tick, like the others' (or every tick but with
   no diffs and no acks). Estimate: -20% server upload; a wrong prediction is noticed one tick
   (8 ms) later.
2. The server runs each tick once, a little behind (lead 2 of `2026-12-03-steam-sending.md`):
   removes the 16-tick replay loop under lag, the biggest server cost.
3. Generated pack and unpack code per component in place of the generic `PackedState` loop
   (pack and unpack are ~35-40% of the server's netfox time). Not measured.
4. Join the six redundant inputs of a message into one byte array (estimate: 26 -> ~20 KB/s).
