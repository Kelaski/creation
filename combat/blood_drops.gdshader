shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
// Blood in the air (Gore's "Drops"), flown here instead of by the script: each instance's transform
// holds how it was thrown, not where it is. Column 0: its velocity (m/s). Column 1: its size (m), when
// it was thrown and when it lands (s, on Gore's clock). Origin: where from. Drawn as a ball stretched
// along its flight.

uniform vec3 color : source_color = vec3(0.55, 0.02, 0.03);
uniform float now = 0.0;
uniform float gravity = 13.0;

void vertex() {
	float size = MODEL_MATRIX[1].x;
	float t = now - MODEL_MATRIX[1].y;
	if (now >= MODEL_MATRIX[1].z) {
		size = 0.0;
	}
	t = max(t, 0.0);
	vec3 v = MODEL_MATRIX[0].xyz - vec3(0.0, gravity * t, 0.0);
	vec3 at = MODEL_MATRIX[3].xyz + MODEL_MATRIX[0].xyz * t - vec3(0.0, 0.5 * gravity * t * t, 0.0);
	float speed = length(v);
	vec3 along = speed > 0.01 ? v / speed : vec3(0.0, 1.0, 0.0);
	vec3 side = normalize(cross(along, abs(along.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0)));
	mat3 turn = mat3(side, along, cross(side, along));
	float stretch = 1.0 + min(speed * 0.22, 2.2);
	VERTEX = (VIEW_MATRIX * vec4(at + turn * (VERTEX * vec3(1.0, stretch, 1.0)) * size, 1.0)).xyz;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (turn * (NORMAL / vec3(1.0, stretch, 1.0))));
}

void fragment() {
	ALBEDO = color;
	ROUGHNESS = 0.2;
}
