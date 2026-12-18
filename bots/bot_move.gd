class_name BotMove
extends RefCounted
## Where a bot's feet go (docs/decisions/2026-12-10-lobby-bots.md): it follows ground routes from
## the navigation mesh when traveling, slides on long straights, gets itself unstuck (a jump, a
## door, a sidestep, then another way), and in a fight strafes, changes direction at uneven
## intervals, jumps now and then and keeps its weapon's range. It only decides; the brain turns
## `wish` and the presses into the tick's input. Host only.

## A route corner counts as reached this close (m, across the ground).
const CORNER_REACH: float = 0.7
## How far ahead on the route the bot looks while traveling (m).
const LOOK_AHEAD: float = 7.0
## Checked every STUCK_EVERY s: moving less than STUCK_DIST m while wanting to move is stuck.
const STUCK_EVERY: float = 0.45
const STUCK_DIST: float = 0.35
## A goal is given up after this many stuck checks in a row.
const STUCK_GIVE_UP: int = 6
## Slides while traveling: at least this fast, with this much straight route ahead (m).
const SLIDE_MIN_SPEED: float = 6.2
const DROP_GAP: float = 3.0
const DROP_HEIGHT: float = 1.0
## Seconds-long tries at one way out of a cut-off place before looking for another.
const ESCAPE_TRIES: int = 3
## ...and seconds off the floor on the way out before giving that way up.
const ESCAPE_AIR_MAX: float = 1.6
## No way out in view: the next place to look from is the best of this many, up to this far off (m).
const LOOK_TRIES: int = 12
const LOOK_STEP_MAX: float = 8.0

var nav: BotNav
var t: BotTactics = BotTactics.new()
var rng: RandomNumberGenerator = RandomNumberGenerator.new()

# --- This tick's decision (the brain reads these)
var wish: Vector3 = Vector3.ZERO  ## world direction to move, length up to 1
var jump: bool = false  ## press jump this tick
var jump_hold: bool = false  ## keep jump held (mantling over what it jumped at)
var slide: bool = false  ## press Crouch / Slide this tick
var interact: bool = false  ## press Interact this tick (a door in the way)
var gave_up: bool = false  ## the goal could not be reached: pick another
var run_ahead: float = 0.0  ## travel: meters of straight route before the next corner

var goal: Vector3 = Vector3.ZERO
var has_goal: bool = false
## The route ends short of a goal that lies lower (the bot is up on a ledge or roof with no way
## down on foot): from the route's end it walks on toward the goal and drops off, as people do.
var drop_off: bool = false
## Cut off from the streets (BotNav.on_mainland): the way out it is taking (INF: none), straight
## over whatever is in the way.
var escape: Vector3 = Vector3.INF
var _escape_next: float = 0.0
var _escape_tries: int = 0
var _escape_floor_at: float = 0.0
var _escape_wander_until: float = 0.0
var _looked: PackedVector3Array = PackedVector3Array()  ## where it has looked for a way out since it was cut off
var route: PackedVector3Array = PackedVector3Array()

var _at: int = 0  ## the route corner being walked to
var _route_time: float = -1.0e9
var _stuck_time: float = 0.0
var _stuck_pos: Vector3 = Vector3.ZERO
var _stuck_count: int = 0
var _side_until: float = 0.0
var _side_dir: Vector3 = Vector3.ZERO
var _hold_until: float = 0.0
var _slide_next: float = 0.0
var _hop_ready: bool = false
var _strafe: float = 1.0
var _strafe_until: float = 0.0
var _strafe_pause_until: float = 0.0


func clear() -> void:
	has_goal = false
	gave_up = false
	route = PackedVector3Array()
	_at = 0
	_stuck_count = 0
	_begin_tick()


## Heads for `to`. A goal that only moved a little keeps the route it has until `refresh` s pass.
func set_goal(from: Vector3, to: Vector3, now: float, refresh: float = 1.5) -> void:
	if has_goal and goal.distance_to(to) < 1.5 and now - _route_time < refresh and not route.is_empty():
		goal = to
		return
	goal = to
	has_goal = true
	gave_up = false
	_route_time = now
	route = nav.path(from, to) if nav != null and nav.is_ready() else PackedVector3Array([from, to])
	_at = 1 if route.size() > 1 else 0
	drop_off = not route.is_empty() and route[route.size() - 1].distance_to(to) > DROP_GAP and to.y < from.y - DROP_HEIGHT


