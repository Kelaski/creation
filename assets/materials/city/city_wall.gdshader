shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
// V3 city walls: the shared city texture in object-space triplanar (as StandardMaterial3D draws it),
// plus a dirty-wall overlay. Each wall (in world space, by the axis and way it faces) is cut into
// 5 m cells along it and up it; each cell picks one of the hand-painted dirt variants (a
// Texture2DArray layer), its own offset and a mirror by a hash, and blends into its neighbours across
// ragged seams, so no repeat lines up along or up a facade. Over that: a large-scale grime mask (world
// value noise), a splash band along the wall's foot (the ground edge) and grime settled on ledge and
// sill tops (the upper edges). Visual only; four extra samples per pixel.

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D texture_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness : hint_range(0.0, 1.0) = 0.95;
uniform float specular : hint_range(0.0, 1.0) = 0.5;
uniform vec3 uv1_scale = vec3(0.5);
uniform vec3 uv1_offset = vec3(0.0);

uniform sampler2DArray dirt_layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float dirt_layer_count = 4.0;
uniform float dirt_strength : hint_range(0.0, 2.0) = 1.0;
uniform float dirt_tile = 5.0; // metres of wall one dirt layer covers (= the cell: no repeat in a cell)
uniform float dirt_segment = 5.0; // metres of wall (both ways) per variant pick
uniform float dirt_seam = 1.4; // metres over which neighbouring picks blend
uniform vec3 grime_color : source_color = vec3(0.21, 0.18, 0.13);
uniform float grime_scale = 11.0; // metres, the large grime mask's feature size
uniform float grime_strength : hint_range(0.0, 1.0) = 0.22;
uniform float foot_height = 0.8; // metres of splash band at the foot of a wall
uniform float foot_strength : hint_range(0.0, 1.0) = 0.45;
uniform float top_strength : hint_range(0.0, 1.0) = 0.35; // grime on ledge and sill tops

varying vec3 tri_pos;
varying vec3 tri_w;
varying vec3 w_pos;
varying vec3 w_nrm;

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash13(vec3(i, 7.0));
	float b = hash13(vec3(i + vec2(1.0, 0.0), 7.0));
	float c = hash13(vec3(i + vec2(0.0, 1.0), 7.0));
	float d = hash13(vec3(i + vec2(1.0, 1.0), 7.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void vertex() {
	tri_w = abs(NORMAL);
	tri_w /= dot(tri_w, vec3(1.0));
	tri_pos = (VERTEX * uv1_scale + uv1_offset) * vec3(1.0, -1.0, 1.0);
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_nrm = mat3(MODEL_MATRIX) * NORMAL;
}

void fragment() {
	vec4 tex = texture(texture_albedo, tri_pos.xy) * tri_w.z;
	tex += texture(texture_albedo, tri_pos.xz) * tri_w.y;
	tex += texture(texture_albedo, tri_pos.zy * vec2(-1.0, 1.0)) * tri_w.x;
	vec3 col = albedo.rgb * tex.rgb;

	vec3 n = normalize(w_nrm);
	float vert = 1.0 - smoothstep(0.45, 0.75, abs(n.y));
	float top = smoothstep(0.7, 0.95, n.y);
	// The wall's frame: s runs along it, side tells its axis and facing apart. (V3 fix: the plane's
	// depth is no longer in the key, so a pilaster, plinth or step facing the same way keeps the wall's
	// pick: no seam where the face steps in or out.)
	bool along_x = abs(n.z) >= abs(n.x);
	float s = along_x ? w_pos.x : w_pos.z;
	float side = (along_x ? 2.0 : 0.0) + (((along_x ? n.z : n.x) > 0.0) ? 1.0 : 0.0);
	// Cells over the wall, dirt_segment wide and dirt_segment tall; each cell picks a variant, its own
	// offset in both directions and a mirror. The dirt tile is the cell size, so nothing repeats
	// inside a cell, and the cells blend bilinearly across a dirt_seam-wide, wavering band around
	// every cell edge (four samples, continuous everywhere).
	vec2 wq = vec2(s, w_pos.y) / dirt_segment;
	wq.x += (vnoise(vec2(w_pos.y * 0.45, side * 17.0)) - 0.5) * 0.35;
	wq.y += (vnoise(vec2(s * 0.45, side * 23.0 + 5.0)) - 0.5) * 0.35;
	vec2 cb = floor(wq - 0.5);
	vec2 t = wq - 0.5 - cb;
	float hw = clamp(dirt_seam / dirt_segment, 0.02, 1.0) * 0.5;
	vec2 bw = smoothstep(vec2(0.5 - hw), vec2(0.5 + hw), t);
	vec2 uv = vec2(s, -w_pos.y) / dirt_tile;
	vec2 gx = dFdx(uv);
	vec2 gy = dFdy(uv);
	vec4 dirt = vec4(0.0);
	for (int k = 0; k < 4; k++) {
		vec2 o = vec2(float(k & 1), float(k >> 1));
		float w = (o.x > 0.5 ? bw.x : 1.0 - bw.x) * (o.y > 0.5 ? bw.y : 1.0 - bw.y);
		vec3 key = vec3(cb + o, side);
		float layer = floor(hash13(key) * dirt_layer_count);
		vec2 off = vec2(hash13(key + 5.0), hash13(key + 9.0));
		float flip = hash13(key + 13.0) < 0.5 ? -1.0 : 1.0;
		vec2 fu = vec2(flip, 1.0);
		dirt += textureGrad(dirt_layers, vec3(uv * fu + off, layer), gx * fu, gy * fu) * w;
	}
	// Large-scale grime: some stretches of wall far dirtier than others.
	vec2 gp = (along_x ? w_pos.xy : w_pos.zy) / grime_scale + vec2(side * 3.7, 0.0);
	float g = vnoise(gp) * 0.65 + vnoise(gp * 2.3 + 4.1) * 0.35;
	float macro = smoothstep(0.3, 0.75, g);
	float amount = dirt.a * dirt_strength * (0.8 + 1.2 * macro) * vert;
	// Dirt always darkens: on a dark wall (brick) it goes to a darker shade of the wall itself.
	vec3 stain = min(dirt.rgb, col * 0.5);
	col = mix(col, stain, clamp(amount, 0.0, 0.9));
	col = mix(col, grime_color, macro * grime_strength * vert);
	// Edge dirt: the splash band along the foot of a wall, ragged on top...
	float fh = foot_height * (0.6 + 0.8 * vnoise(vec2(s * 1.3, side)));
	float foot = 1.0 - smoothstep(fh * 0.55, fh, w_pos.y);
	col = mix(col, grime_color, foot * foot_strength * vert);
	// ...and grime settled on ledge, sill and coping tops.
	float tg = vnoise(w_pos.xz * 1.7) * 0.6 + vnoise(w_pos.xz * 0.23) * 0.4;
	col = mix(col, grime_color, top * top_strength * smoothstep(0.25, 0.7, tg));
	ALBEDO = col;
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
