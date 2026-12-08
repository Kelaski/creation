# CLUB FLUSH, detail pass. Run from nightclub.py after the blockout pieces exist (start(..., detail=True)).
# Modern angular family (modern.py): near-black cassettes with purple diagonals, neon along every edge, a
# slide for a roof; inside, a lit dance floor under a light truss, a bar, a DJ, a mezzanine round the void
# and a staff room under the slide.
# Detail adds no collision: the blockout's bodies (the smooth slide above all) stay as they are, and what
# lies on the slide is a few mm of paint. The solid furniture is the kit's, placed in
# props/buildings/nightclub.tscn, which also has the colored lights. Godot world coordinates.
# Names from nightclub.py: T, X0, XM, X1, Z0, Z1, H, DOOR, BACK, STAFF, MID, N_OPEN, E_OPEN, LANE, VOID, HOLE.
exec(open(PY + "modern.py").read())
EMIT.update({"neon_purple": (0.72, 0.30, 1.0), "floor_pink": (1.0, 0.12, 0.48), "floor_cyan": (0.05, 0.62, 0.95), "floor_violet": (0.42, 0.14, 0.95), "floor_gold": (1.0, 0.58, 0.08)})
EMIT_STRENGTH.update({"neon_purple": 1.4, "floor_pink": 0.5, "floor_cyan": 0.5, "floor_violet": 0.6, "floor_gold": 0.45})

IX0, MX, IX1, IZ0, IZ1 = X0 + T, XM + T, X1 - T, Z0 + T, Z1 - T  # the rooms' inner faces
RUN = Z1 - IZ0  # the slide: 8 m up over this


def slide_y(z):
    return 8.0 * (Z1 - z) / RUN


def _inside(p):
    if not IZ0 - 0.01 < p.z < IZ1 + 0.01:
        return False
    return (MX - 0.01 < p.x < IX1 + 0.01 and p.y < 7.99) or (IX0 - 0.01 < p.x < XM + 0.01 and p.y < slide_y(p.z))


def _rule(shell, base, c, n):
    if shell == "ramp":
        return None  # drawn as steps below
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "RoofSlide":
        return "city_panel_purple" if n.y > 0.5 else ("city_plaster_blue" if n.y < -0.5 else "city_panel_dark")
    if shell == "floor":
        return "city_carpet_purple" if n.y > 0.9 else "city_panel_dark"
    if shell == "roof":
        return "city_roof_tar" if n.y > 0.9 else ("city_panel_dark" if n.y < -0.9 else "city_concrete")
    if n.y <= 0.3 and _inside(c + n * 0.05):
        return "city_plaster_night" if c.x + n.x * 0.05 > XM + 0.1 else "city_plaster_blue"
    return "city_panel_dark"


_nv = Vector((0.0, RUN, 8.0)).normalized()
cut_shells([o for o in shells() if o["base"] == "WallMid"], (XM, 0.0, Z1), tuple(_nv))
cut_levels([o for o in shells() if o["shell"] == "panel"], (3.85, 7.99))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("nightclub")

FN, FE, FS, FW = WF("x", Z1, 1), WF("z", X1, 1), WF("x", Z0, -1), WF("z", X0, -1)
IN, IE, IS = (W.inner(T) for W in (FN, FE, FS))
FM = WF("z", XM, -1)  # the hall's west wall, from the slide (above it) and the staff room (under it)
IM = FM.inner(T)  # the same wall from the hall: the bar's wall

# ---------------------------------------------------------------- floors
box("FloorPlate", MX, IX1, 0.0, 0.015, IZ0, IZ1, "city_tile_black", collide=False)
box("FloorPlate", IX0, XM, 0.0, 0.015, IZ0, Z1 - 0.75, "city_lino", collide=False)
for (x0, x1, z0, z1) in ((XM, MX, MID[0], MID[1]), (DOOR[0], DOOR[1], IZ1, Z1), (BACK[0], BACK[1], Z0, IZ0), (STAFF[0], STAFF[1], Z0, IZ0)):
    box("DoorSill", x0 + 0.01, x1 - 0.01, 0.0, 0.03, z0 + 0.01, z1 - 0.01, "steel", collide=False)
box("DoorMat", 33.7, 35.5, 0.015, 0.026, -14.6, -12.5, "rubber", collide=False)
for k in range(5):
    box("MatRib", 33.8, 35.4, 0.026, 0.034, -14.45 + 0.4 * k, -14.25 + 0.4 * k, "black", collide=False)
