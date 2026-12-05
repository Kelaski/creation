extends MoveTestBase
## Sliding up a stair flight (its collision is a smooth ramp: 4 m up over 5 m, like the school's
## and library's flights) works like any uphill slide: the slide stays on the ramp, never pops up
## it in hops (each hop a landing, and no uphill slowdown while in the air), and slows going up.
## A slide still rides up over a low box (a planter) in its way. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/stair_slide_check.tscn

const RAMP_X: float = -70.0  ## a clear patch of the test arena
const RAMP_Z0: float = 40.0  ## the ramp's foot (height 0)...
const RAMP_Z1: float = 35.0  ## ...to its top (height 4), going -z (the way yaw 0 faces)
const BOX_X: float = -80.0
const BOX_Z: float = 40.0
const BOX_H: float = 0.4


func _ready() -> void:
	await _setup()
	_add_ramp()
	_add_box()
	await _slide_up_stairs(Vector3.ZERO, true)
	await _slide_up_stairs(Vector3(0, 0, -16), false)
	await _slide_over_low_box()
	_finish()


func _add_ramp() -> void:
	var hull := ConvexPolygonShape3D.new()
	var pts := PackedVector3Array()
	for x: float in [RAMP_X - 1.0, RAMP_X + 1.0]:
		pts.append(Vector3(x, 0.0, RAMP_Z0))
		pts.append(Vector3(x, 0.0, RAMP_Z1))
		pts.append(Vector3(x, 4.0, RAMP_Z1))
	hull.points = pts
	_add_static(hull, Vector3.ZERO)


func _add_box() -> void:
	var box := BoxShape3D.new()
	box.size = Vector3(2.0, BOX_H, 1.0)
	_add_static(box, Vector3(BOX_X, BOX_H * 0.5, BOX_Z))


func _add_static(s: Shape3D, at: Vector3) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = Motor.L_FLOOR
	body.collision_mask = 0
	body.position = at
	var shape := CollisionShape3D.new()
	shape.shape = s
	body.add_child(shape)
	add_child(body)


func _ramp_y(z: float) -> float:
	return clampf((RAMP_Z0 - z) / (RAMP_Z0 - RAMP_Z1), 0.0, 1.0) * 4.0


## Sprints in (run_up) or arrives sliding at `vel`, slides up the flight and checks the climb.
func _slide_up_stairs(vel: Vector3, run_up: bool) -> void:
	var what: String = "sprint-in slide" if run_up else "%.0f m/s slide" % vel.length()
	await _place(Vector3(RAMP_X, 0.05, RAMP_Z0 + (12.0 if run_up else 4.0)), vel)
	if run_up:
		for i: int in 60:
			_set_input(Vector2(0, -1), 0.0)
			await _step()
	var entry: float = -1.0
	var top_speed: float = -1.0
	var max_above: float = 0.0
	var peak: float = 0.0
	var lands: int = 0
	var end_y: float = 0.0
	for i: int in 90:
		_set_input(Vector2(0, -1), 0.0, false, false, true, i == 0)
		await _step()
		var z: float = _p.global_position.z
		if entry < 0.0 and z < RAMP_Z0 - 0.3:
			entry = _hspeed()
			lands = _p.motor.land_count
		if entry >= 0.0 and top_speed < 0.0:
			peak = maxf(peak, _hspeed())
			max_above = maxf(max_above, _p.global_position.y - _ramp_y(z))
			if z < RAMP_Z1 or not _p.motor.sliding:  # over the top, or the slide ran out of speed
				top_speed = _hspeed()
				end_y = _p.global_position.y
				lands = _p.motor.land_count - lands
	_check(top_speed >= 0.0, "%s: got onto the stairs and the slide ended or topped out" % what)
	if top_speed < 0.0:
		return
	_check(peak <= entry + 0.01, "%s: no speed gained going up (entry %.2f, peak %.2f)" % [what, entry, peak])
	_check(top_speed < entry - 4.0, "%s: slows going up like a slope (entry %.2f, end %.2f at %.2f m up)" % [what, entry, top_speed, end_y])
	_check(max_above < 0.15, "%s: stays on the stairs, never popped up (%.2f m above)" % [what, max_above])
	_check(lands == 0, "%s: no landings on the way up (%d)" % [what, lands])


func _slide_over_low_box() -> void:
	await _place(Vector3(BOX_X, 0.05, BOX_Z + 4.0), Vector3(0, 0, -10))
	var past: bool = false
	for i: int in 60:
		_set_input(Vector2(0, -1), 0.0, false, false, true, i == 0)
		await _step()
		if _p.global_position.z < BOX_Z - 0.5:
			past = true
			break
	_check(past, "a slide still rides up over a %.1f m box (z %.2f)" % [BOX_H, _p.global_position.z])
