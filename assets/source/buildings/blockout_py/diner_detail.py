# ROSIE'S DINER, detail pass. Run from diner.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (booths, counter and stools, back bar, range, rubble). Godot world coordinates
# (lib.py). Names used from diner.py: T, X1, Z1, KX, ROOF, TOP, the openings and WIN_* tables.
CITY.update({"ceiling_tile": ("tile", 1.0, (0.95, 0.94, 0.90)), "tile_cream": ("tile", 1.0, (0.95, 0.92, 0.84))})
COLORS.update(roles({"vinyl": "red", "vinyl_dk": "red_dk", "formica": "trim_white", "dn_chrome": "chrome", "dn_dark": "trim_charcoal",
                     "dn_stripe": "red", "mustard": "yellow", "ketchup": "red", "napkin": "trim_white", "menu": "amber",
                     "pie": "orange", "mug": "trim_white", "coffee": "trim_charcoal", "hood": "chrome"}))


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < ROOF


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_tile_black" if c.y < 0.9 else "city_panel_white"
        return "city_tile_cream" if c.y < 1.2 else "city_plaster_cream"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar"
        return "city_ceiling_tile" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner")]
cut_levels(_walls, (0.9, 1.2))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("diner")

# Floor finishes (1.5 cm plates): teal tile in the dining room, lino in the kitchen.
box("FloorPlate", T, KX, 0.0, 0.015, T, Z1 - T, "city_tile_teal", collide=False)
box("FloorPlate", KX + T, X1 - T, 0.0, 0.015, T, Z1 - T, "city_lino", collide=False)

# ---------------------------------------------------------------- facades
WF_F = WF("x", 0.0, -1)
WF_B = WF("x", Z1, 1)
WF_W = WF("z", 0.0, -1)
WF_E = WF("z", X1, 1)


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


F_HOLES = [DOOR_FRONT] + [(c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1]) for (s, f, c) in WIN_SLOTS if s == "F"]
E_HOLES = [(c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1]) for (s, f, c) in WIN_SLOTS if s == "E"]
# Streamline bands: two red stripes under the windows, a chrome band over them, a red band under
# the coping; they run round all four sides and stop at the blast.
for (W, a0, a1, holes) in ((WF_F, 0.0, X1, F_HOLES), (WF_B, 0.0, X1, [DOOR_BACK]), (WF_E, 0.0, Z1, E_HOLES), (WF_W, 0.0, Z1, BLOWN_W)):
    g = _grow(holes, 0.6 if W is WF_W else 0.14)  # the bands end well short of the ragged blast
    band(W, a0, a1, 0.52, 0.62, 0.03, "dn_stripe", g)
    band(W, a0, a1, 0.7, 0.8, 0.03, "dn_stripe", g)
    band(W, a0, a1, 2.86, 3.0, 0.05, "dn_chrome", g)
    band(W, a0, a1, 3.62, 3.9, 0.035, "dn_stripe", g)
    if W is WF_F:
        cornice(W, 0.0, PED[0], TOP, T, "dn_chrome", ridge=True)
        cornice(W, PED[1], X1, TOP, T, "dn_chrome", ridge=True)
        cornice(W, PED[0], PED[1], PED[2], T, "dn_chrome", grow=0.05, ridge=True)
    else:
        cornice(W, a0, a1, TOP, T, "dn_chrome", grow=0.05, ridge=True)
# Chrome ribs on the front, between the windows and at the corners.
for a in (0.12, 2.375, 4.28, 5.72, X1 - 0.12):
    WF_F.box("Rib", a - 0.07, a + 0.07, 0.9, 3.62, 0.0, 0.06, "dn_chrome")

# ---------------------------------------------------------------- windows and doors
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 5200 + i, lit=(i == 0), inside=True)
i = 0
for (W, opens) in ((WF_F, F_OPEN), (WF_E, E_OPEN)):
    for (a0, a1, y0, y1) in opens:
        window_open(W, a0, a1, y0, y1, T, 5300 + i)
        i += 1