# The dance floor: lit squares in a steel grid, some dead, some smashed.
DX0, DX1, DZ0, DZ1 = 32.0, 37.4, -24.0, -16.0
box("DanceBase", DX0 - 0.03, DX1 + 0.03, 0.015, 0.027, DZ0 - 0.03, DZ1 + 0.03, "steel_dk", collide=False)
for (x0, x1, z0, z1) in ((DX0 - 0.14, DX1 + 0.14, DZ0 - 0.14, DZ0 - 0.04), (DX0 - 0.14, DX1 + 0.14, DZ1 + 0.04, DZ1 + 0.14), (DX0 - 0.14, DX0 - 0.04, DZ0 - 0.04, DZ1 + 0.04), (DX1 + 0.04, DX1 + 0.14, DZ0 - 0.04, DZ1 + 0.04)):
    box("DanceRim", x0, x1, 0.015, 0.042, z0, z1, "chrome", collide=False)
r = rnd(1801)
for i in range(6):
    for j in range(9):
        x0, z0, w, h = DX0 + 0.9 * i, DZ0 + 8.0 / 9 * j, 0.9, 8.0 / 9
        t = r.random()
        mk = ("floor_pink", "floor_cyan", "floor_violet", "floor_gold")[(i + 2 * j + (i * j) % 3) % 4]
        if t < 0.06:  # smashed: the lamp box under it, a few crumbs
            for _k in range(6):
                px, pz, s, a = x0 + r.uniform(0.15, w - 0.15), z0 + r.uniform(0.15, h - 0.15), r.uniform(0.03, 0.07), r.uniform(0, 6)
                _hull("GlassCrumb", [(px + s * math.cos(q), y, pz + s * math.sin(q)) for q in (a, a + 1.9, a + 4.0) for y in (0.034, 0.041)], "city_glass", False)
            continue
        box("DanceTile", x0 + 0.02, x0 + w - 0.02, 0.027, 0.036, z0 + 0.02, z0 + h - 0.02, "bulb_dead" if t < 0.2 else mk, collide=False)

# ---------------------------------------------------------------- whole windows (glass is solid: the collision stays)
GN = [(36.5, 39.1, 0.6, 3.1)]
GE = [(-26.4, -21.0, 1.9, 3.1), (-26.4, -21.0, 5.2, 6.4)]
for (W, rects, seed) in ((FN, GN, 1810), (FE, GE, 1812)):
    for (k, (a0, a1, y0, y1)) in enumerate(rects):
        glazed(W, a0, a1, y0, y1, T, max(2, int(round((a1 - a0) / 0.9))), seed + k, mk="steel_dk", lining="city_panel_purple", dirty=0.4)
slim_open(FN, *N_OPEN, T, 1816, mk="steel_dk")
slim_open(FE, *E_OPEN, T, 1817, mk="steel_dk")


# ---------------------------------------------------------------- cladding
def skin(i, j, r_):
    return "city_panel_purple" if (i - j) % 6 == 1 else ("city_panel_gray" if (i * 5 + j * 3) % 23 == 7 else "city_panel_dark")


def clipped(W, a0, a1, y0, y1, edge, above, pw=1.6, ph=1.2):
    """cladding() under (or above) a sloping line y = edge(a): each cassette is cut to it."""
    nx, ny = int(round((a1 - a0) / pw)), int(round((y1 - y0) / ph))
    w, h = (a1 - a0) / nx, (y1 - y0) / ny
    s = (lambda p: p[1] - edge(p[0])) if above else (lambda p: edge(p[0]) - p[1])
    for i in range(nx):
        for j in range(ny):
            p0, p1, q0, q1 = a0 + i * w + 0.0125, a0 + (i + 1) * w - 0.0125, y0 + j * h + 0.0125, y0 + (j + 1) * h - 0.0125
            poly, out = [(p0, q0), (p1, q0), (p1, q1), (p0, q1)], []
            for (p, q) in zip(poly, poly[1:] + poly[:1]):
                if s(p) >= 0.0:
                    out.append(p)
                if s(p) * s(q) < 0.0:
                    t = s(p) / (s(p) - s(q))
                    out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            if len(out) >= 3 and max(p[1] for p in out) - min(p[1] for p in out) > 0.14 and max(p[0] for p in out) - min(p[0] for p in out) > 0.14:
                W.pts("Cassette", [(a, y, d) for (a, y) in out for d in (0.0, 0.04)], skin(i, j, None))


