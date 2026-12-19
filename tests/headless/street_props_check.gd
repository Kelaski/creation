extends Node
## Street prop kit: every res://props/street/<name>.tscn loads, solid props carry exactly one
## StaticBody3D on layer L_WALL / mask 0 with real collision shapes, clutter has no collision,
## the model sits on y=0 and is centered in XZ, sizes match the brief, and TrafficSignal steps
## green -> amber -> red -> green on its lamps.
##   godot --headless --path . res://tests/headless/street_props_check.tscn

const DIR: String = "res://props/street/"
const STREET_IMPORT: String = "res://assets/models/street/street_post_import.gd"

## name -> {solid, size (W x H x D, meters, X/Y/Z), pole_origin (optional)}
## pole_origin: the prop is placed by its pole, so the pole collision is centered, not the arm.
## Sizes are the brief's rough sizes; the street sign, shrub and tree height are our own.
const PROPS: Dictionary = {
	"car_a": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"car_b": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"car_c": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	# The lot's wreck (Task 7): the sedan on flat tires and bricks, the same collision box.
	"car_wreck": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"car_wreck_b": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"car_wreck_c": {"solid": true, "size": Vector3(1.9, 1.5, 4.4)},
	"hydrant": {"solid": false, "size": Vector3(0.4, 0.8, 0.4)},
	"hydrant_b": {"solid": false, "size": Vector3(0.4, 0.8, 0.4)},
	"news_box": {"solid": true, "size": Vector3(0.5, 1.1, 0.45)},
	"bus_stop": {"solid": true, "size": Vector3(3.5, 2.6, 1.6)},
	"trash_can": {"solid": false, "size": Vector3(0.6, 1.0, 0.6)},
	# Pole at the origin, 3 m arm along +X: the arm is not centered, the pole is.
	"traffic_signal": {"solid": true, "size": Vector3(3.3, 5.0, 0.3), "pole_origin": true},
	"street_sign": {"solid": false, "size": Vector3(0.6, 2.4, 0.1)},
	"street_lamp": {"solid": true, "size": Vector3(0.3, 6.0, 0.3)},
	"bench": {"solid": true, "size": Vector3(1.8, 0.85, 0.6)},
	"bench_b": {"solid": true, "size": Vector3(1.8, 0.85, 0.6)},
	"tree": {"solid": true, "size": Vector3(4.0, 5.5, 4.0)},
	"tree_b": {"solid": true, "size": Vector3(4.0, 5.5, 4.0)},
	"tree_c": {"solid": true, "size": Vector3(4.0, 5.5, 3.2)},
	"planter": {"solid": true, "size": Vector3(1.2, 0.6, 1.2)},
	"fountain": {"solid": true, "size": Vector3(6.0, 2.5, 6.0)},
	"rock": {"solid": true, "size": Vector3(1.5, 1.2, 1.5)},
	"shrub": {"solid": false, "size": Vector3(1.0, 0.8, 1.0)},
	# Border wall kit (GPF: solid, was a see-through fence): no collision of their own (the
	# ArenaBorder ring is the collision). Origin at base center, facing -Z; depth is the wall's.
	"fence_panel": {"solid": false, "size": Vector3(3.8, 6.0, 0.2), "opaque": true},  # 3.8 m on ArenaBorder's 4 m post pitch: ends inside the posts, never flush with the next panel's (R17)
	"fence_post": {"solid": false, "size": Vector3(0.4, 6.4, 0.4)},
	"gate": {"solid": false, "size": Vector3(12.0, 6.0, 0.5), "opaque": true},
	# Rim billboards: base center origin, board faces -Z, width export (default 10 m) scales X.
	"billboard": {"solid": true, "size": Vector3(10.0, 7.0, 1.0)},
	"welcome_sign": {"solid": true, "size": Vector3(10.0, 7.7, 1.2)},
	# Park kit (GPF): base center origin. The lamp, table, statues and gazebo are solid; the bed,
	# hedge, bin and bush are low or soft and stay walk-through.
	"park_lamp": {"solid": true, "size": Vector3(0.4, 3.7, 0.34)},
	"picnic_table": {"solid": true, "size": Vector3(1.8, 0.9, 1.6)},
	"statue": {"solid": true, "size": Vector3(1.44, 3.83, 1.44)},
	"selfie_statue": {"solid": true, "size": Vector3(1.44, 3.83, 1.44)},
	"gazebo": {"solid": true, "size": Vector3(4.22, 7.06, 4.86)},
	"flower_bed": {"solid": false, "size": Vector3(2.6, 0.6, 1.3)},
	"hedge": {"solid": false, "size": Vector3(3.1, 1.0, 1.0)},
	"park_bin": {"solid": false, "size": Vector3(0.6, 1.0, 0.6)},
	"bush": {"solid": false, "size": Vector3(1.6, 1.3, 1.5)},
}

