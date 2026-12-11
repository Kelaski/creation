extends Node
## Two-PC Steam match: a real game through Main on each PC, over Steam, both players moving, with
## the netcode's numbers at the end. Needs two PCs, each signed in to Steam with its own account,
## the two being Steam friends. Run windowed in the background (Steam is not started headless):
##   PC B first:  tools/run_background.sh res://tests/tools/steam_match_pair.tscn -- --role=friend --host=<PC A's steam id> --log=<file>
##   then PC A:   tools/run_background.sh res://tests/tools/steam_match_pair.tscn -- --role=host --log=<file> --server-log=<file>
## host: Host as the menu does it (a friends-only Steam lobby, its own server process), waits for
##   the friend, Starts, plays --play-s seconds (default 40), leaves.
##   It sends no invites (a repeated invite pops up on the friend's PC every time): the friend
##   finds the lobby in its browser list.
## friend: joins the lobby in its browser list whose host is --host (required: any other friend's
##   lobby may be a real match) and plays until the host leaves.
## Both strafe, jump and turn on a fixed track. Each writes FRM lines for tests/tools/net_smooth.py
## (the other player's shown movement, netfox's time) to its log and prints:
##   MATCH ...  frames, replays (frames whose rollback ran more ticks than new ones), mismatches
##              (server states for its own player that differed from its prediction) and the
##              largest move of its own player in a frame with a mismatch
##   the debug overlay's text (ping, Steam delivery, the server's numbers)
##   RESULT: PASS or RESULT: FAIL. --wait=<seconds> is the limit for finding each other (300, and never more: a longer wait is a stall to report and look into).
## Never run two on one PC with one account.
## --uav (both roles): both pick UAV in the lobby (the host starts once the friend has); in the
##   match the host uses it at UAV_HOST_AT s, the friend at UAV_FRIEND_AT s, and each game samples
##   what it shows (docs/decisions/2026-12-10-playtest-tweaks.md): during its own UAV the other
##   player is highlighted through walls; during the other's it sees their UAV running (the drone)
##   and highlights nobody; its own lasts about duration and then cools for `cd`. Prints UAV lines
##   and fails on any of those. Use --play-s=40 or more.
## --local (both roles): no Steam; Main joins a server from its own flags, as server_net_check does
## (a server: the main scene with --server --port=<p> --dual-port=<d> --owner-token=<t>; host:
## --join=127.0.0.1 --port=<p> --owner-token=<t>; friend: --join=127.0.0.1 --port=<d>). Headless is fine.

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const POLL_S: float = 5.0
const LEG_S: float = 0.8  ## seconds strafing one way
const JUMP_EVERY_S: float = 2.5
const TURN_RATE: float = 0.6  ## rad/s the view turns
const SETTLE_S: float = 4.0  ## seconds of the match left out of the numbers (clock settling, shaders)
const UAV_HOST_AT: float = 8.0  ## --uav: seconds into the match the host uses its UAV
const UAV_FRIEND_AT: float = 22.0  ## ...and the friend
const UAV_SAMPLE_S: float = 0.1

var _role: String = ""
var _log: FileAccess
var _main: Main
var _play_s: float = 40.0
var _wait_s: float = 300.0
var _done: bool = false
var _joining: bool = false
var _lists: int = 0
var _host_id: int = 0  ## friend: the Steam id whose lobby to join
var _lobby: int = 0  ## friend: join only this lobby id (the host prints it); a stopped host's lobby can linger
var _local: bool = false  ## --local: over ENet on this PC, through Main's own flags
var _me: Player
var _other: Player
var _t: float = 0.0  ## seconds into the match
var _lines: PackedStringArray = []
var _loop_start_us: int = -1
var _rb_ticks: int = 0
var _new_ticks: int = 0
var _frames: int = 0
var _replay_frames: int = 0
var _replayed_ticks: int = 0
var _mismatches: int = 0
var _mismatch_now: bool = false
var _pos_before: Vector3 = Vector3.ZERO
var _worst_mismatch_move: float = 0.0
var _worst_normal_move: float = 0.0
var _uav: bool = false  ## --uav
var _uav_pressed: bool = false
var _uav_next_sample: float = 0.0
## --uav samples: [t, my uav_t, the other's uav_t as shown here, other revealed here, other alive, my active_cd]
var _uav_samples: Array[Array] = []


