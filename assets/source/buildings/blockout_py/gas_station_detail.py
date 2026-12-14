# AL'S GAS & REPAIR, detail pass. Run from gas_station.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (pumps, price pylon, wrecked car, workbench, tires, rubble). Godot world
# coordinates (lib.py). Names used from gas_station.py: T, X1, GZ0, GZ1, PX, ROOF, TOP, CAN*,
# COLS, ISLAND, the openings and WIN_* tables.
COLORS.update(roles({"gs_orange": "orange", "gs_white": "trim_white", "gs_chrome": "chrome", "gs_dark": "trim_charcoal",
                     "roll": "stone_dk", "carpaint": "denim", "tire": "trim_charcoal", "hose": "trim_charcoal",
                     "toolred": "red", "oil": "trim_charcoal", "peg": "cardboard", "gs_yellow": "yellow"}))


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and GZ0 + T < p.z < GZ1 - T and p.y < ROOF


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "RoofCanopy":
        if n.y < -0.9:
            return "city_panel_white"
        # the slopes and the two gable ends alike: one orange roof all the way round
        return "city_panel_orange" if n.y > 0.3 or abs(n.x) > 0.9 else "city_panel_white"
    if base == "Post":
        return "city_panel_orange" if c.y < 1.0 else "city_panel_white"
    if base == "FloorIsland":
        return "city_concrete"
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_panel_orange" if c.y < 1.0 else "city_panel_white"
        if c.x < PX + 0.15:
            return "city_panel_gray" if c.y < 1.0 else "city_plaster"
        return "city_plaster_green" if c.y < 1.0 else "city_plaster_cream"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar"
        return "city_plaster" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner") or o["base"] == "Post"]
cut_levels(_walls, (1.0,))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("gas_station")

box("FloorPlate", T, PX, 0.0, 0.015, GZ0 + T, GZ1 - T, "city_concrete", collide=False)
box("FloorPlate", PX + T, X1 - T, 0.0, 0.015, GZ0 + T, GZ1 - T, "city_lino", collide=False)
# oil stains on the bay floor and the forecourt
r = rnd(6001)
for (x, z, sx, sz) in ((2.0, 10.0, 0.5, 0.7), (5.0, 9.6, 0.6, 0.5), (5.2, 11.4, 0.4, 0.6), (3.3, 2.0, 0.7, 0.5), (6.4, 3.9, 0.5, 0.6)):
    box("OilStain", x - sx, x + sx, 0.016, 0.018, z - sz, z + sz, "city_grime", collide=False)   # over the bay floor plate and the forecourt's asphalt (1 cm)

# ---------------------------------------------------------------- facades
WF_F = WF("x", GZ0, -1)
WF_B = WF("x", GZ1, 1)
WF_W = WF("z", 0.0, -1)
WF_E = WF("z", X1, 1)


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _slots(side):
    return [(c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1]) for (s, f, c) in WIN_SLOTS if s == side]


for (W, a0, a1, holes, wide) in ((WF_F, 0.0, X1, [BAY_A, BAY_B, DOOR_OFFICE] + _slots("F"), 0.14), (WF_B, 0.0, X1, BLOWN_BACK + _slots("S"), 0.6),
                                 (WF_W, GZ0, GZ1, [SLIDE_HOLE] + _slots("W"), 0.3), (WF_E, GZ0, GZ1, _slots("E"), 0.14)):
    g = _grow(holes, wide)
    band(W, a0, a1, 3.45, 3.6, 0.035, "gs_orange", g)
    band(W, a0, a1, 3.66, 3.72, 0.035, "gs_orange", g)
    cornice(W, a0, a1, TOP, T, "gs_white", grow=0.05, ridge=True)

# ---------------------------------------------------------------- windows and doors
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 6200 + i, lit=(i == 1), inside=True)
i = 0
for (W, opens) in ((WF_F, F_OPEN), (WF_B, S_OPEN), (WF_W, W_OPEN), (WF_E, E_OPEN)):
    for (a0, a1, y0, y1) in opens:
        window_open(W, a0, a1, y0, y1, T, 6300 + i)
        i += 1
