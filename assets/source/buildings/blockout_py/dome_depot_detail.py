# DOME DEPOT, detail pass (Task 7): a run-down hardware superstore in a dome. Run from rim.py (CX,
# CZ set) after the blockout hulls exist: the collision is final (Wall drum r 4.5, 0..6; WallDome;
# WallBand r 4.65, 5.75..6.25); this paints the shells and adds visual-only detail. Godot world
# coordinates. Orange corrugated drum on a concrete base with safety stripes; a galvanised dome with
# standing seams, rust runs and vents; the storefront shuttered and tagged between two dark sale
# windows under a canopy; a loading door and a fire exit round the back. The roof letters stand on
# the band (signs/roof_letters, placed by Building).
CITY.update({"plaster_orange": ("plaster", 0.5, (1.0, 0.66, 0.36))})
R, N = 4.5, 24
FRONT = (19, 20, 21)  # chord 20's normal (307.5 deg) faces the arena centre
SHUT, WIN = 20, (19, 21)
BACK, EXIT = 8, 3
C3 = (CX, 6.0, CZ)


def W(i):
    return CF(CX, CZ, R, N, i % N)


H = W(0).h


def _hash(c):
    return int(abs(math.sin(c.x * 12.9898 + c.y * 78.233 + c.z * 37.719)) * 43758.5453) % 100


def _panel(c):
    az = math.atan2(c.z - CZ, c.x - CX)
    el = math.asin(max(-1.0, min(1.0, (c.y - 6.0) / max((c - Vector(C3)).length, 1e-6))))
    return _hash(Vector((math.floor(az / math.radians(15.0)), math.floor(el / math.radians(11.25)), 7.0)))


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell == "wall6":
        if n.y > 0.9 or c.y > 5.75:
            return None
        return "city_concrete" if c.y < 0.9 else "city_plaster_orange"
    if shell == "dome":
        if n.y < -0.9:
            return None
        h = _panel(c)
        return "galv_dk" if h < 30 else ("steel_lt" if h < 45 else "galv")
    return "orange_dk"


cut_levels(shells("Wall"), (0.9, 5.75))
paint_shells(_rule)
settle_shells()
DOME = shell_bvh("WallDome")


def dirv(az, el):
    a, e = math.radians(az), math.radians(el)
    return (math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a))


def on_dome(az, el, off):
    p, n = surf(DOME, C3, dirv(az, el))
    return (p + n * off) if p is not None else None, n


def slats(Wd, a0, a1, y0, y1, mk="galv"):
    """A roll-down shutter: a housing over the opening, guide rails, horizontal slats (fronts
    alternating 3 mm apart in two materials would fight: one material), bottom bar, lock."""
    Wd.box("ShutterBox", a0 - 0.06, a1 + 0.06, y1, y1 + 0.3, 0.0, 0.24, "galv_dk")
    Wd.box("ShutterRail", a0 - 0.06, a0, y0, y1, 0.0, 0.08, "steel_dk")
    Wd.box("ShutterRail", a1, a1 + 0.06, y0, y1, 0.0, 0.08, "steel_dk")
    y = y0 + 0.1
    while y + 0.08 <= y1:
        Wd.box("Slat", a0, a1, y, y + 0.08, 0.025, 0.05, mk)
        Wd.box("SlatRib", a0, a1, y + 0.075, y + 0.09, 0.025, 0.058, mk)
        y += 0.09
    Wd.box("ShutterBar", a0, a1, y0, y0 + 0.1, 0.025, 0.075, "steel_dk")
    Wd.box("ShutterHandle", -0.12, 0.12, y0 + 0.12, y0 + 0.16, 0.058, 0.09, "steel_dk")
    Wd.obox("ShutterLock", 0.0, y0 + 0.04, 0.1, 0.035, 0.045, 0.02, "brass")


def tags(Wd, a0, a1, y0, y1, d, seed, n=3):
    r = rnd(seed)
    mk = r.choice(("tag_pink", "tag_blue", "tag_black"))
    for k in range(n):
        a, y = r.uniform(a0, a1), r.uniform(y0, y1)
        for s in range(4):
            Wd.obox("Tag", a + s * 0.1, y + r.uniform(-0.1, 0.1), d + 0.001 * s, r.uniform(0.07, 0.18), 0.018, 0.001, mk,
                    tilt=r.uniform(-70, 70))


