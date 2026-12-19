shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
// Scraps thrown out: column 0: velocity (m/s); column 1: size (m), when it lands and its life (s);
// column 2: the axis it tumbles about, as long as its spin (rad/s). COLOR.a: how long it glows hot (s).

instance uniform float age = 0.0;
uniform float gravity = 14.0;
varying float hot;

void vertex() {
	float land = MODEL_MATRIX[1].y;
	float life = MODEL_MATRIX[1].z;
	float t = min(age, land);
	vec3 at = MODEL_MATRIX[3].xyz + MODEL_MATRIX[0].xyz * t - vec3(0.0, 0.5 * gravity * t * t, 0.0);
	float size = MODEL_MATRIX[1].x * (1.0 - smoothstep(life - 0.5, life, age));
	float spin = length(MODEL_MATRIX[2].xyz);
	vec3 ax = MODEL_MATRIX[2].xyz / max(spin, 0.001);
	float a = spin * t;
	mat3 turn = mat3(1.0) * cos(a) + (1.0 - cos(a)) * outerProduct(ax, ax) + sin(a) * mat3(vec3(0.0, ax.z, -ax.y), vec3(-ax.z, 0.0, ax.x), vec3(ax.y, -ax.x, 0.0));
	VERTEX = (VIEW_MATRIX * vec4(at + turn * VERTEX * size, 1.0)).xyz;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (turn * NORMAL));
	hot = clamp(1.0 - age / max(COLOR.a * 2.0, 0.01), 0.0, 1.0);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.7;
	EMISSION = vec3(1.0, 0.28, 0.04) * hot * hot * 5.0;
}
