// The weapons' cartoon light (docs/decisions/2026-12-13-weapon-rebuilds.md, "Crisp"): a clear line
// between the lit and the shadow side, a brighter band on faces turned to the lamp, a cool shadow
// side, a thin rim and, on steel, a painted highlight. Everything scales with the light itself, so a
// gun in the dark stays dark. Shared by your own gun (view_model.gdshader) and the ones others hold
// (gun_paint.gdshader). `toon` 0 is plain light (hands, held items).
uniform float toon : hint_range(0.0, 1.0) = 1.0;
uniform float steel : hint_range(0.0, 1.0) = 0.0;  // 1 on metal parts: the full painted highlight
// Your own gun runs away from your eye, so most of it is seen edge-on: there a full rim would wash
// the whole top out.
uniform float rim_share : hint_range(0.0, 1.0) = 1.0;

const float LINE_AT = 0.16;     // where the shadow starts (dot of normal and light)
const float LINE_SOFT = 0.02;   // half the width of that line's blend
const float BRIGHT_AT = 0.67;   // where the brighter band starts
const float BRIGHT = 0.26;      // how much of the light it holds
const vec3 SHADOW = vec3(0.085, 0.08, 0.16);  // what the shadow side keeps: cool
const float RIM_LIGHT = 0.6;
const float GLOSS_LIGHT = 0.28;

void light() {
	// Paint gone near black is the inside of something (a bore, a port): no shine in there.
	float open = smoothstep(0.006, 0.03, dot(ALBEDO, vec3(0.2126, 0.7152, 0.0722)));
	float ndl = dot(NORMAL, LIGHT);
	float lit = smoothstep(LINE_AT - LINE_SOFT, LINE_AT + LINE_SOFT, ndl);
	float bright = smoothstep(BRIGHT_AT - LINE_SOFT, BRIGHT_AT + LINE_SOFT, ndl);
	vec3 band = vec3(lit * (1.0 - BRIGHT) + bright * BRIGHT) + SHADOW * (1.0 - lit);
	DIFFUSE_LIGHT += mix(vec3(clamp(ndl, 0.0, 1.0)), band, toon) * ATTENUATION * LIGHT_COLOR / PI;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5) * smoothstep(-0.1, 0.4, ndl) * RIM_LIGHT * rim_share;
	float facing = dot(NORMAL, normalize(LIGHT + VIEW));
	float gloss = smoothstep(0.945, 0.975, facing) * GLOSS_LIGHT * mix(0.25, 1.0, steel) * lit;
	SPECULAR_LIGHT += (rim + gloss) * open * toon * (ALBEDO * 1.1 + 0.03) * ATTENUATION * LIGHT_COLOR / PI;
}
