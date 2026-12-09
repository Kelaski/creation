# LOG ROLLERS SPORTS HALL, detail pass. Run from sports_hall.py after the blockout pieces exist. Modern
# angular: white ribs round a blue box, two metal slopes folding into a valley; inside, a blue court under
# trusses and banners. Shared parts: large_detail.py, modern.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [0.0, 4.0]
IX0, IZ0, IZ1 = X0 + T, Z0 + T, Z1 - T
hs_ = lambda z: TOP * (V0 - z) / run               # the south slope's height
hn_ = lambda z: TOP * (z - V1) / run               # the north slope's
fold = lambda z: min(TOP, max(hs_(z), hn_(z), 0.0))
BLUE, YEL = "city_panel_blue", "city_panel_yellow"


def ins(p):
    if not (IZ0 < p[2] < IZ1 and p[1] > -0.1):
        return False
    if IX0 < p[0] < XM - T:
        return p[1] < TOP - 0.3
    return XM < p[0] < X1 - T and p[1] < fold(p[2]) - 0.3


cut_levels(shells(("WallW", "WallS", "WallN", "WallMid")), [2.6, 4.0])
for (z, s) in ((V0, 1), (V1, -1)):  # where the slopes' undersides meet the hall's wall
    cut_shells(shells(("WallMid",)), (XM, -0.3, z), (0, 1, s * TOP / run))


def special(b, c, n):
    if b == "RoofSlide":
        return "city_panel_white" if n.y < -0.5 else "city_panel_gray"
    if b == "WallRail":
        return BLUE
    return None


paint_shells(shell_rule(ins, lambda q: "city_concrete" if q.x > XM else ("city_oak" if q.y < 2.6 else ("city_plaster_blue" if q.y < 4.0 else "city_plaster_cream")),
                        lambda q: "city_lino", "city_panel_white", out=DARK, special=special))
settle_shells()
SPOTS = furniture_spots("sports_hall")

# ---------------------------------------------------------------- outside: blue cassettes, white ribs, high windows
N_, S_, W_, E_, M_ = WF("x", Z1, 1), WF("x", Z0, -1), WF("z", X0, -1), WF("z", X1, 1), WF("z", XM, 1)
pk = lambda i, j: BLUE if (i * 5 + j * 3) % 11 else YEL
flat = lambda a: 99.0
for (W, a0, a1, b1, dr, sd) in ((N_, X0, X1, XM, SB, 16000), (S_, X0, X1, XM, SA, 16100), (W_, Z0, Z1, Z1, WDOOR, 16200)):
    nb = int(round((b1 - a0) / 3.0))
    w = (b1 - a0) / nb
    hs = []
    for k in range(nb):
        h = (a0 + w * k + 0.5, a0 + w * (k + 1) - 0.5, 5.7, 7.3)
        if not blocked(W, *h, T, 0.1):
            glazed(W, *h, T, 2, sd + k, mk=WHITE, lining=WHITE)
            hs.append(h)
    clad_to(W, a0, a1, 0.3, H - 0.4, flat, _g(hs, 0.1) + _g([dr], 0.18), pk, 1.5, 0.79)
    band(W, a0, a1, 0.0, 0.28, 0.07, "city_concrete", _g([dr], 0.16))
    nr = int(round((a1 - a0) / 3.0)) if W is W_ else nb
    for k in range(nr + 1):  # the ribs
        a = min(max(a0 + w * k, a0 + 0.2), a1 - 0.2)
        if not dr[0] - 0.45 < a < dr[1] + 0.45:
            fin(W, a, 0.3, H - 0.45, d=0.55, w=0.17, mk=WHITE)
    coping(W, a0, a1, H, T, WHITE)
    wall_lamp(W, (dr[0] + dr[1]) / 2, dr[3] + 0.28)
