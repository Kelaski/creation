extends MoveTestBase
## The arena's edge never catches a player running along it. The ring is 96 flat facets; at each
## seam two faces meet at a shallow inside corner, and pushing even slightly into the wall used to
## stop you dead there (both faces blocked the move, leaving only the vertical crease). Each arena,
## both directions: sprint round hugging the ring, steering a little into it; no tick may lose more
## than DROP while the ring is all you touch. (Buildings set into the edge stop you, as any wall.)
## Then, in each arena, sprinting straight into the border (0 degrees, at a facet seam, and 30
## degrees off it): you stop at the circle the motor holds you to (Motor.border_limit, the inner
## face less your radius and safe margin) and no further, touching a wall that faces the centre,
## without jitter: over PUSH_TICKS of pushing the radial position varies by under PUSH_JITTER; and a
## rollback replay of REPLAY_TICKS ticks there, from a snapshot, moves exactly as the first run.
##   godot --headless --path . res://tests/headless/border_smooth_check.tscn

const ARENAS: PackedStringArray = ["res://maps/arena_small_01.tscn", "res://maps/arena_medium_01.tscn", "res://maps/arena_large_01.tscn"]
const INTO_WALL: float = 0.15  ## steering into the ring (about 8.5 degrees), as a player holding W along it
const DROP: float = 1.0
const MAX_TICKS: int = 60 * 12
const STARTS: int = 8  ## runs per direction, from evenly spaced points (the other direction's sit halfway between)
const RUN_ANGLE: float = TAU / 24.0  ## each run covers this much of the ring (or less: a building set into the edge ends it)
const NEAR_OTHER_TICKS: int = 10  ## a stop this close (in ticks) before touching a building or prop is that corner's
const PUSH_ANGLES: Array[float] = [0.0, 30.0]  ## sprinting into the border, degrees off straight at it
const PUSH_TICKS: int = 30
const PUSH_JITTER: float = 0.001  ## m: the radial position may vary by less than this while pushing
const PUSH_REACH: float = 0.001  ## m: how close to the circle counts as at it
const PUSH_NORMAL_DEG: float = 0.5  ## the wall you touch there faces the centre within this
const PUSH_START_IN: float = 3.0  ## m inside the circle the sprint starts
const REPLAY_TICKS: int = 20  ## ticks on the circle replayed from a snapshot (netfox rollback)
## Rim-dome wedges: a dome whose back is closer to the ring than a player is wide, so running
## round the border you stop in the crease between the two (no squeezing past).
const WEDGE_ANGLES: Array[float] = [0.0, 30.0]  ## degrees off the border's tangent, outward
const WEDGE_TOUCH: float = 0.02 + 0.001  ## stop this close to the crease (2 cm plus safe margin)
const WEDGE_STOP_GO: int = 0  ## stop-go cycles allowed near it (prop_contact_check's counter)
const WEDGE_RUN_IN: float = 4.0  ## m of run-up along the ring
const WEDGE_TICKS: int = 240
## In the crease, the body rests a safe margin off the dome, and Jolt's recovery (keeping that
## margin) can leave it a couple of millimetres out along the dome's normal: this far past the
## crease (along the ring) and outside the circle still counts as at it...
const WEDGE_SQUEEZE: float = 0.01
const WEDGE_OUT: float = 0.003
## ...but over the last WEDGE_SETTLE ticks of pushing it must not creep (into the gap) by more than
## WEDGE_CREEP.
const WEDGE_SETTLE: int = 120
const WEDGE_CREEP: float = 0.001
## A tick starting this far outside the circle, against a dome back on its inward side (after a
## depenetration or a teleport), with the stick held inward: back inside within RECOVER_TICKS.
const RECOVER_OUT: Array[float] = [0.05, 0.15, 0.25]
const RECOVER_TICKS: int = 15
## Physics frames per second for this check (it runs many ticks). netfox's physics_factor
## (physics rate / tick rate, an integer division) scales move_and_slide's shorter step back to
## one tick's movement, so the rate must be a multiple of the tick rate (asserted in _ready).
const PHYSICS_HZ: int = 240


