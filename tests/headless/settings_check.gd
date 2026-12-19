extends Node
## GameSettings (save, load, apply), PlayerInput reading them, and the pause and settings screens.
## Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/settings_check.tscn

const PATH: String = "user://settings_check.cfg"
const PAUSE_SCENE: PackedScene = preload("res://ui/main/pause_menu.tscn")
const SETTINGS_SCENE: PackedScene = preload("res://ui/settings/settings_screen.tscn")

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	GameSettings.path = PATH
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	test_defaults_without_load()
	test_save_and_load_round_trip()
	test_rebind_and_reset()
	test_audio_buses()
	test_horizontal_fov()
	test_input_reads_settings()
	test_menu_blocks_input()
	await test_pause_menu()
	await test_settings_screen()
	await test_wheel_scrolls_not_sliders()
	await test_debug_stats_toggle()
	await test_menu_frame()
	GameSettings.reset()
	GameSettings.loaded = false
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func test_defaults_without_load() -> void:
	_check(not GameSettings.loaded, "nothing loads the settings file unless the game does")
	_check(not GameSettings.show_debug_stats, "debug stats are off by default")
	_check(is_equal_approx(GameSettings.sensitivity, 0.10) and is_equal_approx(GameSettings.ads_sensitivity, 1.0) and not GameSettings.invert_y, "control defaults: sensitivity 0.10, aim x1, no invert")
	_check(is_equal_approx(float(GameSettings.value(&"weapon_fov_h")), 70.0) and absf(GameSettings.horizontal_fov(GameSettings.WEAPON_FOV_MIN) - 60.0) < 0.01 and absf(GameSettings.horizontal_fov(GameSettings.WEAPON_FOV_MAX) - 90.0) < 0.01, "weapon FOV: 60-90 horizontal, default 70")
	_check(GameSettings.camera_motion == 1.0, "camera motion is at 100% by default")
	_check(is_equal_approx(GameSettings.fov, 120.0) and GameSettings.FOV_MIN == 90.0 and GameSettings.FOV_MAX == 130.0 and GameSettings.vsync and GameSettings.max_fps == 0 and is_equal_approx(GameSettings.render_scale, 1.0) and GameSettings.shadows == 1, "video defaults: FOV 120 (90-130), vsync, no cap, full scale, medium shadows")
	var p := PlayerInput.new()
	add_child(p)
	p.add_look(Vector2(10.0, 0.0))
	_check(is_equal_approx(p.yaw, -deg_to_rad(1.0)), "without loaded settings PlayerInput uses its own sensitivity (0.10)")
	p.free()