wf = lambda i, j: WHITE if (i + j) % 2 else GRAY
# the hall's face over the valley, and the slopes' outer sides
SG = [(-43.45, -36.55, 3.75, 5.5)]
clad_to(M_, IZ0, V0, 0.0, TOP - 0.02, lambda z: hs_(z) + 0.04, SG, pk, 1.45, 0.8, above=True)
clad_to(M_, V0, V1, 0.3, TOP - 0.02, lambda z: 0.0, SG + _g([DOOR], 0.18), pk, 1.07, 0.8, above=True)
clad_to(M_, V1, IZ1, 0.0, TOP - 0.02, lambda z: hn_(z) + 0.04, SG, pk, 1.45, 0.8, above=True)
clad_to(E_, Z0, V0 - 0.9, 0.3, TOP, lambda z: hs_(z) - 0.36, [], wf, 1.2, 0.8)
clad_to(E_, V1 + 0.9, Z1, 0.3, TOP, lambda z: hn_(z) - 0.36, [], wf, 1.2, 0.8)
band(E_, Z0, V0 - 0.9, 0.0, 0.28, 0.07, "city_concrete")
band(E_, V1 + 0.9, Z1, 0.0, 0.28, 0.07, "city_concrete")
edge_strip(E_, (V0 - 0.5, hs_(V0 - 0.5) - 0.14), (Z0 + T, TOP - 0.14), "neon_yellow", 0.07, 0.05)
edge_strip(E_, (V1 + 0.5, hn_(V1 + 0.5) - 0.14), (Z1 - T, TOP - 0.14), "neon_yellow", 0.07, 0.05)
L = math.hypot(run, TOP)
for (z0, s) in ((V0, -1), (V1, 1)):  # seams and lane stripes up each slope
    F = PF((XM, 0.0, z0), (0, TOP, s * run), (1, 0, 0))
    if F.n.y < 0:
        F.n = -F.n
    for k in range(1, 7):
        F.box("RoofSeam", 0.3, L - 0.05, k - 0.02, k + 0.02, -0.01, 0.012, "steel")
    for (k, mk) in enumerate((YEL, "city_panel_orange", BLUE)):
        F.box("SlopeLane", 0.4, L - 0.2, 1.1 + 2.0 * k, 1.45 + 2.0 * k, -0.02, 0.023, mk)
plate(XM, X1, V0, V1, "city_paving")
mz = (DOOR[0] + DOOR[1]) / 2
M_.box("DoorHood", DOOR[0] - 0.3, DOOR[1] + 0.3, 2.98, 3.12, 0.0, 0.5, YEL)
for s in (-1, 1):
    fixture_light("bulb", (XM + 0.5, 2.8, mz + 0.7 * s), energy=1.6, rng=7.0)
    tube("HoodCan", (XM + 0.3, 2.94, mz + 0.7 * s), (XM + 0.3, 3.0, mz + 0.7 * s), 0.09, "lit", 12)

# ---------------------------------------------------------------- the court
plate(IX0, XM - T, IZ0, IZ1, "city_lino")
for (z0, z1) in ((IZ0, V0 - 0.5), (V1 + 0.5, IZ1)):
    plate(XM, X1 - T, z0, z1, "city_concrete")
CX0, CX1, CZ0, CZ1 = -43.6, -33.9, -51.2, -32.9
box("Court", CX0, CX1, 0.003, 0.026, CZ0, CZ1, "city_tile_teal", collide=False)
cx, cz = (CX0 + CX1) / 2, (CZ0 + CZ1) / 2


def line(x0, x1, z0, z1, mk="white", y=0.036):
    box("CourtLine", min(x0, x1), max(x0, x1), 0.013, y, min(z0, z1), max(z0, z1), mk, collide=False)


for x in (CX0 + 0.3, CX1 - 0.38):
    line(x, x + 0.08, CZ0 + 0.3, CZ1 - 0.3)
for z in (CZ0 + 0.3, CZ1 - 0.38, cz - 0.04):
    line(CX0 + 0.38, CX1 - 0.38, z, z + 0.08)
