class_name Main
extends Node
## The game's main scene. Shows one screen at a time (main menu, lobby room, connecting, end
## screen) and owns the match: a NetTestMap child named "Match", loaded when the Lobby says the
## match starts and freed on back_to_lobby or a disconnect. Every connected peer holds a Match for
## the whole STARTING / IN_MATCH / ENDING span (the host's spawner and RPCs reach all of them); a
## peer that is not in the match watches from the lobby room.
##
## Debug statistics (ui/debug_stats.gd, F3) over everything, the server's numbers included.
##
## Overlays over the screen or the match: the pause menu (Esc in a match: the match runs on) and
## the settings screen (from the pause menu or the main menu). While either is up over a match the
## local player takes no input (PlayerInput.menu_open). The player's settings load at startup.
## The loadout screen (B while dead) is an overlay too: it holds the player's respawn while open
## (docs/decisions/2026-12-03-loadout-screen.md).
##
## Hosting (the menu's Host) always runs the game on a separate server process on this PC, which
## friends join over Steam (host_steam_local; docs/decisions/2026-12-02-local-server.md). Joining is
## over Steam only.
##
## Command line (after `--`), debug builds only (the editor, the headless checks): --host, or
## --join=<address>, with --port=<n>: straight into the lobby over ENet. --server: a server with no player of its own (docs/decisions/2026-12-02-local-server.md),
## headless, no screens: hosts on --port (and --dual-port=<n> too, the stand-in for Steam), gives the
## host's controls to the joiner with the same --owner-token=<secret>, and quits when that joiner
## leaves. A joiner's --owner-token sends it. --host --local-server: this game starts such a server
## itself (on --port and the port after it) and joins it as its owner; leaving closes it (its output
## goes to user://local_server.log, or to --server-log=<path>: the checks' own, never the player's). In a
## release build only --server --steam (what Host starts) is accepted: nobody joins over ENet. With none of these the main menu shows; Steam's `+connect_lobby <id>` (a launch from an
## invite or the friends list) joins that Steam lobby, as does "Join Game" while running.

const MATCH_SCENE: PackedScene = preload("res://maps/net_test.tscn")
const MAIN_MENU_SCENE: PackedScene = preload("res://ui/main/main_menu.tscn")
const BROWSER_SCENE: PackedScene = preload("res://ui/main/browser.tscn")
const CONNECTING_SCENE: PackedScene = preload("res://ui/main/connecting.tscn")
const LOBBY_ROOM_SCENE: PackedScene = preload("res://ui/main/lobby_room.tscn")
const END_SCENE: PackedScene = preload("res://ui/main/end_screen.tscn")
const PAUSE_SCENE: PackedScene = preload("res://ui/main/pause_menu.tscn")
const SETTINGS_SCENE: PackedScene = preload("res://ui/settings/settings_screen.tscn")
const HOST_NAME: String = "Player 1"
const LocalServer := preload("res://net/local_server.gd")
const StartTrace := preload("res://net/start_trace.gd")
const MapWarmup := preload("res://maps/map_warmup.gd")
const DebugStats := preload("res://ui/debug_stats.gd")
const LOCAL_FIRST_TRY_S: float = 0.5  ## a started server's first join attempt waits this long
const LOCAL_RETRY_S: float = 0.5  ## and each further one, while the server starts up
const LOCAL_TRIES: int = 20
const LOCAL_STOP_S: float = 3.0  ## after leaving, the server gets this long to close itself
const LOADING_MAX_S: float = 15.0  ## the Loading cover waits this long at most for our player
const LOADING_TAIL_FRAMES: int = 3  ## frames drawn under the cover once our player is in
const LONG_FRAME_MS: float = 250.0  ## frames this long are logged (see _log_long_frame)
const QUIT_WAIT_S: float = 1.5  ## quitting the game: the server gets this long to close itself
const OWNER_WAIT_S: float = 30.0  ## --server with an owner token: quits if the owner is not in by then
const LOCAL_FAILED: String = "The server stopped (see %s)."
const LOCAL_START_FAILED: String = "Hosting didn't work: %s."
const SERVER_FAIL_MARK: String = "the server could not start: "  ## in the server's log, before why

@onready var _ui: CanvasLayer = $Ui

## True while a Main is in the tree: Esc is its (the pause menu), not the camera's.
static var running: bool = false

