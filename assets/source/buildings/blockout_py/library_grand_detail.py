# POOPVILLE CENTRAL LIBRARY, detail pass. Run from library_grand.py after the blockout pieces exist. Roman: a
# colonnade round two sides under a carved frieze; a tall reading room with walls of books, a gallery
# round its well, green lamps. Shared parts: large_detail.py, roman.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [0.0, 4.0]
IX0, IX1, IZ0, IZ1 = WX + T, X1 - T, WZ + T, Z1 - T
ROOMS = [(IX0, IX1, -0.1, TOP - 0.3, IZ0, IZ1)]
WELL = (32.6, 36.4, 35.4, 38.8)
cut_levels(shells(("WallW", "WallS", "WallE", "WallN")), [4.0])
cut_shells(shells(("Roof",)), (IX0, 0, 0), (1, 0, 0))
cut_shells(shells(("Roof",)), (0, 0, IZ0), (0, 0, 1))


def special(b, c, n):
    if b == "WallColumn":
        return "drop"
    if b in ("WallPortico", "WallParapet"):
        return "city_marble"
    return "city_walnut" if b == "WallStair" else None


paint_shells(shell_rule(ROOMS, lambda q: "city_plaster_green" if q.y < 3.9 else "city_plaster_cream", lambda q: "city_wood", "city_plaster_cream", out=STONE, special=special))
settle_shells()
SPOTS = furniture_spots("library_grand")

# ---------------------------------------------------------------- the colonnade
PW_, PS_, IW, IS = WF("z", X0, -1), WF("x", Z0, -1), WF("z", WX, -1), WF("x", WZ, -1)
for z in COLS_W:
    ionic_column(26.9, z, 0.42, CT, "x")
for x in COLS_S:
    ionic_column(x, 30.9, 0.42, CT, "z")
entablature(PW_, Z0, Z1, CT, TOP, 0.0, sign=(33.4, 42.6), gold=True)
entablature(PS_, X0, X1, CT, TOP, 1.0, gold=True)
saddle(PW_, Z0, Z1, H, -T - 0.02, 0.12, 0.0, MARBLE)
saddle(PS_, X0, X1, H, -T - 0.02, 0.12, 0.0, MARBLE)
coffers(X0 + 1.4, WX, 32.2, Z1 - T, CT, size=1.9, d=0.14)
coffers(X0 + 1.4, X1 - T, Z0 + 1.4, 32.0, CT, size=1.7, d=0.14)
hs = {}
for (W, spots, d) in ((IW, (34.6, 36.2, 40.8, 43.4), DOOR), (IS, (30.4, 32.2, 36.8, 38.6), SDOOR)):
    hs[W] = []
    for y in lv:
        for a in spots + (((d[0] + d[1]) / 2,) if y else ()):
            h = (a - 0.5, a + 0.5, y + 1.1, y + 2.9)
            if not blocked(W, *h, T, 0.1):
                roman_window(W, *h, T, 14000 + int(a * 7) + int(y), kind=1 if y < 1 else 2, nx=2)
                hs[W].append(h)
    (a0, a1) = (WZ, Z1 - T) if W is IW else (WX, X1 - T)
    for k in range(4):
        band(W, a0, a1, 0.25 * k + (0.02 if k else 0.0), 0.25 * k + 0.25, 0.05 + 0.025 * (k % 2), STONE, _g([d], 0.25) + _g(hs[W], 0.3))
    band(W, a0, a1, 3.98, 4.16, 0.05, STONE, _g(hs[W], 0.35))
    c = (d[0] + d[1]) / 2
    for s in (-1, 1):
        e = (d[1] if s > 0 else d[0]) + s * 0.24
        W.box("DoorPilaster", e - 0.12, e + 0.12, 0.0, d[3] + 0.16, 0.0, 0.12, MARBLE)
    W.box("DoorEntab", d[0] - 0.45, d[1] + 0.45, d[3] + 0.18, d[3] + 0.4, 0.0, 0.18, MARBLE)
    sign_text(W, "READ" if W is IS else "SHHH", c, 3.62, 0.05, "gold", 0.0, 0.03)
for (x, z) in ((27.85, 35.1), (27.85, 41.0), (30.6, 31.9), (36.0, 31.9), (27.85, 31.9)):
    lantern(x, z, CT, 4.5)
    fixture_light("bulb", (x, 4.65, z), energy=1.5, rng=7.5)
plate(X0, WX, Z0, Z1 - T, MARBLE)
plate(WX, X1 - T, Z0, WZ, MARBLE)
checker(27.6, WX - 0.1, 32.8, Z1 - T - 0.1, 0.015, 1.15, "city_marble_green")
checker(27.6, X1 - T - 0.1, 31.6, 32.7, 0.015, 1.1, "city_marble_green")

# ---------------------------------------------------------------- the plain sides
E_, N_ = WF("z", X1, 1), WF("x", Z1, 1)
roman_face(E_, WZ, Z1, 0.0, T, lv, 5, 1.2, 14200, h=(1.1, 2.9), kinds=(1, 2))
roman_face(N_, WX, X1, 1.0, T, lv, 4, 1.2, 14400, h=(1.1, 2.9), kinds=(1, 2))
saddle(E_, WZ, Z1, H, -T - 0.02, 0.19, 0.0, MARBLE)
saddle(N_, X0, X1, H, -T - 0.02, 0.19, 0.0, MARBLE)
for (W, a0, a1) in ((E_, Z0, WZ), (N_, X0, WX)):
    for k in range(4):
        band(W, a0, a1, 0.25 * k + (0.02 if k else 0.0), 0.25 * k + 0.25, 0.05 + 0.025 * (k % 2), STONE)
    relief(W, (a0 + a1) / 2 - 0.9, (a0 + a1) / 2 + 0.9, 3.6, 5.4, "book")

