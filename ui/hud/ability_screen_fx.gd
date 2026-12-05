class_name AbilityScreenFx
extends ColorRect
## Your own Warp, Phantom and Hider on your screen (docs/decisions/2026-12-05-ability-effects.md),
## in each ability's color (AbilityFx):
## - Warp: a burst of violet speed lines out from the middle of the screen as you blink, gone in
##   WARP_TIME.
## - Phantom: a soft mint edge that wavers while you phase; red and throbbing while stuck inside
##   something (it hurts).
## - Hider: a faint smoky edge while you're hidden.
## Reads the player's rewound ability state only: nothing here is state. Made by PlayerHud, under
## everything else on it.

const FADE_TIME: float = 0.2
const WARP_TIME: float = 0.3
const SHADER_CODE: String = """
shader_type canvas_item;
uniform vec4 warp_tint : source_color;
uniform vec4 phantom_tint : source_color;
uniform vec4 stuck_tint : source_color;
uniform vec4 hider_tint : source_color;
uniform float warp = 0.0;      // 1 as you blink, fading to 0
uniform float phantom = 0.0;
uniform float stuck = 0.0;
uniform float hider = 0.0;

float hash(float n) { return fract(sin(n) * 43758.5453); }

void fragment() {
	vec2 d = (UV - 0.5) * vec2(1.6, 1.0);
	float r = length(d);
	float a = atan(d.y, d.x);
	vec4 col = vec4(0.0);
	// Phantom: an edge that wavers round the screen, throbbing red when stuck.
	float waver = 0.04 * sin(a * 7.0 + TIME * 3.0) + 0.03 * sin(a * 13.0 - TIME * 5.0);
	float edge = smoothstep(0.42 + waver, 0.98, r);
	float throb = mix(1.0, 0.75 + 0.25 * sin(TIME * 12.0), stuck);
	vec3 ph = mix(phantom_tint.rgb, stuck_tint.rgb, stuck);
	col = mix(col, vec4(ph, 1.0), edge * 0.45 * phantom * throb);
	// Hider: a soft smoky edge.
	float smoke = smoothstep(0.5, 1.05, r + 0.05 * sin(a * 5.0 + TIME * 0.7));
	col = mix(col, vec4(hider_tint.rgb, 1.0), smoke * 0.35 * hider);
	// Warp: speed lines bursting out from the middle.
	float seg = floor((a + 3.14159) / 6.28318 * 64.0);
	float line = step(0.55, hash(seg)) * smoothstep(0.15 + (1.0 - warp) * 0.5, 0.9, r);
	col = mix(col, vec4(warp_tint.rgb, 1.0), line * 0.55 * warp);
	col = mix(col, vec4(warp_tint.rgb, 1.0), smoothstep(0.3, 1.0, r) * 0.3 * warp);
	COLOR = col;
}
"""

var _player: Player
var _use_count: int = 0
var _warp: float = 0.0
var _phantom: float = 0.0
var _stuck: float = 0.0
var _hider: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sh := Shader.new()
	sh.code = SHADER_CODE
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter(&"warp_tint", AbilityFx.WARP_COLOR)
	m.set_shader_parameter(&"phantom_tint", AbilityFx.PHANTOM_COLOR)
	m.set_shader_parameter(&"stuck_tint", AbilityFx.PHANTOM_STUCK_COLOR)
	m.set_shader_parameter(&"hider_tint", AbilityFx.HIDER_COLOR)
	material = m
	visible = false


func bind(p: Player) -> void:
	_player = p
	_use_count = p.slots.active_use_count
	_warp = 0.0
	_phantom = 0.0
	_stuck = 0.0
	_hider = 0.0


## How much of each shows now (0..1): "warp", "phantom", "stuck", "hider".
func strength(kind: String) -> float:
	match kind:
		"warp":
			return _warp
		"phantom":
			return _phantom
		"stuck":
			return _stuck
		"hider":
			return _hider
	return 0.0


func _process(delta: float) -> void:
	update(delta)


## One frame (the checks call it directly).
func update(delta: float) -> void:
	var ok: bool = _player != null and is_instance_valid(_player)
	var alive: bool = ok and _player.life.alive
	var s: AbilitySlots = _player.slots if ok else null
	if ok and s.active_use_count > _use_count and s.active is WarpAbility and alive:
		_warp = 1.0
	if ok:
		_use_count = s.active_use_count
	_warp = maxf(0.0, _warp - delta / WARP_TIME)
	var phasing: bool = alive and s.phasing > 0.0
	_phantom = move_toward(_phantom, 1.0 if phasing else 0.0, delta / FADE_TIME)
	_stuck = move_toward(_stuck, 1.0 if phasing and s.phase_stuck else 0.0, delta / FADE_TIME)
	_hider = move_toward(_hider, 1.0 if alive and s.invis_t > 0.0 else 0.0, delta / FADE_TIME)
	visible = _warp > 0.0 or _phantom > 0.0 or _hider > 0.0
	if not visible:
		return
	var m := material as ShaderMaterial
	m.set_shader_parameter(&"warp", _warp)
	m.set_shader_parameter(&"phantom", _phantom)
	m.set_shader_parameter(&"stuck", _stuck)
	m.set_shader_parameter(&"hider", _hider)
