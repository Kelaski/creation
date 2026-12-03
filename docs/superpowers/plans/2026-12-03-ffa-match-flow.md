# Free-for-all Match Flow Implementation Plan

> Executed inline (no subagents). Steps use checkbox (`- [ ]`) syntax.

**Goal:** free-for-all ends at the kill target or the time limit (overtime on a tied lead), starts with a 3 s frozen countdown, and shows a CS2-style top bar of player tiles, a hold-Tab scoreboard (both modes), and the final scoreboard on the end screen.

**Spec:** `docs/decisions/2026-12-03-ffa-match-flow.md` (builds on the "Free-for-all end" row of `2026-11-12-steam-networking.md`).

**Architecture (approach A, approved 2026-12-03):** two host-run nodes in the map scene, built like `TagMatch`: host-owned state, one reliable full-state event when it changes, the same snapshot sent to a joiner before their player spawns, and the rules in a pure class that headless checks can test.
- `FfaMatch` (`modes/ffa/ffa_match.gd`) + pure `FfaRound` (`modes/ffa/ffa_round.gd`): phases COUNTDOWN → LIVE → OVERTIME → OVER, the end tick, deciding the winner. Free-for-all only.
- `MatchScores` (`combat/match_scores.gd`): kills, deaths and ping per peer. Both modes.
- `Avatars` (`net/avatars.gd`): Steam id → `Texture2D` cache, with a coloured-initial fallback.
- HUD: `FfaBar` + `PlayerTile.tscn` (top centre) and `Scoreboard` (hold Tab; the end screen reuses it).

