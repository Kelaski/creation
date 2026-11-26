shader_type sky;
// A stylised, TF2-like painted sky: a two-colour gradient, banded clouds with hard painted edges,
// the sun or moon disk at the light's direction, stars at night and a distant city skyline on the
// horizon. No TIME and no LIGHT0 built-ins (the light's direction is the light_dir uniform), and
// the Sky runs in PROCESS_MODE_QUALITY, so radiance is only redrawn when a preset changes uniforms.

uniform vec3 sky_top : source_color = vec3(0.25, 0.5, 0.85);
uniform vec3 sky_horizon : source_color = vec3(0.75, 0.85, 0.95);
uniform vec3 sky_ground : source_color = vec3(0.45, 0.5, 0.45);
uniform float sky_curve = 0.5;
uniform float cloud_cover = 0.35;
uniform vec3 cloud_light : source_color = vec3(1.0);
uniform vec3 cloud_shade : source_color = vec3(0.72, 0.78, 0.88);
uniform sampler2D cloud_noise : repeat_enable, filter_linear_mipmap;
uniform float stars = 0.0;
uniform vec3 disk_color : source_color = vec3(1.0, 0.97, 0.85);
// Unit direction toward the sun or moon (ArenaTimeOfDay sets it from the preset).
uniform vec3 light_dir = vec3(0.0, 0.8, -0.6);
uniform float disk_size = 0.035;
uniform float disk_glow = 0.35;
uniform bool is_moon = false;
uniform vec3 skyline_color : source_color = vec3(0.55, 0.62, 0.72);
uniform float skyline_windows = 0.0;
uniform vec3 window_color : source_color = vec3(1.0, 0.82, 0.45);
// Skyline height (in EYEDIR.y) where the city is densest.
uniform float skyline_height = 0.03;

float hash11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

// The skyline's height at azimuth az (radians): blocks of hashed height, denser in two arcs
// (the city sits off to one side, with a smaller town opposite).
float skyline_at(float az, out float cell_u, out float cell_id) {
	float n = 520.0;
	float u = (az / 6.2831853 + 0.5) * n;
	cell_id = floor(u);
	cell_u = fract(u);
	float h = hash11(cell_id);
	float h2 = hash11(cell_id + 71.0);
	float dense = 0.35 + 0.65 * pow(0.5 + 0.5 * sin(az * 1.0 + 0.7), 3.0) + 0.35 * pow(0.5 + 0.5 * sin(az * 3.0 - 2.1), 6.0);
	float height = skyline_height * dense * (0.25 + 0.75 * h * h);
	// A few towers.
	height += step(0.93, h2) * skyline_height * dense * 1.1;
	return height;
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float y = d.y;
	vec3 col = mix(sky_horizon, sky_top, pow(clamp(y, 0.0, 1.0), sky_curve));
	if (y < 0.0) {
		col = mix(sky_horizon, sky_ground, clamp(-y * 8.0, 0.0, 1.0));
	}

	// Stars (night): one per hashed cell on a shell, fading toward the horizon.
	if (stars > 0.0 && y > 0.0) {
		vec3 p = d * 140.0;
		vec3 c = floor(p);
		float h = hash31(c);
		float r = length(fract(p) - 0.5);
		float s = step(1.0 - 0.012 * stars, h) * smoothstep(0.32, 0.05, r) * smoothstep(0.02, 0.25, y);
		col += vec3(s) * (0.6 + 0.6 * hash31(c + 7.0));
	}

	// Sun or moon disk and its glow.
	{
		vec3 L = normalize(light_dir);
		float cs = dot(d, L);
		float ang = acos(clamp(cs, -1.0, 1.0));
		float disk = smoothstep(disk_size, disk_size * 0.85, ang);
		if (is_moon) {
			// A crescent: the disk less one shifted toward the sky's up.
			vec3 off = normalize(L + normalize(cross(L, vec3(0.0, 1.0, 0.0)) + vec3(0.0, 0.3, 0.0)) * disk_size * 0.7);
			float bite = smoothstep(disk_size * 0.95, disk_size * 0.8, acos(clamp(dot(d, off), -1.0, 1.0)));
			disk *= 1.0 - bite * 0.85;
		}
		float glow = pow(max(cs, 0.0), 24.0) * disk_glow + pow(max(cs, 0.0), 4.0) * disk_glow * 0.25;
		col += disk_color * glow;
		col = mix(col, disk_color * 1.6, disk);
	}

	// Painted clouds: noise on a plane overhead, cut with hard edges into two tones.
	if (y > 0.0 && cloud_cover > 0.0) {
		vec2 uv = d.xz / (y + 0.15) * 0.18;
		float n = texture(cloud_noise, uv).r * 0.7 + texture(cloud_noise, uv * 2.3 + 0.37).r * 0.3;
		float edge = 1.0 - cloud_cover;
		float body = smoothstep(edge, edge + 0.035, n);
		float top = smoothstep(edge + 0.08, edge + 0.12, n);
		vec3 cc = mix(cloud_shade, cloud_light, top);
		cc += disk_color * pow(max(dot(d, normalize(light_dir)), 0.0), 6.0) * 0.25;
		float fade = smoothstep(0.0, 0.18, y);
		col = mix(col, cc, body * fade);
	}

	// The distant city, standing on the horizon.
	float az = atan(d.x, d.z);
	float cu;
	float cid;
	float sh = skyline_at(az, cu, cid);
	if (y > -0.02 && y < sh) {
		vec3 sc = skyline_color;
		if (skyline_windows > 0.0) {
			float row = floor(y / 0.0022);
			float colm = floor(cu * 4.0);
			float lit = step(1.0 - skyline_windows * 0.35, hash31(vec3(cid, row, colm)));
			float inset = step(0.2, fract(cu * 4.0)) * step(0.35, fract(y / 0.0022));
			sc = mix(sc, window_color, lit * inset * step(0.002, sh - y));
		}
		col = sc;
	}
	COLOR = col;
}