doorway(WF_F, DOOR_OFFICE[0], DOOR_OFFICE[1], 2.3, T, mk="frame", step=0.5, state="working", paint="paintwood")
doorway(WF("z", PX, -1), DOOR_PART[0], DOOR_PART[1], 2.3, T, mk="city_wood_dark", state="empty")
WF_F.box("DoorLampBase", 7.66, 7.94, 2.52, 2.7, 0.0, 0.06, "steel_dk")
WF_F.box("DoorLampGlass", 7.7, 7.9, 2.54, 2.68, 0.06, 0.12, "sec_light")


def roll_door(W, a0, a1, y_bot, y_top, seed, dents=3):
    """A slatted steel roll door filling a0..a1 from y_bot up to y_top, its guide rails and box."""
    r = rnd(seed)
    y = y_bot
    k = 0
    while y < y_top - 0.01:
        h = min(0.16, y_top - y)
        W.box("RollSlat", a0, a1, y, y + h - 0.012, 0.0, 0.03 + (0.012 if k % 2 else 0.0), "roll")
        y += h
        k += 1
    for a in (a0 - 0.08, a1):
        W.box("RollGuide", a, a + 0.08, 0.0, y_top + 0.3, 0.0, 0.07, "steel_dk")
    W.box("RollBox", a0 - 0.1, a1 + 0.1, y_top, y_top + 0.3, 0.0, 0.09, "steel_dk")
    for _ in range(dents):
        a, yy = r.uniform(a0 + 0.4, a1 - 0.4), r.uniform(y_bot + 0.3, max(y_bot + 0.35, y_top - 0.4))
        W.obox("RollDent", a, yy, 0.05, r.uniform(0.18, 0.32), r.uniform(0.12, 0.2), 0.012, "steel_dk", tilt=r.uniform(-30, 30))


# Bay B: down, dented, a hazard stripe along its foot. Bay A: jammed up, a bent tail hanging.
roll_door(WF_F, BAY_B[0], BAY_B[1], 0.0, 3.2, 6401)
WF_F.box("RollFoot", BAY_B[0], BAY_B[1], 0.0, 0.14, 0.045, 0.055, "gs_yellow")
roll_door(WF_F, BAY_A[0], BAY_A[1], 2.75, 3.2, 6402, dents=0)
doorway(WF_F, BAY_A[0], BAY_A[1], 3.2, T, mk="steel_dk", door=False)
obox("RollTail", (1.5, 2.78, GZ0 + 0.1), (0.5, 0.012, 0.22), "roll", pitch=38, yaw=-8)

# ---------------------------------------------------------------- blown back wall, slide hole, caved roof
ragged_breach(WF_B, ragged_rects(BLOWN_BACK, 6501), 6502, "brick", "city_panel_white")
for _q in BLOWN_BACK:
    glass_record(WF_B, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_B.inner(T), ragged_rects(BLOWN_BACK, 6503), 6504, "brick", "city_plaster")