## Small props players and shots go straight through (docs/decisions/2026-12-19-hitboxes.md).
const WALK_THROUGH: PackedStringArray = ["trash_bags", "cardboard_pile", "pallet_stack", "stump", "tree_pit", "yield_sign", "hydrant", "hydrant_b", "trash_can"]

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	for pname: String in PROPS:
		_check_prop(pname, PROPS[pname] as Dictionary)
	for pname: String in WALK_THROUGH:
		var prop: Node = (load("res://props/street/%s.tscn" % pname) as PackedScene).instantiate()
		var solid: Array[CollisionObject3D] = []
		_bodies(prop, solid)
		_check(solid.is_empty(), "%s: a small prop has no collision (%d bodies)" % [pname, solid.size()])
		prop.free()
	await _check_signal()
	await _check_board("billboard")
	await _check_board("welcome_sign")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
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


## Union of the body's shape bounds in world space; shapes_found counts non-null shapes.
func _collision_aabb(body: CollisionObject3D) -> Dictionary:
	var box: AABB = AABB()
	var found: int = 0
	for s: Node in body.get_children():
		var cs: CollisionShape3D = s as CollisionShape3D
		if cs == null or cs.shape == null:
			continue
		var b: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
		box = b if found == 0 else box.merge(b)
		found += 1
	return {"aabb": box, "shapes": found}


func _check_prop(pname: String, spec: Dictionary) -> void:
	var path: String = DIR + pname + ".tscn"
	if not ResourceLoader.exists(path):
		_check(false, "%s: scene exists" % pname)
		return
	var root: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(root)
	_check(root.name == pname, "%s: root named after the prop (%s)" % [pname, root.name])
	# Every prop glb imports with the street script (Q2 fix round: shrub and the fence kit had
	# none, so their vertex-color material was never swapped in and they drew gray-white).
	var cfg: ConfigFile = ConfigFile.new()
	var cfg_ok: bool = cfg.load("res://assets/models/street/%s.glb.import" % pname) == OK
	_check(cfg_ok and String(cfg.get_value("params", "import_script/path", "")) == STREET_IMPORT, "%s.glb imports with street_post_import.gd" % pname)

	var bodies: Array[CollisionObject3D] = []
	_bodies(root, bodies)
	# What bullets hit (the drawn surface, when the simple shape covers gaps) is its own body.
	var shots: Array[CollisionObject3D] = bodies.filter(func(b: CollisionObject3D) -> bool: return b.collision_layer == Motor.L_SHOT)
	bodies = bodies.filter(func(b: CollisionObject3D) -> bool: return b.collision_layer != Motor.L_SHOT)
	var col: Dictionary = {"aabb": AABB(), "shapes": 0}
	if spec["solid"]:
		_check(bodies.size() == 1 and bodies[0] is StaticBody3D, "%s: exactly one StaticBody3D (%d)" % [pname, bodies.size()])
		if bodies.size() == 1:
			_check(bodies[0].collision_layer == (Motor.L_WALL if shots.is_empty() else Motor.L_OPEN) and shots.size() <= 1, "%s: layer == L_WALL, or L_OPEN with one L_SHOT body (%d, %d shot bodies)" % [pname, bodies[0].collision_layer, shots.size()])
			_check(bodies[0].collision_mask == 0, "%s: mask == 0 (%d)" % [pname, bodies[0].collision_mask])
			col = _collision_aabb(bodies[0])
			_check(int(col["shapes"]) >= 1, "%s: body has a CollisionShape3D with a shape (%d)" % [pname, int(col["shapes"])])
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
		# Centered on the pole: the collision body (the pole) is centered, the arm is not.
		var ok: bool = int(col["shapes"]) >= 1
		_check(ok, "%s: pole collision exists to center-check" % pname)
		if ok:
			var cc: Vector3 = (col["aabb"] as AABB).get_center()
			_check(absf(cc.x) <= 0.05 and absf(cc.z) <= 0.05, "%s: pole centered on origin (%s)" % [pname, cc])
	else:
		_check(absf(c.x) <= 0.05 and absf(c.z) <= 0.05, "%s: centered in XZ (%.3f, %.3f)" % [pname, c.x, c.z])
	var want: Vector3 = spec["size"]
	for i: int in 3:
		var tol: float = maxf(want[i] * 0.3, 0.15)
		if i == 0 and (pname == "fence_panel" or pname == "gate"):
			tol = want[i] * 0.02  # ArenaBorder tiles these by width: a wrong width leaves gaps
		_check(absf(box.size[i] - want[i]) <= tol, "%s: size axis %d %.2f vs %.2f" % [pname, i, box.size[i], want[i]])

	if spec.get("opaque", false):
		var shut: float = _open_fraction(meshes, box)
		_check(shut == 0.0, "%s: opaque, %.0f%% of mid-height sight lines get through (want none)" % [pname, shut * 100.0])
		_check(box.size.y >= 5.0, "%s: visible height >= 5 m (%.2f)" % [pname, box.size.y])
	if spec.get("see_through", false):
		var frac: float = _open_fraction(meshes, box)
		_check(frac >= 0.3, "%s: see-through, %.0f%% of mid-height sight lines are open" % [pname, frac * 100.0])
		_check(box.size.y >= 5.0, "%s: visible height >= 5 m (%.2f)" % [pname, box.size.y])

	if spec["solid"] and int(col["shapes"]) >= 1:
		var cb: AABB = col["aabb"]
		_check(box.grow(0.1).encloses(cb), "%s: collision sits inside the visual bounds (%s vs %s)" % [pname, cb, box])
		if pname.begins_with("car_"):
			for i: int in 3:
				_check(cb.size[i] >= box.size[i] * 0.5, "%s: collision axis %d not tiny vs visual (%.2f vs %.2f)" % [pname, i, cb.size[i], box.size[i]])
		if pname.trim_suffix("_b").trim_suffix("_c") == "tree":
			_check(cb.size.x <= 1.0 and cb.size.z <= 1.0, "%s: collision is trunk-only (%.2f x %.2f)" % [pname, cb.size.x, cb.size.z])
	root.queue_free()