# ---------------------------------------------------------------- the reading room
plate(IX0, IX1, IZ0, IZ1, "city_wood")
dress(lv, ROOMS, skirt="city_wood_dark", rail=None, frame="city_wood_dark", outer_frame=MARBLE, outer_paint="doorpaint_green", step="city_wood", nose="brass")
r = rnd(14500)


def books(W, a0, a1, y, rows=5):
    """Shelves of books built into a wall, from floor y (22 cm deep, like the skirting: nothing to climb)."""
    h = 2.5 / rows
    W.box("CaseBack", a0, a1, y + 0.16, y + 2.75, 0.0, 0.02, "city_wood_dark")
    n = max(1, int(round((a1 - a0) / 1.3)))
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        W.box("CasePost", max(a0, a - 0.04), min(a1, a + 0.04), y + 0.16, y + 2.8, 0.02, 0.2, "city_walnut")
    W.box("CaseTop", a0 - 0.05, a1 + 0.05, y + 2.8, y + 2.95, 0.0, 0.24, "city_walnut")
    for j in range(rows):
        q = y + 0.2 + h * j
        for k in range(n):
            p, e = a0 + (a1 - a0) * k / n + 0.04, a0 + (a1 - a0) * (k + 1) / n - 0.04
            W.box("CaseShelf", p, e, q - 0.03, q, 0.02, 0.19, "city_walnut")
            while p < e - 0.16:  # books in runs of one color: a wall of them stays cheap
                w = min(r.uniform(0.07, 0.24), e - p)
                if r.random() > 0.12:
                    W.box("CaseBooks", p + 0.004, p + w - 0.004, q, q + r.uniform(0.28, h - 0.09), 0.02, r.uniform(0.14, 0.17), r.choice(("red", "navy", "green_dk", "orange", "wood", "teal", "red_dk", "poster1")))
                p += w


IE, IN_, II, IO = WF("z", IX1, -1), WF("x", IZ1, -1), WF("z", IX0, 1), WF("x", IZ0, 1)
wins = [(V, p0, p1, q0) for (V, p0, p1, q0, _q1) in S["windows"]]
for (W, plane, spans) in ((IE, X1, ((33.3, 40.8),)), (II, WX, ((33.3, 41.0),)), (IO, WZ, ((29.4, 39.4),))):
    for y in lv:
        for (a0, a1) in spans:
            stops = sorted([a0, a1] + [q for (V, p0, p1, q0) in wins if V.axis == W.axis and abs(V.plane - plane) < 0.02 and abs(q0 - y) < 1.5 for q in (p0 - 0.2, p1 + 0.2)]
                           + [q for d in ((DOOR if W is II else SDOOR),) if W is not IE and y < 1 for q in (d[0] - 0.25, d[1] + 0.25)])
            for (p0, p1) in zip(stops[::2], stops[1::2]):
                if p1 - p0 > 0.6:
                    books(W, p0, p1, y)
for (W, a0, a1) in ((WF("z", WELL[0], 1), WELL[2], WELL[3]), (WF("z", WELL[1], -1), WELL[2], WELL[3]), (WF("x", WELL[2], 1), WELL[0], WELL[1]), (WF("x", WELL[3], -1), WELL[0], WELL[1])):
    W.box("WellEdge", a0 + 0.06, a1 - 0.06, 3.66, 3.98, 0.0, 0.05, "city_walnut")
    for k in range(5):
        c = a0 + (a1 - a0) * (k + 0.5) / 5
        disc(W, c, 3.82, 0.08, 0.05, 0.07, "gold", "WellStud", 12)
coffers(IX0, IX1, IZ0, 41.0, 3.7, [WELL], size=1.7, mk="city_wood_dark")
coffers(IX0, IX1, IZ0, 41.4, TOP - 0.3, size=2.1, mk="city_marble")
chandelier((34.5, 6.2, 37.1), TOP - 0.3, dead=(3,), energy=2.4, rng=10.0)
for (x, z, y) in ((30.8, 35.0, 3.7), (30.8, 39.6, 3.7), (38.2, 34.8, 3.7), (38.2, 39.2, 3.7), (34.5, 34.2, 3.7), (34.5, 39.8, 3.7), (38.6, 43.6, 3.7), (30.2, 43.8, 3.7), (30.8, 35.0, 7.7), (38.2, 35.0, 7.7), (30.6, 40.2, 7.7), (38.4, 40.6, 7.7), (38.4, 44.4, 7.7)):
    pendant(x, z, y, 0.5, True, energy=1.5, rng=6.5)
rug(32.0, 37.0, 35.9, 38.7, 0.015, "green_dk", "gold")
for (W, d) in ((II, DOOR), (IO, SDOOR)):
    exit_sign(W, (d[0] + d[1]) / 2, d[3] + 0.32, right_of(W))
litter(4.0, [(29.8, 32.0, 34.5, 41.0), (37.0, 39.0, 34.5, 40.0)], 14601, 10, SPOTS)
vents(TOP, ((38.0, 35.0), (38.0, 44.0)))
weeds_along(E_, WZ + 0.5, Z1 - 0.5, 14701, n=6)
weeds_along(N_, X0 + 0.5, X1 - 0.5, 14702, n=6)
vine(E_, 45.2, 0.1, 5.0, 14703, spread=0.5)
wall_art(lv, ROOMS, (portrait_, picture, sconce, wall_clock), 14800, step=1.4)
