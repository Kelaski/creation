// Look test only: the cartoon light. With `toon` 0 it is plain Lambert; with 1 the light falls in
// two soft bands (a lit side and a shadow side with a short blend between them, plus a small
// brighter band facing the light) and a rim highlight on edges turned away from the camera.
// Needs a `uniform float toon` declared before the include.
void light() {
	float ndl = dot(NORMAL, LIGHT);
	float lambert = clamp(ndl, 0.0, 1.0);
	float band = smoothstep(0.0, 0.16, ndl) * 0.82 + smoothstep(0.62, 0.72, ndl) * 0.18;
	float d = mix(lambert, band, toon);
	DIFFUSE_LIGHT += d * ATTENUATION * LIGHT_COLOR / PI;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5) * smoothstep(-0.1, 0.4, ndl);
	SPECULAR_LIGHT += rim * 0.35 * toon * ATTENUATION * LIGHT_COLOR / PI;
}
