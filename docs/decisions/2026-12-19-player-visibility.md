# Player visibility: decisions

keter, 2026-12-19: "how do you think we should go about improving player visibility". Asked where players are
hardest to see: "Overall theyre pretty hard to see". Shown today's look and three sketches on the small map by
day, dusk and night, picked A. Builds on the outline row of `2026-12-07-player-model-hitboxes.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| The look | **A: a pale rim light along the silhouette and a brighter body, inside the dark outline that was there** (`player/body.gdshader`: `self_light` 0.6, was 0.25; `rim` 1.0, the player's color 55% toward white). A little stronger than the sketch, as players are hard to see everywhere | keter. A light edge shows on dark backgrounds, the dark line on light ones | too strong or too weak in playtests |
| Rejected: B, a bright outline | Not built | looks like a wallhack marker and washes out by day | |
| Rejected: C, a glowing flat body | Not built | loses the shading and looks pasted on | |
| Rejected: a full-screen outline effect | Not built | costs every pixel | |
| Colors | **Lime replaces cocoa** (the same place in `PlayerColors.PALETTE`, so whoever had cocoa saved gets lime) | keter: yes. Brown blends into brick, dirt and rust | |
| Free-for-all | **Enemies keep their own colors.** Rejected: one shared enemy color | keter: you can tell who is who | |
| Settings | **None: the same for everyone** | no setting gives an edge (`2026-12-08-video-settings.md`) | |
| Dead bodies | **Keep the plain skin as it was** (no rim, glow 0.25) | a corpse must not read as someone alive. My call, not asked | |
| Hider | The cloak still replaces the whole skin, rim included | `2026-12-06-hider-cloak.md` | |
| Rollback | Render-only: a material | Project rule | |