doorway(WF_F, DOOR_FRONT[0], DOOR_FRONT[1], 2.4, T, mk="dn_chrome", step=0.6, state="empty")
# its glass door, torn off its top hinge and leaning out against the frame
glass_door((DOOR_FRONT[0] + 0.02, 0.02, -0.06), 1.0, 2.25, yaw=-104, roll=5)   # swung right back: the doorway stays clear
doorway(WF_B, DOOR_BACK[0], DOOR_BACK[1], 2.3, T, mk="frame", step=0.5, state="working", paint="paintwood_red")
WK = WF("z", KX, -1)        # the partition, dining side
WKi = WF("z", KX + T, 1)    # the partition, kitchen side
doorway(WK, DOOR_KITCHEN[0], DOOR_KITCHEN[1], 2.3, T, mk="dn_chrome", state="empty")
# the serving hatch: a steel ledge through the wall, the order rail over it with a few tickets
box("HatchLedge", KX - 0.16, KX + T + 0.16, 1.06, 1.1, HATCH[0] - 0.05, HATCH[1] + 0.05, "dn_chrome", collide=False)
tube("OrderRail", (KX - 0.05, 2.0, HATCH[0] + 0.1), (KX - 0.05, 2.0, HATCH[1] - 0.1), 0.012, "dn_chrome", 6)
r = rnd(5401)
for z in (1.8, 2.1, 2.75):
    obox("Ticket", (KX - 0.055, 1.9 - r.uniform(0, 0.03), z), (0.002, 0.1, 0.045), "paper", pitch=r.uniform(-6, 6))
# a lamp over each door outside (diner.tscn lights them)
for (W, a) in ((WF_F, 5.0), (WF_B, 7.55)):
    W.box("DoorLampBase", a - 0.14, a + 0.14, 2.62, 2.8, 0.0, 0.06, "steel_dk")
    W.box("DoorLampGlass", a - 0.1, a + 0.1, 2.64, 2.78, 0.06, 0.12, "sec_light")

# ---------------------------------------------------------------- the blown end wall, the caved roof
ragged_breach(WF_W, ragged_rects(BLOWN_W, 5501), 5502, "brick", "city_panel_white")
for _q in BLOWN_W:
    glass_record(WF_W, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_W.inner(T), ragged_rects(BLOWN_W, 5503), 5504, "brick", "city_plaster_cream")
rubble((-0.8, 0.0, 3.2), 1.1, 5511, n=12, h=0.3)
rubble((1.0, 0.0, 3.3), 0.7, 5512, n=8, h=0.22)
rubble((1.5, 0.0, 5.2), 0.68, 5513, n=14, h=0.3)   # all of it under the fallen roof: no spot to stand on
r = rnd(5521)
x0, x1, z0, z1 = CAVE
for (ax, e, u0, u1, s) in (("x", z0, x0, x1, -1), ("z", x1, z0, z1, 1)):
    u = u0 + 0.1
    while u < u1 - 0.1:
        L = r.uniform(0.25, 0.6)
        jut = r.uniform(0.04, 0.2)
        mid = u + L / 2
        c = (mid, ROOF - 0.14, e - s * jut / 2) if ax == "x" else (e - s * jut / 2, ROOF - 0.14, mid)
        h = (L / 2, 0.12, jut / 2 + 0.06) if ax == "x" else (jut / 2 + 0.06, 0.12, L / 2)
        tip = r.uniform(8, 26) * (1 if s < 0 else -1)
        # a broken piece of the slab itself: its concrete with the slab's own finish still on top
        pit, rol = (tip if ax == "x" else 0), (-tip if ax == "z" else 0)
        obox("SlabEdge", (c[0], c[1] - 0.025, c[2]), (h[0], 0.095, h[2]), "city_concrete", pitch=pit, roll=rol, pivot=c)
        obox("SlabEdgeTop", (c[0], c[1] + 0.095, c[2]), (h[0] + 0.004, 0.025, h[2] + 0.004), "city_roof_tar", pitch=pit, roll=rol, pivot=c)
        if r.random() < 0.6:
            p = (mid, ROOF - 0.2, e) if ax == "x" else (e, ROOF - 0.2, mid)
            q = (p[0] + (0 if ax == "x" else -s * r.uniform(0.2, 0.45)), p[1] - r.uniform(0.2, 0.6), p[2] + (-s * r.uniform(0.2, 0.45) if ax == "x" else 0))
            tube("Rebar", p, q, 0.012, "rust", 4)
        u += L
