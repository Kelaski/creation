class_name BotSenses
extends RefCounted
## What a bot knows about the other players, limited the way a person is
## (docs/decisions/2026-12-10-lobby-bots.md): it sees only what is in its field of view with a
## clear line to it, needs its reaction time to notice, loses a cloaked or hidden enemy and keeps
## only where they last were, hears gunfire, and turns to whoever hurts it. Host only.

## One other player as the bot knows them.
class Contact:
	var player: Player  ## null for a robot
	var robot: Robot  ## one of Scrapyard's robots, else null
	var id: int = 0
	var seen_for: float = 0.0  ## seconds in view, building up to the reaction time
	var visible: bool = false  ## noticed and in view right now
	var last_pos: Vector3 = Vector3.ZERO  ## feet, where they were last seen or heard
	var last_vel: Vector3 = Vector3.ZERO
	var last_time: float = -1.0e9  ## host seconds of that
	var heard_only: bool = true  ## last_pos came from a sound or a hit, not from sight
	var shot_tick: int = -1  ## their last shot this bot has taken note of
	var trail: Array[Vector4] = []  ## (x, y, z, time) of recent sightings, for the aim's delay

	func is_robot() -> bool:
		return player == null

	## Still in the game and alive.
	func alive() -> bool:
		return is_instance_valid(robot) and robot.hp > 0.0 if is_robot() else is_instance_valid(player) and player.life.alive

	## Heights to aim at (m over the feet).
	func chest() -> float:
		return tall * 0.62 if is_robot() else CHEST

	func head() -> float:
		return tall * 0.88 if is_robot() else HEAD

	var tall: float = 1.8  ## a robot's height

	## What they hold ("robot" for one).
	func weapon_id() -> String:
		return "robot" if is_robot() else player.weapon.weapon_id

	## Where they were `ago` seconds before `now` (the oldest sighting if none is that old).
	func pos_at(now: float, ago: float) -> Vector3:
		var want: float = now - ago
		for i: int in range(trail.size() - 1, -1, -1):
			if trail[i].w <= want:
				return Vector3(trail[i].x, trail[i].y, trail[i].z)
		return Vector3(trail[0].x, trail[0].y, trail[0].z) if not trail.is_empty() else last_pos

## What blocks sight: walls, floors, doors, the ground (as shots: Combat.MASK_WALLS).
const SIGHT_MASK: int = Combat.MASK_WALLS
## Sighting history kept (s): longer than any level's aim delay.
const TRAIL_TIME: float = 0.4
## Up close an enemy is noticed even behind you (footsteps, the corner of your eye).
const NEAR_RANGE: float = 3.5
## A noticed enemy out of view this long is lost (their last place is remembered).
const LOSE_AFTER: float = 0.2
## Loud guns carry further than the skill's hearing range.
const LOUD: Dictionary[String, float] = {"sniper": 1.6, "shotgun": 1.3, "gl": 1.2, "bat": 0.3}
## A runner winding up for its sprint is heard this far off (m).
const REV_HEARD: float = 16.0
const CHEST: float = 1.05
const HEAD: float = 1.45

var contacts: Dictionary[int, Contact] = {}
var rng: RandomNumberGenerator = RandomNumberGenerator.new()


func forget_all() -> void:
	contacts.clear()


## One look around: `others` are the living enemies. `look` is where the bot is looking.
func update(me: Player, look: Vector3, others: Array[Player], now: float, dt: float, skill: BotSkill, alert: bool) -> void:
	var eye: Vector3 = me.motor.eye_position()
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var live: Dictionary[int, bool] = {}
	for p: Player in others:
		var id: int = p.input.player_id()
		live[id] = true
		var c: Contact = contacts.get(id)
		if c == null:
			c = Contact.new()
			c.player = p
			c.id = id
			c.shot_tick = p.weapon.last_shot_tick
			contacts[id] = c
		c.player = p
		var seen: bool = _in_sight(eye, look, p, space, skill, [me.get_rid()])
		_notice(c, seen, eye, look, p.global_position, p.velocity, now, dt, skill, alert)
		_listen(eye, p, c, now, skill)
	for id: int in contacts.keys():
		if not live.has(id) and not contacts[id].is_robot():
			contacts.erase(id)  # dead or gone: whoever respawns is a stranger again


