extends Node
## Screenshots of the main menu: the main list and the play list
## (docs/decisions/2026-12-08-main-menu-play.md). Needs a window:
##   tools/run_background.sh res://tests/tools/menu_shots.tscn -- --out=<dir>
## Saves menu_main.png and menu_play.png at 1920x1080, then quits.

var _out: String = "user://menu_shots"


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	GameTheme.install()
	get_tree().root.size = Vector2i(1920, 1080)
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	menu.party = NetSession.party  # as Main does: Invite to party is on
	add_child(menu)
	menu.set_steam_available(true)
	await _shot("menu_main.png")
	menu.show_play_list()
	await _shot("menu_play.png")
	print("RESULT: PASS")
	get_tree().quit(0)


func _shot(file: String) -> void:
	for i: int in 10:
		await get_tree().process_frame
	var path: String = _out.path_join(file)
	get_viewport().get_texture().get_image().save_png(path)
	print("SAVED %s" % ProjectSettings.globalize_path(path))
