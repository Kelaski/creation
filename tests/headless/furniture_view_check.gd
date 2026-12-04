extends Node
## Furniture draw distance (small arena): a building's furniture_view_end must reach past every
## spot a player could see that furniture from, so it never pops out while in sight. For each
## furniture piece (its center and its top), rays go to eye points (EYE m over the first surface
## found straight down -- streets, lawns, roofs) on a GRID m lattice inside the arena border; the
## longest clear ray (no collision in between: walls, boards and closed panels block it, open
## windows and doorways do not) is the furthest anyone sees it from. furniture_view_end must be
## at least that plus MARGIN. (Buildings left at 0, always drawn, are only listed.)
## V2: glass panes are see-through but solid (collision whole): a ray that hits inside a pane
## (assets/source/buildings/proud/<model>.json "openings", kind "glass") goes on past it.
##   tests/tools/run_headless.sh furniture_view_check

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const GRID: float = 2.0
const EYE: float = 1.6
const SKY: float = 30.0
const MARGIN: float = 1.0
const MASK_LOS: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID | Motor.L_DOOR
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
## Past a pane: on through the wall this far along the ray (a 0.3 m wall at up to ~50 degrees).
const PANE_STEP: float = 0.5

var _panes: Array[Array] = []  ## [axis, plane, out, a0, a1, y0, y1, t] of every glass pane

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var border: ArenaBorder = arena.find_children("*", "ArenaBorder", true, false).front() as ArenaBorder
	var radius: float = border.radius if border != null else 39.0
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	for f: String in DirAccess.get_files_at(PROUD_DIR):
		if f.ends_with(".json"):
			var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PROUD_DIR + f)) as Dictionary
			for o: Array in data.get("openings", []) as Array:
				if o[0] == "glass":
					_panes.append(o.slice(1))
	var eyes: PackedVector3Array = PackedVector3Array()
	var n: int = ceili(radius / GRID)
	for i: int in range(-n, n + 1):
		for k: int in range(-n, n + 1):
			var p: Vector2 = Vector2(i * GRID, k * GRID)
			if p.length() > radius - 0.5:
				continue
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, SKY, p.y), Vector3(p.x, -1.0, p.y), MASK_LOS))
			if not hit.is_empty():
				eyes.append((hit["position"] as Vector3) + Vector3(0.0, EYE, 0.0))
	print("INFO %d eye points inside the border (radius %.1f)" % [eyes.size(), radius])
	var checked: int = 0
	for b: Node in arena.get_node(^"Buildings").get_children():
		var bld: Building = b as Building
		var furniture: Node3D = b.get_node_or_null(^"Furniture") as Node3D
		if bld == null or furniture == null or furniture.get_child_count() == 0:
			continue
		var far: float = 0.0
		var far_at: String = "none"
		for piece: Node in furniture.get_children():
			var p3: Node3D = piece as Node3D
			if p3 == null:
				continue
			var box: AABB = _box(p3)
			for target: Vector3 in [box.get_center(), Vector3(box.get_center().x, box.end.y + 0.05, box.get_center().z)]:
				for e: Vector3 in eyes:
					var d: float = e.distance_to(target)
					if d <= far:
						continue
					var hit: Dictionary = _ray_past_glass(space, e, target)
					# Clear, or the first thing hit is the piece itself (its own collision box).
					if hit.is_empty() or _owned(hit["collider"] as Node, p3):
						far = d
						far_at = "%s from %s" % [p3.name, e.snappedf(0.1)]
		if bld.furniture_view_end <= 0.0:
			print("INFO %s: furniture always drawn (furthest sight of it %.1f m: %s)" % [b.name, far, far_at])
			continue
		_check(bld.furniture_view_end >= far + MARGIN, "%s: furniture_view_end %.1f m reaches the furthest sight of its furniture (%.1f m: %s) + %.1f" % [b.name, bld.furniture_view_end, far, far_at, MARGIN])
		checked += 1
	_check(checked >= 2, "checked every building with a furniture draw distance (%d)" % checked)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## The first hit from e to target that is not a glass pane (empty: clear).
func _ray_past_glass(space: PhysicsDirectSpaceState3D, e: Vector3, target: Vector3) -> Dictionary:
	var from: Vector3 = e
	var dir: Vector3 = (target - e).normalized()
	for i: int in 6:
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, target, MASK_LOS))
		if hit.is_empty() or not _in_pane(hit["position"] as Vector3):
			return hit
		from = (hit["position"] as Vector3) + dir * PANE_STEP
		if (target - from).dot(dir) <= 0.0:
			return {}
	return {}


func _in_pane(p: Vector3) -> bool:
	for g: Array in _panes:
		var along: float = p.x if g[0] == "x" else p.z
		var across: float = p.z if g[0] == "x" else p.x
		var plane: float = float(g[1])
		var lo: float = minf(plane, plane - float(g[2]) * float(g[7])) - 0.02
		var hi: float = maxf(plane, plane - float(g[2]) * float(g[7])) + 0.02
		if across >= lo and across <= hi and along >= float(g[3]) and along <= float(g[4]) and p.y >= float(g[5]) and p.y <= float(g[6]):
			return true
	return false


func _box(n: Node3D) -> AABB:
	var out: AABB = AABB(n.global_position, Vector3.ZERO)
	for c: Node in n.find_children("*", "VisualInstance3D", true, false):
		var v: VisualInstance3D = c as VisualInstance3D
		out = out.merge(v.global_transform * v.get_aabb())
	return out


func _owned(c: Node, piece: Node) -> bool:
	return c != null and (c == piece or piece.is_ancestor_of(c))
