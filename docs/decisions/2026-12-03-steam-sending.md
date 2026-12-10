# How the server sends over Steam

User, 2026-12-03: "now lets continue with optimization" (after "I want the networking to be as
optimized and seamless as possible").

## What was measured first

Server upload in the crowd runs (ENet, same PC, one match each):

| players | server upload, total | per joiner |
|---|---|---|
| 2 | 59 KB/s | 59 KB/s |
| 4 | 326 KB/s | 109 KB/s |
| 6 | 744 KB/s | 149 KB/s |

About 200 bytes per player state per tick: every joiner gets every player's state 128 times a
second, so the total grows with the square of the player count. The 10-player run overloaded this
PC (eleven processes) and was discarded. An estimate from the trend, not a measurement: about
250 KB/s per joiner and 2.2 MB/s in all at 10 players.

## What reading GodotSteam 4.x and Valve's headers showed

- GodotSteam's `SteamMultiplayerPeer` sends Godot's **"unreliable ordered" as Steam reliable**
  (Steam has no unreliable ordered mode). netfox sends every state (`_submit_full_state`,
  `_submit_diff_state`) unreliable ordered. Over Steam, one lost state would hold back every state
  after it until resent, and the resends add to the upload.
- Steam's unreliable messages can be lost or **arrive out of order** (Valve's
  `isteamnetworkingsockets.h`).
- With `no_nagle` on, Steam sends every message in its own packet. Valve's advice: leave Nagle on
  for many small messages and flush at the end of a server tick.
- Steam's default send rate is 256 KB/s per connection (`SendRateMin` / `SendRateMax`).
- Each joiner's `SteamPacketPeer` exposes `get_connection_handle()`, so `Steam.flushMessagesOnConnection`
  and `Steam.getConnectionRealTimeStatus` can be used (both present in 4.23.2).

## Decisions

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| States over Steam | **Sent unreliable** (`DualPeer._send`: the Steam side gets unreliable ordered as unreliable; the local side keeps it) | No resends and no head-of-line wait; a lost state is replaced by the next tick's | — |
| A state that arrives late | **Dropped** if a newer one from the same sender already arrived (`[creation patch]` in netfox's `rollback-history-transmitter.gd`, `_take_state_tick`) | What ENet's ordered mode did; an old state must not move the latest-state tick back | — |
| Batching on the server's Steam side | **Nagle on, one flush per joiner after each frame's tick loop** (`NetSession._flush_steam` on `NetworkTime.after_tick_loop`) | One packet carries a frame's states instead of one packet each; nothing waits on the 5 ms Nagle timer | Steam test shows uneven arrival |
| Joiners' sends | **Unchanged** (no_nagle; about one input message a tick; their acks stay reliable) | Little to batch | — |
| Steam numbers in the F3 overlay | **Server: Steam upload (KB/s, all joiners) and the worst send queue (ms). Joiner over Steam: share of packets delivered** | The real Steam test measures the real traffic; a growing queue means the 256 KB/s limit is holding messages back | — |
| The in-process Steam host (`host_steam`, off the menu) | Unchanged | Fallback only | it comes back |

Checks (ENet standing in for Steam; the friend side of `combat-dual` and `server` now sends states
unreliable, as Steam will): `dual_peer_check`, `net_session_check`, `run_net_check.sh combat-dual`
(no corrections) and `server` pass. The Steam calls themselves (flush, status) run only with Steam.

## Other players' states every second tick

User, 2026-12-03 ("Yes, build it").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How often a player's state goes out | **To its own game every tick; to everyone else every second tick** (`RollbackSynchronizer.other_peers_state_interval = 2` on the player, a `[creation patch]` in netfox's synchronizer and transmitter) | Others see a player only through states, drawn a little in the past and blended between ticks that have one (RemoteView); the own game's prediction checks keep every tick | others look less smooth in playtests (back to 1) |
| Full-state ticks that fall on an off tick | Go to the input's owner only; the next even tick broadcasts | No extra traffic | — |
| Other synchronizers (props, projectiles) | Unchanged (1) | Players are most of the traffic | — |

