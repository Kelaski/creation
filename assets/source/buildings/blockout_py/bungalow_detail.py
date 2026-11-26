# FOR SALE - CHEAP!, detail pass (Task 6). Run from bungalow.py after the blockout pieces exist
# (start(..., detail=True)): the collision is final; this paints the shells and adds visual-only
# detail. Godot world coordinates (lib.py). Fairly intact: a tidy lime clapboard bungalow with white
# trim, window boxes and a door hood, kept for the sale -- except the back (kitchen) wall, blown out
# into the yard. A porch light by the door and one lit window (bungalow.tscn). Names from
# bungalow.py: T, EAVE, RIDGE, k.
CITY.update({
    "plaster_lime": ("plaster", 0.5, (0.76, 0.88, 0.60)),
    "shingle_blue": ("boards", 1.0, (0.46, 0.52, 0.62)),
    "plaster_blue": ("plaster", 0.5, (0.80, 0.88, 1.0)),
})
COLORS.update({
    "trim_white": (0.92, 0.91, 0.85), "flower_r": (0.90, 0.25, 0.25), "flower_y": (0.98, 0.85, 0.25),
    "soil": (0.30, 0.22, 0.15), "gnome": (0.85, 0.15, 0.12), "hose": (0.20, 0.55, 0.25), "bed": (0.55, 0.62, 0.80),
    "sheet": (0.92, 0.90, 0.84), "rug": (0.75, 0.55, 0.25), "tv": (0.18, 0.17, 0.16), "door_yellow": (0.95, 0.78, 0.25),
})
IX0, IX1, IZ0, IZ1 = 18.0 + T, 27.0 - T, -25.0 + T, -15.0 - T
PZ = (-20.8, -20.5)   # the partition between the living room and the back rooms
PX = (22.0, 22.3)     # between the bedroom and the kitchen


def roof_under(x):
    return RIDGE - abs(x - 22.5) * k - 0.25


def _room(p):
    if not (IX0 - 0.01 < p.x < IX1 + 0.01 and IZ0 - 0.01 < p.z < IZ1 + 0.01) or p.y > RIDGE:
        return None
    if p.z > PZ[1] - 0.01:
        return "living"
    return "bedroom" if p.x < PX[0] + 0.01 else "kitchen"


WALLPAPER = {"living": "city_plaster_cream", "bedroom": "city_plaster_blue", "kitchen": "city_plaster_cream"}


def _inside_wall(room, y):
    if room == "kitchen" and y < 1.2:
        return "tile_white"
    return "city_wood" if (room != "kitchen" and y < 0.9) else WALLPAPER[room]


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell in ("wall4", "inner"):
        if n.y > 0.9:
            return "city_wood_dark"
        room = _room(c + n * 0.05)
        if room is not None and (shell == "inner" or (IX0 < (c + n * 0.05).x < IX1 and IZ0 < (c + n * 0.05).z < IZ1)):
            return _inside_wall(room, c.y)
        return "city_concrete" if c.y < 0.4 else "city_plaster_lime"
    if shell == "roof":
        return "city_shingle_blue" if n.y > 0.3 else "city_wood"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall4", "inner")]
cut_levels(_walls, (0.4, 0.9, 1.2))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("bungalow")

WN = WF("x", -15.0, 1)
WS = WF("x", -25.0, -1)
WW = WF("z", 18.0, -1)
WE = WF("z", 27.0, 1)
DOOR = (21.0, 22.4, 0.0, 2.3)
# (OPEN_N comes from bungalow.py.)
# (OPEN_W too: Q3 broke the bedroom's west window open.)
HOLE_S = [(23.0, 26.0, 0.0, 2.6), (23.6, 25.4, 2.6, 2.85)]
# The torn margin round the back wall's hole (siding and plaster gone, lath showing), drawn
# further down; the clapboard below is cut to it, so its broken edge steps with the lath.
RAG_S = ragged_rects(HOLE_S, 924, ch=0.06, unit=0.1, ext=(0.08, 0.4), top_rows=(1, 2))  # under the 3 m eave


def _grow(rects, m=0.12):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _boarded_rects(ax, face):
    return [(a0, a1, y0, y1) for (x_, f, o, a0, a1, y0, y1) in S["boarded"] if x_ == ax and f == face]


