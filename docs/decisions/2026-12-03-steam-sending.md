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

## Not done yet (next candidates)

0. **A small "view state" for other players** (biggest, a design change): the owner keeps the full
   state every tick; everyone else gets only what is drawn (see above), a few dozen bytes instead
   of ~250. An estimate, not measured: roughly half of today's upload again, more with more players.
   Needs a check of what other players' fields a game reads besides drawing (collisions with
   others, grapple targets, links).

1. Smaller states: position and yaw instead of a full `Transform3D`.
2. Raise Steam's send rate limit above 256 KB/s if the overlay's send queue grows in a full match.
