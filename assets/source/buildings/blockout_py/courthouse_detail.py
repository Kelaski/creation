# POOPVILLE COUNTY COURTHOUSE, detail pass. Run from courthouse.py after the blockout pieces exist. Roman: eight
# fluted columns under a carved frieze, three floors of arcades round a paved court hung with lanterns,
# walnut courtrooms. Shared parts: large_detail.py, roman.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [4.0 * f for f in range(NF)]
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, FZ + T, Z1 - T
YD = (YARD[0] - 0.15, YARD[1] + 0.15, YARD[2] - 0.15, YARD[3] + 0.15)
ins = lambda p: IX0 < p[0] < IX1 and -0.1 < p[1] < TOP - 0.3 and IZ0 < p[2] < IZ1 and not (YD[0] < p[0] < YD[1] and YD[2] < p[2] < YD[3])
yard = lambda q: YD[0] < q.x < YD[1] and YD[2] < q.z < YD[3]
fl = lambda q: max(0, min(NF - 1, int((q.y + 0.1) / 4.0)))
HALL = ("city_plaster_cream", "city_plaster_green", "city_plaster_blue")
COURT = lambda q: q.x > CO[1] - 0.1 and q.z > FZ + T + 3.1
OUTER = ("WallW", "WallE", "WallN", "WallFront")
cut_levels(shells(OUTER), [4.0, 8.0])
cut_shells(shells(("WallE", "Floor2", "Floor3", "Roof")), (0, 0, FZ + T + 3.1), (0, 0, 1))
cut_shells(shells(("WallN", "Floor2", "Floor3", "Roof")), (CO[1] - 0.1, 0, 0), (1, 0, 0))
cut_shells(shells(("Roof",)), (0, 0, FZ + T), (0, 0, 1))


def special(b, c, n):
    if b == "WallColumn":
        return "drop"
    if b in ("WallPortico", "WallParapet", "WallRoofRail"):
        return "city_marble"
    if b == "WallCourt" and yard(c + n * 0.06):
        return "city_stone"
    return None


paint_shells(shell_rule(ins, lambda q: "city_walnut" if COURT(q) else HALL[fl(q)], lambda q: "city_wood" if COURT(q) else "city_marble", "city_plaster_cream", out=STONE, special=special))
settle_shells()
SPOTS = furniture_spots("courthouse")

# ---------------------------------------------------------------- the portico
P_, FR = WF("x", Z0 + 0.1, -1), WF("x", FZ, -1)
for x in COLS:
    ionic_column(x, -15.2, 0.55, CT, "z")
entablature(P_, X0, X1, CT, TOP, 1.0, sign=(-6.2, 6.2), gold=False)
saddle(P_, X0, X1, H, -T - 0.02, 0.12, 0.0, MARBLE)
coffers(X0 + T, X1 - T, Z0 + 0.5, FZ, CT, size=1.85, d=0.2)
hs = []
for (k, y) in enumerate((0.0, 4.0)):
    for x in (-11.0, -7.4, -3.7, 3.7, 7.4, 11.0) + ((0.0,) if k else ()):
        h = (x - 0.75, x + 0.75, y + 1.25, y + 3.1)
        roman_window(FR, *h, T, 13000 + int(x * 3) + 40 * k, kind=(0, 2)[k])
        hs.append(h)
for (k, x) in enumerate((-9.2, -5.5, 0.0, 5.5, 9.2)):  # carved panels under the ceiling: books, coins, the scales
    relief(FR, x - 1.5, x + 1.5, 8.4, 10.3, ("book", "coin", "", "coin", "book")[k])
FR.box("ScalePost", -0.05, 0.05, 8.75, 9.9, 0.015, 0.06, "gold")
FR.box("ScaleBeam", -0.8, 0.8, 9.78, 9.86, 0.015, 0.075, "gold")
for s in (-1, 1):
    FR.box("ScaleCord", s * 0.75 - 0.012, s * 0.75 + 0.012, 9.2, 9.78, 0.015, 0.05, "gold")
    FR.pts("ScalePan", [(s * 0.75 + a, y, d) for (a, y) in ((-0.32, 9.2), (0.32, 9.2), (0.16, 9.02), (-0.16, 9.02)) for d in (0.015, 0.08)], "gold")
for k in range(4):
    band(FR, X0 + T, X1 - T, 0.25 * k + (0.02 if k else 0.0), 0.25 * k + 0.25, 0.05 + 0.025 * (k % 2), STONE, _g([DOOR], 0.45))
