# Weapon models — decisions

Replaces the placeholder boxes (`player/weapon_placeholder.gd`), per `2026-11-11-combat.md` row
"Models" (placeholders until the weapons feel right). User, 2026-12-02: all recommended answers.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Style | **Chunky cartoon guns, TF2-like**: exaggerated, readable shapes, with a few silly decayed-Poopville touches (duct tape, stickers, dents). Not joke props, not realistic | User (Q1 A): matches the art direction and keeps each gun readable | — |
| Identity colours | Each weapon keeps its colour (rifle blue, shotgun orange, sniper green, launcher red, bat tan) as a **painted accent part** | User (Q2 A): what an enemy holds reads at a glance | — |
| Moving parts | **Separate named parts moved in code**: shotgun pump racks, rifle magazine drops on reload, sniper bolt cycles, launcher drum turns. No rigs or animation files | User (Q3 B) | real animation is wanted |
| First-person hands | **None for now**; added with the player character so they match it | User (Q4 A) | the player character pass |
| Grenade round | **A real model** replaces the sphere | User (Q5) | — |
| Pipeline | A Python generator per weapon set in Blender (like the buildings), exported as `.glb` into `res://assets/models/weapons/`; never hand-edit the export. One model serves first person and the gun others see; a `Muzzle` empty marks the barrel tip; guns point along -z. The bat-kill thrown gun uses the victim's real model | Decided from the answers and CLAUDE.md's asset pipeline | — |

## Open / deferred
- First-person hands and arms: the player character pass.
- Ability models (UAV, grapple, bubble...): not part of this pass.
