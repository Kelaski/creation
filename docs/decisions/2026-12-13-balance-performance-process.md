# Balance, playtests and the performance target — decisions

keter, 2026-12-13, in the project review. Round 8 answers: "For this just use the Steam computer
surveys to set baselines. Everything else recommended". Nothing here is built yet.

Where things stood: balance was tuned by feel (play, describe, change, with the dev balancing panel
of `2026-12-10-dev-balancing.md` for tweaks in the lobby); there was no stated target PC.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Performance baseline | **Set from Steam's Hardware & Software Survey**, read again at each release. November 2026: 1920x1080 is the most common screen (about 50%), 16 GB the most common memory (about 41%), and the RTX 3060 is still one of the two most common graphics cards (about 3.9%, beside the RTX 5070). So the baseline PC is **an RTX 3060-class card, 16 GB, 1080p** | keter: "just use the Steam computer surveys to set baselines" | each release: read the survey again |
| What the baseline must reach | **120 fps on the small map at 1080p Medium on the baseline PC.** No such PC is at hand, so until one is measured the budget is kept on the main PC (RTX 5060 Ti) through the release check of `2026-12-13-testing-standards.md` | keter: "the performance target seems fine". A fast 128 Hz shooter wants a high frame rate | a baseline-class PC can be measured |
| Low-end PCs | **The game must stay playable on low-end PCs**, below the baseline. Working floor (Claude's estimate, not a number keter set): 60 fps at 1080p on the Low preset with render scale and upscaling available, on a PC several years older than the baseline (GTX 1650-class or recent integrated graphics). Art and lighting work keeps its cost adjustable by the Low preset, and nothing new may be required that Low cannot turn down | keter: "I do want the game to be playable on low end PC's though" | a low-end PC can be measured; Low is not enough and a lower preset is needed |
| Balance sheet | **A script writes one table from the weapon files** (damage, time to kill at close, mid and long range, reload, aim-in time) and a check fails when the table is out of date. Rejected: feel-only tuning (several rounds per weapon) | keter (recommended). Balance asks can name a number | — |
| Match statistics | **Dev builds record per-match numbers** (kills and accuracy per weapon, ability use, match length) to a file on the host's PC; nothing is sent anywhere; live builds record nothing | keter (recommended) | — |
| Playtest checklist | **Each dev build ships with a short list of what changed and what to try**, generated from the PRs on dev when the build is made; keter's notes come back as one list and are handed to the threads they concern | keter (recommended) | — |
| Progression | **None for now**: no unlocks, levels or cosmetics until the core loop and the art are finished. Rejected: progression early (a large system that locks in content about to be redone) | keter (recommended) | the game is done on the small map |

## Kept as it is
- The modes: Free-for-all, Tag, Scrapyard, and Training.
- The dev balancing panel and its "Copy as text" hand-off.