## True within `reach` m of the goal (or of where the route really ends: a goal up on a roof ends
## at the foot of its wall).
func arrived(from: Vector3, reach: float = 1.5) -> bool:
	if not has_goal:
		return true
	if _flat(from, goal) < reach and absf(from.y - goal.y) < 2.0:
		return true
	return not drop_off and not route.is_empty() and _at >= route.size() - 1 and _flat(from, route[route.size() - 1]) < reach


## Meters of route left.
func distance_left(from: Vector3) -> float:
	if route.is_empty() or _at >= route.size():
		return _flat(from, goal) if has_goal else 0.0
	var d: float = from.distance_to(route[_at])
	for i: int in range(_at + 1, route.size()):
		d += route[i - 1].distance_to(route[i])
	return d


## One tick of walking the route. Returns the point to look at (ahead on the route, eye height).
func travel(me: Player, now: float, dt: float, skill: BotSkill) -> Vector3:
	_begin_tick()
	var pos: Vector3 = me.global_position
	if not has_goal or route.is_empty():
		return pos + me.motor.aim_dir() * LOOK_AHEAD + Vector3.UP * 1.4
	while _at < route.size() - 1 and _flat(pos, route[_at]) < CORNER_REACH:
		_at += 1
	if _escaping(me, now):
		var out: Vector3 = Vector3(escape.x - pos.x, 0.0, escape.z - pos.z)
		wish = out.normalized() if out.length() > 0.05 else Vector3.ZERO
		if me.motor.on_floor_now() and _speed(me) < 2.0:
			jump = true  # a rail, a sill: over it
			_hold_until = now + 0.6
		jump_hold = now < _hold_until
		return escape + Vector3.UP * 1.4
	var corner: Vector3 = route[_at]
	if drop_off and _at >= route.size() - 1 and _flat(pos, corner) < CORNER_REACH * 2.0:
		corner = goal  # the end of the ledge: on toward the goal, over the edge
	var dir: Vector3 = Vector3(corner.x - pos.x, 0.0, corner.z - pos.z)
	wish = dir.normalized() if dir.length() > 0.05 else Vector3.ZERO
	_unstick(me, now, dt)
	if now < _side_until:
		wish = _side_dir
	jump_hold = now < _hold_until
	run_ahead = dir.length()
	_travel_slide(me, now, skill, dir.length())
	# The bat is a way to move (each swing is a dash): its speed is kept by never touching the
	# ground for long, hop after hop, as people carry it between fights.
	if me.weapon.weapon_id == "bat" and skill.slides and me.motor.on_floor_now() and not me.motor.sliding \
			and _speed(me) > me.motor.tuning.sprint + 0.3 and run_ahead > 3.0:
		jump = true
	return _look_ahead(pos) + Vector3.UP * 1.4


