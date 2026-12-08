# POOPVILLE MALL, detail pass. Run from mall.py after the blockout pieces exist (start(..., detail=True)).
# The first of the modern angular family (modern.py): teal and white cassettes, a leaning glass prow, a
# glass corner and an orange wedge of a canopy; inside, four floors of dead shops round an atrium under
# a skylight, a stopped escalator, and a food court along the back wall.
# Detail adds no collision (the blockout's bodies stay as they are); the solid furniture is the kit's,
# placed in props/buildings/mall.tscn, which also has the neon's lights. Godot world coordinates.
# Names from mall.py: T, X0, X1, Z0, ZN, H, CH, XC, DOOR, SIDE, BACK, N_OPEN, N_SLOT, E_SHOP, E_OPEN,
# W_OPEN, LA, LB, SZ0, SZ1, HOLE_A, HOLE_B, AX0, AX1, AZ0, AZ1, ATRIUM, ROOF_HOLE, SHOP_DOORS.
exec(open(PY + "modern.py").read())

IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, ZN - T  # the rooms' inner faces
FLOORS = (0.0, 4.0, 8.0, 12.0)
PX0, PX1, PY0, PY1 = -2.0, 14.0, 8.0, H - 1.74  # the glass prow
SHX, SPART = 14.0, (-33.0, -25.5)  # the shop fronts' wall, the partitions between the shops
WALLS = ("city_plaster_cream", "city_plaster_yellow", "city_plaster_blue", "city_plaster_rose")


def _inside(p):
    return IX0 - 0.01 < p.x < IX1 + 0.01 and IZ0 - 0.01 < p.z < IZ1 + 0.01 and p.y < 15.99


