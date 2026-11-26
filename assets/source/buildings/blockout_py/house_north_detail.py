# THE STINKERSONS, detail pass (Task 6). Run from house_north.py after the blockout pieces (and its
# Task 3P garage remnants) exist (start(..., detail=True)): the collision is final; this paints the
# shells and adds visual-only detail. Godot world coordinates (lib.py). Run down: rust-red
# clapboard gone patchy, shingles missing, a tarp on the roof, a porch with a dim flickering light
# (house_north.tscn), one lit upstairs window, the yard gone to weeds. Names from house_north.py:
# T, EAVE, k (roof pitch), FOOT, TOPX, F2.
CITY.update({
    "plaster_rust": ("plaster", 0.5, (0.86, 0.56, 0.46)),
    "shingle_red": ("boards", 1.0, (0.62, 0.40, 0.38)),
    "plaster_rose": ("plaster", 0.5, (1.0, 0.84, 0.80)),
    "plaster_blue": ("plaster", 0.5, (0.80, 0.88, 1.0)),
})
COLORS.update({
    "trim_white": (0.90, 0.88, 0.80), "tarp": (0.20, 0.38, 0.75), "bed": (0.62, 0.52, 0.72),
    "sheet": (0.90, 0.88, 0.82), "rug": (0.62, 0.30, 0.22), "tv": (0.18, 0.17, 0.16), "tire": (0.10, 0.10, 0.10),
    "void": (0.035, 0.03, 0.03), "stud_raw": (0.86, 0.72, 0.50), "plaster_raw": (0.93, 0.90, 0.84),
})
K = 0.4663  # tan 25 deg
RIDGE_Y = 9.55
IX0, IX1, IZ0, IZ1 = T, 8.0 - T, 24.0 + T, 30.0 - T


def roof_y(z):
    return RIDGE_Y - abs(z - 27.0) * K


def _inside(p):
    return IX0 < p.x < IX1 and IZ0 < p.z < IZ1 and p.y < 9.4


def _inside_wall(y):
    if y < 4.0:
        return "city_wood" if y < 0.9 else "city_plaster_rose"
    return "city_wood" if y < 4.9 else "city_plaster_blue"


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell == "ramp":
        return None  # the visible steps replace the smooth flight
    if base == "WallRail":
        return "city_wood_dark"
    if base.startswith("WallPost"):
        return "trim_white"
    if shell == "wall3":
        if n.y > 0.9:
            return "city_wood_dark"
        if _inside(c + n * 0.05):
            return _inside_wall(c.y)
        return "city_concrete" if c.y < 0.5 else "city_plaster_rust"
    if shell == "inner":
        return "city_wood_dark" if n.y > 0.9 else _inside_wall(c.y)
    if shell == "floor":
        if n.y > 0.9:
            return "city_wood"
        return "city_plaster" if n.y < -0.9 else "city_wood_dark"
    if shell == "roof":
        if n.y > 0.3:
            return "city_shingle_red"
        return "city_wood_dark"
    if shell == "rubble":
        if base == "FloorRubble":  # the slumped garage roof slab: shingles up, its broken deck below
            return "city_shingle_red" if n.y > 0.5 else "city_wood_dark"
        return "rubble"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall3", "inner")]
cut_levels(_walls, (0.5, 0.9, 4.0, 4.9))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("house_north")

WW = WF("z", 0.0, -1)
WE = WF("z", 8.0, 1)
WS = WF("x", 24.0, -1)
WN = WF("x", 30.0, 1)
DOOR = (28.0, 29.4, 0.0, 2.3)
OPEN_W = [(25.0, 26.4, 1.0, 2.4), (28.2, 29.4, 5.0, 6.4)]
OPEN_S = [(5.0, 6.4, 5.0, 6.4)]
HOLE_N = (6.0, 7.5, 4.0, 6.4)
GARAGE = (0.0, 5.2)  # the garage's stubs cover the north wall's foot between these x
# Q3 fix round 1: the street (south) and west faces show the rot too, without a new opening: the
# clapboard torn off in patches down to the lath, the south gutter broken and sagging, the eave
# board snapped, shingles stripped along the south eave, cracks.
# (Q3 fix round 2: the patches are holes through the cladding: dark cavities with the studs
# standing in them, jagged board ends round them, and missing board runs.)
HOLES_S = [(1.3, 3.1, 2.6, 4.4), (6.2, 7.45, 0.8, 2.4), (2.3, 4.2, 5.9, 7.4)]
HOLES_W = [(24.4, 25.9, 3.0, 4.6), (28.6, 29.8, 3.0, 4.5), (25.4, 27.1, 6.5, 7.6)]
RUNS_S = [(0.6, 1.9, 5.2), (4.4, 5.9, 3.4), (5.3, 7.0, 7.1)]
RUNS_W = [(26.8, 28.3, 4.65), (24.3, 25.3, 5.6), (27.2, 29.6, 2.95)]
PATCH_S = HOLES_S + [(a0, a1, y, y + 0.12) for (a0, a1, y) in RUNS_S]
PATCH_W = HOLES_W + [(a0, a1, y, y + 0.12) for (a0, a1, y) in RUNS_W]


def _grow(rects, m=0.12):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _boarded_rects(ax, face):
    return [(a0, a1, y0, y1) for (x_, f, o, a0, a1, y0, y1) in S["boarded"] if x_ == ax and f == face]


# ---------------------------------------------------------------- clapboard, trim, foundation
# Horizontal clapboard lips every 0.3 m (2.5 cm proud), broken round every opening; a few boards
# gone (gaps in the rows); corner boards; the foundation band.
r = rnd(801)
for (W, a0, a1, holes) in ((WW, 24.0, 30.0, [DOOR] + OPEN_W + _boarded_rects("z", 0.0) + PATCH_W),
                           (WE, 24.0, 30.0, _boarded_rects("z", 8.0) + _grow(BREACH_E, 0.38)),
                           (WS, 0.0, 8.0, OPEN_S + _boarded_rects("x", 24.0) + PATCH_S),
                           (WN, 0.0, 8.0, [HOLE_N] + _grow(BREACH_N, 0.38))):
    y = 0.62
    while y < EAVE - 0.2:
        hs = _grow(holes, 0.1)
        if W is WN and y < 4.6:
            hs = hs + [(GARAGE[0] - 0.1, 7.75, 0.0, 4.6)]  # the garage remnants and its torn roof line
        if r.random() < 0.25:
            g = r.uniform(a0 + 0.5, a1 - 1.5)
            hs = hs + [(g, g + r.uniform(0.5, 1.4), y - 0.05, y + 0.1)]
        band(W, a0 + 0.1, a1 - 0.1, y, y + 0.045, 0.022, "city_plaster_rust", hs)
        y += 0.3
    if W is not WN:
        W.box("Foundation", a0 - 0.03, a1 + 0.03, 0.0, 0.5, 0.0, 0.035, "city_concrete")
