extends Node
## Screenshots of the update prompt over the main menu, with long patch notes in their scroll box
## (docs/decisions/2026-12-09-release-names-and-notes.md). Needs a window:
##   tools/run_background.sh res://tests/tools/update_shots.tscn -- --out=<dir>
## Saves update_top.png, update_scrolled.png and update_short.png at 1920x1080, then quits.

var _out: String = "user://update_shots"


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	GameTheme.install()
	get_tree().root.size = Vector2i(1920, 1080)
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	add_child(menu)
	var notes: String = ""
	for f: String in DirAccess.get_files_at("res://docs/release-notes"):
		if f.begins_with("v") and f.ends_with(".md"):
			notes += FileAccess.get_file_as_string("res://docs/release-notes".path_join(f)) + "\n"
	var u := await _prompt(notes)
	await _shot("update_top.png")
	u._scroll.scroll_vertical = int(u._scroll.get_v_scroll_bar().max_value)
	await _shot("update_scrolled.png")
	u.free()
	await _prompt("**New**\n- A short note.\n\n**Fixed**\n- Another one.")
	await _shot("update_short.png")
	print("RESULT: PASS")
	get_tree().quit(0)


func _prompt(notes: String) -> Updater:
	var u := Updater.new()
	add_child(u)
	u._own = {"tag": "v2026.12.09.1"}
	u._release = {"tag_name": "v2026.12.10.1", "body": notes, "assets": []}
	# A made-up download, so the prompt offers Update now as a real release does (no download for
	# this platform, or a folder it can't write to, shows Open download page instead).
	u._asset = {"name": "creation-auto-update-windows.zip", "browser_download_url": "", "size": 0}
	u._show_prompt()
	await get_tree().process_frame
	return u


func _shot(file: String) -> void:
	for i: int in 10:
		await get_tree().process_frame
	var path: String = _out.path_join(file)
	get_viewport().get_texture().get_image().save_png(path)
	print("SAVED %s" % ProjectSettings.globalize_path(path))
