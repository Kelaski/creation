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

# City buildings feel check (2026-11-14)

Launch: as for the set maps check (`ui/main/main.tscn`, Host, pick Small / Medium / Large, Start; a second game Joins).
Each arena now has buildings with doors, interior ramps and open roofs, a park, and one TagSpots marker on the anchor
building's roof (School on small, Mall on medium and large).

What to try: walk in through each door and up every flight; a tag round on the rooftop marker (climb, pick up, die on the
roof, respawn, climb back); running up the top flight at full speed (see the open item below); rooftop launches with
grapple / rocket jump / warp against the sky barrier.

## Automated results (feature/set-maps, 89b6a0e; re-run in full after the fixes below, 12d7560 and the final review)
| Check | Result |
|---|---|
| Headless (24, as above) | all PASS (arena_contract_check RED before the fix below) |
| Editor suite | 40 passed, 0 failed |
| Net check `lobby` (three games through Main: free-for-all, tag match, mid-match join) | PASS: small 4/4 (2 before the fix, 2 after), medium 2/2, large 2/2 |
| Net checks `lan`, `combat` | PASS 1/1 each |
| Net check `tag` | PASS 2/2 (flag path: still `TestArena`; it takes no map size) |
| Rooftop round over ENet (scratch probe, host + joiner through Main) | PASS on all three sizes |
| Real Player / Motor walk (scratch probe, offline) | every door, every flight of every building, and door to rooftop marker: PASS |

How the sizes got real network play: `run_net_check.sh lobby <size>` (the existing argument) plays a free-for-all and a tag
match on that arena over ENet. That check doesn't climb or pick up, so a scratch probe (not committed) ran a real tag round
through Main on each size: the host re-picked rounds in the countdown until the spot was the rooftop marker, and the joiner's
scripted input walked in the anchor's door, up every flight, out of the roof hatch and onto the marker. On all three sizes
the host saw the pickup on the roof, killed the runner there, the tag dropped on the roof (not through it), the runner
respawned standing (on the roof itself on small and medium, 6 m from the tag, as the after-a-drop rule says), climbed back,
and picked it up again. No missing-node or script errors in any game's output. Stairs: every flight climbs at walking speed,
no snags, no head bumps; the Spawn0-inside-Mall and tight building pairs caused nothing in these runs.

## Fix found by the full-stack run
On small, tag rounds never used the rooftop marker (0 of 300 picks; before the city change that spot was 120 of 300). The
only zone pair it is evenly placed for, TeamZone60 / TeamZone300, has a clear line of sight along x = 10.5 since the radius
doubled, and `pick_round` drops pairs that see each other, so TagSpot0 always carried the uneven penalty. The scripted
rooftop round had to force the spot on small. Fix: `CoverD` (3x3x3 at 11, 1.5, -13) breaks that line. Test first in
`arena_contract_check` (RED: small 0 of 60 seeded rounds; GREEN: 28 of 60; medium 19, large 24). After it the probe's small
round picked the roof by itself. Commit 89b6a0e.

## Fixed after the feel check (commit 12d7560)
- Roof hatch to roof edge: on every building the top flight came out 1.25-1.3 m from the open roof edge, straight
  ahead, so holding forward 0.25 s past the top walked you off (all 15 buildings). Each building now has a `Parapet`
  (2.4 x 1 x 0.2 m, wall layer) on the roof edge straight ahead of its hatch. `arena_contract_check` asserts a wall-layer
  guard within 2 m ahead of every roof hatch with the roof still underfoot short of it (RED: all 15 buildings).
- Three markers were never picked, because the only zone pair each is evenly placed for could see each other and
  `pick_round` drops those pairs: small TagSpot240 (TeamZone180 / TeamZone300), large TagSpot72 (TeamZone210 /
  TeamZone270) and medium TeamZone225. Cover blocks now break those sight lines: `CoverE` (small), `CoverF` (medium),
  `CoverI` (large). `arena_contract_check` asserts every TagSpots and TeamZones marker is used in 120 seeded rounds
  (RED: 0 of 120 for those three).

## Fixed in the final review
- Large `Spawn0` stood 2 m inside the Mall's ground-floor room (the "Spawn0-inside-Mall" above), and `Combat.find_spawn`
  returns it whenever nobody else is alive, so every lone large free-for-all host started indoors. It moved to
  (31, 0.05, 0), outside the Mall's door; spawns 0 and 4 still have cover between them. `arena_contract_check` now
  asserts every street-level marker is outside every building's rotated Shell footprint (+0.5 m).
- Large `CoverI` left a 0.64 m gap to the School, too narrow for a player. It slid along the sight line it blocks to
  (-12, 1.5, -38.1), a 1.64 m gap; cover-to-building gaps are now checked (flush, or at least 1 m).
- `TagSpawns.FLOOR_DOWN` (40 m) couldn't reach the ground from under the taller sky-barrier ceilings (49 / 49 / 53 m), so
  a death high above a roof lost its drop point. It is now 60 m.

## Open items (your call)
- Seen once, outside this plan: when a joiner quit in the middle of a tag match, the host printed `SCRIPT ERROR: Cannot
  call method 'get_peers' on a null value` from netfox's `PeerVisibilityFilter.update_visibility`
  (`_handle_peer_disconnect`). It isn't from the arena geometry, and no committed check has a joiner leave while the host
  stays.

## Result
(Yours to fill in after the playtest.)

# TagRush-scale rebuild feel check (2026-11-15)

The section above ("City buildings feel check, 2026-11-14") describes geometry from before this plan's rework: a
2.4x1x0.2 m floating parapet, a large arena CoverI at (-12, 1.5, -38.1), a large Spawn0 at (31, 0.05, 0), and ceilings of
49/49/53 m. None of that matches the current scenes. This section replaces it as the live record.

## What changed
- All three arenas were rebuilt at real TagRush-matched building footprints (the plan's literal Global Constraints
  targets), not the shrunk sizes Tasks 1-4 had settled for when the bounding-circle overlap check couldn't fit them.
- The overlap-safety test was reworked from bounding-circles to real rotated-rectangle gaps
  (`_check_buildings_dont_overlap`, `MIN_STREET_GAP = 2.5 m`), covering building-vs-building and building-vs-Park. Marker
  clearance stayed a separate, intentionally smaller 0.5 m rotated-rectangle check (`MARKER_BUILDING_CLEARANCE`).
