extends Node
## Scrapyard through the real Main flow over ENet with two games, each this scene with a --role
## (tests/tools/run_net_check.sh scrapyard). Logs PASS / FAIL lines, ending with RESULT.
##   host (--role=host): picks Scrapyard in the room (the map turns small), everyone readies, Start;
##     in the first break it moves its own player up onto a roof (no stairs go there:
##     robots have to climb to it) and the joiner up onto one with stairs (robots have to open its
##     doors and take the stairs), the run's first wave starts and robots come in; it stands still
##     until the robots have killed both players, sees the end screen ("Reached wave 1") and the
##     lobby again, then quits.
##   a (--role=a): joins, readies, sees robots come in as views at the map's gates, shoots one dead
##     with the rifle (a kill hit marker), stands still until the robots get it too, and checks
##     what it saw: the views moved, one climbed, and each death landed where its view was shown.
##     Then the end screen and the lobby, and the menu when the host quits.

const Places := preload("res://tests/headless/robot_places.gd")
const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const WATCHDOG_S: float = 140.0
const END_SECONDS: float = 2.0
const START_TIMEOUT: float = 5.0
const CHEST: float = 0.9  ## m above a robot's feet that a aims at
const FIRE_EVERY: int = 6  ## a: ticks between trigger presses

var _role: String = ""
var _log: FileAccess
var _failed: int = 0
var _done: bool = false
var _main: Main
var _robot_kills: int = 0  ## a: kill hit markers on robots
var _end_text: String = ""
var _seen: Dictionary[int, Dictionary] = {}  ## a: view id -> {first, last, moved, climb_from, climbed, speed}
var _deaths: int = 0
var _deaths_ok: int = 0
## A death lands within this of where the view was last shown (m per m/s of speed, plus m).
const DEATH_LAG_S: float = RobotSwarm.INTERP_DELAY + 2.0 / RobotSwarm.SEND_HZ + 0.1
const DEATH_MARGIN: float = 0.75
const CLIMB_GAIN: float = 2.0


func _ready() -> void:
	var path: String = "scrapyard_net_check.log"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--role="):
			_role = arg.substr(7)
		elif arg.begins_with("--log="):
			path = arg.substr(6)
	_log = FileAccess.open(path, FileAccess.WRITE)
	get_tree().create_timer(WATCHDOG_S).timeout.connect(func() -> void:
		_check(false, "finished within %d s" % int(WATCHDOG_S))
		_finish())
	Lobby.end_seconds = END_SECONDS
	Lobby.start_timeout = START_TIMEOUT
	_main = MAIN_SCENE.instantiate() as Main
	add_child(_main)
	Lobby.match_over.connect(func(text: String) -> void: _end_text = text)
	match _role:
		"host":
			await _run_host()
		"a":
			await _run_a()
		_:
			_check(false, "a known --role (host or a): '%s'" % _role)
	_finish()


func _line(text: String) -> void:
	print(text)
	if _log != null:
		_log.store_line(text)
		_log.flush()


