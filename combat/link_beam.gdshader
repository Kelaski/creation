// Interlink's tether (docs/decisions/2026-12-05-ability-effects.md): a glowing gold cord between
// two linked teammates with beads of light running from the user to the partner. `sharing` (0..1)
// is 1 within the link's reach (damage and healing shared) and fades it to a dim, slow cord past it.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0, 0.78, 0.3, 1.0);
uniform float sharing = 1.0;
uniform float length_m = 1.0;  // the cord's length now, so beads keep their spacing
uniform float strength = 1.0;  // 0..1: fades the cord in and out

void fragment() {
	// UV.y runs along the cord (0 at the user); the side facing you is its bright core.
	float core = smoothstep(0.0, 0.8, abs(dot(NORMAL, VIEW)));
	float along = UV.y * length_m;
	float beads = smoothstep(0.75, 1.0, sin(along * 2.2 - TIME * mix(2.0, 9.0, sharing)) * 0.5 + 0.5);
	float glow = core * (0.35 + 0.65 * sharing) + beads * sharing * 0.9;
	ALBEDO = tint.rgb * glow * strength;
}
