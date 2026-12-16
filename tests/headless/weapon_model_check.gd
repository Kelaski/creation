extends Node
## WeaponModel: every weapon's .glb loads with its Muzzle at the barrel tip and its moving parts,
## casts no shadow, and the part poses (pump, bolt, magazine, drum) move and come back. Your ball
## hands (ViewHands): every gun has two rest holds, the reloads and cycles move them to the part they
## work (magazine, bolt, shell, grenade) and back, and a hand reaches its new hold within
## REACH_TIME, riding the part as it moves. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/weapon_model_check.tscn

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const PAINTED: Array[String] = ["shotgun", "sniper", "gl", "bat", "ar"]  ## guns rebuilt on gunkit.py
const MAX_TRIS: int = 100000
const WORLD_MAX_TRIS: int = 16000  ## the gun others see (the old rifle was 29k)
const BORE: Dictionary = {"shotgun": 0.3, "sniper": 0.2, "gl": 0.3, "ar": 0.3}  ## m: how deep each rebuilt gun's barrel is really open
const PARTS: Dictionary = {"ar": "Mag", "shotgun": "Pump", "sniper": "Bolt", "gl": "Drum", "bat": "Blade"}

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	for id: String in IDS:
		test_model(id)
	test_grenade()
	test_poses()
	test_drum_clear()
	test_chamber_on_bore()
	test_bolt_slot()
	test_round_seat()
	test_hands()
	test_gloves()
	test_launcher_hand()
	test_red_dot()
	test_painted()
	test_world_models()
	test_cartoon_shader()
	test_hollow_barrel()
	test_parts_labeled()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## Every part of a rebuilt gun says what it is, for whoever animates it (docs/art/weapon-parts.md):
## "Fixed_*" (or the far model's "Body") never moves; any other is a moving part with its own pivot and
## a note on how it moves. The far model has no moving part your own gun lacks, with the same pivots.
func test_parts_labeled() -> void:
	for id: String in PAINTED:
		var mine: Node3D = WeaponModel.build(id, true)
		var far: Node3D = WeaponModel.build(id)
		for gun: Node3D in [mine, far]:
			for part: Node in gun.get_children():
				if not part is MeshInstance3D or String(part.name).trim_prefix("Can").is_valid_int():  # the seated cans: copies the game makes
					continue
				var at := part as MeshInstance3D
				var who: String = "%s (%s) %s" % [id, "yours" if gun == mine else "others see", at.name]
				var label: Dictionary = at.get_meta(&"extras", {}) as Dictionary
				var fixed: bool = at.name.begins_with("Fixed_") or at.name == "Body"
				_check(String(label.get("category", "")) == ("fixed" if fixed else "moving"), "%s: labeled %s" % [who, "fixed" if fixed else "moving"])
				_check(String(label.get("moves", "")).length() > 5, "%s: says what it is or how it moves" % who)
				if not fixed and not at.name in [&"Round", &"Loader"]:  # the reload places the launcher's can and loader plate itself, from (0, 0, 0)
					_check(at.position.length() > 0.005, "%s: has its own pivot" % who)
		for part: Node in far.get_children():
			if part is MeshInstance3D and part.name != "Body":
				var same := mine.get_node_or_null(NodePath(part.name)) as Node3D
				_check(same != null and same.position.distance_to((part as Node3D).position) < 0.0005, "%s: %s is on both guns at the same pivot" % [id, part.name])
		mine.free()
		far.free()


## The model's meshes, in the model's own frame (it is not in the tree).
func _meshes(n: Node, xf: Transform3D, out: Array) -> void:
	var here: Transform3D = xf
	if n is Node3D:
		here = xf * (n as Node3D).transform
	if n is MeshInstance3D:
		out.append([n, here])
	for c: Node in n.get_children():
		_meshes(c, here, out)


func test_model(id: String) -> void:
	var m: Node3D = WeaponModel.build(id)
	var meshes: Array = []
	for c: Node in m.get_children():
		_meshes(c, Transform3D.IDENTITY, meshes)
	_check(meshes.size() >= 1, "%s: the model has meshes (%d)" % [id, meshes.size()])
	var tip: float = INF
	var shadows: bool = false
	for e: Array in meshes:
		var mi: MeshInstance3D = e[0]
		var aabb: AABB = (e[1] as Transform3D) * mi.get_aabb()
		tip = minf(tip, aabb.position.z)
		shadows = shadows or mi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var muzzle := m.get_node_or_null(^"Muzzle") as Node3D
	_check(muzzle != null, "%s: has a Muzzle" % id)
	if muzzle != null and id != "bat":
		_check(absf(muzzle.position.z - tip) < 0.03, "%s: the Muzzle is at the barrel tip (%.3f vs %.3f)" % [id, muzzle.position.z, tip])
	_check(tip < -0.4 and tip > -1.0, "%s: points along -z at about the placeholder's length (tip z %.2f)" % [id, tip])
	_check(not shadows, "%s: casts no shadow (a first-person gun's shadow would land on the view)" % id)
	if PARTS.has(id):
		_check(m.get_node_or_null(NodePath(str(PARTS[id]))) is MeshInstance3D, "%s: has its moving part %s" % [id, PARTS[id]])
	m.free()


func test_grenade() -> void:
	var g: Node3D = WeaponModel.build("grenade")
	var meshes: Array = []
	for c: Node in g.get_children():
		_meshes(c, Transform3D.IDENTITY, meshes)
	_check(not meshes.is_empty(), "the grenade round has a model")
	g.free()
	var none: Node3D = WeaponModel.build("no_such_weapon")
	_check(none.get_node_or_null(^"Muzzle") != null, "an unknown id still gets a Muzzle (shots need one)")
	none.free()


func _part(m: Node3D, name: String) -> Node3D:
	return m.get_node(NodePath(name)) as Node3D


func _moved(p: Node3D) -> float:
	return p.position.distance_to(p.get_meta(&"rest") as Vector3) + (p.rotation - (p.get_meta(&"rest_rot") as Vector3)).length()


