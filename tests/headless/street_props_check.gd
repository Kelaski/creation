extends Node
## Street prop kit: every res://props/street/<name>.tscn loads, solid props carry exactly one
## StaticBody3D on layer L_WALL / mask 0, clutter has no collision, the model sits on y=0 and is
## centred in XZ, sizes match the brief, and TrafficSignal cycles its lamps.
##   godot --headless --path . res://tests/headless/street_props_check.tscn

const DIR: String = "res://props/street/"

## name -> {solid, size (W x H x D, metres, X/Y/Z), centred (check XZ centring of meshes)}
## Sizes are the brief's rough sizes; the street sign and shrub are our own.
const PROPS: Dictionary = {
	"car_a": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"car_b": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"car_c": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"hydrant": {"solid": false, "size": Vector3(0.4, 0.8, 0.4)},
	"news_box": {"solid": true, "size": Vector3(0.5, 1.1, 0.45)},
	"bus_stop": {"solid": true, "size": Vector3(3.5, 2.6, 1.6)},
	"trash_can": {"solid": false, "size": Vector3(0.6, 1.0, 0.6)},
	# Pole at the origin, 3 m arm along +X: the arm is not centred, the pole is.
	"traffic_signal": {"solid": true, "size": Vector3(3.3, 5.0, 0.3), "pole_origin": true},
	"street_sign": {"solid": false, "size": Vector3(0.6, 2.4, 0.1)},
	"street_lamp": {"solid": true, "size": Vector3(0.3, 6.0, 0.3)},
	"bench": {"solid": true, "size": Vector3(1.8, 0.85, 0.6)},
	"tree": {"solid": true, "size": Vector3(4.0, 5.5, 4.0)},
	"planter": {"solid": true, "size": Vector3(1.2, 0.6, 1.2)},
	"fountain": {"solid": true, "size": Vector3(6.0, 2.5, 6.0)},
	"rock": {"solid": true, "size": Vector3(1.5, 1.2, 1.5)},
	"shrub": {"solid": false, "size": Vector3(1.0, 0.8, 1.0)},
}

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	for pname: String in PROPS:
		_check_prop(pname, PROPS[pname] as Dictionary)
	await _check_signal()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _meshes(n: Node, out: Array[MeshInstance3D]) -> void:
	if n is MeshInstance3D:
		out.append(n as MeshInstance3D)
	for c: Node in n.get_children():
		_meshes(c, out)


func _bodies(n: Node, out: Array[CollisionObject3D]) -> void:
	if n is CollisionObject3D:
		out.append(n as CollisionObject3D)
	for c: Node in n.get_children():
		_bodies(c, out)


func _check_prop(pname: String, spec: Dictionary) -> void:
	var path: String = DIR + pname + ".tscn"
	if not ResourceLoader.exists(path):
		_check(false, "%s: scene exists" % pname)
		return
	var root: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(root)
	_check(root.name == pname, "%s: root named after the prop (%s)" % [pname, root.name])

	var bodies: Array[CollisionObject3D] = []
	_bodies(root, bodies)
	if spec["solid"]:
		_check(bodies.size() == 1 and bodies[0] is StaticBody3D, "%s: exactly one StaticBody3D (%d)" % [pname, bodies.size()])
		if bodies.size() == 1:
			_check(bodies[0].collision_layer == Motor.L_WALL, "%s: layer == L_WALL (%d)" % [pname, bodies[0].collision_layer])
			_check(bodies[0].collision_mask == 0, "%s: mask == 0 (%d)" % [pname, bodies[0].collision_mask])
	else:
		_check(bodies.is_empty(), "%s: no collision object (%d)" % [pname, bodies.size()])

	var meshes: Array[MeshInstance3D] = []
	_meshes(root, meshes)
	var box: AABB
	var first: bool = true
	for m: MeshInstance3D in meshes:
		var b: AABB = m.global_transform * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
	_check(not first, "%s: has visible meshes (%d)" % [pname, meshes.size()])
	if first:
		root.queue_free()
		return
	_check(absf(box.position.y) <= 0.02, "%s: base on y=0 (%.3f)" % [pname, box.position.y])
	var c: Vector3 = box.get_center()
	if spec.get("pole_origin", false):
		# Centred on the pole: the collision body (the pole) is centred, the arm is not.
		var bb: AABB = AABB()
		for s: Node in bodies[0].get_children():
			if s is CollisionShape3D and (s as CollisionShape3D).shape != null:
				var cs: CollisionShape3D = s as CollisionShape3D
				bb = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
		_check(absf(bb.get_center().x) <= 0.05 and absf(bb.get_center().z) <= 0.05, "%s: pole centred on origin (%s)" % [pname, bb.get_center()])
	else:
		_check(absf(c.x) <= 0.05 and absf(c.z) <= 0.05, "%s: centred in XZ (%.3f, %.3f)" % [pname, c.x, c.z])
	var want: Vector3 = spec["size"]
	for i: int in 3:
		var tol: float = maxf(want[i] * 0.3, 0.15)
		_check(absf(box.size[i] - want[i]) <= tol, "%s: size axis %d %.2f vs %.2f" % [pname, i, box.size[i], want[i]])
	root.queue_free()


func _lamp_on(sig: Node, lamp: String) -> bool:
	var mi: MeshInstance3D = sig.find_child(lamp, true, false) as MeshInstance3D
	if mi == null:
		return false
	var mat: BaseMaterial3D = mi.get_active_material(0) as BaseMaterial3D
	return mat != null and mat.emission_enabled and mat.emission_energy_multiplier > 0.5


func _check_signal() -> void:
	var path: String = DIR + "traffic_signal.tscn"
	if not ResourceLoader.exists(path):
		_check(false, "traffic_signal: scene exists for cycle check")
		return
	var sig: TrafficSignal = (load(path) as PackedScene).instantiate() as TrafficSignal
	_check(sig != null, "traffic_signal: root is a TrafficSignal")
	if sig == null:
		return
	sig.cycle_s = 0.9
	sig.phase_offset = 0.0
	add_child(sig)
	await get_tree().process_frame
	_check(_lamp_on(sig, "LampGreen") and not _lamp_on(sig, "LampRed"), "traffic_signal: starts green")
	var start_phase: int = sig.current_phase()
	await get_tree().create_timer(0.55).timeout  # past the green share (0.45 s)
	_check(sig.current_phase() != start_phase, "traffic_signal: phase changed after green share")
	await get_tree().create_timer(0.6).timeout
	var seen_red: bool = _lamp_on(sig, "LampRed")
	await get_tree().create_timer(0.9).timeout
	_check(seen_red or _lamp_on(sig, "LampRed") or sig.current_phase() == TrafficSignal.Phase.GREEN, "traffic_signal: keeps cycling")
	sig.queue_free()
