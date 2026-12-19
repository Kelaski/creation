# More realistic ragdolls — decisions (2026-12-19)

keter, 2026-12-19: "How could we improve ragdolls and make them more realistic", then "all recommended".
Builds on `2026-12-17-body-animations.md`, which stays: the host simulates one fall for everyone, bodies
block nobody, they burst after 2.5 s, and every weapon keeps its own over-the-top death.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How real | **Believable weight and joints, the weapon deaths as they are.** Rejected: fully realistic, toning those down | keter (recommended); keeps the unique deaths | — |
| How a body falls | **Fading muscles: the joints hold the pose it died in, then let go, the legs first** (`Ragdoll.JOINTS`' strengths, `muscle_time`). Rejected: limp with only the joints fixed (still a sack); balancing and stumbling like GTA IV (far more work, for a body that bursts after 2.5 s) | keter (recommended) | — |
| How hits push | **The part that was hit takes the push and drags the rest; off the middle, it turns the body** (`Ragdoll.hit`). A leg shot sweeps the leg, a shoulder shot spins. Rejected: always the chest | keter (recommended) | — |
| Body detail | **Elbows bend one way, hands and feet are loose parts of their own, limbs stay out of their own body.** Two bodies still pass through each other. Rejected: only the elbows | keter (recommended) | nine deaths at once cost too much |
| Limbs at the death | **They carry on as the clip was moving them** (`PlayerAnimator.motion_now`), read only at the death, so the living cost nothing | keter (part of the recommended fix) | — |
| Muscle style | **C, folds up: the knees and spine give as the body falls** (`Ragdoll.FOLD`, `fold` 1, `muscle_time` 0.6 s). Rejected: a quick limp (A); holding the pose, then limp (B): both tip over like a plank when shot straight on | keter, 2026-12-19 (recommended), from a comparison clip | — |
| Many deaths at once | **At most two bodies are made a tick; the rest wait in the pose they died in, a few ticks at most** (`Ragdolls.BODIES_A_TICK`). Joints are put together outside the physics space, so each is built about once. Rejected: simpler bodies | keter asked for it cheaper, 2026-12-19 | a delayed body is noticed |

## Open / deferred

- The bat's home run and the sniper's top half still fly with their random spin: the hit's place is not used there.
