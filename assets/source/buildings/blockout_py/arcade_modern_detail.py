# PIXEL PUNKS, detail pass. Run from arcade_modern.py after the blockout pieces exist (start(..., detail=True)).
# Modern angular family (modern.py), the bright one: the walls are screens of square panels (pixel art on
# the flanks, a dissolve up the two folded fins), neon down the folds; inside, a split-level hall with a
# giant hanging pixel heart, a stair of light, rows of cabinets and a prize wall.
# Detail adds no collision (the blockout's bodies stay as they are); the solid furniture is the kit's,
# placed in props/buildings/arcade_modern.tscn, which also has the neon's lights. Godot world coordinates.
# Names from arcade_modern.py: T, X0, X1, Z0, Z1, FZ, H, DOOR, SHOW_W, SHOW_E, BIG, W_OPEN, E_OPEN, BACK,
# LANE, MZ, HOLE.
exec(open(PY + "modern.py").read())
EMIT.update({"lit_blue": (0.10, 0.35, 1.0), "lit_pink": (1.0, 0.16, 0.48), "lit_yellow": (1.0, 0.72, 0.12)})
EMIT_STRENGTH.update({"lit_blue": 0.8, "lit_pink": 0.8, "lit_yellow": 0.7})

IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, FZ + T, Z1 - T  # the rooms' inner faces
NOSE, NOSE_H = Z0 + 0.2, 4.6  # the fins' outer edge, and its height
BLUE, YEL, PINK, WHITE, DARK = "city_panel_blue", "city_panel_yellow", "city_panel_pink", "city_panel_white", "city_panel_dark"


def _inside(p):
    return IX0 - 0.01 < p.x < IX1 + 0.01 and IZ0 - 0.01 < p.z < IZ1 + 0.01 and p.y < 7.99


def _rule(shell, base, c, n):
    if shell == "ramp":
        return None  # drawn as steps below
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "RoofCanopy":
        return YEL if n.y > 0.3 else (WHITE if n.y < -0.3 else YEL)
    if base == "WallFin":
        return PINK if n.y > 0.1 else DARK
    if shell == "floor":
        return "city_carpet_blue" if n.y > 0.9 else ("city_ceiling_tile" if n.y < -0.9 else WHITE)
    if shell == "roof":
        return "city_roof_tar" if n.y > 0.9 else ("city_ceiling_tile" if n.y < -0.9 else "city_concrete")
    if n.y <= 0.3 and _inside(c + n * 0.05):
        return "city_plaster_yellow" if c.y > 3.85 else BLUE
    return DARK


cut_levels([o for o in shells() if o["shell"] == "panel2"], (3.85, 7.99))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("arcade_modern")

FS, FN, FW, FE = WF("x", FZ, -1), WF("x", Z1, 1), WF("z", X0, -1), WF("z", X1, 1)
IS, IN, IW, IE = (W.inner(T) for W in (FS, FN, FW, FE))

# ---------------------------------------------------------------- floors
box("FloorPlate", IX0, IX1, 0.0, 0.015, FZ + 0.02, MZ, "city_tile_cream", collide=False)
box("FloorPlate", IX0, IX1, 0.0, 0.015, MZ, IZ1, "city_carpet_blue", collide=False)
box("CarpetStrip", IX0 + 0.06, LANE[0] - 0.06, 0.005, 0.034, MZ - 0.05, MZ + 0.05, "brass", collide=False)
box("CarpetStrip", LANE[1] + 0.06, IX1 - 0.06, 0.005, 0.034, MZ - 0.05, MZ + 0.05, "brass", collide=False)
r = rnd(1901)
for i in range(24):  # pixels scattered over the front hall's tiles, thicker towards the carpet
    for j in range(9):
        x, z = IX0 + 0.6 * i, IZ0 + 0.1 + 0.6 * j
        if LANE[0] - 0.7 < x < LANE[1] + 0.1 and z > 3.0 or x + 0.6 > IX1:
            continue
        if r.random() < 0.1 + 0.055 * j and z + 0.6 < MZ - 0.06:
            box("FloorPixel", x + 0.01, x + 0.59, 0.004, 0.03, z + 0.01, z + 0.59, r.choice(("city_tile_teal", "city_tile_black", "city_tile_teal")), collide=False)
