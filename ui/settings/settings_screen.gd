class_name SettingsScreen
extends Control
## The settings: Controls, Video, Audio and Key bindings tabs, opened from the main menu and the
## pause menu. Every change applies at once (GameSettings); Back saves and closes. The tab rows are
## built here from the settings, so adding one is one line in _build.

signal back_pressed

const ROW_LABEL_WIDTH: float = 220.0
const CONTROL_WIDTH: float = 260.0

var _controls: Dictionary = {}  ## setting name -> its widget
var _binds: Dictionary = {}  ## action -> its button
var _waiting: StringName = &""  ## the action waiting for a key or mouse button

@onready var _tabs: TabContainer = %Tabs
@onready var _back: Button = %Back


func _ready() -> void:
	_build()
	_back.pressed.connect(_on_back)
	_back.grab_focus.call_deferred()


## The widget for a setting (a Range, CheckBox or OptionButton), for checks.
func control(setting: StringName) -> Control:
	return _controls.get(setting) as Control


func binding_button(action: StringName) -> Button:
	return _binds.get(action) as Button


func _build() -> void:
	var c: VBoxContainer = _tab("Controls")
	_slider(c, &"sensitivity", "Mouse sensitivity", GameSettings.SENS_MIN, GameSettings.SENS_MAX, 0.01, "%.2f")
	_slider(c, &"ads_sensitivity", "Aim sensitivity", GameSettings.ADS_MIN, GameSettings.ADS_MAX, 0.05, "x%.2f")
	_check(c, &"invert_y", "Invert Y")
	_check(c, &"toggle_crouch", "Toggle crouch")
	_check(c, &"mouse_strafe", "Mouse-only air strafe")
	var v: VBoxContainer = _tab("Video")
	_slider(v, &"fov", "Field of view", GameSettings.FOV_MIN, GameSettings.FOV_MAX, 1.0, "%d")
	_check(v, &"fullscreen", "Fullscreen")
	_check(v, &"vsync", "Vsync")
	var caps: PackedStringArray = PackedStringArray()
	for cap: int in GameSettings.FPS_CAPS:
		caps.append("No cap" if cap == 0 else str(cap))
	_choice(v, &"max_fps", "Frame-rate cap", caps, GameSettings.FPS_CAPS.find(GameSettings.max_fps),
			func(i: int) -> void: GameSettings.max_fps = GameSettings.FPS_CAPS[i])
	_slider(v, &"render_scale", "Render scale", GameSettings.SCALE_MIN, 1.0, 0.05, "%.0f%%", 100.0)
	_choice(v, &"shadows", "Shadow quality", PackedStringArray(["Low", "Medium", "High"]), GameSettings.shadows,
			func(i: int) -> void: GameSettings.shadows = i)
	var a: VBoxContainer = _tab("Audio")
	_slider(a, &"volume_master", "Master volume", 0.0, 1.0, 0.01, "%.0f%%", 100.0)
	_slider(a, &"volume_sfx", "Effects volume", 0.0, 1.0, 0.01, "%.0f%%", 100.0)
	_slider(a, &"volume_music", "Music volume", 0.0, 1.0, 0.01, "%.0f%%", 100.0)
	var k: VBoxContainer = _tab("Key bindings")
	for action: StringName in GameSettings.ACTIONS:
		var b := Button.new()
		b.custom_minimum_size.x = CONTROL_WIDTH
		b.pressed.connect(_listen.bind(action))
		_row(k, str(GameSettings.ACTION_LABELS[action]), b)
		_binds[action] = b
	var reset := Button.new()
	reset.text = "Reset bindings"
	reset.pressed.connect(func() -> void:
		_waiting = &""
		GameSettings.reset_bindings()
		_refresh_binds())
	k.add_child(reset)
	_refresh_binds()


func _tab(title: String) -> VBoxContainer:
	var scroll := ScrollContainer.new()
	scroll.name = title
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_tabs.add_child(scroll)
	var box := VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(box)
	return box


func _row(box: VBoxContainer, text: String, widget: Control) -> void:
	var row := HBoxContainer.new()
	var label := Label.new()
	label.text = text
	label.custom_minimum_size.x = ROW_LABEL_WIDTH
	row.add_child(label)
	row.add_child(widget)
	box.add_child(row)


## A slider for a float setting, with its value shown beside it (times `show_scale`).
func _slider(box: VBoxContainer, setting: StringName, text: String, lo: float, hi: float, step: float, fmt: String, show_scale: float = 1.0) -> void:
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.custom_minimum_size.x = CONTROL_WIDTH
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	s.value = float(GameSettings.value(setting))
	var shown := Label.new()
	shown.custom_minimum_size.x = 60.0
	var display: Callable = func(x: float) -> void: shown.text = fmt % (x * show_scale)
	display.call(s.value)
	s.value_changed.connect(func(x: float) -> void:
		GameSettings.set_value(setting, x)
		display.call(x)
		_apply(setting))
	var row := HBoxContainer.new()
	row.add_child(s)
	row.add_child(shown)
	_row(box, text, row)
	_controls[setting] = s


func _check(box: VBoxContainer, setting: StringName, text: String) -> void:
	var cb := CheckBox.new()
	cb.button_pressed = bool(GameSettings.value(setting))
	cb.toggled.connect(func(on: bool) -> void:
		GameSettings.set_value(setting, on)
		_apply(setting))
	_row(box, text, cb)
	_controls[setting] = cb


func _choice(box: VBoxContainer, setting: StringName, text: String, items: PackedStringArray, selected: int, pick: Callable) -> void:
	var ob := OptionButton.new()
	ob.custom_minimum_size.x = CONTROL_WIDTH
	for item: String in items:
		ob.add_item(item)
	ob.select(maxi(selected, 0))
	ob.item_selected.connect(func(i: int) -> void:
		pick.call(i)
		_apply(setting))
	_row(box, text, ob)
	_controls[setting] = ob


## Applies the group a setting belongs to (controls are read live, so they need nothing).
func _apply(setting: StringName) -> void:
	if String(setting).begins_with("volume_"):
		GameSettings.apply_audio()
	elif setting in [&"fullscreen", &"vsync", &"max_fps", &"render_scale", &"shadows"]:
		GameSettings.apply_video()


func _listen(action: StringName) -> void:
	_waiting = action
	_refresh_binds()


## While an action waits: the next key or mouse button press binds it; Esc cancels.
func _input(event: InputEvent) -> void:
	if _waiting == &"" or not event.is_pressed() or event.is_echo():
		return
	var k := event as InputEventKey
	var m := event as InputEventMouseButton
	if k == null and m == null:
		return
	get_viewport().set_input_as_handled()
	if k != null and k.keycode == KEY_ESCAPE:
		_waiting = &""
		_refresh_binds()
		return
	var ev: InputEvent
	if k != null:
		var nk := InputEventKey.new()
		nk.physical_keycode = k.physical_keycode if k.physical_keycode != KEY_NONE else k.keycode
		ev = nk
	else:
		var nm := InputEventMouseButton.new()
		nm.button_index = m.button_index
		ev = nm
	GameSettings.rebind(_waiting, ev)
	_waiting = &""
	_refresh_binds()


func _refresh_binds() -> void:
	for action: StringName in _binds:
		(_binds[action] as Button).text = "Press a key or button (Esc: cancel)" if action == _waiting else GameSettings.binding_text(action)


func _on_back() -> void:
	_waiting = &""
	GameSettings.save()
	back_pressed.emit()


## Esc while nothing waits for a binding: same as Back.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"ui_cancel") and _waiting == &"":
		get_viewport().set_input_as_handled()
		_on_back()