func test_save_and_load_round_trip() -> void:
	GameSettings.reset()
	GameSettings.sensitivity = 0.25
	GameSettings.ads_sensitivity = 0.6
	GameSettings.invert_y = true
	GameSettings.toggle_crouch = true
	GameSettings.manual_wallrun = true
	GameSettings.fov = 110.0
	GameSettings.window_mode = 2
	GameSettings.vsync = false
	GameSettings.max_fps = 144
	GameSettings.render_scale = 0.75
	GameSettings.ui_scale = 0.85
	GameSettings.set_value(&"size_hud", 0.7)
	GameSettings.show_speedometer = false
	GameSettings.damage_number_size = 2.5
	GameSettings.name_tag_size = 0.75
	GameSettings.show_debug_stats = true
	GameSettings.minimap_show = false
	GameSettings.minimap_size = 1.4
	GameSettings.minimap_zoom = 0.6
	GameSettings.minimap_rotate = false
	GameSettings.minimap_centered = false
	GameSettings.minimap_icon_scale = 1.5
	GameSettings.minimap_shape = 1
	GameSettings.minimap_opacity = 0.5
	GameSettings.shadows = 2
	GameSettings.weapon_fov = 50.0
	_check(GameSettings.sprint_fov, "the sprint FOV widening is on by default")
	GameSettings.sprint_fov = false
	_check(not GameSettings.censor_blood, "blood isn't censored by default")
	GameSettings.censor_blood = true
	GameSettings.camera_motion = 0.4
	GameSettings.volume_master = 0.8
	GameSettings.volume_sfx = 0.5
	GameSettings.volume_music = 0.3
	GameSettings.crosshair_style = 3
	GameSettings.crosshair_color = Color(1, 0, 1)
	GameSettings.crosshair_gap = 7.5
	GameSettings.crosshair_dot = false
	GameSettings.crosshair_t = true
	GameSettings.crosshair_ring = true
	GameSettings.crosshair_ring_gap = 14.0
	GameSettings.crosshair_ring_width = 5.0
	GameSettings.crosshair_ring_opacity = 0.6
	GameSettings.crosshair_ring_track = 0.1
	GameSettings.crosshair_ring_empties = true
	GameSettings.crosshair_ring_outline = false
	GameSettings.crosshair_ring_own_color = true
	GameSettings.crosshair_ring_color = Color(0, 0, 1)
	GameSettings.crosshair_scope_dot = false
	GameSettings.crosshair_outline = 2
	GameSettings.crosshair_outline_color = Color(1, 1, 1)
	GameSettings.save()
	GameSettings.reset()
	_check(is_equal_approx(GameSettings.sensitivity, 0.10), "reset puts the defaults back")
	GameSettings.load_file()
	var ok: bool = is_equal_approx(GameSettings.sensitivity, 0.25) and is_equal_approx(GameSettings.ads_sensitivity, 0.6) and GameSettings.invert_y \
			and GameSettings.toggle_crouch and GameSettings.manual_wallrun and is_equal_approx(GameSettings.fov, 110.0) and GameSettings.window_mode == 2 \
			and not GameSettings.vsync and GameSettings.max_fps == 144 and is_equal_approx(GameSettings.render_scale, 0.75) and GameSettings.shadows == 2 \
			and is_equal_approx(GameSettings.volume_master, 0.8) and is_equal_approx(GameSettings.volume_sfx, 0.5) and is_equal_approx(GameSettings.volume_music, 0.3)
	_check(ok and GameSettings.loaded, "every setting survives a save and a load")
	_check(is_equal_approx(GameSettings.weapon_fov, 50.0), "the weapon FOV survives a save and a load")
	_check(is_equal_approx(GameSettings.camera_motion, 0.4), "camera motion survives a save and a load")
	_check(GameSettings.censor_blood, "the censor blood toggle survives a save and a load")
	_check(not GameSettings.sprint_fov, "the sprint FOV toggle survives a save and a load")
	_check(is_equal_approx(GameSettings.ui_scale, 0.85), "the UI scale survives a save and a load")
	_check(is_equal_approx(float(GameSettings.value(&"size_hud")), 0.7), "a screen's size survives a save and a load")
	_check(not GameSettings.show_speedometer, "the speedometer toggle survives a save and a load")
	_check(is_equal_approx(GameSettings.damage_number_size, 2.5), "the damage number size survives a save and a load")
	_check(is_equal_approx(GameSettings.name_tag_size, 0.75), "the name tag size survives a save and a load")
	_check(GameSettings.show_debug_stats, "the debug stats toggle survives a save and a load")
	_check(not GameSettings.minimap_show and is_equal_approx(GameSettings.minimap_size, 1.4) and is_equal_approx(GameSettings.minimap_zoom, 0.6)
			and not GameSettings.minimap_rotate and not GameSettings.minimap_centered and is_equal_approx(GameSettings.minimap_icon_scale, 1.5)
			and GameSettings.minimap_shape == 1 and is_equal_approx(GameSettings.minimap_opacity, 0.5), "every minimap setting survives a save and a load")
	GameSettings.reset()
	_check(GameSettings.minimap_show and is_equal_approx(GameSettings.minimap_size, 1.0) and GameSettings.minimap_rotate and GameSettings.minimap_centered
			and GameSettings.minimap_shape == 0, "reset puts the minimap back to its defaults")
	GameSettings.load_file()
	# The UI is a fixed share of the screen's height (docs/decisions/2026-12-11-ui-scaling-settings.md):
	# 1080p x1.2 (keter: a bit smaller than before), 1440p and 4K grow in proportion, an ultrawide matches its 16:9 height.
	var hd: float = GameSettings.ui_scale_for(Vector2(1920, 1080), 1.0)
	var qhd: float = GameSettings.ui_scale_for(Vector2(2560, 1440), 1.0)
	var uhd: float = GameSettings.ui_scale_for(Vector2(3840, 2160), 1.0)
	_check(absf(hd - 1.2) < 0.01, "1080p is about 12%% smaller than the old x1.36 (x%.3f)" % hd)
	_check(is_equal_approx(qhd / hd, 1440.0 / 1080.0) and is_equal_approx(uhd / hd, 2.0),
			"the UI grows in proportion with the height (1440p x%.2f, 4K x%.2f)" % [qhd, uhd])
	_check(is_equal_approx(GameSettings.ui_scale_for(Vector2(3440, 1440), 1.0), qhd), "an ultrawide sizes the UI by its height")
	_check(is_equal_approx(GameSettings.ui_scale_for(Vector2(1152, 648), 2.0), 1.0), "the UI never outgrows the 1152 x 648 layout")
	_check(is_equal_approx(GameSettings.UI_SCALE_MIN, 0.5), "the size slider goes down to 50%")
	_check(is_equal_approx(GameSettings.ui_scale_for(Vector2(1920, 1080), 0.5), hd * 0.5), "50% halves the UI")
	_check(GameSettings.ui_scale_for(Vector2(1920, 1080), 0.75) < hd, "a smaller UI scale shrinks it")
	_check(GameSettings.crosshair_style == 3 and GameSettings.crosshair_color == Color(1, 0, 1) and is_equal_approx(GameSettings.crosshair_gap, 7.5) 			and not GameSettings.crosshair_dot and GameSettings.crosshair_t and GameSettings.crosshair_outline == 2 and GameSettings.crosshair_outline_color == Color(1, 1, 1), "the crosshair survives a save and a load")
	_check(GameSettings.crosshair_ring and not GameSettings.crosshair_scope_dot, "the reload ring and scope dot survive a save and a load")
	_check(is_equal_approx(GameSettings.crosshair_ring_gap, 14.0) and is_equal_approx(GameSettings.crosshair_ring_width, 5.0)
			and is_equal_approx(GameSettings.crosshair_ring_opacity, 0.6) and is_equal_approx(GameSettings.crosshair_ring_track, 0.1)
			and GameSettings.crosshair_ring_empties and not GameSettings.crosshair_ring_outline
			and GameSettings.crosshair_ring_own_color and GameSettings.crosshair_ring_color == Color(0, 0, 1), "...and so does how the ring looks")
	GameSettings.max_fps = 999
	GameSettings.render_scale = 5.0
	GameSettings.shadows = 7
	GameSettings.fov = 10.0
	GameSettings.weapon_fov = 500.0
	GameSettings.clamp_values()
	_check(is_equal_approx(GameSettings.weapon_fov, GameSettings.WEAPON_FOV_MAX), "an out-of-range weapon FOV is clamped")
	_check(GameSettings.max_fps == GameSettings.FPS_MAX and is_equal_approx(GameSettings.render_scale, 1.0) and GameSettings.shadows == 2 and is_equal_approx(GameSettings.fov, GameSettings.FOV_MIN), "out-of-range values from a hand-edited file are clamped")
	GameSettings.max_fps = 12
	GameSettings.clamp_values()
	_check(GameSettings.max_fps == GameSettings.FPS_MIN, "a cap below the lowest offered becomes the lowest (%d)" % GameSettings.max_fps)
	GameSettings.reset()


func _key(code: Key) -> InputEventKey:
	var k := InputEventKey.new()
	k.physical_keycode = code
	return k


