extends MoveTestBase
## The finds in the launcher's two spare chambers (docs/decisions/2026-12-16-launcher-junk.md): two
## different ones stick out of the open drum, are pushed in as it shuts, stay put through shots, an
## inspect and reloads one at a time, and change only when a whole new drum goes in: the same pair in
## your hands and on the gun others see.
##   tests/tools/run_headless.sh launcher_junk_check

var _vm: ViewModel
var _wm: WorldModel
var _w: PlayerWeapon
var _back: float = 0.0  ## the furthest the drum ever turned back in a frame (radians)
var _fast: float = 0.0  ## and the furthest on
var _was: float = INF  ## the drum's turn last frame, its hinge and flourishes left out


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
	_w.ammo = _w.stats().mag
	_run(40)
	_models()
	_kept_and_swapped()
	_never_fired()
	_shut_and_open()
	_dumped()
	_in_sight()
	_rolls_past()
	_told_late()
	_broken_off()
	_check(_back > -0.03, "the drum only ever turns one way, the finds going round with it (%.2f rad back)" % _back)
	_check(_fast < 0.8, "and never jumps on (%.2f rad in a frame)" % _fast)
	_random()
	_finish()


func _run(frames: int) -> void:
	for i: int in frames:
		_vm._process(DT)
		_wm._process(DT)
		var at: float = _vm._act.round_progress(_vm._last_frac) if _w.reloading > 0.0 else -1.0
		var now: float = _vm._act.drum_angle(_vm._cycle(), at, _vm._hold)
		if _was != INF:
			_back = minf(_back, now - _was)
			if _vm._since_fire > DT * 1.5:  # a shot that breaks off a reload snaps the whole gun up
				_fast = maxf(_fast, now - _was)
		_was = now


func _models() -> void:
	for own: bool in [true, false]:
		var gun: Node3D = WeaponModel.build("gl", own)
		for item: int in WeaponModel.JUNK.size():
			var mi := gun.get_node_or_null("Junk0/%s" % WeaponModel.JUNK[item]) as MeshInstance3D
			_check(mi != null and mi.mesh != null, "there is a %s" % WeaponModel.JUNK[item])
			if mi == null:
				continue
			var inside: float = 0.0
			var outside: float = 0.0
			var pokes: float = 0.0
			for s: int in mi.mesh.get_surface_count():
				for v: Vector3 in mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array:
					var z: float = v.z - (WeaponModel.DRUM_HALF - WeaponModel.CAN_SEAT)
					var r: float = Vector2(v.x, v.y).length()
					if z < 0.0:
						inside = maxf(inside, r)
					else:
						outside = maxf(outside, r)
					pokes = maxf(pokes, z)
			var tris: int = mi.mesh.get_faces().size() / 3
			_check(tris < (40000 if own else 6000), "the %s is light enough (%d triangles)" % [WeaponModel.JUNK[item], tris])
			_check(inside < 0.0192 and outside < 0.0225 and pokes > 0.008 and pokes < 0.021, "the %s fits its chamber and pokes out (%.1f mm in it, %.1f mm out, by %.1f mm)" % [WeaponModel.JUNK[item], inside * 1000.0, outside * 1000.0, pokes * 1000.0])
		gun.free()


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
				_w.reload_count += 1
			_w.reload_full = false


func _fire(shots: int = 1) -> void:
	for i: int in shots:
		_w.ammo -= 1
		_w.shot_count += 1
		_vm.raise_for_shot()
		_vm.on_fired()
		_run(60)


## Both finds and the chambers they are in ("Rat3 Corn4"), which must be the same in both views.
func _pair() -> String:
	var out: Array[String] = ["", ""]
	for v: int in 2:
		var gun: Node3D = _vm._model if v == 0 else _wm._model
		var drum := gun.get_node(^"Drum") as Node3D
		for slot: int in 2:
			var j := gun.get_node("Junk%d" % slot) as Node3D
			var off: Vector3 = j.position - drum.position
			var k: int = posmod(roundi((atan2(off.y, off.x) - drum.rotation.z - PI / 6.0) / WeaponModel.DRUM_STEP), WeaponModel.CANS)
			out[v] += "%s%s%d" % [" " if slot == 1 else "", _item(j), k]
	return out[0] if out[0] == out[1] else "%s / %s" % out


func _item(j: Node3D) -> String:
	var shown: Array[String] = []
	for c: Node in j.get_children():
		if (c as Node3D).visible:
			shown.append(String(c.name))
	return "+".join(shown) if not shown.is_empty() else "-"


func _names(pair: String) -> String:
	var r := RegEx.create_from_string("[0-9]")
	return r.sub(pair, "", true)