var _screen: Control
var _menu_map: MenuMap
var _match: NetTestMap
var _pause: PauseMenu
var _settings_ui: SettingsScreen
var _loadout: LoadoutScreen
var _invite_notice: InviteNotice  ## a friend's lobby invite, over everything (not on a server)
var _server: bool = false  ## --server: no player, no screens
var _local: LocalServer  ## the server this game started (--local-server), while connected to it
var _local_port: int = 0
var _server_log: String = LocalServer.LOG_PATH  ## --server-log: where our server writes its output
var _local_tries: int = 0
var _closing: Array[LocalServer] = []  ## servers left behind, given LOCAL_STOP_S to close themselves
var _loading: Control  ## the Loading cover, while a joiner's map loads under it
var _last_frame_us: int = 0
## A quick play search in progress (null: none): looking for a lobby, joining one, or opening our own.
var _quick: QuickPlay
var _quick_hosting: bool = false  ## quick play found nothing: our own lobby still has to be made public
var _training: bool = false  ## the session being hosted is Training's
var _traced_phase: int = -1  ## the last phase StartTrace logged

## A covered map load has finished (or was given up when we left).
signal _covered_load_done


func _ready() -> void:
	running = true
	GameTheme.install()
	add_child(DebugStats.new())  # /root/Main/DebugStats in every game (the server's numbers come through it)
	add_child(VersionLabel.new())  # this build's version, bottom left
	add_child(Updater.new())  # asks GitHub for a newer release at launch (exported builds only)
	if DisplayServer.get_name() != "headless":  # headless runs (the checks) keep the defaults
		GameSettings.load_and_apply()
	NetSession.auto_finish = false  # a join is finished once the map (if any) is loaded
	Lobby.changed.connect(_on_lobby_changed)
	Lobby.match_started.connect(_on_match_started)
	Lobby.match_over.connect(_on_match_over)
	Lobby.back_to_lobby.connect(_on_back_to_lobby)
	NetSession.handshake.connect(_on_handshake)
	NetSession.hosted.connect(_on_hosted)
	NetSession.disconnected.connect(_on_disconnected)
	NetSession.failed.connect(_on_failed)
	NetSession.steam.join_requested.connect(join_steam)
	_invite_notice = InviteNotice.new()
	add_child(_invite_notice)
	_invite_notice.accepted.connect(join_steam)
	NetSession.steam.invited.connect(_on_invited)
	_invite_notice.party_accepted.connect(NetSession.party.accept)
	NetSession.steam.party_invited.connect(_on_party_invited)
	NetSession.steam.party_join_requested.connect(NetSession.party.accept)
	NetSession.party.follow.connect(_on_party_follow)
	_menu_map = MenuMap.new()  # the live map behind the menus
	add_child(_menu_map)
	show_main_menu()
	_start_from_args()


func _exit_tree() -> void:
	running = false
	PlayerInput.menu_open = false
	NetSession.auto_finish = true
	NetSession.hosted.disconnect(_on_hosted)
	NetSession.steam.join_requested.disconnect(join_steam)
	NetSession.steam.invited.disconnect(_on_invited)
	NetSession.steam.party_invited.disconnect(_on_party_invited)
	NetSession.steam.party_join_requested.disconnect(NetSession.party.accept)
	NetSession.party.follow.disconnect(_on_party_follow)


func current_screen() -> Control:
	return _screen


func invite_notice() -> InviteNotice:
	return _invite_notice


## A friend invited us to their lobby while the game runs: shown in the corner, in the menus and
## over a match alike. Join leaves whatever we are in (join_steam).
func _on_invited(lobby_id: int, _from_id: int, from_name: String) -> void:
	if not _server:
		_invite_notice.show_invite(lobby_id, from_name)


## A friend invited us to their party: the same corner card; Join enters the party.
func _on_party_invited(lobby_id: int, _from_id: int, from_name: String) -> void:
	if not _server:
		_invite_notice.show_invite(lobby_id, from_name, true)


## Our party's leader is in a game lobby: after them, leaving whatever we are in.
func _on_party_follow(game_lobby: int) -> void:
	if not _server and game_lobby != NetSession.steam.lobby_id:
		join_steam(game_lobby)


func show_main_menu(message: String = "") -> void:
	var menu := MAIN_MENU_SCENE.instantiate() as MainMenu
	menu.party = NetSession.party
	_set_screen(menu)
	var steam_ok: bool = NetSession.steam.available()
	menu.set_steam_available(steam_ok)
	menu.show_message(message if message != "" or steam_ok else NetSession.steam.error())
	menu.host_pressed.connect(host_steam_local)
	menu.quick_play_pressed.connect(quick_play)
	menu.browse_pressed.connect(_show_browser)
	menu.settings_pressed.connect(open_settings)
	menu.training_pressed.connect(host_training)