# a length of the fallen roof, leaning from the heap up the back wall
with clutter("FallenRoof", col=("hull", ("FallenRoof",)), separate=True):
    obox("FallenRoof", (1.5, 1.05, 5.25), (0.85, 0.09, 0.75), "city_roof_tar", pitch=-52, yaw=8)
for k in range(3):
    tube("Rebar", (0.8 + 0.6 * k, 1.6, 5.75), (0.75 + 0.6 * k, 2.0, 5.86), 0.012, "rust", 4)

# ---------------------------------------------------------------- the dining room
BOOTH_Z = (T + 0.02, 1.5)


def bench(x0, x1, facing):
    """A vinyl booth bench across the room (seat along z), its back on the side away from
    `facing` (+1: sits facing +x)."""
    z0, z1 = BOOTH_Z
    bx0, bx1 = (x0, x0 + 0.14) if facing > 0 else (x1 - 0.14, x1)
    rbox("BoothBase", x0 + 0.03, x1 - 0.03, 0.015, 0.3, z0 + 0.03, z1 - 0.03, 0.02, "dn_dark")
    rbox("BoothSeat", x0, x1, 0.3, 0.48, z0, z1, 0.05, "vinyl")
    rbox("BoothBack", bx0, bx1, 0.4, 1.12, z0, z1, 0.05, "vinyl")
    for z in (z0 + 0.3, (z0 + z1) / 2, z1 - 0.3):  # the tufting lines
        box("BoothRib", (bx1 if facing > 0 else bx0 - 0.006), (bx1 + 0.006 if facing > 0 else bx0), 0.52, 1.06, z - 0.012, z + 0.012, "vinyl_dk", collide=False)
    tube("BoothPiping", (bx0 + 0.07, 1.125, z0 + 0.04), (bx0 + 0.07, 1.125, z1 - 0.04), 0.02, "dn_chrome", 6)


def booth_table(x0, x1, laid):
    z0, z1 = BOOTH_Z[0] + 0.02, BOOTH_Z[1] - 0.05
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    rbox("BoothTable", x0, x1, 0.72, 0.77, z0, z1, 0.02, "formica")
    box("BoothTableEdge", x0 - 0.008, x1 + 0.008, 0.728, 0.762, z0 + 0.02, z1 + 0.008, "dn_chrome", collide=False)
    tube("BoothTableLeg", (cx, 0.015, cz + 0.1), (cx, 0.72, cz + 0.1), 0.045, "dn_chrome", 8)
    tube("BoothTableFoot", (cx, 0.015, cz + 0.1), (cx, 0.05, cz + 0.1), 0.22, "dn_chrome", 10)
    # the napkin holder and the sauces by the window
    rbox("Napkins", cx - 0.07, cx + 0.07, 0.77, 0.9, z0 + 0.08, z0 + 0.16, 0.012, "dn_chrome")
    tube("Sauce", (cx - 0.14, 0.77, z0 + 0.12), (cx - 0.14, 0.93, z0 + 0.12), 0.025, "ketchup", 8)
    tube("Sauce", (cx + 0.14, 0.77, z0 + 0.12), (cx + 0.14, 0.93, z0 + 0.12), 0.025, "mustard", 8)
    if laid:
        tube("Plate", (cx - 0.05, 0.77, cz + 0.2), (cx - 0.05, 0.785, cz + 0.2), 0.11, "mug", 12)
        tube("Mug", (cx + 0.16, 0.77, cz + 0.05), (cx + 0.16, 0.86, cz + 0.05), 0.04, "mug", 8)
        obox("Menu", (cx - 0.02, 0.773, cz - 0.2), (0.09, 0.003, 0.13), "menu", yaw=24)


