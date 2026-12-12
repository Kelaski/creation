extends Node
## One bot-only Scrapyard run, for training and checks (docs/decisions/2026-12-12-scrapyard-training.md):
## `bots` bots start at wave `wave` and play until they are all dead or `seconds` have passed. play()
## returns the numbers: robots killed, health the robots lost, health the bots lost, wave, time.

const MAP_SCENE: PackedScene = preload("res://maps/net_test.tscn")
const LOBBY_SCRIPT: GDScript = preload("res://net/lobby.gd")
const WEAPONS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]

var port: int = 29100
var seconds: float = 90.0
var wave: int = 1
var bots: int = 3
var seed_value: int = 1
var level: String = ScrapyardLevel.DEFAULT  ## the robots' difficulty
var level_set: Dictionary = {}  ## values to try in place of the level's own (ScrapyardLevel names)
var levels: Array[String] = ["hard", "medium"]
var robot_tactics: RobotTactics  ## null: the game's
var bot_tactics: BotRobotTactics  ## null: the game's

var _map: NetTestMap
var _run: ScrapyardMatch
var _kills: int = 0
var _robot_hp: float = 0.0  ## health taken off robots
var _bot_hp: float = 0.0  ## health taken off bots
var _deaths: int = 0
var _team_hits: int = 0
var _moved: float = 0.0
var _was: Dictionary[int, Vector3] = {}
var _by_weapon: Dictionary[String, Array] = {}  ## weapon -> [kills, deaths, seats]
var _weapon_of: Dictionary[int, String] = {}
var _hp_was: Dictionary[int, float] = {}
var _over: bool = false


func play() -> Dictionary:
	seed(seed_value)
	if NetSession.host(port) != OK:
		return _result(false, 0.0)
	var lobby: Node = Node.new()
	lobby.set_script(LOBBY_SCRIPT)
	lobby.set("config_path", "user://scrapyard_run_%d.cfg" % port)
	lobby.set("bans_path", "")
	lobby.set("end_seconds", 100000.0)
	lobby.set("dedicated", true)  # nobody watches: no robot views
	add_child(lobby)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var actives: Array[String] = Loadout.actives()
	var passives: Array[String] = Loadout.passives()
	var roster: Dictionary[int, Dictionary] = lobby.get("roster")
	var first: int = rng.randi() % WEAPONS.size()
	for i: int in bots:
		var id: int = Bots.FIRST_ID + i
		var weapon: String = WEAPONS[(first + i) % WEAPONS.size()]
		_weapon_of[id] = weapon
		if not _by_weapon.has(weapon):
			_by_weapon[weapon] = [0, 0, 0]
		_by_weapon[weapon][2] += 1
		roster[id] = {"name": Bots.name_of(id), "steam_id": 0, "color": i % 8, "team": 0, "weapon": weapon,
				"active": actives[rng.randi() % actives.size()], "passive": passives[rng.randi() % passives.size()],
				"in_match": true, "ready": true, "lobby_ready": true, "bot": true, "bot_level": levels[i % levels.size()]}
	lobby.set("phase", 2)  # Lobby.Phase.IN_MATCH
	_map = MAP_SCENE.instantiate() as NetTestMap
	_map.lobby = lobby
	_map.configure({"mode": "scrapyard", "kill_target": 0, "time_limit": 0, "privacy": 1, "map": "small", "robot_level": level}, roster)
	var trial: ScrapyardLevel = ScrapyardLevel.of(level)
	for key: String in level_set:
		trial.set(key, level_set[key])  # the cached resource, which the match loads too
	add_child(_map)
	_run = _map.get_node(^"ScrapyardMatch") as ScrapyardMatch
	_run.first_break_seconds = 100000.0  # until everything is ready
	_run.nav.climb_work_ms = 100.0  # nobody watches: no need to spread it thin
	_run.break_seconds = 6.0
	if robot_tactics != null:
		_run.tactics = robot_tactics
	_run.run_over.connect(func(_w: int, _k: Dictionary) -> void: _over = true)
	_run.swarm.robot_spawned.connect(func(id: int) -> void: _hp_was[id] = 0.0)
	_run.swarm.robot_died.connect(_on_robot_died)
	var ready: bool = false
	var gave_up: int = Time.get_ticks_msec() + 60000
	while not ready and Time.get_ticks_msec() < gave_up:
		await get_tree().physics_frame
		ready = _map.bots() != null and _map.bots().nav.is_ready() and _run.phase == ScrapyardMatch.Phase.BREAK \
				and not _run.nav.finding_climbs() and _map.get_node(^"Players").get_child_count() == bots
	if not ready:
		return _result(false, 0.0)
	var combat: Combat = _map.combat()
	for id: int in combat.player_ids():
		var brain: BotBrain = _map.bots().brain_of(id)
		var streams: Array[RandomNumberGenerator] = [brain.rng, brain.aim.rng, brain.senses.rng, brain.move.rng, brain.gun.rng, brain.ability.rng, brain.kite.rng]
		for i: int in streams.size():  # the same run again from the same seed, as near as can be
			streams[i].seed = hash([seed_value, id, i])
		if bot_tactics != null:
			brain.set_robot_tactics(bot_tactics)
	combat.hurt_by.connect(func(_v: int, a: int) -> void: _team_hits += int(a != 0))
	combat.died.connect(func(info: Dictionary) -> void:
		_deaths += 1
		var v: int = int(info.get("victim", 0))
		if _weapon_of.has(v):
			_by_weapon[_weapon_of[v]][1] += 1)
	_run._seed = seed_value
	_run.start_wave(wave)
	var t: float = 0.0
	while not _over and t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		_measure(combat)
		if OS.has_environment("SCRAP_TRACE") and int(t * 60.0) % 30 == 0:
			_trace(combat, t)
	return _result(true, t)


