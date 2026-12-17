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
| Turning the blood off | **A "Show blood" setting (General > Gameplay), on by default.** Off: no drops, stains or wet sound, and the cut ends are gray; bodies still come apart the same way. Each player's own choice. Replaces "it can't be turned off" | keter, 2026-12-17 | players ask for no dismemberment either |
| Unique deaths | **Each weapon kills in its own way, plus random variation** (direction, spin, blood), and over the top: "a shotgun to the body would explode them into bits. and so on". Rejected: random variation only | keter, 2026-12-17 (recommended, "but more crazy") | — |
| Which headshots destroy the head | **The sniper's blows it up, the bat's knocks it off whole**; other headshots leave it on. Rejected: every headshot | keter (recommended) | — |
| When the burst comes | **2.5 s after the death**, so you see your own before a free-for-all respawn. Rejected: 3 s | keter (recommended), changes the 3 s above | the respawn time changes |
| The sniper's head explosion | **Chunks and flying eyes (sketch A) with the neck spraying (C)**, the body swaying before it drops. Rejected: swelling first (B), it delays the hit | keter, 2026-12-17 (recommended) | — |
| Each weapon's death | **Sniper body: cut in two at the waist, the legs left standing a moment. Shotgun within 10 m: blown to bits; farther: a limb off. Launcher: scorched bits, highest. Rifle: shaken, the limb that was hit comes off. Bat: sent flying, bursts on the first wall; to the head: it flies off whole.** `combat/death_style.gd` | keter, "more crazy" | — |

## Open / deferred

- How long stains stay: **assumed** about 10 s, then they fade.
- The bat's "head" hit is for looks only: the swing aimed within 16 cm of the head's middle. Damage is the same.
- An Interlink partner who dies of the link falls plainly: no weapon touched them.
- UAV and Bubble had no body motion: **assumed** the left arm thrown up at the sky, the same length as the Magnet gesture. Waiting for keter's look at the round 3 clip.
- Hit jerk and stances: **assumed** the strength (`PlayerPose.jerk_deg`, `snap_deg`), drawn only: the hitboxes stay put while the body leans. The launcher hangs at the hip, the bat sits over a coiled chest. keter liked the round 4 clip ("this is beautiful"), so they stay.