for (W, a0, a1) in ((WW, 24.0, 30.0), (WE, 24.0, 30.0)):
    # (Q3: the east wall's north corner board stops at the fallen corner's foot.)
    W.box("CornerBoard", a0 - 0.04, a0 + 0.12, 0.5, EAVE - 0.05, 0.0, 0.045, "trim_white")
    W.box("CornerBoard", a1 - 0.12, a1 + 0.04, 0.5, (4.45 if W is WE else EAVE - 0.05), 0.0, 0.045, "trim_white")
WS.box("EaveBoard", -0.04, 3.3, EAVE - 0.22, EAVE - 0.05, 0.0, 0.05, "trim_white")
WS.box("EaveBoard", 4.35, 8.04, EAVE - 0.22, EAVE - 0.05, 0.0, 0.05, "trim_white")
WS.obox("EaveBoardSnapped", 3.62, EAVE - 0.3, 0.03, 0.34, 0.085, 0.025, "trim_white", tilt=-24)  # hangs from its nail at 3.3
band(WN, -0.04, 8.04, EAVE - 0.22, EAVE - 0.05, 0.05, "trim_white", _grow(BREACH_N, 0.05))
# Gables: clapboard narrowing up the triangle, a louvred vent (the east gable only south of the
# break, Q3).
for (W, out) in ((WW, -1), (WE, 1)):
    y = 8.0
    while y < 9.1:
        half = 3.0 * (9.3 - y - 0.045) / 1.4 - 0.15
        hi = 27.0 + half if W is WW else min(27.0 + half, 26.65)
        if half > 0.2 and hi - (27.0 - half) > 0.2:
            W.box("GableBoard", 27.0 - half, hi, y, y + 0.045, 0.0, 0.022, "city_plaster_rust")
        y += 0.3
    if W is WW:
        W.box("GableVent", 26.7, 27.3, 8.45, 8.85, 0.0, 0.03, "trim_white")
        for j in range(4):
            W.box("GableLouvre", 26.75, 27.25, 8.5 + j * 0.09, 8.53 + j * 0.09, 0.03, 0.05, "city_wood_dark")

# ---------------------------------------------------------------- windows and the front door
for i, (a0, a1, y0, y1) in enumerate(OPEN_W):
    window_open(WW, a0, a1, y0, y1, T, 810 + i, frame="trim_white")
    WW.obox("Shutter", a0 - 0.32, (y0 + y1) / 2, 0.06, 0.28, (y1 - y0) / 2 + 0.05, 0.02, "green_paint", tilt=0 if i else 9)
for i, (a0, a1, y0, y1) in enumerate(OPEN_S):
    window_open(WS, a0, a1, y0, y1, T, 815 + i, frame="trim_white")
    WS.obox("Shutter", a1 + 0.32, (y0 + y1) / 2, 0.06, 0.28, (y1 - y0) / 2 + 0.05, 0.02, "green_paint")
LIT = ("z", 8.0, 25.0, 5.0)
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    W = WF(ax, face, out)
    lit = (ax, face, round(a0, 2), round(y0, 2)) == LIT
    board = not (ax == "z" and face == 8.0 and y0 < 4.0)  # the sofa stands under the east window
    window_boarded(W, a0, a1, y0, y1, T, 820 + i, lit=lit, frame="trim_white", board=board)
# Curtains inside the open windows, drawn to the sides (never across the opening).
for (W, a0, a1, y0, y1, mk) in ((WW.inner(T), 25.0, 26.4, 1.0, 2.4, "pink"), (WW.inner(T), 28.2, 29.4, 5.0, 6.4, "bed"),
                                (WS.inner(T), 5.0, 6.4, 5.0, 6.4, "bed")):
    W.box("CurtainRod", a0 - 0.3, a1 + 0.3, y1 + 0.12, y1 + 0.15, 0.06, 0.09, "brass")
    for a in (a0 - 0.26, a1 + 0.24):  # brackets: the rod is held off the wall (Q1 grounding)
        W.box("RodBracket", a, a + 0.02, y1 + 0.11, y1 + 0.16, 0.0, 0.065, "brass")
    W.box("Curtain", a0 - 0.28, a0 - 0.02, y0 - 0.25, y1 + 0.12, 0.07, 0.1, mk)
    W.obox("Curtain", a1 + 0.15, (y0 + y1) / 2, 0.085, 0.13, (y1 - y0) / 2 + 0.15, 0.015, mk, tilt=-6)
doorway(WW, DOOR[0], DOOR[1], 2.3, T, mk="trim_white", step=0.0)
# The doors (Q1 named bug: both stood free in front of the opening, held by nothing and with no
# collision). The front door hangs open inside on its north jamb, square to the wall along the
# hall's north edge (solid: it has collision); the screen door is swung right round on its south
# jamb, flat against the facade, hinges to the architrave.
with clutter("FrontDoor", col=("box", ("FrontDoor",)), separate=False):
    box("FrontDoor", T, T + 1.0, 0.015, 2.25, 29.4, 29.45, "door_red", collide=False)
for y in (0.35, 1.85):
    box("DoorHinge", T - 0.01, T + 0.03, y, y + 0.1, 29.36, 29.47, "brass", collide=False)
    WW.box("ScreenHinge", 27.84, 27.99, y, y + 0.08, 0.02, 0.056, "steel_dk")  # into the architrave (front 3 cm), 9 mm over the door's
WW.box("ScreenDoor", 26.66, 27.86, 0.02, 2.18, 0.035, 0.047, "trim_white")
WW.box("ScreenMesh", 26.78, 27.74, 0.25, 1.95, 0.047, 0.055, "steel_dk")
WW.box("HouseNo", 29.55, 29.85, 1.7, 1.9, 0.0, 0.015, "brass")
# Porch: plank deck (5 cm), white posts with capitals, a fallen rail, the lamp, a rocking chair.
box("PorchDeck", -1.2, 0.0, 0.0, 0.05, 24.5, 29.5, "city_wood", collide=False)
for (z0, z1) in ((24.6, 24.8), (29.2, 29.4)):
    box("PostCap", -1.15, -0.85, 2.45, 2.6, z0 - 0.05, z1 + 0.05, "trim_white", collide=False)
    box("PostFoot", -1.13, -0.87, 0.05, 0.2, z0 - 0.03, z1 + 0.03, "trim_white", collide=False)
obox("FallenRail", (-0.85, 0.09, 26.3), (0.04, 0.04, 1.2), "trim_white", yaw=8)
for k in range(5):
    obox("FallenBaluster", (-0.95 + 0.06 * k, 0.07, 25.6 + 0.35 * k), (0.02, 0.02, 0.3), "trim_white", yaw=60 + 20 * k)