ring("CourtRing", (cx, cz), 1.5, 1.58, 0.023, 0.047, "yellow")
for (z, s) in ((CZ0 + 0.38, 1), (CZ1 - 0.38, -1)):  # the keys
    box("CourtKey", cx - 1.6, cx + 1.6, 0.033, 0.057, min(z, z + s * 4.2), max(z, z + s * 4.2), "orange", collide=False)
    ring("CourtRing", (cx, z + s * 4.2), 1.2, 1.28, 0.043, 0.068, "white")
IS_, IN_, IW_, IM_, G_ = WF("x", IZ0, 1), WF("x", IZ1, -1), WF("z", IX0, 1), WF("z", XM - T, -1), WF("x", GZ, -1)
for (W, y) in ((IS_, 3.5), (G_, 3.5)):  # hoops
    if W is IS_:
        W.box("HoopArm", cx - 0.5, cx + 0.5, y - 0.1, y + 0.1, 0.0, 0.5, "steel_dk")
        d = 0.5
    else:
        W.box("HoopArm", cx - 0.5, cx + 0.5, 3.74, 3.94, 0.0, 0.3, "steel_dk")
        d = 0.3
    W.box("Backboard", cx - 0.9, cx + 0.9, 2.95, 4.05, d, d + 0.05, "white")
    for (a0, a1, b0, b1) in ((-0.3, 0.3, 3.5, 3.56), (-0.3, 0.3, 3.1, 3.16), (-0.3, -0.24, 3.16, 3.5), (0.24, 0.3, 3.16, 3.5)):
        W.box("BoardMark", cx + a0, cx + a1, b0, b1, d + 0.05, d + 0.062, "red")
    c = W.P(cx, 3.06, d + 0.34)
    Q = [(c[0] + 0.23 * math.cos(2 * math.pi * k / 12), c[1], c[2] + 0.23 * math.sin(2 * math.pi * k / 12)) for k in range(12)]
    for (a, b) in zip(Q, Q[1:] + Q[:1]):
        tube("HoopRim", a, b, 0.014, "orange", 6)
        tube("HoopNet", a, (c[0] + (b[0] - c[0]) * 0.6, c[1] - 0.4, c[2] + (b[2] - c[2]) * 0.6), 0.006, "white", 5)
    W.box("HoopLug", cx - 0.07, cx + 0.07, 3.02, 3.1, d + 0.05, d + 0.13, "orange")

# ---------------------------------------------------------------- walls, trusses, banners, gallery
dress(lv, ins, skirt=BLUE, frame=DARK, outer_frame=WHITE, outer_paint="doorpaint", step="city_concrete", nose="yellow")
for (W, a0, a1) in ((WF("z", GX, 1), IZ0 + 0.05, GZ),):
    edge_band(W, a0, a1, 4.0, YEL)
