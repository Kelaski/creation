extends Node
## The map set up by the lobby, on an offline host: configure() gives each player their own
## loadout, spawns wait for in_match and a synced clock (a mid-match Join spawns, a player out of
## the match despawns), the mode and kill target come from the settings, and the match's end goes
## to Lobby.end_match. Uses its own Lobby (not the autoload), injected into the map. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/match_flow_check.tscn

const MAP_SCENE: PackedScene = preload("res://maps/net_test.tscn")
const LOBBY_SCRIPT: GDScript = preload("res://net/lobby.gd")
const CFG: String = "user://match_flow_check.cfg"
const GRAPPLE: String = "res://abilities/active/grapple.tres"
const JUGGERNAUT: String = "res://abilities/passive/juggernaut.tres"
const UNSYNCED_ID: int = 40  ## a peer whose clock hasn't synced yet

var _failed: int = 0
var _lobby: Node
var _over: Array[String] = []  ## the lobby's match_over texts


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	DirAccess.remove_absolute(CFG)
	_an_unconfigured_map_reads_the_flags()
	_configured_map("small", 12.0)
	_configured_map("medium", 17.0)
	_configured_map("large", 24.0)
	_configured_unknown_map_falls_back_to_small()
	_lobby = Node.new()
	_lobby.set_script(LOBBY_SCRIPT)
	_lobby.name = "TestLobby"
	_lobby.set("config_path", CFG)
	_lobby.set("end_seconds", 1000.0)
	add_child(_lobby)
	_lobby.connect("match_over", func(t: String) -> void: _over.append(t))
	await _free_for_all()
	await _ffa_clock()
	await _tag()
	for size: String in ["small", "medium", "large"]:
		await _ffa_starts_on_the_arenas_spawns(size)
	await _unconfigured_keeps_test_arena()  # last: entering the tree unconfigured hosts on the default port
	DirAccess.remove_absolute(CFG)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _entry(player_name: String, weapon: String, active: String, passive: String, in_match: bool) -> Dictionary:
	return {"name": player_name, "weapon": weapon, "active": active, "passive": passive, "in_match": in_match, "ready": in_match}


func _set_roster(r: Dictionary[int, Dictionary]) -> void:
	var roster: Dictionary[int, Dictionary] = _lobby.get("roster")
	roster.clear()
	roster.merge(r)


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame


func _player(map: NetTestMap, id: int) -> Player:
	var n: Node = map.get_node(^"Players").get_node_or_null(str(id))
	return n as Player if n != null and not n.is_queued_for_deletion() else null


func _path(a: Ability) -> String:
	return a.resource_path if a != null else ""


func _an_unconfigured_map_reads_the_flags() -> void:
	var m := MAP_SCENE.instantiate() as NetTestMap
	m.read_args(PackedStringArray(["--mode=tag", "--weapon=sniper"]))
	_check(not m.is_configured() and m.tag_wanted() and m.test_weapon == "sniper", "an unconfigured map still reads --mode=tag and --weapon")
	m.free()


## Whether `map`, configured (still out of the tree, as Main.load_match leaves it), plays on
## `scene`'s arena: TestArena is gone, an Arena from that scene is in, and Combat / TagMatch point
## at its spawns, tag spots, team zones and min_zone_dist.
func _check_arena(map: NetTestMap, scene: PackedScene, min_dist: float, what: String) -> void:
	var expected_root: String = scene.get_state().get_node_name(0)
	var arena := map.get_node_or_null(^"Arena") as Arena
	_check(map.get_node_or_null(^"TestArena") == null, "%s: no TestArena" % what)
	_check(arena != null and arena.scene_file_path == scene.resource_path, "%s: an Arena from %s (%s)" % [what, expected_root, arena.scene_file_path if arena != null else "none"])
	if arena == null:
		return
	var combat: Combat = map.get_node(^"Combat")
	var tm: TagMatch = map.get_node(^"TagMatch")
	_check(combat.spawn_root == arena.get_node(^"Spawns"), "%s: Combat.spawn_root is the arena's Spawns" % what)
	_check(tm.spots_root == arena.get_node(^"TagSpots") and tm.zones_root == arena.get_node(^"TeamZones"), "%s: TagMatch's spots_root / zones_root are the arena's TagSpots / TeamZones" % what)
	_check(is_equal_approx(tm.min_zone_dist, min_dist), "%s: TagMatch.min_zone_dist is %.1f (%.1f)" % [what, min_dist, tm.min_zone_dist])


