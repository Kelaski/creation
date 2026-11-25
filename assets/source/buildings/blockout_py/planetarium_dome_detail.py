# POOPVILLE PLANETARIUM, detail pass (Task 7): cracked and overgrown. Run from rim.py (CX, CZ set)
# after the blockout hulls exist: the collision is final (Wall drum r 4.5, 0..6; WallDome; WallBand
# r 4.65, 5.75..6.25); this paints the shells and adds visual-only detail. Godot world coordinates.
# A cream stucco drum on a concrete plinth with pilasters, a star-chart frieze and a copper cornice;
# a patinated copper dome on ribs, its observation slit shuttered but one shutter slid open on the
# projector's glow; moss, cracks and a tarp over a leak; the double doors chained shut under a hood.
R, N = 4.5, 24
DOOR = (14, 15)  # the two chords either side of the vertex at 225 deg: the side facing the centre
C3 = (CX, 6.0, CZ)  # the dome's centre


def W(i):
    return CF(CX, CZ, R, N, i % N)


def h_of():
    return W(0).h


H = h_of()


def _hash(c):
    return int(abs(math.sin(c.x * 12.9898 + c.y * 78.233 + c.z * 37.719)) * 43758.5453) % 100


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell == "wall":
        if n.y > 0.9 or c.y > 5.75:
            return None  # the drum's top under the dome, its band zone inside the band
        return "city_concrete" if c.y < 0.5 else "city_plaster_cream"
    if shell == "dome":
        if n.y < -0.9:
            return None
        # One colour per dome panel (the quad between two ribs and two rings), not per triangle.
        az = math.atan2(c.z - CZ, c.x - CX)
        el = math.asin(max(-1.0, min(1.0, (c.y - 6.0) / max((c - Vector((CX, 6.0, CZ))).length, 1e-6))))
        h = _hash(Vector((math.floor(az / math.radians(15.0)), math.floor(el / math.radians(11.25)), 3.0)))
        if c.y < 6.7 and h < 55:
            return "patina_dk"
        return "copper" if h < 4 else ("patina2" if h < 45 else "patina")
    return "copper"  # the band: a copper gutter ring


cut_levels(shells("Wall"), (0.5, 5.75))
paint_shells(_rule)
settle_shells()
DOME = shell_bvh("WallDome")


def dirv(az, el):
    a, e = math.radians(az), math.radians(el)
    return (math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a))


def on_dome(az, el, off):
    p, n = surf(DOME, C3, dirv(az, el))
    return (p + n * off) if p is not None else None, n


def pilaster(k, y0, y1, w, dd, mk, base="Pilaster"):
    """A pilaster wrapping the drum's vertex k (between chords k - 1 and k)."""
    A, B = W(k - 1), W(k)
    pts = [A.P(a, y, d) for a in (A.h - w, A.h) for y in (y0, y1) for d in (0.0, dd)]
    pts += [B.P(a, y, d) for a in (-B.h, -B.h + w) for y in (y0, y1) for d in (0.0, dd)]
    o = _hull(base, pts, mk, False)
    A.drop_back(o)
    B.drop_back(o)
    return o


# ---------------------------------------------------------------- the drum
ring("Plinth", CX, CZ, R, N, 0.0, 0.06, 0.0, 0.5, "city_concrete", skip=DOOR)
ring("PlinthCap", CX, CZ, R, N, 0.0, 0.085, 0.5, 0.56, "city_concrete", skip=DOOR)
ring("Cornice", CX, CZ, R, N, 0.0, 0.05, 5.4, 5.52, "city_concrete")
ring("Cornice", CX, CZ, R, N, 0.0, 0.11, 5.52, 5.75, "copper")
ring("FriezeBase", CX, CZ, R, N, 0.0, 0.03, 4.42, 4.5, "city_concrete")
for k in range(0, N, 2):
    if k in (14, 16):
        continue  # the doors' vertex neighbours: the architraves and posters stand there
    pilaster(k, 0.56, 4.42, 0.2, 0.07, "city_plaster_cream")
    pilaster(k, 0.56, 0.78, 0.25, 0.1, "city_concrete", "PilasterBase")
    pilaster(k, 4.5, 5.4, 0.26, 0.09, "city_concrete", "Capital")