## One tick of fighting `target_pos` (their feet) from `want_range` m: circle-strafing, with the
## direction changing at uneven intervals, short pauses on lower skill, and hops.
func fight(me: Player, target_pos: Vector3, want_range: float, now: float, dt: float, skill: BotSkill, rush: bool) -> void:
	_begin_tick()
	var pos: Vector3 = me.global_position
	var to: Vector3 = Vector3(target_pos.x - pos.x, 0.0, target_pos.z - pos.z)
	var dist: float = to.length()
	var fwd: Vector3 = to / dist if dist > 0.01 else Vector3.FORWARD
	var right: Vector3 = fwd.cross(Vector3.UP)
	if now >= _strafe_until:
		_strafe = -_strafe if rng.randf() < 0.8 else _strafe
		_strafe_until = now + rng.randf_range(t.strafe_min, maxf(t.strafe_min, t.strafe_max)) * lerpf(1.6, 0.8, skill.evasion)
		if rng.randf() > skill.evasion:
			_strafe_pause_until = now + rng.randf_range(0.2, 0.7)  # stands and shoots for a moment
	var side: float = 0.0 if now < _strafe_pause_until else _strafe
	var along: float = 0.0
	if rush:
		along = 1.0
		side *= t.rush_side
	elif dist > want_range * t.hold_far + 1.0:
		along = 0.8
	elif dist < want_range * t.hold_near:
		along = -0.7
	var bat: bool = rush and me.weapon.weapon_id == "bat"
	if bat and me.weapon.fire_cd > 0.0 and me.weapon.swing_t <= 0.0 and dist < maxf(7.0, t.bat_reset_range + 2.0):
		# Between swings: carry the speed on past them and curve back in, never stand in their face.
		var back_in: float = dist / maxf(_speed(me), me.motor.tuning.sprint) + 0.25  # seconds to reach them again
		if t.bat_reset_range > 3.6 and dist < t.bat_reset_range and me.weapon.fire_cd > back_in:
			along = -1.0  # run out for the run-up
			side = _strafe * 0.4
		elif t.bat_reset_range > 3.6:
			along = 1.0
			side = _strafe * t.rush_side
		else:
			along = -0.2 if dist < 3.5 else 0.3
			side = _strafe
	var w: Vector3 = right * side + fwd * along
	# Never strafe into a wall or off a ledge: try the other way, then just hold the range.
	if side != 0.0 and nav != null and not nav.walkable(pos + right * side * 1.3):
		_strafe = -_strafe
		w = right * -side + fwd * along
		if not nav.walkable(pos + right * -side * 1.3):
			w = fwd * along
	if along < 0.0 and nav != null and not nav.walkable(pos - fwd * 1.3):
		w -= fwd * along  # backed against something: sideways only
	wish = w.normalized() if w.length() > 0.05 else Vector3.ZERO
	if bat and dist < t.bat_pass and _speed(me) > me.motor.tuning.sprint:
		# Fast and on top of them: carry the speed on through and past (turning back here would
		# throw it away), then curve round for the next swing.
		var on: Vector3 = Vector3(me.velocity.x, 0.0, me.velocity.z).normalized()
		if nav == null or nav.walkable(pos + on * 2.5, 1.0):
			wish = (on + right * _strafe * 0.35).normalized()
	if me.motor.on_floor_now() and rng.randf() < skill.fight_jump_rate * dt:
		jump = true
	if bat:
		# A bat only hurts at speed: slide into the approach for the boost, then hop to carry it
		# through the air into the swing (friction would eat it on the ground).
		if me.motor.on_floor_now() and now >= _slide_next and _speed(me) > SLIDE_MIN_SPEED and dist > 6.0 and dist < 22.0:
			slide = true
			_slide_next = now + 2.1
		elif me.motor.on_floor_now() and _speed(me) > me.motor.tuning.sprint + 0.3:
			jump = true  # hop after hop: the ground would eat the speed the bat hits with
	elif rush and skill.slides and me.motor.on_floor_now() and now >= _slide_next \
			and _speed(me) > SLIDE_MIN_SPEED and dist > 5.0 and dist < 14.0:
		slide = true
		_slide_next = now + rng.randf_range(2.2, 4.0)
	_stuck_time = 0.0
	_stuck_pos = pos


## One tick of stepping along `way` (flat), decided elsewhere (BotKite).
func hold(way: Vector3) -> void:
	_begin_tick()
	wish = way


## Whether the bot is cut off from the streets and has a way out to take (looked for now and then
## while it stands on the floor of such a place).
func _escaping(me: Player, now: float) -> bool:
	if nav == null or not nav.is_ready():
		return false
	var pos: Vector3 = me.global_position
	if not me.motor.on_floor_now():
		# Hanging on a wall it hopped at (a held jump climbs): that isn't the way out. Let go.
		if escape != Vector3.INF and now - _escape_floor_at > ESCAPE_AIR_MAX:
			escape = Vector3.INF
			_hold_until = 0.0
			_escape_wander_until = now + 2.0
	else:
		_escape_floor_at = now
		if nav.on_mainland(pos):
			escape = Vector3.INF
			_looked.clear()
			return false
		if now >= _escape_next:
			_escape_next = now + 1.0
			var before: Vector3 = escape
			escape = Vector3.INF
			if now >= _escape_wander_until:
				escape = nav.escape_point(pos, me.get_world_3d().direct_space_state, [me.get_rid()])
			if escape != Vector3.INF and before != Vector3.INF and escape.distance_to(before) < 1.0:
				_escape_tries += 1
				if _escape_tries >= ESCAPE_TRIES:  # that way out isn't one: look around first
					_escape_tries = 0
					_escape_wander_until = now + 2.0
					escape = Vector3.INF
			else:
				_escape_tries = 0
			if escape == Vector3.INF:
				_looked.append(pos)
				escape = _look_from(pos)
	return escape != Vector3.INF


