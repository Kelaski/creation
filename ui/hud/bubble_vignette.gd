class_name BubbleVignette
extends ColorRect
## Your own Bubble on your screen (docs/decisions/2026-12-04-hud-sounds-minimap.md): while it's up,
## a soft vignette round the edges in the bubble's colour (PlayerVisuals.BUBBLE_COLOR), brightening
## for a moment on each hit (PlayerVisuals.bubble_flash). Fades in and out over FADE_TIME. Reads
## the player's rewound Bubble time only: nothing here is state.

const FADE_TIME: float = 0.2
const EDGE_ALPHA: float = 0.42  ## at the screen's corners
const FLASH_ALPHA: float = 0.3  ## added on a hit
const SHADER_CODE: String = """
shader_type canvas_item;
uniform vec4 tint : source_color;
uniform float edge = 0.42;
void fragment() {
	vec2 d = (UV - 0.5) * vec2(1.6, 1.0);
	float v = smoothstep(0.35, 0.95, length(d));
	COLOR = vec4(tint.rgb, v * edge * tint.a);
}
"""

var _player: Player
var _strength: float = 0.0  ## 0 gone .. 1 fully shown


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sh := Shader.new()
	sh.code = SHADER_CODE
	var m := ShaderMaterial.new()
	m.shader = sh
	material = m
	visible = false


func bind(p: Player) -> void:
	_player = p
	_strength = 0.0


## How much of the vignette shows (0..1).
func strength() -> float:
	return _strength


func color() -> Color:
	return PlayerVisuals.BUBBLE_COLOR


func _process(delta: float) -> void:
	var up: bool = _player != null and is_instance_valid(_player) and _player.slots.bubble_t > 0.0 and _player.life.alive
	_strength = move_toward(_strength, 1.0 if up else 0.0, delta / FADE_TIME)
	visible = _strength > 0.0
	if not visible:
		return
	var flash: float = _player.visuals.bubble_flash() if is_instance_valid(_player) else 0.0
	var m := material as ShaderMaterial
	m.set_shader_parameter(&"tint", Color(color(), _strength))
	m.set_shader_parameter(&"edge", EDGE_ALPHA + FLASH_ALPHA * flash)
