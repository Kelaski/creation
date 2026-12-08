# Runner heartbeat — decisions

User, 2026-12-05: "also add the heartbeat" (the TagRush extra deferred in `2026-11-12-tag-mode.md`), audio only,
with no visual or HUD cue. TagRush's source is no longer on the user's PC, so its exact behavior couldn't be copied.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Who hears it, what it tracks | **The other team only** (keter, 2026-12-08: "the person holding the tag, and people on the tag holders team cant hear the heartbeat"), from the runner: a 3D heartbeat at the runner as each game displays them. Was: everyone, the runner in their ears. It **beats faster as the round clock runs down** (1.0 s between beats with the clock full, 0.4 s at 0, linear; `@export`s on `TagHeartbeat`) | User picked it on a card. Hunters can track the runner by ear; the clock is already in the match state, so every game hears the same tempo with no new networked state. Rejected: runner-only, speeding up with the nearest hunter's distance | playtests |
| When it plays | Only while the tag is HELD and the runner is alive; a pickup beats at once. Silent on the ground, in overtime, at round end and in free-for-all | **Assumed** | — |
| Hider | A hidden (Hider) runner's heartbeat still plays at full volume | **Assumed**: it's the tag's sound, and the minimap already shows the tag on its runner | playtests say it makes Hider useless for the runner |
| Audio only | No HUD or visual cue | User | — |
| Architecture | A small `TagHeartbeat` Node, made by `TagView` (the tag's look, now also its sound), reads `TagMatch.state` each frame and keeps its time between beats in frame time, outside netfox rollback. Rejected: in `TagHud` (a HUD should not own a world sound) or in `PlayerSounds` (every player would need to know about the tag) | Render/audio stays out of rollback; no scene edit | — |
| Sound | Placeholder "lub-dub" synth in `Sfx` (`heartbeat`), its own mix group at -15 dB (between match cues and abilities), heard at full within 4 m and silent past 45 m | Sounds are placeholders project-wide | the ElevenLabs pass |
