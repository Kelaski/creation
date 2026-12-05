shader_type spatial;
// Your own gun in first person (ViewModel puts it on every view-model surface, copying the imported
// material's look). The gun is drawn as usual but with its own depth range, the old "clear depth
// before the view model" trick: the near plane never cuts it however close it sits, and it draws
// over the world, so it never sinks into a wall.
// Godot 4.3+ uses reversed-Z: clip z runs 0..w, depth 1.0 at the near plane and 0.0 at far.
// It is drawn with its own vertical field of view (the Weapon FOV setting), not the camera's
// (docs/decisions/2026-12-03-fov.md).
render_mode cull_back, shadows_disabled;

uniform vec4 albedo : source_color = vec4(0.7, 0.7, 0.7, 1.0);
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform vec3 emission : source_color = vec3(0.0);
uniform float emission_energy = 0.0;
uniform float view_fov = 100.0;  // degrees, vertical (ViewModel sets it from GameSettings.weapon_fov)
// How far the whole gun slides on screen, in tangent units (x and y over the distance ahead), so it
// stays on screen at every Weapon FOV and screen shape (ViewModel._update_shift).
uniform vec2 view_shift = vec2(0.0);
// Depth the gun takes up: DEPTH_TOP for a point at the eye, falling DEPTH_PER_M per metre away
// (so it still hides its own far side), all above any world surface past ~5 cm.
const float DEPTH_TOP = 0.9995;
const float DEPTH_PER_M = 0.004;

void vertex() {
	// Rescale the camera's own x and y scale, never replace it: Godot's projection carries a
	// flipped sign there, which a plain positive value would undo (the gun drawn upside down).
	mat4 proj = PROJECTION_MATRIX;
	float s = (1.0 / tan(radians(view_fov) * 0.5)) / abs(proj[1][1]);
	proj[0][0] *= s;
	proj[1][1] *= s;
	vec4 clip = proj * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	// A perspective clip w is the distance ahead, and clip x is proj[0][0] times x (sign included).
	clip.xy += vec2(proj[0][0], proj[1][1]) * view_shift * clip.w;
	clip.z = clip.w * 0.5;  // inside 0..w: no near (or far) clipping of the gun
	POSITION = clip;
}

void fragment() {
	ALBEDO = albedo.rgb;
	ROUGHNESS = roughness;
	METALLIC = metallic;
	EMISSION = emission * emission_energy;
	DEPTH = DEPTH_TOP - clamp(-VERTEX.z, 0.0, 2.0) * DEPTH_PER_M;
}
