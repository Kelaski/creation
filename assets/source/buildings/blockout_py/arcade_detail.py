# FARTCADE, detail pass (Task 6). Run from arcade.py after the blockout pieces exist
# (start(..., detail=True)): the collision is final; this paints the shells and adds visual-only
# detail. Godot world coordinates (lib.py). Fairly intact: the front glass is shattered, the sides
# boarded, the skylight caved in; inside, neon, carpet and cabinets (arcade.tscn). Names from
# arcade.py: T, H, VX0, VX1, VZ0, VZ1, RX0, RX1.
CITY.update({
    "plaster_purple": ("plaster", 0.5, (0.84, 0.66, 0.88)),
    "carpet_purple": ("plaster", 2.0, (0.42, 0.24, 0.58)),
})
COLORS.update({
    "arc_wall": (0.33, 0.20, 0.45), "arc_dado": (0.14, 0.10, 0.20), "arc_ceiling": (0.13, 0.12, 0.17),
    "arc_trim": (0.22, 0.22, 0.28), "confetti_p": (0.95, 0.35, 0.70), "confetti_c": (0.30, 0.85, 0.95),
    "confetti_y": (0.98, 0.85, 0.25), "ticket": (0.90, 0.22, 0.20), "plush_g": (0.40, 0.80, 0.35),
    "cup": (0.92, 0.90, 0.85),
})
EMIT.update({"neon_yellow": (1.0, 0.85, 0.25)})

IX0, IX1, IZ0, IZ1 = 22.0 + T, 34.0 - T, -1.0 + T, 13.0 - T
ROOF_Y = 8.0
SKY = (26.0, 30.0, 4.0, 8.0)


def _inside(p):
    return IX0 < p.x < IX1 and IZ0 < p.z < IZ1 and p.y < ROOF_Y


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell == "ramp":
        return "city_carpet_purple" if n.y > 0.3 else "arc_trim"
    if base.startswith("WallRail"):
        return "city_wood_dark" if n.y > 0.9 else "arc_trim"
    if shell == "wall5":
        if n.y > 0.9:
            return "city_concrete"
        if _inside(c + n * 0.05):
            rel = c.y - (4.0 if c.y > 4.0 else 0.0)
            return "arc_dado" if rel < 1.0 else "arc_wall"
        return "city_brick" if c.y < 0.8 else "city_plaster_purple"
    if shell == "floor":
        if n.y > 0.9:
            return "city_carpet_purple"
        return "arc_ceiling" if n.y < -0.9 else "black"
    if shell == "roof":
        if n.y > 0.9:
            return "city_roof_tar"
        return "arc_ceiling" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] == "wall5"]
cut_levels(_walls, (0.8, 1.0, 4.0, 5.0, ROOF_Y))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("arcade")

WS = WF("x", -1.0, -1)
WN = WF("x", 13.0, 1)
WW = WF("z", 22.0, -1)
WE = WF("z", 34.0, 1)
DOOR = (27.0, 29.0, 0.0, 2.6)
GLASS = [(22.6, 26.6, 0.8, 2.6), (29.4, 33.4, 0.8, 2.6)]
BACK = (31.0, 32.4, 0.0, 2.4)


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


# ---------------------------------------------------------------- floor
box("FloorPlate", IX0, IX1, 0.0, 0.015, IZ0, IZ1, "city_carpet_purple", collide=False)
r = rnd(601)
placed = []
for k in range(170):  # the carpet's confetti pattern, 5 mm proud, no two touching
    x, z = r.uniform(IX0 + 0.2, IX1 - 0.2), r.uniform(IZ0 + 0.2, IZ1 - 0.2)
    if not clear_of(SPOTS, x, 0.0, z) or (RX0 - 0.1 < x < RX1 and 5.2 < z < VZ1):
        continue
    if any(math.hypot(x - px, z - pz) < 0.25 for (px, pz) in placed):
        continue
    placed.append((x, z))
    cf = obox("Confetti", (x, 0.0175, z), (r.uniform(0.04, 0.09), 0.0025, r.uniform(0.02, 0.05)),
              r.choice(("confetti_p", "confetti_c", "confetti_y")), yaw=r.uniform(0, 180))
    bm = bmesh.new()  # a painted fleck: its underside on the plate is never seen
    bm.from_mesh(cf.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.99], context="FACES_ONLY")
    bm.to_mesh(cf.data)
    bm.free()

