class_name GameTheme
extends RefCounted
## The menus' and HUD's look: scuffed dark steel plates with cut corners (SteelBox), bone text, one
## muted orange accent, Barlow Condensed (docs/decisions/2026-12-13-hud-ui-direction.md). Built here in code and merged into Godot's
## default theme once at startup, so every Control in the game gets it, including the screens and
## HUD under CanvasLayers (theme inheritance stops at a CanvasLayer).

const FONT: FontFile = preload("res://assets/fonts/BarlowCondensed-Medium.ttf")
const FONT_SEMIBOLD: FontFile = preload("res://assets/fonts/BarlowCondensed-SemiBold.ttf")
const FONT_BOLD: FontFile = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")

const BG: Color = Color("141514")  ## behind everything out of a match
const PANEL: Color = Color(0.13, 0.135, 0.13, 0.88)  ## steel plates over the world
const SOLID: Color = Color("1c1d1c")  ## plates over other plates: overlays, popups
const SURFACE: Color = Color(0.2, 0.205, 0.2, 0.92)  ## buttons, cards
const LINE: Color = Color(0.72, 0.68, 0.6, 0.35)  ## the thin pale edge
const TEXT: Color = Color("e9e1cc")
const MUTED: Color = Color("a39d8e")
const ACCENT: Color = Color("d98a2b")  ## muted orange: selection, focus, alerts
const ON_ACCENT: Color = Color("15130f")  ## text on amber
const RED: Color = Color("d9483b")
const GREEN: Color = Color("8fbf4a")
const BLUE: Color = Color("3e8ed0")
## Older names some screens use.
const DARK: Color = BG
const BROWN: Color = BG

const RADIUS: int = 2

## Theme type variations (base type each extends).
const VARIATIONS: Dictionary[StringName, StringName] = {
	&"TitleLabel": &"Label",  ## the big screen title
	&"HeaderLabel": &"Label",  ## a screen or panel heading
	&"SectionLabel": &"Label",  ## small muted heading over a group of settings
	&"MutedLabel": &"Label",  ## secondary text
	&"HudLabel": &"Label",  ## text over the world: a soft shadow instead of a panel
	&"HudPanel": &"PanelContainer",  ## a see-through panel over the world (scoreboard)
	&"AccentButton": &"Button",  ## the screen's main action (Start, Host)
	&"SubTabs": &"TabContainer",  ## tabs inside a tab (Settings > Video > Display | Graphics)
}

static var installed: bool = false
static var _theme: Theme


## Merges the theme into the default theme (once). Call before any screen is built.
static func install() -> void:
	if installed:
		return
	installed = true
	ThemeDB.get_default_theme().merge_with(build())