rubble((3.0, 0.0, GZ1 + 0.9), 1.2, 6511, n=12, h=0.3)
rubble((3.1, 0.0, 14.0), 0.7, 6512, n=7, h=0.2)
rubble((5.5, 0.0, 13.6), 0.9, 6513, n=14, h=0.38)
r = rnd(6521)
for k in range(14):
    side = r.choice(("l", "r", "t", "t"))
    if side == "t":
        a, y = r.uniform(SLIDE_HOLE[0], SLIDE_HOLE[1]), SLIDE_HOLE[3] + r.uniform(0.0, 0.1)
    else:
        a, y = (SLIDE_HOLE[0] - r.uniform(0.0, 0.07)) if side == "l" else (SLIDE_HOLE[1] + r.uniform(0.0, 0.07)), r.uniform(0.2, SLIDE_HOLE[3])
    for W in (WF_W, WF_W.inner(T)):
        W.obox("BrokenBrick", a, y, 0.02, r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
for (a, sd) in ((12.2, 31), (12.9, 32), (13.8, 34)):
    tuft("Weeds", WF_W.P(a, 0.0, 0.5), 0.75, 6530 + sd)
x0, x1, z0, z1 = CAVE
for (ax, e, u0, u1, s) in (("x", z0, x0, x1, -1), ("z", x0, z0, z1, -1), ("z", x1, z0, z1, 1)):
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

# ---------------------------------------------------------------- bay B: the wrecked car
# A sedan nose-in behind the shut door, hood up, one front wheel gone (the hub on a stand), its
# back end under the fallen roof.
CXa, CXb, CZa, CZb = 2.6, 4.3, 8.2, 12.3   # clear of the office door's run
CM = (CXa + CXb) / 2


def car_wheel(x, z, sgn):
    tube("CarTire", (x, 0.34, z), (x + sgn * 0.2, 0.34, z), 0.33, "tire", 14)
    tube("CarHub", (x + sgn * 0.2, 0.34, z), (x + sgn * 0.215, 0.34, z), 0.17, "gs_chrome", 10)


with clutter("Car", col=("box", ("CarBody", "CarCabin")), separate=True):
    rbox("CarBody", CXa, CXb, 0.36, 0.98, CZa, CZb, 0.14, "carpaint")
    rbox("CarCabin", CXa + 0.14, CXb - 0.14, 0.92, 1.5, 9.75, 11.75, 0.18, "carpaint")
    box("CarWindshield", CXa + 0.2, CXb - 0.2, 1.02, 1.42, 9.74, 9.752, "city_glass_dirty", collide=False)
    box("CarRearGlass", CXa + 0.2, CXb - 0.2, 1.02, 1.42, 11.748, 11.76, "city_glass_dirty", collide=False)
    for (x, sgn) in ((CXa + 0.139, -1), (CXb - 0.139, 1)):
        box("CarSideGlass", min(x, x + sgn * 0.012), max(x, x + sgn * 0.012), 1.04, 1.4, 9.95, 10.65, "city_glass_dirty", collide=False)
        box("CarSideGlass", min(x, x + sgn * 0.012), max(x, x + sgn * 0.012), 1.04, 1.4, 10.8, 11.55, "city_glass_dirty", collide=False)
    rbox("CarBumper", CXa - 0.03, CXb + 0.03, 0.38, 0.56, CZa - 0.06, CZa + 0.06, 0.03, "gs_chrome")
    rbox("CarBumper", CXa - 0.03, CXb + 0.03, 0.38, 0.56, CZb - 0.06, CZb + 0.06, 0.03, "gs_chrome")
    for x in (CXa + 0.3, CXb - 0.3):
        tube("CarHeadlamp", (x, 0.72, CZa + 0.002), (x, 0.72, CZa - 0.02), 0.11, "bulb_dead", 10)
    box("CarGrille", CM - 0.4, CM + 0.4, 0.6, 0.84, CZa - 0.012, CZa, "gs_dark", collide=False)
    car_wheel(CXa + 0.02, 11.4, -1)
    car_wheel(CXb - 0.02, 11.4, 1)
    car_wheel(CXb - 0.02, 9.0, 1)
    # the missing wheel: a bare hub on an axle stand
    tube("CarBrake", (CXa + 0.02, 0.34, 9.0), (CXa - 0.06, 0.34, 9.0), 0.15, "rust", 10)
    tube("AxleStand", (CXa + 0.12, 0.016, 9.0), (CXa + 0.12, 0.34, 9.0), 0.04, "toolred", 6)
    tube("AxleStandFoot", (CXa + 0.12, 0.016, 9.0), (CXa + 0.12, 0.05, 9.0), 0.16, "toolred", 3)
# the hood, propped open, and the engine under it
obox("CarHood", (CM, 1.3, 9.3), (0.76, 0.02, 0.5), "carpaint", pitch=-42)
tube("HoodProp", (CXb - 0.2, 0.98, 8.5), (CXb - 0.2, 1.5, 9.1), 0.01, "gs_chrome", 4)
rbox("CarEngine", CM - 0.45, CM + 0.45, 0.9, 1.08, 8.5, 9.4, 0.04, "gs_dark")
tube("CarAirFilter", (CM, 1.08, 8.95), (CM, 1.16, 8.95), 0.16, "gs_chrome", 12)
# the loose wheel leaning on the partition, a creeper board, a drip tray
tube("LooseTire", (PX - 0.08, 0.34, 9.4), (PX - 0.3, 0.3, 9.4), 0.33, "tire", 14)
rbox("Creeper", 3.4, 3.9, 0.06, 0.1, 8.9, 10.0, 0.02, "toolred")
for (x, z) in ((3.47, 9.0), (3.83, 9.0), (3.47, 9.9), (3.83, 9.9)):
    tube("CreeperWheel", (x, 0.016, z), (x, 0.06, z), 0.03, "gs_dark", 6)
tube("DripTray", (5.1, 0.016, 8.9), (5.1, 0.05, 8.9), 0.28, "steel_dk", 12)
# a chain hoist on a beam over the car (high: nothing to bump into)
box("HoistBeam", CXa - 0.3, CXb + 0.3, 3.3, 3.5, 8.9, 9.05, "steel_dk", collide=False)
rbox("HoistBlock", CM - 0.12, CM + 0.12, 3.02, 3.3, 8.88, 9.07, 0.03, "gs_yellow")
tube("HoistChain", (CM, 3.02, 8.97), (CM, 2.3, 8.97), 0.014, "steel", 4)
tube("HoistHook", (CM, 2.3, 8.97), (CM + 0.06, 2.2, 8.97), 0.016, "steel", 4)

# ---------------------------------------------------------------- bay A: the bench, tires, tools
with clutter("Workbench", col=("box", ("BenchTop",)), separate=True):
    rbox("BenchTop", T + 0.01, 0.98, 0.84, 0.92, 7.5, 9.0, 0.02, "city_wood")
    box("BenchShelf", T + 0.03, 0.94, 0.25, 0.29, 7.54, 8.96, "city_wood_dark", collide=False)
    for z in (7.56, 8.94):
        for x in (T + 0.07, 0.92):
            box("BenchLeg", x - 0.035, x + 0.035, 0.015, 0.84, z - 0.035, z + 0.035, "city_wood_dark", collide=False)
rbox("Toolbox", 0.4, 0.85, 0.92, 1.14, 7.65, 8.2, 0.03, "toolred")
tube("ToolboxHandle", (0.62, 1.17, 7.75), (0.62, 1.17, 8.1), 0.012, "gs_chrome", 5)
rbox("Vise", 0.62, 0.9, 0.92, 1.08, 8.55, 8.8, 0.02, "gs_dark")
tube("ViseBar", (0.76, 1.02, 8.5), (0.76, 1.02, 8.86), 0.012, "gs_chrome", 5)
rbox("OilCan", 0.42, 0.56, 0.29, 0.5, 7.7, 7.9, 0.02, "gs_yellow")
rbox("OilCan", 0.45, 0.6, 0.29, 0.52, 8.3, 8.5, 0.02, "toolred")
WWi = WF("z", T, 1)   # the west wall, inside
WWi.box("PegBoard", 10.5, 12.0, 1.3, 2.3, 0.0, 0.025, "peg")
r = rnd(6601)
for k in range(7):
    a = 10.65 + 0.2 * k
    if r.random() < 0.7:
        L = r.uniform(0.25, 0.5)
        WWi.box("HungTool", a - 0.02, a + 0.02, 2.2 - L, 2.2, 0.025, 0.04, "gs_chrome")
        WWi.box("HungToolHead", a - 0.045, a + 0.045, 2.2 - L - 0.06, 2.2 - L, 0.025, 0.045, r.choice(("gs_chrome", "toolred")))
    else:
        WWi.box("ToolOutline", a - 0.03, a + 0.03, 1.75, 2.2, 0.025, 0.027, "gs_dark")
WWi.tube("FanBelt", (11.5, 1.7, 0.03), (11.5, 1.7, 0.05), 0.2, "tire", sides=12)
with clutter("TireStack", col=("box", ("StackTire",)), separate=True):
    for k in range(4):
        tube("StackTire", (0.82 + (0.03 if k % 2 else -0.02), 0.016 + 0.22 * k, 11.75), (0.82 + (0.03 if k % 2 else -0.02), 0.016 + 0.22 * k + 0.21, 11.75), 0.33, "tire", 14)
# an air hose reel on the back wall, east of the blast
WBi = WF("x", GZ1 - T, -1)
WBi.tube("HoseReel", (5.9, 1.6, 0.0), (5.9, 1.6, 0.12), 0.22, "toolred", sides=12)
WBi.tube("HoseReelHub", (5.9, 1.6, 0.12), (5.9, 1.6, 0.14), 0.08, "gs_chrome", sides=8)
for p in range(8):
    px, pz, yaw = r.uniform(1.0, 3.2), r.uniform(7.6, 13.2), r.uniform(0, 180)
    obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the office
WEi = WF("z", X1 - T, -1)
WEi.box("MapRack", 10.2, 11.4, 1.1, 2.1, 0.0, 0.06, "city_wood_dark")
r = rnd(6701)
for row in range(3):
    for col in range(5):
        if r.random() < 0.6:
            a, y = 10.3 + col * 0.21, 1.2 + row * 0.3
            WEi.box("RoadMap", a, a + 0.15, y, y + 0.24, 0.06, 0.075, r.choice(("poster1", "poster2", "paper", "gs_orange")))
WOi = WF("z", PX + T, 1)   # the partition, office side
WOi.box("KeyBoard", 8.0, 9.0, 1.3, 1.9, 0.0, 0.03, "city_oak")
for col in range(5):
    a = 8.12 + 0.19 * col
    WOi.tube("KeyHook", (a, 1.75, 0.03), (a, 1.77, 0.06), 0.006, "steel", sides=4)
    if r.random() < 0.5:
        WOi.box("Key", a - 0.012, a + 0.012, 1.63, 1.75, 0.04, 0.046, "gold")
WOi.box("Calendar", 12.3, 12.8, 1.4, 2.1, 0.0, 0.015, "paper")
WOi.box("CalendarTop", 12.3, 12.8, 1.85, 2.1, 0.015, 0.02, "poster3")
clock(WOi, 9.5, 2.5, r=0.2)
WF_F.inner(T).box("ExitSign", 7.5, 8.1, 2.5, 2.72, 0.0, 0.08, "exit")
for p in range(7):
    px, pz, yaw = r.uniform(7.1, 9.4), r.uniform(7.6, 14.4), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz):
        obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- lights (inside)