cladding(FN, XM, X1, 0.3, H - 0.4, _g([N_OPEN] + GN, 0.1) + _g([DOOR], 0.16), skin, 1821, pw=1.5)
cladding(FE, Z0, Z1, 0.3, H - 0.4, _g([E_OPEN] + GE, 0.1), skin, 1822, pw=1.6)
cladding(FS, X0, X1, 0.3, H - 0.4, _g([BACK, STAFF], 0.16), skin, 1823, pw=1.5)
clipped(FW, Z0, Z1, 0.3, 8.1, lambda z: slide_y(z) - 0.3, False)
clipped(FM, IZ0, Z1, 0.0, 7.84, lambda z: slide_y(z) + 0.12, True)
for (W, a0, a1, holes) in ((FN, XM, X1 + 0.07, [DOOR]), (FE, Z0, Z1, []), (FS, X0, X1, [BACK, STAFF]), (FW, Z0, Z1 - 1.4, [])):
    band(W, a0, a1, 0.0, 0.28, 0.07, "city_concrete", _g(holes, 0.14))
for (W, a0, a1) in ((FN, XM, X1 + 0.12), (FE, Z0, Z1), (FS, X0, X1)):
    saddle(W, a0, a1, H, -T - 0.02, 0.12, 0.0, "city_panel_purple")
    W.box("DripBand", a0, a1, H - 0.36, H - 0.28, 0.0, 0.065, "steel_dk")
    W.box("BrowNeon", a0 + 0.15, a1 - 0.15, H - 0.335, H - 0.305, 0.065, 0.085, "neon_pink" if W is not FS else "neon_purple")

# ---------------------------------------------------------------- the slide: edges outside it, paint on it
SL = Vector((0.0, 8.0, -RUN)).length
za, zb = Z1 - 0.9, IZ0 + 0.1
FW.pts("SlideTrim", [(z, slide_y(z) + e, d) for z in (za, zb) for e in (-0.28, -0.03) for d in (0.0, 0.07)], "steel_dk")
FW.pts("SlideNeon", [(z, slide_y(z) + e, d) for z in (za - 0.1, zb + 0.1) for e in (-0.18, -0.13) for d in (0.07, 0.095)], "neon_cyan")
FM.pts("SlideNeon", [(z, slide_y(z) + e, d) for z in (za - 0.1, zb + 0.6) for e in (0.2, 0.25) for d in (0.04, 0.065)], "neon_pink")
FR = PF((0.0, 0.0, Z1), (1, 0, 0), (0.0, 8.0, -RUN))  # the slide's top: a = x, y = up the slope
if FR.n.y < 0.0:
    FR.n = -FR.n
for a in (X0 + 0.42, XM - 0.42):
    for k in range(8):
        b = 0.7 + (SL - 1.2) * k / 8
        FR.box("SlideLine", a - 0.04, a + 0.04, b, b + (SL - 1.2) / 8 - 0.12, 0.0, 0.008, "neon_cyan")
for k in range(7):  # arrows, pointing down it
    b = 1.6 + 2.2 * k
    for s in (-1, 1):
        FR.pts("SlideArrow", [(25.6 + s * p, b + q, d) for (p, q) in ((0.0, 0.0), (0.0, 0.34), (1.1, 0.8), (1.1, 1.14)) for d in (0.0, 0.008)], "floor_pink" if k % 2 else "floor_gold")
sign_text(FM, "SLIDE", -15.3, 6.0, 0.22, "neon_cyan", 0.04, 0.09, "BigLetter")

# ---------------------------------------------------------------- the front: letters, light lines, the door
sign_text(FN, "FLUSH", 31.5, 6.3, 0.25, "neon_pink", 0.04, 0.1, "BigLetter")
for (y, mk) in ((5.32, "neon_cyan"), (7.28, "neon_purple")):
    FN.tube("FrontNeon", (28.9, y, 0.1), (34.0, y, 0.1), 0.025, mk, 8)
    for i in range(6):
        a = 29.1 + 0.94 * i
        FN.box("NeonClip", a - 0.02, a + 0.02, y - 0.035, y + 0.035, 0.04, 0.085, "steel_dk")
doorway(FN, DOOR[0], DOOR[1], DOOR[3], T, mk="city_panel_purple", state="empty")
BW = WF("z", 35.12, -1)  # the blade sign's back (its own lettering faces east): most people come from the west
BW.box("BladeBack", -11.63, -10.57, 2.82, 7.78, 0.004, 0.024, "city_panel_dark")
for y in (3.1, 7.5):
    tube("BladeArm", (35.09, y, Z1), (35.09, y, -11.6), 0.02, "steel_dk", 6)
