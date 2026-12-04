extends Node
## Long-sightline probe (small arena, Q3 damage pass): lists every clear line, LONG m or longer,
## from a standing eye anywhere a player can stand to a Spawns, TeamZones or TagSpots marker.
## Eye points: every GRID m inside the border, each surface found straight down (streets, lawns,
## every storey, roofs; normal.y >= STAND_NORMAL, with standing headroom) plus EYE. A line counts
## when a ray from the eye to the marker at 0.9 m or 1.6 m is clear of Combat.MASK_WALLS. Each line
## is written as "marker|x,y,z" (eye snapped to the grid) to OUT, so two runs (before and after a
## collision change) can be diffed: a line only in the second run is a new long sightline.
## V2 (glass and holes): the rays test collision only, so a glass pane (see-through, collision
## whole) is opaque and a damage hole (open in collision too) is open, as players meet them.
## An eye counts only where a player's standing capsule fits (STAND_RADIUS, free of MASK_WALLS; V2
## fix round 1: the default): a grid point on a wall's face plane, where a ray down grazes an edge of
## the wall's top, is no place to stand. stand=0 keeps every grazing eye (the old probe).
## offset=0.5 shifts the grid by half a cell both ways (the lattice between the default's points);
## near_holes=<m> keeps only eyes within that distance (in plan) of a recorded hole or broken window
## (assets/source/buildings/proud/*.json "openings"). Offset runs write eyes to 0.1 m.
##   godot --headless --path . res://tests/tools/sightline_probe.tscn -- out=<file> [stand=0] [offset=0.5] [near_holes=3]
## doors=0 takes the working doors out (every doorway open: the most a round can show; by default
## they stand shut, as a round starts).
## arena=<res path> probes another copy of the small arena (an earlier commit's scene, for a diff).

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const GRID: float = 1.0
const EYE: float = 1.6
const SKY: float = 40.0
const LONG: float = 20.0
const STAND_NORMAL: float = 0.7
const HEADROOM: float = 1.584
const LAYERS: int = 8
## The player's capsule (MoveTuning.radius 0.334, a hair under it), the stand test's shape.
const STAND_RADIUS: float = 0.32
## The capsule's foot this far over the surface: its bottom sphere then clears a STAND_NORMAL slope
## (0.32 / 0.7 = 0.46 m from the sphere's center down to the point stood on).
const STAND_LIFT: float = 0.16
const PROUD_DIR: String = "res://assets/source/buildings/proud/"


func _ready() -> void:
	var out_path: String = "user://sightlines.txt"
	var stand: bool = true
	var offset: float = 0.0
	var near: float = -1.0
	var arena_path: String = SMALL_ARENA
	var doors: bool = true
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("arena="):
			arena_path = a.substr(6)
		elif a.begins_with("out="):
			out_path = a.substr(4)
		elif a == "stand=0":
			stand = false
		elif a.begins_with("offset="):
			offset = float(a.substr(7))
		elif a.begins_with("near_holes="):
			near = float(a.substr(11))
		elif a == "doors=0":
			doors = false
	var holes: PackedVector2Array = _hole_centers() if near > 0.0 else PackedVector2Array()
	var arena: Node3D = (load(arena_path) as PackedScene).instantiate() as Node3D
	if not doors:
		DoorSystem.strip(arena)
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var border: ArenaBorder = arena.find_children("*", "ArenaBorder", true, false).front() as ArenaBorder
	var radius: float = border.radius if border != null else 39.0
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var targets: Array[Array] = []
	for g: String in ["Spawns", "TeamZones", "TagSpots"]:
		for m: Node in arena.get_node(NodePath(g)).get_children():
			targets.append([m.name, (m as Node3D).global_position])
	var eyes: PackedVector3Array = PackedVector3Array()
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = STAND_RADIUS
	cap.height = HEADROOM - STAND_LIFT
	var fit: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	fit.shape = cap
	fit.collision_mask = Combat.MASK_WALLS
	var n: int = ceili(radius / GRID)
	for i: int in range(-n, n + 1):
		for k: int in range(-n, n + 1):
			var p: Vector2 = Vector2(i * GRID + offset, k * GRID + offset)
			if p.length() > radius - 0.5:
				continue
			if near > 0.0 and not _near_any(p, holes, near):
				continue
			var top: float = SKY
			for _l: int in LAYERS:
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, top, p.y), Vector3(p.x, -1.0, p.y), Combat.MASK_WALLS))
				if hit.is_empty():
					break
				var at: Vector3 = hit["position"] as Vector3
				if (hit["normal"] as Vector3).y >= STAND_NORMAL:
					var up: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.05, 0), at + Vector3(0, HEADROOM, 0), Combat.MASK_WALLS))
					fit.transform = Transform3D(Basis.IDENTITY, at + Vector3(0.0, STAND_LIFT + cap.height * 0.5, 0.0))
					if up.is_empty() and (not stand or space.intersect_shape(fit, 1).is_empty()):
						eyes.append(at + Vector3(0.0, EYE, 0.0))
				top = at.y - 0.1
				if top < 0.0:
					break
	var lines: PackedStringArray = PackedStringArray()
	for t: Array in targets:
		var tp: Vector3 = t[1] as Vector3
		for e: Vector3 in eyes:
			if Vector2(e.x - tp.x, e.z - tp.z).length() < LONG:
				continue
			for h: float in [0.9, 1.6]:
				if space.intersect_ray(PhysicsRayQueryParameters3D.create(e, tp + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
					lines.append(("%s|%.1f,%.1f,%.1f" if offset != 0.0 else "%s|%.0f,%.1f,%.0f") % [t[0], e.x, e.y, e.z])
					break
	lines.sort()
	var f: FileAccess = FileAccess.open(out_path, FileAccess.WRITE)
	f.store_string("\n".join(lines) + "\n")
	f.close()
	print("INFO %d eye points, %d targets, %d long lines -> %s" % [eyes.size(), targets.size(), lines.size(), out_path])
	print("TEST PASS")
	get_tree().quit(0)


## Plan centers along every recorded hole and broken window (each opening's ends and middle).
static func _hole_centers() -> PackedVector2Array:
	var out: PackedVector2Array = PackedVector2Array()
	for f: String in DirAccess.get_files_at(PROUD_DIR):
		if not f.ends_with(".json"):
			continue
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PROUD_DIR + f)) as Dictionary
		for o: Array in data.get("openings", []) as Array:
			if o[0] == "glass":
				continue
			for a: float in [float(o[4]), (float(o[4]) + float(o[5])) * 0.5, float(o[5])]:
				out.append(Vector2(a, float(o[2])) if o[1] == "x" else Vector2(float(o[2]), a))
	return out


static func _near_any(p: Vector2, pts: PackedVector2Array, r: float) -> bool:
	for q: Vector2 in pts:
		if p.distance_to(q) <= r:
			return true
	return false
