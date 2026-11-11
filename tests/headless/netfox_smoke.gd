extends Node
## Checks that netfox ticks at the configured rate offline. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/netfox_smoke.tscn

const RUN_TIME: float = 2.0
const TICKRATE: int = 60

var _ticks: int = 0
var _elapsed: float = 0.0


func _ready() -> void:
	NetworkTime.on_tick.connect(_on_tick)
	NetworkTime.start()


func _on_tick(_delta: float, _tick: int) -> void:
	_ticks += 1


func _process(delta: float) -> void:
	if _ticks == 0:
		return  # time the run from the first tick: start() takes a few frames
	_elapsed += delta
	if _elapsed < RUN_TIME:
		return
	set_process(false)
	var expected: int = int(RUN_TIME * TICKRATE)
	var ok: bool = NetworkTime.tickrate == TICKRATE and absi(_ticks - expected) <= 2
	print("tickrate=%d ticks=%d expected=%d" % [NetworkTime.tickrate, _ticks, expected])
	print("TEST PASS" if ok else "TEST FAIL")
	get_tree().quit(0 if ok else 1)
