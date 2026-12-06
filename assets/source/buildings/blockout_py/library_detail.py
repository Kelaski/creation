# POOPVILLE PUBLIC LIBRARY - SHHH!, detail pass (Task 5). Run from library.py after the blockout
# pieces exist (start(..., detail=True)). A stuccoed civic box on a rusticated stone base: stone
# pilasters and dentil cornice, half-columns carrying the carved name panel over the doors, wood
# wainscot and cream plaster inside, a solid timber balustrade round the atrium, the toppled
# bookcase as the ramp, the caved-in roof over the east balcony. Godot world coordinates.
# Names from library.py: T, H, LA, LB, SZ0, SZ1, AX0, AX1, AZ0, AZ1.

CITY.update({"stucco": ("plaster", 0.5, (0.80, 0.84, 0.88))})
LIB_IN = (-0.7, 14.7, -33.9, -20.5, 8.0)


def _lzone(p):
    x0, x1, z0, z1, ytop = LIB_IN
    return x0 < p.x < x1 and z0 < p.z < z1 and p.y < ytop


def _lrule(shell, base, c, n):
    if shell == "ramp":
        return None
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "WallRail":  # on the roof the stair-hole rails read as a little concrete parapet
        return "city_concrete" if c.y > 7.9 else "city_wood_dark"
    if shell == "rubble":  # the toppled bookcase: its back panel up, carcass sides
        return "city_wood_dark" if n.y > 0.5 else "city_wood"
    if shell == "wall2":
        if n.y > 0.9:
            return "city_stone"
        if _lzone(c + n * 0.05):
            rel = c.y - 4.0 * math.floor(c.y / 4.0)
            return "city_wood" if rel < 1.0 else "city_plaster_cream"
        return "city_stone" if c.y < 1.0 else "city_stucco"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar" if shell == "roof" else "city_wood"
        if n.y < -0.9:
            return "city_plaster_cream"
        return "city_plaster_cream" if shell == "floor" else "city_concrete"
    return "city_plaster_cream"


cut_levels([o for o in shells() if o["shell"] == "wall2"], (1.0, 4.0, 5.0, 8.0))
paint_shells(_lrule)
settle_shells()
SPOTS = furniture_spots("library")
box("FloorPlate", -0.7, 14.7, 0.0, 0.015, -33.9, -20.5, "city_wood", collide=False)

# ---------------------------------------------------------------- stairs and balustrades
stairs("z", LA[0], LA[1], SZ1, SZ0, 0.0, 4.0)
stairs("z", LB[0], LB[1], SZ0, SZ1, 4.0, 8.0)


def rail_cap(x0, x1, z0, z1, y):
    box("Handrail", x0 - 0.04, x1 + 0.04, y, y + 0.06, z0 - 0.04, z1 + 0.04, "city_wood_dark", collide=False)


def rail_panels(x0, x1, z0, z1, y, out):
    """Raised panels on the solid balustrade's open face (out: +-1 along the thin axis)."""
    along_x = (x1 - x0) > (z1 - z0)
    L0, L1 = (x0, x1) if along_x else (z0, z1)
    k = L0 + 0.1
    while k + 0.5 < L1:
        if along_x:
            zf = z1 if out > 0 else z0
            box("RailPanel", k, k + 0.45, y + 0.2, y + 0.8, min(zf, zf + out * 0.02), max(zf, zf + out * 0.02), "city_oak", collide=False)
        else:
            xf = x1 if out > 0 else x0
            box("RailPanel", min(xf, xf + out * 0.02), max(xf, xf + out * 0.02), y + 0.2, y + 0.8, k, k + 0.45, "city_oak", collide=False)
        k += 0.55


