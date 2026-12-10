extends Node
## Two-account Steam check of Scrapyard as a joining player sees it (docs/decisions/2026-12-07-
## scrapyard-mode.md). Needs two PCs, each signed in to Steam with its own account, the two being
## Steam friends. Runs headless through the game's own Main, started low-priority and muted with
## tests/tools/run_low.ps1 (its own user-data folder, so no real saves or settings are touched):
##   PC B first:  powershell -File tests/tools/run_low.ps1 [-Import] -Scene res://tests/tools/steam_scrapyard_pair.tscn -Wait 600 -Log friend.log -GameArgs "--role=friend --friend=<host's steam id>"
##   then PC A:   powershell -File tests/tools/run_low.ps1 [-Import] -Scene res://tests/tools/steam_scrapyard_pair.tscn -Wait 540 -Log host.log -GameArgs "--role=host --friend=<friend's steam id>"
## host: hosts a friends-only lobby with the game running inside it (Main.host_steam: its game is
##   the server, so this check can stand its player on the arcade's roof, where no stairs go),
##   invites the friend until they join, picks Scrapyard, readies, starts. In the first break it
##   moves its player up onto the roof and stands still there; the robots have to climb to it.
##   It logs every robot death the server decides, then checks the end screen and the lobby.
## friend: joins on the host's invite, readies, and watches the robots as views: they come in at
##   the map's gates, move, climb (a view climbing gains height), and each death the host sends
##   lands where its view was last shown. It shoots a few robots dead itself, then stands still
##   until the robots get it; then the end screen and the lobby.
## Both print STEP / PASS / FAIL lines and end with RESULT: PASS or RESULT: FAIL. --wait=<s> is the
## script's own limit (host 480, friend 560; the friend waits for the invite all but 160 s of it). Never run two on one PC with one account.

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const POLL_S: float = 5.0
const KILLS_WANTED: int = 3
const SHOOT_S: float = 60.0
const CHEST: float = 0.9
const FIRE_EVERY: int = 6
const GATE_TOLERANCE: float = ScrapyardMatch.GATE_SPREAD + 1.5
## A death lands within this of where the view was last shown: the view runs INTERP_DELAY behind,
## plus a snapshot's worth and a margin (m per m/s of the robot's speed, plus m).
const DEATH_LAG_S: float = RobotSwarm.INTERP_DELAY + 2.0 / RobotSwarm.SEND_HZ + 0.1
const DEATH_MARGIN: float = 0.75
const CLIMB_GAIN: float = 2.0  ## m a climbing view must rise for "climbs"

var _role: String = ""
var _friend: int = 0
var _left: float = 0.0
var _failed: int = 0
var _done: bool = false
var _main: Main
var _end_text: String = ""
# friend
var _seen: Dictionary[int, Dictionary] = {}  ## view id -> {first, last, low, high_climb, climbed, kind}
var _deaths: int = 0
var _deaths_ok: int = 0
var _kills: int = 0
var _gates: Array[Vector3] = []


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--role="):
			_role = a.trim_prefix("--role=")
		elif a.begins_with("--friend="):
			_friend = a.trim_prefix("--friend=").to_int()
		elif a.begins_with("--wait="):
			_left = a.trim_prefix("--wait=").to_float()
	if _role != "host" and _role != "friend":
		_end("pass --role=host or --role=friend")
		return
	if _friend == 0:
		_end("pass --friend=<the other PC's Steam id>")
		return
	if _left <= 0.0:
		_left = 480.0 if _role == "host" else 560.0
	get_tree().create_timer(_left).timeout.connect(func() -> void:
		_check(false, "finished within %d s" % int(_left))
		_end("timed out"))
	Lobby.end_seconds = 4.0
	Lobby.start_timeout = 20.0
	_main = MAIN_SCENE.instantiate() as Main
	add_child(_main)
	Lobby.match_over.connect(func(text: String) -> void: _end_text = text)
	await get_tree().create_timer(1.0).timeout
	NetSession.start_steam(true)  # a headless game leaves Steam off unless asked
	if not NetSession.steam.available():
		_check(false, "Steam is up: %s" % NetSession.steam.error())
		_end("no Steam")
		return
	print("STEP %s signed in as %s (%d)" % [_role, NetSession.steam.persona_name(), Steam.getSteamID()])
	if _role == "host":
		await _run_host()
	else:
		await _run_friend()
	_end("")


