extends Node3D
## Your hands really hold what they hold (keter, 2026-12-15: "the front hand isnt actually grabbing the
## barrel"): in every hold of tests/tools/hand_hold_shots the fingertips, thumb and palm touch the gun,
## and nothing of the glove sinks deep into it. Fails when a gun's model, a hold in WeaponModel or
## ViewHands, or a glove shape (glove.py's HOLDS) moves without the others.
##   CHECK_VERBOSE=1 tests/tools/run_headless.sh hand_hold_check

const Shots: GDScript = preload("res://tests/tools/hand_hold_shots.gd")
const TOUCH: float = 0.003  ## m between a glove and what it touches
const SINK: float = 0.0075  ## m a soft glove may press in (a fingertip is 14 mm thick)
const THIN: Dictionary[String, float] = {"sniper_push": 0.002}  ## m, where only a thin wall would be in the way and a hand right through it measures little
const GROW: float = 100.0  ## the physics engine likes meters, not millimeters
const REACH: float = 0.05  ## m a ray looks
const ZONE: float = 0.0095  ## m round a zone's middle
## Where each part of the hand is on the glove as modeled, the right one (glove.py: lines(GRIP) * SCALE).
const ZONES: Dictionary[String, Vector3] = {
	"finger 1": Vector3(-0.0215, 0.0152, 0.0052), "finger 2": Vector3(-0.0215, 0.0, 0.0052), "finger 3": Vector3(-0.0215, -0.0152, 0.0052),
	"thumb": Vector3(-0.0196, 0.0207, -0.0037), "palm": Vector3(0.0126, 0.0, 0.0126),
}
## The holds that touch with less than the whole hand: how many zones.
const FEWER: Dictionary[String, int] = {"ar_base": 1, "ar_rack": 3, "shotgun_shell": 3, "shotgun_push": 4, "shotgun_push_in": 4, "sniper_round": 4, "sniper_push": 3}

var _failed: bool = false


func _ready() -> void:
	for h: Array in Shots.HOLDS:
		await _hold(h)
	print("TEST %s" % ("FAIL" if _failed else "PASS"))
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	_failed = _failed or not ok
	if not ok or OS.get_environment("CHECK_VERBOSE") == "1":
		print("%s: %s" % ["PASS" if ok else "FAIL", what])


func _hold(hold: Array) -> void:
	var label: String = "%s_%s" % [hold[0], hold[1]]
	var model: Node3D = WeaponModel.build(hold[0], true)
	add_child(model)
	var size: float = WeaponModel.view_scale(hold[0])
	var hands := ViewHands.new()
	hands.attach(model, size, ViewHands.base_material())
	for i: int in 8:
		hands.update(WeaponModel.pose(model, hold[0], hold[3])[2] as Dictionary, 0.05)
	var glove := hands.node(hold[2]) as MeshInstance3D
	var gun := Node3D.new()  # the gun as walls round the glove, in its frame
	add_child(gun)
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if String(m.name).begins_with("Hand") or not m.is_visible_in_tree():
			continue
		var to: Transform3D = glove.global_transform.affine_inverse() * m.global_transform
		var faces: PackedVector3Array = m.mesh.get_faces()
		for i: int in faces.size():
			faces[i] = to * faces[i] * GROW
		var wall := StaticBody3D.new()
		wall.name = m.name
		var shape := CollisionShape3D.new()
		shape.shape = ConcavePolygonShape3D.new()
		(shape.shape as ConcavePolygonShape3D).backface_collision = true
		(shape.shape as ConcavePolygonShape3D).set_faces(faces)
		wall.add_child(shape)
		wall.set_meta(&"faces", faces)
		gun.add_child(wall)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var skin: Array = _skin(glove)
	var side: float = 1.0 if hold[2] == &"R" else -1.0
	var touching: PackedStringArray = []
	var off: PackedStringArray = []
	for zone: String in ZONES:
		var gap: float = 1.0
		var mid: Vector3 = ZONES[zone] * Vector3(side, 1.0, 1.0)
		for i: int in (skin[0] as PackedVector3Array).size():
			if (skin[0][i] as Vector3).distance_to(mid) < ZONE:
				gap = minf(gap, _gap(skin[1][i], skin[2][i]))
		if gap < TOUCH:
			touching.append(zone)
		else:
			off.append("%s %.1f mm off" % [zone, gap * 1000.0])
	var deep: float = 0.0
	var into: String = ""
	for i: int in range(0, (skin[0] as PackedVector3Array).size(), 2):
		var d: Array = _depth(skin[1][i], skin[2][i])
		if float(d[0]) > deep:
			deep = d[0]
			into = "%s at %s" % [d[1], model.global_transform.affine_inverse() * glove.global_transform * (skin[1][i] as Vector3)]
	var need: int = FEWER.get(label, ZONES.size())
	_check(touching.size() >= need, "%s: touches with %d of %d %s" % [label, touching.size(), need, ", ".join(off)])
	_check(deep <= float(THIN.get(label, SINK)), "%s: nothing sinks in (%.1f mm into %s)" % [label, deep * 1000.0, into])
	gun.free()
	model.free()


