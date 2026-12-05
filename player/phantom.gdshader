// Phantom (docs/decisions/2026-12-05-ability-effects.md): drawn over a phasing player's body as a
// material_overlay. A cartoon ghost: a bright banded rim, soft bands drifting up the body, and the
// whole thing breathing. `stuck` (0..1) turns it into a warning red that throbs faster.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.45, 1.0, 0.75, 1.0);
uniform vec4 stuck_tint : source_color = vec4(1.0, 0.25, 0.2, 1.0);
uniform float stuck = 0.0;
uniform float strength = 1.0;  // 0..1: fades the whole effect in and out

varying vec3 v_world;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = pow(1.0 - facing, 2.0);
	rim = smoothstep(0.25, 0.32, rim) * 0.6 + rim * 0.4;  // a cartoon band on a soft falloff
	float speed = mix(1.2, 4.0, stuck);
	float bands = smoothstep(0.55, 0.9, sin(v_world.y * 9.0 - TIME * speed * 3.0) * 0.5 + 0.5);
	float breathe = 0.8 + 0.2 * sin(TIME * mix(4.0, 14.0, stuck));
	vec3 col = mix(tint.rgb, stuck_tint.rgb, stuck);
	ALBEDO = col * (rim * 1.1 + bands * 0.22 + 0.06) * breathe * strength;
}
