# Steam Networking and Lobbies Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Play over Steam. A host creates a Steam lobby; others join by invite, by "Join Game" or from a browser. A waiting room has Steam names, per-player loadouts (all options listed), and host settings (mode, kill target, privacy, Kick). Start loads the match, mid-match joiners can drop in, and every match ends back in the lobby. Free-for-all now ends at a kill target.

**Architecture:**
- One game connection for the whole session (approach A). A new `Main` scene holds the screens and loads the map at `/root/Main/Match` for each match.
- `NetSession` (the transport) picks Steam's `SteamMultiplayerPeer` or ENet and runs a `SceneMultiplayer` authentication handshake (version check, lobby phase). A joiner is never "connected" without the map while a match runs.
- `Lobby` (a new autoload) holds the host-run roster, settings and phase, and replicates them by RPC.
- `SteamLobbies` (`RefCounted`) wraps every Steam call, so headless ENet runs never touch Steam.
- On Start, every peer loads the map and acknowledges it; the host loads its own map last.

**Tech Stack:** Godot 4.7.2, typed GDScript, netfox v1.35.3 (patched), GodotSteam GDExtension (`addons/godotsteam`), godot-ai MCP.

**Spec:** `docs/decisions/2026-11-12-steam-networking.md` (decisions), plus the approved design: section 1 scene tree and files, section 2 signals, RPCs and handshake, section 3 data flow (summarised in the tasks). It builds on `docs/decisions/2026-11-11-player-movement.md` and reopens one row of `docs/decisions/2026-11-12-tag-mode.md` (after MATCH_END → lobby).

**Source:** `~\Documents\TagRush` (read-only):
- `scripts/autoload/net.gd`: Steam init, lobby create/join/browse, privacy, invites, `join_requested`, `+connect_lobby`, `SteamMultiplayerPeer` host/client, persona names, `_rejected`, kick.
- `scripts/main.gd`: screens, world load and teardown with `remove_child`.
- `scripts/ui/menu/*`: the lobby and browser screens, for reference only.

## Global Constraints
- Strict static typing; `@onready` for children; `@export` for tuned values; composition; signals connected in code (CLAUDE.md).
- Scripts, scenes, resources and autoloads go through the godot-ai MCP; save every edited `.tscn` via MCP. Never edit `project.godot` by hand: use `autoload_manage` and MCP project settings (main scene).
- A test file that can't parse until its code exists may be written to disk directly.
- After a new `class_name`, run an MCP filesystem scan before headless runs. Commit `.uid` files.
- Check the editor log after `.gd` changes (stale entries: confirm headless). If the editor reports files changed on disk: Reload, never Resave.
- Only `Player` defines `_rollback_tick`. Effects from host events or `PlayerEvents` counters.
- Values:
  - max 10 players;
  - app id 480;
  - lobby filter tag `game=creation`;
  - privacy Public / Friends only / Invite only, default Friends only, remembered;
  - free-for-all kill target default 20, host-editable, self-kills don't count;
  - end screen 10 s;
  - start timeout 10 s;
  - ENet default port 27205.
- Host messages:
  - `Different game version (host has <v>)`
  - `Kicked by the host`
  - `Lost connection to the host`
  - Steam not running: `Couldn't connect to Steam. Start Steam and sign in, then restart to play online.`
- ENet stays for `--host` / `--join=<ip>` / `--port` and for every headless and net check. Steam code is only reached through `SteamLobbies`.
- Names: Steam persona name (sanitized like TagRush `Sanitize.player_name`: trimmed, control characters removed, at most 24 chars); over ENet `Player N` (N = join order, host 1).
- No Fable models. Subagent model per task as listed.