# ---------------------------------------------------------------- street front (south)
band(WS, 22.0, 34.0, 0.55, 0.62, 0.045, "black", _grow([DOOR]))
band(WS, 22.0, 34.0, 3.85, 4.05, 0.05, "city_concrete")
cornice(WS, 22.0, 34.0, H, T, "city_concrete", grow=0.05, ridge=True)
cornice(WN, 22.0, 31.3, H, T, "city_concrete", grow=0.05)  # (Q3: the north-east corner crumbled off)
cornice(WW, -1.0, 13.0, H, T, "city_concrete")
cornice(WE, -1.0, 10.1, H, T, "city_concrete", ridge=True)
for (W, a0, a1) in ((WW, -1.0, 13.0), (WE, -1.0, 13.0), (WN, 22.0, 34.0)):
    band(W, a0, a1, 3.85, 4.05, 0.05, "city_concrete")
for (W, a0, a1) in ((WS, 22.0, 34.0), (WN, 22.0, 34.0), (WW, -1.0, 13.0), (WE, -1.0, 13.0)):
    W.box("PaintStripe", a0 + 0.3, a1 - 0.3, 7.3, 7.45, 0.0, 0.012, "pink")
for (a0, a1, y0, y1) in GLASS:
    window_open(WS, a0, a1, y0, y1, T, 610 + int(a0), frame="chrome")
    WS.box("KickPlate", a0, a1, 0.62, y0 - 0.13, 0.0, 0.02, "chrome")
doorway(WS, DOOR[0], DOOR[1], 2.6, T, mk="chrome", step=0.0, state="broken")


def glass_door(hinge, yaw, w, h, frame="chrome"):
    """A glass shop door hung at `hinge` (Godot, its bottom corner), swung to `yaw` degrees: two
    stiles, three rails and a pane between them (the pane thinner than the frame, set mid-depth)."""
    R = _rot(yaw)
    hv = Vector(hinge)
    P = lambda u, v: tuple(hv + R @ Vector((u, v, 0.0)))
    for (u0, u1, v0, v1) in ((0.0, 0.07, 0.0, h), (w - 0.07, w, 0.0, h), (0.07, w - 0.07, h - 0.08, h),
                             (0.07, w - 0.07, 0.0, 0.22), (0.07, w - 0.07, 0.98, 1.05)):
        obox("DoorFrame", P((u0 + u1) / 2, (v0 + v1) / 2), ((u1 - u0) / 2, (v1 - v0) / 2, 0.02), frame, yaw=yaw)
    obox("DoorPane", P(w / 2, 1.5), (w / 2 - 0.07, h / 2 - 0.25, 0.005), "city_glass", yaw=yaw)


with clutter("GlassDoor", col=("hull", ("DoorFrame",)), separate=False):  # solid (Q1 solid_look)
    glass_door((27.03, 0.02, -1.02), 70.0, 0.94, 2.5)
obox("DoorFallen", (28.5, 0.05, 0.1), (0.47, 0.02, 1.2), "chrome", yaw=8)
obox("DoorFallenPane", (28.5, 0.073, 0.1), (0.38, 0.004, 0.95), "city_glass", yaw=8)
# Marquee canopy over the door: a black box ringed with bulbs (a few dead), a sign fascia.
WS.box("Marquee", 26.4, 29.6, 2.95, 3.2, 0.0, 1.1, "black")
WS.box("MarqueeFascia", 26.4, 29.6, 3.2, 3.7, 0.95, 1.1, "purple")
WS.box("MarqueeTrim", 26.35, 29.65, 3.7, 3.76, 0.9, 1.14, "chrome")
r = rnd(602)
for i in range(13):
    a = 26.55 + i * 0.24
    for (y, d) in ((3.3, 1.12), (3.6, 1.12)):
        WS.box("Bulb", a - 0.035, a + 0.035, y - 0.035, y + 0.035, d, d + 0.05, "bulb_dead" if r.random() < 0.15 else "bulb")
for i in range(7):
    a = 26.7 + i * 0.43
    WS.box("UnderBulb", a - 0.05, a + 0.05, 2.9, 2.95, 0.5, 0.6, "bulb_dead" if i in (2, 5) else "bulb")
for (a0, a1, mk) in ((26.6, 27.7, "neon_pink"), (28.3, 29.4, "neon_cyan")):
    WS.box("MarqueeLetters", a0, a1, 3.38, 3.52, 1.1, 1.125, mk)