for (x0, x1, z0, z1, y, out) in ((1.25, 1.35, SZ0, SZ1, 4.0, 1), (1.25, 1.35, SZ0, SZ1, 8.0, -1), (3.25, 3.35, SZ0, SZ1, 8.0, 1),
                                  (AX0, AX1, AZ0 - 0.1, AZ0, 4.0, 1), (AX0 - 0.1, AX0, AZ0, AZ1, 4.0, 1),
                                  (AX1, AX1 + 0.1, AZ0, AZ1, 4.0, -1), (AX0, 8.5, AZ1, AZ1 + 0.1, 4.0, -1)):
    if y < 7.9:
        rail_cap(x0, x1, z0, z1, y + 1.0)
        rail_panels(x0, x1, z0, z1, y, out)
    else:
        box("RailCoping", x0 - 0.03, x1 + 0.03, y + 1.0, y + 1.04, z0 - 0.03, z1 + 0.03, "city_concrete", collide=False)
# Atrium: the floor-2 slab edge gets a moulded fascia; brackets under it.
for (x0, x1, z0, z1) in ((AX0, AX1, AZ0 - 0.04, AZ0), (AX0, AX1, AZ1, AZ1 + 0.04), (AX0 - 0.0, AX0 + 0.04, AZ0, AZ1), (AX1 - 0.04, AX1, AZ0, AZ1)):
    box("Fascia", x0, x1, 3.62, 3.82, z0, z1, "city_wood_dark", collide=False)

# ---------------------------------------------------------------- the toppled bookcase (ramp)
# The ramp wedge (x 8.5..9.7, z -30.2 -> -24.2 rising 0 -> 4) is a huge stack lying on its back:
# end boards on its two long sides, shelf edges and spilled books along them, a heap at the foot.
r = rnd(501)
_pile = []  # every spilt book laid so far


def _lay_book(x, z, mk, yaw=0.0, roll=0.0, pitch=0.0, floor=0.015):
    """A spilled book lying on the floor or on the books under it (Q1 grounding: the heap's books
    were set at random heights up to 23 cm, and the ones along the case's sides hung beside the
    ramp at its slope's height)."""
    from mathutils.bvhtree import BVHTree
    R = _rot(yaw, pitch, roll)
    he = sum(abs(R[1][k]) * hk for k, hk in enumerate((0.11, 0.025, 0.08)))
    o = obox("SpiltBook", (x, floor + he + 0.6, z), (0.11, 0.025, 0.08), mk, yaw=yaw, roll=roll, pitch=pitch)
    # Dropped straight down onto the floor or the books already lying there: each vertex's fall
    # to whatever is under it (Blender z is Godot y), the book lowered by the shortest one and
    # sunk 3 mm, so one corner or face at least rests on what holds it.
    vs, ps = [], []
    for b in _pile:
        k = len(vs)
        vs.extend(b.matrix_world @ v.co for v in b.data.vertices)
        ps.extend([k + i for i in p.vertices] for p in b.data.polygons)
    tree = BVHTree.FromPolygons(vs, ps) if ps else None
    oz = S["O"][1] if "O" in S else 0.0
    drop = 9.9
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        fall = w.z - (floor - oz)
        if tree is not None:
            hit = tree.ray_cast(w, Vector((0.0, 0.0, -1.0)))
            if hit[0] is not None:
                fall = min(fall, hit[3])
        drop = min(drop, fall)
    for v in o.data.vertices:  # (the hull's points are in world space; its matrix is identity)
        v.co.z -= drop + 0.003
    o.data.update()
    _pile.append(o)


L = math.hypot(AZ1 - AZ0, 4.0)
ang = math.degrees(math.atan2(4.0, AZ1 - AZ0))
for (x0, x1) in ((8.44, 8.5), (9.7, 9.76)):
    _hull("CaseSide", [(x, y, z) for x in (x0, x1) for (y, z) in ((0.0, AZ0), (4.0, AZ1), (3.65, AZ1), (0.0, AZ0 + 0.55))], "city_walnut", False)
for k in range(1, 8):
    t = k / 8.0
    zc, yc = AZ0 + (AZ1 - AZ0) * t, 4.0 * t
    for x in (8.42, 9.78):
        obox("ShelfEdge", (x, yc - 0.18, zc), (0.02, 0.02, 0.36), "city_oak", pitch=-ang)
    if r.random() < 0.8:
        for b in range(r.randint(2, 4)):
            side = r.choice((8.3, 9.9))
            bx, _yy, bz = side + r.uniform(-0.08, 0.08), r.uniform(-0.1, 0.1), zc + r.uniform(-0.3, 0.3)
            _lay_book(bx, bz, r.choice(("book_r", "book_b", "book_g", "book_y", "book_br")), yaw=r.uniform(0, 180), roll=r.uniform(-40, 40))
