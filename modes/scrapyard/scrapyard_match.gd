class_name ScrapyardMatch
extends Node
## Scrapyard's run (docs/decisions/2026-12-07-scrapyard-mode.md): a short break, then waves of
## robots coming in at the edge gates, a BREAK of break_seconds after each cleared wave, until
## everyone is dead at once. The server runs it all: it bakes ScrapyardNav, spawns robots through
## RobotSwarm (never more than ROBOT_CAP alive; the rest of the wave queues at the gates), gives
## each robot a player to chase (RobotChase), and counts kills. Players' games get the phase, wave
## and robots left. Outside netfox rollback. Same node path on every game.

## The phase or wave changed (every game).
signal phase_changed(phase: int, wave: int)
## Server: a wave was cleared.
signal wave_cleared(wave: int)
## Robots left in the wave (alive and queued) changed (every game).
signal robots_left_changed(left: int)
## The run is over: everyone died at once (every game). kills: peer id -> robots killed.
signal run_over(wave: int, kills: Dictionary)

enum Phase { IDLE, BREAK, WAVE, OVER }

## Robots alive at once (the build run's starting estimate, to be measured).
const ROBOT_CAP: int = 24
## Gate spawn points sit this far inside the floor's edge (m).
const GATE_INSET: float = 3.0
## One robot comes in this often (s) while the wave has some queued and room under the cap.
const SPAWN_INTERVAL: float = 0.35
## Robots spread this far (m) either side of a gate's middle.
const GATE_SPREAD: float = 2.5
## Robots pick their player again this often (s).
const RETARGET_S: float = 0.25
## A player's body is taken as this high (m) when robots reach for it.
const PLAYER_HEIGHT: float = 1.8
## The weapon name robot hits go by (kill feed, death screen).
const ROBOT_WEAPON: String = "robot"

## Break between waves (s) and before the first (s).
@export var break_seconds: float = 10.0
@export var first_break_seconds: float = 5.0
@export var waves: ScrapyardWaves = ScrapyardWaves.new()
@export var tactics: RobotTactics = RobotTactics.new()
## The difficulty (use_level).
var level: ScrapyardLevel = ScrapyardLevel.of(ScrapyardLevel.DEFAULT)

## Server: the arena the run is on (its collision is baked into the routes; its streets' gates are
## the robots' entry points).
var arena: Arena
## Server: the players' Combat (their health, hits on them, revivals). With it, `players` and
## `player_count` come from its players and robots hurt them; without it (tests), they are set.
var combat: Combat
## Server: the targets robots go after, peer id -> feet: the living players, cloaked (Hider) ones
## left out unless nobody else is left.
var players: Callable = _living_players
## Server: the way each of them looks, peer id -> flat unit vector (sneaking robots keep out of it).
var looks: Callable = _player_looks
## Server: how many players the run is for (wave sizes), at least 1.
var player_count: Callable = func() -> int: return maxi(combat.player_ids().size() if combat != null else (players.call() as Dictionary).size(), 1)

var phase: Phase = Phase.IDLE
var wave: int = 0
## Robots in this wave, and how many have come in so far (server).
var wave_total: int = 0
var spawned_this_wave: int = 0
var swarm: RobotSwarm
## Server: loadouts sent to living players in breaks (tests).
var kit_sends: int:
	get:
		return _kit.sends
var _kit := KitResupply.new()  ## server: picked loadouts, handed out in the breaks
var nav: ScrapyardNav

var _left: int = 0  ## players' games: robots left, as last told
var _phase_t: float = 0.0  ## server: seconds left in a BREAK
var _queue: Array[StringName] = []
var _spawn_t: float = 0.0
var _retarget_t: float = 0.0
var _gate_i: int = 0
var _gates: Array[Vector3] = []
var _kills: Dictionary[int, int] = {}
var _seed: int = 0
var _attack_t: Dictionary[int, float] = {}  ## server: robot id -> seconds until it can hit again


## The weapon a kind of robot's hits are reported with ("robot:heavy"): the kill feed and death
## screen name the kind from it (robot_name).
static func robot_weapon(kind_id: StringName) -> String:
	return "%s:%s" % [ROBOT_WEAPON, kind_id]


## "heavy robot" for a robot's weapon (robot_weapon), "" for anything else.
static func robot_name(weapon: String) -> String:
	if weapon == ROBOT_WEAPON:
		return "robot"
	if not weapon.begins_with(ROBOT_WEAPON + ":"):
		return ""
	return "%s robot" % weapon.substr(ROBOT_WEAPON.length() + 1).replace("_", " ")


