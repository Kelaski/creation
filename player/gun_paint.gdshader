shader_type spatial;
// A gun as others see it: in hands, thrown, or a grenade in the air (WeaponModel.paint). Its colors
// come from the model's material or, on the rebuilt guns, from its painted vertex colors.
render_mode cull_back;

uniform vec4 albedo : source_color = vec4(0.7, 0.7, 0.7, 1.0);
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform vec3 emission : source_color = vec3(0.0);
uniform float emission_energy = 0.0;
uniform bool vertex_paint = false;
instance uniform float soot : hint_range(0.0, 1.0) = 0.0;  // a fired can, burnt black (WeaponModel.fill_chamber)
#include "res://player/gun_paint.gdshaderinc"

void fragment() {
	ALBEDO = vertex_paint ? albedo.rgb * COLOR.rgb : albedo.rgb;
	ALBEDO *= mix(vec3(1.0), vec3(0.17, 0.15, 0.14), soot);
	ROUGHNESS = roughness;
	METALLIC = metallic;
	SPECULAR = mix(0.5, 0.15, toon);
	EMISSION = emission * emission_energy;
}
