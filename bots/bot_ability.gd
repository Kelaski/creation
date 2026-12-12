class_name BotAbility
extends RefCounted
## When a bot uses its active ability (docs/decisions/2026-12-10-lobby-bots.md): one rule per
## ability, each the way people use it, tried a couple of times a second and taken with the
## skill's `ability_use` chance. Some need the view somewhere first (a Warp goes where you look, a
## Grapple needs a wall, Magnet and Interlink a teammate under the crosshair): those ask the brain
## to look there, and press once the look has arrived. Passives need no key. Host only.

## What the brain tells it each think.
class Situation:
	var me: Player
	var now: float = 0.0
	var skill: BotSkill
	var target: BotSenses.Contact  ## the enemy in view being fought, or null
	var lead: BotSenses.Contact  ## the freshest lead on an unseen enemy, or null
	var hp: float = 1.0  ## health as a share of full
	var hurt_ago: float = 1.0e9  ## seconds since last hurt
	var route_left: float = 0.0  ## meters of route still to travel
	var straight_ahead: float = 0.0  ## meters of clear, walkable ground dead ahead on the route
	var stuck: bool = false
	var retreating: bool = false
	var teammates: Array[Player] = []
	var mate_in_trouble: Player  ## a teammate worth pulling out of a fight (Tag's runner), or null
	var nav: BotNav
	var robot_near: float = INF  ## Scrapyard: the nearest robot it knows of (m)
	var running: bool = false  ## ...and it is running from them

const USES_PER_SECOND: float = 2.0
const GRAPPLE_HOLD: float = 1.6

var rng: RandomNumberGenerator = RandomNumberGenerator.new()
var t: BotTactics = BotTactics.new()
var robot_t: BotRobotTactics = BotRobotTactics.new()

# --- This tick's decision
var press: bool = false
var hold: bool = false
var jump: bool = false  ## Rocket Jump: the jump that launches

# --- What it asks of the brain
var look_at: Vector3 = Vector3.ZERO  ## look here first...
var look_until: float = 0.0  ## ...until this time (0: no request)
var go_straight_until: float = 0.0  ## Phantom: walk straight at the lead, through the wall
var straight_to: Vector3 = Vector3.ZERO

var _pending: bool = false  ## press once the look has arrived
var _press_next: bool = false  ## think() decided: the next tick presses
var _hold_until: float = 0.0
var _jump_at: float = 0.0
var _next_try: float = 0.0


func reset() -> void:
	press = false
	hold = false
	jump = false
	look_until = 0.0
	go_straight_until = 0.0
	_pending = false
	_press_next = false
	_hold_until = 0.0
	_jump_at = 0.0


## The ability's id ("warp", ...; "" for none).
static func id_of(p: Player) -> String:
	return p.slots.active.resource_path.get_file().get_basename() if p.slots.active != null else ""


## Every tick: the presses. `look_off_deg` is how far the view is from `look_at`.
func tick(me: Player, now: float, look_off_deg: float) -> void:
	press = _press_next
	_press_next = false
	jump = false
	if _pending and now <= look_until:
		if look_off_deg < 4.0:
			press = true
			_pending = false
			look_until = minf(look_until, now + 0.15)
			if id_of(me) == "grapple":
				_hold_until = now + GRAPPLE_HOLD
	elif _pending:
		_pending = false  # never got the view there: let it go
	hold = now < _hold_until
	if hold and id_of(me) == "grapple" and me.slots.grapple_state == AbilitySlots.GrappleState.NONE and not press:
		hold = now < _hold_until - GRAPPLE_HOLD + 0.2  # the hook missed or let go
	if _jump_at > 0.0 and now >= _jump_at:
		jump = true
		_jump_at = 0.0


