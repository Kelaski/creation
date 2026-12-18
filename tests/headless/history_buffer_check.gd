extends Node
## netfox's tick history (addons/netfox.internals/history-buffer.gd, patched to look a tick up without
## listing every key) against the plain way of doing it, over random gaps and trims; and a property
## set by its parsed path (PropertyEntry) against the node's own value.
## Run: tests/tools/run_headless.sh history_buffer_check

var _fails: int = 0


func _check(ok: bool, what: String) -> void:
	if ok:
		if OS.has_environment("CHECK_VERBOSE"):
			print("PASS ", what)
	else:
		_fails += 1
		print("FAIL ", what)


func _ready() -> void:
	_same_answers()
	_late_old_tick_is_trimmed()
	_entry()
	_faster()
	print("TEST PASS" if _fails == 0 else "TEST FAIL (%d)" % _fails)
	get_tree().quit(mini(_fails, 1))


## The closest tick at or before `tick`, else the earliest; -1 with none: as netfox has it.
static func _plain(buffer: Dictionary, tick: int) -> int:
	if buffer.is_empty():
		return -1
	var before: Array = buffer.keys().filter(func(k: int) -> bool: return k <= tick)
	return buffer.keys().min() if before.is_empty() else before.max()


func _same_answers() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var h := _HistoryBuffer.new()
	var plain: Dictionary = {}
	var wrong: int = 0
	_check(h.get_closest_tick(4) == -1, "an empty history has no tick")
	var now: int = 1000
	for i: int in 4000:
		now += 1 if rng.randf() < 0.97 else rng.randi_range(20, 200)  # a stall now and then
		if rng.randf() < 0.5:
			var at: int = now - (0 if rng.randf() < 0.9 else rng.randi_range(0, 90))  # late ones too
			h.set_snapshot(at, at)
			plain[at] = at
		var ask: int = now + rng.randi_range(-100, 5)
		if h.get_closest_tick(ask) != _plain(plain, ask):
			wrong += 1
		if rng.randf() < 0.8:
			var keep: int = now - 64
			h.trim(keep)
			for k: int in plain.keys():
				if k < keep:
					plain.erase(k)
			if h.ticks() != plain.keys():
				wrong += 1
		if rng.randf() < 0.002:
			h.clear()
			plain.clear()
			now -= 500  # a new match counts from a lower tick
	_check(wrong == 0, "the same ticks found and kept as the plain way (%d differ)" % wrong)


func _late_old_tick_is_trimmed() -> void:
	var h := _HistoryBuffer.new()
	for t: int in range(100, 200):
		h.set_snapshot(t, t)
	h.trim(150)
	h.set_snapshot(120, 120)
	h.trim(151)
	_check(not h.has(120) and not h.has(150) and h.size() == 49, "a state that comes in late goes with the next trim (%d left)" % h.size())


func _entry() -> void:
	var root := Node3D.new()
	root.name = "Root"
	var child := Node3D.new()
	child.name = "Child"
	root.add_child(child)
	add_child(root)
	var whole: PropertyEntry = PropertyEntry.parse(root, "Child:position")
	whole.set_value(Vector3(1, 2, 3))
	var part: PropertyEntry = PropertyEntry.parse(root, "Child:position:y")
	part.set_value(7.0)
	_check(child.position == Vector3(1, 7, 3) and whole.get_value() == child.position and part.get_value() == 7.0, "properties and parts of them are set and read (%s)" % child.position)
	_check(whole.is_valid() and whole.to_string() == "Child:position", "a property keeps its name and path")
	root.queue_free()


func _faster() -> void:
	var h := _HistoryBuffer.new()
	for t: int in range(0, 64, 2):
		h.set_snapshot(t, t)
	var from: int = Time.get_ticks_usec()
	for i: int in 2000:
		h.get_closest_tick(61)
	var took: float = (Time.get_ticks_usec() - from) / 2000.0
	from = Time.get_ticks_usec()
	for i: int in 2000:
		_plain(h.get_buffer(), 61)
	var plain: float = (Time.get_ticks_usec() - from) / 2000.0
	_check(took < plain / 3.0, "a tick between two states is found in %.2f us (the plain way: %.2f)" % [took, plain])
