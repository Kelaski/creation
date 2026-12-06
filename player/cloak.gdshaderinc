// Hider's cloak (docs/decisions/2026-12-06-hider-cloak.md): a hidden player, and the gun they hold,
// drawn as nothing but a bent, blurred copy of what is behind them. No color or tint of their own:
// only the outline shows, as a smear in the scene, a little stronger while they move.
// Render-only: PlayerVisuals and ViewModel set cloak_strength from rewound state each frame.

uniform sampler2D cloak_screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;
// 0 standing still (Hider's still opacity) .. 1 moving (its moving opacity).
uniform float cloak_strength : hint_range(0.0, 1.0) = 0.0;
// How far the background is bent at full strength (share of the screen), and how blurred (mip level).
uniform float cloak_bend : hint_range(0.0, 0.2) = 0.03;
uniform float cloak_blur : hint_range(0.0, 6.0) = 3.0;

// What a cloaked surface shows at `screen_uv`: the scene behind, bent along the surface's view-space
// `normal` (more at the silhouette, as glass would) and blurred.
vec3 cloak_color(vec2 screen_uv, vec3 normal, vec3 view, float time) {
	float rim = 1.0 - clamp(dot(normal, view), 0.0, 1.0);
	float s = 0.35 + 0.65 * cloak_strength;
	vec2 shimmer = vec2(sin(time * 3.1 + screen_uv.y * 37.0), cos(time * 2.3 + screen_uv.x * 41.0)) * 0.0015;
	vec2 bend = normal.xy * vec2(1.0, -1.0) * cloak_bend * s * (0.4 + rim) + shimmer * cloak_strength;
	vec2 uv = clamp(screen_uv + bend, vec2(0.001), vec2(0.999));
	return textureLod(cloak_screen, uv, cloak_blur * (0.5 + 0.5 * s)).rgb;
}