BOOTHS = ((0.45, 0.95, 1.05, 1.75, 1.85, 2.35), (2.4, 2.9, 3.0, 3.7, 3.8, 4.3))
for k, (a0, a1, t0, t1, b0, b1) in enumerate(BOOTHS):
    with clutter("Booth", col=("box", ("BoothSeat", "BoothBack", "BoothTable")), separate=True):
        bench(a0, a1, 1)
        booth_table(t0, t1, k == 1)
        bench(b0, b1, -1)

# The counter: a long bar with a chrome-edged top, a foot rail, five stools bolted to the floor
# (one snapped off and lying by the blast); its west end is smashed.
CX0, CX1, CZ0, CZ1 = 1.4, 5.2, 3.3, 3.9
STOOLS = (1.75, 2.55, 3.35, 4.15, 4.9)
with clutter("Counter", col=("box", ("CounterBody", "StoolSeat")), separate=True):
    rbox("CounterBody", CX0, CX1, 0.015, 1.0, CZ0 + 0.06, CZ1, 0.03, "formica")
    rbox("CounterTop", CX0 - 0.04, CX1 + 0.04, 1.0, 1.06, CZ0 - 0.06, CZ1 + 0.04, 0.025, "vinyl")
    box("CounterEdge", CX0 - 0.05, CX1 + 0.05, 1.01, 1.05, CZ0 - 0.07, CZ0 - 0.055, "dn_chrome", collide=False)
    for y in (0.3, 0.42, 0.54):
        box("CounterStripe", CX0 + 0.05, CX1 - 0.05, y, y + 0.05, CZ0 + 0.052, CZ0 + 0.06, "dn_stripe", collide=False)
    tube("FootRail", (CX0 + 0.1, 0.2, CZ0 - 0.08), (CX1 - 0.1, 0.2, CZ0 - 0.08), 0.022, "dn_chrome", 6)
    for x in (CX0 + 0.3, (CX0 + CX1) / 2, CX1 - 0.3):
        tube("FootRailArm", (x, 0.2, CZ0 - 0.08), (x, 0.2, CZ0 + 0.06), 0.014, "dn_chrome", 5)
    for i, x in enumerate(STOOLS):
        if i == 0:
            continue  # snapped off: its stump stays, the seat lies by the hole
        tube("StoolFoot", (x, 0.015, 2.95), (x, 0.05, 2.95), 0.15, "dn_chrome", 12)
        tube("StoolPost", (x, 0.05, 2.95), (x, 0.66, 2.95), 0.035, "dn_chrome", 8)
        tube("StoolSeat", (x, 0.66, 2.95), (x, 0.76, 2.95), 0.19, "vinyl", 14)
        tube("StoolRing", (x, 0.655, 2.95), (x, 0.675, 2.95), 0.2, "dn_chrome", 14)
