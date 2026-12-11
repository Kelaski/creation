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
| Abilities against robots | They work as players expect: Hider's cloak makes robots lose you, UAV shows robots on the minimap and highlights them through walls (`2026-12-10-playtest-tweaks.md`), Bubble blocks their hits, Interlink works between teammates. Robots still find a cloaked player who is the last target | Ability choice matters in co-op | playtests |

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

Built as planned: robots are plain server-moved nodes (walk / climb / fall), sent to players'
games as unreliable snapshots 20 times a second and shown interpolated (0.1 s behind); spawns,
deaths and the list for a late joiner go out reliably. Doors (2026-12-09, recommended option):
shut leaves stop robots, and a robot walking into one bumps it open away from itself on the server
(`DoorSystem.bump`: the push lands in the next rollback tick, as a player running into it would);
a leaf already wide open doesn't hold them; robots never climb a leaf. A host
rewind past that tick replays the push with it.

### More calls made during the build, 2026-12-09 (recommended, **not yet confirmed by keter**)
| Question | Went with | Rejected, and why |
|---|---|---|
| Wave size and mix | Wave 1 = 6, +3 per wave, +50% per extra player; runners from wave 2 (15%, +3%/wave, up to 30%), heavies from wave 3 (8%, +3%/wave, up to 25%, at least 1); robot health +8% per wave (`ScrapyardWaves`) | Only more robots per wave: later waves would be the same fight, just longer |
| Robot kinds (stand-ins) | Standard 100 hp / 5 m/s / 20 damage a second; runner 50 hp / 7.5 m/s / 10 per 0.6 s; heavy 300 hp / 3.2 m/s / 40 per 1.4 s. Every robot counts as one kill (a per-kind `score` field exists, unused) | One kind: too flat for the abilities to matter |
| Where a robot enters | A gate no player can see, 0.35 s apart, spread 2.5 m around it; any gate if all are seen | Random gate: robots popping in on screen |
| Breaks | 10 s between waves, 5 s before wave 1 | 10 s before wave 1 too: a wait right after loading |
| Robot body | A 0.3 m capsule for moving (routes baked for 0.4 m), so they fit stair turns; hits use the kind's own size | The routes' 0.4 m: robots stuck at stair turns |
| Hitting robots | Robots are targets of the same weapon code (rays, blasts, near checks for abilities), rewound by the shooter's lag | A separate damage path: every weapon would need its own robot case |
| Dead players | Stay out until the wave is cleared, then come back at a spawn with the loadout they picked; the death screen says "Back when the wave is cleared" | Normal respawns: no pressure to survive a wave |
| Between waves | Everyone's health and magazine refill where they stand; the loadout screen (B) opens alive during a break and the pick starts at once, in place (`Life.request_resupply`) | Picks waiting for the next death: a whole run could pass on one loadout |
| Cloak | Robots ignore a cloaked player unless every living player is cloaked | Robots never find a cloaked player: one Hider could stall a wave forever |
| Kill feed and scoreboard | Robot kills count as kills on the scoreboard and results; a death to a robot shows its kind ("Heavy robot  >  name"; "Killed by a heavy robot" on the death screen) | A separate co-op scoreboard: more UI before playtests say it's needed |
| Map choice | The lobby locks the map to small while Scrapyard is picked (the other sizes are grayed out) | Letting medium/large through: routes and gates are only checked on small |

Piles (2026-12-09, recommended option): each climber gets 25% more climb speed for every robot
climbing below it within 2 m on a wall facing the same way, up to 4 (`RobotSwarm.pile`). So a
bunch on one wall forms a column that pours over the top. Robots still pass through each other;
the pile is behavior only, as decided.