func _has_key(action: StringName, code: Key) -> bool:
	for e: InputEvent in InputMap.action_get_events(action):
		if e is InputEventKey and (e as InputEventKey).physical_keycode == code:
			return true
	return false


func test_rebind_and_reset() -> void:
	GameSettings.reset()
	var before: Array[InputEvent] = InputMap.action_get_events(&"jump")
	GameSettings.bind_slot(&"jump", 0, _key(KEY_K))
	GameSettings.bind_slot(&"jump", 1, _key(KEY_L))
	var s: Array = GameSettings.slots(&"jump")
	_check(s.size() == 2 and (s[0] as InputEventKey).physical_keycode == KEY_K and (s[1] as InputEventKey).physical_keycode == KEY_L, "Jump holds two keys, K and L")
	_check(_has_key(&"jump", KEY_K) and _has_key(&"jump", KEY_L) and InputMap.action_get_events(&"jump").size() == 2, "both are in the input map")
	_check(GameSettings.binding_text(&"jump") == "K / L", "the binding reads as \"K / L\" (%s)" % GameSettings.binding_text(&"jump"))
	var lost: Array[StringName] = GameSettings.bind_slot(&"reload", 1, _key(KEY_K))
	_check(lost == [&"jump"] and _has_key(&"reload", KEY_K) and not _has_key(&"jump", KEY_K), "binding K to Reload takes it from Jump and names Jump (%s)" % [lost])
	_check(GameSettings.slots(&"jump")[0] == null and _has_key(&"jump", KEY_L), "Jump keeps L, its first slot now empty")
	GameSettings.bind_slot(&"jump", 0, _key(KEY_L))
	s = GameSettings.slots(&"jump")
	_check((s[0] as InputEventKey).physical_keycode == KEY_L and s[1] == null, "a key moved to the other slot of the same action leaves its old slot")
	GameSettings.clear_slot(&"jump", 0)
	_check(InputMap.action_get_events(&"jump").is_empty() and GameSettings.binding_text(&"jump") == "(none)", "clearing the last slot leaves Jump unbound")
	GameSettings.bind_slot(&"jump", 0, _key(KEY_K))
	GameSettings.bind_slot(&"jump", 1, _key(KEY_L))
	var mouse := InputEventMouseButton.new()
	mouse.button_index = MOUSE_BUTTON_XBUTTON1
	GameSettings.bind_slot(&"ability", 1, mouse)
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	GameSettings.bind_slot(&"reload", 1, wheel)
	var ability_first: InputEvent = GameSettings.slots(&"ability")[0] as InputEvent
	GameSettings.save()
	GameSettings.reset()
	_check(InputMap.action_get_events(&"jump").size() == before.size(), "reset gives Jump its project bindings back")
	GameSettings.load_file()
	GameSettings.apply_bindings()
	s = GameSettings.slots(&"jump")
	var a: Array = GameSettings.slots(&"ability")
	_check(s[0] != null and s[1] != null and (s[0] as InputEventKey).physical_keycode == KEY_K and (s[1] as InputEventKey).physical_keycode == KEY_L, "both key slots survive a save and a load")
	_check(a[1] is InputEventMouseButton and (a[1] as InputEventMouseButton).button_index == MOUSE_BUTTON_XBUTTON1, "a mouse-button binding survives a save and a load")
	var r: Array = GameSettings.slots(&"reload")
	_check(r[1] is InputEventMouseButton and (r[1] as InputEventMouseButton).button_index == MOUSE_BUTTON_WHEEL_UP and GameSettings.event_text(r[1] as InputEvent) == "Wheel up",
			"a Wheel up binding survives a save and a load")
	_check((a[0] == null) == (ability_first == null) and (a[0] == null or GameSettings.event_text(a[0] as InputEvent) == GameSettings.event_text(ability_first)), "the untouched primary slot survives too")
	_check(GameSettings.ACTIONS.has(&"interact") and GameSettings.ACTIONS.has(&"loadout") and GameSettings.ACTIONS.has(&"self_kill") and GameSettings.ACTIONS.has(&"move_forward") and GameSettings.ACTIONS.has(&"spray") and GameSettings.ACTIONS.has(&"melee") and GameSettings.ACTIONS.size() == 17, "every action can be rebound (%d)" % GameSettings.ACTIONS.size())
	var cfg := ConfigFile.new()
	cfg.set_value("bindings", "reload", "key:%d" % KEY_P)
	cfg.save(PATH)
	GameSettings.load_file()
	GameSettings.apply_bindings()
	_check(_has_key(&"reload", KEY_P) and GameSettings.slots(&"reload")[1] == null, "an old one-binding file still loads (P in the first slot)")
	GameSettings.reset()


func test_audio_buses() -> void:
	GameSettings.reset()
	GameSettings.ensure_buses()
	var sfx: int = AudioServer.get_bus_index(&"SFX")
	var music: int = AudioServer.get_bus_index(&"Music")
	_check(sfx > 0 and music > 0 and AudioServer.get_bus_send(sfx) == &"Master" and AudioServer.get_bus_send(music) == &"Master", "SFX and Music buses exist and send to Master")
	GameSettings.volume_sfx = 0.5
	GameSettings.volume_master = 0.0
	GameSettings.apply_audio()
	_check(is_equal_approx(AudioServer.get_bus_volume_db(sfx), linear_to_db(0.5)), "the effects slider sets the SFX bus volume in dB")
	_check(AudioServer.is_bus_mute(0), "master at zero mutes the Master bus")
	_check(Sfx.bus_name() == &"SFX", "the synth sounds play on the SFX bus")
	GameSettings.reset()
	GameSettings.apply_audio()
	_check(not AudioServer.is_bus_mute(0), "back to full volume unmutes Master")


