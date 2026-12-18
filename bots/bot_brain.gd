class_name BotBrain
extends Node
## A bot's mind (docs/decisions/2026-12-10-lobby-bots.md): a child of its Player on the host that
## fills the player's PlayerInput each tick, in place of a keyboard and mouse. It looks (BotSenses),
## picks who to fight or where to go, walks there (BotMove), turns its view like a hand on a mouse
## (BotAim), works its weapon (BotGun) and its ability (BotAbility), all within its level's human
## limits (BotSkill). Nothing here is rollback state: it runs once per fresh tick, and what it
## writes is that tick's recorded input, which replays reuse.

## It looks around and decides every THINK_TICKS ticks (31 ms at 128 Hz); hands and feet move every tick.
const THINK_TICKS: int = 4
## Roaming: goals at least this far away (m), given up after this long (s).
const ROAM_MIN: float = 14.0
const ROAM_TIME: float = 25.0

var player: Player
var combat: Combat
var nav: BotNav
var skill: BotSkill
var mode: BotMode = BotMode.new()
var level: String = Bots.DEFAULT_LEVEL

var aim: BotAim = BotAim.new()
var senses: BotSenses = BotSenses.new()
var move: BotMove = BotMove.new()
var gun: BotGun = BotGun.new()
var ability: BotAbility = BotAbility.new()
var rng: RandomNumberGenerator = RandomNumberGenerator.new()

var target: BotSenses.Contact  ## the enemy in view being fought
var lead: BotSenses.Contact  ## the freshest lead on one out of view
var hp: float = 1.0  ## share of full health
var hurt_at: float = -1.0e9
var retreating: bool = false

var _id: int = 0
var _phase: int = 0
var _was_alive: bool = false
var _lost: BotSenses.Contact  ## the target just lost...
var _lost_at: float = -1.0e9  ## ...and when
var _lost_clear: bool = false  ## the line to where they were is open (worth firing along)
var _roam_until: float = 0.0
var _has_roam: bool = false
var _glance_next: float = 0.0
var _glance_until: float = 0.0
var _glance_at: Vector3 = Vector3.ZERO
var _fire_was: bool = false
var _reload_was: bool = false
var _counter: Dictionary[int, bool] = {}  ## enemy id -> plays the counter to them (rolled once per life of theirs)
var _target_clear: bool = false
var _now: float = 0.0
var _keys: Vector2 = Vector2.ZERO  ## the move keys held this tick, if decided as such (BotKite)
var robot_tactics: BotRobotTactics = BotRobotTactics.new()
var kite: BotKite = BotKite.new()  ## footwork against robots
var tactics: BotTactics = BotTactics.new()


## The tactics this bot plays by (every bot's are Bots.tactics(); the trainer gives some others).
func set_tactics(with: BotTactics) -> void:
	tactics = with
	gun.t = with
	move.t = with
	ability.t = with


## How it fights robots (every bot's are Bots.robot_tactics()).
func set_robot_tactics(with: BotRobotTactics) -> void:
	robot_tactics = with
	kite.t = with
	ability.robot_t = with


func setup(p: Player, with_combat: Combat, with_nav: BotNav, bot_level: String, with_mode: BotMode) -> void:
	player = p
	combat = with_combat
	nav = with_nav
	level = bot_level
	skill = Bots.skill(bot_level)
	set_tactics(Bots.tactics())
	set_robot_tactics(Bots.robot_tactics())
	mode = with_mode
	_id = p.input.player_id()
	_phase = _id % THINK_TICKS  # bots think on different ticks
	var seed_base: int = hash([_id, Time.get_ticks_usec()])
	for i: int in 5:
		([rng, aim.rng, senses.rng, move.rng, gun.rng] as Array[RandomNumberGenerator])[i].seed = seed_base + i * 7919
	ability.rng.seed = seed_base + 104729
	kite.rng.seed = seed_base + 224737
	kite.nav = nav
	move.nav = nav
	aim.snap(p.input.yaw, 0.0)
	p.input.driver = drive
	if combat != null:
		combat.hurt_by.connect(_on_hurt_by)


func _exit_tree() -> void:
	if combat != null and combat.hurt_by.is_connected(_on_hurt_by):
		combat.hurt_by.disconnect(_on_hurt_by)
	if player != null and player.input != null and player.input.driver == drive:
		player.input.driver = Callable()