## Esc: closes what is open (settings close themselves), or opens the pause menu over a match.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(PlayerInput.SELF_KILL_ACTION) and not PlayerInput.menu_open and _screen == null:
		if self_kill():
			get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed(PlayerInput.LOADOUT_ACTION) and _settings_ui == null:
		if _loadout != null:
			close_loadout()
			get_viewport().set_input_as_handled()
		elif open_loadout():
			get_viewport().set_input_as_handled()
		return
	if not event.is_action_pressed(&"ui_cancel"):
		return
	if _loadout != null:
		close_loadout()
		get_viewport().set_input_as_handled()
	elif _pause != null and _settings_ui == null:
		close_pause()
		get_viewport().set_input_as_handled()
	elif _pause == null and _settings_ui == null and _screen == null and _match != null:
		open_pause()
		get_viewport().set_input_as_handled()


func pause_menu() -> PauseMenu:
	return _pause


## Asks the host to kill our player (K, or the pause menu's Kill yourself), dev builds only. False
## in a live build or with no living player of ours in a match; the host also refuses while combat
## isn't live.
func self_kill() -> bool:
	if not DevBalance.enabled() or _match == null:
		return false
	var me: Player = _match.local_player()
	if me == null or not me.life.alive:
		return false
	_match.combat().req_self_kill.rpc_id(Lobby.HOST_ID)
	return true


func loadout_screen() -> LoadoutScreen:
	return _loadout


## The loadout screen over the match, only while our player is dead (and nothing else is open):
## our respawn waits until it closes. In Scrapyard also alive, during a break between waves (the
## pick starts in the break), and any time in Training. False if it can't open now.
func open_loadout() -> bool:
	if _loadout != null or _match == null or _pause != null or _settings_ui != null or _screen != null:
		return false
	if not _loadout_allowed():
		return false
	_loadout = LoadoutScreen.new()
	_loadout.name = &"LoadoutScreen"
	_ui.add_child(_loadout)
	var e: Dictionary = Lobby.roster.get(multiplayer.get_unique_id(), {})
	if not e.is_empty():
		_loadout.select(e["weapon"] as String, e["active"] as String, e["passive"] as String)
	_loadout.loadout_changed.connect(_on_loadout_picked)
	_loadout.done_pressed.connect(close_loadout)
	_match.combat().req_respawn_hold.rpc_id(Lobby.HOST_ID, true)
	_update_menu_state()
	return true


func close_loadout() -> void:
	if _loadout == null:
		return
	_loadout.queue_free()
	_ui.remove_child(_loadout)
	_loadout = null
	if _match != null and multiplayer.has_multiplayer_peer():
		_match.combat().req_respawn_hold.rpc_id(Lobby.HOST_ID, false)
	_update_menu_state()


func _on_loadout_picked(weapon: String, active: String, passive: String) -> void:
	Loadout.save(weapon, active, passive, Loadout.save_path())
	Lobby.req_loadout.rpc_id(Lobby.HOST_ID, weapon, active, passive)


## The loadout screen closes itself once our player is alive again (a new round's respawn), or
## a Scrapyard break ends.
func _process(_delta: float) -> void:
	_log_long_frame()
	if _loadout != null and not _loadout_allowed():
		close_loadout()


## Our player is dead, Scrapyard is between waves, or this is Training.
func _loadout_allowed() -> bool:
	var me: Player = _match.local_player() if _match != null else null
	return me != null and (not me.life.alive or _match.loadout_open_alive())


## A frame longer than LONG_FRAME_MS goes in godot.log with what was going on (a playtest's
## stall at match start: when, and in which phase).
func _log_long_frame() -> void:
	var now: int = Time.get_ticks_usec()
	var ms: float = (now - _last_frame_us) / 1000.0
	_last_frame_us = now
	if ms < LONG_FRAME_MS or Engine.get_process_frames() < 2:
		return
	var players: int = _match.get_node(^"Players").get_child_count() if _match != null else -1
	StartTrace.mark("that was a %d ms frame" % roundi(ms))
	print("Main: a %d ms frame at tick %d (phase %s, map %s, %d players)" % [
		roundi(ms), NetworkTime.tick, Lobby.Phase.keys()[Lobby.phase], "in" if _match != null else "none", players])


func settings_screen() -> SettingsScreen:
	return _settings_ui


## The pause menu over the running match. The match goes on; the local player stops.
func open_pause() -> void:
	if _pause != null or _match == null:
		return
	_pause = PAUSE_SCENE.instantiate() as PauseMenu
	_pause.is_host = Lobby.has_controls() and not Lobby.is_training()  # leaving ends the game for everyone
	_ui.add_child(_pause)
	_pause.resume_pressed.connect(close_pause)
	_pause.settings_pressed.connect(open_settings)
	_pause.self_kill_pressed.connect(func() -> void:
		close_pause()
		self_kill())
	_pause.leave_confirmed.connect(leave)
	_pause.quit_confirmed.connect(_quit_game)
	_update_menu_state()