func _ready() -> void:
	process_priority = 100  # after PlayerInput and every TickInterpolator (as net_check)
	var path: String = "steam_match_pair.log"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--role="):
			_role = a.trim_prefix("--role=")
		elif a.begins_with("--log="):
			path = a.trim_prefix("--log=")
		elif a.begins_with("--play-s="):
			_play_s = a.trim_prefix("--play-s=").to_float()
		elif a.begins_with("--lobby="):
			_lobby = a.trim_prefix("--lobby=").to_int()
		elif a.begins_with("--host="):
			_host_id = a.trim_prefix("--host=").to_int()
		elif a == "--local":
			_local = true
		elif a == "--uav":
			_uav = true
		elif a.begins_with("--wait="):
			_wait_s = minf(a.trim_prefix("--wait=").to_float(), 300.0)
	_log = FileAccess.open(path, FileAccess.WRITE)
	if _role != "host" and _role != "friend":
		_end(false, "pass --role=host or --role=friend")
		return
	NetworkTime.before_tick_loop.connect(func() -> void:
		_loop_start_us = Time.get_ticks_usec()
		_rb_ticks = 0
		_new_ticks = 0)
	NetworkTime.on_tick.connect(func(_d: float, _tick: int) -> void: _new_ticks += 1)
	NetworkRollback.before_loop.connect(_on_before_rollback)  # before any player's synchronizer connects
	NetworkRollback.on_process_tick.connect(func(_tick: int) -> void: _rb_ticks += 1)
	NetworkRollback.after_loop.connect(_on_after_rollback)
	_main = MAIN_SCENE.instantiate() as Main
	get_tree().root.add_child.call_deferred(_main)
	await _main.ready
	if not _local and not NetSession.steam.available():
		_end(false, "Steam is not available: %s" % NetSession.steam.error())
		return
	if not _local:
		_say("STEP %s signed in as %s (%d)" % [_role, NetSession.steam.persona_name(), Steam.getSteamID()])
	if _role == "friend" and not _local and _host_id == 0:
		_end(false, "pass --host=<the host PC's steam id>")
		return
	if _role == "host":
		await _run_host()
	else:
		await _run_friend()


func _say(text: String) -> void:
	print(text)
	if _log != null:
		_log.store_line(text)
		_log.flush()


func _until(cond: Callable, seconds: float) -> bool:
	var deadline: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	return cond.call()


func _room() -> LobbyRoom:
	return _main.current_screen() as LobbyRoom


func _player(id: int) -> Player:
	var m: Node = _main.get_node_or_null(^"Match")
	if m == null or not m.is_inside_tree():
		return null
	return m.get_node(^"Players").get_node_or_null(str(id)) as Player


func _other_player() -> Player:
	var m: Node = _main.get_node_or_null(^"Match")
	if m == null or not m.is_inside_tree():
		return null
	for p: Node in m.get_node(^"Players").get_children():
		if p.name != str(multiplayer.get_unique_id()):
			return p as Player
	return null


func _run_host() -> void:
	if not _local:
		_main.host_steam_local(1)  # friends only
	var ok: bool = await _until(func() -> bool: return _room() != null and Lobby.roster.size() >= 1, 60.0)
	if not ok:
		_end(false, "the lobby room never opened (hosting failed?)")
		return
	_say("STEP host is in its lobby room (lobby %d), waiting for the friend" % NetSession.steam.lobby_id)
	if _uav:
		Lobby.req_loadout.rpc_id(Lobby.HOST_ID, "ar", "uav", "")
	var left: float = _wait_s
	while Lobby.roster.size() < 2 and left > 0.0:
		await get_tree().create_timer(POLL_S).timeout
		left -= POLL_S
	ok = _room() != null and Lobby.roster.size() == 2
	if not ok:
		_end(false, "the friend never joined")
		return
	if _uav:
		ok = await _until(func() -> bool:
			for id: int in Lobby.roster:
				if str(Lobby.roster[id].get("active", "")) != "uav":
					return false
			return true, 60.0)
		if not ok:
			_end(false, "--uav: both players never had UAV picked (%s)" % [Lobby.roster])
			return
		_say("STEP host: both have UAV")
	_say("STEP host: the friend is in the lobby; starting")
	await get_tree().create_timer(2.0).timeout
	(_room().get_node(^"%Start") as Button).pressed.emit()
	var confirm := _room().get_node(^"%StartConfirm") as ConfirmationDialog
	if confirm.visible:
		confirm.get_ok_button().pressed.emit()
	await _play()
	_main.leave()
	await get_tree().create_timer(3.0).timeout  # the server process closes itself
	_end(true, "played %.0f s over Steam" % _play_s)