box("DoorSill", DOOR[0] + 0.01, DOOR[1] - 0.01, 0.0, 0.03, FZ + 0.01, IZ0 - 0.01, "steel", collide=False)
box("DoorSill", BACK[0] + 0.01, BACK[1] - 0.01, 0.0, 0.03, IZ1 + 0.01, Z1 - 0.01, "steel", collide=False)

# ---------------------------------------------------------------- windows: whole ones (solid), smashed ones (open)
GE = [(9.2, 13.8, 5.0, 6.6)]
GN = [(20.0, 23.6, 5.0, 6.6), (24.6, 28.2, 5.0, 6.6)]
for (W, rects, seed) in ((FE, GE, 1910), (FN, GN, 1912)):
    for (k, (a0, a1, y0, y1)) in enumerate(rects):
        glazed(W, a0, a1, y0, y1, T, int(round((a1 - a0) / 1.15)), seed + k, lining=WHITE, dirty=0.25)
slim_open(FS, *SHOW_W, T, 1916)
slim_open(FS, *SHOW_E, T, 1917)
slim_open(FS, *BIG, T, 1918, nx=4)
slim_open(FW, *W_OPEN, T, 1919)
slim_open(FE, *E_OPEN, T, 1920)

# ---------------------------------------------------------------- the pixel walls
PX = 0.62
ART_POOP = ("....KK....", "...KBBK...", "..KBBBBK..", "..KBBBBK..", ".KBBBBBBK.", ".KWWBBWWK.", "KBWKBBWKBK", "KBBBBBBBBK", "KBBPPPPBBK", ".KKKKKKKK.")
ART_PLUNGER = ("....OO....", "....OO....", "....OO....", "....OO....", "....OO....", "..KRRRRK..", ".KRRWRRRK.", ".KRRRRRRK.", "KRRRRRRRRK", "KKKKKKKKKK")
INK = {"K": DARK, "B": "city_panel_orange", "W": WHITE, "P": PINK, "O": YEL, "R": PINK}
ROWS = 13


def art_wall(art, i0, j0, field, spark):
    """pick() for cladding: the picture's cells from column i0, its foot on row j0; else the field."""
    n, m = len(art[0]), len(art)

    def pick(i, j, r_):
        if i0 <= i < i0 + n and j0 <= j < j0 + m:
            ch = art[m - 1 - (j - j0)][i - i0]
            if ch in INK:
                return INK[ch]
        return spark if (7 * i + 11 * j) % 31 == 4 else (WHITE if (5 * i + 3 * j) % 37 == 9 else field)
    return pick


ph = (H - 0.7) / ROWS
WL = Z1 - FZ
cladding(FW, FZ, Z1, 0.3, H - 0.4, _g([W_OPEN], 0.1), art_wall(ART_PLUNGER, 0, 1, BLUE, YEL), 1931, pw=WL / 20, ph=ph, gone=0.008)
cladding(FE, FZ, Z1, 0.3, H - 0.4, _g([E_OPEN] + GE, 0.1), art_wall(ART_POOP, 9, 0, BLUE, PINK), 1932, pw=WL / 20, ph=ph, gone=0.008)
cladding(FN, X0, X1, 0.3, H - 0.4, _g(GN, 0.1) + _g([BACK], 0.16), lambda i, j, r_: YEL if (3 * i + 5 * j) % 19 == 2 else (PINK if (7 * i + 2 * j) % 29 == 5 else BLUE), 1933, pw=0.94, ph=0.94, gone=0.015)
cladding(FS, 22.02, 30.18, 0.3, H - 0.4, _g([SHOW_W, SHOW_E, BIG], 0.1) + _g([DOOR], 0.16) + [(23.1, 29.1, 4.1, 4.42), (23.0, 29.2, 6.72, 8.12)], lambda i, j, r_: YEL if (i + j) % 2 else WHITE, 1934, pw=0.68, ph=ph, gone=0.0)