for (z0, z1, y0, y1) in ((-11.57, -11.53, 2.92, 7.68), (-10.67, -10.63, 2.92, 7.68), (-11.5, -10.7, 2.92, 2.96), (-11.5, -10.7, 7.64, 7.68)):
    BW.box("BladeNeon", z0, z1, y0, y1, 0.024, 0.05, "neon_cyan")
for (k, ch) in enumerate("CLUB"):
    sign_text(BW, ch, -11.1, 6.98 - 1.12 * k, 0.17, "neon_pink", 0.024, 0.06, "BigLetter")
for s in (-1, 1):  # two lit fins beside the door
    a = 34.6 + s * 1.32
    FN.box("DoorFin", a - 0.07, a + 0.07, 0.28, 3.0, 0.04, 0.2, "steel_dk")
    FN.box("DoorFinNeon", a - 0.025, a + 0.025, 0.4, 2.9, 0.2, 0.225, "neon_pink")
for (k, a) in enumerate((29.7, 31.0, 32.3)):  # posters of the last acts to play
    FN.box("PosterCase", a - 0.5, a + 0.5, 0.75, 2.5, 0.04, 0.09, "steel_dk")
    FN.box("PosterLit", a - 0.44, a + 0.44, 0.81, 2.44, 0.09, 0.1, "poster_lit")
    disc(FN, a, 1.55, 0.3, 0.1, 0.108, ("poster1", "purple", "poster3")[k], "PosterArt", 18)
    disc(FN, a, 1.55, 0.1, 0.108, 0.114, "cream", "PosterHub", 12)
    sign_text(FN, ("DJ BIDET", "THE PIPES", "MC PLOP")[k], a, 2.14, 0.024, "black", 0.1, 0.008, "PosterLetter")
    FN.box("PosterBar", a - 0.32, a + 0.32, 0.96, 1.06, 0.1, 0.108, "black")
doorway(FS, BACK[0], BACK[1], BACK[3], T, mk="city_panel_purple", state="working", paint="doorpaint_red")
doorway(FS, STAFF[0], STAFF[1], STAFF[3], T, mk="city_panel_purple", state="working", paint="doorpaint_green")
doorway(FM, MID[0], MID[1], MID[3], T, mk="steel_dk", state="empty")
for a in (25.6, 36.85):
    FS.box("DockLamp", a - 0.15, a + 0.15, 2.88, 3.02, 0.0, 0.2, "steel_dk")
    FS.box("DockLens", a - 0.12, a + 0.12, 2.855, 2.88, 0.05, 0.18, "sec_light")
    fixture_light("bulb", FS.P(a, 2.7, 0.2), energy=1.1, rng=5.0)
for (a, y) in ((30.6, 4.6), (33.4, 4.6)):  # the plant's grilles
    FS.box("Grille", a - 1.1, a + 1.1, y, y + 1.5, 0.04, 0.07, "steel_dk")
    for k in range(9):
        FS.pts("Louvre", [(b, y + 0.08 + 0.155 * k + q, d) for b in (a - 1.02, a + 1.02) for (q, d) in ((0.0, 0.13), (0.02, 0.13), (0.1, 0.07), (0.12, 0.07))], "city_panel_gray")
exit_sign(IS, 36.85, 2.95, right_of(IS))
exit_sign(IS, 25.6, 2.95, right_of(IS))
exit_sign(IN, 34.6, 2.95, right_of(IN))

# ---------------------------------------------------------------- stairs, the void's edges
stairs("z", LANE[0], LANE[1], -15.0, -20.0, 0.0, 4.0, mk="steel_dk", nose="neon_pink")
SF, SB = WF("z", LANE[0], -1), WF("x", -20.0, -1)
SF.pts("Flank", [(z, y, d) for (z, y) in ((-15.3, 0.0), (-20.0, 0.0), (-20.0, 3.62)) for d in (0.0, 0.03)], "city_panel_purple")
SF.pts("FlankGlow", [(z, (-15.0 - z) * 0.8 - 0.42 + e, d) for z in (-15.9, -19.9) for e in (0.0, 0.045) for d in (0.03, 0.045)], "neon_cyan")
SB.box("BackPanel", LANE[0] + 0.02, LANE[1] - 0.02, 0.02, 3.6, 0.0, 0.03, "city_panel_purple")
SB.box("BackGlow", LANE[0] + 0.1, LANE[1] - 0.1, 3.36, 3.4, 0.03, 0.045, "neon_cyan")
SB.box("Hatch", 38.68, 39.92, 0.12, 2.0, 0.03, 0.055, "city_panel_dark")
SB.box("HatchPull", 39.75, 39.79, 0.95, 1.15, 0.055, 0.09, "chrome")
sign_text(SB, "COATS", 39.3, 2.6, 0.07, "neon_yellow", 0.03, 0.02, "NeonLetter")
(vx0, vx1, vz0, vz1) = VOID
for (W, a0, a1) in ((WF("x", vz0, 1), vx0, vx1), (WF("x", vz1, -1), vx0, vx1), (WF("z", vx0, 1), vz0 + 0.04, vz1 - 0.04), (WF("z", vx1, -1), vz0 + 0.04, vz1 - 0.04)):
    edge_band(W, a0, a1, 4.0, "city_panel_purple", "neon_pink")
