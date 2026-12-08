# THE PLOPHOUSE THEATER, detail pass. Run from theater.py after the blockout pieces exist
# (start(..., detail=True)). The third of the Roman family (roman.py), dressed up for a show: bulbs along
# the entablature, a lit marquee between the middle columns, masks in the pediment, poster cases; inside,
# a lobby with a ticket booth, velvet seats on two levels, and a stage under torn curtains and a light bar.
# Detail adds no collision (the blockout's bodies stay as they are); the solid furniture is the kit's,
# placed in props/buildings/theater.tscn, which also has the stage spots and the marquee's lights.
# Godot world coordinates.
# Names from theater.py: T, X0, X1, Z0, Z1, FZ, H, COLUMNS, DOOR, SIDE, BACK, S_OPEN, E_OPEN, W_OPEN,
# E_BREACH, LANE, ROOF_HOLE.

PZ = Z0 + 0.2  # the portico's front plane
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, FZ + T, Z1 - T  # the rooms' inner faces
MC = 5.0       # the facade's middle
BZ = 11.0      # the balcony's edge
SX0, SX1, SZ, SY = -3.0, 13.0, 15.5, 1.2  # the stage
DADO = 1.2
CITY.update({
    "shingle_blue": ("boards", 1.0, (0.36, 0.44, 0.58)),
    "plaster_rose": ("plaster", 0.5, (0.92, 0.68, 0.66)),
    "carpet_purple": ("plaster", 2.0, (0.42, 0.24, 0.58)),
})
COLORS.update({"set_sky": (0.42, 0.66, 0.82), "set_hill": (0.36, 0.56, 0.30), "set_hill2": (0.26, 0.44, 0.26), "set_cloud": (0.94, 0.93, 0.88)})
EMIT.update({"neon_red": (1.0, 0.20, 0.16), "neon_yellow": (1.0, 0.85, 0.25), "gel_red": (1.0, 0.30, 0.24),
             "gel_amber": (1.0, 0.78, 0.40), "gel_blue": (0.35, 0.50, 1.0)})
EMIT_STRENGTH.update({"gel_red": 1.4, "gel_amber": 1.4, "gel_blue": 1.4})
exec(open(PY + "roman.py").read())


def _in(p):
    return IX0 - 0.01 < p.x < IX1 + 0.01 and IZ0 - 0.01 < p.z < IZ1 + 0.01 and p.y < 8.0


def _rule(shell, base, c, n):
    if shell == "ramp" or base == "WallColumn":
        return None  # drawn as steps / as fluted shafts below
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "WallPediment":
        return None if n.y < -0.9 else ("city_shingle_blue" if n.y > 0.5 else "city_marble")
    if base == "WallPortico":
        return None if n.y > 0.9 else ("city_plaster_cream" if n.y < -0.9 else "city_marble")
    if base == "WallRail":
        return "city_walnut"
    if base == "FloorStage":
        return "city_wood" if n.y > 0.9 else "city_walnut"
    if shell == "stone":
        q = c + n * 0.05
        if n.y <= 0.3 and _in(q):
            return "city_walnut" if c.y < DADO or (4.0 < c.y < 4.0 + DADO and c.z < BZ) else "city_plaster_rose"
        return "city_stone"
    if shell == "floor":
        return "city_carpet_purple" if n.y > 0.9 else "city_plaster_cream"
    if shell == "roof":
        return "city_roof_tar" if n.y > 0.9 else ("city_plaster_cream" if n.y < -0.9 else "city_concrete")
    return "city_plaster_cream"


