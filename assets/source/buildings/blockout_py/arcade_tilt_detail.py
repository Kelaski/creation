# TILT!, detail pass. Run from arcade_tilt.py after the blockout pieces exist. Modern angular: a box tipped
# forward in yellow and white, slashes of neon down its leaning brow; inside, a dark carpeted hall lit by
# signs and screens. Shared parts: large_detail.py, modern.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
EMIT.update(roles({"neon_purple": "glow_violet"}))
EMIT_STRENGTH.update({"neon_purple": 1.4})
lv = [0.0]
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
ins = lambda p: IX0 < p[0] < IX1 and IZ0 < p[2] < IZ1 and -0.1 < p[1] < rf(p[0]) - 0.3
YEL, PINK, BLUE = "city_panel_yellow", "city_panel_pink", "city_panel_blue"
back = lambda q: q.x > -2.3 and q.z > 57.5
cut_levels(shells(("WallN", "WallS", "WallE", "WallW")), [2.4])
cut_shells(shells(("WallE",)), (0, 0, 57.5), (0, 0, 1))
cut_shells(shells(("WallN",)), (-2.3, 0, 0), (1, 0, 0))


def special(b, c, n):
    if b == "RoofCanopy":
        return PINK if n.y > 0.5 else WHITE
    return DARK if b == "WallLean" else None


paint_shells(shell_rule(ins, lambda q: "city_plaster_cream" if back(q) else ("city_plaster_night" if q.y < 2.4 else "city_plaster_purple"), "city_carpet_blue",
                        DARK, out=DARK, special=special))
settle_shells()
SPOTS = furniture_spots("arcade_tilt")

# ---------------------------------------------------------------- the brow: tilted panels, neon slashes
W_, E_, N_, S_ = WF("z", X0, -1), WF("z", X1, 1), WF("x", Z1, 1), WF("x", Z0, -1)
LH = math.hypot(1.4, YF + 0.4 - 3.4)
B_ = PF((X0, 3.4, Z0), (0, 0, 1), (-1.4, YF + 0.4 - 3.4, 0.0))
if B_.n.x > 0:
    B_.n = -B_.n
WZ_ = Z1 - Z0
SIGN = (5.0, 10.0, 0.6, 2.75)  # clear of the sign's board
for k in range(10):  # every second panel leans its own way
    a0, a1 = WZ_ * k / 10 + 0.02, WZ_ * (k + 1) / 10 - 0.02
    for (j, (q0, q1)) in enumerate(((0.06, 1.1), (1.14, 2.2), (2.24, LH - 0.04))):
        if a0 < SIGN[1] and a1 > SIGN[0] and q1 > SIGN[2] and q0 < SIGN[3]:
            continue
        e0, e1 = (0.05, 0.05) if (k + j) % 3 else (0.03, 0.14)
        B_.pts("BrowPanel", [(a, q, d) for (a, e) in ((a0, e0), (a1, e1)) for q in (q0, q1) for d in (0.0, e)], (YEL, WHITE, YEL, PINK)[(k * 3 + j * 2) % 4])
for (a, ln, mk) in ((0.9, 0.9, "neon_pink"), (2.6, 0.9, "neon_cyan"), (11.4, -0.9, "neon_cyan"), (14.1, -0.9, "neon_pink")):
    slash(B_, a, 0.2, LH - 0.2, ln, mk, 0.07, 0.0, 0.19)
for s in (Z0, Z1):  # the brow's two cheeks
    F = N_ if s == Z1 else S_
    F.pts("Cheek", [(a, y, d) for (a, y) in ((X0 - 0.06, 3.62), (X0 - 0.06, YF + 0.32), (X0 - 1.2, YF + 0.32)) for d in (0.0, 0.05)], BLUE)
saddle(W_, Z0, Z1, YF + 0.5, -T - 0.02, 0.0, 0.0, WHITE)
box("BrowLip", X0 - 1.4, X0 - 1.32, YF + 0.36, YF + 0.415, Z0 + 0.02, Z1 - 0.02, WHITE, collide=False)

