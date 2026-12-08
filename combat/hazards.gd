class_name CombatHazards
extends RefCounted
## The host's grenade launches, blasts and Phantom's stuck-in-a-wall damage, for Combat (which owns this). Ported
## from TagRush game_damage.gd (server_blast, _tick_phantom_stuck) with its numbers.

const STUCK_TICK: float = 0.25  ## s of stuck damage owed before it's dealt (TagRush)
const GRENADE_MUZZLE: float = 0.6  ## a grenade leaves this far ahead of the eye (TagRush player_weapons.gd)

var _c: Combat
var _stuck: Dictionary[int, Array] = {}  ## id -> [seconds stuck, damage owed]
var _grenade_seq: int = 0


func _init(c: Combat) -> void:
	_c = c


## The host's grenade from a launcher shot: it leaves GRENADE_MUZZLE ahead of the eye, or just
## short of a wall closer than that (TagRush _grenade_start), at Weapons.grenade_speed of the
## shooter's speed, from the host's current tick.
func launch_grenade(p: Player, id: int, origin: Vector3, d: Vector3, space: PhysicsDirectSpaceState3D) -> void:
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(origin, origin + d * GRENADE_MUZZLE, Combat.MASK_WALLS))
	var start: Vector3 = origin + d * GRENADE_MUZZLE if hit.is_empty() else (hit.position as Vector3) - d * 0.05
	_grenade_seq += 1
	_c._ev_grenade_fired.rpc(_grenade_seq, id, start, d * Weapons.grenade_speed(p.velocity.length()), _c.now_tick.call())


## TagRush server_blast: walls stop a blast. Enemies take gl.dmg times their passive's
## blast_mult (a direct hit does direct_dmg, a blast further out falls off, see LauncherStats.damage_at); everyone it reaches (the shooter and their team too) who isn't spawn-protected and
## is still alive after it is pushed away and up (the shooter at self_knockback), on the host's current tick.
func blast(gid: int, shooter: int, pos: Vector3) -> void:
	var w: LauncherStats = Weapons.of("gl") as LauncherStats
	var at: int = _c.now_tick.call()
	var team: int = _c.rules.team_of(shooter)
	for id: int in _c.player_ids():
		var p: Player = _c.player_of(id)
		if not _c.is_alive(p) or p.life.is_protected():
			continue
		var c: Vector3 = _c.lag().body_point_near(p, at, pos)
		var gap: float = c.distance_to(pos) - p.motor.tuning.radius  # from the blast to the body's surface
		if gap > maxf(w.blast_radius, w.damage_radius):
			continue
		var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(pos, c, Combat.MASK_WALLS)).is_empty():
			continue
		var shielded: bool = _c.bubble_up(id)  # asked before the hit: one that breaks the Bubble still pushes nothing
		if _c.rules.team_of(id) != team:
			var mult: float = p.slots.passive.blast_mult() if p.slots.passive != null else 1.0
			var dealt: float = w.damage_at(gap)
			if dealt > 0.0:
				_c.hurt(id, shooter, dealt * mult, false, "gl")
		if gap <= w.blast_radius and not shielded and _c.is_alive(p):
			var away: Vector3 = (c - pos).normalized() if c.distance_to(pos) > 0.05 else Vector3.UP
			var push: Vector3 = away * w.knockback_speed + Vector3.UP * w.knockback_lift
			_c._ev_pushed.rpc(id, push * (w.self_knockback if id == shooter else 1.0), at, gid)


## An enemy of `shooter` alive within `radius` of `pos` (TagRush _enemy_near_grenade).
func enemy_near(shooter: int, pos: Vector3, radius: float) -> bool:
	var team: int = _c.rules.team_of(shooter)
	for id: int in _c.player_ids():
		var p: Player = _c.player_of(id)
		if _c.rules.team_of(id) == team or not _c.is_alive(p):
			continue
		if _c.lag().body_point_near(p, _c.now_tick.call(), pos).distance_to(pos) - p.motor.tuning.radius <= radius:
			return true
	return false


## TagRush _tick_phantom_stuck: once Phantom's phase is over, while you're still inside a wall
## or door you take stuck_dps, doubling for every whole second stuck, dealt every STUCK_TICK's
## worth. It's your own damage: a death from it is a self-kill (no credit).
func tick_stuck(delta: float) -> void:
	for id: int in _c.player_ids():
		var p: Player = _c.player_of(id)
		var ph: PhantomAbility = p.slots.active as PhantomAbility
		if ph == null or not _c.is_alive(p) or not p.slots.phase_stuck \
				or not p.motor.probe().overlaps(Motor.L_WALL | Motor.L_DOOR):
			_stuck.erase(id)
			continue
		var s: Array = _stuck.get(id, [0.0, 0.0])
		s[1] = float(s[1]) + ph.stuck_dps * pow(2.0, floorf(float(s[0]))) * delta
		s[0] = float(s[0]) + delta
		_stuck[id] = s
		if float(s[1]) >= ph.stuck_dps * STUCK_TICK:
			var owed: float = s[1]
			s[1] = 0.0
			_c.hurt(id, id, owed, false, "stuck")


func forget(id: int) -> void:
	_stuck.erase(id)
