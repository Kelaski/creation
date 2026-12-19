extends MoveTestBase
## Every weapon's punch as it is drawn (docs/decisions/2026-12-19-quick-melee.md): it lands early, is back
## in its hold before the next, plays the same for others, carries on through a shot, takes over from a
## reload and is heard once in each view.
##   tests/tools/run_headless.sh melee_anim_check

const LANDS_BY: float = 0.2  ## s: furthest out by then
const LEAST: float = 0.12  ## m the gun travels
const MOST_A_FRAME: float = 0.2  ## m in 1/60 s: faster reads as a jump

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
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _wm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	_vm.beat.connect(func(s: String) -> void: _mine.append(s))
	_wm.beat.connect(func(s: String) -> void: _theirs.append(s))
	for id: String in Weapons.ORDER:
		_w.weapon_id = id
		_w.refill()
		_run(90)
		_punch(id)
		_through_a_shot(id)
		if id != "bat":
			_from_a_reload(id)
	_finish()


func _run(frames: int) -> void:
	for i: int in frames:
		_vm._process(DT)
		_wm._process(DT)


func _near(a: Transform3D, b: Transform3D) -> bool:
	return a.origin.distance_to(b.origin) < 0.004 and rad_to_deg(a.basis.orthonormalized().get_rotation_quaternion().angle_to(b.basis.orthonormalized().get_rotation_quaternion())) < 0.8


func _punch(id: String) -> void:
	var rest: Transform3D = _vm.transform
	var far: Transform3D = _wm._model.transform
	_mine.clear()
	_theirs.clear()
	_w.melee_count += 1
	var most: float = 0.0
	var at: float = 0.0
	var theirs: float = 0.0
	var step: float = 0.0
	var last: Vector3 = rest.origin
	for i: int in roundi(_w.stats().melee_interval / DT):
		_run(1)
		var out: float = _vm.transform.origin.distance_to(rest.origin)
		step = maxf(step, _vm.transform.origin.distance_to(last))
		last = _vm.transform.origin
		if out > most:
			most = out
			at = (i + 1) * DT
		theirs = maxf(theirs, _wm._model.transform.origin.distance_to(far.origin))
	_check(most > LEAST and at <= LANDS_BY, "%s: thrown out %.2f m, furthest at %.2f s" % [id, most, at])
	_check(step < MOST_A_FRAME, "%s: never jumps (%.2f m in a frame)" % [id, step])
	_check(theirs > LEAST, "%s: others see it (%.2f m)" % [id, theirs])
	_check(_near(_vm.transform, rest) and _near(_wm._model.transform, far), "%s: back in its hold before the next" % id)
	_check(_mine.count("melee_swing") == 1 and _theirs.count("melee_swing") == 1, "%s: heard once in each view (%s, %s)" % [id, _mine, _theirs])


func _through_a_shot(id: String) -> void:
	var rest: Vector3 = _vm.transform.origin
	_w.melee_count += 1
	_run(6)
	_w.shot_count += 1
	_vm.raise_for_shot()
	_vm.on_fired()
	_run(1)
	_check(_vm.transform.origin.distance_to(rest) > LEAST * 0.5, "%s: a shot does not cut the punch short" % id)
	_run(150)


func _from_a_reload(id: String) -> void:
	var rest: Transform3D = _vm.transform
	_w.ammo = 1
	_w.reloading = _w.reload_duration() * 0.5
	_run(30)
	_check(_vm.transform.origin.distance_to(rest.origin) > 0.01, "%s: in a reload" % id)
	var before: Vector3 = _vm.transform.origin
	_w.reloading = 0.0
	_w.melee_count += 1
	_run(1)
	_check(_vm.transform.origin.distance_to(before) < MOST_A_FRAME, "%s: the punch takes over from the reload without a jump" % id)
	_run(90)
	_check(_near(_vm.transform, rest), "%s: and ends in the hold" % id)
	_w.refill()
	_run(60)