for y in (4.1, 8.1):
    band(FR, X0 + T, X1 - T, y - 0.1, y + 0.1, 0.06, MARBLE, _g(hs, 0.3))
for s in (-1, 1):
    FR.box("DoorPilaster", s * 1.6 - 0.2, s * 1.6 + 0.2, 0.0, 3.4, 0.0, 0.14, MARBLE)
    lantern(s * 1.84, -14.4, CT, 4.4)
    fixture_light("bulb", (s * 1.84, 4.6, -14.4), energy=1.8, rng=8.0)
    for x in (s * 9.2,):
        downlight(x, CT, -14.2, True, r_=0.18)
        fixture_light("bulb", (x, CT - 0.22, -14.2), energy=1.6, rng=10.0)
FR.box("DoorEntab", -2.0, 2.0, 3.4, 3.62, 0.0, 0.2, MARBLE)
FR.pts("DoorPediment", [(a, y, d) for (a, y) in ((-2.0, 3.62), (2.0, 3.62), (0.0, 3.96)) for d in (0.0, 0.18)], MARBLE)
plate(X0, X1, Z0, FZ, MARBLE)
checker(X0 + 0.1, X1 - 0.1, Z0 + 0.05, FZ - 0.05, 0.015, 1.4, "city_stone", [(x - 0.85, x + 0.85, -16.05, -14.35) for x in COLS])

# ---------------------------------------------------------------- the other sides
W_, E_, N_ = WF("z", X0, -1), WF("z", X1, 1), WF("x", Z1, 1)
roman_face(W_, FZ, Z1, 0.0, T, lv, 4, 1.5, 13200, doors=[SIDE], strings=(8.0,))
roman_face(E_, FZ, Z1, 0.0, T, lv, 4, 1.5, 13400, strings=(8.0,))
roman_face(N_, X0, X1, 1.0, T, lv, 7, 1.5, 13600, doors=[BACK], strings=(8.0,))
for W in (W_, E_):
    entablature(W, Z0 + 0.1, FZ, CT, TOP, 0.0, gold=False)
    saddle(W, Z0 + 0.1, Z1, H, -T - 0.02, 0.19, 0.0, MARBLE)
saddle(N_, X0, X1, H, -T - 0.02, 0.19, 0.0, MARBLE)
wall_lamp(W_, (SIDE[0] + SIDE[1]) / 2, SIDE[3] + 0.25, mk="brass")
wall_lamp(N_, (BACK[0] + BACK[1]) / 2, BACK[3] + 0.25, mk="brass")