## The tick's input (PlayerInput calls this on the host before each fresh tick).
func drive(tick: int) -> void:
	var input: PlayerInput = player.input
	var dt: float = NetworkTime.ticktime
	_now = float(tick) * dt
	var frozen: bool = player.frozen_from_tick <= tick and tick < player.frozen_until_tick
	if not player.life.alive:
		if _was_alive:
			_end_life()
		_was_alive = false
		_write_idle(input)
		return
	if not _was_alive:
		_was_alive = true
		aim.snap(input.yaw, 0.0)
		hp = 1.0
	if (tick + _phase) % THINK_TICKS == 0:
		_think(dt * float(THINK_TICKS))
	_act(dt, frozen)
	_write(input, frozen)


# ---- Thinking (a few times a second)

func _think(dt: float) -> void:
	var eye: Vector3 = player.motor.eye_position()
	var look: Vector3 = _look_dir()
	var enemies: Array[Player] = _others(false)
	senses.update(player, look, enemies, _now, dt, skill, target != null)
	if _team_uav():
		for p: Player in enemies:
			senses.reveal(p, _now)  # a UAV shows everyone through walls
	mode.reveal(self, _now)
	var robots: Array[Robot] = mode.robots()
	senses.update_robots(player, look, robots, _now, dt, skill, target != null)
	if not robots.is_empty() and _team_uav():
		for c: BotSenses.Contact in senses.contacts.values():
			if c.is_robot() and c.alive() and not c.visible:
				c.last_pos = c.robot.global_position
				c.last_time = _now
	var full: float = combat.max_hp_of(player) if combat != null else 100.0
	var now_hp: float = clampf((combat.hp_of(_id) if combat != null else full) / maxf(full, 1.0), 0.0, 1.0)
	if now_hp < hp - 0.001:
		hurt_at = _now
	hp = now_hp
	var was: BotSenses.Contact = target
	var fought: int = target.id if target != null else 0
	target = senses.best_target(eye, look, fought) if robots.is_empty() else senses.best_robot(eye, look, fought, robot_tactics)
	var first: int = mode.priority_enemy(self)
	if first != 0 and senses.contacts.has(first) and senses.contacts[first].visible:
		target = senses.contacts[first]
	if was != null and target == null and senses.contacts.has(was.id):
		_lost = was
		_lost_at = _now
	if target != null:
		_target_clear = true
		if not _counter.has(target.id):
			_counter[target.id] = rng.randf() < skill.counter_use
	if _lost != null and _now - _lost_at < tactics.suppress_time:
		var spot: Vector3 = _lost.last_pos + Vector3(0.0, BotSenses.CHEST, 0.0)
		var q := PhysicsRayQueryParameters3D.create(eye, spot, BotSenses.SIGHT_MASK, [player.get_rid()])
		_lost_clear = player.get_world_3d().direct_space_state.intersect_ray(q).is_empty()
	lead = senses.best_lead(player.global_position, _now, skill)
	retreating = target != null and hp < tactics.retreat_hp and _counter.get(target.id, false) \
			and not BotGun.rushes(player.weapon.weapon_id)
	if robots.is_empty():
		kite.reset()
		_pick_goal()
	else:
		retreating = false
		_mind_robots()
	ability.think(_situation())


## Robots about: footwork and running are BotKite's; with none in view it goes on as ever, toward
## the last one it knows of.
func _mind_robots() -> void:
	var known: Array[BotSenses.Contact] = []
	known.assign(senses.contacts.values())
	var run_to: Vector3 = kite.think(player, known, target, robot_tactics.want_range(player.weapon.weapon_id), hp, _others(true), aim.yaw, _now)
	if run_to != Vector3.INF:
		move.set_goal(player.global_position, run_to, _now, 0.0)
		_has_roam = false
	elif not kite.running:
		_pick_goal()


## Where to go when not fighting: the mode's objective, a lead on an enemy, or a wander.
func _pick_goal() -> void:
	var pos: Vector3 = player.global_position
	if nav == null or not nav.is_ready():
		move.clear()
		return
	if target != null and not mode.keep_moving(self):
		return  # fighting: BotMove.fight decides the footwork
	var objective: Vector3 = mode.objective(self, _now)
	var chase: bool = lead != null and not (objective != Vector3.INF and mode.objective_first(self))
	if chase:
		move.set_goal(pos, lead.last_pos, _now)
		if move.arrived(pos, 2.5) or move.gave_up:
			lead.last_time = -1.0e9  # looked: nobody here any more
			move.clear()
		_has_roam = false
		return
	if objective != Vector3.INF:
		move.set_goal(pos, objective, _now)
		_has_roam = false
		return
	if not _has_roam or _now > _roam_until or move.gave_up or move.arrived(pos, 2.0):
		for i: int in 6:
			var at: Vector3 = nav.random_mainland_point()
			if at.distance_to(pos) >= ROAM_MIN or i == 5:
				move.set_goal(pos, at, _now, 0.0)
				break
		_has_roam = true
		_roam_until = _now + ROAM_TIME