# ---------------------------------------------------------------- clapboard, trim
for (W, a0, a1, holes) in ((WN, 18.0, 27.0, [DOOR] + OPEN_N + _boarded_rects("x", -15.0)),
                           (WS, 18.0, 27.0, None), (WW, -25.0, -15.0, OPEN_W + _boarded_rects("z", 18.0)),
                           (WE, -25.0, -15.0, _boarded_rects("z", 27.0))):
    y = 0.52
    while y < EAVE - 0.25:
        band(W, a0 + 0.1, a1 - 0.1, y, y + 0.045, 0.022, "city_plaster_lime",
             _grow(holes, 0.22) if holes is not None else
             _grow(HOLE_S, 0.03) + [(q[0] - 0.005, q[1] + 0.005, q[2] - 0.01, q[3] + 0.01) for q in RAG_S])
        y += 0.25
    # GPF: broken at the front door too (a 40 cm strip ran across the doorway: door_clearance_check).
    band(W, a0 - 0.03, a1 + 0.03, 0.0, 0.4, 0.035, "city_concrete", HOLE_S if W is WS else ([DOOR] if W is WN else []))
    W.box("CornerBoard", a0 - 0.04, a0 + 0.12, 0.4, EAVE - 0.04, 0.0, 0.045, "trim_white")
    W.box("CornerBoard", a1 - 0.12, a1 + 0.04, 0.4, EAVE - 0.04, 0.0, 0.045, "trim_white")
for W in (WW, WE):
    W.box("EaveBoard", -25.0, -15.0, EAVE - 0.2, EAVE - 0.04, 0.0, 0.05, "trim_white")
# Gables: boards narrowing up, a round vent, bargeboards along the roof edges.
for (W, a0) in ((WN, 18.0), (WS, 18.0)):
    y = EAVE
    while y < RIDGE - 0.5:
        half = 4.5 * (RIDGE - 0.3 - y - 0.045) / (RIDGE - 0.3 - (EAVE - 0.1)) - 0.15
        if half > 0.2:
            W.box("GableBoard", 22.5 - half, 22.5 + half, y, y + 0.045, 0.0, 0.022, "city_plaster_lime")
        y += 0.25
    W.box("GableVent", 22.25, 22.75, 3.85, 4.25, 0.0, 0.03, "trim_white")
    for j in range(3):
        W.box("GableLouvre", 22.3, 22.7, 3.9 + j * 0.11, 3.93 + j * 0.11, 0.03, 0.05, "city_wood_dark")

# ---------------------------------------------------------------- windows, door, hood
for i, (a0, a1, y0, y1) in enumerate(OPEN_N):
    window_open(WN, a0, a1, y0, y1, T, 900 + i, frame="trim_white", stub=False)
for i, (a0, a1, y0, y1) in enumerate(OPEN_W):
    window_open(WW, a0, a1, y0, y1, T, 905 + i, frame="trim_white", stub=False)
LIT = ("z", 27.0, -19.0, 1.0)
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    W = WF(ax, face, out)
    lit = (ax, face, round(a0, 2), round(y0, 2)) == LIT
    board = not (ax == "z" and face == 27.0 and a0 < -20.0)  # the kitchen counter stands there
    window_boarded(W, a0, a1, y0, y1, T, 910 + i, lit=lit, frame="trim_white", planks=2 if lit else 2, board=board)
# Shutters and window boxes with flowers on the front and west windows.
for (W, a0, a1, y0, shut) in ((WN, 24.0, 25.4, 1.0, True), (WN, 19.0, 20.4, 1.0, False), (WW, -20.0, -18.6, 1.0, True)):  # (the west front one lost its shutters)
    for (a, s) in (((a0 - 0.3, -1), (a1 + 0.3, 1)) if shut else ()):  # the boarded one lost its shutters
        W.box("Shutter", a - 0.22, a + 0.22, y0 - 0.02, y0 + 1.42, 0.05, 0.075, "green_paint")
        for j in range(6):
            W.box("ShutterSlat", a - 0.18, a + 0.18, y0 + 0.08 + j * 0.22, y0 + 0.11 + j * 0.22, 0.075, 0.085, "city_paintwood_green")
    W.box("WindowBox", a0 - 0.05, a1 + 0.05, y0 - 0.45, y0 - 0.16, 0.08, 0.32, "trim_white")
    for a in (a0 + 0.08, a1 - 0.11):  # (Q1 grounding: the box hung 8 cm off the wall on nothing)
        W.box("BoxBracket", a, a + 0.03, y0 - 0.55, y0 - 0.45, 0.0, 0.3, "city_wood_dark")
    W.box("WindowBoxSoil", a0, a1, y0 - 0.16, y0 - 0.14, 0.11, 0.29, "soil")
    r = rnd(int(a0 * 10))
    for j in range(6):
        a = r.uniform(a0 + 0.08, a1 - 0.08)
        tuft("Flowers", W.P(a, y0 - 0.14, 0.2), 0.22, r.randint(0, 9999))
        W.tube("FlowerStem", (a + 0.02, y0 - 0.15, 0.2), (a + 0.02, y0 + 0.03, 0.2), 0.006, "weeds", 4)
        ball("Flower", W.P(a + 0.02, y0 + 0.06, 0.2), 0.035, r.choice(("flower_r", "flower_y", "white")), rings=2, sides=6)
