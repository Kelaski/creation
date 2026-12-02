# Player size, doors and window mix: decisions

From the 2026-12-01 playtest. The user answered "go with recommendations".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What shrinks | **Everything, 12% smaller**: model, hitbox, collision capsule, eye heights | A smaller model with the old hitbox or capsule would hit air and snag on gaps that look clear | — |
| Movement numbers | **Unchanged** (speeds, jump heights, mantle and step heights) | The world feels bigger and faster, and the checked roof and mantle routes keep working | routes feel too easy |
| Which doorways get doors | **Exterior and interior** | Room clearing inside buildings | — |
| Door mix | **About 60% working, 25% broken (off hinges, hanging, smashed; never blocking), 15% empty**. Fixed per building, baked like the windows | Learnable, and covered by the fairness checks | — |
| Opening | **Interact key (E)** toggles the door you look at within about 2 m. **Sprinting into a closed door slams it open** (TagRush's door_slam_speed) | Fits a movement shooter | — |
| Swing | **Away from the opener**. A swinging door never shoves a player: it stops against them | — | — |
| Shots | Closed doors **block shots**. **Not destructible** | Destruction needs rollback sync, the same as the deferred glass shattering | glass shattering gets built |
| Round start | **All working doors closed** | Predictable; closed doors only remove sightlines | — |
| Windows | **All six detailed buildings**, about **half open**. Each window rolls on its own (seeded, fixed per build), so open and closed mix across every side. A window that would open a new long sightline onto a spawn or zone stays closed | The playtest: whole sides were open or closed | — |

## Facts decided (not asked)
- Door state is host-authoritative and rewound with the tick by netfox, so replays match. Doors are on `Motor.L_DOOR`.
- Doors are placed from each building's recorded doorway openings (`proud/<model>.json`, kind "door").

## As built (2026-12-01)
- **Interact is F**, not E: E is already Ability. PlayerInput adds the `interact` action at runtime
  when the project's input map has none.
- **Doors:** 27 doorways came out 15 working (16 leaves: the library's are double), 9 broken, 3 empty.
  Joiners predict their own Interact and slam (netfox `enable_prediction` plus `NetworkRollback.mutate`).
  `net_check door` and `door-lag` show zero corrections.
- **Windows:** done on the school only so far: 11 of 23 open. Its street sides face SpawnD, SpawnE
  and TagSpotB, so only the two upper south windows at x 16.3 could open there. The library,
  arcade and bungalow already mix open and boarded windows per side. Open question: give them the
  same per-window roll?
- **Smaller player, open fairness item:** after filtering out grid noise, 12 long sightlines from 6 newly
  standable spots: the Welcome Sign top (SpawnD), the corner store roof edge (SpawnD), the
  Planetarium dome at 40 degrees (TagSpotA), and the house's porch roof (TeamZoneA). The thinner
  capsule fits closer to edges, and the lower eye sees under edges that used to block the line. Not fixed yet.