# ---------------------------------------------------------------- the drum
DOORS = (SHUT, BACK, EXIT)  # the shutters and the exit door take the base's place there
ring("Base", CX, CZ, R, N, 0.0, 0.05, 0.0, 0.85, "city_concrete", skip=DOORS)
for i in range(N):
    if i in DOORS:
        continue
    for k in range(4):  # safety stripes on the base's top edge, yellow and black
        a = -H + (k + 0.5) * (2 * H / 4)
        # Neighbouring stripes overlap when tilted: yellow 5.0..5.8 cm, black 5.8..6.6 (fronts 8 mm apart).
        W(i).obox("Hazard", a, 0.72, 0.054 if k % 2 == 0 else 0.062, 0.11, 0.08, 0.004, "sale_yel" if k % 2 == 0 else "black", tilt=35)
ring("BaseCap", CX, CZ, R, N, 0.0, 0.07, 0.85, 0.95, "city_concrete", skip=DOORS)
ring("Stripe", CX, CZ, R, N, 0.0, 0.035, 4.75, 5.05, "white")
ring("Stripe", CX, CZ, R, N, 0.0, 0.035, 5.12, 5.2, "orange_dk")
ring("Cornice", CX, CZ, R, N, 0.0, 0.1, 5.55, 5.75, "orange_dk")
ring("Cornice", CX, CZ, R, N, 0.0, 0.05, 5.47, 5.55, "white")
# Corrugation: standing ribs every 0.23 m between the base and the stripe, off the openings.
OPEN = {SHUT: (0.95, 3.0), 19: (0.95, 3.0), 21: (0.95, 3.0), BACK: (0.95, 2.95), EXIT: (0.95, 2.4)}
for i in range(N):
    for k in range(5):
        a = -H + 0.12 + k * 0.235
        y0 = OPEN[i][1] + 0.35 if i in OPEN else 0.95
        if i in FRONT:
            y0 = 3.25
        W(i).box("Rib", a - 0.025, a + 0.025, y0, 4.75, 0.0, 0.022, "city_plaster_orange")

# ---------------------------------------------------------------- the storefront
S20 = W(SHUT)
slats(S20, -H + 0.08, H - 0.08, 0.06, 2.65)
tags(S20, -0.4, 0.2, 0.5, 1.9, 0.062, 1001, n=3)
for i in WIN:
    Wd = W(i)
    a0, a1 = -H + 0.1, H - 0.1
    Wd.box("WinFrame", a0 - 0.05, a0, 0.95, 2.5, 0.0, 0.05, "steel_dk")
    Wd.box("WinFrame", a1, a1 + 0.05, 0.95, 2.5, 0.0, 0.05, "steel_dk")
    Wd.box("WinFrame", a0 - 0.05, a1 + 0.05, 2.45, 2.55, 0.0, 0.05, "steel_dk")
    Wd.box("WinFrame", a0 - 0.05, a1 + 0.05, 0.95, 1.02, 0.0, 0.06, "steel_dk")
    for (q0, q1, z0, z1) in ((a0 - 0.05, a0, 0.95, 2.5), (a1, a1 + 0.05, 0.95, 2.5), (a0 - 0.05, a1 + 0.05, 2.45, 2.55)):
        Wd.proud("frame", q0, q1, z0, z1, 0.05)
    Wd.box("Glass", a0, a1, 1.02, 2.45, 0.0, 0.012, "glass_dirty")
    # Sale posters taped inside the glass (seen on it), one peeling. Same-facing fronts 8 mm apart:
    # glass 1.2 cm, poster 2.0, block 2.8, cracks 4.0, the peel 5.3.
    Wd.box("SalePoster", a0 + 0.08, a0 + 0.62, 1.4, 2.25, 0.012, 0.02, "sale_red")
    Wd.box("SaleBlock", a0 + 0.14, a0 + 0.56, 1.75, 2.1, 0.02, 0.028, "sale_yel")
    for k in range(3):
        Wd.box("SaleLine", a0 + 0.14, a0 + 0.5 - 0.1 * k, 1.5 + k * 0.08, 1.54 + k * 0.08, 0.02, 0.028, "white")
    Wd.obox("PosterPeel", a0 + 0.9, 1.6, 0.05, 0.14, 0.18, 0.003, "sale_yel", tilt=18, lean=10)
    r = rnd(1010 + i)
    for k in range(5):  # cracks across the pane
        a, y = r.uniform(a0 + 0.2, a1 - 0.2), r.uniform(1.2, 2.3)
        Wd.obox("GlassCrack", a, y, 0.038, r.uniform(0.1, 0.3), 0.004, 0.002, "white", tilt=r.uniform(-80, 80))