func _ready() -> void:
	get_tree().create_timer(175.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	if PHYSICS_HZ % NetworkTime.tickrate != 0:
		print("TEST FAIL: PHYSICS_HZ %d is not a multiple of the tick rate %d" % [PHYSICS_HZ, NetworkTime.tickrate])
		get_tree().quit(1)
		return
	Engine.physics_ticks_per_second = PHYSICS_HZ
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
		for a: float in PUSH_ANGLES:
			await _push_run(border, path.get_file().get_basename(), a)
		await _dome_wedge_cases(arena, border, path.get_file().get_basename())
		arena.queue_free()
		await get_tree().physics_frame
	_finish()


## Sprints straight at the border (`deg` off the inward normal, held relative to it), from a facet
## seam (where the flat ring bulges out furthest), in a clear stretch of it.
func _push_run(border: ArenaBorder, arena_name: String, deg: float) -> void:
	var c: Vector3 = border.global_position
	var lim: float = border.radius - _p.motor.tuning.radius - _p.safe_margin
	var start: float = _clear_seam(border)
	await _place(c + Vector3(cos(start), 0.0, sin(start)) * (lim - PUSH_START_IN) + Vector3(0, 0.2, 0))
	var ar: float = deg_to_rad(deg)
	var radial: PackedFloat32Array = []
	var bad_contact: int = 0
	var max_r: float = 0.0
	var at: int = -1
	for t: int in 120:
		var pos: Vector3 = _p.global_position - c
		var a: float = atan2(pos.z, pos.x)
		var outn: Vector3 = Vector3(cos(a), 0.0, sin(a))
		var want: Vector3 = (outn * cos(ar) + Vector3(-sin(a), 0.0, cos(a)) * sin(ar)).normalized()
		_set_input(Vector2(0, -1), atan2(-want.x, -want.z))
		await _step()
		var np: Vector3 = _p.global_position - c
		var r: float = Vector2(np.x, np.z).length()
		max_r = maxf(max_r, r)
		if at < 0 and r >= lim - PUSH_REACH:
			at = t
		if at >= 0 and t > at + 2 and radial.size() < PUSH_TICKS:
			radial.append(r)
			var inward: Vector3 = -Vector3(np.x, 0.0, np.z).normalized()
			var m: Motor = _p.motor
			if not m.contact_wall or rad_to_deg(m.contact_wall_normal.angle_to(inward)) > PUSH_NORMAL_DEG:
				bad_contact += 1
		if radial.size() >= PUSH_TICKS:
			break
	var lo: float = INF
	var hi: float = -INF
	for r: float in radial:
		lo = minf(lo, r)
		hi = maxf(hi, r)
	var tag: String = "%s: sprinting into the border %.0f deg off head-on at %.1f deg (a seam)" % [arena_name, deg, rad_to_deg(start)]
	_check(at >= 0 and max_r <= lim + PUSH_REACH, "%s stops at the circle r=%.3f, no further (reached it at tick %d, max r %.4f)" % [tag, lim, at, max_r])
	_check(radial.size() == PUSH_TICKS and hi - lo < PUSH_JITTER, "%s: no jitter, radial position over %d ticks of pushing varies %.5f m (under %.3f)" % [tag, radial.size(), (hi - lo) if radial.size() > 0 else -1.0, PUSH_JITTER])
	_check(radial.size() == PUSH_TICKS and bad_contact == 0, "%s: against a wall facing the centre (within %.1f deg) every tick there (%d ticks not)" % [tag, PUSH_NORMAL_DEG, bad_contact])
	# A rollback replay of ticks spent pushing on the circle moves exactly as the first run.
	var snap: Dictionary = _snapshot()
	var first: PackedVector3Array = await _push_ticks(c, ar, REPLAY_TICKS)
	_restore(snap)
	var again: PackedVector3Array = await _push_ticks(c, ar, REPLAY_TICKS)
	var apart: float = 0.0
	for i: int in mini(first.size(), again.size()):
		apart = maxf(apart, first[i].distance_to(again[i]))
	_check(first.size() == REPLAY_TICKS and again.size() == REPLAY_TICKS and apart == 0.0, "%s: a replay of %d ticks pushing on the circle from a snapshot moves exactly the same (%.6f m apart at most)" % [tag, REPLAY_TICKS, apart])


## `n` ticks sprinting into the border `ar` off its inward normal; the positions after each.
func _push_ticks(c: Vector3, ar: float, n: int) -> PackedVector3Array:
	var out: PackedVector3Array = []
	for t: int in n:
		var pos: Vector3 = _p.global_position - c
		var a: float = atan2(pos.z, pos.x)
		var want: Vector3 = (Vector3(cos(a), 0.0, sin(a)) * cos(ar) + Vector3(-sin(a), 0.0, cos(a)) * sin(ar)).normalized()
		_set_input(Vector2(0, -1), atan2(-want.x, -want.z))
		await _step()
		out.append(_p.global_position)
	return out


## A ring seam angle whose stretch of ring (a few metres either side, and the way in) is clear of
## buildings and props: a player-sized sphere, every half metre from inside the start out to just
## short of the ring, across the arc, overlaps nothing but the ground (shape queries, not rays: a
## ray starting inside a solid CSG dome finds no face, and a run started in there is no run).
func _clear_seam(border: ArenaBorder) -> float:
	var space: PhysicsDirectSpaceState3D = _p.get_world_3d().direct_space_state
	var c: Vector3 = border.global_position
	var step: float = TAU / float(border.segments)
	var ball: SphereShape3D = SphereShape3D.new()
	ball.radius = 0.45
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.collision_mask = 0xFFFFFFFF ^ Motor.L_PLAYER
	q.exclude = [_p.get_rid()]
	for k: int in border.segments:
		var seam: float = step * (float(k) + 0.5)
		var clear: bool = true
		for off: float in [-4.0, -2.0, 0.0, 2.0, 4.0, 6.0]:
			var a: float = seam + off / border.radius
			var d: Vector3 = Vector3(cos(a), 0.0, sin(a))
			var r: float = border.radius - PUSH_START_IN - 2.0
			while clear and r <= border.radius - 0.5:
				for h: float in [0.8, 1.5]:
					q.transform = Transform3D(Basis.IDENTITY, c + d * r + Vector3(0, h, 0))
					if not space.intersect_shape(q, 1).is_empty():
						clear = false
				r += 0.5
		if clear:
			return seam
	_check(false, "a ring seam with clear space to sprint into it (none found: the push runs use seam %.1f deg, which may start inside something)" % rad_to_deg(step * 0.5))
	return step * 0.5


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


## This tick's move touched walls, and every one was the ring: either as a slide collision with
## the ring's body, or (the motor holding you to the border circle, with the ring out of the
## movement mask) a wall contact with no slide collision against any wall at all.
func _only_ring(border: ArenaBorder) -> bool:
	var any: bool = _p.motor.contact_wall
	for k: int in _p.get_slide_collision_count():
		var col: KinematicCollision3D = _p.get_slide_collision(k)
		if absf(col.get_normal().y) >= 0.7:
			continue  # the floor
		if col.get_collider() != border.body():
			return false
		any = true
	return any


# --- Rim-dome wedges -------------------------------------------------------------------------------

## The Rim dome set closest into the ring whose back leaves a gap narrower than a player, or null.
func _wedge_dome(arena: Node, border: ArenaBorder) -> CSGCylinder3D:
	var best: CSGCylinder3D = null
	var best_gap: float = INF
	var c: Vector3 = border.global_position
	for d: Node in arena.find_children("Dome*", "Node3D", true, false):
		var wall: CSGCylinder3D = d.get_node_or_null(^"Wall") as CSGCylinder3D
		if wall == null:
			continue
		var gap: float = border.radius - (_xz(wall.global_position - c).length() + wall.radius)
		if gap < 2.0 * _p.motor.tuning.radius and gap < best_gap:
			best = wall
			best_gap = gap
	return best


func _xz(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


## A player-sized capsule standing at `feet` overlaps a wall.
func _capsule_hits(feet: Vector3) -> bool:
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = _p.motor.tuning.radius
	cap.height = _p.motor.tuning.stand_h
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.transform = Transform3D(Basis.IDENTITY, feet + Vector3(0, cap.height * 0.5 + 0.05, 0))
	q.collision_mask = Motor.L_WALL | Motor.L_DOOR
	q.exclude = [_p.get_rid()]
	return not _p.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func _on_circle(c: Vector3, ang: float, r: float) -> Vector3:
	return c + Vector3(cos(ang), 0.0, sin(ang)) * r


## Angle (radians round the border centre) of the last free spot at radius r, going from
## `from_ang` towards `to_ang` (the dome): the crease. NAN if the way is never blocked.
func _crease_angle(c: Vector3, from_ang: float, to_ang: float, r: float, y: float) -> float:
	var steps: int = 400
	var free_a: float = from_ang
	for i: int in steps + 1:
		var a: float = lerpf(from_ang, to_ang, float(i) / float(steps))
		if _capsule_hits(_on_circle(c, a, r) + Vector3(0, y, 0)):
			var lo: float = free_a
			var hi: float = a
			for k: int in 30:
				var mid: float = (lo + hi) * 0.5
				if _capsule_hits(_on_circle(c, mid, r) + Vector3(0, y, 0)):
					hi = mid
				else:
					lo = mid
			return lo
		free_a = a
	return NAN


func _dome_wedge_cases(arena: Node, border: ArenaBorder, arena_name: String) -> void:
	var dome: CSGCylinder3D = _wedge_dome(arena, border)
	if dome == null:
		print("INFO %s: no Rim dome closer to the ring than a player is wide" % arena_name)
		return
	var c: Vector3 = border.global_position
	var lim: float = _p.motor.border_limit()
	var dome_ang: float = atan2(dome.global_position.z - c.z, dome.global_position.x - c.x)
	var span: float = (dome.radius + 3.0) / border.radius
	var y: float = c.y + 0.02
	for s: float in [1.0, -1.0]:  # from both sides of the dome
		var q_ang: float = _crease_angle(c, dome_ang - s * span, dome_ang, lim, y)
		var side: String = "clockwise" if s > 0.0 else "anticlockwise"
		var tag: String = "%s: wedge at %s, approached %s" % [arena_name, dome.get_parent().name, side]
		_check(not is_nan(q_ang), "%s: the dome blocks the circle (a wedge to test)" % tag)
		if is_nan(q_ang):
			continue
		for deg: float in WEDGE_ANGLES:
			await _wedge_run(c, lim, q_ang, s, deg, "%s, %.0f deg" % [tag, deg])
		# How far outside the circle a player can stand touching the dome's back (the gap's depth).
		var deepest: float = _xz(dome.global_position - c).length() + dome.radius * cos(PI / float(dome.sides)) + _p.motor.tuning.radius - lim
		for out: float in RECOVER_OUT:
			if out > deepest - 0.01:
				print("INFO %s: no spot %.2f m outside touching the dome (the gap reaches %.2f m out)" % [tag, out, deepest])
				continue
			await _recover_run(c, lim, dome_ang, s, span, out, y, "%s, starting %.2f m outside" % [tag, out])


## Sprints round the border into the crease at q_ang (approaching in direction s), `deg` off the
## tangent towards the ring: reach it, no stop-go, never past it.
func _wedge_run(c: Vector3, lim: float, q_ang: float, s: float, deg: float, tag: String) -> void:
	var q: Vector3 = _on_circle(c, q_ang, lim)
	var ar: float = deg_to_rad(deg)
	var tan_q: Vector3 = Vector3(-sin(q_ang), 0.0, cos(q_ang)) * s
	var out_q: Vector3 = Vector3(cos(q_ang), 0.0, sin(q_ang))
	var start: Vector3
	if deg == 0.0:
		start = _on_circle(c, q_ang - s * WEDGE_RUN_IN / lim, lim - 0.05)
	else:
		start = q - (tan_q * cos(ar) + out_q * sin(ar)) * WEDGE_RUN_IN
	await _place(Vector3(start.x, c.y + 0.2, start.z))
	var gaps: PackedFloat32Array = []
	var speeds: PackedFloat32Array = []
	var past: float = -INF
	var max_r: float = 0.0
	var prev: Vector3 = _p.global_position
	var settle_at: Vector3 = Vector3.INF
	var creep: float = 0.0
	for t: int in WEDGE_TICKS:
		var pos: Vector3 = _p.global_position - c
		var a: float = atan2(pos.z, pos.x)
		var want: Vector3 = Vector3(-sin(a), 0.0, cos(a)) * s * cos(ar) + Vector3(cos(a), 0.0, sin(a)) * sin(ar)
		_set_input(Vector2(0, -1), atan2(-want.x, -want.z))
		await _step()
		var now: Vector3 = _p.global_position
		speeds.append(_xz(now - prev).length() / DT)
		prev = now
		gaps.append(_xz(now - q).length())
		var rel: Vector3 = now - c
		past = maxf(past, angle_difference(q_ang, atan2(rel.z, rel.x)) * s * lim)
		max_r = maxf(max_r, _xz(rel).length())
		if t == WEDGE_TICKS - WEDGE_SETTLE:
			settle_at = now
		elif t > WEDGE_TICKS - WEDGE_SETTLE:
			creep = maxf(creep, _xz(now - settle_at).length())
	var go: int = 0
	var stopped: bool = false
	for i: int in speeds.size():
		if gaps[i] > 1.0:
			continue
		if speeds[i] < 0.5:
			stopped = true
		elif stopped:
			go += 1
			stopped = false
	var closest: float = INF
	for g: float in gaps:
		closest = minf(closest, g)
	var seq: PackedStringArray = []
	for i: int in speeds.size():
		if gaps[i] <= 1.5 and seq.size() < 14:
			seq.append("%.1f" % speeds[i])
	var rest: float = gaps[gaps.size() - 1]
	print("INFO %s: speeds near the crease %s, rest %.3f m from it" % [tag, ", ".join(seq), rest])
	_check(rest <= WEDGE_TOUCH and go <= WEDGE_STOP_GO, "%s: reaches the crease and stays (rest %.3f m from it, closest %.3f, at most %.3f), %d stop-go cycles (at most %d)" % [tag, rest, closest, WEDGE_TOUCH, go, WEDGE_STOP_GO])
	_check(past <= WEDGE_SQUEEZE and max_r <= lim + WEDGE_OUT, "%s: never past the crease into the gap (%.3f m past it at most, %.3f allowed) nor outside the circle (max r %.4f, limit %.4f + %.3f)" % [tag, past, WEDGE_SQUEEZE, max_r, lim, WEDGE_OUT])
	_check(creep <= WEDGE_CREEP, "%s: held in the crease, no creep into the gap over the last %d ticks of pushing (%.4f m)" % [tag, WEDGE_SETTLE, creep])


## Starts `out` m outside the circle, just clear of the dome's back (the dome on the inward side),
## and holds the stick the way out of the gap (half along the ring away from the dome, half
## inward; straight into the dome a wall stops you anywhere): back inside within RECOVER_TICKS,
## moving.
func _recover_run(c: Vector3, lim: float, dome_ang: float, s: float, span: float, out: float, y: float, tag: String) -> void:
	var r0: float = lim + out
	var a0: float = _crease_angle(c, dome_ang - s * span, dome_ang, r0, y)
	if is_nan(a0):
		_check(false, "%s: a spot touching the dome's back that far out" % tag)
		return
	var start: Vector3 = _on_circle(c, a0, r0)
	await _place(Vector3(start.x, c.y + 0.05, start.z))
	var inside_at: int = -1
	var moved: float = 0.0
	for t: int in RECOVER_TICKS:
		var pos: Vector3 = _p.global_position - c
		var inward: Vector3 = -Vector3(pos.x, 0.0, pos.z).normalized()
		var away: Vector3 = Vector3(pos.z, 0.0, -pos.x).normalized() * s  # along the ring, away from the dome
		var want: Vector3 = (inward + away).normalized()
		_set_input(Vector2(0, -1), atan2(-want.x, -want.z))
		await _step()
		moved = maxf(moved, _xz(_p.global_position - start).length())
		if inside_at < 0 and _xz(_p.global_position - c).length() <= lim + 0.001:
			inside_at = t + 1
	_check(inside_at > 0 and moved > 0.05, "%s: back inside the circle within %d ticks (tick %d), not stuck (moved %.2f m)" % [tag, RECOVER_TICKS, inside_at, moved])
