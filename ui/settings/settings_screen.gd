class_name SettingsScreen
extends Control
## The settings, opened from the main menu and the pause menu. Six tabs, as in CS2 and Valorant
## (docs/decisions/2026-12-11-ui-scaling-settings.md): General, Controls (Mouse | Key bindings),
## Crosshair, Interface (HUD | Minimap | Sizes), Video (Display | Graphics) and Audio. Every change applies at once
## (GameSettings); Back saves and closes; "Reset tab to defaults" puts the open tab back. The rows
## are built here from the settings, so adding one is one line in _build.

signal back_pressed

const ROW_LABEL_WIDTH: float = 190.0
const CONTROL_WIDTH: float = 260.0
const NUMBER_WIDTH: float = 110.0  ## the number box beside a slider

var _controls: Dictionary = {}  ## setting name -> its widget
var _boxes: Dictionary = {}  ## setting name -> the number box beside its slider
var _binds: Dictionary = {}  ## action -> Array of its slot buttons (primary, secondary)
var _waiting: StringName = &""  ## the action waiting for a key or mouse button
var preview: Crosshair  ## the Crosshair tab's live preview
var preview_ring: ReloadRing  ## ...and its reload ring, running a pretend reload
var minimap_preview: Minimap  ## the real minimap, in its place, while Interface > Minimap is open
var _minimap_layer: CanvasLayer
const MINIMAP_PREVIEW_LAYER: int = 11  ## over the menus (Main's Ui layer is 10)

const PREVIEW_SIZE: Vector2 = Vector2(280, 180)
const PREVIEW_SPREAD: float = 1.0  ## degrees, so the preview shows the spread gap on dynamic styles
## The preview's backgrounds, like CS2's editor: dark, sky, grass, sand, a bright wall.
const PREVIEW_BACKGROUNDS: Dictionary = {
	"Dark": Color("1b1d20"), "Sky": Color("7f9fb8"), "Grass": Color("5d7240"),
	"Sand": Color("b59d72"), "Wall": Color("d9d6cf"),
}
var code_field: LineEdit  ## the share code
var _code_note: Label
var _preview_bg: StyleBoxFlat
var _refreshers: Dictionary = {}  ## slider setting -> Callable that shows its value again
var _waiting_slot: int = 0  ## which of its slots
var _bind_note: Label  ## names the last clash ("Space moved from Jump to Crouch")
var _spray_preview: TextureRect
var _spray_note: Label
var _spray_dialog: FileDialog
var _sub_tabs: Dictionary = {}  ## top tab title -> its sub-tab TabContainer
var _tab_settings: Dictionary = {}  ## top tab title -> Array of the settings on it
var _building: String = ""  ## the top tab _build is filling
var _reset: Button
var _reset_confirm: ConfirmationDialog

@onready var _tabs: TabContainer = %Tabs
@onready var _back: Button = %Back
@onready var _center: Control = $Center
@onready var _panel: Control = $Center/Panel


func _ready() -> void:
	MenuFrame.attach(self, [$Dim as Control], &"size_settings")
	_build()
	_build_reset()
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


## The action's slot button (0 primary, 1 secondary), for checks.
func binding_button(action: StringName, slot: int = 0) -> Button:
	var row: Array = _binds.get(action, []) as Array
	return row[slot] as Button if slot < row.size() else null


## The clash note under the bindings, for checks.
func bind_note() -> Label:
	return _bind_note