## The same look around for Scrapyard's robots, under the same limits: in view with a clear line, or
## close by; and the wind-up of one that sneaked up is heard. Their ids are negative here.
func update_robots(me: Player, look: Vector3, robots: Array[Robot], now: float, dt: float, skill: BotSkill, alert: bool) -> void:
	var eye: Vector3 = me.motor.eye_position()
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var live: Dictionary[int, bool] = {}
	for r: Robot in robots:
		var id: int = -r.id
		live[id] = true
		var c: Contact = contacts.get(id)
		if c == null:
			c = Contact.new()
			c.robot = r
			c.id = id
			c.tall = r.kind.height
			contacts[id] = c
		var to: Vector3 = r.global_position + Vector3(0.0, c.chest(), 0.0) - eye
		var seen: bool = to.length() <= NEAR_RANGE or rad_to_deg(look.angle_to(to)) <= skill.view_half_deg
		if seen:
			seen = false
			for h: float in [c.chest(), c.head()]:
				var q := PhysicsRayQueryParameters3D.create(eye, r.global_position + Vector3(0.0, h, 0.0), SIGHT_MASK, [me.get_rid()])
				if space.intersect_ray(q).is_empty():
					seen = true
					break
		_notice(c, seen, eye, look, r.global_position, r.velocity, now, dt, skill, alert)
		if not c.visible and r.act() == Robot.Act.REV and to.length() < REV_HEARD:
			c.last_pos = r.global_position
			c.last_time = now
			c.heard_only = true
	for id: int in contacts.keys():
		if contacts[id].is_robot() and not live.has(id):
			contacts.erase(id)


## One enemy in sight or not this look: noticed after the reaction time, lost a moment after.
func _notice(c: Contact, seen: bool, eye: Vector3, look: Vector3, at: Vector3, vel: Vector3, now: float, dt: float, skill: BotSkill, alert: bool) -> void:
	if seen:
		c.seen_for += dt
		if c.visible or c.seen_for >= _reaction(eye, look, at, skill, alert, now - c.last_time < 1.5):
			c.visible = true
			c.heard_only = false
			c.last_pos = at
			c.last_vel = vel
			c.last_time = now
			c.trail.append(Vector4(at.x, at.y, at.z, now))
			while c.trail.size() > 2 and c.trail[1].w < now - TRAIL_TIME:
				c.trail.pop_front()
	else:
		c.seen_for = maxf(0.0, c.seen_for - dt * 2.0)
		if c.visible and now - c.last_time > LOSE_AFTER:
			c.visible = false
			c.trail.clear()


## The robot to shoot: the nearest, with some give for the one being shot, the crosshair, ones
## nearly down and heavies (BotRobotTactics). Null when none is in view.
func best_robot(eye: Vector3, look: Vector3, current: int, t: BotRobotTactics) -> Contact:
	var best: Contact = null
	var best_score: float = INF
	for c: Contact in contacts.values():
		if not c.visible or not c.is_robot() or not c.alive():
			continue
		var to: Vector3 = c.last_pos + Vector3(0.0, c.chest(), 0.0) - eye
		var score: float = to.length() + rad_to_deg(look.angle_to(to)) * t.angle_weight
		score -= t.stick if c.id == current else 0.0
		score -= t.weak_first * (1.0 - clampf(c.robot.hp / c.robot.kind.max_hp, 0.0, 1.0))
		score += t.heavy_later if c.robot.kind.id == &"heavy" else 0.0
		if score < best_score:
			best_score = score
			best = c
	return best


## `attacker` hurt the bot: it knows roughly where from (the damage arrow people get).
func note_hurt_by(attacker: Player, now: float) -> void:
	if attacker == null:
		return
	var c: Contact = contacts.get(attacker.input.player_id())
	if c == null or c.visible:
		return
	c.last_pos = attacker.global_position + Vector3(rng.randf_range(-1.5, 1.5), 0.0, rng.randf_range(-1.5, 1.5))
	c.last_time = now
	c.heard_only = true
	c.seen_for = maxf(c.seen_for, 0.1)  # already turning that way: noticed sooner