tube_light((2.1, ROOF - 0.305, 10.2), 1.2, "z", 6801)
tube_light((2.1, ROOF - 0.305, 12.6), 1.2, "z", 6802, dead=True)
tube_light((5.1, ROOF - 0.305, 10.2), 1.2, "z", 6803)
light_over("tube", [(2.1, ROOF - 0.3, 10.2)], "on", rng=7.0, shadow=True)
light_over("tube", [(5.1, ROOF - 0.3, 10.2)], "flicker", rng=6.0)
tube_light((8.25, ROOF - 0.305, 9.6), 1.2, "z", 6804)
tube_light((8.25, ROOF - 0.305, 12.6), 1.2, "z", 6805, dead=True)
light_over("tube", [(8.25, ROOF - 0.3, 9.6)], "on", rng=6.0)

# ---------------------------------------------------------------- the canopy and the pumps
# Fascia boards along the eaves, a stripe, the soffit's tube fittings (gas_station.tscn lights
# the live ones), a soffit panel hanging by one edge.
for z in (CAN[2], CAN[3]):
    s = -1 if z == CAN[2] else 1
    box("CanopyFascia", CAN[0] - 0.04, CAN[1] + 0.04, CAN_Y[0] - 0.02, CAN_Y[1] + 0.06, min(z, z + s * 0.05), max(z, z + s * 0.05), "gs_white", collide=False)
    box("CanopyStripe", CAN[0], CAN[1], CAN_Y[0] + 0.06, CAN_Y[0] + 0.16, min(z + s * 0.05, z + s * 0.062), max(z + s * 0.05, z + s * 0.062), "gs_orange", collide=False)
