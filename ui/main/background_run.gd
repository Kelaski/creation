class_name BackgroundRun
extends RefCounted
## Test copies of the game started for checks and screenshots (by Claude threads or scripts on
## keter's PC) run in the background so the PC stays usable: they never capture the mouse, never
## sit on screen, and stay silent. Normal play is unchanged.
##
## A run is a background run when the environment has CREATION_BACKGROUND=1 (child processes, like
## the local server Main starts, inherit it) or Godot gets the user arg `--background` (after `--`).
## CREATION_BACKGROUND=onscreen does the same but leaves the window where it opened, for watching.
## Launch test copies through tools/run_background.sh, which sets this up.

const ENV: String = "CREATION_BACKGROUND"
const ARG: String = "--background"
## Far outside any desktop: the window renders (viewport screenshots work) but is never in the way.
## Not -32000, which Windows uses for minimized windows.
const OFFSCREEN: Vector2i = Vector2i(-20000, -20000)

static var _state: int = -1  # -1 unread, 0 normal, 1 background, 2 background on screen


static func _read() -> int:
	if _state < 0:
		var v: String = OS.get_environment(ENV).strip_edges().to_lower()
		if v == "onscreen":
			_state = 2
		elif v != "" and v != "0" and v != "false":
			_state = 1
		elif OS.get_cmdline_user_args().has(ARG):
			_state = 1
		else:
			_state = 0
	return _state


static func active() -> bool:
	return _read() > 0


## Reads the environment and arguments again (checks change them at runtime).
static func refresh() -> void:
	_state = -1


## Captures the mouse for mouse look, except in a background or headless run.
static func capture_mouse() -> void:
	if active() or DisplayServer.get_name() == "headless":
		return
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## Whether mouse buttons count as fire and ADS: with the mouse captured, or always in a background
## run, where scripted presses stand in for a mouse that is never captured.
static func mouse_live() -> bool:
	return active() or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED


## Called once at startup (NetSession, the first project autoload): mutes the game and moves its
## window off screen in a background run. Does nothing in a normal run.
static func setup(window: Window) -> void:
	if not active():
		return
	AudioServer.set_bus_mute(0, true)
	if DisplayServer.get_name() == "headless" or window == null:
		return
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if _read() == 1:
		window.position = OFFSCREEN
