class_name VersionLabel
extends CanvasLayer
## This build's version in the bottom-left corner of every screen, menus and matches
## (BuildVersion: the release tag, or "dev build"). Small and faint; never takes a click.

const MARGIN: float = 6.0

var label: Label


func _init() -> void:
	name = "VersionLabel"
	layer = 60  # over the HUD and menus (DebugStats is 50)


func _ready() -> void:
	label = corner_text(BuildVersion.label_text(BuildVersion.current()), Control.PRESET_BOTTOM_LEFT)
	add_child(label)


## Small, faint text for a bottom corner of the screen (the main menu's studio credit uses it too).
static func corner_text(text: String, corner: Control.LayoutPreset) -> Label:
	var l := Label.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.text = text
	l.add_theme_font_size_override(&"font_size", 12)
	l.add_theme_color_override(&"font_color", Color(GameTheme.TEXT, 0.55))
	l.add_theme_constant_override(&"outline_size", 3)
	l.add_theme_color_override(&"font_outline_color", Color(0, 0, 0, 0.6))
	l.set_anchors_and_offsets_preset(corner)
	l.grow_vertical = Control.GROW_DIRECTION_BEGIN
	if corner == Control.PRESET_BOTTOM_RIGHT:
		l.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.offset_right = -MARGIN
	else:
		l.offset_left = MARGIN
	l.offset_bottom = -MARGIN * 0.5
	return l