CANOPY_TOP = 3.26
CANOPY_TAN = math.tan(math.radians(52.0))
for i in FRONT:
    # Q3 (ruling R29): each canopy bay is solid, a thin convex body round the slab and its fascia.
    # Q3 fix round 1: the flat slab topped out at 3.2 m, 2 cm over the 3.18 m jump-plus-mantle
    # reach; it is now a pent canopy like the Planetarium hood, falling 52 degrees from 3.26 m at the
    # wall to 2.36 m at the fascia (its underside stays over the 2.2 m overhead clearance), so no
    # tuning change can make it a perch.
    with clutter("Canopy", col=("hull", ("Canopy", "CanopyFascia")), separate=False):
        ringseg_pent("Canopy", CX, CZ, R, N, i, 0.0, 0.7, CANOPY_TOP, CANOPY_TOP - 0.7 * CANOPY_TAN, 0.1, "orange")
        ringseg("CanopyFascia", CX, CZ, R, N, i, 0.7, 0.76, CANOPY_TOP - 0.7 * CANOPY_TAN - 0.14, CANOPY_TOP - 0.7 * CANOPY_TAN + 0.03, "white")
    # The tube now sits on the wall under the hood's high end (its underside is 3.0 m there).
    W(i).box("CanopyTube", -0.4, 0.4, 2.86, 2.94, 0.0, 0.08, "fixture")
    W(i).box("CanopyTubeLit", -0.36, 0.36, 2.85, 2.86, 0.01, 0.07, "tube" if i != 21 else "bulb_dead")
# The cart-return plate and a NO PARKING plate.
W(22).box("CartPlate", -0.3, 0.3, 1.5, 2.1, 0.03, 0.045, "white")
for (a0, a1, y0, y1) in ((-0.2, 0.15, 1.75, 1.95), (-0.2, -0.16, 1.95, 2.02), (-0.15, -0.09, 1.65, 1.71), (0.04, 0.1, 1.65, 1.71)):
    W(22).box("CartIcon", a0, a1, y0, y1, 0.045, 0.053, "blue")
W(18).box("Plate", -0.3, 0.3, 1.6, 1.9, 0.03, 0.045, "sale_red")
W(18).box("PlateText", -0.24, 0.24, 1.72, 1.78, 0.045, 0.053, "white")

# ---------------------------------------------------------------- the back: loading door, fire exit
slats(W(BACK), -H + 0.08, H - 0.08, 0.06, 2.6)
tags(W(BACK), -0.4, 0.3, 0.6, 2.0, 0.062, 1020, n=2)
for a in (-H + 0.15, H - 0.15):
    W(BACK).box("DockBumper", a - 0.08, a + 0.08, 0.6, 0.95, 0.0, 0.12, "rubber")
W(BACK).obox("DockLamp", 0.0, 3.2, 0.15, 0.12, 0.08, 0.15, "steel_dk")
W(BACK).box("DockLampLens", -0.08, 0.08, 3.11, 3.12, 0.06, 0.24, "dark")
E = W(EXIT)
E.box("ExitDoor", -0.45, 0.45, 0.04, 2.15, 0.0, 0.04, "steel_dk")
E.box("ExitPanel", -0.36, 0.36, 1.0, 1.06, 0.04, 0.05, "galv")
E.box("ExitBar", -0.3, 0.3, 0.95, 1.0, 0.04, 0.1, "steel_dk")
for (a0, a1, y0, y1) in ((-0.55, -0.45, 0.04, 2.25), (0.45, 0.55, 0.04, 2.25), (-0.55, 0.55, 2.15, 2.25)):
    E.box("ExitFrame", a0, a1, y0, y1, 0.0, 0.05, "steel_dk")
    E.proud("architrave", a0, a1, y0, y1, 0.05)
E.box("ExitSign", -0.2, 0.2, 2.35, 2.52, 0.0, 0.08, "white")
E.box("ExitSignLit", -0.16, 0.16, 2.38, 2.49, 0.08, 0.088, "exit")
E.box("Step", -0.7, 0.7, 0.0, 0.06, 0.0, 0.6, "city_concrete")

# ---------------------------------------------------------------- decay on the drum
for k in (5, 12, 16):
    downpipe(W(k), 0.0, 5.47, mk="galv_dk", d=0.14)
for (k, seed) in ((10, 1030), (14, 1031), (1, 1032)):
    vine(W(k), 0.1, 0.0, 3.6, seed, spread=0.4)
for (k, seed) in ((1, 1040), (15, 1041), (23, 1042), (6, 1043)):
    tags(W(k), -0.5, 0.2, 1.2, 2.6, 0.032, seed, n=2)
r = rnd(1050)
for i in range(N):
    if i not in FRONT and i != EXIT:
        weeds_along(W(i), -H + 0.1, H - 0.1, 1050 + i, n=r.randint(0, 2), y=0.0)
    if r.random() < 0.5 and i not in FRONT:
        a = r.uniform(-H + 0.2, H - 0.2)
        W(i).decal("Streak", a - 0.07, a + 0.07, 3.1, 4.7, "city_grime", d=0.03)
