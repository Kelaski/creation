extends RefCounted
## Timestamps of a match start in godot.log, for a playtest's stall (both games froze 1-2 s as the
## players spawned, and only in the exported build with Steam): begin() when this game starts loading
## a match, then mark() at each step. Lines read "Start +<ms>: <what>" and print only for WINDOW_MS
## after begin(), so a running match logs nothing. Its first frames may be the slow part: steps that
## all finish fast around a long frame put the time in rendering.

const WINDOW_MS: int = 20000

static var _from: int = -1
## This start's lines (for the checks).
static var lines: PackedStringArray = []


static func begin(what: String) -> void:
	_from = Time.get_ticks_msec()
	lines.clear()
	mark(what)


static func mark(what: String) -> void:
	if not active():
		return
	var line: String = "Start +%d ms: %s" % [Time.get_ticks_msec() - _from, what]
	lines.append(line)
	print(line)


static func active() -> bool:
	return _from >= 0 and Time.get_ticks_msec() - _from <= WINDOW_MS