# The gable ends carry the same eave as the front and back (fascia board, stripe), white rake
# boards up both slopes to the ridge, and a louvered vent in the gable.
_TAN = math.tan(math.radians(52))
for x in (CAN[0], CAN[1]):
    s = -1 if x == CAN[0] else 1
    xa, xb = min(x, x + s * 0.05), max(x, x + s * 0.05)
    box("CanopyFascia", xa, xb, CAN_Y[0] - 0.02, CAN_Y[1] + 0.06, CAN[2] - 0.05, CAN[3] + 0.05, "gs_white", collide=False)
    box("CanopyStripe", min(x + s * 0.05, x + s * 0.062), max(x + s * 0.05, x + s * 0.062), CAN_Y[0] + 0.06, CAN_Y[0] + 0.16, CAN[2], CAN[3], "gs_orange", collide=False)
    ra, rb = min(x, x + s * 0.07), max(x, x + s * 0.07)
    for sz in (-1, 1):
        z0 = CAN[2] if sz < 0 else CAN[3]
        prof = ((z0, CAN_Y[1] + 0.06), (CAN_ZC, CAN_RIDGE + 0.06), (CAN_ZC, CAN_RIDGE + 0.06 - 0.16 * _TAN), (z0 - sz * 0.16, CAN_Y[1] + 0.06))
        _hull("CanopyRake", [(xx, yy, zz) for xx in (ra, rb) for (zz, yy) in prof], "gs_white", False)
    box("CanopyRidgeCap", min(x, x + s * 0.085), max(x, x + s * 0.085), CAN_RIDGE - 0.2, CAN_RIDGE + 0.1, CAN_ZC - 0.1, CAN_ZC + 0.1, "gs_white", collide=False)
    va, vb = min(x, x + s * 0.04), max(x, x + s * 0.04)
    box("GableVentFrame", va, vb, 4.3, 5.06, CAN_ZC - 0.36, CAN_ZC + 0.36, "gs_white", collide=False)
    box("GableVentDark", min(x + s * 0.04, x + s * 0.046), max(x + s * 0.04, x + s * 0.046), 4.36, 5.0, CAN_ZC - 0.3, CAN_ZC + 0.3, "gs_dark", collide=False)
    for k in range(5):
        obox("GableVentSlat", (x + s * 0.062, 4.43 + k * 0.125, CAN_ZC), (0.02, 0.008, 0.3), "gs_white", roll=s * 32)