box("PorchFascia", -1.25, 0.0, 2.55, 2.8, 24.45, 24.5, "trim_white", collide=False)
box("PorchFascia", -1.25, 0.0, 2.55, 2.8, 29.5, 29.55, "trim_white", collide=False)
# (Q3 fix round 2: the fascia follows the sagging roof; the gutter has come off at the break, one
# length hanging to the deck.)
for (za, ya, zb, yb) in PORCH_SAG:
    hull("PorchFascia", [(x, y, z) for x in (-1.25, -1.2) for (z, yt) in ((za, ya), (zb, yb)) for y in (yt, yt - 0.25)], "trim_white", collide=False)
tube("PorchGutter", (-1.31, 2.62, 24.5), (-1.31, 2.29, 26.9), 0.06, "pipe", 6)
tube("PorchGutter", (-1.31, 2.34, 27.1), (-1.75, 0.06, 27.9), 0.06, "pipe", 6)
tube("PorchGutter", (-1.31, 2.42, 28.0), (-1.31, 2.62, 29.5), 0.06, "pipe", 6)
WW.box("PorchLamp", 27.45, 27.75, 1.83, 2.18, 0.0, 0.12, "brass")
WW.box("PorchLampGlass", 27.5, 27.7, 1.88, 2.1, 0.12, 0.17, "bulb")
with clutter("Rocker", col=("hull", None), separate=False):  # solid (Q1 solid_look)
    obox("RockerSeat", (-0.6, 0.45, 25.2), (0.25, 0.03, 0.25), "city_paintwood_red", yaw=20)
    obox("RockerBack", (-0.4, 0.75, 25.12), (0.03, 0.3, 0.25), "city_paintwood_red", yaw=20, roll=-10)
    for dz in (-0.22, 0.22):
        obox("Rocker", (-0.6, 0.1, 25.2 + dz), (0.32, 0.03, 0.02), "city_paintwood_red", yaw=20)
        obox("RockerLeg", (-0.6, 0.27, 25.2 + dz), (0.02, 0.18, 0.02), "city_wood_dark", yaw=20)
# Mail slot, wind chime, dropped boots: the people who lived here.
obox("Boot", (-0.25, 0.12, 27.6), (0.13, 0.07, 0.05), "city_wood_dark", yaw=15)
obox("Boot", (-0.3, 0.05, 27.85), (0.13, 0.05, 0.05), "city_wood_dark", yaw=80, roll=90)

# ---------------------------------------------------------------- roof
# Ridge cap, eave gutters, downpipes, missing shingles, a blue tarp over a hole, moss.
box("RidgeCap", -0.32, 8.32, RIDGE_Y - 0.03, RIDGE_Y + 0.06, 26.88, 27.12, "city_wood_dark", collide=False)
for (z, s) in ((23.7, -1), (30.3, 1)):
    yz = roof_y(z) - 0.25
    # (Q3: the north gutter ends at the fallen corner; its torn length hangs from the last bracket.)
    if s < 0:  # (Q3 fix round 1: the south gutter is broken, its middle sagging off the brackets.)
        box("Gutter", -0.35, 3.0, yz - 0.12, yz + 0.02, z - 0.12, z, "pipe", collide=False)
        box("Gutter", 4.7, 8.35, yz - 0.12, yz + 0.02, z - 0.12, z, "pipe", collide=False)
        tube("GutterSag", (2.98, yz - 0.05, z - 0.06), (3.85, yz - 0.75, z - 0.14), 0.06, "pipe", 6)
        tube("GutterSag", (3.85, yz - 0.75, z - 0.14), (4.72, yz - 0.05, z - 0.06), 0.06, "pipe", 6)
        continue
    box("Gutter", -0.35, 8.35 if s < 0 else 5.6, yz - 0.12, yz + 0.02, z + s * 0.0 - (0.12 if s < 0 else 0.0), z + (0.12 if s > 0 else 0.0), "pipe", collide=False)
_gy = roof_y(30.3) - 0.25
tube("GutterTorn", (5.5, _gy - 0.05, 30.36), (6.2, _gy - 1.7, 30.5), 0.06, "pipe", 6)
for (W, a) in ((WS, 0.25), (WS, 7.75)):
    W.tube("Pipe", (a, EAVE, 0.3), (a, 0.25, 0.12), 0.05, "pipe")
    W.tube("Pipe", (a, 0.25, 0.12), (a, 0.06, 0.3), 0.05, "pipe")
ang = math.degrees(math.atan(K))


def in_roof_hole(x, z, m=0.4):
    return any(h[0] - m < x < h[1] + m and h[2] - m < z < h[3] + m for hs in ROOF_HOLES.values() for h in hs)


def on_roof(base, x, z, hx, hz, mk, lift=0.008, yaw=0.0):
    """A thin patch on the roof slope at (x, z): its half sizes along the ridge (x) and down the
    slope (z), `lift` over the shingles along the slope's normal."""
    s = 1.0 if z > 27.0 else -1.0
    n = Vector((0.0, math.cos(math.radians(ang)), s * math.sin(math.radians(ang))))
    c = Vector((x, roof_y(z), z)) + n * (lift + 0.004)
    obox(base, tuple(c), (hx, 0.004, hz / math.cos(math.radians(ang))), mk, pitch=s * ang, yaw=yaw)


# Q3 fix round 1: shingles stripped off along the south eave over the broken gutter.
for (x, z, hx, hz) in ((3.2, 24.25, 0.4, 0.22), (4.05, 24.4, 0.3, 0.3), (4.6, 24.2, 0.2, 0.16)):
    on_roof("ShingleGap", x, z, hx, hz, "city_wood_dark", lift=0.016)
r = rnd(830)
for k in range(9):
    x, z = r.uniform(0.3, 7.7), r.choice((r.uniform(24.2, 26.5), r.uniform(27.5, 29.8)))
    hx, hz = r.uniform(0.15, 0.35), r.uniform(0.1, 0.2)
    if not in_roof_hole(x, z):
        on_roof("ShingleGap", x, z, hx, hz, "city_wood_dark")
for k in range(6):
    x, z = r.uniform(0.3, 7.7), r.uniform(24.0, 24.9) if k % 2 else r.uniform(29.1, 30.0)
    hx, hz = r.uniform(0.2, 0.5), r.uniform(0.15, 0.3)
    if not in_roof_hole(x, z, 0.6):
        on_roof("Moss", x, z, hx, hz, "moss", lift=0.016)
on_roof("Tarp", 2.6, 25.6, 0.9, 0.7, "tarp", lift=0.03)
for (x, z) in ((1.75, 26.25), (3.45, 26.25), (1.75, 24.95), (3.45, 24.95)):
    on_roof("TarpBrick", x, z, 0.11, 0.06, "brick", lift=0.05)
