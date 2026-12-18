# Lobby bots — decisions

User, 2026-12-10: bots that fill lobbies, with good movement, solid accuracy, ability and counter
knowledge, every weapon, easy / medium / hard, human-like reactions (to invisibility, very fast
targets, fast fights), smooth rather than robotic play, using the Medal clips as the reference for
movement and targeting. Grilled the same day; the user took every recommended answer, and left
Scrapyard out of the first pass ("just for FFA and Tag").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How bots think | **Hybrid**: navigation mesh for routes, scripted tactics for abilities and their counters, and a human-like aim and movement layer (reaction delay, smooth tracking, strafing while shooting) tuned from the clips. Rejected: pure reinforcement learning (far more than a night of training, hard to tune into three levels, jittery play) | Playable at once, tunable, and looks human | recorded matches (below) make a learned aim / movement policy worth training; it would replace only that layer |
| Where bots run | **On the host only, as normal players**: a bot is a `Player` whose `PlayerInput` is filled by a `BotBrain` each tick instead of the keyboard. Rollback, hit detection, weapons and abilities are unchanged; other games see just another player. Rejected: a separate AI character type (duplicates movement and weapon code) | One code path for humans and bots | — |
| The clips | **Measured, not trained on**: video has no inputs, so turn speeds, flick and tracking behavior are measured from every clip in the folder (`tools/bots/measure_clips.py`) and the skill levels are tuned to those numbers. Plus an **input recorder** in the game, so future matches are real training data | 17 minutes of video can't train a policy; it can calibrate one | enough recorded matches exist |
| Easy / medium / hard | **Same brain, different human limits**: reaction time, aim error, smoothness, ability and counter use, movement tech. Hard never exceeds a strong human: no instant snaps, no seeing through walls. Rejected: cheats on hard | Fair and believable | playtests say hard is too easy |
| Invisibility, speed | A cloaked target is lost: the bot fires at the last known spot for a moment and reacts to shots, shimmer at close range and being hit. Very fast targets are tracked with human lag (the aim layer's turn limits and delay), not perfectly | The user's "respond like a human would" | — |
| Modes and maps | **FFA first, then Tag**, small map first; routes are baked from each arena's own collision at match start, so every map works. **Scrapyard: not in this pass** (user) | Small-map-first rule | the user asks for Scrapyard bots |
| Filling lobbies | The host sets **"Fill with bots up to N players"** (0 = off) and a difficulty in the lobby. Bots fill the empty slots up to N, one leaves when a human joins, and they are marked **BOT** in the lobby and on the scoreboard. Rejected: bots disguised as players; quickplay filling automatically | Honest, host-controlled | quickplay should fill on its own |
| Netcode | Bot ids are a reserved range (`Bots.FIRST_ID`..), never real peers; the bot's `PlayerInput` belongs to the host (netfox's own-input path). The brain, senses and routes run only on the host on fresh ticks and are never rollback state; replays reuse the recorded input | Deterministic replays, nothing new on the wire but roster entries | — |

## As built (2026-12-10)

- Code: `bots/` (`BotBrain` with `BotSenses`, `BotMove`, `BotAim`, `BotGun`, `BotAbility`; `BotMode` and `BotModeTag` for the modes' goals; `BotDirector` on the host's map; `BotNav` for routes; `BotSkill` resources in `bots/skills/`).
- Lobby: `Lobby.set_bot_fill(n)` and `set_bot_level(level)`; bots are roster entries with `"bot": true` and ids from `Bots.FIRST_ID`. Each match they roll a random loadout (no teammates-only ability in free-for-all).
- Places with no walkable way out (a nook behind a rail, a room entered through a window): `BotNav.on_mainland` tells them apart, and a bot there walks straight for the nearest street point it has a clear line to, hopping what is in the way. From a ledge it drops off.
- The bat only hurts at speed, so a bat bot slides into its approach and hops into the swing.
- `PlayRecorder`: start the game with `-- --record-play` to write one CSV row per tick of your own play to `user://play_records/`.
- Checks: `bot_input_check`, `bot_aim_check`, `bot_match_check` (a bot-only match; knobs in its header), `bot_lobby_check`, `bot_escape_check`, and `tests/tools/run_net_check.sh bots`.
- Flag path for quick tests: `-- --bots=4 --bot-level=hard` on a map run directly.
- Bat, from the user's bat recording of 2026-12-10 (speed read off the HUD: 10 to 18 m/s most of the time, spikes to the cap on each swing): the swing is also how a bat player moves. A bat bot swings as a dash down a straight of its route and from far off to close on a target, hops to keep the speed, and runs on past a target at speed instead of turning on the spot.

## Self-play training (2026-12-11)

keter asked for the bots to train on their own overnight. Within the hybrid design above (pure
reinforcement learning stays rejected), what trains is the tactics only: `BotTactics`
(`bots/bot_tactics.gd`, values in `bots/tactics.tres` once trained) holds the range each weapon
wants, burst, scope, slide and swing choices, counters and ability timing. Human limits
(`BotSkill`: reaction, aim, view) are never trained, and every tactic has bounds the trainer
cannot leave, so a trained bot still does nothing a person couldn't.

`tools/bots/train_tactics.py` runs headless free-for-all matches (`tools/bots/train_match.tscn`)
where half the bots play nudged tactics and half the current ones, in mirrored pairs (same weapon,
abilities and level), and moves the tactics toward the nudges that take more of the kills. A
result only ships if it beats the starting tactics over a separate set of matches
(`--versus`). Scrapyard is not trained.
