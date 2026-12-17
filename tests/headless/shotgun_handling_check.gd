extends MoveTestBase
## The shotgun's handling (docs/decisions/2026-12-15-animation-redo.md): the gun is thrown over to load and
## back again, each shell lands with one kick, the pump racks hard between shots and after a reload from
## empty (the bolt with it, a spent shell flying out), and it has a draw and an inspect. Every beat plays
## once in both views, others see the same motion, and both hands come from arms that could be yours.
## How a shell goes in: shotgun_reload_check.
##   tests/tools/run_headless.sh shotgun_handling_check

const ELBOW: Dictionary[StringName, Vector3] = {&"L": Vector3(-0.34, -0.42, 0.02), &"R": Vector3(0.36, -0.42, 0.05)}  ## m in your view
const ARM_MAX: float = 45.0  ## degrees a cuff may point off its elbow

var _vm: ViewModel
var _wm: WorldModel
var _w: PlayerWeapon
var _mine: Array[String] = []
var _theirs: Array[String] = []
var _bad: Dictionary[String, float] = {}


func _ready() -> void:
	await _setup()
	_p.input.set_multiplayer_authority(1)
	_p.head.setup(_p, true)
	_vm = _p.view_model
	_wm = _p.world_model
	_vm.setup(_p, true)
	_w = _p.weapon
	_w.weapon_id = "shotgun"
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _wm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	_vm.beat.connect(func(s: String) -> void: _mine.append(s))
	_wm.beat.connect(func(s: String) -> void: _theirs.append(s))
	_run(90)
	_check(_mine.is_empty() and _theirs.is_empty(), "nothing is heard from a gun held still (%s)" % [_mine])
	_shot()
	_one_by_one()
	_from_empty()
	_shows()
	_shells_fly()
	var off: Array[String] = []
	for k: String in _bad:
		off.append("%s %.0f" % [k, _bad[k]])
	_check(off.is_empty(), "both hands come from your own elbows (degrees off, at most %.0f: %s)" % [ARM_MAX, ", ".join(off)])
	_finish()


func _run(frames: int) -> void:
	for i: int in frames:
		_vm._process(DT)
		_wm._process(DT)
		_p.head._process(DT)


func _clear_heard() -> void:
	_mine.clear()
	_theirs.clear()


func _heard(what: String, sounds: Dictionary[String, int]) -> void:
	for s: String in sounds:
		_check(_mine.count(s) == sounds[s] and _theirs.count(s) == sounds[s], "%s: %s %d times for you and others (%d, %d)" % [what, s, sounds[s], _mine.count(s), _theirs.count(s)])
		_check(Sfx.streams.has(s) and s in Effects.SOUNDS_USED, "Sfx has %s" % s)


## The pump between shots: yanked back, slammed home, the bolt with it, and home before the next shot.
func _shot() -> void:
	_clear_heard()
	_w.shot_count += 1
	_vm.on_fired()
	var pump := _vm._model.get_node(^"Pump") as Node3D
	var bolt := _vm._model.get_node(^"Bolt") as Node3D
	var far: float = 0.0
	var open: float = 0.0
	var slam: float = 0.0
	var last: float = 0.0
	for i: int in roundi(_w.shot_interval() / DT):
		_run(1)
		var back: float = pump.position.z - (pump.get_meta(&"rest") as Vector3).z
		far = maxf(far, back)
		slam = maxf(slam, last - back)
		last = back
		open = maxf(open, bolt.position.z - (bolt.get_meta(&"rest") as Vector3).z)
	_check(far > 0.08 and last < 0.002, "between shots: the pump goes all the way back and home again (%.3f m, %.3f left)" % [far, last])
	_check(open > 0.06, "between shots: the bolt opens the port with it (%.3f m)" % open)
	_check(slam > 0.02, "between shots: the pump is slammed home (%.3f m in a frame)" % slam)
	_heard("between shots", {"sg_pump_back": 1, "sg_pump_home": 1})


func _one_by_one() -> void:
	var rest: Transform3D = _vm.transform
	_clear_heard()
	_w.ammo = 3
	_w._start_reload()
	var most: float = 0.0
	var theirs: float = 0.0
	var world_rest: Transform3D = _wm._model.transform
	var flat: bool = false
	var bump: float = 0.0
	for r: int in 3:
		_w.reloading = _w.reload_duration()
		while _w.reloading > 0.0:
			_run(1)
			most = maxf(most, _angle(_vm.transform, rest))
			theirs = maxf(theirs, _angle(_wm._model.transform, world_rest))
			bump = maxf(bump, rad_to_deg(_p.head.bump_now().length()))
			if r == 1:  # held open: the belly (gun -y) faces left and toward you, muzzle up
				flat = flat or -(_vm.transform.basis.orthonormalized().y).x > -0.5 or -(_vm.transform.basis.orthonormalized().z).y < 0.05
			_arms("one by one %d %.2f" % [r, _vm._last_frac])
			_w.reloading -= DT
		_w.ammo += 1
	_w.reloading = 0.0
	_check(most > 70.0, "one by one: the gun is thrown over (%.0f deg)" % most)
	_check(theirs > most - 15.0, "one by one: others see it thrown over as far (%.0f deg, yours %.0f)" % [theirs, most])
	_check(not flat, "one by one: its belly is turned left to your left hand, the muzzle up")
	_check(bump > 0.5 and bump < 2.5, "one by one: the view bumps as a shell lands (%.1f deg)" % bump)
	_run(60)
	_heard("one by one", {"sg_flip": 1, "sg_shell": 3, "sg_seat": 3, "sg_grab": 1, "sg_pump_back": 0})
	_check(_vm.transform.origin.distance_to(rest.origin) < 0.004 and _angle(_vm.transform, rest) < 0.8, "one by one: it ends back in the hip hold")