## The whole theme (built once).
static func build() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	_theme = t
	t.default_font = FONT
	t.default_font_size = 20
	for v: StringName in VARIATIONS:
		t.set_type_variation(v, VARIATIONS[v])

	# Panels
	var panel: SteelBox = plate(PANEL, 20)
	for type: StringName in [&"Panel", &"PanelContainer"]:
		t.set_stylebox(&"panel", type, panel)
	t.set_stylebox(&"panel", &"HudPanel", plate(PANEL, 14))

	# Labels
	t.set_color(&"font_color", &"Label", TEXT)
	t.set_color(&"font_shadow_color", &"Label", Color(0, 0, 0, 0))
	t.set_constant(&"outline_size", &"Label", 0)
	t.set_font(&"font", &"TitleLabel", FONT_BOLD)
	t.set_font_size(&"font_size", &"TitleLabel", 72)
	t.set_font(&"font", &"HeaderLabel", FONT_SEMIBOLD)
	t.set_font_size(&"font_size", &"HeaderLabel", 30)
	t.set_font(&"font", &"SectionLabel", FONT_SEMIBOLD)
	t.set_font_size(&"font_size", &"SectionLabel", 16)
	t.set_color(&"font_color", &"SectionLabel", ACCENT)
	t.set_color(&"font_color", &"MutedLabel", MUTED)
	t.set_font_size(&"font_size", &"MutedLabel", 18)
	t.set_font(&"font", &"HudLabel", FONT_SEMIBOLD)
	t.set_color(&"font_shadow_color", &"HudLabel", Color(0, 0, 0, 0.65))
	t.set_constant(&"shadow_offset_x", &"HudLabel", 0)
	t.set_constant(&"shadow_offset_y", &"HudLabel", 2)
	t.set_constant(&"shadow_outline_size", &"HudLabel", 6)

	# Buttons (toggle buttons show amber while pressed: the picked option)
	_button(t, &"Button", SURFACE, TEXT)
	_button(t, &"AccentButton", ACCENT, ON_ACCENT)
	for type: StringName in [&"OptionButton", &"ColorPickerButton", &"MenuButton"]:
		_button(t, type, SURFACE, TEXT)
	t.set_color(&"font_color", &"LinkButton", ACCENT)

	# Fields
	for type: StringName in [&"LineEdit", &"TextEdit"]:
		t.set_stylebox(&"normal", type, box(Color(0, 0, 0, 0.35), LINE, 1, 0, 10, 6))
		t.set_stylebox(&"focus", type, box(Color(0, 0, 0, 0), ACCENT, 1, 0, 10, 6, false))
		t.set_stylebox(&"read_only", type, box(Color(0, 0, 0, 0.2), Color(1, 1, 1, 0.05), 1, 0, 10, 6))
		t.set_color(&"font_color", type, TEXT)
		t.set_color(&"font_placeholder_color", type, Color(MUTED, 0.7))
		t.set_color(&"caret_color", type, ACCENT)
		t.set_color(&"selection_color", type, Color(ACCENT, 0.35))

	# Check boxes and sliders
	for type: StringName in [&"CheckBox", &"CheckButton"]:
		for s: StringName in [&"normal", &"pressed", &"hover", &"hover_pressed", &"focus", &"disabled"]:
			t.set_stylebox(s, type, StyleBoxEmpty.new())
		t.set_color(&"font_color", type, TEXT)
		t.set_color(&"font_hover_color", type, Color.WHITE)
		t.set_color(&"font_pressed_color", type, TEXT)
		t.set_color(&"font_hover_pressed_color", type, Color.WHITE)
	t.set_icon(&"unchecked", &"CheckBox", _check_icon(false, true))
	t.set_icon(&"checked", &"CheckBox", _check_icon(true, true))
	t.set_icon(&"unchecked_disabled", &"CheckBox", _check_icon(false, false))
	t.set_icon(&"checked_disabled", &"CheckBox", _check_icon(true, false))
	var track: StyleBoxFlat = box(Color(1, 1, 1, 0.12), Color(0, 0, 0, 0), 0, 0)
	track.content_margin_top = 2.0
	track.content_margin_bottom = 2.0
	var filled: StyleBoxFlat = box(ACCENT, Color(0, 0, 0, 0), 0, 0)
	filled.content_margin_top = 2.0
	filled.content_margin_bottom = 2.0
	t.set_stylebox(&"slider", &"HSlider", track)
	t.set_stylebox(&"grabber_area", &"HSlider", filled)
	t.set_stylebox(&"grabber_area_highlight", &"HSlider", filled)
	t.set_icon(&"grabber", &"HSlider", _grabber(TEXT))
	t.set_icon(&"grabber_highlight", &"HSlider", _grabber(ACCENT))
	t.set_icon(&"grabber_disabled", &"HSlider", _grabber(Color(MUTED, 0.5)))

	# Bars
	t.set_stylebox(&"background", &"ProgressBar", box(Color(1, 1, 1, 0.1), Color(0, 0, 0, 0), 0, 0))
	t.set_stylebox(&"fill", &"ProgressBar", box(ACCENT, Color(0, 0, 0, 0), 0, 0))
	t.set_color(&"font_color", &"ProgressBar", TEXT)

	# Tabs: plain text, an amber underline on the open one
	for type: StringName in [&"TabContainer", &"TabBar"]:
		t.set_stylebox(&"tab_selected", type, _underline(ACCENT))
		t.set_stylebox(&"tab_hovered", type, _underline(Color(1, 1, 1, 0.25)))
		t.set_stylebox(&"tab_unselected", type, _underline(Color(0, 0, 0, 0)))
		t.set_stylebox(&"tab_focus", type, StyleBoxEmpty.new())
		t.set_color(&"font_selected_color", type, TEXT)
		t.set_color(&"font_hovered_color", type, TEXT)
		t.set_color(&"font_unselected_color", type, MUTED)
		t.set_font(&"font", type, FONT_SEMIBOLD)
		t.set_font_size(&"font_size", type, 22)
	t.set_stylebox(&"panel", &"TabContainer", box(Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0, 0, 0, 12))
	t.set_stylebox(&"tabbar_background", &"TabContainer", _underline(LINE, 1))
	t.set_font_size(&"font_size", &"SubTabs", 18)
	t.set_font(&"font", &"SubTabs", FONT)
	# Sub-tabs sit right under the main tabs, lined up with them (same side padding), with less height.
	for st: Array in [[&"tab_selected", ACCENT], [&"tab_hovered", Color(1, 1, 1, 0.25)], [&"tab_unselected", Color(0, 0, 0, 0)]]:
		var u: StyleBoxFlat = _underline(st[1] as Color)
		u.content_margin_top = 0
		u.content_margin_bottom = 4
		t.set_stylebox(st[0] as StringName, &"SubTabs", u)
	var line: StyleBoxFlat = _underline(LINE, 1)
	line.content_margin_top = 0
	t.set_stylebox(&"tabbar_background", &"SubTabs", line)
	var sp: StyleBoxEmpty = StyleBoxEmpty.new()
	sp.content_margin_top = 10
	t.set_stylebox(&"panel", &"SubTabs", sp)

	# Scroll bars: thin
	for type: StringName in [&"VScrollBar", &"HScrollBar"]:
		t.set_stylebox(&"scroll", type, box(Color(1, 1, 1, 0.04), Color(0, 0, 0, 0), 0, 3))
		t.set_stylebox(&"grabber", type, box(Color(1, 1, 1, 0.22), Color(0, 0, 0, 0), 0, 3))
		t.set_stylebox(&"grabber_highlight", type, box(Color(1, 1, 1, 0.4), Color(0, 0, 0, 0), 0, 3))
		t.set_stylebox(&"grabber_pressed", type, box(ACCENT, Color(0, 0, 0, 0), 0, 3))

	# Popups, dialogs, tooltips
	var solid: SteelBox = plate(SOLID, 16)
	t.set_stylebox(&"panel", &"PopupMenu", plate(SOLID, 6))
	t.set_stylebox(&"hover", &"PopupMenu", box(Color(ACCENT, 0.16), Color(0, 0, 0, 0), 0, 0))
	t.set_color(&"font_color", &"PopupMenu", TEXT)
	t.set_color(&"font_hover_color", &"PopupMenu", ACCENT)
	for type: StringName in [&"AcceptDialog", &"ConfirmationDialog"]:
		t.set_stylebox(&"panel", type, solid)
	t.set_stylebox(&"embedded_border", &"Window", box(SOLID, LINE, 1, 0))
	t.set_stylebox(&"embedded_unfocused_border", &"Window", box(SOLID, LINE, 1, 0))
	t.set_color(&"title_color", &"Window", TEXT)
	t.set_font(&"title_font", &"Window", FONT_SEMIBOLD)
	t.set_stylebox(&"panel", &"TooltipPanel", plate(SOLID, 8, 4.0))
	t.set_color(&"font_color", &"TooltipLabel", TEXT)

	for type: StringName in [&"VBoxContainer", &"HBoxContainer"]:
		t.set_constant(&"separation", type, 8)
	return t


