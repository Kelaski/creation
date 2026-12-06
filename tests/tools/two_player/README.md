# Two-player visual check

Shows what one player looks like on **another** player's game: the things a single-player screenshot
can't show, such as a sniper's glint, a cloak, or a prop on someone else's back. It runs on the PC
(real GPU). It does not replace the two-PC Steam test.

```bash
tests/tools/run_two_player_shots.sh [scenario]    # default face_off; Git Bash on Windows
```

It starts three copies of the game on this PC over ENet:

| Role | What it is |
|---|---|
| server | `Main --server`, headless, no player (docs/decisions/2026-12-02-local-server.md) |
| owner | a window on the left, joins with the owner token and presses Start |
| friend | a window on the right, joins the server's second port (the stand-in for Steam) |

The scenario places both players, then each window saves its own view. The PNGs and each game's log
go to `.superpowers/two_player/<scenario>/`, named `<role>_<shot>.png`. A run takes about 25 s. The
script ends only the processes it started, and each game also quits by itself after 150 s.

While a scenario holds ADS or fire, that window **captures the mouse for about a second**. The
game reads mouse buttons only while the mouse is captured, so don't move the mouse during a run.

## Scenarios

`scenarios/<name>.gd` extends `two_player_scenario.gd` and implements `run(s)`. All three games run
the same `run()`. Use `s.role` ("server", "owner", "friend") where they need to do different things.

| Call | Where it acts | What it does |
|---|---|---|
| `await s.sync("label")` | all | waits until all three games reach this label |
| `s.open_pair(min_d, max_d)` | server | a spawn point plus open ground that distance away, in sight of each other |
| `s.place(who, pos, loadout = {})` | server | respawns "owner" or "friend" at `pos`, with an optional `{weapon, active, passive}` |
| `s.aim_at(point)` / `s.aim_free()` | own game | keeps the view on a point |
| `await s.hold(&"ads")`, `s.hold(&"ads", false)` | own game | holds or releases an input action |
| `await s.shot("label")` | own game | saves `<role>_<label>.png` |
| `s.me()`, `s.other()`, `s.player_of(who)` | all | the players, as this game sees them |
| `await s.wait(seconds)`, `s.check(ok, what)` | all | waits, or logs a PASS / FAIL line |

Included scenarios:
- `face_off`: the two players about 8-14 m apart, each looking at the other; then the friend aims
  down sights.
- `sniper_glint`: the same, with the friend holding the sniper: hip, then scoped.