func close_pause() -> void:
	close_settings()
	if _pause != null:
		_pause.queue_free()
		_ui.remove_child(_pause)
		_pause = null
	_update_menu_state()


func open_settings() -> void:
	if _settings_ui != null:
		return
	_settings_ui = SETTINGS_SCENE.instantiate() as SettingsScreen
	_ui.add_child(_settings_ui)
	_settings_ui.back_pressed.connect(close_settings)
	_update_menu_state()


func close_settings() -> void:
	if _settings_ui == null:
		return
	_settings_ui.queue_free()
	_ui.remove_child(_settings_ui)
	_settings_ui = null
	_update_menu_state()


## The player stops while a menu is over the match; the mouse is free while any menu or screen is
## up and captured over a bare match.
func _update_menu_state() -> void:
	var menu: bool = _pause != null or _settings_ui != null or _loadout != null
	PlayerInput.menu_open = menu and _match != null
	if menu or _screen != null:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif _match != null:
		BackgroundRun.capture_mouse()


func _quit_game() -> void:
	_drop_connection()
	# Our server closes itself once we have left (its log is only written out when it exits: killed,
	# it was left empty). It gets a moment for that before it is ended.
	var deadline: int = Time.get_ticks_msec() + int(QUIT_WAIT_S * 1000.0)
	while _closing.any(func(s: LocalServer) -> bool: return s.running()) and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	for s: LocalServer in _closing:
		s.stop()  # no time left to let it close itself
	_closing.clear()
	get_tree().quit()


func show_connecting() -> void:
	var c := CONNECTING_SCENE.instantiate() as ConnectingScreen
	_set_screen(c)
	c.cancel_pressed.connect(leave)


func show_lobby_room() -> void:
	if _server:
		_set_screen(null)
		return
	if _screen is LobbyRoom:
		return
	var room := LOBBY_ROOM_SCENE.instantiate() as LobbyRoom
	_set_screen(room)
	room.leave_pressed.connect(leave)
	room.settings_pressed.connect(open_settings)


func show_end_screen(text: String) -> void:
	if _server:
		return
	if not _screen is EndScreen:
		_set_screen(END_SCENE.instantiate() as Control)
	(_screen as EndScreen).show_result(text, Lobby.end_seconds, Lobby.result_rows, Lobby.result_team_scores)


## Hosts a lobby over ENet (the flags, the net check). The lobby opens on NetSession.hosted.
func host_enet(port: int) -> void:
	_drop_connection()
	NetSession.host(port)


## Training (docs/decisions/2026-12-11-training-lobby-news.md): a lobby and match of our own, without
## Steam. The lobby opens on NetSession.hosted.
func host_training() -> void:
	_drop_connection()
	_training = true
	NetSession.host_training()


## A server with no player (--server): one more joiner than a playing host takes, the host's
## controls for the owner token's joiner. The lobby opens on NetSession.hosted.
func host_server(port: int, dual_port: int, steam_side: bool = false) -> void:
	_drop_connection()
	_server = true
	_set_screen(null)
	NetSession.max_clients = NetSession.MAX_CLIENTS + 1
	if not multiplayer.peer_disconnected.is_connected(_on_peer_left):
		multiplayer.peer_disconnected.connect(_on_peer_left)
	if steam_side:
		NetSession.host_local_steam(port)
	elif dual_port > 0:
		NetSession.host_dual(port, dual_port)
	else:
		NetSession.host(port)
	if NetSession.owner_token != "":  # started for someone's game: no orphan left if it never comes
		get_tree().create_timer(OWNER_WAIT_S).timeout.connect(func() -> void:
			if Lobby.owner_id == 0:
				push_warning("Main: no owner within %.0f s; closing the server" % OWNER_WAIT_S)
				_quit_game())


## Server with no player: the owner's game left, so the match is over for everyone.
func _on_peer_left(id: int) -> void:
	if _server and Lobby.dedicated and id == Lobby.owner_id:
		_quit_game.call_deferred()


func join_enet(address: String, port: int) -> void:
	_drop_connection()
	NetSession.player_name = ""  # no name of our own: the host numbers us
	show_connecting()
	NetSession.join(address, port)


## Hosts a Steam lobby with the remembered privacy, the game running inside this one (a listen
## server). Not on the menu (Host is host_steam_local); kept as the fallback should a server process
## not work over Steam. The lobby opens on NetSession.hosted.
func host_steam() -> void:
	_drop_connection()
	show_connecting()
	NetSession.host_steam(Lobby.settings["privacy"] as int)