doorway(WN, DOOR[0], DOOR[1], 2.3, T, mk="trim_white", step=0.55)
door_leaf(WN.inner(T), DOOR[0] - 0.03, DOOR[0] - 1.13, 2.3, "door_yellow")
WN.box("DoorStep2", DOOR[0] - 0.15, DOOR[1] + 0.15, 0.0, 0.03, 0.55, 0.85, "city_concrete")
# The door hood: a little gable on brackets over the step (above head height).
WN.box("HoodBeam", DOOR[0] - 0.3, DOOR[1] + 0.3, 2.45, 2.55, 0.0, 0.75, "trim_white")
for s in (-1, 1):
    a = DOOR[0] - 0.25 if s < 0 else DOOR[1] + 0.25
    WN.pts("HoodBracket", [(a - 0.04, 2.45, 0.0), (a + 0.04, 2.45, 0.0), (a - 0.04, 2.45, 0.6), (a + 0.04, 2.45, 0.6), (a - 0.04, 2.05, 0.0), (a + 0.04, 2.05, 0.0)], "trim_white")  # over head height (Q1)
hc = (DOOR[0] + DOOR[1]) / 2
for s in (-1, 1):
    WN.pts("HoodRoof", [(hc, 2.95, 0.0), (hc, 2.95, 0.82), (hc + s * 1.05, 2.5, 0.0), (hc + s * 1.05, 2.5, 0.82),
                        (hc, 3.0, 0.0), (hc, 3.0, 0.82), (hc + s * 1.05, 2.55, 0.0), (hc + s * 1.05, 2.55, 0.82)], "city_shingle_blue")
WN.box("PorchLamp", 22.65, 22.9, 1.9, 2.2, 0.0, 0.11, "brass")
WN.box("PorchLampGlass", 22.69, 22.86, 1.95, 2.14, 0.11, 0.15, "bulb")
WN.box("HouseNo", 20.5, 20.85, 1.75, 1.95, 0.0, 0.015, "brass")
WN.box("Doormat", DOOR[0] + 0.1, DOOR[1] - 0.1, 0.03, 0.045, 0.6, 0.82, "cardboard")

# ---------------------------------------------------------------- roof
box("RidgeCap", 22.38, 22.62, RIDGE - 0.02, RIDGE + 0.07, -25.32, -14.68, "city_wood_dark", collide=False)
for (x0, x1) in ((17.85, 17.98), (27.02, 27.15)):
    box("Gutter", x0, x1, EAVE - 0.14, EAVE + 0.0, -25.35, -14.65, "trim_white", collide=False)
for (W, a) in ((WN, 18.15), (WN, 26.85), (WS, 18.15)):
    W.tube("Pipe", (a, EAVE - 0.05, 0.12), (a, 0.25, 0.12), 0.045, "trim_white")
    W.tube("Pipe", (a, 0.25, 0.12), (a, 0.06, 0.3), 0.045, "trim_white")
for (z0, z1) in ((-25.35, -25.3), (-14.7, -14.65)):  # bargeboards along the gable roof edges
    for s in (-1, 1):
        L = math.hypot(4.52, 4.52 * k)
        c = (22.5 + s * 2.26, RIDGE - 2.26 * k + 0.02, (z0 + z1) / 2)
        obox("Barge", c, (L / 2, 0.11, (z1 - z0) / 2), "trim_white", roll=-s * math.degrees(math.atan(k)))