# Clutter (R23): the chimney stack, the vent stack, the TV antenna, yard junk. The chimney stands on
# the north slope (task CC: on the south slope its solid top saw SpawnA, 5 m off the east gable,
# over the roof; here the house hides it and SpawnD is over 20 m away).
with clutter("Chimney", col=("hull", ("Chimney", "ChimneyBand", "ChimneyCap"))):  # solid (task CC); the pot is small
    x0, x1, z0, z1 = 3.6, 4.4, 28.6, 29.4
    yb = roof_y(z1) - 0.3  # the slope's low side
    box("Chimney", x0, x1, yb, 10.7, z0, z1, "city_brick", collide=False)
    box("ChimneyBand", x0 - 0.05, x1 + 0.05, 10.25, 10.4, z0 - 0.05, z1 + 0.05, "city_concrete", collide=False)
    box("ChimneyCap", x0 - 0.08, x1 + 0.08, 10.7, 10.82, z0 - 0.08, z1 + 0.08, "city_concrete", collide=False)
    tube("ChimneyPot", (4.0, 10.82, 29.0), (4.0, 11.1, 29.0), 0.12, "terracotta" if "terracotta" in COLORS else "rust", 8)
# The vent stack stands at the north slope's east end (task CC fix round 1: at x 2 its solid top saw
# SpawnD 18 m off past the west gable; here the house hides SpawnA and SpawnD is over 20 m away).
VSX, VSZ = 5.0, 28.45  # (Q3: x 6.5 is in the fallen corner's roof hole; here the house still hides SpawnA)
with clutter("VentStack", col=("hull", ("VentStack",))):
    tube("VentStack", (VSX, roof_y(VSZ) - 0.1, VSZ), (VSX, roof_y(VSZ) + 0.55, VSZ), 0.06, "steel_dk", 8)
    box("VentFlashing", VSX - 0.15, VSX + 0.15, roof_y(VSZ) - 0.02, roof_y(VSZ) + 0.04, VSZ - 0.15, VSZ + 0.15, "rust", collide=False)
with clutter("Antenna", col=("hull", ("AntennaMast",))):  # the mast only: the rods are cable-thin
    tube("AntennaMast", (0.6, RIDGE_Y, 27.0), (0.6, RIDGE_Y + 1.6, 27.0), 0.025, "steel", 6)
    for (y, L) in ((RIDGE_Y + 1.5, 0.9), (RIDGE_Y + 1.25, 0.7), (RIDGE_Y + 1.0, 0.5)):
        obox("AntennaRod", (0.6, y, 27.0), (0.015, 0.015, L), "steel", yaw=12, roll=4)
    # Bent down from the mast at RIDGE_Y + 0.95 (Q1 grounding: it hung 6 cm off the mast).
    obox("AntennaBent", (0.823, RIDGE_Y + 0.75, 27.265), (0.012, 0.012, 0.4), "steel", yaw=40, pitch=30)

tube("AntennaWire", (0.6, RIDGE_Y + 0.4, 27.0), (0.1, EAVE - 0.3, 24.0), 0.006, "black", 3)
obox("ChimneyBrickLoose", (4.35, roof_y(28.3) + 0.06, 28.3), (0.11, 0.035, 0.055), "brick", yaw=30, pitch=ang)

# ---------------------------------------------------------------- the fallen corner (Q3)
# The upper storey's north-east corner has come down onto the garage wreck: both walls stepped down
# to 4.6 m, the north slope and the east gable's north half gone over it. Round the break the
# clapboard is torn back to the lath (outside) and the plaster to the lath (inside), studs stand
# snapped in the gap, broken lumps lie on the stub tops, rafters jut from the roof's torn edges, and
# the wreck lies on floor 2 and in the yard under it. Two more chunks have caved: over the
# stairwell and on the south slope by the tarp, rafters broken across them.


def _clip(rects, lo, hi):
    out = []
    for (a0, a1, y0, y1, ol, orr) in rects:
        b0, b1 = max(a0, lo), min(a1, hi)
        if b1 - b0 > 0.03:
            out.append((b0, b1, y0, y1, ol and b0 == a0, orr and b1 == a1))
    return out


for (W, br, lo, hi, sd, yf) in ((WE, BREACH_E, 24.05, 29.98, 870, 4.25), (WN, BREACH_N, 0.05, 7.98, 875, 4.85)):
    ragged_breach(W, _clip(ragged_rects(br, sd, ext=(0.15, 0.38), top_rows=(0, 0), y_from=yf), lo, hi), sd, "lath", "city_plaster_rust")
    ragged_breach(W.inner(T), _clip(ragged_rects(br, sd + 1, ext=(0.1, 0.3), top_rows=(0, 0), y_from=yf - 0.1), lo + T, hi - T),
                  sd + 1, "lath", "city_plaster_blue")
# Snapped studs standing in the gap on the stub tops, broken lumps along the stubs.
r = rnd(880)
for (x, z, h, yw, y0) in ((7.85, 28.7, 0.75, 90, 5.2), (7.85, 29.3, 1.0, 90, 5.2), (7.78, 29.85, 0.6, 0, 4.6)):
    obox("Stud", (x, y0 + h / 2, z), (0.025, h / 2, 0.045), "city_wood", yaw=yw, roll=r.uniform(-4, 4))
    obox("StudSnap", (x, y0 + h + 0.04, z), (0.022, 0.05, 0.04), "city_wood", yaw=yw, roll=r.uniform(20, 40))
for i, (x, z, y) in enumerate(((7.85, 28.6, 5.2), (7.85, 29.1, 5.2), (7.85, 29.55, 5.2), (7.75, 29.85, 4.6))):
    blob("BrokenTop", (x, y, z), 0.16, "plaster_scar", 881 + i, squash=0.45)
for i, (x, z) in enumerate(((5.4, 29.85), (5.85, 29.85))):
    blob("BrokenTop", (x, 6.0, z), 0.15, "plaster_scar", 888 + i, squash=0.45)
