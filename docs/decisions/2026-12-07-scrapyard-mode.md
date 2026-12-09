# Scrapyard (robot wave survival) — decisions

A third mode next to free-for-all and tag: players survive waves of melee robots on the small map.
Builds on `2026-11-11-combat.md` (host decides hits, no damage to teammates), `2026-12-02-local-server.md`
(Host always starts a separate server that owns the match) and `2026-12-03-loadout-screen.md`.
User decisions, 2026-12-07.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Name | **Scrapyard** | User | — |
| First version | A playable slice: endless waves that get harder, a wave counter and a score, the existing weapons and abilities. No points, buying, perks or power-ups yet | Enemy AI and navigation are the risky parts; a slice proves them before an economy is designed on top | the slice plays well |
| Rejected: the full Call of Duty style loop from the start | Not now | Too much resting on unproven AI | the slice plays well |
| Rejected: objective defense (Mann vs. Machine) | Not used | A different mode | — |
| Players | Co-op for 1 to 4 through the normal Host lobby; solo is a lobby of one | Host already starts a server that owns the match, so server-run enemies need no second code path | larger groups are wanted |
| Rejected: offline solo with no server | Not used | A second code path | — |
| Enemy behavior | Melee only: path to a player and hit. Variants: standard, a slow tough one (heavy), a fast weak one (runner) | No aiming or weapon logic; numbers pressure a fast player | a ranged robot is wanted |
| Enemy look | Cartoony robots, three models, from a Blender generator | User (over zombies) | — |
| Who runs the robots | **The server.** Players' games only display them (interpolated); robots are not netfox rollback state. Hits on robots are decided by the server like hits on players | Derived from "Players" and the combat record; keeps rollback cost flat as robot counts grow | robots feel laggy to shoot |
| Death | Out until the wave ends, then back for the next wave. The run ends when everyone is dead at once (solo: one life per wave) | Real stakes with no revive system | downed-and-revive is wanted |
| Pacing | Separate waves: kill every robot, 10 s break, the next wave has more and tougher robots. Robot count also grows with the player count | The break is where loadout changes (and later, buying) fit; the wave number is the score | playtests |
| Between waves | Dead players return, health and ammo refill, loadout can be changed | Uses the existing loadout screen; no pickup system in the slice | pickups are wanted |
| Spawns | Fixed entry points around the arena edge (gates in the border fence); each robot uses one out of players' view | Predictable and fair, least new art | drop pods are wanted |
| Roofs and ledges | **The whole map stays playable.** Robots climb walls and stack on each other to reach rooftops and out-of-the-way spots | User | — |
| Stacking | Robots climb any wall on their own, a bit slower than they run. Several on the same wall bunch into a visible pile and the ones on top climb faster. The pile is behavior and animation, not physical standing on each other | Swarm-up-the-wall look with every spot reachable; no lone robot stuck below | true physical stacking is wanted |
| Rejected: true physical stacking | Not used | A lone robot could never reach a roof; largest performance and sync risk (estimate) | — |
| Abilities against robots | They work as players expect: Hider's cloak makes robots lose you, UAV shows robots on the minimap, Bubble blocks their hits, Interlink works between teammates. Robots still find a cloaked player who is the last target | Ability choice matters in co-op | playtests |

## Open / deferred
- Lobby: a third mode beside free-for-all and tag, small map only: **assumed**.
- Score: the wave reached plus kills per player; best wave saved locally: **assumed**.
- Points, buying, perks, power-ups, revives, a ranged robot, drop pods, Steam leaderboards: later passes.
- Wave sizes, robot health, damage and speeds, the cap on robots alive at once: tuned from measurements and playtests.
- Map fairness rules about perches and roof accesses are written for player-versus-player modes; Scrapyard changes no map geometry.

## Build run, 2026-12-09
keter was away and authorized going with the recommended options for this work. Asked in the
thread on 2026-12-09; each line stands until keter says otherwise.

| Question | Went with (recommended, **not yet confirmed by keter**) |
|---|---|
| Lobby | A third mode beside free-for-all and tag, small map only (the assumption above) |
| Score | Wave reached plus kills per player; best wave saved locally (the assumption above) |
| Map | No geometry changes. The edge gates are spawn markers at the border's existing street gates (`CityStreets.gates()`); gate art comes with the art step |
| How robots find their way | A navigation mesh baked on the server from the arena's collision at match start (`ScrapyardNav`) for streets, doorways and stairs; where the walkable route ends short of the target, the robot heads straight for it and climbs any wall in the way. Rejected: run straight at the player and climb everything (robots get stuck under ceilings indoors) |
| Robots alive at once | Cap of 24 to start (an estimate, to be measured); wave 1 has 6, growing per wave and per extra player; the rest of a wave queues at the gates |
| When everyone dies | A results screen (wave reached, kills), then back to the lobby like the other modes |
| Splitting work | Movement, waves and combat in one thread; a separate robot-art thread only once the stand-in robots work |

Not built yet, planned shape: robots are plain server-moved nodes (walk / climb / fall), sent to
players' games as unreliable snapshots about 20 times a second and shown interpolated; spawns and
deaths go out reliably. Doors: robots ignore door leaves in the first pass (to revisit: have the
server open them).