## Quick play (docs/decisions/2026-12-08-bans-quickplay-parties.md): joins the nearest open lobby
## playing `mode` ("": any), or opens a public lobby of our own when there is none.
func quick_play(mode: String) -> void:
	_drop_connection()
	_quick = QuickPlay.new(mode, NetSession.party.size())  # room for the whole party
	show_connecting()
	_quick_search()


func quick_play_active() -> bool:
	return _quick != null


func _quick_search() -> void:
	if not NetSession.steam.listed.is_connected(_on_quick_listed):
		NetSession.steam.listed.connect(_on_quick_listed, CONNECT_ONE_SHOT)
	NetSession.steam.list()


func _on_quick_listed(found: Array[Dictionary]) -> void:
	if _quick == null:
		return  # canceled meanwhile
	var id: int = _quick.next(found, GameVersion.current(), Lobby.bans.ids())
	var q: QuickPlay = _quick
	if id != 0:
		join_steam(id)
		_quick = q  # joining dropped the old connection, not the search
		return
	# Nothing fits (or the tries ran out): our own public lobby, for others' quick play to find
	host_steam_local(Lobby.PRIVACY_MAX)
	_quick = q
	_quick_hosting = true


## A quick play join that did not work out (the lobby filled up or closed meanwhile): the next one.
func _retry_quick() -> bool:
	if _quick == null or _quick_hosting:
		return false
	var q: QuickPlay = _quick
	_drop_connection()
	_quick = q
	show_connecting()
	_quick_search()
	return true


## Joins a Steam lobby (the browser, an invite, "Join Game", `+connect_lobby`), leaving any
## lobby or match we are in first.
func join_steam(lobby_id: int) -> void:
	_drop_connection()
	NetSession.player_name = NetSession.steam.persona_name()  # the host looks it up itself too
	show_connecting()
	NetSession.join_steam(lobby_id)


## Loads the map as the match: configured from the Lobby, named Match, added to the tree.
func load_match() -> void:
	if _match != null:
		return
	_menu_map.stop()  # one map at a time
	_match = MATCH_SCENE.instantiate() as NetTestMap
	_match.name = &"Match"
	_match.configure(Lobby.settings, Lobby.roster)
	add_child(_match)


## Frees the Match at once, so nothing of it is left out of the tree for the rest of the frame.
## (Either way is safe now: Combat, TagMatch, Projectiles and the players' input only hear
## netfox's ticks while in the tree.) Nothing in the Match calls this (the lobby, a screen or a
## disconnect does); an in-match caller would have to defer it.
## Whether the Loading cover is up (a joiner's map is loading under it).
func loading_shown() -> bool:
	return _loading != null


## A joiner's map load, under a Loading cover: the map's first render can stall the game for a second
## or two (its shaders and meshes go to the GPU), which looked like the lobby freezing. The cover is
## drawn first, the map loads, and the cover stays through its first frames. A second call while one
## runs waits for it.
func _load_match_covered() -> void:
	if _match != null:
		return
	if _loading != null:
		await _covered_load_done
		return
	var cover := _show_loading()
	StartTrace.begin("loading cover up (phase %s)" % Lobby.Phase.keys()[Lobby.phase])
	await get_tree().process_frame
	await get_tree().process_frame  # the cover is on screen before the long frame
	if _loading == cover and _match == null:  # not left meanwhile
		var t0: int = Time.get_ticks_msec()
		load_match()
		StartTrace.mark("map in the tree (tick %d)" % NetworkTime.tick)
		print("Main: map loaded in %d ms (tick %d)" % [Time.get_ticks_msec() - t0, NetworkTime.tick])
		# The map has no camera until our player spawns: draw it (and every gun) now, under the cover
		var w0: int = Time.get_ticks_msec()
		await MapWarmup.run(_match, _match.combat().spawn_points)
		if _match != null and multiplayer.is_server():
			_match.combat().field_points()  # the host's spawn field, under the cover too
		if _match != null:
			StartTrace.mark("warm-up drawn in %d ms (tick %d)" % [Time.get_ticks_msec() - w0, NetworkTime.tick])
			print("Main: map warm-up drawn in %d ms" % (Time.get_ticks_msec() - w0))
	if _loading == cover and _match != null:
		_on_lobby_changed()  # the screens the phase wants, now that the map is in
		_lift_cover_when_playing(cover)
	elif _loading == cover:
		_hide_loading()
	_covered_load_done.emit()


