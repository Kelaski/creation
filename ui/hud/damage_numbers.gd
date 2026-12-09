class_name DamageNumbers
extends Control
## Floating damage numbers for your hits: they appear over the victim (or by the crosshair if the
## victim's position isn't known), rise and fade. Yellow for headshots, red for kills.

const LIFE: float = 0.9
const RISE: float = 70.0  ## px over the life
const HEAD_OFFSET: Vector3 = Vector3(0, 1.9, 0)  ## above the victim's feet

@export var font_size: int = 7
@export var body_color: Color = Color(1, 1, 1)
@export var head_color: Color = Color(1, 0.85, 0.2)
@export var kill_color: Color = Color(1, 0.3, 0.25)

var _ages: Dictionary[Label, float] = {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## `world_pos` is the victim's feet; pass `has_pos` false when it isn't known.
func spawn(amount: float, head: bool, kill: bool, world_pos: Vector3 = Vector3.ZERO, has_pos: bool = false) -> void:
	var l := Label.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.text = str(roundi(amount))
	var k: float = GameSettings.damage_number_size
	l.add_theme_font_size_override("font_size", roundi((font_size + (1 if head else 0)) * k))
	l.add_theme_constant_override("outline_size", roundi(2.0 * k))
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_color_override("font_color", kill_color if kill else (head_color if head else body_color))
	var at: Vector2 = size * 0.5 + Vector2(randf_range(24.0, 64.0), randf_range(-40.0, -10.0))
	var cam: Camera3D = get_viewport().get_camera_3d() if is_inside_tree() else null
	if has_pos and cam != null and not cam.is_position_behind(world_pos + HEAD_OFFSET):
		at = cam.unproject_position(world_pos + HEAD_OFFSET) + Vector2(randf_range(-20.0, 20.0), 0.0)
	l.position = at
	l.set_meta(&"start", at)
	add_child(l)
	_ages[l] = 0.0


func count() -> int:
	return get_child_count()


func _process(delta: float) -> void:
	for l: Label in _ages.keys():
		var age: float = _ages[l] + delta
		if age >= LIFE:
			_ages.erase(l)
			remove_child(l)
			l.queue_free()
			continue
		_ages[l] = age
		var k: float = age / LIFE
		l.position = (l.get_meta(&"start") as Vector2) + Vector2(0.0, -RISE * k)
		l.modulate.a = 1.0 - k * k
