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
| What the burst does | **Looks only, it hurts and pushes nobody.** Rejected: a blast that does damage (every kill would leave a bomb behind) | keter (recommended) | — |
| Bodies in the way | **Players and shots pass through them; shots and blasts still throw them around.** Rejected: solid bodies (cover) | keter (recommended) | — |
| What you see when you die | **The camera pulls back and watches your own body until it bursts.** In free-for-all the 3 s respawn comes as it bursts. Rejected: the view staying where you died | keter (recommended) | — |
| How the burst looks | **The body comes apart into arms, legs, torso and head in the player's color, blood trailing behind, splats on the floor and walls** (sketch B). Rejected: a cartoon ball of blood with bones (A), only chunks and streaks (C) | keter, 2026-12-17 | — |
| Turning the blood off | **It can't be turned off.** Rejected: a setting that swaps it for scrap and dust (was recommended) | keter | — |
| Unique deaths | **Each weapon kills in its own way, plus random variation** (direction, spin, blood), and over the top: "a shotgun to the body would explode them into bits. and so on". Rejected: random variation only | keter, 2026-12-17 (recommended, "but more crazy") | — |
| Which headshots destroy the head | **The sniper's blows it up, the bat's knocks it off whole**; other headshots leave it on. Rejected: every headshot | keter (recommended) | — |
| When the burst comes | **2.5 s after the death**, so you see your own before a free-for-all respawn. Rejected: 3 s | keter (recommended), changes the 3 s above | the respawn time changes |

## Open / deferred

- How long stains stay: **assumed** about 10 s, then they fade.
- How the sniper's head explosion looks: sketches shown to keter 2026-12-17, waiting for a pick; nothing is built before it.
- UAV and Bubble had no body motion: **assumed** the left arm thrown up at the sky, the same length as the Magnet gesture. Waiting for keter's look at the round 3 clip.
- Hit jerk and stances: **assumed** the strength (`PlayerPose.jerk_deg`, `snap_deg`), drawn only: the hitboxes stay put while the body leans. The launcher hangs at the hip, the bat sits over a coiled chest. Waiting for keter's look at the round 4 clip.
