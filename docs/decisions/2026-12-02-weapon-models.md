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
| View model hold | **Counter-Strike close hold**: low right, grip at about 0.63 of the half-width across and 0.8 down, 0.11 m out (a quarter closer than before), muzzle turned in towards the crosshair; the stock runs past the camera, only a sliver in view. The gun keeps the same distance standing, sprinting (FOV 106) and sliding: no push, only the bob moves it | User, 2026-12-02 ("I should barely be able to see the stock"; "running with the AR pushed it forward") | hands arrive |
| Aiming distance | **Right up to the eye**: the rifle and shotgun's rear sight 3.5 cm from the eye, the launcher's 4 cm (the closest its kick allows), all set in `WeaponModel.ADS_RELIEF`; the sniper stays at 7 cm (its scope takes over); stock out of view. Aimed, the kick turns the gun about its rear sight, so the muzzle climbs without the sight swinging into the eye | User, 2026-12-02 ("bring the weapon a lot closer, not the Sniper or Bat"; replaces the 7 cm for all) | — |
| Bat aiming | **The bat cannot aim** (`PlayerWeapon.ads_blocked`): no zoom, no ADS spread | User, 2026-12-02 | — |
| Chest carry | Moving on the ground **carries the gun to the chest, as sprinting in Call of Duty**: pulled in, muzzle pointed down and well across to the left, canted (`ViewModel.chest_*`), fully at run speed. Firing, aiming or reloading drop it straight back to the hip (for 0.45 s after a shot); not sliding, in the air, or for the bat | User, 2026-12-02 ("pull the gun to their chest, like sprinting in CoD"; replaces the straight pull-in) | — |
| Launcher top | The top strap is a solid bridge: a foot on the frame, just clear of the drum's swing, onto the barrel; the rear notch sits on a block on the strap and the front blade stands in a U guard on a post clamped round the barrel. Small pieces keep their shape (bevel at most a quarter of their thinnest side) | User, 2026-12-02 ("the sight seems to be floating") | — |
| Clipping rule | Your own gun draws with **its own depth range** (`player/view_model.gdshader`, the "clear depth before the view model" trick): the near plane never cuts it and it draws over walls, so it never sinks into one. No triangle within 1.5 cm of the eye at any pose; the transform is the same at every FOV, screen shape and movement state (`view_model_clear_check`). Replaces the per-frame push | User, 2026-12-02 (moving must not shift the gun) | hands arrive |
| Bat hold | **Raised, near upright**, tilted back and out to the right, grip low right; the swing sweeps down and across from there and the twirl starts and ends upright | User, 2026-12-02 ("like actually holding and swinging it") | — |
| Movement bob | **Tiny and responsive**, ViewModel only: a figure-eight step bob of about 6 mm up / 4 mm across at run speed, faster with speed; sprint tilt, landing dip, jump lift, look sway; damped sliding or in the air, a fifth when aimed, off when scoped; every amplitude an `@export` | User, 2026-12-02 | — |
| Clean model build | **No z-fighting and no moving part through the body**, checked by `assets/source/weapons/weapons_py/audit.py` (0 for every gun). Cut-outs are one carved surface (exact Boolean through the depsgraph, `carve`), not piled pieces: the sniper's bolt housing, port and J-slot | User, 2026-12-02 ("make it flush and clean") | — |
| Sniper scope | **Full-screen scope as Counter-Strike's AWP**: aimed in, the gun hides, the camera zooms by `zoom` and the HUD draws the scope. After a shot and through the reload the scope drops (`PlayerWeapon.ads_blocked`, so the shot spread is the hip one then) and comes back by itself if aim is still held | User, 2026-12-02 | — |
| Launcher drum | One chamber per shot, turned visibly over the time between shots (from 10% of it, a touch past at 72%, home by 85%); a chamber sits at 12 o'clock on the bore; one yellow and five white stripes show each step | User, 2026-12-02 | — |
| Empty shotgun reload | From 0 shells the shotgun reloads all 6 at once in 4.5 shells' time (`WeaponStats.empty_reload_rounds`), and cannot fire or be cancelled until it ends; with 1-5 shells it still loads shell by shell and firing cancels it | User, 2026-12-02 | — |
| Sights | Front post, bead or blade tip only (no rear frames); the launcher keeps its ladder with a notch cut in its own plate | User, 2026-12-02 | — |

## Open / deferred
- First-person hands and arms: the player character pass.
- Ability models (UAV, grapple, bubble...): not part of this pass.