for (k, a, y) in ((2, 0.0, 2.2), (11, 0.1, 1.6), (17, -0.1, 3.0)):
    W(k).decal("Crack", a - 0.3, a + 0.3, y - 0.35, y + 0.35, "city_cracks", d=0.03)
# Ground: a traffic cone, a split soil bag and its spill, paint tins, flattened boxes, litter.
F = W(SHUT)
cone = F.P(0.55, 0.0, 1.25)
hull("ConeBase", [(cone[0] + sx * 0.17, y, cone[2] + sz * 0.17) for sx in (-1, 1) for sz in (-1, 1) for y in (0.0, 0.04)], "cone", collide=False)
hull("Cone", cyl_pts(cone[0], cone[2], 0.12, 0.04, 0.06, 10) + [(cone[0], 0.45, cone[2])], "cone", collide=False)
hull("ConeBand", cyl_pts(cone[0], cone[2], 0.075, 0.2, 0.26, 10), "white", collide=False)
bag = W(19).P(0.3, 0.0, 0.9)
obox("SoilBag", (bag[0], 0.06, bag[2]), (0.22, 0.055, 0.15), "bag_green", yaw=25)
blob("Soil", (bag[0] + 0.25, 0.0, bag[2] - 0.1), 0.2, "soil", 1060, squash=0.3)
for k, (i, a) in enumerate(((21, -0.3), (21, 0.2), (22, 0.0))):
    p = W(i).P(a, 0.0, 0.35)
    hull("PaintTin", cyl_pts(p[0], p[2], 0.09, 0.0, 0.18, 10), r.choice(("white", "blue", "sale_red")), collide=False)
    hull("PaintLid", cyl_pts(p[0], p[2], 0.095, 0.18, 0.195, 10), "steel_lt", collide=False)
for k, (i, a) in enumerate(((20, -0.2), (18, 0.1), (BACK, 0.0))):
    p = W(i).P(a, 0.0, 1.0)
    obox("FlatBox", (p[0], 0.012 + 0.004 * k, p[2]), (0.38, 0.004, 0.3), "cardboard", yaw=r.uniform(0, 90))
ground_litter(W(SHUT).P(0.0, 0.0, 1.6), 1.0, 1070, n=6)

# ---------------------------------------------------------------- the dome
for k in range(24):
    az = 15.0 * k
    pts = [on_dome(az, el, 0.03)[0] for el in [1.0 + 5.5 * j for j in range(15)]]
    polyline("Seam", [tuple(p) for p in pts if p is not None], 0.02, "galv_dk", 4)
for el in (30.0, 60.0, 80.0):
    pts = [on_dome(az, el, 0.03)[0] for az in [7.5 * j for j in range(49)]]
    polyline("Hoop", [tuple(p) for p in pts if p is not None], 0.025 if el < 80 else 0.04, "galv_dk", 4)
r = rnd(1080)
for k in range(16):  # rust runs down the panels
    az, el = r.uniform(0, 360), r.uniform(6, 40)
    p, n = on_dome(az, el, 0.0)
    skin("RustRun", p, n, r.uniform(0.04, 0.09), r.uniform(0.3, 0.7), 0.01, 0.014, "rust", jag=0.2, seed=1080 + k)
for k in range(3):  # mushroom vents
    p, n = on_dome(70.0 + 120.0 * k, 55.0, -0.05)
    hull("Vent", cyl_pts(p[0], p[2], 0.1, p[1], p[1] + 0.3, 8), "galv_dk", collide=False)
    hull("VentCap", cyl_pts(p[0], p[2], 0.18, p[1] + 0.3, p[1] + 0.36, 8) + [(p[0], p[1] + 0.44, p[2])], "galv", collide=False)
p, n = on_dome(180.0, 40.0, 0.0)  # a black plastic patch over a leak, weighted with bricks
skin("Patch", p, n, 0.6, 0.5, 0.012, 0.024, "black", spin=8, jag=0.18, seed=1090)
for k in range(3):
    q, n2 = on_dome(180.0 + (k - 1) * 5, 40.0 + (k % 2) * 4 - 2, 0.0)
    skin("PatchBrick", q, n2, 0.11, 0.055, 0.024, 0.09, "brick", spin=r.uniform(0, 90), seed=1091 + k)
for k in range(8):
    p, n = on_dome(r.uniform(0, 360), r.uniform(1, 25), 0.0)
    skin("Dropping", p, n, 0.03, 0.05, 0.012, 0.015, "dropping", spin=r.uniform(0, 180), seed=1095 + k)
