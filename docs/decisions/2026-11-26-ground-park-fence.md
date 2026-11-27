# Ground, park, doors and fence: decisions

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Arena ground | **Patchy grass**, not dirt. Grass broken by worn bare patches and dirt where people walk, at edges and under clutter. The horizon ground's earth band follows it (lawn edge) | User, 2026-11-26 | — |
| Park | **Decorated**: flower beds, hedges, lamp posts, benches, bins, a gazebo or playground, picnic tables, statues and bushes, around the existing paths and fountain | User, 2026-11-26: "that area is empty" | — |
| Park fairness | Decoration is mostly low or walk-through. Anything solid passes the perch, spawn-sight and route checks. No new perch over a spawn | Existing fairness rules | — |
| Doors | **No object may block a doorway.** A headless check covers every door of every building: a clear walkable corridor at least player-wide, 1.5 m deep on both sides | User, 2026-11-26: objects block doors in some houses | — |
| Fence border | **Solid**: an opaque perimeter wall at the current fence height, with solid gates. It replaces the see-through fence look in all three arenas. Collision is unchanged: the wall-rideable border up to the sky ceiling | User, 2026-11-26. Reopens `2026-11-16-border-fence.md` "Fence look" | — |

## Accepted exceptions
- house_north front door: the stair foot sits about 1 m inside the wall, which is a normal stair hall. Stairs up to a door are not a blocker, as long as each step is within slide_step_max (door_clearance_check).
- Small park has no picnic table. From all 7 spots tried, its top or seats saw a spawn, so it would add a new spawn sightline. The medium and large parks keep theirs.
