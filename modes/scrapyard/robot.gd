class_name Robot
extends CharacterBody3D
## A Scrapyard robot as the server runs it (docs/decisions/2026-12-07-scrapyard-mode.md): it walks
## the baked routes (ScrapyardNav) to its target, heads straight on where the route ends short,
## climbs any wall in its way and falls when there is nothing under it. Plain server-moved node,
## outside netfox rollback; players' games show RobotView puppets fed by snapshots.
## Doors (layer 8) are ignored: robots walk through door leaves in this first pass.

enum Move { WALK, CLIMB, FALL }

## Robots stand on and are stopped by the world's floors, walls and ground; never doors, players,
## the sky barrier or the border ring (robots stay inside it: their targets are).
const WORLD_MASK: int = ScrapyardNav.WORLD_MASK
const GRAVITY: float = 20.0
## Every robot moves as a capsule this thin (m), under the routes' clearance (ScrapyardNav
## agent_radius): a body as wide as the route's clearance catches on every stair-turn corner.
## Hits use the kind's own size (RobotKind.radius).
const BODY_RADIUS: float = 0.3
## The route is asked for again this often (s), and at once when the target moves this far (m).
const REPATH_S: float = 0.5
const REPATH_MOVE: float = 1.5
## A route point counts as passed within this horizontal distance (m) and height difference (m:
## the baked mesh floats a little over the floor).
const PASS_XZ: float = 0.3
const PASS_Y: float = 1.6
## A wall turned this much against the way the robot walks is climbed (dot of its normal with the
## walk direction).
const CLIMB_DOT: float = -0.3
## Past a wall's top, the robot steps on at this speed (m/s) and this much upward kick (m/s).
const TOP_OUT_SPEED: float = 3.0
const TOP_OUT_LIFT: float = 2.0
## Climbing under an overhang gives up for this long (s) and side-steps.
const CLIMB_BLOCK_S: float = 1.5
## No horizontal progress this far (m) in STUCK_S: ask for a new route and side-step a moment.
const STUCK_S: float = 1.5
const STUCK_MOVE: float = 0.4
## Blocked on its feet for this many steps in a row (moving under a third of its speed): hop at
## this speed (m/s), over a stair lip or a curb the capsule catches on.
const HOP_STEPS: int = 8
const HOP_SPEED: float = 5.5

## Server-assigned id, the same on every game.
var id: int = 0
var kind: RobotKind
var hp: float = 0.0
## Where the robot is going (a player, usually). The swarm sets it.
var target: Vector3 = Vector3.ZERO
## Which player it chases (the match moves it on).
var chase: RobotChase = RobotChase.new()
var move_state: Move = Move.FALL
## Added to the climb speed while others climb the same wall (the pile; the swarm sets it).
var climb_bonus: float = 0.0
## How its parts are turned now (RobotPose): the hit shapes' pose, and what players' games show.
var pose: Vector3 = Vector3.ZERO

var _nav: ScrapyardNav
var _path: PackedVector3Array = PackedVector3Array()
var _path_i: int = 0
var _path_short: bool = false  ## the route ends short of the target: go straight on from its end
var _path_target: Vector3 = Vector3.INF
var _repath_t: float = 0.0
var _wall_n: Vector3 = Vector3.ZERO
var _climb_block_t: float = 0.0
## The map's doors, if it has any: a shut leaf the robot walks into opens away from it (server).
var doors: DoorSystem
var _past: Array[Door] = []  ## leaves standing open that it squeezes past
var _side_t: float = 0.0
var _side_dir: Vector3 = Vector3.ZERO
var _stuck_t: float = 0.0
var _stuck_from: Vector3 = Vector3.ZERO
var _blocked_steps: int = 0
var _posed_at: Vector3 = Vector3.INF  ## where it was at the last advance_pose