## The cover stays on until we play: our player is spawned (once the host starts the match) and its
## first frames are drawn, which in a playtest stalled both games 1-2 s on a bare gray map. A peer
## not in the match (it watches from the lobby) has none to wait for; LOADING_MAX_S at most.
func _lift_cover_when_playing(cover: Control) -> void:
	var end: int = Time.get_ticks_msec() + int(LOADING_MAX_S * 1000.0)
	while _loading == cover and _match != null and Lobby.in_match() and _match.local_player() == null 			and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	StartTrace.mark("our player is in (tick %d)" % NetworkTime.tick if _match != null and _match.local_player() != null else "no player to wait for")
	for i: int in LOADING_TAIL_FRAMES:  # its first frames (camera, gun, the others) under the cover
		await get_tree().process_frame
		StartTrace.mark("frame %d after it drawn" % (i + 1))
	if _loading == cover:
		_hide_loading()
		StartTrace.mark("loading cover off")


func _show_loading() -> Control:
	var cover := ColorRect.new()
	cover.name = &"Loading"
	cover.color = GameTheme.BROWN
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cover.add_child(MenuBackdrop.new())
	var label := Label.new()
	label.text = "Loading…"
	label.theme_type_variation = &"TitleLabel"
	label.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	label.grow_horizontal = Control.GROW_DIRECTION_BOTH
	label.grow_vertical = Control.GROW_DIRECTION_BOTH
	cover.add_child(label)
	_ui.add_child(cover)  # on top of every screen
	_loading = cover
	return cover


func _hide_loading() -> void:
	if _loading == null:
		return
	_loading.queue_free()
	_ui.remove_child(_loading)
	_loading = null


func free_match() -> void:
	close_pause()
	close_loadout()
	if _match == null:
		return
	_match.free()
	_match = null
	_menu_map.start()
	_update_menu_state()


## Back to a menu with no lobby: drops the connection and the lobby's state.
func leave(message: String = "") -> void:
	_drop_connection()
	show_main_menu(message)


## No match, no connection (nor Steam lobby), a fresh Lobby.
func _drop_connection() -> void:
	_training = false
	_quick = null
	_quick_hosting = false
	_hide_loading()
	free_match()
	NetSession.leave()
	Lobby.reset()
	_leave_local()
	NetSession.party.set_game_lobby(0)


## The server this game started: it closes itself now that we have left; ended LOCAL_STOP_S later
## if it has not.
func _leave_local() -> void:
	if _local == null:
		return
	var s: LocalServer = _local
	_local = null
	NetSession.owner_token = ""
	_closing.append(s)
	get_tree().create_timer(LOCAL_STOP_S).timeout.connect(func() -> void:
		s.stop()
		_closing.erase(s))


## Starts a server with no player in its own process (this game's executable, headless) and joins
## it as its owner on `port`. Its friends join the port after it (ENet: the headless checks).
func host_local(port: int) -> void:
	_drop_connection()
	show_connecting()
	NetSession.player_name = ""  # the server names its owner "Player 1"
	_start_local(port, port + 1)


## Host (the menu): this game makes the Steam lobby (invites,
## the browser, "Join Game"), then starts the server, which takes the friends' Steam connections,
## and joins it on this PC as its owner.
## `privacy`: the Steam lobby's from the start (-1: the player's remembered one).
func host_steam_local(privacy: int = -1) -> void:
	_drop_connection()
	show_connecting()
	NetSession.player_name = NetSession.steam.persona_name()
	if not NetSession.lobby_ready.is_connected(_on_lobby_ready):
		NetSession.lobby_ready.connect(_on_lobby_ready, CONNECT_ONE_SHOT)
	NetSession.host_steam_lobby(privacy if privacy >= 0 else Lobby.settings["privacy"] as int)


func _on_lobby_ready() -> void:
	_start_local(NetSession.DEFAULT_PORT, 0)


## Starts the server process and joins it shortly (it takes a moment to listen).
func _start_local(port: int, dual_port: int) -> void:
	var s := LocalServer.new()
	s.log_path = _server_log
	if s.start(port, dual_port) != OK:
		leave("Couldn't start the server")
		return
	_local = s
	_local_port = port
	_local_tries = 0
	NetSession.owner_token = s.token
	get_tree().create_timer(LOCAL_FIRST_TRY_S).timeout.connect(_join_local.bind(s))


func _join_local(s: LocalServer) -> void:
	if s != _local:
		return  # left meanwhile
	_local_tries += 1
	NetSession.join_local(_local_port)


