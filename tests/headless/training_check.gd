extends Node
## Training (docs/decisions/2026-12-11-training-lobby-news.md): the main menu's Training works with no
## Steam, opens a lobby nobody can join, and Start plays a match with no countdown, target or clock and
## with standing dummies; the loadout changes while alive. Driven through Main and the real autoloads.
##   tests/tools/run_headless.sh training_check

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const TIMEOUT_S: float = 12.0

var _failed: int = 0
var _main: Main


func _ready() -> void:
	get_tree().create_timer(90.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_main = MAIN_SCENE.instantiate() as Main
	add_child(_main)
	await get_tree().process_frame
	await _lobby()
	await _match()
	_main.leave()
	await get_tree().process_frame
	_check(_main.current_screen() is MainMenu and not Lobby.is_training(), "leaving goes back to the menu, out of Training")
	Lobby.host_init("Player 1")
	_check(Lobby.settings["mode"] == "ffa", "the next lobby is a normal one (%s)" % Lobby.settings["mode"])
	_main.queue_free()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _lobby() -> void:
	var menu := _main.current_screen() as MainMenu
	var button := menu.get_node_or_null(^"%Training") as Button
	_check(button != null and not button.disabled and (menu.get_node(^"%Play") as Button).disabled, "no Steam: Play is off, Training is on")
	if button == null:
		return
	button.pressed.emit()
	await _until(func() -> bool: return _main.current_screen() is LobbyRoom)
	var room := _main.current_screen() as LobbyRoom
	_check(room != null and Lobby.is_training() and Lobby.roster.size() == 1, "Training opens a lobby with only us in it")
	if room == null:
		return
	var peer := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	_check(peer != null and multiplayer.is_server() and peer.refuse_new_connections, "it is hosted here and refuses every connection")
	_check(not (room.get_node(^"%Invite") as Button).visible and not (room.get_node(^"%Ready") as Button).visible, "no Invite and no Ready")
	_check(not (room.get_node(^"%ReadyCount") as Label).visible, "no ready count")
	_check(room.match_summary().begins_with("Training · Small map"), "the summary says Training (%s)" % room.match_summary())
	Lobby.set_mode("tag")
	_check(Lobby.is_training(), "its mode can't be changed")
	Lobby.set_map("small")
	(room.get_node(^"%Start") as Button).pressed.emit()


func _match() -> void:
	await _until(func() -> bool: return _map() != null and _map().local_player() != null)
	var m: NetTestMap = _map()
	_check(m != null and m.local_player() != null, "Start needs no Ready and spawns us")
	if m == null or m.local_player() == null:
		return
	_check(NetworkTime._is_active(), "netfox's clock runs")
	var combat: Combat = m.combat()
	var ffa := m.get_node(^"FfaMatch") as FfaMatch
	_check(combat.rules.combat_live() and not ffa.active, "no countdown, kill target or clock")
	var t: TrainingMatch = m.get_node_or_null(^"TrainingMatch") as TrainingMatch
	_check(t != null, "a TrainingMatch runs")
	if t == null:
		return
	await _until(func() -> bool: return t.dummies().size() == t.dummy_count)
	_check(t.dummies().size() == t.dummy_count, "%d dummies stand on the map" % t.dummies().size())
	_check(_min_gap(t) >= 4.0, "they stand apart (%.1f m at the closest)" % _min_gap(t))
	var d: TrainingDummy = t.dummies()[0]
	await _hits(m, t, d)
	await _loadout(m)


## The dummy's hitboxes are a player's; damage, the kill, its credit, and back up again.
func _hits(m: NetTestMap, t: TrainingMatch, d: TrainingDummy) -> void:
	var combat: Combat = m.combat()
	var from: Vector3 = d.global_position + d.global_basis * Vector3(0.0, 1.43, -8.0)
	var back: Vector3 = (d.global_basis * Vector3(0.0, 0.0, 1.0)).normalized()
	var head: Array[Dictionary] = combat.targets.ray(from, back, 50.0, 0.0, false)
	_check(head.size() == 1 and head[0].target == d.id and head[0].head, "a shot at head height is a headshot (%s)" % [head])
	var leg: Array[Dictionary] = combat.targets.ray(d.global_position + d.global_basis * Vector3(0.14, 0.4, -8.0), back, 50.0, 0.0, false)
	_check(leg.size() == 1 and leg[0].low, "a shot at a shin is a leg hit (%s)" % [leg])
	_check(combat.targets.ray(d.global_position + d.global_basis * Vector3(0.0, 0.3, -8.0), back, 50.0, 0.0, false).is_empty(), "a shot between the legs misses")
	_check(combat.targets.near(d.global_position + Vector3.UP, 0.5), "a grenade goes off next to it")
	var confirms: Array[Array] = []
	combat.hit_confirmed.connect(func(v: int, a: float, h: bool, k: bool) -> void: confirms.append([v, a, h, k]))
	combat.targets.hurt(d.id, 1, 40.0, false, "ar", false)
	_check(is_equal_approx(d.hp, t.dummy_hp - 40.0) and confirms == [[-d.id, 40.0, false, false]], "a hit takes health and shows a hit marker (%s)" % [confirms])
	var swing: Array[Dictionary] = combat.targets.box(d.global_position + Vector3.UP, Basis.IDENTITY, Vector3.ONE * 0.6, 0.0)
	_check(swing.size() == 1 and swing[0].target == d.id, "the bat's box reaches it (%s)" % [swing])
	combat.targets.hurt(d.id, 1, 10.0, true, "sniper", true)
	_check(not d.up() and confirms.size() == 2 and confirms[1][3] == true, "a sniper headshot knocks it down")
	_check(int((m.scores().kills() as Dictionary).get(1, 0)) == 1, "the kill is counted")
	_check(combat.targets.ray(from, back, 50.0, 0.0, false).is_empty(), "a dummy on the ground isn't hit")
	await _until(func() -> bool: return d.up())
	_check(d.up() and is_equal_approx(d.hp, t.dummy_hp), "it gets back up at full health")


func _loadout(m: NetTestMap) -> void:
	_check(m.local_player().life.alive and _main.open_loadout(), "the loadout screen opens while alive")
	Lobby.req_loadout.rpc_id(Lobby.HOST_ID, "sniper", "warp", "")
	await _until(func() -> bool: return m.local_player().weapon.weapon_id == "sniper")
	_check(m.local_player().weapon.weapon_id == "sniper", "a pick while alive is in our hands (%s)" % m.local_player().weapon.weapon_id)
	_check(m.local_player().life.alive, "...without dying")
	_main.close_loadout()
	_main.open_pause()
	_check(not _main.pause_menu().is_host, "Leave doesn't warn about ending the match for others")
	_main.close_pause()


func _min_gap(t: TrainingMatch) -> float:
	var best: float = INF
	for a: TrainingDummy in t.dummies():
		for b: TrainingDummy in t.dummies():
			if a != b:
				best = minf(best, a.global_position.distance_to(b.global_position))
	return best


func _map() -> NetTestMap:
	return _main.get_node_or_null(^"Match") as NetTestMap


func _until(cond: Callable) -> bool:
	var end: int = Time.get_ticks_msec() + int(TIMEOUT_S * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	return cond.call()


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1