func _from_empty() -> void:
	var rest: Transform3D = _vm.transform
	_clear_heard()
	_w.ammo = 0
	_w._start_reload()
	_check(_w.reload_full, "from empty all six go in at once")
	var most: float = 0.0
	var theirs: float = 0.0
	var world_rest: Transform3D = _wm._model.transform
	var rolled: float = INF  # how far over the gun still is as the pump goes back
	var bump: float = 0.0
	var pump := _vm._model.get_node(^"Pump") as Node3D
	while _w.reloading > 0.0:
		_run(1)
		most = maxf(most, _angle(_vm.transform, rest))
		theirs = maxf(theirs, _angle(_wm._model.transform, world_rest))
		bump = maxf(bump, rad_to_deg(_p.head.bump_now().length()))
		if pump.position.z - (pump.get_meta(&"rest") as Vector3).z > 0.08:
			rolled = minf(rolled, absf(rad_to_deg(_vm.transform.basis.orthonormalized().get_euler().z)))
			_check(StringName((_vm._hands._now[&"L"] as Array)[0]) == &"Pump" and float(_vm._hands._blend[&"L"]) >= 1.0, "from empty: your hand is on the pump as it racks")
		_arms("from empty %.2f" % _vm._last_frac)
		_w.reloading -= DT
	_w.reloading = 0.0
	_w.ammo = _w.stats().mag
	_check(most > 70.0 and theirs > most - 15.0, "from empty: the gun is thrown over, for others too (%.0f, %.0f deg)" % [most, theirs])
	_check(rolled < 25.0, "from empty: it is racked the right way up, in front of you (rolled %.0f deg)" % rolled)
	_check(bump > 0.5 and bump < 2.5, "from empty: the view bumps with it (%.1f deg)" % bump)
	_heard("from empty", {"sg_flip": 1, "sg_seat": 6, "sg_pump_back": 1, "sg_pump_home": 1})
	_run(60)
	_check(_vm.transform.origin.distance_to(rest.origin) < 0.004 and _angle(_vm.transform, rest) < 0.8, "from empty: it ends back in the hip hold")


func _shows() -> void:
	for kind: StringName in [GunShow.DRAW, GunShow.INSPECT]:
		_clear_heard()
		_vm._show.play(kind, "shotgun")
		_wm._show.play(kind, "shotgun")
		_check(_vm._show.active(), "the shotgun has a %s" % kind)
		var moved: float = 0.0
		var racked: float = 0.0
		var rest: Transform3D = _vm.transform
		var pump := _vm._model.get_node(^"Pump") as Node3D
		for i: int in 240:
			if not _vm._show.active():
				break
			_run(1)
			moved = maxf(moved, _angle(_vm.transform, rest))
			racked = maxf(racked, pump.position.z - (pump.get_meta(&"rest") as Vector3).z)
			_arms("%s %.2f" % [kind, _vm._show.progress()])
		_check(moved > 15.0, "its %s moves the gun (%.0f deg)" % [kind, moved])
		_check(racked > 0.05, "its %s works the pump (%.3f m)" % [kind, racked])
		_check(not "sg_pump_back" in _mine and _mine.size() >= 2 and _mine == _theirs, "its %s is heard, and throws no shell out (%s)" % [kind, _mine])
		_run(30)


## A red shell comes out of the port on the pump: not with the shot, and not into your face.
func _shells_fly() -> void:
	_check(WeaponModel.EJECT.has("shotgun") and String(WeaponModel.EJECT_BEAT.get("shotgun", "")) == "sg_pump_back", "a spent shell flies out as the pump comes back")


func _arms(when: String) -> void:
	for h: StringName in [&"L", &"R"]:
		_arm(h, "%s %s" % [h, when])


func _arm(h: StringName, when: String) -> void:
	var at: Transform3D = _vm.transform * _vm._model.transform * _vm._hands.node(h).transform
	if -at.origin.y > 0.6 * -at.origin.z or float(_vm._hands._blend[h]) < 1.0:
		return  # below the screen, or turning on its way to the next hold
	if ViewHands._same(_vm._hands._now[h], (WeaponModel.HAND_REST["shotgun"] as Dictionary)[h]):
		return  # the approved hold on the gun
	var cuff: Vector3 = ViewHands.CUFF_L * (Vector3.ONE if h == &"L" else Vector3(-1.0, 1.0, 1.0))
	var off: float = rad_to_deg((at.basis * cuff).angle_to(ELBOW[h] - at.origin))
	if off > ARM_MAX:
		_bad[when] = off


func _angle(a: Transform3D, b: Transform3D) -> float:
	return rad_to_deg(a.basis.orthonormalized().get_rotation_quaternion().angle_to(b.basis.orthonormalized().get_rotation_quaternion()))