func _kept_and_swapped() -> void:
	var first: String = _pair()
	var two: PackedStringArray = _names(first).split(" ")
	_check(not "/" in first and not "-" in first and two.size() == 2 and two[0] != two[1], "two different finds, the same in both views (%s)" % first)
	_fire(2)
	_check(_pair() == first, "two shots leave them where they are (%s)" % _pair())
	_vm.inspect()
	_wm.inspect()
	var moved: Array[String] = []
	for i: int in 240:
		_run(1)
		if _pair() != first and not _pair() in moved:
			moved.append(_pair())
	_check(moved.is_empty(), "so does an inspect (%s)" % [moved])
	_w._start_reload()
	_through(func() -> void:
		if _pair() != first and not _pair() in moved:
			moved.append(_pair()))
	_run(60)
	_check(moved.is_empty() and _pair() == first, "and loading one at a time (%s)" % [moved])
	_fire(1)
	_w._start_reload()
	_through(func() -> void: pass)
	_fire(4)
	_check(_pair() == first, "and emptying it afterwards (%s)" % _pair())
	var changes: int = 0
	var was: String = _names(first)
	for i: int in 6:
		_w._start_reload()
		_check(_w.reload_full, "a whole drum goes in")
		_through(func() -> void: pass)
		_run(60)
		var now: String = _names(_pair())
		_check(not "/" in now and not "-" in now, "after it both views have the same two (%s)" % now)
		changes += 1 if now != was else 0
		was = now
		_fire(4)
	_check(changes >= 5, "a whole new drum brings a new pair (%d of 6 times)" % changes)
	_w.ammo = _w.stats().mag
	_run(60)


## A shot always comes from a chamber with a grenade in it: no find is ever on top of the drum, in line
## with the barrel, whatever was reloaded before.
func _never_fired() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var wrong: Array[String] = []
	var turns: Dictionary[int, int] = {}  # chambers a shot turned the drum on by
	for i: int in 14:
		var shots: int = mini(rng.randi_range(1, 4), _w.ammo)
		for s: int in shots:
			if _top(_vm._model) or _top(_wm._model):
				wrong.append("shot %d of round %d" % [s, i])
			var was: float = _drum(_vm._model)
			_fire()
			if _top(_vm._model) or _top(_wm._model):
				wrong.append("after shot %d of round %d" % [s, i])
			var by: int = roundi(wrapf(_drum(_vm._model) - was, 0.0, TAU) / WeaponModel.DRUM_STEP)
			turns[by] = turns.get(by, 0) + 1
		_w._start_reload()
		var rounds: int = rng.randi_range(1, 4)
		while _w.reloading > 0.0 and rounds > 0:
			var before: int = _w.ammo
			while _w.ammo == before:
				_run(1)
				_w.reloading -= DT
				if _w.reloading <= 0.0:
					_w.reloading = 0.0
					_w.ammo = _w.stats().mag if _w.reload_full else _w.ammo + 1
					_w.reload_full = false
					if _w.ammo < _w.stats().mag:
						_w.reloading = _w.reload_duration()
			rounds -= 1
		_run(4)
		_w.reloading = 0.0
		_run(60)
	_check(wrong.is_empty(), "no find ever stops under the barrel, not even after the last shot (%s)" % [wrong])
	_check(turns.get(1, 0) > 10, "a shot turns the drum on by one chamber (%s)" % turns)
	_w.ammo = _w.stats().mag
	_run(60)


## The drum's own angle (radians).
func _drum(gun: Node3D) -> float:
	return (gun.get_node(^"Drum") as Node3D).rotation.z


## Whether a find sits in the chamber on top of the shut drum.
func _top(gun: Node3D) -> bool:
	var drum := gun.get_node(^"Drum") as Node3D
	for slot: int in 2:
		var off: Vector3 = (gun.get_node("Junk%d" % slot) as Node3D).position - drum.position
		if off.y > WeaponModel.CHAMBER_R * 0.8 and absf(off.x) < WeaponModel.CHAMBER_R * 0.45:
			return true
	return false


## How far the finds stick out of the drum's back (m), the one that does the most.
func _out(gun: Node3D) -> float:
	var drum := gun.get_node(^"Drum") as Node3D
	var most: float = -1.0
	for slot: int in 2:
		var j := gun.get_node("Junk%d" % slot) as Node3D
		for c: Node in j.get_children():
			var mi := c as MeshInstance3D
			if mi.visible:
				most = maxf(most, (j.transform * mi.get_aabb()).end.z - drum.position.z - WeaponModel.DRUM_HALF)
	return most


## Whether both finds show in both views, each within a millimeter of the drum's back.
func _level() -> bool:
	for gun: Node3D in [_vm._model, _wm._model]:
		var drum := gun.get_node(^"Drum") as Node3D
		for slot: int in 2:
			var j := gun.get_node("Junk%d" % slot) as Node3D
			if not j.visible or _item(j) == "-":
				return false
			var shown := j.get_node(NodePath(_item(j))) as MeshInstance3D
			if absf((j.transform * shown.get_aabb()).end.z - drum.position.z - WeaponModel.DRUM_HALF) > 0.001:
				return false
	return true


