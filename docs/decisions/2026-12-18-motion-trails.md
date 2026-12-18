# Motion trails (bat swing, dash, Warp, grenade) — decisions

Follows `2026-12-05-ability-effects.md` (Warp keeps its afterimage, echoes, sparkles and ring). Four looks were
sketched in the game (`trail_sketch` in commit d6c0c3ff) and shown to keter. Pictures of what was built:
`tests/tools/look_test/trail_shots.tscn`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| The look | **A, the clean ribbon**: a soft, see-through streak, white-hot at the head, fading along its length. Rejected: B cartoon smear (solid color, ink outline), C dust and smoke, D speed lines | keter, 2026-12-18: "I think A, we dont need to lean so heavily into the cartoony aspect" | — |
| Who gets one | Your own bat swing and everyone else's; two thin ribbons off the shoulders of another player's bat dash; Warp's streak (same length of time, still violet); every grenade | As sketched | — |
| Colors | The player's own body color on the bat and the dash, violet on Warp, orange on the grenade | Tells you whose it is | — |
| How | Godot 4.8 `Trail3D` (`MotionTrail`), fed in-between points along a curve each frame so a fast arc stays round at any frame rate. Render-only: nothing in rollback, nothing sent. Rejected: `GPUParticles3D` trails (a fixed simulation rate facets a 0.1 s swing) | CLAUDE.md: render-only stays out of rollback | — |
| Cost | Eight players swinging at once: about 0.3 ms of frame time, nothing measurable on the GPU (keter's PC, 1080p, 2026-12-18, `trail_shots --only=cost`). The map warm-up draws each kind once, so the first swing doesn't compile shaders | Deaths and bursts were tuned the same week; trails must not undo it | a slower PC shows it |