func _configured_map(size: String, min_dist: float) -> void:
	var roster: Dictionary[int, Dictionary] = {1: _entry("Hosty", "ar", "", "", true)}
	var map := MAP_SCENE.instantiate() as NetTestMap
	map.configure({"mode": "ffa", "map": size}, roster)
	_check_arena(map, NetTestMap.ARENA_SCENES[size], min_dist, "map %s" % size)
	map.free()


func _configured_unknown_map_falls_back_to_small() -> void:
	var roster: Dictionary[int, Dictionary] = {1: _entry("Hosty", "ar", "", "", true)}
	var map := MAP_SCENE.instantiate() as NetTestMap
	map.configure({"map": "huge"}, roster)  # a push_warning, not a crash
	_check_arena(map, NetTestMap.ARENA_SCENES["small"], 12.0, "unknown map 'huge'")
	map.free()


## The flag path (editor runs, --host / --join, every check that never calls configure()) keeps
## the original TestArena once in the tree.
func _unconfigured_keeps_test_arena() -> void:
	var map := MAP_SCENE.instantiate() as NetTestMap
	add_child(map)
	await _frames(3)
	_check(not map.is_configured() and map.get_node_or_null(^"TestArena") != null and map.get_node_or_null(^"Arena") == null, "unconfigured, in the tree: TestArena stays, no Arena")
	map.queue_free()
	await _frames(2)
	NetSession.leave()