## Review Focus
1. **A joiner connects while a match runs:** no RPC, spawn or netfox packet for a missing node before their map loads. Test in Task 1 (auth holds `peer_connected` until the joiner completes) and Task 7 (net check `lobby`: a mid-match join with no "Node not found" errors in either log).
2. **Start with a peer that never loads:** after 10 s the host starts without them and they're returned to the lobby screen, still connected. Test in Task 2.
3. **A tag or free-for-all match ends while someone is dead or mid-respawn:** the return to the lobby frees the map cleanly on every peer. The next Start works and `/root/Main/Match` is reusable. Test in Task 5 and Task 7.
4. **A forged request:** a client sending `req_loadout("rocket", …)`, someone else's id, or `start_match` from a non-host is ignored by the host. Test in Task 2.
5. **The host disconnects mid-match:** joiners free the map and land on the menu with `Lost connection to the host`. Test in Task 7.

---

### Task 1: The join handshake and version check (NetSession over ENet)
Model: **Opus** (netcode). Skills: `godot-prompter:multiplayer-basics`

**Files:**
- Create: `net/game_version.gd` (`class_name GameVersion`, `const CURRENT: String = "0.1.0"`)
- Modify: `net/net_session.gd`
- Test: `tests/headless/net_session_check.gd` (new cases; it already runs host and joiner in branches with their own `SceneMultiplayer`)

**Interfaces:**
- `NetSession` sets `SceneMultiplayer.auth_callback` and `auth_timeout` (5 s) on host and joiner, ENet and Steam alike.
- Joiner sends `var_to_bytes({"version": GameVersion.CURRENT, "name": String})`.
- Host replies with `{"reject": String}` (then `disconnect_peer` after the bytes are flushed) or `{"phase": int, "settings": Dictionary}`.
- The joiner gets the reply through `signal handshake(phase: int, settings: Dictionary)`. It then calls `NetSession.finish_join()` once ready (after loading the map if needed), which sends `{"ready": true}` and calls `complete_auth(1)`. The host calls `complete_auth(id)` on `ready`.
- `var phase_provider: Callable` (host): returns `[phase, settings]` for the reply. Defaults to `[0, {}]`. `Lobby` sets it in Task 2.
- `var player_name: String` (joiner): what it sends; the host may override it (Steam, Task 6).
- `signal disconnected(reason: String)`: rejects and kicks surface here with the host's reason (received in the auth reply, or via `_rejected` RPC for kicks).
- `func kick(id: int, reason: String) -> void` (host): sends `_rejected(reason)` reliably to `id`, then disconnects them on the next frame.
- The headless checks and `NetTestMap`'s flag path keep working: with no `Lobby` wired, the host replies phase 0 and the joiner finishes at once.

- [ ] **Step 1: Write the failing cases** in `net_session_check.gd`:
  - `_handshake_same_version`: the joiner gets `handshake(0, {})`, and the host's `peer_connected` fires only after `finish_join()`.
  - `_handshake_holds_until_ready`: the joiner gets `handshake` but delays `finish_join` for 30 frames. The host sees no `peer_connected` meanwhile; after `finish_join` it fires.
  - `_handshake_version_mismatch`: the joiner sends version `"0.0.0"` and gets `disconnected("Different game version (host has 0.1.0)")`; the host never sees `peer_connected`.
  - `_kick`: after a connect, `kick(id, "Kicked by the host")` gives the joiner `disconnected("Kicked by the host")`.
  - The existing throttle cases still pass.
- [ ] **Step 2:** `bash tests/tools/run_headless.sh net_session_check`. Expected: FAIL on the new cases.
- [ ] **Step 3:** Implement the handshake, `kick`, and `GameVersion`.
- [ ] **Step 4:** Run `net_session_check`, then `bash tests/tools/run_net_check.sh lan`, `combat` and `tag`. Expected: all pass, since the map's flag path finishes the handshake at once.
- [ ] **Step 5:** Commit `feat: join handshake with a version check, and kick`.

### Task 2: The Lobby autoload (roster, settings, phase, match flow)
Model: **Sonnet**. Skills: `godot-prompter:multiplayer-basics`, `godot-prompter:event-bus`