func _build() -> void:
	var g: VBoxContainer = _tab("General")
	_section(g, "Gameplay")
	_check(g, &"toggle_crouch", "Toggle crouch")
	_check(g, &"manual_wallrun", "Wall run only while holding A or D into the wall")
	_check(g, &"censor_blood", "Censor blood")
	_section(g, "Sprays")
	_check(g, &"show_sprays", "Show other players' sprays")
	_spray_row(g)
	_section(g, "Debug")
	_check(g, &"show_debug_stats", "Show debug stats (F3)")
	_sub_tabs_for("Controls")
	var c: VBoxContainer = _sub_tab("Controls", "Mouse")
	_section(c, "Mouse")
	_slider(c, &"sensitivity", "Mouse sensitivity", GameSettings.SENS_MIN, GameSettings.SENS_MAX, 0.001)
	_slider(c, &"ads_sensitivity", "Aim sensitivity", GameSettings.ADS_MIN, GameSettings.ADS_MAX, 0.01, "", 1.0, "x")
	_check(c, &"invert_y", "Invert Y")
	_build_bindings(_sub_tab("Controls", "Key bindings"))
	_building = "Crosshair"
	_build_crosshair()
	_sub_tabs_for("Interface")
	var h: VBoxContainer = _sub_tab("Interface", "HUD")
	_section(h, "Size")
	_slider(h, &"damage_number_size", "Damage number size", GameSettings.DAMAGE_NUMBER_SIZE_MIN, GameSettings.DAMAGE_NUMBER_SIZE_MAX, 0.05, "%", 100.0)
	_slider(h, &"name_tag_size", "Name tag size", GameSettings.NAME_TAG_SIZE_MIN, GameSettings.NAME_TAG_SIZE_MAX, 0.05, "%", 100.0)
	_section(h, "Show")
	_check(h, &"show_speedometer", "Show speedometer")
	_build_minimap(_sub_tab("Interface", "Minimap"))
	var z: VBoxContainer = _sub_tab("Interface", "Sizes")
	_section(z, "Everything")
	_slider(z, &"ui_scale", "Overall size", GameSettings.UI_SCALE_MIN, GameSettings.UI_SCALE_MAX, 0.05, "%", 100.0)
	_section(z, "Each screen (times the overall size)")
	for k: StringName in GameSettings.SCREEN_SIZES:
		_slider(z, k, str(GameSettings.SCREEN_SIZES[k]), GameSettings.SCREEN_SIZE_MIN, GameSettings.SCREEN_SIZE_MAX, 0.05, "%", 100.0)
	var note := Label.new()
	note.text = "A screen stops growing once it would no longer fit the window."
	note.theme_type_variation = &"MutedLabel"
	z.add_child(note)
	_sub_tabs_for("Video")
	var d: VBoxContainer = _sub_tab("Video", "Display")
	_section(d, "Display")
	_setting_choice(d, &"window_mode", "Display mode", VideoQuality.WINDOW_MODES)
	_setting_choice(d, &"monitor", "Monitor", VideoQuality.monitor_names(), 1)
	_check(d, &"vsync", "V-Sync")
	_slider(d, &"max_fps", "Frame rate limit (0 = unlimited)", 0.0, GameSettings.FPS_MAX, 1.0, " fps")
	_section(d, "View")
	_slider(d, &"fov", "Field of view (horizontal)", GameSettings.FOV_MIN, GameSettings.FOV_MAX, 1.0)
	_slider(d, &"weapon_fov_h", "Weapon FOV (horizontal)", GameSettings.WEAPON_FOV_H_MIN, GameSettings.WEAPON_FOV_H_MAX, 1.0)
	_check(d, &"sprint_fov", "Widen the view with speed")
	_slider(d, &"camera_motion", "Camera motion", 0.0, 1.0, 0.05, "%", 100.0)
	_section(d, "Picture")
	_slider(d, &"brightness", "Brightness", VideoQuality.BRIGHTNESS_MIN, VideoQuality.BRIGHTNESS_MAX, 0.01, "%", 100.0)
	var v: VBoxContainer = _sub_tab("Video", "Graphics")
	_section(v, "Quality")
	_setting_choice(v, &"quality_preset", "Graphics preset", VideoQuality.PRESETS)
	_setting_choice(v, &"shadows", "Shadow quality", PackedStringArray(["Low", "Medium", "High"]))
	_setting_choice(v, &"antialiasing", "Anti-aliasing", VideoQuality.ANTIALIASING)
	_setting_choice(v, &"ssao", "Ambient occlusion", VideoQuality.SSAO_LEVELS)
	_check(v, &"glow", "Bloom")
	_section(v, "Resolution")
	_slider(v, &"render_scale", "Render scale", GameSettings.SCALE_MIN, 1.0, 0.01, "%", 100.0)
	_setting_choice(v, &"upscaler", "Upscaling", VideoQuality.UPSCALERS)
	var a: VBoxContainer = _tab("Audio")
	_section(a, "Volume")
	_slider(a, &"volume_master", "Master volume", 0.0, 1.0, 0.01, "%", 100.0)
	_slider(a, &"volume_sfx", "Effects volume", 0.0, 1.0, 0.01, "%", 100.0)
	_slider(a, &"volume_music", "Music volume", 0.0, 1.0, 0.01, "%", 100.0)


