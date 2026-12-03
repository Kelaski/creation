# Game server as a separate process on the host's PC: prototype

User, 2026-12-02: "Is it possible to make the game server a separate game instance on the hosts
computer so their game runs smoothly" → "Yes, prototype it".

The idea: the host's PC runs two processes. One is a headless server that holds the authoritative
game and does all the replays of late joiner inputs. The other is the host's own game, which then
behaves like any joiner: it predicts its own player and replays only when the server disagrees
(`2026-12-02-tickrate-128.md`). The host's frames stop paying for everyone else's lag.

## The connection problem

Friends reach the host over Steam. One Steam account cannot open a Steam connection to itself, so
the host's own game cannot join its own server over Steam.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How the server takes connections | **`DualPeer` (`net/dual_peer.gd`): one MultiplayerPeer made of two server peers. Friends come through Steam (SteamMultiplayerPeer), the host's own game through local ENet on 127.0.0.1.** Each joiner belongs to the peer it came through; a packet for it goes there, a broadcast goes through both, joiner-to-joiner relay works as usual | Godot and netfox see one ordinary server; nothing in the game needs to know | — |
| Rejected: GodotSteam's server build (Steam game server, its own Steam identity) | Not used | Not in the GodotSteam standard build this project ships (4.23.2); a game server also needs its own login, server browser entry and ports | DualPeer fails the real Steam test (below) |
| Rejected: the server in a thread of the host's game | Not used | Godot runs one SceneTree per process; the physics and netfox autoloads are global | — |

## What the prototype proves

- `dual_peer_check` (headless, two ENet ports): connecting, which side owns each joiner, the
  server receiving, broadcasts, reliable and unreliable single-target sends, joiner-to-joiner relay,
  300 broadcasts arriving in order, leaving, closing. Pass.
- `run_net_check.sh combat-dual`: the real game (combat track, 128 Hz) with the host on
  `NetSession.host_dual()` (`--dual-port=<n>`, ENet on both ports, the second standing in for
  Steam) and the joiner coming through the second port. Pass: hits 97/97, no corrections, view tick
  within limits.
- Overhead, same PC, same run length:

| | combat (plain ENet) | combat-dual |
|---|---|---|
| host netfox per frame, median | 2.7 ms | 2.3 ms |
| joiner netfox per frame, median | 1.6 ms | 1.3 ms |
| stalls / jumps | 0 / 0 | 0 / 0 |

The difference is run-to-run noise: DualPeer's own cost (one queue, one extra poll) does not show.

## Not done (needed before players can use it)

1. **The real Steam test, on the user's PCs.** Two processes of the same game on one Steam account:
   both start Steam; which one gets friends' P2P connections? If both would, the host's own game
   must start without Steam (`--no-steam`) and the server process owns the lobby, invites and
   friends' connections.
2. **A server with no player of its own.** Lobby, combat and tag assume the host is player 1 and
   plays. The server process must run the match with no local player, and the host's game must be
   treated as an ordinary joiner that still has the host's powers (start the match, kick, map pick).
3. **Starting and watching the process.** The host's game launches the headless server
   (`OS.create_process` with the game's own executable and `--headless --server`), connects to it,
   and closes it on leave or if either crashes.
4. Kicking or refusing joiners per side (`DualPeer` passes them to the side that owns them; the
   Steam membership check in `NetSession._on_auth_host` must look up the Steam side only).

## Seen in passing
- netfox's `PeerVisibilityFilter` logs `get_peers on a null value` when the joiner leaves at the end
  of a net check. Happens with plain ENet too; not from DualPeer.