Ammo and loadouts between waves (keter's go-ahead on 2026-12-09 to take the recommended options):
weapon and ability ids aren't rollback state, so a rewind across the tick a break pick lands on
re-simulates the ticks before it with the new kit. It only happens in a break, with no robots
about.

Robot art (2026-12-09, keter's go-ahead to take the recommended options): three hard-surface
models from `assets/source/robots/robots_py/robots.py` (built on the gun helpers): the standard is
an orange oil-drum bot with a TV head, the runner a lime, lean sprinter with spring legs, the heavy
a red furnace brute with wrecking fists. Each is six rigid parts (Body, Head, ArmL/ArmR, LegL/LegR)
with origins at their pivots, swung in code by `RobotView`, so the view needs no skeleton or clips.
Rejected: a skinned rig with baked clips (more work for robots whose joints are rigid anyway).
About 4,500 to 5,800 triangles each. No reference photos were gathered: downloads weren't approved
in that session, so the designs follow the style kit; gather references if they get a second pass.
The heavy's fists reach past its hit capsule (about 0.25 m each side).

Robot hit shapes (2026-12-10; keter: "make their hitboxes accurate"; replaces the 2026-12-09 body
and arm capsules): shots test the robot players see. Each part (body, head, both arms, both legs)
has a few convex hulls that `robots.py` measures from the model's own pieces, at most 1.8 cm
outside them, and writes to `modes/scrapyard/robot_hitboxes_data.gd` (never hand-edited);
`RobotHitboxes` tests rays and the bat's box against them. A shot through a gap misses, as with
players. **Rejected:** one capsule per limb as the player has (these robots are boxes and drums:
corners would stick out or be missed).

- One pose for both: `RobotPose` turns the parts from three numbers (stride, swing, climb) that the
  server moves on, sends in each snapshot (3 bytes a robot) and keeps in its history. Before, each
  game swung the limbs on its own clock, so the server couldn't know where a limb was. The history
  is kept per snapshot and blended as the views blend it, so a fast move (arms going up at a wall)
  is tested as it was shown. The way a climbing robot faces is now the same for shots and views.
- Views are drawn back by the other players' blending buffer too (`RobotSwarm.ease_buffer`), since
  the server rewinds robots by the tick those players were seen at.
- Damage is unchanged: head = the weapon's head damage (a sniper headshot kills), legs = the
  sniper's low damage, body and arms = body. What counts as the head is now the head itself, not
  the top 22% of the robot. `ScrapyardTargets.HEADSHOTS` turns headshots off in one place.
- Grenades and melee still use the kind's whole-body capsule (no change in blast balance).
- The bat hits robots again: its 2026-12-10 rework tested its box against players only.
- `robot_hitbox_check` fires rays at the real meshes and at the shapes in six poses per kind: before,
  36 to 66% of the shots near a robot disagreed with what was seen; now 0.5 to 3.5%, all within the
  outline's last 4 cm. F4 draws the shapes in games run from the editor.

Robot kills and kill bonuses (2026-12-10, recommended option taken, **not yet confirmed by keter**):
a robot kill counts like a player kill for the killer's ability kill bonuses (Cooldown on Kill's
full reset, Reloader, Killstreak; `Combat.credit_kill`). `2026-12-09-cooldown-on-kill.md` doesn't
say. The kill heal stays for player kills only, since it would change how hard waves are.
Rejected: no bonuses from robots (Cooldown on Kill and Reloader would do nothing in Scrapyard).

## Smarter robots, 2026-12-10 (**confirmed by keter**: "all recommendations")

| Question | Chosen, as keter read it | Rejected |
|---|---|---|
| Who sneaks? | Runners only, about a third of each wave, while the rest push the front | Any robot kind can flank |
| Sneak tell | Flankers approach slowly and quietly out of your view, then rev up with a sound and sprint from about 8 m | Silent all the way |
| Target switching | A robot keeps its target until it dies, cloaks or gets out of reach, or until another player damages it or comes much closer, and robots spread evenly across players | Always chase the nearest player |
| Wall climbing | Every kind climbs whenever the wall is shorter than the stairs, heavies slowly, and robots drop onto players below | Heavies never climb |
| Extras | Robots surround you instead of queueing in a line, and runners sidestep when shot from range | Only what keter listed; heavies smashing doors open and blocking doorways |
| Headshots on robots | Same headshot rule as players (as already built) | No headshots on robots |
| When it kicks in | Ramps up: plain robots in waves 1 and 2, flanking and dodging from wave 3 | Everything from wave 1 |

The numbers are exports on `RobotTactics` (`modes/scrapyard/robot_tactics.gd`), all tunable.

Climbing as built (2026-12-10): after the bake, `ScrapyardClimbs` tries a robot-sized body up, over
and down every edge of the walking mesh (1 to 2 s, 6 ms a frame, in the first break; wave 1 waits for it on a slower computer), and
each way found joins the mesh with its cost. The robot follows that exact line, so it can't jam under
an eave. A route is compared with the stairs-only one and the cheaper wins. This replaces heading
straight at the target and climbing whatever is in the way, which is left only for spots off the
mesh. The mesh is baked finer (0.1 m), which joined three rooms that were cut off. No map geometry
changed. `robot_reach_check`: robots get to every spawn spot of the small map within 40 s.

Edge (2026-12-11): the border's collision is not in the players' mask (the motor holds them in by the
circle itself), so robots keep to the same circle. One that is far below the floor all the same is
put back on the routes and counted (`Robot.rescued`, which `robot_reach_check` wants at 0). Off its
route a robot climbs at most 2.5 m above its target, and nothing when its player is in reach.

Sneaking as built (2026-12-11): from wave 3 a third of a wave are runners, and each sneaks in once
(`RobotFlank`). It weighs a few ways round to spots behind the player, by length, meters in the
player's view and not passing close by them; walks there bent over at 4.5 m/s; revs up 0.8 s standing
still within 8 m and out of view (or within 4 m, anywhere); then sprints at 1.25 times its speed for
4 s. Being hit, or 25 s of sneaking, makes it rev up where it is. After that it chases as the others
do. "In view" is 60 degrees either side of the player's aim with no wall between. The pose, and what
it is up to (`Robot.Act`), go out in the snapshots; the hit shapes follow the pose. The rev-up sound
(`robot_rev`) is a placeholder like the other sounds.

Surrounding and sidestepping as built (2026-12-11): from wave 1, robots within 6 m of their player
share the open ground round them evenly (`RobotRing`: 24 sectors, those with floor and no wall in
between), each at three quarters of its reach, so every one can hit. From wave 3 a runner hit from
10 m or more jumps about 2 m to either side (`RobotDodge`: 0.3 s at 9 m/s) where there is floor, at
most every 2.5 s; a sneaking one jumps, then revs up.

Tunable in `RobotTactics`: hold_s, hurt_memory_s, closer_ratio, closer_by, give_up_s, nearer_by,
fight_range, avoid_s (targets); sneak_speed, sneak_max_s, rev_range, caught_range, rev_s,
sprint_times, sprint_s, view_half_deg, seen_cost, round_ring, plan_s (sneaking); ring_range,
dodge_range, dodge_s, dodge_speed, dodge_wait_s (surrounding, sidestepping); wall_detour,
pounce_drop (climbing). In `ScrapyardWaves`: tricks_from, tricks_share. All are estimates.
