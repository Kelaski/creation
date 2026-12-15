---
name: first-person-weapon-animation
description: Author, tune or review first-person weapon animation in this game - hip holds, reloads, bolt/pump/drum cycles, sway, bob, recoil kick, sprint lowering, landing dips. Gun-first authoring order, reload anatomy, procedural layers with stated interpolation, feel-bug method, review checklist. Use for any change to WeaponModel tracks, ViewModel motion or ViewHands holds, and when a new or rebuilt gun needs its animations.
license: MIT-0
metadata:
  source: github.com/TayHD/game-agent-skills (v0.2.0, commit 646bdca), adapted from Unreal to this project
---

# First-person weapon animation

The weapon carries every action. Hands, camera and sound follow it.

Decision files win over every number here. Read first: `docs/decisions/2026-12-14-view-model-hold.md`,
`2026-12-13-aiming-view-model-standards.md`, `2026-12-09-recoil-pattern.md`, `2026-12-09-ak-balance.md`
(the AR has no visual recoil), `2026-12-03-view-hands.md`, `2026-12-14-fov-horizontal.md`.
Numbers marked "start" are the source author's starting points for a realistic shooter, not measured
in this game: try them, then tune by eye. Every gun is tuned and checked on its own.

## Where things live

| Thing | Place |
|---|---|
| Gun mesh, pivots, moving parts, `Muzzle` / `SightRear` / `SightFront` empties | each gun's own generator `assets/source/weapons/weapons_py/<id>.py` (never edit the `.glb`); every moving part and how it moves: `docs/art/weapon-parts.md` |
| Hip hold, sprint pose, aim relief, aimed FOV, size | `player/weapon_model.gd`: `HIP`, `LOWERED`, `ADS_*`, `VIEW_SCALE` |
| Reloads | same file: `RELOAD` (whole reload; `<id>_tac` when a round is still chambered), `ROUND` (per shell or grenade), `FULL` (from empty), `HOLD` (the tilt kept while loading) |
| Pump, bolt, charging handle between shots | `CYCLE`, on the share of the time until the next shot |
| Shot kick | `PUNCH`, `HIP_KICK`, and `ViewModel.kick_*` |
| Hands (two work gloves: `ViewHands.GRIPS` says how each turns and closes) | `HAND_REST` and each track's `"hands"` windows: [from, to, part, offset, grip] |
| Bob, sway, landing, lean, jolt | `player/view_model.gd` `_bob_and_sway`, `_lean_and_jolt` |

- Keys are `[t 0..1, position offset (m), rotation offset (degrees)]` on the action's own progress, so
  the animation always lasts exactly as long as the gameplay action. Keep it that way: never run a
  second clock beside it. To convert the frame counts below, `t = seconds / reload time`.
- `_sample` eases with `smoothstep` between keys, so **the part stops at every key**. Put keys where
  motion should pause or turn; an extra key in the middle of a sweep makes it stutter.
- `player/world_model.gd` poses the gun others see from the same tables. A change here changes
  third person too: check both.
- All of this is render-only. It reads rollback state and writes none; aim and hits never move with it.

## Authoring order

1. **Measure the reference first.** Use the gameplay clips in Kelaski/creation-reference
   (`animation/video`). Write down each phase's time. Study timing; never copy a clip.
2. **Key moments only.** Block hold, grab, strip, carry, insert, seat, bolt, return, and look at them
   as stills from the player's camera before refining. A bad pose seen in one still must not cost a
   full pass.
3. **Gun path first.** Settle the gun's own path and timing (`"gun"`) before any part or hand moves.
4. **Parts, then hands.** Each hand window names the part it holds, so the hand rides the part. Move
   the part, not the hand. Check the frames where a window starts and ends: the hand must not jump.
5. **Overshoot and settle last**, so a timing change never means redoing polish.

## Reload anatomy

Starting values; a fast cartoony game will often want them bigger and shorter.