# (No end board standing at the foot: the case lies on its back with its foot on the floor, and a
# 55 cm board upright there read as a stray slab in front of the ramp.)
for b in range(28):  # books heaped at the foot, below shin height
    p = (r.uniform(7.9, 10.3), 0.0, r.uniform(AZ0 - 1.3, AZ0 - 0.15))
    _h = r.uniform(0.02, 0.2)  # (kept: the random stream stays as it was)
    _lay_book(p[0], p[2], r.choice(("book_r", "book_b", "book_g", "book_y", "book_br", "paper")),
              yaw=r.uniform(0, 180), roll=r.uniform(-50, 50), pitch=r.uniform(-30, 30))
for b in range(10):  # pages and books on the back panel's foot end and the balcony edge it hit
    obox("Page", (r.uniform(7.0, 10.6), 4.022, r.uniform(-24.0, -22.5)), (0.1, 0.002, 0.14), "paper", yaw=r.uniform(0, 180))

# ---------------------------------------------------------------- facades
FN = WF("x", -20.2, 1)
FW = WF("z", -1.0, -1)
FS = WF("x", -34.2, -1)
FE = WF("z", 15.0, 1)
DOOR = (6.0, 8.0, 0.0, 2.6)
PANEL = (3.5, 10.5, 2.3, 4.75)  # the carved name panel (Sign carrier, signs/wall.glb) on the facade
N_OPEN = [(1.5, 3.0, 1.0, 2.4), (11.0, 12.5, 1.0, 2.4)]
E_OPEN = [(-29.2, -27.7, 5.0, 6.4)]


