extends Node3D
## Hitboxes (docs/decisions/2026-12-19-hitboxes.md) on the small map's models, each on its own: bullets meet what is drawn,
## players meet simple shapes.
##  (a) no model has a half of the pair: an L_OPEN body (stops players only) always has an L_SHOT
##      body (stops shots only) in the same model, and the other way round;
##  (b) shots through each L_SHOT model meet something exactly where the drawn model is, in both
##      directions: at most MISS of the rays disagree by more than NEAR;
##  (c) the simple body is in the players' mask and not the shots', the surface the other way round.
##   godot --headless --path . res://tests/headless/hitbox_check.tscn

const ARENA: String = "res://maps/arena_small_01.tscn"
const OPEN: int = Motor.L_OPEN | Motor.L_OPEN_FLOOR
const RAYS: int = 400
const NEAR: float = 0.12
const MISS: float = 0.07  ## bits under 5 cm are left out, and grazing rays land elsewhere on a curve

var _failed: int = 0


func _ready() -> void:
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	var kinds: Dictionary[String, bool] = {}
	for n: Node in arena.find_children("*", "StaticBody3D", true, false):
		if n.owner != null and n.owner.scene_file_path.ends_with(".glb"):
			kinds[n.owner.scene_file_path] = true
	remove_child(arena)
	arena.free()
	var at: float = 0.0
	for kind: String in kinds:
		var one: Node3D = (load(kind) as PackedScene).instantiate() as Node3D
		add_child(one)
		one.position = Vector3(at, 0.0, 0.0)
		at += 60.0
	for i: int in 2:
		await get_tree().physics_frame
	var models: Dictionary[Node, Array] = {}
	for n: Node in find_children("*", "StaticBody3D", true, false):
		var body: StaticBody3D = n as StaticBody3D
		if body.collision_layer & (OPEN | Motor.L_SHOT) == 0:
			continue
		var model: Node = body.owner if body.owner != null else body.get_parent()
		if not models.has(model):
			models[model] = []
		models[model].append(body)
	_check(models.size() >= 20, "models with a bullet surface of their own (%d)" % models.size())
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	for model: Node in models:
		_model(space, rng, model as Node3D, models[model])
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _model(space: PhysicsDirectSpaceState3D, rng: RandomNumberGenerator, model: Node3D, bodies: Array) -> void:
	var what: String = model.scene_file_path.get_file() if model.scene_file_path != "" else String(model.name)
	var shot: StaticBody3D = null
	var open: Array[StaticBody3D] = []
	for b: StaticBody3D in bodies:
		if b.collision_layer == Motor.L_SHOT:
			shot = b
		else:
			open.append(b)
	_check(shot != null and not open.is_empty(), "%s: the bodies shots pass (%d) and the surface they hit come together" % [what, open.size()])
	if shot == null or open.is_empty():
		return
	var tris: PackedVector3Array = _drawn(model)
	var others: Array[RID] = []
	var wrong: int = 0
	var total: int = 0
	var passed: int = 0
	for i: int in RAYS:
		var b: StaticBody3D = open[rng.randi_range(0, open.size() - 1)]
		var box: AABB = _bounds(b)
		var c: Vector3 = box.get_center()
		var aim: Vector3 = box.position + Vector3(rng.randf(), rng.randf(), rng.randf()) * box.size
		var dir: Vector3 = Vector3(rng.randf_range(-1.0, 1.0), rng.randf_range(-0.4, 0.4), rng.randf_range(-1.0, 1.0)).normalized()
		var reach: float = box.size.length() * 0.5 + aim.distance_to(c)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(aim - dir * reach, aim + dir * reach, OPEN, others)
		var solid: Dictionary = space.intersect_ray(q)
		if solid.is_empty() or solid.collider != b:
			continue
		# inside the body players meet: only there do shots need the drawn surface
		var far: Vector3 = aim + dir * reach
		var back: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(far, solid.position as Vector3, OPEN))
		var out: Vector3 = back.position if not back.is_empty() else far
		q.from = (solid.position as Vector3) - dir * 0.02
		q.to = out + dir * 0.02
		var span: float = q.from.distance_to(q.to)
		q.collision_mask = Combat.MASK_WALLS
		q.hit_back_faces = true
		var hit: Dictionary = space.intersect_ray(q)
		var seen_at: float = _first(tris, q.from, dir, span)
		var hit_at: float = q.from.distance_to(hit.position) if not hit.is_empty() else INF
		total += 1
		if seen_at == INF and hit_at == INF:
			passed += 1
		elif absf(minf(seen_at, span) - minf(hit_at, span)) > NEAR:
			wrong += 1
			if OS.get_environment("CHECK_VERBOSE") == "1":
				var at: Vector3 = model.to_local(q.from + dir * minf(seen_at, hit_at))
				print("HIT hitbox: %s %s at %s, %.2f m apart" % [what, "shot hits nothing drawn" if hit_at < seen_at else "shot passes what is drawn", at.snapped(Vector3.ONE * 0.01), absf(minf(seen_at, span) - minf(hit_at, span))])
	_check(total == 0 or float(wrong) / total <= MISS, "%s: shots meet what is drawn (%d of %d rays differ, %d go clean through)" % [what, wrong, total, passed])
	for b: StaticBody3D in open:
		_check(b.collision_layer & Motor.MASK_FULL != 0 and b.collision_layer & Combat.MASK_WALLS == 0, "%s: %s stops players, not shots" % [what, b.name])
	_check(shot.collision_layer & Motor.MASK_FULL == 0 and shot.collision_layer & Combat.MASK_WALLS != 0, "%s: the drawn surface stops shots, not players" % what)


static func _bounds(b: StaticBody3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for c: Node in b.get_children():
		var cs: CollisionShape3D = c as CollisionShape3D
		if cs != null and cs.shape != null:
			var bb: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
			out = bb if first else out.merge(bb)
			first = false
	return out


## Every drawn triangle of the model, world space.
static func _drawn(model: Node3D) -> PackedVector3Array:
	var out: PackedVector3Array = PackedVector3Array()
	for n: Node in model.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh != null and mi.is_visible_in_tree():
			out.append_array(mi.global_transform * mi.mesh.get_faces())
	return out


static func _first(tris: PackedVector3Array, from: Vector3, dir: Vector3, reach: float) -> float:
	var best: float = INF
	var to: Vector3 = from + dir * reach
	for i: int in range(0, tris.size(), 3):
		var a: Vector3 = tris[i]
		var b: Vector3 = tris[i + 1]
		var c: Vector3 = tris[i + 2]
		if minf(a.y, minf(b.y, c.y)) > maxf(from.y, to.y) or maxf(a.y, maxf(b.y, c.y)) < minf(from.y, to.y):
			continue
		var p: Variant = Geometry3D.segment_intersects_triangle(from, to, a, b, c)
		if p != null:
			best = minf(best, from.distance_to(p as Vector3))
	return best


func _check(ok: bool, what: String) -> void:
	if not ok:
		_failed += 1
	if not ok or OS.get_environment("CHECK_VERBOSE") == "1":
		print("%s hitbox: %s" % ["PASS" if ok else "FAIL", what])
