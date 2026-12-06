// Your own gun's projection (view_model.gdshader, view_cloak.gdshader): drawn with its own vertical
// field of view (the Weapon FOV setting, docs/decisions/2026-12-03-fov.md) and its own depth range,
// the old "clear depth before the view model" trick: the near plane never cuts it however close it
// sits, and it draws over the world, so it never sinks into a wall.
// Godot 4.3+ uses reversed-Z: clip z runs 0..w, depth 1.0 at the near plane and 0.0 at far.

uniform float view_fov = 100.0;  // degrees, vertical (ViewModel sets it from GameSettings.weapon_fov)
// How far the whole gun slides on screen, in tangent units (x and y over the distance ahead), so it
// stays on screen at every Weapon FOV and screen shape (ViewModel._update_shift).
uniform vec2 view_shift = vec2(0.0);
// Depth the gun takes up: DEPTH_TOP for a point at the eye, falling DEPTH_PER_M per meter away
// (so it still hides its own far side), all above any world surface past ~5 cm.
const float DEPTH_TOP = 0.9995;
const float DEPTH_PER_M = 0.004;

// The clip position of `vertex` (the vertex() body of both shaders).
vec4 view_clip(mat4 projection, mat4 modelview, vec3 vertex) {
	// Rescale the camera's own x and y scale, never replace it: Godot's projection carries a
	// flipped sign there, which a plain positive value would undo (the gun drawn upside down).
	mat4 proj = projection;
	float s = (1.0 / tan(radians(view_fov) * 0.5)) / abs(proj[1][1]);
	proj[0][0] *= s;
	proj[1][1] *= s;
	vec4 clip = proj * (modelview * vec4(vertex, 1.0));
	// A perspective clip w is the distance ahead, and clip x is proj[0][0] times x (sign included).
	clip.xy += vec2(proj[0][0], proj[1][1]) * view_shift * clip.w;
	clip.z = clip.w * 0.5;  // inside 0..w: no near (or far) clipping of the gun
	return clip;
}

// The depth a gun fragment `vertex` (view space) takes.
float view_depth(vec3 vertex) {
	return DEPTH_TOP - clamp(-vertex.z, 0.0, 2.0) * DEPTH_PER_M;
}

