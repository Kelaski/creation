extends Node
## WeaponModel: every weapon's .glb loads with its Muzzle at the barrel tip and its moving parts,
## casts no shadow, and the part poses (pump, bolt, magazine, drum) move and come back. Exits 0 on a
## pass:
##   godot --headless --path . res://tests/headless/weapon_model_check.tscn

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const PARTS: Dictionary = {"ar": "Mag", "shotgun": "Pump", "sniper": "Bolt", "gl": "Drum"}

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
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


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
	WeaponModel.pose(sg, "shotgun", {"reload": 0.25, "hold": 1.0})
	_check(shell.visible, "a shell shows while it goes into the loading port")
	var held: Array = WeaponModel.pose(sg, "shotgun", {"reload": 0.9, "hold": 1.0})
	_check(not shell.visible and (held[1] as Vector3).length() > 0.3, "between shells the shell is gone and the gun stays tilted")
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
	WeaponModel.pose(ar, "ar", {"reload": 0.25, "empty": true})
	_check(mag.position.y < (mag.get_meta(&"rest") as Vector3).y - 0.1, "magazine coming out")
	WeaponModel.pose(ar, "ar", {"reload": 0.37, "empty": true})
	_check(not mag.visible, "the old magazine is gone before the new one comes")
	WeaponModel.pose(ar, "ar", {"reload": 0.8, "empty": true})
	_check(charge.position.z > (charge.get_meta(&"rest") as Vector3).z + 0.05, "empty reload racks the charging handle")
	WeaponModel.pose(ar, "ar", {"reload": 0.8, "empty": false})
	_check(_moved(charge) < 0.001, "a reload with a round chambered does not rack it")
	WeaponModel.pose(ar, "ar", {"reload": -1.0})
	_check(_moved(mag) < 0.001 and mag.visible, "magazine home when not reloading")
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
	# hinge and each grenade goes into the top chamber's rear.
	var gl: Node3D = WeaponModel.build("gl")
	var step: float = TAU / 6.0
	_check(is_zero_approx(WeaponModel.drum_shot_turn(0.0)) and is_equal_approx(WeaponModel.drum_shot_turn(WeaponModel.DRUM_TURN_TIME), step), "a shot turns the drum exactly one chamber")
	var peak: float = 0.0
	for k: int in 23:
		peak = maxf(peak, WeaponModel.drum_shot_turn(WeaponModel.DRUM_TURN_TIME * k / 22.0))
	_check(peak > step * 1.02 and peak < step * 1.25, "the turn snaps a little past the chamber and settles (peak %.0f%%)" % (100.0 * peak / step))
	_check(WeaponModel.DRUM_TURN_TIME <= 0.12 and is_equal_approx(WeaponModel.drum_shot_turn(0.12), step) and is_equal_approx(WeaponModel.drum_shot_turn(0.5), step), "the snap is one chamber (60 deg), done within 0.12 s (%.2f s)" % WeaponModel.DRUM_TURN_TIME)
	_check(WeaponModel.drum_shot_turn(1.0 / 60.0) > step * 0.3, "the snap starts at the shot (%.0f deg one frame in)" % rad_to_deg(WeaponModel.drum_shot_turn(1.0 / 60.0)))
	var base: float = 0.0
	var since: float = 10.0
	for n: int in 4:  # four shots, 2 s apart (the launcher fires every 2 s)
		base += WeaponModel.drum_shot_turn(since)
		since = 2.0
	_check(is_equal_approx(base + WeaponModel.drum_shot_turn(since) - WeaponModel.drum_shot_turn(10.0), 4 * step), "four shots: four chambers on (ViewModel's running angle)")
	var drum: Node3D = _part(gl, "Drum")
	WeaponModel.pose(gl, "gl", {"drum": 0.0, "hold": 0.0})
	_check(_moved(drum) < 0.001, "the drum sits in the frame when not reloading")
	WeaponModel.pose(gl, "gl", {"reload": 0.2, "hold": 1.0, "drum": 0.0})
	_check(drum.position.x < -0.08 and is_equal_approx(drum.rotation.z, PI * 0.5), "reloading: the drum swings out on its hinge (x %.3f)" % drum.position.x)
	var rnd: Node3D = _part(gl, "Round")
	_check(rnd.visible and rnd.position.z > drum.position.z and absf(rnd.position.x - drum.position.x) < 0.07, "a grenade comes in behind the swung-out drum")
	WeaponModel.pose(gl, "gl", {"reload": 0.41, "hold": 1.0, "drum": 0.0})
	var mouth: Vector3 = drum.position + Vector3(0.0, WeaponModel.CHAMBER_R, 0.0)
	_check(Vector2(rnd.position.x - mouth.x, rnd.position.y - mouth.y).length() < 0.002 and rnd.position.z < drum.position.z + WeaponModel.DRUM_HALF + 0.05, "it goes nose first into the top chamber")
	_check(is_equal_approx(WeaponModel.drum_load_turn(1.0), step) and WeaponModel.drum_load_turn(0.3) == 0.0, "each grenade loaded turns the drum one chamber, after it is in")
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
