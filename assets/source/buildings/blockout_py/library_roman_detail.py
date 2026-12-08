# POOPVILLE BRANCH LIBRARY, detail pass. Run from library_roman.py after the blockout pieces exist
# (start(..., detail=True)). The bank's bigger sister (roman.py: the same columns, walls, door and lamps)
# with a whole pediment and a tiled roof; inside, a rotunda reading room under a skylight, walnut
# panelling, oak stacks, a card catalog, and a gallery whose balustrade is long gone.
# Detail adds no collision (the blockout's bodies stay as they are); the solid furniture is the kit's,
# placed in props/buildings/library_roman.tscn. Godot world coordinates, before the arena turns it.
# Names from library_roman.py: T, X0, X1, Z0, Z1, FZ, H, COLUMNS, ROTUNDA, DOOR, BACK, S_OPEN, W_OPEN,
# LA, LB, SZ0, SZ1, WELL, ROOF_HOLE.

PZ = Z0 + 0.2  # the portico's front plane
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, FZ + T, Z1 - T  # the rooms' inner faces
MC = 28.6      # the facade's middle
CZ = 26.5      # the rotunda's middle (x MC)
DADO = 1.2
CITY.update({"shingle_red": ("boards", 1.0, (0.62, 0.40, 0.38))})
exec(open(PY + "roman.py").read())


def _in(p):
    return IX0 - 0.01 < p.x < IX1 + 0.01 and IZ0 - 0.01 < p.z < IZ1 + 0.01 and p.y < 8.0


def _rule(shell, base, c, n):
    if shell == "ramp" or base == "WallColumn":
        return None  # drawn as steps / as fluted shafts below
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "WallPediment":
        return None if n.y < -0.9 else ("city_shingle_red" if n.y > 0.5 else "city_marble")
    if base == "WallPortico":
        return None if n.y > 0.9 else ("city_plaster_cream" if n.y < -0.9 else "city_marble")
    if shell == "stone":
        q = c + n * 0.05
        if n.y <= 0.3 and _in(q):
            return "city_walnut" if c.y < DADO or 4.0 < c.y < 4.0 + DADO else "city_plaster_green"
        return "city_stone"
    if shell == "floor":
        return "city_wood" if n.y > 0.9 else "city_plaster_cream"
    if shell == "roof":
        return "city_roof_tar" if n.y > 0.9 else ("city_plaster_cream" if n.y < -0.9 else "city_concrete")
    return "city_plaster_cream"


