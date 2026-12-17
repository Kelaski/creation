# Body animations and deaths — decisions (2026-12-17)

The second half of the animation redo (`2026-12-15-animation-redo.md`): every body clip other players
see. The style stays as decided on 2026-12-08: snappy and exaggerated, readable from far away.
keter, 2026-12-17: "all recommended, but for deaths make serverside ragdolls, that explode in a bloody
scene after 3 seconds".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Order | **In rounds, a clip to approve after each**: running, idle and crouching; then slides, jumps and wall runs; then ability poses. Rejected: everything at once | Worked for the guns | — |
| Deaths | **A ragdoll simulated by the host, the same for everyone, that blows up in a bloody burst after 3 s.** Rejected: a hand-made fall (was recommended), nothing | keter | — |
| Being hit | **A quick upper-body jerk others see**, looks only: aim and hits never move. Rejected: none | keter (recommended) | it hides who is aiming where |
| Stances | **The same legs for every weapon, a different upper body for the launcher and the bat**. Rejected: one body for all; a full set per weapon | keter (recommended); tells them apart from far away | — |

## Open / deferred

- Ragdolls: whether the burst hurts, what the body does to living players, how the blood looks, what you see when you die (asked 2026-12-17).
