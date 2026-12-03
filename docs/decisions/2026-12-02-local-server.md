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

## A server with no player of its own

User, 2026-12-02 ("Yes, build it").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Who runs the lobby and the match | **The server process** (`multiplayer.is_server()`, `Lobby.is_host()`), with no roster entry and no player (`Lobby.host_init(name, false)`, `Lobby.dedicated`) | It holds the authoritative game: the point of the split | — |
| Who has the host's controls | **The owner: the joiner that sent the owner token** (`--owner-token=<secret>` on both command lines; `NetSession.owner_peer`, `Lobby.owner_id`, in every snapshot). `Lobby.has_controls()` decides who sees the settings, Kick and Start | The host's own game must keep starting matches, picking the map and kicking | — |
| Rejected: the first joiner becomes the owner | Not used | A friend who connected first (or knew the port) would get the controls | — |
| How the owner's controls reach the server | **Its `set_*` / `kick` / `start_match` calls go as `Lobby._req_owner` to the server**, which does them only when the sender is the owner (the owner itself cannot be kicked) | Same lobby code for both kinds of host; nobody else can forge them | — |
| The owner's name | **"Player 1"** (or its own name) | Players see the same names as with a playing host | — |
| When the owner leaves | **The server quits** (Main `--server`); everyone lands on the menu with "Lost connection to the host" | The host leaving ends the game today too | the host should hand over instead |
| Main `--server` | Headless, no screens; `--port`, optional `--dual-port`, `--owner-token`; takes one more joiner than a playing host (10) | — | — |

Checks: `run_net_check.sh server` (`tests/headless/server_net_check.gd`): the server, the owner's
game on the first port and a friend on the second play a match. The owner sets the kill target from
the room and Starts. The friend's forged requests (kill target, Start) change nothing. When the
owner leaves, the server quits and the friend is told. Pass.

Fixed along the way: netfox's `PeerVisibilityFilter` logged `get_peers on a null value` whenever a
joiner left mid-match (the map takes the leaver's player out of the tree during the same signal).
Its disconnect handler now skips a node outside the tree (`[creation patch]`).

## Starting and closing the server process

User, 2026-12-02 ("Yes, build it").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What starts it | **The host's game starts its own executable as a child process** (`net/local_server.gd`: `OS.create_process`, headless, `--server`, a fresh 16-byte random owner token; `--path` added when run from the editor), then joins it on 127.0.0.1 as its owner | One binary to ship; the server is always the same version as the game | — |
| Rejected: a separate server build or launcher script | Not used | A second binary to export and keep in step | the server needs a stripped dedicated-server export |
| How it is chosen | **`--host --local-server --port=<n>`** for now (the server listens on n and n+1, n+1 standing in for Steam). No menu button yet | The Steam half is untested; a button comes once it works | the real Steam test passes |
| Joining while it starts up | First try 0.5 s after starting, then every 0.5 s, up to 20 tries | A headless game takes a second or two to listen | — |
| Closing it | **It closes itself**: when its owner leaves, and when no owner arrives within 30 s (no orphans). The host's game ends the process only as a fallback: 3 s after leaving if still up, or at once when quitting the game | Ending it is the fallback, not the plan | — |
| The server crashing | The host's game shows "The server stopped (see <path>/local_server.log)" instead of "Lost connection to the host". The server's output goes to `user://local_server.log` | The host needs a way to tell a crash from a network drop | — |

Checks: `run_net_check.sh local` (`server_net_check.gd`):
- launcher: a host's game starts its server, plays a match as owner with a friend on the second
  port, and leaves. Its server closed itself within 2.5 s, and the server's log has no script errors.
- crash: a host's game ends its own server mid-lobby and lands on the menu saying the server
  stopped.

Pass. `server_net_check` now puts Main at `/root/Main`, as when the game runs, because a started
server runs the real main scene and node paths must match.

## Over Steam: "Host with separate server"

User, 2026-12-02: "I'll be using Steam friends to test, as the game will only be joinable through
steam." → "Yes, build it".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Who makes the Steam lobby | **The host's game** (`NetSession.host_steam_lobby`): invites, the browser, "Join Game" and the overlay work as with Host. It opens no Steam connection of its own and mirrors the lobby's browser data from the server's snapshots | It is the game the player sees; the server is headless | — |
| Who takes friends' Steam connections | **The server process** (`--server --steam`, `NetSession.host_local_steam`): it starts Steam (allowed headless only here) and listens on this account's Steam id. Friends connect to the lobby owner as with Host, and land on the server as the only copy listening | One Steam account cannot connect to itself; the host's game joins over local ENet | the real test says otherwise (below) |
| Lobby membership | **The host's game sends the server the lobby's member ids** every 0.25 s when they change (`_net_members`, accepted from the owner only). The server admits Steam joiners on that list (with the same 3 s wait for lag) | The server is not in the lobby, so it cannot ask Steam who is | — |
| The local side | **Bound to 127.0.0.1, and admits only the owner's token** ("Join this game through Steam." otherwise) | Nobody may skip the lobby by connecting to the port | — |
| Menu | ~~"Host with separate server" under Host~~ superseded the same day: Host is the separate server (below) | — | — |
| A server that cannot start | Its reason goes to its log. The host's game shows "Hosting didn't work: <reason>." | — | — |

Checks: `run_net_check.sh server` now also has an intruder (the local port, no token): turned away.
Over ENet, `local`, `server`, `lobby small`, `combat-dual` and `net_session_check` pass.

**Not testable here (needs Steam):**
- Whether the second copy can start Steam on the same account.
- Whether friends' connections reach it rather than the host's game.
- The member relay end to end.
- Steam's names in the server.

## Steam only, always a separate server

User, 2026-12-02: "I want the networking to be as optimized and seamless as possible, where a player
can only join over steam with a separate dedicated server running on the host's computer as to not
impact their game performance."

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| The menu's Host | **Always the separate server** (`host_steam_local`); the "Host with separate server" button is gone | User | — |
| In-process Steam host (`host_steam`) | Off the menu; the code stays as the fallback should the real Steam test fail | Keeps a way back without a rewrite | the Steam test passes (then remove it) |
| ENet in a player's build | **None**: a release build ignores `--host`, `--join`, `--local-server` and `--dual-port`, and `--server` needs `--steam`. The server's local side is this PC only and its owner's token only. Debug builds (the editor, every headless check) keep ENet | User: joinable through Steam only | — |
| The server's frame rate | **Uncapped** (Godot's default) | Measured mid-match with 2 players: 0.53 cores uncapped, 0.62 at `--max-fps 256`, 0.42 at 128 (run-to-run noise; headless does not spin). The cost is the simulation, which the host's game no longer runs | servers with 8+ players show up hot |

## Not done (needed before players can use it)

1. **The real Steam test, on the user's PCs** with "Host with separate server" (built, above). If the
   second copy cannot start Steam, or connections go to the host's game: fall back to the server
   process owning the lobby too, with the host's game starting without Steam.
2. ~~A server with no player of its own~~ done (above).
3. ~~Starting and watching the process~~ done (above). Not tried yet from an exported build.
5. ~~A menu button~~ done (above).
4. ~~Refusing joiners per side~~ done: the Steam side checks membership, the local side admits only
   the owner.

## Seen in passing
- ~~netfox's `PeerVisibilityFilter` logs `get_peers on a null value` when a joiner leaves~~ fixed
  (above).