## Controls > Key bindings: two slots per action, a clash note, Reset bindings.
func _build_bindings(k: VBoxContainer) -> void:
	var help := Label.new()
	help.text = "Click a slot, then press a key or mouse button. Right-click or Delete clears it."
	k.add_child(help)
	_bind_note = Label.new()
	_bind_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_bind_note.add_theme_color_override(&"font_color", GameTheme.RED)
	k.add_child(_bind_note)
	var head := HBoxContainer.new()
	for t: String in ["", "Primary", "Secondary"]:
		var h := Label.new()
		h.text = t
		h.custom_minimum_size.x = ROW_LABEL_WIDTH if t == "" else CONTROL_WIDTH
		h.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if t == "" else HORIZONTAL_ALIGNMENT_CENTER
		head.add_child(h)
	k.add_child(head)
	for action: StringName in GameSettings.shown_actions():
		var row := HBoxContainer.new()
		var label := Label.new()
		label.text = str(GameSettings.ACTION_LABELS[action])
		label.custom_minimum_size.x = ROW_LABEL_WIDTH
		row.add_child(label)
		var buttons: Array = []
		for slot: int in GameSettings.SLOTS:
			var b := Button.new()
			b.custom_minimum_size.x = CONTROL_WIDTH
			b.pressed.connect(_listen.bind(action, slot))
			b.gui_input.connect(_on_slot_input.bind(action, slot))
			row.add_child(b)
			buttons.append(b)
		k.add_child(row)
		_binds[action] = buttons
	var reset := Button.new()
	reset.text = "Reset bindings"
	reset.pressed.connect(func() -> void:
		_waiting = &""
		_bind_note.text = ""
		GameSettings.reset_bindings()
		_refresh_binds())
	k.add_child(reset)
	_refresh_binds()


## "Reset tab to defaults", left of Back, with a confirmation naming the tab.
func _build_reset() -> void:
	_reset = Button.new()
	_reset.name = "ResetTab"
	_reset.text = "Reset tab to defaults"
	_back.add_sibling(_reset)
	_back.get_parent().move_child(_reset, _back.get_index())
	_reset_confirm = ConfirmationDialog.new()
	_reset_confirm.title = "Reset to defaults?"
	_reset_confirm.ok_button_text = "Reset"
	add_child(_reset_confirm)
	_reset.pressed.connect(func() -> void:
		_reset_confirm.dialog_text = "Put every %s setting back to its default?" % current_tab_title()
		_reset_confirm.popup_centered())
	_reset_confirm.confirmed.connect(func() -> void: reset_tab(current_tab_title()))


## The open top tab's title.
func current_tab_title() -> String:
	return _tabs.get_tab_title(_tabs.current_tab)


## Opens a tab, and one of its sub-tabs when given (for checks and screenshots).
func open_tab(top: String, sub: String = "") -> void:
	_tabs.current_tab = _tabs.get_node(NodePath(top)).get_index()
	if sub != "" and _sub_tabs.has(top):
		var st := _sub_tabs[top] as TabContainer
		st.current_tab = st.get_node(NodePath(sub)).get_index()


## Every setting on a top tab back to its default; Controls also resets the bindings and Crosshair
## the crosshair. Applies and shows them at once.
func reset_tab(top: String) -> void:
	_waiting = &""
	for setting: StringName in _tab_settings.get(top, []):
		if GameSettings.DEFAULTS.has(setting):
			GameSettings.set_value(setting, GameSettings.DEFAULTS[setting])
			_apply(setting)
	match top:
		"Controls":
			_bind_note.text = ""
			GameSettings.reset_bindings()
			_refresh_binds()
		"Crosshair":
			_on_reset_crosshair()
	for setting: StringName in _refreshers:
		(_refreshers[setting] as Callable).call()
	_changed(&"quality_preset")