**Files:**
- Create: `net/lobby.gd`, registered as autoload `Lobby` via `autoload_manage`, after `NetSession`.
- Create: `net/loadout.gd` (`class_name Loadout`, static):
  - `weapons() -> Array[String]` (`Weapons.ORDER`)
  - `actives() -> Array[String]` / `passives() -> Array[String]` (the `.tres` basenames in `abilities/active|passive/`, sorted, plus `""` for none)
  - `is_valid(weapon, active, passive) -> bool`
- Test: `tests/headless/lobby_check.gd` + `.tscn` (two branches with their own `SceneMultiplayer`, like `net_session_check`; each branch has its own `Lobby` instance created by the check, not the autoload)

**Interfaces:**
- `enum Phase { LOBBY, STARTING, IN_MATCH, ENDING }`
- `signal changed`, `signal match_started`, `signal match_over(text: String)`, `signal back_to_lobby`
- Roster: `var roster: Dictionary[int, Dictionary]`. Each entry: `{"name": String, "weapon": String, "active": String, "passive": String, "in_match": bool, "ready": bool}`.
- Settings: `var settings: Dictionary`, `{"mode": "ffa"|"tag", "kill_target": int, "privacy": int}`. Defaults: `ffa`, 20, 1 (Friends only, remembered in `user://lobby.cfg` via `ConfigFile`).
- `var phase: Phase`
- `func host_init(host_name: String) -> void`; `func is_host() -> bool`
- Host-local: `set_mode(m)`, `set_kill_target(n)` (clamped 1..100), `set_privacy(p)`, `start_match()`, `kick(id)` (via `NetSession.kick`), `end_match(text: String)` (called by the map on `match_over`).
- RPCs:
  - Host → all, `authority, call_local, reliable`: `_ev_lobby(snapshot: Dictionary)`, `_ev_start_match()`, `_ev_match_over(text)`, `_ev_back_to_lobby()`.
  - Peer → host, `any_peer, call_local, reliable`: `req_loadout(weapon, active, passive)`, `req_map_ready()`, `req_join_match()`. The host uses `multiplayer.get_remote_sender_id()`; on the host, sender 0 means the host itself.
