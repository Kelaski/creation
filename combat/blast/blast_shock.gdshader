shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, unshaded, shadows_disabled;
// The pressure wave: a shell that bends what is behind its rim, with a faint pale edge.

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
instance uniform float age = 0.0;
instance uniform float strength = 1.0;
uniform float life = 0.22;

void fragment() {
	float k = clamp(age / life, 0.0, 1.0);
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = smoothstep(0.45, 0.85, f) * (1.0 - smoothstep(0.9, 1.0, f));
	float on = rim * (1.0 - k) * strength;
	vec3 c = textureLod(screen, SCREEN_UV - NORMAL.xy * vec2(1.0, -1.0) * 0.06 * on, 0.0).rgb;
	ALBEDO = c + vec3(1.0, 0.95, 0.88) * on * 0.22;
	ALPHA = smoothstep(0.0, 0.08, on);
}
