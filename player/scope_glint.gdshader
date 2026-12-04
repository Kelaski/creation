shader_type spatial;
// ScopeGlint: a four-point star facing the camera, at the front of a scoped gun. Bright only
// from in front of the scope (looking down it), sized up with distance so it reads far away.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;

uniform vec4 color : source_color = vec4(1.0, 0.96, 0.82, 1.0);
uniform float intensity = 2.2;
uniform float min_size = 0.35;  // m: the quad's size up close
uniform float size_per_m = 0.16;  // m of quad per m away
uniform float max_size = 16.0;
uniform float face_min = 0.82;  // cos of the widest angle off the scope's axis that still glints (ScopeGlint.FACE_MIN)
uniform float pull = 0.2;  // m toward the camera, so the gun's own body never covers it

varying float v_face;

void vertex() {
	vec3 center = MODEL_MATRIX[3].xyz;
	vec3 fwd = normalize(-MODEL_MATRIX[2].xyz);
	vec3 to_cam = INV_VIEW_MATRIX[3].xyz - center;
	float dist = max(length(to_cam), 0.001);
	vec3 dir = to_cam / dist;
	v_face = smoothstep(face_min, 1.0, dot(fwd, dir));
	float s = clamp(dist * size_per_m, min_size, max_size);
	vec3 world = center + dir * pull + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * s;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r2 = dot(p, p);
	float core = exp(-r2 * 12.0);
	float halo = exp(-r2 * 5.0) * 0.25;
	float streaks = exp(-abs(p.y) * 45.0) * max(1.0 - abs(p.x), 0.0)
			+ exp(-abs(p.x) * 45.0) * max(1.0 - abs(p.y), 0.0);
	float twinkle = 0.85 + 0.15 * sin(TIME * 9.0);
	float a = (core + halo + streaks * 0.7) * v_face * twinkle;
	ALBEDO = color.rgb * a * intensity;
	ALPHA = clamp(a, 0.0, 1.0);
}