## A robot of `kind` with a capsule of its size, finding its way on `nav`.
static func create(k: RobotKind, nav: ScrapyardNav) -> Robot:
	var r: Robot = Robot.new()
	r.kind = k
	r.hp = k.max_hp
	r._nav = nav
	r.collision_layer = 0
	r.collision_mask = WORLD_MASK | Door.L_DOOR  # door leaves stop it, until it bumps them open
	r.floor_max_angle = deg_to_rad(50.0)
	r.floor_snap_length = 0.3
	r.safe_margin = 0.02
	var shape: CollisionShape3D = CollisionShape3D.new()
	var capsule: CapsuleShape3D = CapsuleShape3D.new()
	capsule.radius = minf(k.radius, BODY_RADIUS)
	capsule.height = k.height
	shape.shape = capsule
	shape.position.y = k.height * 0.5
	r.add_child(shape)
	return r


## One server step of `delta` seconds.
func tick(delta: float) -> void:
	_repath_t -= delta
	_climb_block_t = maxf(_climb_block_t - delta, 0.0)
	_side_t = maxf(_side_t - delta, 0.0)
	if _repath_t <= 0.0 or target.distance_to(_path_target) > REPATH_MOVE:
		_repath()
	if move_state == Move.CLIMB:
		_climb(delta)
	else:
		_walk(delta)
	_watch_stuck(delta)
	rotation.y = facing()


## Server, each step, moved or not: its stride and climbing pose go on from how it moved.
func advance_pose(delta: float) -> void:
	var at: Vector3 = global_position
	var flat: float = 0.0 if _posed_at == Vector3.INF else Vector2(at.x - _posed_at.x, at.z - _posed_at.z).length()
	_posed_at = at
	pose = RobotPose.step(pose, delta, flat, move_state == Move.CLIMB)


## Facing (yaw, radians) for the views: along the wall while climbing, else along the walk.
func facing() -> float:
	var f: Vector3 = -_wall_n if move_state == Move.CLIMB else Vector3(velocity.x, 0.0, velocity.z)
	if f.length_squared() < 0.01:
		return rotation.y
	return atan2(-f.x, -f.z)


func _walk(delta: float) -> void:
	var dir: Vector3 = _walk_dir()
	if _side_t > 0.0:
		dir = (dir + _side_dir * 1.5).normalized()
	var v: Vector3 = dir * kind.speed
	v.y = velocity.y - GRAVITY * delta if not is_on_floor() else -0.5
	var on_floor: bool = is_on_floor()
	if on_floor and _blocked_steps >= HOP_STEPS:
		v.y = HOP_SPEED
		_blocked_steps = 0
	velocity = v
	_mind_doors()
	var before: Vector3 = global_position
	move_and_slide()
	_bump_doors()
	var moved: float = Vector2(global_position.x - before.x, global_position.z - before.z).length()
	if on_floor and dir != Vector3.ZERO and moved < kind.speed * delta / 3.0:
		_blocked_steps += 1
	else:
		_blocked_steps = 0
	move_state = Move.WALK if is_on_floor() else Move.FALL
	# On a route, walls are walked around; past its end (heading straight on), they are climbed.
	if _climb_block_t > 0.0 or dir == Vector3.ZERO or _path_i < _path.size():
		return
	for i: int in get_slide_collision_count():
		if _is_door(i):
			continue
		var n: Vector3 = get_slide_collision(i).get_normal()
		if _climbable(n) and Vector3(n.x, 0.0, n.z).normalized().dot(dir) < CLIMB_DOT:
			_wall_n = Vector3(n.x, 0.0, n.z).normalized()
			move_state = Move.CLIMB
			return


func _climb(_delta: float) -> void:
	velocity = -_wall_n * 1.0 + Vector3.UP * (kind.climb_speed + climb_bonus)
	move_and_slide()
	if is_on_ceiling():
		# An overhang: let go, step aside and try elsewhere.
		_climb_block_t = CLIMB_BLOCK_S
		_side_away()
		move_state = Move.FALL
		velocity = _wall_n * 1.0
		return
	var touching: bool = false
	for i: int in get_slide_collision_count():
		if _is_door(i):
			continue
		var n: Vector3 = get_slide_collision(i).get_normal()
		if _climbable(n):
			touching = true
			_wall_n = Vector3(n.x, 0.0, n.z).normalized()
	if not touching:
		# Over the top: step on to it.
		move_state = Move.FALL
		velocity = -_wall_n * TOP_OUT_SPEED + Vector3.UP * TOP_OUT_LIFT


