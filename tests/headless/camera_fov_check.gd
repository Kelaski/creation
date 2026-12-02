extends MoveTestBase
## Your camera's field of view matches TagRush: 100 degrees, 106 while sprinting or sliding, and
## aiming zooms by the weapon's `zoom` as a true zoom (tan of the half-angle), easing there; the
## sniper's scope magnifies in its eyepiece instead, with the view round it unzoomed.
##   godot --headless --path . res://tests/headless/camera_fov_check.tscn


func _ready() -> void:
	await _setup(60.0)
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	var m: Motor = _p.motor
	var w: PlayerWeapon = _p.weapon
	_near(_p.head.camera.fov, 100.0, "the camera starts at 100 deg")
	m.sprinting = false
	m.sliding = false
	w.ads_t = 0.0
	_near(vm.target_fov(), 100.0, "standing / walking: 100 deg")
	m.sprinting = true
	_near(vm.target_fov(), 106.0, "sprinting: 106 deg")
	m.sprinting = false
	m.sliding = true
	_near(vm.target_fov(), 106.0, "sliding: 106 deg")
	m.sliding = false
	w.weapon_id = "ar"
	w.ads_t = 1.0
	await get_tree().process_frame  # the view model rebuilds for the weapon
	var want: float = rad_to_deg(2.0 * atan(tan(deg_to_rad(50.0)) / 1.5))
	_near(vm.target_fov(), want, "aimed rifle (zoom 1.5): %.1f deg" % want)
	w.weapon_id = "sniper"
	await get_tree().process_frame
	_near(vm.target_fov(), 100.0, "aimed sniper: the view stays at 100 deg (the scope's eyepiece magnifies)")
	_check(vm.scope_active(), "aimed sniper: the scope's live view is on")
	w.ads_t = 0.0
	await get_tree().process_frame
	_check(not vm.scope_active(), "not aiming: the scope's live view is off")
	w.weapon_id = "ar"
	m.sprinting = true
	for i: int in 60:
		await get_tree().process_frame
	_check(_p.head.camera.fov > 103.0, "the camera eases towards 106 while sprinting (now %.1f)" % _p.head.camera.fov)
	_finish()


func _near(got: float, want: float, what: String) -> void:
	_check(absf(got - want) < 0.05, "%s (got %.2f)" % [what, got])
