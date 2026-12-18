extends Node
## The added video settings (docs/decisions/2026-12-08-video-settings.md): window mode, monitor,
## anti-aliasing, upscaler, brightness, glow, ambient occlusion and the quality preset. Exits 0 on
## a pass:
##   godot --headless --path . res://tests/headless/video_settings_check.tscn

const PATH: String = "user://video_settings_check.cfg"
const SETTINGS_SCENE: PackedScene = preload("res://ui/settings/settings_screen.tscn")

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	GameSettings.path = PATH
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	test_defaults()
	test_viewport()
	test_environment()
	test_presets()
	test_fairness_limits()
	test_save_load_and_old_files()
	await test_screen()
	GameSettings.reset()
	GameSettings.apply_video()
	GameSettings.loaded = false
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func test_defaults() -> void:
	GameSettings.reset()
	_check(GameSettings.window_mode == 0 and GameSettings.monitor == -1, "defaults: windowed, monitor automatic")
	_check(GameSettings.antialiasing == 3 and GameSettings.upscaler == 0, "defaults: MSAA 2x + FXAA, bilinear upscaler")
	_check(is_equal_approx(GameSettings.brightness, 1.0) and GameSettings.glow and GameSettings.ssao == 1, "defaults: brightness 100%, glow on, low ambient occlusion")
	_check(VideoQuality.preset_of() == 1 and GameSettings.value(&"quality_preset") == 1, "the defaults are the Medium preset")


func test_viewport() -> void:
	var vp := SubViewport.new()
	add_child(vp)
	GameSettings.reset()
	VideoQuality.apply_viewport(vp)
	_check(vp.msaa_3d == Viewport.MSAA_2X and vp.screen_space_aa == Viewport.SCREEN_SPACE_AA_FXAA and not vp.use_taa, "MSAA 2x + FXAA sets both")
	var want: Array[Array] = [
		[0, Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED, false],
		[1, Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_FXAA, false],
		[2, Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_SMAA, false],
		[4, Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_FXAA, false],
		[5, Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED, true],
	]
	for w: Array in want:
		GameSettings.set_value(&"antialiasing", w[0])
		VideoQuality.apply_viewport(vp)
		_check(vp.msaa_3d == w[1] and vp.screen_space_aa == w[2] and vp.use_taa == w[3], "anti-aliasing %s" % VideoQuality.ANTIALIASING[w[0]])
	GameSettings.set_value(&"upscaler", 2)
	VideoQuality.apply_viewport(vp)
	_check(vp.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR2 and not vp.use_taa, "FSR 2 turns TAA off (it is temporal already)")
	GameSettings.set_value(&"upscaler", 1)
	VideoQuality.apply_viewport(vp)
	_check(vp.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR, "FSR 1 upscaler")
	GameSettings.reset()
	GameSettings.apply_video()
	_check(get_tree().root.msaa_3d == Viewport.MSAA_2X and get_tree().root.scaling_3d_mode == Viewport.SCALING_3D_MODE_BILINEAR, "apply_video sets the root viewport")
	var root: Window = get_tree().root
	var shares := func() -> Array: return range(4).map(func(q: int) -> int: return root.get_positional_shadow_atlas_quadrant_subdiv(q))
	_check(shares.call() == [2, 2, 3, 4] and root.positional_shadow_atlas_size == 4096, "Medium: Godot's own layout of the lamps' shadows (%s)" % [shares.call()])
	GameSettings.shadows = 0
	GameSettings.apply_video()
	_check(shares.call() == [3, 3, 3, 3], "Low: equal places, or Godot draws a lamp's shadow again every frame (%s)" % [shares.call()])
	_check(root.positional_shadow_atlas_size / 8 >= GameSettings.SHADOW_SIZES[0] / 4, "...none smaller than the biggest of its own layout (%d px)" % (root.positional_shadow_atlas_size / 8))
	GameSettings.reset()
	GameSettings.apply_video()
	_check(shares.call() == [2, 2, 3, 4], "back on Medium: its own layout again")
	vp.free()


func test_environment() -> void:
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.add_to_group(VideoQuality.GROUP)
	add_child(we)
	GameSettings.reset()
	GameSettings.set_value(&"brightness", 1.1)
	GameSettings.set_value(&"glow", false)
	GameSettings.set_value(&"ssao", 2)
	GameSettings.apply_video()
	var env: Environment = we.environment
	_check(env.adjustment_enabled and is_equal_approx(env.adjustment_brightness, 1.1), "brightness reaches every graphics environment")
	_check(not env.glow_enabled and env.ssao_enabled, "glow off and ambient occlusion on reach it too")
	GameSettings.set_value(&"ssao", 0)
	GameSettings.apply_video()
	_check(not env.ssao_enabled, "ambient occlusion Off turns it off")
	we.free()
	var tod: Node = (load("res://world/time_of_day/arena_time_of_day.tscn") as PackedScene).instantiate()
	add_child(tod)
	var tod_env: WorldEnvironment = tod.get_node(^"WorldEnvironment") as WorldEnvironment
	_check(tod_env.is_in_group(VideoQuality.GROUP) and not tod_env.environment.ssao_enabled and not tod_env.environment.glow_enabled,
			"the arena's sky takes the settings when it is built")
	tod.free()
	GameSettings.reset()