Measured with the crowd runs (ENet, same PC, one match each):

| players | every tick | every second tick to others |
|---|---|---|
| 4 | 326 KB/s | 209 KB/s (−36%) |
| 6 | 722 KB/s (same-day rerun; 744 before) | 422–436 KB/s (−41%) |

Others' movement stayed smooth (stalls at most 0.1% of moving frames). Checks: `combat`,
`combat-dual`, `server` pass with no corrections.

Seen in passing, not caused by this (it shows with the interval at 1 too): in a 6-player crowd run
the host logged `get_remote_sender_id on a null value` in netfox's `_ack_full_state` twice while a
joiner connected (an ack for a player node out of the tree). ~~Open~~ fixed (user, "Yes, fix it"):
the transmitter's input, state and ack handlers skip a node outside the tree (`[creation patch]`,
as `PeerVisibilityFilter`'s). The 6-player crowd run is free of script errors.

## Where a state's bytes go (measured)

User, 2026-12-03: "Yes, measure first". Temporary counters in netfox's transmitter (removed again)
over one 4-player crowd match (31.6 s, others every second tick). The host sent 6.60 MB in all; the
player states' contents were 5.41 MB of it (82%), the rest RPC and packet headers and everything
else.

| property | what | bytes when sent | share of state bytes | changes |
|---|---|---|---|---|
| `motor_state` | 52 movement fields (timers, cooldowns, wall and mantle data, contacts) | 83 + header | 36% | almost every tick |
| `transform` | `Transform3D` (only position and the yaw turn are used) | 52 | 21% | every tick while moving |
| `slots_state` | 34 ability fields | 41 + header | 13% | almost every tick |
| `life_state` | 8 fields, including look yaw and pitch | 13 + header | 9% | often (the look angles) |
| `weapon_state` | 10 fields | 22 + header | 8% | when firing or reloading |
| `velocity` | `Vector3` | 16 | 6% | every tick while moving |

- 59% of state messages were full states, and 93% of those were netfox's fallback "every property
  changed since the acknowledged state" (that state was only ~2 ticks old). A diff saves nothing
  when every packed component changes each tick; each full state also costs a reliable ack from
  the joiner.
- About 60% of state messages go to players who do not own the player (others), and that part
  grows with the square of the player count. Those games do not simulate other players (they draw
  them from states, RemoteView); they need only what is drawn: position, look angles, a few
  movement flags (crouch, slide, wall run), the grapple hook, alive, and weapon effects.

## A view state for other players