## A scuffed steel plate: fill, padding all round, how much the two corners are cut. Panels use it;
## flat bits inside them (fields, bars, swatches) use box().
static func plate(fill: Color, pad: int = 0, cut: float = 10.0) -> SteelBox:
	var s := SteelBox.new()
	s.fill = fill
	s.edge = LINE
	s.cut = cut
	s.content_margin_left = pad
	s.content_margin_right = pad
	s.content_margin_top = pad
	s.content_margin_bottom = pad
	return s


static func _button_plate(fill: Color) -> SteelBox:
	var s: SteelBox = plate(fill, 0, 7.0)
	s.wear = 0.5
	s.content_margin_left = 18.0
	s.content_margin_right = 18.0
	s.content_margin_top = 9.0
	s.content_margin_bottom = 9.0
	return s


## A flat box: fill, border (width), padding all round (or horizontal / vertical), small corners.
static func box(fill: Color, border: Color, border_w: int, pad: int, pad_h: int = -1, pad_v: int = -1, draw_center: bool = true) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.draw_center = draw_center
	s.border_color = border
	s.set_border_width_all(border_w)
	s.set_corner_radius_all(RADIUS)
	s.content_margin_left = float(pad_h if pad_h >= 0 else pad)
	s.content_margin_right = float(pad_h if pad_h >= 0 else pad)
	s.content_margin_top = float(pad_v if pad_v >= 0 else pad)
	s.content_margin_bottom = float(pad_v if pad_v >= 0 else pad)
	s.anti_aliasing = false
	return s