def dissolve(i, j, r_):
    """Pink breaking up into blue from the top down."""
    return PINK if ((i * 37 + j * 53 + i * j * 7) % 13) < j * 1.05 - 1.0 else (YEL if (i * 5 + j * 7) % 23 == 3 else BLUE)


def up_fin(s):
    return NOSE_H + (H - NOSE_H) * s


FINL = math.hypot(22.0 - X0, FZ - NOSE)
FINS = []
for (xa, xb, W) in ((X0, 22.0, FW), (X1, 30.2, FE)):
    sg = 1.0 if xb > xa else -1.0
    F = PF((xa, 0.0, NOSE), (xb - xa, 0.0, FZ - NOSE), (0, 1, 0))  # the fold: a = from its nose to the front wall
    if F.n.z > 0.0:
        F.n = -F.n
    FINS.append((F, xa, sg))
    clipped(F, 0.03, FINL - 0.02, 0.3, H, lambda a: up_fin(a / FINL) - 0.1, False, dissolve, FINL / 7, ph)
    clipped(W, NOSE + 0.02, FZ, 0.3, H, lambda z: up_fin((z - NOSE) / (FZ - NOSE)) - 0.1, False, dissolve, 0.57, ph)
    # neon down the nose and up the fold's brow
    F.tube("FinNeon", (0.08, 0.4, 0.085), (0.08, NOSE_H - 0.12, 0.085), 0.026, "neon_pink", 8)
    F.tube("FinNeon", (0.12, NOSE_H - 0.05, 0.085), (FINL - 0.16, up_fin(1.0 - 0.16 / FINL) - 0.12, 0.085), 0.026, "neon_cyan", 8)
    for k in range(5):
        y = 0.6 + 0.9 * k
        F.box("NeonClip", 0.055, 0.105, y - 0.03, y + 0.03, 0.03, 0.075, "steel_dk")
        a = 0.35 + (FINL - 0.9) * k / 4
        yy = up_fin(a / FINL) - 0.09
        F.box("NeonClip", a - 0.03, a + 0.03, yy - 0.06, yy + 0.02, 0.0, 0.075, "steel_dk")
    F.box("FinFoot", 0.0, FINL - 0.07, 0.0, 0.28, 0.0, 0.07, "city_concrete")
    W.box("FinFoot", NOSE, FZ, 0.0, 0.28, 0.0, 0.07, "city_concrete")


def pf_text(F, text, a, y, u, mk, d, t, base="BigLetter"):
    right = 1 if F.u.dot(Vector((0, 1, 0)).cross(F.n)) > 0.0 else -1
    block_text(lambda a0, a1, y0, y1: F.box(base, a0, a1, y0, y1, d, d + t, mk), text, a, y, u, right)


for ((F, xa, sg), word) in zip(FINS, ("MORE", "PLAY")):  # a word down each fold
    for (k, ch) in enumerate(word):
        pf_text(F, ch, 2.1, 5.35 - 1.2 * k, 0.19, "neon_yellow", 0.04, 0.09)

for (W, a0, a1, holes) in ((FS, 22.1, 30.1, [DOOR]), (FW, FZ, Z1, []), (FE, FZ, Z1, []), (FN, X0, X1, [BACK])):
    band(W, a0, a1, 0.0, 0.28, 0.07, "city_concrete", _g(holes, 0.14))
for (W, a0, a1) in ((FS, 22.0, 30.2), (FW, FZ, Z1), (FE, FZ, Z1), (FN, X0, X1)):
    saddle(W, a0, a1, H, -T - 0.02, 0.12, 0.0, YEL)
    W.box("DripBand", a0, a1, H - 0.36, H - 0.28, 0.0, 0.065, WHITE)

# ---------------------------------------------------------------- the canopy and the doors
CA, CB = 23.1, 29.1
cy = lambda z: 3.2 + 1.2 * (z - NOSE) / (FZ - NOSE)
for k in range(1, 8):
    x = CA + (CB - CA) * k / 8
    _hull("CanopySeam", [(x + e, cy(z) + t, z) for e in (-0.015, 0.015) for z in (NOSE + 0.02, FZ - 0.02) for t in (0.0, 0.04)], WHITE, False)