func test_poses() -> void:
	# The pump racks between shots and is home before the next shot can go.
	var sg: Node3D = WeaponModel.build("shotgun")
	var pump: Node3D = _part(sg, "Pump")
	WeaponModel.pose(sg, "shotgun", {"cycle": 0.0})
	_check(_moved(pump) < 0.001, "pump at rest right at the shot")
	WeaponModel.pose(sg, "shotgun", {"cycle": 0.52})
	_check(pump.position.z > (pump.get_meta(&"rest") as Vector3).z + 0.06, "pump racked back halfway to the next shot")
	WeaponModel.pose(sg, "shotgun", {"cycle": 0.95})
	_check(_moved(pump) < 0.001, "pump home before the next shot can go")
	var shell: Node3D = _part(sg, "Shell")
	_check(not shell.visible, "the loading shell is hidden at rest")
	WeaponModel.pose(sg, "shotgun", {"reload": 0.5, "hold": 1.0})
	_check(shell.visible, "a shell shows while it goes into the loading port")
	var held: Array = WeaponModel.pose(sg, "shotgun", {"reload": 0.95, "hold": 1.0})
	_check(not shell.visible and (held[1] as Vector3).length() > 0.3, "between shells the shell is gone and the gun stays tilted")
	# From empty: one quick reload feeds shell after shell, then racks the pump.
	var fed: int = 0
	var was: bool = false
	for k: int in 201:
		WeaponModel.pose(sg, "shotgun", {"reload": k / 200.0, "full": true, "hold": 1.0})
		if shell.visible and not was:
			fed += 1
		was = shell.visible
	_check(fed >= 4, "empty shotgun reload: shells go in one after another (%d)" % fed)
	WeaponModel.pose(sg, "shotgun", {"reload": 0.89, "full": true, "hold": 1.0})
	_check(pump.position.z > (pump.get_meta(&"rest") as Vector3).z + 0.06 and not shell.visible, "empty shotgun reload: the pump is racked at the end")
	WeaponModel.pose(sg, "shotgun", {"reload": 1.0, "full": true, "hold": 0.0})
	_check(_moved(pump) < 0.001, "empty shotgun reload: the pump is home when it ends")
	sg.free()
	# The sniper's bolt lifts and cycles between shots; its reload works the bolt round a new round.
	var sn: Node3D = WeaponModel.build("sniper")
	var bolt: Node3D = _part(sn, "Bolt")
	WeaponModel.pose(sn, "sniper", {"cycle": 0.44})
	_check(bolt.position.z > (bolt.get_meta(&"rest") as Vector3).z + 0.05 and bolt.rotation.z > 0.8, "bolt lifted and back mid-cycle")
	WeaponModel.pose(sn, "sniper", {"cycle": 0.9})
	_check(_moved(bolt) < 0.001, "bolt home before the next shot")
	WeaponModel.pose(sn, "sniper", {"reload": 0.5})
	_check(_part(sn, "Round").visible and _moved(bolt) > 0.05, "sniper reload: bolt open, a round going in")
	sn.free()
	# The rifle: magazine out and in; the charging handle only on an empty reload.
	var ar: Node3D = WeaponModel.build("ar")
	var mag: Node3D = _part(ar, "Mag")
	var charge: Node3D = _part(ar, "Charge")
	WeaponModel.pose(ar, "ar", {"reload": 0.2, "empty": true})
	_check(mag.position.y < (mag.get_meta(&"rest") as Vector3).y - 0.1, "magazine coming out")
	WeaponModel.pose(ar, "ar", {"reload": 0.42, "empty": true})
	_check(not mag.visible, "the old magazine is gone before the new one comes")
	WeaponModel.pose(ar, "ar", {"reload": 0.76, "empty": true})
	_check(charge.position.z > (charge.get_meta(&"rest") as Vector3).z + 0.05, "empty reload racks the charging handle")
	WeaponModel.pose(ar, "ar", {"reload": 0.76, "empty": false})
	_check(_moved(charge) < 0.001, "a reload with a round chambered does not rack it")
	WeaponModel.pose(ar, "ar", {"reload": -1.0})
	_check(_moved(mag) < 0.001 and mag.visible, "magazine home when not reloading")
	# Every shot works the handle: back, then home before the next one can go.
	var back: float = 0.0
	for i: int in 21:
		WeaponModel.pose(ar, "ar", {"cycle": i / 20.0})
		back = maxf(back, charge.position.z - (charge.get_meta(&"rest") as Vector3).z)
	_check(back > 0.05, "a shot throws the charging handle back (%.3f m)" % back)
	WeaponModel.pose(ar, "ar", {"cycle": 0.95})
	_check(_moved(charge) < 0.001, "and it is home before the next shot")
	WeaponModel.pose(ar, "ar", {"cycle": 0.3, "reload": 0.01, "empty": true})
	_check(_moved(charge) > 0.04, "the last shot works it too, as the automatic reload begins")
	ar.free()
	# Every gun that reloads moves as a whole mid-reload and is back at rest at its ends.
	for id: String in ["ar", "sniper"]:
		var m: Node3D = WeaponModel.build(id)
		var mid: Array = WeaponModel.pose(m, id, {"reload": 0.4, "empty": true})
		var end: Array = WeaponModel.pose(m, id, {"reload": 1.0, "empty": true})
		var start: Array = WeaponModel.pose(m, id, {"reload": 0.0, "empty": true})
		_check((mid[1] as Vector3).length() > 0.3 and (mid[0] as Vector3).length() > 0.02, "%s: the reload tilts and lifts the gun" % id)
		_check((end[0] as Vector3).length() < 0.001 and (end[1] as Vector3).length() < 0.001 and (start[1] as Vector3).length() < 0.001, "%s: the reload starts and ends at rest" % id)
		m.free()
	# The launcher (as THE FINALS' MGL32): one chamber per shot; to reload the drum swings out on its
	# hinge and each grenade goes into the near left chamber's rear.
	var gl: Node3D = WeaponModel.build("gl")
	var step: float = TAU / 6.0
	# The turn plays over the downtime between shots: visibly under way, then home before the next.
	_check(is_zero_approx(WeaponModel.drum_shot_turn(0.0)) and is_equal_approx(WeaponModel.drum_shot_turn(1.0), step), "a shot turns the drum exactly one chamber (60 deg)")
	_check(WeaponModel.drum_shot_turn(0.3) <= step * 0.6 and WeaponModel.drum_shot_turn(0.3) > 0.0, "at 30%% of the downtime the turn is under way with 40%%+ to go (%.0f deg)" % rad_to_deg(WeaponModel.drum_shot_turn(0.3)))
	_check(is_equal_approx(WeaponModel.drum_shot_turn(0.85), step) and is_equal_approx(WeaponModel.drum_shot_turn(0.9), step), "home by 85%% of the downtime")
	var peak: float = 0.0
	for k: int in 101:
		peak = maxf(peak, WeaponModel.drum_shot_turn(k / 100.0))
	_check(peak > step * 1.01 and peak < step * 1.1, "it turns a touch past and settles (peak %.0f%%)" % (100.0 * peak / step))
	var base: float = 0.0
	var cyc: float = 10.0
	for n: int in 4:  # four shots, each once the last could go again (ViewModel's running angle)
		base += WeaponModel.drum_shot_turn(cyc)
		cyc = 1.0
	_check(is_equal_approx(base + WeaponModel.drum_shot_turn(cyc) - WeaponModel.drum_shot_turn(10.0), 4 * step), "four shots: exactly 240 deg on")
	_check(range(WeaponModel.MAG).map(WeaponModel.drum_steps) == [1, 1, 1, 3] and is_equal_approx(WeaponModel.drum_shot_turn(0.85, 3), 3 * step), "after the last grenade in the drum it skips the two spare chambers, as quickly")
	var drum: Node3D = _part(gl, "Drum")
	WeaponModel.pose(gl, "gl", {"drum": 0.0, "hold": 0.0})
	_check(_moved(drum) < 0.001, "the drum sits in the frame when not reloading")
	WeaponModel.pose(gl, "gl", {"reload": 0.3, "hold": 1.0, "drum": 0.0})
	_check(drum.position.x < -0.075 and is_equal_approx(drum.rotation.z, WeaponModel.DRUM_SWING), "reloading: the drum swings out on its hinge (x %.3f)" % drum.position.x)
	var crane: Node3D = _part(gl, "Crane")
	_check(crane != null and is_equal_approx(crane.rotation.z, WeaponModel.DRUM_SWING), "the arm the drum turns on swings out with it")
	var rnd: Node3D = _part(gl, "Round")
	_check(rnd.visible and rnd.position.z > drum.position.z and absf(rnd.position.x - drum.position.x) < 0.1, "a grenade comes in behind the swung-out drum")
	WeaponModel.pose(gl, "gl", {"reload": 0.41, "hold": 1.0, "drum": 0.0})
	var mouth: Vector3 = drum.position + Vector3(cos(WeaponModel.LOAD_AT), sin(WeaponModel.LOAD_AT), 0.0) * WeaponModel.CHAMBER_R
	_check(Vector2(rnd.position.x - mouth.x, rnd.position.y - mouth.y).length() < 0.002 and rnd.position.z < drum.position.z + WeaponModel.DRUM_HALF + 0.05, "it goes nose first into the near left chamber")
	_check(is_equal_approx(WeaponModel.drum_load_turn(1.0, 1), step) and WeaponModel.drum_load_turn(0.3, 1) == 0.0 and WeaponModel.drum_load_turn(1.0, 0) == 0.0, "each grenade loaded turns the drum to the next empty chamber, after it is in; the last one leaves it")
	_launcher_cans(gl)
	gl.free()
	# Aiming: the sight line lies on the camera axis (the screen's middle), in front of the eye.
	for id: String in ["ar", "shotgun", "sniper", "gl"]:
		var m: Node3D = WeaponModel.build(id)
		var at: Vector3 = WeaponModel.ads_position(m, Vector3(9, 9, 9))
		var rear: Vector3 = at + (m.get_node(^"SightRear") as Node3D).position
		var front: Vector3 = at + (m.get_node(^"SightFront") as Node3D).position
		_check(Vector2(rear.x, rear.y).length() < 0.001 and Vector2(front.x, front.y).length() < 0.001 and rear.z < -0.03 and front.z < rear.z, "%s: aimed, rear and front sights sit on the screen's middle (rear %s, front %s)" % [id, rear, front])
		_check(WeaponModel.has_scope(m) == (id == "sniper"), "%s: %s" % [id, "has a scope" if id == "sniper" else "iron sights"])
		m.free()
	# Your launcher is drawn smaller (it filled the screen); aimed, its scaled sights still line up
	_check(WeaponModel.view_scale("gl") <= 0.8 and WeaponModel.view_scale("ar") <= 0.75, "every gun is drawn well under full size in first person (gl %s, ar %s)" % [WeaponModel.view_scale("gl"), WeaponModel.view_scale("ar")])
	var glm: Node3D = WeaponModel.build("gl")
	var k: float = WeaponModel.view_scale("gl")
	var at_k: Vector3 = WeaponModel.ads_position(glm, Vector3(9, 9, 9), WeaponModel.IRON_RELIEF, k)
	var rear_k: Vector3 = at_k + (glm.get_node(^"SightRear") as Node3D).position * k
	var front_k: Vector3 = at_k + (glm.get_node(^"SightFront") as Node3D).position * k
	_check(Vector2(rear_k.x, rear_k.y).length() < 0.001 and Vector2(front_k.x, front_k.y).length() < 0.001 and is_equal_approx(rear_k.z, -WeaponModel.IRON_RELIEF), "gl at its view scale: aimed, the sights sit on the screen's middle (rear %s, front %s)" % [rear_k, front_k])
	glm.free()
	# Its round-by-round reload tips the muzzle down, out of the way, not up into view
	var hold: Array = WeaponModel.HOLD["gl"]
	_check((hold[1] as Vector3).x < -10.0, "the launcher's reload hold points down (%s)" % [hold])
	var bat_m: Node3D = WeaponModel.build("bat")
	_check(WeaponModel.ads_position(bat_m, Vector3(1, 2, 3)) == Vector3(1, 2, 3), "the bat has no sights: it keeps the shared aim position")
	bat_m.free()
	# The bat twirls on Reload and ends where it started.
	var bat: Node3D = WeaponModel.build("bat")
	var tw: Array = WeaponModel.pose(bat, "bat", {"flourish": 0.5})
	var done: Array = WeaponModel.pose(bat, "bat", {"flourish": 1.0})
	var r: Vector3 = done[1] as Vector3
	_check((tw[1] as Vector3).length() > 1.0, "the bat twirls on Reload")
	_check((done[0] as Vector3).length() < 0.001 and (is_equal_approx(fposmod(r.z, TAU), 0.0) or is_equal_approx(fposmod(r.z, TAU), TAU)), "the twirl ends a whole turn round, where it started")
	bat.free()