def _g(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def rusticated(W, a0, a1, holes, grow):
    """A stone base 0..1 m: four courses, each its own slab with a 2 cm groove under it."""
    for k in range(4):
        y0 = 0.0 + 0.25 * k
        band(W, a0 - grow, a1 + grow, y0 + (0.02 if k else 0.0), y0 + 0.25, 0.05 + (0.025 if k % 2 else 0.0), "city_stone", _g(holes, 0.12))  # 5 / 7.5 cm: a 6 cm course sat 2.5 mm off the planks' fronts (5.75 cm)


def lib_cornice(W, a0, a1, grow):
    cornice(W, a0, a1, H, T, "city_stone", grow=grow)
    k = a0 - grow + 0.1
    while k < a1 + grow - 0.1:  # dentils under the cornice
        W.box("Dentil", k, k + 0.1, H - 0.62, H - 0.55, 0.0, 0.09, "city_stone")
        k += 0.24
    band(W, a0 - grow, a1 + grow, H - 1.25, H - 0.75, 0.02, "city_stone")  # frieze


for (W, a0, a1, holes, grow) in ((FN, -1.0, 15.0, [DOOR], 0.06), (FS, -1.0, 15.0, [], 0.06), (FW, -34.2, -20.2, [], 0.0), (FE, -34.2, -20.2, [], 0.0)):
    rusticated(W, a0, a1, holes, grow)
    lib_cornice(W, a0, a1, grow)
    band(W, a0 - grow, a1 + grow, 3.95, 4.15, 0.06, "city_stone", _g(([PANEL] if W is FN else []), 0.0))
# Pilasters: corners and between bays (stone, 7 cm proud, base to frieze).
for (W, spots) in ((FN, (-1.07, 14.43)), (FS, (-1.07, 5.0, 9.8, 14.43)), (FW, (-20.84, -27.52, -34.2)), (FE, (-20.84, -26.9, -34.2))):
    for a in spots:
        W.box("Pilaster", a, a + 0.64, 1.0, H - 1.25, 0.0, 0.07, "city_stone")
        W.box("PilasterCap", a - 0.05, a + 0.69, H - 1.37, H - 1.25, 0.0, 0.1, "city_stone")
# Entrance: half-columns either side of the doors carrying the name panel, a stepped landing, the
# double doors (one open flat inside, one gone), a fanlight, a book-return slot and a bike rack.
for xc in (5.45, 8.55):
    pts = []
    for i in range(9):
        t = math.pi * i / 8
        for y in (1.0, 2.3):
            pts.append((xc + 0.2 * math.cos(t), y, 0.2 * math.sin(t)))
    FN.pts("Column", pts, "city_stone")
    FN.box("ColumnBase", xc - 0.28, xc + 0.28, 0.0, 1.0, 0.0, 0.28, "city_stone")
    FN.box("Capital", xc - 0.3, xc + 0.3, 2.3, 2.45, 0.0, 0.3, "city_stone")
doorway(FN, 6.0, 8.0, 2.6, T, mk="city_wood_dark", step=1.4, state="working")
FN.box("Landing", 5.3, 8.7, 0.06, 0.1, 0.0, 0.9, "city_stone")
FN.box("BookReturn", 9.3, 9.9, 1.0, 1.25, 0.0, 0.06, "brass")
FN.box("BookSlot", 9.4, 9.8, 1.08, 1.14, 0.06, 0.065, "black")
for xr in (12.6, 13.4, 14.2):
    pts = [(xr, 0.0, 0.6), (xr, 0.75, 0.6), (xr, 0.75, 1.3), (xr, 0.0, 1.3)]
    for i in range(3):
        FN.tube("BikeRack", pts[i], pts[i + 1], 0.025, "steel", 6)
FN.tube("Bike", (12.6, 0.73, 1.0), (13.6, 0.02, 1.6), 0.02, "red", 5)  # leaning on the rack's rail, its foot on the ground (it hung 6 cm up: Q1)
# Windows.
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    W = WF(ax, face, out)
    key = (ax, face, round(a0, 2), round(y0, 2))
    window_boarded(W, a0, a1, y0, y1, T, 600 + i, lit=key == ("x", -34.2, 7.0, 5.0), frame="frame_green")
    W.decal("Streak", a0 + 0.05, a0 + 0.4, max(1.0, y0 - 1.5), y0 - 0.13, "city_grime")
for i, (a0, a1, y0, y1) in enumerate(N_OPEN):
    window_open(FN, a0, a1, y0, y1, T, 650 + i, frame="frame_green")
for i, (a0, a1, y0, y1) in enumerate(E_OPEN):
    window_open(FE, a0, a1, y0, y1, T, 660 + i, frame="frame_green")
for i, (a0, a1, y0, y1) in enumerate(S_OPEN):  # (Q3)
    window_open(FS, a0, a1, y0, y1, T, 665 + i, frame="frame_green")
    FS.decal("Streak", a0 + 0.05, a0 + 0.4, max(1.0, y0 - 1.5), y0 - 0.13, "city_grime")
# A dead security light over the alley (the lens dark, a wire hanging), a camera bracket by it.
FE.box("SecLight", -25.2, -24.8, 2.9, 3.15, 0.0, 0.16, "steel_dk")
FE.box("SecLens", -25.16, -24.84, 2.92, 2.98, 0.16, 0.175, "bulb_dead")
FE.tube("SecWire", (-24.9, 2.9, 0.08), (-24.75, 2.2, 0.12), 0.008, "black", 4)
FE.box("CamBracket", -23.95, -23.85, 3.3, 3.4, 0.0, 0.3, "steel")
FE.obox("Camera", -23.9, 3.28, 0.32, 0.08, 0.07, 0.17, "white", lean=20)
# Pipes, vines, weeds, grime.
downpipe(FN, -0.3, H - 0.55)
downpipe(FN, 14.3, H - 0.55)
downpipe(FS, 0.0, H - 0.55)
downpipe(FE, -33.2, H - 0.55)
vine(FW, -22.5, 0.1, 6.0, 701, spread=1.2)
vine(FW, -28.0, 0.1, 7.5, 702, spread=1.2)
vine(FS, 10.4, 0.1, 5.5, 703, spread=1.0)
vine(FN, 0.4, 0.1, 4.5, 704, spread=0.6)
for (W, a0, a1, s) in ((FN, -1, 15, 711), (FS, -1, 15, 712), (FW, -34.2, -20.2, 713), (FE, -34.2, -20.2, 714)):
    weeds_along(W, a0, a1, s)
r = rnd(720)
for (W, a0, a1) in ((FN, -1, 15), (FS, -1, 15), (FW, -34.2, -20.2), (FE, -34.2, -20.2)):
    a = a0 + 0.4
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.8)
        if not (W is FN and PANEL[0] - 0.3 < a < PANEL[1]):
            streak(W, a, a + w, H - 1.25 - r.uniform(0.8, 2.4), H - 1.26, 0.03)
        a += w + r.uniform(0.7, 2.0)