## The FOV setting is horizontal degrees at 16:9 (docs/decisions/2026-12-14-fov-horizontal.md); the
## camera takes vertical ones. A file from before holds vertical degrees under "fov": it keeps its view.
func test_horizontal_fov() -> void:
	_check(absf(GameSettings.vertical_fov(90.0) - 58.72) < 0.01, "90 horizontal is 58.7 vertical (%.2f)" % GameSettings.vertical_fov(90.0))
	_check(absf(GameSettings.vertical_fov(120.0) - 88.51) < 0.01, "120 horizontal is 88.5 vertical (%.2f)" % GameSettings.vertical_fov(120.0))
	for pair: Vector2 in [Vector2(80.0, 112.0), Vector2(100.0, 129.0), Vector2(120.0, GameSettings.FOV_MAX)]:
		var cfg := ConfigFile.new()
		cfg.set_value("video", "fov", pair.x)
		cfg.save(PATH)
		GameSettings.load_file()
		_check(is_equal_approx(GameSettings.fov, pair.y), "an old file's vertical %d loads as horizontal %d (%.1f)" % [pair.x, pair.y, GameSettings.fov])
	# The Weapon FOV: values from before the 2026-12-14 hold were for a gun held much closer, so a file
	# with one takes the new default.
	for old: Array in [["weapon_fov", 100.0], ["weapon_fov", 80.0], ["weapon_fov_horizontal", 110.0], ["weapon_fov_horizontal", 125.0]]:
		GameSettings.weapon_fov = GameSettings.WEAPON_FOV_MAX
		var cfg := ConfigFile.new()
		cfg.set_value("video", old[0], old[1])
		cfg.save(PATH)
		GameSettings.load_file()
		var got: float = float(GameSettings.value(&"weapon_fov_h"))
		_check(absf(got - 70.0) < 0.01, "an old file's %s %d gives the new default (%.1f)" % [old[0], old[1], got])
	GameSettings.set_value(&"weapon_fov_h", 80.0)
	_check(absf(GameSettings.weapon_fov - GameSettings.vertical_fov(80.0)) < 0.001, "the Weapon FOV slider sets the gun's vertical degrees")
	GameSettings.fov = 100.0
	GameSettings.save()
	GameSettings.load_file()
	_check(is_equal_approx(GameSettings.fov, 100.0), "a new file's 100 stays 100, not converted again (%.1f)" % GameSettings.fov)
	_check(absf(float(GameSettings.value(&"weapon_fov_h")) - 80.0) < 0.01, "and so does its weapon FOV")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	GameSettings.load_file()
	_check(is_equal_approx(GameSettings.fov, 120.0), "no file: the default")
	GameSettings.reset()
	GameSettings.loaded = false


func test_input_reads_settings() -> void:
	GameSettings.reset()
	GameSettings.loaded = true
	GameSettings.sensitivity = 0.2
	var p := PlayerInput.new()
	add_child(p)
	p.add_look(Vector2(10.0, 0.0))
	_check(is_equal_approx(p.yaw, -deg_to_rad(2.0)), "loaded settings: sensitivity 0.2 turns 2 degrees for 10 px")
	GameSettings.invert_y = true
	p.add_look(Vector2(0.0, 10.0))
	_check(is_equal_approx(p.pitch, deg_to_rad(2.0)), "invert Y: moving the mouse down looks up")
	GameSettings.invert_y = false
	# Aimed, the turn is slowed by the gun's zoom, and the aim multiplier goes on top, both blended in
	# with ads_t (docs/decisions/2026-12-13-aiming-view-model-standards.md).
	var gun := PlayerWeapon.new()
	p.weapon = gun
	for id: String in ["ar", "shotgun", "gl", "sniper"]:
		gun.weapon_id = id
		var zoom: float = gun.stats().zoom
		for mult: float in [1.0, 0.5]:
			GameSettings.ads_sensitivity = mult
			for share: float in [0.0, 0.5, 1.0]:
				gun.ads_t = share
				p.pitch = 0.0
				p.add_look(Vector2(0.0, 10.0))
				var want: float = -2.0 * lerpf(1.0, mult, share) / lerpf(1.0, zoom, share)
				_check(absf(rad_to_deg(p.pitch) - want) < 0.001, "%s (zoom %.2f), aim sensitivity x%.1f, aimed %.1f: 10 px turn %.3f degrees (%.3f)" % [id, zoom, mult, share, want, rad_to_deg(p.pitch)])
	gun.ads_t = 0.0
	p._ads_now = true
	p.pitch = 0.0
	p.add_look(Vector2(0.0, 10.0))
	_check(is_equal_approx(p.pitch, -deg_to_rad(2.0)), "aim held but blocked (the sniper cycling, the bat): the hip speed")
	p._ads_now = false
	p.weapon = null
	gun.free()
	GameSettings.toggle_crouch = true
	GameSettings.manual_wallrun = true
	p.sync_settings()
	_check(p.toggle_crouch and p.manual_wallrun and is_equal_approx(p.mouse_sensitivity, 0.2), "PlayerInput takes toggle crouch, manual wall runs and sensitivity from the settings")
	p.free()
	GameSettings.reset()
	GameSettings.loaded = false


func test_menu_blocks_input() -> void:
	var p := PlayerInput.new()
	add_child(p)
	PlayerInput.menu_open = true
	Input.action_press(&"jump")
	Input.action_press(&"move_forward")
	p._process(0.0)
	p.gather()
	_check(not p.jump_pressed and not p.jump_held and p.move == Vector2.ZERO, "with a menu open the player takes no input (stands still)")
	PlayerInput.menu_open = false
	p._process(0.0)
	p.gather()
	_check(p.jump_pressed and p.move != Vector2.ZERO, "menu closed: input works again")
	Input.action_release(&"jump")
	Input.action_release(&"move_forward")
	p.free()