(The owner's own state: every second tick, no diffs or acks, since `2026-12-09-netcode-audit.md`.)

User, 2026-12-03 ("Yes, build it").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What other players' games get of a player | **`:transform` and `Player.view_state`** (every second tick, `RollbackSynchronizer.view_state_properties`, a `[creation patch]` RPC `_submit_view_state`): velocity, then each component's `VIEW_PROPS` packed like its full state. No diffs and no acks. The player's own game still gets the full or diff state every tick | Others only draw the player | — |
| Which fields are in VIEW_PROPS | **Every field read anywhere outside its component** (an audit of all scripts: events, visuals, abilities, combat, HUD), plus `protect_left` (combat and hazards check spawn protection) and velocity (Hider's opacity) | Conservative: nothing another game reads is left out; what is left out (timers, cooldowns, wall and mantle vectors, contacts, request keys) only drives the player's own simulation | a new field read from outside a component: add it to VIEW_PROPS |
| History of a player a game only draws | **Only the view states received**: netfox records no copies of it (`_is_view_only`) | Copies of a body the drawing had moved put stray places between the real states: other players hitched (measured below). Copies also cost every joiner a pack of every other player per tick | — |
| A state for the same tick again | Taken (`_take_state_tick` drops only older ticks) | The host re-sends a tick it re-simulated after a late input | — |

Measured with the crowd runs (ENet, same PC):

| players | before view states | with view states |
|---|---|---|
| 4 | 209 KB/s | 153 KB/s (−27%) |
| 6 | ~430 KB/s | ~307 KB/s (−29%) |

Against the start of the day (every tick, full states): 326 → 153 KB/s at 4 players, 744 → 307 KB/s
at 6 (about −55% and −59%).

Smoothness at 6 players: without the copy fix, other players showed 13–27 single-frame hitches
(0.15–0.3 m) per run against 4–7 before; RemoteView found no next state 34–115 times per 12,000
frames and blended over odd-tick copies. With it: 2–5 hitches, no next state 2–15 times, states
exactly 2 ticks apart. Joiners' netfox time per frame also fell from ~3.2 ms to ~1.8 ms (median).

Checks: `combat`, `combat-dual`, `server`, `local`, `lobby small`, `movement_check` pass; no
script errors in the crowd runs.

## Position and yaw, and Steam's send rate

User, 2026-12-03: "Lets do the last 2".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Where a player is, in a view state | **`Player.view_place`: a Vector4 of position and yaw** (20 bytes on the wire against 52 for `Transform3D`); RemoteView reads it from netfox's history (`_place_in`) | The body only ever turns about the up axis (Motor sets `rotation.y`, nothing else rotates or scales it) | the body tilts (then send the basis) |
| The full state (the player's own game, the host's history) | Unchanged: `:transform` | Prediction checks compare it exactly | — |
| The server's Steam send rate | **512 KB/s per joiner** (`NetSession.STEAM_SERVER_SEND_RATE`: SendRateMin and SendRateMax both, set globally in the server process before it listens) | Valve's header: the two should be set to the same value for now (a fixed rate; default 256 KB/s). Measured need is ~50–60 KB/s per joiner at 6 players; the rest is room for bursts and bigger lobbies | the F3 send queue grows anyway |

Measured with the crowd runs (ENet, same PC; the send rate only applies over Steam):

| players | before | position and yaw |
|---|---|---|
| 4 | 153 KB/s | 139 KB/s (−9%) |
| 6 | ~307 KB/s | 265 KB/s (−14%) |

From the start of the day: 326 → 139 KB/s at 4 players (−57%), 744 → 265 KB/s at 6 (−64%).
Others' movement stayed smooth (jumps at most 1 per game, stalls at most 5 in ~2,400 moving
frames). Checks: `combat`, `combat-dual`, `server`, `local`, `lobby small`, `net_session_check`,
`life_check` pass. The send-rate call runs only with Steam (untested here).

## Server CPU with 6 players (measured)

User, 2026-12-03: "measure with 6 players". The crowd run's host process stands in for the separate
server: headless, it holds the authoritative match for all 6 (it also plays one of them). CPU time
sampled over 15 s mid-match on this PC (16 logical CPUs; 6 game processes running at once).

| | no lag | 75 ms delay, 5% loss per joiner (`crowd-lag 5`) |
|---|---|---|
| server CPU | 0.88 cores | 1.02 cores (one core full: Godot runs the match on one thread) |
| server memory | 261 MB | 257 MB |
| server frames | ~108 fps (median 9.2 ms) | ~36 fps |
| netfox per server frame | median 7.0 ms, p95 11.7 ms | median 13 ms, p95 56 ms, worst 164 ms |
| ticks simulated per server frame | 3.2 (about 1.2 new, the rest replays) | 16 mean, 128 worst (netfox's whole history) |
| upload | 270 KB/s | 231 KB/s |
| other players on friends' screens | smooth | smooth (stalls at most 0.3%, a few small jumps) |

What this says: bandwidth is no longer the limit; **the server's rollback loop is**. Each joiner's
inputs arrive a few ticks late, so each frame the loop runs from the oldest new input to now (16
ticks with lag), and applies and records every player on every one of those ticks.
With lag the server runs out of its one core: its frames stretch to 50–160 ms and its states go
out in bursts, which the friends' drawing buffer hides for now. Fewer cores or more players would
show it.

Correction (found while building lead 1): the server does **not** simulate a player ahead of its
inputs and replay it. Players have netfox's `enable_prediction` off, so the server simulates a
player only for ticks whose input has arrived, each tick once (measured: ~769 player simulations a
second with 6 players, = 6 × 128). The cost was the loop placing everyone else on each of those
ticks, which lead 1 cut.

Leads, not built:
1. Make the server's rollback loop touch only the players being re-simulated (skip applying and
   recording the others on replayed ticks).
2. Have the server run each tick once, a little behind, when every player's input for it is in,
   instead of a loop over 16 ticks each frame. Not a saving on simulation (that already happens
   once); it would save the loop placing every player on every tick. Costs: every player's state
   goes out at the slowest joiner's delay, and a host that plays (listen server, the local and
   combat checks) would need its own player predicted.

