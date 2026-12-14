extends MoveTestBase
## Your camera's field of view matches TagRush: 100 degrees, 106 while sprinting or sliding, and
## aiming zooms by the weapon's `zoom` as a true zoom (tan of the half-angle), easing there. The
## sniper aimed in zooms the whole view (as Counter-Strike's AWP): its gun hides and the HUD's
## full-screen scope comes up.
##   godot --headless --path . res://tests/headless/camera_fov_check.tscn


func _ready() -> void:
	await _setup(60.0)
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	var m: Motor = _p.motor
	var w: PlayerWeapon = _p.weapon
	_near(_p.head.camera.fov, 100.0, "the camera starts at 100 deg")
	# Weapon FOV: your gun is drawn with its own FOV, whatever the world's
	var mat: ShaderMaterial = ViewModel.view_material(StandardMaterial3D.new())
	var got: Variant = mat.get_shader_parameter(&"view_fov")
	_check(got is float and is_equal_approx(got, GameSettings.vertical_fov(70.0)), "the gun is drawn at the default weapon FOV, 70 horizontal (%s)" % [got])
	GameSettings.weapon_fov = 50.0
	await get_tree().process_frame
	await get_tree().process_frame  # process_frame fires before this frame's _process
	got = mat.get_shader_parameter(&"view_fov")
	_check(got is float and is_equal_approx(got, 50.0), "weapon FOV 50 vertical: the gun is drawn at 50 deg (%s)" % [got])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	await get_tree().process_frame
	await get_tree().process_frame
	m.sprinting = false
	m.sliding = false
	w.ads_t = 0.0
	_near(vm.target_fov(), 100.0, "standing / walking: 100 deg")
	GameSettings.loaded = true
	GameSettings.fov = 110.0
	_near(vm.target_fov(), GameSettings.vertical_fov(110.0), "the FOV setting is horizontal: 110 gives the camera its vertical 77.6")
	GameSettings.reset()
	GameSettings.loaded = false
	m.sprinting = true
	_near(vm.target_fov(), 106.0, "sprinting: 106 deg")
	m.sprinting = false
	m.sliding = true
	_near(vm.target_fov(), 106.0, "sliding: 106 deg")
	# Faster than a sprint it widens further, whatever you are doing, up to 20 deg at the speed cap.
	var cap: float = m.tuning.speed_cap
	for pair: Vector2 in [Vector2(m.tuning.sprint, 106.0), Vector2((m.tuning.sprint + cap) * 0.5, 113.0), Vector2(cap, 120.0), Vector2(cap + 8.0, 120.0)]:
		_p.velocity = Vector3(0.0, -30.0, -pair.x)
		_near(vm.target_fov(), pair.y, "sliding at %.1f m/s" % pair.x)
	m.sliding = false
	_near(vm.target_fov(), 120.0, "flying at top speed, not sliding or sprinting")
	_p.velocity = Vector3(0.0, -30.0, -m.tuning.walk)
	_near(vm.target_fov(), 100.0, "at walking speed (falling does not count)")
	_p.velocity = Vector3(0.0, 0.0, -cap)
	m.sliding = true
	GameSettings.sprint_fov = false
	_near(vm.target_fov(), 100.0, "sprint widening off: sliding keeps 100 deg")
	m.sliding = false
	m.sprinting = true
	_near(vm.target_fov(), 100.0, "sprint widening off: sprinting keeps 100 deg")
	GameSettings.sprint_fov = true
	_p.velocity = Vector3.ZERO
	m.sprinting = false
	await _aimed_gun_fov(mat)
	w.weapon_id = "ar"
	w.ads_t = 1.0
	await get_tree().process_frame  # the view model rebuilds for the weapon
	var want: float = rad_to_deg(2.0 * atan(tan(deg_to_rad(50.0)) / 1.5))
	_near(vm.target_fov(), want, "aimed rifle (zoom 1.5): %.1f deg" % want)
	w.weapon_id = "sniper"
	await get_tree().process_frame
	var zoom: float = w.stats().zoom
	var want_s: float = rad_to_deg(2.0 * atan(tan(deg_to_rad(50.0)) / zoom))
	_near(vm.target_fov(), want_s, "aimed sniper (zoom %.1f): %.1f deg" % [zoom, want_s])
	_check(vm.scope_active(), "aimed sniper: the scope is up")
	var model := vm.get_node_or_null(^"Model_sniper") as Node3D
	_check(model != null and not model.visible, "aimed sniper: the gun is hidden behind the scope")
	var hud: PlayerHud = (load("res://ui/player_hud.tscn") as PackedScene).instantiate() as PlayerHud
	add_child(hud)
	hud.bind(_p)
	await get_tree().process_frame
	_check(hud.scope.visible, "aimed sniper: the HUD draws the full-screen scope")
	w.ads_t = 0.0
	await get_tree().process_frame
	await get_tree().process_frame
	_check(not vm.scope_active() and model.visible, "not aiming: no scope, the gun shows")
	_check(not hud.scope.visible, "not aiming: the HUD's scope is gone")
	await _sniper_shot_unscopes(vm, hud, want_s)
	hud.queue_free()
	w.weapon_id = "ar"
	m.sprinting = true
	for i: int in 60:
		await get_tree().process_frame
	_check(_p.head.camera.fov > 103.0, "the camera eases towards 106 while sprinting (now %.1f)" % _p.head.camera.fov)
	_finish()