func test_pause_menu() -> void:
	var m := PAUSE_SCENE.instantiate() as PauseMenu
	add_child(m)
	await get_tree().process_frame
	var got: Array[String] = []
	m.resume_pressed.connect(func() -> void: got.append("resume"))
	m.settings_pressed.connect(func() -> void: got.append("settings"))
	m.leave_confirmed.connect(func() -> void: got.append("leave"))
	m.quit_confirmed.connect(func() -> void: got.append("quit"))
	m.is_host = false
	(m.get_node(^"%Resume") as Button).pressed.emit()
	(m.get_node(^"%Settings") as Button).pressed.emit()
	(m.get_node(^"%Leave") as Button).pressed.emit()
	_check(got == ["resume", "settings", "leave"], "client: Resume, Settings and Leave act at once (%s)" % [got])
	got.clear()
	m.is_host = true
	(m.get_node(^"%Leave") as Button).pressed.emit()
	var confirm := m.get_node(^"%Confirm") as ConfirmationDialog
	_check(got.is_empty() and confirm.visible and confirm.dialog_text.contains("everyone"), "host: Leave asks first, saying it ends the match for everyone")
	confirm.confirmed.emit()
	_check(got == ["leave"], "host: confirming leaves (%s)" % [got])
	got.clear()
	(m.get_node(^"%Quit") as Button).pressed.emit()
	confirm.confirmed.emit()
	_check(got == ["quit"], "host: Quit asks first too, then quits (%s)" % [got])
	m.free()


