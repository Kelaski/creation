# ENGINE CO. 9, detail pass. Run from fire_station.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (the wrecked engine, rubble). Godot world coordinates (lib.py). Names used from
# fire_station.py: T, X1, Z1, TOP, TW, TOWER_TOP, LA, LB, S0, S1, the openings and WIN_* tables.
COLORS.update(roles({"engine_red": "red", "engine_dk": "red_dk", "brassy": "brass", "hose": "wall_cream", "helmet": "yellow",
                     "coat": "wood_dk", "stripe": "yellow", "tire": "rubber"}))


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < 12.0


def _inside_wall(y):
    rel = y - 4.0 * math.floor(y / 4.0)
    return "plaster_green" if rel < 1.0 else "plaster_cream"


def _rule(shell, base, c, n):
    if shell == "ramp":
        return None  # the visible steps replace the smooth ramp
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "WallRail":
        return "city_concrete" if c.y > 11.9 else "city_wood_dark"
    if base == "TowerCap":
        return "city_roof_tar"
    if base == "Tower":
        return "city_brick"
    if shell == "wall":
        if n.y > 0.9:
            return "city_concrete"
        return "city_" + _inside_wall(c.y) if _indoors(c + n * 0.05) else "city_brick"
    if shell == "inner":
        return "city_plaster" if n.y > 0.9 else "city_" + _inside_wall(c.y)
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            if shell == "roof":
                return "city_roof_tar"
            return "city_lino" if c.x < 3.65 else "city_wood"
        return "city_plaster" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner")]