tube("StoolFoot", (STOOLS[0], 0.015, 2.95), (STOOLS[0], 0.05, 2.95), 0.15, "dn_chrome", 12)
tube("StoolPost", (STOOLS[0], 0.05, 2.95), (STOOLS[0] - 0.03, 0.2, 2.97), 0.035, "dn_chrome", 8)
tube("StoolSeatFallen", (0.75, 0.2, 2.35), (0.83, 0.2, 2.42), 0.19, "vinyl", 14)
tube("StoolPostFallen", (0.83, 0.2, 2.42), (1.2, 0.07, 2.74), 0.035, "dn_chrome", 8)
# on the counter: a pie stand under a glass dome, a till, mugs, a napkin holder
tube("PieStandFoot", (4.6, 1.06, 3.6), (4.6, 1.16, 3.6), 0.05, "dn_chrome", 8)
tube("PieStandPlate", (4.6, 1.16, 3.6), (4.6, 1.18, 3.6), 0.17, "dn_chrome", 14)
tube("Pie", (4.6, 1.18, 3.6), (4.6, 1.23, 3.6), 0.12, "pie", 12)
ball("PieDome", (4.6, 1.2, 3.6), 0.165, "city_glass", 5, 14)
rbox("Till", 3.55, 3.95, 1.06, 1.3, 3.5, 3.82, 0.03, "dn_dark")
obox("TillKeys", (3.75, 1.25, 3.52), (0.15, 0.012, 0.07), "formica", pitch=-28)
for (x, z) in ((2.2, 3.45), (2.9, 3.6), (3.1, 3.42)):
    tube("Mug", (x, 1.06, z), (x, 1.15, z), 0.04, "mug", 8)
    tube("Coffee", (x, 1.146, z), (x, 1.152, z), 0.032, "coffee", 8)
rbox("Napkins", 1.9, 2.04, 1.06, 1.19, 3.6, 3.68, 0.012, "dn_chrome")

# The back bar along the back wall: cabinets, a steel top, the coffee machine, a shelf of mugs,
# the menu board over it; its west end is under the fallen roof.
BZ0, BZ1 = 5.3, Z1 - T
with clutter("BackBar", col=("box", ("BackBarBody",)), separate=True):
    rbox("BackBarBody", 2.9, 5.4, 0.015, 0.9, BZ0, BZ1, 0.03, "formica")
    box("BackBarTop", 2.86, 5.44, 0.9, 0.94, BZ0 - 0.04, BZ1, "dn_chrome", collide=False)
    for x in (3.1, 3.9, 4.7):
        box("BackBarDoor", x, x + 0.62, 0.12, 0.8, BZ0 - 0.012, BZ0, "vinyl", collide=False)
        tube("BackBarKnob", (x + 0.31, 0.7, BZ0 - 0.012), (x + 0.31, 0.7, BZ0 - 0.04), 0.018, "dn_chrome", 6)
rbox("CoffeeMachine", 4.55, 5.15, 0.94, 1.5, 5.42, 5.82, 0.04, "dn_chrome")
for x in (4.7, 5.0):
    tube("CoffeePotBase", (x, 0.94, 5.36), (x, 0.96, 5.36), 0.07, "dn_dark", 10)
    ball("CoffeePot", (x, 1.04, 5.36), 0.075, "city_glass", 5, 10)
tube("CoffeeLamp", (4.85, 1.42, 5.415), (4.85, 1.42, 5.4), 0.02, "score", 6)
WBi = WF("x", Z1 - T, -1)
WBi.box("MugShelf", 3.0, 4.4, 1.5, 1.54, 0.0, 0.2, "dn_chrome")
r = rnd(5601)
for k in range(7):
    x = 3.1 + 0.2 * k
    if r.random() < 0.7:
        tube("Mug", (x, 1.54, Z1 - T - 0.1), (x, 1.63, Z1 - T - 0.1), 0.04, "mug", 8)
WBi.box("MenuBoard", 3.0, 5.3, 2.2, 3.0, 0.0, 0.04, "dn_dark")
for row in range(4):
    for (a0, a1) in ((3.1, 3.9), (4.05, 4.5), (4.7, 5.2)):
        if r.random() < 0.85:
            WBi.box("MenuLine", a0, a0 + (a1 - a0) * r.uniform(0.6, 1.0), 2.85 - 0.17 * row - 0.05, 2.85 - 0.17 * row, 0.04, 0.046, "formica")
