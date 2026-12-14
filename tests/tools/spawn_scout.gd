extends Node
## Spawn scout for a street arena: prints a top-down map of the ground cells (STEP m) where a
## Spawns marker would pass arena_contract_check's perch rules: no rim board, sign carrier, solid
## clutter top or standable wall top within 20 m has a clear line to it. It reuses the check's own
## samplers, so the map agrees with the check.
##   . hidden from every perch     x seen by one     # inside a building     = road or sidewalk
##   o outside the Floor           uppercase letters: the Spawns markers (A..), on top of the map
## A cell inside a building is tested too: "+" hidden, "#" seen (indoor spawns need a hidden one).
## --ignore=Rim/,Motel/Balcony leaves perches out by name prefix (a what-if), and the tally at the
## end lists how many outdoor cells each perch sees.
##   tools/run_background.sh is not needed (headless): godot --headless res://tests/tools/spawn_scout.tscn -- --arena=small
const STEP: float = 1.5
const CHECK: Script = preload("res://tests/headless/arena_contract_check.gd")


func _ready() -> void:
	var size: String = "small"
	var ignore: PackedStringArray = PackedStringArray()
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--arena="):
			size = a.trim_prefix("--arena=")
		if a.begins_with("--ignore="):
			ignore = a.trim_prefix("--ignore=").split(",")
	var arena: Node3D = (load("res://maps/arena_%s_01.tscn" % size) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 6:
		await get_tree().physics_frame
	var chk: Node = CHECK.new() as Node
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var perches: Array[Vector3] = []
	var seen_keys: Dictionary = {}
	var tags: Array[String] = []
	var tally: Dictionary = {}
	var add: Callable = func(pts: Array[Vector3], tag: String) -> void:
		for p: Vector3 in pts:
			var k: Vector3i = Vector3i(roundi(p.x / 0.6), roundi(p.y / 0.4), roundi(p.z / 0.6))
			if not seen_keys.has(k):
				seen_keys[k] = true
				perches.append(p)
				tags.append(tag)
	var rim: Node = arena.get_node_or_null(^"Rim")
	if rim != null:
		for c: Node in rim.get_children():
			if c is Billboard or c is WelcomeSign:
				add.call(chk.call(&"_perch_points", c, space), "Rim/%s" % c.name)
	var group: Node = arena.get_node(^"Buildings")
	var parts: Array[PackedVector2Array] = []
	for b: Node in group.get_children():
		if not (b is Building):
			continue
		var bld: Building = b as Building
		parts.append_array(bld.footprint_parts())
		var ground: float = bld.global_position.y
		for n: Node in b.find_children("*", "StaticBody3D", true, false):
			var body: StaticBody3D = n as StaticBody3D
			var nm: String = String(body.name)
			var pts: Array[Vector3] = []
			if nm.contains(Building.CLUTTER_COL):
				var base: float = chk.call(&"_body_bottom", body)
				if bld.is_overhead_clutter(body):
					base = bld._surface_under(bld._body_box(body), body)
				for p: Vector3 in chk.call(&"_body_top_points", body, space):
					if p.y - 0.02 - base >= 0.4:
						pts.append(p)
			elif not (body.collision_layer & Building.L_FLOOR != 0 or nm.begins_with("Floor") or nm.begins_with("Roof") or nm.begins_with("Collision")):
				for p: Vector3 in chk.call(&"_body_top_points", body, space):
					if p.y - 0.02 - ground >= 0.4 and chk.call(&"_foothold", body, p, space):
						pts.append(p)
			add.call(pts, "%s/%s" % [b.name, nm])
	print("perch points: %d" % perches.size())
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--why="):  # --why=x,z;x,z: name every perch that sees each point
			for pair: String in a.trim_prefix("--why=").split(";"):
				var xz: PackedStringArray = pair.split(",")
				var at: Vector3 = Vector3(xz[0].to_float(), 0.05, xz[1].to_float())
				var who: Dictionary = {}
				for qi: int in perches.size():
					var q: Vector3 = perches[qi]
					if Vector2(q.x - at.x, q.z - at.z).length() > 20.0:
						continue
					for h: float in [0.9, 1.6]:
						if space.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3(0, 1.6, 0), at + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
							if not who.has(tags[qi]):
								who[tags[qi]] = q
							break
				print("why %s: %s" % [pair, who])
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--grid="):  # --grid=x0,x1,z0,z1,step: a close-up ("." hidden, "x" seen), no building or road marks
			var g: PackedFloat64Array = a.trim_prefix("--grid=").split_floats(",")
			var z: float = g[2]
			while z <= g[3] + 0.001:
				var row: String = ""
				var x: float = g[0]
				while x <= g[1] + 0.001:
					var at: Vector3 = Vector3(x, 0.05, z)
					var seen: bool = false
					for q: Vector3 in perches:
						if seen or Vector2(q.x - x, q.z - z).length() > 20.0:
							continue
						for h: float in [0.9, 1.6]:
							seen = seen or space.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3(0, 1.6, 0), at + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty()
					row += "x" if seen else "."
					x += g[4]
				print("grid z %6.2f %s" % [z, row])
				z += g[4]
			chk.free()
			get_tree().quit()
			return
	var streets: CityStreets = arena.get_node_or_null(^"Streets") as CityStreets
	var paved: Array[Rect2] = []
	if streets != null:
		paved.append_array(streets.road_rects())
		paved.append_array(streets.sidewalk_rects())
	var radius: float = (arena.get_node(^"Floor") as CSGCylinder3D).radius
	var marks: Dictionary = {}
	var spawns: Node = arena.get_node_or_null(^"Spawns")
	if spawns != null:
		for s: Node in spawns.get_children():
			var sp: Vector3 = (s as Node3D).global_position
			marks[Vector2i(roundi(sp.x / STEP), roundi(sp.z / STEP))] = String(s.name).right(1)
	var n: int = int(radius / STEP)
	print("x from %.1f to %.1f, one cell %.1f m; rows z from %.1f (north) down" % [-n * STEP, n * STEP, STEP, -n * STEP])
	for iz: int in range(-n, n + 1):
		var row: String = ""
		for ix: int in range(-n, n + 1):
			var p: Vector2 = Vector2(ix * STEP, iz * STEP)
			if marks.has(Vector2i(ix, iz)):
				row += marks[Vector2i(ix, iz)]
				continue
			if p.length() > radius - 1.5:
				row += "o"
				continue
			var on_pave: bool = false
			for r: Rect2 in paved:
				on_pave = on_pave or r.has_point(p)
			if on_pave:
				row += "="
				continue
			var inside: bool = false
			for part: PackedVector2Array in parts:
				inside = inside or Geometry2D.is_point_in_polygon(p, part)
			var sp3: Vector3 = Vector3(p.x, 0.05, p.y)
			var seen: bool = false
			for qi: int in perches.size():
				var q: Vector3 = perches[qi]
				var skip: bool = false
				for ig: String in ignore:
					skip = skip or (ig != "" and tags[qi].begins_with(ig))
				if skip:
					continue
				if Vector2(q.x - p.x, q.z - p.y).length() > 20.0:
					continue
				for h: float in [0.9, 1.6]:
					if space.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3(0, 1.6, 0), sp3 + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
						seen = true
						if not inside:
							tally[tags[qi]] = int(tally.get(tags[qi], 0)) + 1
						break
			row += ("#" if seen else "+") if inside else ("x" if seen else ".")
		print("%6.1f %s" % [iz * STEP, row])
	var names: Array = tally.keys()
	names.sort_custom(func(a: String, b: String) -> bool: return int(tally[a]) > int(tally[b]))
	for k: String in names:
		print("sees %4d outdoor cells: %s" % [int(tally[k]), k])
	chk.free()
	get_tree().quit()
