extends MoveTestBase
## The arena's edge never catches a player running along it. The ring is 96 flat facets; at each
## seam two faces meet at a shallow inside corner, and pushing even slightly into the wall used to
## stop you dead there (both faces blocked the move, leaving only the vertical crease). Each arena,
## both directions: sprint round hugging the ring, steering a little into it; no tick may lose more
## than DROP while the ring is all you touch. (Buildings set into the edge stop you, as any wall.)
##   godot --headless --path . res://tests/headless/border_smooth_check.tscn

const ARENAS: PackedStringArray = ["res://maps/arena_small_01.tscn", "res://maps/arena_medium_01.tscn", "res://maps/arena_large_01.tscn"]
const INTO_WALL: float = 0.15  ## steering into the ring (about 8.5 degrees), as a player holding W along it
const DROP: float = 1.0
const MAX_TICKS: int = 60 * 12
const STARTS: int = 8  ## runs per direction, from evenly spaced points (the other direction's sit halfway between)
const RUN_ANGLE: float = TAU / 24.0  ## each run covers this much of the ring (or less: a building set into the edge ends it)
const NEAR_OTHER_TICKS: int = 10  ## a stop this close (in ticks) before touching a building or prop is that corner's


func _ready() -> void:
	get_tree().create_timer(175.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	for path: String in ARENAS:
		var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
		add_child(arena)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var border: ArenaBorder = arena.find_children("*", "ArenaBorder", true, false)[0] as ArenaBorder
		for dir: float in [1.0, -1.0]:
			var caught: int = 0
			var covered: float = 0.0
			var first: String = ""
			for k: int in STARTS:
				var r: Array = await _run(border, TAU * (float(k) + (0.0 if dir > 0.0 else 0.5)) / float(STARTS), dir)
				caught += int(r[0])
				covered += float(r[1])
				if first.is_empty():
					first = String(r[2])
			_check(caught == 0, "%s, %s: running along the ring from %d starts (%.0f m of it), caught by it %d times%s" % [path.get_file().get_basename(), "anticlockwise" if dir > 0.0 else "clockwise", STARTS, covered, caught, first])
		arena.queue_free()
		await get_tree().physics_frame
	_finish()


## One run along the ring from `start` (radians): [catches, metres along the ring, first catch].
func _run(border: ArenaBorder, start: float, dir: float) -> Array:
	var c: Vector3 = border.global_position
	await _place(c + Vector3(cos(start), 0.0, sin(start)) * (border.radius - 0.5) + Vector3(0, 0.2, 0))
	var swept: float = 0.0
	var prev: float = 0.0
	var catches: int = 0
	var slow: int = 0
	var first: String = ""
	var pending: String = ""  ## a stop against the ring alone, counted unless something else is met just after
	var pending_t: int = 0
	for t: int in MAX_TICKS:
		var pos: Vector3 = _p.global_position - c
		var a: float = atan2(pos.z, pos.x)
		var want: Vector3 = (Vector3(-sin(a), 0.0, cos(a)) * dir + Vector3(cos(a), 0.0, sin(a)) * INTO_WALL).normalized()
		_set_input(Vector2(0, -1), atan2(-want.x, -want.z))
		await _step()
		var np: Vector3 = _p.global_position - c
		swept += absf(wrapf(atan2(np.z, np.x) - a, -PI, PI))
		var s: float = _hspeed()
		if _touches_other(border):
			pending = ""  # a building or prop set against the ring: a real corner, as any wall
		if not pending.is_empty() and t - pending_t > NEAR_OTHER_TICKS:
			catches += 1
			first = pending if first.is_empty() else first
			pending = ""
		if t > 30 and s < prev - DROP and _only_ring(border) and pending.is_empty():
			pending = " (first at %.1f deg: %.1f -> %.1f m/s)" % [rad_to_deg(atan2(np.z, np.x)), prev, s]
			pending_t = t
		prev = s
		slow = slow + 1 if s < 0.5 else 0
		if swept >= RUN_ANGLE or slow > 60:
			break  # round, or stopped by a building set into the edge (a wall, as any other)
	if not pending.is_empty():
		catches += 1
		first = pending if first.is_empty() else first
	return [catches, swept * border.radius, first]


## This tick's move touched a wall other than the ring (a building, a prop).
func _touches_other(border: ArenaBorder) -> bool:
	for k: int in _p.get_slide_collision_count():
		var col: KinematicCollision3D = _p.get_slide_collision(k)
		if absf(col.get_normal().y) < 0.7 and col.get_collider() != border.body():
			return true
	return false


## This tick's move touched walls, and every one was the ring.
func _only_ring(border: ArenaBorder) -> bool:
	var any: bool = false
	for k: int in _p.get_slide_collision_count():
		var col: KinematicCollision3D = _p.get_slide_collision(k)
		if absf(col.get_normal().y) >= 0.7:
			continue  # the floor
		if col.get_collider() != border.body():
			return false
		any = true
	return any