## The server skips players nothing changed in a replayed tick

User, 2026-12-03 ("Yes, build it": lead 1 above). Temporary timers in netfox's synchronizer (removed
again) over a `crowd-lag 5` run: in ~89% of the server's rollback ticks a given player is idle (not
re-simulated: its inputs for that tick were already in), and an idle player still cost ~140 µs a
tick: its state applied (~65 µs, every packed component unpacked) and packed again into a copy for
the next tick (~70 µs).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| An idle player's record on the server | **The previous tick's snapshot is kept for the next tick too** (no pack; `RollbackSynchronizer.reuse_idle_states`, a `[creation patch]` in the synchronizer and `rollback-history-recorder.gd`) | Not simulated and not mutated, its values are the ones just applied from that snapshot | — |
| Applying an idle player's state | **Skipped when it is the same snapshot as the one last applied in this rollback loop** (forgotten at each loop's start, after any tick that simulated or mutated the player, and when the tick or display state is applied) | Applying it again changes nothing | — |
| Which nodes | **Players only** (`Player.configure_rollback`) | Other players change a player only through requests (`request_push`, `request_death`, ...) and `NetworkRollback.mutate` (Magnet); a node changed directly from another node's tick would lose the change | something changes a player directly: mutate it |
| Replaying only the late player's ticks (skipping the others' apply entirely) | Not done | The late player's replay collides with and shoots the others, so their bodies must stand where they stood in that tick | — |

Measured with the crowd runs, 6 players (the host process standing in for the server as above):

| | no lag, before | no lag, now | 75 ms / 5% loss, before | with lag, now |
|---|---|---|---|---|
| netfox per server frame (median / p95 / worst) | 7.0 / 11.7 / 19 ms | 5.0 / 6.8 / 11 ms | 13.2 / 55.9 / 164 ms | 9.1 / 20.8 / 92 ms |
| rollback per ticking frame | 5.2 ms | 3.3 ms | 17.7 ms | 7.7 ms |
| per rollback tick: prepare, record | 544, 739 µs | 412, 472 µs | 434, 473 µs | 239, 180 µs |
| server frame median | 9.2 ms | 8.3 ms | 12.5 ms | 10.0 ms |
| server CPU | 0.88 cores | 0.85 cores | 1.02 cores | 0.99 cores |

The CPU share barely moves because the server spends the time it saves running more frames (the
frame cap is 120 fps). With lag the one core is still full: the replays (16 ticks a frame) remain;
lead 2 above (one pass per tick, a little behind) is what would remove that loop. Upload
unchanged (~265 KB/s without lag). Friends' view of other players stayed smooth (jumps at most 1 per
game). The host's own view showed a 57 m "jump" in two runs: the check watches the last joiner to
spawn and switches to it (and to 0,0 when it leaves), not a fault.