for (k, (p, q)) in enumerate((((vx0, vz0 - 0.09), (vx1, vz0 - 0.09)), ((vx0, vz1 + 0.09), (vx1, vz1 + 0.09)), ((vx0 - 0.09, vz0), (vx0 - 0.09, vz1)), ((vx1 + 0.09, vz0), (vx1 + 0.09, -20.2)), ((LANE[0], vz1 + 0.09), (LANE[1], vz1 + 0.09)))):
    rail_stubs(p, q, 4.0, 1840 + k)

# ---------------------------------------------------------------- the bar's wall
B0, B1 = -23.3, -17.5
IM.box("BarPanel", B0, B1, 0.9, 3.3, 0.0, 0.03, "city_panel_purple")
for (p0, p1, q0, q1) in ((B0 - 0.08, B0, 0.82, 3.38), (B1, B1 + 0.08, 0.82, 3.38), (B0, B1, 3.3, 3.38), (B0, B1, 0.82, 0.9)):
    IM.box("BarFrame", p0, p1, q0, q1, 0.0, 0.2, "steel_dk")
for k in range(3):
    c = B0 + 0.97 + 1.93 * k
    IM.box("BarMirror", c - 0.8, c + 0.8, 1.06, 2.46, 0.03, 0.045, "chrome")
r = rnd(1851)
for (j, y) in enumerate((1.0, 1.5, 2.0)):
    IM.box("BarShelf", B0 + 0.02, B1 - 0.02, y, y + 0.03, 0.03, 0.19, "black")
    IM.box("ShelfNeon", B0 + 0.06, B1 - 0.06, y + 0.004, y + 0.026, 0.19, 0.205, ("neon_cyan", "neon_pink", "neon_purple")[j])
    a = B0 + 0.15
    while a < B1 - 0.12:
        if r.random() < 0.66:
            (px, _y, pz), h, w = IM.P(a, 0.0, 0.12), r.uniform(0.24, 0.36), r.uniform(0.032, 0.045)
            yy = y + 0.03
            lathe("Bottle", px, pz, [(yy, w), (yy + h * 0.6, w), (yy + h * 0.74, 0.015), (yy + h, 0.016)], r.choice(("green", "orange", "blue", "pink", "book_br", "yellow", "purple", "cream")), 8)
        a += r.uniform(0.12, 0.2)
sign_text(IM, "NUMBER ONE BAR", -20.4, 2.9, 0.085, "neon_yellow", 0.03, 0.03, "NeonLetter")

# ---------------------------------------------------------------- the light wall behind the DJ
IS.box("WallFrame", 30.3, 35.4, 0.45, 3.5, 0.0, 0.06, "steel_dk")
r = rnd(1861)
for i in range(16):
    for j in range(9):
        a, y = 30.38 + 0.31 * i, 0.53 + 0.325 * j
        q = math.sin(i * 0.8) + math.cos(j * 1.1 + i * 0.3)
        mk = "bulb_dead" if r.random() < 0.14 else ("floor_pink" if q > 0.7 else ("floor_violet" if q > -0.2 else ("floor_cyan" if q > -1.1 else "black")))
        IS.box("LightPixel", a, a + 0.28, y, y + 0.295, 0.06, 0.075, mk)


# ---------------------------------------------------------------- the light truss round the roof hole
def truss(p, q):
    """A three-chord lighting truss between two points at one height, with its zigzag."""
    a, b = Vector(p), Vector(q)
    u = (b - a).normalized()
    s = Vector((u.z, 0.0, -u.x)) * 0.13
    up = Vector((0.0, 0.2, 0.0))
    ch = (s, -s, up)
    for c in ch:
        tube("TrussChord", tuple(a + c), tuple(b + c), 0.022, "chrome", 6)
    n = int((b - a).length / 0.5)
    for i in range(n):
        m0, m1 = a + (b - a) * ((i + 0.08) / n), a + (b - a) * ((i + 0.92) / n)
        for c in ch[:2]:
            tube("TrussWeb", tuple((m0 if i % 2 else m1) + c), tuple((m1 if i % 2 else m0) + up), 0.01, "steel", 5)
        tube("TrussTie", tuple(m0 + s), tuple(m0 - s), 0.01, "steel", 5)