Rejected: B (everything in `FfaRules`/`combat.gd`: `RefCounted` has no RPCs or tick, and `combat.gd` is already 845 lines) and C (each game counting kills from the kill feed: joiners miss history, nobody knows the other players' ping).

**Tech stack:** Godot 4.7.2, netfox (ticks, `NetworkTime`), GodotSteam, strict-typed GDScript.

## Global Constraints
- Strict static typing; `@export` for tuned values; signals connected in code.
- Build scenes through the godot-ai MCP and save them. Check the editor log after every `.gd` edit. Run `filesystem_manage op=scan` after adding a `class_name`.
- Never edit `project.godot`. Never kill Godot processes.
- **Hands off (uncommitted user files):** `addons/godot_ai/*`, `export_presets.cfg`, `project.godot`, `weapons/shotgun.tres`, `lobby_net_check.log`, `HANDOFF.md`.
- **Render-only stays out of rollback:** scores, clock and HUD are reliable events, not rollback state. The freeze reuses `Player.frozen_from_tick`/`frozen_until_tick`, as tag does.
- **Checks:** `tests/tools/run_headless.sh <name>` for the checks a task touches. Net checks only through `tests/tools/run_net_check.sh`. Nothing left running.
- **TDD:** write the failing check case first (`superpowers:test-driven-development`).
- **Commits:** on `feature/ffa-match-flow`, conventional messages ending in `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. No push without the user's word.

## Review Focus
1. **Tick order:** `FfaMatch` must tick after `Combat` (a kill on the clock's last tick counts), like `TagMatch`.
2. **Joiners:** a mid-match joiner gets both nodes' state before their player spawns, and starts at 0 kills.
3. **Countdown:** no damage and no movement while frozen; looking is allowed. A player spawned during the countdown is frozen too.
4. **Overtime:** only a kill by one of the tied leaders ends it. A self-kill never does.
5. **Headless safety:** `Avatars` does nothing without Steam (ENet tests, the server process).

---

### Task F1: Lobby settings and Steam ids
Skills: `godot-prompter:multiplayer-basics`, `godot-prompter:godot-ui`.

- [ ] Write a failing `lobby_check` case: `time_limit` defaults to 10, `set_time_limit` clamps to 1–30 and accepts 0 (no limit), only the owner can change it, and a roster entry keeps a sanitized integer `steam_id`.
- [ ] `net/lobby.gd`: add `TIME_LIMIT_MIN = 1`, `TIME_LIMIT_MAX = 30`, the `"time_limit": 10` setting, and `set_time_limit(n)` through `_to_owner_request` like `set_kill_target`. Each game puts its own `Steam.getSteamID()` (0 without Steam) into its roster entry, and the host validates it as an int.
- [ ] `ui/main/lobby_room.tscn/.gd` (MCP): a time-limit SpinBox (minutes) and a "No limit" CheckBox next to the kill target, both owner-only. Hide both when the mode is tag.
- [ ] `ui/main/browser.gd`: no change, unless the lobby data shown there needs the limit.
- [ ] Run `lobby_check`, then commit `feat(lobby): free-for-all time limit and players' Steam ids`.

### Task F2: FfaRound (pure rules)
Skills: `godot-prompter:state-machine`, `godot-prompter:godot-testing`.

- [ ] Write a failing `ffa_check` (new `tests/headless/ffa_check.tscn/.gd`) covering:
  - `begin(start_tick)` → COUNTDOWN until `start_tick + countdown_ticks`, then LIVE;
  - with a limit, LIVE ends at `live_from + limit_ticks`;
  - at that tick, a single leader → OVER with that winner, and a tied lead (including 0–0 with 2+ players) → OVERTIME with the tied ids;
  - OVERTIME: a kill by a tied leader → OVER with that winner; a kill by anyone else, or a self-kill, does nothing;
  - the kill target reached during LIVE → OVER at once;
  - no limit (0): there is no clock, and only the target ends the match;
  - `to_dict`/`apply_dict` round-trip.
- [ ] `modes/ffa/ffa_round.gd` (`class_name FfaRound extends RefCounted`): an enum `Phase`, ticks stored as end ticks (`freeze_from_tick`, `freeze_until_tick`, `end_tick`), `leaders`, `winner`, `advance(tick, kills)`, `on_kill(killer, victim, kills) -> bool` (true when the match is won), and `to_dict`/`apply_dict`. `countdown_time = 3.0` s.
- [ ] Run `ffa_check`, then commit `feat(ffa): round rules with time limit and overtime`.

### Task F3: MatchScores (kills, deaths, ping)
Skills: `godot-prompter:multiplayer-sync`, `godot-prompter:godot-testing`.

- [ ] Write a failing `ffa_check` case (driving the node with a fake tick): a kill gives the killer +1 kill and the victim +1 death; a self-kill adds a death only; a ping report updates that peer; a peer who leaves drops off; `rows()` sorts by kills, then fewer deaths; a snapshot rebuilds the same rows.
- [ ] `combat/match_scores.gd` (`class_name MatchScores extends Node`), placed after `Combat` in `maps/net_test_map.tscn` (MCP):
  - the host connects to `combat.kill_feed`;
  - state `{peer: [kills, deaths, ping_ms]}`, sent by `_ev_state` (reliable, call_local) when it changes, and by `send_snapshot_to(id)`;
  - `req_ping(ms)` (any_peer, unreliable), sent by each game every 2 s from `NetworkTime.remote_rtt`, applied on the host only for the sender;
  - `rows(team_of: Callable) -> Array[Dictionary]` gives `{id, name, kills, deaths, ping, team}`;
  - `signal changed`.
- [ ] `combat/ffa_rules.gd`: keep `kill_target` and `kills` for the flag path, but read the counts from `MatchScores` when a scores node is set, so kills aren't counted twice.
- [ ] `maps/net_test_map.gd`: `_join` calls `_scores.send_snapshot_to(id)` next to the tag snapshot.
- [ ] Run `ffa_check` and `combat_check`, then commit `feat(match): host-kept kills, deaths and ping for every mode`.

### Task F4: FfaMatch node (countdown, clock, overtime)
Skills: `godot-prompter:multiplayer-sync`, `godot-prompter:state-machine`.

- [ ] Write a failing `match_flow_check` case: a configured free-for-all with `time_limit` set has its players frozen for 3 s, deals no damage while frozen (`combat_live()` is false), and ends with `match_over(winner)` when the clock runs out. Add a test-only `limit_ticks` override so the check doesn't wait minutes.
- [ ] `modes/ffa/ffa_match.gd` (`class_name FfaMatch extends Node`), in the map scene after `Combat` (with the same `push_error` order guard as `TagMatch`):
  - host `start()` (after the arena's collision is ready, like `_start_tag`);
  - `host_tick` on `NetworkTime.after_tick`;
  - `_ev_state` with the full `FfaRound` dict, plus `send_snapshot_to(id)`;
  - `_freeze(p)` on `combat.registered` and on each state event.
- [ ] `combat/ffa_rules.gd`: `combat_live()` returns false outside LIVE/OVERTIME, and `on_kill` forwards to `FfaMatch` when there is one.
- [ ] `maps/net_test_map.gd`: `configure()` passes `time_limit` and `kill_target` to `FfaMatch`. `_host_configured` starts it in free-for-all. `_join` sends its snapshot. Only the configured path uses it; the flag path is unchanged.
- [ ] Run `match_flow_check`, `ffa_check` and `tag_check` (the tag path must be unchanged), then commit `feat(ffa): frozen start countdown, time limit and overtime`.

### Task F5: Avatars
Skills: `godot-prompter:web-services` (async callbacks), `godot-prompter:godot-ui`.

- [ ] Check the real API first: list `Steam`'s `avatar_loaded` signal arguments and `getPlayerAvatar`'s parameters from ClassDB in a headless run of our GodotSteam build. Don't rely on docs alone.
- [ ] `net/avatars.gd` (`class_name Avatars extends RefCounted`, one instance owned by `PlayerHud`):
  - `texture_for(steam_id) -> Texture2D` returns null until loaded, then calls `getPlayerAvatar` once;
  - `avatar_loaded` builds an `ImageTexture` from the RGBA data and emits `loaded(steam_id)`;
  - no Steam (`SteamLobbies.available()` false) → never loaded.
  - `static fallback_color(id) -> Color` returns a fixed colour per peer id.
- [ ] Commit `feat(ui): Steam avatar cache`.

### Task F6: Top bar (FfaBar and PlayerTile)
Skills: `godot-prompter:hud-system`, `godot-prompter:godot-ui`.

- [ ] Write a failing `hud_check` case: with three scores the bar shows three tiles in kill order, your own tile is underlined, a dead player's tile is dimmed, the clock reads `m:ss` (and is hidden with no limit), and "First to 20" is shown. It is hidden in tag mode.
- [ ] `ui/hud/player_tile.tscn/.gd` (MCP): a fixed-size `PanelContainer`, an avatar `TextureRect` (with a `ColorRect` + initial `Label` fallback), a kills `Label`, an underline `ColorRect`, and `set_dead(bool)` through `modulate`.
- [ ] `ui/hud/ffa_bar.gd` + nodes in `ui/player_hud.tscn` (MCP), anchored top centre: `Clock`, `Target`, and `Tiles` (an `HBoxContainer`). It rebuilds the tiles on `MatchScores.changed`, refreshes the clock in `_process` from `FfaRound.end_tick` and `NetworkTime.tick`, and reads dead or alive from `combat.is_alive`. It shows COUNTDOWN's seconds and "Overtime".
- [ ] `ui/player_hud.gd`: `bind` passes `FfaMatch`, `MatchScores` and `Avatars`, and shows `FfaBar` or `TagHud` by mode.
- [ ] Run `hud_check`, then commit `feat(hud): free-for-all top bar of player tiles`.

### Task F7: Scoreboard (hold Tab) and the end screen
Skills: `godot-prompter:godot-ui`, `godot-prompter:input-handling`, `godot-prompter:hud-system`.

- [ ] Write failing `hud_check` and `main_check` cases: holding `scoreboard` shows it; free-for-all rows are sorted by kills and then fewer deaths; tag rows are grouped under Red and Blue with each team's round score; the end screen shows the winner text and the final rows it was given.
- [ ] `player/player_input.gd`: add the runtime action `scoreboard` on `KEY_TAB`, like `loadout` and `self_kill`. Check first that Tab isn't already bound.
- [ ] `ui/hud/scoreboard.gd` (`class_name Scoreboard extends Control`), built in code like `LoadoutScreen`: `show_rows(rows, teams)` with columns Name, Kills, Deaths and Ping; your own row is highlighted. It doesn't capture the mouse.
- [ ] `net/lobby.gd`: `end_match(text, rows := [])` sends the rows with the result. `ui/main/end_screen.gd/.tscn`: `show_result(text, seconds, rows)` adds a `Scoreboard` under the text.
- [ ] `maps/net_test_map.gd` `_on_match_over`: pass `_scores.rows(...)`.
- [ ] Run `hud_check`, `main_check` and `lobby_check`, then commit `feat(ui): hold-Tab scoreboard and final scores on the end screen`.

### Task F8: Network check and wrap-up
Skills: `godot-prompter:multiplayer-sync`, `superpowers:verification-before-completion`.

- [ ] Extend `tests/headless/lobby_net_check.gd` (run only through `tests/tools/run_net_check.sh lobby`):
  - the free-for-all part checks every game sees the countdown freeze;
  - a kill shows up in every game's `MatchScores`;
  - the mid-match joiner gets the current scores and starts at 0;
  - the end screen carries the final rows.
- [ ] Run `run_net_check.sh lobby` once, and `server` (the separate server-process path).
- [ ] Ask the user to playtest: the countdown, the bar with 2+ players, Tab, and a short time limit running out (1 min).
- [ ] Update `docs/decisions/2026-12-03-ffa-match-flow.md` if anything changed while building. Commit, then hand the merge choice to the user (`superpowers:finishing-a-development-branch`).

## Open questions for build time (facts, not decisions)
- The exact signal and argument list of GodotSteam's avatar API in our build (F5 checks it).
- Whether the separate server process has Steam initialized. If it doesn't, the Steam ids come from each game's own roster entry, which is why F1 puts them there.