# Q3 fix round 1: every stub top is a crest (lib.CREST, no foothold); along each one the wall's
# brick nogging lies broken open in lumps, and bent steel strapping rods stick up out of it.
r = rnd(1880)
for (ax, c, crests) in (("z", 7.85, [(28.4, 30.0, 5.2), (27.6, 28.4, 6.2), (26.8, 27.6, 7.3)]),
                        ("x", 29.85, [(7.5, 8.0, 4.6), (5.2, 6.0, 6.0)])):
    for (a0, a1, top) in crests:
        a = a0 + 0.1
        while a < a1 - 0.08:
            p = (c + r.uniform(-0.04, 0.04), top - 0.05, a) if ax == "z" else (a, top - 0.05, c + r.uniform(-0.04, 0.04))
            blob("CrestBrick", p, r.uniform(0.07, 0.1), r.choice(("brick", "brick_dk", "plaster_scar")), r.randint(0, 99999), squash=0.7)
            a += r.uniform(0.18, 0.26)
        for k in range(2 if a1 - a0 > 1.0 else 1):
            a = a0 + (a1 - a0) * (0.3 + 0.4 * k) + r.uniform(-0.08, 0.08)
            h, bend, side = r.uniform(0.25, 0.4), r.uniform(0.12, 0.22), r.choice((-1, 1))
            if ax == "z":
                p0, p1 = (c, top - 0.18, a), (c + r.uniform(-0.03, 0.03), top + h, a + side * 0.04)
                p2 = (p1[0] + r.uniform(-0.08, 0.08), p1[1] + 0.03, p1[2] + side * bend)
            else:
                p0, p1 = (a, top - 0.18, c), (a + side * 0.04, top + h, c + r.uniform(-0.03, 0.03))
                p2 = (p1[0] + side * bend, p1[1] + 0.03, p1[2] + r.uniform(-0.08, 0.08))
            tube("Rebar", p0, p1, 0.014, "steel_dk", 5)
            tube("Rebar", p1, p2, 0.014, "steel_dk", 5)
# The street and west faces (Q3 fix round 2): holes through the cladding into the dark wall void,
# the studs and a noggin standing in them (some snapped), jagged board ends round each hole, torn
# pale plaster at its lip; missing board runs with a board hanging off one nail; cracks.


