extends Node
## Checks that netfox ticks at the configured rate offline. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/netfox_smoke.tscn

const RUN_TIME_MS: int = 3000
const TICKRATE: int = 60
const TOLERANCE: float = 0.05  # 5%: headless frame pacing jitters

var _ticks: int = 0
var _start_ms: int = -1


func _ready() -> void:
	NetworkTime.on_tick.connect(_on_tick)
	NetworkTime.start()


func _on_tick(_delta: float, _tick: int) -> void:
	if _start_ms < 0:
		_start_ms = Time.get_ticks_msec()  # time from the first tick: start() takes a few frames
		return
	_ticks += 1


func _process(_delta: float) -> void:
	if _start_ms < 0 or Time.get_ticks_msec() - _start_ms < RUN_TIME_MS:
		return
	set_process(false)
	var secs: float = float(Time.get_ticks_msec() - _start_ms) / 1000.0
	var rate: float = float(_ticks) / secs
	var ok: bool = NetworkTime.tickrate == TICKRATE and absf(rate - TICKRATE) <= TICKRATE * TOLERANCE
	print("tickrate=%d measured=%.2f/s over %.2fs" % [NetworkTime.tickrate, rate, secs])
	print("TEST PASS" if ok else "TEST FAIL")
	get_tree().quit(0 if ok else 1)
