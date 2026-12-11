class_name RobotFlank
extends RefCounted
## How one Scrapyard runner sneaks up on its player (docs/decisions/2026-12-07-scrapyard-mode.md,
## "Smarter robots"): slowly, by a way and to a spot the player isn't looking at; then it stands
## still and revs up, which everyone hears; then it sprints in. Once only: after that it chases like
## the rest. Server only; what it is doing (Robot.Act) goes out in the snapshots.

## Where it may come from, in degrees off straight behind the player, best first.
const SPOT_ANGLES: Array[float] = [0.0, 45.0, -45.0, 90.0, -90.0]
## Points on a wide ring it may go round by, in degrees off straight behind.
const VIA_ANGLES: Array[float] = [70.0, -70.0, 110.0, -110.0]
const SPOT_RING: float = 0.8  ## of rev_range: how far from the player the spots are
const VIA_OFF: float = 6.0  ## m off the ring a point to go round by may be
const SPOTS: int = 3  ## the best so many are tried
## A way leading nearer the player than this (of rev_range) costs this much more a meter: not past them.
const CLOSE: float = 0.7
const CLOSE_COST: float = 50.0
const NONE: Vector3 = Vector3.INF

var act: Robot.Act = Robot.Act.NONE
## The way its player looks (flat, unit); zero for unknown. The match sets it.
var look: Vector3 = Vector3.ZERO

var _t: float = 0.0  ## s in this act
var _hurt: bool = false
var _spot: Vector3 = NONE  ## where it means to rev up
var _via: Vector3 = NONE  ## ...going round by here first
var _plan_t: float = 0.0  ## s until it thinks again
var _tries: Array[Array] = []  ## ways still to weigh: [via or NONE, spot]
var _best: Array = []
var _best_cost: float = INF


## It sneaks from now on.
func begin() -> void:
	_to(Robot.Act.SNEAK)


## It was hit: no more sneaking.
func hurt() -> void:
	_hurt = true


## Still out to surprise its player (sneaking or revving up).
func sneaking() -> bool:
	return act == Robot.Act.SNEAK or act == Robot.Act.REV


## Where it is going: the spot it sneaks to, or its player.
func aim(r: Robot) -> Vector3:
	if act != Robot.Act.SNEAK or _spot == NONE:
		return r.target
	return _spot if _via == NONE else _via


## How fast it goes over the ground now (m/s).
func pace(r: Robot) -> float:
	match act:
		Robot.Act.SNEAK:
			return r.tactics.sneak_speed
		Robot.Act.REV:
			return 0.0
		Robot.Act.SPRINT:
			return r.kind.speed * r.tactics.sprint_times
	return r.kind.speed


func step(delta: float, r: Robot) -> void:
	if act == Robot.Act.NONE:
		return
	_t += delta
	match act:
		Robot.Act.SNEAK:
			if r.move_state == Robot.Move.WALK and not r.on_climb() and not r.dodge.active() and _time_to_rev(r):
				_to(Robot.Act.REV)
			else:
				_plan(delta, r)
		Robot.Act.REV:
			if _t >= r.tactics.rev_s:
				_to(Robot.Act.SPRINT)
		Robot.Act.SPRINT:
			if _t >= r.tactics.sprint_s:
				_to(Robot.Act.NONE)


func _to(next: Robot.Act) -> void:
	act = next
	_t = 0.0


func _time_to_rev(r: Robot) -> bool:
	if _hurt or _t >= r.tactics.sneak_max_s:
		return true
	var d: Vector3 = r.target - r.global_position
	var flat: float = Vector2(d.x, d.z).length()
	if flat > r.tactics.rev_range or absf(d.y) > 2.0 or not _clear(r, r.global_position):
		return false
	return flat < r.tactics.caught_range or not _in_look(r, r.global_position)


## The player would see it where it stands now.
func seen(r: Robot) -> bool:
	return _seen_at(r, r.global_position)


func _seen_at(r: Robot, at: Vector3) -> bool:
	return _in_look(r, at) and _clear(r, at)


