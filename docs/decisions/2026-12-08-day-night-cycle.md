# Day/night cycle during a round — decisions

User, 2026-12-08: picked "a day/night cycle that runs during a round" from the parked list in
`2026-11-26-visual-pass.md`. Grilled with recommended answers; keter: "all recommended".
This reopens that file's **Time-of-day model** row (one fixed preset per round): the fixed presets stay, and
the cycle is added as an option that is on by default.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Speed (Q1) | **A fixed loop: one full day takes 15 minutes**, whatever the time limit. Rejected: fitting the loop to the time limit (No limit has no length to fit) and a 30-minute drift (a default 10-minute match would barely change) | Same in every match; a default 10-minute FFA sees about two thirds of a day | playtests find it too fast or slow (`DayCycle.loop_seconds`) |
| Lobby option (Q2) | **A "Day/night cycle" on/off toggle next to Time of day, default on.** The Time of day pick sets where the clock starts; Random rolls a start among the cycle's times (day, golden hour, dusk, night). Overcast is weather, so an Overcast pick plays fixed. Rejected: a "Cycle" entry in the Time of day list (the start time would be lost) and always on (no fixed-light matches) | Keeps fixed matches for tests and screenshots | — |
| Phases (Q3) | **Day, golden hour, dusk, a short night (about a sixth of the loop), dawn, back to day.** Dawn is dusk and golden hour with the sun in the east. Rejected: night as long as day; no full night | The night look without long dark stretches | — |
| Tag rounds (Q4) | **The clock keeps running across Tag's rounds** (it starts when the host starts the match). Rejected: resetting each round (2-minute rounds would barely change) | The match moves through the day | — |
| Shared clock | The host stores the network tick at match start (`settings["tod_tick"]`) with the start time; every game, late joiners included, works out the time from netfox's synced tick. **Render-only**: nothing enters rollback state | All players see the same light | — |
| Blending | Every value blends between neighboring presets; lights fade with their group's level. Across sun and moon, the sun sets below the horizon and fades out before the moon rises (no disk jumping across the sky). Updates once a second while the light is changing, none during a hold | Smooth, and the sky's reflection map is only redrawn when it changes | frame time shows a hitch on updates |
| Readability | Every moment of the loop keeps the readable-night ambient floor (`TimeOfDay.MIN_AMBIENT_LUMINANCE`), and the sun-moon handover is never darker than the darkest preset (the ambient makes up the faded direct light; the first PC shots showed 540 s darker than full night), both checked in `time_of_day_check` | Visual-pass "readable night" decision | — |
