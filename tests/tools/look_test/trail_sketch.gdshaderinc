// The looks of trail_sketch.gd: UV.x runs from the moving thing (0) to the end of its trail (1), UV.y across it.
uniform int look = 0;  // 0 clean ribbon, 1 cartoon smear, 2 dust and smoke, 3 speed lines
uniform vec4 tint : source_color = vec4(0.3, 0.6, 1.0, 1.0);
uniform vec4 smoke : source_color = vec4(0.62, 0.55, 0.46, 1.0);
uniform float meters = 1.0;  // the trail's length now
uniform float wide = 0.5;  // its width (m)
uniform float strength = 1.0;
uniform float edge_bias = 0.0;  // 1: the UV.y = 0 side leads (the bat's tip)
uniform float nose = 1.0;  // 1: rounded at the head; 0: cut straight, against the bat
uniform float hot = 0.0;  // 1: glowing at the head (the grenade's fuse)

float hash1(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec2 grad2(vec2 p) { float a = hash2(p) * TAU; return vec2(cos(a), sin(a)); }
float noise2(vec2 p) {  // gradient noise, 0..1: round lumps, no blocks
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 w = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float lo = mix(dot(grad2(i), f), dot(grad2(i + vec2(1, 0)), f - vec2(1, 0)), w.x);
	float hi = mix(dot(grad2(i + vec2(0, 1)), f - vec2(0, 1)), dot(grad2(i + vec2(1, 1)), f - vec2(1, 1)), w.x);
	return clamp(mix(lo, hi, w.y) * 0.8 + 0.5, 0.0, 1.0);
}
float fbm(vec2 p) { return noise2(p) * 0.55 + noise2(p * 2.1 + 7.3) * 0.3 + noise2(p * 4.3 + 3.1) * 0.15; }

vec4 trail_look(vec2 uv, float time) {
	float u = clamp(uv.x, 0.0, 1.0);
	float v = uv.y;
	float mid = abs(v * 2.0 - 1.0);
	vec3 col = tint.rgb;
	float a = 0.0;
	// Meters inside a rounded head of the trail's own width (negative: outside it).
	vec2 cap = vec2(max(wide * 0.5 - u * meters, 0.0), (v - 0.5) * wide);
	float round_in = mix(1.0, wide * 0.5 - length(cap), nose);
	if (look == 0) {
		float side = mix(1.0 - smoothstep(0.35, 1.0, mid), smoothstep(0.0, 0.05, v) * (1.0 - smoothstep(0.1, 1.0, v)), edge_bias);
		a = side * pow(1.0 - u, 1.4) * 0.85;
		float core = mix(1.0 - smoothstep(0.0, 0.5, mid), 1.0 - smoothstep(0.03, 0.22, v), edge_bias);
		col = mix(tint.rgb, vec3(1.0), clamp(core * (1.0 - u) + 0.15, 0.0, 1.0));
	} else if (look == 1) {
		// The tail is torn into a few spikes of different lengths; ink runs round the whole shape.
		float n = 4.0;
		float k = v * n;
		float tooth = 1.0 - abs(fract(k) * 2.0 - 1.0);
		float reach = 0.42 + tooth * (0.28 + 0.3 * hash1(floor(k) + 3.0));
		float dx = (reach - u) * meters;
		float dy = (0.5 - abs(v - 0.5)) * wide;
		float d = min(min(dx * 0.35, dy), round_in);
		float ink = clamp(wide * 0.07, 0.012, 0.035);
		float aa = max(fwidth(d), 0.0005);
		a = smoothstep(0.0, aa, d) * 0.95;
		float inside = smoothstep(ink, ink + aa, d);
		float light = smoothstep(0.0, 0.01, min(reach * 0.34, reach * wide * 3.0 / meters) - u);
		vec3 fill = mix(tint.rgb, mix(tint.rgb, vec3(1.0), 0.75), light);
		col = mix(vec3(0.02, 0.018, 0.025), fill, inside);
	} else if (look == 2) {
		vec2 p = vec2(u * meters, v * wide) / max(wide, 0.12) * 2.6;
		float n = fbm(p + vec2(time * 0.6, 0.0));
		float body = (1.0 - mid * mid) * (1.0 - u * 0.75);
		float puff = body + (n - 0.5) * 1.1;
		puff *= smoothstep(-0.02, wide * 0.22, round_in);
		a = smoothstep(0.28, 0.36, puff) * (1.0 - smoothstep(0.55, 1.0, u)) * 0.9;
		float lit = smoothstep(0.45, 0.6, fbm(p + vec2(0.35, -0.5) + vec2(time * 0.6, 0.0)) + (0.5 - v) * 0.35);
		col = mix(smoke.rgb * 0.5, smoke.rgb * 1.15, lit);
		} else {
		float n = max(3.0, floor(wide / 0.055));
		float k = floor(v * n);
		float f = abs(fract(v * n) * 2.0 - 1.0);
		float from = hash1(k + 1.7) * 0.12;
		float to = from + 0.3 + hash1(k + 9.2) * 0.4;
		float along = clamp((u - from) / (to - from), 0.0, 1.0);
		float thick = (0.25 + 0.35 * hash1(k + 5.1)) * sin(pow(along, 0.6) * PI);
		float aa = max(fwidth(v * n) * 2.0, 0.001);
		a = smoothstep(thick + aa, thick - aa, f) * step(0.02, thick);
		col = mix(vec3(1.0), tint.rgb, step(0.6, hash1(k + 2.4)));
	}
	col = mix(col, vec3(1.0, 0.62, 0.15), hot * (1.0 - smoothstep(0.0, 0.16, u)) * 0.85);
	return vec4(col, clamp(a, 0.0, 1.0) * strength);
}