## The glove's points as modeled, as held now, and which way each faces.
func _skin(glove: MeshInstance3D) -> Array:
	var a: Array = glove.mesh.surface_get_arrays(0)
	var rest: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var at: PackedVector3Array = rest.duplicate()
	var out: PackedVector3Array = (a[Mesh.ARRAY_NORMAL] as PackedVector3Array).duplicate()
	var shapes: Array = glove.mesh.surface_get_blend_shape_arrays(0)
	var relative: bool = (glove.mesh as ArrayMesh).blend_shape_mode == Mesh.BLEND_SHAPE_MODE_RELATIVE
	for s: int in shapes.size():
		var w: float = glove.get_blend_shape_value(s)
		if w <= 0.0:
			continue
		for i: int in rest.size():
			at[i] += (shapes[s][Mesh.ARRAY_VERTEX][i] - (Vector3.ZERO if relative else rest[i])) * w
			out[i] += (shapes[s][Mesh.ARRAY_NORMAL][i] - (Vector3.ZERO if relative else a[Mesh.ARRAY_NORMAL][i])) * w
	return [rest, at, out]


## How far in front of this point of the glove the gun is (0: the point is in it).
func _gap(p: Vector3, n: Vector3) -> float:
	var dir: Vector3 = n.normalized()
	if float(_depth(p, n)[0]) > 0.0:
		return 0.0
	var hit: Dictionary = _ray(p - dir * 0.002, dir)
	return maxf(0.0, float(hit["far"]) - 0.002) if not hit.is_empty() else 1.0


## How far this point is inside the gun, and in which part: the shortest way out.
func _depth(p: Vector3, n: Vector3) -> Array:
	var back: Dictionary = _ray(p, -n.normalized())
	if back.is_empty() or not bool(back["inside"]):
		return [0.0, ""]
	var least: float = back["far"]
	var walls: int = 0  # most ways out end in its skin: not all, with tape lying over wood
	for d: Vector3 in [Vector3(1, 0.1, 0.07), Vector3(-1, 0.07, 0.1), Vector3(0.1, 1, 0.07), Vector3(0.07, -1, 0.1), Vector3(0.1, 0.07, -1), Vector3(0.07, 0.1, 1)]:
		var hit: Dictionary = _ray(p, d.normalized())
		if not hit.is_empty() and bool(hit["inside"]):
			walls += 1
			least = minf(least, hit["far"])
	return [least, back["part"]] if walls >= 4 else [0.0, ""]


## The first face of the gun from `p` along `d`: how far (m), whether it is hit from within, whose it is.
func _ray(p: Vector3, d: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(p * GROW, (p + d * REACH) * GROW)
	q.hit_back_faces = true
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return {}
	var faces: PackedVector3Array = (hit["collider"] as Node).get_meta(&"faces")
	var k: int = int(hit["face_index"]) * 3
	var out: Vector3 = (faces[k + 2] - faces[k]).cross(faces[k + 1] - faces[k])
	return {"far": (hit["position"] as Vector3).distance_to(p * GROW) / GROW, "inside": out.dot(d) > 0.0, "part": String((hit["collider"] as Node).name)}