func _shut_and_open() -> void:
	_check(_level(), "shut, both are level with the drum's back, filling their chambers")
	for shot: int in 3:
		_w.ammo -= 1
		_w.shot_count += 1
		_vm.raise_for_shot()
		_vm.on_fired()
		var held: bool = true
		for i: int in 60:
			_run(1)
			held = held and _level()
		_check(held, "and stay there in plain sight all through shot %d" % (shot + 1))
	_w.ammo = _w.stats().mag - 1
	_w._start_reload()
	var seen: Dictionary = {"most": 0.0, "caught": 0.0}
	_through(func() -> void:
		seen.most = maxf(seen.most, _out(_vm._model))
		if absf((_vm._model.get_node(^"Crane") as Node3D).rotation.z) < WeaponModel.DRUM_SWING * 0.2:
			seen.caught = maxf(seen.caught, _out(_vm._model)))
	for i: int in 60:
		_run(1)
		if absf((_vm._model.get_node(^"Crane") as Node3D).rotation.z) < WeaponModel.DRUM_SWING * 0.2:
			seen.caught = maxf(seen.caught, _out(_vm._model))
	_fire(4)
	_w._start_reload()  # and a whole new drum, while the old pair is still in it
	_through(func() -> void:
		if _vm._last_frac < 0.1 and absf((_vm._model.get_node(^"Crane") as Node3D).rotation.z) < WeaponModel.DRUM_SWING * 0.2:
			seen.caught = maxf(seen.caught, _out(_vm._model)))
	_run(60)
	_check(seen.most > 0.008, "open, they stick out at you (%.1f mm)" % (seen.most * 1000.0))
	_check(seen.caught < 0.001, "and are pushed in before the frame closes on them (%.1f mm)" % (seen.caught * 1000.0))


## A whole reload: the old pair falls out with the empties, the new one comes on the loader plate.
func _dumped() -> void:
	_fire(4)
	var old: String = _names(_pair())
	_w._start_reload()
	var seen: Dictionary = {"fell": 0.0, "late": "", "none": false, "plate": 0, "off": 0.0}
	_through(func() -> void:
		var gun: Node3D = _vm._model
		var drum := gun.get_node(^"Drum") as Node3D
		var plate := gun.get_node(^"Loader") as Node3D
		var now: String = _names(_pair())
		for slot: int in 2:
			var j := gun.get_node("Junk%d" % slot) as Node3D
			if _item(j) == "-":
				seen.none = true
			elif plate.visible and _vm._last_frac < 0.6 and _vm._last_frac > 0.44:
				seen.plate += 1
				seen.off = maxf(seen.off, j.position.distance_to(plate.position))
			elif _vm._last_frac < 0.4:
				seen.fell = maxf(seen.fell, j.position.distance_to(drum.position))
		if seen.none and now == old:
			seen.late = now)
	_run(60)
	_check(_fires_loaded(_vm._model) and _fires_loaded(_wm._model), "shut again, a grenade is in the barrel's chamber")
	_check(seen.fell > 0.2, "the old pair falls out of the drum (%.2f m)" % seen.fell)
	_check(seen.none and seen.late == "", "and is gone for good (%s)" % seen.late)
	_check(seen.plate > 10 and seen.off < 0.1, "the new one comes on the loader plate (%d frames, %.2f m off)" % [seen.plate, seen.off])
	var jumps: String = _pair()
	_run(30)
	_check(jumps == _pair() and not "/" in jumps, "and stays in its chambers (%s)" % jumps)


## The drum turns like a real one: once round in all for a reload one at a time, however many you fired, both finds
## going by the top of the open drum; not at all for a whole new one. It never jumps and never turns back.
func _in_sight() -> void:
	for shots: int in [1, 2, 3, 4]:
		_w.ammo = _w.stats().mag
		_run(60)
		_fire(shots)
		var from: float = _turned()
		_w._start_reload()
		var seen: Dictionary = {"top0": -INF, "top1": -INF, "jump": 0.0, "was": _turned()}
		_through(func() -> void:
			if _hang() > 0.95:
				var mid: float = (_vm._model.get_node(^"Drum") as Node3D).position.y
				for slot: int in 2:
					var high: float = (_vm._model.get_node("Junk%d" % slot) as Node3D).position.y - mid
					seen["top%d" % slot] = maxf(seen["top%d" % slot], high)
			seen.jump = maxf(seen.jump, _turned() - seen.was)
			seen.was = _turned())
		_run(60)
		var round_by: float = (_turned() - from) / WeaponModel.DRUM_STEP
		_check(absf(round_by - (0.0 if shots == 4 else 6.0)) < 0.01, "reloaded after %d shots, the drum has gone %s (%.2f chambers)" % [shots, "nowhere" if shots == 4 else "round once", round_by])
		_check(_fires_loaded(_vm._model) and _fires_loaded(_wm._model), "and a grenade is in the barrel's chamber, not a find")
		_check(shots == 4 or minf(seen.top0, seen.top1) > 0.035, "both finds went by the top of the open drum (%.0f and %.0f mm above its middle)" % [seen.top0 * 1000.0, seen.top1 * 1000.0])
		_check(seen.jump < 0.5, "and it never jumps (%.2f rad in a frame)" % seen.jump)