# ---------------------------------------------------------------- the front under it, and the other sides
WW = [(49.5, 52.9, 0.6, 2.7), (59.1, 62.5, 0.6, 2.7)]
for (k, h) in enumerate(WW):
    glazed(W_, *h, T, 3, 17000 + k, mk=PINK, lining=DARK, dirty=0.15)
WN_ = [(-10.0, -7.0, 3.0, 4.2)]
for (W, hs, sd) in ((S_, [(-10.6, -7.8, 3.0, 4.2)], 17010), (N_, WN_, 17020)):
    for h in hs:
        glazed(W, *h, T, 3, sd, mk=PINK, lining=DARK, dirty=0.2)
pk = lambda i, j: (YEL, WHITE, YEL, BLUE, YEL, WHITE, PINK)[(i * 3 + j * 5) % 7]
top = lambda a: rf(a) - 0.36
clad_to(W_, Z0, Z1, 0.3, 3.36, lambda a: 99.0, _g(WW, 0.1) + _g([DOOR], 0.2) + [(53.5, 58.5, 2.6, 3.4)], lambda i, j: BLUE if (i + j) % 5 else PINK, 0.9, 0.77)
clad_to(S_, X0, X1, 0.3, YF, top, _g([(-10.6, -7.8, 3.0, 4.2)], 0.1) + _g([SIDE], 0.18), pk, 0.96, 0.8)
clad_to(N_, X0, X1, 0.3, YF, top, _g(WN_, 0.1), pk, 0.96, 0.8)
clad_to(E_, Z0, Z1, 0.3, YB + 0.1, lambda a: 99.0, _g([BACK], 0.18), pk, 1.0, 0.8)
coping(E_, Z0, Z1, YB + 0.5, T, WHITE)
for (W, a0, a1, d) in ((W_, Z0, Z1, [DOOR]), (S_, X0, X1, [SIDE]), (N_, X0, X1, []), (E_, Z0, Z1, [BACK])):
    band(W, a0, a1, 0.0, 0.28, 0.07, "city_concrete", _g(d, 0.16))
for W in (N_, S_):
    edge_strip(W, (IX0, rf(IX0) - 0.15), (IX1, rf(IX1) - 0.15), "neon_pink", 0.07, 0.05)
wall_lamp(S_, (SIDE[0] + SIDE[1]) / 2, SIDE[3] + 0.28)
wall_lamp(E_, (BACK[0] + BACK[1]) / 2, BACK[3] + 0.28)
cl = lambda x: 2.75 + 0.6 * (x + 13.6) / (X0 + 13.6)  # the canopy's top
for z in (53.6, 58.4):
    F = WF("x", z, 1 if z > 56 else -1)
    edge_strip(F, (-13.58, cl(-13.58) - 0.1), (X0 - 0.06, cl(X0) - 0.1), "neon_cyan", 0.08, 0.05)
F = WF("z", -13.6, -1)
n = 18
for k in range(n):  # chasing bulbs along its lip
    ball("LipBulb", F.P(53.8 + 4.4 * k / (n - 1), 2.65, 0.02), 0.055, ("bulb", "neon_yellow")[k % 2], 4, 8)
for z in (54.6, 57.4):
    downlight(-12.8, cl(-12.8) - 0.2, z, True, r_=0.13)
    fixture_light("bulb", (-12.8, 2.5, z), energy=1.7, rng=7.0)

