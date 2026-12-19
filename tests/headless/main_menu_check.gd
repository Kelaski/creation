extends Node
## The main menu's layout (docs/decisions/2026-12-08-main-menu-play.md): one Play button opens the
## play list (Quick play, Host a game, Browse games, Back) in place of the main list; Banned players
## sits with the party's buttons, not in the main list.
##   godot --headless --path . res://tests/headless/main_menu_check.tscn

var _failed: int = 0


func _ready() -> void:
	await _run_layout()
	await _run_credit()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _run_layout() -> void:
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	add_child(menu)
	await _frames(2)
	var main_list := menu.get_node_or_null(^"%MainList") as Control
	var play_list := menu.get_node_or_null(^"%PlayList") as Control
	_check(main_list != null and play_list != null, "a main list and a play list")
	if main_list == null or play_list == null:
		menu.queue_free()
		return
	_check(_texts(main_list) == ["Play", "Training", "Settings", "Quit"], "main list: Play, Training, Settings, Quit (%s)" % [_texts(main_list)])
	_check(main_list.visible and not play_list.visible, "starts on the main list")
	_check(is_equal_approx(main_list.get_combined_minimum_size().y, play_list.get_combined_minimum_size().y),
			"both lists take the same height, so the title and party don't move when they swap (%s / %s)"
			% [main_list.get_combined_minimum_size().y, play_list.get_combined_minimum_size().y])
	_check(_texts(play_list) == ["Quick play", "Host a game", "Browse games", "Back"],
			"play list: Quick play, Host a game, Browse games, Back (%s)" % [_texts(play_list)])
	var play := menu.get_node(^"%Play") as Button
	_check(play.theme_type_variation == &"AccentButton", "Play is the one amber button")
	_check(play.disabled, "no Steam: Play is off")
	menu.set_steam_available(true)
	_check(not play.disabled, "Steam: Play is on")

	play.pressed.emit()
	_check(play_list.visible and not main_list.visible, "Play swaps in the play list")
	var hosted: Array[bool] = []
	var browsed: Array[bool] = []
	menu.host_pressed.connect(func() -> void: hosted.append(true))
	menu.browse_pressed.connect(func() -> void: browsed.append(true))
	(menu.get_node(^"%Host") as Button).pressed.emit()
	(menu.get_node(^"%Browse") as Button).pressed.emit()
	_check(hosted.size() == 1 and browsed.size() == 1, "Host a game and Browse games still lead on")
	(menu.get_node(^"%QuickPlay") as Button).pressed.emit()
	var panel := menu.get_node_or_null(^"QuickPlayPanel") as QuickPlayPanel
	_check(panel != null and panel.visible, "Quick play opens its mode picker")
	if panel != null:
		panel.close()
	(menu.get_node(^"%Back") as Button).pressed.emit()
	_check(main_list.visible and not play_list.visible, "Back returns to the main list")
	play.pressed.emit()
	var esc := InputEventAction.new()
	esc.action = &"ui_cancel"
	esc.pressed = true
	menu._unhandled_input(esc)
	_check(main_list.visible and not play_list.visible, "Esc returns to the main list")

	_check(_texts(main_list).find("Banned players") == -1, "Banned players is not a main button")
	var strip := menu.get_node_or_null(^"%PartyStrip") as PartyStrip
	_check(strip != null, "a party strip")
	if strip != null:
		var bans := strip.bans_button()
		_check(bans != null and bans.text == "Banned players" and bans.get_parent() == strip.invite_button().get_parent(),
				"Banned players sits beside the party's buttons")
		bans.pressed.emit()
		var ui := menu.get_node_or_null(^"BannedPlayers") as BannedPlayers
		_check(ui != null and ui.visible, "it opens the ban list")
	menu.queue_free()
	await _frames(2)


## The studio credit, bottom right, level with the version in the other corner
## (docs/decisions/2026-12-19-studio-name.md).
func _run_credit() -> void:
	var version := VersionLabel.new()
	add_child(version)
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	add_child(menu)
	await _frames(3)
	var credit := menu.get_node_or_null(^"Backdrop/Credit") as Label
	_check(credit != null, "a studio credit")
	if credit != null:
		_check(credit.text == "© ESP Studios", "it reads © ESP Studios (%s)" % credit.text)
		_check(credit.mouse_filter == Control.MOUSE_FILTER_IGNORE, "it never takes a click")
		var screen: Vector2 = menu.get_viewport_rect().size
		var at: Rect2 = credit.get_global_rect()
		var other: Rect2 = version.label.get_global_rect()
		_check(absf((screen.x - at.end.x) - other.position.x) < 1.0,
				"as far from the right edge as the version is from the left (%s / %s)" % [at, other])
		_check(credit.horizontal_alignment == HORIZONTAL_ALIGNMENT_RIGHT or at.size.x <= credit.get_minimum_size().x + 1.0,
				"its text reaches the right end of its box")
		_check(absf(at.end.y - other.end.y) < 1.0, "level with the version (%s / %s)" % [at, other])
	menu.queue_free()
	version.queue_free()
	await _frames(2)


func _texts(list: Control) -> Array[String]:
	var out: Array[String] = []
	for c: Node in list.get_children():
		if c is Button:
			out.append((c as Button).text)
	return out


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
