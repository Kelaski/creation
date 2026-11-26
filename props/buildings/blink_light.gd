class_name BlinkLight
extends Light3D
## A hazard blinker (the lot wreck's flashers): on for on_time, then hidden for off_time, round
## and round; a zero period holds it on. Purely visual: runs in _process, never in a tick. phase offsets one blinker
## from another so a pair can alternate or share a beat.

@export var on_time: float = 0.45
@export var off_time: float = 0.55
@export var phase: float = 0.0
## False holds it dark (V2: a dying interior tube in tod_interior, switched off by day by
## ArenaTimeOfDay.set_light_level); the hazard blinkers stay true.
var lit: bool = true

var _t: float = 0.0


func _ready() -> void:
	_t = phase


func _process(delta: float) -> void:
	# A zero (or negative) period would make fmod return NaN: hold the light steady instead.
	var period: float = on_time + off_time
	if period <= 0.001:
		visible = lit
		return
	_t = fmod(_t + delta, period)
	# Hidden while dark (not energy 0): a hidden light is culled from the frame.
	visible = lit and _t < on_time
