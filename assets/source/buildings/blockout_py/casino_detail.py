# THE GOLDEN THRONE CASINO, detail pass. Run from casino.py after the blockout pieces exist. Roman: a giant
# order, a green copper dome with gold ribs; inside, gold and velvet, a checkered gaming floor under three
# galleries. Shared parts: large_detail.py, roman.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [4.0 * f for f in range(NF)]
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, FZ - T
ROOMS = [(IX0, IX1, -0.1, TOP - 0.4, IZ0, IZ1)]
fl = lambda q: max(0, min(NF - 1, int((q.y + 0.1) / 4.0)))
SLABS = tuple("Floor%d" % (f + 1) for f in range(1, NF))
HALL = ("city_velvet", "city_plaster_yellow", "city_velvet", "city_marble_green")
cut_levels(shells(("WallW", "WallE", "WallS", "WallFront")), [4.0, 8.0, 12.0])
cut_shells(shells(("WallW", "WallE", "Roof") + SLABS), (0, 0, BK - 0.1), (0, 0, 1))
cut_shells(shells(("Roof",)), (0, 0, FZ - T), (0, 0, 1))


def special(b, c, n):
    if b in ("WallColumn", "WallPillar"):
        return "drop"
    if b == "WallDome":
        return "city_metal_paint"
    if b in ("WallDrum", "WallPortico", "WallParapet", "WallRail"):
        return "city_marble"
    return None


paint_shells(shell_rule(ROOMS, lambda q: "city_plaster_cream" if q.z < BK - 0.1 else HALL[fl(q)],
                        lambda q: "city_lino" if q.z < BK - 0.1 else "city_carpet_purple", lambda q: "city_ceiling_tile" if q.z < BK - 0.1 else "city_velvet",
                        out=STONE, special=special))
settle_shells()
SPOTS = furniture_spots("casino")

# ---------------------------------------------------------------- the palace front
P_ = WF("x", Z1 - 0.1, 1)
FR = WF("x", FZ, 1)
for x in COLS:
    ionic_column(x, -28.9, 0.65, CT, "z")
entablature(P_, X0, X1, CT, TOP, 1.0, sign=(-5.2, 5.2))
saddle(P_, X0, X1, H, -T - 0.02, 0.12, 0.0, MARBLE)
coffers(X0 + T, X1 - T, FZ, Z1 - 0.5, CT, size=2.2, d=0.2)
hs = []
for (k, y) in enumerate((0.0, 4.6, 9.2)):
    for x in (-10.8, -6.6, 6.6, 10.8) + ((0.0,) if k else ()):
        h = (x - 0.85, x + 0.85, y + 1.3 - 0.6 * (k > 0), y + 3.3 - 0.6 * (k > 0))
        if not any(abs(s - h[2]) < 0.5 or abs(s - h[3]) < 0.3 or h[2] < s - 0.1 < h[3] for s in (4.0, 8.0, 12.0)):
            roman_window(FR, *h, T, 11000 + int(x * 3) + 40 * k, kind=k)
            hs.append(h)
band(FR, X0 + T, X1 - T, 0.0, 1.0, 0.05, "city_marble_green", _g([DOOR], 0.4))
band(FR, X0 + T, X1 - T, 1.0, 1.1, 0.09, MARBLE, _g([DOOR], 0.4) + _g([h for h in hs if h[2] < 2], 0.35))
for y in (4.1, 8.1, 12.1):
    band(FR, X0 + T, X1 - T, y - 0.1, y + 0.1, 0.06, MARBLE, _g(hs, 0.4))
for s in (-1, 1):  # gold doors' surround, a lamp and a lion-sized number two either side
    FR.box("DoorPilaster", s * 1.95 - 0.28, s * 1.95 + 0.28, 0.3, 3.5, 0.0, 0.14, "city_marble_green")
    FR.box("DoorPilCap", s * 1.95 - 0.36, s * 1.95 + 0.36, 3.5, 3.7, 0.0, 0.2, "gold")
    lantern(s * 2.9, -30.2, CT, 4.6)
    fixture_light("bulb", (s * 2.9, 4.75, -30.2), energy=2.0, rng=9.0)
FR.box("DoorEntab", -2.45, 2.45, 3.72, 3.94, 0.0, 0.2, MARBLE)
sign_text(FR, "ALL FLUSHES WIN", 0.0, 3.47, 0.034, "gold", 0.0, 0.03)
for x in (-10.8, 10.8):
    downlight(x, CT, -29.9, True, r_=0.2)
    fixture_light("bulb", (x, CT - 0.25, -29.9), energy=1.8, rng=12.0)
