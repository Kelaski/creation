# Lobby stutter, launcher stats, Linux, settings number boxes — decisions

User, 2026-12-02: "When my friend joins my lobby the game gets a lot of stutters and lags, go through
all the netcode and make sure it works, and see what could be affecting it. Make GL in new client same
as old GL (4 ammo, fires at 1.67 RPM). Make sure the game is fully compatible with linux. Add manual
inputs to menu sliders so a player can set their sensitivity manually without the slider. Make the
FPS limiter a slider."

## Lobby stutter: what was found (measured)

`tests/headless/net_check.gd` now writes a `FRM` line every frame (netfox's cost by stage, the other
player's drawn position) and `tests/tools/net_smooth.py` reports it. Numbers are from
`run_net_check.sh combat-lag` (150 ms round trip, 5% loss each way, two players), on this machine
with both games and the proxy running at once. `run_net_check.sh crowd [N]` / `crowd-lag [N]` runs N
joiners against one host (report only; four games on one PC inflate the medians).

| Cause | Evidence (before) | Fix | After |
|---|---|---|---|
| **netfox bookkeeping per state property.** Each player had ~110 rollback fields; netfox records, compares, encodes and applies each one in GDScript on every rollback tick, and a joiner at 150 ms resimulates ~6 ticks a frame | netfox per ticking frame: host median 10.9 ms, p99 16.1 ms; joiner 11.2 / 15.4 ms. Per rollback tick: record 1.0 ms (host), prepare 0.35 ms, the game's own simulation only 0.04-0.08 ms | `net/packed_state.gd`: each component (Motor, AbilitySlots, PlayerWeapon, Life) sends its STATE_PROPS as one `net_state` value: a bitmask of non-zero fields, then those fields (floats as 32 bits). Tests still snapshot field by field | host 3.6 / 5.2 ms, joiner 4.2 / 5.9 ms; 0 prediction corrections in every net mode; upload 28% lower (1.19 MB vs 1.66 MB per combat run) |
| **Other players drawn at the newest state.** A lost or late host state held the other player still for a tick, then jumped it | joiner: other player stalls on 9-15% of moving frames, jumps on 11-22% (LAN: 0.1-0.2%) | `player/remote_view.gd`: on a joiner, every other player is drawn 2 ticks behind the newest host state, blending over gaps (render-only, outside rollback). PlayerInput sends that tick as `view_tick`, so lag compensation tests what was on screen | stalls 1.5%, jumps 2.3%; LAN combat still 100% hits, view lag ≤ 3 ticks; lag combat 98.9% (floor 90%) |
| Steam's Nagle delay | Steam holds small messages up to 5 ms to batch them; netfox sends inputs and states every tick | `SteamMultiplayerPeer.no_nagle = true` on host and joiner (`NetSession.STEAM_NO_NAGLE`) | not measurable headless (Steam can't run in the harness) |
| **3+ players: old states re-sent, joiners dragged back** (user, 2026-12-02: "a lobby of more than 2 people starts to lag a lot"). netfox only skips sending a player it did not re-simulate when the property's node has `_rollback_tick`; the packed state sat on Motor, AbilitySlots... (no `_rollback_tick`), so whenever one joiner's late input made the host replay, it re-sent every other player's old states for every replayed tick, to every peer. A joiner takes the tick of the state it just got as its newest (`_latest_state_tick = tick`), so it replayed from there: deeper replays, slower frames, later inputs, until the host rejected them (older than 64 ticks) | `run_net_check.sh crowd-lag 3` (4 players, 150 ms, 5% loss): joiners replayed up to 64 ticks a frame, netfox p99 70-76 ms a frame; the host logged 3,641 rejected inputs and froze 1-3 s every ~2.5 s | the four packed values are properties of `Player` (`motor_state`, `slots_state`, `weapon_state`, `life_state`). Also makes Magnet's `NetworkRollback.mutate(mate)` cover the whole state, not only the transform | joiners' worst replay 15-27 ticks, p99 13-16 ms, no rejected inputs, no freezes |
| A shot just after a player left | `LagCompensation.ray_players` read the departed (freed) player into a typed variable: a script error that dropped the shot | read it untyped and skip it (`lagcomp_check`) | — |
| Per-shot allocations | `combat/effects.gd` made a new mesh and material for every flash, tracer and spark; the local flash added one `ViewModel.view_material` cache entry per shot, forever | shared meshes and materials (`Effects._shared`) | effects_check passes |

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Other players' draw delay | **2 ticks (33 ms) on joiners only** (`RemoteView.BUFFER_TICKS`) | Rides out one lost state; the host's lag compensation records what the host showed each tick, so a host-side buffer would break hit matching | a friend still sees hitching: raise it; or the host's lag compensation is reworked |
| State encoding | **Zero-skipping bitmask, 32-bit floats** | Plain arrays were fastest (3.0 ms) but tripled upload (5.3 MB per run), which would not scale to 10 players | upload becomes the limit |

## Other items

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Grenade launcher | **4 rounds, 1.67 shots per second** (one every 0.6 s), `weapons/grenade_launcher.tres`. "1.67 RPM" is TagRush's `rps = 1.67` | TagRush 0.29.0 (73115f3) retuned it from 6 rounds at 0.5/s; the port had taken the older numbers | — |
| Launcher drum | **Keeps its 6 chambers** (the model is unchanged) | Task: leave the model unless asked | the user asks |
| Linux | No game code assumes Windows: every `res://` path matches the case on disk, GodotSteam has its Linux `.so` files in the `.gdextension`, Steam init passes the app id, files are LF (`.gitattributes`). The check runners fall back to `godot4`/`godot` and `python3` | Audit | — |
| Linux export preset | **Already in the user's uncommitted `export_presets.cfg`** (preset 1, `../../Downloads/creation.linux.zip`, PCK embedded). Left uncommitted with the user's Windows changes | Task: leave the user's local preset changes alone | the user commits presets |
| Slider number boxes | **Every settings slider has a number box** (SpinBox) beside it, in step with the slider both ways and clamped to its range; volumes and render scale in percent, aim sensitivity with an `x`. Mouse sensitivity steps by 0.001 | User | — |
| Frame-rate cap | **A slider from 0 to 360 with its own box**; 0 is no cap, 1-29 snap up to 30 (`GameSettings.FPS_MIN/FPS_MAX`). Replaces the fixed list (No cap, 60, 120, 144, 165, 240) of `2026-12-02-settings-pause.md` | User | — |

## Open / deferred
- ~~The host still draws joiners at their newest simulated state, so a joiner's lost input packet shows as
  a one-tick hitch on the host (stalls ~10% at 5% loss).~~ Done 2026-12-02: `2026-12-02-tickrate-128.md`
  (the host draws joiners through RemoteView; stalls 0%). That file also replaces the tick counts above.
- netfox prints `Cannot call method 'get_peers' on a null value` (`peer-visibility-filter.gd:89`) as the
  host shuts down after a peer leaves: an addon bug at teardown, harmless.
- Steam itself (relay, `no_nagle`) can only be checked in a real two-PC test.