func _free_for_all() -> void:
	_set_roster({
		1: _entry("Hosty", "sniper", "grapple", "", true),
		2: _entry("Bob", "bat", "", "juggernaut", true),
		3: _entry("Cat", "shotgun", "", "", false),
		UNSYNCED_ID: _entry("Dee", "ar", "", "", true),
	})
	_lobby.set("phase", 2)  # Lobby.Phase.IN_MATCH
	NetSession.call("_on_client_synced", 2)
	NetSession.call("_on_client_synced", 3)
	_check(NetSession.call("is_synced", 1) and NetSession.call("is_synced", 2) and not NetSession.call("is_synced", UNSYNCED_ID), "NetSession.is_synced: the host always, synced ids, not others")
	var map := MAP_SCENE.instantiate() as NetTestMap
	map.lobby = _lobby
	map.configure({"mode": "ffa", "kill_target": 1, "privacy": 1}, _lobby.get("roster"))
	add_child(map)
	await _frames(5)
	var h: Player = _player(map, 1)
	var b: Player = _player(map, 2)
	_check(h != null and b != null, "both in-match, synced players spawn")
	if h != null and b != null:
		var hs: AbilitySlots = h.get_node(^"AbilitySlots")
		var bs: AbilitySlots = b.get_node(^"AbilitySlots")
		_check(h.weapon.weapon_id == "sniper" and _path(hs.active) == GRAPPLE and hs.passive == null, "the host spawns with sniper / grapple / none (%s %s %s)" % [h.weapon.weapon_id, _path(hs.active), _path(hs.passive)])
		_check(b.weapon.weapon_id == "bat" and bs.active == null and _path(bs.passive) == JUGGERNAUT, "the joiner spawns with bat / none / juggernaut (%s %s %s)" % [b.weapon.weapon_id, _path(bs.active), _path(bs.passive)])
	_check(_player(map, 3) == null, "a roster entry not in the match isn't spawned")
	_check(_player(map, UNSYNCED_ID) == null, "an in-match player whose clock hasn't synced isn't spawned")
	NetSession.call("_on_client_synced", UNSYNCED_ID)
	await _frames(3)
	_check(_player(map, UNSYNCED_ID) != null, "they spawn once their clock syncs (peer_synced)")
	var roster: Dictionary[int, Dictionary] = _lobby.get("roster")
	roster[3]["in_match"] = true  # a mid-match Join
	_lobby.emit_signal("changed")
	await _frames(3)
	var c: Player = _player(map, 3)
	_check(c != null and c.weapon.weapon_id == "shotgun", "a mid-match Join spawns them with their loadout")
	roster[3]["in_match"] = false
	_lobby.emit_signal("changed")
	await _frames(3)
	_check(_player(map, 3) == null and map.get_node(^"Players").get_node_or_null(^"3") == null, "a player whose in_match turns false is despawned")
	_check(map.display_name(2) == "Bob" and map.display_name(99) == "Player 99", "display_name: the roster name, else Player <id>")
	_check(PlayerNames.display_name(2, _lobby) == "Bob" and PlayerNames.display_name(77, _lobby) == "Player 77", "PlayerNames.display_name reads the lobby's roster")
	var combat: Combat = map.get_node(^"Combat")
	var fm: FfaMatch = map.get_node(^"FfaMatch")
	_check(combat.rules is FfaRules and fm.active and fm.state.kill_target == 1, "free-for-all: an active FfaMatch gets kill_target from the settings")
	_check(fm.state.phase == FfaRound.Phase.COUNTDOWN and h != null and h.frozen_until_tick == fm.state.freeze_until_tick and h.frozen_until_tick > h.frozen_from_tick, "free-for-all starts with a frozen countdown (%d..%d)" % [h.frozen_from_tick if h else -1, h.frozen_until_tick if h else -1])
	_check(not combat.rules.combat_live(), "no damage during the countdown")
	fm.host_tick(fm.state.freeze_until_tick)
	_check(fm.state.phase == FfaRound.Phase.LIVE and combat.rules.combat_live(), "live once the countdown ends")
	_check(fm.state.end_tick == 0, "no time_limit in the settings: no clock")
	map.scores().note_kill(2, 1)  # Bob kills the host (Combat's kill feed does this): the kill target is 1
	await _frames(2)
	_check(_over == ["Bob wins"] and _lobby.get("phase") == 3, "one kill ends the match: Lobby.end_match(\"Bob wins\") (%s, phase %d)" % [_over, _lobby.get("phase")])
	var final_rows: Array = _lobby.get("result_rows")
	_check(final_rows.size() >= 2 and final_rows[0]["id"] == 2 and final_rows[0]["name"] == "Bob" and final_rows[0]["kills"] == 1, "the end carries the final scoreboard, the winner first (%s)" % [final_rows])
	# Once it is over nobody sends the match's state any more, so none is still on the way to a
	# peer (nor their acks back) when every game frees its Match after the end screen.
	var hidden: bool = true
	for p: Node in map.get_node(^"Players").get_children():
		var filter: PeerVisibilityFilter = (p as Player).rollback.visibility_filter
		filter.update_visibility(PackedInt32Array([2, 3]))  # as if peers 2 and 3 were connected
		hidden = hidden and not filter.get_visibility_for(2) and filter.get_visible_peers().is_empty() 				and filter.get_rpc_target_peers().is_empty()
	_check(hidden, "once the match is over the host sends no player's state to anyone (no visible peers, no RPC targets)")
	map.queue_free()
	await _frames(3)
	NetSession.call("_forget", 2)
	NetSession.call("_forget", 3)
	NetSession.call("_forget", UNSYNCED_ID)
	_check(not NetSession.call("is_synced", 2), "NetSession forgets a peer's sync when it goes")


## The clock: the most kills wins when it runs out, a tied lead goes to overtime, and only a tied
## leader's kill ends that.
func _ffa_clock() -> void:
	_set_roster({1: _entry("Hosty", "ar", "", "", true), 2: _entry("Bob", "ar", "", "", true)})
	NetSession.call("_on_client_synced", 2)
	for tied: bool in [false, true]:
		_lobby.set("phase", 2)
		_over.clear()
		var map := MAP_SCENE.instantiate() as NetTestMap
		map.lobby = _lobby
		map.configure({"mode": "ffa", "kill_target": 20, "time_limit": 1, "privacy": 1}, _lobby.get("roster"))
		add_child(map)
		await _frames(3)
		var fm: FfaMatch = map.get_node(^"FfaMatch")
		var rate: int = NetworkTime.tickrate
		_check(fm.state.end_tick == fm.state.freeze_until_tick + 60 * rate, "time_limit 1: the clock runs out 1 min after the countdown")
		fm.host_tick(fm.state.freeze_until_tick)
		map.scores().note_kill(1, 2)
		if tied:
			map.scores().note_kill(2, 1)
		fm.host_tick(fm.state.end_tick)
		await _frames(2)
		if not tied:
			_check(_over == ["Hosty wins"], "clock out: the most kills wins (%s)" % [_over])
		else:
			_check(_over.is_empty() and fm.state.phase == FfaRound.Phase.OVERTIME and map.get_node(^"Combat").rules.combat_live(), "clock out on a tie: overtime, still live (%s)" % [_over])
			map.scores().note_kill(2, 1)
			await _frames(2)
			_check(_over == ["Bob wins"], "overtime: a tied leader's kill wins (%s)" % [_over])
		map.queue_free()
		await _frames(2)
	NetSession.call("_forget", 2)