func _situation() -> BotAbility.Situation:
	var s := BotAbility.Situation.new()
	s.me = player
	s.now = _now
	s.skill = skill
	s.target = target
	s.lead = lead
	s.hp = hp
	s.hurt_ago = _now - hurt_at
	s.route_left = move.distance_left(player.global_position)
	s.straight_ahead = _straight_ahead()
	s.stuck = move.gave_up
	s.retreating = retreating
	s.teammates = _others(true)
	s.mate_in_trouble = mode.mate_in_trouble(self)
	s.nav = nav
	s.robot_near = kite.nearest
	s.running = kite.running
	return s


## Meters of open, walkable ground straight ahead along the view (a Warp's worth, at most).
func _straight_ahead() -> float:
	if target != null or not move.has_goal or nav == null:
		return 0.0
	var fwd: Vector3 = Vector3(move.wish.x, 0.0, move.wish.z)
	if fwd.length() < 0.5 or rad_to_deg(_look_dir().angle_to(fwd)) > 12.0:
		return 0.0
	var eye: Vector3 = player.motor.eye_position()
	var reach: float = 14.0
	var q := PhysicsRayQueryParameters3D.create(eye, eye + fwd.normalized() * reach, BotSenses.SIGHT_MASK, [player.get_rid()])
	var hit: Dictionary = player.get_world_3d().direct_space_state.intersect_ray(q)
	var open: float = reach if hit.is_empty() else eye.distance_to(hit.position)
	var land: Vector3 = player.global_position + fwd.normalized() * minf(open, 10.0)
	return open if nav.walkable(land, 1.0) else 0.0


## Travel with the bat: a swing down a clear straight of the route is a dash (people swing on
## cooldown to build and keep the speed their hits need). Only with the view along the run.
func _bat_dash(eye: Vector3, look_point: Vector3, live: bool) -> void:
	if not live or not skill.slides or player.weapon.weapon_id != "bat" or player.weapon.fire_cd > 0.0 or player.weapon.swing_t > 0.0:
		return
	if move.run_ahead < tactics.bat_dash_run or move.escape != Vector3.INF or _now < ability.look_until:
		return
	var a: Vector2 = BotGun.angles_to(eye, look_point)
	if aim.error_deg(a.x, a.y) < 15.0 and absf(rad_to_deg(aim.pitch)) < 12.0:
		gun.fire = true


# ---- Acting (every tick)

func _act(dt: float, frozen: bool) -> void:
	_keys = Vector2.ZERO
	var eye: Vector3 = player.motor.eye_position()
	var look_point: Vector3 = Vector3.INF
	var steady: float = 0.35
	var target_speed: float = 0.0
	var live: bool = combat == null or combat.rules.combat_live()
	if target != null and not target.alive():
		target = null
	if kite.running and move.has_goal and not move.gave_up:
		look_point = move.travel(player, _now, dt, skill)  # back turned: no shooting
		gun.decide(player, false, 0.0, 0.0, false, true, false, _now, dt, skill)
	elif target != null and target.is_robot():
		look_point = _fight_robot(eye, dt, live)
		steady = 1.0
	elif target != null:
		var p: Player = target.player
		var ap: Vector3 = gun.aim_point(player, target, _now, skill)
		var dist: float = eye.distance_to(target.last_pos + Vector3(0.0, BotSenses.CHEST, 0.0))
		target_speed = rad_to_deg(_across(target.last_vel - player.velocity, target.last_pos - player.global_position) / maxf(dist, 1.0))
		if mode.keep_moving(self):
			move.travel(player, _now, dt, skill)
		else:
			move.fight(player, target.last_pos, _fight_range(p), _now, dt, skill, _rush(p, dist))
		look_point = ap
		steady = 1.0
		var a: Vector2 = BotGun.angles_to(eye, ap)
		gun.decide(player, true, aim.error_deg(a.x, a.y), dist, _target_clear, not live or _hold_fire(p, dist),
				aim.flicking(), _now, dt, skill)
	elif _lost != null and not _lost.is_robot() and _now - _lost_at < tactics.suppress_time * (0.5 + skill.counter_use) and _lost.alive():
		# Lost them (a corner, a cloak, a Warp): keep on where they were going for a moment.
		var guess: Vector3 = _lost.last_pos + _lost.last_vel * minf(_now - _lost_at, 0.3)
		var ap: Vector3 = guess + Vector3(0.0, BotSenses.CHEST, 0.0)
		var dist: float = eye.distance_to(ap)
		move.fight(player, guess, gun.want_range(player.weapon.weapon_id), _now, dt, skill, false)
		look_point = ap
		steady = 1.0
		var a: Vector2 = BotGun.angles_to(eye, ap)
		gun.decide(player, true, aim.error_deg(a.x, a.y), dist, _lost_clear and live, false, aim.flicking(), _now, dt, skill)
	else:
		look_point = move.travel(player, _now, dt, skill)
		look_point = _glance(look_point, eye)
		gun.decide(player, false, 0.0, 0.0, false, true, false, _now, dt, skill)
		_bat_dash(eye, look_point, live)
	if _now < ability.go_straight_until:  # Phantom: straight through the wall at them
		var d: Vector3 = ability.straight_to - player.global_position
		d.y = 0.0
		if d.length() > 1.0:
			move.wish = d.normalized()
	if _now < ability.look_until:
		look_point = ability.look_at
		steady = 0.5
	var want: Vector2 = BotGun.angles_to(eye, look_point)
	aim.step(want.x, want.y, dt, skill, target_speed, steady)
	var look_off: Vector2 = BotGun.angles_to(eye, ability.look_at)
	ability.tick(player, _now, aim.error_deg(look_off.x, look_off.y))
	if frozen:
		move.wish = Vector3.ZERO