static func _button(t: Theme, type: StringName, fill: Color, text: Color) -> void:
	var main: bool = fill == ACCENT
	var normal: SteelBox = _button_plate(fill)
	var hover: SteelBox = _button_plate(fill.lightened(0.15))
	hover.edge = Color(ACCENT, 0.8) if not main else LINE
	if not main:
		hover.accent = ACCENT
	var pressed: SteelBox = _button_plate(ACCENT.darkened(0.15) if main else ACCENT)
	var hover_pressed: SteelBox = _button_plate(ACCENT.lightened(0.12))
	var disabled: SteelBox = _button_plate(Color(fill.darkened(0.45).lerp(SURFACE, 0.6 if main else 0.0), 0.6))
	disabled.edge = Color(LINE, 0.15)
	disabled.wear = 0.0
	var focus: SteelBox = _button_plate(Color(0, 0, 0, 0))
	focus.edge = Color(ACCENT, 0.8)
	focus.wear = 0.0
	t.set_stylebox(&"normal", type, normal)
	t.set_stylebox(&"hover", type, hover)
	t.set_stylebox(&"pressed", type, pressed)
	t.set_stylebox(&"hover_pressed", type, hover_pressed)
	t.set_stylebox(&"disabled", type, disabled)
	t.set_stylebox(&"focus", type, focus)
	t.set_font(&"font", type, FONT_SEMIBOLD)
	t.set_font_size(&"font_size", type, 20)
	t.set_color(&"font_color", type, text)
	t.set_color(&"font_hover_color", type, Color.WHITE if not main else text)
	t.set_color(&"font_focus_color", type, text)
	t.set_color(&"font_pressed_color", type, ON_ACCENT)
	t.set_color(&"font_hover_pressed_color", type, ON_ACCENT)
	t.set_color(&"font_disabled_color", type, Color(MUTED, 0.55))
	t.set_color(&"icon_normal_color", type, text)


## A tab: no fill, a line under it.
static func _underline(c: Color, w: int = 2) -> StyleBoxFlat:
	var s: StyleBoxFlat = box(Color(0, 0, 0, 0), c, 0, 0, 14, 8)
	s.border_width_bottom = w
	s.set_corner_radius_all(0)
	return s


## A square check box: a hairline frame, amber filled with a dark tick when on.
static func _check_icon(ticked: bool, enabled: bool) -> ImageTexture:
	const S: int = 20
	var img := Image.create_empty(S, S, false, Image.FORMAT_RGBA8)
	var a: float = 1.0 if enabled else 0.45
	if ticked:
		img.fill_rect(Rect2i(1, 1, S - 2, S - 2), Color(ACCENT, a))
		for i: int in 5:  # the tick: a short stroke down, a long one up
			img.fill_rect(Rect2i(5 + i, 9 + i, 2, 2), ON_ACCENT)
		for i: int in 7:
			img.fill_rect(Rect2i(9 + i, 12 - i, 2, 2), ON_ACCENT)
	else:
		var rim := Color(1, 1, 1, 0.35 * a)
		img.fill_rect(Rect2i(1, 1, S - 2, 1), rim)
		img.fill_rect(Rect2i(1, S - 2, S - 2, 1), rim)
		img.fill_rect(Rect2i(1, 1, 1, S - 2), rim)
		img.fill_rect(Rect2i(S - 2, 1, 1, S - 2), rim)
		img.fill_rect(Rect2i(2, 2, S - 4, S - 4), Color(0, 0, 0, 0.3 * a))
	return ImageTexture.create_from_image(img)


## A slim upright slider grabber.
static func _grabber(c: Color) -> ImageTexture:
	var img := Image.create_empty(8, 18, false, Image.FORMAT_RGBA8)
	img.fill_rect(Rect2i(0, 0, 8, 18), Color(0, 0, 0, 0.6))
	img.fill_rect(Rect2i(1, 1, 6, 16), c)
	return ImageTexture.create_from_image(img)


## A label in the HUD's font with a shadow (for code-built HUD text).
static func hud_label(text: String, size: int, color: Color = TEXT) -> Label:
	var l := Label.new()
	l.text = text
	l.theme_type_variation = &"HudLabel"
	l.add_theme_font_size_override(&"font_size", size)
	l.add_theme_color_override(&"font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l
