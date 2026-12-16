extends MoveTestBase
## The sniper's handling (docs/decisions/2026-12-15-animation-redo.md): after a shot the gun is swung over
## flat on its left side, its port facing up, the right hand throws the bolt open (the spent case flies out), presses a
## fresh round in and slams the bolt home; it has a draw and an inspect. Every beat plays once in both
## views, others see the same motion, and both hands come from arms that could be yours.
##   tests/tools/run_headless.sh sniper_handling_check

const ELBOW: Dictionary[StringName, Vector3] = {&"L": Vector3(-0.34, -0.42, 0.02), &"R": Vector3(0.36, -0.42, 0.05)}  ## m in your view
const ARM_MAX: float = 45.0  ## degrees a cuff may point off its elbow

var _vm: ViewModel
var _wm: WorldModel
var _w: PlayerWeapon
var _mine: Array[String] = []
var _theirs: Array[String] = []
var _last_bolt: float = INF
var _bad: Dictionary[String, float] = {}


func _ready() -> void:
	await _setup()
	_p.input.set_multiplayer_authority(1)
	_p.head.setup(_p, true)
	_vm = _p.view_model
	_wm = _p.world_model
	_vm.setup(_p, true)
	_w = _p.weapon
	_w.weapon_id = "sniper"
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _wm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	_vm.beat.connect(func(s: String) -> void: _mine.append(s))
	_wm.beat.connect(func(s: String) -> void: _theirs.append(s))
	_run(90)
	_check(_mine.is_empty() and _theirs.is_empty(), "nothing is heard from a gun held still (%s)" % [_mine])
	_cycles()
	_reload()
	_shot_and_reload(false)
	_shot_and_reload(true)
	_shows()
	_check(WeaponModel.EJECT.has("sniper") and String(WeaponModel.EJECT_BEAT.get("sniper", "")) == "sn_back", "the spent case flies out as the bolt comes back")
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


func _bolt() -> Node3D:
	return _vm._model.get_node(^"Bolt") as Node3D


func _back() -> float:
	return _bolt().position.z - (_bolt().get_meta(&"rest") as Vector3).z


## The bolt between shots (a passive that refills the gun skips the reload).
func _cycles() -> void:
	_clear_heard()
	_w.ammo = 1
	_w.shot_count += 1
	_vm.on_fired()
	var far: float = 0.0
	for i: int in roundi(_w.shot_interval() / DT):
		_run(1)
		far = maxf(far, _back())
		_on_knob("between shots")
	_check(far > 0.075 and _back() < 0.001 and absf(_bolt().rotation.z) < 0.01, "between shots: the bolt goes all the way back and home again (%.3f m)" % far)
	_heard("between shots", {"sn_lift": 1, "sn_back": 1, "sn_home": 1, "sn_lock": 1, "sn_press": 0})


## Whenever the bolt is off its rest, the right hand is on its knob and has arrived there.
func _on_knob(when: String) -> void:
	if _last_bolt != INF and absf(_back() - _last_bolt) > 0.0005:
		var b: Array = _vm._hands._now[&"R"] as Array
		_check(StringName(b[0]) == &"Bolt", "%s: your hand is on the bolt as it moves" % when)
	_last_bolt = _back()


func _reload() -> void:
	var rest: Transform3D = _vm.transform
	var world_rest: Transform3D = _wm._model.transform
	_clear_heard()
	_w.ammo = 0
	_w._start_reload()
	var round_ := _vm._model.get_node(^"Round") as Node3D
	var most: float = 0.0
	var theirs: float = 0.0
	var bump: float = 0.0
	var side: float = INF
	var up: float = -INF
	var near: float = -INF
	var jump: float = 0.0
	var when: float = 0.0
	var before: Vector3 = Vector3.INF
	var off: float = 0.0
	var appears: float = 0.0
	var was: bool = false
	var slam: float = 0.0
	var last: float = 0.0
	while _w.reloading > 0.0:
		_run(1)
		var t: float = _vm._last_frac
		most = maxf(most, _angle(_vm.transform, rest))
		theirs = maxf(theirs, _angle(_wm._model.transform, world_rest))
		bump = maxf(bump, rad_to_deg(_p.head.bump_now().length()))
		slam = maxf(slam, last - _back())
		last = _back()
		_on_knob("reload")
		if t > 0.14 and t < 0.75:  # flat on its side (gun +x up), the muzzle about level
			var b: Basis = _vm.transform.basis.orthonormalized()
			side = minf(side, b.x.y)
			up = maxf(up, rad_to_deg(asin(-b.z.y)))
			near = maxf(near, _vm.transform.origin.z)
		var hand: Node3D = _vm._hands.node(&"R")
		var at: Vector3 = _vm.transform * _vm._model.transform * hand.position
		if before != Vector3.INF and _in_view(at) and _in_view(before):
			if at.distance_to(before) > jump:
				when = t
			jump = maxf(jump, at.distance_to(before))
		before = at
		if round_.visible and not was:
			appears = maxf(appears, 1.0 if _in_view(_vm.transform * _vm._model.transform * round_.position) else 0.0)
		was = round_.visible
		if round_.visible and t > 0.42 and t < 0.51:  # until the fingertips press it in
			off = maxf(off, hand.position.distance_to(round_.transform * WeaponModel._ROUND_HOLD))
		_arms("reload %.2f" % t)
		_w.reloading -= DT
	_w.reloading = 0.0
	_w.ammo = 1
	_check(most > 40.0 and theirs > 20.0, "reload: the gun is swung over, and tipped up for others (WorldModel.LONG) (%.0f, %.0f deg)" % [most, theirs])
	_check(side > 0.95, "reload: it lies flat on its side, the port facing up (%.2f)" % side)
	_check(up < 12.0, "reload: the muzzle is angled down, not up at the sky (%.0f deg)" % up)
	_check(near < -0.55, "reload: the gun is held off far enough not to fill the screen (%.2f m ahead)" % -near)
	_check(slam > 0.02, "reload: the bolt is slammed home (%.3f m in a frame)" % slam)
	_check(bump > 0.5 and bump < 2.5, "reload: the view bumps with it (%.1f deg)" % bump)
	_check(jump < 0.06, "reload: the right hand moves smoothly while you see it (%.1f cm in a frame, at %.2f)" % [jump * 100.0, when])
	_check(appears == 0.0, "reload: the fresh round comes up from out of sight")
	_check(off < 0.006, "reload: it is carried in the fingers (%.1f cm off)" % (off * 100.0))
	_heard("reload", {"sn_flip": 1, "sn_lift": 1, "sn_back": 1, "sn_round": 1, "sn_press": 1, "sn_home": 1, "sn_lock": 1, "sn_grab": 1})
	_run(60)
	_check(_vm.transform.origin.distance_to(rest.origin) < 0.004 and _angle(_vm.transform, rest) < 0.8, "reload: it ends back in the hip hold")


