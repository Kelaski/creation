# Free-for-all spawn line of sight — decisions

User, 2026-12-05: "check all free for all spawns". Free-for-all respawns and joiners took the map
spawn farthest from every living enemy, with no line-of-sight test; tag's respawns already skip
any point an enemy sees (`2026-11-12-tag-mode.md`, "Respawn location"). Builds on
`2026-12-03-ffa-match-flow.md` ("Mid-match joiners": the spawn farthest from enemies).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Pick rule | **Tag's rule on fixed spawns** (`FfaSpawns.pick`, called from `Combat.find_spawn`): a spawn no living enemy sees beats one that is seen; among those, the farthest from the nearest living enemy. If every spawn is seen, the farthest (the old rule) | Same idea as tag's respawns, so both modes agree; the fallback keeps a spawn always available | playtests show spawn kills anyway |
| "Seen" | Tag's test, reused: an enemy within 12 m (`TagSpawns.SEEN_NEAR`), or a clear ray from an enemy's eyes (1.6 m) to 1.0 m above the spawn, past `Combat.MASK_WALLS` | One definition for both modes | — |
| Rejected | A weighted score (distance minus a penalty per enemy who sees the spawn) | Adds a tuning number with no playtest to tune it against; the hard "unseen first" order is what tag does | spawns feel too predictable |
| Scope | Free-for-all and `--teams=2` (teams come from `rules.team_of`). Tag keeps its own `TagSpawns.respawn_point`. Spawn markers are not moved | The small map is the only map in play; moving a marker is a fairness change of its own | — |

## Audit of the small arena's spawns (`tests/headless/ffa_spawns_check`, CHECK_VERBOSE=1)
- No spawn marker sees another at eye height (all 20 directions hidden; 28 to 70 m apart).
- One enemy on any spawn: the pick is unseen. Two enemies on any two spawns: an unseen spawn is
  always left (0 of 10 pairs).
- One enemy anywhere a player can stand (496 points, a 3 m grid, streets and roofs): the old
  farthest-only rule put the respawn in that enemy's sight from 16 points; the new rule from 0.
  Two enemies anywhere: 40 of 122,760 point pairs see all five spawns (0.03%), where the fallback
  applies.
- Exposure (share of standing points that see each spawn): SpawnA 11%, SpawnB 12%, SpawnC 6%,
  **SpawnD 43%** (north corner of the park, the most open), SpawnE 22%. Longest lines 27 to 61 m.

## Later
- `2026-12-10-spawn-anywhere.md` replaces the fixed-marker pick: FFA spawns anywhere on the map. `FfaSpawns.pick` is now only the fallback on maps with no spawn field.
- `2026-12-05-indoor-markers.md` added SpawnF and SpawnG indoors (7 spawns); `ffa_spawns_check` audits all 7.

## Open / deferred
- SpawnD's exposure. The new rule skips it whenever an enemy sees it, so it's picked less, not
  unsafe; moving or covering it is a map-fairness change for the user to call.
