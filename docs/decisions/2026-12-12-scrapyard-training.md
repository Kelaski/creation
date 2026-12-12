# Scrapyard training and difficulty — decisions

User, 2026-12-12: train the Scrapyard robots on the main PC until 9 AM, and have our bots learn to
fight in Scrapyard. Every recommended answer was taken, plus different difficulties for the robots,
with a Nightmare level.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What trains | **Behavior only**. Speed, health, damage, wave sizes and the rev-up warning never train | Robots get smarter, not unfair | — |
| What "better" means | More damage to a team of bots per robot lost, and knocking them out sooner. Kept only if it also wins **separate test matches** | Training scores alone can be luck | — |
| Bots in Scrapyard | They learn to fight now; **pickable teammates come later** (Scrapyard stays in `Lobby.NO_BOT_MODES`) | One step at a time | the user asks for Scrapyard teammates |
| Difficulty | **Easy, Normal, Hard, Nightmare**: mostly smarter or duller robots, plus modest damage and health. The host picks in the lobby; Normal is the mode as it was | Harder should feel smarter, not spongier | playtests |
| Best wave | Kept for each level | A wave on Easy isn't a wave on Nightmare | — |

## As built

| Level | Damage | Health | Sneaking and sidestepping from | Most robots at once |
|---|---|---|---|---|
| Easy | 0.75x | 0.8x | wave 5 | 16 |
| Normal | 1x | 1x | wave 3 | 24 |
| Hard | 1.25x | 1.25x | wave 2 | 24 |
| Nightmare | 1.4x | 1.3x | wave 1 | 24 |

These numbers are **assumed** (no playtest yet). They live in `modes/scrapyard/levels/*.tres`.

Trainer: `tools/bots/train_scrapyard.py` (its header lists the commands), headless matches on game
time (`tools/bots/sim_clock.gd`), bots and robots taking turns against each other.

## Results (2026-12-12, 146 rounds, 4,420 training matches)

- **Bots: kept** (`bots/robot_tactics.tres`). 50 pairs of test matches against robots with the
  original behavior: 68 s a run instead of 24, 31 robots destroyed instead of 8, knocked out in 44%
  of runs instead of 100%.
- **Robots: not kept.** 120 pairs against the trained bots: trained robots scored 0.12 lower than
  the originals (standard error 0.08), so no gain. Hard and Nightmare use the original behavior.
  Likely reasons, not tested: the trained numbers are fine adjustments around already sensible
  values, and the differences are small next to the luck in a single match.
- **The four levels**, 90 matches each with the trained bots, starting at waves 2 to 5 and at most
  90 s long (Hard at 1.25x):

| Level | Lasted | Robots destroyed | Knocked out |
|---|---|---|---|
| Easy | 72 s | 40 | 37% |
| Normal | 63 s | 29 | 51% |
| Hard | 62 s | 23 | 49% |
| Nightmare | 62 s | 24 | 51% |

A further 160 matches each: Normal 44% knocked out, Nightmare 56%. Matches vary a lot even on the
same seed (a busy PC makes no difference), so compare levels with 150 matches or more.

## Open: Hard and Nightmare are barely harder than Normal

User, 2026-12-12: raise Hard from 1.15x to 1.25x and measure again. Done; it made no clear
difference. Next step, stopped partway at the user's request with no results kept:

1. Run `python tools/bots/level_trials.py` (up to an hour by estimate). It plays Normal with damage,
   health and sneaking changed one at a time.
2. Propose numbers for Hard and Nightmare from that. Larger multipliers go past "modest damage and
   health", so the user decides.
3. Measure again with `train_scrapyard.py levels --runs 150`, then rerun `scrapyard_level_check`.