_stone = [o for o in shells() if o["shell"] == "stone"]
cut_levels(_stone, (DADO, 3.7, 4.0, 4.0 + DADO, 8.0))
cut_shells(_stone, (0.0, 0.0, BZ), (0.0, 0.0, 1.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("theater")

FF = WF("x", FZ, -1)     # the front wall, behind the columns
FP = WF("x", PZ, -1)     # the portico's front
FW = WF("z", X0, -1)
FE = WF("z", X1, 1)
FB = WF("x", Z1, 1)
IF, IW, IE, IB = FF.inner(T), FW.inner(T), FE.inner(T), FB.inner(T)
BREACH = E_BREACH[0]


# ---------------------------------------------------------------- theater parts
def mask(W, a, y, r, happy, d=0.0, mk="gold"):
    """A theater mask, 2r wide: comedy or tragedy."""
    W.pts("MaskFace", [(a + r * p, y + r * q, d + e) for (p, q) in ((-0.95, 0.85), (0.95, 0.85), (1.0, 0.3), (0.8, -0.45), (0.35, -1.05), (-0.35, -1.05), (-0.8, -0.45), (-1.0, 0.3)) for e in (0.0, 0.05)], mk)
    g = 1.0 if happy else -1.0
    for s in (-1, 1):
        W.pts("MaskEye", [(a + s * r * p, y + r * (0.3 + g * q), d + e) for (p, q) in ((0.2, -0.06), (0.62, -0.06), (0.41, 0.16)) for e in (0.04, 0.062)], "black")
        W.obox("MaskBrow", a + s * 0.42 * r, y + 0.62 * r, d + 0.062, 0.24 * r, 0.045 * r, 0.008, "velvet", tilt=s * g * 14)
    pts = ((-0.5, -0.3), (0.5, -0.3), (0.3, -0.62), (-0.3, -0.62)) if happy else ((-0.5, -0.68), (0.5, -0.68), (0.3, -0.36), (-0.3, -0.36))
    W.pts("MaskMouth", [(a + r * p, y + r * q, d + e) for (p, q) in pts for e in (0.04, 0.062)], "black")


def poster(W, a, y, kind, case=True):
    """A show poster 1 x 1.5 m: in a brass case with a lit strip over it (case), or just framed."""
    f = 0.06 if case else 0.03
    W.box("PosterCase", a - 0.58, a + 0.58, y - 0.83, y + 0.83, 0.0, f - 0.03, "brass" if case else "gold")
    bg = ("velvet", "book_b", "book_y", "book_g")[kind]
    W.box("PosterSheet", a - 0.5, a + 0.5, y - 0.75, y + 0.75, f - 0.03, f - 0.02, bg)
    q = f - 0.02
    W.box("PosterTitle", a - 0.4, a + 0.4, y + 0.48, y + 0.64, q, q + 0.008, "cream")
    for k in range(2):
        W.box("PosterLine", a - 0.34 + 0.06 * k, a + 0.34 - 0.06 * k, y - 0.6 - 0.09 * k, y - 0.55 - 0.09 * k, q, q + 0.008, "cream")
    if kind == 0:
        mask(W, a, y, 0.3, True, q, "gold")
    elif kind == 1:  # a moon and stars
        disc(W, a, y + 0.02, 0.32, q, q + 0.01, "yellow", "PosterMoon", 18)
        disc(W, a + 0.12, y + 0.08, 0.25, q + 0.01, q + 0.019, bg, "PosterMoonDark", 18)
        for (dx, dy) in ((0.3, 0.3), (-0.36, 0.3), (0.34, -0.3)):
            W.obox("PosterStar", a + dx, y + dy, q + 0.006, 0.035, 0.035, 0.006, "cream", tilt=45)
    elif kind == 2:  # a plunger, centre stage
        W.box("PosterStick", a - 0.03, a + 0.03, y - 0.08, y + 0.38, q, q + 0.012, "city_walnut")
        W.pts("PosterCup", [(a + p, y + v, q + e) for (p, v) in ((-0.08, -0.06), (0.08, -0.06), (0.24, -0.34), (-0.24, -0.34)) for e in (0.0, 0.02)], "red")
    else:
        mask(W, a, y, 0.3, False, q, "cream")
    if case:
        W.box("PosterHood", a - 0.56, a + 0.56, y + 0.83, y + 0.9, 0.0, 0.16, "brass")
        W.box("PosterStripLit", a - 0.5, a + 0.5, y + 0.81, y + 0.83, 0.09, 0.14, "lit")


def globe(x, z, top, drop=0.3, live=True, state="on", energy=1.2, rng=5.5):
    """An opal ceiling globe on a brass stem, with its light."""
    tube("GlobeStem", (x, top, z), (x, top - drop, z), 0.016, "brass", 6)
    lathe("GlobeRose", x, z, [(top - 0.05, 0.07), (top, 0.15)], "brass", 12)
    lathe("GlobeCap", x, z, [(top - drop - 0.07, 0.135), (top - drop + 0.03, 0.11)], "brass", 12)
    ball("GlobeLamp", (x, top - drop - 0.17, z), 0.17, "lit" if live else "bulb_dead", 6, 12)
    if live:
        fixture_light("bulb", (x, top - drop - 0.4, z), state, energy=energy, rng=rng)


def bulbs(W, pts, d, r_=0.045, dead=7):
    for (k, (a, y)) in enumerate(pts):
        ball("ChaseBulb", W.P(a, y, d), r_, "bulb_dead" if k % dead == dead - 2 else "bulb", 3, 6)


# ---------------------------------------------------------------- floors
box("FloorPlate", IX0, IX1, 0.0, 0.015, IZ0, 9.4, "city_marble", collide=False)
box("HallCarpet", IX0, IX1, 0.0, 0.015, 9.4, SZ, "city_carpet_purple", collide=False)
box("WingFloor", IX0, SX0, 0.0, 0.015, SZ, IZ1, "city_wood", collide=False)
box("WingFloor", SX1, IX1, 0.0, 0.015, SZ, IZ1, "city_wood", collide=False)
box("CarpetStrip", IX0, 4.3, 0.0, 0.024, 9.36, 9.44, "brass", collide=False)
box("CarpetStrip", 5.7, IX1, 0.0, 0.024, 9.36, 9.44, "brass", collide=False)
box("PorticoPlate", X0, X1, 0.0, 0.03, PZ - 0.1, FZ, "city_marble", collide=False)
box("DoorSill", DOOR[0] + 0.01, DOOR[1] - 0.01, 0.0, 0.02, FZ, FZ + T, "city_marble_green", collide=False)
box("DoorSill", BACK[0] + 0.01, BACK[1] - 0.01, 0.0, 0.02, Z1 - T, Z1, "city_marble_green", collide=False)
box("DoorSill", X0, X0 + T, 0.0, 0.02, SIDE[0] + 0.01, SIDE[1] - 0.01, "city_marble_green", collide=False)
for k in range(10):  # the portico's paving bands
    x = X0 + 1.55 + 2.1 * k
    box("PorticoBand", x - 0.12, x + 0.12, 0.0, 0.038, PZ + 0.1, FZ - 0.2, "city_marble_green", collide=False)
box("Runner", 4.4, 5.6, 0.0, 0.027, 3.5, 15.2, "gold", collide=False)  # the red carpet, gilt edges
box("RunnerField", 4.48, 5.52, 0.0, 0.035, 3.58, 15.12, "velvet", collide=False)

# ---------------------------------------------------------------- columns, entablature, pediment
for x in COLUMNS:
    ionic_column(x, 1.0, 0.55, 7.4, "z")
for (y0, y1, d) in ((7.4, 7.52, 0.03), (7.52, 7.66, 0.055)):
    FP.box("Architrave", X0 - d, X1 + d, y0, y1, 0.0, d, "city_marble")
    for W in (FW, FE):
        W.box("Architrave", PZ, FZ, y0, y1, 0.0, d, "city_marble")
SW = 3.62  # half the sign carrier's width: the frieze stops at it
for s in (-1, 1):
    lo, hi = sorted((MC + s * 11.12, MC + s * SW))
    FP.box("Geison", lo, hi, 8.34, 8.44, 0.0, 0.14, "city_marble")
    a = lo + 0.1
    while a + 0.13 < hi:
        FP.box("Dentil", a, a + 0.13, 8.27, 8.34, 0.0, 0.095, "city_marble")
        a += 0.27
    for k in range(6):  # triglyphs along the frieze, a gilt rosette between each pair
        c = MC + s * (4.15 + 1.25 * k)
        for g in (-0.12, 0.0, 0.12):
            FP.box("Triglyph", c + g - 0.045, c + g + 0.045, 7.74, 8.2, 0.0, 0.05, "city_marble")
        if k < 5:
            disc(FP, c + s * 0.625, 7.97, 0.14, 0.0, 0.05, "gold", "Rosette", 14)
    for (w0, w1, d) in ((0.2, 0.07, 0.16), (0.07, 0.0, 0.22)):  # the raking cornice: its top on the roof's slope
        FP.pts("Raking", [(a_, y_ - w_, d_) for (a_, y_) in ((MC + s * 11.0, H), (MC, H + 1.5)) for w_ in (w0, w1) for d_ in (0.0, d)], "city_marble")
    bulbs(FP, [(MC + s * (3.9 + 0.5 * k), 7.59) for k in range(15)], 0.085)
    bulbs(FP, [(MC + s * (0.45 + 0.62 * k), H + 1.5 - 0.135 - 1.5 / 11.0 * (0.45 + 0.62 * k)) for k in range(16)], 0.19)
mask(FP, MC - 4.5, 8.85, 0.36, True)  # either side of the sign, clear of it from the street
mask(FP, MC + 4.5, 8.85, 0.36, False)
for k in range(12):  # coffers under the portico roof
    x = X0 + 0.3 + k * 1.9
    box("CofferRib", x, min(x + 0.2, X1 - 0.02), 7.3, 7.4, PZ + 0.05, FZ, "city_marble", collide=False)
for z in (FZ - 0.18, FZ - 1.2):
    box("CofferRib", X0 + T, X1 - T, 7.31, 7.4, z, z + 0.16, "city_marble", collide=False)
for (a0, a1) in ((X0, X0 + T), (X1 - T, X1)):  # the side walls' ends (antae)
    FP.box("AntaBase", a0 - 0.04, a1 + 0.04, 0.03, 0.4, 0.0, 0.06, "city_marble")
    FP.box("AntaCap", a0 - 0.04, a1 + 0.04, 7.05, 7.4, 0.0, 0.045, "city_marble")

# ---------------------------------------------------------------- the marquee, hung between the middle columns
MX0, MX1, MY0, MY1, MZ0, MZ1 = 3.78, 6.22, 4.95, 6.65, 0.86, 1.14
box("MarqueeBody", MX0, MX1, MY0, MY1, MZ0, MZ1, "velvet", collide=False)
for x in (MX0 + 0.35, MX1 - 0.35):
    tube("MarqueeHanger", (x, 7.4, 1.0), (x, MY1, 1.0), 0.02, "steel_dk", 8)
for (e, s) in ((MX0, -1), (MX1, 1)):
    for y in (5.25, 6.35):
        tube("MarqueeArm", (e, y, 1.0), (e + s * 0.3, y, 1.0), 0.022, "steel_dk", 8)
for (W, right) in ((WF("x", MZ0, -1), -1), (WF("x", MZ1, 1), 1)):
    for (a0, a1, y0, y1) in ((MX0, MX1, MY0, MY0 + 0.14), (MX0, MX1, MY1 - 0.14, MY1), (MX0, MX0 + 0.14, MY0 + 0.14, MY1 - 0.14), (MX1 - 0.14, MX1, MY0 + 0.14, MY1 - 0.14)):
        W.box("MarqueeFrame", a0, a1, y0, y1, 0.0, 0.05, "gold")
    W.box("MarqueeLit", MX0 + 0.14, MX1 - 0.14, MY0 + 0.14, MY1 - 0.14, 0.0, 0.015, "marquee")
    for (text, y, u) in (("TONIGHT", 6.21, 0.05), ("THE BIG", 5.82, 0.07), ("FLUSH", 5.36, 0.09)):
        block_text(lambda p0, p1, q0, q1: W.box("MarqueeLetter", p0, p1, q0, q1, 0.015, 0.026, "black"), text, MC, y, u, right)
    bulbs(W, [(MX0 + 0.07 + 0.23 * k, y) for y in (MY0 + 0.07, MY1 - 0.07) for k in range(11)] + [(x, MY0 + 0.07 + 0.26 * k) for x in (MX0 + 0.07, MX1 - 0.07) for k in range(1, 6)], 0.075, 0.04)

# ---------------------------------------------------------------- side and back walls
BR = [(BREACH[0] - 0.55, BREACH[1] + 0.55, -0.1, 3.95)]
ashlar(FW, PZ, Z1, FZ, Z1, 0.0, [(0.26, 7.4), (3.4, 7.7), (7.2, 7.7), (10.95, 7.7), (14.3, 7.7), (17.55, 7.7)], _g([SIDE] + W_OPEN, 0.16))
ashlar(FE, PZ, Z1, FZ, Z1, 0.0, [(0.26, 7.4), (3.06, 7.7), (6.82, 7.7), (12.65, 7.7), (16.0, 7.7), (19.24, 7.7)], BR + _g(E_OPEN, 0.16))
ashlar(FB, X0, X1, X0, X1, 1.0, [(-5.94, 7.7), (-1.5, 7.7), (2.95, 7.7), (7.4, 7.7), (11.85, 7.7)], _g([BACK], 0.16))
saddle(FB, X0 - 0.17, X1 + 0.17, H, -T - 0.03, 0.19, 0, "city_stone")
for W in (FW, FE):
    saddle(W, FZ, Z1 - 0.02, H, -T - 0.03, 0.19, 0, "city_stone")
for (W, a0, a1, rows) in ((FW, 4.35, 6.85, "bm"), (FW, 8.15, 10.6, "mb"), (FW, 12.0, 13.9, " m"), (FW, 15.25, 17.2, "b "), (FW, 18.45, 19.8, "bb"),
                          (FE, 4.1, 6.45, "m "), (FE, 7.85, 12.2, " m"), (FE, 13.6, 15.65, "bm"), (FE, 16.95, 18.95, "mb"),
                          (FB, -5.0, -1.85, "bm"), (FB, -0.55, 2.6, "mb"), (FB, 3.9, 7.05, "bm"), (FB, 8.35, 11.1, "mb"), (FB, 13.1, 15.4, " b")):
    for (k, (y0, y1)) in enumerate(((1.5, 3.6), (4.75, 7.1))):  # framed panels: bare (b) or with a mask (m)
        if rows[k] != " ":
            relief(W, a0, a1, y0, y1)
            if rows[k] == "m":
                mask(W, (a0 + a1) / 2, (y0 + y1) / 2, 0.55, (a0 + y0) % 2.0 < 1.0, 0.015, "city_stone")

# ---------------------------------------------------------------- windows, doors, poster cases
for (i, (W, q)) in enumerate([(FF, q) for q in S_OPEN] + [(FE, q) for q in E_OPEN] + [(FW, q) for q in W_OPEN]):
    window_open(W, q[0], q[1], q[2], q[3], T, 1030 + i, frame="frame_green")
doorway(FF, DOOR[0], DOOR[1], DOOR[3], T, mk="city_walnut", state="working", paint="paintwood_red")
doorway(FB, BACK[0], BACK[1], BACK[3], T, mk="city_walnut", state="working", paint="paintwood_red")
doorway(FW, SIDE[0], SIDE[1], SIDE[3], T, mk="city_walnut", state="working", paint="paintwood_red")
for s in (-1, 1):
    a = MC + s * 1.86
    FF.box("DoorPilaster", a - 0.17, a + 0.17, 0.3, 3.16, 0.0, 0.1, "city_marble")
    FF.box("DoorPilBase", a - 0.21, a + 0.21, 0.03, 0.3, 0.0, 0.14, "city_marble")
    FF.box("DoorPilCap", a - 0.21, a + 0.21, 3.16, 3.28, 0.0, 0.14, "city_marble")
FF.box("DoorEntab", MC - 2.12, MC + 2.12, 3.28, 3.56, 0.0, 0.12, "city_marble")
FF.box("DoorGeison", MC - 2.24, MC + 2.24, 3.56, 3.66, 0.0, 0.2, "city_marble")
ARC = [math.pi * k / 14 for k in range(15)]
FF.pts("FanBack", [(MC + 1.75 * math.cos(t), 3.66 + 1.75 * math.sin(t), d) for t in ARC for d in (0.0, 0.05)], "velvet")
for (rr, mk) in ((1.6, "neon_red"), (1.15, "neon_yellow"), (0.7, "neon_red")):  # a neon sunrise over the door
    for (t, u) in zip(ARC, ARC[1:]):
        FF.tube("FanNeon", (MC + rr * math.cos(t), 3.7 + rr * math.sin(t), 0.068), (MC + rr * math.cos(u), 3.7 + rr * math.sin(u), 0.068), 0.024, mk, 6)
for k in range(1, 8):
    t = math.pi * k / 8
    FF.tube("FanRay", (MC + 0.8 * math.cos(t), 3.7 + 0.8 * math.sin(t), 0.06), (MC + 1.05 * math.cos(t), 3.7 + 1.05 * math.sin(t), 0.06), 0.02, "gold", 6)
for (k, a) in enumerate((-0.65, 1.35, 8.65, 10.3)):
    poster(FF, a, 1.8, k)
for a in (1.35, 8.65):
    fixture_light("lamp", FF.P(a, 2.5, 0.3), energy=0.9, rng=3.2)
for (a0, a1) in ((-5.3, -2.9), (-1.9, 2.2), (7.8, 11.9), (12.9, 15.3)):
    relief(FF, a0, a1, 4.75, 6.95)

# ---------------------------------------------------------------- the blown-out east wall
glass_record(FE, BREACH[0], BREACH[1], BREACH[2], BREACH[3], T, "hole")
ragged_breach(FE, ragged_rects([BREACH], 1041), 1042, "brick", "city_stone")
ragged_breach(IE, ragged_rects([BREACH], 1043, top_rows=(1, 2)), 1044, "lath", "city_plaster_rose")
low_rubble((16.5, 0.0, 10.0), 1.5, 1045, 26, 16)
low_rubble((14.5, 0.015, 10.0), 1.1, 1046, 16, 8)

# ---------------------------------------------------------------- stairs and the balcony front
stairs("z", LANE[0], LANE[1], 9.8, 4.8, 0.0, 4.0, mk="city_marble", nose="brass")
W = WF("z", LANE[1], 1)
run = lambda a, dy: 0.8 * (9.8 - a) + dy
W.pts("StairSpandrel", [(a, v, d) for (a, v) in ((9.11, 0.2), (5.0, 0.2), (5.0, run(5.0, -0.35))) for d in (0.0, 0.022)], "city_walnut")
W.pts("StairRail", [(a, run(a, dy), d) for a in (9.11, 5.0) for dy in (-0.35, -0.25) for d in (0.0, 0.045)], "gold")
W.box("StairStile", 4.9, 5.0, 0.2, run(5.0, -0.25), 0.0, 0.052, "gold")
W.box("StairPlinth", 4.9, 9.11, 0.03, 0.2, 0.0, 0.038, "city_wood_dark")
RF = WF("x", BZ, 1)
RF.box("BalconyFascia", IX0, IX1, 3.74, 3.95, 0.0, 0.06, "gold")
a = -3.5
while a + 1.5 < IX1:  # swagged velvet panels in gilt frames, a bulb between each pair
    for (p0, p1, q0, q1) in ((a, a + 1.44, 4.12, 4.18), (a, a + 1.44, 4.82, 4.88), (a, a + 0.06, 4.18, 4.82), (a + 1.38, a + 1.44, 4.18, 4.82)):
        RF.box("RailMould", p0, p1, q0, q1, 0.0, 0.035, "gold")
    RF.box("RailField", a + 0.06, a + 1.38, 4.18, 4.82, 0.0, 0.014, "velvet")
    RF.pts("RailSwag", [(a + 0.72 + 0.6 * math.cos(t), 4.74 + 0.4 * math.sin(t), d) for t in [-math.pi * k / 8 for k in range(9)] for d in (0.014, 0.04)], "velvet_dk")
    ball("RailBulb", RF.P(a + 1.5, 4.5, 0.04), 0.045, "bulb", 3, 6)
    a += 1.6

# ---------------------------------------------------------------- panelling and mouldings
F_IN = _g([DOOR], 0.16) + _g(S_OPEN, 0.1)
W_IN = _g([SIDE], 0.16) + _g(W_OPEN, 0.1) + [(4.7, 9.9, -0.1, 4.6)]
E_IN = [(BREACH[0] - 0.55, BREACH[1] + 0.55, -0.1, 3.95)] + _g(E_OPEN, 0.1)


def dado(W, a0, a1, y, holes):
    band(W, a0, a1, y + DADO - 0.04, y + DADO + 0.05, 0.05, "gold", holes)
    band(W, a0, a1, y + (0.03 if y == 0.0 else 0.0), y + 0.16, 0.03, "city_wood_dark", holes)
    a = a0 + 0.12
    while a + 0.7 < a1:
        if not any(h0 < a + 0.7 and h1 > a and q0 < y + 1.0 and q1 > y + 0.3 for (h0, h1, q0, q1) in holes):
            W.box("DadoPanel", a, a + 0.68, y + 0.3, y + 1.04, 0.0, 0.018, "city_oak")
            W.box("DadoField", a + 0.07, a + 0.61, y + 0.37, y + 0.97, 0.018, 0.028, "city_walnut")
        a += 0.84


dado(IF, IX0, IX1, 0.0, F_IN)
dado(IF, IX0, IX1, 4.0, F_IN)
for (W, holes) in ((IW, W_IN), (IE, E_IN)):
    dado(W, IZ0 + 0.06, IZ1 - 0.06, 0.0, holes)
    dado(W, IZ0 + 0.06, BZ - 0.12, 4.0, holes)
    band(W, IZ0 + 0.13, BZ, 3.54, 3.7, 0.06, "gold", holes)
    W.box("CeilMould", IZ0 + 0.13, IZ1 - 0.13, 7.46, 7.58, 0.0, 0.06, "gold")
    W.box("CeilMould", IZ0 + 0.13, IZ1 - 0.13, 7.58, 7.7, 0.0, 0.12, "city_plaster_cream")
dado(IB, IX0 + 0.06, SX0 - 0.06, 0.0, [])
band(IF, IX0, IX1, 3.54, 3.7, 0.06, "gold", F_IN)
for W in (IF, IB):
    W.box("CeilMould", IX0, IX1, 7.46, 7.58, 0.0, 0.06, "gold")
    W.box("CeilMould", IX0, IX1, 7.58, 7.7, 0.0, 0.12, "city_plaster_cream")
exit_sign(IF, MC, 3.36, 1)
exit_sign(IB, (BACK[0] + BACK[1]) / 2, 2.86, -1)
exit_sign(IW, (SIDE[0] + SIDE[1]) / 2, 2.86, -1)
poster(IF, 8.1, 2.3, 1, case=False)
poster(IF, 10.3, 2.3, 2, case=False)
poster(IF, 2.2, 6.2, 3, case=False)
poster(IF, 7.8, 6.2, 0, case=False)
poster(IE, 7.0 - 0.9, 2.3, 0, case=False)
for (W, a0, a1, y0, y1, h) in ((IW, 11.4, 14.3, 3.5, 6.9, True), (IE, 12.8, 15.2, 3.5, 6.9, False)):  # gilt wall panels in the hall
    for (p0, p1, q0, q1) in ((a0, a1, y0, y0 + 0.1), (a0, a1, y1 - 0.1, y1), (a0, a0 + 0.1, y0 + 0.1, y1 - 0.1), (a1 - 0.1, a1, y0 + 0.1, y1 - 0.1)):
        W.box("HallMould", p0, p1, q0, q1, 0.0, 0.05, "gold")
    W.box("HallField", a0 + 0.1, a1 - 0.1, y0 + 0.1, y1 - 0.1, 0.0, 0.015, "velvet")
    mask(W, (a0 + a1) / 2, (y0 + y1) / 2 + 0.2, 0.75, h, 0.015)

# ---------------------------------------------------------------- the stage
FS = WF("x", SZ, -1)
FS.box("StageLip", SX0, SX1, SY - 0.14, SY - 0.02, 0.0, 0.05, "gold")
FS.box("StageFoot", SX0, SX1, 0.03, 0.14, 0.0, 0.04, "city_wood_dark")
for k in range(8):
    a = SX0 + 0.15 + 1.985 * k
    for (p0, p1, q0, q1) in ((a, a + 1.8, 0.24, 0.3), (a, a + 1.8, 0.9, 0.96), (a, a + 0.06, 0.3, 0.9), (a + 1.74, a + 1.8, 0.3, 0.9)):
        FS.box("StageMould", p0, p1, q0, q1, 0.0, 0.03, "gold")
    FS.box("StageField", a + 0.06, a + 1.74, 0.3, 0.9, 0.0, 0.014, "velvet")
for k in range(15):  # footlights: a brass shell behind each bulb
    x = SX0 + 0.75 + 1.035 * k
    _hull("FootShell", [(x + 0.12 * math.cos(t), SY + 0.14 * math.sin(t), SZ + z) for t in [math.pi * i / 6 for i in range(7)] for z in (0.07, 0.09)], "brass", False)
    ball("FootBulb", (x, SY + 0.055, SZ + 0.14), 0.042, "bulb_dead" if k in (4, 11) else "bulb", 3, 6)
    if k in (2, 12):
        fixture_light("lamp", (x, SY + 0.2, SZ + 0.2), energy=1.1, rng=4.5)
# The proscenium beam and the swags hang from the ceiling; the house curtains are torn off over head height.
box("ProsceniumBeam", IX0 + 0.13, IX1 - 0.13, 7.3, 7.7, SZ - 0.05, SZ + 0.14, "city_plaster_cream", collide=False)
PB = WF("x", SZ - 0.05, -1)
PB.box("ProsceniumGilt", IX0 + 0.13, IX1 - 0.13, 7.34, 7.42, 0.0, 0.03, "gold")
for k in range(8):
    c = SX0 + 1.0 + 2.0 * k
    arc = [(-math.pi * i / 10) for i in range(11)]
    _hull("Swag", [(c + 1.0 * math.cos(t), 7.3 + 0.75 * math.sin(t), SZ + z) for t in arc for z in (0.18, 0.28)], "velvet", False)
    for (t, u) in zip(arc, arc[1:]):
        tube("SwagFringe", (c + 0.98 * math.cos(t), 7.3 + 0.76 * math.sin(t), SZ + 0.23), (c + 0.98 * math.cos(u), 7.3 + 0.76 * math.sin(u), SZ + 0.23), 0.035, "gold", 6)
box("SwagBoard", SX0 - 0.1, SX1 + 0.1, 7.29, 7.7, SZ + 0.15, SZ + 0.31, "velvet_dk", collide=False)
tube("CurtainRail", (SX0 - 0.1, 7.5, SZ + 0.5), (SX1 + 0.1, 7.5, SZ + 0.5), 0.03, "brass", 8)
r = rnd(1051)
for (x0, s) in ((SX0, 1), (SX1, -1)):
    for k in range(13):
        a0, a1 = x0 + s * 0.25 * k, x0 + s * 0.25 * (k + 1)
        low = 3.5 + 0.07 * k + r.uniform(0.0, 0.5) + (0.9 if k in (5, 9) else 0.0)
        m = (a0 + a1) / 2
        _hull("Curtain", [(a0, 7.5, SZ + 0.52), (a1, 7.5, SZ + 0.52), (m, 7.5, SZ + 0.4), (a0, low + 0.12, SZ + 0.52), (a1, low, SZ + 0.52), (m, low + r.uniform(-0.1, 0.1), SZ + 0.36)],
              "velvet" if k % 3 else "velvet_dk", False)
for x in (SX0 - 0.02, SX1 + 0.02):
    tube("RailHanger", (x, 7.7, SZ + 0.5), (x, 7.5, SZ + 0.5), 0.02, "brass", 6)

# The painted backdrop: a golden throne on a hill, under a cardboard sun.
IB.box("SetSky", SX0 + 0.1, SX1 - 0.1, SY, 7.0, 0.0, 0.02, "set_sky")
IB.box("SetBatten", SX0, SX1, 7.0, 7.12, 0.0, 0.06, "city_wood")
for (c, w, h, mk, d) in ((-0.2, 2.6, 1.9, "set_hill2", 0.03), (10.4, 2.5, 2.2, "set_hill2", 0.03), (5.0, 4.6, 1.5, "set_hill", 0.042)):
    IB.pts("SetHill", [(c + w * math.cos(t), SY + h * math.sin(t), e) for t in [math.pi * i / 14 for i in range(15)] for e in (0.02, d)], mk)
disc(IB, 9.6, 5.7, 0.7, 0.02, 0.04, "yellow", "SetSun", 22)
for k in range(12):
    t = 2 * math.pi * k / 12
    IB.pts("SetRay", [(9.6 + q * math.cos(t + u), 5.7 + q * math.sin(t + u), e) for (q, u) in ((0.8, -0.09), (0.8, 0.09), (1.15, 0.0)) for e in (0.02, 0.034)], "orange")
for (c, y) in ((0.2, 5.6), (3.3, 6.2), (6.9, 5.1)):
    for (n, (dx, dy, q)) in enumerate(((-0.5, 0.0, 0.3), (0.0, 0.12, 0.42), (0.52, 0.0, 0.32))):
        disc(IB, c + dx, y + dy, q, 0.02, 0.034 + 0.009 * n, "set_cloud", "SetCloud", 16)
TY = SY + 1.35
IB.pts("ThroneTank", [(a, y, e) for (a, y) in ((4.45, TY + 0.75), (5.55, TY + 0.75), (5.62, TY + 1.65), (4.38, TY + 1.65)) for e in (0.042, 0.06)], "gold")
IB.box("ThroneLid", 4.3, 5.7, TY + 1.65, TY + 1.78, 0.042, 0.07, "brass")
IB.pts("ThroneBowl", [(a, y, e) for (a, y) in ((4.2, TY + 0.75), (5.8, TY + 0.75), (5.45, TY + 0.2), (5.3, TY - 0.15), (4.7, TY - 0.15), (4.55, TY + 0.2)) for e in (0.042, 0.072)], "gold_bar")
IB.box("ThroneSeat", 4.12, 5.88, TY + 0.75, TY + 0.87, 0.06, 0.085, "cream")
for k in range(5):  # its crown
    IB.pts("ThroneCrown", [(4.5 + 0.2 * k + p, TY + 1.78 + q, e) for (p, q) in ((0.0, 0.0), (0.2, 0.0), (0.1, 0.32)) for e in (0.042, 0.06)], "gold_bar")

# The light bar over the front row: five cans, one dead (theater.tscn StageSpot0..3 shine from the others).
tube("LightBar", (-0.6, 6.62, 14.3), (12.0, 6.62, 14.3), 0.035, "steel_dk", 8)
for x in (-0.4, 3.9, 9.95, 11.8):
    tube("BarHanger", (x, 7.7, 14.3), (x, 6.62, 14.3), 0.018, "steel_dk", 6)
for (x, ax, mk) in ((0.5, 1.5, "gel_red"), (2.8, 4.0, "gel_amber"), (5.2, 5.0, "bulb_dead"), (9.6, 7.0, "gel_amber"), (11.0, 9.5, "gel_blue")):
    p = Vector((x, 6.3, 14.3))
    u = (Vector((ax, 2.2, 18.2)) - p).normalized()
    tube("CanYoke", (x, 6.62, 14.3), tuple(p), 0.016, "steel_dk", 6)
    tube("StageCan", tuple(p - u * 0.12), tuple(p + u * 0.3), 0.13, "black", 12)
    tube("CanHood", tuple(p + u * 0.3), tuple(p + u * 0.34), 0.155, "steel_dk", 12)
    tube("CanLens", tuple(p + u * 0.34), tuple(p + u * 0.36), 0.115, mk, 12)

# ---------------------------------------------------------------- the roof
caved_roof(ROOF_HOLE[0], ROOF_HOLE[1], ROOF_HOLE[2], ROOF_HOLE[3], 1061)
low_rubble((7.2, 0.015, 13.8), 1.1, 1062, 20, 6, "city_plaster_cream")
for (x, z) in ((-3.8, 6.0), (2.0, 16.8), (13.4, 6.6)):  # vents, low
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 8.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)
box("Drain", 14.6, 14.9, 8.0, 8.02, 16.0, 16.3, "steel_dk", collide=False)

# ---------------------------------------------------------------- lights, each in its fitting
chandelier((MC, 5.9, 12.4), 7.7, dead=(2, 5), energy=2.2, rng=9.0)
for (x, z, live, state) in ((1.2, 6.2, True, "on"), (8.0, 6.2, True, "on"), (12.8, 5.4, True, "flicker"), (-1.8, 9.9, True, "on"), (12.4, 10.0, False, "on")):
    globe(x, z, 3.7, 0.2, live, state)
for (x, z) in ((0.5, 6.0), (9.5, 6.0)):
    globe(x, z, 7.7, 0.7, energy=1.4, rng=6.5)
for (x, z, state) in ((-4.4, 17.4, "on"), (14.4, 17.4, "flicker")):  # work lights in the wings
    pendant(x, z, 7.7, 3.7, True, state, energy=1.2, rng=5.5)

# ---------------------------------------------------------------- tickets, popcorn, plants, grime
r = rnd(1071)
for k in range(90):
    up = k >= 64
    x, z = r.uniform(-3.2, 15.0), r.uniform(3.8, 10.4 if up else 15.1)
    y = 4.0 if up else 0.0
    yaw, kind = r.uniform(0, 180), r.random()
    if not clear_of(SPOTS, x, y, z) or (not up and 4.25 < x < 5.75):
        continue
    top = 4.0 if up else 0.015
    if kind < 0.45:
        obox("Ticket", (x, top + 0.008, z), (0.045, 0.002, 0.022), r.choice(("yellow", "red", "cream")), yaw=yaw)
    elif kind < 0.75:
        obox("Program", (x, top + 0.009, z), (0.08, 0.002, 0.12), r.choice(("paper", "poster3")), yaw=yaw)
    else:
        for _i in range(5):
            obox("FloorPopcorn", (x + r.uniform(-0.18, 0.18), top + 0.014, z + r.uniform(-0.18, 0.18)), (0.016, 0.014, 0.016), "popcorn", yaw=r.uniform(0, 90))
downpipe(FE, 3.87, H - 0.7)
downpipe(FB, 12.75, H - 0.7)
vine(FW, 4.15, 0.1, 5.6, 1081, spread=0.5)
vine(FE, 18.6, 0.1, 5.4, 1082, spread=0.6)
vine(FB, -5.1, 0.1, 5.8, 1083, spread=0.6)
for (W, a0, a1, s) in ((FW, PZ, SIDE[0] - 0.5, 1084), (FW, SIDE[1] + 0.5, Z1, 1085), (FE, PZ, BREACH[0] - 0.6, 1086), (FE, BREACH[1] + 0.6, Z1, 1087), (FB, X0, BACK[0] - 0.5, 1088)):
    weeds_along(W, a0, a1, s)
for (W, a, y, w, h) in ((FW, 11.2, 4.5, 1.2, 0.5), (FE, 13.2, 4.5, 1.0, 0.5), (IW, 10.4, 6.3, 0.9, 1.3), (IE, 9.8, 6.4, 1.2, 1.4), (IE, 4.2, 2.6, 0.9, 1.2)):
    W.decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks", d=0.012)
r = rnd(1091)
for (W, a0, a1) in ((FF, X0 + 0.5, X1 - 0.8), (FW, FZ + 0.5, Z1 - 0.8), (FE, FZ + 0.5, Z1 - 0.8), (FB, X0 + 0.5, X1 - 0.8)):
    a = a0
    while a < a1:
        w = r.uniform(0.25, 0.6)
        streak(W, a, a + w, 7.25 - r.uniform(0.5, 1.3), 7.25, 0.018)
        a += w + r.uniform(0.9, 2.0)
