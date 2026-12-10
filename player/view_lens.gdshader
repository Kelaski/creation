shader_type spatial;
// The AK red dot's lens in your own view (docs/decisions/2026-12-10-ak-red-dot.md): faintly tinted
// glass with the red dot. The dot is collimated, as a real red dot: it is drawn where the gun's
// bore points at infinity (the lens mesh's -Z), in the world camera's projection, so it stays put
// as the eye moves and only drifts as the gun turns; the lens itself only frames it. Drawn with
// the view model's own FOV and depth range (view_model.gdshaderinc), like the rest of your gun.
// Render-only: nothing here is in rollback state.
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.9, 0.9, 0.9, 0.03);  // clear glass, no color tint (keter)
uniform vec4 edge_tint : source_color = vec4(0.9, 0.9, 0.9, 0.15);  // toward the rim, seen at an angle
uniform vec3 dot_color : source_color = vec3(1.0, 0.12, 0.08);
uniform float dot_radius = 0.0045;  // of the screen height
uniform float dot_energy = 1.0;   // 1: a flat red, no bloom round it (keter: no glow)
#include "res://player/view_model.gdshaderinc"

uniform float dot_pitch = 0.0;  // radians the dot is zeroed above the bore (WeaponModel.ADS_PITCH)
varying vec3 bore;  // the optic's aim axis, in view space

void vertex() {
	POSITION = view_clip(PROJECTION_MATRIX, MODELVIEW_MATRIX, VERTEX);
	bore = normalize((MODELVIEW_MATRIX * vec4(0.0, sin(dot_pitch), -cos(dot_pitch), 0.0)).xyz);
}

void fragment() {
	// Both points on screen, in NDC: this fragment as the gun's own projection draws it (its FOV
	// rescale and slide), and the bore's point at infinity as the world camera draws it.
	vec2 diag = vec2(PROJECTION_MATRIX[0][0], PROJECTION_MATRIX[1][1]);
	float s = (1.0 / tan(radians(view_fov) * 0.5)) / abs(diag.y);
	vec2 here = diag * s * (VERTEX.xy / -VERTEX.z + view_shift);
	vec2 aim = diag * (bore.xy / max(-bore.z, 0.001));
	vec2 px = (here - aim) * 0.5 * VIEWPORT_SIZE;  // pixels apart
	float r = length(px) / VIEWPORT_SIZE.y;
	float core = 1.0 - smoothstep(dot_radius * 0.75, dot_radius, r);
	float lit = bore.z < 0.0 ? core : 0.0;
	float rim = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	vec4 glass = mix(tint, edge_tint, rim * rim);
	ALBEDO = mix(glass.rgb, dot_color * dot_energy, lit);
	ALPHA = max(glass.a, lit);
	DEPTH = view_depth(VERTEX);
}
