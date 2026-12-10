# Spawn clearance — decisions

Coordinator brief for keter, 2026-12-09: no spawn (FFA farthest-spawn picker, Tag, Scrapyard,
respawns, all three arenas) may place a player overlapping walls, props, furniture or another
player. Builds on `2026-12-05-ffa-spawn-sight.md` (FFA pick rule) and `2026-11-12-tag-mode.md`
(tag respawns). Neither pick rule changes; this only filters where they may put someone.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Test | `SpawnClearance.is_free`: tag's standing capsule (0.42 m radius, 1.75 m tall, 7.5 cm off the floor; the player's is 0.334 x 1.584) against `Combat.MASK_WALLS` | One test for every mode; tag's respawns already used it | a new player size |
| Other players | A spot within 1.2 m (and 2 m in height) of a living player, or of a spawn just handed to someone else, is taken (`SpawnClearance.is_occupied`; `Combat.occupied_points`). Combat claims each spawn it hands out until it lands (lead + 1 s), so two respawns on one tick, or Scrapyard's wave revival, never share a spot | Players pass through each other, so nothing else stops two spawning inside one another | — |
| Runtime safeguard | **Nudge, then skip** (`SpawnClearance.settle`): a blocked or taken spot moves to the nearest free floor within 3 m that a straight line from it reaches past no wall; if none, that spawn is dropped from the pick. If every spawn drops, ignore other players; if still none, the raw list | Keeps the FFA/tag pick rules as they are and always finds a spawn | — |
| Rejected | Spawn anyway and let physics push the player out | Depenetration can shove through thin walls or into the void, and differs between host and clients under rollback | — |
| Rejected | Only fix markers, no runtime check | Markers are static but players, dropped tags and new props are not | — |
| Marker audit | `tests/headless/spawn_clearance_check`: every Spawns marker, every TeamZones ring for a full team of 6, and tag respawns sampled over the map, on all three arenas | Fails the build on any bad spawn | — |

## Audit result (before the fix)
- Small arena **SpawnE** stood inside the bus stop's collision (every other marker on all three
  arenas, every team zone ring and every sampled tag respawn was clear). Because it was inside a
  collider, every line-of-sight ray to it was blocked, so `arena_contract_check`'s perch and
  wall-top checks passed it without really testing it.

## SpawnE's new place (proposed; keter's call)
- Every street spot within 6 m of the old one is seen from a perch or wall top within 20 m
  (459 spots tried on a 0.5 m grid): the old spot was only "hidden" because it was inside the bus stop.
- Moved to **(13.5, 0.05, -21)**, the library's lit ground floor, 5.5 m from the old spot: the
  nearest spot that passes the capsule test and every `arena_contract_check` rule (perches, wall
  tops, indoor-marker rules). Long sightlines onto it (`sightline_probe`, 20 m+): 199 at offset 0
  and 226 at 0.5, down from 548 and 639, but 169/194 of them come from new directions (west,
  through the library's openings), since the old lines all ended inside a collider. No other
  marker's lines changed.
- Rejected: 1 m east of the bus stop (135 lines but seen from the Arcade and Bungalow roofs within
  20 m), moving the bus stop (adds lines onto TagSpotA/B and TeamZoneA).
