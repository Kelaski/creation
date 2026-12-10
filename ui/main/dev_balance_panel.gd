class_name DevBalancePanel
extends PanelContainer
## Dev builds: the "Dev Balancing" pop-out on the lobby room's right edge
## (docs/decisions/2026-12-10-dev-balancing.md). Every DevBalance value, grouped by file in
## folding sections, with a search box. The lobby owner edits (in the lobby only); everyone else
## sees the values read-only. Presets are saved on this PC; "Copy as text" puts the changes on the
## clipboard. Built in code; the rows are made once and only their values change after.

signal closed

const WIDTH: float = 480.0
const SLIDE_S: float = 0.18
const RESET_GLYPH: String = "↺"
const READ_ONLY: String = "Only the lobby owner can change values."
const LOCKED: String = "Locked while a match runs. Changes apply to the next match."

## Where presets are saved (DevBalance.preset_path(); checks point it elsewhere).
var preset_path: String = DevBalance.preset_path()

var _note: Label
var _search: LineEdit
var _preset_row: HBoxContainer
var _presets: OptionButton
var _preset_name: LineEdit
var _reset_all: Button
var _list: VBoxContainer
var _folds: Dictionary[String, FoldableContainer] = {}
var _rows: Dictionary[String, Control] = {}  ## key -> its row
var _editors: Dictionary[String, Control] = {}  ## key -> SpinBox or CheckBox
var _names: Dictionary[String, Label] = {}
var _resets: Dictionary[String, Button] = {}
var _syncing: bool = false
var _tween: Tween


func _init() -> void:
	name = &"DevBalancePanel"
	anchor_left = 1.0
	anchor_right = 1.0
	anchor_top = 0.0
	anchor_bottom = 1.0
	offset_left = -WIDTH
	offset_right = 0.0
	offset_top = 0.0
	offset_bottom = 0.0
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.BG, GameTheme.LINE, 1, 16))
	var box := VBoxContainer.new()
	box.add_theme_constant_override(&"separation", 8)
	add_child(box)

	var head := HBoxContainer.new()
	box.add_child(head)
	var title := Label.new()
	title.text = "DEV BALANCING"
	title.add_theme_font_override(&"font", GameTheme.FONT_BOLD)
	title.add_theme_font_size_override(&"font_size", 24)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := Button.new()
	close.name = &"Close"
	close.text = "Close"
	close.pressed.connect(close_panel)
	head.add_child(close)

	_note = Label.new()
	_note.theme_type_variation = &"MutedLabel"
	_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_note)

	_preset_row = HBoxContainer.new()
	box.add_child(_preset_row)
	_presets = OptionButton.new()
	_presets.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_presets.tooltip_text = "Presets saved on this PC."
	_preset_row.add_child(_presets)
	_preset_row.add_child(_button("Load", _on_load_pressed, "Use this preset's values in the lobby."))
	_preset_row.add_child(_button("Delete", _on_delete_pressed, "Delete this preset from this PC."))
	var save_row := HBoxContainer.new()
	box.add_child(save_row)
	_preset_name = LineEdit.new()
	_preset_name.placeholder_text = "Preset name"
	_preset_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_preset_name.text_submitted.connect(func(_t: String) -> void: _on_save_pressed())
	save_row.add_child(_preset_name)
	save_row.add_child(_button("Save", _on_save_pressed, "Save the lobby's changes as a preset on this PC."))
	var tools := HBoxContainer.new()
	box.add_child(tools)
	_reset_all = _button("Reset all", _on_reset_all_pressed, "Every value back to the game's default.")
	tools.add_child(_reset_all)
	var copy: Button = _button("Copy as text", _on_copy_pressed, "Copy the changed values, to paste to Claude for a PR.")
	tools.add_child(copy)

	_search = LineEdit.new()
	_search.placeholder_text = "Search values (e.g. damage, sprint, grapple)"
	_search.clear_button_enabled = true
	_search.text_changed.connect(_on_search_changed)
	box.add_child(_search)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override(&"separation", 4)
	scroll.add_child(_list)
	_build_rows()


func _ready() -> void:
	Lobby.changed.connect(sync)
	Lobby.balance.changed.connect(sync)
	_fill_presets()
	sync()


func _exit_tree() -> void:
	Lobby.changed.disconnect(sync)
	Lobby.balance.changed.disconnect(sync)