WBi.box("MenuBoardTrim", 2.97, 5.33, 3.0, 3.05, 0.0, 0.06, "dn_chrome")
# a wall clock and a jukebox-style speaker box by the door, an exit sign, floor litter
clock(WK, 3.6, 2.75, r=0.2)
WF_F.inner(T).box("ExitSign", 4.7, 5.3, 2.62, 2.84, 0.0, 0.08, "exit")
for p in range(10):
    px, pz, yaw = r.uniform(0.6, 5.3), r.uniform(1.7, 3.1), r.uniform(0, 180)
    obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the kitchen
# The range under its hood on the back wall's west part, a steel prep table under the front
# window, pans on a rail; the counter and fridge are kit pieces (diner.tscn).
with clutter("Range", col=("box", ("RangeBody",)), separate=True):
    rbox("RangeBody", 6.0, 6.9, 0.015, 0.9, 0.34, 1.0, 0.03, "dn_chrome")
    box("RangeTop", 6.0, 6.9, 0.9, 0.93, 0.34, 1.0, "dn_dark", collide=False)
    for (x, z) in ((6.22, 0.52), (6.68, 0.52), (6.22, 0.84), (6.68, 0.84)):
        tube("Burner", (x, 0.93, z), (x, 0.945, z), 0.1, "steel_dk", 10)
    box("OvenDoor", 6.08, 6.82, 0.15, 0.7, 1.0, 1.012, "dn_dark", collide=False)
    tube("OvenHandle", (6.15, 0.74, 1.04), (6.75, 0.74, 1.04), 0.015, "dn_chrome", 6)
tube("Pan", (6.68, 0.945, 0.84), (6.68, 1.0, 0.84), 0.12, "steel_dk", 10)
tube("PanHandle", (6.78, 0.99, 0.88), (7.02, 1.0, 0.98), 0.014, "steel_dk", 5)
# the hood: a tapered steel canopy, its duct up through the roof
hull("Hood", [(5.95, 2.1, 0.32), (6.95, 2.1, 0.32), (5.95, 2.1, 1.1), (6.95, 2.1, 1.1),
              (6.2, 2.6, 0.32), (6.7, 2.6, 0.32), (6.2, 2.6, 0.7), (6.7, 2.6, 0.7)], "hood", collide=False)
box("HoodDuct", 6.25, 6.65, 2.6, ROOF - 0.3, 0.34, 0.68, "hood", collide=False)
box("HoodLip", 5.94, 6.96, 2.06, 2.1, 0.31, 1.11, "steel_dk", collide=False)
with clutter("PrepTable", col=("box", ("PrepTop",)), separate=True):
    rbox("PrepTop", 5.93, 6.5, 0.84, 0.9, 1.55, 3.25, 0.015, "dn_chrome")   # the pass table under the serving hatch, clear of both doors
    box("PrepShelf", 5.97, 6.46, 0.25, 0.28, 1.59, 3.21, "dn_chrome", collide=False)
    for x in (5.98, 6.45):
        for z in (1.6, 3.2):
            tube("PrepLeg", (x, 0.015, z), (x, 0.84, z), 0.022, "dn_chrome", 6)
tube("Pot", (6.2, 0.9, 2.0), (6.2, 1.12, 2.0), 0.15, "steel", 12)
tube("Pot", (6.22, 0.28, 2.8), (6.22, 0.42, 2.8), 0.13, "steel", 12)
WEi = WF("z", X1 - T, -1)
WEi.tube("PanRail", (0.7, 1.95, 0.05), (3.2, 1.95, 0.05), 0.012, "dn_chrome", sides=6)
r = rnd(5701)
for a in (0.95, 1.5, 2.1, 2.8):
    rad = r.uniform(0.1, 0.15)
    WEi.tube("HungPan", (a, 1.93 - rad - 0.2, 0.03), (a, 1.93 - rad - 0.2, 0.07), rad, "steel_dk", sides=10)
    WEi.tube("HungPanHandle", (a, 1.95, 0.05), (a, 1.93 - 0.2, 0.05), 0.012, "steel_dk", sides=5)