func test_settings_screen() -> void:
	GameSettings.reset()
	var s := SETTINGS_SCENE.instantiate() as SettingsScreen
	add_child(s)
	await get_tree().process_frame
	var tabs := s.get_node(^"%Tabs") as TabContainer
	var names: Array[String] = []
	for i: int in tabs.get_tab_count():
		names.append(tabs.get_tab_title(i))
	_check(names == ["General", "Controls", "Crosshair", "Interface", "Video", "Audio"], "six tabs (%s)" % [names])
	var subs: Dictionary = {}
	for top: String in ["Controls", "Interface", "Video"]:
		var st := tabs.get_node(NodePath(top)) as TabContainer
		var titles: Array[String] = []
		for i: int in (st.get_tab_count() if st != null else 0):
			titles.append(st.get_tab_title(i))
		subs[top] = titles
	_check(subs == {"Controls": ["Mouse", "Key bindings"], "Interface": ["HUD", "Minimap", "Sizes"], "Video": ["Display", "Graphics"]},
			"Controls, HUD and Video have sub-tabs (%s)" % [subs])
	for k: StringName in [&"ui_scale", &"size_main_menu", &"size_lobby", &"size_settings", &"size_loadout", &"size_scoreboard", &"size_hud"]:
		var sl := s.control(k) as Range
		_check(sl != null and (s.get_node(^"%Tabs/Interface/Sizes") as Node).is_ancestor_of(sl), "Interface > Sizes has %s" % k)
	_check(is_equal_approx((s.control(&"size_lobby") as Range).max_value, 1.5) and is_equal_approx((s.control(&"size_lobby") as Range).min_value, 0.5),
			"each screen goes from 50 to 150%")
	await _reset_tab(s)
	_check(s.control(&"show_speedometer") is CheckBox, "Interface > HUD has the speedometer toggle")
	_check(s.control(&"damage_number_size") is Range, "Interface > HUD has the damage number size slider")
	_check(s.control(&"name_tag_size") is Range, "Interface > HUD has the name tag size slider")
	_check(s.control(&"censor_blood") is CheckBox, "General has the censor blood toggle")
	_check(s.control(&"show_debug_stats") is CheckBox, "General has the debug stats toggle")
	for k: StringName in [&"minimap_show", &"minimap_size", &"minimap_zoom", &"minimap_rotate", &"minimap_centered",
			&"minimap_icon_scale", &"minimap_shape", &"minimap_opacity"]:
		_check(s.control(k) != null, "Interface > Minimap has the minimap's %s" % k)
	await _minimap_preview(s, tabs)
	var sens := s.control(&"sensitivity") as Range
	sens.value = 0.3
	_check(is_equal_approx(GameSettings.sensitivity, 0.3), "moving the sensitivity slider changes the setting at once")
	var sens_box: SpinBox = s.number_box(&"sensitivity")
	_check(sens_box != null and is_equal_approx(sens_box.value, 0.3), "the sensitivity box follows the slider (%s)" % (sens_box.value if sens_box != null else "none"))
	sens_box.value = 0.137
	_check(is_equal_approx(GameSettings.sensitivity, 0.137) and is_equal_approx(sens.value, 0.137), "typing 0.137 sets the sensitivity exactly and moves the slider (%.4f, %.4f)" % [GameSettings.sensitivity, sens.value])
	sens_box.get_line_edit().text = "5"
	sens_box.apply()
	_check(is_equal_approx(GameSettings.sensitivity, GameSettings.SENS_MAX) and is_equal_approx(sens.value, GameSettings.SENS_MAX), "typing past the range is clamped to its end (%.3f)" % GameSettings.sensitivity)
	var every_slider: bool = true
	for setting: StringName in [&"sensitivity", &"ads_sensitivity", &"fov", &"weapon_fov_h", &"camera_motion", &"max_fps", &"render_scale", &"volume_master", &"volume_sfx", &"volume_music"]:
		every_slider = every_slider and s.control(setting) is HSlider and s.number_box(setting) != null
	_check(every_slider, "every slider setting, the frame-rate cap included, has a number box")
	var vol_box: SpinBox = s.number_box(&"volume_sfx")
	vol_box.value = 40.0
	_check(is_equal_approx(GameSettings.volume_sfx, 0.4) and is_equal_approx((s.control(&"volume_sfx") as Range).value, 0.4), "a volume box is in percent (40 -> 0.4)")
	var fps := s.control(&"max_fps") as Range
	var fps_box: SpinBox = s.number_box(&"max_fps")
	fps_box.value = 144.0
	_check(GameSettings.max_fps == 144 and is_equal_approx(fps.value, 144.0) and Engine.max_fps == 144, "typing 144 caps the frame rate at 144 at once")
	fps.value = 10.0
	_check(GameSettings.max_fps == GameSettings.FPS_MIN and is_equal_approx(fps.value, GameSettings.FPS_MIN) and is_equal_approx(fps_box.value, GameSettings.FPS_MIN), "a cap under %d snaps up to it on both" % GameSettings.FPS_MIN)
	fps.value = 0.0
	_check(GameSettings.max_fps == 0 and Engine.max_fps == 0 and is_equal_approx(fps_box.value, 0.0), "0 is no cap")
	var shadows := s.control(&"shadows") as OptionButton
	shadows.select(0)
	shadows.item_selected.emit(0)
	_check(GameSettings.shadows == 0, "picking Low shadows changes the setting")
	# Crosshair tab: every widget changes its setting and the preview follows
	var rev: int = GameSettings.revision
	(s.control(&"crosshair_gap") as Range).value = 12.0
	(s.control(&"crosshair_thickness") as Range).value = 4.0
	var style := s.control(&"crosshair_style") as OptionButton
	style.select(2)
	style.item_selected.emit(2)
	(s.control(&"crosshair_r") as Range).value = 255.0
	(s.control(&"crosshair_t") as CheckBox).button_pressed = true
	(s.control(&"crosshair_ring") as CheckBox).button_pressed = true
	(s.control(&"crosshair_scope_dot") as CheckBox).button_pressed = false
	_check(GameSettings.crosshair_ring and not GameSettings.crosshair_scope_dot, "the Crosshair tab has the reload ring and the scope dot")
	(s.control(&"crosshair_ring_gap") as Range).value = 20.0
	(s.control(&"crosshair_ring_width") as Range).value = 6.0
	var before: float = s.preview_ring.radius()
	(s.control(&"crosshair_ring_gap") as Range).value = 10.0
	_check(is_equal_approx(GameSettings.crosshair_ring_width, 6.0) and is_equal_approx(before - s.preview_ring.radius(), 10.0), "the ring's size follows its sliders, in the preview too")
	_check(s.preview_ring.color() == Color(s.preview.color, 1.0), "the ring has the crosshair's color...")
	(s.control(&"crosshair_ring_color") as ColorPickerButton).color_changed.emit(Color(0, 0, 1))
	_check(GameSettings.crosshair_ring_own_color and s.preview_ring.color() == Color(0, 0, 1), "...until you pick one for it")
	var outline := s.control(&"crosshair_outline") as OptionButton
	outline.select(2)
	outline.item_selected.emit(2)
	_check(GameSettings.revision > rev and is_equal_approx(GameSettings.crosshair_gap, 12.0) and is_equal_approx(GameSettings.crosshair_thickness, 4.0) 			and GameSettings.crosshair_style == 2 and GameSettings.crosshair_color == Color(1, 1, 0) and GameSettings.crosshair_t and GameSettings.crosshair_outline == 2,
			"crosshair widgets change the settings at once")
	await get_tree().process_frame
	_check(s.preview != null and s.preview.style == Crosshair.Style.DYNAMIC_CIRCLE and is_equal_approx(s.preview.gap, 12.0 + 5.0) and s.preview.color.r == 1.0 			and s.preview.outline_mode == Crosshair.Outline.HALF,
			"the preview follows the crosshair settings (gap %.1f)" % (s.preview.gap if s.preview else -1.0))
	# Share code: copy it, change things, import it back.
	var code: String = GameSettings.crosshair_code()
	_check(s.code_field.text == code, "the share code on screen follows the settings")
	GameSettings.reset_crosshair()
	_check(s.import_crosshair_code(code) and GameSettings.crosshair_style == 2 and is_equal_approx(GameSettings.crosshair_gap, 12.0) 			and GameSettings.crosshair_color == Color(1, 1, 0) and GameSettings.crosshair_t and GameSettings.crosshair_outline == 2 			and is_equal_approx((s.control(&"crosshair_gap") as Range).value, 12.0) and (s.control(&"crosshair_style") as OptionButton).selected == 2,
			"importing a share code brings the crosshair back, on screen too")
	_check(not s.import_crosshair_code("CSGO-abcde-12345") and GameSettings.crosshair_style == 2, "a bad code changes nothing")
	(s.get_node(^"%Tabs") as TabContainer).get_node(^"Crosshair").find_children("*", "Button", true, false) 			.filter(func(b: Node) -> bool: return (b as Button).text == "Reset crosshair")[0].pressed.emit()
	_check(GameSettings.crosshair_style == 0 and is_equal_approx(GameSettings.crosshair_gap, 4.0) and GameSettings.crosshair_color == Color(0, 1, 0) 			and not GameSettings.crosshair_t and is_equal_approx((s.control(&"crosshair_gap") as Range).value, 4.0) 			and is_equal_approx((s.control(&"crosshair_r") as Range).value, 0.0), "Reset crosshair puts the defaults back on screen too")
	_check(not GameSettings.crosshair_ring_own_color and not (s.control(&"crosshair_ring_own_color") as CheckBox).button_pressed and is_equal_approx((s.control(&"crosshair_ring_gap") as Range).value, 8.0), "...the ring's too")
	_check(s.binding_button(&"jump") != null and s.binding_button(&"interact", 1) != null, "every action has two binding buttons")
	s.bind(&"reload", 0, _key(KEY_SPACE))
	_check(_has_key(&"reload", KEY_SPACE) and not _has_key(&"jump", KEY_SPACE), "binding Space to Reload on the screen takes it from Jump")
	_check(s.bind_note().text.contains("Jump") and s.bind_note().text.contains("Reload"), "the clash is named on screen (%s)" % s.bind_note().text)
	_check(s.binding_button(&"reload", 0).text == "Space", "the slot shows Space (%s)" % s.binding_button(&"reload", 0).text)
	var rc := InputEventMouseButton.new()
	rc.button_index = MOUSE_BUTTON_RIGHT
	rc.pressed = true
	s.binding_button(&"reload", 0).gui_input.emit(rc)
	_check(not _has_key(&"reload", KEY_SPACE) and s.binding_button(&"reload", 0).text == "—", "right-clicking a slot clears it")
	var del := _key(KEY_DELETE)
	del.keycode = KEY_DELETE
	del.pressed = true
	s.binding_button(&"jump", 0).gui_input.emit(del)
	_check(GameSettings.slots(&"jump")[0] == null, "Delete on a slot clears it")
	s.open_tab("Controls", "Key bindings")
	await get_tree().process_frame
	var slot: Button = s.binding_button(&"jump", 1)
	slot.pressed.emit()
	var page: ScrollContainer = null
	var up: Node = slot.get_parent()
	while up != null and page == null:
		page = up as ScrollContainer
		up = up.get_parent()
	var top: int = page.scroll_vertical if page != null else 0
	for pressed: bool in [true, false]:
		var w := InputEventMouseButton.new()
		w.button_index = MOUSE_BUTTON_WHEEL_DOWN
		w.pressed = pressed
		w.factor = 1.0
		w.position = slot.get_global_rect().get_center()
		w.global_position = w.position
		get_viewport().push_input(w, true)
	await get_tree().process_frame
	var wheel_slot: Variant = GameSettings.slots(&"jump")[1]
	_check(wheel_slot is InputEventMouseButton and (wheel_slot as InputEventMouseButton).button_index == MOUSE_BUTTON_WHEEL_DOWN and slot.text == "Wheel down",
			"scrolling while a slot waits binds Wheel down to it (%s)" % slot.text)
	_check(page == null or page.scroll_vertical == top, "that scroll binds, it does not scroll the page (%d -> %d)" % [top, page.scroll_vertical if page != null else 0])
	var back: Array[bool] = []
	s.back_pressed.connect(func() -> void: back.append(true))
	(s.get_node(^"%Back") as Button).pressed.emit()
	_check(back == [true] and FileAccess.file_exists(PATH), "Back closes the screen and the settings are saved")
	s.open_tab("Interface", "Minimap")
	await get_tree().process_frame
	s.free()
	_check(not Minimap.previewing, "closing settings ends the preview")
	GameSettings.reset()


