shader_type spatial;
// A living player's body as others see it (PlayerVisuals; docs/decisions/2026-12-19-player-visibility.md):
// their color, partly lit by itself so shade and night can't swallow it, with a pale rim along the
// silhouette that shows against dark backgrounds, inside the dark outline that shows against light ones.

uniform vec4 body_color : source_color = vec4(1.0);
uniform vec4 rim_color : source_color = vec4(1.0);
uniform float self_light : hint_range(0.0, 2.0) = 0.6;  // glow in the body's own color
uniform float rim : hint_range(0.0, 2.0) = 1.0;          // the rim's strength
uniform float rim_power : hint_range(0.5, 8.0) = 2.5;    // higher: thinner

void fragment() {
	ALBEDO = body_color.rgb;
	ROUGHNESS = 0.7;
	float edge = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), rim_power);
	EMISSION = body_color.rgb * self_light + rim_color.rgb * edge * rim;
}