## A couple of times a second: is this the moment?
func think(s: Situation) -> void:
	if s.now < _next_try or _pending:
		return
	_next_try = s.now + 1.0 / USES_PER_SECOND
	var me: Player = s.me
	if me.slots.active == null or me.slots.active_cd > 0.0:
		return
	if rng.randf() > s.skill.ability_use:
		return
	var eye: Vector3 = me.motor.eye_position()
	if s.robot_near < INF and _vs_robots(s, eye):
		return
	match id_of(me):
		"warp":
			var weapon: String = me.weapon.weapon_id
			if s.target != null and BotGun.rushes(weapon):
				var d: float = eye.distance_to(s.target.last_pos)
				if d > t.warp_gap_min and d < t.warp_gap_max:
					_press_next = true  # already looking at them: blink into range
			elif s.target == null and s.straight_ahead > t.warp_travel:
				_press_next = true  # looking down the route: skip a stretch of it
		"bubble":
			if s.hurt_ago < t.bubble_hurt_window and (s.target != null or s.hp < t.bubble_hp):
				_press_next = true
		"hider":
			if me.slots.invis_t <= 0.0 and s.target == null and ((s.lead != null and eye.distance_to(s.lead.last_pos) < t.hider_lead_range) or s.retreating):
				_press_next = true
		"uav":
			if s.target == null and (s.lead == null or s.now - s.lead.last_time > t.uav_stale):
				_press_next = true
		"rocket_jump":
			if not me.slots.rocket_armed and me.motor.on_floor_now() and (s.stuck or (s.target != null and (me.weapon.weapon_id == "gl" or _rushed(s) or (s.hurt_ago < 1.0 and eye.distance_to(s.target.last_pos) < t.rocket_range)))):
				_press_next = true
				_jump_at = s.now + 0.12
		"grapple":
			if me.slots.grapple_state != AbilitySlots.GrappleState.NONE:
				return
			if s.target != null and BotGun.rushes(me.weapon.weapon_id):
				var d: float = eye.distance_to(s.target.last_pos)
				if d > t.grapple_pull_min and d < t.grapple_pull_max:
					_press_next = true  # hook them: they are yanked in, and so is the bot
					_hold_until = s.now + 0.9
			elif s.target == null and s.route_left > 16.0:
				var hook: Vector3 = _hook_point(me, eye)
				if hook != Vector3.INF:
					_ask_look(hook, s.now, 0.9)
		"phantom":
			if s.target == null and s.lead != null and me.slots.phasing <= 0.0:
				var flat: float = Vector2(s.lead.last_pos.x - eye.x, s.lead.last_pos.z - eye.z).length()
				if flat < t.phantom_near and absf(s.lead.last_pos.y - me.global_position.y) < 1.5 and s.route_left > flat * t.phantom_detour:
					_press_next = true
					straight_to = s.lead.last_pos
					go_straight_until = s.now + 2.4
		"magnet":
			if s.mate_in_trouble != null and eye.distance_to(s.mate_in_trouble.global_position) > 12.0:
				_ask_look(s.mate_in_trouble.global_position + Vector3(0.0, 1.1, 0.0), s.now, 0.8)
		"interlink":
			if not me.slots.link_on and (s.target != null or s.lead != null):
				var mate: Player = _nearest_mate(s, eye, 30.0)
				if mate != null:
					_ask_look(mate.global_position + Vector3(0.0, 1.1, 0.0), s.now, 0.8)


## Robots about: the abilities that get it out from under them. True when the rules for players
## shouldn't be asked as well.
func _vs_robots(s: Situation, eye: Vector3) -> bool:
	var close: bool = s.robot_near < robot_t.escape_range
	match id_of(s.me):
		"warp":
			_press_next = s.running and close and s.straight_ahead > t.warp_gap_min
			return true
		"bubble":
			_press_next = close and s.hurt_ago < t.bubble_hurt_window
			return true
		"hider":  # cloaked, robots lose it
			_press_next = s.me.slots.invis_t <= 0.0 and (close or s.running) and s.hp < t.bubble_hp
			return true
		"rocket_jump":
			if close and not s.me.slots.rocket_armed and s.me.motor.on_floor_now():
				_press_next = true
				_jump_at = s.now + 0.12
			return true
		"grapple":
			if s.me.slots.grapple_state == AbilitySlots.GrappleState.NONE and s.running:
				var hook: Vector3 = _hook_point(s.me, eye)
				if hook != Vector3.INF:
					_ask_look(hook, s.now, 0.6)
			return true
		"phantom":
			return true
	return false


func _ask_look(point: Vector3, now: float, for_s: float) -> void:
	look_at = point
	look_until = now + for_s
	_pending = true


## An enemy with a bat or shotgun is on top of the bot.
static func _rushed(s: Situation) -> bool:
	return s.target != null and BotGun.rushes(s.target.weapon_id()) \
			and s.me.global_position.distance_to(s.target.last_pos) < 6.0


func _nearest_mate(s: Situation, eye: Vector3, reach: float) -> Player:
	var best: Player = null
	var best_d: float = reach
	var space: PhysicsDirectSpaceState3D = s.me.get_world_3d().direct_space_state
	for m: Player in s.teammates:
		var d: float = eye.distance_to(m.global_position)
		if d < best_d and BotSenses.clear_line(eye, m, space, [s.me.get_rid()]):
			best = m
			best_d = d
	return best


## A wall to hook, ahead and above the way the bot is going (INF when there is none in reach).
func _hook_point(me: Player, eye: Vector3) -> Vector3:
	var fwd: Vector3 = Vector3(me.velocity.x, 0.0, me.velocity.z)
	if fwd.length() < 2.0:
		return Vector3.INF
	var grapple: GrappleAbility = me.slots.active as GrappleAbility
	var reach: float = grapple.reach if grapple != null else 27.0
	var dir: Vector3 = (fwd.normalized() + Vector3.UP * 0.28).normalized()
	var q := PhysicsRayQueryParameters3D.create(eye, eye + dir * (reach - 1.0), Combat.MASK_WALLS, [me.get_rid()])
	var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or eye.distance_to(hit.position) < t.grapple_min:
		return Vector3.INF
	return hit.position