# Neon zigzag over the windows, under the string course (clear of the blade's wall plate).
for (a0, a1) in ((23.3, 26.2), (29.8, 33.6)):
    pts = []
    a, up = a0, False
    while a < a1 - 0.01:
        b = min(a + 0.32, a1)
        WS.tube("Neon", (a, 3.35 if up else 3.6, 0.07), (b, 3.6 if up else 3.35, 0.07), 0.022, "neon_pink", 6)
        a, up = b, not up
    for a in (a0 + 0.2, (a0 + a1) / 2, a1 - 0.2):
        WS.box("NeonClip", a - 0.02, a + 0.02, 3.44, 3.5, 0.0, 0.07, "steel_dk")
# Pilasters: the corners full height; two framing the centre bay over the marquee, where a panel
# carries a neon joystick; a stepped crown over the parapet (on the street face, out of the roof).
for (a0, a1) in ((21.95, 22.45), (33.55, 34.05)):
    WS.box("Pilaster", a0, a1, 0.62, H - 0.55, 0.0, 0.07, "city_plaster_purple")
    WS.box("PilasterCap", a0 - 0.03, a1 + 0.03, H - 0.75, H - 0.55, 0.0, 0.1, "city_concrete")
for (a0, a1) in ((26.6, 27.0), (29.0, 29.4)):
    WS.box("Pilaster", a0, a1, 4.05, H - 0.55, 0.0, 0.07, "city_plaster_purple")
    WS.tube("PilasterNeon", ((a0 + a1) / 2, 4.3, 0.1), ((a0 + a1) / 2, H - 0.85, 0.1), 0.022, "neon_cyan", 6)
    for y in (4.6, 6.0, 7.4):
        WS.box("NeonClip", (a0 + a1) / 2 - 0.02, (a0 + a1) / 2 + 0.02, y, y + 0.05, 0.07, 0.1, "steel_dk")
WS.box("Panel", 27.0, 29.0, 4.35, 7.2, 0.0, 0.03, "purple")
WS.box("PanelFrame", 26.98, 29.02, 7.2, 7.28, 0.0, 0.05, "chrome")
WS.box("PanelFrame", 26.98, 29.02, 4.27, 4.35, 0.0, 0.05, "chrome")
# The FARTCADE emblem: a big arcade joystick (black base with a chrome cap, a fat chrome stick
# leaning over, a glowing pink ball with a highlight), two round fire buttons, green stink puffs
# from under the base, all in a cyan neon border. (Thin yellow neon lines read as a crosshair.)
WS.box("EmblemBase", 27.45, 28.55, 4.75, 5.05, 0.03, 0.14, "black")
WS.box("EmblemBaseCap", 27.4, 28.6, 5.05, 5.11, 0.03, 0.16, "chrome")
WS.tube("EmblemStick", (28.0, 5.11, 0.1), (28.24, 5.95, 0.1), 0.055, "chrome", 8)
ball("EmblemBall", WS.P(28.3, 6.18, 0.16), 0.26, "red", rings=5, sides=12)  # flat red: emissive pink washes out by day
ball("EmblemShine", WS.P(28.2, 6.3, 0.38), 0.06, "white", rings=3, sides=8)
for (a, mk) in ((27.38, "blue"), (28.7, "yellow")):
    WS.tube("EmblemButton", (a, 5.5, 0.03), (a, 5.5, 0.1), 0.12, "black", 10)
    WS.tube("EmblemButtonTop", (a, 5.5, 0.1), (a, 5.5, 0.14), 0.1, mk, 10)
for k, (a, y, rr) in enumerate(((27.25, 4.66, 0.17), (27.08, 4.95, 0.12), (28.75, 4.68, 0.16), (28.9, 4.98, 0.11))):
    blob("StinkPuff", WS.P(a, y, 0.08), rr, "leaf2", 640 + k, squash=0.8)
for (p, q) in (((27.1, 4.45), (28.9, 4.45)), ((28.9, 4.45), (28.9, 7.1)), ((28.9, 7.1), (27.1, 7.1)), ((27.1, 7.1), (27.1, 4.45))):
    WS.tube("EmblemNeon", (p[0], p[1], 0.06), (q[0], q[1], 0.06), 0.022, "neon_cyan", 6)
crown = [(26.4, H - 0.05), (29.6, H - 0.05), (29.6, H + 0.45), (29.2, H + 0.45), (29.2, H + 0.85), (26.8, H + 0.85), (26.8, H + 0.45), (26.4, H + 0.45)]
for (a0, a1, y0, y1) in ((26.4, 29.6, H - 0.05, H + 0.45), (26.8, 29.2, H + 0.45, H + 0.85)):
    WS.box("Crown", a0, a1, y0, y1, 0.0, 0.16, "city_plaster_purple")
