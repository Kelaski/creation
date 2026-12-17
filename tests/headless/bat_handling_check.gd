extends MoveTestBase
## The bat's handling (docs/decisions/2026-12-15-animation-redo.md): held in a batter's stance, a swing
## coils, sweeps across to the left and comes back over the shoulder without ever jumping, ready before the
## next; the twirl, draw and inspect end in the stance and a swing cancels them. Others see the same, their
## fists on the handle, and every sound plays once in both views.
##   tests/tools/run_headless.sh bat_handling_check

const ELBOW: Dictionary[StringName, Vector3] = {&"L": Vector3(-0.34, -0.42, 0.02), &"R": Vector3(0.36, -0.42, 0.05)}  ## yours, in your view

var _vm: ViewModel
var _wm: WorldModel
var _w: PlayerWeapon
var _mine: Array[String] = []
var _theirs: Array[String] = []


func _ready() -> void:
	await _setup()
	_p.input.set_multiplayer_authority(1)
	_p.head.setup(_p, true)
	_vm = _p.view_model
	_wm = _p.world_model
	_vm.setup(_p, true)
	_w = _p.weapon
	_w.weapon_id = "bat"
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _wm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	_vm.beat.connect(func(s: String) -> void: _mine.append(s))
	_wm.beat.connect(func(s: String) -> void: _theirs.append(s))
	_run(90)
	_check(_mine.is_empty() and _theirs.is_empty(), "nothing is heard from a bat held still (%s)" % [_mine])
	_swing()
	_shows()
	_finish()


func _run(frames: int) -> void:
	for i: int in frames:
		_vm._process(DT)
		_wm._process(DT)


func _fire() -> void:
	_w.shot_count += 1
	_vm.raise_for_shot()
	_vm.on_fired()


func _tip(of: Transform3D) -> Vector3:
	return of * Vector3(0.0, 0.0, -0.8)


func _swing() -> void:
	var rest: Transform3D = _vm.transform
	var far: Transform3D = _wm._model.transform
	_check(_tip(rest).y > rest.origin.y + 0.35 and rest.origin.x > 0.15 and _tip(rest).z > rest.origin.z + 0.1, "a batter's stance: raised and cocked back over the right shoulder")
	for h: StringName in [&"R", &"L"]:
		var at: Transform3D = rest * _vm._model.transform * _vm._hands.node(h).transform
		var cuff: Vector3 = ViewHands.CUFF_L * (Vector3.ONE if h == &"L" else Vector3(-1.0, 1.0, 1.0))
		var off: float = rad_to_deg((at.basis * cuff).angle_to(ELBOW[h] - at.origin))
		_check(off < 45.0, "%s: its cuff points back at your elbow (%.0f degrees off)" % [h, off])
	_fire()
	var across: float = INF  # s until the barrel is past the middle
	var left: float = INF
	var their_left: float = INF
	var jump: float = 0.0
	var last: Transform3D = rest
	var blade := _vm._model.get_node(^"Blade") as Node3D
	var spun: float = 0.0
	var was: Basis = blade.basis
	for i: int in roundi(_w.shot_interval() / DT):
		_run(1)
		var tip: Vector3 = _tip(_vm.transform)
		if tip.x < 0.0:
			across = minf(across, i * DT)
		left = minf(left, tip.x)
		their_left = minf(their_left, _tip(_wm._model.transform).x - _tip(far).x)
		if i * DT > 0.3:
			jump = maxf(jump, _tip(last).distance_to(tip))
		last = _vm.transform
		spun += was.get_rotation_quaternion().angle_to(blade.basis.get_rotation_quaternion())
		was = blade.basis
	_check(across < 0.16, "a swing is through the middle at once, as it hits (%.2f s)" % across)
	_check(left < -0.6 and their_left < -0.6, "it sweeps across to the left for you and others (%.2f, %.2f m)" % [left, their_left])
	_check(jump < 0.2, "and comes back without a jump (%.2f m in a frame)" % jump)
	_check(_near(_vm.transform, rest) and _near(_wm._model.transform, far), "back in the stance before the next")
	_check(spun > TAU, "the saw blade spins with it")
	_heard("a swing", ["bat_swing", "bat_grip"])


func _shows() -> void:
	var rest: Transform3D = _vm.transform
	var far: Transform3D = _wm._model.transform
	for kind: StringName in [GunShow.DRAW, GunShow.TWIRL, GunShow.INSPECT]:
		_mine.clear()
		_theirs.clear()
		match kind:
			GunShow.DRAW:
				_p.life.respawn_count += 1
			GunShow.TWIRL:
				_check(_vm.twirl(), "Reload twirls the bat")
				_wm.inspect(true)
			_:
				_vm.inspect()
				_wm.inspect()
		_run(200)
		_check(_near(_vm.transform, rest) and _near(_wm._model.transform, far), "the %s ends in the stance" % kind)
		var sounds: Array[String] = []
		for b: Array in WeaponModel.BEATS["bat"][kind] as Array:
			sounds.append(b[1])
		_heard("the %s" % kind, sounds)
	_vm.twirl()
	_run(20)
	_fire()
	_check(not _vm.showing(), "a swing cancels the twirl")
	_run(120)


func _heard(what: String, sounds: Array[String]) -> void:
	for s: String in sounds:
		_check(_mine.count(s) == 1 and _theirs.count(s) == 1, "%s: %s once for you and others (%d, %d)" % [what, s, _mine.count(s), _theirs.count(s)])
		_check(Sfx.streams.has(s) and s in Effects.SOUNDS_USED, "Sfx has %s" % s)


func _near(a: Transform3D, b: Transform3D) -> bool:
	return a.origin.distance_to(b.origin) < 0.004 and rad_to_deg(a.basis.orthonormalized().get_rotation_quaternion().angle_to(b.basis.orthonormalized().get_rotation_quaternion())) < 0.8