## The launcher's frame stays out of its drum: at rest no vertex of the Body sits inside the
## cylinder the drum's chambers fill (the axle, a Drum part, runs through it on its own).
func test_drum_clear() -> void:
	var gl: Node3D = WeaponModel.build("gl")
	var drum := gl.get_node(^"Drum") as MeshInstance3D
	var body := gl.get_node(^"Body") as MeshInstance3D
	var c: Vector3 = drum.position
	# The cylinder from the drum's own mesh: its widest reach and the length of everything off the axle.
	var r: float = 0.0
	var z0: float = INF
	var z1: float = -INF
	for v: Vector3 in _verts(drum.mesh):
		var d: float = Vector2(v.x, v.y).length()
		r = maxf(r, d)
		if d > 0.02:
			z0 = minf(z0, v.z)
			z1 = maxf(z1, v.z)
	var inside: int = 0
	var worst: Vector3 = Vector3.ZERO
	for v: Vector3 in _verts(body.mesh):
		var p: Vector3 = body.transform * v - c
		if Vector2(p.x, p.y).length() < r and p.z > z0 and p.z < z1:
			inside += 1
			worst = p + c
	_check(r > 0.06 and z1 - z0 > 0.12, "gl: the drum is a cylinder (radius %.3f, length %.3f)" % [r, z1 - z0])
	_check(inside == 0, "gl: no Body geometry sits inside the drum (%d vertices, e.g. %s)" % [inside, worst])
	gl.free()