for (x, z, live) in ((3.3, 1.7, True), (6.7, 1.7, False), (3.3, 3.9, False), (6.7, 3.9, True)):
    box("CanopyTube", x - 0.65, x + 0.65, CAN_Y[0] - 0.07, CAN_Y[0], z - 0.09, z + 0.09, "fixture", collide=False)
    box("CanopyTubeLit", x - 0.6, x + 0.6, CAN_Y[0] - 0.09, CAN_Y[0] - 0.07, z - 0.06, z + 0.06, "tube" if live else "bulb_dead", collide=False)
obox("SoffitPanel", (8.6, CAN_Y[0] - 0.42, 1.4), (0.45, 0.012, 0.45), "gs_white", roll=62)
for x in COLS:  # column feet and capitals, a crash guard
    rbox("ColumnFoot", x - 0.33, x + 0.33, 0.15, 0.4, CAN_ZC - 0.33, CAN_ZC + 0.33, 0.03, "city_concrete")
    rbox("ColumnHead", x - 0.31, x + 0.31, CAN_Y[0] - 0.2, CAN_Y[0], CAN_ZC - 0.31, CAN_ZC + 0.31, 0.03, "gs_white")
box("IslandEdge", ISLAND[0] - 0.02, ISLAND[1] + 0.02, 0.1, 0.152, ISLAND[2] - 0.02, ISLAND[3] + 0.02, "gs_yellow", collide=False)


