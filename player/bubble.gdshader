// The Bubble shield (docs/decisions/2026-12-04-ability-models.md): a cartoon soap bubble, nearly
// clear in the middle with a banded cyan rim, a soft white glint, and a white flash on each hit
// (PlayerVisuals sets `flash` from 1 down to 0).
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.35, 0.9, 1.0, 1.0);
uniform float base_alpha = 0.06;
uniform float rim_alpha = 0.75;
uniform float rim_power = 2.2;
uniform float flash = 0.0;

void fragment() {
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = pow(1.0 - facing, rim_power);
	rim = smoothstep(0.3, 0.38, rim) * 0.55 + rim * 0.45;  // a cartoon band on a soft falloff
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float glint = smoothstep(0.9, 0.93, dot(n, normalize(vec3(-0.45, 0.75, 0.5))));
	ALBEDO = mix(tint.rgb, vec3(1.0), clamp(flash * 0.8 + glint, 0.0, 1.0));
	ALPHA = clamp(base_alpha + rim * rim_alpha + flash * 0.3 + glint * 0.55, 0.0, 1.0);
}
