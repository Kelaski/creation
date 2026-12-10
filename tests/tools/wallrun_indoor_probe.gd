extends MoveTestBase
## Scans the small arena's buildings for wall-run start spots the indoor rule gets wrong: every
## standing spot (0.5 m grid) beside a runnable wall, mid-jump (feet 0.8 m up), asked
## MotorProbe.wall_indoors the way Motor._try_start_wallrun does (labeled rooms, or the overhead
## guess on unlabeled buildings). "Inside" is the truth from the
## building's floor and roof bodies (Floor* / Roof*, not awnings or porches: inside their outline,
## below the roof); a spot on a roof is
## outside. Prints the mismatches per building and totals:
##   indoor_run: inside, yet a run may start; outdoor_block: outside, yet runs are blocked.
##   godot --headless --path . res://tests/tools/wallrun_indoor_probe.tscn

const SMALL: String = "res://maps/arena_small_01.tscn"
const STEP: float = 0.5
const DIRS: int = 8


func _ready() -> void:
	NetworkTime._tickrate = roundi(1.0 / DT)
	get_tree().create_timer(900.0).timeout.connect(func() -> void: get_tree().quit(1))
	var arena: Node3D = (load(SMALL) as PackedScene).instantiate() as Node3D
	add_child(arena)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var probe: MotorProbe = _p.motor._probe
	var t: MoveTuning = _p.motor.tuning
	var floor_mask: int = Motor.L_FLOOR | Motor.L_SOLID
	var wall_mask: int = Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER
	var grand: Dictionary[String, int] = {}
	for bn: Node in arena.find_children("*", "Building", true, false):
		var b: Building = bn as Building
		var floors: Array[PackedVector2Array] = []
		var box: Rect2 = Rect2()
		var first: bool = true
		for s: CollisionShape3D in b._shapes():
			var body: StaticBody3D = s.get_parent() as StaticBody3D
			var bname: String = String(body.name)
			if not (bname.begins_with("Floor") or bname.begins_with("Roof")) or bname.contains("Awning") or bname.contains("Porch"):
				continue
			var pts: PackedVector2Array = PackedVector2Array()
			for v: Vector3 in b._shape_points(s.shape):
				var w: Vector3 = s.global_transform * v
				pts.append(Vector2(w.x, w.z))
				if first:
					box = Rect2(Vector2(w.x, w.z), Vector2.ZERO)
					first = false
				else:
					box = box.expand(Vector2(w.x, w.z))
			floors.append(Geometry2D.convex_hull(pts))
		if floors.is_empty():
			continue
		box = box.grow(3.0)
		var roof: float = b.roof_height()
		var counts: Dictionary[String, int] = {"spots": 0, "indoor_run": 0, "outdoor_block": 0}
		var x: float = box.position.x
		while x <= box.end.x:
			var z: float = box.position.y
			while z <= box.end.y:
				var y_from: float = roof + 3.0
				for _k: int in 8:  # every surface down this column
					var q := PhysicsRayQueryParameters3D.create(Vector3(x, y_from, z), Vector3(x, -2.0, z), floor_mask)
					var r: Dictionary = space.intersect_ray(q)
					if r.is_empty():
						break
					var top: Vector3 = r.position
					y_from = top.y - 0.3
					if (r.normal as Vector3).y < 0.7:
						continue
					var on_roof: bool = String((r.collider as Node).name).begins_with("Roof")
					var inside: bool = not on_roof and top.y < roof - 1.0 and _in_any(floors, Vector2(x, z))
					var feet: Vector3 = top + Vector3(0, 0.8, 0)
					if _blocked(space, feet, probe):
						continue
					_p.global_position = feet
					for d: int in DIRS:
						var a: float = TAU * float(d) / float(DIRS)
						var dir: Vector3 = Vector3(cos(a), 0.0, sin(a))
						var wq := PhysicsRayQueryParameters3D.create(feet + Vector3(0, 1.0, 0), feet + Vector3(0, 1.0, 0) + dir * (t.radius + 0.45), wall_mask, [_p.get_rid()])
						var w: Dictionary = space.intersect_ray(wq)
						if w.is_empty() or absf((w.normal as Vector3).y) >= 0.3:
							continue
						var n: Vector3 = Vector3((w.normal as Vector3).x, 0.0, (w.normal as Vector3).z).normalized()
						if not probe.wall_runnable(n):
							continue
						counts["spots"] += 1
						var roofed: bool = probe.wall_indoors(n, t.wallrun_roof_check)
						var kind: String = ""
						if inside and not roofed:
							kind = "indoor_run"
						elif not inside and roofed:
							kind = "outdoor_block"
						if kind != "":
							counts[kind] += 1
							if OS.has_environment("PROBE_VERBOSE"):
								print("%s %s at (%.1f, %.1f, %.1f) wall %s (%s)" % [b.building_type, kind, x, top.y, z, n, (w.collider as Node).name])
						break
				z += STEP
			x += STEP
		print("%s: %s" % [b.building_type, counts])
		for k: String in counts:
			grand[k] = grand.get(k, 0) + counts[k]
	print("TOTALS ", grand)
	get_tree().quit(0)


func _in_any(polys: Array[PackedVector2Array], p: Vector2) -> bool:
	for poly: PackedVector2Array in polys:
		if Geometry2D.is_point_in_polygon(p, poly):
			return true
	return false


## A standing (crouched) body doesn't fit at feet: inside a wall or furniture.
func _blocked(space: PhysicsDirectSpaceState3D, feet: Vector3, probe: MotorProbe) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = probe._crouch_probe
	q.transform = Transform3D(Basis.IDENTITY, feet + Vector3(0, probe._crouch_probe.height * 0.5 + 0.06, 0))
	q.collision_mask = Motor.MASK_FULL & ~Motor.L_PLAYER & ~Motor.L_SKY
	q.exclude = [_p.get_rid()]
	return not space.intersect_shape(q, 1).is_empty()
