class_name Robot
extends CharacterBody3D
## A Scrapyard robot as the server runs it (docs/decisions/2026-12-07-scrapyard-mode.md): it follows
## the quickest route (ScrapyardNav) to its target, up stairs or up a wall, whichever is shorter. On
## a wall it keeps to the line found for that climb (ScrapyardClimbs), so it always gets over; off an
## edge it falls, steering at a player below. Where the route ends short of the target (a spot off
## the mesh), it heads straight on and climbs what is in the way. Plain server-moved node, outside
## netfox rollback; players' games show RobotView puppets fed by snapshots.

enum Move { WALK, CLIMB, FALL }
## What else it is up to; players see each one in its pose.
enum Act { NONE, SNEAK, REV, SPRINT, SIDESTEP }

## A snapshot's state byte is its Move, with its Act this many bits up.
const ACT_SHIFT: int = 2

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
## This far (m) below an edge, a falling robot may steer back in under it.
const EDGE_CLEAR: float = 1.0
## Its target this far (m) lower than when it began a climb has come down: it lets go.
const CAME_DOWN: float = 2.0
## Off its route it climbs a wall to at most this far (m) above its target: over a car or a fence.
const CLIMB_PAST: float = 2.5
## Falling for this long (s) and this far (m) below the nearest route: out of the world.
const LOST_S: float = 0.5
const LOST_BELOW: float = 4.0
## Climbing under an overhang gives up for this long (s) and side-steps.
const CLIMB_BLOCK_S: float = 1.5
## No horizontal progress this far (m) in STUCK_S: ask for a new route and side-step a moment.
const STUCK_S: float = 1.5
const STUCK_MOVE: float = 0.4
## Wedged in the air, it is put back on the routes if they pass this near (m).
const UNWEDGE: float = 2.5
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
## Its numbers for climbing and the rest (the match's).
var tactics: RobotTactics = RobotTactics.new()
## Which player it chases (the match moves it on).
var chase: RobotChase = RobotChase.new()
## It may sidestep shots (the match lets tricky kinds, from ScrapyardWaves.tricks_from on).
var tricks: bool = false
## How it sneaks up on them (only where the match says so).
var flank: RobotFlank = RobotFlank.new()
## How it jumps aside when shot (with tricks).
var dodge: RobotDodge = RobotDodge.new()
## Its place round its player (a bearing, radians: RobotRing), NAN when it isn't near them.
var ring: float = NAN
var move_state: Move = Move.FALL
## Added to the climb speed while others climb the same wall (the pile; the swarm sets it).
var climb_bonus: float = 0.0
## How its parts are turned now (RobotPose): the hit shapes' pose, and what players' games show.
var pose: Vector4 = Vector4.ZERO

var _nav: ScrapyardNav
var _path: PackedVector3Array = PackedVector3Array()
var _path_climbs: Dictionary[int, ScrapyardClimbs.Climb] = {}  ## route point -> the climb from it
var _climb_on: ScrapyardClimbs.Climb  ## the climb it is following now
static var rescued: int = 0  ## robots put back after falling out of the world, ever (checks)
var _routed: bool = false  ## it has had a route
var _fall_t: float = 0.0  ## how long it has been falling (s)
var _climb_aim_y: float = 0.0  ## how high its target was when the climb began
var _let_go_y: float = INF  ## how high it was when it last stood or held on
var _climb_i: int = 0  ## the point of its line it makes for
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
	flank.step(delta, self)
	dodge.step(delta)
	if _climb_on != null:
		_follow_climb(delta)
		_keep_in()
		rotation.y = facing()
		return
	_climb_block_t = maxf(_climb_block_t - delta, 0.0)
	_side_t = maxf(_side_t - delta, 0.0)
	if (_repath_t <= 0.0 or _aim().distance_to(_path_target) > REPATH_MOVE) and move_state != Move.FALL \
			and (_nav == null or _nav.take_turn()):
		_repath()
	if move_state == Move.CLIMB:
		_climb(delta)
	else:
		_walk(delta)
	_keep_in()
	_watch_fall(delta)
	_watch_stuck(delta)
	rotation.y = facing()


## Server, each step, moved or not: its stride and climbing pose go on from how it moved.
func advance_pose(delta: float) -> void:
	var at: Vector3 = global_position
	var flat: float = 0.0 if _posed_at == Vector3.INF else Vector2(at.x - _posed_at.x, at.z - _posed_at.z).length()
	_posed_at = at
	pose = RobotPose.step(pose, delta, flat, move_state == Move.CLIMB, act(), dodge.side(rotation.y))


## What it is up to now.
func act() -> Act:
	return Act.SIDESTEP if dodge.active() else flank.act


## Its Move and Act in one byte, for the snapshots.
func state_byte() -> int:
	return move_state | act() << ACT_SHIFT


func nav() -> ScrapyardNav:
	return _nav


## It is following a climb or a drop.
func on_climb() -> bool:
	return _climb_on != null