func _ready() -> void:
	swarm = RobotSwarm.new()
	swarm.name = "Swarm"
	add_child(swarm)
	nav = ScrapyardNav.new()
	nav.name = "Nav"
	add_child(nav)
	swarm.robot_died.connect(_on_robot_died)


## Plays the run on difficulty `id` (ScrapyardLevel.IDS): every game, before it starts.
func use_level(id: String) -> void:
	level = ScrapyardLevel.of(id)
	tactics = level.tactics
	waves = waves.duplicate() as ScrapyardWaves
	waves.tricks_from = level.tricks_from
	waves.runner_from = mini(waves.runner_from, level.tricks_from)


## What a hit of a robot of `kind` does on this difficulty.
func melee_damage(kind: RobotKind) -> float:
	return kind.damage * level.damage


func _is_server() -> bool:
	return multiplayer.multiplayer_peer == null or multiplayer.is_server()


# --- server -----------------------------------------------------------------------------------

## Server: hooks the run into Combat: robots become its targets, deaths are watched for a wipe.
func use_combat(c: Combat) -> void:
	combat = c
	combat.targets = ScrapyardTargets.new(self)
	combat.died.connect(_on_player_died)


## Server: bakes the routes and starts the run with the first break.
func start() -> void:
	_seed = randi()
	if arena != null:
		nav.bake(arena)
		_gates = ScrapyardNav.gate_points(arena, GATE_INSET)
	if _gates.is_empty():
		push_warning("ScrapyardMatch: no gates on this map; robots come in at the center")
		_gates = [Vector3.ZERO]
	swarm.nav = nav
	wave = 0
	_kills.clear()
	_set_phase(Phase.BREAK, first_break_seconds)


## Server: starts wave `n` now (the queue fills; robots come in over the next seconds).
func start_wave(n: int) -> void:
	wave = n
	var count: int = player_count.call() as int
	_queue = waves.mix(n, count, _seed)
	wave_total = _queue.size()
	spawned_this_wave = 0
	_spawn_t = 0.0
	_set_phase(Phase.WAVE, 0.0)
	_tell_left()


## Server: the run is over (everyone died). Robots stop; every game hears the wave and kills.
func end_run() -> void:
	_queue.clear()
	swarm.running = false
	_set_phase(Phase.OVER, 0.0)
	if multiplayer.multiplayer_peer != null and not multiplayer.get_peers().is_empty():
		_ev_run_over.rpc(wave, _kills)
	run_over.emit(wave, kills())


## Server: robot `id` takes `amount` damage from peer `attacker`. True when it dies of it. The
## attacker's game gets a hit marker.
func robot_hit(id: int, attacker: int, amount: float, head: bool = false) -> bool:
	var r: Robot = swarm.robot(id)
	if r == null or amount <= 0.0 or phase == Phase.OVER:
		return false
	r.hp -= amount
	r.chase.hurt(attacker)
	if r.tricks:
		var from: Dictionary = players.call() as Dictionary
		if from.has(attacker):
			r.dodge.shot(r, from[attacker])
	r.flank.hurt()
	var dead: bool = r.hp <= 0.0
	_confirm_hit(attacker, id, amount, head, dead)
	if not dead:
		return false
	_kills[attacker] = _kills.get(attacker, 0) + 1
	if combat != null:
		combat.credit_kill(attacker, "robot@%d" % id)
	_attack_t.erase(id)
	swarm.kill(id, attacker)
	return true


func _confirm_hit(attacker: int, id: int, amount: float, head: bool, dead: bool) -> void:
	if attacker == 0:
		return
	if multiplayer.multiplayer_peer == null or attacker == multiplayer.get_unique_id():
		_ev_hit.call(id, amount, head, dead)
	elif attacker in multiplayer.get_peers():
		_ev_hit.rpc_id(attacker, id, amount, head, dead)


func kills_of(id: int) -> int:
	return _kills.get(id, 0)


func kills() -> Dictionary[int, int]:
	return _kills.duplicate()


## Robots still to kill this wave: alive and queued (players' games: as last told).
func robots_left() -> int:
	return _queue.size() + swarm.alive_count() if _is_server() else _left


## Seconds left in a break (server).
func break_left() -> float:
	return _phase_t


