shader_type spatial;
// The bat's trail in your own view. Trail3D only records world points, so the trail is fed points in
// the camera's space (it stays with your view while the swing dashes you): MODEL_MATRIX is the modelview.
render_mode blend_mix, depth_draw_never, unshaded, cull_disabled, shadows_disabled;
#include "res://player/view_model.gdshaderinc"
#include "trail_sketch.gdshaderinc"
varying vec3 at;

void vertex() {
	POSITION = view_clip(PROJECTION_MATRIX, MODEL_MATRIX, VERTEX);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = trail_look(UV, TIME);
	ALBEDO = c.rgb;
	ALPHA = c.a;
	DEPTH = view_depth(at);
}