## A face too steep to stand on and not a ceiling: a wall, or a roof slope past the floor angle.
func _climbable(n: Vector3) -> bool:
	return n.y < cos(floor_max_angle) and n.y > -0.3 and Vector2(n.x, n.z).length() > 0.3


## The flat direction to walk in this step.
func _walk_dir() -> Vector3:
	var at: Vector3 = global_position
	while _path_i < _path.size():
		var p: Vector3 = _path[_path_i]
		if Vector2(p.x - at.x, p.z - at.z).length() < PASS_XZ and absf(p.y - at.y) < PASS_Y:
			_path_i += 1
		else:
			break
	var goal: Vector3 = target
	if _path_i < _path.size():
		goal = _path[_path_i]
	elif not _path.is_empty() and not _path_short:
		goal = target
	var d: Vector3 = goal - at
	d.y = 0.0
	return d.normalized() if d.length() > 0.2 else Vector3.ZERO


func _repath() -> void:
	_repath_t = REPATH_S
	_path_target = target
	_path_i = 0
	_path_short = false
	if _nav == null or not _nav.is_ready() or move_state == Move.CLIMB:
		_path = PackedVector3Array()
		return
	_path = _nav.path(global_position, target)
	var end: Vector3 = _path[_path.size() - 1] if not _path.is_empty() else global_position
	if end.distance_to(target) <= REPATH_MOVE:
		return
	_path_short = true
	if target.y > end.y + 1.0:
		# Up where no route goes: walk to an open spot under it and climb an outside wall from there
		# (heading straight on from an indoor route end would climb into a ceiling).
		_path = _nav.path(global_position, _nav.climb_spot(target))


func _side_away() -> void:
	_side_t = 0.8
	_side_dir = _wall_n.cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0)


## The wall a climbing robot clings to (its outward normal, flat), else zero.
func wall_normal() -> Vector3:
	return _wall_n if move_state == Move.CLIMB else Vector3.ZERO


## Slide contact i is a door leaf (never climbed).
func _is_door(i: int) -> bool:
	var c: Object = get_slide_collision(i).get_collider()
	return c != null and c.has_meta(&"door")


## Server: a shut door the robot walked into opens away from it (DoorSystem.bump), as a player
## running into one does. Not rollback state on the robot's side: the door's own state is.
func _bump_doors() -> void:
	if doors == null:
		return
	for i: int in get_slide_collision_count():
		if not _is_door(i):
			continue
		var d: Door = get_slide_collision(i).get_collider().get_meta(&"door") as Door
		if not doors.wide_open(d):
			doors.bump(d, global_position)
		elif d not in _past:
			# Routes don't know where a leaf stands: one left open across a corridor would hold
			# every robot that comes along for good.
			_past.append(d)
			add_collision_exception_with(d.body)


## Leaves it squeezed past stop it again once they are no longer wide open.
func _mind_doors() -> void:
	for i: int in range(_past.size() - 1, -1, -1):
		if not doors.wide_open(_past[i]):
			remove_collision_exception_with(_past[i].body)
			_past.remove_at(i)


func _watch_stuck(delta: float) -> void:
	if move_state != Move.WALK:
		_stuck_t = 0.0
		_stuck_from = global_position
		return
	_stuck_t += delta
	if _stuck_t < STUCK_S:
		return
	var moved: float = Vector2(global_position.x - _stuck_from.x, global_position.z - _stuck_from.z).length()
	if moved < STUCK_MOVE and _walk_dir() != Vector3.ZERO:
		# Wedged against a wall (a corner, a parapet met at a slant): climb it.
		for i: int in get_slide_collision_count():
			if _is_door(i):
				continue
			var n: Vector3 = get_slide_collision(i).get_normal()
			if _climbable(n) and _climb_block_t <= 0.0:
				_wall_n = Vector3(n.x, 0.0, n.z).normalized()
				move_state = Move.CLIMB
				_stuck_t = 0.0
				return
		_repath_t = 0.0
		_side_t = 0.6
		_side_dir = Vector3.UP.cross(_walk_dir()) * (1.0 if randf() < 0.5 else -1.0)
	_stuck_t = 0.0
	_stuck_from = global_position
