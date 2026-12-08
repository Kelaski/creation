# Tag runner wall highlight and team tint — decisions

User, 2026-12-08: picked up the open Tag item "the countdown wall-highlight of the tag" (`2026-11-12-tag-mode.md`).
Answers: "1. last 15 seconds, rest recommended".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| When | The last **15 s** of a held tag (`TagTuning.highlight_time`); off while dropped, in overtime, and between rounds | User | playtests say it's too long or too short |
| Who sees it | **Both teams** (everyone but the runner) | Hunters get the hunt; the runner's team sees where to defend | — |
| Look | The runner's body drawn again as a glowing shell in their **team color**, only where something stands in front of them (inverted depth test, so in plain sight the normal body and its dark outline show), following them live, solid (so overlapping limbs don't stack into brighter patches), pulsing toward white from 1 to 4 times a second as the clock nears 0. The runner's visible body, outline and gun write a stencil value the highlight skips, so it never draws over them in plain sight. Pattern: a "Highlight" mesh child per body part (`PlayerVisuals.set_highlight`), set each frame by `TagView`. **Rejected:** a full-screen post-process mask (an extra render pass for the same look) and a flat on-screen marker | The UAV scan look we already have, but live; reads with the dark outline from PR 32 | — |
| Hider's cloak | The highlight **fades with Hider's opacity**, like the worn tag and name tags. The cloak and Phantom skip the highlight meshes, so the fade is the only change | Consistent with `2026-12-06-hider-cloak.md`; hiding costs the runner their ability | playtests say runners hide too easily at the end |
| Team tint | **Unchanged**: bodies, name tags and lobby rows already use the team's red or blue (`2026-12-04-tag-lobby.md`); the outline stays dark | The dark outline was picked for contrast | — |
| Rollback | Render-only: reads the TagMatch's synced state (phase, holder, end tick) and the runner's opacity, and changes nothing | Project rule | — |