## Server: a joiner's game gets the run's state and every robot.
func send_snapshot_to(peer: int) -> void:
	_ev_phase.rpc_id(peer, phase, wave, _phase_t)
	_ev_left.rpc_id(peer, robots_left())
	swarm.send_snapshot_to(peer)


func _physics_process(delta: float) -> void:
	if not _is_server():
		return
	match phase:
		Phase.BREAK:
			_phase_t -= delta
			_retarget_t -= delta
			if _retarget_t <= 0.0:
				_retarget_t = RETARGET_S
				if combat != null:
					_kit.step(combat)
			if _phase_t <= 0.0 and not nav.finding_climbs():  # (on a slow computer wave 1 waits for them)
				start_wave(wave + 1)
		Phase.WAVE:
			_spawn_step(delta)
			_melee(delta)
			_retarget_t -= delta
			if _retarget_t <= 0.0:
				_retarget_t = RETARGET_S
				retarget(RETARGET_S)
			if _queue.is_empty() and swarm.alive_count() == 0:
				wave_cleared.emit(wave)
				_set_phase(Phase.BREAK, break_seconds)
				_revive()


func _spawn_step(delta: float) -> void:
	_spawn_t -= delta
	if _queue.is_empty() or _spawn_t > 0.0 or swarm.alive_count() >= mini(level.alive_cap, ROBOT_CAP):
		return
	_spawn_t = SPAWN_INTERVAL
	var kind_id: StringName = _queue.pop_front()
	var r: Robot = swarm.spawn(kind_id, _entry_point())
	r.hp = r.kind.max_hp * waves.hp_mult(wave) * level.health
	r.tactics = tactics
	r.tricks = r.kind.tricky and wave >= waves.tricks_from
	if r.tricks:
		r.flank.begin()
	spawned_this_wave += 1
	retarget(0.0)


## A gate out of the players' view when there is one (the next such in turn), spread along it.
func _entry_point() -> Vector3:
	var enemies: Array[Vector3] = []
	for p: Vector3 in (players.call() as Dictionary).values():
		enemies.append(p + Vector3.UP * 1.5)
	var space: PhysicsDirectSpaceState3D = nav.get_viewport().find_world_3d().direct_space_state if nav.is_inside_tree() else null
	var pick: int = -1
	for k: int in _gates.size():
		var i: int = (_gate_i + k) % _gates.size()
		if enemies.is_empty() or not FfaSpawns.seen(_gates[i] + Vector3.UP * 1.0, enemies, space):
			pick = i
			break
	if pick < 0:
		pick = _gate_i % _gates.size()
	_gate_i = pick + 1
	var g: Vector3 = _gates[pick]
	var side: Vector3 = Vector3(-g.z, 0.0, g.x).normalized() if Vector2(g.x, g.z).length() > 0.1 else Vector3.RIGHT
	return g + side * randf_range(-GATE_SPREAD, GATE_SPREAD) + Vector3.UP * 0.1


## Server: every robot's player, `delta` seconds on from the last time (RobotChase), and where that
## player stands now.
func retarget(delta: float) -> void:
	var at: Dictionary = players.call() as Dictionary
	var look: Dictionary = looks.call() as Dictionary
	var robots: Array[Robot] = swarm.robots()
	var loads: Dictionary[int, int] = {}
	for r: Robot in robots:
		loads[r.chase.id] = loads.get(r.chase.id, 0) + 1
	for r: Robot in robots:
		var was: int = r.chase.id
		r.chase.patient = r.flank.act == Robot.Act.SNEAK
		r.chase.step(delta, r.global_position, at, loads, tactics)
		if r.chase.id != was:
			loads[was] -= 1
			loads[r.chase.id] = loads.get(r.chase.id, 0) + 1
		if at.has(r.chase.id):
			r.target = at[r.chase.id]
			r.flank.look = look.get(r.chase.id, Vector3.ZERO)
	RobotRing.place(robots, tactics)


## Server: the living players' feet; cloaked ones only when nobody else is left.
func _living_players() -> Dictionary:
	var seen: Dictionary = {}
	var cloaked: Dictionary = {}
	if combat == null:
		return seen
	for id: int in combat.player_ids():
		var p: Player = combat.player_of(id)
		if p == null or not combat.is_alive(p):
			continue
		if p.slots.invis_t > 0.0:
			cloaked[id] = p.global_position
		else:
			seen[id] = p.global_position
	return seen if not seen.is_empty() else cloaked


