shader_type spatial;
// The sniper scope's eyepiece: the scope camera's picture in a round lens, a dark rim and a
// reticle (crosshair lines thickening towards the edge, a centre dot). ViewModel sets `view`.
render_mode unshaded, cull_back, depth_draw_opaque;

uniform sampler2D view : source_color, filter_linear;
uniform vec4 reticle : source_color = vec4(0.02, 0.02, 0.02, 1.0);

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	if (r > 1.0) {
		discard;
	}
	vec3 col = texture(view, UV).rgb;
	// Dark rim: the tube's shadow at the edge of the eyepiece.
	col *= 1.0 - smoothstep(0.78, 1.0, r);
	// Reticle: thin lines near the centre, thick posts beyond half the radius, a centre dot.
	float thin = 0.006;
	float thick = r > 0.5 ? 0.025 : thin;
	bool line_x = abs(p.y) < thick && abs(p.x) > 0.04;
	bool line_y = abs(p.x) < thick && abs(p.y) > 0.04;
	bool dot = r < 0.012;
	if (line_x || line_y || dot) {
		col = reticle.rgb;
	}
	ALBEDO = col;
}