func _check(ok: bool, what: String) -> void:
	if _done:
		return  # past the RESULT line
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _until(cond: Callable, seconds: float) -> bool:
	var deadline: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < deadline and not _done:
		await get_tree().process_frame
	return cond.call()


func _end(why: String) -> void:
	if _done:
		return
	_done = true
	if why != "":
		print("STEP %s: %s" % [_role, why])
	print("RESULT: %s (%s)" % ["PASS" if _failed == 0 and why == "" else "FAIL", _role])
	if _main != null:
		_main.leave()
	await get_tree().create_timer(1.0).timeout
	get_tree().quit(0 if _failed == 0 and why == "" else 1)


func _match() -> NetTestMap:
	return _main.get_node_or_null(^"Match") as NetTestMap


func _scrap() -> ScrapyardMatch:
	var m: NetTestMap = _match()
	return m.get_node_or_null(^"ScrapyardMatch") as ScrapyardMatch if m != null and m.is_inside_tree() else null


func _room() -> LobbyRoom:
	return _main.current_screen() as LobbyRoom


func _back_in_lobby() -> bool:
	return _match() == null and _room() != null and Lobby.phase == Lobby.Phase.LOBBY


func _stand(p: Player) -> void:
	p.input.set_process(false)
	p.input._latch(false, false, false, false, Vector2.ZERO, false, false)


# ---- host

func _run_host() -> void:
	Lobby.settings["privacy"] = 1  # friends only
	_main.host_steam()
	var ok: bool = await _until(func() -> bool: return _room() != null, 60.0)
	_check(ok, "host: a friends-only Steam lobby with its room")
	if not ok:
		return
	print("STEP host: lobby %d; inviting %d" % [NetSession.steam.lobby_id, _friend])
	var deadline: int = Time.get_ticks_msec() + 300000
	while Lobby.roster.size() < 2 and Time.get_ticks_msec() < deadline and not _done:
		NetSession.steam.invite(_friend)
		await get_tree().create_timer(POLL_S).timeout
	ok = Lobby.roster.size() == 2 and await _until(func() -> bool: return _room() != null and _room().row_count() == 2, 20.0)
	_check(ok, "host: the friend joined the lobby")
	if not ok:
		return
	(_room().find_child("Scrapyard", true, false) as Button).button_pressed = true
	_check(Lobby.settings["mode"] == "scrapyard" and Lobby.settings["map"] == "small", "host: Scrapyard picked; the map is small")
	(_room().get_node(^"%Ready") as Button).button_pressed = true
	ok = await _until(func() -> bool: return Lobby.ready_count() == Vector2i(2, 2), 60.0)
	_check(ok, "host: everyone ready")
	(_room().get_node(^"%Start") as Button).pressed.emit()
	ok = await _until(func() -> bool: return _scrap() != null and _match().local_player() != null and _scrap().phase == ScrapyardMatch.Phase.BREAK, 60.0)
	_check(ok, "host: the match loads; the first break")
	if not ok:
		return
	var me: Player = _match().local_player()
	_stand(me)
	var arcade: Building = _match().get_node(^"Arena/Buildings/Arcade") as Building
	var roof: Vector3 = Vector3(32.0, arcade.roof_height() + 0.1, 11.0)
	var combat: Combat = _match().combat()
	var spawns: Dictionary[int, Vector3] = {1: roof}
	combat.round_reset(spawns, int(combat.now_tick.call()) + Combat.respawn_lead(), "test@roof")
	ok = await _until(func() -> bool: return me.global_position.distance_to(roof) < 1.0, 10.0)
	_check(ok, "host: our player is up on the arcade's roof (%s)" % me.global_position)
	_scrap().swarm.robot_died.connect(func(id: int, killer: int, at: Vector3) -> void:
		print("STEP host: robot %d died at %s (killer %d)" % [id, at, killer]))
	ok = await _until(func() -> bool: return _main.current_screen() is EndScreen, 300.0)
	_check(ok, "host: the robots get everyone: the end screen")
	_check(_end_text.begins_with("Reached wave"), "host: it says the wave reached ('%s')" % _end_text)
	ok = await _until(_back_in_lobby, 30.0)
	_check(ok, "host: back in the lobby")
	await get_tree().create_timer(8.0).timeout  # the friend checks the lobby too


