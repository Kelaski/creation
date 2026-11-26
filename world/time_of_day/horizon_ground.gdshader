shader_type spatial;
// Horizon ground: a patchwork of painted fields (hashed cells, each its own crop colour with
// furrow stripes), a grass apron next to the arena's outer ground, all lit by the sun and faded by
// the environment's depth fog. Visual only.

uniform vec3 apron : source_color = vec3(0.42, 0.5, 0.3);
uniform vec3 field_a : source_color = vec3(0.45, 0.55, 0.25);
uniform vec3 field_b : source_color = vec3(0.62, 0.6, 0.3);
uniform vec3 field_c : source_color = vec3(0.36, 0.47, 0.24);
uniform vec3 field_d : source_color = vec3(0.55, 0.45, 0.3);
uniform float apron_radius = 140.0;
uniform float apron_blend = 40.0;
uniform float cell = 70.0;

varying vec3 world_pos;

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// Slightly rotated grid so the fields don't line up with the streets.
	vec2 p = mat2(vec2(0.94, 0.34), vec2(-0.34, 0.94)) * world_pos.xz;
	vec2 c = floor(p / cell);
	float h = hash21(c);
	vec3 f = h < 0.25 ? field_a : (h < 0.5 ? field_b : (h < 0.75 ? field_c : field_d));
	f *= 0.9 + 0.2 * hash21(c + 13.0);
	// Furrows across each field, their direction per field.
	vec2 dir = hash21(c + 5.0) < 0.5 ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
	float fur = 0.5 + 0.5 * sin(dot(p, dir) * 1.2);
	f *= 0.93 + 0.07 * fur;
	// Hedgerows on the cell edges.
	vec2 e = abs(fract(p / cell) - 0.5);
	float hedge = smoothstep(0.485, 0.495, max(e.x, e.y));
	f = mix(f, field_c * 0.55, hedge);
	float r = length(world_pos.xz);
	ALBEDO = mix(apron, f, smoothstep(apron_radius, apron_radius + apron_blend, r));
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
}