_stone = [o for o in shells() if o["shell"] == "stone"]
cut_levels(_stone, (DADO, 3.7, 4.0, 4.0 + DADO, 8.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("library_roman")

FF = WF("x", FZ, -1)     # the front wall, behind the columns
FP = WF("x", PZ, -1)     # the portico's front
FW = WF("z", X0, -1)
FE = WF("z", X1, 1)
FB = WF("x", Z1, 1)
IF, IW, IE, IB = FF.inner(T), FW.inner(T), FE.inner(T), FB.inner(T)
BOARDED = [(WF(ax, f_, o_), a0, a1, y0, y1) for (ax, f_, o_, a0, a1, y0, y1) in S["boarded"]]
E_PANES = [(a0, a1, y0, y1) for (W, a0, a1, y0, y1) in BOARDED if W.axis == "z"]
B_PANES = [(a0, a1, y0, y1) for (W, a0, a1, y0, y1) in BOARDED if W.axis == "x"]

# ---------------------------------------------------------------- floors
box("FloorPlate", IX0, IX1, 0.0, 0.015, IZ0, IZ1, "city_marble", collide=False)
box("PorticoPlate", X0, X1, 0.0, 0.03, PZ - 0.1, FZ, "city_marble", collide=False)
for (d, f0, f1) in ((DOOR, FZ, FZ + T), (BACK, Z1 - T, Z1)):
    box("DoorSill", d[0] + 0.01, d[1] - 0.01, 0.0, 0.02, f0, f1, "city_marble_green", collide=False)
for k in range(7):  # the portico's paving bands
    x = X0 + 1.7 + 2.1 * k
    box("PorticoBand", x - 0.12, x + 0.12, 0.0, 0.038, PZ + 0.1, FZ - 0.2, "city_marble_green", collide=False)
box("StackFloor", IX0 + 0.04, 24.6, 0.0, 0.022, IZ0 + 0.04, IZ1 - 0.04, "city_wood", collide=False)  # boards under the stacks
box("StackFloorEdge", 24.6, 24.7, 0.0, 0.027, IZ0 + 0.04, IZ1 - 0.04, "city_walnut", collide=False)
# The rotunda's inlay: a green border between the columns, a medallion in the middle.
for x in (25.7, 31.4):
    box("Inlay", x, x + 0.1, 0.0, 0.023, 23.95, 29.05, "city_marble_green", collide=False)
for (x0, x1, z) in ((26.0, 27.98, 23.8), (29.22, 31.2, 23.8), (26.0, 31.2, 29.1)):  # the front bar stops at the runner
    box("Inlay", x0, x1, 0.0, 0.023, z, z + 0.1, "city_marble_green", collide=False)
ring("Medallion", (MC, CZ), 0.5, 0.62, 0.0, 0.023, "city_marble_green", 28)
for k in range(8):
    t = 2 * math.pi * k / 8
    L = 0.44 if k % 2 == 0 else 0.3
    _hull("Star", [(MC + p * math.cos(t + u), y, CZ + p * math.sin(t + u)) for y in (0.0, 0.023) for (p, u) in ((0.06, 0.0), (0.13, 0.39), (0.13, -0.39), (L, 0.0))],
          "gold" if k % 2 == 0 else "city_marble_green", False)
box("Runner", 28.0, 29.2, 0.0, 0.026, 21.2, 25.6, "book_r", collide=False)
box("RunnerField", 28.12, 29.08, 0.0, 0.034, 21.32, 25.48, "book_br", collide=False)

# ---------------------------------------------------------------- columns
for x in COLUMNS:
    ionic_column(x, 19.0, 0.5, 7.4, "z")
for (x, z) in ROTUNDA:
    ionic_column(x, z, 0.35, 7.7, "x", through=((3.7, 4.0),))

# ---------------------------------------------------------------- entablature and pediment
for (y0, y1, d) in ((7.4, 7.52, 0.03), (7.52, 7.66, 0.055)):
    FP.box("Architrave", X0 - d, X1 + d, y0, y1, 0.0, d, "city_marble")
    for W in (FW, FE):
        W.box("Architrave", PZ, FZ, y0, y1, 0.0, d, "city_marble")
SW = 3.62  # half the sign carrier's width: the frieze stops at it
for s in (-1, 1):
    lo, hi = sorted((MC + s * 8.12, MC + s * SW))
    FP.box("Geison", lo, hi, 8.34, 8.44, 0.0, 0.14, "city_marble")
    a = lo + 0.1
    while a + 0.13 < hi:
        FP.box("Dentil", a, a + 0.13, 8.27, 8.34, 0.0, 0.095, "city_marble")
        a += 0.27
    for k in range(4):  # triglyphs along the frieze, a gilt rosette between each pair
        c = MC + s * (4.15 + 1.15 * k)
        for g in (-0.12, 0.0, 0.12):
            FP.box("Triglyph", c + g - 0.045, c + g + 0.045, 7.74, 8.2, 0.0, 0.05, "city_marble")
        if k < 3:
            disc(FP, c + s * 0.575, 7.97, 0.14, 0.0, 0.05, "gold", "Rosette", 14)
    # (the raking cornice lies on the pediment's face, its top on the roof's slope: nothing rises over the blockout's top)
    for (w0, w1, d) in ((0.2, 0.07, 0.16), (0.07, 0.0, 0.22)):
        FP.pts("Raking", [(a_, y_ - w_, d_) for (a_, y_) in ((MC + s * 8.0, H), (MC, H + 1.1)) for w_ in (w0, w1) for d_ in (0.0, d)], "city_marble")
open_book(FP, MC, 9.22, 0.42, 0.0)
for k in range(9):  # coffers under the portico roof
    x = X0 + 0.3 + k * 1.9
    box("CofferRib", x, min(x + 0.2, X1 - 0.02), 7.3, 7.4, PZ + 0.05, FZ, "city_marble", collide=False)
for z in (FZ - 0.18, FZ - 1.2):
    box("CofferRib", X0 + T, X1 - T, 7.31, 7.4, z, z + 0.16, "city_marble", collide=False)
for (a0, a1) in ((X0, X0 + T), (X1 - T, X1)):  # the side walls' ends (antae)
    FP.box("AntaBase", a0 - 0.04, a1 + 0.04, 0.03, 0.4, 0.0, 0.06, "city_marble")
    FP.box("AntaCap", a0 - 0.04, a1 + 0.04, 7.05, 7.4, 0.0, 0.045, "city_marble")

# ---------------------------------------------------------------- side and back walls
ashlar(FW, PZ, Z1, FZ, Z1, 0.0, [(18.26, 7.4), (21.0, 7.7), (26.2, 7.7), (29.8, 7.7)], _g(W_OPEN, 0.16))
ashlar(FE, PZ, Z1, FZ, Z1, 0.0, [(18.26, 7.4), (20.66, 7.7), (24.0, 7.7), (27.8, 7.7), (31.24, 7.7)], _g(E_PANES, 0.16))
ashlar(FB, X0, X1, X0, X1, 1.0, [(20.66, 7.7), (24.9, 7.7), (31.7, 7.7), (35.94, 7.7)], _g([BACK], 0.16))
saddle(FB, X0 - 0.17, X1 + 0.17, H, -T - 0.03, 0.19, 0, "city_stone")
for W in (FW, FE):
    saddle(W, FZ, Z1 - 0.02, H, -T - 0.03, 0.19, 0, "city_stone")
relief(FW, 22.0, 25.8, 4.75, 7.1, "book")
relief(FW, 22.0, 23.5, 1.5, 3.6)
relief(FW, 27.1, 29.5, 1.5, 3.6, "book")
relief(FE, 25.0, 27.4, 4.75, 7.1)
relief(FE, 25.0, 27.4, 1.5, 3.6, "book")
relief(FE, 28.8, 30.9, 4.75, 7.1, "book")
relief(FE, 28.8, 30.9, 1.5, 3.6)
relief(FB, 26.9, 30.3, 4.75, 7.1, "book")
relief(FB, 21.7, 24.5, 1.5, 3.6)
relief(FB, 25.85, 27.4, 1.5, 3.6)
relief(FB, 29.9, 31.35, 1.5, 3.6)
relief(FB, 32.7, 35.5, 1.5, 3.6)
relief(FF, 21.9, 25.3, 1.2, 3.4, "book")
relief(FF, 31.95, 35.35, 1.2, 3.4, "book")
relief(FF, 27.2, 30.0, 4.95, 6.85)
relief(FF, 32.6, 34.7, 4.95, 6.65)

# ---------------------------------------------------------------- windows and doors
for (i, (W, a0, a1, y0, y1)) in enumerate(BOARDED):
    window_boarded(W, a0, a1, y0, y1, T, 920 + i, frame="frame_green", planks=2)
for (i, (W, q)) in enumerate([(FF, q) for q in S_OPEN] + [(FW, q) for q in W_OPEN]):
    window_open(W, q[0], q[1], q[2], q[3], T, 930 + i, frame="frame_green")
doorway(FF, DOOR[0], DOOR[1], DOOR[3], T, mk="city_walnut", state="working", paint="paintwood_red")
doorway(FB, BACK[0], BACK[1], BACK[3], T, mk="city_walnut", state="working", paint="paintwood_red")
aedicule(FF, MC, "city_marble_green")
disc(FF, MC, 3.76, 0.19, 0.1, 0.12, "gold", "DoorMedal", 18)
FF.box("DoorMedalBook", MC - 0.1, MC + 0.1, 3.7, 3.83, 0.12, 0.14, "city_marble")
plaque(FF, MC - 2.0, 1.5, 0.42, 0.56, "brass")  # opening hours
for k in range(4):
    FF.box("HoursLine", MC - 2.13, MC - 1.87 + (0.04 if k % 2 else 0.0), 1.66 - 0.1 * k, 1.69 - 0.1 * k, 0.02, 0.03, "black")
A = 31.35  # the night book return, jammed full
FF.box("ReturnBody", A - 0.36, A + 0.36, 0.55, 1.75, 0.0, 0.1, "steel_dk")
FF.box("ReturnFace", A - 0.3, A + 0.3, 0.62, 1.68, 0.1, 0.12, "green_paint")
FF.box("ReturnSlot", A - 0.24, A + 0.24, 1.28, 1.46, 0.12, 0.13, "black")
FF.box("ReturnLip", A - 0.27, A + 0.27, 1.22, 1.27, 0.12, 0.22, "brass")
for (da, dy, mk, tilt) in ((-0.14, 1.34, "book_r", 8), (0.0, 1.36, "book_y", -5), (0.14, 1.345, "book_b", 12)):
    FF.obox("ReturnBook", A + da, dy, 0.16, 0.055, 0.045, 0.07, mk, tilt=tilt)
FF.box("ReturnPlate", A - 0.2, A + 0.2, 0.85, 1.05, 0.12, 0.13, "paper")
for k in range(2):
    FF.box("ReturnLine", A - 0.15, A + 0.15 - 0.06 * k, 0.97 - 0.07 * k, 0.995 - 0.07 * k, 0.13, 0.137, "black")

# ---------------------------------------------------------------- stairs and the gallery
stairs("z", LA[0], LA[1], SZ1, SZ0, 0.0, 4.0, mk="city_marble", nose="brass")
stairs("z", LB[0], LB[1], SZ0, SZ1, 4.0, 8.0, mk="city_marble", nose="brass")
# The flights' open sides: a walnut spandrel under an oak rail that follows the steps.
for (W, zl, zh, y) in ((WF("z", LA[0], -1), SZ1, SZ0, 0.0), (WF("z", LB[0], -1), SZ0, SZ1, 4.0), (WF("z", LB[1], 1), SZ0, SZ1, 4.0)):
    s = 1 if zh > zl else -1
    lo, hi = zl + s * 0.69, zh - s * 0.2
    run = lambda a, dy: y + 0.8 * abs(a - zl) + dy
    W.pts("StairSpandrel", [(a, v, d) for (a, v) in ((lo, y + 0.2), (hi, y + 0.2), (hi, run(hi, -0.35))) for d in (0.0, 0.022)], "city_walnut")
    W.pts("StairRail", [(a, run(a, dy), d) for a in (lo, hi) for dy in (-0.35, -0.25) for d in (0.0, 0.045)], "city_oak")
    W.box("StairStile", min(hi, hi + s * 0.1), max(hi, hi + s * 0.1), y + 0.2, run(hi, -0.25), 0.0, 0.052, "city_oak")
    W.box("StairPlinth", min(lo, hi + s * 0.1), max(lo, hi + s * 0.1), y + 0.03, y + 0.2, 0.0, 0.038, "city_wood_dark")
r = rnd(941)
wx0, wx1, wz0, wz1 = WELL
for (W, a0, a1) in ((WF("x", wz0, 1), wx0, wx1), (WF("x", wz1, -1), wx0, wx1), (WF("z", wx0, 1), wz0, wz1), (WF("z", wx1, -1), wz0, wz1)):
    W.box("WellFascia", a0, a1, 3.72, 3.97, 0.0, 0.075, "city_marble")
    a = a0 + 0.2
    while a + 0.12 < a1 - 0.1:
        W.box("FasciaDentil", a, a + 0.12, 3.8, 3.9, 0.075, 0.11, "city_marble")
        a += 0.3
    W.box("WellKerb", a0, a1, 4.0, 4.018, -0.3, -0.02, "city_marble")
    a = a0 + 0.45
    while a < a1 - 0.4:  # what is left of the balustrade: ankle-high stumps
        if r.random() < 0.6:
            c = W.P(a, 4.0, -0.15)
            lathe("Stump", c[0], c[2], [(4.018, 0.07), (4.05, 0.07), (4.07 + r.uniform(0.0, 0.07), 0.045)], "city_marble", 8)
        a += 0.36

# ---------------------------------------------------------------- panelling, skirting, mouldings
LANE = (SZ0 - 0.1, SZ1 + 0.1)
F_IN = _g([DOOR], 0.16) + _g(S_OPEN, 0.1)
W_IN = _g(W_OPEN, 0.1)
E_IN = _g(E_PANES, 0.12)
B_IN = _g([BACK], 0.16) + _g(B_PANES, 0.12)
for (W, a0, a1, holes) in ((IF, IX0, IX1, F_IN), (IB, IX0, IX1, B_IN), (IW, IZ0 + 0.06, IZ1 - 0.06, W_IN), (IE, IZ0 + 0.06, IZ1 - 0.06, E_IN + [(LANE[0], LANE[1], -0.1, 4.6)])):
    for y in (0.0, 4.0):
        band(W, a0, a1, y + DADO - 0.04, y + DADO + 0.05, 0.05, "city_oak", holes)
        band(W, a0, a1, y + (0.03 if y == 0.0 else 0.0), y + 0.16, 0.03, "city_wood_dark", holes)
        a = a0 + 0.12
        while a + 0.7 < a1:  # raised panels in the walnut
            if not any(h0 < a + 0.7 and h1 > a and q0 < y + 1.0 and q1 > y + 0.3 for (h0, h1, q0, q1) in holes):
                W.box("DadoPanel", a, a + 0.68, y + 0.3, y + 1.04, 0.0, 0.018, "city_oak")
                W.box("DadoField", a + 0.07, a + 0.61, y + 0.37, y + 0.97, 0.018, 0.028, "city_walnut")
            a += 0.84
    band(W, a0, a1, 3.54, 3.7, 0.06, "city_marble", holes)
    W.box("CeilMould", a0, a1, 7.46, 7.58, 0.0, 0.06, "city_marble")
    W.box("CeilMould", a0, a1, 7.58, 7.7, 0.0, 0.12, "city_marble")
clock(IB, 28.6, 6.55, r=0.42)
for (W, a, y, w, h, mk) in ((IE, 30.65, 2.35, 0.8, 1.0, "book_g"), (IB, 25.6, 2.35, 0.8, 1.0, "book_br"), (IF, 26.3, 6.2, 0.9, 1.1, "book_g"), (IF, 30.9, 6.2, 0.9, 1.1, "book_br"), (IE, 30.6, 6.3, 0.8, 1.0, "book_g")):  # dead authors
    portrait(W, a, y, w, h, mk)
exit_sign(IF, MC, 3.21, 1)
exit_sign(IB, 28.65, 2.86, -1)
# SHHH, over the card catalogs.
IF.box("HushBoard", 31.5, 33.3, 2.05, 2.75, 0.0, 0.035, "city_walnut")
IF.box("HushField", 31.57, 33.23, 2.12, 2.68, 0.035, 0.045, "cream")
for (k, rows) in enumerate(("111 100 111 001 111", "101 101 111 101 101", "101 101 111 101 101", "101 101 111 101 101")):
    for (j, row) in enumerate(rows.split()):
        for (e0, e1) in {"111": [(0, 3)], "100": [(0, 1)], "001": [(2, 3)], "101": [(0, 1), (2, 3)]}[row]:
            p0, p1 = (32.4 - 0.72 + 0.38 * k + 0.09 * e for e in (e0, e1))
            IF.box("HushLetter", p0, p1, 2.535 - 0.09 * j, 2.625 - 0.09 * j, 0.045, 0.053, "sign_red")
# Stack ends: a lettered sign hangs over each aisle.
for (k, z) in enumerate((24.5, 27.4, 29.2)):
    for dx in (-0.35, 0.35):
        tube("AisleChain", (22.9 + dx, 3.7, z), (22.9 + dx, 3.2, z), 0.008, "steel_dk", 6)
    box("AisleSign", 22.4, 23.4, 2.95, 3.2, z - 0.015, z + 0.015, "green_paint", collide=False)
    for s in (-1, 1):
        z0, z1 = sorted((z + s * 0.015, z + s * 0.022))
        for i in range(3 + k):
            box("AisleLetter", 22.55 + 0.14 * i, 22.65 + 0.14 * i, 3.03, 3.12, z0, z1, "cream", collide=False)

# ---------------------------------------------------------------- the roof: skylight, the caved-in corner
panes = [(25.9 + 1.35 * i + 0.09, 25.9 + 1.35 * (i + 1) - 0.09, 23.8 + 1.35 * j + 0.09, 23.8 + 1.35 * (j + 1) - 0.09) for i in range(4) for j in range(4)]
skylight(panes, 8.0, 0.3, 7.93, 7.945)
caved_roof(ROOF_HOLE[0], ROOF_HOLE[1], ROOF_HOLE[2], ROOF_HOLE[3], 951)
low_rubble((23.2, 4.0, 28.2), 1.0, 952, 18, 6, "city_plaster_cream")
for (x, z) in ((21.8, 22.0), (30.2, 30.6), (35.4, 22.2)):  # vents, low
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 8.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)
box("Drain", 21.2, 21.5, 8.0, 8.02, 25.0, 25.3, "steel_dk", collide=False)

# ---------------------------------------------------------------- lights, each in its fitting
chandelier((MC, 5.2, CZ), 7.7, dead=(1, 6), energy=2.2, rng=9.0)
for (x, z, live, state) in ((22.9, 25.4, True, "on"), (24.75, 30.6, True, "on"), (33.4, 22.3, True, "on"), (33.3, 30.3, True, "flicker")):
    pendant(x, z, 3.7, 0.45, live, state, energy=1.2, rng=5.5)
for (x, z) in ((22.9, 24.0), (34.4, 22.3), (28.6, 30.5)):
    pendant(x, z, 7.7, 0.95, energy=1.2, rng=5.5)
fixture_light("lamp", FF.P(MC - 2.0, 2.32, 0.36), energy=0.9, rng=3.5)
lantern(MC, 19.5, 7.4, 4.86)
for (n, dead) in (("ReadingTable0", False), ("ReadingTable1", True), ("ReadingTable2", False)):
    xf = furniture_xf("library_roman", n)
    desk_lamp(xf, -0.62, -0.1)
    desk_lamp(xf, 0.66, -0.1, state="dead")
desk_lamp(furniture_xf("library_roman", "RefDesk"), -0.35, -0.3)

# ---------------------------------------------------------------- books on the floor, pipes, plants, grime
r = rnd(961)
for k in range(46):
    y = 0.0 if k < 28 else 4.0
    x, z = r.uniform(21.2, 33.8), r.uniform(21.2, 31.4)
    yaw, mk, book = r.uniform(0, 180), r.choice(("book_r", "book_b", "book_g", "book_y", "book_br")), r.random() < 0.45
    if not clear_of(SPOTS, x, y, z) or (y > 1.0 and (wx0 - 0.5 < x < wx1 + 0.5 and wz0 - 0.5 < z < wz1 + 0.5 or x > LB[0] - 0.3 and z > SZ0 - 0.3)):
        continue
    if any(math.hypot(x - cx, z - cz) < 0.75 for (cx, cz) in ROTUNDA):
        continue
    top = 0.034 if y == 0.0 else 4.0
    if book:
        obox("FloorBook", (x, top + 0.02, z), (0.12, 0.018, 0.085), mk, yaw=yaw)
        obox("FloorPages", (x, top + 0.02, z), (0.128, 0.0105, 0.075), "paper", yaw=yaw)
    else:
        obox("Page", (x, top + 0.008 + 0.0005 * (k % 4), z), (0.075, 0.002, 0.105), "paper", yaw=yaw)
downpipe(FE, 24.82, H - 0.7)
downpipe(FB, 31.5, H - 0.7)
vine(FW, 30.9, 0.1, 5.8, 971, spread=0.7)
vine(FE, 31.0, 0.1, 5.0, 972, spread=0.5)
vine(FB, 21.5, 0.1, 5.6, 973, spread=0.6)
for (W, a0, a1, s) in ((FW, PZ, Z1, 974), (FE, PZ, Z1, 975), (FB, X0, BACK[0] - 0.5, 976), (FB, BACK[1] + 0.5, X1, 977)):
    weeds_along(W, a0, a1, s)
for (W, a, y, w, h) in ((FW, 26.6, 4.45, 1.2, 0.5), (FE, 23.5, 3.6, 1.0, 1.2), (FF, 25.6, 4.2, 1.2, 1.2), (IW, 26.6, 2.6, 0.9, 1.3), (IW, 30.2, 6.4, 1.2, 1.4), (IE, 23.7, 6.4, 0.9, 1.3)):
    W.decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks", d=0.012)
r = rnd(981)
for (W, a0, a1) in ((FF, X0 + 0.5, X1 - 0.8), (FW, FZ + 0.5, Z1 - 0.8), (FE, FZ + 0.5, Z1 - 0.8), (FB, X0 + 0.5, X1 - 0.8)):
    a = a0
    while a < a1:
        w = r.uniform(0.25, 0.6)
        streak(W, a, a + w, 7.25 - r.uniform(0.5, 1.3), 7.25, 0.018)
        a += w + r.uniform(0.9, 2.0)
