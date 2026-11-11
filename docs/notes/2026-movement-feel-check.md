# Movement feel check: new project vs TagRush

Play both side by side and note anything that feels different. Only differences caused by the port
(a wrong number or a wrong step order) get fixed; tuning changes are your call and go in the decision
record.

**How to run**
- New project, host: `Godot --path ~/Documents/creation res://maps/net_test.tscn -- --host`
- New project, second player: `Godot --path ~/Documents/creation res://maps/net_test.tscn -- --join=127.0.0.1`
- TagRush, local match: `Godot --path ~/Documents/TagRush -- --host --port=27305 --autostart=1 --size=small`

Click in a window to capture the mouse; Esc releases it. The new project's arena has a long wall (to the
right of where you spawn), two tall walls for wall-jump chains, ledges 1.0 m and 1.6 m high, a bounce
pad and a low ceiling to crawl under. Its player starts with **Warp** (E); others are equipped in
`player/player.tscn` → AbilitySlots.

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