with clutter("Chimney", col=("hull", ("Chimney", "ChimneyCap"))):  # solid (task CC); the flue is small
    x0c, x1c, z0c, z1c = 24.4, 25.1, -22.3, -21.6
    box("Chimney", x0c, x1c, RIDGE - (x1c - 22.5) * k - 0.2, RIDGE + 0.9, z0c, z1c, "city_brick", collide=False)
    box("ChimneyCap", x0c - 0.07, x1c + 0.07, RIDGE + 0.9, RIDGE + 1.0, z0c - 0.07, z1c + 0.07, "city_concrete", collide=False)
    box("ChimneyFlue", x0c + 0.2, x1c - 0.2, RIDGE + 1.0, RIDGE + 1.15, z0c + 0.2, z1c - 0.2, "dark", collide=False)
with clutter("RoofDish", col=("hull", ("Dish",))):  # the dish solid, its thin pole not
    yb = RIDGE - abs(20.6 - 22.5) * k
    tube("DishPole", (20.6, yb, -17.0), (20.6, yb + 0.55, -17.0), 0.025, "steel", 6)
    obox("Dish", (20.45, yb + 0.6, -16.85), (0.3, 0.3, 0.025), "white", yaw=-40, pitch=30)
with clutter("VentStack", col=("hull", ("VentStack",))):
    yv = RIDGE - abs(24.0 - 22.5) * k
    tube("VentStack", (24.0, yv - 0.1, -18.0), (24.0, yv + 0.45, -18.0), 0.05, "steel_dk", 8)
# Interior roof: rafters under both slopes, a ridge beam, ceiling ties.
z = -24.6
while z < -15.2:
    for s in (-1, 1):
        if s > 0 and ROOF_CAVE[2] - 0.1 < z < ROOF_CAVE[3] + 0.1:
            continue  # (Q3: snapped off at the caved chunk: their stubs below)
        L = math.hypot(4.2, 4.2 * k)
        cx = 22.5 + s * 2.2
        obox("Rafter", (cx, roof_under(cx) - 0.07, z), (L / 2, 0.07, 0.04), "city_wood_dark", roll=-s * math.degrees(math.atan(k)))
    z += 0.9
box("RidgeBeam", 22.42, 22.58, RIDGE - 0.6, RIDGE - 0.25, IZ0, IZ1, "city_wood_dark", collide=False)
for z in (-23.7, -18.3, -16.5):
    box("Tie", IX0, IX1, EAVE - 0.06, EAVE + 0.06, z - 0.05, z + 0.05, "city_wood_dark", collide=False)

# ---------------------------------------------------------------- the caved roof chunk (Q3)
# The east slope over the living room has caved in: the shingles torn back round the hole, rafters
# snapped off into it (their stubs on the slab's underside), the boards and shingles that fell in a
# low heap on the floor under it, and the sky over the sofa.
x0, x1, z0, z1 = ROOF_CAVE
ang_b = math.degrees(math.atan(k))
for (zc, za, zb) in ((-20.1, x0 - 0.9, x0 + 0.5), (-19.2, x0 - 0.9, x0 + 0.85), (-19.2, x1 + 0.05, x1 - 0.45)):
    L = abs(zb - za)
    cx = (za + zb) / 2  # along x, under the slope
    obox("RafterBroken", (cx, roof_under(cx) - 0.07, zc), (L / 2 / math.cos(math.radians(ang_b)), 0.07, 0.04), "city_wood_dark",
         roll=-math.degrees(math.atan(k)))
r = rnd(940)
for kk in range(9):  # torn shingle courses along the hole's edges, lifted at their free ends
    e = kk % 3
    if e == 0:
        x, z = r.uniform(x0 + 0.1, x1 - 0.1), z0 - 0.05
    elif e == 1:
        x, z = r.uniform(x0 + 0.1, x1 - 0.1), z1 + 0.05
    else:
        x, z = x0 - 0.06, r.uniform(z0 + 0.1, z1 - 0.1)
    c = Vector((x, RIDGE - (x - 22.5) * k + 0.012, z))
    obox("ShingleTorn", tuple(c), (0.16, 0.005, 0.1), "city_shingle_blue",
         roll=-ang_b - r.uniform(4, 12), yaw=r.uniform(-15, 15))
rubble((25.4, 0.015, -19.4), 0.5, 941, n=7, h=0.25, mk="city_wood_dark", bricks=0)
for kk in range(4):
    obox("FallenBoard", (r.uniform(24.6, 26.2), 0.03 + 0.004 * kk, r.uniform(-20.3, -18.6)), (r.uniform(0.35, 0.6), 0.011, 0.06),
         r.choice(("city_wood_dark", "city_boards")), yaw=r.uniform(0, 180))

