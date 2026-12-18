extends Node
## What the live map behind the menus costs on this PC: how long it takes to come up, the longest
## frame while it does, then the frame rate with it, with the Low preset's still picture, and
## without it. Saves a picture of the menu over every street spot. Needs a window:
##   tools/run_background.sh res://tests/tools/menu_map_cost.tscn -- --out=<dir> [--size=2560x1440]

var _out: String = "user://menu_map"


func _ready() -> void:
	var size := Vector2i(1920, 1080)
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--size="):
			var wh: PackedStringArray = a.trim_prefix("--size=").split("x")
			size = Vector2i(int(wh[0]), int(wh[1]))
	DirAccess.make_dir_recursive_absolute(_out)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var main := (load("res://ui/main/main.tscn") as PackedScene).instantiate() as Main
	add_child(main)
	Engine.max_fps = 0
	get_tree().root.size = size
	GameSettings.apply_ui_scale()
	VideoQuality.use_preset(1)
	var map: MenuMap = MenuMap.current
	map._still = null
	var t0: int = Time.get_ticks_msec()
	var last: int = t0
	var longest: int = 0
	while (not map.live() or map._loading) and Time.get_ticks_msec() - t0 < 120000:
		await get_tree().process_frame
		longest = maxi(longest, Time.get_ticks_msec() - last)
		last = Time.get_ticks_msec()
	print("INFO up after %d ms, longest frame %d ms" % [Time.get_ticks_msec() - t0, longest])
	for i: int in MenuMap.SPOTS.size():
		map._t = MenuMap.SPOT_SECONDS * (i + 0.5)
		await _shot("spot_%d.png" % i)
	print("INFO live: %s" % await _rate())
	VideoQuality.use_preset(2)
	print("INFO live, High: %s" % await _rate())
	VideoQuality.use_preset(0)
	await get_tree().create_timer(0.5).timeout
	await _shot("low_still.png")
	print("INFO Low (still): live=%s %s" % [map.live(), await _rate()])
	MenuBackdrop.plain = true
	VideoQuality.use_preset(1)
	map.stop()
	print("INFO no map: %s" % await _rate())
	print("RESULT: PASS")
	get_tree().quit(0)


func _rate() -> String:
	await get_tree().create_timer(1.0).timeout
	var t0: int = Time.get_ticks_usec()
	var n: int = 0
	while Time.get_ticks_usec() - t0 < 4000000:
		await get_tree().process_frame
		n += 1
	return "%.2f ms a frame (%d fps), %d MB video memory" % [4000.0 / n, n / 4, int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0)]


func _shot(file: String) -> void:
	for i: int in 20:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(_out.path_join(file))