## A shot with the reload right behind it, as in play: the reload ends just as the next shot would be due,
## and must not work the bolt again, or a second case flies out of a gun just loaded. In play your own
## shot is announced (PlayerEvents.fired) after the view has seen the reload begin: `late`.
func _shot_and_reload(late: bool) -> void:
	_run(roundi(4.0 * _w.shot_interval() / DT))
	_clear_heard()
	_w.ammo = 0
	_w.shot_count += 1
	if not late:
		_vm.on_fired()
		_run(2)
	_w._start_reload()
	if late:
		_run(1)
		_vm.raise_for_shot()
		_vm._process(0.0)
		_vm.on_fired()
	while _w.reloading > 0.0:
		_run(1)
		_w.reloading -= DT
	_w.reloading = 0.0
	_w.ammo = 1
	_run(roundi(2.0 * _w.shot_interval() / DT))
	_heard("a shot and its reload%s" % (", announced late" if late else ""), {"sn_lift": 1, "sn_back": 1, "sn_home": 1, "sn_lock": 1})


## On your screen, at the default Weapon FOV (a point in your view).
func _in_view(at: Vector3) -> bool:
	return -at.y < 0.42 * -at.z and at.x < 0.75 * -at.z


func _shows() -> void:
	var seen: bool = false
	for kind: StringName in [GunShow.DRAW, GunShow.INSPECT]:
		_clear_heard()
		_vm._show.play(kind, "sniper")
		_wm._show.play(kind, "sniper")
		_check(_vm._show.active(), "the sniper has a %s" % kind)
		var moved: float = 0.0
		var racked: float = 0.0
		var rest: Transform3D = _vm.transform
		for i: int in 240:
			if not _vm._show.active():
				break
			_run(1)
			moved = maxf(moved, _angle(_vm.transform, rest))
			racked = maxf(racked, maxf(_back() * 10.0, absf(_bolt().rotation.z)))
			seen = seen or ((_vm._model.get_node(^"Round") as Node3D).visible and _back() > 0.04)
			_arms("%s %.2f" % [kind, _vm._show.progress()])
		_check(moved > 15.0, "its %s moves the gun (%.0f deg)" % [kind, moved])
		_check(racked > 0.4, "its %s works the bolt (%.2f)" % [kind, racked])
		_check(not "sn_back" in _mine and _mine.size() >= 2 and _mine == _theirs, "its %s is heard, and throws no shell out (%s)" % [kind, _mine])
		_run(30)
	_check(seen, "its inspect shows the round in the chamber")


func _arms(when: String) -> void:
	for h: StringName in [&"L", &"R"]:
		_arm(h, "%s %s" % [h, when])


func _arm(h: StringName, when: String) -> void:
	var at: Transform3D = _vm.transform * _vm._model.transform * _vm._hands.node(h).transform
	if -at.origin.y > 0.6 * -at.origin.z or float(_vm._hands._blend[h]) < 1.0:
		return  # below the screen, or turning on its way to the next hold
	if ViewHands._same(_vm._hands._now[h], (WeaponModel.HAND_REST["sniper"] as Dictionary)[h]):
		return  # the approved hold on the gun
	var cuff: Vector3 = ViewHands.CUFF_L * (Vector3.ONE if h == &"L" else Vector3(-1.0, 1.0, 1.0))
	if StringName((_vm._hands._now[h] as Array)[2]) in [&"cartridge", &"cartridge_push"]:
		cuff = Vector3(0.12, -0.22, 0.95)  # the outstretched hand's wrist (glove.py's flat())
	var off: float = rad_to_deg((at.basis * cuff).angle_to(ELBOW[h] - at.origin))
	if off > ARM_MAX:
		_bad[when] = off


func _angle(a: Transform3D, b: Transform3D) -> float:
	return rad_to_deg(a.basis.orthonormalized().get_rotation_quaternion().angle_to(b.basis.orthonormalized().get_rotation_quaternion()))