for p in range(5):
    px, pz, yaw = r.uniform(6.2, 7.5), r.uniform(1.4, 4.6), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz):
        obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- lights
def cone_pendant(x, z, drop, state="on", **kw):
    """A cone shade on a rod from the ceiling, its bulb inside the shade."""
    y = ROOF - 0.3
    tube("PendantRod", (x, y, z), (x, y - drop, z), 0.012, "dn_chrome", 5)
    hull("PendantShade", [(x + 0.05 * math.cos(a), y - drop, z + 0.05 * math.sin(a)) for a in (0, 1.57, 3.14, 4.71)]
         + [(x + 0.2 * math.cos(math.pi * k / 5), y - drop - 0.16, z + 0.2 * math.sin(math.pi * k / 5)) for k in range(10)], "vinyl", collide=False)
    ball("PendantBulb", (x, y - drop - 0.14, z), 0.06, "bulb_dead" if state == "dead" else "lit", 4, 8)
    if state != "dead":
        fixture_light("bulb", (x, y - drop - 0.17, z), state, **kw)


cone_pendant(2.15, 3.4, 1.0, "on", rng=5.0)
cone_pendant(3.35, 3.4, 1.0, "flicker", rng=5.0)
cone_pendant(4.55, 3.4, 1.0, "on", rng=5.0, shadow=True)
cone_pendant(1.4, 0.95, 1.1, "dead")
cone_pendant(3.35, 0.95, 1.1, "on", rng=4.5)
tube_light((7.1, ROOF - 0.305, 2.6), 1.2, "z", 5801)
light_over("tube", [(7.1, ROOF - 0.3, 2.6)], "on", rng=6.0)
tube_light((7.4, ROOF - 0.305, 5.0), 1.0, "x", 5802, dead=True)

# ---------------------------------------------------------------- pipes, weeds, grime, the roof
downpipe(WF_B, 0.5, TOP - 0.55)
downpipe(WF_B, 6.4, TOP - 0.55)
ac_unit(WF_E, 2.0, 2.3, 5901)
vine(WF_B, 3.2, 0.1, 3.0, 5902, spread=0.6)
for (W, a0, a1, s) in ((WF_B, 0.0, 6.8, 5911), (WF_E, 0.0, Z1, 5912), (WF_F, 0.0, 4.2, 5913), (WF_F, 5.9, X1, 5914), (WF_W, 0.0, 1.4, 5915)):
    weeds_along(W, a0, a1, s)
r = rnd(5921)
for (W, a0, a1) in ((WF_F, 0.0, X1), (WF_B, 0.0, X1), (WF_E, 0.0, Z1)):
    a = a0 + 0.4
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.8)
        streak(W, a, a + w, TOP - 0.55 - r.uniform(0.6, 1.2), TOP - 0.86, 0.06)
        a += w + r.uniform(0.8, 2.0)
# roof: the hood's stack with a rain cap (low), a vent, drains
with clutter("HoodStack", col=("hull", ("HoodStack", "HoodStackCap")), separate=True):   # solid, like it looks
    rbox("HoodStack", 6.25, 6.65, ROOF, ROOF + 0.4, 0.34, 0.68, 0.03, "hood")
    hull("HoodStackCap", [(x, ROOF + 0.42, z) for x in (6.17, 6.73) for z in (0.26, 0.76)] + [(6.45, ROOF + 0.62, 0.51)], "steel_dk", collide=False)
tube("Vent", (4.0, ROOF, 4.6), (4.0, ROOF + 0.3, 4.6), 0.08, "steel", 8)
obox("VentCap", (4.0, ROOF + 0.34, 4.6), (0.16, 0.04, 0.16), "steel", yaw=22)
for (x, z) in ((0.8, 0.8), (7.8, 5.4)):
    box("Drain", x - 0.15, x + 0.15, ROOF, ROOF + 0.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
box("Puddle", 3.0, 4.8, ROOF + 0.008, ROOF + 0.01, 1.2, 2.2, "city_grime", collide=False)