TX0, TX1, TZ0, TZ1, TY = 31.8, 37.2, -23.4, -16.6, 7.15
for (p, q) in (((TX0, TZ0), (TX1, TZ0)), ((TX0, TZ1), (TX1, TZ1)), ((TX0, TZ0 + 0.2), (TX0, TZ1 - 0.2)), ((TX1, TZ0 + 0.2), (TX1, TZ1 - 0.2))):
    truss((p[0], TY, p[1]), (q[0], TY, q[1]))
for x in (TX0, TX1):
    for z in (TZ0, (TZ0 + TZ1) / 2, TZ1):
        tube("TrussWire", (x, TY + 0.19, z), (x, 7.7, z), 0.012, "steel_dk", 6)
# The cans: (x, z, what it points at, its glow). props/buildings/nightclub.tscn has a spot in each live one.
CANS = ((TX0, -21.6, (35.4, 0.0, -20.6), "neon_pink"), (TX0, -18.2, (34.6, 0.0, -21.4), "neon_cyan"), (TX1, -22.0, (33.6, 0.0, -18.6), "neon_purple"), (TX1, -18.4, (33.8, 0.0, -22.4), "neon_yellow"),
        (33.0, TZ0, (33.4, 0.0, -18.0), "neon_cyan"), (35.8, TZ1, (33.4, 1.0, -24.4), "neon_pink"), (33.2, TZ1, (34.6, 0.0, -20.0), None), (36.0, TZ0, (35.0, 0.0, -19.0), None))
for (x, z, to, mk) in CANS:
    c = Vector((x, TY - 0.3, z))
    d = (Vector(to) - c).normalized()
    if mk is None:
        d = (d + Vector((0.5, -1.0, 0.2))).normalized()  # a dead one, hanging slack
    (ex, ez) = (0.15, 0.0) if x in (TX0, TX1) else (0.0, 0.15)
    tube("CanBar", (x - ex, TY - 0.005, z - ez), (x + ex, TY - 0.005, z + ez), 0.024, "steel", 6)
    tube("CanClamp", (x, TY - 0.28, z), (x, TY + 0.02, z), 0.016, "steel", 6)
    tube("CanBody", tuple(c - d * 0.16), tuple(c + d * 0.2), 0.125, "black", 12)
    tube("CanHood", tuple(c + d * 0.17), tuple(c + d * 0.23), 0.14, "steel_dk", 12)
    tube("CanLens", tuple(c + d * 0.215), tuple(c + d * 0.245), 0.11, mk or "bulb_dead", 12)
# The mirror ball.
MB, MR = (34.5, 6.5, -17.7), 0.42
tube("BallRod", (MB[0], MB[1] + MR - 0.03, MB[2]), (MB[0], 7.7, MB[2]), 0.014, "steel_dk", 6)
ball("MirrorCore", MB, MR, "steel_dk", 8, 16)
for j in range(1, 10):
    ph = math.pi * j / 10 - math.pi / 2
    n = max(5, int(round(18 * math.cos(ph))))
    for i in range(n):
        th = 2 * math.pi * i / n
        o = Vector((math.cos(ph) * math.cos(th), math.sin(ph), math.cos(ph) * math.sin(th)))
        e = Vector((-math.sin(th), 0.0, math.cos(th)))
        g_ = o.cross(e)
        c = Vector(MB) + o * MR
        _hull("MirrorTile", [tuple(c + e * p + g_ * q + o * d) for p in (-0.058, 0.058) for q in (-0.055, 0.055) for d in (-0.02, 0.012)], "neon_cyan" if (i * 7 + j * 3) % 19 == 0 else "chrome", False)

