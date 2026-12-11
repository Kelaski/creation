shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
// GPF: the arena ground -- patchy grass. World-space (x, z), so the Floor, the park lawn, the rim
// greens and the outer ground past the border all join up seamlessly.
// - Lawn: the ground is cut into lawn_cell-metre cells on a grid turned off the street axes; each
//   cell picks one of the three hand-painted lawns (a Texture2DArray layer), its own offset, a
//   mirror and a quarter turn by a hash, and blends into its neighbours across wavering
//   lawn_seam-wide seams (four samples, bilinear: the V3 dirty-wall approach laid flat), so no tile
//   repeat lines up.
// - Wear: a baked mask (wear_mask, one per arena: tests/tools/ground_wear_bake) says where people
//   walk -- kerbs, path edges, doors and the lines out of them, the foot of walls, round clutter,
//   spawns. Broken up by two octaves of noise, it brings in the trampled-grass layer, then bare
//   trodden earth, with ragged edges.
// - Tone: a large, slow value noise warms and darkens the lawn in broad drifts.
// - Zones (off unless zone_strength > 0): a baked mask (zone_mask: R gravel lot, G cracked hardpan,
//   B meadow; tests/tools/ground_wear_bake, from the arena's GroundZones nodes) says where the
//   lawn gives way to another ground. Each zone layer is sampled twice, at two turns and scales,
//   and the two are mixed by a slow noise so its tile never lines up; edges are ragged by noise.
//   Wear lies over the zones too.
// Visual only; six texture samples per pixel (twelve with zones on).

uniform sampler2DArray ground_layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float lawn_layers = 3.0; // the first layers are lawns: [0, lawn_layers)
uniform float worn_layer = 3.0;
uniform float earth_layer = 4.0;
uniform float tex_tile = 4.0; // metres per texture tile
uniform float lawn_cell = 6.0; // metres per lawn pick
uniform float lawn_seam = 2.0; // metres over which neighbouring picks blend
uniform sampler2D wear_mask : filter_linear, repeat_disable;
uniform vec4 wear_rect = vec4(-40.0, -40.0, 80.0, 80.0); // x, z, width, depth the mask covers
uniform float wear_strength : hint_range(0.0, 2.0) = 1.0;
uniform float worn_at = 0.22; // wear where trampled grass starts...
uniform float earth_at = 0.55; // ...and where bare earth does
uniform float edge_noise = 0.32; // how ragged the wear edges are
uniform sampler2DArray zone_layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D zone_mask : filter_linear, repeat_disable;
uniform vec4 zone_rect = vec4(-40.0, -40.0, 80.0, 80.0); // x, z, width, depth the mask covers
uniform float zone_strength : hint_range(0.0, 1.0) = 0.0; // 0: plain lawn everywhere
uniform float zone_tile = 4.0; // metres per zone texture tile
uniform float zone_edge = 0.5; // how ragged the zone edges are
uniform float zone_wear_cut : hint_range(0.0, 1.0) = 0.75; // how much of the wear gravel and hardpan shrug off
uniform vec3 dry_tint : source_color = vec3(0.72, 0.68, 0.38);
uniform float tone_scale = 23.0; // metres, the broad tone drifts
uniform float tone_strength : hint_range(0.0, 1.0) = 0.22;
uniform float roughness : hint_range(0.0, 1.0) = 1.0;
uniform float specular : hint_range(0.0, 1.0) = 0.12;

