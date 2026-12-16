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
	_chambers_remember()
	_left_arm()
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
	_check(seen.least == 0 and seen.most == WeaponModel.CANS - WeaponModel.SPARES, "every empty falls out, then a full drum goes in (%d, %d)" % [seen.least, seen.most])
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
	_check(seen.least == 2, "only the two fired cans fall out (%d stay)" % seen.least)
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


## Every chamber keeps what is in it until a reload changes it: a fired can stays, blackened, in the
## chamber that fired it, whatever you do with the gun, in both views.
func _chambers_remember() -> void:
	_w.reloading = 0.0
	_w.ammo = _w.stats().mag
	_vm._act.reset("gl")
	_wm._act.reset("gl")
	_run(60)
	_check(_fresh(), "a full gun has no fired or empty chamber (%s)" % _chambers())
	_fire()
	var one: String = _chambers()
	_check(one.count("F") == 1 and one.count("L") == 3, "a shot leaves one fired can (%s)" % one)
	_fire()
	var two: String = _chambers()
	_check(two.count("F") == 2 and two.count("L") == 2, "two shots, two fired cans (%s)" % two)
	var kept: bool = true
	for i: int in 6:
		kept = kept and (one[i] != "F" or two[i] == "F")
	_check(kept, "the first stays in its own chamber as the drum turns (%s, %s)" % [one, two])
	_vm.inspect()
	_wm.inspect()
	var changed: String = ""
	for i: int in 240:
		_run(1)
		if _chambers() != two:
			changed = "%s at frame %d" % [_chambers(), i]
	_check(not _vm.showing() and changed == "", "an inspect, and the time after it, change nothing (%s)" % changed)
	# One grenade in, then a shot: one fired, one still empty.
	_w._start_reload()
	var once: bool = false
	while not once:
		_run(1)
		_w.reloading -= DT
		if _w.reloading <= 0.0:
			_w.ammo += 1
			_w.reloading = _w.reload_duration()
			once = true
	_run(6)
	_check(_chambers().count("F") == 0 and _chambers().count("E") == 1, "the fired cans fell out and one is replaced (%s)" % _chambers())
	_w.reloading = 0.0
	_fire()
	var mixed: String = _chambers()
	_check(mixed.count("F") == 1 and mixed.count("E") == 1, "broken off by a shot: one fired, one empty (%s)" % mixed)
	_fire()
	_fire()
	_check(_w.ammo == 0 and not "L" in _chambers(), "an empty gun has nothing left to fire in it (%s)" % _chambers())
	_w._start_reload()
	_through(func() -> void: pass)
	_run(60)
	for i: int in 3:
		_fire()
	_w._start_reload()
	var states: Array[String] = [_chambers()]
	_through(func() -> void:
		if _chambers() != states.back():
			states.append(_chambers()))
	var astray: int = 0
	for i: int in range(1, states.size()):
		for k: int in mini(states[i].length(), states[i - 1].length()):
			if states[i][k] != states[i - 1][k] and not (states[i - 1][k] + states[i][k]) in ["FE", "EL", "FL"]:  # FL: its can is still falling as the new one goes in
				astray += 1
	_check(astray == 0 and states.back().count("L") == 4, "one at a time, a chamber only goes from fired to empty to loaded (%s)" % [states])
	_run(60)
	_check(_fresh(), "reloaded, every chamber is fresh (%s)" % _chambers())


func _fire() -> void:
	_w.ammo -= 1
	_w.shot_count += 1
	_vm.raise_for_shot()
	_vm.on_fired()
	var before: String = ""
	var flips: int = 0
	for i: int in 60:
		_run(1)
		var now: String = _chambers()
		if before != "" and now != before:
			flips += 1
		before = now
	_check(flips == 0, "no can changes chamber while the drum turns (%d)" % flips)


## Four grenades, and the two spare chambers.
func _fresh() -> bool:
	return _chambers().count("L") == 4 and _chambers().count("J") == 2