## Slides in from the right edge.
func open_panel() -> void:
	show()
	_fill_presets()
	sync()
	_slide(0.0)


func close_panel() -> void:
	_slide(WIDTH)
	closed.emit()


## Whether this game may change values now: the owner, in the lobby.
static func can_edit() -> bool:
	return Lobby.has_controls() and Lobby.phase == Lobby.Phase.LOBBY


func row_count() -> int:
	return _rows.size()


## The readable name of a key's row (for checks).
func name_label(key: String) -> Label:
	return _names.get(key)


## The editor of a key (for checks): a SpinBox or a CheckBox.
func editor(key: String) -> Control:
	return _editors.get(key)


## Shows this lobby's values: editors, highlights, what may be edited.
func sync() -> void:
	_syncing = true
	var editable: bool = can_edit()
	var values: Dictionary = Lobby.balance.values
	for key: String in _editors:
		var v: Variant = Lobby.balance.value_of(key)
		var ed: Control = _editors[key]
		if ed is SpinBox:
			(ed as SpinBox).set_value_no_signal(float(v))
			(ed as SpinBox).editable = editable
		elif ed is CheckBox:
			(ed as CheckBox).set_pressed_no_signal(v == true)
			(ed as CheckBox).disabled = not editable
		var changed: bool = values.has(key)
		_names[key].add_theme_color_override(&"font_color", GameTheme.ACCENT if changed else GameTheme.TEXT)
		# Hidden but still taking its space, so every row's field lines up.
		var show_reset: bool = changed and editable
		_resets[key].disabled = not show_reset
		_resets[key].modulate.a = 1.0 if show_reset else 0.0
		_resets[key].mouse_filter = Control.MOUSE_FILTER_STOP if show_reset else Control.MOUSE_FILTER_IGNORE
	for group: String in _folds:
		var n: int = 0
		for key: String in values:
			if key.begins_with(group + ":"):
				n += 1
		var t: String = DevBalance.group_title(group)
		_folds[group].title = t + ("  (%d changed)" % n if n > 0 else "")
	_preset_row.visible = true
	_reset_all.disabled = not editable or values.is_empty()
	if not Lobby.has_controls():
		_note.text = READ_ONLY
	elif Lobby.phase != Lobby.Phase.LOBBY:
		_note.text = LOCKED
	else:
		_note.text = "%d value%s changed from the defaults." % [values.size(), "" if values.size() == 1 else "s"]
	_syncing = false


# --- Building -----------------------------------------------------------------------------------

func _build_rows() -> void:
	for group: String in DevBalance.groups():
		var fold := FoldableContainer.new()
		fold.title = DevBalance.group_title(group)
		fold.folded = true
		_list.add_child(fold)
		_folds[group] = fold
		var rows := VBoxContainer.new()
		rows.add_theme_constant_override(&"separation", 2)
		fold.add_child(rows)
		var section: String = ""
		for e: Dictionary in DevBalance.entries_in(group):
			if e["section"] != section:
				section = e["section"]
				var sl := Label.new()
				sl.text = section.to_upper()
				sl.theme_type_variation = &"SectionLabel"
				sl.set_meta(&"section", true)
				rows.add_child(sl)
			rows.add_child(_row(e))


func _row(e: Dictionary) -> Control:
	var key: String = e["key"]
	var row := HBoxContainer.new()
	row.name = key.validate_node_name()
	var label := Label.new()
	var info: Array = DevBalanceInfo.of(key)
	label.text = str(info[0]) if info.size() == 2 else (e["prop"] as String).capitalize()
	label.tooltip_text = "%s\n\nDefault: %s\n%s  (%s)" % [
			str(info[1]) if info.size() == 2 else "", e["default"], e["file"], e["prop"]]
	label.mouse_filter = Control.MOUSE_FILTER_PASS
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.clip_text = true
	row.add_child(label)
	var ed: Control
	if e["type"] == TYPE_BOOL:
		var cb := CheckBox.new()
		cb.toggled.connect(func(on: bool) -> void: _edit(key, on))
		ed = cb
	else:
		var sb := SpinBox.new()
		sb.min_value = -DevBalance.LIMIT
		sb.max_value = DevBalance.LIMIT
		sb.allow_greater = false
		sb.allow_lesser = false
		var is_int: bool = e["type"] == TYPE_INT
		sb.step = 1.0 if is_int else 0.001
		sb.custom_arrow_step = 1.0 if is_int else _arrow_step(float(e["default"]))
		sb.select_all_on_focus = true
		sb.custom_minimum_size.x = 130.0
		sb.value_changed.connect(func(v: float) -> void: _edit(key, roundi(v) if is_int else v))
		ed = sb
	ed.tooltip_text = label.tooltip_text
	row.add_child(ed)
	var reset := Button.new()
	reset.text = RESET_GLYPH
	reset.tooltip_text = "Back to the default (%s)" % [e["default"]]
	reset.pressed.connect(func() -> void: _edit(key, e["default"]))
	row.add_child(reset)
	_rows[key] = row
	_editors[key] = ed
	_names[key] = label
	_resets[key] = reset
	return row