plate(X0, X1, FZ, Z1, MARBLE, [(-99, -98, 0, 1)])
checker(X0 + 0.1, X1 - 0.1, FZ + 0.05, Z1 - 0.05, 0.015, 1.4, "city_marble_green", [(x - 0.97, x + 0.97, -29.87, -27.9) for x in COLS])

# ---------------------------------------------------------------- the other sides
W_, E_, S_ = WF("z", X0, -1), WF("z", X1, 1), WF("x", Z0, -1)
roman_face(W_, Z0, FZ, 0.0, T, lv, 7, 1.5, 11200, doors=[WEST], strings=(8.0, 12.0))
roman_face(E_, Z0, FZ, 0.0, T, lv, 7, 1.5, 11500, doors=[EAST], strings=(8.0, 12.0))
roman_face(S_, X0, X1, 1.0, T, lv, 7, 1.5, 11800, strings=(8.0, 12.0))
for (W, d) in ((W_, WEST), (E_, EAST)):
    wall_lamp(W, (d[0] + d[1]) / 2, d[3] + 0.25, mk="brass")
    entablature(W, FZ, Z1 - 0.1, CT, TOP, 0.0, gold=False)
    saddle(W, Z0, Z1 - 0.1, H, -T - 0.02, 0.19, 0.0, MARBLE)
saddle(S_, X0, X1, H, -T - 0.02, 0.19, 0.0, MARBLE)

# ---------------------------------------------------------------- the dome: gold ribs, lit roundels, a crown
for k in range(12):
    t = 2 * math.pi * (k + 0.5) / 12
    P = [(DC[0] + (r_ + 0.02) * math.cos(t), TOP + y, DC[1] + (r_ + 0.02) * math.sin(t)) for (y, r_) in DOME]
    for (a, b) in zip(P, P[1:]):
        tube("DomeRib", a, b, 0.1, "gold", 8)
    t = 2 * math.pi * k / 12
    c = (DC[0] + (DR - 0.06) * math.cos(t), TOP + 0.62, DC[1] + (DR - 0.06) * math.sin(t))
    o = (DC[0] + (DR + 0.05) * math.cos(t), TOP + 0.62, DC[1] + (DR + 0.05) * math.sin(t))
    tube("DrumEye", c, o, 0.3, "gold", 14)
    q = (DC[0] + (DR + 0.07) * math.cos(t), TOP + 0.62, DC[1] + (DR + 0.07) * math.sin(t))
    tube("DrumGlow", ((c[0] + DC[0] * 0.02) / 1.02, c[1], (c[2] + DC[1] * 0.02) / 1.02), q, 0.21, "lit", 14)
lathe("DrumCornice", DC[0], DC[1], [(TOP + 1.02, DR + 0.05), (TOP + 1.1, DR + 0.16), (TOP + 1.2, DR + 0.16), (TOP + 1.22, DR - 0.1)], MARBLE, 24)
lathe("Finial", DC[0], DC[1], [(TOP + 9.1, 0.42), (TOP + 9.3, 0.3), (TOP + 9.45, 0.12)], "gold", 14)
ball("FinialBall", (DC[0], TOP + 9.62, DC[1]), 0.22, "gold", 6, 12)

# ---------------------------------------------------------------- the gaming hall
HL = (IX0, IX1, BK, IZ1)
plate(IX0, IX1, IZ0, BK - 0.2, "city_lino")
plate(*HL, "city_carpet_purple")
plate(*VOID, MARBLE, y1=0.024)
checker(*VOID, 0.024, 1.4, "red_dk")
dress(lv, ROOMS, skirt="gold", rail="gold", frame="gold", outer_frame=MARBLE, outer_paint="doorpaint_red", inner_paint="doorpaint_red", step="city_concrete")
PIL = ((-7.6, -49.6), (7.6, -49.6), (-7.6, -34.4), (7.6, -34.4), (-7.6, -42.0), (7.6, -42.0))
for (x, z) in PIL:
    ionic_column(x, z, 0.42, TOP - 0.4, "z", through=[(4.0 * f - 0.3, 4.0 * f) for f in range(1, NF)])
