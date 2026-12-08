extends Node
## Two-player visual check: a server with no player (Main --server, headless), the owner's game and a
## friend's game (both in windows, real renderer), all on this PC over ENet. A scenario script poses
## both players and each game screenshots its own view, so what only shows on *another* player's
## game (a sniper's glint, a cloak, a prop on someone else's back) can be seen. Not a replacement for
## the two-PC Steam test. Start it with tests/tools/run_two_player_shots.sh <scenario>; see
## tests/tools/two_player/README.md.
## Each game runs this scene with a --role (server, owner, friend); Main takes its connection flags
## from the same command line, as in server_net_check.
##   --scenario=<name>   tests/tools/two_player/scenarios/<name>.gd (extends two_player_scenario.gd)
##   --out=<dir>         where the PNGs, the sync markers and each game's log go

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const SCENARIO_DIR: String = "res://tests/tools/two_player/scenarios/"
const WATCHDOG_S: float = 120.0
const ROLES: PackedStringArray = ["server", "owner", "friend"]

var role: String = ""
var out_dir: String = ""
var _scenario_name: String = "face_off"
var _main: Main
var _log: FileAccess
var _failed: int = 0
var _done: bool = false
var _aim_target: Vector3 = Vector3.INF  ## set: this game's player keeps looking here
var _places: int = 0  ## place() calls so far (each respawn request needs its own key)
var _capture: bool = false  ## a mouse action (fire, ads) is held: keep the mouse captured


func _ready() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--role="):
			role = arg.substr(7)
		elif arg.begins_with("--out="):
			out_dir = arg.substr(6)
		elif arg.begins_with("--scenario="):
			_scenario_name = arg.substr(11)
	if out_dir.is_empty():
		out_dir = "user://two_player_shots"
	DirAccess.make_dir_recursive_absolute(out_dir)
	_log = FileAccess.open("%s/%s.log" % [out_dir, role], FileAccess.WRITE)
	get_tree().create_timer(WATCHDOG_S).timeout.connect(func() -> void:
		check(false, "finished within %d s" % int(WATCHDOG_S))
		_finish())
	var script: GDScript = load(SCENARIO_DIR + _scenario_name + ".gd") as GDScript
	if script == null or not role in ROLES:
		check(false, "a known --role (%s) and --scenario (%s)" % [role, _scenario_name])
		_finish()
		return
	Lobby.start_timeout = 5.0
	_main = MAIN_SCENE.instantiate() as Main
	get_tree().root.add_child.call_deferred(_main)  # at /root/Main, as when the game runs
	await _main.ready
	if await _into_match():
		var scenario: RefCounted = script.new()
		await scenario.call(&"run", self)
	await sync("done")
	_finish()


func _process(_delta: float) -> void:
	if role == "server":
		return
	# Two windows must not fight over the mouse; it is captured only while a scenario holds fire or ADS
	# (PlayerInput reads mouse buttons only with the mouse captured).
	# In a background run (the default, see run_two_player_shots.sh) the mouse is never captured and
	# scripted presses count anyway (BackgroundRun.mouse_live).
	if _capture:
		BackgroundRun.capture_mouse()
	else:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var p: Player = me()
	if p != null and _aim_target != Vector3.INF:
		var d: Vector3 = (_aim_target - p.head.global_position).normalized()
		p.input.yaw = atan2(-d.x, -d.z)
		p.input.pitch = asin(clampf(d.y, -1.0, 1.0))


# ---- Lobby to match

func _into_match() -> bool:
	var ok: bool = await until(func() -> bool: return Lobby.owner_id > 1 and Lobby.roster.size() == 2, 40.0)
	check(ok, "the owner and the friend are in the lobby (roster %s)" % [Lobby.roster.keys()])
	if not ok:
		return false
	if role == "owner":
		(_main.current_screen().get_node(^"%Start") as Button).pressed.emit()
		var confirm := _main.current_screen().get_node_or_null(^"%StartConfirm") as ConfirmationDialog
		if confirm != null and confirm.visible:
			confirm.get_ok_button().pressed.emit()
	ok = await until(func() -> bool: return player_of("owner") != null and player_of("friend") != null, 40.0)
	check(ok, "the match runs with both players")
	if ok and role != "server":
		ok = await until(func() -> bool: return not _main.loading_shown(), 20.0)
		check(ok, "the Loading cover came off")
	return ok


# ---- For scenarios

## The player of a role ("owner" or "friend"), as this game has it; null before the match.
func player_of(who: String) -> Player:
	var id: int = Lobby.owner_id
	if who == "friend":
		id = -1
		for k: int in Lobby.roster.keys():
			if k != Lobby.owner_id:
				id = k
	var m: Node = _main.get_node_or_null(^"Match")
	if m == null or not m.is_inside_tree() or id < 0:
		return null
	return m.get_node(^"Players").get_node_or_null(str(id)) as Player


## This game's own player (null on the server).
func me() -> Player:
	return null if role == "server" else player_of(role)


## The other role's player.
func other() -> Player:
	return player_of("friend" if role == "owner" else "owner")