def cavity(W, a0, a1, y0, y1, sd):
    r = rnd(sd)
    rows = []
    y = y0
    while y < y1 - 0.06:
        h = min(0.12, y1 - y)
        t = abs((y + h / 2 - (y0 + y1) / 2) / ((y1 - y0) / 2))
        ins = (a1 - a0) * 0.2 * t ** 1.5  # a ragged, not an oval, outline: whole-board steps
        jl, jr = r.choice((0.0, 0.1, 0.1, 0.2, 0.35)), r.choice((0.0, 0.1, 0.1, 0.2, 0.35))
        if a1 - ins - jr - (a0 + ins + jl) > 0.3:
            rows.append((a0 + ins + jl, a1 - ins - jr, y, y + h))
        y += h
    clear = []  # per row, the span between its board ends (studs and noggin stay inside it)
    for (l, rr, ya, yb) in rows:
        W.box("Void", l, rr, ya, yb, 0.0, 0.004, "void")
        juts = []
        W.box("PlasterTorn", l - 0.07, l, ya, yb, 0.0, 0.006, "plaster_raw")
        W.box("PlasterTorn", rr, rr + 0.07, ya, yb, 0.0, 0.006, "plaster_raw")
        for (end, sgn) in ((l, 1), (rr, -1)):  # a board end, broken off at its own length
            jut = min(r.uniform(0.02, 0.2), (rr - l) / 2 - 0.03)
            juts.append(jut)
            q0, q1 = (end - 0.12, end + jut) if sgn > 0 else (end - jut, end + 0.12)
            W.box("BoardEnd", q0, q1, ya + 0.008, yb - 0.008, 0.009, 0.038, r.choice(("trim_white", "city_plaster_rust")))
            if r.random() < 0.0:  # (splinters dropped: they chased the studs in the zf pass)
                W.obox("BoardSplinter", end + sgn * (jut + 0.04), (ya + yb) / 2, 0.024, 0.06, 0.012, 0.008, "stud_raw", tilt=r.uniform(-30, 30))
        clear.append((l + juts[0] + 0.12, rr - juts[1] - 0.12, ya, yb))
    # Studs every 0.4 m along the wall, standing in the hole over the rows wide enough for them.
    k0 = int(math.ceil(a0 / 0.4))
    for k in range(k0, int(a1 / 0.4) + 1):
        a = k * 0.4
        runs, cur = [], []
        for (l, rr, ya, yb) in clear:  # the longest run of consecutive rows clear at a
            if l < a - 0.04 and rr > a + 0.04:
                cur.append((ya, yb))
            elif cur:
                runs.append(cur)
                cur = []
        if cur:
            runs.append(cur)
        if not runs:
            continue
        span = max(runs, key=len)
        ya, yb = span[0][0], span[-1][1]
        if r.random() < 0.35 and yb - ya > 0.5:  # snapped: a short stub and its broken end
            yb = ya + (yb - ya) * r.uniform(0.4, 0.7)
            W.obox("StudSnap", a, yb + 0.03, 0.03, 0.025, 0.05, 0.022, "stud_raw", tilt=r.uniform(15, 35))
        W.box("Stud", a - 0.025, a + 0.025, ya, yb, 0.0055, 0.06, "stud_raw")
    mid = clear[len(clear) // 2]
    if mid[1] - mid[0] > 0.6:
        W.box("Noggin", mid[0] + 0.05, mid[1] - 0.05, mid[2] + 0.02, mid[2] + 0.07, 0.008, 0.045, "stud_raw")


def missing_run(W, a0, a1, y, sd):
    r = rnd(sd)
    W.box("Void", a0, a1, y, y + 0.12, 0.0, 0.004, "void")
    for (q0, q1) in ((a0 - 0.1, a0 + r.uniform(0.02, 0.12)), (a1 - r.uniform(0.02, 0.12), a1 + 0.1)):
        W.box("BoardEnd", q0, q1, y + 0.008, y + 0.112, 0.009, 0.038, "city_plaster_rust")
    # the board that was there, hanging off one nail at its end, its far end down the wall
    L = min(1.1, a1 - a0)
    ang = r.uniform(25, 40)
    c = a0 + 0.06 + L / 2 * math.cos(math.radians(ang))
    W.obox("BoardHanging", c, y + 0.06 - L / 2 * math.sin(math.radians(ang)), 0.058, L / 2, 0.055, 0.014, "trim_white", tilt=-ang)


for (W, holes, runs, sd) in ((WS, HOLES_S, RUNS_S, 1900), (WW, HOLES_W, RUNS_W, 1910)):
    for j, h in enumerate(holes):
        cavity(W, *h, sd + j)
    for j, (a0, a1, y) in enumerate(runs):
        missing_run(W, a0, a1, y, sd + 5 + j)
    W.decal("Cracks", holes[0][1] + 0.1, holes[0][1] + 0.7, holes[0][2] + 0.2, holes[0][3] + 0.5, "city_cracks", d=0.03)
# Debris at the foot of both faces: plaster and brick chunks, fallen boards flat on the ground.
r = rnd(1930)
for (c, rad, n) in (((1.8, 0.0, 23.55), 0.45, 7), ((6.6, 0.0, 23.6), 0.4, 6), ((-0.45, 0.05, 25.0), 0.3, 5), ((-0.4, 0.05, 29.0), 0.3, 5)):
    _rubble(c, rad, r.randint(0, 9999), n, 0.16, "plaster_raw", 3)
for k in range(7):
    x, z = (r.uniform(0.6, 7.2), r.uniform(23.1, 23.7)) if k < 4 else (r.uniform(-1.0, -0.3), r.uniform(25.3, 28.8))
    y0 = 0.0 if k < 4 else 0.05
    obox("FallenBoard", (x, y0 + 0.011 + 0.002 * k, z), (r.uniform(0.35, 0.6), 0.011, 0.055), r.choice(("trim_white", "city_plaster_rust")), yaw=r.uniform(-40, 40) + (0 if k < 4 else 90))
# Loose boards leaning on the walls: foot on the ground 0.45 m out, top against the face.
for (W, a, top, mk) in ((WS, 4.75, 1.55, "trim_white"), (WS, 5.2, 1.3, "city_plaster_rust"), (WW, 24.25, 1.45, "trim_white")):
    pts = []
    for (y, d) in ((0.0, 0.45), (top, 0.0)):
        for da in (-0.06, 0.06):
            for dd in (0.0, 0.028):
                pts.append(W.P(a + da + (0.04 if y > 0 else 0.0), y, d + dd))
    hull("BoardLeaning", pts, mk, collide=False)


def under_roof(base, x, za, zb, hx, hy, mk):
    """A rafter (or batten) under the roof slope along z from za to zb at x, its top on the slab's
    underside."""
    zm = (za + zb) / 2
    s_ = 1.0 if zm > 27.0 else -1.0
    n = Vector((0.0, math.cos(math.radians(ang)), s_ * math.sin(math.radians(ang))))
    c = Vector((x, roof_y(zm) - 0.25, zm)) - n * (hy + 0.002)
    hz = abs(zb - za) / 2 / math.cos(math.radians(ang))
    return obox(base, tuple(c), (hx, hy, hz), mk, pitch=s_ * ang)


# Rafters jutting from the torn edges into the holes (each one under the slab it hangs from).
for (x, L) in ((5.95, 0.8), (6.55, 0.4), (7.75, 0.3)):
    under_roof("RafterBroken", x, 27.6, 28.2 + L, 0.03, 0.06, "city_wood_dark")
_hi = (7.15, roof_y(27.5) - 0.25 - 0.045, 27.5)  # one snapped and sagging into the room
tube("RafterBroken", _hi, (7.15, _hi[1] - 1.0, 28.9), 0.04, "city_wood_dark", 4)
for (z0, z1) in ((28.4, 29.0), (29.4, 30.0)):  # batten ends along the side edge at x 5.6
    under_roof("RafterBroken", 5.45, z0, z1, 0.03, 0.05, "city_wood_dark")
for (x, za, zb) in ((1.55, 27.45, 28.2), (2.2, 27.45, 27.95), (1.55, 29.4, 28.75), (2.2, 29.4, 28.4),
                    (5.7, 25.8, 25.1), (6.3, 25.8, 25.35), (5.7, 23.95, 24.7)):
    under_roof("RafterBroken", x, za, zb, 0.03, 0.06, "city_wood_dark")
r = rnd(890)
for k in range(8):  # torn shingles curling over the holes' edges
    if k < 3:
        x, z = 5.52, r.uniform(28.4, 30.1)
    elif k < 6:
        x, z = r.uniform(1.3, 2.5), 27.72 if k % 2 else 29.08
    else:
        x, z = r.uniform(5.5, 6.5), 25.48 if k % 2 else 24.22
    on_roof("ShingleTorn", x, z, 0.14, 0.09, "city_shingle_red", lift=0.012, yaw=r.uniform(-25, 25))
# The wreck: a low heap on floor 2 in the corner (clear of the garage route's walk in) and one in the
# yard under it, broken clapboard, lath and studs, a slab of shingled roof face down in the yard
# (flat: under 6 cm, walk-over).
rubble((7.3, 4.0, 27.3), 0.32, 891, n=6, h=0.24, bricks=0, mk="plaster_scar")
rubble((8.85, 0.0, 29.0), 0.55, 892, n=8, h=0.28, bricks=3, mk="plaster_scar")
r = rnd(893)
for k in range(5):
    obox("FallenBoard", (r.uniform(4.8, 5.6), 4.0 + 0.012 + 0.003 * (k % 3), r.uniform(28.0, 29.3)), (r.uniform(0.3, 0.6), 0.011, 0.06),
         r.choice(("city_plaster_rust", "city_wood_dark", "city_wood")), yaw=r.uniform(0, 180))
for k in range(7):
    obox("FallenBoard", (r.uniform(8.35, 9.5), 0.012 + 0.003 * (k % 3), r.uniform(27.3, 30.0)), (r.uniform(0.4, 0.9), 0.011, 0.06),
         r.choice(("city_plaster_rust", "city_wood_dark", "trim_white")), yaw=r.uniform(0, 180))
obox("RoofChunk", (9.5, 0.03, 31.2), (0.55, 0.025, 0.75), "city_wood_dark", yaw=-14)
for i in range(4):
    q = Vector((9.5, 0.058, 31.2)) + _rot(-14.0) @ Vector((0.0, 0.0, -0.45 + i * 0.3))
    obox("RoofChunkShingle", tuple(q), (0.5, 0.003, 0.13), "city_shingle_red", yaw=-14)
WE.decal("Cracks", 26.0, 27.4, 3.0, 4.4, "city_cracks", d=0.03)
WN.decal("Cracks", 4.0, 5.6, 4.8, 5.8, "city_cracks", d=0.03)

# ---------------------------------------------------------------- yard: weeds, a tire, a trash can
r = rnd(840)
for k in range(28):
    side = r.random()
    if side < 0.35:
        x, z = r.uniform(-1.0, 8.4), r.uniform(22.8, 23.9)
    elif side < 0.7:
        x, z = r.uniform(8.1, 9.0), r.uniform(23.0, 33.0)
    else:
        x, z = r.uniform(-1.4, -0.1), r.choice((r.uniform(22.8, 24.4), r.uniform(29.6, 30.2)))
    tuft("Grass", (x, 0.0, z), r.uniform(0.3, 0.7), r.randint(0, 99999))
for (W, a0, a1, s) in ((WS, 0.0, 8.0, 841), (WE, 24.0, 30.0, 842), (WW, 24.0, 24.5, 843)):
    weeds_along(W, a0, a1, s, n=6)
vine(WE, 29.4, 0.1, 6.5, 844, spread=0.9)
vine(WS, 0.5, 0.1, 5.0, 845, spread=0.8)
with clutter("YardTire", col=("hull", ("Tire",))):
    tube("Tire", (8.6, 0.0, 24.6), (8.6, 0.22, 24.6), 0.34, "tire", 12)
    tube("TireHole", (8.6, 0.221, 24.6), (8.6, 0.225, 24.6), 0.18, "dirt", 10)
# The tipped can lies in the front yard against the south wall (task CC fix round 1: by the SE corner
# its 0.5 m top saw SpawnA 3.5 m off; here the house hides SpawnA and SpawnD is over 20 m away).
with clutter("YardCan", col=("hull", ("TrashCan",))):  # the can; its lid lies flat (walk-through)
    obox("TrashCan", (4.5, 0.3, 23.55), (0.24, 0.3, 0.24), "steel", roll=88, yaw=30)
    obox("TrashLid", (4.95, 0.045, 23.1), (0.26, 0.02, 0.26), "steel", yaw=10)
r = rnd(846)
for k in range(8):
    obox("Trash", (r.uniform(8.6, 9.5), 0.012, r.uniform(22.6, 23.6)), (r.uniform(0.04, 0.1), 0.004, r.uniform(0.04, 0.1)), r.choice(("paper", "cardboard", "white")), yaw=r.uniform(0, 180))
# ---------------------------------------------------------------- the garage roof slab (the ramp)
# The route ramp is the garage roof that slumped off the house: shingle courses on it (some torn
# off down to the sheathing boards), shingles curling at the edges, snapped rafters jutting from
# its sides, bricks and plaster from the house wall lying on it, tar paper hanging off the foot.
# All of it a few cm proud of the walk surface (visual only; the collision is the Task 3P ramp).
# The blockout's stand-in slab (a 14 cm grey box over the ramp, its grey shingle bars and torn
# edge pieces) goes: this layer replaces it, on the ramp's own surface where the feet are. Its
# rafters go too (Q1 grounding: set under the removed slab, they hung in the air off its north
# edge); the RafterStubs below are this layer's.
for _o in [o for o in bpy.data.objects if o.name.split(".")[0].split("_")[0] in ("Slab", "Shingles", "SlabBroken", "Rafter")]:
    bpy.data.objects.remove(_o)
SL_TH = math.atan2(F2, TOPX - FOOT)
SL_DEG = math.degrees(SL_TH)


def on_slab(x, z, h):
    """A point on the slab's walk surface at x (along the slope) and z, h out along its normal."""
    return (x - h * math.sin(SL_TH), F2 * (x - FOOT) / (TOPX - FOOT) + h * math.cos(SL_TH), z)


r = rnd(850)
run = (TOPX - FOOT) / math.cos(SL_TH)
row = 0.3  # shingle course, along the slope
k = 0
s_ = 0.15
while s_ < run - 0.25:
    x = FOOT + (s_ + row / 2) * math.cos(SL_TH)
    z = LANE0 + 0.02 + (0.2 if k % 2 else 0.0) * r.random()
    while z < LANE1 - 0.1:
        w = r.uniform(0.3, 0.9)
        z1 = min(z + w, LANE1 - 0.02)
        if r.random() < 0.18:  # torn off: the sheathing boards show
            obox("Sheathing", on_slab(x, (z + z1) / 2, 0.01), (row / 2, 0.002, (z1 - z) / 2), "city_boards", roll=SL_DEG)
        else:
            obox("ShingleRow", on_slab(x, (z + z1) / 2, 0.022), (row / 2 - 0.01, 0.008, (z1 - z) / 2 - 0.01), "city_shingle_red", roll=SL_DEG)
        z = z1 + 0.02
    s_ += row
    k += 1
for (zc, sgn) in ((LANE0 - 0.03, -1), (LANE1 + 0.03, 1)):  # curled shingles hanging over the side edges
    for i in range(7):
        x = FOOT + r.uniform(0.3, run - 0.4) * math.cos(SL_TH)
        obox("ShingleCurl", on_slab(x, zc, 0.015), (0.14, 0.006, 0.09), "city_shingle_red", roll=SL_DEG, pitch=sgn * r.uniform(14, 30))
for (zc, sgn) in ((LANE0 - 0.03, -1), (LANE1 + 0.03, 1)):  # snapped rafters jutting from the slab's sides (1 cm in)
    for i in range(3):
        x = FOOT + (0.8 + i * r.uniform(1.4, 1.9)) * math.cos(SL_TH)
        p0 = on_slab(x, zc, -0.06)
        tube("RafterStub", p0, (p0[0] + r.uniform(-0.2, 0.2), p0[1] + r.uniform(0.25, 0.5), p0[2] + sgn * r.uniform(0.15, 0.35)), 0.04, "city_wood_dark", 4)
for i in range(9):  # bricks and plaster lumps from the house wall, along the slab's edges
    x = FOOT + r.uniform(0.4, run - 0.5) * math.cos(SL_TH)
    z = r.choice((LANE0 + r.uniform(0.08, 0.3), LANE1 - r.uniform(0.08, 0.3)))
    if r.random() < 0.6:
        obox("SlabBrick", on_slab(x, z, 0.065), (0.11, 0.032, 0.055), r.choice(("brick", "brick_dk")), roll=SL_DEG, yaw=r.uniform(-40, 40))
    else:
        blob("SlabLump", on_slab(x, z, 0.03), r.uniform(0.07, 0.12), r.choice(("plaster_scar", "rubble")), 860 + i, squash=0.5)
# Tar paper torn loose at the foot, draped over the slab's broken lip.
obox("TarPaper", on_slab(FOOT + 0.15, (LANE0 + LANE1) / 2 + 0.4, 0.036), (0.25, 0.003, 0.5), "black", roll=SL_DEG - 25,
     pivot=on_slab(FOOT + 0.35, (LANE0 + LANE1) / 2, 0.036))
# The garage heap gets more chunks, weeds and a lost bicycle wheel (low, outside the route lane).
rubble((3.0, 0.0, 33.0), 0.6, 847, n=6, h=0.25, bricks=4)
tube("BikeWheel", (6.2, 0.06, 33.4), (6.2, 0.1, 33.4), 0.32, "steel_dk", 14)

# ---------------------------------------------------------------- inside
box("FloorPlate", IX0, IX1, 0.0, 0.015, IZ0, IZ1, "city_wood", collide=False)
stairs("x", 27.7, 30.0 - T, 1.3, 6.3, 0.0, 4.0, mk="city_wood", nose="city_wood_dark")
n_bal = 10
for j in range(n_bal + 1):  # handrail and balusters along the open (south) side of the flight
    x = 1.4 + j * (4.8 / n_bal)
    yt = 4.0 * (x - 1.3) / 5.0
    tube("Baluster", (x, yt + 0.12, 27.76), (x, yt + 0.9, 27.76), 0.016, "trim_white", 5)
tube("StairRail", (1.4, 0.95, 27.76), (6.2, 0.95 + 4.0 * 4.8 / 5.0, 27.76), 0.03, "city_wood_dark", 6)
box("RailCap", 1.25, 6.35, 5.0, 5.05, 27.57, 27.73, "city_wood_dark", collide=False)
# Skirting in every room (both storeys), broken at the doors and openings.
for y in (0.015, 4.0):
    for (W, a0, a1, holes) in ((WF("z", IX0, 1), IZ0, IZ1, [(DOOR[0], DOOR[1], 0, 1)] if y < 1 else []),
                               (WF("z", IX1, -1), IZ0, IZ1, []), (WF("x", IZ0, 1), IX0, IX1, []),
                               (WF("x", IZ1, -1), IX0, IX1, [(1.2, 6.4, 0, 9)] + ([(5.9, 7.6, 0, 9)] if y > 1 else []))):
        band(W, a0 + 0.02, a1 - 0.02, y, y + 0.12, 0.02, "city_wood_dark", [(h[0], h[1], -1, 99) for h in holes])
# Ceiling lights: a dead bowl fitting per room downstairs, bare bulbs upstairs.
# (Q1 grounding: the third hung over the stairwell, under no ceiling; the bulbs hung clear of the
# collar ties: each one's flex now drops from a tie.)
for (x, z) in ((1.75, 25.45), (5.6, 25.45), (7.0, 28.85)):
    box("CeilRose", x - 0.08, x + 0.08, 3.66, 3.7, z - 0.08, z + 0.08, "trim_white", collide=False)
    ball("Bowl", (x, 3.55, z), 0.17, "bulb_dead", rings=3, sides=10)
for (x, z) in ((2.5, 25.45), (5.7, 25.45)):
    tube("Flex", (x, 7.76, z), (x, 7.0, z), 0.008, "black", 4)
    ball("Bulb", (x, 6.95, z), 0.05, "bulb_dead", rings=3, sides=8)
for x in (0.9, 2.5, 4.1, 5.7, 7.3):  # collar ties under the roof
    # (Q3: the two under the fallen corner are snapped off where the roof went, their ends sagging;
    # the one under the caved chunk over the stairwell is broken there too.)
    z1 = 27.95 if x > 5.0 else (27.75 if x == 2.5 else IZ1)
    box("Collar", x - 0.05, x + 0.05, 7.75, 7.9, IZ0, z1, "city_wood_dark", collide=False)
    if z1 < IZ1:
        obox("CollarSnap", (x, 7.7, z1 + 0.22), (0.045, 0.07, 0.25), "city_wood_dark", pitch=20, pivot=(x, 7.82, z1))
box("Collar", 2.45, 2.55, 7.75, 7.9, 29.05, IZ1, "city_wood_dark", collide=False)
# Kitchen: wall cabinets over the counter, a calendar; living: the TV on its stand, a rug,
# pictures; upstairs: the bed, a peeling wall.
Wks = WF("x", IZ0, 1)
# Solid at head height over the counter (Q1 solid_look): the carcass has collision. The end
# door is gone (it floated inside the carcass): its dark inside shows.
with clutter("WallCab", col=("box", ("WallCab",)), separate=False):
    Wks.box("WallCab", 0.4, 2.85, 1.55, 2.25, 0.0, 0.34, "city_wood")
for a in (0.4, 1.0, 1.65):
    Wks.box("CabDoor", a + 0.03, a + 0.57, 1.6, 2.2, 0.34, 0.36, "cream")
Wks.box("CabInside", 2.28, 2.82, 1.63, 2.17, 0.34, 0.346, "dark")  # the end door is gone
WF("z", 3.2, -1).box("Calendar", 24.45, 24.8, 1.3, 1.75, 0.0, 0.008, "paper")
Wtv = WF("z", 3.5, 1)
# Solid (Q1 solid_look: furniture built here, not from the kit, had no collision): one box each.
with clutter("TV", col=("box", ("TVStand", "TV")), separate=False):
    box("TVStand", 3.55, 3.95, 0.015, 0.5, 25.0, 25.9, "city_wood_dark", collide=False)
    box("TV", 3.6, 3.95, 0.5, 0.95, 25.05, 25.85, "tv", collide=False)
    box("TVScreen", 3.95, 3.96, 0.56, 0.9, 25.12, 25.78, "glass_dirty", collide=False)
box("Rug", 4.4, 6.5, 0.015, 0.022, 25.05, 26.3, "rug", collide=False)
for (W, a, y, mk, tilt) in ((WF("z", 3.5, 1), 24.7, 1.7, "poster2", 0), (WF("x", IZ0, 1), 6.6, 1.8, "poster1", 7),
                            (WF("z", 3.2, -1), 24.8, 5.8, "poster3", -9), (WF("x", IZ0, 1), 0.75, 5.9, "poster2", 4)):
    W.obox("PicFrame", a, y, 0.015, 0.3, 0.24, 0.015, "city_wood_dark", tilt=tilt)
    W.obox("Picture", a, y, 0.032, 0.25, 0.19, 0.003, mk, tilt=tilt)
with clutter("Bed", col=("box", ("BedFrame", "Mattress")), separate=False):
    box("BedFrame", 3.55, 5.6, 4.0, 4.32, 24.85, 26.3, "city_wood_dark", collide=False)
    box("Mattress", 3.6, 5.55, 4.32, 4.52, 24.9, 26.25, "sheet", collide=False)
    obox("Blanket", (4.85, 4.545, 25.55), (0.75, 0.03, 0.75), "bed", yaw=6)
    box("Pillow", 3.65, 4.05, 4.52, 4.64, 25.05, 26.1, "white", collide=False)
box("Headboard", 3.5, 3.6, 4.0, 5.1, 24.85, 26.3, "city_wood_dark", collide=False)
for (W, a0, a1, y0, y1) in ((WF("z", 3.5, 1), 24.3, 24.8, 5.2, 6.4), (WF("x", IZ1, -1), 0.6, 1.2, 4.9, 5.6), (WF("z", IX1, -1), 27.5, 28.5, 1.2, 2.0)):
    W.decal("Peel", a0, a1, y0, y1, "city_cracks")
# Litter: clothes, papers, a pizza box.
r = rnd(850)
for (y, n) in ((0.015, 10), (4.0, 7)):
    for k in range(n):
        x, z = r.uniform(IX0 + 0.3, IX1 - 0.3), r.uniform(IZ0 + 0.3, 27.5)
        if clear_of(SPOTS, x, y, z) and not (3.5 < x < 6.6 and 24.6 < z < 26.35):
            obox("Litter", (x, y + 0.012 if y < 1 else y + 0.006, z), (r.uniform(0.1, 0.2), 0.003, r.uniform(0.08, 0.16)), r.choice(("paper", "denim", "pink", "cardboard")), yaw=r.uniform(0, 180))