edge_band(G_, GX, cx - 0.95, 4.0, YEL)
edge_band(G_, cx + 0.95, XM - T - 0.05, 4.0, YEL)
rail_stubs((GX + 0.1, GZ + 0.12), (XM - T - 0.2, GZ + 0.12), 4.0, 16301)
for k in range(6):
    z = -50.0 + 3.6 * k
    yb, yt = 6.75, 7.5
    a, b = IX0, XM - T
    for y in (yb, yt):
        box("TrussChord", a + 0.02, b - 0.02, y - 0.05, y + 0.05, z - 0.05, z + 0.05, WHITE, collide=False)
    m = 10
    for i in range(m):
        x0, x1 = a + 0.1 + (b - a - 0.2) * i / m, a + 0.1 + (b - a - 0.2) * (i + 1) / m
        tube("TrussWeb", (x0, yb if i % 2 else yt, z), (x1, yt if i % 2 else yb, z), 0.03, "steel_lt", 6)
    for x in (a + 0.1, b - 0.1):
        box("TrussShoe", x - 0.12, x + 0.12, yb - 0.2, 7.72, z - 0.09, z + 0.09, WHITE, collide=False)
    if k < 5:
        for x in (-45.6, -41.2, -36.4):  # high bays between the trusses
            t = (x, TOP - 0.3, z + 1.8)
            tube("BayStem", t, (x, 7.1, z + 1.8), 0.015, "steel_dk", 6)
            lathe("BayShade", x, z + 1.8, [(6.8, 0.32), (7.0, 0.2), (7.14, 0.07)], "steel", 14)
            lathe("BayLens", x, z + 1.8, [(6.77, 0.26), (6.81, 0.27)], "lit" if (k + int(-x)) % 7 else "bulb_dead", 14)
            if (k + int(-x)) % 7:
                fixture_light("bulb", (x, 6.5, z + 1.8), energy=2.0, rng=10.0)
    if k in (1, 2, 3, 4):  # champions' banners off the lower chord
        for (x, mk, t_) in ((-42.6, ("red", "navy", "orange", "purple")[k - 1], "1"), (-35.6, ("teal", "red", "navy", "orange")[k - 1], "2")):
            F = WF("x", z - 0.02, -1)
            _hull("Banner", [(x + p, y, z + d) for (p, y) in ((-0.45, 6.74), (0.45, 6.74), (0.45, 5.75), (-0.45, 5.75), (0.0, 5.45)) for d in (-0.02, 0.02)], mk, False)
            sign_text(F, t_, x, 6.2, 0.1, "yellow", 0.0, 0.012)
board(IM_, cz, 5.4, 4.4, 1.5, ("LOGS 2", "ROLLS 2"), ink="neon_red", u=0.1)
sign_text(IS_, "GO LOGS!", cx, 4.95, 0.1, "blue", 0.0, 0.03)
for a in (-47.8, -46.8, -45.8, -35.2, -34.2):  # wall bars
    if not any(o[0] - 0.7 < a < o[1] + 0.7 for o in (DOOR, S1, S2)):
        for s in (-0.42, 0.42):
            IM_.box("BarPost", a + s - 0.03, a + s + 0.03, 0.2, 2.55, 0.0, 0.12, "city_wood_dark")
        for k in range(12):
            IM_.tube("WallBar", (a - 0.42, 0.35 + 0.18 * k, 0.09), (a + 0.42, 0.35 + 0.18 * k, 0.09), 0.018, "wood", 6)
for (x, z) in ((-46.0, -49.4), (-46.0, -45.0), (-46.0, -40.6), (-46.0, -36.2), (-45.8, -30.4), (-41.6, -31.0), (-37.0, -31.2)):
    lamp(x, 3.7, z, "z" if x == -46.0 else "x", 1.6, 5, dead=0.0, energy=1.6, rng=7.0)
for (z, h) in ((-50.2, hs_(-50.2)), (-46.8, hs_(-46.8)), (-29.8, hn_(-29.8)), (-33.2, hn_(-33.2))):
    for x in (-31.2, -28.2):
        lamp(x, h - 0.3, z, "x", 1.5, 6, dead=0.0, energy=1.5, rng=7.0, drop=0.5)
exit_sign(IM_, mz, DOOR[3] + 0.24, right_of(IM_))
exit_sign(IW_, (WDOOR[0] + WDOOR[1]) / 2, WDOOR[3] + 0.24, right_of(IW_))
litter(4.0, [(-47.0, -44.6, -51.0, -33.0)], 16401, 8, SPOTS)
vents(TOP, ((-46.0, -50.0), (-40.0, -30.0), (-46.0, -30.0)))
weeds_along(W_, Z0 + 0.5, Z1 - 0.5, 16402, n=8)
weeds_along(S_, X0 + 0.5, X1 - 0.5, 16403, n=7)
wall_art(lv, ins, (poster, poster, extinguisher, notice_, wall_clock), 16450, step=2.0)