## Server only: respawns a role's player at `pos` (a full respawn, as at a round start), the way the
## host's Combat does, so every game applies it on the same tick. `loadout` {weapon, active,
## passive} (Loadout ids, all three) swaps the loadout too; {} keeps it.
func place(who: String, pos: Vector3, loadout: Dictionary = {}) -> void:
	if role != "server":
		return
	var p: Player = player_of(who)
	var combat: Combat = _main.get_node_or_null(^"Match/Combat") as Combat
	if p == null or combat == null:
		check(false, "place %s: its player and the match's Combat exist" % who)
		return
	_places += 1
	var tick: int = NetworkTime.tick + 16  # far enough ahead to reach both games first
	combat._ev_respawned.rpc(p.name.to_int(), pos, tick, p.health.max_hp, "shots@%d" % _places, true, loadout)


## Server only: a spawn point and a spot on open ground `min_d`..`max_d` meters from it, in sight of
## each other at chest height with headroom (the farthest found first), or [] when there is none.
## Spots that are surely playable, whatever map the lobby picked.
func open_pair(min_d: float, max_d: float) -> Array[Vector3]:
	var combat: Combat = _main.get_node_or_null(^"Match/Combat") as Combat
	if role != "server" or combat == null:
		return []
	var space: PhysicsDirectSpaceState3D = (_main.get_node(^"Match") as Node3D).get_world_3d().direct_space_state
	var players: Array[RID] = []  # players stand on spawn points; only the map may block
	for p: Node in _main.get_node(^"Match/Players").get_children():
		players.append((p as CollisionObject3D).get_rid())
	var clear: Callable = func(a: Vector3, b: Vector3) -> bool:
		var q := PhysicsRayQueryParameters3D.create(a, b)
		q.exclude = players
		return space.intersect_ray(q).is_empty()
	var chest: Vector3 = Vector3.UP * 1.3
	var d: float = max_d
	while d >= min_d:
		for a: Vector3 in combat.spawn_points:
			for k: int in 16:
				var b0: Vector3 = a + Vector3.FORWARD.rotated(Vector3.UP, TAU * k / 16.0) * d
				var down := PhysicsRayQueryParameters3D.create(b0 + Vector3.UP * 2.0, b0 + Vector3.DOWN * 3.0)
				down.exclude = players
				var hit: Dictionary = space.intersect_ray(down)
				if hit.is_empty() or (hit["normal"] as Vector3).y < 0.8:
					continue
				var b: Vector3 = hit["position"] as Vector3
				if clear.call(b + Vector3.UP * 0.1, b + Vector3.UP * 2.2) and clear.call(a + chest, b + chest):
					return [a + Vector3.UP * 0.05, b + Vector3.UP * 0.05]
		d -= 2.0
	check(false, "a spawn point with open ground %.0f-%.0f m away in sight of it (of %d)" % [min_d, max_d, combat.spawn_points.size()])
	return []

## Own game: keeps the view on `target` until aim_free().
func aim_at(target: Vector3) -> void:
	_aim_target = target


func aim_free() -> void:
	_aim_target = Vector3.INF


## Own game: holds or lets go of an input action (fire, ads, ...), as a key would.
## Fire and ADS take the mouse for as long as they are held (await it: the mouse is captured a few
## frames before the press, as PlayerInput ignores a button held from before the capture).
func hold(action: StringName, down: bool = true) -> void:
	if role == "server":
		return
	var mouse: bool = action == &"fire" or action == &"ads"
	if down:
		if mouse:
			_capture = true
			for i: int in 3:
				await get_tree().process_frame
		Input.action_press(action)
	else:
		Input.action_release(action)
		if mouse:
			_capture = false


## Waits until all three games reach the same label (marker files in out_dir), up to `seconds`.
func sync(label: String, seconds: float = 30.0) -> bool:
	var f: FileAccess = FileAccess.open("%s/sync-%s-%s" % [out_dir, label, role], FileAccess.WRITE)
	f.close()
	var ok: bool = await until(func() -> bool:
		for r: String in ROLES:
			if not FileAccess.file_exists("%s/sync-%s-%s" % [out_dir, label, r]):
				return false
		return true, seconds)
	check(ok, "all games reached '%s'" % label)
	return ok


## Own game: saves this window's frame as <out_dir>/<role>_<label>.png. The server does nothing.
func shot(label: String) -> void:
	if role == "server":
		return
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var path: String = "%s/%s_%s.png" % [out_dir, role, label]
	get_viewport().get_texture().get_image().save_png(path)
	line("SHOT %s" % path)


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func until(cond: Callable, seconds: float) -> bool:
	var deadline: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	return cond.call()


func line(text: String) -> void:
	print(text)
	if _log != null:
		_log.store_line(text)
		_log.flush()


func check(ok: bool, what: String) -> void:
	line("%s %s: %s" % ["PASS" if ok else "FAIL", role, what])
	if not ok:
		_failed += 1


func _finish() -> void:
	if _done:
		return
	_done = true
	line("RESULT %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))
	if _log != null:
		_log.close()
		_log = null
	get_tree().quit(0 if _failed == 0 else 1)