def pump(x, seed, smashed=False):
    """A gas pump on the island: a round-shouldered body, the dial face, a hose and nozzle each
    side, a dead globe on top."""
    r = rnd(seed)
    z0, z1 = CAN_ZC - 0.26, CAN_ZC + 0.26
    with clutter("Pump", col=("box", ("PumpBody",)), separate=True):
        rbox("PumpBody", x - 0.34, x + 0.34, 0.15, 1.7, z0, z1, 0.08, "gs_orange")
        rbox("PumpBase", x - 0.37, x + 0.37, 0.15, 0.32, z0 - 0.03, z1 + 0.03, 0.03, "gs_dark")
        for (z, s) in ((z0, -1), (z1, 1)):
            box("PumpFace", x - 0.26, x + 0.26, 1.0, 1.56, min(z - s * 0.03, z + s * 0.012), max(z - s * 0.03, z + s * 0.012), "gs_white", collide=False)
            for k in range(3):
                box("PumpDigits", x - 0.2, x + 0.2, 1.42 - 0.16 * k, 1.52 - 0.16 * k, min(z - s * 0.02, z + s * 0.021), max(z - s * 0.02, z + s * 0.021), "gs_dark", collide=False)
            box("PumpPanel", x - 0.26, x + 0.26, 0.4, 0.9, min(z - s * 0.03, z + s * 0.012), max(z - s * 0.03, z + s * 0.012), "gs_white", collide=False)
            if not (smashed and s > 0):
                tube("PumpHose", (x + 0.34, 1.3, z - s * 0.1), (x + 0.42, 0.5, z - s * 0.06), 0.022, "hose", 6)
                tube("PumpHose", (x + 0.42, 0.5, z - s * 0.06), (x + 0.38, 1.05, z - s * 0.02), 0.022, "hose", 6)
                tube("PumpNozzle", (x + 0.38, 1.05, z - s * 0.02), (x + 0.38, 1.22, z - s * 0.02), 0.03, "gs_chrome", 6)
        tube("PumpNeck", (x, 1.7, CAN_ZC), (x, 1.78, CAN_ZC), 0.07, "gs_chrome", 8)
        ball("PumpGlobe", (x, 1.93, CAN_ZC), 0.17, "bulb_dead", 5, 12)


pump(4.0, 6901)
pump(6.0, 6902, smashed=True)
# pump 2's torn-off hose lies across the forecourt
for (a, b) in (((6.34, 1.3, CAN_ZC + 0.16), (6.6, 0.4, CAN_ZC + 0.5)), ((6.6, 0.4, CAN_ZC + 0.5), (6.9, 0.03, 4.3)), ((6.9, 0.03, 4.3), (7.8, 0.03, 4.9)), ((7.8, 0.03, 4.9), (8.5, 0.03, 4.6))):
    tube("PumpHoseLoose", a, b, 0.022, "hose", 6)
# a squeegee bucket and a trash can by the west column (low)
tube("Bucket", (2.25, 0.15, CAN_ZC + 0.36), (2.25, 0.42, CAN_ZC + 0.36), 0.12, "gs_white", 10)

# The price pylon by the street: two posts, the brand box on top under a pent cap, a price board
# with three rows of lit digits (segments and whole digits dead).
PYX, PYZ = (8.55, 9.75), 0.35
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}


def seg_digit(x, y, ch, dead, w=0.18, h=0.3, t=0.035):
    """A seven-segment digit facing -z at the pylon's front, its top-left at (x, y); x runs
    towards -x for the reader (who looks along +z)."""
    zf = PYZ - 0.13
    on = SEG[ch]
    g = 0.006  # the segments never touch each other
    segs = {"a": (t + g, w - t - g, h - t, h), "g": (t + g, w - t - g, h / 2 - t / 2, h / 2 + t / 2), "d": (t + g, w - t - g, 0, t),
            "f": (0, t, h / 2 + g, h), "b": (w - t, w, h / 2 + g, h), "e": (0, t, 0, h / 2 - g), "c": (w - t, w, 0, h / 2 - g)}
    for k, (u0, u1, v0, v1) in segs.items():
        lit = k in on and k not in dead
        box("PriceSeg" if lit else "PriceSegDead", x - u1, x - u0, y - h + v0, y - h + v1,
            zf - (0.014 if lit else 0.008), zf + 0.03, "lit" if lit else "steel_dk", collide=False)


