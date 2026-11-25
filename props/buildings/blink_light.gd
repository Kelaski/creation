class_name BlinkLight
extends Light3D
## A hazard blinker (the lot wreck's flashers): full energy for on_time, then dark for off_time,
## round and round. Purely visual: runs in _process, never in a tick. phase offsets one blinker
## from another so a pair can alternate or share a beat.

@export var on_time: float = 0.45
@export var off_time: float = 0.55
@export var phase: float = 0.0

var _full: float = 1.0
var _t: float = 0.0


func _ready() -> void:
	_full = light_energy
	_t = phase


func _process(delta: float) -> void:
	_t = fmod(_t + delta, on_time + off_time)
	light_energy = _full if _t < on_time else 0.0