box("CanopyLip", CA - 0.04, CB + 0.04, 2.88, 3.17, NOSE - 0.06, NOSE, DARK, collide=False)
LIP = WF("x", NOSE - 0.06, -1)
for k in range(20):  # chasing bulbs along the lip
    x = CA + 0.14 + (CB - CA - 0.28) * k / 19
    disc(LIP, x, 3.025, 0.07, 0.0, 0.03, ("lit_yellow", "lit_pink", "lit_blue")[k % 3] if k not in (6, 15) else "bulb_dead", "LipBulb", 10)
for x in (24.2, 26.1, 28.0):  # cans under it: each hangs from the sloping soffit
    z = 1.35
    y = cy(z) - 0.3
    tube("CanopyCan", (x, y + 0.04, z), (x, y - 0.1, z), 0.11, WHITE, 14)
    tube("CanopyLens", (x, y - 0.09, z), (x, y - 0.115, z), 0.085, "bulb", 14)
doorway(FS, DOOR[0], DOOR[1], DOOR[3], T, mk=YEL, state="empty")
doorway(FN, BACK[0], BACK[1], BACK[3], T, mk=WHITE, state="working", paint="doorpaint_red")
exit_sign(IS, 26.1, 2.95, right_of(IS))
exit_sign(IN, 30.85, 2.95, right_of(IN))
FN.box("DockLamp", 30.7, 31.0, 2.88, 3.02, 0.0, 0.2, "steel_dk")
FN.box("DockLens", 30.73, 30.97, 2.855, 2.88, 0.05, 0.18, "sec_light")
fixture_light("bulb", FN.P(30.85, 2.7, 0.2), energy=1.1, rng=5.0)
for a in (21.2, 24.6):
    FN.box("Grille", a - 1.0, a + 1.0, 1.0, 2.3, 0.04, 0.07, "steel_dk")
    for k in range(8):
        FN.pts("Louvre", [(b, 1.07 + 0.15 * k + q, d) for b in (a - 0.92, a + 0.92) for (q, d) in ((0.0, 0.13), (0.02, 0.13), (0.1, 0.07), (0.12, 0.07))], "city_panel_gray")

# ---------------------------------------------------------------- the stair of light, the upper floor's edge
stairs("z", LANE[0], LANE[1], IZ0 + 0.8, MZ, 0.0, 4.0, mk=WHITE, nose="lit_blue")
for (W, s) in ((WF("z", LANE[0], -1), 0), (WF("z", LANE[1], 1), 1)):  # its flanks: equalizer bars under the slope
    n = 14
    z0, z1 = IZ0 + 1.2, MZ - 0.05
    W.pts("Flank", [(z, y, d) for (z, y) in ((z0 - 0.15, 0.0), (MZ, 0.0), (MZ, 3.66)) for d in (0.0, 0.03)], BLUE)
    for k in range(n):
        a = z0 + (z1 - z0) * (k + 0.5) / n
        top = 0.8 * (a - 0.17 - IZ0 - 0.8) - 0.4
        hgt = top * (0.45 + 0.5 * abs(math.sin(k * 1.7 + s)))
        y = 0.12
        while y + 0.12 < hgt:
            W.box("FlankPixel", a - 0.13, a + 0.13, y, y + 0.12, 0.03, 0.045, "lit_yellow" if y < 1.0 else ("lit_pink" if y < 2.0 else "neon_cyan"))
            y += 0.17
BR = WF("x", MZ, 1)  # the stair's back, under the upper floor
BR.box("BackPanel", LANE[0], LANE[1], 0.02, 3.6, 0.0, 0.03, PINK)
sign_text(BR, "INSERT COIN", 26.1, 2.9, 0.075, "neon_yellow", 0.03, 0.03, "NeonLetter")
EDGE = WF("x", MZ, -1)
for (a0, a1) in ((IX0, LANE[0]), (LANE[1], IX1)):
    edge_band(EDGE, a0, a1, 4.0, PINK, "neon_cyan")
    rail_stubs((a0, MZ + 0.09), (a1, MZ + 0.09), 4.0, 1950 + int(a0))

