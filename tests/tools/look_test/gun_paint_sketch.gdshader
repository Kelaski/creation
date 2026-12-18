shader_type spatial;
// Sketch only: the weapon cartoon shader in a few strengths, for keter to pick from
// (gun_sketch.gd; docs/decisions/2026-12-13-art-direction.md, look 4).
render_mode blend_mix, depth_draw_opaque, cull_back;

uniform float roughness = 0.8;
uniform float metal = 0.0;       // 1 on the steel parts: they get the painted highlight
uniform float toon = 1.0;        // 0: plain light
uniform float edge = 0.08;       // half width of the blend between the shadow and the lit side
uniform float at = 0.08;         // where it sits (dot of normal and light)
uniform float hi_band = 0.18;    // extra light on faces turned to the lamp
uniform float shade_tint = 0.0;  // how far the shadow side goes to cool violet
uniform float rim = 0.35;
uniform float rim_pow = 3.5;
uniform float gloss = 0.0;       // painted highlight strength
uniform float gloss_at = 0.93;
uniform float sat = 1.0;

void fragment() {
	vec3 c = COLOR.rgb;
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	c = max(mix(vec3(l), c, sat), vec3(0.0));
	ALBEDO = c;
	ROUGHNESS = roughness;
	// The side turned from the sun still gets the sky: a cool tint there, by how far it faces down.
	float up = (inverse(VIEW_MATRIX) * vec4(NORMAL, 0.0)).y;
	EMISSION = c * vec3(0.30, 0.26, 0.62) * shade_tint * (0.6 - 0.4 * up);
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_pow);
	EMISSION += rim * 0.35 * toon * smoothstep(0.35, 0.6, f) * mix(vec3(0.55, 0.65, 0.85), c, 0.35) * smoothstep(-0.4, 0.5, up) * step(0.4, rim);
	SPECULAR = mix(0.5, 0.15, toon);
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float band = smoothstep(at - edge, at + edge, ndl) * (1.0 - hi_band) + smoothstep(0.67 - edge * 0.6, 0.67 + edge * 0.6, ndl) * hi_band;
	float d = mix(clamp(ndl, 0.0, 1.0), band, toon);
	DIFFUSE_LIGHT += d * ATTENUATION * LIGHT_COLOR / PI;
	float r = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_pow) * smoothstep(-0.1, 0.4, ndl);
	float h = clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0);
	float g = smoothstep(gloss_at - 0.02, gloss_at + 0.02, h) * gloss * mix(0.25, 1.0, metal);
	SPECULAR_LIGHT += (r * rim * toon + g) * ATTENUATION * LIGHT_COLOR / PI;
}