## One tick of shooting the robot it fights while keeping clear of them all. Returns where to look.
func _fight_robot(eye: Vector3, dt: float, live: bool) -> Vector3:
	var ap: Vector3 = gun.aim_point(player, target, _now, skill)
	var feet: Vector3 = target.last_pos
	var dist: float = eye.distance_to(feet + Vector3(0.0, target.chest(), 0.0))
	var bat: bool = player.weapon.weapon_id == "bat"
	if bat:  # the approach, slide, hop and swing it has for players
		move.fight(player, feet, 1.5, _now, dt, skill, true)
		if player.weapon.fire_cd > 0.0 and player.weapon.swing_t <= 0.0 and kite.nearest < robot_tactics.crowd_range:
			move.wish = move.wish.lerp(kite.step, robot_tactics.bat_back_off)
	else:
		move.hold(kite.step)
		_keys = kite.keys
		if kite.nearest < robot_tactics.jump_range and player.motor.on_floor_now() and rng.randf() < 4.0 * dt:
			move.jump = true
	var a: Vector2 = BotGun.angles_to(eye, ap)
	gun.decide(player, true, aim.error_deg(a.x, a.y), dist, _target_clear, not live, aim.flicking(), _now, dt, skill)
	return ap


## Looking around while traveling: mostly down the route, with glances toward a lead or to the
## sides (a person checks corners; it also lets a limited field of view catch things).
func _glance(ahead: Vector3, eye: Vector3) -> Vector3:
	if _now < _glance_until:
		return _glance_at
	if _now < _glance_next:
		return ahead
	_glance_next = _now + rng.randf_range(1.8, 4.5)
	_glance_until = _now + rng.randf_range(0.35, 0.8)
	if lead != null and rng.randf() < 0.7:
		_glance_at = lead.last_pos + Vector3(0.0, BotSenses.CHEST, 0.0)
	else:
		var dir: Vector3 = (ahead - eye).normalized().rotated(Vector3.UP, deg_to_rad(rng.randf_range(45.0, 110.0)) * (1.0 if rng.randf() < 0.5 else -1.0))
		_glance_at = eye + dir * 10.0
	return _glance_at


## The range to fight `p` at: the weapon's own, moved by the counter to theirs.
func _fight_range(p: Player) -> float:
	var mine: String = player.weapon.weapon_id
	var r: float = gun.want_range(mine)
	if not _counter.get(p.input.player_id(), false):
		return r
	match p.weapon.weapon_id:
		"bat":
			r = maxf(r, tactics.vs_bat_range) if mine != "bat" else r  # keep a bat at arm's length
		"shotgun":
			r = maxf(r, tactics.vs_shotgun_range) if not BotGun.rushes(mine) else r  # out of a shotgun's range
		"sniper":
			r = minf(r, tactics.vs_sniper_range) if mine != "sniper" else r  # crowd a sniper
	if retreating:
		r += tactics.retreat_range
	return r


