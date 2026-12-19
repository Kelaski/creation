shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, skip_vertex_transform;
// Sparks: ribbons stretched along their flight. Column 0: velocity (m/s); column 1: width (m), birth and
// life (s); column 2: drag, gravity and how long a stretch of its flight it shows (s).

instance uniform float age = 0.0;
uniform float glow = 7.0;

varying float left;

vec3 spot(vec3 from, vec3 v, float drag, float g, float t) {
	return from + v * (1.0 - exp(-drag * t)) / drag - vec3(0.0, 0.5 * g * t * t, 0.0);
}

void vertex() {
	float t = age - MODEL_MATRIX[1].y;
	float life = MODEL_MATRIX[1].z;
	float on = step(0.0, t) * step(t, life);
	t = clamp(t, 0.0, life);
	float back = max(t - MODEL_MATRIX[2].z, 0.0);
	vec3 a = (VIEW_MATRIX * vec4(spot(MODEL_MATRIX[3].xyz, MODEL_MATRIX[0].xyz, MODEL_MATRIX[2].x, MODEL_MATRIX[2].y, t), 1.0)).xyz;
	vec3 b = (VIEW_MATRIX * vec4(spot(MODEL_MATRIX[3].xyz, MODEL_MATRIX[0].xyz, MODEL_MATRIX[2].x, MODEL_MATRIX[2].y, back), 1.0)).xyz;
	float head = VERTEX.y + 0.5;
	vec3 at = mix(b, a, head);
	vec3 along = a - b;
	vec3 side = length(along) > 0.0001 ? normalize(cross(along, at)) : vec3(1.0, 0.0, 0.0);
	float width = max(MODEL_MATRIX[1].x, -at.z * 0.0011) * (1.0 - t / life * 0.6) * on;
	VERTEX = at + side * VERTEX.x * width * 2.0 * mix(0.25, 1.0, head);
	left = 1.0 - t / life;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	float across = 1.0 - abs(UV.x * 2.0 - 1.0);
	float heat = left * (1.0 - UV.y * 0.6);
	ALBEDO = mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.82, 0.48), heat) * glow * min(left * 2.5, 1.0);
	ALPHA = across * (1.0 - UV.y);
}
