# Spawn anywhere — decisions

User, 2026-12-10: "Players can spawn anywhere on a map including in buildings, but check if a player
is looking at them and have it spawn far away from players, especially on the tag mode. players
obviously cant spawn in walls or props." Why: movement is enough to get a player from wherever they
spawn to where they need to be.

**Reopens** `2026-12-05-ffa-spawn-sight.md` (FFA picks one of the fixed Spawns markers) and the
"Respawn location" row of `2026-11-12-tag-mode.md` (tag respawns near the runner or teammates).
Keeps `2026-12-09-spawn-clearance.md` (capsule test, other players, nudge then skip) as the last
filter on every spot.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope | FFA respawns and joiners, and tag respawns and joiners, share one picker. Tag's round starts keep their team-zone markers and pairing | One rule for "is this spot safe"; round starts stay fair and mirrored | — |
| Tag pull | **None**: a tag respawn no longer starts near the runner, the nearest hunter or teammates | User decision, 2026-12-10 | playtests |
| Candidate points | Generated from the map itself when it loads (host only): its floor scanned on a grid, every floor of every height, kept if a standing player fits (`SpawnClearance.is_free`). Rejected: a nav mesh (no map has one; a bake step every time a map changes) and more hand-placed markers (break with every redesign) | Works on any map with no setup, including the small-map redesign | — |
| Roofs | **Allowed** (user's pick over the recommended "no roofs") | User decision, 2026-12-10 | playtests show roof spawns as perches |
| "Looking at" | An enemy whose view (a 100° cone round where they aim, by yaw) holds the spot with a clear line from their eyes, at any range; or any enemy within 12 m, whichever way they face | Matches "looking at"; frees the spots behind people; the 12 m bubble stops spawns at someone's back | playtests |
| Which safe spot | A random pick among the 10 unseen spots farthest from the nearest living enemy | Far from everyone without always the same corner (camping) | spawns feel predictable or too close |
| Far from whom | Living enemies only; teammates only may not overlap you | A teammate isn't a threat; FFA has only enemies | — |
| Tag extra | No spawn within 40 m of the tag (held or on the ground), either team, on top of the rest | The tag-specific unfair spawn is one on the objective | playtests |
| Nothing safe | The spot seen by the fewest enemies, then the farthest. If the 40 m tag rule leaves nothing, it is dropped | Always respawn on time | — |

## Build notes (implementation choices, reported to the user)
- Pattern: two small `RefCounted` classes, `SpawnField` (the floor scan, built once per map on the
  host) and `SpawnPicker` (the pick rule, pure, testable headless), called from `Combat.find_spawn`
  and `TagMatch.respawn_point`. Rejected: growing `FfaSpawns`/`TagSpawns` separately (two copies of
  one rule) or a spawn autoload (global state present in menus too).
- Which floor counts: hits on floor layers (`L_FLOOR`, `L_SOLID`), not furniture or props
  (`L_WALL`), facing up, inside the arena's floor radius, connected by walking (or a roof open to the
  sky) to where the map's spawn markers stand, so sealed rooms and spots past the border are left out.

## Open / deferred
- Tag joiners during the PREROUND freeze: **assumed** they still start near their team (the old
  tag rule), since everyone else stands at their team's zone then.
- The Spawns markers stay in the maps: they seed the field's walking reach, and `MapWarmup`, the
  map checks and maps with no field (TestArena, unit tests) still use them.
- The field takes about 0.1 s to build on the small map (0.3 s medium, 0.7 s large), on the host
  under the loading cover.