cut_levels(_walls, (1.0, 4.0, 5.0, 8.0, 9.0, 12.0))
cut_shells([o for o in shells() if o["shell"] == "floor"], (3.65, 0, 0), (1, 0, 0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("fire_station")

# Ground-floor finishes (1.5 cm plates): lino in the stair hall, oil-stained concrete in the
# bays, lino in the gear room.
box("FloorPlate", T, 3.5, 0.0, 0.015, T, Z1 - T, "city_lino", collide=False)
box("FloorPlate", 3.8, X1 - T, 0.0, 0.015, T, 6.0, "city_concrete", collide=False)
box("FloorPlate", 3.8, X1 - T, 0.0, 0.015, 6.3, Z1 - T, "city_lino", collide=False)

# ---------------------------------------------------------------- stairs
stairs("z", LA[0], LA[1], S0, S1, 0.0, 4.0)
stairs("z", LB[0], LB[1], S1, S0, 4.0, 8.0)
stairs("z", LA[0], LA[1], S0, S1, 8.0, 12.0)
for y in (5.0, 9.0):
    box("Handrail", 1.81, 1.99, y, y + 0.05, S0 - 0.02, S1 + 0.02, "city_wood_dark", collide=False)
    for z in (S0 + 0.1, S1 - 0.1):
        box("Newel", 1.8, 2.0, y - 1.01, y + 0.12, z - 0.1, z + 0.1, "city_wood_dark", collide=False)
box("RailCoping", 1.82, 1.98, 13.0, 13.04, TW - 0.02, S1 + 0.03, "city_concrete", collide=False)
box("HatchCurb", LA[0], 1.81, 12.0, 12.14, S1, S1 + 0.14, "city_concrete", collide=False)

# ---------------------------------------------------------------- facades
WS = WF("x", 0.0, -1)   # street front
WN = WF("x", Z1, 1)     # back alley
WW = WF("z", 0.0, -1)   # west side
WE = WF("z", X1, 1)     # east alley


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def facade(W, a0, a1, top, holes, grow, mk="city_stone", ridge=True, parapet=True):
    band(W, a0 - grow, a1 + grow, 0.0, 0.6, 0.05, mk, _grow(holes))
    for y in (4.0, 8.0):
        band(W, a0 - grow, a1 + grow, y - 0.15, y + 0.05, 0.05, mk, _grow(holes))
    if parapet:
        cornice(W, a0, a1, top, T, mk, grow=grow, ridge=ridge)


BAY_FRAME = [(BAY_E[0], BAY_E[1], 0.0, BAY_E[3])]
facade(WS, TW, X1, TOP, [BAY_W[0], BAY_W[1]] + BAY_FRAME, 0.05)
facade(WS, 0.0, TW, 12.0, [DOOR_S], 0.05, parapet=False)
facade(WN, 0.0, X1, TOP, BACK_HOLE + CORNER_N, 0.05, parapet=False)
cornice(WN, 0.0, CORNER_N[1][0] - 0.2, TOP, T, "city_stone", ridge=True)  # stops short of the torn corner
facade(WW, TW, Z1, TOP, [], 0.0)
facade(WW, 0.0, TW, 12.0, [], 0.0, parapet=False)
facade(WE, 0.0, Z1, TOP, [SLIDE_HOLE] + CORNER_E, 0.0, parapet=False)
cornice(WE, 0.0, CORNER_E[1][0] - 0.2, TOP, T, "city_stone", ridge=True)
# Brick piers on the front: the corners and between the bays, plinth to cornice.
for (a0, a1) in ((TW - 0.05, TW + 0.3), (8.35, 8.85), (X1 - 0.38, X1 + 0.06)):
    WS.box("Pilaster", a0, a1, 3.9 if a0 > 8.0 and a0 < 9.0 else 0.6, TOP - 0.55, 0.0, 0.065, "city_brick")
# The east engine door: a stone surround, a shut sectional door (four rows of red panels, one
# row of small panes), dented in, a kick plate, its handle.
WS.box("BaySurround", BAY_E[0] - 0.3, BAY_E[0], 0.0, 3.7, 0.0, 0.1, "city_stone")
WS.box("BaySurround", BAY_E[1], BAY_E[1] + 0.3, 0.0, 3.7, 0.0, 0.1, "city_stone")
WS.box("BaySurround", BAY_E[0] - 0.4, BAY_E[1] + 0.4, 3.4, 3.8, 0.0, 0.13, "city_stone")
WS.box("BayKeystone", 10.5, 10.9, 3.35, 3.9, 0.0, 0.17, "city_stone")
r = rnd(9001)
for row in range(4):
    y0 = 0.08 + row * 0.83
    for col in range(4):
        a0 = BAY_E[0] + 0.04 + col * 0.84
        d = 0.012 + (0.02 if (row, col) in ((1, 1), (1, 2), (2, 1)) else 0.0) + 0.004 * ((row + col) % 2)
        WS.box("BayPanel", a0, a0 + 0.8, y0, y0 + 0.79, 0.0, 0.05 - d, "engine_red" if row != 2 else "engine_dk")
        if row == 2:
            WS.box("BayPane", a0 + 0.12, a0 + 0.68, y0 + 0.14, y0 + 0.65, 0.05 - d, 0.058 - d, "city_glass_dirty")
WS.box("BayKick", BAY_E[0] + 0.04, BAY_E[1] - 0.04, 0.0, 0.08, 0.0, 0.06, "steel_dk")
WS.box("BayHandle", 10.55, 10.85, 0.45, 0.5, 0.05, 0.09, "steel")
WS.decal("Dent", 9.9, 11.3, 0.9, 2.3, "city_grime", d=0.062)
# The blown west bay: torn brick round the hole on both faces, what is left of the door (a
# twisted panel still on its track, one flat in the street), a bent track, rubble both sides.
ragged_breach(WS, ragged_rects(BAY_W, 9011, top_rows=(1, 3)), 9112, "brick", "city_brick")
for _q in BAY_W:
    glass_record(WS, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WS.inner(T), ragged_rects(BAY_W, 9013, top_rows=(1, 3)), 9014, "brick", "city_plaster_cream")
WS.obox("DoorWreck", 5.2, 3.05, -0.25, 0.75, 0.38, 0.025, "engine_red", tilt=-14, lean=-35)
WS.tube("DoorTrack", (4.5, 3.7, -0.2), (6.3, 3.55, -0.5), 0.02, "steel_dk", sides=5)
WS.tube("DoorTrack", (6.3, 3.55, -0.5), (7.2, 2.9, -1.1), 0.02, "steel_dk", sides=5)
obox("DoorPanel", (6.6, 0.075, -1.9), (0.8, 0.02, 0.4), "engine_red", yaw=24)
obox("DoorPanel", (7.9, 0.075, -1.2), (0.8, 0.02, 0.4), "engine_dk", yaw=-48)
rubble((5.0, 0.0, -0.9), 1.1, 9015, n=10, h=0.28)
rubble((7.6, 0.0, 1.1), 0.9, 9016, n=8, h=0.25)
for (a, y, w, h) in ((3.95, 2.2, 0.8, 1.6), (8.6, 2.6, 0.7, 1.4), (6.3, 4.6, 1.8, 0.8)):
    WS.decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks")
# The watch-room door: stone steps, a working red door (it swings both ways, nothing in its
# arc), a transom, a red fire-house lantern on a bracket either side.
doorway(WS, DOOR_S[0], DOOR_S[1], 2.4, T, mk="frame", step=0.8, state="working", paint="paintwood_red")
WS.box("Transom", DOOR_S[0] - 0.1, DOOR_S[1] + 0.1, 2.55, 3.0, 0.0, 0.05, "city_stone")
WS.box("TransomPane", DOOR_S[0] + 0.05, DOOR_S[1] - 0.05, 2.62, 2.93, 0.05, 0.058, "city_glass_dirty")
for a in (0.35, 2.25):
    WS.box("LanternArm", a - 0.03, a + 0.03, 2.2, 2.26, 0.0, 0.3, "steel_dk")
    WS.tube("LanternCap", (a, 2.2, 0.3), (a, 2.14, 0.3), 0.1, "steel_dk", sides=8)
    WS.tube("LanternGlass", (a, 2.14, 0.3), (a, 1.9, 0.3), 0.085, "sec_light" if a < 1.0 else "bulb_dead", sides=8)
    WS.tube("LanternFoot", (a, 1.9, 0.3), (a, 1.86, 0.3), 0.06, "steel_dk", sides=8)
# A flagpole on the pier by the tower (the sign carrier, signs_small.py firehouse, hangs over the bays).
WS.tube("Flagpole", (3.93, 5.25, 0.12), (3.93, 6.6, 1.4), 0.03, "steel", sides=6)
WS.box("FlagBracket", 3.85, 4.01, 5.1, 5.35, 0.065, 0.17, "steel_dk")
WS.obox("Flag", 3.93, 5.75, 1.25, 0.012, 0.42, 0.3, "flag", tilt=0, lean=-8)

# ---------------------------------------------------------------- the hose tower
# Brick shaft over the roof: a stone belt at its foot, louvred openings on all four faces
# (dressed, not open: nothing to stand in), a clock on the street face, a bracketed cornice
# under the steep cap, a lightning rod.
TOWER_FACES = (WF("x", 0.0, -1), WF("x", TW, 1), WF("z", 0.0, -1), WF("z", TW, 1))
for W in TOWER_FACES:
    W.box("TowerBelt", -0.04, TW + 0.04, 12.0, 12.25, 0.0, 0.06, "city_stone")
    W.box("TowerCornice", -0.05, TW + 0.05, TOWER_TOP - 0.45, TOWER_TOP - 0.25, 0.0, 0.08, "city_stone")
    W.box("TowerCornice", -0.1, TW + 0.1, TOWER_TOP - 0.25, TOWER_TOP - 0.02, 0.0, 0.14, "city_stone")
    for a in (0.5, 1.4, 2.4, 3.3):
        W.box("TowerBracket", a - 0.08, a + 0.08, TOWER_TOP - 0.7, TOWER_TOP - 0.45, 0.0, 0.1, "city_stone")
    W.box("LouverFrame", 1.0, 2.8, 13.3, 15.1, 0.0, 0.05, "city_stone")
    W.box("LouverDark", 1.1, 2.7, 13.4, 15.0, 0.05, 0.056, "dark")
    for k in range(7):
        W.obox("Louver", 1.9, 13.52 + 0.22 * k, 0.085, 0.8, 0.012, 0.07, "frame_green", lean=-32)
clock(TOWER_FACES[0], 1.9, 12.75, r=0.34, d=0.0)
tube("TowerRod", (TW / 2, TOWER_TOP + 3.15, TW / 2), (TW / 2, TOWER_TOP + 4.1, TW / 2), 0.02, "steel", 5)
ball("TowerRodBall", (TW / 2, TOWER_TOP + 3.3, TW / 2), 0.08, "brassy")
# Cap eaves: a thin drip board round the cap's foot.
box("TowerEave", -0.2, TW + 0.2, TOWER_TOP - 0.02, TOWER_TOP + 0.04, -0.2, TW + 0.2, "city_wood_dark", collide=False)

# ---------------------------------------------------------------- windows
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    W = WF(ax, face, out)
    by_crest = ax == "x" and face == 0.0 and abs((a0 + a1) / 2 - 7.05) < 0.1 and y0 < 6.0  # beside the sign's shield
    window_boarded(W, a0, a1, y0, y1, T, 9100 + i, lit=(i == 3), inside=True, max_half=0.92 if by_crest else None)
for i, (W, (a0, a1, y0, y1)) in enumerate([(WS, o) for o in S_OPEN] + [(WN, o) for o in N_OPEN] + [(WW, o) for o in W_OPEN] + [(WE, o) for o in E_OPEN]):
    window_open(W, a0, a1, y0, y1, T, 9200 + i)

# ---------------------------------------------------------------- inner doors
WG = WF("x", 6.0, -1)  # the gear room wall, bay side
doorway(WG, GEAR_DOOR[0], GEAR_DOOR[1], 2.3, T, mk="city_wood_dark", state="working", paint="paintwood_red")
for f in range(3):
    doorway(WF("z", 3.8, 1), 0.55, 1.75, 2.3, T, mk="city_wood_dark", y=4.0 * f, state="empty")
doorway(WF("z", 8.8, 1), 4.4, 5.6, 2.3, T, mk="city_wood_dark", y=4.0, state="working")
doorway(WF("z", 8.8, 1), 6.0, 7.2, 2.3, T, mk="city_wood_dark", y=8.0, state="broken")
deco_door(None, 1.2, 2.3 - DOOR_HEAD_GAP, "doorpaint", yaw=70, pitch=90, damage=4, centre=(10.2, 8.105, 6.9))

# ---------------------------------------------------------------- the back hole, the slide hole
ragged_breach(WN, ragged_rects(BACK_HOLE, 9021), 9022, "brick", "city_brick")
for _q in BACK_HOLE:
    glass_record(WN, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WN.inner(T), ragged_rects(BACK_HOLE, 9023), 9024, "brick", "city_plaster_cream")
rubble((10.8, 0.0, Z1 + 0.9), 1.2, 9025, n=12, h=0.28)
rubble((9.6, 0.0, 8.9), 0.8, 9026, n=7, h=0.22)
r = rnd(9027)
for k in range(5):
    a = r.uniform(9.9, 11.7)
    WN.tube("Rebar", (a, 3.5, -0.15), (a + r.uniform(-0.1, 0.1), 3.5 - r.uniform(0.2, 0.45), -0.15 + r.uniform(-0.12, 0.12)), 0.012, "rust", sides=4)
# The slide hole (east wall, low): broken brick round it, weeds growing up in front so it hides
# from the alley, a few loose bricks.
r = rnd(9031)
for k in range(14):
    side = r.choice(("l", "r", "t", "t"))
    if side == "t":
        a, y = r.uniform(SLIDE_HOLE[0], SLIDE_HOLE[1]), SLIDE_HOLE[3] + r.uniform(0.0, 0.1)
    else:
        a, y = (SLIDE_HOLE[0] - r.uniform(0.0, 0.07)) if side == "l" else (SLIDE_HOLE[1] + r.uniform(0.0, 0.07)), r.uniform(0.2, SLIDE_HOLE[3])
    for W in (WE, WE.inner(T)):
        W.obox("BrokenBrick", a, y, 0.02, r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
for (a, sd) in ((2.7, 31), (3.3, 32), (3.9, 33), (4.5, 34)):
    tuft("Weeds", WE.P(a, 0.0, 0.5), 0.75, 9040 + sd)
WE.decal("Cracks", 2.6, 4.6, 1.2, 2.4, "city_cracks")

# ---------------------------------------------------------------- the destroyed back corner
# Floor 3's corner stands open to the sky: stepped broken brick down both walls, rebar out of
# the torn roof edge, rubble on the floor inside and in the alley below.
r = rnd(9051)
for (W, steps) in ((WN, CORNER_N), (WE, CORNER_E)):
    for (a0, a1, y0, _y1) in steps:
        for k in range(int((a1 - a0) / 0.22)):
            a = a0 + 0.1 + k * 0.22
            for V in (W, W.inner(T)):
                V.obox("BrokenBrick", a, y0 + r.uniform(-0.03, 0.05), 0.02, 0.1, r.uniform(0.03, 0.05), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-14, 14))
        e = a0 if W is WN else a0
        for y in (y0 + 0.4, y0 + 1.1, y0 + 1.9):
            if y < TOP - 0.2:
                for V in (W, W.inner(T)):
                    V.obox("BrokenBrick", e + r.uniform(-0.03, 0.05), y, 0.02, r.uniform(0.04, 0.06), 0.1, 0.02, "brick_dk", tilt=r.uniform(-10, 10))
for k in range(7):
    x = r.uniform(CORNER[0] + 0.2, CORNER[1] - 0.2)
    tube("Rebar", (x, 11.85, CORNER[2]), (x + r.uniform(-0.15, 0.15), 11.85 - r.uniform(0.2, 0.55), CORNER[2] + r.uniform(0.15, 0.45)), 0.012, "rust", 4)
    z = r.uniform(CORNER[2] + 0.2, CORNER[3] - 0.2)
    tube("Rebar", (CORNER[0], 11.85, z), (CORNER[0] + r.uniform(0.15, 0.45), 11.85 - r.uniform(0.2, 0.55), z + r.uniform(-0.15, 0.15)), 0.012, "rust", 4)
obox("HangingSlab", (11.6, 11.85, CORNER[2] + 0.35), (0.7, 0.12, 0.35), "city_concrete", pitch=48, pivot=(11.6, 11.85, CORNER[2]))
rubble((11.8, 8.0, 8.5), 1.1, 9052, n=12, h=0.3)
rubble((X1 + 0.9, 0.0, Z1 + 0.5), 1.2, 9053, n=12, h=0.3)

# ---------------------------------------------------------------- the caved floor (3 -> 2)
HX0, HX1, HZ0, HZ1 = CAVE
r = rnd(9061)
for (ax, e, u0, u1, s) in (("x", HZ0, HX0, HX1, -1), ("x", HZ1, HX0, HX1, 1), ("z", HX0, HZ0, HZ1, -1), ("z", HX1, HZ0, HZ1, 1)):
    u = u0 + 0.1
    while u < u1 - 0.1:
        L = r.uniform(0.25, 0.6)
        jut = r.uniform(0.04, 0.2)
        mid = u + L / 2
        c = (mid, 7.86, e - s * jut / 2) if ax == "x" else (e - s * jut / 2, 7.86, mid)
        h = (L / 2, 0.12, jut / 2 + 0.06) if ax == "x" else (jut / 2 + 0.06, 0.12, L / 2)
        tip = r.uniform(8, 26) * (1 if s < 0 else -1)
        # a broken piece of the slab itself: its concrete with the slab's own finish still on top
        pit, rol = (tip if ax == "x" else 0), (-tip if ax == "z" else 0)
        obox("SlabEdge", (c[0], c[1] - 0.025, c[2]), (h[0], 0.095, h[2]), "city_concrete", pitch=pit, roll=rol, pivot=c)
        obox("SlabEdgeTop", (c[0], c[1] + 0.095, c[2]), (h[0] + 0.004, 0.025, h[2] + 0.004), "city_wood", pitch=pit, roll=rol, pivot=c)
        if r.random() < 0.6:
            p = (mid, 7.8, e) if ax == "x" else (e, 7.8, mid)
            q = (p[0] + (0 if ax == "x" else -s * r.uniform(0.2, 0.45)), 7.8 - r.uniform(0.2, 0.6), p[2] + (-s * r.uniform(0.2, 0.45) if ax == "x" else 0))
            tube("Rebar", p, q, 0.012, "rust", 4)
        u += L
rubble((10.8, 4.0, 3.3), 1.2, 9062, n=14, h=0.32)

# ---------------------------------------------------------------- the fire pole
PX, PZ = (POLE[0] + POLE[1]) / 2, (POLE[2] + POLE[3]) / 2
# The pole runs from a bolted foot on a landing mat up through the middle of the hole to a
# flange on the bunk room's ceiling.
tube("PoleMat", (PX, 0.015, PZ), (PX, 0.04, PZ), 0.5, "tire", 16)
tube("PoleFoot", (PX, 0.04, PZ), (PX, 0.085, PZ), 0.14, "steel_dk", 12)
tube("FirePole", (PX, 0.085, PZ), (PX, 7.62, PZ), 0.04, "brassy", 12)
tube("PoleHead", (PX, 7.62, PZ), (PX, 7.7, PZ), 0.14, "steel_dk", 12)
for k in range(4):
    a = math.radians(45 + 90 * k)
    ball("PoleBolt", (PX + 0.1 * math.cos(a), 0.09, PZ + 0.1 * math.sin(a)), 0.018, "steel", 3, 6)
    ball("PoleBolt", (PX + 0.1 * math.cos(a), 7.615, PZ + 0.1 * math.sin(a)), 0.018, "steel", 3, 6)
# The hole is square, so its trim is square: a brass-capped curb on the bunk room's floor and a
# steel angle round it under the gear room's ceiling, both hugging the hole's four edges.
H0, H1, H2, H3 = POLE
for (y0, y1, w, mk, nm) in ((4.0, 4.07, 0.1, "wood_dk", "PoleCurb"), (4.07, 4.09, 0.1, "brassy", "PoleCurbCap"), (3.66, 3.7, 0.07, "steel_dk", "PoleLiner")):
    box(nm, H0 - w, H1 + w, y0, y1, H2 - w, H2, mk, collide=False)
    box(nm, H0 - w, H1 + w, y0, y1, H3, H3 + w, mk, collide=False)
    box(nm, H0 - w, H0, y0, y1, H2, H3, mk, collide=False)
    box(nm, H1, H1 + w, y0, y1, H2, H3, mk, collide=False)
# A guard on the two wall sides: corner posts on the curb with ball caps, a top and a knee rail.
_gp = ((H0 - 0.05, H2 - 0.05), (H1 + 0.05, H2 - 0.05), (H1 + 0.05, H3 + 0.05))
for (x, z) in _gp:
    tube("PoleRailFoot", (x, 4.09, z), (x, 4.11, z), 0.045, "brassy", 8)
    tube("PoleRailPost", (x, 4.11, z), (x, 5.05, z), 0.024, "brassy", 8)
    ball("PoleRailCap", (x, 5.08, z), 0.04, "brassy", 4, 8)
for y in (4.55, 5.0):
    for (a, b) in ((_gp[0], _gp[1]), (_gp[1], _gp[2])):
        tube("PoleRail", (a[0], y, a[1]), (b[0], y, b[1]), 0.02, "brassy", 6)

# ---------------------------------------------------------------- the engine bays
# Floor stripes, oil stains, a hose rack and turnout gear on the walls, the duty board.
for (x0, x1) in ((4.3, 4.42), (8.42, 8.54), (8.86, 8.98), (12.5, 12.62)):
    box("BayStripe", x0, x1, 0.015, 0.022, 0.5, 5.8, "stripe", collide=False)
for (x, z, w, d) in ((6.2, 3.4, 1.5, 2.2), (10.2, 3.0, 1.2, 1.6)):
    box("OilStain", x - w / 2, x + w / 2, 0.023, 0.026, z - d / 2, z + d / 2, "city_grime", collide=False)
WGb = WF("x", 6.0, -1)  # gear wall, bay side
WGb.box("HoseRack", 6.6, 9.4, 1.7, 1.78, 0.0, 0.34, "steel_dk")
for k, a in enumerate((6.95, 7.6, 8.25, 8.9)):
    ring("HoseCoil", (a, 6.0 - 0.17), 0.1, 0.27, 1.78, 1.86, "hose" if k != 2 else "engine_dk", n=14)
    WGb.box("RackArm", a - 0.02, a + 0.02, 1.45, 1.7, 0.0, 0.3, "steel_dk")
WGb.box("DutyBoard", 10.0, 12.4, 1.1, 2.3, 0.0, 0.03, "chalk")
WGb.box("DutyFrame", 9.95, 12.45, 2.3, 2.36, 0.0, 0.045, "city_oak")
r = rnd(9071)
for k in range(6):
    WGb.obox("Chalk", r.uniform(10.3, 12.1), r.uniform(1.3, 2.1), 0.037, r.uniform(0.15, 0.4), 0.008, 0.002, "white", tilt=r.uniform(-8, 8))
WEi = WF("z", X1 - T, -1)  # east wall, inside: turnout gear on pegs over a bench rail
WEi.box("PegRail", 0.8, 2.7, 1.75, 1.83, 0.0, 0.03, "city_oak")
for k, a in enumerate((1.0, 1.45, 1.9, 2.35)):
    WEi.tube("Peg", (a, 1.79, 0.03), (a, 1.82, 0.14), 0.014, "steel", sides=5)
    if k != 1:
        WEi.box("Coat", a - 0.19, a + 0.19, 0.95, 1.76, 0.035, 0.13, "coat")
        WEi.box("CoatStripe", a - 0.202, a + 0.202, 1.1, 1.16, 0.05, 0.142, "stripe")
        ball("Helmet", WEi.P(a, 1.95, 0.14), 0.13, "helmet" if k != 3 else "engine_red")
WEi.box("ExtBox", 4.7, 5.0, 0.9, 1.6, 0.0, 0.18, "sign_red")

# ---------------------------------------------------------------- the wrecked engine (east bay)
# A cab-over pumper left where it stood, cab toward the street: rounded cab and body, chrome
# bumper and grille, a brass bell, pump panel, roll-up lockers, hose bed, the ladder slid forward
# onto the cab roof. Solid (cab, body and bumper in one box body); thin bits walk-through.
def prism_x(base, prof, x0, x1, mk, soft=0.07):
    """A convex (z, y) profile run along x, its two ends drawn in a little (soft edges)."""
    cz, cy = sum(q[0] for q in prof) / len(prof), sum(q[1] for q in prof) / len(prof)
    pts = []
    for (x, k) in ((x0, 0.93), (x0 + soft, 1.0), (x1 - soft, 1.0), (x1, 0.93)):
        pts += [(x, cy + (y - cy) * k, cz + (z - cz) * k) for (z, y) in prof]
    return _hull(base, pts, mk, False)


def wheel(x, s, z, r=0.5):
    """A wheel on the side facing s (+1 east, -1 west), its outer face at x."""
    xi = x - s * 0.34
    tube("EngineTire", (x - s * 0.05, r, z), (x - s * 0.29, r, z), r, "tire", 18)
    tube("EngineTire", (x, r, z), (xi, r, z), r - 0.045, "tire", 18)
    tube("EngineRim", (x + s * 0.012, r, z), (x - s * 0.02, r, z), r * 0.56, "steel", 14)
    tube("EngineHubCap", (x + s * 0.04, r, z), (x + s * 0.012, r, z), r * 0.22, "chrome", 10)
    for k in range(6):
        t = 2 * math.pi * k / 6
        yy, zz = r + 0.19 * math.sin(t), z + 0.19 * math.cos(t)
        tube("EngineLug", (x + s * 0.03, yy, zz), (x + s * 0.012, yy, zz), 0.022, "chrome", 6)


def fender(x, s, z, r=0.6, w=0.1):
    """A flared arch over a wheel: short convex segments round the top."""
    n = 9
    for k in range(n):
        a0, a1 = math.radians(8 + 164 * k / n), math.radians(8 + 164 * (k + 1) / n + 1.5)
        pts = []
        for a in (a0, a1):
            for rr in (r - 0.05, r + 0.03):
                for xx in (x - s * 0.04, x + s * w):
                    pts.append((xx, 0.5 + rr * math.sin(a), z + rr * math.cos(a)))
        _hull("EngineFender", pts, "engine_dk", False)


EX0, EX1, EZ0, EZ1 = 9.25, 11.55, 0.7, 5.1   # 0.9 m clear behind it: the strip by the end wall (and its slide hole) walks out
ECX = (EX0 + EX1) / 2
with clutter("Engine", col=("box", ("EngineBody", "EngineCab", "EngineBumper")), separate=True):
    # chassis, body, cab
    rbox("EngineChassis", EX0 + 0.25, EX1 - 0.25, 0.38, 0.7, EZ0 + 0.3, EZ1 - 0.05, 0.05, "steel_dk")
    rbox("EngineBody", EX0, EX1, 0.62, 2.05, 2.6, EZ1 - 0.1, 0.09, "engine_red")
    CAB = [(0.97, 0.62), (0.97, 1.4), (1.3, 2.22), (1.5, 2.3), (2.5, 2.3), (2.58, 2.2), (2.58, 0.62)]
    prism_x("EngineCab", CAB, EX0, EX1, "engine_red")
    rbox("EngineSkirt", EX0 + 0.03, EX1 - 0.03, 0.46, 0.68, 1.0, EZ1 - 0.15, 0.05, "engine_dk")
    # windshield on the slant (two panes and a center post), side windows, door seams and handles
    for (xa, xb) in ((EX0 + 0.16, ECX - 0.05), (ECX + 0.05, EX1 - 0.16)):
        pts = []
        for t in (0.14, 0.9):
            zz, yy = 0.97 + 0.33 * t, 1.4 + 0.82 * t
            for off in (-0.02, 0.012):
                pts += [(xa, yy + 0.381 * off, zz - 0.925 * off), (xb, yy + 0.381 * off, zz - 0.925 * off)]
        _hull("EngineWindshield", pts, "city_glass_dirty", False)
    for (x, sgn) in ((EX0, -1), (EX1, 1)):
        rbox("EngineSideGlass", min(x + sgn * 0.012, x - sgn * 0.03), max(x + sgn * 0.012, x - sgn * 0.03), 1.5, 2.1, 1.5, 2.35, 0.012, "city_glass_dirty")
        box("EngineDoorSeam", min(x + sgn * 0.006, x - sgn * 0.02), max(x + sgn * 0.006, x - sgn * 0.02), 0.75, 2.18, 1.34, 1.36, "dark", collide=False)
        box("EngineDoorSeam", min(x + sgn * 0.006, x - sgn * 0.02), max(x + sgn * 0.006, x - sgn * 0.02), 0.75, 2.18, 2.44, 2.46, "dark", collide=False)
        tube("EngineHandle", (x + sgn * 0.03, 1.3, 2.2), (x + sgn * 0.03, 1.3, 2.38), 0.016, "chrome", 6)
        tube("EngineGrab", (x + sgn * 0.035, 0.95, 2.52), (x + sgn * 0.035, 1.95, 2.52), 0.018, "chrome", 6)
        # stripe along the cab and the body (stopped at the pump panel on the west side)
        box("EngineStripe", min(x + sgn * 0.009, x - sgn * 0.03), max(x + sgn * 0.009, x - sgn * 0.03), 1.3, 1.42, 1.42, 2.4, "white", collide=False)
        box("EngineStripe", min(x + sgn * 0.009, x - sgn * 0.03), max(x + sgn * 0.009, x - sgn * 0.03), 1.3, 1.42, 3.62 if sgn < 0 else 2.72, EZ1 - 0.22, "white", collide=False)
        # wheels and fenders
        for z in (1.75, 4.55):
            wheel(x - sgn * 0.02, sgn, z)
            fender(x, sgn, z)
        # upper roll-up lockers with pull bars
        for (z0, z1) in (((3.62, 5.45),) if sgn < 0 else ((2.75, 4.05), (4.15, 5.45))):
            rbox("EngineLocker", min(x + sgn * 0.016, x - sgn * 0.03), max(x + sgn * 0.016, x - sgn * 0.03), 1.5, 1.96, z0, z1, 0.014, "steel")
            for yy in (1.6, 1.7, 1.8):
                box("EngineSlat", min(x + sgn * 0.02, x - sgn * 0.01), max(x + sgn * 0.02, x - sgn * 0.01), yy, yy + 0.012, z0 + 0.04, z1 - 0.04, "steel_dk", collide=False)
            tube("EngineLockerPull", (x + sgn * 0.035, 1.54, z0 + 0.15), (x + sgn * 0.035, 1.54, z1 - 0.15), 0.014, "chrome", 6)
    # the pump panel (west side, facing the blown bay): plate, gauges, outlets, a control wheel
    rbox("EnginePanel", EX0 - 0.02, EX0 + 0.03, 0.76, 1.96, 2.7, 3.5, 0.018, "steel")
    for (yy, zz) in ((1.75, 2.9), (1.75, 3.1), (1.75, 3.3), (1.52, 3.0), (1.52, 3.2)):
        tube("EngineGaugeRim", (EX0 - 0.02, yy, zz), (EX0 - 0.045, yy, zz), 0.075, "chrome", 10)
        tube("EngineGauge", (EX0 - 0.045, yy, zz), (EX0 - 0.05, yy, zz), 0.06, "white", 10)
    for (yy, zz) in ((1.0, 2.9), (1.0, 3.3)):
        tube("EngineOutlet", (EX0 - 0.02, yy, zz), (EX0 - 0.14, yy, zz), 0.07, "chrome", 10)
        tube("EngineOutletCap", (EX0 - 0.14, yy, zz), (EX0 - 0.17, yy, zz), 0.085, "brassy", 10)
    tube("EngineValve", (EX0 - 0.02, 1.25, 3.1), (EX0 - 0.09, 1.25, 3.1), 0.02, "steel_dk", 6)
    tube("EngineValveWheel", (EX0 - 0.09, 1.25, 3.1), (EX0 - 0.105, 1.25, 3.1), 0.1, "sign_red", 10)
    # front: chrome bumper, grille with bars, round headlamps, the company plate, a brass bell
    rbox("EngineBumper", EX0 - 0.05, EX1 + 0.05, 0.42, 0.68, EZ0, EZ0 + 0.3, 0.08, "chrome")
    rbox("EngineGrille", ECX - 0.6, ECX + 0.6, 0.78, 1.3, 0.945, 1.0, 0.02, "steel_dk")
    for k in range(5):
        yy = 0.86 + k * 0.09
        tube("EngineGrilleBar", (ECX - 0.56, yy, 0.94), (ECX + 0.56, yy, 0.94), 0.014, "chrome", 5)
    for (x, mk) in ((EX0 + 0.3, "sec_light"), (EX1 - 0.3, "bulb_dead")):
        tube("EngineLampRim", (x, 1.05, 0.975), (x, 1.05, 0.93), 0.15, "chrome", 12)
        tube("EngineHeadlamp", (x, 1.05, 0.93), (x, 1.05, 0.915), 0.12, mk, 12)
    rbox("EnginePlate", ECX - 0.2, ECX + 0.2, 0.47, 0.63, EZ0 - 0.012, EZ0 + 0.02, 0.012, "white")
    tube("EngineBellArm", (EX1 - 0.25, 0.68, EZ0 + 0.15), (EX1 - 0.25, 0.95, EZ0 + 0.15), 0.02, "chrome", 6)
    tube("EngineBellYoke", (EX1 - 0.4, 0.95, EZ0 + 0.15), (EX1 - 0.1, 0.95, EZ0 + 0.15), 0.016, "chrome", 6)
    ball("EngineBell", (EX1 - 0.25, 0.86, EZ0 + 0.15), 0.11, "brassy")
    # roof: lightbar with domes, mirrors, the hose bed with folded hose, the ladder slid forward
    rbox("EngineLightbar", ECX - 0.75, ECX + 0.75, 2.3, 2.38, 1.55, 1.8, 0.03, "steel_dk")
    for (dx, mk) in ((-0.55, "sign_red"), (-0.2, "sign_red"), (0.2, "white"), (0.55, "sign_red")):
        ball("EngineBeacon", (ECX + dx, 2.4, 1.675), 0.1, mk)
    for (x, sgn) in ((EX0, -1), (EX1, 1)):
        tube("EngineMirrorArm", (x, 1.95, 1.18), (x + sgn * 0.22, 1.95, 1.1), 0.014, "chrome", 5)
        rbox("EngineMirror", x + sgn * 0.22 - 0.03, x + sgn * 0.22 + 0.03, 1.72, 2.1, 1.02, 1.18, 0.025, "steel_dk")
    rbox("EngineDeck", EX0 + 0.12, EX1 - 0.12, 2.03, 2.12, 2.72, EZ1 - 0.2, 0.03, "steel_dk")
    for k in range(4):
        x0 = EX0 + 0.22 + k * 0.33
        rbox("EngineHose", x0, x0 + 0.28, 2.1, 2.2 + 0.03 * (k % 2), 2.85, 5.35 - 0.2 * (k % 3), 0.04, "hose" if k != 1 else "engine_dk")
    for dx in (0.5, 0.86):
        tube("LadderRail", (ECX + dx, 2.42, 1.35), (ECX + dx, 2.27, 5.3), 0.028, "steel", 6)
    for k in range(9):
        z = 1.55 + k * 0.45
        y = 2.42 - 0.15 * (z - 1.35) / 3.95
        tube("LadderRung", (ECX + 0.5, y, z), (ECX + 0.86, y, z), 0.016, "steel", 5)
    # rear: step, tail lamps
    rbox("EngineStep", EX0 + 0.1, EX1 - 0.1, 0.5, 0.6, EZ1 - 0.14, EZ1 + 0.12, 0.03, "steel")
    for x in (EX0 + 0.25, EX1 - 0.25):
        tube("EngineTailLamp", (x, 1.1, EZ1 - 0.1), (x, 1.1, EZ1 - 0.07), 0.08, "sign_red", 10)

# ---------------------------------------------------------------- lights
# One live fitting per room carries the room's light (prop_audit's light_source); dead tubes
# stay dark, a loose one blinks.
def _room_tubes(pts, axis, ceil, seed, dead=(), loose=(), rng=6.5, **kw):
    live = []
    for j, (x, z) in enumerate(pts):
        tube_light((x, ceil - 0.005, z), 1.3, axis, seed + j, dead=j in dead, hang=18 if j in loose else 0)
        if j not in dead:
            live.append((x, ceil, z))
    state = "blink" if any(j in loose for j in range(len(pts))) else ("flicker" if len(live) == 1 and len(pts) > 1 else "on")
    return light_over("tube", live, state, rng=rng, **kw)


_room_tubes([(6.3, 3.0), (10.9, 3.0)], "z", 3.7, 9300, dead=(1,), rng=8.0, shadow=True)       # bays
_room_tubes([(5.2, 8.0), (10.6, 8.0)], "x", 3.7, 9310, loose=(1,))                             # gear room
_room_tubes([(6.2, 2.6), (6.2, 6.4)], "x", 7.7, 9320, dead=(0,))                               # bunk room
_room_tubes([(10.9, 6.9)], "x", 7.7, 9330)                                                     # day room
_room_tubes([(6.2, 2.6), (6.2, 6.4)], "x", 11.7, 9340)                                         # office
_room_tubes([(10.6, 5.6)], "x", 11.7, 9350, rng=5.5)                                           # store
for f in range(3):
    ceil = 4.0 * f + 3.7 if f < 2 else 11.7
    _room_tubes([(1.9, 8.6)], "x", ceil, 9360 + f, rng=5.5)                                    # stair hall
# Exit signs over the street door and the gear room door.
WS.inner(T).box("ExitSign", 1.0, 1.6, 2.62, 2.84, 0.0, 0.08, "exit")
WG.box("ExitSign", 4.7, 5.3, 2.5, 2.7, 0.0, 0.08, "exit")

# ---------------------------------------------------------------- upper floors: walls
r = rnd(9401)
Wb = WF("z", 3.8, 1)  # bunk room, west wall: a row of name plates over where the beds stand
for zc in (3.2, 4.9, 6.6):  # over the three beds (fire_station.tscn)
    Wb.box("NamePlate", zc - 0.25, zc + 0.25, 5.9, 6.05, 0.0, 0.02, "brassy")
Wd = WF("z", X1 - T, -1)  # day room, east wall over the sofa: a map of the district
Wd.box("MapFrame", 7.35, 8.45, 5.6, 6.7, 0.0, 0.03, "city_oak")
Wd.box("Map", 7.41, 8.39, 5.66, 6.64, 0.03, 0.036, "poster2")
Wo = WF("z", 3.8, 1)  # office, west wall: framed photos of old crews
for k in range(4):
    a = 2.6 + k * 0.9
    Wo.obox("PhotoFrame", a, 9.7 + r.uniform(-0.08, 0.08), 0.02, 0.3, 0.22, 0.02, "city_oak", tilt=r.uniform(-6, 6))
    Wo.obox("Photo", a, 9.7, 0.043, 0.24, 0.16, 0.002, "paper", tilt=0)
for f in range(3):  # painted floor number on the stair hall's back wall
    WF("x", Z1 - T, -1).box("FloorNo", 2.3, 2.9, 4.0 * f + 2.5, 4.0 * f + 3.1, 0.008, 0.01, "sign_red")
# Paper and dust on the floors, clear of furniture and holes.
for f in range(3):
    y0 = 4.0 * f
    rr = rnd(9500 + f)
    for p in range(9):
        px, pz, yaw = rr.uniform(4.2, 12.8), rr.uniform(0.8, 9.2), rr.uniform(0, 180)
        in_cave = f in (1, 2) and HX0 - 1.3 < px < HX1 + 1.3 and HZ0 - 1.3 < pz < HZ1 + 1.3
        in_pole = POLE[0] - 0.3 < px < POLE[1] + 0.3 and POLE[2] - 0.3 < pz < POLE[3] + 0.3
        in_corner = f == 2 and px > 10.0 and pz > 6.8
        in_engine = f == 0 and (EX0 - 0.6 < px < EX1 + 0.6 and pz < EZ1 + 0.6 or 5.7 < pz < 6.6 or px < 8.6 and pz < 2.2)
        if clear_of(SPOTS, px, y0, pz) and not (in_cave or in_pole or in_corner or in_engine):
            obox("Paper", (px, y0 + (0.023 if y0 == 0.0 else 0.008), pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- pipes, vines, weeds, grime
downpipe(WS, X1 - 0.3, TOP - 0.55)   # on the corner pier, clear of the end windows
downpipe(WN, 0.5, TOP - 0.55)
downpipe(WN, 8.9, TOP - 0.55)
downpipe(WE, 0.5, TOP - 0.55)
vine(WW, 6.0, 0.1, 7.0, 9601, spread=1.0)
vine(WN, 2.4, 0.1, 5.5, 9604, spread=0.9)
vine(WE, 9.5, 0.1, 6.0, 9603, spread=0.45)
vine(TOWER_FACES[3], 1.2, 12.25, 2.4, 9604, spread=0.6, leaves=2)
for (W, a0, a1, s) in ((WS, 0.0, 4.2, 9611), (WS, 8.4, X1, 9612), (WN, 0.0, 9.0, 9613), (WW, 0.0, Z1, 9614), (WE, 5.0, Z1, 9615)):
    weeds_along(W, a0, a1, s)
r = rnd(9621)
for (W, a0, a1, top) in ((WS, TW, X1, TOP), (WN, 0.0, 9.6, TOP), (WW, TW, Z1, TOP), (WE, 0.0, 6.4, TOP)):
    a = a0 + 0.4
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.9)
        streak(W, a, a + w, top - 0.55 - r.uniform(1.0, 2.6), top - 0.56, 0.07)
        a += w + r.uniform(0.6, 2.2)

# ---------------------------------------------------------------- the roof
# Low clutter only: vents, drains, puddles, a pipe run on sleepers, the old siren horn on a
# short post by the tower (hung on the tower wall, out of the way).
for (x, z) in ((5.5, 2.0), (9.0, 7.5), (12.0, 2.5), (6.5, 8.6)):
    tube("Vent", (x, 12.0, z), (x, 12.3, z), 0.08, "steel", 8)
    obox("VentCap", (x, 12.34, z), (0.16, 0.04, 0.16), "steel", yaw=22)
for (x, z) in ((12.7, 0.8), (4.3, 9.3), (0.8, 9.3)):
    box("Drain", x - 0.15, x + 0.15, 12.0, 12.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
for x in (5, 7, 9, 11):
    box("Sleeper", x - 0.1, x + 0.1, 12.0, 12.08, 5.0, 5.4, "city_wood_dark", collide=False)
tube("RoofPipe", (4.4, 12.15, 5.2), (12.0, 12.15, 5.2), 0.07, "pipe", 8)
for (x0, x1, z0, z1) in ((5.0, 7.0, 6.2, 7.6), (9.5, 11.5, 1.2, 2.6)):
    box("Puddle", x0, x1, 12.008, 12.01, z0, z1, "city_grime", collide=False)
TE = TOWER_FACES[3]  # the tower's roof-side (east) face
TE.box("SirenBracket", 1.75, 2.05, 13.0, 13.1, 0.0, 0.5, "steel_dk")
TE.tube("SirenHorn", (1.9, 13.25, 0.25), (1.9, 13.25, 0.75), 0.2, "sign_red", sides=10)
TE.tube("SirenBody", (1.9, 13.1, 0.3), (1.9, 13.4, 0.3), 0.14, "steel", sides=8)

# the chief's desk lamp, still on
desk_lamp(furniture_xf("fire_station", "TeacherDeskChief"), -0.35, -0.3)