## Where it is heading now: the spot it sneaks to, its place round its player, or them.
func _aim() -> Vector3:
	if not flank.sneaking() and not is_nan(ring):
		return RobotRing.point(self)
	return flank.aim(self)


## Facing (yaw, radians) for the views: along the wall while climbing, else along the walk.
func facing() -> float:
	var f: Vector3 = -_wall_n if move_state == Move.CLIMB else Vector3(velocity.x, 0.0, velocity.z)
	if act() == Act.REV or act() == Act.SIDESTEP or (not is_nan(ring) and move_state == Move.WALK and _by_target()):
		f = Vector3(target.x - global_position.x, 0.0, target.z - global_position.z)
	if f.length_squared() < 0.01:
		return rotation.y
	return atan2(-f.x, -f.z)


## It has asked for its first way and not got it yet.
func _waits_for_route() -> bool:
	return not _routed and _nav != null and _nav.is_ready()


## Its player is about in reach.
func _by_target() -> bool:
	return Vector2(target.x - global_position.x, target.z - global_position.z).length() < kind.reach * 1.2


func _walk(delta: float) -> void:
	var dir: Vector3 = _walk_dir()
	if dodge.active():
		dir = dodge.dir
	elif _side_t > 0.0:
		dir = (dir + _side_dir * 1.5).normalized()
	var speed: float = tactics.dodge_speed if dodge.active() else flank.pace(self)
	var v: Vector3 = dir * speed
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
	if on_floor and dir != Vector3.ZERO and moved < speed * delta / 3.0:
		_blocked_steps += 1
	else:
		_blocked_steps = 0
	move_state = Move.WALK if is_on_floor() else Move.FALL
	if move_state == Move.WALK:
		_let_go_y = global_position.y
	# On a route, walls are walked around; past its end (heading straight on), they are climbed,
	# unless its player is in reach as it is.
	if dodge.active() or _start_climb() or _climb_block_t > 0.0 or dir == Vector3.ZERO or _path_i < _path.size() \
			or (_by_target() and absf(target.y - global_position.y) < 1.0) or _waits_for_route():
		return
	for i: int in get_slide_collision_count():
		if _is_door(i):
			continue
		var n: Vector3 = get_slide_collision(i).get_normal()
		if _climbable(n) and Vector3(n.x, 0.0, n.z).normalized().dot(dir) < CLIMB_DOT:
			_wall_n = Vector3(n.x, 0.0, n.z).normalized()
			move_state = Move.CLIMB
			return


## At the point of its route where a climb starts: it goes on along the climb's line.
func _start_climb() -> bool:
	if move_state != Move.WALK or not _path_climbs.has(_path_i) or not _passed(_path[_path_i]):
		return false
	_climb_on = _path_climbs[_path_i]
	_climb_i = 0
	_path_i += 1
	_wall_n = _climb_on.wall
	_climb_aim_y = _aim().y
	return true


## One step along the climb's line: up walls at its climbing speed, over tops at a run. The line was
## tried against the map when it was found, so nothing stops it. At its end (over the top, or past
## an edge) it lets go; so it does when its target has come down meanwhile.
func _follow_climb(delta: float) -> void:
	var left: float = delta
	var before: Vector3 = global_position
	while left > 0.0 and _climb_i < _climb_on.line.size():
		var to: Vector3 = _climb_on.line[_climb_i]
		var way: Vector3 = to - global_position
		var up: bool = way.y > 0.01
		var pace: float = (kind.climb_speed + climb_bonus) if up else maxf(flank.pace(self), 1.0)
		move_state = Move.CLIMB if up or (move_state == Move.CLIMB and _climb_i < _climb_on.line.size() - 1) else Move.WALK
		var took: float = way.length() / pace
		if took > left:
			global_position += way.normalized() * pace * left
			left = 0.0
		else:
			global_position = to
			left -= took
			_climb_i += 1
	velocity = (global_position - before) / delta
	if _climb_i >= _climb_on.line.size() or (_climb_on.rise >= 1.0 and _aim().y < _climb_aim_y - CAME_DOWN and _aim().y < minf(_climb_on.foot.y + 1.0, _climb_on.top.y - 1.0)):
		_climb_on = null
		move_state = Move.FALL
		_let_go_y = global_position.y
		velocity.y = minf(velocity.y, 0.0)


func _climb(_delta: float) -> void:
	velocity = -_wall_n * 1.0 + Vector3.UP * (kind.climb_speed + climb_bonus)
	move_and_slide()
	if is_on_ceiling() or global_position.y > _aim().y + CLIMB_PAST:
		# An overhang, or a wall that goes on far above its target: let go, step aside and try elsewhere.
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
	while _path_i < _path.size() and _passed(_path[_path_i]) and not _path_climbs.has(_path_i):
		_path_i += 1
	var goal: Vector3 = _aim() if _path_i >= _path.size() or _pouncing() else _path[_path_i]
	var d: Vector3 = goal - at
	d.y = 0.0
	return d.normalized() if d.length() > 0.2 else Vector3.ZERO