for (W, a, y, w, h) in ((FW, -31.0, 3.2, 1.6, 1.2), (FS, 5.0, 6.0, 1.4, 1.0), (FE, -24.5, 3.0, 1.0, 1.6)):
    W.decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks", d=0.012)
# Urns on the parapet corners (the coping is the parapet's top; low, so no perch shelf).
for (x, z) in ((-0.85, -20.35), (14.85, -20.35)):
    with clutter("Urn", col=("hull", None), separate=False):  # 0.57 m tall: solid (task CC)
        tube("Urn", (x, H + 0.012, z), (x, H + 0.4, z), 0.16, "city_stone", 8)
        ball("UrnTop", (x, H + 0.45, z), 0.12, "city_stone")

# ---------------------------------------------------------------- roof
# The caved-in patch over the east balcony (10.5..13 x, -32.7..-30.2 z): splintered joists across
# it, torn membrane flaps, debris on floor 2 under it; elsewhere low clutter and a flat skylight.
CX0, CX1, CZ0, CZ1 = 10.5, 13.0, -32.7, -30.2
r = rnd(730)
for k in range(5):
    z = CZ0 + 0.25 + k * 0.5
    if k == 2:
        # Snapped at the hole's west edge and hanging into it from there (Q1: its end hung 20 cm
        # clear of the edge).
        obox("Joist", (11.1, 7.66, z), (0.6, 0.09, 0.05), "city_wood_dark", roll=-38, pivot=(10.5, 7.75, z))
        continue
    stub = r.uniform(0.15, 0.7)
    box("Joist", CX0, CX0 + stub, 7.55, 7.75, z - 0.05, z + 0.05, "city_wood_dark", collide=False)
    stub = r.uniform(0.15, 0.7)
    box("Joist", CX1 - stub, CX1, 7.55, 7.75, z - 0.05, z + 0.05, "city_wood_dark", collide=False)
for (ax, e, u0, u1, s) in (("x", CZ0, CX0, CX1, -1), ("x", CZ1, CX0, CX1, 1), ("z", CX0, CZ0, CZ1, -1), ("z", CX1, CZ0, CZ1, 1)):
    u = u0
    while u < u1 - 0.1:
        Lf = r.uniform(0.3, 0.7)
        tip = r.uniform(12, 35)
        c = ((u + Lf / 2, 7.95, e - s * 0.12) if ax == "x" else (e - s * 0.12, 7.95, u + Lf / 2))
        h = ((Lf / 2, 0.012, 0.14) if ax == "x" else (0.14, 0.012, Lf / 2))
        obox("Flap", c, h, "roof", pitch=(tip * s if ax == "x" else 0), roll=(-tip * s if ax == "z" else 0),
             pivot=((u + Lf / 2, 8.0, e) if ax == "x" else (e, 8.0, u + Lf / 2)))
        u += Lf + r.uniform(0.0, 0.2)
rubble((11.7, 4.0, -31.4), 1.3, 731, n=14, h=0.32, mk="roof", bricks=2)
for b in range(6):
    obox("Plank", (r.uniform(10.8, 12.8), 4.06, r.uniform(-32.4, -30.4)), (0.6, 0.03, 0.06), "city_wood_dark", yaw=r.uniform(0, 180), roll=r.uniform(-8, 8))
