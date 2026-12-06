shader_type spatial;
// Hider's cloak on another player's body and held gun (see cloak.gdshaderinc). Unshaded: the
// light on them is already in the copy of the scene they show.
render_mode unshaded, cull_back, shadows_disabled, depth_draw_never;

#include "res://player/cloak.gdshaderinc"

void fragment() {
	ALBEDO = cloak_color(SCREEN_UV, NORMAL, VIEW, TIME);
}
