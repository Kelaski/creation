extends Control
## Screenshot of the invite screen with real Steam friends and their avatars
## (docs/decisions/2026-12-08-lobby-invites.md). Needs a window and Steam signed in:
##   <godot> --path . res://tests/tools/invite_shots.tscn -- --out=<dir>
## Waits up to 15 s for the avatars, saves invite_list.png, prints each friend and whether their
## picture arrived, then quits.

const WAIT_S: float = 15.0

var _out: String = "user://invite_shots"


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	get_tree().root.size = Vector2i(1920, 1080)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = GameTheme.BG.darkened(0.3)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var steam: SteamLobbies = NetSession.steam  # the autoload's: Steam is initialized once per game
	if not steam.init():
		print("RESULT: FAIL Steam init: %s" % steam.error())
		get_tree().quit(1)
		return
	var ui := InviteFriends.new()
	ui.avatars = Avatars.for_steam(steam)
	add_child(ui)
	var friends: Array[Dictionary] = steam.friends()
	ui.show_friends(friends)
	var left: float = WAIT_S
	while left > 0.0 and not _all_in(ui, friends):
		await get_tree().create_timer(0.25).timeout
		left -= 0.25
	ui.show_friends(friends)
	for i: int in 3:
		await get_tree().process_frame
	for f: Dictionary in friends:
		var pic: TextureRect = ui.picture_of(f["id"] as int)
		print("FRIEND %s avatar=%s" % [f["name"], pic != null and pic.visible])
	var path: String = _out.path_join("invite_list.png")
	get_viewport().get_texture().get_image().save_png(path)
	print("SAVED %s" % ProjectSettings.globalize_path(path))
	print("RESULT: PASS")
	get_tree().quit(0)


func _all_in(ui: InviteFriends, friends: Array[Dictionary]) -> bool:
	for f: Dictionary in friends:
		var pic: TextureRect = ui.picture_of(f["id"] as int)
		if pic == null or not pic.visible:
			return false
	return true
