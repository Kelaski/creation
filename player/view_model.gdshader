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
uniform bool vertex_paint = false;  // the rebuilt guns carry their paint as vertex colors
instance uniform float soot : hint_range(0.0, 1.0) = 0.0;  // a fired can, burnt black (WeaponModel.fill_chamber)
#include "res://player/view_model.gdshaderinc"
#include "res://player/gun_paint.gdshaderinc"

void vertex() {
	POSITION = view_clip(PROJECTION_MATRIX, MODELVIEW_MATRIX, VERTEX);
}

void fragment() {
	ALBEDO = vertex_paint ? albedo.rgb * COLOR.rgb : albedo.rgb;
	ALBEDO *= mix(vec3(1.0), vec3(0.17, 0.15, 0.14), soot);
	ROUGHNESS = roughness;
	METALLIC = metallic;
	SPECULAR = mix(0.5, 0.15, toon);
	EMISSION = emission * emission_energy;
	DEPTH = view_depth(VERTEX);
}
