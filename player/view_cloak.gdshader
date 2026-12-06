shader_type spatial;
// Hider's cloak on your own gun and hands (see cloak.gdshaderinc), drawn where view_model.gdshader
// draws them: the same Weapon FOV, slide and depth range.
render_mode unshaded, cull_back, shadows_disabled;

#include "res://player/view_model.gdshaderinc"
#include "res://player/cloak.gdshaderinc"

void vertex() {
	POSITION = view_clip(PROJECTION_MATRIX, MODELVIEW_MATRIX, VERTEX);
}

void fragment() {
	ALBEDO = cloak_color(SCREEN_UV, NORMAL, VIEW, TIME);
	DEPTH = view_depth(VERTEX);
}
