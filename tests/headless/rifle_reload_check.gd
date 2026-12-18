extends MoveTestBase
## The rifle's handling (docs/decisions/2026-12-15-animation-redo.md): with rounds left the old
## magazine is ripped out and thrown away; from empty it is flung off, the new one slapped home and the
## handle racked by the right hand. The spare one is in the hand from off the screen until it is
## seated, every beat plays once in both views, and both hands come from arms that could be yours.
##   tests/tools/run_headless.sh rifle_reload_check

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
	_w.weapon_id = "ar"
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _wm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	_vm.beat.connect(func(s: String) -> void: _mine.append(s))
	_wm.beat.connect(func(s: String) -> void: _theirs.append(s))
	_run(60)
	_reload(12, ["ar_rip", "ar_seat"], "ar_rack")
	_reload(0, ["ar_fling", "ar_seat", "ar_slap", "ar_rack"], "ar_rip")
	_shows()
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


func _reload(ammo: int, heard: Array, never: String) -> void:
	var what: String = "from empty" if ammo == 0 else "with rounds left"
	var rest: Transform3D = _vm.transform
	_w.ammo = ammo
	_w._start_reload()
	_mine.clear()
	_theirs.clear()
	var turn: float = 0.0
	var bump: float = 0.0
	var loose: float = 0.0
	var loose_at: float = 0.0
	var pops: Array[String] = []
	var racked: Array[StringName] = []
	var mag := _vm._model.get_node(^"Mag") as Node3D
	var spare := _vm._model.get_node(^"Spare") as Node3D
	var was: Array[bool] = [true, false]
	var rounds := mag.get_node(^"Rounds") as Node3D
	_check((mag as MeshInstance3D).get_aabb().size.x < 0.05, "one magazine, not two side by side (%.3f m wide)" % (mag as MeshInstance3D).get_aabb().size.x)
	_run(1)
	_check(rounds.visible == (ammo > 0) and (spare.get_node(^"Rounds") as Node3D).visible, "%s: rounds show in the old magazine only if it has some, and in the new one" % what)
	var in_sight: Array[bool] = [false, false]  # last frame
	var both: int = 0
	while _w.reloading > 0.0:
		_run(1)
		turn = maxf(turn, _angle(_vm.transform, rest))
		bump = maxf(bump, rad_to_deg(_p.head.bump_now().length()))
		var now: Array[bool] = [mag.visible, spare.visible]
		both += int(now[0] and now[1] and _seen(mag) and _seen(spare))
		if now != was:  # a magazine only comes or goes off the screen, or as the spare one becomes the gun's
			var swap: bool = now[0] != was[0] and now[1] != was[1] and mag.position.distance_to(spare.position) < 0.002
			for i: int in 2:
				if not swap and now[i] != was[i] and (_seen([mag, spare][i]) if now[i] else in_sight[i]):
					pops.append("%s %.2f" % [["old", "new"][i], _vm._last_frac])
		was = now
		in_sight = [_seen(mag), _seen(spare)]
		if spare.visible and _seen(spare) and _vm._last_frac < (0.44 if ammo == 0 else 0.6):
			var far: float = _vm._hands.position_of(&"L").distance_to(spare.transform * Vector3(0.0, -0.1, 0.0))
			if far > loose:
				loose = far
				loose_at = _vm._last_frac
		for h: StringName in [&"L", &"R"]:
			if String((_vm._hands._now[h] as Array)[0]) == "Charge" and not h in racked:
				racked.append(h)
			_arm(h, "%s %s %.2f" % [h, what, _vm._last_frac])
		_w.reloading -= DT
	_w.reloading = 0.0
	_w.ammo = _w.stats().mag
	_check(turn > 35.0, "%s: the whole gun is thrown about (%.0f deg)" % [what, turn])
	_check(rounds.visible, "%s: rounds show in the seated magazine" % what)
	_check(pops.is_empty() and mag.visible and not spare.visible, "%s: no magazine pops in or out of sight (%s)" % [what, pops])
	_check(both == 0, "%s: only one magazine is in sight at a time (%d frames)" % [what, both])
	_check(loose > 0.0 and loose < 0.07, "%s: your hand has the new magazine all the way (%.3f m at %.2f)" % [what, loose, loose_at])
	_check(racked == ([&"R"] if ammo == 0 else []), "%s: the right hand racks the handle only from empty (%s)" % [what, racked])
	_check(bump > 0.5 and bump < 2.5, "%s: the view bumps with it (%.1f deg)" % [what, bump])
	for s: String in heard:
		_check(_mine.count(s) == 1 and _theirs.count(s) == 1, "%s: %s once for you and others (%d, %d)" % [what, s, _mine.count(s), _theirs.count(s)])
		_check(Sfx.streams.has(s), "Sfx has %s" % s)
	_check(not never in _mine, "%s: no %s" % [what, never])
	_run(60)
	_check(_vm.transform.origin.distance_to(rest.origin) < 0.004 and _angle(_vm.transform, rest) < 0.8, "%s: it ends back in the hip hold" % what)


func _shows() -> void:
	for kind: StringName in [GunShow.DRAW, GunShow.INSPECT]:
		_vm._show.play(kind, "ar")
		_check(_vm._show.active(), "the rifle has a %s" % kind)
		var moved: float = 0.0
		var rest: Transform3D = _vm.transform
		for i: int in 240:
			if not _vm._show.active():
				break
			_run(1)
			moved = maxf(moved, _angle(_vm.transform, rest))
			for h: StringName in [&"L", &"R"]:
				_arm(h, "%s %s %.2f" % [h, kind, _vm._show.progress()])
		_check(moved > 15.0, "its %s moves the gun (%.0f deg)" % [kind, moved])
		_run(30)


## Whether any of a magazine is on the screen (its ends and middle, at the widest Weapon FOV).
func _seen(m: Node3D) -> bool:
	for y: float in [0.02, -0.09, -0.2]:
		var at: Vector3 = _vm.transform * _vm._model.transform * m.transform * Vector3(0.0, y, 0.0)
		if at.z < 0.0 and absf(at.x) < -at.z * 1.78 and absf(at.y) < -at.z:
			return true
	return false


func _arm(h: StringName, when: String) -> void:
	var at: Transform3D = _vm.transform * _vm._model.transform * _vm._hands.node(h).transform
	if -at.origin.y > 0.6 * -at.origin.z or float(_vm._hands._blend[h]) < 1.0:
		return  # below the screen, or turning on its way to the next hold
	if _same_hold(h):
		return  # the approved hold on the gun
	var cuff: Vector3 = ViewHands.CUFF_L * (Vector3.ONE if h == &"L" else Vector3(-1.0, 1.0, 1.0))
	var off: float = rad_to_deg((at.basis * cuff).angle_to(ELBOW[h] - at.origin))
	if off > ARM_MAX:
		_bad[when] = off


func _same_hold(h: StringName) -> bool:
	return ViewHands._same(_vm._hands._now[h], (WeaponModel.HAND_REST["ar"] as Dictionary)[h])


func _angle(a: Transform3D, b: Transform3D) -> float:
	return rad_to_deg(a.basis.orthonormalized().get_rotation_quaternion().angle_to(b.basis.orthonormalized().get_rotation_quaternion()))