## Fraction of -Z sight lines (grid across X, heights 2..4 m, inside the rails and frame) that
## hit no triangle of any mesh: the fence must have real geometry gaps, not a solid wall.
func _open_fraction(meshes: Array[MeshInstance3D], box: AABB) -> float:
	var tris: Array[PackedVector3Array] = []
	for m: MeshInstance3D in meshes:
		var faces: PackedVector3Array = m.mesh.get_faces()
		var xf: Transform3D = m.global_transform
		for i: int in range(0, faces.size(), 3):
			tris.append(PackedVector3Array([xf * faces[i], xf * faces[i + 1], xf * faces[i + 2]]))
	var open: int = 0
	var total: int = 0
	var x0: float = box.position.x + box.size.x * 0.05
	var x1: float = box.end.x - box.size.x * 0.05
	for xi: int in 120:
		var x: float = lerpf(x0, x1, (xi + 0.5) / 120.0)
		for y: float in [2.0, 2.5, 3.0, 3.5, 4.0]:
			total += 1
			var a: Vector3 = Vector3(x, y, box.end.z + 1.0)
			var b: Vector3 = Vector3(x, y, box.position.z - 1.0)
			var hit: bool = false
			for t: PackedVector3Array in tris:
				if Geometry3D.segment_intersects_triangle(a, b, t[0], t[1], t[2]) != null:
					hit = true
					break
			if not hit:
				open += 1
	return float(open) / float(total)


func _mesh_box(root: Node, mesh_name: String) -> AABB:
	var mi: MeshInstance3D = root.find_child(mesh_name, true, false) as MeshInstance3D
	if mi == null:
		return AABB()
	return mi.global_transform * mi.get_aabb()


## Union of all collision shape bounds under the prop, world space.
func _body_box(root: Node) -> AABB:
	var bodies: Array[CollisionObject3D] = []
	_bodies(root, bodies)
	if bodies.is_empty():
		return AABB()
	return _collision_aabb(bodies[0])["aabb"] as AABB


func _labels(root: Node) -> Array[Label3D]:
	var out: Array[Label3D] = []
	for n: Node in root.find_children("*", "Label3D", true, false):
		out.append(n as Label3D)
	return out


