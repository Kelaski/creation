class_name GameTheme
extends RefCounted
## The cartoony warm-tan look (docs/decisions/2026-12-03-menu-restyle.md). `game_theme.tres` is
## merged into Godot's default theme once at startup, so every Control in the game gets it,
## including the screens and HUD under CanvasLayers (theme inheritance stops at a CanvasLayer).

const THEME: Theme = preload("res://ui/theme/game_theme.tres")
const FONT: FontFile = preload("res://assets/fonts/LilitaOne-Regular.ttf")

const CREAM: Color = Color("efe2c4")
const BROWN: Color = Color("3b2a1f")
const DARK: Color = Color("2b1d14")
const ORANGE: Color = Color("d9822b")
const GOLD: Color = Color("ffb347")
const TEXT: Color = Color("f3e6c8")
const RED: Color = Color("c8443a")
const BLUE: Color = Color("4a7fb5")
const GREEN: Color = Color("7fb34a")

## Theme type variations (base type each extends).
const VARIATIONS: Dictionary[StringName, StringName] = {
	&"TitleLabel": &"Label",
	&"HeaderLabel": &"Label",
	&"HudLabel": &"Label",
	&"HudPanel": &"PanelContainer",
}

static var installed: bool = false


## Merges the theme into the default theme (once). Call before any screen is built.
static func install() -> void:
	if installed:
		return
	installed = true
	for v: StringName in VARIATIONS:
		THEME.set_type_variation(v, VARIATIONS[v])
	THEME.set_icon(&"unchecked", &"CheckBox", _box_icon(false, true))
	THEME.set_icon(&"checked", &"CheckBox", _box_icon(true, true))
	THEME.set_icon(&"unchecked_disabled", &"CheckBox", _box_icon(false, false))
	THEME.set_icon(&"checked_disabled", &"CheckBox", _box_icon(true, false))
	var knob: ImageTexture = _knob_icon(ORANGE)
	THEME.set_icon(&"grabber", &"HSlider", knob)
	THEME.set_icon(&"grabber_highlight", &"HSlider", _knob_icon(GOLD))
	THEME.set_icon(&"grabber_disabled", &"HSlider", _knob_icon(Color(ORANGE, 0.5)))
	ThemeDB.get_default_theme().merge_with(THEME)


## A round slider knob with a brown rim.
static func _knob_icon(fill: Color) -> ImageTexture:
	const S: int = 22
	var img := Image.create_empty(S, S, false, Image.FORMAT_RGBA8)
	var c := Vector2(S, S) * 0.5
	for y: int in S:
		for x: int in S:
			var d: float = (Vector2(x, y) + Vector2(0.5, 0.5)).distance_to(c)
			if d <= S * 0.5 - 0.5:
				img.set_pixel(x, y, BROWN if d > S * 0.5 - 3.5 else fill)
	return ImageTexture.create_from_image(img)


## A chunky checkbox square: cream with a brown rim, an orange block when ticked.
static func _box_icon(ticked: bool, enabled: bool) -> ImageTexture:
	const S: int = 24
	var img := Image.create_empty(S, S, false, Image.FORMAT_RGBA8)
	var rim: Color = BROWN if enabled else Color(BROWN, 0.45)
	img.fill_rect(Rect2i(1, 1, S - 2, S - 2), rim)
	img.fill_rect(Rect2i(4, 4, S - 8, S - 8), Color("fff8e6") if enabled else Color(CREAM, 0.6))
	if ticked:
		img.fill_rect(Rect2i(7, 7, S - 14, S - 14), ORANGE if enabled else Color(ORANGE, 0.5))
	return ImageTexture.create_from_image(img)


## A label with the outlined display font (for code-built HUD and menu text).
static func display_label(text: String, size: int, color: Color = TEXT, outline: int = 8) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override(&"font", FONT)
	l.add_theme_font_size_override(&"font_size", size)
	l.add_theme_color_override(&"font_color", color)
	l.add_theme_color_override(&"font_outline_color", DARK)
	l.add_theme_constant_override(&"outline_size", outline)
	return l
