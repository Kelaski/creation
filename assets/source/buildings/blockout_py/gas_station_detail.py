# AL'S GAS & REPAIR, detail pass. Run from gas_station.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (pumps, price pylon, wrecked car, workbench, tires, rubble). Godot world
# coordinates (lib.py). Names used from gas_station.py: T, X1, GZ0, GZ1, PX, ROOF, TOP, CAN*,
# COLS, ISLAND, the openings and WIN_* tables.
COLORS.update(roles({"gs_orange": "orange", "gs_white": "trim_white", "gs_chrome": "chrome", "gs_dark": "trim_charcoal",
                     "roll": "stone_dk", "carpaint": "denim", "tire": "trim_charcoal", "hose": "trim_charcoal",
                     "toolred": "red", "oil": "trim_charcoal", "peg": "cardboard", "gs_yellow": "yellow"}))


exec(open(ROOT + "assets/source/buildings/hand_py/bldkit.py", encoding="utf-8").read())
exec(open(ROOT + "assets/source/buildings/hand_py/gas_station.py", encoding="utf-8").read())


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and GZ0 + T < p.z < GZ1 - T and p.y < ROOF


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "RoofCanopy":   # boards under the shingles, the soffit and the gables (hand_py)
        return "city_wood_dark"
    if base == "Post":
        return None   # inside its enamel sleeve
    if base.startswith("WallCanopy") or (c.y > 3.6 and CAN[2] - 0.01 < c.z < CAN[2] + 0.21 and 1.49 < c.x < 8.51 and base != "RoofCanopy"):
        return "city_concrete" if n.y > 0.1 else "city_panel_white"
    if base == "FloorIsland":
        return "city_concrete"
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_brick"   # shows where an enamel panel is gone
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


for (W, a0, a1, holes, wide) in ((WF_F, 0.0, X1, [BAY_A, BAY_B, DOOR_OFFICE] + _slots("F"), 0.145), (WF_B, 0.0, X1, BLOWN_BACK + _slots("S"), 0.6),
                                 (WF_W, GZ0, GZ1, [SLIDE_HOLE] + _slots("W"), 0.3), (WF_E, GZ0, GZ1, _slots("E"), 0.145)):
    g = _grow(holes, wide)
    if W is WF_F:
        g.append((8.93, 9.27, 2.4, 2.75))     # the keystone over the office window
    gs_wall(W, a0, a1, g)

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
gs_bays()
doorway(WF_F, BAY_A[0], BAY_A[1], 3.2, T, mk="steel_dk", door=False)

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

gs_rooms(WF_F.inner(T), WF_B.inner(T), WF_W.inner(T), WF_E.inner(T),
         (_grow([BAY_A, BAY_B, DOOR_OFFICE] + _slots("F"), 0.133), _grow(BLOWN_BACK, 0.6) + _grow(_slots("S"), 0.133),
          _grow([SLIDE_HOLE] + _slots("W"), 0.133), _grow(_slots("E"), 0.133), _grow([DOOR_PART], 0.133)))
gs_garage()
r = rnd(6611)
for p in range(8):
    px, pz, yaw = r.uniform(1.0, 3.2), r.uniform(7.6, 13.2), r.uniform(0, 180)
    obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the office
WEi = WF("z", X1 - T - LINE, -1)
WEi.box("MapRack", 10.2, 11.4, 1.1, 2.1, 0.0, 0.06, "city_wood_dark")
r = rnd(6701)
for row in range(3):
    for col in range(5):
        if r.random() < 0.6:
            a, y = 10.3 + col * 0.21, 1.2 + row * 0.3
            WEi.box("RoadMap", a, a + 0.15, y, y + 0.24, 0.06, 0.075, r.choice(("poster1", "poster2", "paper", "gs_orange")))
WOi = WF("z", PX + T + LINE, 1)   # the partition, office side
WOi.box("KeyBoard", 8.0, 9.0, 1.3, 1.9, 0.0, 0.03, "city_oak")
for col in range(5):
    a = 8.12 + 0.19 * col
    WOi.tube("KeyHook", (a, 1.75, 0.03), (a, 1.77, 0.06), 0.006, "steel", sides=4)
    if r.random() < 0.5:
        WOi.box("Key", a - 0.012, a + 0.012, 1.63, 1.75, 0.04, 0.046, "gold")
WOi.box("Calendar", 12.3, 12.8, 1.4, 2.1, 0.0, 0.015, "paper")
WOi.box("CalendarTop", 12.292, 12.808, 1.85, 2.108, 0.0, 0.0225, "poster3")
gs_clock(WOi, 9.5, 2.5)
WF_F.inner(T + LINE).box("ExitSign", 7.5, 8.1, 2.5, 2.72, 0.0, 0.08, "exit")
for p in range(7):
    px, pz, yaw = r.uniform(7.1, 9.4), r.uniform(7.6, 14.4), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz):
        obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- lights (inside)
tube_light((2.1, ROOF - 0.305, 10.2), 1.2, "z", 6801)
tube_light((2.1, ROOF - 0.305, 12.615), 1.2, "z", 6802, dead=True)
tube_light((5.1, ROOF - 0.305, 10.2), 1.2, "z", 6803)
light_over("tube", [(2.1, ROOF - 0.3, 10.2)], "on", rng=7.0, shadow=True)
light_over("tube", [(5.1, ROOF - 0.3, 10.2)], "flicker", rng=6.0)
tube_light((8.25, ROOF - 0.305, 9.63), 1.2, "z", 6804)
tube_light((8.25, ROOF - 0.305, 12.63), 1.2, "z", 6805, dead=True)
light_over("tube", [(8.25, ROOF - 0.3, 9.63)], "on", rng=6.0)

gs_canopy()
gs_pumps()
gs_pylon()

# ---------------------------------------------------------------- pipes, weeds, grime, the roof
gs_back()
ac_unit(WF_E, 11.0, 2.9, 6951)
vine(WF_B, 6.6, 0.1, 3.2, 6952, spread=0.6)
for (W, a0, a1, s) in ((WF_B, 4.8, X1, 6961), (WF_E, GZ0, GZ1, 6962), (WF_W, GZ0, 12.0, 6963), (WF_F, 6.5, 7.1, 6964), (WF_F, 8.5, X1, 6965)):
    weeds_along(W, a0, a1, s)
gs_roof()
