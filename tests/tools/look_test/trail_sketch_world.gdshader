shader_type spatial;
render_mode blend_mix, depth_draw_never, unshaded, cull_disabled, shadows_disabled;
#include "trail_sketch.gdshaderinc"

void vertex() {
	if (dot(CUSTOM0.xyz, CUSTOM0.xyz) > 0.0) {  // Trail3D's billboard code
		vec3 p = VERTEX - (inverse(MODELVIEW_MATRIX) * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
		VERTEX += CUSTOM0.w * normalize(cross(p, CUSTOM0.xyz));
	}
}

void fragment() {
	vec4 c = trail_look(UV, TIME);
	ALBEDO = c.rgb;
	ALPHA = c.a;
}
