class_name PlayerTile
extends VBoxContainer
## One player in the free-for-all top bar: their picture (their Steam avatar, or a coloured tile
## with their initial), their kills under it, an underline when it's you, and dimmed while dead.
## Built in code; FfaBar makes and reorders them.

const SIZE: Vector2 = Vector2(30, 30)
const DEAD_ALPHA: float = 0.4
const ME_COLOR: Color = Color(1.0, 1.0, 1.0)

var peer_id: int = 0
var dead: bool = false
var picture: TextureRect
var fallback: ColorRect
var letter: Label
var kills_label: Label
var underline: ColorRect


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 1)
	var frame := Control.new()
	frame.custom_minimum_size = SIZE
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(frame)
	fallback = ColorRect.new()
	fallback.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fallback.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.add_child(fallback)
	letter = Label.new()
	letter.mouse_filter = Control.MOUSE_FILTER_IGNORE
	letter.set_anchors_preset(Control.PRESET_FULL_RECT)
	letter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	letter.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	letter.add_theme_font_size_override("font_size", 16)
	letter.add_theme_constant_override("outline_size", 4)
	frame.add_child(letter)
	picture = TextureRect.new()
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	picture.set_anchors_preset(Control.PRESET_FULL_RECT)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	frame.add_child(picture)
	kills_label = Label.new()
	kills_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	kills_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	kills_label.add_theme_font_size_override("font_size", 13)
	kills_label.add_theme_constant_override("outline_size", 4)
	add_child(kills_label)
	underline = ColorRect.new()
	underline.mouse_filter = Control.MOUSE_FILTER_IGNORE
	underline.custom_minimum_size = Vector2(SIZE.x, 2)
	underline.color = ME_COLOR
	add_child(underline)


## Fills the tile. `texture` null: the coloured tile with the name's initial.
func show_player(id: int, player_name: String, kills: int, is_me: bool, texture: Texture2D) -> void:
	peer_id = id
	kills_label.text = str(kills)
	underline.visible = is_me
	set_picture(texture)
	fallback.color = Avatars.fallback_color(id)
	letter.text = Avatars.initial(player_name)


func set_picture(texture: Texture2D) -> void:
	picture.texture = texture
	picture.visible = texture != null
	letter.visible = texture == null
	fallback.visible = texture == null


func set_dead(is_dead: bool) -> void:
	dead = is_dead
	modulate.a = DEAD_ALPHA if is_dead else 1.0
