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
| View model hold | **Counter-Strike close hold**: low right, grip at about 0.63 of the half-width across and 0.8 down, muzzle turned in towards the crosshair; the stock runs past the camera, only a sliver in view | User, 2026-12-02 ("I should barely be able to see the stock") | hands arrive |
| Clipping rule | A gun may reach past the camera, but is **never seen cut by the near plane**: no triangle inside the view in the 1 cm beyond the near plane, at any pose, FOV 100/106/126 and 16:9 or 21:9 (`WeaponModel.clips`, ViewModel pushes the gun out along the view each frame; `view_model_clear_check`). The near plane itself is unchanged (0.05) | User, 2026-12-02 (replaces "whole gun in front of the eye") | — |
| Sniper scope | **Full-screen scope as Counter-Strike's AWP**: aimed in, the gun hides, the camera zooms by `zoom` and the HUD draws the scope. After a shot and through the reload the scope drops (`PlayerWeapon.ads_blocked`, so the shot spread is the hip one then) and comes back by itself if aim is still held | User, 2026-12-02 | — |
| Launcher drum | One chamber per shot, turned visibly over the time between shots (from 10% of it, a touch past at 72%, home by 85%); a chamber sits at 12 o'clock on the bore; one yellow and five white stripes show each step | User, 2026-12-02 | — |
| Empty shotgun reload | From 0 shells the shotgun reloads all 6 at once in 4.5 shells' time (`WeaponStats.empty_reload_rounds`), and cannot fire or be cancelled until it ends; with 1-5 shells it still loads shell by shell and firing cancels it | User, 2026-12-02 | — |
| Sights | Front post, bead or blade tip only (no rear frames); the launcher keeps its ladder with a notch cut in its own plate | User, 2026-12-02 | — |

## Open / deferred
- First-person hands and arms: the player character pass.
- Ability models (UAV, grapple, bubble...): not part of this pass.
