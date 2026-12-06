# PC-side check tools: two-player visual check and performance check

User, 2026-12-06: approved two PC-side tools (via the project coordinator). The design questions
were grilled in the thread. The answers in this table are the **recommended** ones, built while the
user's answer was pending; the user can revisit any of them.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Two-player check: shape | **A headless server (`Main --server`) plus the owner's and a friend's games in two windows, all local over ENet** (`tests/tools/run_two_player_shots.sh`) | Matches the shipped setup (2026-12-02-local-server.md); real renderer on both views | - |
| Two-player check: scenarios | **One GDScript file per scenario** (`tests/tools/two_player/scenarios/`) that places players, sets loadouts, aims, holds keys and screenshots. Rejected: a fixed shot list driven by flags | A new check is a short file | - |
| Placing players | **The server respawns them through Combat** (`_ev_respawned`, a full respawn with an optional loadout) at a spawn point plus open ground found by raycasts | A bare teleport is undone by rollback; fixed coordinates break when the map changes | - |
| ADS / fire in the check | **The window captures the mouse while a scenario holds them** (about 1 s). Rejected: a test-only switch in PlayerInput | No game code changes | the capture gets in the way |
| Performance check: output | **A report with a per-PC baseline**: average, 1% low, max, CPU/GPU, draw calls; flagged when average frame time is more than 10% slower or 1% low more than 20% slower. Rejected: a hard fps budget | Art passes care about getting slower; absolute fps depends on the GPU | - |
| Performance check: where | **The existing `frame_time_probe` extended** with a street flythrough and a report (`tests/tools/run_perf_check.sh`), about 30-45 s | One tool, short runs | - |