# ---------------------------------------------------------------- the hall
plate(IX0, IX1, IZ0, IZ1, "city_carpet_blue", [(-2.4, IX1, 57.4, IZ1)])
plate(-2.2, IX1, 57.6, IZ1, "city_lino")
r = rnd(17101)
for k in range(44):  # the carpet: bolts, dots and bars
    x, z = r.uniform(IX0 + 0.5, IX1 - 0.6), r.uniform(IZ0 + 0.5, IZ1 - 0.6)
    if x > -3.0 and z > 56.8:
        continue
    mk, t, y = ("pink", "yellow", "teal", "orange")[k % 4], r.uniform(0, 180), 0.02 + 0.0105 * (k % 2)
    if k % 3:
        obox("CarpetMark", (x, y / 2 + 0.004, z), (r.uniform(0.14, 0.34), y / 2, 0.05), mk, yaw=t)
    else:
        lathe("CarpetDot", x, z, [(0.004, 0.13), (y + 0.004, 0.13)], mk, 12)
dress(lv, ins, skirt="chrome", frame=DARK, outer_frame=PINK, outer_paint="doorpaint_red", inner_paint="doorpaint", outer_state="working")
IW_, IE_, IN_, IS_ = WF("z", IX0, 1), WF("z", IX1, -1), WF("x", IZ1, -1), WF("x", IZ0, 1)
for (W, a0, a1, mk, hs) in ((IS_, IX0, IX1, "neon_cyan", [SIDE]), (IN_, IX0, -2.45, "neon_pink", []), (IE_, IZ0, 57.35, "neon_purple", [])):
    band(W, a0 + 0.08, a1 - 0.08, 2.68, 2.74, 0.04, mk, _g(hs, 0.3) + [(-11, -6.6, 2.5, 2.9)] if W is IN_ else _g(hs, 0.3))
for (W, a, y, s, u, mk) in ((IE_, 52.8, 3.2, "GAME OVER", 0.07, "neon_red"), (IN_, -4.9, 3.5, "PLAY", 0.1, "neon_yellow"), (IS_, -2.4, 3.4, "NO TILTING", 0.06, "neon_green"), (WF("z", -2.4, -1), 60.2, 3.1, "PRIZES", 0.08, "neon_pink"), (WF("x", 57.4, -1), -0.3, 3.0, "STAFF", 0.05, "neon_cyan")):
    sign_text(W, s, a, y, u, mk, 0.0, 0.035, "NeonLetter")
for (x, z, rr, sd, mk) in ((-8.8, 51.6, 1.0, 3, "neon_pink"), (-8.4, 56.0, 1.2, 4, "neon_cyan"), (-8.8, 60.2, 1.0, 3, "neon_yellow"), (-4.2, 53.2, 1.0, 5, "neon_purple"), (-4.8, 58.6, 0.8, 4, "neon_pink")):
    t = rf(x + rr) - 0.3
    light_ring((x, t - 0.8, z), rr, sd, rf(x) - 0.28, mk, turn=0.4, energy=1.9, rng=8.0)
for (x, z) in ((-0.4, 51.0), (-0.4, 55.4), (-0.4, 60.8)):
    lamp(x, rf(x) - 0.32, z, "z", 1.6, 7, dead=0.0, energy=1.6, rng=7.5)
for x in (-9.5, -6.5, -3.5, -0.8):  # beams under the falling roof
    t = rf(x + 0.08) - 0.3
    for (z0, z1) in (((IZ0, IZ1),) if x < -2.4 else ((IZ0, 57.4),)):
        box("RoofBeam", x - 0.08, x + 0.08, t - 0.24, t + 0.05, z0 + 0.01, z1 - 0.01, "city_panel_purple", collide=False)
exit_sign(IW_, 56.0, DOOR[3] + 0.24, right_of(IW_))
exit_sign(IS_, (SIDE[0] + SIDE[1]) / 2, SIDE[3] + 0.12, right_of(IS_))
litter(0.015, [(-10.5, -5.0, 51.5, 60.5)], 17201, 10, SPOTS)
weeds_along(N_, X0 + 0.5, X1 - 0.5, 17202, n=5)
weeds_along(E_, Z0 + 0.5, Z1 - 0.5, 17203, n=5)
wall_art(lv, ins, (poster, poster, poster, extinguisher), 17250, step=0.8)