- Flow:
  - `start_match()`: phase STARTING, every lobby member `in_match = true, ready = false`, then `_ev_start_match`. When all in-match peers are `ready` (the host counts as ready), or 10 s pass, the phase becomes IN_MATCH. Peers not ready get `in_match = false` and the `_ev_lobby` snapshot sends their screen back to the lobby. Then `match_started` is emitted on the host only (Main loads the host's map then).
  - On clients, `_ev_start_match` emits `match_started`.
  - `end_match(text)`: phase ENDING, then `_ev_match_over(text)`. After `end_seconds` (export, 10.0), `_ev_back_to_lobby()`: phase LOBBY and every `in_match` false.
  - `req_join_match` while IN_MATCH sets `in_match = true` for the sender; Task 4's map spawns them.
- The host sets `NetSession.phase_provider` to return `[phase, settings]`. On `peer_connected` it adds a roster entry (name from the handshake, loadout `ar` / `""` / `""`) and sends `_ev_lobby`; on `peer_disconnected` it removes the entry.

- [ ] **Step 1: Write the failing checks** in `lobby_check.gd`:
  - A joiner appears in both rosters with its handshake name.
  - `req_loadout("sniper", "grapple", "juggernaut")` is stored and replicated.
  - `req_loadout("rocket", "", "")` is ignored.
  - A non-host calling the `start_match` path (an `rpc_id(1, …)` forged request) does nothing.
  - Start with both peers acking: IN_MATCH, both `in_match`.
  - Start where the joiner never acks: after 10 s (the check sets the timeout to 0.5 s via an export), IN_MATCH with the joiner `in_match = false`, and the joiner's phase shows LOBBY (Review Focus 2).
  - `end_match("X wins")`: both get `match_over("X wins")`, then (with `end_seconds` 0.2 in the check) `back_to_lobby`, phase LOBBY, nobody in match, and loadouts kept.
  - A mid-match `req_join_match` sets `in_match`.
  - Disconnect removes the roster entry.
  - Settings clamp, and privacy is remembered across a fresh `Lobby` instance.
- [ ] **Step 2:** `bash tests/tools/run_headless.sh lobby_check`. Expected: FAIL (no `Lobby`/`Loadout`).
- [ ] **Step 3:** Implement `Loadout` and `Lobby`, and register the autoload.
- [ ] **Step 4:** Run `lobby_check` and `net_session_check`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: Lobby roster, settings and match flow`.

### Task 3: Free-for-all kill target, and match_over from both modes
Model: **Sonnet**. Skills: `godot-prompter:component-system`

**Files:** Modify `combat/match_rules.gd`, `combat/ffa_rules.gd`, `modes/tag/tag_match.gd`, `modes/tag/tag_round.gd` if needed. Test: `tests/headless/combat_check.gd` (CRLF; plain edits are fine), `tests/headless/tag_check.gd`.

**Interfaces:**
- `MatchRules`: `signal match_over(winner: int)`. Free-for-all: `winner` is a peer id. Tag: `winner` is a team.
- `FfaRules`: `var kill_target: int = 0` (0 = no end, keeps today's behavior for the flag path); `var kills: Dictionary[int, int]`.
  - `on_kill(victim, killer)` counts `killer != victim` kills and emits `match_over(killer)` once when a count reaches `kill_target`. After that it ignores kills.
  - `func reset() -> void` clears the counts.
- `TagMatch`: `var auto_restart: bool = true` (the flag path keeps today's behavior). When false, MATCH_END emits `rules.match_over(team)` once, with `team` being the team whose score reached 3. Add a field to `TagRound` if it isn't already stored, and doesn't start a new match.

- [ ] **Step 1: Write the failing cases:**
  - combat_check `_ffa_kill_target`: target 2; two kills by A emit `match_over(A)` once. A self-kill doesn't count. A third kill doesn't emit again.
  - tag_check `_match_over_without_restart`: `auto_restart = false`; three round wins emit `match_over(team)` once, and no round 1 follows.
- [ ] **Step 2:** Run `combat_check` and `tag_check`. Expected: FAIL on the new cases.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `combat_check`, `tag_check`, `life_check`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: free-for-all kill target; modes report match_over`.

### Task 4: The map takes its setup from the lobby, with per-player loadouts and gated spawning
Model: **Opus** (spawning and netcode integration). Skills: `godot-prompter:multiplayer-basics`, `godot-prompter:scene-organization`

**Files:** Modify `maps/net_test_map.gd`. Test: new `tests/headless/match_flow_check.gd` + `.tscn` (offline host, like tag_check), plus the existing net checks.

**Interfaces:**
- `func configure(settings: Dictionary, roster: Dictionary[int, Dictionary]) -> void`, called by `Main` **before** the map enters the tree.
  - Mode `tag` builds TagRules and TagMatch with `auto_restart = false`. Mode `ffa` sets `FfaRules.kill_target`.
  - Per-player loadouts come from the roster.
  - A configured map does **not** call `NetSession.start_from_args()`. Hosting and joining are Main's job.
- An unconfigured map (opened from the editor, or a headless check) keeps today's flag path unchanged.
- Spawn data per player: `{id, team, weapon, active, passive, mode}` from that player's roster entry. `active`/`passive` are `res://abilities/<kind>/<name>.tres` or `""`.
- Spawn gate (host): spawn a player for `id` when `Lobby.roster[id].in_match` and that peer's clock has synced.
  - New on `NetSession`: `func is_synced(id: int) -> bool` and `signal peer_synced(id: int)`. NetSession records ids from `NetworkTime.after_client_sync` for the whole session, because syncs happen before the map exists. It forgets them on disconnect. The host (id 1) is always synced.
  - The map reads `is_synced` and listens to `peer_synced`.
  - Re-check on `Lobby.changed` (a mid-match Join).
  - Despawn a player whose `in_match` turns false.
- `rules.match_over` → `Lobby.end_match(text)`. Free-for-all: `"<name> wins"`. Tag: `"<Red|Blue> team wins"`, from `TagHud`'s team-name constants (move them to a shared `const` in `TagMatch` so both read one place).
- Names in the kill feed and tag announcements come from `Lobby.roster[id].name` when present, else `Player <id>`.

- [ ] **Step 1: Write the failing checks** in `match_flow_check.gd`:
  - `configure` with two roster entries (sniper/grapple and bat/none): each spawns with its own weapon and abilities.
  - An entry with `in_match = false` isn't spawned. Flipping it to true (the mid-match Join) spawns it.
  - Free-for-all with `kill_target = 1`: one kill calls `Lobby.end_match("<name> wins")`.
  - Tag via `configure`: TagMatch active with `auto_restart = false`.
  - An unconfigured map still reads `--mode=tag` (the existing `tag_check` scene wiring passes).
- [ ] **Step 2:** `bash tests/tools/run_headless.sh match_flow_check`. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `match_flow_check`, `tag_check`, `combat_check`, `hud_check`, then `bash tests/tools/run_net_check.sh lan`, `combat` and `tag`. Expected: all pass.
- [ ] **Step 5:** Commit `feat: the map takes mode and per-player loadouts from the lobby`.

### Task 5: Main scene, screens and the loadout picker (ENet path)
Model: **Sonnet**. Skills: `godot-prompter:godot-ui`, `godot-prompter:scene-organization`

**Files:**
- Create via MCP:
  - `ui/main/main.tscn` + `main.gd` (`class_name Main`)
  - `ui/main/main_menu.tscn/.gd`, `ui/main/browser.tscn/.gd`, `ui/main/connecting.tscn/.gd`, `ui/main/lobby_room.tscn/.gd`, `ui/main/end_screen.tscn/.gd`
  - `ui/lobby/loadout_picker.tscn/.gd`
- Set `run/main_scene` to `res://ui/main/main.tscn` via the MCP project settings tool.
- Test: `tests/headless/main_check.gd` + `.tscn`

**Interfaces:**
- `Main`: shows one screen at a time; `func load_match() -> void` / `func free_match() -> void`. The map is instanced as a child named `Match`, freed with `remove_child` then `queue_free`.
  - `Lobby.match_started` → `load_match()`, then `configure`, then add, then `Lobby.req_map_ready` (clients).
  - On the host, `match_started` comes after everyone's ready; then the host's map is added.
  - `Lobby.match_over(text)` → EndScreen over the match (10 s countdown).
  - `Lobby.back_to_lobby` → `free_match()`, then LobbyRoom.
  - `NetSession.disconnected(reason)` / `server_disconnected` → `free_match()`, then MainMenu with the reason.
  - Mid-match join: on `NetSession.handshake` with phase IN_MATCH → `load_match()` as a spectator, then `NetSession.finish_join()`.
- Command line: `--host` / `--join=<ip>` in `Main` run the ENet path straight into the lobby (debug and the net check).
- MainMenu: Host · Browse · Quit, plus the Steam-error label; Host/Browse are disabled when Steam isn't available (Task 6 provides `SteamLobbies.available()`; until then, always disabled).
- LobbyRoom:
  - Player rows: name, `weapon · active · passive`, and Kick (host only, not on yourself).
  - HostSettings, host only: mode as two toggle buttons, kill target as a SpinBox (1..100, shown in free-for-all only), privacy as three toggle buttons.
  - LoadoutPicker.
  - Buttons: Start (host, in LOBBY), Join match (non-host while IN_MATCH and not `in_match`), Invite friends (Steam only, hidden otherwise), Leave.
  - Shown over the match for a spectator.
- `LoadoutPicker`: `signal loadout_changed(weapon: String, active: String, passive: String)`; `func select(weapon, active, passive) -> void`.
  - Three `HFlowContainer`s of toggle `Button`s, one `ButtonGroup` each, every option visible.
  - Labels are display names: `Weapons.display_name`, and the ability resource's name field if it has one, else the file name capitalized. `None` for `""`.
- EndScreen: the winner text, plus `Back to lobby in N`.

- [ ] **Step 1: Write the failing checks** in `main_check.gd` (single process, offline host):
  - `Main` starts on MainMenu.
  - `Lobby.host_init` → LobbyRoom with one row.
  - LoadoutPicker lists 5 weapons, 10 actives (9 + None) and 13 passives (12 + None), all visible. Clicking `sniper` emits `loadout_changed("sniper", …)` and the roster updates.
  - Start → `Match` exists with a spawned player.
  - `Lobby.end_match("X wins")` → EndScreen showing `X wins`.
  - After `end_seconds` → `Match` gone, LobbyRoom shown.
  - A second Start works (`Match` reusable, Review Focus 3).
  - `NetSession.disconnected("Kicked by the host")` → MainMenu showing it.
- [ ] **Step 2:** `bash tests/tools/run_headless.sh main_check`. Expected: FAIL.
- [ ] **Step 3:** Implement the scenes (via MCP), scripts and main-scene setting.
- [ ] **Step 4:** Run `main_check`, `lobby_check`, `match_flow_check`, and the editor suite. Expected: all pass.
- [ ] **Step 5:** Commit `feat: main scene, lobby screens and the loadout picker`.

### Task 6: Steam lobbies and the Steam peer
Model: **Opus** (Steam API, can't be headless-tested). Skills: `godot-prompter:multiplayer-basics`

**Files:**
- Create: `net/steam_lobbies.gd` (`class_name SteamLobbies extends RefCounted`), ported in pieces from TagRush `net.gd`.
- Modify: `net/net_session.gd` (Steam host/join path), `ui/main/main_menu.gd`, `browser.gd`, `lobby_room.gd` (Steam buttons).
- Test: `tests/headless/steam_lobbies_check.gd` + `.tscn`, for the parts that don't need Steam running: sanitizing, lobby-data parsing, privacy mapping, `+connect_lobby` argument parsing, and `available()` false with a clear error when Steam isn't running.

**Interfaces:**
- `const APP_ID: int = 480`; `const LOBBY_GAME: String = "creation"`
- `func init() -> bool` (`Steam.steamInitEx(APP_ID, true)`), `available() -> bool`, `error() -> String`
- `func persona_name() -> String` (sanitized); `func name_of(steam_id: int) -> String`
- `func create(privacy: int, max_players: int = 10) -> void`
  - Lobby data: `game`, `version`, `name`, `mode`, `status`.
- `func set_privacy(p)`, `set_lobby_data(key, value)`
- `func list() -> void`, then `signal listed(lobbies: Array[Dictionary])` with each entry `{id, name, version, mode, status, players, max}`. Filtered by `game == LOBBY_GAME`, worldwide, 50 results. Lobby data is sanitized: it's untrusted.
- `func join(lobby_id: int) -> void`, then `signal joined(lobby_id: int, owner: int)` or `signal failed(reason: String)`
- `func leave() -> void`, `func invite_overlay() -> void` (`Steam.activateGameOverlayInviteDialog`)
- `signal join_requested(lobby_id: int)` (Steam "Join Game" while running); `static func launch_lobby(args: PackedStringArray) -> int` (`+connect_lobby <id>`)
- `NetSession`:
  - `host_steam()`: `create`, then on `lobby_created` `SteamMultiplayerPeer.create_host(0)`.
  - `join_steam(lobby_id)`: `join`, then `create_client(owner, 0)`.
  - The handshake from Task 1 runs unchanged. The host overrides the joiner's name with `name_of(peer.get_steam_id_for_peer_id(id))`.
  - `Steam.run_callbacks()` each frame while available.
  - `leave()` leaves the Steam lobby and closes the peer.
- `Lobby` mirrors `mode` and `status` (`In lobby` / `In match`) into the Steam lobby data, and privacy into `setLobbyType`.

- [ ] **Step 1: Write the failing checks** in `steam_lobbies_check.gd` (the pure helpers only):
  - Sanitize trims, strips control characters and caps at 24 chars.
  - Parsing a fake lobby-data dict drops wrong-`game` entries and sanitizes fields.
  - Privacy 0/1/2 maps to Steam's public/friends/private constants.
  - `launch_lobby(["+connect_lobby", "123"]) == 123`; with no such argument, 0.
  - With Steam not running (headless), `init()` returns false and `error()` is the Global Constraints message.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3:** Implement `SteamLobbies`, the `NetSession` Steam path, and the Steam buttons (Host, Browse, Invite, privacy → `setLobbyType`).
- [ ] **Step 4:** Run `steam_lobbies_check`, `main_check`, `net_session_check`. Expected: pass. Then launch the game normally (Steam running): the menu's Host creates a lobby, and the lobby's Invite opens Steam's overlay. Report what was seen; the real two-account test is Task 8.
- [ ] **Step 5:** Commit `feat: Steam lobbies, browser, invites and the Steam peer`.

### Task 7: The `lobby` network check (two instances, ENet, through Main)
Model: **Opus**. Skills: `godot-prompter:multiplayer-sync`, `godot-prompter:godot-testing`

**Files:**
- Create: `tests/headless/lobby_net_check.gd` + `.tscn` (drives `Main` with scripted clicks, as `net_check.gd` drives inputs).
- Modify: `tests/tools/run_net_check.sh` (mode `lobby`), and `compare_net.py` if it's used.

Scenario (host and joiner; `end_seconds` and kill target set small by the check):
1. Joiner joins the lobby: both rosters show 2 names.
2. Joiner picks `sniper` / `grapple`.
3. Host Starts. Both load `Match` and both players spawn; the joiner's player has the sniper.
4. Free-for-all to kill target 1. The host's bot is killed by a scripted joiner shot, or the check calls the host's `Lobby.end_match` if a scripted kill is flaky (say which). Both see the end screen, then both are back in the lobby with no `Match`.
5. Host switches to tag and Starts again; both spawn on opposite teams.
6. A second joiner instance joins mid-match: it loads the map before `peer_connected` on the host, presses Join, and spawns on the smaller team.
7. The host quits: both joiners land on the menu with `Lost connection to the host`.
- Both logs must have **no** "Node not found" or "Failed to find spawner" errors (Review Focus 1).

- [ ] **Step 1:** Write the check and the runner mode.
- [ ] **Step 2:** Run it against the code before any fix it needs. Expected: PASS if Tasks 1-5 are right. Otherwise fix test-first in the owning file.
- [ ] **Step 3:** Run `bash tests/tools/run_net_check.sh lobby` 3 times. Expected: 3/3 pass. Then `lan`, `combat`, `tag`. Expected: pass.
- [ ] **Step 4:** Commit `test: lobby flow net check`.

### Task 8: Feel check (local and over Steam with a friend)
Skills: `godot-prompter:godot-debugging`

**Files:** Modify `docs/notes/2026-combat-feel-check.md` (a Steam section: how to test, and the results).

- [ ] **Step 1:** Run every headless check (the 18 existing plus `lobby_check`, `match_flow_check`, `main_check`, `steam_lobbies_check`), the editor suite, and the net checks `lan`, `lag`, `combat`, `combat-lag`, `tag`, `lobby`. Record the results.
- [ ] **Step 2: Local playtest (ENet, two windows):** `--host` and `--join=127.0.0.1` through Main. Try: loadout picking, Start, free-for-all to 20, end screen, back to lobby, a tag match, a mid-match join, Kick.
- [ ] **Step 3: Steam playtest with the user's friend:**
  - Host via Steam, then invite; the friend joins by invite and from the browser.
  - Play a free-for-all and a tag match.
  - Record ping, hit feel (lag compensation), any rubber-banding, and whether the joiner's first-second pop shows up.
- [ ] **Step 4:** Fix what the playtests find, test-first. Recheck the ENet-throttle concern for Steam (`docs/notes/netfox-api.md`): record whether unreliable inputs or states drop after a Steam join.
- [ ] **Step 5:** Commit the notes `docs: Steam networking feel check`.