1. **Stick, then breakaway.** After the hand grips the magazine it stays seated for a beat (start
   0.07 to 0.1 s), then breaks free fast (0.03 to 0.07 s) and eases out.
2. **Counter-force on the gun.** At the breakaway the gun kicks 0.4 to 0.8 cm and 1 to 2 degrees toward
   the support side and settles in about 0.13 s. Mirror it at the seat: a 0.5 to 1 cm dip, then settle.
   `_SEAT_KICK` / `_SEAT_TURN` are the shotgun's version.
3. **Arrivals overshoot.** Magazine into the well, bolt home, pump home: 0.2 to 0.4 cm past along the
   arrival direction, never through a surface, settled in 0.03 to 0.07 s.
4. **Magazine swap.** Hide and show (`"hide"`, `"show"`) only while the part is off screen at every
   Weapon FOV (60 to 90). Prove it by looking at the frames on both sides of the window.
5. **Empty and tactical variants** share the carry and differ at the bolt or handle.
6. **The hit lands on the gameplay moment.** The seat kick, the sound and the ammo counter tick agree.

## Procedural layers

State the interpolation of every layer. New code uses a closed-form critically damped spring (set by a
half-life) or `1.0 - exp(-rate * delta)`, and an under-damped spring where overshoot is designed. Never
a per-frame `lerp(a, b, rate * delta)`: it changes with frame rate. Where existing code does that,
leave it unless the task is that layer, and say so.

| Layer | Interpolation | Start |
|---|---|---|
| Look sway (the gun trails the view) | critically damped spring | half-life about 0.10 s, capped at a few degrees, about 0.3 of it aimed |
| Walk bob | phase from speed, never reset | about 1 cm; sprint widens it sideways |
| Shot kick | position and rotation springs | peak within one frame, 90% back by 0.2 s (position) and 0.33 s (rotation) |
| Lowering for sprint | spring | in 0.2 s (decided); back up at once for fire, aim and reload |
| Landing | dip plus settle, scaled by fall speed | deepest near 0.13 s, no bounce |

- The view stays nearly still; motion lives on the gun. Already decided here: no head-attached
  camera, no view kick on jumps, and nothing that pumps the view hop after hop.
- Blends overlap and carry their speed. No instant switches, unless a decision asks for a snap.
- **Bob clock:** drive the phase from smoothed speed. Re-timing it on a footstep or state change makes
  the bob race for a second on walk-to-run changes, which shows only in first person.
- Aimed, the sight stays on the view axis while walking.
- A hip shot never lifts the barrel over the crosshair (decided).
- Respect `GameSettings.camera_motion` in anything that shakes or jolts.

## Feel bugs: reproduce before tuning

1. Get the view (own gun or another player's), the moment, and keter's words for what is wrong.
   If the note is ambiguous, restate it as which part moves which way.
2. Trace that one value frame by frame at that moment before changing anything.
3. Fix, then compare with the version before. If it isn't clearly better after one round, show keter
   both instead of tuning on. Passing numbers don't close a feel bug; keter's eye does.

## Approved work

- What keter approved is the bar. Compare every new take with it, and if the new one is worse, go
  back to the approved one first and then fix small.
- Don't retouch an approved gun while working on another.

## Checklist

- Headless: `view_model_clear_check`, `view_model_motion_check`, and for the shotgun
  `shotgun_reload_check`; add a check for a new gun's own reload, failing first.
- Pictures (through `tools/run_background.sh`, 1920x1080): hip, aimed, sprint, and each key moment of
  each reload, at Weapon FOV 60, 70 and 90. `tests/tools/view_hands_shots` shows the hands.
- Nothing pops at a window's edge; no part or hand passes through the gun's skin; hands touch what
  they hold; muzzle under the crosshair at the hip.
- The same action seen on another player (`tests/tools/player_anim_shots`).
- Other guns unchanged.
