class_name DamageIndicator
extends Control
## Red arcs around the crosshair pointing at whoever just hurt you, drawn relative to where you
## face (up = in front, down = behind). Ported from TagRush damage_indicator.gd.

const SHOW_TIME: float = 2.2
const FADE_TIME: float = 0.6
const RADIUS: float = 120.0
const HALF_ARC: float = deg_to_rad(20.0)
const WIDTH: float = 7.0
const MAX_ARCS: int = 4
const COLOR := Color(0.95, 0.12, 0.08)

## Screen angle (radians, 0 = right, -PI/2 = up) of the newest hit.
var last_angle: float = 0.0

var _player: Player
var _hits: Array[Dictionary] = []  ## {"pos": Vector3, "t": float}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func bind(player: Player) -> void:
	_player = player
	_hits.clear()


## You were hit by something at `from_pos`.
func hit_from(from_pos: Vector3) -> void:
	_hits.append({"pos": from_pos, "t": SHOW_TIME})
	if _hits.size() > MAX_ARCS:
		_hits.remove_at(0)
	last_angle = angle_to(from_pos)
	queue_redraw()


## Screen angle towards `from_pos` as seen from the player's position and facing.
func angle_to(from_pos: Vector3) -> float:
	if _player == null:
		return -PI * 0.5
	var basis := Basis(Vector3.UP, _player.input.yaw)
	var d: Vector3 = from_pos - _player.global_position
	return atan2(basis.x.dot(d), -basis.z.dot(d)) - PI * 0.5


func active_count() -> int:
	return _hits.size()


func _process(delta: float) -> void:
	if _hits.is_empty():
		return
	for i: int in range(_hits.size() - 1, -1, -1):
		_hits[i]["t"] = (_hits[i]["t"] as float) - delta
		if (_hits[i]["t"] as float) <= 0.0:
			_hits.remove_at(i)
	queue_redraw()


func _draw() -> void:
	var c: Vector2 = size * 0.5
	for h: Dictionary in _hits:
		var a: float = angle_to(h["pos"] as Vector3)
		var col: Color = COLOR
		col.a = 0.85 * clampf((h["t"] as float) / FADE_TIME, 0.0, 1.0)
		draw_arc(c, RADIUS, a - HALF_ARC, a + HALF_ARC, 24, col, WIDTH, true)
		var dir := Vector2(cos(a), sin(a))
		var side := Vector2(-dir.y, dir.x)
		var tip: Vector2 = c + dir * (RADIUS + WIDTH + 9.0)
		var base: Vector2 = c + dir * (RADIUS + WIDTH * 0.5)
		draw_colored_polygon(PackedVector2Array([tip, base + side * 8.0, base - side * 8.0]), col)
