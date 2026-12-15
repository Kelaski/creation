---
name: blender-animation-workflow
description: How to make Blender motion look right - semantic phases and critical poses, weight transfer, foot planting, grounded turns, contact IK, hand grips, hinges, sliders and other mechanical motion, and how to review it. Use when creating, fixing or judging player clips or moving props. For the Blender 5.x animation API, loops, baking and retargeting use blender-animation.
license: MIT
metadata:
  source: github.com/ifBars/blender-agent-studio (commit 3f4fc0a), trimmed for this project
---

# Blender Animation Workflow

Make the motion understandable in still critical frames before polishing curves.

This skill is the craft; `blender-animation` is the API and scripts. Read `blender-core` first.

## In this project

- Player clips are pose functions in `assets/source/characters/player_py/player_anim.py`, baked into
  `player.glb` by `player_model.py`. Change the function and regenerate; never key the `.glb` or a
  saved `.blend`. `player_anim_preview.py` renders a contact sheet per clip.
- Decided in `docs/decisions/2026-12-08-player-animations.md`: keyframed, not motion capture; snappy
  and exaggerated like TF2; legs follow travel while the upper body follows the aim; clips are visual
  only and never move hitboxes. The references' realism advice yields to that style.
- Clips play in place: the controller moves the player. Match stride and cadence to the game's speeds.
- Aim bend, leg turn and both arms' IK onto the gun run in Godot (`player/player_pose.gd`), after the
  clip. Don't bake them into a clip as well.
- First-person guns are animated in code: use `first-person-weapon-animation`.

## Humanoid motion

Read [humanoid motion and contact IK](references/humanoid-motion.md). Establish weight transfer,
support phases and gestures before adding IK. When repairing stiffness keep the motion's intent.
Judge full-speed motion separately from contact accuracy. For a large pass, keep a
[review record](references/motion-review-template.md) in the scratchpad, not the repo.

## Define semantic phases

1. Name the start, anticipation, contact, transfer, release, landing, rebound and settle frames that apply.
2. Say which assemblies move and which stay fixed.
3. Identify guides, pivots, contact surfaces and parts that appear or disappear.
4. For mechanisms, read [the mechanical review contract](references/mechanical-animation.md).

## Author motion

- Place pivots on the real hinge or rotation axis.
- Parent rigidly moving parts to one assembly.
- Linear interpolation for mechanically constant motion, clamped Bezier for eased motion.
- Key location and rotation together when a falling or ejected object turns.
- Keep moving parts on their visible rails, sleeves, hinges or guides.
- Compute a rigid attachment from a local anchor transformed by its owner's evaluated
  `matrix_world`. Never rotate a world-space point around the origin in place of a hinge.
- Rebuild or key cables, hoses, pistons and link rods from both evaluated endpoints at every critical
  frame, and assert the endpoint error in numbers before rendering.
- No unexplained teleporting or visibility pops.

## Validate

1. Run `blender-asset-qa` on the source, and `loop_check.py` (`blender-animation`) on cycles.
2. Render every critical frame from at least two useful cameras and open the images.
3. Watch the whole action at normal speed when timing matters. If you could only see frames, say so.
4. Check continuity and speed, contact and penetration, weight, impact, rebound and settling,
   attachment to guides, and the silhouette from a distance.
5. Run `player_anim_check` and `player_model_check`, then look in the game with
   `tests/tools/player_anim_shots`.

Surviving export doesn't make an animation good.