## Interface > Minimap, after Counter-Strike 2's radar options: size, zoom,
## turning, centering, marker size, shape, opacity. While the tab is open the real minimap shows
## where it sits in a match (top left, over the menu) on the small arena, so every change is seen
## as it will look; the HUD's own hides meanwhile.
func _build_minimap(box: VBoxContainer) -> void:
	_section(box, "Minimap")
	_minimap_layer = CanvasLayer.new()
	_minimap_layer.layer = MINIMAP_PREVIEW_LAYER
	_minimap_layer.visible = false
	add_child(_minimap_layer)
	minimap_preview = Minimap.new()
	minimap_preview.preview = true
	_minimap_layer.add_child(minimap_preview)
	_tabs.tab_changed.connect(_show_minimap_preview)
	(_sub_tabs["Interface"] as TabContainer).tab_changed.connect(_show_minimap_preview)
	(func() -> void: _show_minimap_preview(0)).call_deferred()  # the tab when it runs
	_check(box, &"minimap_show", "Show minimap")
	_slider(box, &"minimap_size", "Size", GameSettings.MINIMAP_SIZE_MIN, GameSettings.MINIMAP_SIZE_MAX, 0.05, "%", 100.0)
	_slider(box, &"minimap_zoom", "Zoom", GameSettings.MINIMAP_ZOOM_MIN, GameSettings.MINIMAP_ZOOM_MAX, 0.05, "x")
	_check(box, &"minimap_rotate", "Turn with you")
	_check(box, &"minimap_centered", "Center on you")
	_slider(box, &"minimap_icon_scale", "Marker size", GameSettings.MINIMAP_ICON_MIN, GameSettings.MINIMAP_ICON_MAX, 0.05, "%", 100.0)
	_choice(box, &"minimap_shape", "Shape", GameSettings.MINIMAP_SHAPES, GameSettings.minimap_shape,
		func(i: int) -> void: GameSettings.set_value(&"minimap_shape", i))
	_slider(box, &"minimap_opacity", "Opacity", GameSettings.MINIMAP_OPACITY_MIN, 1.0, 0.05, "%", 100.0)


## The minimap preview shows only on Interface > Minimap.
func _show_minimap_preview(_tab: int) -> void:
	var hud := _sub_tabs["Interface"] as TabContainer
	var on: bool = current_tab_title() == "Interface" and hud.get_tab_title(hud.current_tab) == "Minimap"
	_minimap_layer.visible = on
	Minimap.previewing = on


func _exit_tree() -> void:
	Minimap.previewing = false


## While the minimap shows, the panel slides right to clear it as far as the window allows (it
## keeps 8 px from the right edge); back to the middle on the other tabs.
func _process(delta: float) -> void:
	var want: float = 0.0
	if _minimap_layer != null and _minimap_layer.visible and GameSettings.minimap_show:
		var free_left: float = (size.x - _panel.size.x) * 0.5  # the panel's left edge when centered
		var clear: float = Minimap.MARGIN + minimap_preview.size.x + 16.0
		want = clampf(clear - free_left, 0.0, maxf(free_left - 8.0, 0.0))
	var x: float = lerpf(_center.offset_left, want, minf(1.0, delta * 14.0))
	if absf(x - want) < 0.5:
		x = want
	_center.offset_left = x
	_center.offset_right = x