## The arrows move a float by about a tenth of its default's size (0.01 for small values).
static func _arrow_step(default_value: float) -> float:
	var mag: float = absf(default_value)
	if mag < 0.1:
		return 0.01
	return pow(10.0, floorf(log(mag) / log(10.0)) - 1.0)


func _button(text: String, on_pressed: Callable, tip: String) -> Button:
	var b := Button.new()
	b.text = text
	b.tooltip_text = tip
	b.pressed.connect(on_pressed)
	return b


func _slide(to_offset: float) -> void:
	if _tween != null:
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tween.tween_property(self, ^"offset_left", -WIDTH + to_offset, SLIDE_S)
	_tween.parallel().tween_property(self, ^"offset_right", to_offset, SLIDE_S)
	if to_offset > 0.0:
		_tween.tween_callback(hide)


# --- Actions ------------------------------------------------------------------------------------

## One value changed in the panel: sent to the host as the lobby's whole set of changes.
func _edit(key: String, value: Variant) -> void:
	if _syncing or not can_edit():
		return
	Lobby.set_balance(Lobby.balance.with_value(key, value))


func _on_reset_all_pressed() -> void:
	if can_edit():
		Lobby.set_balance({})


func _on_copy_pressed() -> void:
	DisplayServer.clipboard_set(DevBalance.to_text(Lobby.balance.values))
	_note.text = "Copied %d change%s to the clipboard." % [Lobby.balance.values.size(), "" if Lobby.balance.values.size() == 1 else "s"]


func _on_save_pressed() -> void:
	var n: String = _preset_name.text.strip_edges()
	if n == "":
		_note.text = "Type a name for the preset first."
		return
	if Lobby.balance.values.is_empty():
		_note.text = "Nothing to save: every value is at its default."
		return
	DevBalance.save_preset(preset_path, n, Lobby.balance.values)
	_fill_presets(n)
	_note.text = "Saved \"%s\"." % n


func _on_load_pressed() -> void:
	var n: String = _selected_preset()
	if n == "" or not can_edit():
		return
	Lobby.set_balance(DevBalance.load_preset(preset_path, n))
	_preset_name.text = n


func _on_delete_pressed() -> void:
	var n: String = _selected_preset()
	if n == "":
		return
	DevBalance.delete_preset(preset_path, n)
	_fill_presets()
	_note.text = "Deleted \"%s\"." % n


func _selected_preset() -> String:
	if _presets.selected < 0 or _presets.is_item_disabled(_presets.selected):
		return ""
	return _presets.get_item_text(_presets.selected)


func _fill_presets(select: String = "") -> void:
	_presets.clear()
	var names: Array[String] = DevBalance.preset_names(preset_path)
	if names.is_empty():
		_presets.add_item("No presets saved")
		_presets.set_item_disabled(0, true)
		return
	for n: String in names:
		_presets.add_item(n)
	_presets.select(maxi(0, names.find(select)))


func _on_search_changed(text: String) -> void:
	var q: String = text.strip_edges().to_lower()
	for group: String in _folds:
		var fold: FoldableContainer = _folds[group]
		var group_hit: bool = q == "" or DevBalance.group_title(group).to_lower().contains(q)
		var any: bool = false
		var rows: VBoxContainer = fold.get_child(0) as VBoxContainer
		for row: Control in rows.get_children():
			if row.has_meta(&"section"):
				row.visible = q == ""
				continue
			var hit: bool = group_hit or (row.get_child(0) as Label).text.to_lower().contains(q)
			row.visible = hit
			any = any or hit
		fold.visible = any
		fold.folded = q == ""
