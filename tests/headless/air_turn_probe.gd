extends MoveTestBase
## Measurement, not a pass/fail check: horizontal speed after turning 90 degrees in the air,
## starting at 12 m/s, with three key combinations. Prints AIRTURN lines.
##   godot --headless --path . res://tests/headless/air_turn_probe.tscn


func _ready() -> void:
	await _setup()
	for keys: Array in [["W", Vector2(0, -1)], ["W+D", Vector2(1, -1)], ["D", Vector2(1, 0)], ["none", Vector2.ZERO]]:
		for ticks: int in [15, 30, 60]:
			await _turn(keys[0], keys[1], ticks)
	_finish()


## Turns right (yaw decreasing) by 90 degrees over `ticks` ticks, high in the air.
func _turn(label: String, move: Vector2, ticks: int) -> void:
	await _place(Vector3(-60, 60, 70), Vector3(0, 0, -12))
	var yaw: float = 0.0
	var low: float = 99.0
	for i: int in ticks:
		yaw -= (PI * 0.5) / ticks
		_set_input(move, yaw)
		await _step()
		low = minf(low, _hspeed())
	print("AIRTURN keys=%s over=%.2fs end=%.3f lowest=%.3f" % [label, ticks / 60.0, _hspeed(), low])