## How far your launcher's drum has turned since it was new (radians), its hinge and flourishes left out.
func _turned() -> float:
	var at: float = _vm._act.round_progress(_vm._last_frac) if _w.reloading > 0.0 else -1.0
	return _vm._act.drum_angle(_vm._cycle(), at, _vm._hold)


## The shot before the spare two rolls both past the barrel in one go, in sight as they pass.
func _rolls_past() -> void:
	_w.ammo = _w.stats().mag
	_run(60)
	while _vm._act.drum_next() != WeaponModel.MAG - 1:
		_w.ammo = _w.stats().mag
		_fire()
	_w.ammo = _w.stats().mag
	_w.ammo -= 1
	_w.shot_count += 1
	_vm.raise_for_shot()
	_vm.on_fired()
	var by: Array[bool] = [false, false]
	for i: int in 60:
		_run(1)
		for slot: int in 2:
			var j := _vm._model.get_node("Junk%d" % slot) as Node3D
			var off: Vector3 = j.position - (_vm._model.get_node(^"Drum") as Node3D).position
			by[slot] = by[slot] or (j.visible and off.y > WeaponModel.CHAMBER_R * 0.9)
	_check(by == [true, true], "both finds are seen rolling past the barrel (%s)" % [by])
	_check(not _top(_vm._model) and _fires_loaded(_vm._model), "and it stops on the next grenade")


## The last shot starts its reload at once, and may only be announced after that: the new drum still
## goes in, the same in both views.
func _told_late() -> void:
	for round_no: int in 3:
		_w.ammo = _w.stats().mag
		_run(60)
		_fire(3)
		_w.ammo = 0
		_w._start_reload()
		_vm._process(DT)
		_w.shot_count += 1
		_vm.raise_for_shot()
		_vm.on_fired()
		_wm._process(DT)
		_through(func() -> void: pass)
		_run(60)
		_check(_fires_loaded(_vm._model) and _fires_loaded(_wm._model), "a last shot told late: a grenade is in the barrel's chamber")
		_check(not "/" in _pair(), "and the same in both views (%s)" % _pair())


## Reloads broken off by a shot after one or two grenades: what is in the drum still fires, in both views.
func _broken_off() -> void:
	for part: int in [1, 2]:
		_w.ammo = _w.stats().mag
		_run(60)
		_fire(3)
		_w._start_reload()
		for i: int in 600:
			_run(1)
			_w.reloading -= DT
			if _w.reloading <= 0.0:
				_w.ammo += 1
				_w.reloading = _w.reload_duration()
				if _w.ammo == 1 + part:
					break
		_run(5)
		_w.reloading = 0.0
		_run(60)
		while _w.ammo > 0:
			_check(_fires_loaded(_vm._model) and _fires_loaded(_wm._model), "broken off after %d, the chamber on top has a grenade (%d left)" % [part, _w.ammo])
			_fire()


func _fires_loaded(gun: Node3D) -> bool:
	var drum := gun.get_node(^"Drum") as Node3D
	for k: int in WeaponModel.CANS:
		var can := gun.get_node("Can%d" % k) as MeshInstance3D
		var off: Vector3 = can.position - drum.position
		if can.visible and off.y > WeaponModel.CHAMBER_R * 0.9:
			var soot: Variant = can.get_instance_shader_parameter(&"soot")
			return soot == null or float(soot) < 0.5
	return false


## How far the drum hangs out (0..1).
func _hang() -> float:
	return (_vm._model.get_node(^"Crane") as Node3D).rotation.z / WeaponModel.DRUM_SWING


func _random() -> void:
	var count: Dictionary[int, int] = {}
	for roll: int in 2000:
		var two: Vector2i = GunAct.pick(hash(["7", roll]))
		if two.x == two.y:
			_check(false, "never the same find twice")
		count[two.x] = count.get(two.x, 0) + 1
		count[two.y] = count.get(two.y, 0) + 1
	var least: int = 9999
	for item: int in WeaponModel.JUNK.size():
		least = mini(least, count.get(item, 0))
	_check(count.size() == WeaponModel.JUNK.size() and least > 250, "every find turns up about as often (%s)" % count)
