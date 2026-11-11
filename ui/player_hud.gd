class_name PlayerHud
extends CanvasLayer
## On-screen readout for your own player: horizontal speed (what movement tech builds up), with
## your top speed this life underneath. Reads the value every frame; it changes constantly.

## Speeds at or above this show in the "fast" colour (sprint is 7.4 m/s).
@export var fast_speed: float = 12.0
@export var normal_color: Color = Color(1, 1, 1)
@export var fast_color: Color = Color(1.0, 0.75, 0.3)

var _player: Player
var _peak: float = 0.0

@onready var _speed: Label = %Speed
@onready var _peak_label: Label = %Peak


func bind(player: Player) -> void:
	_player = player
	_peak = 0.0
	visible = true


func _ready() -> void:
	visible = false


func _process(_delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		return
	var v: Vector3 = _player.velocity
	var speed: float = Vector2(v.x, v.z).length()
	_peak = maxf(_peak, speed)
	_speed.text = "%.1f m/s" % speed
	_speed.modulate = fast_color if speed >= fast_speed else normal_color
	_peak_label.text = "top %.1f" % _peak
