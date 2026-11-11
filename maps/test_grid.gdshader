shader_type spatial;
// Test-arena surfaces: a world-space grid (thin lines every metre, bold every 5 m) on whichever
// two axes lie along the surface, so distance and height read at a glance. One shared
// shader; one small material per colour (maps/grid_*.tres) sets `tint`.

uniform vec4 tint : source_color = vec4(0.62, 0.62, 0.64, 1.0);
uniform vec4 line_color : source_color = vec4(0.12, 0.12, 0.14, 1.0);
uniform float minor_width : hint_range(0.0, 0.2) = 0.02;
uniform float major_width : hint_range(0.0, 0.3) = 0.06;
uniform float major_every = 5.0;

varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

// 1.0 on a grid line of `spacing` metres, 0.0 between, antialiased with fwidth.
float grid(vec2 p, float spacing, float width) {
	vec2 q = p / spacing;
	vec2 d = abs(fract(q - 0.5) - 0.5) * spacing;
	vec2 aa = fwidth(p);
	vec2 l = 1.0 - smoothstep(vec2(width) * 0.5, vec2(width) * 0.5 + aa, d);
	return max(l.x, l.y);
}

void fragment() {
	vec3 n = abs(world_normal);
	vec2 p = n.y > 0.5 ? world_pos.xz : (n.x > n.z ? world_pos.zy : world_pos.xy);
	float lines = max(grid(p, 1.0, minor_width) * 0.45, grid(p, major_every, major_width));
	ALBEDO = mix(tint.rgb, line_color.rgb, lines);
	ROUGHNESS = 0.9;
}
