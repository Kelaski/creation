shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform, diffuse_lambert_wrap, specular_disabled;
// Cartoon fire and dust: round billows in flat bands of color that shrink away, leaving no smoke bank
// to hide anyone behind. Billboards flown here, not by the script. Each instance's transform
// holds how it was thrown: column 0 its velocity (m/s), column 1 its first size (m), birth and life (s),
// column 2 its last size, spin and rise (m/s). COLOR is its smoke, INSTANCE_CUSTOM seed, heat, drag and thickness.

uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float glow = 1.9;
instance uniform float age = 0.0;

varying flat vec4 info;  // seed, heat, life share, thickness
varying flat vec3 smoke;
varying float view_z;

void vertex() {
	float life = MODEL_MATRIX[1].z;
	float t = age - MODEL_MATRIX[1].y;
	float k = clamp(t / life, 0.0, 1.0);
	float drag = INSTANCE_CUSTOM.z;
	float size = mix(MODEL_MATRIX[1].x, MODEL_MATRIX[2].x, 1.0 - pow(1.0 - k, 3.0));
	size *= 1.0 - smoothstep(0.5, 1.0, k);
	if (t < 0.0 || t >= life) {
		size = 0.0;
	}
	t = max(t, 0.0);
	vec3 at = MODEL_MATRIX[3].xyz + MODEL_MATRIX[0].xyz * (1.0 - exp(-drag * t)) / drag + vec3(0.0, MODEL_MATRIX[2].z * t, 0.0);
	float a = INSTANCE_CUSTOM.x * 6.283 + MODEL_MATRIX[2].y * t;
	vec2 c = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xy * 2.0;
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz + vec3(c * size, 0.0);
	view_z = VERTEX.z;
	NORMAL = vec3(0.0, 0.0, 1.0);
	info = vec4(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.y, k, INSTANCE_CUSTOM.w);
	smoke = COLOR.rgb;
	TANGENT = vec3(cos(a), sin(a), 0.0);
	BINORMAL = vec3(-sin(a), cos(a), 0.0);
}

vec3 burn(float h) {  // red, orange, yellow, cream
	vec3 c = mix(vec3(0.62, 0.045, 0.01), vec3(1.0, 0.30, 0.02), smoothstep(0.24, 0.29, h));
	c = mix(c, vec3(1.0, 0.68, 0.10), smoothstep(0.52, 0.57, h));
	return mix(c, vec3(1.0, 0.94, 0.66), smoothstep(0.86, 0.91, h));
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float k = info.z;
	vec2 o = vec2(info.x * 7.3, info.x * 3.1);
	vec2 q = p * 0.13 + o;
	float w = texture(noise, q * 0.8 - vec2(0.0, k * 0.10)).r - 0.5;
	float n = texture(noise, q + vec2(w, -w) * 0.22 + vec2(0.0, k * 0.12)).r;
	float nx = texture(noise, q + vec2(w, -w) * 0.22 + vec2(0.02, k * 0.12)).r;
	float ny = texture(noise, q + vec2(w, -w) * 0.22 + vec2(0.0, k * 0.12 + 0.02)).r;
	float r = length(p);
	// Billows: the edge is eaten in by the noise, more and more as it ages.
	float body = 1.0 - r - (1.0 - n) * mix(0.34, 0.6, k);
	float h = info.y * (0.2 + 1.1 * n + 0.6 * (1.0 - r)) * exp(-k * 2.1) - k * 0.2;
	float fire = step(0.01, info.y);
	float a = smoothstep(0.0, mix(0.22, 0.05, fire), body) * info.w;
	a *= mix(1.0 - smoothstep(0.45, 1.0, k), smoothstep(0.0, 0.05, h), fire);  // burnt out: gone, not smoke
	float scene = texture(depth_tex, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, scene, 1.0);
	a *= clamp((view_z - v.z / v.w) / 0.35, 0.0, 1.0);
	a *= clamp((-view_z - 0.3) / 0.8, 0.0, 1.0);  // thins out right at the eye
	if (a < 0.004) {
		discard;
	}
	vec3 nl = vec3(p * 0.85 + vec2(n - nx, n - ny) * 5.0, 0.0);
	nl.z = sqrt(max(0.08, 1.0 - dot(nl.xy, nl.xy)));
	NORMAL = normalize(TANGENT * nl.x + BINORMAL * -nl.y + vec3(0.0, 0.0, 1.0) * nl.z);
	ALBEDO = smoke * (1.0 - fire);
	ROUGHNESS = 1.0;
	BACKLIGHT = smoke * 0.25;
	EMISSION = burn(h) * fire * glow * mix(0.55, 1.25, smoothstep(0.2, 1.0, h));
	ALPHA = a;
}