## Reset tab to defaults: only the open tab's settings go back (HUD here, with its minimap), after a
## confirmation; another tab's change stays.
func _reset_tab(s: SettingsScreen) -> void:
	GameSettings.set_value(&"ui_scale", 0.6)
	GameSettings.set_value(&"minimap_shape", 1)
	GameSettings.set_value(&"sensitivity", 0.3)
	s.open_tab("Interface", "Minimap")
	await get_tree().process_frame
	var reset := s.find_child("ResetTab", true, false) as Button
	_check(reset != null and reset.text == "Reset tab to defaults", "a Reset tab to defaults button")
	if reset == null:
		return
	reset.pressed.emit()
	var confirm: ConfirmationDialog = null
	for c: Node in s.get_children():
		if c is ConfirmationDialog:
			confirm = c
	_check(confirm != null and confirm.visible and "Interface" in confirm.dialog_text, "it asks first, naming the tab")
	confirm.confirmed.emit()
	confirm.hide()
	_check(is_equal_approx(GameSettings.ui_scale, 1.0) and GameSettings.minimap_shape == 0,
			"the Interface tab's settings are back to their defaults")
	_check((s.control(&"minimap_shape") as OptionButton).selected == 0 and is_equal_approx((s.control(&"ui_scale") as Range).value, 1.0),
			"...and their widgets show it")
	_check(is_equal_approx(GameSettings.sensitivity, 0.3), "another tab's setting is left alone")
	GameSettings.set_value(&"sensitivity", 0.1)
	(s.control(&"sensitivity") as Range).set_value_no_signal(0.1)
	s.open_tab("General")


## The minimap preview is the real minimap, where the HUD's sits (its own layer over the menu),
## only while Interface > Minimap is open; the HUD's own hides meanwhile.
func _minimap_preview(s: SettingsScreen, tabs: TabContainer) -> void:
	var mm: Minimap = s.minimap_preview
	_check(mm != null, "Interface > Minimap shows a minimap preview")
	if mm == null:
		return
	_check(mm.preview and mm.get_parent() is CanvasLayer, "the preview sits on a layer of its own, not in the tab")
	_check(not tabs.is_ancestor_of(mm), "the preview is not inside the settings panel")
	_check(mm.position.is_equal_approx(Vector2(Minimap.MARGIN, Minimap.MARGIN)), "the preview is where the minimap is (%s)" % mm.position)
	var layer := mm.get_parent() as CanvasLayer
	s.open_tab("General")
	await get_tree().process_frame
	_check(not layer.visible and not Minimap.previewing, "hidden on the other tabs")
	s.open_tab("Interface", "HUD")
	await get_tree().process_frame
	_check(not layer.visible, "hidden on Interface > HUD")
	s.open_tab("Interface", "Minimap")
	await get_tree().process_frame
	_check(layer.visible and Minimap.previewing, "shown on Interface > Minimap")
	_check(mm.view_center().is_equal_approx(Minimap.PREVIEW_ME), "centered on the made-up you (%s)" % mm.view_center())
	s.open_tab("General")
	await get_tree().process_frame


