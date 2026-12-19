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

## Open / deferred

- Muscle style: keter picks from a comparison clip. A quick limp (`muscle` 0.6, `muscle_time` 0.25), B holds the pose, then limp (1.0, 0.45), C folds up at the knees and spine (1.0, 0.6, `fold` 1; recommended: A and B still tip over like a plank when shot straight on). Until then the code runs B.
- The bat's home run and the sniper's top half still fly with their random spin: the hit's place is not used there.