## The Crosshair tab, after Counter-Strike 2's editor: a live preview on a background you pick, a
## share code to copy or paste, then style, size, color (presets, R/G/B, opacity) and outline.
func _build_crosshair() -> void:
	var tab := HBoxContainer.new()
	tab.name = "Crosshair"
	tab.add_theme_constant_override(&"separation", 16)
	_tabs.add_child(tab)
	var left := VBoxContainer.new()
	left.custom_minimum_size.x = PREVIEW_SIZE.x
	tab.add_child(left)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab.add_child(scroll)
	var x := VBoxContainer.new()
	x.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(x)
	var frame := PanelContainer.new()
	_preview_bg = StyleBoxFlat.new()
	_preview_bg.bg_color = PREVIEW_BACKGROUNDS.values()[0]
	_preview_bg.set_corner_radius_all(GameTheme.RADIUS)
	frame.add_theme_stylebox_override(&"panel", _preview_bg)
	frame.custom_minimum_size = PREVIEW_SIZE
	preview = Crosshair.new()
	preview.custom_minimum_size = PREVIEW_SIZE
	frame.add_child(preview)
	preview.clip_contents = true
	preview.set_spread.call_deferred(PREVIEW_SPREAD)
	preview_ring = ReloadRing.new()
	preview_ring.crosshair = preview
	preview_ring.demo = true
	preview.add_child(preview_ring)
	left.add_child(frame)
	var bgs := HBoxContainer.new()
	bgs.add_theme_constant_override(&"separation", 4)
	var group := ButtonGroup.new()
	for name: String in PREVIEW_BACKGROUNDS:
		var b := Button.new()
		b.text = name
		b.toggle_mode = true
		b.button_group = group
		b.button_pressed = name == PREVIEW_BACKGROUNDS.keys()[0]
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override(&"font_size", 15)
		b.pressed.connect(func() -> void: _preview_bg.bg_color = PREVIEW_BACKGROUNDS[name])
		bgs.add_child(b)
	left.add_child(bgs)
	# Share code
	var share := Label.new()
	share.text = "SHARE CODE"
	share.theme_type_variation = &"SectionLabel"
	left.add_child(share)
	code_field = LineEdit.new()
	code_field.placeholder_text = "Paste a crosshair code"
	code_field.select_all_on_focus = true
	left.add_child(code_field)
	var code_row := HBoxContainer.new()
	var copy := Button.new()
	copy.text = "Copy"
	copy.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	copy.pressed.connect(func() -> void:
		code_field.text = GameSettings.crosshair_code()
		DisplayServer.clipboard_set(code_field.text)
		_code_note.text = "Copied.")
	code_row.add_child(copy)
	var apply := Button.new()
	apply.text = "Import"
	apply.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	apply.pressed.connect(func() -> void: import_crosshair_code(code_field.text))
	code_row.add_child(apply)
	left.add_child(code_row)
	_code_note = Label.new()
	_code_note.theme_type_variation = &"MutedLabel"
	_code_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	left.add_child(_code_note)
	code_field.text = GameSettings.crosshair_code()
	_section(x, "Style")
	_choice(x, &"crosshair_style", "Style", GameSettings.CROSSHAIR_STYLES, GameSettings.crosshair_style,
			func(i: int) -> void: GameSettings.set_value(&"crosshair_style", i))
	_check(x, &"crosshair_dot", "Center dot")
	_check(x, &"crosshair_t", "T style")
	_check(x, &"crosshair_scope_dot", "Sniper scope red dot")
	_section(x, "Size")
	_slider(x, &"crosshair_length", "Length", 0.0, GameSettings.CROSSHAIR_LENGTH_MAX, 0.5)
	_slider(x, &"crosshair_thickness", "Thickness", GameSettings.CROSSHAIR_THICKNESS_MIN, GameSettings.CROSSHAIR_THICKNESS_MAX, 0.5)
	_slider(x, &"crosshair_gap", "Gap", GameSettings.CROSSHAIR_GAP_MIN, GameSettings.CROSSHAIR_GAP_MAX, 0.5)
	_section(x, "Color")
	var presets := HBoxContainer.new()
	for c: Color in GameSettings.CROSSHAIR_PRESETS:
		var sw := Button.new()
		sw.custom_minimum_size = Vector2(32, 32)
		sw.tooltip_text = "#" + c.to_html(false)
		var st: StyleBoxFlat = GameTheme.box(c, Color(0, 0, 0, 0.6), 1, 0)
		for state: StringName in [&"normal", &"hover", &"pressed", &"focus"]:
			sw.add_theme_stylebox_override(state, st if state != &"hover" else GameTheme.box(c, GameTheme.ACCENT, 2, 0))
		sw.pressed.connect(func() -> void:
			GameSettings.set_value(&"crosshair_color", c)
			refresh_crosshair())
		presets.add_child(sw)
	_row(x, "Presets", presets)
	_slider(x, &"crosshair_r", "Red", 0.0, 255.0, 1.0)
	_slider(x, &"crosshair_g", "Green", 0.0, 255.0, 1.0)
	_slider(x, &"crosshair_b", "Blue", 0.0, 255.0, 1.0)
	_slider(x, &"crosshair_opacity", "Opacity", GameSettings.CROSSHAIR_OPACITY_MIN, 1.0, 0.01, "%", 100.0)
	_section(x, "Outline")
	_choice(x, &"crosshair_outline", "Outline", GameSettings.CROSSHAIR_OUTLINES, GameSettings.crosshair_outline,
			func(i: int) -> void: GameSettings.set_value(&"crosshair_outline", i))
	var picker := ColorPickerButton.new()
	picker.custom_minimum_size = Vector2(CONTROL_WIDTH, 32)
	picker.edit_alpha = false
	picker.color = GameSettings.crosshair_outline_color
	picker.color_changed.connect(func(c: Color) -> void:
		GameSettings.set_value(&"crosshair_outline_color", c)
		code_field.text = GameSettings.crosshair_code())
	_row(x, "Outline color", picker)
	_controls[&"crosshair_outline_color"] = picker
	_section(x, "Reload ring")
	_check(x, &"crosshair_ring", "Show while reloading")
	_check(x, &"crosshair_ring_empties", "Empties instead of filling")
	_slider(x, &"crosshair_ring_gap", "Distance", 0.0, GameSettings.RING_GAP_MAX, 0.5)
	_slider(x, &"crosshair_ring_width", "Thickness", GameSettings.RING_WIDTH_MIN, GameSettings.RING_WIDTH_MAX, 0.5)
	_slider(x, &"crosshair_ring_opacity", "Opacity", GameSettings.CROSSHAIR_OPACITY_MIN, 1.0, 0.01, "%", 100.0)
	_slider(x, &"crosshair_ring_track", "Background", 0.0, 1.0, 0.01, "%", 100.0)
	_check(x, &"crosshair_ring_outline", "Outline")
	_check(x, &"crosshair_ring_own_color", "Own color")
	var ring_picker := ColorPickerButton.new()
	ring_picker.custom_minimum_size = Vector2(CONTROL_WIDTH, 32)
	ring_picker.edit_alpha = false
	ring_picker.color = GameSettings.crosshair_ring_color
	ring_picker.color_changed.connect(func(c: Color) -> void:
		GameSettings.set_value(&"crosshair_ring_color", c)
		if not GameSettings.crosshair_ring_own_color:  # picking one means using it
			(_controls[&"crosshair_ring_own_color"] as CheckBox).button_pressed = true)
	_row(x, "Ring color", ring_picker)
	_controls[&"crosshair_ring_color"] = ring_picker
	var reset := Button.new()
	reset.text = "Reset crosshair"
	reset.pressed.connect(_on_reset_crosshair)
	left.add_child(reset)