# ---------------------------------------------------------------- the court: arches on every floor, lanterns, paving
CW = [(WF("x", YARD[2], 1), 0), (WF("x", YARD[3], -1), 0), (WF("z", YARD[0], 1), 1), (WF("z", YARD[1], -1), 1)]
for (W, ax) in CW:
    (a0, a1) = (YARD[0], YARD[1]) if ax == 0 else (YARD[2], YARD[3])
    ops = ops_of(W.axis, *sorted((W.plane, W.plane - W.out * 0.3)))
    for f in range(NF):
        y = 4.0 * f
        here = [o for o in ops if y - 0.1 < o[2] < y + 1.2]
        st = [(-8.6, -5.8, 2.6, 4.4)] if ax == 1 and W.plane < 0 else []  # the stair's head
        band(W, a0 + 0.02, a1 - 0.02, y + 3.72, y + 3.98, 0.09, MARBLE, [] if f < 2 else [])
        if f:
            band(W, a0 + 0.02, a1 - 0.02, y + 0.02, y + 0.12, 0.06, MARBLE, st)
        for (o0, o1, b0, b1) in here:
            m, R = (o0 + o1) / 2, (o1 - o0) / 2 + 0.14
            n = 11
            for k in range(n):  # the arch's stones over the opening's flat head
                t0, t1 = math.pi * k / n + 0.015, math.pi * (k + 1) / n - 0.015
                W.pts("Voussoir", [(m + q * math.cos(t), b1 + 0.06 + (0.3 if q == R else 0.5) * math.sin(t), d) for q in (R, R + 0.2) for t in (t0, t1) for d in (0.0, 0.07 + 0.02 * (k % 2))], MARBLE if k != n // 2 else "gold")
            for e in (o0 - 0.14, o1):
                W.box("ArchPost", e, e + 0.14, max(b0, y + (0.016 if f == 0 else 0.0)), b1, 0.0, 0.08, MARBLE)
            if b0 > y + 0.5:
                W.pts("ArchSill", [(a, q, d) for a in (o0 - 0.18, o1 + 0.18) for (q, d) in ((b0, 0.0), (b0 - 0.2, 0.0), (b0 - 0.05, 0.1), (b0 - 0.12, 0.1))], MARBLE)
for x in (-1.8, 2.9):
    for z in (YARD[2] - 1.6, YARD[3] + 1.6):
        for f in range(NF):
            lantern(x, z, 4.0 * f + 3.7, 4.0 * f + 2.75)
            fixture_light("bulb", (x, 4.0 * f + 2.6, z), energy=1.5, rng=6.5)
plate(*YARD, "city_paving")
checker(YARD[0] + 0.3, YARD[1] - 0.3, YARD[2] + 0.2, YARD[3] - 0.2, 0.015, 1.3, "city_marble_green", [(-5.3, 1.5, -8.6, -5.8)])
for (z, o) in ((-8.5, -1), (-5.9, 1)):  # the grand stair's flanks
    W = WF("x", z, o)
    if z == -5.9:
        W.pts("StairFlank", [(a, y, d) for (a, y) in ((1.0, 0.03), (-4.95, 0.03), (-4.95, 3.5)) for d in (0.0, 0.05)], MARBLE)
        W.pts("StairFlankIn", [(a, y, d) for (a, y) in ((-1.4, 0.3), (-4.6, 0.3), (-4.6, 2.5)) for d in (0.05, 0.065)], "city_marble_green")
for (W, a, sd) in ((CW[0][0], 5.6, 1), (CW[1][0], -4.5, 2), (CW[3][0], -2.0, 3)):
    vine(W, a, 0.1, 7.0, 13800 + sd, spread=0.6)

# ---------------------------------------------------------------- the rooms
plate(IX0, IX1, IZ0, IZ1, MARBLE, [CO])
for (a, b) in ((CO[0], YARD[0]), (YARD[1], CO[1])):
    plate(a, b, CO[2], CO[3], MARBLE)
for (a, b) in ((CO[2], YARD[2]), (YARD[3], CO[3])):
    plate(YARD[0], YARD[1], a, b, MARBLE)
dress(lv, ins, skirt="city_marble_green", rail="city_wood_dark", frame="city_wood_dark", outer_frame=MARBLE, outer_paint="doorpaint_green", inner_paint="doorpaint_red", step="city_marble", nose="brass", skip=("WallCourt",))
for f in range(NF):
    y, top, b = 4.0 * f, 4.0 * f + 3.7, 0.015 if f == 0 else 0.0
    h3 = [H3] if f == 1 else []
    coffers(IX0, CO[0], IZ0, -1.2, top, h3, size=2.1)
    coffers(CO[1], IX1, FZ + T + 3.2, IZ1, top, size=1.8, mk="city_wood_dark")
    for (x, z) in ((-9.5, -11.0), (0.6, -11.3), (9.8, -11.0), (-8.4, -5.0), (9.6, -7.4), (9.6, -2.0), (0.6, 0.4), (-9.5, 0.6)):
        pendant(x, z, top, 0.5, (x > 8) or (int(x * 3 + z) + f) % 6 != 0, energy=1.8, rng=8.0)
    rug(8.9 if f == 0 else 9.9, 11.3, -8.8, 1.2, y + b, "red_dk", "gold")
    W = WF("z", IX1, -1)
    if not any(V.axis == "z" and abs(V.plane - X1) < 0.1 and p0 < -2.4 and p1 > -5.6 and q0 < y + 3 and q1 > y + 1 for (V, p0, p1, q0, q1) in S["windows"]):
        sign_text(W, "ORDER", -4.0, y + 2.9, 0.07, "gold", 0.0, 0.035)
    litter(y + b, [(-12, -6, -12, -2), (-4, 5, -12, -10.4)], 13900 + f, 12, SPOTS)
FI = WF("x", IZ0, 1)
exit_sign(FI, 0.0, 3.42, right_of(FI))
sign_text(WF("x", CO[2], -1), "ALL RISE", 0.6, 3.36, 0.05, "brass", 0.0, 0.03)
vents(TOP, ((-10.0, -8.0), (10.0, -8.0), (10.0, 0.0)))
for (W, a0, a1, sd) in ((W_, FZ + 0.5, Z1 - 0.5, 13951), (E_, FZ + 0.5, Z1 - 0.5, 13952), (N_, X0 + 0.5, X1 - 0.5, 13953)):
    weeds_along(W, a0, a1, sd, n=7)
wall_art(lv, ins, (portrait_, sconce, picture, portrait_, wall_clock, sconce, notice_), 13980, step=1.6)