func _rush(p: Player, dist: float) -> bool:
	var mine: String = player.weapon.weapon_id
	if mine == "bat":
		return true
	return mine == "shotgun" and dist > gun.want_range(mine) * 1.3


## Reasons to keep the finger off the trigger: their Bubble with a slow gun (wait it out rather
## than waste the shot), spawn protection (shots do nothing), and an ambush while cloaked.
func _hold_fire(p: Player, dist: float) -> bool:
	if p.life.is_protected():
		return true
	var mine: String = player.weapon.weapon_id
	if _counter.get(p.input.player_id(), false) and combat != null and combat.bubble_up(p.input.player_id()) \
			and (mine == "sniper" or mine == "gl"):
		return true
	if player.slots.invis_t > 0.0 and dist > maxf(gun.want_range(mine), 6.0) * 1.2 and _now - hurt_at > 1.0:
		return true  # cloaked: get close before giving it away
	return false


# ---- Writing the input

func _write(input: PlayerInput, frozen: bool) -> void:
	var local: Vector3 = Basis(Vector3.UP, aim.yaw).inverse() * move.wish
	input.move = Vector2(local.x, local.z).limit_length(1.0) if _keys == Vector2.ZERO or frozen else _keys.limit_length(1.0)
	input.yaw = aim.yaw
	input.pitch = aim.pitch
	var jump: bool = (move.jump or ability.jump) and not frozen
	input.jump_pressed = jump
	input.jump_held = jump or move.jump_hold
	input.crouch_pressed = move.slide and not frozen
	input.crouch_only_pressed = false
	input.crouch_held = false
	input.ability_pressed = ability.press and not frozen
	input.ability_held = (ability.press or ability.hold) and not frozen
	var fire: bool = gun.fire and not frozen
	input.fire_held = fire
	input.fire_pressed = fire and not _fire_was
	_fire_was = fire
	input.ads_held = gun.ads
	input.reload_pressed = gun.reload and not _reload_was
	_reload_was = gun.reload
	input.interact_pressed = move.interact


func _write_idle(input: PlayerInput) -> void:
	input.move = Vector2.ZERO
	input.jump_pressed = false
	input.jump_held = false
	input.crouch_pressed = false
	input.crouch_only_pressed = false
	input.crouch_held = false
	input.ability_pressed = false
	input.ability_held = false
	input.fire_held = false
	input.fire_pressed = false
	input.ads_held = false
	input.reload_pressed = false
	input.interact_pressed = false
	_fire_was = false
	_reload_was = false


## Died: what it knew is gone with the life (a respawn starts fresh, as a person's does).
func _end_life() -> void:
	target = null
	lead = null
	_lost = null
	_has_roam = false
	retreating = false
	senses.forget_all()
	move.clear()
	gun.reset()
	ability.reset()
	kite.reset()
	_counter.clear()


# ---- Helpers

func _look_dir() -> Vector3:
	return -(Basis(Vector3.UP, aim.yaw) * Basis(Vector3.RIGHT, aim.pitch)).z


## The living players on the bot's team (`mates`) or against it.
func _others(mates: bool) -> Array[Player]:
	var out: Array[Player] = []
	if combat == null:
		return out
	var team: int = combat.rules.team_of(_id)
	for id: int in combat.player_ids():
		if id == _id:
			continue
		var p: Player = combat.player_of(id)
		if p == null or not combat.is_alive(p):
			continue
		if (combat.rules.team_of(id) == team) == mates:
			out.append(p)
	return out


func team() -> int:
	return combat.rules.team_of(_id) if combat != null else 0


func id() -> int:
	return _id


## A UAV of the bot's side is running (its own; in a team mode, a teammate's too).
func _team_uav() -> bool:
	if player.slots.uav_t > 0.0:
		return true
	for m: Player in _others(true):
		if m.slots.uav_t > 0.0:
			return true
	return false


## The part of `v` across the line of sight `to` (m/s).
static func _across(v: Vector3, to: Vector3) -> float:
	var n: Vector3 = to.normalized() if to.length() > 0.01 else Vector3.FORWARD
	return (v - n * v.dot(n)).length()


func _on_hurt_by(victim: int, attacker: int) -> void:
	if victim != _id or attacker == _id or combat == null:
		return
	hurt_at = _now
	var a: Player = combat.player_of(attacker)
	if a != null and combat.rules.team_of(attacker) != combat.rules.team_of(_id):
		senses.note_hurt_by(a, _now)
		if target == null:  # turn to where it came from (the damage arrow people get)
			_glance_at = a.global_position + Vector3(0.0, BotSenses.CHEST, 0.0)
			_glance_until = _now + 1.0
