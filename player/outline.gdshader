shader_type spatial;
// The dark line round other players (PlayerVisuals): the body drawn again behind itself, pushed out
// along its normals, back faces only. The line keeps about the same width on screen at any distance,
// so far players stand out too, up to max_width in the world. It is depth tested: walls hide it.
render_mode unshaded, cull_front;

uniform vec4 line_color : source_color = vec4(0.03, 0.03, 0.05, 1.0);
uniform float pixels = 1.5;      // line width on a 1080-high screen
uniform float max_width = 0.04;  // m

void vertex() {
	float dist = max(-(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z, 0.0);
	float per_pixel = 2.0 * dist / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);
	VERTEX += NORMAL * min(per_pixel * pixels, max_width);
}

void fragment() {
	ALBEDO = line_color.rgb;
}
