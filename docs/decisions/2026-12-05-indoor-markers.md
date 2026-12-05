# Indoor spawns and tag spots — decisions

User, 2026-12-05: "allow tag and players to spawn in buildings". **Reopens** the "Markers vs.
buildings" row of `2026-11-13-city-buildings.md` (markers at street level or on rooftops, never
inside a room). Small arena only, the only map in play.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How | **Add indoor markers; keep every street marker** (user's pick on the decision card). Rejected: moving existing markers indoors (fewer outdoor choices), or only lifting the rule (no change in play) | More variety, and no street marker that already passes the fairness checks gets worse | playtests |
| Markers added | `SpawnF` in the School (9.5, 6), `SpawnG` in the Library (14, -30), `TeamZoneD` in the Bungalow (23, -23.45), `TagSpotC` in HouseNorth (5.8, 26.2). All on the ground floor. Counts now 7 spawns, 4 team zones, 4 tag spots | Picked from a scan of every ground-floor point of all six buildings: the fewest lines from where players stand, sees no other marker, fills a gap in the spawn spread. CornerStore and Arcade were left out (too exposed, or next to an existing spawn) | — |
| What an indoor marker must be | `arena_contract_check`: floor right under it, a ceiling over it, room for a standing player, at least 0.5 m off the walls, and an interior light (`tod_interior`) of that building within 10 m, so it's a lit room. It still passes every existing marker rule (perch and wall-top sightlines, farthest-spawn cover, tag zone picks) | The old rule's worry was that the line-of-sight and clearance checks assumed open air; walls only make those rays more blocked, and the new checks cover clearance | — |
| Fairness | Sightline probe diffed against main at `offset=0` and `offset=0.5`: **no new long line** onto any marker. A first School spot (10.5, 6) added lines from the street at x 19, z 26 through the windows and was moved | Map fairness rules | — |

## Audit (`ffa_spawns_check`, CHECK_VERBOSE=1)
- No spawn sees another. One enemy on any spawn, or two on any pair (21 pairs), always leaves an
  unseen spawn.
- SpawnF is seen from 3% of standing points and SpawnG from 5%, both within 12 m at most.
- Two enemies anywhere: 0 of 122,760 point pairs see every spawn (0.03% with the 5 street spawns).

## Open / deferred
- Medium and large arenas keep their markers outdoors (their legacy Shell buildings still fail an
  indoor marker in the check). Their own pass decides.
- SpawnD stays the most exposed spawn (43%), as in `2026-12-05-ffa-spawn-sight.md`.
