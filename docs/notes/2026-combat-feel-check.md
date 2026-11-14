# Combat feel check: new project vs TagRush

Play both side by side and note anything that feels different. Only differences caused by the port
(a wrong number or a wrong step order) get fixed; tuning changes are your call and go in the decision
record (`docs/decisions/2026-11-11-combat.md`).

**How to run**
- New project, host: `Godot --path ~/Documents/creation res://maps/net_test.tscn -- --host --weapon=ar --active=grapple --passive=juggernaut`
- New project, second player: `Godot --path ~/Documents/creation res://maps/net_test.tscn -- --join=127.0.0.1`
- Add `--teams=2` after `--host` to put players on teams 0 and 1 by join order (teammates take no damage;
  blasts still push them). Without it everyone is on their own team (free-for-all).
- TagRush, local match: `Godot --path ~/Documents/TagRush -- --host --port=27305 --autostart=1 --size=small`

Click in a window to capture the mouse; Esc releases it. The test map is the same arena as the movement check.

**Choosing options** (the host's choice applies to everyone):
- `--weapon=<id>`: `ar`, `shotgun`, `sniper`, `gl` (grenade launcher) or `bat`. The weapon also sets max health.
- `--active=<name>`: files in `abilities/active/` (bubble, grapple, hider, interlink, magnet, phantom,
  rocket_jump, uav, warp); `none` leaves it empty. Active is on E.
- `--passive=<name>`: files in `abilities/passive/` (aerodynamic, blastshield, cooldownkill, double_jump,
  juggernaut, killstreak, moonwalker, reloader, sharpshooter, trackstar, unstoppable, wallhugger); `none` leaves it empty.
- Editor: open `maps/net_test.tscn`, select the root `NetTest` node, set **Test Weapon**, **Test Active** and
  **Test Passive** in the Inspector, then F6. (`--teams=2` is command line only.)

Left out, the flags default to: weapon `ar`, active `warp`, no passive, free-for-all.

**Known differences, already decided**
- Placeholder models and synth sounds (TagRush's `Sfx` code, copied); real ones come later.
- No tag mode yet: free-for-all rules (a kill just kills). Tag mode is its own pass.
- Lag compensation rewinds at most 200 ms, measured from the shot's own tick. Shooters whose view is staler lead their shots.
- ENet throttle is off.
- The AR fires at TagRush's real rate (one shot every 7 ticks, about 8.6/s), not its nominal 9.5/s.
- Grapple is held (letting go ends it), not TagRush's press-once.
- No Killstreak HUD status and no Interlink link lines yet.
- A self-push from your own grenade may show a small correction on a client.

**Known open issues to watch for**
- A joiner's first second under bad network can pop (clock sync).
- Occasional 1-tick ammo mismatch at a magazine end under lag.

## Weapons, health, feedback

| Item | Same as TagRush? | Notes |
|---|---|---|
| AR: fire rate, damage numbers, spread, ADS, reload, recoil | | |
| Shotgun: pellet spread, damage at range, re-chamber, reload, recoil | | |
| Sniper: ADS, damage (head/body), re-chamber, reload, recoil | | |
| Grenade launcher: fire rate, arc, fuse, blast damage and falloff, reload | | |
| Grenade blast push, and a grenade jump | | |
| Bat: swing, damage, momentum on hit, speed bonus | | |
| Bat: thrown gun | | |
| Health: max per weapon, regen delay and rate | | |
| Kill heal | | |
| Death and respawn time | | |
| Spawn protection (3 s; ends on moving, looking, jumping, firing, Grapple, Warp, Magnet pull) | | |
| Hit marker | | |
| Damage numbers | | |
| Kill feed | | |
| Damage direction indicator | | |

## Abilities with combat effects

The movement-only abilities (warp, rocket_jump, aerodynamic, double_jump, moonwalker, unstoppable, wallhugger, and grapple's swing) were checked in the movement feel check (`docs/notes/2026-movement-feel-check.md`); only their combat interactions are listed here.

| Ability | Same as TagRush? | Notes |
|---|---|---|
| Juggernaut | | |
| Blast Shield | | |
| Sharpshooter | | |
| Bubble | | |
| Reloader | | |
| Cooldown Kill | | |
| Killstreak | | |
| Trackstar (reload) | | |
| Hider | | |
| UAV | | |
| Interlink | | |
| Grapple yank (and it ends the victim's slide) | | |
| Magnet against a Bubble (refused) | | |
| Phantom stuck damage | | |

## Joined player

| Item | Same as TagRush? | Notes |
|---|---|---|
| Playing as the joined (second) player at normal ping | | |

## Automated results (2026-11-12)

| Suite | Result |
|---|---|
| Editor suite (capsule_ray, move_math, weapons) | 26 passed, 0 failed |
| Headless checks (16: ability, air_turn_probe, camera_follow_probe, combat, effects, grenade, hud, lagcomp, life, movement, net_session, netfox_smoke, player_events, player_input, visibility, weapon) | all PASS |
| Net check `lan` | PASS (1 run) |
| Net check `lag` | 1 PASS, 1 FAIL: largest correction 10.0 m (limit 0.25); everything else passed in that run |
| Net check `combat` | PASS (1 run) |
| Net check `combat-lag` | 1 PASS, 1 FAIL: view_tick sanity, worst 57 ticks behind (limit 24), at ticks 290-293 (the joiner's first seconds) |

Both failures are intermittent (the other run of each mode passed, same code). The `combat-lag` one was at ticks 290-293, the joiner's
first seconds under 150 ms and 5% loss (the known clock-sync issue). For the `lag` one the location was not recorded (the logs were
overwritten by the next run); not investigated. Nothing was changed to chase them. `tests/headless/net_check.tscn` is the net harness, not a standalone check; it is run only through
`run_net_check.sh`.

## Result
(Yours to fill in after the playtest.)

# Tag mode feel check (2026-11-12)

Launch (host, then joiner):
- Host: `--path ~/Documents/creation res://maps/net_test.tscn -- --host --mode=tag --weapon=ar`
- Joiner: `--path ~/Documents/creation res://maps/net_test.tscn -- --join=127.0.0.1` (the joiner gets tag mode from the host)

What to try: countdown freeze (look, no move or fire), first pickup starts 2:00, runner death drops the tag, team +15 s / enemy +10 s,
runner kill −5 s, overtime with the tag on the ground, round win → 6 s → next round, three wins → match reset, Hider fades the worn tag,
mid-round join.

## Automated results (feature/tag-mode, 7d9a64e)
| Check | Result |
|---|---|
| Headless (18: the 16 above plus tag_spawns_check, tag_check) | all PASS |
| Editor suite (adds tag_round) | 40 passed, 0 failed (on 48e3011) |
| Net checks `lan`, `combat`, `tag` | PASS (`tag` passed 7/7 and 3/3 runs during development) |
| Net checks `lag`, `combat-lag`, `dead-join` | PASS (one run each, on 33ac43e) |

## Result
User playtest 2026-11-12: feels good. No issues reported.

# Set maps feel check (2026-11-13)

Launch: run the game (`ui/main/main.tscn`), Host, pick Small / Medium / Large in the lobby room's map row, Start. A second
game Joins from the menu. Free-for-all and tag both play on the picked arena; the flag path (`maps/net_test.tscn` with
`--host` / `--join`) still plays `TestArena`.

What to try: each size in free-for-all (first spawns: no one inside cover, the two of you out of each other's sight) and tag
(zones far enough apart, tag spots reachable, respawns out of sight), pickups at the small arena's tighter scale, a mid-match Join.

## Automated results (feature/set-maps, 039bcaa)
| Check | Result |
|---|---|
| Headless (24: the 18 above plus lobby, main, match_flow, steam_lobbies, arena_contract, join_baseline) | all PASS (match_flow_check RED before the fix below) |
| Editor suite | 40 passed, 0 failed |
| Net check `lobby` (three games through Main, a free-for-all then a tag match) | PASS on the final code: small 3/3, medium 2/2, large 2/2 (before the fix: small PASS, medium FAIL) |
| Net checks `lan`, `combat` | PASS 2/2 each |
| Net check `tag` | PASS 3/3 (flag path: still `TestArena`) |

Which sizes had real network play: all three, through `run_net_check.sh lobby <size>` (new optional argument; the host
clicks that size in the room). Each run plays a free-for-all and a tag match on that arena over ENet, with a mid-match join,
and every game checks it loaded that arena. `lan`, `combat` and `tag` use the unconfigured flag path, so they cover
`TestArena` only (unchanged by this plan).

## Fix found by the full-stack run
A configured free-for-all still spawned players at `TestArena`'s fixed spots (`HOST_SPAWN` 5.4, 0.05, -1 and
`PLAYER_SPAWN` 5.4, 0.05, 5). On medium the host started inside CoverA, on large the first joiner inside CoverB, and every
joiner shared one spot. Over ENet on medium the joiner's sniper never got a shot (lobby check FAIL at step 4). Now a
configured match with no rules-picked spot uses `Combat.find_spawn` (the arena's Spawns marker farthest from everyone, as a
respawn); test first in `match_flow_check` (RED: both players at the fixed spots on all three sizes; GREEN after). Commit
570e0e4. The lobby net check's scripted shooter then had cover between it and the host on small and medium, so it now walks
at the host on a diagonal until a ray to the target is clear, then fires (039bcaa).

No flakes in these runs. Known older intermittents (`lag`, `combat-lag`, see above) were not run; this plan doesn't touch
their path.

## Result
(Yours to fill in after the playtest.)