# ---- friend

func _run_friend() -> void:
	var lobby_id: int = 0
	NetSession.steam.invited.connect(func(id: int, from_id: int, _from_name: String) -> void:
		if from_id == _friend and lobby_id == 0:
			lobby_id = id
			print("STEP friend: invited to lobby %d" % id)
			_main.join_steam(id))
	var ok: bool = await _until(func() -> bool: return _room() != null and Lobby.roster.size() == 2, maxf(_left - 160.0, 60.0))
	_check(ok, "friend: in the host's lobby room on an invite")
	if not ok:
		return
	(_room().get_node(^"%Ready") as Button).button_pressed = true
	ok = await _until(func() -> bool: return _scrap() != null and _match().local_player() != null, 120.0)
	_check(ok, "friend: the match loads with our player and the run")
	if not ok:
		return
	_gates = ScrapyardNav.gate_points(_match().get_node(^"Arena") as Arena, ScrapyardMatch.GATE_INSET)
	var swarm: RobotSwarm = _scrap().swarm
	swarm.robot_spawned.connect(func(id: int) -> void:
		var v: RobotView = swarm.view(id)
		if v != null:
			_seen[id] = {"first": v.global_position, "last": v.global_position, "moved": 0.0, "climb_from": INF, "climbed": 0.0, "speed": v.kind.speed})
	swarm.robot_died.connect(_on_died)
	_match().combat().hit_confirmed.connect(func(victim: int, _a: float, _h: bool, kill: bool) -> void:
		if victim < 0 and kill:
			_kills += 1)
	ok = await _until(func() -> bool: return swarm.view_count() > 0, 60.0)
	_check(ok, "friend: robots show up")
	await _shoot(swarm)
	_check(_kills >= 1, "friend: shot %d robot(s) dead" % _kills)
	var me: Player = _match().local_player()
	if me != null:
		_stand(me)
	ok = await _until(func() -> bool:
		_watch(swarm)
		return _main.current_screen() is EndScreen, 300.0)
	_check(ok, "friend: the robots get everyone: the end screen")
	_check(_end_text.begins_with("Reached wave"), "friend: it says the wave reached ('%s')" % _end_text)
	var at_gate: int = 0
	var moved: int = 0
	var climbed: int = 0
	for id: int in _seen:
		var s: Dictionary = _seen[id]
		var near: float = INF
		for g: Vector3 in _gates:
			near = minf(near, Vector2(g.x - s.first.x, g.z - s.first.z).length())
		if near < GATE_TOLERANCE:
			at_gate += 1
		if float(s.moved) > 5.0:
			moved += 1
		if float(s.climbed) >= CLIMB_GAIN:
			climbed += 1
	_check(_seen.size() > 0 and at_gate == _seen.size(), "friend: every robot came in at a gate (%d of %d)" % [at_gate, _seen.size()])
	_check(moved * 2 >= _seen.size(), "friend: robots moved (%d of %d went 5 m or more)" % [moved, _seen.size()])
	_check(climbed >= 1, "friend: robots climbed (%d rose %.0f m or more on a wall)" % [climbed, CLIMB_GAIN])
	_check(_deaths >= 1 and _deaths_ok == _deaths, "friend: each death landed where its robot was shown (%d of %d)" % [_deaths_ok, _deaths])
	ok = await _until(_back_in_lobby, 30.0)
	_check(ok, "friend: back in the lobby")


## Each frame: where each view is, how far it has gone, how high it has climbed.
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
		print("STEP friend: robot %d died %.2f m from where it was shown (allowed %.2f)" % [id, off, allowed])


## Aims at the nearest robot in plain sight and fires until KILLS_WANTED kills or SHOOT_S.
func _shoot(swarm: RobotSwarm) -> void:
	var deadline: int = Time.get_ticks_msec() + int(SHOOT_S * 1000.0)
	while _kills < KILLS_WANTED and Time.get_ticks_msec() < deadline and not _done:
		await get_tree().process_frame
		_watch(swarm)
		var me: Player = _match().local_player() if _match() != null else null
		if me == null or not me.life.alive:
			continue
		me.input.set_process(false)
		var eye: Vector3 = me.motor.eye_position()
		var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
		var best: Vector3 = Vector3.INF
		for v: Node in swarm.get_node(^"Views").get_children():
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