# ---------------------------------------------------------------- the blown-out back wall
# Outside: the lath margin (clapboard cut to it above); inside: the plaster torn back to the lath.
ragged_breach(WS, RAG_S, 925, "lath", "city_plaster_lime")
ragged_breach(WS.inner(T), ragged_rects(HOLE_S, 926, ch=0.06, unit=0.1, ext=(0.08, 0.4), top_rows=(1, 2)), 927, "lath",
              "city_plaster_cream")
r = rnd(920)
for kk in range(20):  # splintered boards and plaster chunks jutting from the rim (on the wall, not in the hole)
    side = r.choice(("l", "r", "t"))
    if side == "t":
        a, y = r.uniform(23.6, 25.4), 2.85 + r.uniform(0.04, 0.1)
    elif side == "l":
        a, y = 23.0 - r.uniform(0.04, 0.12), r.uniform(0.3, 2.5)
    else:
        a, y = 26.0 + r.uniform(0.04, 0.12), r.uniform(0.3, 2.5)
    WS.obox("BrokenBoard", a, y, r.uniform(-0.12, 0.02), r.uniform(0.06, 0.12), r.uniform(0.03, 0.05), r.uniform(0.04, 0.06),
            r.choice(("city_wood", "city_plaster_lime", "brick_dk")), tilt=r.uniform(-30, 30))
for kk in range(4):
    a = r.uniform(23.7, 25.3)
    WS.tube("Lath", (a, 2.85, -0.15), (a + r.uniform(-0.2, 0.2), 2.85 - r.uniform(0.3, 0.6), -0.15 + r.uniform(-0.15, 0.15)), 0.015, "city_wood", sides=4)
rubble((24.5, 0.0, -25.9), 1.0, 921, n=10, h=0.26, name="RubbleYard", separate=True)
rubble((24.4, 0.015, -24.2), 0.6, 922, n=6, h=0.2, bricks=3)
WS.decal("Cracks", 20.5, 22.1, 0.8, 2.4, "city_cracks")  # clear of the torn margin
WS.inner(T).decal("Cracks", 20.5, 22.1, 0.8, 2.4, "city_cracks")

# ---------------------------------------------------------------- front garden and yard
r = rnd(930)
for kk in range(10):  # a row of low shrubs along the front, either side of the path
    a = r.uniform(18.3, 26.7)
    if 20.7 < a < 22.7 or 23.8 < a < 25.3:
        continue
    blob("Shrub", WN.P(a, 0.0, r.uniform(0.35, 0.55)), r.uniform(0.25, 0.38), r.choice(("leaf", "leaf2")), r.randint(0, 9999), squash=0.8)
for kk in range(14):
    tuft("Grass", (r.uniform(17.0, 28.0), 0.0, r.uniform(-14.4, -13.4)) if kk % 2 else (r.choice((r.uniform(16.9, 17.6), r.uniform(27.4, 28.1))), 0.0, r.uniform(-25.0, -15.0)), r.uniform(0.2, 0.4), r.randint(0, 99999))
with clutter("Gnome"):
    obox("GnomeBody", (26.3, 0.16, -14.6), (0.08, 0.13, 0.07), "blue")
    ball("GnomeHead", (26.3, 0.33, -14.6), 0.06, "cream", rings=3, sides=8)
    tube("GnomeHat", (26.3, 0.37, -14.6), (26.3, 0.52, -14.6), 0.055, "gnome", 6)
with clutter("HoseReel", col=("box", ("Reel", "ReelFrame"))):
    tube("Reel", (27.2, 0.35, -17.0), (27.38, 0.35, -17.0), 0.25, "hose", 10)
    box("ReelFrame", 27.15, 27.43, 0.0, 0.6, -17.3, -16.7, "steel_dk", collide=False)
for (W, a0, a1, s) in ((WS, 18.0, 23.0, 931), (WS, 26.0, 27.0, 932), (WE, -25.0, -15.0, 933), (WW, -25.0, -15.0, 934)):
    weeds_along(W, a0, a1, s, n=3)