func _check(ok: bool, what: String) -> void:
	_line("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _until(cond: Callable, seconds: float) -> bool:
	var deadline: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	return cond.call()


func _finish() -> void:
	if _done:
		return
	_done = true
	_line("RESULT %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))
	if _log != null:
		_log.close()
		_log = null
	get_tree().quit(0 if _failed == 0 else 1)


func _match() -> Node:
	return _main.get_node_or_null(^"Match")


func _scrap() -> ScrapyardMatch:
	var m: Node = _match()
	return m.get_node_or_null(^"ScrapyardMatch") as ScrapyardMatch if m != null and m.is_inside_tree() else null


func _player(id: int) -> Player:
	var m: Node = _match()
	if m == null or not m.is_inside_tree():
		return null
	return m.get_node(^"Players").get_node_or_null(str(id)) as Player


func _room() -> LobbyRoom:
	return _main.current_screen() as LobbyRoom


func _in_lobby_room(rows: int) -> bool:
	var room: LobbyRoom = _room()
	return room != null and Lobby.roster.size() == rows and room.row_count() == rows


func _back_in_lobby() -> bool:
	return _match() == null and _room() != null and Lobby.phase == Lobby.Phase.LOBBY


## Stands still with no input (the script owns it now).
func _stand(p: Player) -> void:
	p.input.set_process(false)
	p.input._latch(false, false, false, false, Vector2.ZERO, false, false)


func _run_host() -> void:
	var ok: bool = await _until(func() -> bool: return _in_lobby_room(2), 30.0)
	_check(ok, "1. host: lobby room with 2 names")
	if not ok:
		return
	(_room().get_node(^"%Large") as Button).button_pressed = true
	(_room().find_child("Scrapyard", true, false) as Button).button_pressed = true
	_check(Lobby.settings["mode"] == "scrapyard" and Lobby.settings["map"] == "small", "1. host: Scrapyard picked from the room; the map turns small (%s, %s)" % [Lobby.settings["mode"], Lobby.settings["map"]])
	_check((_room().get_node(^"%Large") as Button).disabled, "1. host: the other map sizes are off")
	(_room().get_node(^"%Ready") as Button).button_pressed = true
	ok = await _until(func() -> bool: return Lobby.ready_count() == Vector2i(2, 2), 20.0)
	_check(ok, "2. host: everyone ready")
	(_room().get_node(^"%Start") as Button).pressed.emit()
	var a: int = 0
	for id: int in Lobby.roster:
		if id != Lobby.HOST_ID:
			a = id
	ok = await _until(func() -> bool: return _player(1) != null and _player(a) != null and _scrap() != null, 30.0)
	_check(ok, "3. host: the match loads with both players and the run")
	if not ok:
		return
	_stand(_player(1))
	ok = await _until(func() -> bool: return _scrap().nav.climbs_ready(), 30.0)
	_check(ok, "3. host: the robots' climbs are found")
	var places: Places = Places.new(_match().get_node(^"Arena") as Arena, _scrap().nav)
	var climbed: Dictionary = places.climb_roof()
	var stairs: Building = places.with_stairs()
	_check(not climbed.is_empty() and stairs != null, "3. host: the map has a roof with stairs and one without")
	if climbed.is_empty() or stairs == null:
		return
	var roof: Vector3 = (climbed["at"] as Vector3) + Vector3.UP * 0.1
	var combat: Combat = _match().get_node(^"Combat") as Combat
	# The joiner stands on a roof up its building's stairs.
	var indoors: Vector3 = _scrap().nav.closest(stairs.roof_exit()) + Vector3.UP * 0.1
	var spawns: Dictionary[int, Vector3] = {1: roof, a: indoors}
	combat.round_reset(spawns, int(combat.now_tick.call()) + Combat.respawn_lead(), "test@roof")
	ok = await _until(func() -> bool: return _player(1).global_position.distance_to(roof) < 1.0, 10.0)
	_check(ok, "3. host: our player is up on the roof of %s (%s)" % [(climbed["building"] as Building).name, _player(1).global_position])
	ok = await _until(func() -> bool: return _player(a).global_position.distance_to(indoors) < 1.0, 10.0)
	_check(ok, "3. host: the joiner is up on the roof of %s (%s)" % [stairs.name, _player(a).global_position])
	ok = await _until(func() -> bool: return _scrap().phase == ScrapyardMatch.Phase.WAVE and _scrap().swarm.alive_count() > 0, 20.0)
	_check(ok, "4. host: wave 1 starts and robots come in (%d alive)" % _scrap().swarm.alive_count())
	_check(_scrap().swarm.view_count() == _scrap().swarm.alive_count(), "4. host: the host sees its robots (%d views)" % _scrap().swarm.view_count())
	_check(_scrap().nav.polygon_count() > 100, "4. host: the routes were baked (%d polygons)" % _scrap().nav.polygon_count())
	ok = await _until(func() -> bool: return _main.current_screen() is EndScreen, 120.0)
	_check(ok, "6. host: the robots get everyone: the end screen")
	_check(_end_text.begins_with("Reached wave"), "6. host: it says the wave reached ('%s')" % _end_text)
	var rows: Array[Dictionary] = Lobby.result_rows
	var a_kills: int = 0
	for r: Dictionary in rows:
		if int(r["id"]) == a:
			a_kills = int(r["kills"])
	_check(a_kills >= 1, "6. host: the results count the joiner's robot kills (%d)" % a_kills)
	ok = await _until(_back_in_lobby, 15.0)
	_check(ok, "7. host: back in the lobby")
	await get_tree().create_timer(2.0).timeout


func _run_a() -> void:
	var ok: bool = await _until(func() -> bool: return _in_lobby_room(2), 30.0)
	_check(ok, "1. a: lobby room with 2 names")
	if not ok:
		return
	(_room().get_node(^"%Ready") as Button).button_pressed = true
	ok = await _until(func() -> bool: return _player(multiplayer.get_unique_id()) != null and _scrap() != null, 40.0)
	_check(ok, "3. a: the match loads with our player and the run")
	if not ok:
		return
	var combat: Combat = _match().get_node(^"Combat") as Combat
	combat.hit_confirmed.connect(func(victim: int, _amount: float, _head: bool, kill: bool) -> void:
		if victim < 0 and kill:
			_robot_kills += 1)
	var swarm: RobotSwarm = _scrap().swarm
	swarm.robot_spawned.connect(func(id: int) -> void:
		var v: RobotView = swarm.view(id)
		if v != null:
			_seen[id] = {"first": v.global_position, "last": v.global_position, "moved": 0.0, "climb_from": INF, "climbed": 0.0, "speed": v.kind.speed})
	swarm.robot_died.connect(_on_died)
	ok = await _until(func() -> bool: return _scrap().swarm.view_count() > 0, 25.0)
	_check(ok, "4. a: robots show up (%d views)" % _scrap().swarm.view_count())
	_check(_scrap().wave == 1 and _scrap().phase == ScrapyardMatch.Phase.WAVE, "4. a: told it is wave 1 (%d)" % _scrap().wave)
	ok = await _shoot_a_robot()
	_check(ok, "5. a: shot a robot dead (kill markers %d)" % _robot_kills)
	var me: Player = _player(multiplayer.get_unique_id())
	if me != null:
		_stand(me)
	ok = await _until(func() -> bool:
		if is_instance_valid(swarm):
			_watch(swarm)
		return _main.current_screen() is EndScreen, 120.0)
	_check(ok, "6. a: the robots get everyone: the end screen")
	var gates: Array[Vector3] = ScrapyardNav.gate_points(_match().get_node(^"Arena") as Arena, ScrapyardMatch.GATE_INSET)
	var at_gate: int = 0
	var moved: int = 0
	var climbed: int = 0
	for id: int in _seen:
		var s: Dictionary = _seen[id]
		var near: float = INF
		for g: Vector3 in gates:
			near = minf(near, Vector2(g.x - s.first.x, g.z - s.first.z).length())
		if near < ScrapyardMatch.GATE_SPREAD + 1.5:
			at_gate += 1
		if float(s.moved) > 5.0:
			moved += 1
		if float(s.climbed) >= CLIMB_GAIN:
			climbed += 1
	_check(not _seen.is_empty() and at_gate == _seen.size(), "6. a: every robot came in at a gate (%d of %d)" % [at_gate, _seen.size()])
	_check(moved * 2 >= _seen.size(), "6. a: robots moved (%d of %d went 5 m or more)" % [moved, _seen.size()])
	_check(climbed >= 1, "6. a: robots climbed to the roof (%d rose %.0f m or more on a wall)" % [climbed, CLIMB_GAIN])
	_check(_deaths >= 1 and _deaths_ok == _deaths, "6. a: each death landed where its robot was shown (%d of %d)" % [_deaths_ok, _deaths])
	var hud: ScrapyardHud = _match().get_node_or_null(^"ScrapyardHud") as ScrapyardHud if _match() != null else null
	_check(hud != null and hud.wave_label.text.begins_with("REACHED WAVE"), "6. a: the bar says the wave reached ('%s')" % (hud.wave_label.text if hud != null else "no bar"))
	ok = await _until(_back_in_lobby, 15.0)
	_check(ok, "7. a: back in the lobby")
	await _until(func() -> bool: return _main.current_screen() is MainMenu, 20.0)


## a, each frame: where each view is, how far it has gone, how high it has climbed.
func _watch(swarm: RobotSwarm) -> void:
	for id: int in _seen:
		var v: RobotView = swarm.view(id)
		if v == null:
			continue
		var s: Dictionary = _seen[id]
		var p: Vector3 = v.global_position
		s.moved = float(s.moved) + Vector2(p.x - s.last.x, p.z - s.last.z).length()
		s.last = p
		if v.state == Robot.Move.CLIMB:
			s.climb_from = minf(float(s.climb_from), p.y)
			s.climbed = maxf(float(s.climbed), p.y - float(s.climb_from))
		else:
			s.climb_from = INF


func _on_died(id: int, killer: int, at: Vector3) -> void:
	var s: Dictionary = _seen.get(id, {})
	if s.is_empty() or killer == 0:
		return  # cleared at the run's end
	_deaths += 1
	var off: float = (s.last as Vector3).distance_to(at)
	var allowed: float = float(s.speed) * DEATH_LAG_S + DEATH_MARGIN
	if off <= allowed:
		_deaths_ok += 1
	else:
		_line("INFO robot %d died %.2f m from where it was shown (allowed %.2f)" % [id, off, allowed])


## Aims at the nearest robot in plain sight and fires until a kill marker comes (or 40 s).
func _shoot_a_robot() -> bool:
	var deadline: int = Time.get_ticks_msec() + 40000
	while _robot_kills == 0 and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
		var me: Player = _player(multiplayer.get_unique_id())
		var s: ScrapyardMatch = _scrap()
		if me == null or s == null:
			continue
		_watch(s.swarm)
		me.input.set_process(false)
		var eye: Vector3 = me.motor.eye_position()
		var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
		var best: Vector3 = Vector3.INF
		for v: Node in s.swarm.get_node(^"Views").get_children():
			var at: Vector3 = (v as Node3D).global_position + Vector3.UP * CHEST
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(eye, at, Combat.MASK_WALLS)
			if space.intersect_ray(q).is_empty() and eye.distance_to(at) < eye.distance_to(best):
				best = at
		var fire: bool = false
		if best != Vector3.INF:
			var d: Vector3 = best - eye
			me.input.yaw = atan2(-d.x, -d.z)
			me.input.pitch = asin(clampf(d.y / d.length(), -1.0, 1.0))
			fire = NetworkTime.tick % FIRE_EVERY < 2
		me.input._latch(false, false, false, false, Vector2.ZERO, fire, true)
	return _robot_kills > 0