## Each chamber of the drum, by its can: L loaded, F fired, E empty, J a spare one (launcher_junk_check). Both views must agree.
func _chambers() -> String:
	var out: Array[String] = ["", ""]
	for v: int in 2:
		var gun: Node3D = _vm._model if v == 0 else _wm._model
		for k: int in WeaponModel.CANS:
			var c := gun.get_node("Can%d" % k) as MeshInstance3D
			var soot: Variant = c.get_instance_shader_parameter(&"soot")
			out[v] += ("J" if _spare(gun, k) else "E") if not c.visible else ("F" if soot != null and float(soot) > 0.5 else "L")
	return out[0] if out[0] == out[1] else "%s/%s" % out


## Whether a find sits in chamber `k`.
func _spare(gun: Node3D, k: int) -> bool:
	var drum := gun.get_node(^"Drum") as Node3D
	var a: float = PI / 6.0 + float(k) * WeaponModel.DRUM_STEP + drum.rotation.z
	var at: Vector2 = Vector2(drum.position.x, drum.position.y) + Vector2.from_angle(a) * WeaponModel.CHAMBER_R
	for slot: int in WeaponModel.SPARES:
		var j := gun.get_node("Junk%d" % slot) as Node3D
		if j.get_children().any(func(c: Node) -> bool: return (c as Node3D).visible) and Vector2(j.position.x, j.position.y).distance_to(at) < 0.002:
			return true
	return false


## The left glove always points back at an arm that could be yours: its cuff toward your left elbow,
## which hangs low beside you, whatever the hand is doing.
func _left_arm() -> void:
	_w.reloading = 0.0
	_w.ammo = _w.stats().mag
	_vm._act.reset("gl")
	_run(60)
	_arm_worst = {}
	for i: int in 2:
		_fire()
	_w._start_reload()
	var over: Dictionary = {far = -INF}
	_through(func() -> void:
		_arm("one by one, %.2f" % _vm._last_frac)
		if (_vm._model.get_node(^"Round") as Node3D).visible:
			over.far = maxf(over.far, _vm._hands.position_of(&"L").x - (_vm._model.get_node(^"Drum") as Node3D).position.x))
	_check(over.far < -0.03, "loading one, the hand stays on the drum's near side, left of its axle (%.0f mm)" % (over.far * 1000.0))
	for i: int in 60:
		_run(1)
		_arm("flung shut, %.2f s" % (i * DT))
	for i: int in 4:
		_fire()
	_w._start_reload()
	_through(func() -> void: _arm("all at once, %.2f" % _vm._last_frac))
	_run(60)
	_vm.inspect()
	for i: int in 170:
		_run(1)
		_arm("inspect, %.2f s" % (i * DT))
	var bad: Array[String] = []
	for k: String in _arm_worst:
		if float(_arm_worst[k]) > ARM_MAX:
			bad.append("%s: %.0f" % [k, _arm_worst[k]])
	_check(bad.is_empty(), "the left hand comes from your left elbow (degrees off, at most %.0f: %s)" % [ARM_MAX, ", ".join(bad)])


const ELBOW: Vector3 = Vector3(-0.34, -0.42, 0.02)  ## m in your view: your left elbow, reaching in front
const ARM_MAX: float = 45.0  ## degrees the cuff may point off it: a wrist bends
var _arm_worst: Dictionary[String, float] = {}


func _arm(when: String) -> void:
	var hand: Node3D = _vm._hands.node(&"L")
	var to_view: Transform3D = _vm.transform * _vm._model.transform * hand.transform
	if -to_view.origin.y > 0.6 * -to_view.origin.z:
		return  # below the screen at the widest Weapon FOV (90: 0.56)
	var cuff: Vector3 = (to_view.basis * ViewHands.CUFF_L).normalized()
	var off: float = rad_to_deg(cuff.angle_to(ELBOW - to_view.origin))
	_arm_worst[when] = maxf(_arm_worst.get(when, 0.0), off)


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