## It is at route point `p` (see PASS_XZ, PASS_Y).
func _passed(p: Vector3) -> bool:
	return Vector2(p.x - global_position.x, p.z - global_position.z).length() < PASS_XZ and absf(p.y - global_position.y) < PASS_Y


## Falling with its target well below, near enough to land on and with no roof or wall between: it
## steers at them, once it is clear of the edge it went over.
func _pouncing() -> bool:
	var down: float = global_position.y - target.y
	if move_state != Move.FALL or down < tactics.pounce_drop or _path_i >= _path.size() or act() == Act.SNEAK \
			or global_position.y > _let_go_y - EDGE_CLEAR:
		return false
	var flat: float = Vector2(target.x - global_position.x, target.z - global_position.z).length()
	if flat > kind.speed * sqrt(2.0 * down / GRAVITY) + kind.reach:
		return false
	var sight: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(
			global_position + Vector3.UP * 0.3, target + Vector3.UP * 0.8, WORLD_MASK)
	return get_world_3d().direct_space_state.intersect_ray(sight).is_empty()


func _repath() -> void:
	_repath_t = REPATH_S
	_path_target = _aim()
	_path_i = 0
	_path_short = false
	_path_climbs = {}
	if _nav == null or not _nav.is_ready() or move_state == Move.CLIMB:
		_path = PackedVector3Array()
		return
	_routed = true
	var route: ScrapyardNav.Route = _nav.route(global_position, _path_target, id, tactics.wall_detour)
	_path = route.points
	_path_climbs = route.climbs
	var end: Vector3 = _path[_path.size() - 1] if not _path.is_empty() else global_position
	_path_short = end.distance_to(_path_target) > REPATH_MOVE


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


## Inside the arena's border: its collision ring is for shots, and the motor holds players in by the
## circle itself, so this does it for robots.
func _keep_in() -> void:
	var border: ArenaBorder = ArenaBorder.for_world(get_world_3d())
	if border == null:
		return
	var mid: Vector3 = border.global_position
	var out: Vector2 = Vector2(global_position.x - mid.x, global_position.z - mid.z)
	var most: float = border.radius - minf(kind.radius, BODY_RADIUS) - safe_margin
	if out.length() <= most:
		return
	var n: Vector2 = out.normalized()
	global_position = Vector3(mid.x + n.x * most, global_position.y, mid.z + n.y * most)
	var outward: float = maxf(velocity.x * n.x + velocity.z * n.y, 0.0)
	velocity -= Vector3(n.x, 0.0, n.y) * outward


## Falling on and on, far under the nearest route: it got out of the world. It goes back there.
## Nothing on a map should lead to it, so it is counted, for the checks.
func _watch_fall(delta: float) -> void:
	_fall_t = _fall_t + delta if move_state == Move.FALL else 0.0
	if _fall_t < LOST_S or _nav == null or not _nav.is_ready():
		return
	var spot: Vector3 = _nav.closest(global_position)
	if global_position.y > spot.y - LOST_BELOW:
		return
	rescued += 1
	push_warning("Robot: %s fell out of the world at %s; back to %s" % [kind.id, global_position, spot])
	global_position = spot + Vector3.UP * 0.1
	velocity = Vector3.ZERO
	_fall_t = 0.0
	_repath_t = 0.0


func _watch_stuck(delta: float) -> void:
	if move_state == Move.CLIMB:
		_stuck_t = 0.0
		_stuck_from = global_position
		return
	_stuck_t += delta
	if _stuck_t < STUCK_S:
		return
	var moved: float = global_position.distance_to(_stuck_from)
	if move_state == Move.FALL and moved < STUCK_MOVE and _nav != null and _nav.is_ready():
		# Wedged off the ground (or hopping on the spot): back onto the routes next to it.
		var spot: Vector3 = _nav.closest(global_position)
		if spot.distance_to(global_position) < UNWEDGE:
			global_position = spot + Vector3.UP * 0.1
			velocity = Vector3.ZERO
			_repath_t = 0.0
			_stuck_t = 0.0
			_stuck_from = global_position
			return
	if moved < STUCK_MOVE and act() != Act.REV and _walk_dir() != Vector3.ZERO:
		# Wedged against a wall (a corner, a parapet met at a slant): climb it.
		for i: int in get_slide_collision_count():
			if _is_door(i):
				continue
			var n: Vector3 = get_slide_collision(i).get_normal()
			if _climbable(n) and _climb_block_t <= 0.0 and not _waits_for_route():
				_wall_n = Vector3(n.x, 0.0, n.z).normalized()
				move_state = Move.CLIMB
				_stuck_t = 0.0
				return
		_repath_t = 0.0
		_side_t = 0.6
		_side_dir = Vector3.UP.cross(_walk_dir()) * (1.0 if randf() < 0.5 else -1.0)
	_stuck_t = 0.0
	_stuck_from = global_position
