extends MoveTestBase
## The launcher's reload (docs/decisions/2026-12-15-animation-redo.md): from empty the whole drum goes
## in at once and cannot be canceled, else one grenade at a time. Opening it dumps the empties, every
## beat plays its own sound once, in your game and on the gun others see, the view bumps without
## moving the aim, and a shot that breaks off a reload leaves a raised gun.
##   tests/tools/run_headless.sh launcher_reload_check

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
	_w.weapon_id = "gl"
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _wm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	_vm.beat.connect(func(s: String) -> void: _mine.append(s))
	_wm.beat.connect(func(s: String) -> void: _theirs.append(s))
	_run(40)
	_rules()
	_drum_at_once()
	_one_by_one()
	_shot_breaks_off()
	_finish()


func _run(frames: int) -> void:
	for i: int in frames:
		_vm._process(DT)
		_wm._process(DT)
		_p.head._process(DT)


func _rules() -> void:
	_w.ammo = 0
	_w._start_reload()
	_check(_w.reload_full, "from empty the launcher loads the whole drum at once")
	_check(_w.reload_duration() < _w.reload_time() * _w.stats().mag * 0.8, "quicker than one at a time (%.2f s vs %.2f s)" % [_w.reload_duration(), _w.reload_time() * _w.stats().mag])
	_w.reloading = 0.0
	_w.ammo = 2
	_w._start_reload()
	_check(not _w.reload_full, "with grenades left it loads one at a time")
	_w.reloading = 0.0
	_w.reload_full = false
	_w.ammo = _w.stats().mag
	_run(60)


## Runs the reload the weapon is in to its end, a frame at a time; `each` sees every frame.
func _through(each: Callable) -> void:
	while _w.reloading > 0.0:
		_run(1)
		each.call()
		_w.reloading -= DT
		if _w.reloading <= 0.0:
			_w.reloading = 0.0
			_w.ammo = _w.stats().mag if _w.reload_full else _w.ammo + 1
			if _w.ammo < _w.stats().mag:
				_w.reloading = _w.reload_duration()
			_w.reload_full = false


func _drum_at_once() -> void:
	var rest: Transform3D = _vm.transform
	for i: int in 4:
		_w.shot_count += 1
		_vm.on_fired()
		_run(40)
	_w.ammo = 0
	_w._start_reload()
	_mine.clear()
	_theirs.clear()
	var seen: Dictionary = {"turn": 0.0, "bump": 0.0, "least": 9, "most": 0, "off": 0.0, "held": 0}
	var yaw: float = _p.input.yaw
	var pitch: float = _p.input.pitch
	_through(func() -> void:
		seen.turn = maxf(seen.turn, _angle(_vm.transform, rest))
		seen.bump = maxf(seen.bump, rad_to_deg(_p.head.bump_now().length()))
		var shown: int = _cans(_vm._model)
		seen.least = mini(seen.least, shown)
		if seen.least == 0:
			seen.most = maxi(seen.most, shown)
		var plate := _vm._model.get_node(^"Loader") as Node3D
		if plate.visible and _vm._last_frac > 0.46 and _vm._last_frac < 0.6:
			seen.held += 1
			seen.off = maxf(seen.off, _vm._hands.position_of(&"L").distance_to(plate.position)))
	_check(seen.turn > 45.0, "the whole gun is thrown about (%.0f deg)" % seen.turn)
	_check(seen.least == 0 and seen.most == WeaponModel.CANS, "every empty falls out, then a full drum goes in (%d, %d)" % [seen.least, seen.most])
	_check(seen.held > 5 and seen.off < 0.12, "the hand has the loader plate all the way in (%.2f m)" % seen.off)
	_check(seen.bump > 0.6 and seen.bump < 2.5, "the view bumps with it (%.1f deg)" % seen.bump)
	_check(_p.input.yaw == yaw and _p.input.pitch == pitch, "and your aim stays put")
	for s: String in ["gl_open", "gl_dump", "gl_shove", "gl_close"]:
		_check(_mine.count(s) == 1, "you hear %s once (%d)" % [s, _mine.count(s)])
		_check(_theirs.count(s) == 1, "others hear %s once (%d)" % [s, _theirs.count(s)])
		_check(Sfx.streams.has(s), "Sfx has %s" % s)
	var reopened: float = 0.0
	for i: int in 60:
		_run(1)
		reopened = maxf(reopened, absf((_vm._model.get_node(^"Crane") as Node3D).rotation.z))
	_check(reopened < 0.01, "the drum stays shut once it has been flung shut (%.2f rad)" % reopened)
	_check(_near(_vm.transform, rest), "it ends back in the hip hold")
	_check(_p.head.bump_now().length() < 0.001, "and the view is still again")


func _one_by_one() -> void:
	var rest: Transform3D = _vm.transform
	for i: int in 2:
		_w.shot_count += 1
		_vm.on_fired()
		_run(40)
	_w.ammo = 2
	_w._start_reload()
	_mine.clear()
	_theirs.clear()
	var seen: Dictionary = {"least": 9}
	_through(func() -> void: seen.least = mini(seen.least, _cans(_vm._model)))
	_run(60)
	_check(seen.least == 4, "only the two fired cans fall out (%d stay)" % seen.least)
	for heard: Array[String] in [_mine, _theirs]:
		_check(heard.count("gl_open") == 1 and heard.count("gl_shove") == 2 and heard.count("gl_close") == 1, "opened once, two grenades shoved in, closed once (%s)" % [heard])
	_check(_near(_vm.transform, rest), "and it is back in its hold")


func _shot_breaks_off() -> void:
	var rest: Transform3D = _vm.transform
	for at: float in [0.2, 0.5, 0.9]:
		_w.ammo = 2
		_w._start_reload()
		_w.reloading = _w.reload_duration() * (1.0 - at)
		_run(30)
		_w.reloading = 0.0
		_run(1)  # the snap shut has begun
		_w.shot_count += 1
		_vm.raise_for_shot()
		_check(_near(_vm.transform, rest), "a shot %.1f into a grenade leaves the raised barrel (%.3f m off)" % [at, _vm.position.distance_to(rest.origin)])
		_vm.on_fired()
		_run(90)


## Cans sitting in the drum (not those falling out of it or on the plate).
func _cans(gun: Node3D) -> int:
	var drum := gun.get_node(^"Drum") as Node3D
	var n: int = 0
	for k: int in WeaponModel.CANS:
		var c := gun.get_node("Can%d" % k) as Node3D
		if c.visible and absf(c.position.z - drum.position.z - WeaponModel.CAN_SEAT) < 0.002:
			n += 1
	return n


func _near(a: Transform3D, b: Transform3D) -> bool:
	return a.origin.distance_to(b.origin) < 0.004 and _angle(a, b) < 0.8


func _angle(a: Transform3D, b: Transform3D) -> float:
	return rad_to_deg(a.basis.orthonormalized().get_rotation_quaternion().angle_to(b.basis.orthonormalized().get_rotation_quaternion()))