WS.box("CrownCap", 26.36, 29.64, H + 0.45, H + 0.5, -0.02, 0.2, "city_concrete")
WS.box("CrownCap", 26.76, 29.24, H + 0.85, H + 0.9, -0.02, 0.2, "city_concrete")
WS.tube("CrownNeon", (26.9, H + 0.65, 0.2), (29.1, H + 0.65, 0.2), 0.025, "neon_pink", 6)
WS.tube("CrownNeon", (26.5, H + 0.2, 0.2), (29.5, H + 0.2, 0.2), 0.025, "neon_cyan", 6)
# Posters either side of the door: game bills in chrome frames.
for (a0, a1, mk) in ((22.15, 22.5, "poster1"), (33.5, 33.85, "poster3")):
    WS.box("PosterFrame", a0, a1, 0.9, 2.2, 0.0, 0.02, "chrome")
    WS.box("Poster", a0 + 0.03, a1 - 0.03, 0.95, 2.15, 0.02, 0.028, mk)
# Upper boarded windows and the boarded sides.
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    W = WF(ax, face, out)
    board = not (ax == "z" and face == 34.0)  # the prize counter and the east cabinets stand there
    # The blade sign's wall plate stands at x 22.45..22.95, beside the upper street window.
    mh = (a1 - a0) / 2 - 0.08 if (ax == "x" and abs(a0 - 23.0) < 0.01) else None
    window_boarded(W, a0, a1, y0, y1, T, 620 + i, frame="arc_trim", board=board, max_half=mh)
# Downpipes, a vine on the west, weeds, a little grime.
downpipe(WW, 12.4, H - 0.55)
downpipe(WE, -0.4, H - 0.55)
downpipe(WN, 22.6, H - 0.55)
vine(WW, 4.0, 0.1, 3.0, 603, spread=0.7)
for (W, a0, a1, s) in ((WS, 22.0, 34.0, 604), (WW, -1.0, 13.0, 605), (WE, -1.0, 13.0, 606)):
    weeds_along(W, a0, a1, s, n=4)
weeds_along(WN, 22.0, 34.0, 607, n=4, y=0.016)  # the back stands on the rim's lawn (1 cm)
r = rnd(608)
for (W, a0, a1) in ((WW, -1.0, 13.0), (WE, -1.0, 13.0), (WN, 22.0, 34.0)):
    a = a0 + 0.6
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.7)
        lo = H - 0.55 - r.uniform(0.8, 2.0)
        # (Q3: under the crumbled north-east corner they run from its stepped-down top, on the wall:
        # 7 cm out they hung from the cornice, which is gone there.)
        broken = (W is WN and a + w > 31.3) or (W is WE and a + w > 10.1)
        streak(W, a, a + w, lo, 7.9 if broken else H - 0.56, 0.008 if broken else 0.07)
        a += w + r.uniform(1.5, 3.0)
# Back door: steel door ajar, a dead caged light over it, trash bags.
doorway(WN, BACK[0], BACK[1], 2.4, T, mk="arc_trim", state="broken")
# The back step starts 2 cm inside the wall: its back face would lie on the plane of the rim
# lawn's edge there (z 13), which is a z-fight.
WN.box("BackStep", BACK[0] - 0.3, BACK[1] + 0.3, 0.0, 0.06, -0.02, 0.6, "city_concrete")
with clutter("BackDoor", col=("hull", ("BackDoor",)), separate=False):  # solid (Q1 solid_look)
    # GPF: swung right back against the wall east of the frame (it stood ajar across the alley
    # doorway: door_clearance_check), its foot clear of the step.
    obox("BackDoor", (33.08, 1.25, 13.21), (0.7, 1.18, 0.025), "steel", yaw=-15)
WN.box("CageLight", 31.5, 31.9, 2.65, 2.9, 0.0, 0.15, "steel_dk")
WN.box("CageLens", 31.55, 31.85, 2.67, 2.72, 0.15, 0.165, "bulb_dead")
with clutter("TrashBags", col=("hull", None)):  # solid (task CC)
    for i, (x, z, s) in enumerate(((29.6, 13.55, 0.32), (30.2, 13.7, 0.28), (29.9, 14.1, 0.25))):
        blob("Bag", (x, 0.0, z), s, "black", 640 + i, squash=0.9)
