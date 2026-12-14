shader_type spatial;
// Look test only (docs/decisions/2026-12-13-art-direction.md): a flat-painted surface drawn as it
// is now, with cartoon shading (two soft bands and a rim highlight), with painted wear (blotches,
// streaks, rust, chipped paint; procedural, a stand-in for wear the generators would bake), or both.
render_mode blend_mix, depth_draw_opaque, cull_back;

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D texture_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_vertex_color = false;
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform vec3 emission : source_color = vec3(0.0);
uniform float emission_energy = 0.0;
uniform float toon : hint_range(0.0, 1.0) = 0.0;
uniform float wear : hint_range(0.0, 1.0) = 0.0;
uniform float wear_scale = 1.0; // features per meter: about 1 for buildings and props, 14 for a gun
uniform vec3 grime_color : source_color = vec3(0.21, 0.18, 0.13);
uniform vec3 rust_color : source_color = vec3(0.3, 0.16, 0.08);

varying vec3 o_pos;
varying vec3 o_nrm;

#include "res://tests/tools/look_test/look_light.gdshaderinc"

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float vnoise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(hash31(i), hash31(i + vec3(1.0, 0.0, 0.0)), f.x);
	float b = mix(hash31(i + vec3(0.0, 1.0, 0.0)), hash31(i + vec3(1.0, 1.0, 0.0)), f.x);
	float c = mix(hash31(i + vec3(0.0, 0.0, 1.0)), hash31(i + vec3(1.0, 0.0, 1.0)), f.x);
	float d = mix(hash31(i + vec3(0.0, 1.0, 1.0)), hash31(i + vec3(1.0, 1.0, 1.0)), f.x);
	return mix(mix(a, b, f.y), mix(c, d, f.y), f.z);
}

float fbm(vec3 p) {
	return vnoise3(p) * 0.55 + vnoise3(p * 2.1 + 3.7) * 0.3 + vnoise3(p * 4.3 + 9.1) * 0.15;
}

void vertex() {
	o_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	o_nrm = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
	vec3 col = albedo.rgb * texture(texture_albedo, UV).rgb;
	if (use_vertex_color) {
		col *= COLOR.rgb;
	}
	float rough = roughness;
	if (wear > 0.0) {
		vec3 p = o_pos * wear_scale;
		float vert = 1.0 - smoothstep(0.5, 0.85, abs(o_nrm.y));
		float top = smoothstep(0.6, 0.95, o_nrm.y);
		// Uneven paint: big soft blotches of lighter and darker value.
		col *= mix(0.84, 1.1, fbm(p * 0.7));
		// Rain streaks running down upright faces.
		float streak = vnoise3(vec3(p.x * 3.2, p.y * 0.22, p.z * 3.2));
		col = mix(col, grime_color, smoothstep(0.52, 0.85, streak) * 0.4 * vert * wear);
		// Rust patches with a ragged edge.
		float r = fbm(p * 1.4 + 17.0) + (vnoise3(p * 9.0) - 0.5) * 0.12;
		float rust = smoothstep(0.66, 0.72, r);
		col = mix(col, rust_color * mix(0.7, 1.2, vnoise3(p * 6.0)), rust * 0.6 * wear);
		rough = mix(rough, 1.0, rust);
		// Chipped paint: small pale flecks, clustered.
		float chip = smoothstep(0.74, 0.8, vnoise3(p * 11.0)) * smoothstep(0.45, 0.65, fbm(p * 2.3 + 5.0));
		col = mix(col, col * 1.5 + 0.1, chip * 0.55 * wear * (1.0 - rust));
		// Dust and dirt settled on tops.
		col = mix(col, grime_color * 1.4, top * smoothstep(0.3, 0.7, fbm(p * 1.9 + 2.0)) * 0.45 * wear);
	}
	ALBEDO = col;
	ROUGHNESS = rough;
	METALLIC = metallic;
	EMISSION = emission * emission_energy;
}