- Building coverage grew from roughly 15-18% to 37-44% of each arena's floor area (6/10/15 real buildings vs. the
  previous shrunk layouts), at the same construction dimensions (0.35 m walls, 1.7x2.45 m doors, 0.5 m parapets).
- Real Parks were restored in all three arenas: 10x10 m (small), 14x16 m (medium), 17x17 m (large), each with hedges,
  benches and a fountain, in genuine free space with a real `MIN_STREET_GAP` to every building.
- A new `_check_anchor_tallest` guard was added and runs on all three arenas (the anchor building must be strictly
  tallest among its roster). A new `_check_farthest_spawns_blocked` guard runs on large only, where `blocked_opposites =
  true`: for every spawn, the spawn `Combat.find_spawn` would actually send the next player to (not just the old
  index-paired check) must have cover between them.

## Automated results
- Headless suite (`godot --headless --path . res://tests/headless/arena_contract_check.tscn`): grew from 2697 PASS (Task
  5, small only re-scaled) to 2711 PASS (Task 6, medium) to 2761 PASS (Task 7, large) to 2811 PASS after Task 7's fix
  wave (the farthest-spawn guard and CoverI). 0 FAIL throughout; final line `TEST PASS`.
- Net check `lobby` for all three maps: `RESULT: PASS (lobby, small)`, `RESULT: PASS (lobby, medium)`, `RESULT: PASS
  (lobby, large)`, each with host, joiner A and joiner B all reporting `RESULT PASS` and no missing-node or script
  errors in any game's output.

