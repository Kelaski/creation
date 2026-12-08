# Settings and pause menu — decisions

The first piece of "the whole game on the small map" (medium/large art waits until the game is done).
User, 2026-12-02: all recommended answers.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Pausing online | **The match never pauses.** Esc opens an overlay over the running match; your player stops taking input (stands still) and can still be shot or tagged | User (Q1 A): the usual for online shooters; no escaping a fight through the menu | a single-player mode exists |
| Pause menu | **Resume, Settings, Leave match, Quit game.** The host must confirm Leave and Quit, because either one ends the match for everyone | User (Q2) | — |
| Where Settings opens | **The pause menu and a new Settings button on the main menu**, one shared screen | User (Q3 A): sensitivity gets set before the first match | — |
| Settings | Four tabs. **Controls:** mouse sensitivity, aim sensitivity multiplier, invert Y, toggle crouch, mouse-only air strafe. **Video:** FOV, windowed/fullscreen, vsync, frame-rate cap (a slider since `2026-12-02-lobby-stutter-linux-settings.md`), render scale, shadow quality (low/medium/high). **Audio:** master, effects and music volume (music is ready for when music exists). **Key bindings:** rebind every action | User (Q4) | — |
| Input devices | **Keyboard and mouse only**; bindings take keys and mouse buttons | User (Q5 A): the movement is built around mouse aim; controllers are their own project | — (controller support dropped by keter, 2026-12-08) |
| Look | **The current menus' plain style**; restyling every menu together comes later as its own item | User (Q6 A) | the menu restyle |
| Saving | Every change applies at once and is saved to `user://settings.cfg` (a ConfigFile), loaded when the game starts. Only bindings that differ from the project's are stored. The headless checks never load the file, so they always see the defaults | Decided from the answers: nothing to confirm, survives restarts, tests stay deterministic | — |
| Audio buses | `SFX` and `Music` buses are created at runtime, both sending to `Master`. The synth sounds play on `SFX`. Volumes are linear sliders converted with `linear_to_db` | No hand-made bus layout, and `project.godot` stays untouched | real audio assets arrive |

## Open / deferred
- A menu restyle to match the cartoony art: later, with every menu at once.
- ~~Controller support~~: dropped (keter, 2026-12-08). Not planned.