## Billboard / welcome sign: base >= 2 m across the full width, board above it, text on the -Z face
## reading the right way, width export scales visuals and collision together.
func _check_board(pname: String) -> void:
	var root: Node3D = (load(DIR + pname + ".tscn") as PackedScene).instantiate() as Node3D
	add_child(root)
	await get_tree().process_frame
	var base: AABB = _mesh_box(root, "Base")
	var board: AABB = _mesh_box(root, "Board")
	_check(base.size.y >= 2.0 and base.size.x >= 9.5, "%s: base >= 2.0 m tall across the width (%s)" % [pname, base.size])
	_check(board.position.y >= base.end.y + 0.5 and board.size.y >= 3.0, "%s: board (%.2f..%.2f) sits above the base (top %.2f), >= 3 m tall" % [pname, board.position.y, board.end.y, base.end.y])
	var labels: Array[Label3D] = _labels(root)
	_check(labels.size() >= 1, "%s: has Label3D text (%d)" % [pname, labels.size()])
	for l: Label3D in labels:
		_check(l.global_transform.basis.z.z < -0.9, "%s: label '%s' faces -Z (basis.z.z %.2f)" % [pname, l.text, l.global_transform.basis.z.z])
		_check(l.global_position.z < board.position.z, "%s: label '%s' is in front of the board face (%.2f < %.2f)" % [pname, l.text, l.global_position.z, board.position.z])
		_check(l.global_position.y > board.position.y and l.global_position.y < board.end.y, "%s: label '%s' is within the board height" % [pname, l.text])
		_check(l.font_size * l.pixel_size >= 0.4, "%s: label '%s' letters >= 0.4 m (%.2f)" % [pname, l.text, l.font_size * l.pixel_size])
	var head: Label3D = root.find_child("Headline", true, false) as Label3D
	_check(head != null and head.text != "", "%s: Headline label has text" % pname)
	if pname == "welcome_sign":
		_check(head != null and head.text == "WELCOME TO POOPVILLE", "welcome_sign: text is WELCOME TO POOPVILLE ('%s')" % (head.text if head else ""))
		root.set("city_name", "Test Town")
		await get_tree().process_frame
		_check(head != null and head.text == "WELCOME TO TEST TOWN", "welcome_sign: city_name export rebuilds the text ('%s')" % (head.text if head else ""))
	else:
		_check(root.get("subline") != "", "billboard: default subline set")
	# Width scales collision and visuals together.
	var col0: AABB = _body_box(root)
	root.set("width", 14.0)
	await get_tree().process_frame
	var col1: AABB = _body_box(root)
	var base1: AABB = _mesh_box(root, "Base")
	_check(absf(col1.size.x - col0.size.x * 1.4) <= 0.1, "%s: width 14 scales collision X (%.2f -> %.2f)" % [pname, col0.size.x, col1.size.x])
	_check(absf(base1.size.x - base.size.x * 1.4) <= 0.1, "%s: width 14 scales the base mesh (%.2f -> %.2f)" % [pname, base.size.x, base1.size.x])
	_check(absf(col1.size.y - col0.size.y) <= 0.01 and absf(col1.size.z - col0.size.z) <= 0.01, "%s: width leaves height/depth alone" % pname)
	root.queue_free()


## Which of [green, amber, red] have emission on.
func _lit(sig: Node) -> Array[bool]:
	var out: Array[bool] = []
	for lamp: String in ["LampGreen", "LampAmber", "LampRed"]:
		var mi: MeshInstance3D = sig.find_child(lamp, true, false) as MeshInstance3D
		var mat: BaseMaterial3D = null if mi == null else mi.get_active_material(0) as BaseMaterial3D
		out.append(mat != null and mat.emission_enabled and mat.emission_energy_multiplier > 0.5)
	return out


func _expect_phase(sig: TrafficSignal, phase: TrafficSignal.Phase, label: String) -> void:
	var want: Array[bool] = [false, false, false]
	want[phase] = true
	_check(sig.current_phase() == phase, "traffic_signal %s: phase is %d (got %d)" % [label, phase, sig.current_phase()])
	_check(_lit(sig) == want, "traffic_signal %s: only lamp %d lit (%s)" % [label, phase, _lit(sig)])


func _make_signal(offset: float) -> TrafficSignal:
	var sig: TrafficSignal = (load(DIR + "traffic_signal.tscn") as PackedScene).instantiate() as TrafficSignal
	if sig == null:
		return null
	sig.cycle_s = 3.0  # green 0.0-1.5 s, amber 1.5-1.95 s, red 1.95-3.0 s (slow: tolerant of frame hitches)
	sig.phase_offset = offset
	add_child(sig)
	return sig


func _check_signal() -> void:
	if not ResourceLoader.exists(DIR + "traffic_signal.tscn"):
		_check(false, "traffic_signal: scene exists for cycle check")
		return
	_check(_make_signal(0.0) != null, "traffic_signal: root is a TrafficSignal")
	# Phase offsets start deterministically in each phase.
	for child: Node in get_children():
		if child is TrafficSignal:
			child.queue_free()
	await get_tree().process_frame
	var g: TrafficSignal = _make_signal(0.2)
	var a: TrafficSignal = _make_signal(1.6)
	var r: TrafficSignal = _make_signal(2.2)
	await get_tree().process_frame
	_expect_phase(g, TrafficSignal.Phase.GREEN, "offset 0.2")
	_expect_phase(a, TrafficSignal.Phase.AMBER, "offset 1.6")
	_expect_phase(r, TrafficSignal.Phase.RED, "offset 2.2")
	g.queue_free()
	r.queue_free()
	# Amber signal (0.35 s left, then red for 1.05 s): red at t=0.7, wrapped back to green at t=2.0.
	await get_tree().create_timer(0.7).timeout
	_expect_phase(a, TrafficSignal.Phase.RED, "after amber")
	await get_tree().create_timer(1.3).timeout
	_expect_phase(a, TrafficSignal.Phase.GREEN, "wrapped to green")
	a.queue_free()