for f in range(1, NF):
    y = 4.0 * f
    for (W, a0, a1) in ((WF("z", VOID[0], 1), VOID[2], VOID[3]), (WF("z", VOID[1], -1), VOID[2], VOID[3]), (WF("x", VOID[2], 1), VOID[0], VOID[1]), (WF("x", VOID[3], -1), VOID[0], VOID[1])):
        W.box("GalleryEdge", a0 + 0.08, a1 - 0.08, y - 0.34, y - 0.02, 0.0, 0.06, "gold")
        n = 22
        for k in range(n):  # marquee bulbs round every gallery
            p = a0 + 0.35 + (a1 - a0 - 0.7) * k / (n - 1)
            ball("GalleryBulb", W.P(p, y - 0.18, 0.07), 0.05, ("bulb", "neon_red")[(k + f) % 2], 3, 6)
    for (x, o) in ((VOID[0], 1), (VOID[1], -1)):
        W = WF("z", x, o)
        for k in range(7):
            W.box("RailPanel", VOID[2] + 2.0 * k + 0.15, VOID[2] + 2.0 * k + 1.85, y + 0.12, y + 0.76, 0.0, 0.03, "city_velvet")
for f in range(NF):
    y, top, b = 4.0 * f, 4.0 * f + 3.7 if f < NF - 1 else TOP - 0.4, 0.015 if f == 0 else 0.0
    coffers(*HL, top, [VOID] + [(x - 0.7, x + 0.7, z - 0.7, z + 0.7) for (x, z) in PIL], size=2.3)
    for (x, z) in ((-10.8, -46.0), (-10.8, -38.0), (10.8, -46.0), (10.8, -38.0), (0.0, -51.0), (0.0, -33.4), (-10.8, -33.2), (10.8, -33.2)):
        pendant(x + 0.0, z + 0.0, top, 0.55, (x * 3 + z + f) % 7 != 0, energy=1.7, rng=7.5)
    for (x, z) in ((-9.5, -56.5), (9.0, -56.5), (-2.0, -54.2)):
        lamp(x, top, z, "x", 1.8, f, dead=0.04)
    litter(y + b, [(-12, 12, IZ0 + 1, BK - 1), (-12, -9, -50, -33)], 12000 + f, 12, SPOTS)
for (c, rr) in (((0.0, 11.8, -42.0), 1.0), ((-3.6, 9.8, -45.6), 1.0), ((3.6, 9.8, -38.4), 1.0)):
    chandelier(c, TOP - 0.4, energy=2.6, rng=12.0)
for (k, rr) in enumerate((6.2, 4.6, 3.0)):  # rings of bulbs on the ceiling under the dome
    ring("CeilingRing", (0.0, -42.0), rr - 0.16, rr, TOP - 0.5, TOP - 0.4, "gold")
    n = int(rr * 5)
    for i in range(n):
        t = 2 * math.pi * i / n
        ball("CeilingBulb", ((rr - 0.08) * math.cos(t), TOP - 0.53, -42.0 + (rr - 0.08) * math.sin(t)), 0.06, "bulb", 3, 6)
B_ = WF("x", BK, 1)
for (y, s, mk) in ((2.9, "CASH OUT", "neon_green"), (6.9, "LOOSE SLOTS", "neon_pink"), (10.9, "ROYAL FLUSH", "neon_yellow"), (14.8, "HIGH ROLLERS", "neon_red")):
    sign_text(B_, s, 11.2 if y < 4 else 0.0, y, 0.06 if y < 4 else 0.1, mk, 0.0, 0.035, "NeonLetter")
IF = WF("x", IZ1, -1)
exit_sign(IF, 0.0, 3.42, right_of(IF))
vents(TOP, ((-10.0, -57.0), (10.0, -57.0), (-11.0, -33.0)))
for (W, a0, a1, sd) in ((W_, Z0 + 0.5, FZ - 0.5, 12101), (E_, Z0 + 0.5, FZ - 0.5, 12102), (S_, X0 + 0.5, X1 - 0.5, 12103)):
    weeds_along(W, a0, a1, sd, n=8)
vine(S_, -12.4, 0.1, 7.0, 12111, spread=0.8)
wall_art(lv, ROOMS, lambda W, y: (poster, notice_, wall_clock, extinguisher, radiator) if W.P(W.plane, 0, 0.2)[2] < BK - 0.1 and W.axis == "x" else (mirror, sconce, portrait_, sconce, picture), 12150, step=1.5)