## Applies a pasted share code; says on screen whether it worked.
func import_crosshair_code(code: String) -> bool:
	var ok: bool = GameSettings.apply_crosshair_code(code)
	_code_note.text = "Crosshair imported." if ok else "That isn't a crosshair code."
	if ok:
		refresh_crosshair()
	return ok


## Defaults back, and every crosshair widget shows them.
func _on_reset_crosshair() -> void:
	GameSettings.reset_crosshair()
	_code_note.text = ""
	refresh_crosshair()


## Every crosshair widget shows the settings again (after a preset, an import or a reset).
func refresh_crosshair() -> void:
	for setting: StringName in _refreshers:
		if String(setting).begins_with("crosshair_"):
			(_refreshers[setting] as Callable).call()
	(_controls[&"crosshair_style"] as OptionButton).select(GameSettings.crosshair_style)
	(_controls[&"crosshair_outline"] as OptionButton).select(GameSettings.crosshair_outline)
	(_controls[&"crosshair_outline_color"] as ColorPickerButton).color = GameSettings.crosshair_outline_color
	(_controls[&"crosshair_ring_color"] as ColorPickerButton).color = GameSettings.crosshair_ring_color
	for s: StringName in [&"crosshair_dot", &"crosshair_t", &"crosshair_ring", &"crosshair_ring_empties", &"crosshair_ring_outline",
			&"crosshair_ring_own_color", &"crosshair_scope_dot"]:
		(_controls[s] as CheckBox).set_pressed_no_signal(bool(GameSettings.value(s)))
	code_field.text = GameSettings.crosshair_code()


