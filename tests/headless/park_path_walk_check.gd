extends MoveTestBase
## The park paths (Park/Paths: PathEW and PathNS, CSG slabs 1.5 cm proud of the lawn, ruling R17)
## never catch a player. In every arena with a park, for each path and each of the four
## directions: sprinting (forward) and walking (strafing, the non-sprint pace) onto it from the
## lawn, across it and off it (perpendicular runs on both sides of the crossing), and along it in
## from the lawn's edge towards the crossing (the fountain fills the crossing itself). No tick may
## lose more than DROP of horizontal speed while nothing but floor is touched, and the player never
## stops before the run's end. (Today Lawn and Paths have no collision of their own, so the lips
## are visual and the player walks the flat Floor; this guards against collision being added.)
##   godot --headless --path . res://tests/headless/park_path_walk_check.tscn

const ARENAS: PackedStringArray = ["res://maps/arena_small_01.tscn", "res://maps/arena_medium_01.tscn", "res://maps/arena_large_01.tscn"]
const DROP: float = 1.0
const RUN_UP: float = 3.0  ## meters of lawn before the path edge (perpendicular runs)
const RUN_OUT: float = 3.0  ## meters of lawn past the far edge
const ARM: float = 4.0  ## perpendicular runs cross a path this far either side of the park center
const ALONG_STOP: float = 4.5  ## along runs end this far from the center (the fountain)
const STOPPED: float = 0.5
const STOP_TICKS: int = 10
const MAX_TICKS: int = 60 * 8


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	for path: String in ARENAS:
		var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
		add_child(arena)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var name_: String = path.get_file().get_basename()
		var paths: Node = arena.get_node_or_null(^"Park/Paths")
		if paths == null:
			print("INFO %s: no Park/Paths" % name_)
			arena.queue_free()
			continue
		var park: Node3D = arena.get_node(^"Park") as Node3D
		for c: Node in paths.get_children():
			var box: CSGBox3D = c as CSGBox3D
			if box == null:
				continue
			# The path's long axis and half extents in the park's frame.
			var along_x: bool = box.size.x > box.size.z
			var axis: Vector3 = Vector3.RIGHT if along_x else Vector3.BACK
			var across: Vector3 = Vector3.BACK if along_x else Vector3.RIGHT
			var half_w: float = (box.size.z if along_x else box.size.x) * 0.5
			var half_l: float = (box.size.x if along_x else box.size.z) * 0.5
			var mid: Vector3 = box.position
			for sprint: bool in [true, false]:
				var pace: String = "sprinting" if sprint else "walking"
				for side: float in [1.0, -1.0]:
					for dir: float in [1.0, -1.0]:
						# Across, on one arm of the crossing: from RUN_UP before one edge to RUN_OUT past the other.
						var a0: Vector3 = mid + axis * (ARM * side) - across * dir * (half_w + RUN_UP)
						var r: String = await _run(park, a0, across * dir, 2.0 * half_w + RUN_UP + RUN_OUT, sprint)
						_check(r.is_empty(), "%s %s: %s across it (%s arm, %s) %s" % [name_, box.name, pace, "+" if side > 0.0 else "-", _dir_name(park, across * dir), r if not r.is_empty() else "keeps its speed"])
					# Along, in towards the crossing: the run-up starts at the lawn's (and path's) end, so
					# the street's curb behind it is not in the run.
					var b0: Vector3 = mid + axis * (side * (half_l - 0.3 - RUN_UP))
					var rr: String = await _run(park, b0, -axis * side, half_l - 0.3 - RUN_UP - ALONG_STOP, sprint)
					_check(rr.is_empty(), "%s %s: %s along it from the lawn edge (%s) %s" % [name_, box.name, pace, _dir_name(park, -axis * side), rr if not rr.is_empty() else "keeps its speed"])
		arena.queue_free()
		await get_tree().physics_frame
	_finish()


## A run from `from` (park frame, on the ground) along `dir` for `dist` meters, already at speed
## (a run-up of RUN_UP first, off to the side); "" when no tick lost more than DROP with only floor
## touched and the player never stopped, else what happened.
func _run(park: Node3D, from: Vector3, dir: Vector3, dist: float, sprint: bool) -> String:
	var wd: Vector3 = (park.global_basis * dir).normalized()
	var start: Vector3 = park.to_global(from)
	# Up to speed before the start line: begin RUN_UP behind it.
	await _place(start - wd * RUN_UP + Vector3(0, 0.1, 0))
	var yaw: float = atan2(-wd.x, -wd.z) if sprint else atan2(-wd.z, wd.x)
	var move: Vector2 = Vector2(0, -1) if sprint else Vector2(1, 0)
	var prev: float = 0.0
	var slow: int = 0
	var t0: int = -1
	for t: int in MAX_TICKS:
		_set_input(move, yaw)
		await _step()
		var gone: float = (_p.global_position - start).dot(wd)
		var s: float = _hspeed()
		if gone >= 0.0 and t0 < 0:
			t0 = t
		if t0 >= 0:
			if s < prev - DROP and _floor_only():
				return "(lost %.2f m/s in one tick at %s)" % [prev - s, _p.global_position]
			slow = slow + 1 if s < STOPPED else 0
			if slow > STOP_TICKS:
				return "(stopped at %s%s)" % [_p.global_position, ", against a wall" if not _floor_only() else ""]
			if gone >= dist:
				return ""
		prev = s
	return "(never got %.1f m along)" % dist


## Nothing but floor touched this tick (a wall or prop stop is not the path's doing).
func _floor_only() -> bool:
	for k: int in _p.get_slide_collision_count():
		if absf(_p.get_slide_collision(k).get_normal().y) < 0.7:
			return false
	return true


func _dir_name(park: Node3D, d: Vector3) -> String:
	var w: Vector3 = park.global_basis * d
	if absf(w.x) > absf(w.z):
		return "+x" if w.x > 0.0 else "-x"
	return "+z" if w.z > 0.0 else "-z"
