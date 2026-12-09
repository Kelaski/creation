class_name ScrapyardMatch
extends Node
## Scrapyard's run (docs/decisions/2026-12-07-scrapyard-mode.md): a short break, then waves of
## robots coming in at the edge gates, a BREAK of break_seconds after each cleared wave, until
## everyone is dead at once. The server runs it all: it bakes ScrapyardNav, spawns robots through
## RobotSwarm (never more than ROBOT_CAP alive; the rest of the wave queues at the gates), points
## each robot at the nearest living player, and counts kills. Players' games get the phase, wave
## and robots left. Outside netfox rollback. Same node path on every game.

## The phase or wave changed (every game).
signal phase_changed(phase: int, wave: int)
## Server: a wave was cleared.
signal wave_cleared(wave: int)
## Robots left in the wave (alive and queued) changed (every game).
signal robots_left_changed(left: int)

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

## Break between waves (s) and before the first (s).
@export var break_seconds: float = 10.0
@export var first_break_seconds: float = 5.0
@export var waves: ScrapyardWaves = ScrapyardWaves.new()

## Server: the arena the run is on (its collision is baked into the routes; its streets' gates are
## the robots' entry points).
var arena: Arena
## Server: the living players' feet, peer id -> position. The map fills it from its players.
var players: Callable = func() -> Dictionary: return {}
## Server: how many players the run is for (wave sizes). Default: the living ones, at least 1.
var player_count: Callable = func() -> int: return maxi((players.call() as Dictionary).size(), 1)

var phase: Phase = Phase.IDLE
var wave: int = 0
## Robots in this wave, and how many have come in so far (server).
var wave_total: int = 0
var spawned_this_wave: int = 0
var swarm: RobotSwarm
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


func _ready() -> void:
	swarm = RobotSwarm.new()
	swarm.name = "Swarm"
	add_child(swarm)
	nav = ScrapyardNav.new()
	nav.name = "Nav"
	add_child(nav)
	swarm.robot_died.connect(_on_robot_died)


func _is_server() -> bool:
	return multiplayer.multiplayer_peer == null or multiplayer.is_server()


# --- server -----------------------------------------------------------------------------------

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


## Server: the run is over (everyone died). Robots stop.
func end_run() -> void:
	_queue.clear()
	swarm.running = false
	_set_phase(Phase.OVER, 0.0)


## Server: robot `id` takes `amount` damage from peer `attacker`. True when it dies of it.
func robot_hit(id: int, attacker: int, amount: float) -> bool:
	var r: Robot = swarm.robot(id)
	if r == null or amount <= 0.0:
		return false
	r.hp -= amount
	if r.hp > 0.0:
		return false
	_kills[attacker] = _kills.get(attacker, 0) + 1
	swarm.kill(id, attacker)
	return true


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
			if _phase_t <= 0.0:
				start_wave(wave + 1)
		Phase.WAVE:
			_spawn_step(delta)
			_retarget_t -= delta
			if _retarget_t <= 0.0:
				_retarget_t = RETARGET_S
				_retarget()
			if _queue.is_empty() and swarm.alive_count() == 0:
				wave_cleared.emit(wave)
				_set_phase(Phase.BREAK, break_seconds)


func _spawn_step(delta: float) -> void:
	_spawn_t -= delta
	if _queue.is_empty() or _spawn_t > 0.0 or swarm.alive_count() >= ROBOT_CAP:
		return
	_spawn_t = SPAWN_INTERVAL
	var kind_id: StringName = _queue.pop_front()
	var r: Robot = swarm.spawn(kind_id, _entry_point())
	r.hp = r.kind.max_hp * waves.hp_mult(wave)
	spawned_this_wave += 1
	_retarget_one(r, players.call() as Dictionary)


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


func _retarget() -> void:
	var at: Dictionary = players.call() as Dictionary
	for r: Robot in swarm.robots():
		_retarget_one(r, at)


func _retarget_one(r: Robot, at: Dictionary) -> void:
	var best: float = INF
	for p: Vector3 in at.values():
		var d: float = r.global_position.distance_squared_to(p)
		if d < best:
			best = d
			r.target = p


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


@rpc("authority", "call_remote", "reliable")
func _ev_left(left: int) -> void:
	_left = left
	robots_left_changed.emit(left)