func _in_look(r: Robot, at: Vector3) -> bool:
	var d: Vector2 = Vector2(at.x - r.target.x, at.z - r.target.z)
	return look != Vector3.ZERO and absf(d.angle_to(Vector2(look.x, look.z))) < deg_to_rad(r.tactics.view_half_deg)


## Nothing of the map stands between the player's eyes and a robot at `at`.
func _clear(r: Robot, at: Vector3) -> bool:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(
			r.target + Vector3.UP * 1.5, at + Vector3.UP * 1.0, Robot.WORLD_MASK)
	return r.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


# --- the way there ------------------------------------------------------------------------------

## Every plan_s it weighs its ways again, one a step, and takes the cheapest: meters walked, with
## those in the player's view costing more, the nearer the more.
func _plan(delta: float, r: Robot) -> void:
	if _via != NONE and _near(r, _via, 2.5):
		_via = NONE
	if r.nav() == null or not r.nav().is_ready():
		return
	_plan_t -= delta
	if _tries.is_empty() and _best.is_empty():
		if _plan_t > 0.0:
			return
		_plan_t = r.tactics.plan_s
		_best_cost = INF
		_list_tries(r)
		if _tries.is_empty():
			_spot = NONE
			_via = NONE
		return
	if not _tries.is_empty():
		if r.nav().take_turn():
			_weigh(r, _tries.pop_front())
		return
	_via = _best[0]
	_spot = _best[1]
	_best = []


static func _near(r: Robot, p: Vector3, by: float) -> bool:
	return Vector2(p.x - r.global_position.x, p.z - r.global_position.z).length() < by and absf(p.y - r.global_position.y) < 2.0


func _list_tries(r: Robot) -> void:
	var back: Vector3 = -look if look != Vector3.ZERO else (r.global_position - r.target) * Vector3(1, 0, 1)
	back = back.normalized()
	var spots: Array[Vector3] = []
	for a: float in SPOT_ANGLES:
		var p: Vector3 = _ground(r, back.rotated(Vector3.UP, deg_to_rad(a)) * r.tactics.rev_range * SPOT_RING)
		if p != NONE and not _in_look(r, p) and _clear(r, p) and spots.size() < SPOTS:
			spots.append(p)
	for p: Vector3 in spots:
		_tries.append([NONE, p])
	if spots.is_empty():
		return
	for a: float in VIA_ANGLES:
		var v: Vector3 = _ground(r, back.rotated(Vector3.UP, deg_to_rad(a)) * r.tactics.round_ring, VIA_OFF)
		if v != NONE:
			_tries.append([v, spots[0]])


## The walkable point by `off` from the player, NONE when there is none within `by` m.
func _ground(r: Robot, off: Vector3, by: float = 2.0) -> Vector3:
	var p: Vector3 = r.nav().closest(r.target + off)
	var d: Vector3 = p - (r.target + off)
	return p if Vector2(d.x, d.z).length() < by and absf(d.y) < 1.5 else NONE


func _weigh(r: Robot, way: Array) -> void:
	var via: Vector3 = way[0]
	var spot: Vector3 = way[1]
	var cost: float = _cost(r, r.global_position, spot if via == NONE else via)
	if via != NONE and cost < _best_cost:
		cost += _cost(r, via, spot)
	if cost < _best_cost:
		_best_cost = cost
		_best = way


func _cost(r: Robot, from: Vector3, to: Vector3) -> float:
	var route: ScrapyardNav.Route = r.nav().route(from, to)
	if route.points.is_empty() or route.points[-1].distance_to(to) > 1.5:
		return INF
	var cost: float = route.cost
	for i: int in route.points.size() - 1:
		var a: Vector3 = route.points[i]
		var b: Vector3 = route.points[i + 1]
		var n: int = maxi(ceili(a.distance_to(b) / 3.0), 1)
		for k: int in n:
			var at: Vector3 = a.lerp(b, (k + 0.5) / n)
			var away: float = at.distance_to(r.target)
			if away < r.tactics.rev_range * CLOSE:
				cost += a.distance_to(b) / n * CLOSE_COST
			elif _seen_at(r, at):
				cost += a.distance_to(b) / n * r.tactics.seen_cost * minf(r.tactics.round_ring / away, 1.0)
	return cost