## Notes that a setting sits on the top tab being built (for Reset tab to defaults).
func _register(setting: StringName) -> void:
	if not _tab_settings.has(_building):
		_tab_settings[_building] = []
	(_tab_settings[_building] as Array).append(setting)


## A small amber heading between groups of rows.
func _section(box: VBoxContainer, text: String) -> void:
	if box.get_child_count() > 0:  # a gap above every group but the first
		var gap := Control.new()
		gap.custom_minimum_size.y = 10
		box.add_child(gap)
	var l := Label.new()
	l.text = text.to_upper()
	l.theme_type_variation = &"SectionLabel"
	box.add_child(l)


## A top tab that is one scrolling page.
func _tab(title: String) -> VBoxContainer:
	_building = title
	return _page(_tabs, title)


## A top tab made of sub-tabs (_sub_tab adds them).
func _sub_tabs_for(title: String) -> void:
	_building = title
	var st := TabContainer.new()
	st.name = title
	st.theme_type_variation = &"SubTabs"
	_tabs.add_child(st)
	_sub_tabs[title] = st


func _sub_tab(top: String, title: String) -> VBoxContainer:
	return _page(_sub_tabs[top] as TabContainer, title)


func _page(tabs: TabContainer, title: String) -> VBoxContainer:
	var scroll := ScrollContainer.new()
	scroll.name = title
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	tabs.add_child(scroll)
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
	s.scrollable = false  # the wheel scrolls the page, never the value
	var n := SpinBox.new()
	n.min_value = lo * show_scale
	n.max_value = hi * show_scale
	n.step = step * show_scale
	n.prefix = prefix
	n.suffix = suffix
	n.select_all_on_focus = true
	n.custom_minimum_size.x = NUMBER_WIDTH
	n.gui_input.connect(_wheel_passes.bind(n))
	var refresh: Callable = func() -> void:
		var x: float = float(GameSettings.value(setting))
		s.set_value_no_signal(x)
		n.set_value_no_signal(x * show_scale)
	refresh.call()
	_refreshers[setting] = refresh
	var take: Callable = func(x: float) -> void:
		GameSettings.set_value(setting, x)
		refresh.call()
		_apply(setting)
		_changed(setting)
	s.value_changed.connect(take)
	n.value_changed.connect(func(shown: float) -> void: take.call(shown / show_scale))
	var row := HBoxContainer.new()
	row.add_child(s)
	row.add_child(n)
	_row(box, text, row)
	_controls[setting] = s
	_register(setting)
	_boxes[setting] = n


## A number box steps its value on the wheel while it has focus; dropping the focus first (this runs
## before the box's own handling) lets the wheel go on to scroll the page instead.
func _wheel_passes(e: InputEvent, n: SpinBox) -> void:
	var mb := e as InputEventMouseButton
	if mb != null and mb.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_LEFT, MOUSE_BUTTON_WHEEL_RIGHT]:
		n.get_line_edit().release_focus()


func _check(box: VBoxContainer, setting: StringName, text: String) -> void:
	var cb := CheckBox.new()
	cb.button_pressed = bool(GameSettings.value(setting))
	cb.toggled.connect(func(on: bool) -> void:
		GameSettings.set_value(setting, on)
		_apply(setting)
		_changed(setting))
	_row(box, text, cb)
	_controls[setting] = cb
	_register(setting)
	_refreshers[setting] = func() -> void: cb.set_pressed_no_signal(bool(GameSettings.value(setting)))


## A dropdown for an int setting read and set through GameSettings. Item i is the value i - offset
## (offset 1: the first item is -1, as Monitor's "Automatic").
func _setting_choice(box: VBoxContainer, setting: StringName, text: String, items: PackedStringArray, offset: int = 0) -> void:
	var ob := OptionButton.new()
	ob.custom_minimum_size.x = CONTROL_WIDTH
	for item: String in items:
		ob.add_item(item)
	var refresh: Callable = func() -> void:
		ob.select(clampi(int(GameSettings.value(setting)) + offset, 0, ob.item_count - 1))
	refresh.call()
	_refreshers[setting] = refresh
	ob.item_selected.connect(func(i: int) -> void:
		GameSettings.set_value(setting, i - offset)
		_apply(setting)
		_changed(setting))
	_row(box, text, ob)
	_controls[setting] = ob
	_register(setting)