## A join to our own server failed: it may still be starting up. True: trying again.
func _retry_local() -> bool:
	if _local == null or Lobby.roster.size() > 0 or not _local.running() or _local_tries >= LOCAL_TRIES:
		return false
	get_tree().create_timer(LOCAL_RETRY_S).timeout.connect(_join_local.bind(_local))
	return true


## Why we lost our own server: it could not start (its reason, from its log), it stopped (a
## crash), else the reason given.
func _local_reason(reason: String) -> String:
	if _local == null or _local.running():
		return reason
	var log_text: String = FileAccess.get_file_as_string(_local.log_path)
	var at: int = log_text.find(SERVER_FAIL_MARK)
	if at >= 0:
		var why: String = log_text.substr(at + SERVER_FAIL_MARK.length()).get_slice("\n", 0).strip_edges()
		return LOCAL_START_FAILED % why
	return LOCAL_FAILED % ProjectSettings.globalize_path(_local.log_path)


## `-- --warmup-probe`: loads the map offline, times its warm-up twice (each view's frame and the
## pipelines compiled for it), prints it all and quits. For measuring the first-draw stall in a build.
func _warmup_probe() -> void:
	await get_tree().process_frame
	var t0: int = Time.get_ticks_msec()
	load_match()
	print("Probe: map loaded in %d ms" % (Time.get_ticks_msec() - t0))
	for i: int in 2:
		var w0: int = Time.get_ticks_msec()
		await MapWarmup.run(_match, _match.combat().spawn_points, true)
		print("Probe: warm-up %d drawn in %d ms" % [i + 1, Time.get_ticks_msec() - w0])
	await _probe_bench(_match.combat().spawn_points)
	get_tree().quit()


## Frame times with vsync and the FPS cap off: BENCH_FRAMES frames turning slowly at each of three
## spawn points. Prints the average and 1% worst frame, and the renderer's own CPU / GPU times.
func _probe_bench(spots: Array[Vector3]) -> void:
	const BENCH_FRAMES: int = 200
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var cam := Camera3D.new()
	cam.fov = 100.0
	_match.add_child(cam)
	cam.make_current()
	var frames: PackedFloat32Array = []
	var gpu: float = 0.0
	var cpu: float = 0.0
	for s: int in mini(3, spots.size()):
		var at: Vector3 = spots[floori(float(s * spots.size()) / mini(3, spots.size()))] + Vector3.UP * 1.4
		for f: int in 30:  # settle at the new spot
			cam.global_transform = Transform3D(Basis(Vector3.UP, 0.0), at)
			await get_tree().process_frame
		var t: int = Time.get_ticks_usec()
		for f: int in BENCH_FRAMES:
			cam.global_transform = Transform3D(Basis(Vector3.UP, TAU * f / BENCH_FRAMES), at)
			await get_tree().process_frame
			var now: int = Time.get_ticks_usec()
			frames.append((now - t) / 1000.0)
			t = now
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
			cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
	cam.free()
	var n: int = frames.size()
	var total: float = 0.0
	for x: float in frames:
		total += x
	frames.sort()
	var worst: float = 0.0
	for i: int in range(n - maxi(1, n / 100), n):
		worst += frames[i]
	worst /= maxi(1, n / 100)
	print("Probe bench (%s, %dx%d): %.2f ms a frame (%.0f fps), 1%% worst %.2f ms, render CPU %.2f ms, GPU %.2f ms" % [
			RenderingServer.get_current_rendering_driver_name(), DisplayServer.window_get_size().x,
			DisplayServer.window_get_size().y, total / n, 1000.0 * n / total, worst, cpu / n, gpu / n])


func _start_from_args() -> void:
	var port: int = NetSession.DEFAULT_PORT
	var address: String = ""
	var hosting: bool = false
	var local: bool = false
	var steam_side: bool = false
	var dual_port: int = 0
	if "--warmup-probe" in OS.get_cmdline_user_args():
		_warmup_probe()
		return
	for arg: String in OS.get_cmdline_user_args():
		if arg == "--host":
			hosting = true
		elif arg == "--server":
			_server = true
		elif arg == "--local-server":
			local = true
		elif arg == "--steam":
			steam_side = true
		elif arg.begins_with("--dual-port="):
			dual_port = arg.substr(12).to_int()
		elif arg.begins_with("--owner-token="):
			NetSession.owner_token = arg.substr(14)
		elif arg.begins_with("--join="):
			address = arg.substr(7)
		elif arg.begins_with("--port="):
			port = arg.substr(7).to_int()
		elif arg.begins_with("--server-log="):
			_server_log = arg.substr(13)
	if not OS.is_debug_build():  # a player's build: Steam only
		address = ""
		hosting = false
		dual_port = 0
		if _server and not steam_side:
			push_error("Main: " + SERVER_FAIL_MARK + "a release build serves over Steam only (--steam)")
			_quit_game.call_deferred()
			return
	if address != "":
		join_enet(address, port)
	elif _server:
		host_server(port, dual_port, steam_side)
	elif hosting and local:
		host_local(port)
	elif hosting:
		host_enet(port)
	else:
		var lobby_id: int = SteamLobbies.launch_lobby(OS.get_cmdline_args())
		if lobby_id != 0 and NetSession.steam.available():
			NetSession.steam.request_join(lobby_id)  # a game lobby is joined, a party lobby entered


