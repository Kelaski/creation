class_name BotKite
extends RefCounted
## A bot's footwork against robots (docs/decisions/2026-12-12-scrapyard-training.md): while it
## shoots, it steps the way that keeps robots off it; with too many on it, it turns and runs to open
## ground. It goes only by the robots the bot knows of (BotSenses). Host only.

## The eight ways the move keys go, relative to the view: (right, back), as PlayerInput.move.
const KEYS: Array[Vector2] = [Vector2(0, -1), Vector2(1, -1), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1), Vector2(-1, 1), Vector2(-1, 0), Vector2(-1, -1)]
## Robots it lost sight of are still reckoned with this long (s).
const KNOWN_S: float = 1.5
## Any way with the back key is a walk, anything else a run (MoveTuning: 5.0 and 7.4 m/s).
const BACK_PACE: float = 0.68
const RUN_TRIES: int = 10
## A run is thought over again after this long (s).
const RUN_AGAIN_S: float = 2.5

var t: BotRobotTactics = BotRobotTactics.new()
var nav: BotNav
var rng: RandomNumberGenerator = RandomNumberGenerator.new()

var running: bool = false
var nearest: float = INF  ## the nearest robot it knows of (m)
var step: Vector3 = Vector3.ZERO  ## the way to go while fighting
var keys: Vector2 = Vector2.ZERO  ## ...and the move keys for it
var _run_until: float = 0.0


func reset() -> void:
	running = false
	nearest = INF
	step = Vector3.ZERO
	keys = Vector2.ZERO


## A few times a second: where the robots are, and whether to run. Returns the place to run to when
## it starts running or needs a new one (Vector3.INF: none).
func think(me: Player, contacts: Array[BotSenses.Contact], target: BotSenses.Contact, want: float, hp: float, mates: Array[Player], yaw: float, now: float) -> Vector3:
	var at: PackedVector3Array = PackedVector3Array()
	var pos: Vector3 = me.global_position
	nearest = INF
	var close: int = 0
	for c: BotSenses.Contact in contacts:
		var old: float = now - c.last_time
		if not c.is_robot() or old > KNOWN_S:
			continue
		var p: Vector3 = c.last_pos + c.last_vel * minf(old, 0.5)
		at.append(p + c.last_vel * t.robot_lead)
		var d: float = p.distance_to(pos)
		nearest = minf(nearest, d)
		close += int(d < t.crowd_range)
	var bat: bool = me.weapon.weapon_id == "bat"
	var hurt: bool = hp < t.run_hp and nearest < t.crowd_range
	var was: bool = running
	if running:
		running = nearest < t.safe_range
	else:
		running = hurt or (float(close) >= t.crowd_count and not bat)
	_pick_step(pos, me.velocity, at, target, want, mates, yaw)
	if running and (not was or now >= _run_until):
		_run_until = now + RUN_AGAIN_S
		return _run_to(pos, at)
	return Vector3.INF


func _pick_step(pos: Vector3, velocity: Vector3, robots: PackedVector3Array, target: BotSenses.Contact, want: float, mates: Array[Player], yaw: float) -> void:
	var going: Vector3 = Vector3(velocity.x, 0.0, velocity.z).limit_length(7.4) / 7.4
	step = Vector3.ZERO
	keys = Vector2.ZERO
	var best_score: float = -INF
	for k: Vector2 in KEYS:
		var dir: Vector3 = Vector3(k.x, 0.0, k.y).normalized().rotated(Vector3.UP, yaw)
		if nav != null and not nav.walkable(pos + dir * 1.2):
			continue
		var pace: float = BACK_PACE if k.y > 0.0 else 1.0
		var p: Vector3 = pos + dir * t.look_ahead * pace
		var score: float = t.keep_weight * dir.dot(going) + rng.randf() * 0.1
		if nav != null and not nav.walkable(p):
			score -= t.wall_cost
		for r: Vector3 in robots:
			score -= t.danger_weight / maxf(p.distance_squared_to(r), 0.5)
		if target != null:
			score -= t.range_weight * absf(Vector2(p.x - target.last_pos.x, p.z - target.last_pos.z).length() - want) / maxf(want, 1.0)
		var mate: float = INF
		for m: Player in mates:
			mate = minf(mate, m.global_position.distance_to(p))
		if mate < INF:
			score -= t.mate_weight * maxf(0.0, mate - t.mate_far) / 10.0
		if score > best_score:
			best_score = score
			step = dir
			keys = k


## Open ground far from every robot, the way there not through them.
func _run_to(pos: Vector3, robots: PackedVector3Array) -> Vector3:
	if nav == null or not nav.is_ready():
		return Vector3.INF
	var best: Vector3 = Vector3.INF
	var best_score: float = -INF
	for i: int in RUN_TRIES:
		var p: Vector3 = nav.random_mainland_point()
		var route: PackedVector3Array = nav.path(pos, p)
		if route.size() < 2:
			continue
		var first: Vector3 = (route[1] - pos) * Vector3(1, 0, 1)
		var off: float = INF
		var into: float = 0.0
		for r: Vector3 in robots:
			off = minf(off, p.distance_to(r))
			into = maxf(into, first.normalized().dot(((r - pos) * Vector3(1, 0, 1)).normalized()) / maxf(r.distance_to(pos) / 4.0, 1.0))
		var score: float = minf(off, 40.0) - into * 25.0 - maxf(0.0, t.run_min - p.distance_to(pos))
		if score > best_score:
			best_score = score
			best = p
	return best
