# Shadow quality Low: moving things cast no shadow at night

keter, 2026-12-17, about the game being CPU-bound on weak PCs. First asked whether lamp shadows could go
off on Low; that contradicts `2026-12-08-video-settings.md` (no setting gives an edge: without them light
shines through walls and Low players see into dark corners). Then, of the two, picked the fair one.

| Topic | Decision | Why |
|---|---|---|
| Low at night | **Bodies, ragdolls and blood in the air cast no shadow while the street lamps are fully lit, dusk and night** (`MoverShadows`). Walls and props keep all of theirs | Each thing that moves near a lamp makes it draw every wall and prop around it again. Low players only lose a clue, they never see more |
| Low by day, Medium, High | Nothing changes | keter wants the looks kept |
| Rejected: lamp shadows off on Low | Not built | Light through walls is an edge |
| Rejected: no player shadows past 20 m on Medium and High | Not built | keter wants the looks kept |

Low also gets a bigger lamp shadow texture with equal places (`GameSettings.LAMP_SHADOW_PLACES`): Godot 4.7
draws a lamp again every frame once its own layout runs out of places. About 24 MB more video memory.

At night this takes the bodies' moon shadows too: Godot sets shadow casting per object, not per light.
It follows Shadow quality, so a Custom preset with low shadows gets it as well.