with clutter("Pylon", col=("hull", ("PylonPost", "PylonCap")), separate=True):
    for x in PYX:
        tube("PylonPost", (x, 0.0, PYZ), (x, 5.9, PYZ), 0.09, "gs_white", 8)
        rbox("PylonFoot", x - 0.2, x + 0.2, 0.0, 0.25, PYZ - 0.2, PYZ + 0.2, 0.03, "city_concrete")
    hull("PylonCap", [(x, 5.9, z) for x in (PYX[0] - 0.12, PYX[1] + 0.12) for z in (PYZ - 0.14, PYZ + 0.14)]
         + [(x, 6.14, PYZ) for x in (PYX[0] - 0.12, PYX[1] + 0.12)], "gs_orange", collide=False)
rbox("PylonBrand", PYX[0] - 0.1, PYX[1] + 0.1, 4.5, 5.96, PYZ - 0.12, PYZ + 0.12, 0.04, "gs_white")
for s in (-1, 1):
    zf = PYZ + s * 0.12
    tube("PylonRoundel", (9.15, 5.2, zf - s * 0.03), (9.15, 5.2, zf + s * 0.012), 0.5, "gs_orange", 20)
    tube("PylonRoundelCore", (9.15, 5.2, zf - s * 0.02), (9.15, 5.2, zf + s * 0.021), 0.3, "gs_white", 16)
    box("PylonRoundelBar", 8.72, 9.58, 5.12, 5.28, min(zf - s * 0.01, zf + s * 0.03), max(zf - s * 0.01, zf + s * 0.03), "gs_dark", collide=False)
rbox("PylonPrices", PYX[0] - 0.06, PYX[1] + 0.06, 2.9, 4.4, PYZ - 0.13, PYZ + 0.13, 0.03, "gs_dark")
ROWS = (("349", {(0, "g"), (2, "a")}, 4.3), ("3 9", set(), 3.85), ("412", {(1, "b"), (1, "c")}, 3.4))
for (txt, dead, y) in ROWS:
    for i, ch in enumerate(txt):
        if ch == " ":
            continue
        seg_digit(9.62 - i * 0.3, y, ch, {k for (j, k) in dead if j == i})
    box("PriceLabel", 8.68, 8.92, y - 0.26, y - 0.06, PYZ - 0.141, PYZ - 0.1, "gs_white", collide=False)

# ---------------------------------------------------------------- pipes, weeds, grime, the roof
downpipe(WF_B, 0.5, TOP - 0.55)
downpipe(WF_B, 9.5, TOP - 0.55)
ac_unit(WF_E, 11.0, 2.9, 6951)
vine(WF_B, 6.6, 0.1, 3.2, 6952, spread=0.6)
for (W, a0, a1, s) in ((WF_B, 4.8, X1, 6961), (WF_E, GZ0, GZ1, 6962), (WF_W, GZ0, 12.0, 6963), (WF_F, 6.5, 7.1, 6964), (WF_F, 8.5, X1, 6965)):
    weeds_along(W, a0, a1, s)
r = rnd(6971)
for (W, a0, a1) in ((WF_B, 0.0, X1), (WF_E, GZ0, GZ1), (WF_W, GZ0, GZ1)):
    a = a0 + 0.4
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.8)
        streak(W, a, a + w, TOP - 0.55 - r.uniform(0.6, 1.2), TOP - 0.86, 0.06)
        a += w + r.uniform(0.8, 2.0)
for (x, z) in ((2.0, 9.0), (8.4, 13.4)):
    tube("Vent", (x, ROOF, z), (x, ROOF + 0.3, z), 0.08, "steel", 8)
    obox("VentCap", (x, ROOF + 0.34, z), (0.16, 0.04, 0.16), "steel", yaw=22)
for (x, z) in ((0.8, 7.8), (9.2, 14.2)):
    box("Drain", x - 0.15, x + 0.15, ROOF, ROOF + 0.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
for k in range(3):  # old tires thrown on the roof (low)
    tube("RoofTire", (7.6 + 0.5 * k, ROOF + 0.004 + 0.002 * k, 8.4 + 0.3 * k), (7.6 + 0.5 * k, ROOF + 0.21, 8.4 + 0.3 * k), 0.33, "tire", 14)
