# What the host's server leaves out (2026-12-19)

keter asked for the three held server speed-ups to go in together. The server process that runs a
match has no player and no picture, and its ticks are the limit on how big or laggy a match can be
(7.8 ms each at 128 Hz).

| What | Choice | Why |
|---|---|---|
| Bodies on the server | Posed 30 times a second (`PlayerVisuals.SERVER_POSE_HZ`) instead of every frame | Not switched off: a ragdoll starts on every game from the server's pose, and the pose picks the limb a shot takes. The pose a death starts from can be up to 1/30 s old. Hitboxes never read it. |
| Blood, body pieces and casings | None on the server (`Lobby.dedicated`) | Only ever drawn. The ragdolls themselves stay: the server moves them for everyone. |
| Nearest walkable point (`ScrapyardNav.closest`) | The engine's own search, on a 6 m tile of the mesh instead of all of it | The engine looks through every polygon on each call. Same answer, checked against the whole mesh at 3,000 points. Rejected: remembering answers per cell, which would be wrong by up to a cell. |
| Hit history | Drops old ticks from the oldest on, instead of going through all of them each tick | Same ticks kept. |

A host who plays in the same process is drawn as before; only a server without a player changes.

## Measured

Main PC, editor build, small map, nine bots, 1080p. Two runs each on a good connection, four each
(old and new in turns) with the player 75 ms away each way and 2% loss.

| | Before | After |
|---|---|---|
| Good connection: scripts per tick | 6.4 ms | 4.8 ms |
| Lagged player: server updates (frames in about 36 s) | 1,985 | 2,891 |
| Lagged player: tick loops, median | 15.9 ms | 10.9 ms |
| Lagged player: tick loops, 99th percentile | 31.7 ms | 18.4 ms |
| `closest()` near the ground | about 94 us | about 3.5 us |

With the lagged player the cost per tick stays near 7.5 ms: the server is at its limit there, so the
time saved goes into updating more often. Playing ticks again for late input is what fills it, and
netfox's bookkeeping is the next thing to look at (a C++ port of its state saving; not decided).

On the large map a tile once took 16 ms to make, the first time it was asked; on the small and medium
maps the slowest took 0.7 ms. Look at that again when the large map gets its pass.

`tests/tools/run_match_fps.sh` prints the server's side too; `LAG_MS=75` puts the lag in.

## Several laggy players (2026-12-19)

keter asked for this to be measured before any C++ port of netfox's state saving. Main PC, editor build,
small map, ten in the match (players, the rest bots), three runs each.

| Players | Lag | Ticks a second | Server updates a second |
|---|---|---|---|
| 1 | 75 ms each way, 2% loss | 128 of 128 | 64 to 118 |
| 2 | the same | 128 of 128 | 68 to 93 |
| 4 | the same | 128 of 128 | 65 to 88 |
| 8 | the same | 128 of 128 | about 65 (two runs) |
| 8 | none | 128 of 128 | 123 to 142 |

The server never fell behind. It replays as far back as its latest player needs, once for everyone, so
more laggy players cost little more than one; it then does several ticks in one update. Profiled with
four lagged players, the replays' time goes to sending state (about a third), movement and combat
(about a quarter) and putting state back before each replayed tick (about a fifth).

Not measured: a slower host PC, where the same work leaves less room.

`GUESTS=7 LAG_MS=75 tests/tools/run_match_fps.sh` runs it. The games there write their own log files:
with its error output sent to a file or a pipe, the editor build takes 4 to 15 ms over each error, and a
joiner on a bad connection then never got its player. A release build takes 0.01 to 0.02 ms, and with the
logs fixed 16 of 16 matches at 10% loss let everyone in.