func _choice(box: VBoxContainer, setting: StringName, text: String, items: PackedStringArray, selected: int, pick: Callable) -> void:
	var ob := OptionButton.new()
	ob.custom_minimum_size.x = CONTROL_WIDTH
	for item: String in items:
		ob.add_item(item)
	ob.select(maxi(selected, 0))
	if GameSettings.DEFAULTS.has(setting):  # shown again after Reset tab to defaults
		_refreshers[setting] = func() -> void: ob.select(clampi(int(GameSettings.value(setting)), 0, ob.item_count - 1))
	ob.item_selected.connect(func(i: int) -> void:
		pick.call(i)
		_apply(setting)
		_changed(setting))
	_row(box, text, ob)
	_controls[setting] = ob
	_register(setting)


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


## After a widget changes a setting: a crosshair change updates the share code; a quality change
## redraws the preset and the settings it covers.
func _changed(setting: StringName) -> void:
	if setting in VideoQuality.preset_keys():
		for key: StringName in VideoQuality.preset_keys():
			if _refreshers.has(key):
				(_refreshers[key] as Callable).call()
	if code_field != null and String(setting).begins_with("crosshair_"):
		code_field.text = GameSettings.crosshair_code()


## Applies the group a setting belongs to (controls are read live, so they need nothing).
func _apply(setting: StringName) -> void:
	if String(setting).begins_with("volume_"):
		GameSettings.apply_audio()
	elif setting in [&"window_mode", &"monitor", &"vsync", &"max_fps", &"render_scale", &"ui_scale", &"upscaler",
			&"brightness"] or setting in VideoQuality.preset_keys():
		GameSettings.apply_video()


func _listen(action: StringName, slot: int) -> void:
	_waiting = action
	_waiting_slot = slot
	_refresh_binds()


## Right-click or Delete on a slot (while nothing waits) empties it.
func _on_slot_input(event: InputEvent, action: StringName, slot: int) -> void:
	if _waiting != &"" or not event.is_pressed() or event.is_echo():
		return
	var m := event as InputEventMouseButton
	var k := event as InputEventKey
	if (m != null and m.button_index == MOUSE_BUTTON_RIGHT) or (k != null and (k.keycode == KEY_DELETE or k.physical_keycode == KEY_DELETE)):
		get_viewport().set_input_as_handled()
		clear_slot(action, slot)


## Empties a slot (right-click or Delete).
func clear_slot(action: StringName, slot: int) -> void:
	GameSettings.clear_slot(action, slot)
	_bind_note.text = ""
	_refresh_binds()


## Binds a slot as a key press would, naming any action the event moved from.
func bind(action: StringName, slot: int, ev: InputEvent) -> void:
	var lost: Array[StringName] = GameSettings.bind_slot(action, slot, ev)
	var names: PackedStringArray = PackedStringArray()
	for other: StringName in lost:
		names.append(str(GameSettings.ACTION_LABELS[other]))
	_bind_note.text = "" if names.is_empty() else "%s moved from %s to %s." % [
			GameSettings.event_text(ev), ", ".join(names), str(GameSettings.ACTION_LABELS[action])]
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
	if k != null and k.keycode == KEY_DELETE:
		var a: StringName = _waiting
		_waiting = &""
		clear_slot(a, _waiting_slot)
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
	var action: StringName = _waiting
	_waiting = &""
	bind(action, _waiting_slot, ev)


func _refresh_binds() -> void:
	for action: StringName in _binds:
		var cur: Array = GameSettings.slots(action)
		var buttons: Array = _binds[action] as Array
		for slot: int in buttons.size():
			var t: String = "—" if cur[slot] == null else GameSettings.event_text(cur[slot] as InputEvent)
			if action == _waiting and slot == _waiting_slot:
				t = "Press a key… (Esc: cancel)"
			(buttons[slot] as Button).text = t


func _on_back() -> void:
	_waiting = &""
	GameSettings.save()
	back_pressed.emit()


## Esc while nothing waits for a binding: same as Back.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"ui_cancel") and _waiting == &"":
		get_viewport().set_input_as_handled()
		_on_back()