box("Puddle", 10.6, 11.9, 4.016, 4.018, -32.0, -30.3, "city_grime", collide=False)
# Skylight over the atrium (a low curb with grimy panes, one smashed), vents, drains, a hatch curb.
# 6 cm, never a ledge (Q1 solid_look: at 16 cm, the panes on it read as a solid slab you walked
# through ankle-deep; there is no step-up, so it stays walk-through and low).
# Art audit (2026-12-06): the panes were flat paint on a solid roof. Now a curb ring round real
# panes over the atrium, the roof cut under each pane and left as the bars between them (steel
# glazing bars on top); the collision roof stays whole (see-through, solid: no new route). The
# smashed pane is boarded over with a plywood sheet.
for (a0, a1, b0, b1) in ((AX0, AX1, AZ0, AZ0 + 0.1), (AX0, AX1, AZ1 - 0.1, AZ1),
                         (AX0, AX0 + 0.1, AZ0 + 0.1, AZ1 - 0.1), (AX1 - 0.1, AX1, AZ0 + 0.1, AZ1 - 0.1)):
    box("SkyCurb", a0, a1, 8.0, 8.06, b0, b1, "city_concrete", collide=False)
panes = []
for i in range(4):
    for j in range(3):
        x0, z0 = AX0 + 0.1 + i * 1.2, AZ0 + 0.1 + j * 1.95
        if (i, j) == (2, 1):
            box("SkyBoard", x0 - 0.03, x0 + 1.15, 8.0, 8.025, z0 - 0.03, z0 + 1.9, "boards", collide=False)
            continue
        panes.append((x0, x0 + 1.12, z0, z0 + 1.87))
skylight(panes, 8.0, 0.3, 8.035, 8.05)
for i in range(3):  # glazing bars over the roof strips between the panes
    x = AX0 + 0.1 + i * 1.2 + 1.12
    box("SkyBar", x, x + 0.08, 8.0, 8.045, AZ0 + 0.1, AZ1 - 0.1, "steel_dk", collide=False)
for j in range(2):
    z = AZ0 + 0.1 + j * 1.95 + 1.87
    for i in range(4):
        x0 = AX0 + 0.1 + i * 1.2
        box("SkyBar", x0, x0 + 1.12, 8.0, 8.045, z, z + 0.08, "steel_dk", collide=False)
for (x, z) in ((4.0, -32.5), (13.5, -22.0), (7.0, -21.5)):
    tube("Vent", (x, 8.0, z), (x, 8.32, z), 0.09, "steel", 8)
    obox("VentCap", (x, 8.36, z), (0.17, 0.045, 0.17), "steel", yaw=15)