func _tag() -> void:
	_set_roster({1: _entry("Hosty", "ar", "", "", true)})
	_lobby.set("phase", 2)
	_over.clear()
	var map := MAP_SCENE.instantiate() as NetTestMap
	map.lobby = _lobby
	map.configure({"mode": "tag", "kill_target": 20, "privacy": 1}, _lobby.get("roster"))
	add_child(map)
	var tm: TagMatch = map.get_node(^"TagMatch")
	for i: int in 60:
		if tm.active:
			break
		await get_tree().physics_frame
	await _frames(3)
	var combat: Combat = map.get_node(^"Combat")
	_check(tm.active and not tm.auto_restart, "tag via configure: TagMatch active, auto_restart off (%s %s)" % [tm.active, tm.auto_restart])
	_check(combat.rules is TagRules and combat.rules == tm.rules, "tag via configure: Combat uses the TagMatch's rules")
	_check(_player(map, 1) != null, "tag via configure: the host spawns")
	tm.rules.match_over.emit(1)
	await _frames(2)
	_check(_over == ["Blue team wins"], "tag: the match's end is Lobby.end_match(\"Blue team wins\") (%s)" % [_over])
	_check(TagMatch.TEAM_NAMES == ["Red", "Blue"] and TagMatch.team_name(0) == "Red", "TagMatch has the team names")
	var tickers: Array[Node] = [combat, tm, map.get_node(^"Projectiles")]
	_check(tickers.all(_hears_ticks), "in the tree: Combat, TagMatch and Projectiles are on NetworkTime's tick signals")
	remove_child(map)
	_check(not tickers.any(_hears_ticks), "a map out of the tree: none of them hears a tick (%s)" % [tickers.filter(_hears_ticks)])
	add_child(map)
	_check(tickers.all(_hears_ticks), "back in the tree: on them again")
	map.queue_free()
	await _frames(2)


## A configured free-for-all starts every player on one of the chosen arena's Spawns markers (each
## outside every building, arena_contract_check), not at TestArena's fixed spots, which mean nothing
## on the city arenas' layouts. Two players, two different markers.
func _ffa_starts_on_the_arenas_spawns(size: String) -> void:
	_set_roster({1: _entry("Hosty", "ar", "", "", true), 2: _entry("Bob", "ar", "", "", true)})
	_lobby.set("phase", 2)
	NetSession.call("_on_client_synced", 2)
	var map := MAP_SCENE.instantiate() as NetTestMap
	map.lobby = _lobby
	map.configure({"mode": "ffa", "kill_target": 20, "privacy": 1, "map": size}, _lobby.get("roster"))
	add_child(map)
	await _frames(3)
	var marks: Array[Vector3] = []
	for n: Node in map.get_node(^"Arena/Spawns").get_children():
		marks.append((n as Marker3D).global_position)
	var at: Array[Vector3] = []
	for id: int in [1, 2]:
		var p: Player = _player(map, id)
		if p != null:
			at.append(p.position)
	var on_marks: bool = at.size() == 2 and at.all(func(v: Vector3) -> bool:
		return marks.any(func(m: Vector3) -> bool: return m.is_equal_approx(v)))
	_check(on_marks and not at[0].is_equal_approx(at[1]),
			"%s free-for-all: both players start on different markers of the arena's Spawns (%s)" % [size, at])
	map.queue_free()
	await _frames(2)
	NetSession.call("_forget", 2)


## Whether `node` is connected to any of NetworkTime's tick signals.
func _hears_ticks(node: Node) -> bool:
	for sig: Signal in [NetworkTime.before_tick, NetworkTime.on_tick, NetworkTime.after_tick]:
		for c: Dictionary in sig.get_connections():
			if (c["callable"] as Callable).get_object() == node:
				return true
	return false