# Wall AC units on the alley sides (hung above head height).
def wall_ac(W, a, y, seed):
    """ac_unit() with its drip stain left on the wall: the unit alone is the Clutter_* piece."""
    r = rnd(seed)
    with clutter("WallAC", col=("box", ("AC", "ACFin"))):  # solid (task CC); the brackets not
        W.box("AC", a - 0.36, a + 0.36, y, y + 0.46, 0.0, 0.5, "ac")
        for k in range(5):
            yy = y + 0.07 + k * 0.075
            W.box("ACFin", a - 0.3, a + 0.3, yy, yy + 0.025, 0.5, 0.52, "steel_dk")
        W.box("ACBracket", a - 0.32, a - 0.28, y - 0.25, y, 0.0, 0.42, "rust")
        W.box("ACBracket", a + 0.28, a + 0.32, y - 0.25, y, 0.0, 0.42, "rust")
    W.decal("ACDrip", a - 0.12, a + 0.12, y - 1.4 - r.uniform(0, 0.6), y - 0.02, "city_grime")


# The second unit hangs on the back wall by the corner (task CC: on the east wall its solid top was
# a perch 1.5 m over SpawnC).
for (W, a, s) in ((WW, 8.0, 609), (WN, 33.0, 610)):
    wall_ac(W, a, 3.1, s)

# ---------------------------------------------------------------- roof
# The caved-in skylight: a curb round the hole, glass teeth on its rim, a twisted frame bar
# hanging in, glass and chunks on the hall floor under it.
x0, x1, z0, z1 = SKY
for (a0, a1, b0, b1) in ((x0 - 0.15, x1 + 0.15, z0 - 0.15, z0), (x0 - 0.15, x1 + 0.15, z1, z1 + 0.15),
                         (x0 - 0.15, x0, z0, z1), (x1, x1 + 0.15, z0, z1)):
    box("SkyCurb", a0, a1, ROOF_Y, ROOF_Y + 0.16, b0, b1, "city_concrete", collide=False)
r = rnd(611)
for k in range(14):
    e = r.choice(("n", "s", "w", "e"))
    u = r.uniform(0.2, 3.8)
    if e in ("n", "s"):
        z = z0 if e == "s" else z1
        obox("SkyShard", (x0 + u, ROOF_Y + 0.2, z + (0.03 if e == "s" else -0.03)), (r.uniform(0.05, 0.14), r.uniform(0.04, 0.1), 0.004), "glass", roll=r.uniform(-30, 30))
    else:
        x = x0 if e == "w" else x1
        obox("SkyShard", (x + (0.03 if e == "w" else -0.03), ROOF_Y + 0.2, z0 + u), (0.004, r.uniform(0.04, 0.1), r.uniform(0.05, 0.14)), "glass", pitch=r.uniform(-30, 30))
# Each bar's top end is its pivot, on the curb's inner face (Q1 grounding: their centres sat 35
# and 45 cm off the pivots, so the bars swung clear of the curb and hung in the air).
obox("SkyBar", (28.0, ROOF_Y - 0.6, z0 + 0.02), (0.03, 0.75, 0.03), "chrome", pitch=-35, pivot=(28.0, ROOF_Y + 0.12, z0 + 0.02))
obox("SkyBar", (x1 - 0.02, ROOF_Y - 0.35, 6.0), (0.03, 0.5, 0.03), "chrome", roll=-40, pivot=(x1 - 0.02, ROOF_Y + 0.12, 6.0))
for k in range(18):
    x, z = r.uniform(x0 + 0.3, x1 - 0.3), r.uniform(z0 + 0.3, z1 - 0.3)
    if clear_of(SPOTS, x, 0.0, z) and not (RX0 - 0.1 < x < RX1 and z > 5.2):
        obox("FloorGlass", (x, 0.04, z), (r.uniform(0.04, 0.1), 0.003, r.uniform(0.03, 0.07)), "glass", yaw=r.uniform(0, 180))
