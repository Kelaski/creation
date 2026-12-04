# Audio balance — decisions

User, 2026-12-04: "other players movement sounds, ability refresh, activation, and cooldown, some reloads, and others are much louder than they should be. Implement some audio balancing so players can hear what's going on clearly without it being loud."

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How sounds are levelled | **Every sound is levelled at startup to its group's loudness** (`Sfx.MIX`), measured as the ear hears it: K-weighted (ITU-R BS.1770's pre-filter: highs count more, rumble less), loudest 50 ms. No more per-call volume numbers scattered through the code | The placeholder synths came out at random levels: other players' footsteps played at -14 dB against guns at -3, and bright clicks and bells sounded louder than their level | real (ElevenLabs) sounds arrive: they go through the same levelling |
| Groups (dB below full scale) | gun and blasts -4, hits and hurt -9, match cues -11, abilities -16, gun handling (reload, swing, throw, spray) -17, movement -19, footsteps -23, quiet cues (ability ready, denied, rocket armed, grapple let go) -25, button clicks -26, button hover -34 | Combat information first, then what abilities tell you, then movement; confirmations and the interface stay in the background | playtests say a group is too quiet or loud |
| Distance | Each group carries its own distance (`Sfx.REACH`: full loudness within x m, silent past y m): guns 8/120, hits 6/60, match 6/80, abilities 4/70, handling 2.5/35, movement 2.5/40, steps 2/28, cues 3/30. Before, everything was full loudness within 8 m | Others' steps and slides were as loud at 8 m as in your ear | — |
| Limiter | A hard limiter on the SFX bus (ceiling -1 dB) | Many sounds at once never clip | — |
| Volume sliders | Unchanged (Master, Effects, Music) | Not asked | players want per-group sliders |