func test_presets() -> void:
	GameSettings.reset()
	GameSettings.set_value(&"quality_preset", 0)
	_check(GameSettings.shadows == 0 and GameSettings.antialiasing == 1 and GameSettings.ssao == 0 and not GameSettings.glow, "Low: low shadows, FXAA, no AO, no glow")
	_check(VideoQuality.preset_of() == 0, "Low shows as Low")
	GameSettings.set_value(&"quality_preset", 2)
	_check(GameSettings.shadows == 2 and GameSettings.antialiasing == 4 and GameSettings.ssao == 2 and GameSettings.glow, "High: high shadows, MSAA 4x, high AO, glow")
	GameSettings.set_value(&"ssao", 1)
	_check(VideoQuality.preset_of() == VideoQuality.CUSTOM, "changing one setting makes it Custom")
	GameSettings.set_value(&"quality_preset", VideoQuality.CUSTOM)
	_check(GameSettings.ssao == 1 and GameSettings.shadows == 2, "picking Custom changes nothing")
	GameSettings.reset()


func test_fairness_limits() -> void:
	GameSettings.reset()
	GameSettings.set_value(&"brightness", 3.0)
	_check(is_equal_approx(GameSettings.brightness, VideoQuality.BRIGHTNESS_MAX), "brightness is capped at %d%%" % int(VideoQuality.BRIGHTNESS_MAX * 100))
	GameSettings.set_value(&"brightness", 0.1)
	_check(is_equal_approx(GameSettings.brightness, VideoQuality.BRIGHTNESS_MIN), "and floored at %d%%" % int(VideoQuality.BRIGHTNESS_MIN * 100))
	GameSettings.set_value(&"shadows", -1)
	_check(GameSettings.shadows == 0, "shadows can't go below Low (no Off)")
	GameSettings.reset()


func test_save_load_and_old_files() -> void:
	GameSettings.reset()
	GameSettings.window_mode = 2
	GameSettings.monitor = 1
	GameSettings.antialiasing = 5
	GameSettings.upscaler = 2
	GameSettings.brightness = 0.9
	GameSettings.glow = false
	GameSettings.ssao = 2
	GameSettings.save()
	GameSettings.load_file()
	_check(GameSettings.window_mode == 2 and GameSettings.monitor == 1 and GameSettings.antialiasing == 5 and GameSettings.upscaler == 2
			and is_equal_approx(GameSettings.brightness, 0.9) and not GameSettings.glow and GameSettings.ssao == 2, "every new video setting survives a save and a load")
	var cfg := ConfigFile.new()
	cfg.set_value("video", "fullscreen", true)
	cfg.set_value("video", "antialiasing", 99)
	cfg.set_value("video", "brightness", 9.0)
	cfg.save(PATH)
	GameSettings.load_file()
	_check(GameSettings.window_mode == 1, "an old file's Fullscreen becomes Borderless windowed")
	_check(GameSettings.antialiasing == VideoQuality.ANTIALIASING.size() - 1 and is_equal_approx(GameSettings.brightness, VideoQuality.BRIGHTNESS_MAX), "hand-edited values are clamped")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	GameSettings.reset()


func test_screen() -> void:
	GameSettings.reset()
	var s := SETTINGS_SCENE.instantiate() as SettingsScreen
	add_child(s)
	await get_tree().process_frame
	for k: StringName in [&"window_mode", &"monitor", &"quality_preset", &"shadows", &"antialiasing", &"ssao", &"upscaler"]:
		_check(s.control(k) is OptionButton, "Video has a %s dropdown" % k)
	_check(s.control(&"glow") is CheckBox and s.control(&"brightness") is HSlider and s.number_box(&"brightness") != null, "Video has the Bloom toggle and a brightness slider with its box")
	_check(s.control(&"fullscreen") == null, "the old Fullscreen toggle is gone (Window mode replaces it)")
	var labels: Array[String] = []
	for row: Node in (s.get_node(^"%Tabs/Video") as Node).find_children("*", "HBoxContainer", true, false):
		if row.get_child_count() > 0 and row.get_child(0) is Label:
			labels.append((row.get_child(0) as Label).text)
	for want: String in ["Display mode", "V-Sync", "Graphics preset", "Bloom", "Upscaling", "Anti-aliasing", "Ambient occlusion"]:
		_check(want in labels, "the Video tab says \"%s\", the usual name" % want)
	var monitor := s.control(&"monitor") as OptionButton
	_check(monitor.get_item_text(0) == "Automatic" and monitor.selected == 0, "Monitor starts on Automatic")
	var preset := s.control(&"quality_preset") as OptionButton
	_check(preset.selected == 1, "the preset shows Medium")
	preset.select(0)
	preset.item_selected.emit(0)
	_check(GameSettings.shadows == 0 and (s.control(&"shadows") as OptionButton).selected == 0 and (s.control(&"antialiasing") as OptionButton).selected == 1
			and not (s.control(&"glow") as CheckBox).button_pressed, "picking Low updates the settings and their widgets")
	var ao := s.control(&"ssao") as OptionButton
	ao.select(2)
	ao.item_selected.emit(2)
	_check(preset.selected == VideoQuality.CUSTOM, "changing ambient occlusion shows the preset as Custom")
	(s.number_box(&"brightness")).value = 110.0
	_check(is_equal_approx(GameSettings.brightness, 1.1), "the brightness box is in percent")
	var wm := s.control(&"window_mode") as OptionButton
	wm.select(1)
	wm.item_selected.emit(1)
	_check(GameSettings.window_mode == 1, "picking Borderless windowed sets the window mode")
	s.free()
	GameSettings.reset()
