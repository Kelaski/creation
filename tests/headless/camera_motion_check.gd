extends MoveTestBase
## Camera effects for speed (docs/decisions/2026-12-14-fov-horizontal.md): your view leans in slides,
## fast strafes and wall runs without moving your aim, and the Camera motion setting scales it all down to
## none.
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
	_check(slide > 0.08 and slide < 0.14, "a straight slide leans (%.3f rad)" % slide)
	_still()
	m.wallrunning = true
	m.wall_side = 1
	var wall: float = _settled()
	m.wall_side = -1
	_check(wall > 0.18 and is_equal_approx(_settled(), -wall), "a wall run leans away from the wall, about 12 degrees (%.3f rad)" % wall)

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
	_gun()
	GameSettings.reset()
	_finish()


## The gun leans further the way the view does and jolts when a slide or wall run starts; not aimed,
## and scaled by Camera motion like the rest.
func _gun() -> void:
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	_settled()
	_gun_settle(vm)
	var level: Vector3 = vm.rotation
	var level_x: float = vm.position.x
	_p.velocity = Vector3(0.0, 0.0, -12.0)
	_p.motor.sliding = true
	_check(_gun_jolt(vm) > deg_to_rad(2.0), "starting a slide jolts the gun")
	_still()
	_settled()
	_gun_settle(vm)
	_p.motor.wallrunning = true
	for side: int in [1, -1]:
		_p.motor.wall_side = side
		_settled()
		_gun_settle(vm)
		var roll: float = vm.rotation.z - level.z
		_check(signf(roll) == float(side) and absf(roll) > deg_to_rad(5.0), "wall on side %d: the gun tilts with the view (%.1f degrees more)" % [side, rad_to_deg(roll)])
		var hung: float = vm.position.x - level_x
		_check(signf(hung) == -float(side) and absf(hung) > 0.02, "wall on side %d: the gun hangs to the low side (%.1f cm)" % [side, hung * 100.0])
	_p.weapon.ads_t = 1.0
	_gun_settle(vm)
	_check(absf(vm.rotation.z) < 0.001, "aimed: the gun stays level with the sights (%.4f rad)" % vm.rotation.z)
	_p.weapon.ads_t = 0.0
	GameSettings.camera_motion = 0.0
	_still()
	_settled()
	_gun_settle(vm)
	_p.motor.wallrunning = true
	_p.motor.wall_side = 1
	_check(_gun_jolt(vm) < 0.001, "Camera motion 0%: no gun tilt or jolt")
	GameSettings.camera_motion = 1.0
	_still()


func _gun_settle(vm: ViewModel) -> void:
	for n: int in 180:
		vm._process(1.0 / 60.0)


## The most the gun turns from where it was over the next 0.3 s, the view's own lean held still (radians).
func _gun_jolt(vm: ViewModel) -> float:
	var from: Basis = vm.basis
	var most: float = 0.0
	for n: int in 18:
		vm._process(1.0 / 60.0)
		most = maxf(most, from.get_rotation_quaternion().angle_to(vm.basis.get_rotation_quaternion()))
	return most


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