## SCRAP_TRACE=1: what each bot is up to, twice a second.
func _trace(combat: Combat, t: float) -> void:
	for id: int in combat.player_ids():
		var p: Player = combat.player_of(id)
		var b: BotBrain = _map.bots().brain_of(id)
		if p != null and b != null and combat.is_alive(p):
			print("%5.1f %s hp %.0f at %s v %.1f near %.1f %s target %s wish %s fire %s ammo %d alive %d gave_up %s" % [t, _weapon_of[id], combat.hp_of(id),
					p.global_position.snappedf(0.1), p.velocity.length(), b.kite.nearest, "RUN" if b.kite.running else "", b.target.id if b.target != null else 0,
					b.move.wish.snappedf(0.1), b.gun.fire, p.weapon.ammo, _run.swarm.alive_count(), b.move.gave_up])


func _measure(combat: Combat) -> void:
	for r: Robot in _run.swarm.robots():
		var was: float = _hp_was.get(r.id, 0.0)
		_robot_hp += maxf(0.0, was - r.hp)
		_hp_was[r.id] = r.hp
	for id: int in combat.player_ids():
		var p: Player = combat.player_of(id)
		if p == null:
			continue
		var hp: float = combat.hp_of(id) if combat.is_alive(p) else 0.0
		_bot_hp += maxf(0.0, float(_hp_was.get(-id, hp)) - hp)
		_hp_was[-id] = hp
		var step: float = p.global_position.distance_to(_was.get(id, p.global_position))
		_moved += step if step < 2.0 else 0.0
		_was[id] = p.global_position


func _on_robot_died(id: int, killer: int, _at: Vector3) -> void:
	_robot_hp += maxf(0.0, _hp_was.get(id, 0.0))
	_hp_was.erase(id)
	if killer != 0:
		_kills += 1
		if _weapon_of.has(killer):
			_by_weapon[_weapon_of[killer]][0] += 1


func _result(ok: bool, t: float) -> Dictionary:
	return {"ok": ok, "kills": _kills, "robot_hp": _robot_hp, "bot_hp": _bot_hp, "deaths": _deaths, "wave": _run.wave if _run != null else 0,
			"time": t, "wiped": _over, "team_hits": _team_hits, "moved": _moved / maxf(bots, 1.0), "weapons": _by_weapon, "seed": seed_value}