func _run_friend() -> void:
	NetSession.steam.listed.connect(_on_listed)
	if _lobby != 0 and not _local:
		# Straight in by id: a friends-only lobby shows in the list only once Steam here sees the
		# host as in-game, which can lag by minutes.
		_joining = true
		_say("STEP friend joins lobby %d directly" % _lobby)
		_main.join_steam(_lobby)
	# In the lobby room, or already in the match (the host starts 2 s after we join)
	var left: float = _wait_s
	var poll: float = 0.0
	while _room() == null and _main.get_node_or_null(^"Match") == null and left > 0.0:
		if poll <= 0.0:
			poll = POLL_S
			if not _joining and not _local:
				NetSession.steam.list()
		await get_tree().create_timer(0.1).timeout
		left -= 0.1
		poll -= 0.1
	if _room() == null and _main.get_node_or_null(^"Match") == null:
		_end(false, "never got into a friend's lobby (joining: %s)" % _joining)
		return
	_say("STEP friend is in the lobby room")
	if _uav:
		await _until(func() -> bool: return _room() != null, 30.0)
		Lobby.req_loadout.rpc_id(Lobby.HOST_ID, "ar", "uav", "")
		_say("STEP friend picked UAV")
	await _play()
	_end(true, "played over Steam until the host left")


func _on_listed(lobbies: Array[Dictionary]) -> void:
	_lists += 1
	if _lists % 6 == 1:
		_say("STEP friend's list %d: %d lobbies %s" % [_lists, lobbies.size(), lobbies])
	if _joining:
		return
	for e: Dictionary in lobbies:
		if _lobby != 0 and int(e.get("id", 0)) != _lobby:
			continue
		if int(e.get("host", 0)) == _host_id and str(e.get("status", "")) == "In lobby":
			_joining = true
			_say("STEP friend joins the friend's lobby: %s" % [e])
			_main.join_steam(int(e["id"]))
			return


## The match: waits for both players, drives this game's until the time is up (host) or the match
## is gone (friend), then prints the numbers.
func _play() -> void:
	var me: int = multiplayer.get_unique_id()
	var ok: bool = await _until(func() -> bool: return _player(me) != null and _other_player() != null, 120.0)
	if not ok:
		_end(false, "the match never showed both players")
		return
	_me = _player(me)
	_other = _other_player()
	_me.input.set_process(false)  # the track drives the input instead of the keyboard
	_say("STEP %s: the match is on (peer %d, the other is %s)" % [_role, me, _other.name])
	if _role == "host":
		await _until(func() -> bool: return _t >= _play_s, _play_s + 30.0)
	else:
		await _until(func() -> bool: return _main.get_node_or_null(^"Match") == null or _main.current_screen() is MainMenu, 300.0)
	var uav_ok: bool = _uav_report() if _uav else true
	var secs: float = maxf(_t - SETTLE_S, 0.001)
	_say("MATCH %s: %.1f s measured, %d frames, replay frames %d (%.2f%%), replayed ticks %d, own-state mismatches %d (%.2f/s), largest own move in a mismatch frame %.3f m (in other frames %.3f m)" % [
		_role, secs, _frames, _replay_frames, 100.0 * _replay_frames / maxi(_frames, 1), _replayed_ticks,
		_mismatches, _mismatches / secs, _worst_mismatch_move, _worst_normal_move])
	var stats: Node = _main.get_node_or_null(^"DebugStats")
	if stats != null:
		_say("OVERLAY\n%s" % str(stats.call("_text", Time.get_ticks_msec() / 1000.0)))
	_me = null
	for line: String in _lines:
		_log.store_line(line)
	_log.flush()
	if not uav_ok:
		_end(false, "--uav: what this game showed was wrong (UAV lines above)")


func _process(delta: float) -> void:
	if _me == null or not is_instance_valid(_me) or not _me.is_inside_tree():
		return
	_t += delta
	var side: float = 1.0 if int(_t / LEG_S) % 2 == 0 else -1.0
	var jump: bool = fmod(_t, JUMP_EVERY_S) < 0.1
	_me.input.yaw = wrapf(_t * TURN_RATE, -PI, PI)
	var use_at: float = UAV_HOST_AT if _role == "host" else UAV_FRIEND_AT
	var ability: bool = _uav and not _uav_pressed and _t >= use_at
	if ability:
		_uav_pressed = true
		_say("UAV %s presses UAV at %.2f s" % [_role, _t])
	_me.input._latch(jump, false, false, ability, Vector2(side, -0.4))
	if _uav and _t >= _uav_next_sample and _other != null and is_instance_valid(_other):
		_uav_next_sample = _t + UAV_SAMPLE_S
		var scan: UavScan = _scan()
		var lit: bool = scan != null and scan.revealed_ids().has(_other.input.get_multiplayer_authority())
		_uav_samples.append([_t, _me.slots.uav_t, _other.slots.uav_t, lit, _other.life.alive, _me.slots.active_cd])
	if _other == null or not is_instance_valid(_other) or not _other.is_inside_tree() or _t < SETTLE_S:
		_loop_start_us = -1
		return
	var us: int = Time.get_ticks_usec() - _loop_start_us if _loop_start_us >= 0 else -1
	var pos: Vector3 = _other.global_position
	_lines.append("FRM %d %.3f %d %d %.4f %.4f 0 0 0 0 0" % [NetworkTime.tick, delta * 1000.0, us, _rb_ticks, pos.x, pos.z])
	_frames += 1
	if _rb_ticks > _new_ticks + 1:
		_replay_frames += 1
		_replayed_ticks += _rb_ticks - _new_ticks
	_loop_start_us = -1