# ---------------------------------------------------------------- the giant pixel heart over the front hall
HEART = (".KK...KK.", "KPPK.KPPK", "KPWPKPPPK", "KPPPPPPPK", ".KPPPPPK.", "..KPPPK..", "...KPK...", "....K....")
HX, HY, HZ, HU = 30.6, 6.0, 5.3, 0.3
for (j, row) in enumerate(HEART):
    for (i, ch) in enumerate(row):
        if ch == ".":
            continue
        x, y = HX + (i - 4) * HU, HY + (3.5 - j) * HU
        dp = 0.15 if ch == "K" else 0.11
        box("HeartPixel", x - HU / 2 + 0.006, x + HU / 2 - 0.006, y - HU / 2 + 0.006, y + HU / 2 - 0.006, HZ - dp, HZ + dp, {"K": DARK, "P": "lit_pink", "W": "poster_lit"}[ch], collide=False)
box("HeartBar", HX - 1.22, HX + 1.22, HY + 1.18, HY + 1.24, HZ - 0.04, HZ + 0.04, "steel_dk", collide=False)
for x in (HX - 0.9, HX + 0.9):
    tube("HeartWire", (x, HY + 1.2, HZ), (x, 7.7, HZ), 0.012, "steel_dk", 6)

# ---------------------------------------------------------------- inner walls: pixel dado, pixel pictures, neon, scores
r = rnd(1961)
for (W, a0, a1, holes) in ((IW, IZ0, IZ1, []), (IE, IZ0, IZ1, [E_OPEN]), (IN, IX0, IX1, [BACK]), (IS, IX0, IX1, [DOOR, SHOW_W, SHOW_E])):
    band(W, a0, a1, 0.015, 0.2, 0.025, DARK, _g([h for h in holes if h[2] == 0.0], 0.16))
    n = int((a1 - a0) / 0.3)
    u = (a1 - a0) / n
    for i in range(n):  # a ragged skyline of square tiles
        hh = 1 + int(2.4 * abs(math.sin(i * 0.7)) + r.random() * 1.4)
        for j in range(hh):
            b0, b1, y0, y1 = a0 + i * u + 0.005, a0 + (i + 1) * u - 0.005, 0.22 + 0.3 * j, 0.51 + 0.3 * j
            if any(h[0] - 0.2 < b1 and h[1] + 0.2 > b0 and h[2] - 0.2 < y1 and h[3] + 0.2 > y0 for h in holes):
                continue
            if r.random() < 0.94:
                W.box("DadoPixel", b0, b1, y0, y1, 0.0, 0.02, (PINK, YEL, WHITE, BLUE)[(i + 2 * j + (i // 5)) % 4])
for (W, a0, a1) in ((IW, MZ, IZ1), (IE, MZ, IZ1), (IN, IX0, IX1)):
    band(W, a0, a1, 4.0, 4.14, 0.02, DARK)


def pixel_picture(W, a, y, u, rows, ink, d=0.0):
    _pixels("WallPixel", lambda b, a0, a1, y0, y1, mk: W.box(b, a + a0 + 0.004, a + a1 - 0.004, y + y0 + 0.004, y + y1 - 0.004, d, d + 0.03, mk), rows, u, ink)


SHIP = ("....Y....", "...YYY...", "...YCY...", "..YYCYY..", ".YYYYYYY.", "YY.YYY.YY", "Y..P.P..Y")
MUG = ("KKKKKKK..", "KWWWWWKKK", "KWPWPWK.K", "KWWWWWK.K", "KWPPPWKKK", "KWWWWWK..", ".KKKKK...")
GLOW = {"Y": "lit_yellow", "C": "neon_cyan", "P": "lit_pink", "W": "poster_lit", "K": DARK, "B": "lit_blue"}
pixel_picture(IW, 6.0, 5.9, 0.28, SHIP, GLOW)
pixel_picture(IE, 5.8, 5.6, 0.28, MUG, GLOW)
sign_text(IW, "GAME ON", 6.0, 3.5, 0.11, "neon_pink", 0.0, 0.03, "NeonLetter")
sign_text(IE, "NO LAG", 4.4, 3.4, 0.09, "neon_cyan", 0.0, 0.03, "NeonLetter")
sign_text(IN, "UPPER DECK", 31.0, 6.1, 0.07, "neon_pink", 0.0, 0.03, "NeonLetter")
# the high scores, over the back row
IN.box("ScoreBoard", 20.2, 28.2, 2.35, 3.55, 0.0, 0.06, "black")
for (p0, p1, q0, q1) in ((20.1, 28.3, 3.55, 3.63), (20.1, 28.3, 2.27, 2.35), (20.1, 20.2, 2.35, 3.55), (28.2, 28.3, 2.35, 3.55)):
    IN.box("ScoreRim", p0, p1, q0, q1, 0.0, 0.09, YEL)
sign_text(IN, "HIGH SCORES", 24.2, 3.28, 0.05, "neon_yellow", 0.06, 0.02, "ScoreLetter")
for (k, (nm, mk)) in enumerate((("POO", "lit_pink"), ("PEE", "neon_cyan"), ("BUM", "lit_yellow"), ("LOO", "neon_green"))):
    a = 27.2 - 2.0 * k
    sign_text(IN, nm, a, 2.86, 0.05, mk, 0.06, 0.015, "ScoreLetter")
    for q in range(7):
        IN.box("ScoreDigit", a - 0.42 + 0.12 * q, a - 0.34 + 0.12 * q, 2.5, 2.62, 0.06, 0.072, mk if q < 6 - k else "steel_dk")

# ---------------------------------------------------------------- the prize wall, behind the counter (west)
PZ0, PZ1 = 9.1, 13.3
IW.box("PrizeBack", PZ0, PZ1, 0.9, 3.2, 0.02, 0.05, PINK)
for (p0, p1, q0, q1) in ((PZ0 - 0.08, PZ0, 0.82, 3.28), (PZ1, PZ1 + 0.08, 0.82, 3.28), (PZ0, PZ1, 3.2, 3.28), (PZ0, PZ1, 0.82, 0.9)):
    IW.box("PrizeFrame", p0, p1, q0, q1, 0.0, 0.3, WHITE)
sign_text(IW, "PRIZES", (PZ0 + PZ1) / 2, 2.9, 0.085, "neon_yellow", 0.05, 0.03, "NeonLetter")
r = rnd(1971)
for (j, y) in enumerate((0.95, 1.5, 2.05)):
    IW.box("PrizeShelf", PZ0 + 0.01, PZ1 - 0.01, y, y + 0.03, 0.05, 0.28, WHITE)
    IW.box("PrizeGlow", PZ0 + 0.05, PZ1 - 0.05, y + 0.005, y + 0.025, 0.28, 0.295, "neon_cyan")
    a = PZ0 + 0.2
    while a < PZ1 - 0.15:
        (px, _y, pz), c, k = IW.P(a, 0.0, 0.16), r.choice(("yellow", "orange", "blue", "green", "purple", "red", "cream")), r.random()
        yy = y + 0.03
        if k < 0.4:  # a plush
            q = r.uniform(0.08, 0.11)
            ball("PrizePlush", (px, yy + q * 1.02, pz), q, c, 5, 10)
            for s in (-1, 1):
                ball("PrizeEar", (px, yy + q * 1.85, pz + s * q * 0.62), q * 0.34, c, 4, 8)
                ball("PrizeEye", (px + q * 0.84, yy + q * 1.3, pz + s * q * 0.34), 0.014, "black", 3, 6)
        elif k < 0.7:  # a boxed toy
            hh = r.uniform(0.1, 0.17)
            obox("PrizeBox", (px, yy + hh + 0.003, pz), (0.07, hh, 0.085), c)
            obox("PrizeWindow", (px + 0.074, yy + hh * 1.1, pz), (0.005, hh * 0.5, 0.055), "poster1")
        elif k < 0.88:
            lathe("PrizeMug", px, pz, [(yy + 0.002, 0.05), (yy + 0.12, 0.055)], c, 10)
        a += r.uniform(0.24, 0.34)
for k in range(3):
    IW.box("PriceCard", PZ0 + 0.7 + 1.3 * k, PZ0 + 1.0 + 1.3 * k, 1.36, 1.48, 0.05, 0.06, "paper")

# ---------------------------------------------------------------- roof hole, vents
caved_roof(HOLE[0], HOLE[1], HOLE[2], HOLE[3], 1981)
low_rubble((21.6, 0.024, 5.5), 0.9, 1982, 13, 3, "city_concrete")
for (x, z) in ((30.5, 12.4), (25.0, 12.8), (31.0, 5.0)):
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 8.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)

# ---------------------------------------------------------------- room lights, each in its fitting
for (x, top, z, ax, drop, state) in ((21.4, 3.7, 10.2, "x", 0.12, "on"), (21.4, 3.7, 13.0, "x", 0.12, "flicker"), (26.0, 3.7, 10.3, "x", 0.12, "on"), (26.0, 3.7, 13.2, "x", 0.12, "on"), (31.2, 3.7, 10.4, "z", 0.12, "on"),
                                     (21.6, 7.7, 11.6, "x", 0.4, "on"), (26.1, 7.7, 11.6, "x", 0.4, "on"), (30.8, 7.7, 11.6, "x", 0.4, "on"), (26.1, 7.7, 5.4, "z", 1.2, "on"), (19.9, 7.7, 7.6, "x", 2.6, "on"), (32.6, 7.7, 7.6, "x", 2.6, "on")):
    linear_light((x, top, z), 1.4 if x in (19.9, 32.6) else 2.2, ax, drop=drop, state=state, energy=1.5, rng=8.0)


# ---------------------------------------------------------------- tickets, tokens, cups, grime
def _litter_ok(x, y, z):
    if not clear_of(SPOTS, x, y, z):
        return False
    if y > 0.0:
        return z > MZ + 0.5
    return not (LANE[0] - 0.4 < x < LANE[1] + 0.4 and z < MZ + 0.4) and z > MZ + 0.4


r = rnd(1991)
for _k in range(170):
    y = r.choice((0.0, 4.0))
    x, z = r.uniform(IX0 + 0.5, IX1 - 0.5), r.uniform(MZ, IZ1 - 0.5)
    yaw, kind = r.uniform(0, 180), r.random()
    if not _litter_ok(x, y, z):
        continue
    top = 0.015 if y == 0.0 else y
    if kind < 0.6:  # a strip of tickets
        for q in range(r.randint(1, 4)):
            c_, s_ = math.cos(math.radians(yaw)) * 0.095 * q, -math.sin(math.radians(yaw)) * 0.095 * q
            obox("Ticket", (x + c_, top + 0.009, z + s_), (0.043, 0.002, 0.024), "orange", yaw=yaw)
    elif kind < 0.8:
        lathe("Token", x, z, [(top + 0.007, 0.022), (top + 0.013, 0.022)], "gold", 10)
    else:
        c_, s_ = math.cos(math.radians(yaw)) * 0.06, math.sin(math.radians(yaw)) * 0.06
        tube("Cup", (x - c_, top + 0.044, z - s_), (x + c_, top + 0.044, z + s_), 0.036, r.choice(("red", "blue", "yellow")), 10)
vine(FN, 33.0, 0.1, 5.2, 1992, spread=0.4)
vine(FW, 14.2, 0.1, 4.4, 1993, spread=0.5)
for (W, a0, a1, s) in ((FW, FZ, Z1, 1994), (FE, FZ, Z1, 1995), (FN, X0, BACK[0] - 0.6, 1996)):
    weeds_along(W, a0, a1, s)
r = rnd(1997)
for (W, a0, a1) in ((FW, FZ + 0.5, Z1 - 0.8), (FE, FZ + 0.5, Z1 - 0.8), (FN, X0 + 0.5, X1 - 0.8)):
    a = a0
    while a < a1:
        w = r.uniform(0.2, 0.5)
        streak(W, a, a + w, H - 0.45 - r.uniform(0.6, 1.8), H - 0.45, 0.05)
        a += w + r.uniform(1.8, 3.6)
