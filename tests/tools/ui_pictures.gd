extends MoveTestBase
## Takes a picture of every HUD and menu part at 1920x1080, always the same way (flat gray instead
## of the map, made-up names and news, a fixed frame rate), and compares each with the approved one.
## Run it through tests/tools/ui_pictures.sh, which explains the commands.
##   --out=<dir>  --ref=<dir>  --only=<part of a name>
## Prints SAME, CHANGED (with how much, and a <name>.diff.png: the new picture dimmed, what moved in
## red) or NEW for each, and exits 1 when anything changed, is new or is missing.

## A pixel counts as changed when a channel moved by more than this (0..255): antialiasing noise stays under it.
const PIXEL_STEP: int = 12
## Changed pixels allowed before a picture counts as changed.
const ALLOWED_PIXELS: int = 40
const SIZE: Vector2i = Vector2i(1920, 1080)
const GRAY: Color = Color(0.36, 0.38, 0.37)


## News that never changes and never goes online.
class FixedFeed:
	extends NewsFeed

	func _ready() -> void:
		pass

	func notes() -> Array[Dictionary]:
		return [{"tag": "v2026.12.05.1", "body": "**New**\n- A new thing that takes more than one line to say, so the text wraps.\n- Another.\n\n**Fixed**\n- A bug."}]

	func next() -> String:
		return "**New**\n- Something to come."


var _out: String = ""
var _ref: String = ""
var _only: String = ""
var _taken: PackedStringArray = []
var _bad: int = 0


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--ref="):
			_ref = a.trim_prefix("--ref=")
		elif a.begins_with("--only="):
			_only = a.trim_prefix("--only=")
	DirAccess.make_dir_recursive_absolute(_out)
	GameTheme.install()
	MenuBackdrop.plain = true
	get_tree().root.size = SIZE
	GameSettings.apply_ui_scale()
	get_viewport().disable_3d = true
	RenderingServer.set_default_clear_color(GRAY)
	await _menus()
	await _settings()
	await _lobby()
	await _hud()
	if _only == "" and _ref != "":
		for f: String in DirAccess.get_files_at(_ref):
			if f.ends_with(".png") and not f.get_basename() in _taken:
				_bad += 1
				print("MISSING %s: approved before, not taken now" % f.get_basename())
	print("RESULT: %s (%d pictures, %d to look at)" % ["SAME" if _bad == 0 else "CHANGED", _taken.size(), _bad])
	get_tree().quit(0 if _bad == 0 else 1)


func _menus() -> void:
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	add_child(menu)
	menu.set_steam_available(true)
	var news := menu.get_node(^"NewsPanel") as NewsPanel
	var feed := FixedFeed.new()
	news.add_child(feed)
	news.feed = feed
	news.refresh()
	await _shot("menu_main")
	menu.show_play_list()
	await _shot("menu_play")
	menu.show_quick_play()
	await _shot("menu_quick_play")
	menu.free()
	var browser: Control = (load("res://ui/main/browser.tscn") as PackedScene).instantiate() as Control
	add_child(browser)
	var found: Array[Dictionary] = []
	for i: int in 3:
		found.append({"id": i + 1, "name": ["Player One", "A Very Long Steam Name", "Third"][i], "version": GameVersion.current(),
				"mode": ["ffa", "tag", "scrapyard"][i], "status": ["lobby", "playing", "lobby"][i], "players": [2, 8, 1][i], "max": 8, "friend": i == 0})
	browser.call(&"show_lobbies", found)
	await _shot("browser")
	browser.free()
	for scene: String in ["pause_menu", "end_screen"]:
		var screen: Control = (load("res://ui/main/%s.tscn" % scene) as PackedScene).instantiate() as Control
		add_child(screen)
		if scene == "end_screen":
			screen.set_process(false)
			screen.call(&"show_result", "Player One wins!", 10.0, _rows(), [] as Array[int])
		await _shot(scene)
		screen.free()


func _settings() -> void:
	var screen := (load("res://ui/settings/settings_screen.tscn") as PackedScene).instantiate() as SettingsScreen
	add_child(screen)
	for page: Array in [["General", ""], ["Controls", "Mouse"], ["Controls", "Key bindings"], ["Interface", "HUD"],
			["Interface", "Sizes"], ["Video", "Display"], ["Video", "Graphics"], ["Audio", ""]]:
		screen.open_tab(page[0], page[1])
		await _shot("settings_%s" % ("%s_%s" % page if page[1] != "" else str(page[0])).to_lower().replace(" ", "_"))
	screen.free()


func _lobby() -> void:
	Lobby.host_init("Player One")
	var mine: Dictionary = Lobby.roster[1] as Dictionary
	mine.merge({"color": 5, "weapon": "ar", "active": "hider", "passive": "killstreak"}, true)  # not the last or a random pick
	for id: int in [2, 3]:
		var e: Dictionary = mine.duplicate()
		e.merge({"name": ["Player Two", "A Very Long Steam Name"][id - 2], "color": id, "steam_id": id, "weapon": "gl", "lobby_ready": id == 2}, true)
		Lobby.roster[id] = e
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	room.saved_path = ""  # this PC's remembered loadout stays out of it
	add_child(room)
	room.refresh()
	await _shot("lobby")
	(room.get_node(^"%ChangeMatch") as Button).pressed.emit()
	await _shot("lobby_match_settings")
	room.free()
	var loadout := LoadoutScreen.new()
	add_child(loadout)
	await _shot("loadout")
	loadout.free()
	Lobby.reset()