# ---------------------------------------------------------------- inside
box("FloorPlate", IX0, IX1, 0.0, 0.015, PZ[1], IZ1, "city_wood", collide=False)
box("FloorPlate", IX0, PX[0], 0.0, 0.015, IZ0, PZ[0], "city_wood", collide=False)
box("FloorPlate", PX[1], IX1, 0.0, 0.015, IZ0, PZ[0], "city_lino", collide=False)
for (W, a0, a1, holes) in ((WF("x", IZ1, -1), IX0, IX1, [DOOR]), (WF("z", IX0, 1), PZ[1], IZ1, []), (WF("z", IX1, -1), PZ[1], IZ1, []),
                           (WF("x", PZ[1], 1), IX0, IX1, [(19.5, 20.7, 0, 3), (23.5, 24.7, 0, 3)]),
                           (WF("x", PZ[0], -1), IX0, PX[0], [(19.5, 20.7, 0, 3)]), (WF("x", IZ0, 1), IX0, PX[0], []),
                           (WF("z", IX0, 1), IZ0, PZ[0], []), (WF("z", PX[0], -1), IZ0, PZ[0], [(-23.5, -22.5, 0, 3)])):
    band(W, a0 + 0.02, a1 - 0.02, 0.015, 0.13, 0.02, "city_wood_dark", [(h[0], h[1], -1, 9) for h in holes])
for (W, a0, a1) in ((WF("x", PZ[1], 1), 19.5, 20.7), (WF("x", PZ[1], 1), 23.5, 24.7), (WF("z", PX[1], 1), -23.5, -22.5)):
    doorway(W, a0, a1, 2.2, 0.3, mk="trim_white")
# Living room: TV, rug, a pendant lamp, pictures, curtains; bedroom: bed, lamp; kitchen: wall
# cabinets, a table and chairs, a clock.
# Solid (Q1 solid_look: furniture built here, not from the kit, had no collision): one box each.
with clutter("TV", col=("box", ("TVStand", "TV")), separate=False):
    box("TVStand", 23.4, 24.6, 0.015, 0.45, -16.2, -15.75, "city_walnut", collide=False)
    box("TV", 23.5, 24.5, 0.45, 1.0, -16.15, -15.8, "tv", collide=False)
    box("TVScreen", 23.58, 24.42, 0.52, 0.94, -16.16, -16.15, "glass_dirty", collide=False)
box("Rug", 19.6, 21.6, 0.015, 0.022, -17.0, -15.9, "rug", collide=False)
for (x, z) in ((21.0, -17.8), (20.2, -22.8), (24.5, -22.8)):
    tube("Flex", (x, roof_under(x), z), (x, 2.6, z), 0.008, "black", 4)
    tube("Shade", (x, 2.45, z), (x, 2.6, z), 0.16, "cream", 10)
    live = (x, z) == (21.0, -17.8)  # V2: the living room's, failing; the others dead
    ball("PendantBulb", (x, 2.42, z), 0.05, "bulb" if live else "bulb_dead", rings=3, sides=8)
    if live:
        fixture_light("bulb", (x, 2.3, z), "blink", rng=4.5)
for (W, a, y, mk, tilt) in ((WF("z", IX1, -1), -16.3, 1.7, "poster2", 0), (WF("x", PZ[1], 1), 21.9, 1.6, "poster1", 3),
                            (WF("z", IX0, 1), -24.1, 1.6, "poster3", -4), (WF("x", PZ[0], -1), 25.6, 1.7, "white", 0)):
    W.obox("PicFrame", a, y, 0.015, 0.3, 0.24, 0.015, "city_walnut", tilt=tilt)
    W.obox("Picture", a, y, 0.032, 0.25, 0.19, 0.003, mk, tilt=tilt)
for (W, a0, a1, y0, y1, mk) in ((WN.inner(T), 24.0, 25.4, 1.0, 2.4, "bed"), (WW.inner(T), -20.0, -18.6, 1.0, 2.4, "pink")):
    W.box("CurtainRod", a0 - 0.3, a1 + 0.3, y1 + 0.12, y1 + 0.15, 0.06, 0.09, "brass")
    for a in (a0 - 0.26, a1 + 0.24):  # brackets: the rod is held off the wall (Q1 grounding)
        W.box("RodBracket", a, a + 0.02, y1 + 0.11, y1 + 0.16, 0.0, 0.065, "brass")
    W.box("Curtain", a0 - 0.28, a0 - 0.02, y0 - 0.25, y1 + 0.12, 0.07, 0.1, mk)
    W.box("Curtain", a1 + 0.02, a1 + 0.28, y0 - 0.25, y1 + 0.12, 0.07, 0.1, mk)
