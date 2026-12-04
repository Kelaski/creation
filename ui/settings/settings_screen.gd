class_name SettingsScreen
extends Control
## The settings: Controls, Video, Audio and Key bindings tabs, opened from the main menu and the
## pause menu. Every change applies at once (GameSettings); Back saves and closes. The tab rows are
## built here from the settings, so adding one is one line in _build.

signal back_pressed

const ROW_LABEL_WIDTH: float = 220.0
const CONTROL_WIDTH: float = 260.0
const NUMBER_WIDTH: float = 110.0  ## the number box beside a slider

var _controls: Dictionary = {}  ## setting name -> its widget
var _boxes: Dictionary = {}  ## setting name -> the number box beside its slider
var _binds: Dictionary = {}  ## action -> its button
var _waiting: StringName = &""  ## the action waiting for a key or mouse button
var _spray_preview: TextureRect
var _spray_note: Label
var _spray_dialog: FileDialog

@onready var _tabs: TabContainer = %Tabs
@onready var _back: Button = %Back


func _ready() -> void:
	_build()
	_back.pressed.connect(_on_back)
	_back.grab_focus.call_deferred()


## The widget for a setting (a Range, CheckBox or OptionButton), for checks.
func control(setting: StringName) -> Control:
	return _controls.get(setting) as Control


## The number box beside a slider setting (null for other settings), for checks.
func number_box(setting: StringName) -> SpinBox:
	return _boxes.get(setting) as SpinBox


## The spray preview and its note, for checks.
func spray_preview() -> TextureRect:
	return _spray_preview


func spray_note() -> Label:
	return _spray_note


func binding_button(action: StringName) -> Button:
	return _binds.get(action) as Button


func _build() -> void:
	var c: VBoxContainer = _tab("Controls")
	_slider(c, &"sensitivity", "Mouse sensitivity", GameSettings.SENS_MIN, GameSettings.SENS_MAX, 0.001)
	_slider(c, &"ads_sensitivity", "Aim sensitivity", GameSettings.ADS_MIN, GameSettings.ADS_MAX, 0.01, "", 1.0, "x")
	_check(c, &"invert_y", "Invert Y")
	_check(c, &"toggle_crouch", "Toggle crouch")
	_check(c, &"mouse_strafe", "Mouse-only air strafe")
	var v: VBoxContainer = _tab("Video")
	_slider(v, &"fov", "Field of view", GameSettings.FOV_MIN, GameSettings.FOV_MAX, 1.0)
	_slider(v, &"weapon_fov", "Weapon FOV", GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_MAX, 1.0)
	_check(v, &"fullscreen", "Fullscreen")
	_check(v, &"vsync", "Vsync")
	_slider(v, &"max_fps", "Frame-rate cap (0: none)", 0.0, GameSettings.FPS_MAX, 1.0, " fps")
	_slider(v, &"render_scale", "Render scale", GameSettings.SCALE_MIN, 1.0, 0.01, "%", 100.0)
	_choice(v, &"shadows", "Shadow quality", PackedStringArray(["Low", "Medium", "High"]), GameSettings.shadows,
			func(i: int) -> void: GameSettings.shadows = i)
	_check(v, &"show_sprays", "Show other players' sprays")
	_spray_row(v)
	var a: VBoxContainer = _tab("Audio")
	_slider(a, &"volume_master", "Master volume", 0.0, 1.0, 0.01, "%", 100.0)
	_slider(a, &"volume_sfx", "Effects volume", 0.0, 1.0, 0.01, "%", 100.0)
	_slider(a, &"volume_music", "Music volume", 0.0, 1.0, 0.01, "%", 100.0)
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


## A slider for a number setting, with a number box beside it to type an exact value. Both show the
## setting times `show_scale` (100 for a percentage); the box clamps to the slider's range, and
## each follows the other. What the setting keeps (GameSettings may round or clamp it further) is
## put back into both.
func _slider(box: VBoxContainer, setting: StringName, text: String, lo: float, hi: float, step: float,
		suffix: String = "", show_scale: float = 1.0, prefix: String = "") -> void:
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.custom_minimum_size.x = CONTROL_WIDTH
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var n := SpinBox.new()
	n.min_value = lo * show_scale
	n.max_value = hi * show_scale
	n.step = step * show_scale
	n.prefix = prefix
	n.suffix = suffix
	n.select_all_on_focus = true
	n.custom_minimum_size.x = NUMBER_WIDTH
	var refresh: Callable = func() -> void:
		var x: float = float(GameSettings.value(setting))
		s.set_value_no_signal(x)
		n.set_value_no_signal(x * show_scale)
	refresh.call()
	var take: Callable = func(x: float) -> void:
		GameSettings.set_value(setting, x)
		refresh.call()
		_apply(setting)
	s.value_changed.connect(take)
	n.value_changed.connect(func(shown: float) -> void: take.call(shown / show_scale))
	var row := HBoxContainer.new()
	row.add_child(s)
	row.add_child(n)
	_row(box, text, row)
	_controls[setting] = s
	_boxes[setting] = n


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


## Your spray: a button to pick an image file, a preview, and a note.
func _spray_row(box: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	var pick := Button.new()
	pick.text = "Choose image…"
	pick.pressed.connect(_open_spray_dialog)
	row.add_child(pick)
	_spray_preview = TextureRect.new()
	_spray_preview.custom_minimum_size = Vector2(64, 64)
	_spray_preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_spray_preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	row.add_child(_spray_preview)
	_spray_note = Label.new()
	row.add_child(_spray_note)
	_row(box, "Your spray (T)", row)
	_refresh_spray()


func _open_spray_dialog() -> void:
	if _spray_dialog == null:
		_spray_dialog = FileDialog.new()
		_spray_dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
		_spray_dialog.access = FileDialog.ACCESS_FILESYSTEM
		_spray_dialog.filters = PackedStringArray(["*.png, *.jpg, *.jpeg, *.webp, *.bmp, *.tga ; Images"])
		_spray_dialog.use_native_dialog = true
		_spray_dialog.title = "Choose your spray"
		_spray_dialog.file_selected.connect(pick_spray_file)
		add_child(_spray_dialog)
	_spray_dialog.popup_centered_ratio(0.7)


## Makes the image at `path` your spray (cropped to a square, 256 x 256) and sends it to the lobby
## when you are in one.
func pick_spray_file(path: String) -> Error:
	var err: Error = SprayImage.import_file(path)
	if err != OK:
		_spray_note.text = "Couldn't use that image."
	else:
		_spray_note.text = "Sent to the lobby." if Lobby.sprays.share() else "Saved."
	_refresh_spray()
	return err


func _refresh_spray() -> void:
	var bytes: PackedByteArray = SprayImage.load_saved()
	var img: Image = SprayImage.decode(bytes) if not bytes.is_empty() else null
	_spray_preview.texture = ImageTexture.create_from_image(img) if img != null else null
	if img == null and _spray_note.text == "":
		_spray_note.text = "No spray yet."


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