for (x, z) in ((-0.3, -33.5), (14.3, -20.9)):
    box("Drain", x - 0.15, x + 0.15, 8.0, 8.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
box("HatchCurb", LB[0], LB[1], 8.0, 8.14, SZ0 - 0.14, SZ0, "city_concrete", collide=False)
# The AC unit hangs off the south parapet (outside: nothing to walk into on the roof).
with clutter("RoofAC", col=("box", ("RoofAC", "RoofACGrille")), separate=False):  # solid (task CC)
    FS.box("RoofAC", 3.0, 4.6, 7.5, 8.55, 0.05, 0.95, "ac")
    FS.box("RoofACGrille", 3.15, 4.45, 7.62, 8.4, 0.95, 0.97, "steel_dk")
for a in (3.2, 4.4):
    FS.box("RoofACBracket", a - 0.04, a + 0.04, 7.2, 7.5, 0.0, 0.9, "rust")
FS.tube("RoofACDuct", (3.8, 8.55, 0.4), (3.8, 8.75, 0.4), 0.09, "steel")
FS.box("RoofACDrip", 3.65, 3.95, 5.2, 7.48, 0.008, 0.01, "city_grime")

# ---------------------------------------------------------------- interior fittings
# Wood wainscot cap rail, pendant lamps into the atrium, wall lamps, portraits, a clock, a big
# SHHH plaque, notice board, exit sign over the doors, paper litter.
for (W, a0, a1, y) in ((WF("z", -0.7, 1), -33.9, -20.5, 0.0), (WF("z", 14.7, -1), -33.9, -20.5, 0.0), (WF("x", -33.9, 1), -0.7, 14.7, 0.0), (WF("x", -20.5, -1), -0.7, 14.7, 0.0),
                       (WF("z", -0.7, 1), -33.9, -20.5, 4.0), (WF("z", 14.7, -1), -33.9, -20.5, 4.0), (WF("x", -33.9, 1), -0.7, 14.7, 4.0), (WF("x", -20.5, -1), -0.7, 14.7, 4.0)):
    holes = []
    if W.axis == "x" and W.plane == -20.5 and y == 0.0:
        holes = [(5.9, 8.1, 0.0, 2.7)] + [(a - 0.1, b + 0.1, c - 0.15, d) for (a, b, c, d) in N_OPEN]
    if W.axis == "z" and W.plane == 14.7 and y == 4.0:
        holes = [(a - 0.1, b + 0.1, c - 0.15, d) for (a, b, c, d) in E_OPEN]
    if W.axis == "x" and W.plane == -33.9 and y == 4.0:  # (Q3: the open back windows)
        holes = [(a - 0.1, b + 0.1, c - 0.15, d) for (a, b, c, d) in S_OPEN]
    # No rail or skirting behind a bookcase backed onto the wall (its back panel sits in them).
    for (sx, sy, sz, sr) in SPOTS:
        sa, sd = (sx, sz) if W.axis == "x" else (sz, sx)
        if sr == 1.3 and abs(sd - W.plane) < 0.7 and abs(sy - y) < 0.5:
            holes.append((sa - 0.8, sa + 0.8, y - 0.5, y + 2.5))
    band(W, a0, a1, y + 0.97, y + 1.04, 0.05, "city_wood_dark", holes)  # clear of the window frames it crosses (3.5 cm) and the bookcase backs (4 cm)
    # The skirting starts inside the ground floor's 1.5 cm plate (its foot is not flush with the
    # bookcases' feet, which stand on the plate).
    band(W, a0, a1, y + 0.007, y + 0.13, 0.02, "city_wood_dark", [h for h in holes if h[2] < y + 0.2])
# Each rod hangs from a bar between skylight panes (art audit: the roof over the atrium is glass).
for (x, z) in ((6.26, -27.2), (8.66, -27.2), (7.46, -25.6), (7.46, -28.8)):
    tube("PendantRod", (x, 7.7, z), (x, 5.6, z), 0.01, "steel_dk", 4)
    _hull("PendantShade", [(x + 0.32 * math.cos(2 * math.pi * i / 10), 5.45, z + 0.32 * math.sin(2 * math.pi * i / 10)) for i in range(10)] +
          [(x + 0.08 * math.cos(2 * math.pi * i / 10), 5.65, z + 0.08 * math.sin(2 * math.pi * i / 10)) for i in range(10)], "green_paint", False)
    obox("PendantBulb", (x, 5.43, z), (0.08, 0.03, 0.08), "bulb_dead" if (x, z) != (7.46, -25.6) else "lit")
for (W, a, y) in ((WF("z", -0.7, 1), -31.5, 2.2), (WF("z", -0.7, 1), -31.5, 6.2), (WF("z", 14.7, -1), -23.5, 6.2), (WF("x", -33.9, 1), 5.6, 2.2), (WF("x", -33.9, 1), 10.4, 6.2)):
    # (Q1 fix round: the shade was a box hung 2 cm off its plate, the staircase shot's "floating
    # teal rectangle"; it now sits on a brass arm out of the plate, and tapers like a shade.)
    W.box("SconcePlate", a - 0.08, a + 0.08, y - 0.12, y + 0.12, 0.0, 0.03, "brass")
    W.box("SconceArm", a - 0.015, a + 0.015, y - 0.02, y + 0.02, 0.03, 0.1, "brass")
    W.box("SconceShade", a - 0.11, a + 0.11, y + 0.03, y + 0.19, 0.06, 0.22, "green_paint")
    W.box("SconceRim", a - 0.13, a + 0.13, y + 0.01, y + 0.03, 0.04, 0.24, "brass")
r = rnd(740)
for (W, a, y, w, h) in ((WF("x", -33.9, 1), 1.0, 1.9, 0.7, 0.9), (WF("x", -33.9, 1), 11.0, 1.9, 0.7, 0.9), (WF("z", -0.7, 1), -32.6, 5.9, 0.8, 1.0),
                        (WF("x", -20.5, -1), 10.0, 5.9, 0.9, 0.7)):
    W.box("PortraitFrame", a - w / 2, a + w / 2, y - h / 2, y + h / 2, 0.0, 0.04, "gold")
    W.box("Portrait", a - w / 2 + 0.07, a + w / 2 - 0.07, y - h / 2 + 0.07, y + h / 2 - 0.07, 0.04, 0.045, r.choice(("book_br", "book_g", "book_b")))
    W.box("PortraitFace", a - 0.1, a + 0.1, y - 0.05, y + 0.2, 0.045, 0.05, "beige")
clock(WF("x", -20.5, -1), 3.6, 3.0, r=0.24)
Wq = WF("z", -0.7, 1)
# The plaque hangs over a boarded window's inside: 5.5 cm deep, clear of its mullion (3.5 cm) and
# pane grime (4.4 cm) fronts (at 4 / 5 cm the grime and the face kept pushing each other).
Wq.box("ShhhPlaque", -26.8, -24.4, 5.4, 6.2, 0.0, 0.055, "city_walnut")
Wq.box("ShhhFace", -26.7, -24.5, 5.48, 6.12, 0.055, 0.065, "cream")
for k, a in enumerate((-26.4, -26.0, -25.6, -25.2, -24.85)):  # "SHHH!" as chunky letter blocks
    Wq.box("ShhhLetter", a, a + 0.25 if k < 4 else a + 0.08, 5.6, 6.0, 0.065, 0.08, "black")
Wn = WF("x", -20.5, -1)
Wn.box("NoticeBoard", 9.0, 10.4, 1.3, 2.2, 0.0, 0.025, "cork")
for p in range(4):
    Wn.obox("Notice", 9.2 + p * 0.33, 1.75 + r.uniform(-0.2, 0.2), 0.03 + 0.003 * p, 0.12, 0.16, 0.001, r.choice(("paper", "poster1", "poster2")), tilt=r.uniform(-10, 10))
Wn.box("ExitSign", 6.7, 7.3, 2.95, 3.17, 0.0, 0.08, "exit")
for p in range(14):
    yl = r.choice((0.0, 4.0))
    xp, zp = r.uniform(0.0, 14.0), r.uniform(-33.5, -21.0)
    if yl > 0 and (AX0 - 0.2 < xp < AX1 + 0.2 and AZ0 - 0.2 < zp < AZ1 + 0.2 or xp < 3.4 and -28.3 < zp < -23.1):
        continue
    yaw = r.uniform(0, 180)
    if clear_of(SPOTS, xp, yl, zp):
        obox("Paper", (xp, yl + (0.023 if yl == 0.0 else 0.008), zp), (0.1, 0.002, 0.14), "paper", yaw=yaw)
for (x, z) in ((2.5, -32.0), (12.0, -21.5), (4.0, -25.5)):
    tube_light((x, 3.695, z), 1.2, "x", int(x * 10), dead=x > 3.0)
# V2: the live tube lit (the atrium's live pendant has its light in library.tscn); green-shaded
# desk lamps on the reading tables, one failing.
fixture_light("tube", (2.5, 3.45, -32.0), "flicker", rng=5.0)
desk_lamp(furniture_xf("library", "ReadingTable0"), -0.35, -0.3)
desk_lamp(furniture_xf("library", "ReadingTable1"), -0.35, -0.3, state="blink")
