# Grenade blast — decisions

keter: "we need to make the grenade explosions AWESOME". Three looks were sketched (commit d08d466f) and shown as
clips. Pictures of what was built: `tests/tools/look_test/blast_shots.tscn`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| The look | **A, the fireball, made more cartoony**: a white flash, then chunky round billows in flat cream, yellow, orange and red that break up into small curls of flame, with sparks, scraps of tin, a short pressure wave and a scorch mark (9 s). The others sketched: B shockwave and dirt, C burning scraps | keter, 2026-12-18, shown all three: "a bit more cartoonish, tune down the smoke a bit, we don't need it obscuring vision". Read as being about A, the one recommended | keter meant B or C |
| Smoke | **Almost none**: a few small pale puffs that rise and go, a little dust along the ground. Fire shrinks away instead of turning into smoke. A player right behind a blast is hidden for about 0.17 s, and the view is clear after about 0.27 s | keter: "we don't need it obscuring vision" | — |
| How | `BlastFx`: puffs, sparks and scraps are one `MultiMesh` each, flown in the shaders from how they were thrown. Render-only: nothing in rollback, nothing sent. Rejected: `GPUParticles3D` (a node per layer, and its own simulation to start for every blast) | CLAUDE.md: render-only stays out of rollback | — |
| Screen effects | **None**: no hit-stop and no camera shake | multiplayer; keter's camera rules | keter asks |
| Sound | A sharp crack, a deep punch, a rumble and tin raining down; as loud as before (the "gun" group) | still a synthesized placeholder | the ElevenLabs pass |
| Cost | Six blasts in one frame, filling the view: about 0.35 ms more frame time and 1 ms more GPU time, worst frame 4.7 ms (keter's PC, 1080p, `blast_shots --only=cost`). The map warm-up draws one, so the first doesn't compile shaders | many at once must not stutter | a slower PC shows it |