# ---------------------------------------------------------------- neon and paint on the inner walls
IN.box("NeonBoard", 29.4, 32.8, 5.3, 6.9, 0.0, 0.03, "city_panel_dark")
sign_text(IN, "LET IT", 31.1, 6.5, 0.1, "neon_cyan", 0.03, 0.03, "NeonLetter")
sign_text(IN, "GO", 31.1, 5.78, 0.13, "neon_pink", 0.03, 0.03, "NeonLetter")
sign_text(IS, "GOOD TIMES ROLL", 34.6, 6.6, 0.1, "neon_purple", 0.0, 0.03, "NeonLetter")
sign_text(IN, "NO PANTS NO ENTRY", 31.2, 2.2, 0.045, "neon_yellow", 0.0, 0.025, "NeonLetter")
for (W, a0, a1) in ((IM, IZ0 + 0.3, IZ1 - 0.3), (IS, MX + 0.3, IX1 - 0.3)):  # a zigzag of light round the mezzanine
    n = int((a1 - a0) / 1.3)
    P = [(a0 + (a1 - a0) * k / n, 5.3 + 0.5 * (k % 2), 0.05) for k in range(n + 1)]
    for (k, (p, q)) in enumerate(zip(P, P[1:])):
        lo = lambda u, v: tuple(u[m] + (v[m] - u[m]) * 0.03 for m in range(3))
        W.tube("WallNeon", lo(p, q), lo(q, p), 0.02, "neon_pink" if k % 2 else "neon_cyan", 8)
    for (a, y, d) in P:
        W.box("NeonClip", a - 0.045, a + 0.045, y - 0.045, y + 0.045, 0.0, 0.08, "steel_dk")
for (W, a0, a1) in ((IM, IZ0, IZ1), (IS, MX, IX1), (IN, MX, IX1), (IE, IZ0, -20.1)):
    band(W, a0, a1, 4.0, 4.14, 0.02, "steel_dk")
for (W, a0, a1, holes) in ((IN, MX, IX1, [DOOR]), (IE, IZ0, -20.1, []), (IS, MX, IX1, [BACK]), (IM, MID[1] + 0.2, IZ1, [])):
    band(W, a0, a1, 0.015, 0.2, 0.025, "steel_dk", _g(holes, 0.16))
def wall_poster(W, a, y, seed):
    """A framed gig poster, 1 x 1.5 m: a record or a sunburst, the act's name."""
    W.box("GigFrame", a - 0.54, a + 0.54, y, y + 1.6, 0.0, 0.035, "steel_dk")
    W.box("GigSheet", a - 0.49, a + 0.49, y + 0.05, y + 1.55, 0.035, 0.044, ("yellow", "pink", "cream", "orange")[seed % 4])
    for k in range(3):
        disc(W, a, y + 0.72, 0.4 - 0.13 * k, 0.044 + 0.007 * k, 0.051 + 0.007 * k, ("purple", "cream", "red")[k] if seed % 2 else ("black", "poster1", "black")[k], "GigArt", 20)
    sign_text(W, ("PLOP", "THE U BENDS", "BROWN NOISE", "DJ BIDET")[seed % 4], a, y + 1.33, (0.05, 0.02, 0.02, 0.028)[seed % 4], "black", 0.044, 0.008, "PosterLetter")
    W.box("GigBar", a - 0.36, a + 0.36, y + 0.13, y + 0.21, 0.044, 0.051, "black")


for (W, a, y, k) in ((IM, -16.6, 1.0, 0), (IM, -15.3, 1.0, 1), (IN, 39.8, 1.0, 2), (IS, 38.6, 1.1, 3), (IS, 39.75, 1.1, 0), (IE, -14.0, 5.0, 1), (IN, 34.6, 5.0, 3), (IN, 35.9, 5.0, 2), (IM, -13.6, 5.9, 2)):
    wall_poster(W, a, y, k)
for k in range(4):  # arrows of light up the stair's wall: each a tip and two arms
    z, y = -16.1 - 1.0 * k, 2.6 + 0.8 * k
    for (da, dy) in ((0.44, 0.02), (0.05, -0.44)):
        IE.tube("StairNeon", (z, y, 0.05), (z + da, y + dy, 0.05), 0.022, ("neon_pink", "neon_cyan")[k % 2], 8)
        IE.box("NeonClip", z + da - 0.035, z + da + 0.035, y + dy - 0.035, y + dy + 0.035, 0.0, 0.08, "steel_dk")
    IE.box("NeonClip", z - 0.045, z + 0.045, y - 0.045, y + 0.045, 0.0, 0.085, "steel_dk")
# The staff room: a rota, pipes along the fin.
SI = FW.inner(T)
SI.tube("Pipe", (-27.6, 2.45, 0.04), (-18.4, 2.45, 0.04), 0.045, "pipe", 8)
SI.tube("Pipe", (-27.6, 2.65, 0.026), (-18.4, 2.65, 0.026), 0.03, "brass", 8)
FM.box("RotaBoard", -23.4, -21.9, 1.5, 2.5, 0.0, 0.03, "city_plywood")
for k in range(5):
    FM.box("RotaSheet", -23.3 + 0.28 * k, -23.08 + 0.28 * k, 1.7 + 0.12 * (k % 2), 2.02 + 0.12 * (k % 2), 0.03, 0.037, ("paper", "yellow", "paper", "pink", "paper")[k])