## Before the synchronizers read it: whether a server state for our own player differed from the
## prediction since the last loop (netfox then replays from it).
func _on_before_rollback() -> void:
	_mismatch_now = false
	if _me == null or not is_instance_valid(_me) or _t < SETTLE_S:
		return
	var tx: Variant = _me.rollback.get(&"_history_transmitter")
	_mismatch_now = tx != null and (tx as Object).get(&"_state_mismatch") == true
	_pos_before = _me.global_position


func _on_after_rollback() -> void:
	if _me == null or not is_instance_valid(_me) or _t < SETTLE_S:
		return
	var moved: float = _me.global_position.distance_to(_pos_before)
	if _mismatch_now:
		_mismatches += 1
		_worst_mismatch_move = maxf(_worst_mismatch_move, moved)
	else:
		_worst_normal_move = maxf(_worst_normal_move, moved)


func _scan() -> UavScan:
	var m: Node = _main.get_node_or_null(^"Match")
	if m == null or not m.has_method(&"combat"):
		return null
	var c: Combat = m.call(&"combat") as Combat
	return c.scan if c != null else null


## --uav: what this game showed, from the samples. True if it was right.
func _uav_report() -> bool:
	var u: UavAbility = load("res://abilities/active/uav.tres") as UavAbility
	var mine: Array[float] = []  ## sample times with my UAV running
	var mine_lit: int = 0
	var mine_alive: int = 0
	var theirs: Array[float] = []  ## sample times with only the other's running, as shown here
	var theirs_lit: int = 0
	var cd_after: float = -1.0
	var was_on: bool = false
	for s: Array in _uav_samples:
		var my_on: bool = float(s[1]) > 0.0
		var their_on: bool = float(s[2]) > 0.0
		if my_on:
			mine.append(float(s[0]))
			if bool(s[4]):
				mine_alive += 1
				mine_lit += 1 if bool(s[3]) else 0
		elif their_on:
			theirs.append(float(s[0]))
			theirs_lit += 1 if bool(s[3]) else 0
		if was_on and not my_on and cd_after < 0.0:
			cd_after = float(s[5])
		was_on = my_on
	var my_len: float = mine[-1] - mine[0] + UAV_SAMPLE_S if mine.size() > 0 else 0.0
	var their_len: float = theirs[-1] - theirs[0] + UAV_SAMPLE_S if theirs.size() > 0 else 0.0
	var lit_share: float = float(mine_lit) / maxf(float(mine_alive), 1.0)
	_say("UAV %s: mine ran %.2f s (want %.1f), the other highlighted in %d of %d samples (%.0f%%), cooldown after it %.2f s (want about %.0f)" % [
		_role, my_len, u.duration, mine_lit, mine_alive, 100.0 * lit_share, cd_after, u.cd])
	_say("UAV %s: the other's UAV showed running here %.2f s; I highlighted them in %d of %d of those samples (want 0)" % [
		_role, their_len, theirs_lit, theirs.size()])
	var ok: bool = absf(my_len - u.duration) < 0.4 and mine_alive > 0 and lit_share >= 0.9 \
			and cd_after > u.cd - 1.0 and cd_after <= u.cd \
			and absf(their_len - u.duration) < 0.6 and theirs_lit == 0
	_say("UAV %s: %s" % [_role, "PASS" if ok else "FAIL"])
	return ok


func _end(ok: bool, why: String) -> void:
	if _done:
		return
	_done = true
	_say("RESULT: %s (%s) %s" % ["PASS" if ok else "FAIL", _role, why])
	if _log != null:
		_log.close()
		_log = null
	get_tree().quit(0 if ok else 1)