func _show_browser() -> void:
	var b := BROWSER_SCENE.instantiate() as BrowserScreen
	b.lobbies = NetSession.steam
	_set_screen(b)
	b.back_pressed.connect(show_main_menu)
	b.join_pressed.connect(join_steam)


## Host, any transport: the lobby opens with us in it, named by Steam (or "Player 1" over ENet).
func _on_hosted() -> void:
	if _training:
		_training = false
		var me: String = NetSession.steam.persona_name() if NetSession.steam.available() else ""
		Lobby.host_training(me if me != "" else HOST_NAME)
		return
	var host_name: String = NetSession.steam.persona_name() if NetSession.is_steam() else ""
	Lobby.host_init(host_name if host_name != "" else HOST_NAME, not _server)


## Replaces the current screen (null: none, the match shows through). The screen already up is
## left alone: every Lobby.changed mid-match asks for null again, and recapturing the mouse each
## time would undo the player's Esc.
func _set_screen(screen: Control) -> void:
	if screen == _screen:
		return
	if _screen != null:
		_ui.remove_child(_screen)
		_screen.queue_free()
	_screen = screen
	if screen != null:
		close_pause()  # the match ended under it, or we left
		_ui.add_child(screen)
		_ui.move_child(screen, 0)  # under any settings overlay
	_update_menu_state()


func _on_lobby_changed() -> void:
	if Lobby.roster.is_empty():
		return
	if not _server and Lobby.roster.has(multiplayer.get_unique_id()):
		NetSession.party.set_game_lobby(NetSession.steam.lobby_id)  # a leader's party comes after
	if _quick != null and Lobby.roster.has(multiplayer.get_unique_id()):
		# Quick play is in: a lobby it found, or its own, which the server opens to everyone now
		if _quick_hosting and Lobby.has_controls():
			Lobby.set_quick(_quick.mode)
		_quick = null
		_quick_hosting = false
	# A client the host started a match for between its handshake and its ready never got the start
	# event. (Not the host: it loads its map last, on match_started, once everyone is ready.)
	if not Lobby.is_host() and Lobby.phase != Lobby.Phase.LOBBY and _match == null:
		_load_match_covered()
	if Lobby.phase != _traced_phase:
		_traced_phase = Lobby.phase
		StartTrace.mark("phase %s (tick %d)" % [Lobby.Phase.keys()[Lobby.phase], NetworkTime.tick])
	match Lobby.my_screen():
		Lobby.Phase.LOBBY:
			show_lobby_room()
		Lobby.Phase.IN_MATCH:
			if _match != null:
				_set_screen(null)
		Lobby.Phase.ENDING:
			if _match != null and not _screen is EndScreen:
				show_end_screen(Lobby.result)


func _on_match_started() -> void:
	if Lobby.is_host():
		load_match()
	else:
		await _load_match_covered()
		if _match == null or not multiplayer.has_multiplayer_peer():
			return  # left while it loaded
		Lobby.req_map_ready.rpc_id(Lobby.HOST_ID)
	if Lobby.in_match():
		_set_screen(null)


func _on_match_over(text: String) -> void:
	show_end_screen(text)


func _on_back_to_lobby() -> void:
	free_match()
	show_lobby_room()


## Joiner: a join into a running match loads it as a spectator before telling the host we are ready.
## Lobby's own handshake handler runs first (it is connected earlier, as an autoload) and has already
## put the host's settings and phase in Lobby, which load_match() configures the map from.
func _on_handshake(phase: int, _settings: Dictionary) -> void:
	if phase != Lobby.Phase.LOBBY:
		load_match()
	NetSession.finish_join()


func _on_disconnected(reason: String) -> void:
	if _retry_local() or _retry_quick():
		return
	leave(_local_reason(reason))


func _on_failed(reason: String) -> void:
	if _server:
		push_error("Main: " + SERVER_FAIL_MARK + reason)
		_quit_game.call_deferred()
		return
	if _retry_local() or _retry_quick():
		return
	leave(_local_reason(reason))