# The star-chart frieze: a navy band of panels between the capitals, stars, a few constellation
# lines and planets (fronts 8 mm apart: panel 1.2 cm, lines 2.45, stars 3.2, planets 3.0 / 3.8).
r = rnd(901)
for i in range(N):
    Wi = W(i)
    Wi.box("Frieze", -H, H, 4.55, 5.35, 0.0, 0.012, "navy")
    stars = []
    for s in range(r.randint(4, 7)):
        a, y = r.uniform(-H + 0.25, H - 0.25), r.uniform(4.62, 5.28)
        q = r.uniform(0.012, 0.024)
        Wi.obox("Star", a, y, 0.022, q, q, 0.01, "star", tilt=45)
        stars.append((a, y))
    for (p, q) in zip(stars, stars[1:3]):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < 0.1:
            continue
        t = -math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        Wi.obox("StarLine", (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0.0225, L / 2 - 0.04, 0.004, 0.002, "star", tilt=t)
for (i, mk, rr, ringed) in ((2, "planet_red", 0.2, False), (8, "planet_ring", 0.24, True), (19, "planet_blue", 0.18, False),
                            (11, "planet_red", 0.12, False)):
    Wi = W(i)
    Wi.pts("Planet", [(0.15 + rr * math.cos(2 * math.pi * k / 14), 4.95 + rr * math.sin(2 * math.pi * k / 14), d)
                      for k in range(14) for d in (0.012, 0.03)], mk)
    if ringed:
        Wi.obox("PlanetRing", 0.15, 4.95, 0.038, rr * 1.7, 0.025, 0.004, "planet_ring", tilt=-14)

# ---------------------------------------------------------------- the entrance (chords 14 and 15)
A, B = W(DOOR[0]), W(DOOR[1])
YD = 2.35
for (Wd, a0, a1) in ((A, H - 0.66, H - 0.05), (B, -H + 0.05, -H + 0.66)):
    ringseg("Step", CX, CZ, R, N, Wd.i, 0.0, 0.75, 0.0, 0.06, "city_concrete")
    Wd.box("Door", a0, a1, 0.08, YD, 0.015, 0.055, "door_navy")
    Wd.box("DoorPanel", a0 + 0.09, a1 - 0.09, 0.25, 1.2, 0.055, 0.065, "door_navy")
    am = (a0 + a1) / 2
    Wd.pts("Porthole", [(am + 0.17 * math.cos(2 * math.pi * k / 12), 1.68 + 0.17 * math.sin(2 * math.pi * k / 12), d)
                        for k in range(12) for d in (0.055, 0.085)], "brass")
    Wd.pts("PortholeGlass", [(am + 0.12 * math.cos(2 * math.pi * k / 12), 1.68 + 0.12 * math.sin(2 * math.pi * k / 12), d)
                             for k in range(12) for d in (0.06, 0.093)], "dark")
    Wd.tube("PushBar", (a0 + 0.1, 1.05, 0.12), (a1 - 0.1, 1.05, 0.12), 0.018, "brass", 6)
    for a in (a0 + 0.1, a1 - 0.1):
        Wd.box("PushBarFoot", a - 0.02, a + 0.02, 1.03, 1.07, 0.055, 0.12, "brass")
    Wd.box("Lintel", a0 - 0.13 if Wd is A else -H, H if Wd is A else a1 + 0.13, YD, YD + 0.16, 0.0, 0.05, "city_concrete")
    Wd.proud("lintel", a0 - 0.13 if Wd is A else -H, H if Wd is A else a1 + 0.13, YD, YD + 0.16, 0.05)
A.box("Architrave", H - 0.78, H - 0.66, 0.06, YD, 0.0, 0.04, "city_concrete")
A.proud("architrave", H - 0.78, H - 0.66, 0.06, YD, 0.04)
B.box("Architrave", -H + 0.66, -H + 0.78, 0.06, YD, 0.0, 0.04, "city_concrete")
B.proud("architrave", -H + 0.66, -H + 0.78, 0.06, YD, 0.04)
pilaster(15, 0.06, YD, 0.05, 0.04, "city_concrete", "Mullion")
# The chain through both push bars, its padlock hanging.
pts = [A.P(H - 0.3, 1.05, 0.13), A.P(H - 0.12, 0.98, 0.16), B.P(-H + 0.12, 0.98, 0.16), B.P(-H + 0.3, 1.05, 0.13)]
polyline("Chain", pts, 0.012, "steel_dk", 5)
obox("Padlock", tuple((Vector(pts[1]) + Vector(pts[2])) / 2 + Vector((0, -0.09, 0))), (0.04, 0.05, 0.02), "brass",
     yaw=-math.degrees(A.ang + math.radians(7.5)) + 90)
# A hood over the doors on brackets, a lamp under it, a star emblem over it. Q3 (ruling R29): solid,
# a convex body round each half of the hood and its fascia; a pent hood falling 52 degrees (from
# 3.3 m at the wall to 2.6 m at its front), so it is no perch (flat at 2.8 m its top saw SpawnA).
HOOD_TAN = math.tan(math.radians(52.0))


def hood_under(d):
    return 3.3 - d * HOOD_TAN - 0.1


for Wd in (A, B):
    with clutter("Hood", col=("hull", ("Hood", "HoodFascia")), separate=False):
        ringseg_pent("Hood", CX, CZ, R, N, Wd.i, 0.0, 0.55, 3.3, 3.3 - 0.55 * HOOD_TAN, 0.1, "copper")
        ringseg("HoodFascia", CX, CZ, R, N, Wd.i, 0.55, 0.6, hood_under(0.55) - 0.06, 3.3 - 0.55 * HOOD_TAN + 0.03, "copper")
for (Wd, a) in ((A, H - 0.85), (B, -H + 0.85)):
    Wd.tube("HoodBracket", (a, 2.32, 0.02), (a, hood_under(0.45) - 0.02, 0.45), 0.025, "steel_dk")
    Wd.box("HoodBracketPlate", a - 0.06, a + 0.06, 2.1, 2.4, 0.0, 0.02, "steel_dk")
lamp = Vector(A.P(H, hood_under(0.3) - 0.07, 0.3))  # its top on the hood's underside (Q1 grounding: 3 cm under it)
obox("DoorLampCan", tuple(lamp), (0.09, 0.07, 0.09), "steel_dk")
ball("DoorLampBulb", tuple(lamp + Vector((0, -0.1, 0))), 0.055, "bulb", 3, 8)
for k in range(5):
    t = math.radians(90 + 72 * k)
    for Wd, sgn in ((A, 1), (B, -1)):
        pass
emb = (Vector(A.P(H, 3.25, 0.0)) + Vector(B.P(-H, 3.25, 0.0))) / 2
for k in range(5):
    t = 90 + 72 * k
    # Rays of a gold star, laid on chord A (its far tip may cross the vertex: 3 cm proud, never seen).
    A.obox("Emblem", H - 0.02 + 0.13 * math.cos(math.radians(t)), 3.7 + 0.13 * math.sin(math.radians(t)), 0.03,  # over the raised hood (Q3)
           0.14, 0.035, 0.012, "gold", tilt=-t)

# Show-time poster case (chord 13) and the boarded ticket window (chord 16).
P13 = W(13)
P13.box("PosterCase", -0.4, 0.4, 0.85, 2.15, 0.0, 0.05, "gold")
P13.proud("frame", -0.4, 0.4, 0.85, 2.15, 0.05)
P13.box("Poster", -0.33, 0.33, 0.92, 2.08, 0.05, 0.058, "poster_sky")
P13.pts("PosterSun", [(0.08 + 0.13 * math.cos(2 * math.pi * k / 12), 1.7 + 0.13 * math.sin(2 * math.pi * k / 12), d)
                      for k in range(12) for d in (0.058, 0.066)], "poster_sun")
P13.obox("PosterRing", 0.08, 1.7, 0.07, 0.24, 0.02, 0.003, "planet_ring", tilt=-12)
for k in range(5):
    P13.box("PosterText", -0.25, 0.25 - 0.08 * (k % 2), 1.0 + k * 0.09, 1.04 + k * 0.09, 0.058, 0.064, "star")
P13.obox("PosterTorn", 0.2, 0.98, 0.075, 0.12, 0.08, 0.003, "paper", tilt=24, lean=12)
window_boarded(W(16), -0.32, 0.32, 1.0, 1.65, 0.3, 910, frame="city_concrete", inside=False, planks=2)
for i, k in enumerate((4, 9, 20)):
    # Narrow, the planks capped: each chord has a pilaster at one end (|a| > 0.387).
    window_boarded(W(k), -0.22, 0.22, 2.3, 3.3, 0.3, 920 + i, frame="city_concrete", inside=False, max_half=0.3)

# ---------------------------------------------------------------- decay on the drum
for (k, seed) in ((6, 930), (21, 931)):
    downpipe(W(k), 0.0, 5.75, mk="copper")
for (k, seed) in ((2, 940), (7, 941), (10, 942), (18, 943), (22, 944), (0, 945)):
    vine(W(k), 0.0, 0.0, 4.6 if k % 2 == 0 else 3.4, seed, spread=0.45)
r = rnd(950)
for i in range(N):
    if i not in DOOR:
        weeds_along(W(i), -H + 0.1, H - 0.1, 950 + i, n=r.randint(0, 2))
    if r.random() < 0.6:
        a = r.uniform(-H + 0.2, H - 0.2)
        streak(W(i), a - 0.08, a + 0.08, 1.4, 4.38, 0.008)  # under the frieze base
for (k, a, y) in ((3, 0.1, 1.6), (11, -0.2, 2.6), (17, 0.0, 1.2), (19, 0.15, 3.0), (23, -0.1, 0.9)):
    W(k).decal("Crack", a - 0.35, a + 0.35, y - 0.4, y + 0.45, "city_cracks", d=0.008)
for (k, a, y) in ((12, 0.0, 3.2), (1, 0.1, 2.0)):
    W(k).decal("Peel", a - 0.3, a + 0.3, y - 0.2, y + 0.25, "city_grime", d=0.008)
ground_litter(A.P(H, 0.0, 1.3), 0.9, 960, n=6)  # (Q1 grounding: the 7th lay 3.2 cm up, on nothing)

# ---------------------------------------------------------------- the dome
SLIT = 210.0  # the observation slit's meridian (front left, seen from the street to the south-west)
for k in range(12):
    az = 30.0 * k
    if abs((az - SLIT + 180) % 360 - 180) < 20:
        continue
    pts = [on_dome(az, el, 0.045)[0] for el in [1.5 + 5.6 * j for j in range(15)]]
    polyline("Rib", [tuple(p) for p in pts if p is not None], 0.035, "copper", 5)
for el in (22.5, 45.0, 67.5):
    pts = [on_dome(az, el, 0.04)[0] for az in [7.5 * j for j in range(49)]]
    polyline("Hoop", [tuple(p) for p in pts if p is not None], 0.028, "copper", 5)
# The slit: rails either side, shutter plates between them, one slid aside over the glow.
SW = 0.3
for el0, el1 in [(8 + 9 * j, 17 + 9 * j) for j in range(8)]:
    def at(el, side, off):
        rr = R * math.cos(math.radians(el))
        return on_dome(SLIT + side * math.degrees(math.asin(min(0.9, SW / max(rr, 0.4)))), el, off)[0]
    if el0 == 35:
        shift = 2.2
        q = [at(el, s, 0.0) for el in (el0, el1) for s in (-1, 1)]
        _hull("SlitGlow", [tuple(p + (p - Vector(C3)).normalized() * o) for p in q for o in (0.012, 0.016)], "slit_glow", False)
        q = [at(el, s + shift, 0.0) for el in (el0 + 0.4, el1 - 0.4) for s in (-1, 1)]
        _hull("Shutter", [tuple(p + (p - Vector(C3)).normalized() * o) for p in q for o in (0.06, 0.085)], "galv", False)
        continue
    q = [at(el, s, 0.0) for el in (el0 + 0.2, el1 - 0.2) for s in (-1, 1)]
    _hull("Shutter", [tuple(p + (p - Vector(C3)).normalized() * o) for p in q for o in (0.022, 0.046)], "galv", False)
for s in (-1.15, 1.15):
    pts = []
    for el in [6 + 3 * j for j in range(26)]:
        rr = R * math.cos(math.radians(el))
        p = on_dome(SLIT + s * math.degrees(math.asin(min(0.9, SW / max(rr, 0.4)))), el, 0.055)[0]
        if p is not None:
            pts.append(tuple(p))
    polyline("SlitRail", pts, 0.03, "steel_dk", 5)
# The cupola and its lightning rod on the crown.
hull("Cupola", cyl_pts(CX, CZ, 0.2, 10.38, 10.6, 10), "copper", collide=False)
hull("CupolaCap", cyl_pts(CX, CZ, 0.23, 10.6, 10.64, 10), "patina_dk", collide=False)
ball("Finial", (CX, 10.72, CZ), 0.08, "gold", 3, 8)
tube("LightningRod", (CX, 10.78, CZ), (CX + 0.03, 11.35, CZ), 0.012, "steel_dk", 5)
# Moss on the lower dome, a few cracks, a blue tarp roped over a leak, droppings, a sapling in the
# gutter and two vines climbing on from the drum.
r = rnd(970)
for k in range(12):
    az, el = r.uniform(0, 360), r.uniform(2.0, 16.0)
    if abs((az - SLIT + 180) % 360 - 180) < 12:
        continue
    p, n = on_dome(az, el, 0.0)
    skin("Moss", p, n, r.uniform(0.25, 0.6), r.uniform(0.2, 0.45), 0.012, 0.018, r.choice(("moss", "weeds")), spin=r.uniform(0, 90),
         jag=0.35, seed=970 + k)
for k in range(5):
    az, el = r.uniform(0, 360), r.uniform(8, 50)
    pts = []
    for j in range(6):
        pts.append(on_dome(az + r.uniform(-4, 4), el + j * r.uniform(2.5, 4.5), 0.016)[0])
    polyline("DomeCrack", [tuple(p) for p in pts if p is not None], 0.011, "dark", 4)
p, n = on_dome(100.0, 34.0, 0.0)
skin("Tarp", p, n, 0.85, 0.65, 0.014, 0.03, "tarp_blue", spin=12, jag=0.12, seed=975)
for (az, el) in ((92.0, 40.0), (108.0, 29.0)):
    a, _n = on_dome(az, el, 0.035)
    b, _n = on_dome(az + 3, 2.0, 0.03)
    polyline("Rope", [tuple(a), tuple(on_dome(az + 1.5, 16.0, 0.03)[0]), tuple(b)], 0.012, "rope", 4)
for k in range(10):
    az = r.uniform(0, 360)
    p, n = on_dome(az, r.uniform(1, 30), 0.0)
    skin("Dropping", p, n, 0.03, 0.05, 0.012, 0.015, "dropping", spin=r.uniform(0, 180), seed=980 + k)
for (k, seed) in ((2, 985), (7, 986)):
    az0 = 360.0 * (k + 0.5) / N
    pts = [on_dome(az0 + r.uniform(-3, 3), el, 0.03)[0] for el in (1.5, 5.0, 9.0, 13.0, 17.0, 21.0)]
    pts = [tuple(p) for p in pts if p is not None]
    polyline("DomeStem", pts, 0.015, "stem", 4)
    for p in pts[1:]:
        for s in range(3):
            q, n = on_dome(az0 + r.uniform(-6, 6), r.uniform(1, 22), 0.0)
            skin("DomeLeaf", q, n, 0.06, 0.04, 0.02, 0.026, r.choice(("leaf", "leaf2")), spin=r.uniform(0, 180), seed=seed * 10 + s)
# The sapling in the gutter (north side), the uplights on the band (two dead).
sp = pol(CX, CZ, math.radians(60.0), 4.58, 6.25)
tube("Sapling", sp, (sp[0] + 0.05, 7.0, sp[2] + 0.04), 0.02, "stem", 5)
for k in range(5):
    blob("SaplingLeaves", (sp[0] + r.uniform(-0.2, 0.2), 6.85 + r.uniform(0, 0.25), sp[2] + r.uniform(-0.2, 0.2)), 0.13,
         r.choice(("leaf", "leaf2")), 990 + k, squash=0.6)
for k, az in enumerate((185.0, 205.0, 245.0, 265.0, 30.0, 120.0)):
    p = pol(CX, CZ, math.radians(az), 4.58, 6.25)
    obox("Uplight", (p[0], 6.31, p[2]), (0.08, 0.055, 0.08), "steel_dk", yaw=-az)
    lit = k < 4
    obox("UplightLens", (p[0], 6.37, p[2]), (0.06, 0.006, 0.06), "uplight" if lit else "dark", yaw=-az)
