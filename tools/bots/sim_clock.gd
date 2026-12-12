extends Node
## Runs netfox's clock on game time instead of the computer's, so a headless match started with
## --fixed-fps 60 plays as fast as the processor can, tick for tick as it would in real time.
## Training only (docs/decisions/2026-12-12-scrapyard-training.md). Add before hosting.


class Stepping extends NetworkClocks.SteppingClock:
	var now: float = 0.0

	func get_raw_time() -> float:
		return now


class System extends NetworkClocks.SystemClock:
	var now: float = 0.0

	func get_raw_time() -> float:
		return now


var _ticks: Stepping = Stepping.new()
var _sync: System = System.new()


func _init() -> void:
	process_priority = -1000000
	NetworkTime._clock = _ticks
	NetworkTimeSynchronizer._clock = _sync


func _process(delta: float) -> void:
	_ticks.now += delta
	_sync.now += delta
