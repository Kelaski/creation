shader_type spatial;
// Your own bat's trail. Its points are in the camera's space, not the world's, so it stays with your
// view while the swing dashes you: MODEL_MATRIX is the modelview.
render_mode blend_mix, depth_draw_never, unshaded, cull_disabled, shadows_disabled;
#include "view_model.gdshaderinc"
#include "res://combat/motion_trail.gdshaderinc"
varying vec3 at;

void vertex() {
	POSITION = view_clip(PROJECTION_MATRIX, MODEL_MATRIX, VERTEX);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = ribbon(UV);
	ALBEDO = c.rgb;
	ALPHA = c.a;
	DEPTH = view_depth(at);
}
