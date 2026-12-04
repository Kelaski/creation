# Debug statistics overlay — decisions

User, 2026-12-03: "Can you add some debug statistics for now such as fps and network stats".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Where | **Top-left overlay** (`ui/debug_stats.gd`), over the HUD, under the minimap since 2026-12-04 (`docs/decisions/2026-12-04-hud-sounds-minimap.md`). Main makes it at `/root/Main/DebugStats` in every game | That corner was free (kill feed top-right, health and speed at the bottom) | the HUD/UI pass |
| Shown | **Off by default**, from 2026-12-04: a setting, Interface > HUD > "Show debug stats (F3)" (`GameSettings.show_debug_stats`, saved). F3 flips the same setting (a raw key, not an input action) | User, 2026-12-04: "make the debug stats a menu toggle which is off by default". It was on by default with F3 only, for playtests | release |
| This game | FPS, frame time (mean and worst over 1 s), netfox's time per frame, ticks re-simulated per frame (rollback ticks minus new ticks) | Measured by hooking netfox's own signals, which works in release builds; netfox's built-in monitors are off there | — |
| Connection | Transport, ping and jitter to the server (netfox's clock sync), and packet loss over ENet. Steam's loss isn't available through Godot's peer | — | Steam's connection status is wanted |
| Other players | How far behind they are drawn (RemoteView's clock delay), and each one's input lateness as the server measured it | The two numbers behind smooth and lagging players (`2026-12-02-tickrate-128.md`) | — |
| The server | **The server sends its own numbers to everyone every 0.5 s**: fps, frame time, netfox time, replayed ticks, players. Unreliable, accepted from the server only. A host who plays (the old listen server) shows "you are the server" | With a separate server process its load is out of sight otherwise | — |
| Rejected | An autoload; Godot's Performance monitors alone | An autoload means editing `project.godot`. The monitors are off in release builds and can't show the server | — |

Check: `run_net_check.sh server`: the owner gets the server's numbers, and the overlay text shows
ping, the server and lateness.