# ---------------------------------------------------------------- roof hole, vents
caved_roof(HOLE[0], HOLE[1], HOLE[2], HOLE[3], 1871)
low_rubble((34.5, 0.036, -20.5), 1.2, 1872, 16, 4, "city_concrete")
for (x, z) in ((30.4, -15.0), (38.6, -25.0), (38.8, -14.4)):
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 8.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)

# ---------------------------------------------------------------- room lights, each in its fitting
for (x, top, z, ax, drop, state) in ((31.4, 3.7, -13.7, "x", 0.32, "on"), (37.4, 3.7, -13.7, "x", 0.32, "on"), (30.0, 3.7, -19.0, "z", 0.32, "on"), (30.0, 3.7, -25.4, "z", 0.32, "on"), (34.4, 3.7, -26.3, "x", 0.32, "on"),
                                     (39.2, 3.7, -23.4, "z", 0.32, "on"), (34.5, 7.7, -13.6, "x", 0.32, "on"), (30.0, 7.7, -20.0, "z", 0.32, "on"), (34.5, 7.7, -26.4, "x", 0.32, "on"), (39.2, 7.7, -22.0, "z", 0.32, "flicker"),
                                     (25.6, slide_y(-25.2) - 0.3, -25.2, "x", 2.7, "on"), (25.6, slide_y(-20.6) - 0.3, -20.6, "x", 0.95, "on")):
    linear_light((x, top, z), 2.2, ax, drop=drop, state=state, energy=1.4, rng=8.0)


# ---------------------------------------------------------------- cups, flyers, glow sticks, grime
def _litter_ok(x, y, z):
    if not clear_of(SPOTS, x, y, z) or abs(x - (XM + T / 2)) < 0.5:
        return False
    if y > 0.0:
        return x > MX and not (vx0 - 0.5 < x < vx1 + 0.5 and vz0 - 0.5 < z < vz1 + 0.5) and not (x > 37.6 and -20.6 < z < -14.5)
    if x < XM:
        return z < -15.0
    return not (DX0 - 0.45 < x < DX1 + 0.45 and DZ0 - 0.45 < z < DZ1 + 0.45) and not (x > 37.9 and -20.4 < z < -14.6) and not (33.3 < x < 35.9 and z > -15.0)


r = rnd(1881)
for _k in range(150):
    y = r.choice((0.0, 0.0, 4.0))
    x, z = r.uniform(IX0 + 0.5, IX1 - 0.5), r.uniform(IZ0 + 0.6, IZ1 - 0.5)
    yaw, kind = r.uniform(0, 180), r.random()
    if not _litter_ok(x, y, z):
        continue
    top = 0.015 if y == 0.0 else y
    if kind < 0.35:
        obox("Flyer", (x, top + 0.009, z), (0.1, 0.002, 0.14), r.choice(("poster1", "poster3", "yellow", "pink")), yaw=yaw)
    elif kind < 0.7:
        c_, s_ = math.cos(math.radians(yaw)) * 0.06, math.sin(math.radians(yaw)) * 0.06
        tube("Cup", (x - c_, top + 0.044, z - s_), (x + c_, top + 0.044, z + s_), 0.036, r.choice(("red", "red", "cream")), 10)
    else:
        c_, s_ = math.cos(math.radians(yaw)) * 0.1, math.sin(math.radians(yaw)) * 0.1
        tube("GlowStick", (x - c_, top + 0.018, z - s_), (x + c_, top + 0.018, z + s_), 0.01, r.choice(("neon_green", "neon_cyan", "neon_pink")), 6)
vine(FE, -14.4, 0.1, 5.0, 1891, spread=0.6)
vine(FS, 39.4, 0.1, 5.6, 1892, spread=0.6)
vine(FW, -26.6, 0.1, 4.6, 1893, spread=0.5)
for (W, a0, a1, s) in ((FE, Z0, Z1, 1894), (FS, STAFF[1] + 0.5, BACK[0] - 0.6, 1895), (FW, Z0, Z1 - 3.0, 1896), (FN, 36.6, X1, 1897)):
    weeds_along(W, a0, a1, s)
r = rnd(1898)
for (W, a0, a1) in ((FE, Z0 + 0.5, Z1 - 0.8), (FS, X0 + 0.5, X1 - 0.8)):
    a = a0
    while a < a1:
        w = r.uniform(0.25, 0.6)
        streak(W, a, a + w, H - 0.45 - r.uniform(0.8, 2.4), H - 0.45, 0.05)
        a += w + r.uniform(1.4, 3.2)