func _player_looks() -> Dictionary:
	var out: Dictionary = {}
	if combat == null:
		return out
	for id: int in combat.player_ids():
		var p: Player = combat.player_of(id)
		if p != null:
			out[id] = (p.seen_aim_dir() * Vector3(1, 0, 1)).normalized()
	return out


## Server: robots next to a living player hit them, each at its kind's pace. Bubble soaks it,
## Interlink shares it (Combat.hurt).
func _melee(delta: float) -> void:
	if combat == null:
		return
	var bodies: Dictionary = {}
	for id: int in combat.player_ids():
		var p: Player = combat.player_of(id)
		if p != null and combat.is_alive(p):
			bodies[id] = p.global_position
	for r: Robot in swarm.robots():
		var t: float = _attack_t.get(r.id, 0.0) - delta
		_attack_t[r.id] = t
		if t > 0.0:
			continue
		var at: Vector3 = r.global_position
		for id: int in bodies:
			var feet: Vector3 = bodies[id]
			var flat: float = Vector2(feet.x - at.x, feet.z - at.z).length()
			var over: bool = feet.y + PLAYER_HEIGHT > at.y and feet.y < at.y + r.kind.height
			if flat <= r.kind.reach and over:
				combat.hurt(id, 0, melee_damage(r.kind), false, robot_weapon(r.kind.id))
				_attack_t[r.id] = r.kind.attack_interval
				break


## Server, a wave cleared: the dead come back at a spawn, everyone's health refills, and the
## loadout a dead player picked starts now (Combat.round_reset), announced ahead as respawns are.
func _revive() -> void:
	if combat == null:
		return
	var spawns: Dictionary[int, Vector3] = {}
	for id: int in combat.player_ids():
		var p: Player = combat.player_of(id)
		if p != null and not combat.is_alive(p):
			spawns[id] = combat.find_spawn(id)
	var tick: int = int(combat.now_tick.call()) + Combat.respawn_lead()
	combat.round_reset(spawns, tick, "wave@%d" % wave)
	for id: int in combat.player_ids():
		if not spawns.has(id) and not combat.resupply(id, tick, "supply@%d" % wave).is_empty():
			_kit.note_sent(id, tick)


## Whether a player may change their loadout now while alive (the lobby's gate and Main's
## loadout screen): during a break. The pick starts within RETARGET_S, where they stand.
func loadout_open() -> bool:
	return phase == Phase.BREAK


## Server: a player died. Everyone dead at once ends the run.
func _on_player_died(_info: Dictionary) -> void:
	if not _is_server() or combat == null or phase == Phase.OVER or phase == Phase.IDLE:
		return
	for id: int in combat.player_ids():
		var p: Player = combat.player_of(id)
		if p != null and combat.is_alive(p):
			return
	end_run()


func _on_robot_died(_id: int, _killer: int, _at: Vector3) -> void:
	if _is_server():
		_tell_left()


func _set_phase(p: Phase, seconds: float) -> void:
	phase = p
	_phase_t = seconds
	if multiplayer.multiplayer_peer != null and not multiplayer.get_peers().is_empty():
		_ev_phase.rpc(p, wave, seconds)
	phase_changed.emit(p, wave)


func _tell_left() -> void:
	var left: int = robots_left()
	if multiplayer.multiplayer_peer != null and not multiplayer.get_peers().is_empty():
		_ev_left.rpc(left)
	robots_left_changed.emit(left)


# --- players' games ---------------------------------------------------------------------------

@rpc("authority", "call_remote", "reliable")
func _ev_phase(p: int, w: int, seconds: float) -> void:
	phase = p as Phase
	wave = w
	_phase_t = seconds
	phase_changed.emit(p, w)


## The shooter's game: their shot hit robot `id` (a hit marker; a damage number).
@rpc("authority", "call_remote", "reliable")
func _ev_hit(id: int, amount: float, head: bool, dead: bool) -> void:
	var c: Combat = combat if combat != null else get_node_or_null(^"../Combat") as Combat
	if c != null:
		c.hit_confirmed.emit(-id, amount, head, dead)


@rpc("authority", "call_remote", "reliable")
func _ev_run_over(w: int, k: Dictionary) -> void:
	wave = w
	_kills.assign(k)
	phase = Phase.OVER
	run_over.emit(w, k)


@rpc("authority", "call_remote", "reliable")
func _ev_left(left: int) -> void:
	_left = left
	robots_left_changed.emit(left)