varying vec3 w_pos;

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash13(vec3(i, 3.0));
	float b = hash13(vec3(i + vec2(1.0, 0.0), 3.0));
	float c = hash13(vec3(i + vec2(0.0, 1.0), 3.0));
	float d = hash13(vec3(i + vec2(1.0, 1.0), 3.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// The cell's UV transform: a quarter turn and a mirror (both keep the tile seamless).
vec2 cell_uv(vec2 uv, vec3 key) {
	float rot = floor(hash13(key + 21.0) * 4.0);
	vec2 r = uv;
	if (rot > 0.5) r = vec2(-r.y, r.x);
	if (rot > 1.5) r = vec2(-r.y, r.x);
	if (rot > 2.5) r = vec2(-r.y, r.x);
	if (hash13(key + 13.0) < 0.5) r.x = -r.x;
	return r + vec2(hash13(key + 5.0), hash13(key + 9.0));
}

void vertex() {
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 xz = w_pos.xz;
	// Lawn: cells on a grid turned 0.35 rad off the streets, seams wavering.
	vec2 q = mat2(vec2(0.94, 0.34), vec2(-0.34, 0.94)) * xz / lawn_cell;
	q += (vec2(vnoise(xz * 0.31 + 7.0), vnoise(xz * 0.29 - 3.0)) - 0.5) * 0.45;
	vec2 cb = floor(q - 0.5);
	vec2 t = q - 0.5 - cb;
	float hw = clamp(lawn_seam / lawn_cell, 0.02, 1.0) * 0.5;
	vec2 bw = smoothstep(vec2(0.5 - hw), vec2(0.5 + hw), t);
	vec2 uv = xz / tex_tile;
	vec3 lawn = vec3(0.0);
	for (int k = 0; k < 4; k++) {
		vec2 o = vec2(float(k & 1), float(k >> 1));
		float w = (o.x > 0.5 ? bw.x : 1.0 - bw.x) * (o.y > 0.5 ? bw.y : 1.0 - bw.y);
		vec3 key = vec3(cb + o, 1.0);
		float layer = floor(hash13(key) * lawn_layers);
		vec2 cu = cell_uv(uv, key);
		lawn += texture(ground_layers, vec3(cu, layer)).rgb * w;
	}
	// Broad tone drifts: drier, yellower stretches and lusher darker ones.
	float tone = vnoise(xz / tone_scale) * 0.7 + vnoise(xz / (tone_scale * 0.37) + 11.0) * 0.3;
	lawn = mix(lawn, lawn * dry_tint * 1.35, smoothstep(0.55, 0.85, tone) * tone_strength * 2.0);
	lawn *= 1.0 - smoothstep(0.35, 0.05, tone) * tone_strength * 0.6;
	// Wear: the baked mask, ragged with noise; none past the mask (the outer ground).
	vec2 mu = (xz - wear_rect.xy) / wear_rect.zw;
	float inside = step(0.0, mu.x) * step(mu.x, 1.0) * step(0.0, mu.y) * step(mu.y, 1.0);
	float wear = texture(wear_mask, clamp(mu, vec2(0.0), vec2(1.0))).r * inside * wear_strength;
	float n = vnoise(xz * 0.85) * 0.65 + vnoise(xz * 3.1 + 5.0) * 0.35;
	float wn = wear + (n - 0.5) * edge_noise * (0.4 + wear);
	vec2 wuv = mat2(vec2(0.8, -0.6), vec2(0.6, 0.8)) * uv * 0.87 + 0.31;
	vec3 worn = texture(ground_layers, vec3(wuv, worn_layer)).rgb;
	vec3 earth = texture(ground_layers, vec3(wuv * 1.13 + 0.5, earth_layer)).rgb;
	float a_worn = smoothstep(worn_at, worn_at + 0.12, wn);
	float a_earth = smoothstep(earth_at, earth_at + 0.1, wn);
	vec3 base = lawn;
	if (zone_strength > 0.0) {
		vec2 zu = (xz - zone_rect.xy) / zone_rect.zw;
		float zin = step(0.0, zu.x) * step(zu.x, 1.0) * step(0.0, zu.y) * step(zu.y, 1.0);
		vec3 zm = texture(zone_mask, clamp(zu, vec2(0.0), vec2(1.0))).rgb * zin;
		float zn = (vnoise(xz * 0.33 + 3.0) - 0.5) * zone_edge * 1.3 + (n - 0.5) * zone_edge * 0.5;
		float pick = smoothstep(0.3, 0.7, vnoise(xz * 0.21 + 17.0));
		vec2 za = mat2(vec2(0.91, 0.42), vec2(-0.42, 0.91)) * xz / zone_tile;
		vec2 zb = mat2(vec2(-0.5, 0.87), vec2(-0.87, -0.5)) * xz / (zone_tile * 1.37) + 0.37;
		float shade = 1.0 - smoothstep(0.35, 0.05, tone) * tone_strength * 0.6;
		float packed = 0.0; // gravel and hardpan: nothing left to trample
		for (int k = 0; k < 3; k++) {
			float a_zone = smoothstep(0.4, 0.6, zm[k] + zn * step(0.02, zm[k])) * zone_strength;
			if (a_zone > 0.0) {
				vec3 zc = mix(texture(zone_layers, vec3(za, float(k))).rgb, texture(zone_layers, vec3(zb, float(k))).rgb, pick);
				base = mix(base, zc * shade, a_zone);
				if (k < 2) packed = max(packed, a_zone);
			}
		}
		a_worn *= 1.0 - packed * zone_wear_cut;
		a_earth *= 1.0 - packed * zone_wear_cut;
	}
	vec3 col = mix(base, worn, a_worn);
	col = mix(col, earth, a_earth);
	ALBEDO = col;
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
