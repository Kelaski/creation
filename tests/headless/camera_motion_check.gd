extends MoveTestBase
## Camera effects for speed (docs/decisions/2026-12-14-fov-horizontal.md): your view leans in slides,
## fast strafes and wall runs without moving your aim, the Camera motion setting scales it all down to
## none, and a wind sound comes up at high speed.
##   tests/tools/run_headless.sh camera_motion_check

var _head: PlayerCamera


func _ready() -> void:
	await _setup(60.0)
	_head = _p.head
	_head.setup(_p, true)
	_p.set_physics_process(false)
	_still()
	var m: Motor = _p.motor
	_lean(0.0, "standing: level")
	_p.velocity = Vector3(m.tuning.walk, 0.0, 0.0)
	_lean(0.0, "walking sideways: level")
	_p.velocity = Vector3(0.0, 0.0, -18.0)
	_lean(0.0, "fast straight ahead: level")
	_p.velocity = Vector3(18.0, 0.0, 0.0)
	var right: float = _settled()
	_p.velocity = Vector3(-18.0, 0.0, 0.0)
	var left: float = _settled()
	_check(right < -0.02 and is_equal_approx(left, -right), "a fast strafe leans into the way you go, the same both ways (right %.3f, left %.3f)" % [right, left])
	_p.velocity = Vector3(0.0, 0.0, -12.0)
	m.sliding = true
	var slide: float = absf(_settled())
	_check(slide > 0.03 and slide < 0.08, "a straight slide leans (%.3f rad)" % slide)
	_still()
	m.wallrunning = true
	m.wall_side = 1
	var wall: float = _settled()
	m.wall_side = -1
	_check(wall > 0.1 and is_equal_approx(_settled(), -wall), "a wall run leans away from the wall, more than the old 0.08 (%.3f rad)" % wall)

	# Nothing moves the aim: the view still looks exactly where the player looks.
	_p.input.yaw = 0.7
	_p.input.pitch = -0.3
	_settled()
	var aim: Vector3 = Basis.from_euler(Vector3(-0.3, 0.7, 0.0)) * Vector3.FORWARD
	_check((-_head.camera.global_basis.z).angle_to(aim) < 0.0005, "leaning does not move the aim")
	_p.input.yaw = 0.0
	_p.input.pitch = 0.0

	GameSettings.camera_motion = 0.5
	_check(absf(absf(_settled()) - wall * 0.5) < 0.0005, "Camera motion 50%: half the lean")
	GameSettings.camera_motion = 0.0
	_lean(0.0, "Camera motion 0%: no lean")
	_head.on_landed(15.0)
	_check(_head.get("_dip") == 0.0, "Camera motion 0%: no landing dip")
	GameSettings.camera_motion = 1.0
	_head.on_landed(15.0)
	_check(float(_head.get("_dip")) > 0.25, "a hard landing dips the view (%.2f m)" % float(_head.get("_dip")))
	_still()
	_wind()
	GameSettings.reset()
	_finish()


## The wind: silent up to a fast run, louder and higher the faster you go, gone with Camera motion off.
func _wind() -> void:
	_check(SpeedWind.level(_p.motor.tuning.sprint) == 0.0, "no wind at sprint speed")
	var mid: float = SpeedWind.level(16.0)
	_check(mid > 0.0 and mid < 1.0 and SpeedWind.level(_p.motor.tuning.speed_cap) == 1.0, "the wind rises to full at top speed (%.2f at 16 m/s)" % mid)
	var wind: SpeedWind = _head.wind
	_p.velocity = Vector3(0.0, 0.0, -20.0)
	for n: int in 60:
		wind.step(1.0 / 60.0)
	_check(wind.strength > 0.5 and wind.playing, "fast: the wind plays (%.2f)" % wind.strength)
	GameSettings.camera_motion = 0.0
	for n: int in 120:
		wind.step(1.0 / 60.0)
	_check(wind.strength == 0.0 and not wind.playing, "Camera motion 0%: no wind")
	GameSettings.camera_motion = 1.0
	_still()
	for n: int in 120:
		wind.step(1.0 / 60.0)
	_check(wind.strength == 0.0 and not wind.playing, "standing: no wind")


func _still() -> void:
	_p.velocity = Vector3.ZERO
	_p.motor.sliding = false
	_p.motor.wallrunning = false
	_p.motor.wall_side = 0


## The view's roll once it has eased in (radians).
func _settled() -> float:
	for n: int in 240:
		_head._process(1.0 / 60.0)
	return _head.rotation.z


func _lean(want: float, what: String) -> void:
	var got: float = _settled()
	_check(absf(got - want) < 0.0005, "%s (%.4f rad)" % [what, got])
