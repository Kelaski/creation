# Movement feel check: new project vs TagRush

Play both side by side and note anything that feels different. Only differences caused by the port
(a wrong number or a wrong step order) get fixed; tuning changes are your call and go in the decision
record.

**How to run**
- New project, host: `Godot --path ~/Documents/creation res://maps/net_test.tscn -- --host --active=grapple --passive=double_jump`
- New project, second player: `Godot --path ~/Documents/creation res://maps/net_test.tscn -- --join=127.0.0.1`
- TagRush, local match: `Godot --path ~/Documents/TagRush -- --host --port=27305 --autostart=1 --size=small`

Click in a window to capture the mouse; Esc releases it. The new project's arena has a long wall (to the
right of where you spawn), two tall walls for wall-jump chains, ledges 1.0 m and 1.6 m high, a bounce
pad and a low ceiling to crawl under. A grid on every surface (thin line every 1 m, bold every 5 m) shows
distance and height; your speed is shown at the bottom of the screen.

**Choosing abilities** (the host's choice applies to everyone; the active one is on E):
- Command line: add `--active=<name> --passive=<name>` after `--host`. Names are the files in
  `abilities/active/` (grapple, warp, magnet, phantom, rocket_jump) and `abilities/passive/` (double_jump,
  wallhugger, aerodynamic, unstoppable, moonwalker, trackstar); `none` leaves a slot empty.
- Editor: open `maps/net_test.tscn`, select the root `NetTest` node, and set **Test Active** /
  **Test Passive** in the Inspector. Then press F6 (Run Current Scene) to host.

**Known differences, already decided**
- Toggle crouch (off by default): a jump always clears the toggle, and a second tap ends a slide.
- No aiming-down-sights slowdown, door slams, weapon speed or sounds yet.
- A player joining over a bad connection may pop in their first second (see docs/notes/netfox-api.md).

| Move | Same as TagRush? | Notes |
|---|---|---|
| Sprint (hold W) | | |
| Bunny hop chain (jump on landing) | | |
| Air strafing (A/D + turning the mouse) | | |
| Slide and slide-hop | | |
| Wall-run along the long wall | | |
| Wall-jump chains (and fatigue after 3) | | |
| Mantle onto the 1.6 m ledge (hold jump into it) | | |
| Bounce pad | | |
| Crouch under the low ceiling | | |
| Grapple swing | | |
| Double jump | | |
| Rocket jump | | |
| Warp / Phantom / Magnet | | |
| Mouse look and camera (tilt on wall-runs, landing dip) | | |
| Playing as the joined (second) player | | |

## Result (2026-11-11)
After three rounds of fixes you confirmed the movement **feels the same as TagRush**. Differences found
and fixed along the way, all port mistakes rather than tuning:
1. Wall-run camera tilt leaned the wrong way.
2. Mouse sensitivity was 0.0025 rad/px instead of TagRush's 0.10 deg/px (43% faster turning), read
   `relative` instead of `screen_relative`, and pitch went to 90 deg instead of 89.
3. The camera updated before netfox's TickInterpolator, so the view trailed the mouse (~2 deg, up to ~5).
Added for testing: speedometer, a 1 m / 5 m grid on the arena, and `--active` / `--passive` options.
