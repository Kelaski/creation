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


func test_poses() -> void:
	var sg: Node3D = WeaponModel.build("shotgun")
	var pump := sg.get_node(^"Pump") as Node3D
	var rest: Vector3 = pump.position
	WeaponModel.pose(sg, "shotgun", 0.0, -1.0, 0.0)
	_check(pump.position.is_equal_approx(rest), "pump at rest right at the shot")
	WeaponModel.pose(sg, "shotgun", WeaponModel.PUMP_DELAY + WeaponModel.PUMP_TIME * 0.5, -1.0, 0.0)
	_check(pump.position.z > rest.z + 0.03, "pump racked back mid-cycle (%.3f)" % (pump.position.z - rest.z))
	WeaponModel.pose(sg, "shotgun", 5.0, -1.0, 0.0)
	_check(pump.position.is_equal_approx(rest), "pump forward again after the cycle")
	sg.free()
	var sn: Node3D = WeaponModel.build("sniper")
	var bolt := sn.get_node(^"Bolt") as Node3D
	var brest: Vector3 = bolt.position
	WeaponModel.pose(sn, "sniper", WeaponModel.BOLT_DELAY + WeaponModel.BOLT_TIME * 0.5, -1.0, 0.0)
	_check(bolt.position.z > brest.z + 0.03, "bolt cycles back after a shot")
	sn.free()
	var ar: Node3D = WeaponModel.build("ar")
	var mag := ar.get_node(^"Mag") as Node3D
	var mrest: Vector3 = mag.position
	WeaponModel.pose(ar, "ar", 5.0, 0.5, 0.0)
	_check(mag.position.y < mrest.y - 0.1, "magazine out mid-reload")
	WeaponModel.pose(ar, "ar", 5.0, -1.0, 0.0)
	_check(mag.position.is_equal_approx(mrest), "magazine back in when not reloading")
	ar.free()
	var gl: Node3D = WeaponModel.build("gl")
	WeaponModel.pose(gl, "gl", 5.0, -1.0, TAU / 6.0)
	_check(is_equal_approx((gl.get_node(^"Drum") as Node3D).rotation.z, TAU / 6.0), "the drum turns to the given angle")
	gl.free()