## Something reveals `p` outright (a UAV, Tag's runner marker): where they are is known.
func reveal(p: Player, now: float) -> void:
	var c: Contact = contacts.get(p.input.player_id())
	if c == null or c.visible:
		return
	c.last_pos = p.global_position
	c.last_vel = p.velocity
	c.last_time = now
	c.heard_only = true


## The nearest enemy in view (favoring the one being fought and ones near the crosshair), or null.
func best_target(eye: Vector3, look: Vector3, current: int) -> Contact:
	var best: Contact = null
	var best_score: float = INF
	for c: Contact in contacts.values():
		if not c.visible:
			continue
		var to: Vector3 = c.last_pos + Vector3(0.0, CHEST, 0.0) - eye
		var score: float = to.length() + rad_to_deg(look.angle_to(to)) * 0.15
		if c.id == current:
			score -= 6.0  # stick with a target rather than flip between two
		if score < best_score:
			best_score = score
			best = c
	return best


## The freshest lead on an enemy not in view (within the skill's memory), or null.
func best_lead(from: Vector3, now: float, skill: BotSkill) -> Contact:
	var best: Contact = null
	var best_score: float = INF
	for c: Contact in contacts.values():
		if c.visible or now - c.last_time > skill.memory:
			continue
		var score: float = from.distance_to(c.last_pos) + (now - c.last_time) * 6.0
		if score < best_score:
			best_score = score
			best = c
	return best


## A clear line from `eye` to `p`'s chest or head.
static func clear_line(eye: Vector3, p: Player, space: PhysicsDirectSpaceState3D, exclude: Array[RID]) -> bool:
	for h: float in [CHEST, HEAD]:
		var q := PhysicsRayQueryParameters3D.create(eye, p.global_position + Vector3(0.0, h, 0.0), SIGHT_MASK, exclude)
		if space.intersect_ray(q).is_empty():
			return true
	return false


## How far away a cloaked player can be made out (m): Hider at 10% opacity moving, 5% still.
static func cloak_range(p: Player, skill: BotSkill) -> float:
	if p.slots.invis_t <= 0.0:
		return INF
	var hider: HiderAbility = p.slots.active as HiderAbility
	var opacity: float = hider.opacity(p.motor) if hider != null else 0.1
	return skill.cloak_sight * opacity / 0.1


func _in_sight(eye: Vector3, look: Vector3, p: Player, space: PhysicsDirectSpaceState3D, skill: BotSkill, exclude: Array[RID]) -> bool:
	var to: Vector3 = p.global_position + Vector3(0.0, CHEST, 0.0) - eye
	var dist: float = to.length()
	if dist > cloak_range(p, skill):
		return false
	if dist > NEAR_RANGE and rad_to_deg(look.angle_to(to)) > skill.view_half_deg:
		return false
	return clear_line(eye, p, space, exclude)


## Seconds in view before the bot reacts: quicker dead ahead and close, slower at the edge of
## view and far off; quicker when already fighting or when it just lost sight of them.
func _reaction(eye: Vector3, look: Vector3, at: Vector3, skill: BotSkill, alert: bool, recent: bool) -> float:
	var to: Vector3 = at + Vector3(0.0, CHEST, 0.0) - eye
	var edge: float = clampf(rad_to_deg(look.angle_to(to)) / maxf(skill.view_half_deg, 1.0), 0.0, 1.0)
	var t: float = skill.reaction_time * lerpf(0.75, 1.4, edge)
	if to.length() > 35.0:
		t *= 1.3
	if alert:
		t *= 0.8
	if recent:
		t *= 0.6
	return t


## Gunfire: a shot the bot hasn't noted yet, close enough to hear, gives away where it came from.
func _listen(eye: Vector3, p: Player, c: Contact, now: float, skill: BotSkill) -> void:
	var tick: int = p.weapon.last_shot_tick
	if tick == c.shot_tick:
		return
	c.shot_tick = tick
	if c.visible or tick < 0:
		return
	var reach: float = skill.hearing * float(LOUD.get(p.weapon.weapon_id, 1.0))
	var dist: float = eye.distance_to(p.global_position)
	if dist > reach:
		return
	var blur: float = 1.0 + dist * 0.08  # sound places a shooter only roughly, worse far off
	c.last_pos = p.global_position + Vector3(rng.randf_range(-blur, blur), 0.0, rng.randf_range(-blur, blur))
	c.last_time = now
	c.heard_only = true
