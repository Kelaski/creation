// The clean ribbon (docs/decisions/2026-12-18-motion-trails.md): UV.x runs from the moving thing (0) to
// the end of its trail (1), UV.y across it. White-hot at the head, in `tint` and fading behind it.
uniform vec4 tint : source_color = vec4(1.0);
uniform float strength = 1.0;
uniform float blade = 0.0;  // 1: the UV.y = 0 edge leads (the bat's tip); 0: brightest along the middle

vec4 ribbon(vec2 uv) {
	float left = 1.0 - clamp(uv.x, 0.0, 1.0);
	float mid = abs(uv.y * 2.0 - 1.0);
	float side = mix(1.0 - smoothstep(0.35, 1.0, mid), smoothstep(0.0, 0.05, uv.y) * (1.0 - smoothstep(0.1, 1.0, uv.y)), blade);
	float core = mix(1.0 - smoothstep(0.0, 0.5, mid), 1.0 - smoothstep(0.03, 0.22, uv.y), blade);
	return vec4(mix(tint.rgb, vec3(1.0), clamp(core * left + 0.15, 0.0, 1.0)), side * pow(left, 1.4) * 0.85 * strength);
}
