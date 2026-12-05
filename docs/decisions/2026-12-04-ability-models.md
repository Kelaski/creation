# Ability models — decisions

Follows `2026-12-02-weapon-models.md` (Open / deferred: "Ability models (UAV, grapple, bubble...): not
part of this pass"). User, 2026-12-04: all recommended answers.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Which abilities | **Only the five with a real object**: Grapple (hook and rope), Bubble (the shield), UAV (a drone), Magnet (a horseshoe magnet), Rocket Jump (a rocket pack). Warp, Phantom, Hider and Interlink stay as they are; passives get nothing | User (Q1 A): the other four are shader/particle work, better as their own effects pass | the effects pass |
| Who sees them | **Everyone.** Others see your hook, rope, drone, magnet and rocket pack; in first person your left ball hand leaves the gun to throw the hook and hold the rope or the magnet, at the same spot on the left of your view whatever you hold (`ViewHands.VIEW`: the bat is held tilted, so a spot on the weapon put the hand on the right) | User (Q2 A): a fair tell for enemies, and the left hand gets a job; 2026-12-04: "Using abilities with the bat make the hand go on the Right hand side" | — |
| UAV | **A small cartoon drone** rises above you and hovers there while the pulses go out, then flies off. Cosmetic: it can be seen but not shot down | User (Q3 A): reads at a glance; giving away roughly where you are is a fair price for wallhacks | drones should be destructible |
| Grapple | **A chunky claw hook on a taut rope** from your left hand (the rope only ever shortens, so a straight line is always right) | User (Q4 A) | — |
| Bubble | **A soft rim-lit cartoon bubble that flashes on each hit** (the hit events already reach every game). No cracks: the shield's health is the host's alone | User (Q5 A) | shield health is sent to everyone |
| Colors | **Each ability has its own accent color**, as each weapon does: grapple teal, UAV purple, magnet red with steel tips, rocket pack yellow, bubble cyan | User (Q6 A): which ability is coming reads at a glance; team color is already on the bean | — |
| Pipeline | As the guns: a Python generator (`assets/source/abilities/abilities_py/abilities.py`, reusing the weapons helpers) builds each model in Blender and exports `.glb` into `res://assets/models/abilities/`; never hand-edit the export. The bubble is a shader sphere made in Godot, not a model. Everything is drawn from state that is already rewound (`AbilitySlots` view state) or from the host's hit events, so nothing new enters rollback | Decided from the answers, CLAUDE.md's asset pipeline and rule "render-only stays out of rollback" | — |

## Open / deferred
- ~~Warp, Phantom, Hider and Interlink visuals: the effects pass.~~ Done: `2026-12-05-ability-effects.md`.
- Ability sounds: the sound pass.