def _rule(shell, base, c, n):
    if shell == "ramp" or base in ("FloorEscalator", "WallChamfer"):
        return None  # drawn as steps / as a glass wall below
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "WallProw":
        return None if n.z < -0.9 or n.y < -0.05 else ("city_panel_white" if n.y > 0.3 else "city_panel_teal")
    if base == "WallCanopy":
        return None if n.z < -0.9 else ("city_panel_white" if n.y < -0.9 else "city_panel_orange")
    if base == "WallShop":
        q = c + n * 0.05
        if n.x < -0.9:
            return "city_panel_white"
        if c.x < 14.31:
            return "city_plaster_cream"
        return "city_plaster_rose" if q.z < SPART[0] + 0.15 else ("city_plaster_blue" if q.z < SPART[1] + 0.15 else "city_plaster_yellow")
    if shell == "panel":
        if n.y <= 0.3 and _inside(c + n * 0.05):
            return WALLS[min(3, max(0, int((c.y + 0.15) // 4.0)))]
        return "city_panel_gray"
    if shell == "floor":
        if n.y > 0.9:
            return {4: "city_tile_cream", 8: "city_lino", 12: "city_carpet_purple"}[int(round(c.y))]
        return "city_ceiling_tile"
    if shell == "roof":
        return "city_roof_tar" if n.y > 0.9 else ("city_ceiling_tile" if n.y < -0.9 else "city_concrete")
    return "city_plaster_cream"


cut_levels([o for o in shells() if o["shell"] == "panel"], (3.85, 7.85, 11.85, 15.99))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("mall")

FN, FE, FS, FW = WF("x", ZN, 1), WF("z", X1, 1), WF("x", Z0, -1), WF("z", X0, -1)
IN, IE, IS, IW = (W.inner(T) for W in (FN, FE, FS, FW))
FC = PF((XC, 0.0, ZN), (1, 0, -1), (0, 1, 0))  # the cut corner
if FC.n.x < 0.0:
    FC.n = -FC.n
FCL = CH * math.sqrt(2.0)
PV = Vector((0.0, PY1 - PY0, 1.0))
FP = PF((PX0, PY0, ZN), (1, 0, 0), PV)  # the prow's leaning glass, up its slope
if FP.n.z < 0.0:
    FP.n = -FP.n
PL = PV.length

# ---------------------------------------------------------------- floors
box("FloorPlate", IX0, XC, 0.0, 0.015, IZ0, IZ1, "city_tile_cream", collide=False)
box("FloorPlate", XC, IX1, 0.0, 0.015, IZ0, ZN - CH, "city_tile_cream", collide=False)
prism("FloorPlate", [(XC, ZN - CH), (IX1, ZN - CH), (XC, ZN - T - 0.1)], 0.0, 0.015, "city_tile_cream", collide=False)
for (x0, x1, z0, z1, mk) in ((AX0 - 0.6, AX1 + 0.6, AZ0 - 0.6, AZ0 - 0.3, "city_panel_orange"), (AX0 - 0.6, AX1 + 0.6, AZ1 + 0.3, AZ1 + 0.6, "city_panel_orange"),
                             (AX0 - 0.6, AX0 - 0.3, AZ0 - 0.3, AZ1 + 0.3, "city_panel_orange"), (AX1 + 0.3, AX1 + 0.6, AZ0 - 0.3, AZ1 + 0.3, "city_panel_orange"),
                             (IX0 + 0.1, AX0 - 0.7, -23.3, -22.7, "city_tile_teal"), (4.6, 9.4, -20.3, -14.6, "rubber"),
                             (14.3, IX1, -32.7, -25.5, "city_lino"), (14.3, IX1, IZ0, -33.0, "city_wood")):
    box("FloorInlay", x0, x1, 0.0, 0.026, z0, z1, mk, collide=False)
for k in range(13):  # the entrance mat's ribs
    box("MatRib", 4.7, 9.3, 0.026, 0.036, -20.1 + 0.42 * k, -19.92 + 0.42 * k, "black", collide=False)
for (x0, x1, z0, z1) in [(SHX, SHX + 0.3, d[0], d[1]) for d in SHOP_DOORS] + [(X0, IX0, SIDE[0], SIDE[1]), (DOOR[0], DOOR[1], IZ1, ZN), (BACK[0], BACK[1], Z0, IZ0)]:
    box("DoorSill", x0 + 0.01, x1 - 0.01, 0.0, 0.03, z0 + 0.01, z1 - 0.01, "steel", collide=False)

# ---------------------------------------------------------------- whole windows (glass is solid: the collision stays)
GN = [(-5.2, 0.4, 0.6, 3.1), (0.9, 3.2, 0.6, 3.1), (10.9, 15.5, 0.6, 3.1), (11.6, 15.4, 4.9, 6.9)]
GE = [(-41.5, -37.5, 4.9, 6.9), (-31.5, -22.0, 8.9, 10.9), (-41.5, -33.5, 12.9, 14.9)]
GW = [(-20.6, -15.2, 0.6, 3.1), (-20.6, -15.2, 4.9, 6.9), (-35.2, -28.2, 4.9, 6.9), (-21.5, -15.2, 8.9, 10.9), (-34.8, -22.0, 12.9, 14.9)]
for (W, rects, seed) in ((FN, GN, 1200), (FE, GE, 1220), (FW, GW, 1240)):
    for (k, (a0, a1, y0, y1)) in enumerate(rects):
        glazed(W, a0, a1, y0, y1, T, max(2, int(round((a1 - a0) / 1.35))), seed + k, [y0, y0 + 0.62, y1] if y0 < 1.0 else [y0, y1])

# ---------------------------------------------------------------- the prow: the wall behind it opened, its glass, its edges
for (a0, a1, y0, y1) in ((PX0 + 0.35, PX1 - 0.35, 8.2, 11.6), (PX0 + 0.35, PX1 - 0.35, 12.08, PY1 - 0.1)):
    open_shells(FN, a0, a1, y0, y1, T, "city_panel_white")
    for (p0, p1, q0, q1) in ((a0, a1, y0 - 0.1, y0), (a0, a1, y1, y1 + 0.08), (a0 - 0.1, a0, y0 - 0.1, y1 + 0.08), (a1, a1 + 0.1, y0 - 0.1, y1 + 0.08)):
        IN.box("ProwTrim", p0, p1, q0, q1, 0.0, 0.03, "city_panel_white")
    for k in range(1, 5):  # slim columns in the wide opening
        a = a0 + (a1 - a0) * k / 5
        FN.box("ProwColumn", a - 0.06, a + 0.06, y0, y1, -0.21, -0.09, "city_panel_white")
curtain(FP, 0.0, PX1 - PX0, [0.0] + [(y - PY0) * PL / (PY1 - PY0) for y in (9.9, 11.55, 12.15, 13.6)] + [PL], 10, 1260, broken=0.06, dirty=0.35, boarded=0.04, spandrels=(2,))
for (y, mk) in ((0.05, "neon_pink"), (PL - 0.05, "neon_cyan")):  # light lines along the glass's foot and brow
    FP.tube("ProwNeon", (0.1, y, 0.1), (PX1 - PX0 - 0.1, y, 0.1), 0.022, mk, 8)
    for i in range(9):
        a = 0.3 + (PX1 - PX0 - 0.6) * i / 8
        FP.box("NeonClip", a - 0.02, a + 0.02, y - 0.03, y + 0.03, 0.03, 0.1, "steel_dk")
for i in range(1, 8):  # standing seams on its sloped top
    x = PX0 + 2.0 * i
    _hull("Seam", [(x + e, y + t, z) for e in (-0.018, 0.018) for (y, z) in ((PY1 + 0.02, ZN + 0.985), (H - 0.03, ZN + 0.02)) for t in (0.0, 0.06)], "city_panel_white", False)
SLOT = (PX1 + 0.05, N_SLOT[1], N_SLOT[2], N_SLOT[3])  # what the prow leaves of the broken window behind it
slim_open(FN, *SLOT, T, 1262, nx=1)
FN.box("SlotJamb", SLOT[0] - 0.13, SLOT[0], SLOT[2], SLOT[3], -T + 0.02, -0.02, "city_panel_white")

# ---------------------------------------------------------------- the glass corner
curtain(FC, 0.0, FCL, [0.0, 0.6, 3.55, 4.15, 7.55, 8.15, 11.55, 12.15, 15.45, H - 0.06], 4, 1270, d=-0.02, broken=0.05, dirty=0.3, boarded=0.05, spandrels=(0, 2, 4, 6, 8), deep=0.14)
for y in FLOORS[1:] + (16.0,):
    FC.box("CornerSpandrel", 0.32, FCL - 0.32, y - 0.4, y + 0.1, -0.29, -0.16, "city_panel_white")
for (a0, a1) in ((-0.05, 0.1), (FCL - 0.1, FCL + 0.05)):
    FC.box("CornerPost", a0, a1, 0.0, H, -0.16, 0.06, "city_panel_white")
FC.box("CornerCap", -0.06, FCL + 0.06, H - 0.07, H + 0.01, -0.06, 0.1, "city_panel_white")
FC.pts("CornerCoping", [(a, y, d) for a in (0.05, FCL - 0.05) for (y, d) in ((H + 0.005, -0.04), (H - 0.06, -0.04), (H - 0.5, -0.32), (H - 0.44, -0.32))], "city_panel_white")
FC.box("CornerBack", 0.35, FCL - 0.35, 16.0, H - 0.52, -0.31, -0.26, "city_panel_gray")


# ---------------------------------------------------------------- cladding
def front(i, j, r):
    return "city_panel_orange" if (3 * i + j) % 17 == 5 else ("city_panel_teal" if j < 3 or (i + j) % 5 == 0 else "city_panel_white")


def flank(i, j, r):  # a slanted color break
    return "city_panel_orange" if (2 * i + 5 * j) % 29 == 3 else ("city_panel_white" if i + 1.6 * j > 15.0 else "city_panel_teal")


def rear(i, j, r):
    return "city_panel_gray" if j > 9 else ("city_panel_white" if (i + j) % 7 == 0 else "city_panel_teal")


HN = _g([N_OPEN, SLOT] + GN, 0.1) + _g([DOOR], 0.16) + [(3.46, 10.54, 3.1, 5.36), (PX0 - 0.02, PX1 + 0.02, 7.96, H + 0.1)]
cladding(FN, X0, XC - 0.02, 0.3, H - 0.4, HN, front, 1281)
cladding(FE, Z0, ZN - CH - 0.02, 0.3, H - 0.4, _g([E_SHOP, E_OPEN] + GE, 0.1), flank, 1282)
cladding(FW, Z0, ZN, 0.3, H - 0.4, _g([W_OPEN] + GW, 0.1) + _g([SIDE], 0.16), flank, 1283)
cladding(FS, X0, X1, 0.3, H - 0.4, _g([BACK], 0.16), rear, 1284)
for (W, a0, a1, holes) in ((FN, X0 - 0.07, XC - 0.1, [DOOR]), (FE, Z0 - 0.07, ZN - CH - 0.1, []), (FW, Z0, ZN, [SIDE]), (FS, X0, X1, [BACK])):
    band(W, a0, a1, 0.0, 0.28, 0.07, "city_concrete", _g(holes, 0.14))
for (W, a0, a1) in ((FN, X0 - 0.12, PX0), (FN, PX1, XC), (FE, Z0 - 0.12, ZN - CH), (FW, Z0, ZN), (FS, X0, X1)):
    coping(W, a0, a1, H, T)

# ---------------------------------------------------------------- the canopy and the doors
for k in range(1, 8):
    x = 3.5 + 7.0 * k / 8
    _hull("CanopySeam", [(x + e, y + t, z) for e in (-0.02, 0.02) for (y, z) in ((5.26, ZN + 0.02), (3.24, ZN + 1.175)) for t in (0.0, 0.07)], "city_panel_orange", False)
box("CanopyLip", 3.44, 10.56, 3.12, 3.24, ZN + 1.12, ZN + 1.24, "city_panel_white", collide=False)
tube("CanopyNeon", (3.6, 3.15, ZN + 1.26), (10.4, 3.15, ZN + 1.26), 0.025, "neon_cyan", 8)
for x in (3.9, 4.9, 6.0, 7.0, 8.0, 9.1, 10.1):
    downlight(x, 3.2, ZN + 0.62, live=x != 8.0)
doorway(FN, DOOR[0], DOOR[1], DOOR[3], T, mk="city_panel_white", state="empty")
for s in (-1, 1):  # the sliding doors, stuck open against the inside wall
    for k in range(2):
        a, d = 7.0 + s * (2.66 + 0.14 * k), 0.06 + 0.07 * k
        for (p0, p1, q0, q1) in ((-0.49, -0.42, 0.04, 3.0), (0.42, 0.49, 0.04, 3.0), (-0.42, 0.42, 0.04, 0.16), (-0.42, 0.42, 2.92, 3.0), (-0.42, 0.42, 1.0, 1.06)):
            IN.box("SlideFrame", a + p0, a + p1, q0, q1, d, d + 0.045, "steel")
        IN.box("SlideGlass", a - 0.43, a + 0.43, 0.15, 2.93, d + 0.017, d + 0.027, "city_glass_dirty" if k else "city_glass")
IN.box("DoorTrack", 3.6, 10.4, 3.34, 3.6, 0.0, 0.2, "city_panel_gray")
IN.box("DoorSensor", 6.85, 7.15, 3.26, 3.34, 0.04, 0.16, "black")
sign_text(IN, "THANKS FOR SHOPPING", 7.0, 3.47, 0.034, "neon_yellow", 0.2, 0.012)
doorway(FW, SIDE[0], SIDE[1], SIDE[3], T, mk="city_panel_white", state="working", paint="doorpaint_green")
doorway(FS, BACK[0], BACK[1], BACK[3], T, mk="city_panel_white", state="working", paint="doorpaint_red")
exit_sign(IW, -23.0, 2.95, right_of(IW))
exit_sign(IS, 13.85, 2.95, right_of(IS))
FS.box("DockLamp", 13.7, 14.0, 2.78, 2.92, 0.0, 0.2, "steel_dk")
FS.box("DockLens", 13.73, 13.97, 2.755, 2.78, 0.05, 0.18, "sec_light")
fixture_light("bulb", FS.P(13.85, 2.6, 0.2), energy=1.2, rng=5.0)
for a in (BACK[0] - 0.5, BACK[1] + 0.2):
    FS.box("DockStripe", a, a + 0.3, 0.35, 2.3, 0.04, 0.052, "yellow")

# ---------------------------------------------------------------- smashed windows, the wall signs, plant grilles
slim_open(FN, *N_OPEN, T, 1301)
slim_open(FE, *E_SHOP, T, 1302, nx=3)
slim_open(FE, *E_OPEN, T, 1303)
slim_open(FW, *W_OPEN, T, 1304)
for (W, a, y, mk) in ((FW, -38.8, 10.0, "neon_pink"), (FE, -27.5, 13.6, "neon_cyan")):  # MALL, on both flanks
    W.box("BigBoard", a - 3.1, a + 3.1, y - 1.3, y + 1.3, 0.04, 0.1, "city_panel_orange")
    for (p0, p1, q0, q1) in ((-3.16, 3.16, 1.3, 1.38), (-3.16, 3.16, -1.38, -1.3), (-3.16, -3.1, -1.3, 1.3), (3.1, 3.16, -1.3, 1.3)):
        W.box("BigRim", a + p0, a + p1, y + q0, y + q1, 0.04, 0.16, "city_panel_white")
    sign_text(W, "MALL", a, y, 0.36, mk, 0.1, 0.1, "BigLetter")
for (a, y) in ((2.0, 9.0), (7.5, 9.0), (13.0, 5.2)):
    FS.box("Grille", a - 1.1, a + 1.1, y, y + 1.5, 0.04, 0.07, "steel_dk")
    for k in range(9):
        FS.pts("Louvre", [(b, y + 0.08 + 0.155 * k + q, d) for b in (a - 1.02, a + 1.02) for (q, d) in ((0.0, 0.13), (0.02, 0.13), (0.1, 0.07), (0.12, 0.07))], "city_panel_gray")

# ---------------------------------------------------------------- stairs, escalator, the atrium's edges
for (lane, up, y) in ((LA, 1, 0.0), (LB, 0, 4.0), (LA, 1, 8.0), (LB, 0, 12.0)):
    stairs("z", lane[0], lane[1], SZ1 if up else SZ0, SZ0 if up else SZ1, y, y + 4.0, mk="city_concrete", nose="yellow")
escalator(9.0, 11.0, -22.0, -27.0, 4.0)
for (name, y) in (("TWO", 4.0), ("THREE", 8.0), ("FOUR", 12.0)):
    sign_text(IW, name, -38.5, y + 2.6, 0.11, "city_panel_orange", 0.0, 0.015)
directory(WF("x", SZ1, 1), (LB[0] + LB[1]) / 2, 4.0, 1321, 1)
directory(WF("x", SZ1, 1), (LB[0] + LB[1]) / 2, 12.0, 1322, 3)
for (j, y) in enumerate(FLOORS[1:]):
    glow = ("neon_cyan", "neon_pink", "neon_yellow")[j]
    for (h, (x0, x1, z0, z1)) in enumerate(ATRIUM[y]):
        sides = [(WF("x", z0, 1), x0, x1, (x0, z0 - 0.09), (x1, z0 - 0.09)), (WF("x", z1, -1), x0, x1, (x0, z1 + 0.09), (x1, z1 + 0.09)),
                 (WF("z", x0, 1), z0 + 0.04, z1 - 0.04, (x0 - 0.09, z0), (x0 - 0.09, z1)), (WF("z", x1, -1), z0 + 0.04, z1 - 0.04, (x1 + 0.09, z0), (x1 + 0.09, z1))]
        for (k, (W, a0, a1, p, q)) in enumerate(sides):
            if y == 4.0 and h == 1 and k == 0:  # the escalator lands on this edge
                a1, q = 8.95, (8.8, q[1])
            edge_band(W, a0, a1, y, glow=glow)
            rail_stubs(p, q, y, 1340 + 20 * j + 5 * h + k)

# ---------------------------------------------------------------- the ground floor's shops
FSH = WF("z", SHX, -1)
for (a0, a1, n, seed) in ((-42.3, -38.5, 3, 1401), (-35.1, -33.3, 2, 1402), (-24.9, -23.3, 1, 1403), (-20.2, -18.8, 1, 1404)):
    glazed(FSH, a0, a1, 0.45, 2.6, 0.3, n, seed, dirty=0.2)
    FSH.box("ShopRiser", a0, a1, 0.02, 0.37, 0.0, 0.03, "city_tile_teal")
for d in SHOP_DOORS:
    doorway(FSH, d[0], d[1], d[3], 0.3, mk="city_panel_gray", state="empty")
for k in range(18):  # the middle shop's other half stays shuttered
    h = 2.6 / 18
    FSH.pts("ShutterSlat", [(a, 0.02 + h * k + q, d) for a in (-30.1, -25.9) for (q, d) in ((0.0, 0.0), (h, 0.0), (0.012, 0.042), (h * 0.62, 0.03))], "city_panel_gray" if k % 6 else "steel")
for (name, c, hw, fa, glow) in (("BROWN TOWN", -37.9, 4.4, "city_panel_orange", "neon_yellow"), ("PLUNGER HUT", -29.1, 3.4, "city_panel_teal", "neon_red"), ("WIPE OUT", -21.9, 3.1, "city_panel_gray", "neon_green")):
    FSH.box("ShopFascia", c - hw, c + hw, 2.97, 3.62, 0.0, 0.17, fa)
    FSH.box("ShopFasciaRim", c - hw - 0.02, c + hw + 0.02, 2.94, 2.97, 0.0, 0.2, "city_panel_white")
    sign_text(FSH, name, c, 3.31, 0.085, glow, 0.17, 0.028, "NeonLetter")
for z in (-39.6, -28.4):  # slatwall down the shops' back wall
    for k in range(5):
        IE.box("Slatwall", z - 1.9, z + 1.9, 0.5 + 0.42 * k, 0.86 + 0.42 * k, 0.0, 0.03, "city_oak")
r = rnd(1411)
for k in range(13):  # plungers, on their hooks in the middle shop
    z, y = -30.0 + 0.26 * k, 2.3
    if r.random() < 0.25:
        continue
    IE.tube("PlungerStick", (z, y - 0.42, 0.11), (z, y + 0.02, 0.11), 0.011, "city_wood", 6)
    IE.pts("PlungerCup", [(z + q * math.cos(t), y_, 0.11 + q * math.sin(t)) for (q, y_) in ((0.03, y - 0.42), (0.072, y - 0.53)) for t in [2 * math.pi * i / 10 for i in range(10)]], r.choice(("red", "orange", "red")))
    IE.box("PlungerHook", z - 0.01, z + 0.01, y - 0.01, y + 0.01, 0.0, 0.12, "chrome")

# ---------------------------------------------------------------- the food court, along the back wall
STALLS = (("BURP BURGER", 2.2, "city_panel_orange", "neon_yellow", ("orange", "red", "yellow")), ("SLUDGE SLUSH", 6.5, "city_panel_teal", "neon_cyan", ("purple", "blue", "pink")),
          ("TACO DROP", 10.6, "city_panel_gray", "neon_green", ("yellow", "green", "red")))
for (k, (name, c, fa, glow, cols)) in enumerate(STALLS):
    hw = 1.95 if k < 2 else 1.75
    IS.box("StallTile", c - hw, c + hw, 0.03, 2.1, 0.0, 0.03, "city_enamel" if k % 2 else "city_tile_teal")
    IS.box("StallFascia", c - hw, c + hw, 2.95, 3.66, 0.0, 0.3, fa)
    IS.box("StallRim", c - hw - 0.03, c + hw + 0.03, 2.91, 2.95, 0.0, 0.33, "city_panel_white")
    sign_text(IS, name, c, 3.31, 0.07, glow, 0.3, 0.028, "NeonLetter")
    for j in (-1, 0, 1):  # the menu boards: lit, a picture and price lines
        m = c + j * hw * 0.66
        IS.box("MenuCase", m - 0.56, m + 0.56, 2.14, 2.84, 0.0, 0.09, "black")
        IS.box("MenuLit", m - 0.52, m + 0.52, 2.18, 2.8, 0.09, 0.1, "poster_lit")
        disc(IS, m - 0.27, 2.52, 0.17, 0.1, 0.108, cols[j + 1], "MenuArt", 14)
        for q in range(4):
            IS.box("MenuLine", m + 0.02, m + 0.44 - 0.07 * (q % 3), 2.64 - 0.11 * q, 2.68 - 0.11 * q, 0.1, 0.107, "black")
for x in (4.33, 8.62):
    IS.box("StallPier", x - 0.11, x + 0.11, 0.0, 3.69, 0.0, 0.36, "city_panel_white")

# ---------------------------------------------------------------- dead shops up the walls
O, Q, GR = "city_panel_orange", "city_panel_teal", "city_panel_gray"
FRONTS = {
    0.015: [(IW, -34.8, -30.6, "LOG CABIN", "shutter", O, "neon_yellow"), (IW, -30.2, -25.4, "ROYAL FLUSH", "poster", GR, "neon_pink")],
    4.0: [(IE, -36.8, -32.2, "PIPE DREAMS", "shutter", GR, "neon_cyan"), (IE, -31.6, -26.8, "FLUSH FASHION", "poster", Q, "neon_pink"), (IE, -22.4, -18.8, "SOAP OPERA", "boards", O, "neon_yellow"),
          (IS, 0.4, 5.2, "GOLDEN THRONE", "shutter", GR, "neon_yellow"), (IS, 5.8, 10.4, "PAPER TRAIL", "poster", O, "neon_cyan"), (IS, 11.2, 15.8, "BOWL GAMES", "boards", Q, "neon_green"),
          (IW, -27.6, -21.2, "THE BIG STOOL", "shutter", Q, "neon_red")],
    8.0: [(IE, -41.8, -37.2, "SEWER RAT", "boards", GR, "neon_green"), (IE, -36.6, -32.0, "DRAIN BRAINS", "shutter", O, "neon_yellow"),
          (IS, 0.4, 5.2, "NUMBER TWO", "poster", Q, "neon_pink"), (IS, 5.8, 10.4, "LOO LAND", "shutter", GR, "neon_cyan"), (IS, 11.2, 15.8, "STINK INK", "poster", O, "neon_red"),
          (IW, -34.8, -29.6, "WASTE NOT", "shutter", GR, "neon_yellow")],
    12.0: [(IE, -32.6, -27.4, "TOP FLUSH", "poster", GR, "neon_pink"), (IE, -26.8, -22.0, "PRIZE ROOM", "shutter", Q, "neon_green"),
           (IS, 0.4, 5.2, "SKID MARKS", "boards", O, "neon_red"), (IS, 5.8, 10.4, "BOG STANDARD", "shutter", Q, "neon_yellow"), (IS, 16.0, 19.4, "TOOT", "poster", GR, "neon_cyan")],
}
for (y, rows) in FRONTS.items():
    for (k, (W, a0, a1, name, kind, fa, glow)) in enumerate(rows):
        shopfront(W, a0, a1, y, name, 1500 + int(y) * 10 + k, kind, fa, glow, u=min(0.07, (a1 - a0 - 0.4) / (4 * len(name))))
for y in FLOORS[1:]:
    band(IN, IX0, XC - 0.3, y, y + 0.14, 0.02, "city_panel_gray")

# ---------------------------------------------------------------- roof: skylight over the atrium, the hole, vents
bx, bz = 7.4 / 5, 10.6 / 7
skylight([(3.3 + bx * i + 0.09, 3.3 + bx * (i + 1) - 0.09, -34.7 + bz * j + 0.09, -34.7 + bz * (j + 1) - 0.09) for i in range(5) for j in range(7)], 16.0, 0.3, 15.93, 15.945, mk="city_panel_white")
caved_roof(ROOF_HOLE[0], ROOF_HOLE[1], ROOF_HOLE[2], ROOF_HOLE[3], 1601, top=16.0)
low_rubble((14.3, 12.0, -38.6), 1.1, 1602, 18, 3, "city_concrete")
for (x, z) in ((-0.5, -20.0), (17.4, -30.0), (12.6, -24.4), (1.0, -40.8)):
    tube("Vent", (x, 16.0, z), (x, 16.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 16.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)
box("Drain", 18.6, 18.9, 16.0, 16.02, -35.0, -34.7, "steel_dk", collide=False)

# ---------------------------------------------------------------- lights, each in its fitting
BARS = {
    3.7: [(2.0, -17.2, "x", "on"), (12.0, -17.2, "x", "on"), (-2.2, -31.0, "z", "on"), (-2.2, -21.4, "z", "on"), (2.6, -39.4, "x", "on"), (9.4, -39.4, "x", "on"),
          (12.6, -29.5, "z", "flicker"), (17.0, -38.6, "z", "on"), (17.0, -29.3, "z", "on"), (17.0, -21.6, "z", "on"), (-2.6, -42.0, "x", "on")],
    7.7: [(7.0, -17.8, "x", "on"), (-1.8, -19.0, "z", "on"), (-1.8, -30.0, "z", "flicker"), (15.4, -23.6, "z", "on"), (15.4, -33.6, "z", "on"), (6.0, -39.6, "x", "on")],
    11.7: [(1.6, -17.8, "x", "on"), (11.4, -17.8, "x", "on"), (-1.8, -28.6, "z", "on"), (15.4, -24.8, "z", "on"), (15.4, -35.4, "z", "flicker"), (6.0, -39.6, "x", "on")],
    15.7: [(7.0, -17.6, "x", "on"), (-1.8, -26.0, "z", "on"), (15.6, -23.6, "z", "on"), (15.6, -32.4, "z", "on"), (5.0, -39.6, "x", "on")],
}
for (top, rows) in BARS.items():
    for (x, z, ax, state) in rows:
        linear_light((x, top, z), 2.4, ax, drop=0.32, state=state, energy=1.5, rng=8.0)
for (x, top, z, ax, tl) in ((12.4, 3.7, -35.6, "z", 0.0), (1.2, 7.7, -36.4, "x", 9.0), (12.8, 7.7, -29.0, "z", 0.0), (12.8, 11.7, -30.0, "z", 11.0), (-1.8, 15.7, -18.6, "z", 0.0)):  # dead ones
    linear_light((x, top, z), 2.4, ax, drop=0.32, live=False, tilt=tl)
light_ring((7.0, 13.6, -28.6), 1.9, 6, 15.7, "neon_yellow", turn=0.3, energy=2.4, rng=11.0)
light_ring((5.1, 11.2, -31.6), 1.0, 3, 15.7, "neon_cyan", turn=0.8, energy=1.4, rng=7.0)


# ---------------------------------------------------------------- receipts, bags, broken glass, grime
def _litter_ok(x, y, z):
    if not clear_of(SPOTS, x, y, z) or (x > XC - 0.6 and z > ZN - CH - 1.0) or (x < -1.2 and z < -35.0):
        return False
    if y > 0.0:
        return not any(h[0] - 0.5 < x < h[1] + 0.5 and h[2] - 0.5 < z < h[3] + 0.5 for h in ATRIUM[y]) and not (y == 12.0 and 12.4 < x < 16.2 and -40.6 < z < -36.4)
    if abs(x - 14.15) < 0.5 or x > 13.9 or (8.6 < x < 11.4 and -27.4 < z < -21.2) or (4.3 < x < 9.7 and z > -20.6) or (x < AX0 and abs(z + 23.0) < 0.6):
        return False
    return not any(abs(v) < 0.45 for v in (x - AX0 + 0.45, x - AX1 - 0.45, z - AZ0 + 0.45, z - AZ1 - 0.45))


r = rnd(1701)
for _k in range(190):
    y = r.choice((0.0, 0.0, 4.0, 8.0, 12.0))
    x, z = r.uniform(IX0 + 0.5, IX1 - 0.6), r.uniform(IZ0 + 0.6, IZ1 - 0.5)
    yaw, kind = r.uniform(0, 180), r.random()
    if not _litter_ok(x, y, z):
        continue
    top = 0.015 if y == 0.0 else y
    if kind < 0.4:
        obox("Receipt", (x, top + 0.009, z), (0.035, 0.002, 0.12), "paper", yaw=yaw)
    elif kind < 0.6:
        obox("Flyer", (x, top + 0.009, z), (0.1, 0.002, 0.14), r.choice(("poster1", "poster3", "yellow")), yaw=yaw)
    elif kind < 0.8:
        obox("FlatBag", (x, top + 0.014, z), (0.15, 0.007, 0.2), r.choice(("pink", "cream", "orange", "blue")), yaw=yaw)
    else:
        for _i in range(5):
            s, px, pz = r.uniform(0.02, 0.05), x + r.uniform(-0.25, 0.25), z + r.uniform(-0.25, 0.25)
            _hull("GlassCrumb", [(px + s * math.cos(t), yy, pz + s * math.sin(t)) for t in (yaw, yaw + 1.9, yaw + 4.0) for yy in (top + 0.007, top + 0.013)], "city_glass", False)
vine(FW, -25.0, 0.1, 5.0, 1711, spread=0.5)
vine(FS, 17.6, 0.1, 6.2, 1712, spread=0.7)
vine(FE, -20.4, 0.1, 5.4, 1713, spread=0.6)
for (W, a0, a1, s) in ((FW, Z0, SIDE[0] - 0.5, 1721), (FW, SIDE[1] + 0.5, ZN, 1722), (FE, Z0, ZN - CH, 1723), (FS, X0, BACK[0] - 0.6, 1724), (FN, X0, DOOR[0] - 1.8, 1725)):
    weeds_along(W, a0, a1, s)
r = rnd(1731)
for (W, a0, a1) in ((FN, X0 + 0.4, PX0 - 0.8), (FE, Z0 + 0.5, ZN - CH - 0.8), (FW, Z0 + 0.5, ZN - 0.8), (FS, X0 + 0.5, X1 - 0.8)):
    a = a0
    while a < a1:
        w = r.uniform(0.25, 0.6)
        streak(W, a, a + w, H - 0.45 - r.uniform(0.8, 2.6), H - 0.45, 0.05)
        a += w + r.uniform(1.4, 3.2)
