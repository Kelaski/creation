extends Node
## Screenshots of the main menu (the main list with the news window, the play list) and the lobby: as
## host, its match settings open, as a friend, Training's and
## a Training match's HUD. Needs a window:
##   tools/run_background.sh res://tests/tools/menu_shots.tscn -- --out=<dir>
## Saves them at 1920x1080, then quits.

var _out: String = "user://menu_shots"


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	GameTheme.install()
	get_tree().root.size = Vector2i(1920, 1080)
	GameSettings.apply_ui_scale()
	var map := MenuMap.new()  # Main's live map behind the menus
	add_child(map)
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	menu.party = NetSession.party  # as Main does: Invite to party is on
	add_child(menu)
	menu.set_steam_available(true)
	while not map.live():
		await get_tree().process_frame
	await get_tree().create_timer(MenuMap.FADE_SECONDS + 1.0).timeout
	await _shot("menu_main.png")
	menu.show_play_list()
	await _shot("menu_play.png")
	menu.show_main_list()
	(menu.get_node(^"NewsPanel") as NewsPanel).next_tab().button_pressed = true
	(menu.get_node(^"NewsPanel") as NewsPanel).refresh()
	await _shot("menu_next.png")
	var settings := (load("res://ui/settings/settings_screen.tscn") as PackedScene).instantiate() as SettingsScreen
	add_child(settings)
	await _shot("settings_over_menu.png")
	settings.free()
	menu.free()
	await _crosshair_tab()
	await _lobby()
	map.free()
	await _training_match()
	print("RESULT: PASS")
	get_tree().quit(0)


func _lobby() -> void:
	Lobby.host_init("Player 1")
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	add_child(room)
	await _shot("lobby_host.png")
	for id: int in [2, 3, 4]:  # friends, with a long name and loadout
		var e: Dictionary = (Lobby.roster[1] as Dictionary).duplicate()
		e.merge({"name": "Player %d" % id if id != 3 else "A Very Long Steam Name", "color": id, "steam_id": id, "weapon": "gl", "lobby_ready": id == 2}, true)
		Lobby.roster[id] = e
	room.refresh()
	await _shot("lobby_friends.png")
	var menus: Array[Node] = room.get_node(^"%Players").find_children("*", "MenuButton", true, false)
	(menus[1] as MenuButton).show_popup()
	await _shot("lobby_player_menu.png")
	(menus[1] as MenuButton).get_popup().hide()
	var loadout := LoadoutScreen.new()  # the in-match one
	add_child(loadout)
	await _shot("loadout_screen.png")
	loadout.free()
	(room.get_node(^"%ChangeMatch") as Button).pressed.emit()
	await _shot("lobby_settings.png")
	(room.get_node(^"%MatchDone") as Button).pressed.emit()
	Lobby.host_training("Player 1")
	room.refresh()
	await _shot("lobby_training.png")
	(room.get_node(^"%ChangeMatch") as Button).pressed.emit()
	await _shot("lobby_training_settings.png")
	(room.get_node(^"%MatchDone") as Button).pressed.emit()
	await _sized(room, Vector2i(2560, 1440), "lobby_1440p.png")
	await _sized(room, Vector2i(3840, 2160), "lobby_4k.png")
	await _sized(room, Vector2i(3440, 1440), "lobby_ultrawide.png")
	room.free()
	Lobby.reset()


## Settings > Crosshair, its top and its reload ring options, with the ring on.
func _crosshair_tab() -> void:
	GameSettings.reset_crosshair()
	GameSettings.set_value(&"crosshair_ring", true)
	var screen := (load("res://ui/settings/settings_screen.tscn") as PackedScene).instantiate() as SettingsScreen
	add_child(screen)
	var tabs := screen.get_node(^"%Tabs") as TabContainer
	tabs.current_tab = tabs.get_node(^"Crosshair").get_index()
	await get_tree().create_timer(0.8).timeout
	await _shot("settings_crosshair.png")
	(tabs.get_node(^"Crosshair").find_children("*", "ScrollContainer", true, false)[0] as ScrollContainer).scroll_vertical = 9999
	await _shot("settings_reload_ring.png")
	for page: Array in [["General", ""], ["Controls", "Mouse"], ["Controls", "Key bindings"], ["Interface", "HUD"],
			["Interface", "Minimap"], ["Interface", "Sizes"], ["Video", "Display"], ["Video", "Graphics"], ["Audio", ""]]:
		screen.open_tab(page[0], page[1])
		await _shot("settings_%s.png" % ("%s_%s" % page if page[1] != "" else page[0]).to_lower().replace(" ", "_"))
	screen.open_tab("Video", "Display")
	await _sized(screen, Vector2i(2560, 1440), "settings_video_display_1440p.png")
	screen.free()
	GameSettings.reset_crosshair()


## Training as you play it: the HUD on the map.
func _training_match() -> void:
	var main := (load("res://ui/main/main.tscn") as PackedScene).instantiate() as Main
	add_child(main)
	await get_tree().process_frame
	main.host_training()
	await get_tree().create_timer(0.5).timeout
	Lobby.start_match()
	for i: int in 600:
		await get_tree().create_timer(0.1).timeout
		var m := main.get_node_or_null(^"Match") as NetTestMap
		if m != null and m.local_player() != null and main.current_screen() == null:
			break
	await get_tree().create_timer(3.0).timeout
	await _shot("training_match.png")
	main.leave()


## A shot at another window size (the UI scale follows it), then back to 1080p.
func _sized(_room: Control, size: Vector2i, file: String) -> void:
	get_tree().root.size = size
	GameSettings.apply_ui_scale()
	await _shot(file)
	get_tree().root.size = Vector2i(1920, 1080)
	GameSettings.apply_ui_scale()


func _shot(file: String) -> void:
	for i: int in 10:
		await get_tree().process_frame
	var path: String = _out.path_join(file)
	get_viewport().get_texture().get_image().save_png(path)
	print("SAVED %s" % ProjectSettings.globalize_path(path))
