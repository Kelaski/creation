extends Node
## Edge blockers (docs/decisions/2026-12-07-medium-large-cities.md): on the medium and large arenas
## nobody runs unobstructed laps along the fence, on the ground or wall-running on it. Round the
## fence every STEP_DEG:
## - the ground lane is blocked where a standing player fits nowhere across the LANE next to the
##   fence (a body-sized sphere at two heights, every LANE_STEP inward, always touches collision);
## - the fence wall-run is blocked where the strip a wall-runner's body moves through, right at the
##   fence face, is filled at every height in RUN_HEIGHTS (up to 7 m: a run started from the
##   ground, a rocket jump or a two-storey roof).
## A blocker is an angle where both hold. No stretch of fence between two blockers is longer than
## MAX_FREE_ARC, and each blocker leaves a way round its inner end (free ground within
## AROUND_REACH of the fence at the same angle): never a dead end.
## The large arena joins ARENAS when its building pass lands.
##   tests/tools/run_headless.sh edge_blockers_check

const ARENAS: Array[Array] = [["res://maps/arena_medium_01.tscn", "medium", 52.0]]
const STEP_DEG: float = 0.25
const LANE: float = 3.0
const LANE_STEP: float = 0.25
const BODY_RADIUS: float = 0.334  ## the player capsule
const BODY_HEIGHTS: Array[float] = [0.45, 1.2]
const RUN_HEIGHTS: Array[float] = [1.0, 3.0, 5.0, 7.0]
const RUN_INSET: float = 0.4  ## a wall-runner's center off the fence face
const MAX_FREE_ARC: float = 52.0
const AROUND_REACH: float = 12.0
const MASK: int = 1 | 2 | 16  ## Motor.L_FLOOR | L_WALL | L_SOLID

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok:
		_failed += 1
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])


func _ready() -> void:
	for a: Array in ARENAS:
		await _check_arena(String(a[0]), String(a[1]), float(a[2]))
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check_arena(path: String, size_name: String, radius: float) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 6:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var steps: int = int(round(360.0 / STEP_DEG))
	var blocked: Array[bool] = []
	for i: int in steps:
		var out: Vector3 = _out(float(i) * STEP_DEG)
		blocked.append(_ground_blocked(space, out, radius) and _run_blocked(space, out, radius))
	# Blockers: runs of blocked angles, wrapping at 360.
	var blockers: Array[Vector2i] = []  # (first step, last step)
	var start: int = -1
	for i: int in steps:
		if blocked[i] and start < 0:
			start = i
		if start >= 0 and (not blocked[i] or i == steps - 1):
			blockers.append(Vector2i(start, i if blocked[i] else i - 1))
			start = -1
	if blockers.size() > 1 and blockers[0].x == 0 and blockers[-1].y == steps - 1:
		blockers[0] = Vector2i(blockers[-1].x - steps, blockers[0].y)
		blockers.remove_at(blockers.size() - 1)
	_check(blockers.size() >= 2, "%s: the fence has edge blockers (%d)" % [size_name, blockers.size()])
	var arc_per_step: float = TAU * radius / float(steps)
	for k: int in blockers.size():
		var here: Vector2i = blockers[k]
		var next: Vector2i = blockers[(k + 1) % blockers.size()]
		var gap_steps: int = posmod(next.x - here.y, steps)
		var arc: float = float(gap_steps) * arc_per_step
		var at: float = float(here.x + here.y) * 0.5 * STEP_DEG
		_check(arc <= MAX_FREE_ARC, "%s: from the blocker at %.0f deg the fence runs free for %.1f m (<= %.0f)" % [size_name, at, arc, MAX_FREE_ARC])
		_check(_way_around(space, _out(at), radius), "%s: the blocker at %.0f deg has a way round its inner end within %.0f m of the fence" % [size_name, at, AROUND_REACH])
	arena.queue_free()
	await get_tree().physics_frame


func _out(deg: float) -> Vector3:
	var a: float = deg_to_rad(deg)
	return Vector3(cos(a), 0.0, sin(a))


func _touches(space: PhysicsDirectSpaceState3D, at: Vector3, r: float) -> bool:
	var s: SphereShape3D = SphereShape3D.new()
	s.radius = r
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = s
	q.transform = Transform3D(Basis.IDENTITY, at)
	q.collision_mask = MASK
	return not space.intersect_shape(q, 1).is_empty()


## True when a standing player fits at `at` (both body spheres free).
func _stands(space: PhysicsDirectSpaceState3D, at: Vector3) -> bool:
	for h: float in BODY_HEIGHTS:
		if _touches(space, at + Vector3(0.0, h, 0.0), BODY_RADIUS):
			return false
	return true


func _ground_blocked(space: PhysicsDirectSpaceState3D, out: Vector3, radius: float) -> bool:
	var d: float = BODY_RADIUS + 0.02
	while d <= LANE:
		if _stands(space, out * (radius - d)):
			return false
		d += LANE_STEP
	return true


func _run_blocked(space: PhysicsDirectSpaceState3D, out: Vector3, radius: float) -> bool:
	for h: float in RUN_HEIGHTS:
		if not _touches(space, out * (radius - RUN_INSET) + Vector3(0.0, h, 0.0), 0.2):
			return false
	return true


func _way_around(space: PhysicsDirectSpaceState3D, out: Vector3, radius: float) -> bool:
	var d: float = LANE
	while d <= AROUND_REACH:
		if _stands(space, out * (radius - d)):
			return true
		d += LANE_STEP
	return false