with clutter("Bed", col=("box", ("BedFrame", "Mattress")), separate=False):
    box("BedFrame", 18.35, 19.45, 0.015, 0.35, -22.8, -20.85, "city_oak", collide=False)
    box("Mattress", 18.4, 19.4, 0.35, 0.55, -22.75, -20.9, "sheet", collide=False)
    obox("Blanket", (18.92, 0.575, -22.1), (0.52, 0.03, 0.62), "bed", yaw=3)
    box("Pillow", 18.5, 19.3, 0.55, 0.66, -21.3, -20.95, "white", collide=False)
# GPF: a slim bedside cabinet tucked against the bed (the 40 cm nightstand stood in the bedroom
# doorway's way: door_clearance_check).
box("Nightstand", 19.47, 19.71, 0.015, 0.5, -21.3, -20.9, "city_oak", collide=False)
ball("BedLamp", (19.59, 0.6, -21.1), 0.09, "cream", rings=3, sides=8)
# V2: the bedside lamp, lit: a shade on the base, its bulb in it.
tube("BedLampStem", (19.59, 0.66, -21.1), (19.59, 0.76, -21.1), 0.012, "brass", 6)
tube("BedLampShade", (19.59, 0.8, -21.1), (19.59, 0.93, -21.1), 0.1, "cream", 10)
ball("BedLampBulb", (19.59, 0.78, -21.1), 0.035, "bulb", rings=3, sides=8)
fixture_light("lamp", (19.59, 0.78, -21.1), "on", rng=2.5)
Wk = WF("z", IX1, -1)
with clutter("WallCab", col=("box", ("WallCab",)), separate=False):  # head height (Q1 solid_look)
    Wk.box("WallCab", -24.6, -23.15, 1.55, 2.25, 0.0, 0.34, "city_paintwood")
for a in (-24.55, -23.9):
    Wk.box("CabDoor", a + 0.03, a + 0.62, 1.6, 2.2, 0.34, 0.36, "cream")
clock(WF("x", PZ[0], -1), 25.8, 2.2, r=0.15)
# GPF: table and chairs east of the kitchen doorway (the table stood in it: door_clearance_check).
with clutter("KTable", col=("box", ("KTable", "KTableLeg")), separate=False):
    box("KTable", 24.75, 25.55, 0.68, 0.72, -22.3, -21.5, "formica", collide=False)
    for (x, z) in ((24.85, -22.2), (25.45, -22.2), (24.85, -21.6), (25.45, -21.6)):
        tube("KTableLeg", (x, 0.015, z), (x, 0.68, z), 0.02, "chrome", 5)
for (x, z, yaw, fall) in ((25.15, -22.75, 90, 0), (25.0, -23.45, -90, 80)):
    obox("ChairSeat", (x, 0.45 if not fall else 0.22, z), (0.2, 0.025, 0.2), "red", yaw=yaw, roll=fall)
    obox("ChairBack", (x + (0.18 if yaw > 0 else -0.18) * (0 if fall else 1), 0.7 if not fall else 0.22, z), (0.025, 0.22, 0.2), "red", yaw=0, roll=fall)
    # Its legs, in the seat's frame (Q1 grounding: the standing chair had none, its seat hung
    # 42 cm up on nothing).
    _R = _rot(yaw, 0.0, fall)
    _c = Vector((x, 0.45 if not fall else 0.22, z))
    for (sx, sz) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        tube("ChairLeg", tuple(_c + _R @ Vector((sx * 0.17, -0.02, sz * 0.17))), tuple(_c + _R @ Vector((sx * 0.17, -0.44, sz * 0.17))), 0.013, "chrome", 5)
# Litter, the realtor's flyers on the hall floor (kept from the sale).
r = rnd(940)
for kk in range(10):
    x, z = r.uniform(IX0 + 0.3, IX1 - 0.3), r.uniform(IZ0 + 0.3, IZ1 - 0.3)
    if clear_of(SPOTS, x, 0.0, z) and not (19.6 < x < 21.6 and -17.0 < z < -15.9) and not (18.3 < x < 20.0 and -22.9 < z < -20.8) \
            and not (24.6 < x < 25.7 and -23.9 < z < -21.4):
        obox("Flyer", (x, 0.027, z), (0.1, 0.002, 0.14), r.choice(("paper", "white", "sign_red")), yaw=r.uniform(0, 180))
