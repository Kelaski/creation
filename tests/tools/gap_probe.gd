extends Node3D
## Lists every place a player fits by what is drawn but a model's simple collision keeps them out
## (docs/decisions/2026-12-19-hitboxes.md): each small-map model on its own on a flat floor. A
## crouched or standing capsule is flooded in from outside through the drawn surface (Motor.L_SHOT
## and the bodies that are one shape for both); the spots it reaches that lie deep inside an L_OPEN
## body are the gaps. Prints one line per gap, largest first, in the model's own coordinates.
## With "slices" among the names it also draws a side and a front view through each gap's middle:
## '#' drawn, 'o' gap, '.' free, '-' never reached.
##   godot --headless --path . res://tests/tools/gap_probe.tscn -- [slices] [model name ...]

const ARENA: String = "res://maps/arena_small_01.tscn"
const STEP: float = 0.2
const RADIUS: float = 0.334
const HEIGHTS: Dictionary[String, float] = {"standing": 1.584, "crouched": 1.01}
const EXACT: int = Motor.L_SHOT | Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID
const OPEN: int = Motor.L_OPEN | Motor.L_OPEN_FLOOR
const DEEP: float = 0.16  ## a gap is at least this far inside the body
const MIN_SPOTS: int = 4
const NEXT: Array[Vector3i] = [Vector3i.LEFT, Vector3i.RIGHT, Vector3i.UP, Vector3i.DOWN, Vector3i.FORWARD, Vector3i.BACK]

var _slices: bool = false
var _space: PhysicsDirectSpaceState3D
var _q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()


func _ready() -> void:
	var names: PackedStringArray = OS.get_cmdline_user_args()
	if "slices" in names:
		_slices = true
		names.remove_at(names.find("slices"))
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var kinds: Dictionary[String, bool] = {}
	for n: Node in arena.find_children("*", "StaticBody3D", true, false):
		if (n as StaticBody3D).collision_layer == Motor.L_SHOT and n.owner != null and n.owner.scene_file_path.ends_with(".glb"):
			var one: String = n.owner.scene_file_path
			if names.is_empty() or one.get_file().get_basename() in names:
				kinds[one] = true
	remove_child(arena)
	arena.free()
	var ground: StaticBody3D = StaticBody3D.new()
	ground.collision_layer = Motor.L_SOLID
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.shape = WorldBoundaryShape3D.new()
	ground.add_child(cs)
	add_child(ground)
	_space = get_world_3d().direct_space_state
	_q.margin = 0.0
	for kind: String in kinds:
		var model: Node3D = (load(kind) as PackedScene).instantiate() as Node3D
		add_child(model)
		for i: int in 2:
			await get_tree().physics_frame
		# A model with its own floor or pit stands in the ground it brings, not on the flat floor.
		ground.position.y = minf(0.0, _bounds(model, OPEN | EXACT).position.y)
		for how: String in HEIGHTS:
			_flood(model, kind.get_file().get_basename(), how, HEIGHTS[how])
		model.free()
	get_tree().quit()


func _hits(shape: Shape3D, at: Vector3, mask: int) -> bool:
	_q.shape = shape
	_q.transform = Transform3D(Basis.IDENTITY, at)
	_q.collision_mask = mask
	return not _space.intersect_shape(_q, 1).is_empty()


func _flood(model: Node3D, what: String, how: String, tall: float) -> void:
	var body: CapsuleShape3D = CapsuleShape3D.new()
	body.radius = RADIUS
	body.height = tall
	var core: CapsuleShape3D = CapsuleShape3D.new()
	core.radius = RADIUS - DEEP
	core.height = tall - DEEP * 2.0
	var box: AABB = _bounds(model, OPEN).grow(0.7)
	var n: Vector3i = Vector3i((box.size / STEP).ceil())
	var lift: float = tall * 0.5 + 0.03
	var base: Vector3 = Vector3(box.position.x, maxf(box.position.y + 0.7, 0.0) + lift, box.position.z)
	if box.position.y + 0.7 < 0.0:
		base.y = box.position.y + 0.7 + lift
	var seen: Dictionary[Vector3i, bool] = {}  # reached: true where it is deep in an open body
	var todo: Array[Vector3i] = []
	for x: int in n.x + 1:
		for y: int in n.y + 1:
			for z: int in n.z + 1:
				if x == 0 or z == 0 or x == n.x or z == n.z or y == n.y:
					todo.append(Vector3i(x, y, z))
	while not todo.is_empty():
		var c: Vector3i = todo.pop_back()
		if seen.has(c) or c.x < 0 or c.y < 0 or c.z < 0 or c.x > n.x or c.y > n.y or c.z > n.z:
			continue
		var p: Vector3 = base + Vector3(c) * STEP
		if _hits(body, p, EXACT):
			continue
		seen[c] = _hits(core, p, OPEN)
		for d: Vector3i in NEXT:
			todo.append(c + d)
	var gaps: Dictionary[Vector3i, bool] = seen.duplicate()
	var groups: Array[Array] = []
	for c: Vector3i in seen:
		if not seen[c]:
			continue
		var group: Array[Vector3i] = []
		var open: Array[Vector3i] = [c]
		while not open.is_empty():
			var g: Vector3i = open.pop_back()
			if not seen.get(g, false):
				continue
			seen[g] = false
			group.append(g)
			for d: Vector3i in NEXT:
				open.append(g + d)
		if group.size() >= MIN_SPOTS:
			groups.append(group)
	groups.sort_custom(func(a: Array, b: Array) -> bool: return a.size() > b.size())
	for group: Array in groups.slice(0, 6):
		var lo: Vector3 = Vector3.INF
		var hi: Vector3 = -Vector3.INF
		for g: Vector3i in group:
			var p: Vector3 = base + Vector3(g) * STEP - Vector3(0.0, lift, 0.0)
			lo = lo.min(p)
			hi = hi.max(p)
		print("GAP %s %s %d spots, feet %s to %s" % [what, how, group.size(), lo.snapped(Vector3.ONE * 0.01), hi.snapped(Vector3.ONE * 0.01)])
		if _slices and how == "crouched":
			_draw(gaps, n, base, body, group[group.size() / 2] as Vector3i)


func _draw(gaps: Dictionary[Vector3i, bool], n: Vector3i, base: Vector3, body: Shape3D, mid: Vector3i) -> void:
	for along: int in [Vector3.AXIS_Z, Vector3.AXIS_X]:
		print("  %s from %.2f, up from %.2f, at %s %.2f" % ["xyz"[along], base[along], base.y - (body as CapsuleShape3D).height * 0.5, "xyz"[2 - along], base[2 - along] + mid[2 - along] * STEP])
		for y: int in range(n.y, -1, -1):
			var row: String = ""
			for i: int in n[along] + 1:
				var c: Vector3i = mid
				c.y = y
				c[along] = i
				row += ("o" if gaps[c] else ".") if gaps.has(c) else ("#" if _hits(body, base + Vector3(c) * STEP, EXACT) else "-")
			print("  " + row)


func _bounds(model: Node3D, mask: int) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for n: Node in model.find_children("*", "StaticBody3D", true, false):
		if (n as StaticBody3D).collision_layer & mask == 0:
			continue
		for c: Node in n.get_children():
			var cs: CollisionShape3D = c as CollisionShape3D
			if cs != null and cs.shape != null:
				var bb: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
				out = bb if first else out.merge(bb)
				first = false
	return out