## The mouse wheel over a slider, its number box or a choice scrolls the page; it never changes them.
func test_wheel_scrolls_not_sliders() -> void:
	GameSettings.reset()
	get_tree().root.size = Vector2i(1280, 720)
	var s := SETTINGS_SCENE.instantiate() as SettingsScreen
	add_child(s)
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for i: int in 3:
		await get_tree().process_frame
	var targets: Array[Control] = [s.control(&"sensitivity"), s.number_box(&"sensitivity"), s.control(&"render_scale") if s.control(&"render_scale") is OptionButton else null]
	for ob: Control in s.find_children("*", "OptionButton", true, false):
		if ob.is_visible_in_tree():
			targets[2] = ob
			break
	var scroll := s.control(&"sensitivity").get_parent()
	while scroll != null and not scroll is ScrollContainer:
		scroll = scroll.get_parent()
	var cases: Array[Array] = []
	for t: Control in targets:
		if t != null:
			cases.append([t, false])
			cases.append([t, true])  # after clicking into it (focused)
	for c: Array in cases:
		var t: Control = c[0]
		if c[1]:
			(t.get_line_edit() if t is SpinBox else t).grab_focus()
		var before: Variant = (t as Range).value if t is Range else ((t as SpinBox).value if t is SpinBox else (t as OptionButton).selected)
		for b: MouseButton in [MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var e := InputEventMouseButton.new()
			e.button_index = b
			e.pressed = true
			e.factor = 1.0
			e.position = t.get_global_rect().get_center()
			e.global_position = e.position
			get_viewport().push_input(e, true)  # viewport coordinates (the window is content-scaled)
			await get_tree().process_frame
		var after: Variant = (t as Range).value if t is Range else ((t as SpinBox).value if t is SpinBox else (t as OptionButton).selected)
		_check(before == after, "the wheel over %s%s leaves it alone (%s -> %s)" % [t.get_class(), " (focused)" if c[1] else "", before, after])
		get_viewport().gui_release_focus()
	s.open_tab("Crosshair")  # a page long enough to scroll at 720p
	await get_tree().process_frame
	var ui_slider: Control = s.control(&"crosshair_length")
	var page: ScrollContainer = null
	var up: Node = ui_slider.get_parent()
	while up != null and page == null:
		page = up as ScrollContainer
		up = up.get_parent()
	var top: int = page.scroll_vertical
	for i: int in 3:
		var w := InputEventMouseButton.new()
		w.button_index = MOUSE_BUTTON_WHEEL_DOWN
		w.pressed = true
		w.factor = 1.0
		w.position = ui_slider.get_global_rect().get_center()
		get_viewport().push_input(w, true)
		await get_tree().process_frame
	_check(page.scroll_vertical > top, "the wheel over a slider scrolls the page (%d -> %d)" % [top, page.scroll_vertical])
	s.free()
	GameSettings.load_file()


## Debug stats follow their setting (off by default); F3 flips the same setting.
## Ultrawide: menus stay in a centered 16:9 area, their backdrop still fills the screen.
func test_menu_frame() -> void:
	_check(is_zero_approx(MenuFrame.pad_for(Vector2(1920, 1080))) and is_zero_approx(MenuFrame.pad_for(Vector2(1280, 1024))),
			"16:9 and narrower screens are not framed")
	_check(is_equal_approx(MenuFrame.pad_for(Vector2(2560, 720)), 640.0), "a 32:9 screen keeps its middle 16:9")
	_check(is_equal_approx(MenuFrame.scale_for(Vector2(1600, 900), 0.5), 0.5), "a screen's size setting is its scale")
	_check(absf(MenuFrame.scale_for(Vector2(1600, 900), 1.5) - 1600.0 / 1152.0) < 0.001,
			"a screen stops growing once its layout would not fit (x%.3f)" % MenuFrame.scale_for(Vector2(1600, 900), 1.5))
	for k: StringName in GameSettings.SCREEN_SIZES:
		_check(GameSettings.DEFAULTS.has(k) and is_equal_approx(float(GameSettings.value(k)), 1.0), "%s starts at 100%%" % k)
	var old: Vector2i = get_tree().root.size
	get_tree().root.size = Vector2i(3440, 1440)
	for i: int in 2:
		await get_tree().process_frame
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	add_child(room)
	await get_tree().process_frame
	var vp: Vector2 = room.get_viewport_rect().size
	var r: Rect2 = room.get_global_rect()
	_check(absf(r.size.x / r.size.y - 16.0 / 9.0) < 0.01 and absf(r.get_center().x - vp.x * 0.5) < 1.0,
			"the lobby sits in a centered 16:9 area on an ultrawide (%s in %s)" % [r, vp])
	var back: Rect2 = (room.get_node(^"Backdrop") as Control).get_global_rect()
	_check(absf(back.position.x) < 1.0 and absf(back.size.x - vp.x) < 1.0, "its backdrop fills the whole screen (%s)" % back)
	# Interface > Sizes: the lobby's own size shrinks it, and it still covers the screen.
	GameSettings.set_value(&"size_lobby", 0.8)
	await get_tree().process_frame
	r = room.get_global_rect()
	_check(is_equal_approx(room.scale.x, 0.8) and absf(r.size.y - vp.y) < 1.0 and absf(r.get_center().x - vp.x * 0.5) < 1.0,
			"the lobby's size setting scales it and it still fills the height, centered (%s, x%.2f)" % [r, room.scale.x])
	GameSettings.set_value(&"size_lobby", 1.0)
	room.free()
	get_tree().root.size = old
	await get_tree().process_frame


func test_debug_stats_toggle() -> void:
	GameSettings.reset()
	_check(not GameSettings.show_debug_stats, "reset turns debug stats off")
	var stats: CanvasLayer = (load("res://ui/debug_stats.gd") as GDScript).new()
	add_child(stats)
	await get_tree().process_frame
	_check(not stats.visible, "debug stats are hidden while the setting is off")
	GameSettings.show_debug_stats = true
	await get_tree().process_frame
	_check(stats.visible, "turning the setting on shows them")
	var k := InputEventKey.new()
	k.keycode = KEY_F3
	k.pressed = true
	get_viewport().push_input(k)
	await get_tree().process_frame
	_check(not GameSettings.show_debug_stats and not stats.visible, "F3 turns the setting off (and hides them)")
	stats.free()
	GameSettings.load_file()