func _near(got: float, want: float, what: String) -> void:
	_check(absf(got - want) < 0.05, "%s (got %.2f)" % [what, got])


## Aimed, every gun is drawn at its own fixed FOV whatever the Weapon FOV slider says; the slider
## only sets the hip (docs/decisions/2026-12-13-aiming-view-model-standards.md).
func _aimed_gun_fov(mat: ShaderMaterial) -> void:
	var w: PlayerWeapon = _p.weapon
	for id: String in ["ar", "shotgun", "gl", "sniper"]:
		w.weapon_id = id
		var aimed: float = WeaponModel.ads_fov(id)
		for slider: float in [GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_MAX]:
			GameSettings.weapon_fov = slider
			for share: float in [0.0, 0.5, 1.0]:
				w.ads_t = share
				await get_tree().process_frame
				await get_tree().process_frame
				_near(float(mat.get_shader_parameter(&"view_fov")), lerpf(slider, aimed, share), "%s, Weapon FOV %d, aimed %.1f: the gun's own FOV" % [id, slider, share])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	w.ads_t = 0.0
	await get_tree().process_frame
	await get_tree().process_frame


## A sniper shot with aim held: the view goes back to the normal FOV with no scope while the bolt
## cycles and it reloads, then zooms back into the scope by itself; with aim let go it stays out.
func _sniper_shot_unscopes(vm: ViewModel, hud: PlayerHud, zoomed: float) -> void:
	var w: PlayerWeapon = _p.weapon
	w.refill()
	for n: int in 20:
		await _tick_input(false, true)
	_near(vm.target_fov(), zoomed, "sniper scoped before the shot")
	await _tick_input(true, true)
	for n: int in 20:
		await _tick_input(false, true)
	_near(vm.target_fov(), 100.0, "after the shot, aim held: back to the normal 100 deg while it cycles and reloads")
	_check(not vm.scope_active() and not hud.scope.visible, "after the shot: no scope")
	var ticks: int = 0
	while (w.fire_cd > 0.0 or w.reloading > 0.0) and ticks < 400:
		await _tick_input(false, true)
		ticks += 1
	for n: int in 20:
		await _tick_input(false, true)
	_near(vm.target_fov(), zoomed, "cycle and reload done, aim still held: zoomed back in")
	_check(vm.scope_active() and hud.scope.visible, "and the scope is back up by itself")
	await _tick_input(true, true)
	for n: int in 200:
		await _tick_input(false, false)
	_near(vm.target_fov(), 100.0, "aim let go during the reload: it stays at 100 deg after")
	_check(not vm.scope_active(), "and no scope")


## One weapon tick with the trigger and aim as given, then a frame for the view model and the HUD.
func _tick_input(fire: bool, ads: bool) -> void:
	_set_input(Vector2.ZERO, 0.0)
	var i: PlayerInput = _p.input
	i.fire_held = fire
	i.fire_pressed = fire
	i.ads_held = ads
	i.reload_pressed = false
	await _step()
	await get_tree().process_frame
