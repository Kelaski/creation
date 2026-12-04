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
	label = Label.new()
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.text = BuildVersion.label_text(BuildVersion.current())
	label.add_theme_font_size_override(&"font_size", 12)
	label.add_theme_color_override(&"font_color", Color(GameTheme.TEXT, 0.55))
	label.add_theme_constant_override(&"outline_size", 3)
	label.add_theme_color_override(&"font_outline_color", Color(0, 0, 0, 0.6))
	label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	label.grow_vertical = Control.GROW_DIRECTION_BEGIN
	label.offset_left = MARGIN
	label.offset_bottom = -MARGIN * 0.5
	add_child(label)