func _verts(mesh: Mesh) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i: int in mesh.get_surface_count():
		out.append_array(mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	return out


## The launcher's top chamber lies on the barrel's bore, at rest and after every shot's turn.
func test_chamber_on_bore() -> void:
	var gl: Node3D = WeaponModel.build("gl")
	var drum := gl.get_node(^"Drum") as Node3D
	var muzzle := gl.get_node(^"Muzzle") as Node3D
	var bore := Vector2(muzzle.position.x, muzzle.position.y)
	var worst: float = 0.0
	for shots: int in 7:
		WeaponModel.pose(gl, "gl", {"drum": WeaponModel.DRUM_STEP * shots, "hold": 0.0})
		var nearest: float = INF
		for k: int in 6:  # the chamber nearest the bore must sit on it
			var a: float = drum.rotation.z + TAU * k / 6.0 + PI / 6.0
			var ch := Vector2(drum.position.x, drum.position.y) + Vector2(cos(a), sin(a)) * WeaponModel.CHAMBER_R
			nearest = minf(nearest, ch.distance_to(bore))
		worst = maxf(worst, nearest)
	_check(worst < 0.001, "gl: a chamber sits on the bore at rest and after 1-6 shots (off by %.2f mm)" % (worst * 1000.0))
	gl.free()


## The sniper's bolt handle never passes through the solid bolt housing: at every bolt pose of the
## cycle and the reload, no handle vertex sits in the housing's wall outside the cut slot and port.
func test_bolt_slot() -> void:
	var sn: Node3D = WeaponModel.build("sniper")
	var bolt := sn.get_node(^"Bolt") as MeshInstance3D
	var axis := Vector2(0.0, 0.03)  # the bolt's axis (weapons.py)
	var handle := PackedVector3Array()
	for v: Vector3 in _verts(bolt.mesh):
		if Vector2(v.x, v.y).length() > 0.0125:  # off the bolt body: the handle and knob
			handle.append(v)
	var hits: int = 0
	var where: String = ""
	var clear: float = INF
	for track: String in ["cycle", "reload"]:
		for k: int in 101:
			WeaponModel.pose(sn, "sniper", {track: k / 100.0, "empty": true})
			for v: Vector3 in handle:
				var p: Vector3 = bolt.transform * v
				var d: float = Vector2(p.x, p.y).distance_to(axis)
				var ang: float = fposmod(rad_to_deg(atan2(p.y - axis.y, p.x)), 360.0)
				if d < 0.013 or d > 0.022:
					continue
				var open: bool = _in_slot(p.z, ang)
				if not open:
					hits += 1
					where = "%s %.2f z %.3f at %.0f deg" % [track, k / 100.0, p.z, ang]
				elif p.z < 0.19 and p.z > 0.03:
					clear = minf(clear, _slot_margin(p.z, ang))
	_check(hits == 0, "sniper: the bolt handle runs in its slot, never through the housing (%d hits %s)" % [hits, where])
	if hits == 0 and OS.has_environment("CHECK_VERBOSE"):
		print("INFO sniper bolt: nearest handle vertex to a slot edge %.1f deg" % clear)
	sn.free()


## weapons.py's housing behind the port: which angles are open at depth z.
func _in_slot(z: float, ang: float) -> bool:
	if z < 0.03 or z > 0.19:
		return z > 0.19  # ahead of the port the housing is solid; behind 0.19 it is open
	var gaps: Array = []
	if z < 0.071 or (z > 0.089 and z < 0.11):
		gaps = [[20.0, 110.0]]
	elif z <= 0.089:
		gaps = [[-33.0, 110.0]]
	else:
		gaps = [[30.0, 66.0]]
	for g: Array in gaps:
		var a: float = ang if ang <= 180.0 else ang - 360.0
		if a >= float(g[0]) and a <= float(g[1]):
			return true
	return false


func _slot_margin(z: float, ang: float) -> float:
	var a: float = ang if ang <= 180.0 else ang - 360.0
	if z < 0.071 or (z > 0.089 and z < 0.11):
		return minf(a - 20.0, 110.0 - a)
	elif z <= 0.089:
		return minf(a + 33.0, 110.0 - a)
	return minf(a - 30.0, 66.0 - a)


## The sniper's reload round seats on the bolt's axis inside the open port, ahead of the bolt face
## pulled back, before the bolt pushes it home.
func test_round_seat() -> void:
	var sn: Node3D = WeaponModel.build("sniper")
	var rnd := sn.get_node(^"Round") as MeshInstance3D
	var bolt := sn.get_node(^"Bolt") as MeshInstance3D
	WeaponModel.pose(sn, "sniper", {"reload": 0.56, "empty": true})
	var c: Vector3 = rnd.transform * rnd.mesh.get_aabb().get_center()
	var back: float = (rnd.transform * rnd.mesh.get_aabb().end).z
	var face: float = bolt.position.z + (0.03 - 0.06)  # the bolt body's front: z 0.03 at rest, origin 0.06
	var off: float = Vector2(c.x, c.y).distance_to(Vector2(0.0, 0.03))
	_check(rnd.visible and off < 0.003, "sniper reload: the round seats on the bolt's axis (off %.1f mm)" % (off * 1000.0))
	_check(c.z > 0.03 and c.z < 0.11 and back < face, "sniper reload: it sits in the open port (z %.3f) ahead of the bolt face (%.3f, round back %.3f)" % [c.z, face, back])
	_check(bolt.position.z > (bolt.get_meta(&"rest") as Vector3).z + 0.07, "sniper reload: the bolt is back while the round goes in")
	sn.free()


func test_hands() -> void:
	for id: String in IDS:
		var rest: Dictionary = WeaponModel.pose(WeaponModel.build(id), id, {})[2]
		_check(rest.has(&"R") and rest.has(&"L"), "hands: %s has a hold for each hand" % id)
	var ar: Node3D = WeaponModel.build("ar")
	var holds: Dictionary = WeaponModel.pose(ar, "ar", {"reload": 0.3, "empty": true})[2]
	_check(str(holds[&"L"][0]) == "Spare", "hands: mid-reload the rifle's left hand holds the new magazine (%s)" % [holds[&"L"]])
	holds = WeaponModel.pose(ar, "ar", {"reload": 0.76, "empty": true})[2]
	_check(str(holds[&"R"][0]) == "Charge", "hands: an empty rifle's right hand racks the charging handle")
	holds = WeaponModel.pose(ar, "ar", {"reload": -1.0})[2]
	_check(str(holds[&"L"][0]) == "", "hands: after the reload the left hand is back under the gun")
	var sn: Node3D = WeaponModel.build("sniper")
	_check(str(WeaponModel.pose(sn, "sniper", {"reload": 0.2, "empty": true})[2][&"R"][0]) == "Bolt",
			"hands: reloading, the sniper's right hand works the bolt")
	_check(str(WeaponModel.pose(sn, "sniper", {"cycle": 0.4})[2][&"R"][0]) == "Bolt",
			"hands: between shots the sniper's right hand works the bolt")
	_check(str(WeaponModel.pose(sn, "sniper", {"cycle": 1.0})[2][&"R"][0]) == "",
			"hands: ready to fire, the sniper's right hand is back on the grip")
	var sg: Node3D = WeaponModel.build("shotgun")
	_check(str(WeaponModel.pose(sg, "shotgun", {"reload": 0.2, "hold": 1.0})[2][&"L"][0]) == "Shell",
			"hands: the shotgun's left hand feeds the shell")
	_check(str(WeaponModel.pose(WeaponModel.build("gl"), "gl", {"reload": 0.3, "hold": 1.0})[2][&"L"][0]) == "Round",
			"hands: the launcher's left hand loads the grenade")
	# The reach: a changed hold is reached within REACH_TIME, and the hand rides its part.
	add_child(sg)
	var hands := ViewHands.new()
	hands.attach(sg, 1.0, ViewHands.base_material())
	hands.update(WeaponModel.pose(sg, "shotgun", {"cycle": 1.0})[2], 0.0)
	var pump := sg.get_node(^"Pump") as Node3D
	var on_pump: Vector3 = hands.position_of(&"L")
	WeaponModel.pose(sg, "shotgun", {"cycle": 0.52})  # the pump racked back
	hands.update(WeaponModel.pose(sg, "shotgun", {"cycle": 0.52})[2], 0.0)
	var moved: Vector3 = hands.position_of(&"L") - on_pump
	_check(absf(moved.z - 0.09) < 0.005, "hands: the left hand rides the shotgun's pump back (%.3f m)" % moved.z)
	var shell: Dictionary = WeaponModel.pose(sg, "shotgun", {"reload": 0.2, "hold": 1.0})[2]
	hands.update(shell, 0.0)
	var start: Vector3 = hands.position_of(&"L")
	hands.update(shell, ViewHands.REACH_TIME * 0.5)
	var half: Vector3 = hands.position_of(&"L")
	hands.update(shell, ViewHands.REACH_TIME * 0.6)
	var shell_node := sg.get_node(^"Shell") as Node3D
	var target: Vector3 = shell_node.transform * (shell[&"L"][1] as Vector3)
	_check(half.distance_to(start) > 0.01 and half.distance_to(target) > 0.01, "hands: the hand travels to its new hold (not a jump)")
	_check(hands.position_of(&"L").distance_to(target) < 0.001, "hands: it reaches the shell within REACH_TIME")
	sg.queue_free()


## The launcher's chambers: loaded ones show a can, the ones still to fill are empty, and the can your
## hand pushes in takes the near left one.
func _launcher_cans(gl: Node3D) -> void:
	var drum: Node3D = _part(gl, "Drum")
	for missing: int in 5:
		WeaponModel.pose(gl, "gl", {"reload": 0.3, "hold": 1.0, "drum": 0.0, "missing": missing})
		var shown: int = 0
		var left: bool = false
		for k: int in WeaponModel.CANS:
			var can: Node3D = _part(gl, "Can%d" % k)
			shown += 1 if can.visible else 0
			left = left or (can.visible and can.position.x < drum.position.x and can.position.y > drum.position.y + WeaponModel.CHAMBER_R * 0.4)
		_check(shown == WeaponModel.CANS - WeaponModel.SPARES - missing and left == (missing == 0), "launcher: %d still to load, %d cans in the drum (near left one filled: %s)" % [missing, shown, left])
	WeaponModel.pose(gl, "gl", {"reload": 0.8, "hold": 1.0, "drum": 0.0, "missing": 1})
	var full: int = 0
	for k: int in WeaponModel.CANS:
		full += 1 if _part(gl, "Can%d" % k).visible else 0
	_check(full == WeaponModel.CANS - WeaponModel.SPARES and not _part(gl, "Round").visible, "launcher: once pushed in, the can stays in its chamber (%d)" % full)


## The launcher's hand brings every grenade in: whenever the loose can shows, the hand is on it, and it
## never jumps from one place to another (docs/decisions/2026-12-14-view-model-hold.md, the fix list).
func test_launcher_hand() -> void:
	var gl: Node3D = WeaponModel.build("gl")
	add_child(gl)
	var hands := ViewHands.new()
	hands.attach(gl, 1.0, ViewHands.base_material())
	hands.update(WeaponModel.pose(gl, "gl", {})[2], 0.0)
	var rnd: Node3D = _part(gl, "Round")
	var dt: float = 1.0 / 120.0
	var far: float = 0.0
	var jump: float = 0.0
	var was: Vector3 = Vector3.INF
	for i: int in 288:  # two grenades, 1.2 s each
		var t: float = fmod(float(i) * dt, 1.2) / 1.2
		hands.update(WeaponModel.pose(gl, "gl", {"reload": t, "hold": minf(1.0, float(i) * dt * 6.0), "missing": 3})[2], dt)
		if rnd.visible:
			far = maxf(far, hands.position_of(&"L").distance_to(rnd.position))
			if was != Vector3.INF:
				jump = maxf(jump, rnd.position.distance_to(was))
		was = rnd.position if rnd.visible else Vector3.INF
	_check(far < 0.085, "launcher: the hand is on the grenade the whole time it shows (%.0f mm at most)" % (far * 1000.0))
	_check(jump < 0.04, "launcher: the grenade never jumps (%.0f mm in a frame)" % (jump * 1000.0))
	gl.queue_free()


## Your hands are work gloves (docs/decisions/2026-12-15-animation-redo.md): they turn to what they
## hold, close on small parts, and let go while they travel from one hold to the next.
func test_gloves() -> void:
	for id: String in IDS:
		for tracks: Dictionary in [{}, WeaponModel.RELOAD.get(id, {}), WeaponModel.RELOAD.get(id + "_tac", {}),
				WeaponModel.ROUND.get(id, {}), WeaponModel.FULL.get(id, {}), WeaponModel.CYCLE.get(id, {})]:
			for i: int in 101:
				var at: Dictionary = WeaponModel.hand_holds(id, tracks, float(i) / 100.0)
				for h: StringName in ViewHands.HANDS:
					var b: Array = at[h]
					if b.size() < 3 or not ViewHands.GRIPS.has(b[2]):
						_check(false, "gloves: %s hand %s at %d%% says how it holds (%s)" % [id, h, i, b])
						return
	_check(true, "gloves: every hold says how the hand holds it")
	var ar: Node3D = WeaponModel.build("ar")
	add_child(ar)
	var hands := ViewHands.new()
	hands.attach(ar, 1.0, ViewHands.base_material())
	for h: StringName in ViewHands.HANDS:
		var mi := hands.node(h) as MeshInstance3D
		_check(mi.mesh.get_surface_count() == 2 and mi.find_blend_shape_by_name(&"fist") >= 0 and mi.find_blend_shape_by_name(&"open") >= 0,
				"gloves: hand %s is a glove that can close and open" % h)
	var rest: Dictionary = WeaponModel.pose(ar, "ar", {"reload": -1.0})[2]
	hands.update(rest, 1.0)
	_check(hands.closed(&"R") < 0.01 and hands.let_go(&"R") < 0.01, "gloves: the right hand is wrapped round the grip")
	var thumb: Vector3 = hands.node(&"L").basis.y.normalized()
	_check(thumb.z < -0.8, "gloves: under the rifle the left thumb points ahead (%s)" % thumb)
	var rack: Dictionary = WeaponModel.pose(ar, "ar", {"reload": 0.76, "empty": true})[2]
	hands.update(rack, ViewHands.REACH_TIME * 0.5)
	_check(hands.let_go(&"R") > 0.5, "gloves: on its way to the charging handle the right hand is open (%.2f)" % hands.let_go(&"R"))
	hands.update(rack, ViewHands.REACH_TIME)
	var right := hands.node(&"R") as MeshInstance3D
	var held: float = right.get_blend_shape_value(right.find_blend_shape_by_name(&"rack"))
	_check(held > 0.75 and hands.let_go(&"R") < 0.01, "gloves: there it closes on it (%.2f)" % held)
	ar.queue_free()


## The AK's red dot (docs/decisions/2026-12-10-ak-red-dot.md): a lens on the sight line, no front iron
## sight, clear (untinted) glass for everyone, and your own view draws it with the lens shader that
## puts the dot where the bore points. No other gun has one.
func test_red_dot() -> void:
	var m: Node3D = WeaponModel.build("ar")
	var lens := m.get_node_or_null(^"Lens") as MeshInstance3D
	_check(lens != null and lens.mesh != null, "ar: the red dot has a lens")
	if lens == null or lens.mesh == null:
		m.free()
		return
	var rear := m.get_node(^"SightRear") as Node3D
	var front := m.get_node(^"SightFront") as Node3D
	var y: float = rear.position.y
	_check(is_equal_approx(front.position.y, y) and absf(rear.position.x) < 0.0001, "ar: the sight line is level on the center line (y %.3f)" % y)
	var box: AABB = lens.transform * lens.get_aabb()
	_check(box.position.x < -0.015 and box.end.x > 0.015 and box.position.y < y - 0.01 and box.end.y > y + 0.01, "ar: the lens window spans the sight line (%s)" % box)
	_check(front.position.z <= box.end.z + 0.001 and front.position.z >= box.position.z - 0.001, "ar: SightFront marks the lens (z %.3f)" % front.position.z)
	# Aimed (keter, 2026-12-10: "a clean red dot sight ... that doesnt show much of the front barrel ...
	# and the red dot is centered"): the gun tips nose-down by its ADS pitch about the rear sight, the
	# optic is zeroed that much above the bore so the dot sits on the eye line, the window is centered
	# on it, and at most a tenth of the window shows anything ahead of the optic.
	var pitch: float = deg_to_rad(WeaponModel.ads_pitch("ar"))
	_check(pitch > 0.0, "ar: tips nose-down when aimed")
	var view_pitch: Variant = ViewModel.lens_material().get_shader_parameter(&"dot_pitch")
	_check(view_pitch != null and is_equal_approx(float(view_pitch), pitch), "ar: the dot is zeroed to the aimed tilt (%s)" % [view_pitch])
	var tip := Basis(Vector3.RIGHT, -pitch)
	var eye := Vector3(0.0, y, rear.position.z + WeaponModel.ads_relief("ar") / WeaponModel.view_scale("ar"))
	var aimed := func(p: Vector3) -> float:  # how far above the eye line, as a slope from the eye
		var q: Vector3 = tip * (p - rear.position) + rear.position
		return (q.y - eye.y) / (eye.z - q.z)
	var s_top: float = maxf(aimed.call(Vector3(0.0, box.end.y, box.position.z)), aimed.call(Vector3(0.0, box.end.y, box.end.z)))
	var s_bot: float = minf(aimed.call(Vector3(0.0, box.position.y, box.position.z)), aimed.call(Vector3(0.0, box.position.y, box.end.z)))
	_check(absf(s_top + s_bot) < 0.04 * (s_top - s_bot), "ar: the window is centered on the dot when aimed (top %.3f, bottom %.3f)" % [s_top, s_bot])
	var worst: float = -1.0
	for mi: Node in m.find_children("*", "MeshInstance3D", true, false):
		var mesh_i := mi as MeshInstance3D
		if mesh_i == lens:
			continue
		var xf: Transform3D = _xf(m, mesh_i)
		for v: Vector3 in mesh_i.mesh.get_faces():
			var w: Vector3 = xf * v
			if w.z < box.position.z - 0.01:
				worst = maxf(worst, aimed.call(w))
	var shows: float = (worst - s_bot) / (s_top - s_bot)
	_check(shows <= 0.1, "ar: at most a tenth of the window shows the barrel when aimed (%.0f%%)" % (shows * 100.0))
	var glass := lens.get_active_material(0) as BaseMaterial3D
	_check(glass != null and glass.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED, "ar: others see see-through glass")
	if glass != null:
		var c: Color = glass.albedo_color
		_check(maxf(c.r, maxf(c.g, c.b)) - minf(c.r, minf(c.g, c.b)) < 0.05, "ar: the glass has no color tint (%s)" % c)
	var tint_re := RegEx.create_from_string(r"uniform vec4 tint[^=]*=\s*vec4\(([^)]*)\)")
	var tint_m: RegExMatch = tint_re.search(ViewModel.lens_material().shader.code)
	var view_tint := Color(0.0, 0.0, 0.0)
	if tint_m != null:
		var parts: PackedFloat64Array = tint_m.get_string(1).split_floats(",")
		view_tint = Color(parts[0], parts[1], parts[2])
	_check(tint_m != null, "your own lens shader has a tint uniform")
	_check(maxf(view_tint.r, maxf(view_tint.g, view_tint.b)) - minf(view_tint.r, minf(view_tint.g, view_tint.b)) < 0.05, "your own lens has no color tint (%s)" % view_tint)
	var view: ShaderMaterial = ViewModel.lens_material()
	_check(view != null and view.shader != null and view.shader.resource_path == "res://player/view_lens.gdshader", "your own lens draws with the dot shader")
	m.free()
	for id: String in ["shotgun", "sniper", "gl", "bat"]:
		var o: Node3D = WeaponModel.build(id)
		_check(o.get_node_or_null(^"Lens") == null, "%s: no red dot" % id)
		o.free()


## Rebuilt guns carry their paint (chips, rust, grime) as vertex colors: every surface has them, the
## model's material uses them, and so does your own view's material; a flat-colored gun's does not.
func test_painted() -> void:
	for id: String in PAINTED:
		var m: Node3D = WeaponModel.build(id, true)
		var tris: int = 0
		for mi: Node in m.find_children("*", "MeshInstance3D", true, false):
			if mi.name == &"Spare" or String(mi.get_parent().name).begins_with("Junk"):
				continue  # the magazine again, hardly ever in sight with it (rifle_reload_check); the finds (launcher_junk_check)
			var mesh: Mesh = (mi as MeshInstance3D).mesh
			for s: int in mesh.get_surface_count():
				var colors: Variant = mesh.surface_get_arrays(s)[Mesh.ARRAY_COLOR]
				var mat := mesh.surface_get_material(s) as BaseMaterial3D
				_check(colors is PackedColorArray and not (colors as PackedColorArray).is_empty(), "%s %s: surface %d has painted colors" % [id, mi.name, s])
				_check(mat != null and mat.vertex_color_use_as_albedo, "%s %s: surface %d's material shows them" % [id, mi.name, s])
				_check(mat != null and ViewModel.view_material(mat).get_shader_parameter(&"vertex_paint") == true, "%s %s: so does your own view (surface %d)" % [id, mi.name, s])
			tris += mesh.get_faces().size() / 3
		_check(tris < MAX_TRIS, "%s: %d triangles, under %d" % [id, tris, MAX_TRIS])
		m.free()
	var flat := StandardMaterial3D.new()
	_check(ViewModel.view_material(flat).get_shader_parameter(&"vertex_paint") == false, "a flat-colored gun keeps its material's color")


## The gun others see is a lighter export of the same one: the same parts and marks in the same
## places, far fewer triangles (docs/decisions/2026-12-13-aiming-view-model-standards.md).
func test_world_models() -> void:
	for id: String in PAINTED:
		var own: Node3D = WeaponModel.build(id, true)
		var seen: Node3D = WeaponModel.build(id)
		var tris: int = _triangles(seen)
		_check(tris > 0 and tris <= WORLD_MAX_TRIS, "%s: others see %d triangles, at most %d" % [id, tris, WORLD_MAX_TRIS])
		_check(_triangles(own) > tris, "%s: your own has more detail" % id)
		for n: Node in own.get_children():
			if n is MeshInstance3D and n.name != PARTS[id] and not n.name in WeaponModel.RELOAD_ONLY:
				continue  # melted into the far one's Body (test_parts_labeled)
			var other := seen.get_node_or_null(NodePath(n.name)) as Node3D
			_check(other != null, "%s: the gun others see has %s too" % [id, n.name])
			if other != null:
				_check(other.position.distance_to((n as Node3D).position) < 0.0005, "%s %s: in the same place" % [id, n.name])
		var a: AABB = _bounds(own)
		var b: AABB = _bounds(seen)
		_check(a.position.distance_to(b.position) < 0.006 and a.end.distance_to(b.end) < 0.006, "%s: both are the same size (%s, %s)" % [id, a, b])
		own.free()
		seen.free()


## Every gun is drawn with the cartoon shader, by you and by others; hands and items are not.
func test_cartoon_shader() -> void:
	for id: String in IDS + (["grenade"] as Array[String]):
		var m: Node3D = WeaponModel.build(id)
		for n: Node in m.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi.name == &"Lens":
				continue
			for s: int in mi.mesh.get_surface_count():
				var sm := mi.get_active_material(s) as ShaderMaterial
				_check(sm != null and sm.shader == WeaponModel.PAINT_SHADER, "%s %s: others see the cartoon shader (surface %d)" % [id, mi.name, s])
				_check(ViewModel.view_material(mi.mesh.surface_get_material(s), true).get_shader_parameter(&"toon") == 1.0, "%s %s: and so do you (surface %d)" % [id, mi.name, s])
		m.free()
	_check(ViewModel.view_material(StandardMaterial3D.new()).get_shader_parameter(&"toon") == 0.0, "hands and held items keep plain light")


## A barrel is a real tube (keter, 2026-12-14): nothing in the way down the bore, walls all round.
func test_hollow_barrel() -> void:
	for id: String in BORE:
		for own: bool in [true, false]:
			var m: Node3D = WeaponModel.build(id, own)
			var who: String = "yours" if own else "others see"
			var tip: Vector3 = (m.get_node(^"Muzzle") as Node3D).position
			var deep: float = _first_hit(m, tip + Vector3(0.0, 0.0, -0.05), Vector3.BACK) - 0.05
			_check(deep >= float(BORE[id]), "%s (%s): the barrel is open %.2f m deep, at least %.2f" % [id, who, deep, BORE[id]])
			for k: int in 8:
				var out: Vector3 = Vector3.RIGHT.rotated(Vector3.BACK, TAU * k / 8.0)
				var wall: float = _first_hit(m, tip + Vector3(0.0, 0.0, 0.1), out)
				_check(wall > 0.004 and wall < 0.035, "%s (%s): the bore has a wall at %d degrees (%.3f m out)" % [id, who, k * 45, wall])
			m.free()


## How far along `dir` from `from` (model space) the first triangle of the gun at rest is (INF: none).
func _first_hit(m: Node3D, from: Vector3, dir: Vector3) -> float:
	var best: float = INF
	for n: Node in m.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if not mi.visible:
			continue
		var t: Transform3D = _xf(m, mi)
		var f: PackedVector3Array = mi.mesh.get_faces()
		for i: int in range(0, f.size(), 3):
			var hit: Variant = Geometry3D.ray_intersects_triangle(from, dir, t * f[i], t * f[i + 1], t * f[i + 2])
			if hit != null:
				best = minf(best, from.distance_to(hit as Vector3))
	return best


func _triangles(m: Node3D) -> int:
	var tris: int = 0
	for n: Node in m.find_children("*", "MeshInstance3D", true, false):
		if n.name != &"Spare" and not String(n.get_parent().name).begins_with("Junk"):  # hardly ever in sight with the magazine; the finds (launcher_junk_check)
			tris += (n as MeshInstance3D).mesh.get_faces().size() / 3
	return tris


func _bounds(m: Node3D) -> AABB:
	var out: AABB = AABB()
	for n: Node in m.find_children("*", "MeshInstance3D", true, false):
		if (n as MeshInstance3D).visible:
			var b: AABB = _xf(m, n as Node3D) * (n as MeshInstance3D).mesh.get_aabb()
			out = b if out.size == Vector3.ZERO else out.merge(b)
	return out


## The node's transform relative to the model's root (the model is not in the tree here).
func _xf(root: Node3D, n: Node3D) -> Transform3D:
	var t: Transform3D = n.transform
	var p: Node = n.get_parent()
	while p != null and p != root:
		if p is Node3D:
			t = (p as Node3D).transform * t
		p = p.get_parent()
	return t