## Open items to carry forward
- **Parapet height vs. slide_step_max.** The flush 0.5 m parapet sits inside the player motor's `slide_step_max =
  0.65 m`. A *sliding* player (not walking) can ride up and over a parapet and off a roof edge. This is a side effect of
  the plan's own 0.5 m parapet height spec, not a bug in this wave's work — a design call if it ever matters in practice
  (a taller parapet, or a lower `slide_step_max`).
- **Large's real opening sightline has little slack.** The host/joiner opening pair (Spawn0 <-> Spawn45) is now blocked
  by `Building8`'s west/east walls (moved 3m south, z 23->20, to replace the now-deleted `CoverI` block when Cover was
  removed from all three arenas), with only about 3 m of slack (`FARTHEST_SPAWN_SLACK`) for host position drift before
  a different spawn pairing could open a similar unblocked gap.
- **Small and medium have no `blocked_opposites` rule.** Only large does, per the plan's own scoping. Their real opening
  host/joiner sightlines were never checked for openness the way large's was. This isn't a bug — the plan scoped
  `blocked_opposites` to large only — but it means small and medium have no automated guard against a future spawn
  tweak opening a clean sniper line between the first two players.
- **The pre-existing netfox `get_peers` script error on joiner-quit mid-match** (noted in the 2026-11-14 section above)
  is still out of scope and still unfixed.

## Result
(Yours to fill in after the playtest.)

## City-only pass (2026-11-15)

Plan `docs/superpowers/plans/2026-11-15-city-only.md`, decision record `docs/decisions/2026-11-15-city-only.md`. This
is now the live record; the coverage figure in "What changed" above is superseded by the one here.

### What changed
- **Cover removed** from all three arenas: the `Cover` node and every `Cover*` block are gone. Cover is now the
  buildings (and the Park) only.
- **Radii grown to a true TagRush area match**: 32 -> 36 m (small), 46 -> 52 m (medium), 65 -> 73 m (large). Boundary,
  BoundaryHole and the SkyBarrier ring were scaled with each Floor. Buildings, Park and markers stayed where they were.
- **Building coverage at the new radii** (sum of each roster's real Shell footprints / the Floor's area):
  - small: 1200 m² / 4071.5 m² (r 36) = **29.5%** (was 37.3% at r 32)
  - medium: 2941 m² / 8494.9 m² (r 52) = **34.6%** (was 44.2% at r 46)
  - large: 5550 m² / 16741.5 m² (r 73) = **33.2%** (was 41.8% at r 65)
- **One building moved, and only one:** large `Building8` went 3 m south (z 23 -> 20). It blocks the real
  Spawn0 <-> Spawn45 opening sightline, which the deleted `Cover/CoverI` used to block. This is the sanctioned exception
  noted in the decision record.
- **Spawn270 moved to close a sightline the Building8 move opened.** With `CoverF` deleted and Building8 3 m further
  south, the 26.4 m line Spawn45 (-56, 16) <-> Spawn270 (-45, 40) was clear past Building8's new NW corner (-51, 25).
  No automated guard checks that pair: it is neither a farthest-pick pair nor an opposite-by-index pair. Spawn270 moved
  from (-45, 0.05, 40) to (-38, 0.05, 39). The line now crosses Building8's west face at z ~22.4, 2.6 m inside the NW
  corner. Eye-height rays offset up to 1.0 m either side of it are all blocked, the same margin or better than the
  pre-plan scene had. Spawn270 is 2.5 m from Building5. Every other Spawn270 pair is still fully blocked.
- **`match_flow_check` was red and is fixed.** Its `TagMatch.min_zone_dist` assertions still expected 10/16/22 m; the
  arenas have used 12/17/24 m since 2026-11-14. Its stale `CoverA`/`CoverB` comment and `tag_spawns.gd`'s stale 10/16/22
  comment were fixed too.

### Automated results
- `arena_contract_check`: `TEST PASS`, 2215 PASS, 0 FAIL. That is one line fewer than before Spawn270 moved: Spawn225's
  near-tie farthest pick to Spawn270 dropped out of `FARTHEST_SPAWN_SLACK`.
- `tests/tools/run_headless.sh match_flow_check`: `RESULT: PASS (match_flow_check)`.
- `run_net_check.sh lobby small|medium|large`: all `RESULT: PASS`.

### Open items to carry forward
- **Empty perimeter band (not a defect).** Growing the radius with the buildings left in place leaves an open ring of
  ground round each arena's edge. Area now matches TagRush, but density fell from the dense-city feel the same buildings
  give at the smaller radius (coverage ~37-44% -> ~30-35%). A future pass could add buildings to fill the band instead
  of leaving it as open ground.
- **Large Spawn90 <-> Spawn180 is a clear 30.6 m line.** It is pre-existing: it was already open in the scene before this
  plan, so Cover never blocked it. It is not a farthest-pick or opposite-by-index pair, so no guard catches it. Worth a
  look alongside the small/medium `blocked_opposites` gap above.

## City streets pass: small (2026-11-16)

Convention for the three city-streets sections: **north = +z** (east = +x); "NW", "north sidewalk" etc. follow it.

Plan: `docs/superpowers/plans/2026-11-15-city-streets.md`, Task 3. Decisions in `docs/decisions/2026-11-15-city-streets.md`
include two that come from this pass: "Buildings in the rim band" and "Small arena radius".

### What changed
- **Radius 36 -> 39 m.** Floor and BoundaryHole are 39, the Boundary is 40. The SkyBarrier's 12 walls and Ceiling are
  scaled by 39/36 (positions, box sizes, ceiling radius). Wall heights, the ceiling y=53 and every wall's facing are
  unchanged. A fit search showed no street grid with an intersection and a park on its own block fits at 36 m; 39 m is
  the smallest that does.
- **Streets.** `maps/streets/small_streets.tres` has one north-south road at x=-8 and one east-west road at z=-8, crossing
  in a single 4-way junction. street_radius is 29 (a 10 m rim). The builder adds 4 signals, the lamps, crosswalks and
  lane dashes.
- **Buildings moved onto blocks** (rotations in 90 deg steps):
  - NE block: School (x -2..16, z -2..20; door onto the x-road sidewalk), Arcade, and the 2-story House.
  - SE block: Library (door onto the x-road sidewalk) and the 1-story House (door onto the z-road sidewalk).
  - SW block: Corner store (door onto the z-road sidewalk).
  - Arcade and the 2-story House face alleys, because no sidewalk borders them.
- **Park.** The whole NW block. A flush 20x20 lawn (no collision) with cross paths, the fountain prop, 4 benches and 6
  trees. The old hedge/CSG park is gone.
- **Rim.** Two domed round buildings, one round tower and two facades, all CSG, solid and non-enterable. Also three
  flush green patches (NE and NW) and a parking lot with two cars at the west road
  end.
- **Props.** Three cars parked at curbs, a bus stop, two news boxes, a bench, two planters, two hydrants, four trash cans
  by doors, and a street sign.
- **Markers.** All markers were re-placed, all off the roads:
  - The rooftop TagSpot is on the School roof.
  - TagSpots are in the park and the south rim.
  - TeamZones are on the park lawn's south-west corner (-30, 0), just north of the NE green (30, 20) and behind the
    Library (5, -36.5). (The park grove they once stood in was removed in the fix round.)
  - Spawns are spread over the rim lots and alleys. (SpawnC moved off the z=-8 road axis in the fix wave, see below.)

### Coverage
- Roster footprints are 1200 m^2 of 4778 m^2 floor (~25%). That is lower than at 36 m because roads and sidewalks now
  take the middle.
- Rim mid-radius (34 m) coverage: the longest open arc is 11.9 m (the limit is 12.6), measured after the fix round (see Open items).

### Fairness
- **Spawns stay behind building cover.** Spawns[0] is back at (12, 25), behind the 2-story House. The first pass had
  moved it to (-16, 0) so the lobby net check's scripted sniper could shoot, which opened a clear 45.7 m opening line
  to Spawns[2]. The net check's bot now walks a searched path to a firing spot instead (`lobby_net_check.gd`
  `_path_to_sight`).
- **Farthest-spawn pairs are now checked for every street arena** (whatever `blocked_opposites` says), with props on
  and off. All 6 small pairs are blocked by buildings.
- **Props-off run.** It now switches off every street-prop instance anywhere in the arena (Props, Park trees, benches
  and fountain, rim dressing, lot cars) plus the street lamps and signals. Every marker is still played, and 0 of 120
  rounds pick a zone pair that sees each other.
- No fairness fix was needed beyond moving Spawns[0] back.

### Door exceptions
- **Arcade:** its door faces the east end of the z-road just past the sidewalk cap, onto open rim.
- **2-story House:** its door faces an alley toward the School.
- No 90-degree turn or nudge gives either one a sidewalk-facing door. Neither block has a sidewalk on the building's
  free side, and moving them breaks the Floor rule or the 2.5 m street gap.

### Open items to carry forward
- Several Floor-rule margins are tight (bounding circle + 2 m at 38.8-39.0 of 39). Moving any roster building outward
  needs a re-check.
- **Park in the rim check.** `_check_rim_filled` counts the Park's Lawn as coverage: it is a full green block that
  reaches the rim, so it fills its arc. The old overlapping grove patch is gone. Rim pieces are now measured one part at
  a time, and a road end only counts past a rim-capped end. The longest open arc is 11.9 m (limit 12.6).

## City streets pass: medium (2026-11-16)

Plan: `docs/superpowers/plans/2026-11-15-city-streets.md`, Task 4. Radius stays 52 m (Floor, Boundary and SkyBarrier
untouched).

### What changed
- **Streets.** `maps/streets/medium_streets.tres`: one north-south road at x=-12 and one east-west road at z=-6, one
  4-way junction, street_radius 42 (a 10 m rim). Re-running the Task 3 fit search with the exact CityStreets lot rule
  (lots inset by the road band along their whole side) found only near-diagonal crosses fit with the park on its own
  block: (-12, -6), (-13, -7) and (-11, -5). A 2x2 grid does not fit at 52 m.
- **Buildings moved onto blocks** (x..z ranges are footprints; rotations in 90 deg steps):
  - SE block: Mall (anchor, x -6..20, z -43..-13, door onto the x-road sidewalk) and Nightclub (x 22.6..40.6,
    z -28..-12, door onto the z-road sidewalk).
  - SW block: Corner store (door onto the z-road sidewalk) and two Houses (the 2-story ones; doors onto the x-road
    sidewalk).
  - NE block: Theater (door onto the z-road sidewalk), Arcade (door onto the z-road sidewalk), School, Library and the
    1-story House.
  - NW block: the park.
- **Park.** The whole NW block: a flush 26x26 lawn (x -44..-18, z 0..26, no collision) with cross paths, the fountain,
  4 benches, 8 trees, 2 shrubs and a trash can. The old hedge/CSG park is gone. A bus stop and two planters stand on
  the lawn's road edge.
- **Rim.** Solid, non-enterable CSG: five domed round buildings (DomeE, DomeN, DomeNW, DomeSW, DomeSE) and four
  facades (FacadeNE, FacadeN, FacadeS, FacadeE). Flush green patches dressed with tree/rock/shrub props (GreenNE,
  GreenN, GreenNW, GreenW, GreenS) and a parking lot with two cars south of the Mall (LotS).
- **Props.** Four curb-parked cars (0.15 m from the curb, never two opposite each other), a bus stop, two news boxes
  (2.38 m of sidewalk left clear), a sidewalk bench (2.30 m clear), two planters, two hydrants, five trash cans by
  doors and a street sign.
- **Markers.** All re-placed, all off the roads:
  - TagSpots: the rooftop one on the Mall roof (5, 16.2, -22); the z-road north sidewalk by the junction (-3, -1.5)
    and in front of the Arcade (17, -1.5); past the west road end (-46, -4).
  - TeamZones, one per quadrant near the rim: NW above the park (-30, 36), SE behind the Nightclub (36, -33),
    SW behind the Houses (-33, -36), NE on the green behind the Library (33, 36).
  - Spawns: SE behind the Mall (23, -35), NW above the park (-32, 34), past the east road end (47, -4), SW behind the
    Store (-41, -29), NE green (33, 37), past the south road end (-12, -45). (SpawnC and SpawnF moved off the road
    axes in the fix wave, see below.)

### Coverage
- Roster footprints are 2941 m^2 of 8495 m^2 floor (~35%).
- Rim mid-radius (47 m): the longest open arc is 11.5 m (the limit is 12.6), between the east road end and the
  1-story House.

### Fairness
- No fix needed: the first layout passed. Every farthest-pick spawn pair is blocked by buildings or rim CSG, with
  props on and off (73 prop and pole bodies switched off): 0->1 (88.2 m), 1->0 (88.2), 1->2 (87.7, within the 3 m
  slack), 2->3 (91.5), 3->4 (99.2), 4->3 (99.2), 5->4 (93.5).
- Every TagSpots and TeamZones marker is played, props on and off: spots 36/36/24/24, zones 31/92/35/82 of 120
  rounds. 0 of 120 rounds pick a zone pair that sees each other.
- `run_net_check.sh lobby medium` passes with no spawn moved for the bot.

### Door exceptions
- **School:** its door faces the 3 m alley to the Theater. The alley opens onto the x-road sidewalk. Turned 90 deg
  (door onto the x-road) it breaks the Floor rule (52.4 of 52) or the 2.5 m gap to the Theater.
- **Library:** its door faces the alley to the Arcade. It is an inner-lot building with no sidewalk on any side.
- **1-story House:** its door faces the alley to the Arcade, which opens onto the z-road sidewalk. Unturned (door onto
  the sidewalk cap) it breaks the Floor rule (52.1-52.2 of 52) or the 2.5 m gap to the Arcade.

### Open items to carry forward
- Floor-rule margins are tight: the Store (51.6), Nightclub (51.4), House (51.5), School (51.2) and Mall (50.7) of 52.
- Several building gaps are 2.6 m (just over the 2.5 m minimum): Mall/Nightclub, Theater/Arcade, School/Library and
  Arcade/House.

## City streets pass: large (2026-11-16)

Plan: `docs/superpowers/plans/2026-11-15-city-streets.md`, Task 5. Radius stays 73 m (Floor, Boundary and SkyBarrier
untouched).

### What changed
- **Streets.** `maps/streets/large_streets.tres`: a full 2x2 grid, north-south roads at x=-20 and x=20, east-west roads
  at z=-22 and z=24, street_radius 63 (a 10 m rim). Four 4-way junctions, 16 signals. The Task 3 fit search (exact lot
  rule, central grids at a 2 m step) found 307 fitting grids; this one is the near-symmetric pick whose blocks also give
  every roster building a sidewalk-facing door. A centered park (x and z roads at +-23) does not fit: only one of the
  School/Theater fits an edge block, and neither fits a corner block under the Floor rule.
- **Blocks** (x..z ranges are footprints; rotations in 90 deg steps; every door faces a sidewalk or a road-end
  sidewalk cap):
  - Center: Mall (x -14..14, z -16..16, door onto the x=-20 sidewalk).
  - East: Office (anchor, x 26..56, z -16..18, door onto the x=20 sidewalk). Rooftop TagSpot on its roof.
  - South: Casino (x -14..14, z -60..-28, door onto the x=20 sidewalk).
  - North: two Arcades (2-story door onto the z=24 sidewalk; 1-story door onto the x=-20 road-end cap) and two
    Houses (doors onto the x=20 sidewalk).
  - NW: School (door onto the x=-20 sidewalk). SW: Theater (door onto the x=-20 sidewalk).
  - NE: Library and Store (doors onto the z=24 sidewalk), 1-story House (door onto the x=20 road-end cap).
  - SE: Nightclub and Store (doors onto the z=-22 sidewalk), 1-story House (door onto the x=20 road-end cap).
  - West: the park.
- **Park.** The whole west block: a flush 34x34 lawn (x -60..-26, z -16..18, no collision) with cross paths, the
  fountain, 4 benches, 8 trees, 2 shrubs and a trash can. The old hedge/CSG park is gone. A bus stop stands on the
  lawn's road edge.
- **Rim.** Solid, non-enterable CSG: three domed round buildings (DomeNE, DomeS, DomeE) and six facades (FacadeN,
  FacadeW1, FacadeW2, FacadeS, FacadeE1, FacadeE2). Flush green patches with tree/rock/shrub dressing (GreenNE, GreenN,
  GreenNW, GreenW1, GreenW, GreenSW, GreenS1, GreenS, GreenSE) where markers stand near the edge, and a parking lot
  with two cars west of the Theater (LotSW).
- **Props.** Five curb-parked cars (0.15 m from the curb, never two opposite each other), a bus stop, two news boxes,
  a sidewalk bench, two planters flanking the Mall door, two hydrants, five trash cans by doors and a street sign.
  Every prop instance was created from its scene (no duplicated, inlined prop internals).
- **Markers.** All re-placed, all off the roads. Node names kept (Spawn0..Spawn315 etc.); each spawn still sits near
  its name's angle.
  - Spawns tucked behind buildings near the rim, none on a road axis: Spawn0 (62, 1) behind the Office, Spawn45
    (41, 48) NE behind the Library, Spawn90 (8, 62) N behind the Houses, Spawn135 (-38, 58) behind the School,
    Spawn180 (-66, 0) behind the park, Spawn225 (-40, -57) behind the Theater, Spawn270 (0, -65) behind the Casino,
    Spawn315 (46, -50) SE behind the Store.
  - TagSpots: roof of the Office (41, 28.2, 1); sidewalks round the center block (0, -18), (-15.5, -6), (8, 19.5);
    Casino's east sidewalk (15.5, -50).
  - TeamZones, one per sector near the rim: (48, 47), (-6, 66), (-54, 38), (-56, -34), (-8, -66), (50, -46).

### Coverage
- Roster footprints are 5550 m^2 of 16742 m^2 floor (~33%).
- Rim mid-radius (68 m): the longest open arc is 11.9 m (the limit is 12.6), SE between the Store and the green patch.

### Fairness
- No fix was needed: the first layout passed with props on and off (105 prop and pole bodies switched off in my probe;
  the contract check's count, 169, double-counts nested bodies).
- **Every one of the 28 spawn pairs is blocked at 0.9 m and 1.6 m, props on and off**, not just the farthest-pick and
  opposite-by-index pairs the contract guards. 27 are blocked by roster buildings; Spawn225 <-> Spawn270 (40.8 m,
  along the south rim) by the DomeS rim building.
- **Spawn90 <-> Spawn180 is closed.** The pre-existing 30.6 m clear line was between the old positions; the pair is
  now (8, 62) <-> (-66, 0), 96.5 m, blocked by the 1-story Arcade at both heights.
- Every TagSpots and TeamZones marker is played, props on and off: spots 24 each, zones 38/42/42/27/44/47 of 120
  rounds. 0 of 120 rounds pick a zone pair that sees each other.
- `run_net_check.sh lobby large` passes twice with no spawn moved for the bot.

### Door exceptions
- None strictly: every door faces a sidewalk. Three face a road-end sidewalk cap rather than a run of sidewalk (the
  1-story Arcade at (-13.6, 56), the NE House at (26, 55), the SE House at (26, -54.6)); moving them further in breaks
  the 2.5 m gap or the Floor rule.

### Open items to carry forward
- Floor-rule margins are tight: School 72.9, NE House 72.9, Theater 72.8, SE House 72.6 of 73.
- Four building gaps are 2.6 m: both Houses/2-story Arcade, N House/1-story Arcade, SE House/Nightclub.
- Spawn225 <-> Spawn270 relies on a rim dome (solid CSG, stays on with props off). Neither pair is guarded by the
  contract (not farthest-pick, not opposite-by-index).
- TagSpots stand on sidewalks next to the central junctions, so they are exposed down the road axes; that is the tag
  spot's job (an open contest point), unlike the spawns.
- **TeamZone150 (-54, 38) <-> TeamZone210 (-56, -34)** have a 72 m mutual clear line (over the park's west edge).
  TagSpawns.pick_round filters it out (it drops zone pairs that see each other): 0 of 120 played rounds pick a zone pair that
  sees each other, props on and off. Nothing in the layout blocks it; a change to pick_round's visibility filter would
  expose it.
- **Spawn225 <-> Spawn270 (40.8 m)** is a rare find_spawn maximin pick (only with 6-7 living enemies placed so that it
  wins), and it is blocked only by the Rim/DomeS dome. DomeS carries that fairness: moving or removing it opens the
  line. Its `editor_description` in `maps/arena_large_01.tscn` says so.

## City streets fix wave (2026-11-16)

Final whole-branch review fixes (`.superpowers/sdd/2026-11-15-city-streets/task-6-fix-report.md`).
- **Sidewalk TagSpots raised to the surface.** Medium TagSpotA/TagSpotB and large TagSpot72/144/216/288 stood at
  y=0.05 on a 0.15 m sidewalk, so a tag round started ~10 cm into the pavement. They now stand at y=0.20 (the ground
  markers' 0.05 above the surface under them). Small has no marker on a sidewalk.
- **Road-axis spawns moved off the axes**, each beside a rim piece, off roads and sidewalks:
  - small SpawnC (29, -8) -> (35, -0.5): its longest clear eye-height line was 68.5 m down the z=-8 road; now 27.9 m,
    across rim ground. No spot 4-6 m away gets off the axis (all keep a ~65 m line mostly over the road corridor), so it
    moved 9.6 m.
  - medium SpawnC (47, -4) -> (48, 2): was 99.0 m down the z=-6 road; now 25.1 m, toward the south.
  - medium SpawnF (-12, -45) -> (-5.5, -44): was 95.9 m up the x=-12 road; now 34.4 m, along the south rim.
  - Every spawn's find_spawn farthest pick (+3 m slack) is still blocked at 0.9 m and 1.6 m, props on and off, in all
    three arenas.


## Border fence, gates and roads past the border (2026-11-16)

Plan: `docs/superpowers/plans/2026-11-16-border-fence.md`, Task 3; decision `docs/decisions/2026-11-16-border-fence.md`.

### Motor change: wall-run following (border-fence Task 1)
Border wall runs went from 62.5% to >=99% of flat-wall speed. Runs now follow walls that bend <=8 deg per step and
<=4 deg/m (tunables `wallrun_follow_deg`, `wallrun_follow_max_deg_per_m` in `player/motor/move_tuning.gd`); a refused
turn ends following for that run. Round rim towers, building corners and bends >8 deg end a run exactly as before.
The border is now one smooth wall-rideable ring up to the ceiling: grapple can hook it at any height, and bullets
stop on it above 8 m.

### What changed
- **Roads through the border.** Each spec now sets `border_radius` (= the Floor radius: 39 / 52 / 73) and
  `outer_length` 60. Every rim end loses its cap and runs through the rim band to the border (playable, with
  collision, clipped exactly to the ring's inner face) and 60 m past it with sidewalks and lamps (visual only, no
  collision, no ray target) over a flat outer ground ring to border + 70 m. T ends and short caps are unchanged. The
  query API (`road_rects`, `is_on_road`, ...) reports only the playable parts; `gates()` lists each road crossing.
- **Fence.** `ArenaBorder` builds the see-through fence (fence_post / fence_panel instances, panels scaled to each
  post-to-post chord, posts yawed radially) with a closed gate on every road crossing: 4 gates small, 4 medium,
  8 large. Every fence part's inner face is 0.02 m outside the ring's, so nothing visual pokes into the playable
  area. The old `Boundary` / `BoundaryHole` visual is gone.
- **Rim pieces moved off the road lines** (no roster building moved):
  - small: FacadeSE slid 2.5 deg round the rim; FacadeSW slid 1 deg and shortened 9 -> 7 m, which keeps a 1.3 m
    passage between it and Building3; LotW moved from the west road line to the strip south of it
    (x -31..-26, z -23..-14) and shrank 6.5x10 -> 5x9 to fit there. Both cars are kept, end to end on the lot's
    west side, so SpawnB (-27, -22) keeps a 3 m way north. The first layout (cars side by side, FacadeSW slid
    2.5 deg) boxed SpawnB in, and `run_net_check.sh lobby small` failed: the bot never reached a firing spot. No
    spawn moved.
  - medium: no rim piece was in the way. TagSpotC (-46, -4) stood on the extended west road; moved to (-46, 2) on
    the GreenW patch.
  - large: DomeNE, FacadeN, FacadeW1, FacadeW2, FacadeS, FacadeE2 slid 0.3-2.5 deg round the rim; GreenW1
    (22 -> 19 m) and GreenSW (8 -> 5.8 m) shortened at their road ends, their dressing moved onto the grass; GreenW
    (12 -> 9.4 m) and FacadeE2 (10 -> 9 m) shortened to make room for the slid facades. DomeS untouched (it carries
    the Spawn225 <-> Spawn270 line).

### Fairness (two-height probe, Combat.MASK_WALLS, 0.9 m and 1.6 m)

| Arena | Props | find_spawn farthest pick (+3 m slack) | All spawn pairs | TeamZones pairs >= min_zone_dist |
|---|---|---|---|---|
| small | on | 5 lines, all blocked | 10, all blocked | 3, all blocked |
| small | off (57 bodies) | 5 lines, all blocked | 10, all blocked | 3, all blocked |
| medium | on | 7 lines, all blocked | 15, all blocked | 6, all blocked |
| medium | off (67 bodies) | 7 lines, all blocked | 15, all blocked | 6, all blocked |
| large | on | 10 lines, all blocked | 28, all blocked | 15; TeamZone150 <-> TeamZone210 open (known, 72 m, filtered by pick_round) |
| large | off (169 bodies) | 10 lines, all blocked | 28, all blocked | 15; same one open |

The roads now run to the border, but the border ring is L_SOLID (in MASK_WALLS), so no line leaves through a gate.
`arena_contract_check` also passes with props off (every marker played, 0 of 120 rounds pick a visible zone pair).

### Screenshots
`.superpowers/sdd/2026-11-16-border-fence/shots/{small,medium,large}_{overhead,gate_street,outside}.png`
(local, not committed).

### Open items to carry forward
- The outer ground uses the Floor's grid material, so outside reads as the same greybox ground; a distinct look can
  come with the skybox-city pass.
- Rim pieces were slid, not redesigned; small's LotW is a tighter lot.

## Edge billboards and welcome signs (2026-11-16)

Plan: `docs/superpowers/plans/2026-11-16-edge-billboards.md`, Task 2; decision
`docs/decisions/2026-11-16-edge-billboards.md`. Earlier sections still say "facades": those pieces are gone.

### What replaced what
All 12 `Rim/Facade*` CSG pieces are now `billboard.tscn` / `welcome_sign.tscn` instances, same yaw (one exception
below), each sized to the facade's long side (collision span = old length - 0.2 m) and set inside the old
footprint so its board crosses the rim mid-radius (small keeps the boards flush with the old inner face; the rim
check passes there without moving them).

| Arena | Old piece | New piece | Width | Headline / sub-line | Board |
|---|---|---|---|---|---|
| small | FacadeSW (7 m) | **WelcomeSign** | 6.7 | WELCOME TO POOPVILLE | green |
| small | FacadeSE (9 m) | BillboardSE | 8.8 | GLORP COLA / Now with 40% more fizz | red |
| medium | FacadeS (10 m) | **WelcomeSign** | 9.7 | WELCOME TO POOPVILLE | green |
| medium | FacadeNE (7 m) | BillboardNE | 6.8 | AUNT PAT'S PIES / Probably pie-flavoured | orange |
| medium | FacadeN (19 m) | BillboardN | 18.6 | HONEST BOB'S USED CARS / Most of them have wheels | blue |
| medium | FacadeE (9 m) | BillboardE | 8.8 | SKUNK-B-GONE / Smell like a winner | purple |
| large | FacadeS (8 m) | **WelcomeSign** | 7.7 | WELCOME TO POOPVILLE | green |
| large | FacadeN (10 m) | BillboardN | 9.8 | DENTAL FLOSS DELUXE / Floss like a boss | teal |
| large | FacadeW1 (10 m) | BillboardW1 | 9.8 | SUNNY SIDE MOTEL / Bedbugs sold separately | orange |
| large | FacadeW2 (10 m) | BillboardW2 | 9.8 | MEGA BURGER / It's mostly burger | red |
| large | FacadeE1 (12 m) | BillboardE1 | 11.7 | LAWYER UP WITH LARRY / Were you mildly wronged? | blue |
| large | FacadeE2 (9 m) | BillboardE2 | 8.8 | SOCK-O-RAMA / Lose one, buy three | pink |

- **Welcome sign choice.** Small and medium have one junction, so every gate is on a road through the busiest
  junction; the sign went on the replaced piece nearest any gate: small FacadeSW (12.8 m from the south gate),
  medium FacadeS (12.4 m from the south gate; superseded: the medium sign now stands at the west gate, see the fix round below). Large has four equal junctions; the busiest road is x=20 (between
  the Mall and the Office anchor, with the Casino's TagSpot on it), and FacadeS is 11.0 m from its south gate.
- **Medium BillboardN** is turned 6.75 deg (yaw 0 -> 6.75, tangent to the rim at its center): an 18.6 m straight
  board at yaw 0 only crosses the r=47 mid-radius over half its span, and the rim check failed (13.1 m open arc).
  Turned, the whole board crosses it; it stays inside the old FacadeN footprint.
- **Contract check** (`arena_contract_check.gd`): new `_check_rim_boards` (no Facade* left, one WelcomeSign, distinct
  headlines, every board's -Z face turned toward the center). Generic fix in `_piece_polys`: a rim piece that is
  itself a prop instance was never counted (only props *inside* a group were), and a yawed prop counted its larger
  axis-aligned box; now the piece itself counts, by its collision box turned with the prop. Rim open arcs are
  back to the pre-swap values: 11.9 / 11.5 / 11.9 m (limit 12.6).

### Fairness (two-height probe, Combat.MASK_WALLS, 0.9 m and 1.6 m)
The boards are props, so the props-off pass now switches them off too (the old facades stayed on as CSG).

| Arena | Props | find_spawn farthest pick (+3 m slack) | All spawn pairs | TeamZones pairs >= min_zone_dist | Played zone pairs (seed 7, 24x5) |
|---|---|---|---|---|---|
| small | on / off (59) | 5, all blocked | 10, all blocked | 3, all blocked | 3, all blocked |
| medium | on / off (71) | 7, all blocked | 15, all blocked | 6, all blocked | 5, all blocked |
| large | on / off (175) | 10, all blocked | 28, all blocked | 15; TeamZone150 <-> TeamZone210 open (known) | 10, all blocked |

- Spot/zone pick counts are identical to the pre-swap run in all three arenas.
- **Base span:** rays across every old facade's span (every 0.25 m, 0.9 m and 1.6 m, from 1 m inside the old inner
  face to its outer face) all hit the new base: 966 rays, 0 open (superseded: pre-fix run; the welcome-sign move and LotS asphalt change in the fix round below altered the rim).
- **Walkability:** grid flood (0.25 m cells, standing capsule r 0.38 h 1.8, 0.3 m step) from every ground marker:
  one component per arena, every Spawn / TeamZone / ground TagSpot in it (10 / 13 / 18 markers). Medium SpawnF
  (-5.5, -44) sat beside the welcome sign (front face 2.4 m away); superseded: the sign moved to the west gate in the fix round below.

### Perches (board tops 7.0 m, base tops 2.2 m / 2.6 m)
Lines from a standing eye (1.6 m) on each board top and at each base-top edge to every Spawn / TeamZone (0.9 or
1.6 m) within 40 m. The old facade cornice tops (7.4 m) were perches too; the same probe on the pre-swap maps is
the baseline.

- **New high vantage over a spawn:**
  - medium **WelcomeSign -> SpawnF**: board top 4.2 m, base edge 3.0 m, nearly straight down. FacadeS's cornice
    lip hid SpawnF.
  - medium **BillboardNE board top -> SpawnE**: 10.8 m. FacadeNE's top did not see it.
- **Same lines as the old facade tops** (baseline distance in brackets): small BillboardSE -> SpawnC 15.3 m (15.2);
  medium BillboardE -> SpawnC 16.2 m (16.5); large BillboardE1 -> Spawn0 6.9 m (6.2), BillboardE2 -> Spawn0 10.1 m
  (8.9), BillboardN -> Spawn90 5.6 m (4.9), BillboardW1/W2 -> Spawn180 7.8 / 6.8 m (7.5 / 5.7), WelcomeSign ->
  Spawn270 7.9 m (6.0).
- **TeamZone lines** (not spawns): small WelcomeSign -> TeamZoneA 30.5 / TeamZoneC 21.1 m (as before); large
  BillboardN -> TeamZone90 9.9, W1 -> TeamZone150 25.7, W2 -> TeamZone210 22.3, WelcomeSign -> TeamZone270 14.6 m
  (all seen from the old facade tops too).
- Base tops are a ~0.2 m ledge either side of the board (the cap is 1.0 m deep, the board 0.6 m), so the
  base-top lines are the reach of someone on the ledge edge mid-mantle, not a standing spot. Board tops are 0.6 m
  wide and standable.

### Readability
Every board faces the center (face . inward >= 0.83). Medium's boards stand behind roster buildings that reach
into the rim band (Mall, School, Theater, Nightclub), so from the street they read only at a slant (best clear
street view ~70 deg off-axis); medium's welcome sign was in the alley behind the Mall (superseded: it now stands at the west gate and reads
head-on from the z=-6 road, see the fix round below). Small and large boards read face-on.

### Screenshots
`.superpowers/sdd/2026-11-16-edge-billboards/shots/{small,medium,large}_{welcome,billboard}.png` (local, not
committed).

### Open items to carry forward
- ~~The two new spawn vantages above (medium SpawnF from the welcome sign, SpawnE from BillboardNE): design call.~~
  Superseded by the fix round below: the sign moved and SpawnE/SpawnC were relocated.
- Medium's boards are mostly seen at a slant (the welcome sign now reads head-on, see below).
- Playtest note: medium SpawnC and SpawnE now sit ~0.8 m from a wall; small SpawnC and medium SpawnC clear the 20 m
  perch rule by only 0.1-0.5 m.

### Fix round (controller rulings, 2026-11-17)
- **Rule: no board top or base top sees a spawn within 20 m.** New generic contract check `_check_board_perches`:
  - It samples every upward face of every Rim Billboard/WelcomeSign collision every 0.5 m, wherever a standing
    player has headroom.
  - From a 1.6 m eye at each sample, it casts rays to every Spawn within 20 m at 0.9 m and 1.6 m
    (Combat.MASK_WALLS). Every ray must hit something.
- **Spawns moved** as a fairness fix, not for the net-check bot. Each spot was searched for: walkable, outside
  buildings, off roads and sidewalks, at least 3 m from other markers, hidden from every perch, and every spawn pair
  blocked at both heights, props on and off.
  - medium SpawnE (33, 37) -> (30, 36). It was seen from the BillboardNE top at 10 m.
  - medium SpawnC (48, 2) -> (47, 5.5). It was seen from the BillboardE top at 15.5 m.
  - small SpawnC (35, -0.5) -> (35.5, 5). It was seen from the BillboardSE top at 14.6 m. Its nearest line is now
    20.5 m.
- **Large exemptions** (`PERCH_EXEMPT_SPAWNS`; the check still reports each one by name in its own line).
  - The old facade cornice top already had each of these views, at about the same distance:

    | Spawn | Seen from | Distance now | Old facade-top distance |
    |---|---|---|---|
    | Spawn0 | BillboardE1 / E2 | 6.3 / 8.7 m | 6.2 / 8.9 m |
    | Spawn90 | BillboardN | 5.1 m | 4.9 m |
    | Spawn180 | BillboardW1 / W2 | 7.1 / 5.3 m | 7.5 / 5.7 m |
    | Spawn270 | WelcomeSign | 5.7 m | 6.0 m |

  - No walkable spot outside the buildings within 10 m is hidden from every perch and keeps all 28 spawn pairs
    blocked. For Spawn180 there is none within 16 m: the nearest is 18 m away, out in the park.
  - These four are pending a design call.
- **Medium welcome sign moved to the west gate.** No medium board read head-on from a road: the best was 63-73 deg
  off-axis, from at most 6 road points.
  - The former FacadeS piece is still a 9.7 m WelcomeSign. It now stands just north of the west road end at
    (-49.1, 6.5), yaw -80.
  - It faces up the z=-6 road, turned 10 deg toward it. Its text reads in full from 104 road points, 65 of them
    within 30 deg of head-on.
  - Its perches see no spawn within 20 m (the nearest line is SpawnB, 28.7 m).
  - The south rim lost that piece. LotS's asphalt grew 2 m west (14.1 -> 16.1 m, x 3.5..19.6) to keep rim coverage;
    the longest open arc is 11.5 m.
  - Nothing stands beside SpawnF now. Its pairs were already blocked without the board, since the props-off run
    switches the board off.
- **Re-run after the fixes** (two heights, props on and off):

  | Arena | find_spawn farthest pick | All spawn pairs | Played zone pairs |
  |---|---|---|---|
  | small | 5, all blocked | 10, all blocked | 3, all blocked |
  | medium | 7, all blocked | 15, all blocked | 5, all blocked |
  | large | 10, all blocked | 28, all blocked | 10, all blocked |

  - Large keeps the known TeamZone150 <-> 210 line, which pick_round filters out. Pick counts are unchanged.
  - Walkability: one component per arena, with every ground marker in it.
- Screenshot: `.superpowers/sdd/2026-11-16-edge-billboards/shots/medium_welcome_westgate.png`.

## Small arena buildings: blockout (2026-11-18)

Plan: `docs/superpowers/plans/2026-11-18-small-arena-buildings.md`, Task 3. Spec:
`docs/superpowers/specs/2026-11-18-small-arena-buildings-design.md`. North = +z.

### What replaced what
- **The six CSG greybox buildings** (`Buildings/Building1..6`) are now six `Building` scenes (`props/buildings/*.tscn`,
  each a Blender blockout `.glb` with its final collision, plus placeholder furniture):

  | Building (node) | Footprint (x, z) | Floors / roof | Stair route | Was |
  |---|---|---|---|---|
  | School (anchor) | classroom wing -1..19, 0..10; gym 9..19, 10..20; yard -1..9, 10..20 | 3 / 12 m (gym 8 m) | street door -> 3 flights -> roof hatch | CSG School x -2..16, z -2..20 |
  | Arcade | 22..34, -1..13 | ground hall + balcony 4 m / 8 m | front door -> ramp to the balcony | CSG Arcade 19..33, -2..12 |
  | HouseNorth | 0..8, 24..30 (+ porch to -1.2, garage to 34) | 2 / gable ridge 9.55 m | west porch door -> flight to floor 2 | CSG House -2..8, 23..35 |
  | CornerStore | -26.5..-17 (+ awnings to -14.4) | 1 / 4 m | north door | CSG store -26..-14 |
  | Library | -1..15, -34.2..-20.2 | 2 / 8 m | north door -> 2 flights -> roof | CSG Library -2..12, -33..-17 |
  | Bungalow | 18..27, -25..-15 | 1 / walls and eaves 3 m, gable ridge 5.1 m | north door | CSG House 15..25, -27..-15 |

- **Rim:** the CSG DomeNE / DomeNW / RoundN became `Building` rim pieces under `Rim` (floors 0, solid, signs
  POOPVILLE PLANETARIUM, DOME DEPOT, THE ROUND BUN with a burger stack on the roof), same positions and radii.
  `LotW` is 5 x 6 m at (-29.5, -17) beside the store's blown-out stockroom wall, one car (CarB removed).
- **Roof access:** only the school and the library have a stair route to the roof (ruling R1). One-floor roofs, the
  store awning (2.8 m, mantle to the 4 m roof) and the house porch roof are mantle-reachable by design.
- **Sky ceiling** underside 52.5 -> 53.6 m (the school parapet top 12.6 + 41).

### Markers moved
- TagSpot0 (rooftop) (7, 12.2, 9) -> (7, 12.2, 7.8): on the classroom-wing roof, on the anchor's bearing from the center
  (0.1 deg off).
- SpawnB (-27, -22) -> (-27.1, -26): the old spot is now the store's west wall; the blown-out stockroom wall
  faces the lot (z -20.5..-17.6) and no indoor spot of any building sees SpawnB. Searched for: off the lot, hidden from
  the welcome sign's perches (20 m rule), and every one of the 10 spawn pairs blocked (at (-29.5, -22.5) the B-D line
  ran 48 m clear up the west side).
- Everything else stays. Props moved off building fronts: BusStop (6, -15.2) -> (12.5, -15.2), Planter2
  (10.5, -15) -> (3.5, -15), TrashHouse (22.5, -14.5) -> (26, -14.5).

### Fairness
- `arena_contract_check` small (Building-contract path): roster, footprints a street apart, off roads and sidewalks,
  on blocks, inside the Floor, rim at r=34 covered, ring clear, anchor tallest, rooftop marker, sky + 41, exactly two
  roof routes, farthest spawn pairs blocked (props on and off), every marker played, 0 of 120 rounds with a picked
  zone pair in sight (props on and off), welcome-sign / billboard perches see no spawn within 20 m.
- Extra probe (two heights, props on): all 10 spawn pairs, 3 zone pairs and 3 tag-spot pairs blocked.
- Building perches (every upward surface above 1 m with headroom, 1.6 m eye) nearest to each spawn that sees it,
  greybox -> blockout: SpawnA 2.2 -> 2.2 m (Round Bun cap, unchanged), SpawnB 1.0 -> 2.0 m (store roof edge), SpawnC
  2.5 m -> none within 20 m, SpawnD 0.5 -> 0.5 m (Dome Depot band, unchanged), SpawnE 1.4 -> 6.1 m (library parapet).
  No spawn has a perch closer than it had.
- Walkability (ground flood, 0.5 m grid): every ground marker is in the one main component.
- `building_route_check` walks all six real buildings in the arena with a real player.

### Automated results
- Full headless suite (33 scenes, net checks apart): all RESULT: PASS. Fairness reruns on the final layout:
  arena_contract_check, tag_spawns_check, building_route_check, border_smooth_check, city_streets_check,
  street_props_check, floor_contact_check, building_contract_check all PASS. Editor suite 40/40.
- `run_net_check.sh lan` and `run_net_check.sh lobby small`: PASS.

### Open items to carry forward
- Playtest gate (user) before the detail models.
- Signs use the Building sign sizing (up to 8 m wide): the Stinkersons "mailbox" and the yard sign read as big
  facade boards until the detail models place them.
- The gym roof (8 m) is reachable from the school's floor-3 windows; the store, porch and one-floor roofs by mantling.
- Fix round 1: bungalow eaves 4 -> 3 m (flush roof edge, no overhang) so its roof is mantle-reachable; store
  stockroom gap moved to face LotW; SpawnB -> (-27.1, -26); library generator script now in true world frame (collision
  byte-identical). Full suite, covering checks and `lobby small` PASS again.