## No way out seen from `pos`: the spot in the same place, in a straight walk from there, that is
## furthest from everywhere it has looked already (random steps can circle one end of a long floor
## for a whole match). Vector3.INF when it found none.
func _look_from(pos: Vector3) -> Vector3:
	var best: Vector3 = Vector3.INF
	var best_d: float = 0.0
	for i: int in LOOK_TRIES:
		var a: float = rng.randf() * TAU
		var step: Vector3 = nav.closest(pos + Vector3(cos(a), 0.0, sin(a)) * rng.randf_range(1.5, LOOK_STEP_MAX))
		if absf(step.y - pos.y) > 1.0 or not nav.reaches(pos, step):
			continue
		if BotNav.length(nav.path(pos, step)) > _flat(pos, step) * 1.1 + 0.5:
			continue  # round a corner
		var d: float = INF
		for p: Vector3 in _looked:
			d = minf(d, _flat(p, step))
		if d > best_d:
			best_d = d
			best = step
	return best


func _begin_tick() -> void:
	run_ahead = 0.0
	wish = Vector3.ZERO
	jump = false
	jump_hold = false
	slide = false
	interact = false


## Not getting anywhere: hop (and hold it, to mantle), try the door, sidestep, and after
## STUCK_GIVE_UP checks give the goal up.
func _unstick(me: Player, now: float, dt: float) -> void:
	_stuck_time += dt
	if _stuck_time < STUCK_EVERY:
		return
	var moved: float = _flat(me.global_position, _stuck_pos)
	_stuck_time = 0.0
	_stuck_pos = me.global_position
	if moved >= STUCK_DIST or wish == Vector3.ZERO:
		_stuck_count = 0
		return
	_stuck_count += 1
	if _stuck_count >= STUCK_GIVE_UP:
		gave_up = true
		_stuck_count = 0
		return
	jump = true
	_hold_until = now + 0.5
	interact = _stuck_count % 2 == 1
	if _stuck_count >= 2:
		var side: Vector3 = wish.cross(Vector3.UP) * (1.0 if rng.randf() < 0.5 else -1.0)
		_side_dir = (side + wish * 0.4).normalized()
		_side_until = now + 0.35
		_route_time = -1.0e9  # ...and a fresh route from wherever that leaves it


## A slide on a long straight, then a hop out of it as it slows (the slide hop people travel with).
func _travel_slide(me: Player, now: float, skill: BotSkill, to_corner: float) -> void:
	if not skill.slides:
		return
	var m: Motor = me.motor
	if m.sliding:
		if _hop_ready and _speed(me) < m.tuning.sprint + 1.5:
			jump = true
			_hop_ready = false
		return
	if m.on_floor_now() and now >= _slide_next and _speed(me) > SLIDE_MIN_SPEED and to_corner > t.slide_straight:
		slide = true
		_hop_ready = true
		_slide_next = now + rng.randf_range(2.4, 5.0)


## The point LOOK_AHEAD m further along the route.
func _look_ahead(pos: Vector3) -> Vector3:
	var left: float = LOOK_AHEAD
	var from: Vector3 = pos
	for i: int in range(_at, route.size()):
		var seg: float = from.distance_to(route[i])
		if seg >= left:
			return from.lerp(route[i], left / seg)
		left -= seg
		from = route[i]
	return from if from != pos else pos + Vector3.FORWARD


static func _speed(me: Player) -> float:
	return Vector2(me.velocity.x, me.velocity.z).length()


static func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
