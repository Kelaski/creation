# Manual wall runs: decisions

keter, 2026-12-11 (2:25 AM): "make a setting where a player can enable the ability to only start a
wall ride by holding A or D into the wall, instead of it just automatically grabbing them."

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Setting | **Settings > Controls > Movement, "Wall run only while holding A or D into the wall"**, off by default (`GameSettings.manual_wallrun`) | On by default | keter's playtest |
| Rule when on | A wall run starts only while A or D is held toward the wall (forward may be held too). Forward alone, hugging the wall or steering at it with forward no longer start one. Every other wall run rule is unchanged | Also needing forward | — |
| Once running | **Unchanged**: the run goes on while any movement key is held; letting go of A / D doesn't end it | Ending the run when the side key is let go (the request says "start") | players want to drop off by letting go |
| How the host knows | The setting is **sent with every tick's input** as a button bit (`PlayerInput.wallrun_manual`; the packed input stays 30 bytes), so the host and rollback replays start the same runs | A synced per-player property (a second sync path; a replay before it arrives would differ) | — |

Check: tests/headless/manual_wallrun_check.