func _hud() -> void:
	await _setup()
	var combat := Combat.new()
	add_child(combat)
	var hud := (load("res://ui/player_hud.tscn") as PackedScene).instantiate() as PlayerHud
	add_child(hud)
	hud.combat = combat
	await _place(Vector3(0, 0.05, 60))
	_p.set_physics_process(false)
	hud.bind(_p)
	var s: AbilitySlots = _p.slots
	var w: PlayerWeapon = _p.weapon
	s.active = load("res://abilities/active/grapple.tres") as Ability
	s.passive = load("res://abilities/passive/killstreak.tres") as Ability
	s.streak = 3
	w.weapon_id = "ar"
	w.refill()
	await _shot("hud_ready", 45)
	_p.health.apply(22.0, 100.0)
	s.active_cd = s.active.cd * 0.6
	w.reloading = w.reload_time() * 0.4
	await _shot("hud_low_cooling_reload", 45)
	_p.health.apply(100.0, 100.0)
	s.active_cd = 0.0
	w.reloading = 0.0
	s.active = load("res://abilities/active/hider.tres") as Ability
	s.invis_t = (s.active as HiderAbility).time * 0.6
	w.weapon_id = "gl"
	w.refill()
	await _shot("hud_running", 45)
	s.invis_t = 0.0
	w.weapon_id = "bat"
	for k: int in 3:
		combat.kill_feed.emit([2, 3, 2][k], [3, 2, 3][k], ["ar", "bat", "sniper"][k], k == 2)
	await _shot("hud_bat_kill_feed", 45)
	for id: String in Loadout.actives():
		if id != "":
			s.active = load("res://abilities/active/%s.tres" % id) as Ability
			await _shot("hud_icon_%s" % id, 45)
	hud.scoreboard.show_rows(_rows(), [2, 1] as Array[int], 1)
	hud.scoreboard.visible = true
	hud.set_process(false)
	await _shot("hud_scoreboard")
	hud.free()
	var board := ScrapyardHud.new()
	add_child(board)
	board.visible = true
	board.set_process(false)
	board.wave_label.text = "WAVE 3"
	board.status.text = "12 robots left"
	board.banner.text = "WAVE 3 CLEARED"
	board.banner.visible = true
	await _shot("hud_scrapyard")
	board.free()


func _rows() -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	for i: int in 4:
		rows.append({"id": i + 1, "name": ["Player One", "Player Two", "A Very Long Steam Name", "Four"][i], "team": i % 2,
				"kills": [12, 9, 9, 2][i], "deaths": [3, 5, 8, 11][i], "ping": [0, 34, 51, 120][i]})
	return rows


## Takes the picture after `frames` frames and compares it.
func _shot(n: String, frames: int = 12) -> void:
	if _only != "" and not n.contains(_only):
		return
	for i: int in frames:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGB8)
	img.save_png(_out.path_join(n + ".png"))
	_taken.append(n)
	var old_path: String = _ref.path_join(n + ".png")
	if _ref == "" or not FileAccess.file_exists(old_path):
		_bad += 1
		print("NEW %s" % n)
		return
	var old := Image.new()
	if old.load(old_path) != OK or old.get_size() != img.get_size():
		_bad += 1
		print("CHANGED %s: the approved picture can't be compared (its size or file)" % n)
		return
	old.convert(Image.FORMAT_RGB8)
	var count: int = _compare(old, img, _out.path_join(n + ".diff.png"))
	if count > ALLOWED_PIXELS:
		_bad += 1
		print("CHANGED %s: %d pixels" % [n, count])
	else:
		print("SAME %s" % n)


## How many pixels differ; when that is too many, saves the picture that shows where.
func _compare(old: Image, now: Image, diff_path: String) -> int:
	var a: PackedByteArray = old.get_data()
	var b: PackedByteArray = now.get_data()
	if a == b:
		return 0
	var d: PackedByteArray = b.duplicate()
	var count: int = 0
	for i: int in range(0, a.size(), 3):
		if maxi(absi(a[i] - b[i]), maxi(absi(a[i + 1] - b[i + 1]), absi(a[i + 2] - b[i + 2]))) > PIXEL_STEP:
			count += 1
			d[i] = 255
			d[i + 1] = 30
			d[i + 2] = 30
		else:
			d[i] = b[i] / 3
			d[i + 1] = b[i + 1] / 3
			d[i + 2] = b[i + 2] / 3
	if count > ALLOWED_PIXELS:
		Image.create_from_data(now.get_width(), now.get_height(), false, Image.FORMAT_RGB8, d).save_png(diff_path)
	return count
