shader_type spatial;
// Your own gun in first person (ViewModel puts it on every view-model surface, copying the imported
// material's look). The gun is drawn as usual but with its own depth range, the old "clear depth
// before the view model" trick: the near plane never cuts it however close it sits, and it draws
// over the world, so it never sinks into a wall.
// Godot 4.3+ uses reversed-Z: clip z runs 0..w, depth 1.0 at the near plane and 0.0 at far.
render_mode cull_back, shadows_disabled;

uniform vec4 albedo : source_color = vec4(0.7, 0.7, 0.7, 1.0);
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform vec3 emission : source_color = vec3(0.0);
uniform float emission_energy = 0.0;
// Depth the gun takes up: DEPTH_TOP for a point at the eye, falling DEPTH_PER_M per metre away
// (so it still hides its own far side), all above any world surface past ~5 cm.
const float DEPTH_TOP = 0.9995;
const float DEPTH_PER_M = 0.004;

void vertex() {
	vec4 clip = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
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