rubble((27.2, 0.015, 6.4), 0.5, 612, n=5, h=0.16, bricks=2)
for (x, z) in ((23.0, 0.0), (33.0, 12.0), (23.0, 12.0)):
    box("Drain", x - 0.15, x + 0.15, ROOF_Y, ROOF_Y + 0.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
for (x0p, x1p, z0p, z1p) in ((31.0, 33.0, 1.0, 2.6), (23.2, 24.4, 6.0, 7.5)):
    box("Puddle", x0p, x1p, ROOF_Y + 0.008, ROOF_Y + 0.01, z0p, z1p, "city_grime", collide=False)
# Roof clutter (ruling R23: no collision yet, one Clutter_* mesh each).
with clutter("RoofAC", col=("box", ("RoofAC", "RoofACGrille", "RoofACFan", "RoofACFoot"))):
    box("RoofAC", 23.2, 24.8, ROOF_Y, ROOF_Y + 1.0, 10.4, 11.6, "ac", collide=False)
    box("RoofACGrille", 23.35, 24.65, ROOF_Y + 0.15, ROOF_Y + 0.85, 10.38, 10.4, "steel_dk", collide=False)
    tube("RoofACFan", (24.0, ROOF_Y + 1.0, 11.0), (24.0, ROOF_Y + 1.04, 11.0), 0.45, "steel_dk", 12)
    for (x, z) in ((23.25, 10.45), (24.75, 10.45), (23.25, 11.55), (24.75, 11.55)):
        box("RoofACFoot", x - 0.08, x + 0.08, ROOF_Y - 0.002, ROOF_Y + 0.06, z - 0.08, z + 0.08, "rust", collide=False)
with clutter("RoofDuct", col=("hull", ("Duct", "DuctElbow"))):  # (the stands under it walk-through)
    box("Duct", 24.8, 32.0, ROOF_Y + 0.25, ROOF_Y + 0.65, 10.8, 11.2, "steel", collide=False)
    box("DuctElbow", 32.0, 32.4, ROOF_Y, ROOF_Y + 0.65, 10.8, 11.2, "steel", collide=False)
    for x in (26.0, 28.0, 30.0):
        box("DuctStand", x - 0.04, x + 0.04, ROOF_Y, ROOF_Y + 0.25, 10.85, 11.15, "steel_dk", collide=False)
for (x, z) in ((25.0, 1.5), (31.5, 5.0), (32.5, 9.0)):
    with clutter("RoofVent", col=("hull", None)):  # 0.51 m across its cap: solid
        tube("Vent", (x, ROOF_Y, z), (x, ROOF_Y + 0.35, z), 0.1, "steel", 8)
        obox("VentCap", (x, ROOF_Y + 0.4, z), (0.2, 0.05, 0.2), "steel", yaw=20)

# ---------------------------------------------------------------- Q3 damage
# Two west windows broken open; the parapet's north-east corner crumbled off down to the roof, its
# lumps on the roof; a chunk of the roof over the east balcony caved in: its broken edge, rebar, the
# slab lumps and a low heap on the balcony under it.
for i, (a0, a1, y0, y1) in enumerate(W_OPEN):
    window_open(WW, a0, a1, y0, y1, T, 640 + i, frame="arc_trim")
    WW.decal("Streak", a0 + 0.1, a0 + 0.45, max(0.5, y0 - 1.5), y0 - 0.13, "city_grime")
r = rnd(645)
for (W, steps) in ((WN, [(32.6, 34.0, 8.0), (31.6, 32.6, 8.3)]), (WE, [(11.4, 13.0, 8.0), (10.4, 11.4, 8.3)])):
    for (a0, a1, y) in steps:
        for k in range(max(1, int((a1 - a0) / 0.45))):
            a = a0 + (k + 0.5) * (a1 - a0) / max(1, int((a1 - a0) / 0.45)) + r.uniform(-0.06, 0.06)
            blob("BrokenTop", W.P(a, y, -T / 2), 0.16, r.choice(("brick", "concrete", "brick_dk")), 646 + k + int(a), squash=0.5)
for (x, z) in ((32.9, 11.6), (33.4, 12.2), (32.2, 12.4)):  # fallen parapet lumps on the roof
    blob("ParapetLump", (x, ROOF_Y, z), 0.17, "concrete", int(x * 10 + z), squash=0.55)
x0, x1, z0, z1 = ROOF_CAVE
for k in range(5):  # lumps along the cave's edge, rebar bent down into it
    x = x0 + (k + 0.5) * (x1 - x0) / 5
    blob("BrokenEdge", (x, ROOF_Y, z1 if k % 2 else z0), 0.15, "concrete", 660 + k, squash=0.5)
    zz = z0 if k % 2 else z1
    tube("Rebar", (x + 0.1, ROOF_Y - 0.15, zz), (x + r.uniform(-0.1, 0.1), ROOF_Y - 0.15 - r.uniform(0.3, 0.55), zz + (0.15 if zz == z0 else -0.15)), 0.012, "rust", 4)
for z in (3.2, 4.1):
    tube("Rebar", (x0, ROOF_Y - 0.15, z), (x0 + 0.15, ROOF_Y - 0.15 - r.uniform(0.3, 0.5), z + r.uniform(-0.1, 0.1)), 0.012, "rust", 4)
rubble((32.5, 4.0, 3.7), 0.42, 665, n=6, h=0.24, mk="concrete", bricks=2)

# ---------------------------------------------------------------- the hall and balcony
# Balcony fascia neon round the void and chrome handrails on the rails.
FY = 3.82
for (p, q, n) in (((VX0, FY, VZ0), (VX1, FY, VZ0), (0, 0, 1)), ((VX0, FY, VZ1), (RX0, FY, VZ1), (0, 0, -1)),
                  ((VX0, FY, VZ0), (VX0, FY, VZ1), (1, 0, 0)), ((VX1, FY, VZ0), (VX1, FY, 5.0), (-1, 0, 0))):
    off = Vector(n) * 0.04
    tube("FasciaNeon", tuple(Vector(p) + off), tuple(Vector(q) + off), 0.02, "neon_cyan", 6)
for (p, q) in (((VX0, 5.04, VZ0 - 0.05), (VX1, 5.04, VZ0 - 0.05)), ((VX1 + 0.05, 5.04, VZ0), (VX1 + 0.05, 5.04, VZ1)),
               ((VX0, 5.04, VZ1 + 0.05), (RX0 - 0.1, 5.04, VZ1 + 0.05)), ((VX0 - 0.05, 5.04, VZ0), (VX0 - 0.05, 5.04, VZ1))):
    tube("Handrail", p, q, 0.035, "chrome", 8)
# The ramp: a handrail along its balustrade, yellow strips across the carpet.
tube("RampRail", (RX0 - 0.05, 1.04, 5.2), (RX0 - 0.05, 5.04, VZ1), 0.035, "chrome", 8)
ang = math.atan2(4.0, VZ1 - 5.2)
nrm = Vector((0.0, math.cos(ang), -math.sin(ang)))
z = 5.7
while z < VZ1 - 0.3:
    y = 4.0 * (z - 5.2) / (VZ1 - 5.2)
    c = Vector(((RX0 + RX1) / 2, y, z)) + nrm * 0.01
    obox("RampStrip", tuple(c), ((RX1 - RX0) / 2 - 0.08, 0.004, 0.035), "yellow", pitch=-math.degrees(ang))
    z += 0.7
def neon_clips(W, pts):
    """Stand-off clips holding a neon tube (centre 6 cm out) to the wall (Q1 grounding: the tubes
    hung 3.5 cm off the wall on nothing)."""
    for (a, y) in pts:
        W.box("NeonClip", a - 0.015, a + 0.015, y - 0.015, y + 0.015, 0.0, 0.05, "steel_dk")


# Wall neon and signs inside: a pink arrow pointing up the ramp, a PRIZES frame over the counter,
# a high-score board over the north balcony cabinets, posters round the hall.
Wwi = WF("z", IX0, 1)
for (p, q) in (((2.0, 7.05, 0.06), (6.0, 7.05, 0.06)), ((6.0, 7.05, 0.06), (5.65, 7.3, 0.06)), ((6.0, 7.05, 0.06), (5.65, 6.8, 0.06))):
    Wwi.tube("WallNeon", p, q, 0.025, "neon_pink", 6)
neon_clips(Wwi, [(2.0, 7.05), (4.0, 7.05), (5.82, 7.18), (5.82, 6.92)])
Wei = WF("z", IX1, -1)
for (p, q) in (((7.2, 2.7, 0.06), (8.8, 2.7, 0.06)), ((8.8, 2.7, 0.06), (8.8, 3.3, 0.06)), ((8.8, 3.3, 0.06), (7.2, 3.3, 0.06)), ((7.2, 3.3, 0.06), (7.2, 2.7, 0.06))):
    Wei.tube("PrizeNeon", p, q, 0.025, "neon_yellow", 6)
neon_clips(Wei, [(7.2, 2.7), (8.8, 2.7), (8.8, 3.3), (7.2, 3.3)])
Wei.box("PrizeBoard", 7.3, 8.7, 2.8, 3.2, 0.0, 0.03, "black")
for (y, mk) in ((1.3, "plush_g"), (1.75, "pink"), (2.2, "confetti_c")):
    Wei.box("PrizeShelf", 7.1, 8.9, y - 0.03, y, 0.0, 0.22, "city_plywood")
    r = rnd(int(y * 100))
    for k in range(5):
        a = 7.3 + k * 0.35 + r.uniform(-0.05, 0.05)
        ball("Plush", Wei.P(a, y + 0.09, 0.12), 0.08, r.choice((mk, "yellow", "plush_g", "confetti_p")))
Wni = WF("x", IZ1, -1)
Wni.box("ScoreBoard", 24.6, 28.6, 6.2, 7.2, 0.0, 0.06, "black")
r = rnd(613)
for k in range(5):
    Wni.box("ScoreLine", 24.9, 24.9 + r.uniform(1.5, 3.3), 6.35 + k * 0.16, 6.42 + k * 0.16, 0.06, 0.07, r.choice(("neon_cyan", "neon_pink", "neon_yellow")))
Wsi = WF("x", IZ0, 1)
for (W, spots) in ((Wwi, (4.0, 8.0, 12.0)),):
    for a in spots:
        W.box("PosterFrame", a - 0.4, a + 0.4, 5.3, 6.4, 0.0, 0.02, "chrome")
        W.box("Poster", a - 0.36, a + 0.36, 5.34, 6.36, 0.02, 0.028, r.choice(("poster1", "poster2", "poster3")))
# Change machine on the west wall inside, between two windows (shallow, wall-hung).
Wwi.box("ChangeMachine", 3.7, 4.3, 0.9, 2.0, 0.0, 0.22, "steel")
Wwi.box("ChangeSlot", 3.85, 4.15, 1.5, 1.6, 0.22, 0.23, "black")
Wwi.box("ChangeLight", 3.8, 4.2, 1.75, 1.9, 0.22, 0.23, "coin")
# Ceiling: cans under the balcony (some lit), tube rows under the roof, a mirror ball.
for (x, z) in ((23.5, 1.0), (23.5, 6.0), (23.5, 11.0), (28.0, 11.5), (32.5, 1.0), (32.5, 6.0), (32.5, 11.0), (28.0, 0.3)):
    box("CanLight", x - 0.12, x + 0.12, 3.62, 3.7, z - 0.12, z + 0.12, "fixture", collide=False)
    box("CanLens", x - 0.08, x + 0.08, 3.615, 3.62, z - 0.08, z + 0.08, "tube" if (x + z) % 2 < 1 else "bulb_dead", collide=False)
for (x, z) in ((24.0, 2.5), (24.0, 9.5), (32.0, 2.5), (32.0, 9.5)):
    tube_light((x, ROOF_Y - 0.305, z), 1.2, "z", int(x * z), dead=(x, z) == (32.0, 9.5))
    if (x, z) != (32.0, 9.5):  # V2: the hall's live tubes, on by day (a shop's)
        fixture_light("tube", (x, ROOF_Y - 0.55, z), "flicker" if (x, z) == (24.0, 9.5) else "on", shop=True, rng=7.0)
tube("BallChain", (27.0, ROOF_Y - 0.3, 9.2), (27.0, 6.95, 9.2), 0.008, "steel", 4)
ball("MirrorBall", (27.0, 6.65, 9.2), 0.3, "chrome", rings=6, sides=12)
# Litter: cups, tickets, popcorn.
r = rnd(614)
for (y, xa, xb, za, zb, n) in ((0.015, IX0 + 0.3, IX1 - 0.3, IZ0 + 0.3, IZ1 - 0.3, 22), (4.0, IX0 + 0.3, VX0 - 0.2, IZ0 + 0.3, IZ1 - 0.3, 6), (4.0, VX1 + 0.2, IX1 - 0.3, IZ0 + 0.3, IZ1 - 0.3, 6)):
    for k in range(n):
        x, z = r.uniform(xa, xb), r.uniform(za, zb)
        if not clear_of(SPOTS, x, y, z) or (RX0 - 0.1 < x < RX1 and 5.2 < z < VZ1):
            continue
        if r.random() < 0.5:
            obox("Ticket", (x, y + 0.016, z), (0.12, 0.002, 0.025), "ticket", yaw=r.uniform(0, 180))
        else:
            obox("Cup", (x, y + 0.065, z), (0.04, 0.04, 0.06), "cup", yaw=r.uniform(0, 180), pitch=90)
# Exit sign over the back door.
WN.inner(T).box("ExitSign", 31.4, 32.0, 2.55, 2.77, 0.0, 0.08, "exit")
