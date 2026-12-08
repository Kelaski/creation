# PARK & PRAY PARKING, detail pass. Run from parking_garage.py after the blockout pieces exist
# (start(..., detail=True)). Brutalist: cast panels and deep fins outside, a giant lit P; inside, decks
# with painted bays and arrows, a color and a number per level, pipes, tube lights, a dead stair core.
# Detail adds no collision (the blockout's bodies stay as they are); the solid furniture (pay station,
# barrier, cars) is placed in props/buildings/parking_garage.tscn, which also has the lit signs' lights.
# Godot world coordinates. Names from parking_garage.py: T, X0, X1, Z0, Z1, H, SLITS_S, SLITS_E, SIDE, GATE,
# BAF, R1, R2, RX0, RX1, HOLE, PIERS.
exec(open(PY + "modern.py").read())
CITY.update({"asphalt": ("asphalt", 0.25, (1, 1, 1))})
FONT35.update({"1": "010 110 010 010 111", "2": "111 001 111 100 111", "3": "111 001 111 001 111"})
EMIT.update(roles({"lit_blue": "glow_blue"}))
EMIT_STRENGTH.update({"lit_blue": 0.9})

IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T  # the decks' inner faces
CON, DARK, WHITE, YEL = "city_concrete", "city_panel_dark", "city_panel_white", "city_panel_yellow"
LEVELS = ((0.0, "city_panel_orange", "1"), (4.0, "city_panel_teal", "2"), (8.0, "city_panel_yellow", "3"))


def _rule(shell, base, c, n):
    if n.y < -0.9 and (base.startswith("FloorRamp") or c.y < 0.01):
        return None
    if base == "Roof" and n.y > 0.9:
        return "city_roof_tar"
    if n.y < -0.9 and base in ("Floor2", "Floor3", "Roof"):
        return "city_panel_white"  # ceilings painted white, as garages do: they carry the light
    return CON


paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("parking_garage")

FS, FN, FW, FE = WF("x", Z0, -1), WF("x", Z1, 1), WF("z", X0, -1), WF("z", X1, 1)
IS, IN, IW, IE = (W.inner(T) for W in (FS, FN, FW, FE))
BW, BE = WF("z", BAF[0], -1), WF("z", BAF[1], 1)  # the baffle's two faces

# ---------------------------------------------------------------- outside: cast panels, fins, ribbon slits
cast = lambda i, j, r_: CON
cladding(FW, Z0, Z1, 0.3, 3.5, _g([GATE], 0.32), cast, 2001, pw=2.5, ph=1.6, d=0.05, gap=0.05, gone=0.0)
cladding(FN, X0, X1, 0.3, 3.5, [], cast, 2002, pw=2.4, ph=1.6, d=0.05, gap=0.05, gone=0.0)
cladding(FS, X0, X1, 0.3, H - 0.4, _g(SLITS_S, 0.16), cast, 2003, pw=2.4, ph=1.52, d=0.05, gap=0.05, gone=0.0)
cladding(FE, Z0, Z1, 0.3, H - 0.4, _g(SLITS_E, 0.16) + _g([SIDE], 0.16), cast, 2004, pw=2.5, ph=1.52, d=0.05, gap=0.05, gone=0.0)


def fin(W, a, y0, y1, d=0.24):
    """A cast fin: a wedge in plan and raked at both ends, so nothing could stand on it."""
    W.pts("Fin", [(a + s * w, y, q) for s in (-1, 1) for (w, y, q) in ((0.13, y0, 0.0), (0.07, y0 + 0.3, d), (0.07, y1 - 0.4, d), (0.13, y1, 0.0))], CON)


CORE = (36.4, 42.4)  # the stair core's strip up the west face
BIGP = (33.6, 9.2)   # the lit P: its middle (z, y)
for k in range(13):
    z = Z0 + 0.7 + 1.0 * k
    if z < CORE[0] - 0.3 and not BIGP[0] - 1.75 < z < BIGP[0] + 1.75:
        fin(FW, z, 5.35 if 26.5 < z < 33.5 else 3.7, H - 0.5)
for k in range(23):
    fin(FN, X0 + 1.0 + 1.0 * k, 3.7, H - 0.5)
band(FW, Z0, Z1, 3.5, 3.62, 0.09, "city_panel_orange", [(26.4, 33.6, 3.4, 3.7)])
band(FN, X0, X1, 3.5, 3.62, 0.09, "city_panel_orange")
cladding(FW, CORE[0], CORE[1], 3.66, H - 0.4, [], lambda i, j, r_: "city_panel_orange", 2005, pw=2.0, ph=1.42, d=0.07, gap=0.04, gone=0.0)
for (k, ch) in enumerate("PARK"):  # down the core
    sign_text(FW, ch, (CORE[0] + CORE[1]) / 2, 11.1 - 1.85 * k, 0.28, WHITE, 0.07, 0.06, "BigLetter")

# The giant P: a lit blue box with a white P on it
pz, py = BIGP
FW.box("PBox", pz - 1.45, pz + 1.45, py - 1.45, py + 1.45, 0.0, 0.16, "steel_dk")
FW.box("PFace", pz - 1.36, pz + 1.36, py - 1.36, py + 1.36, 0.16, 0.18, "lit_blue")
sign_text(FW, "P", pz, py, 0.42, "poster_lit", 0.18, 0.05, "BigLetter")
for (s, t) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    if s:
        FW.box("PRim", pz + min(s * 1.36, s * 1.45), pz + max(s * 1.36, s * 1.45), py - 1.45, py + 1.45, 0.16, 0.24, WHITE)
    else:
        FW.box("PRim", pz - 1.36, pz + 1.36, py + min(t * 1.36, t * 1.45), py + max(t * 1.36, t * 1.45), 0.16, 0.24, WHITE)

for (W, a0, a1, holes) in ((FW, Z0, Z1, [GATE]), (FN, X0, X1, []), (FS, X0, X1, []), (FE, Z0, Z1, [SIDE])):
    band(W, a0, a1, 0.0, 0.28, 0.08, "city_stone", _g(holes, 0.3 if holes == [GATE] else 0.14))
    saddle(W, a0, a1, H, -T - 0.02, 0.12, 0.0, "city_panel_gray")
    W.box("DripBand", a0, a1, H - 0.38, H - 0.28, 0.0, 0.08, "city_panel_orange")

r = rnd(2011)
for (W, rects) in ((FS, SLITS_S), (FE, SLITS_E)):  # the slits: a cast lip round each, its cables long cut
    for (a0, a1, y0, y1) in rects:
        S.setdefault("windows", []).append((W, a0, a1, y0, y1))
        glass_record(W, a0, a1, y0, y1, T, "open")
        for (V, d) in ((W, 0.1), (W.inner(T), 0.04)):
            for (p0, p1, q0, q1) in ((a0 - 0.14, a0, y0 - 0.14, y1 + 0.14), (a1, a1 + 0.14, y0 - 0.14, y1 + 0.14), (a0, a1, y0 - 0.14, y0), (a0, a1, y1, y1 + 0.14)):
                V.box("SlitLip", p0, p1, q0, q1, 0.0, d, "city_panel_gray")
        n = int((a1 - a0) / 2.0)
        for k in range(1, n):
            a = a0 + (a1 - a0) * k / n
            W.box("CableFoot", a - 0.05, a + 0.05, y0, y0 + 0.02, -0.25, -0.15, "steel_dk")
            tube("CableStub", W.P(a, y0 + 0.015, -0.2), W.P(a + r.uniform(-0.05, 0.05), y0 + r.uniform(0.08, 0.16), -0.2 + r.uniform(-0.05, 0.03)), 0.012, "steel", 6)

# ---------------------------------------------------------------- the car entrance (west)
ga0, ga1, _gy, gh = GATE
for (a0, a1, s) in ((ga0 - 0.3, ga0, 0), (ga1, ga1 + 0.3, 1)):
    FW.box("GateJamb", a0, a1, 0.0, gh + 0.28, 0.0, 0.1, YEL)
    for k in range(6):  # hazard stripes up each jamb
        y = 0.15 + 0.55 * k
        FW.pts("Hazard", [(a0 + 0.01, y, d) for d in (0.1, 0.112)] + [(a0 + 0.01, y + 0.22, d) for d in (0.1, 0.112)] + [(a1 - 0.01, y + 0.2, d) for d in (0.1, 0.112)] + [(a1 - 0.01, y + 0.42, d) for d in (0.1, 0.112)], DARK)
FW.box("GateHead", ga0, ga1, gh, gh + 0.28, 0.0, 0.1, YEL)
sign_text(FW, "CLEARANCE 9 FT", (ga0 + ga1) / 2, gh + 0.14, 0.033, "black", 0.1, 0.012)
for (a, word, mk) in ((29.0, "OUT", "neon_red"), (31.0, "IN", "neon_green")):  # hung inside the lintel
    IW.box("LaneSign", a - 0.5, a + 0.5, 3.24, 3.56, 0.0, 0.08, "black")
    sign_text(IW, word, a, 3.4, 0.045, mk, 0.08, 0.015, "NeonLetter")
FE.box("SideLamp", 26.7, 27.0, 2.72, 2.86, 0.0, 0.2, "steel_dk")
FE.box("SideLens", 26.73, 26.97, 2.695, 2.72, 0.05, 0.18, "sec_light")
fixture_light("bulb", FE.P(26.85, 2.54, 0.2), energy=1.1, rng=5.0)
doorway(FE, SIDE[0], SIDE[1], SIDE[3], T, mk="city_panel_gray", state="working", paint="doorpaint_green")
exit_sign(IE, (SIDE[0] + SIDE[1]) / 2, 2.95, right_of(IE))

# ---------------------------------------------------------------- deck paint
P0 = 0.02  # the ground plate's top
box("FloorPlate", IX0, IX1, 0.0, P0, IZ0, R1[0], "city_asphalt", collide=False)
box("FloorPlate", IX0, RX0, 0.0, P0, R1[0], IZ1, "city_asphalt", collide=False)
box("FloorPlate", RX1, IX1, 0.0, P0, R1[0], IZ1, "city_asphalt", collide=False)
box("GateSill", X0 + 0.01, IX0, 0.0, 0.015, ga0 + 0.01, ga1 - 0.01, "steel_dk", collide=False)
TOP = {0.0: P0, 4.0: 4.0, 8.0: 8.0}


def line(y, x0, x1, z0, z1, mk=WHITE):
    """Paint on a deck: a thin slab sunk in it, 12 mm proud."""
    box("DeckPaint", min(x0, x1), max(x0, x1), TOP[y] - 0.012, TOP[y] + 0.012, min(z0, z1), max(z0, z1), mk, collide=False)


def arrow(y, x, z, dx, dz, ln=2.2, mk=WHITE):
    """A lane arrow with its middle at (x, z), pointing along (dx, dz)."""
    F = PF((x, TOP[y], z), (dx, 0, dz), (-dz, 0, dx))
    s = 1.0 if F.n.y > 0 else -1.0
    F.box("DeckArrow", -ln / 2, ln / 2 - 0.7, -0.09, 0.09, -0.012 * s, 0.012 * s, mk)
    F.pts("DeckArrow", [(a, b, d) for (a, b) in ((ln / 2 - 0.69, -0.34), (ln / 2 - 0.69, 0.34), (ln / 2, 0.0)) for d in (-0.012, 0.012)], mk)


def deck_text(y, text, x, z, u, up, mk=WHITE):
    """Letters on a deck, read by someone looking along `up` ("+x", "-x", "+z", "-z")."""
    (ux, uz) = {"+x": (1, 0), "-x": (-1, 0), "+z": (0, 1), "-z": (0, -1)}[up]
    right = Vector((ux, 0, uz)).cross(Vector((0, 1, 0)))
    F = PF((x, TOP[y], z), right, (ux, 0, uz))
    block_text(lambda a0, a1, b0, b1: F.box("DeckLetter", a0, a1, b0, b1, -0.012, 0.012, mk), text, 0.0, 0.0, u, 1)


def stop(y, x, z, ax):
    """A cast wheel stop on two pins."""
    hx, hz = (0.8, 0.07) if ax == "x" else (0.07, 0.8)
    _hull("WheelStop", [(x + s * (hx - q * (0.0 if ax == "x" else 0.03)), TOP[y] + h, z + t * (hz - q * (0.03 if ax == "x" else 0.0))) for s in (-1, 1) for t in (-1, 1) for (h, q) in ((-0.004, 0), (0.1, 1))], YEL, False)


BAY = 2.7
for (y, xs, skip) in ((0.0, 4, ()), (4.0, 4, ()), (8.0, 6, ())):  # bays along the south wall
    for k in range(xs + 1):
        line(y, 0.65 + BAY * k - 0.06, 0.65 + BAY * k + 0.06, IZ0 + 0.1, IZ0 + 5.0)
    for k in range(xs):
        stop(y, 0.65 + BAY * (k + 0.5), IZ0 + 0.55, "x")
for y in (4.0, 8.0):  # and along the west wall
    for k in range(5):
        z = 24.0 + BAY * k
        line(y, IX0 + 0.1, IX0 + 4.6, z - 0.06, z + 0.06)
        if k < 4:
            stop(y, IX0 + 0.55, z + BAY / 2, "z")
for k in range(5):  # over the first ramp, on the top deck
    line(8.0, 0.6 + BAY * k - 0.06, 0.6 + BAY * k + 0.06, 38.9, IZ1 - 0.1)
    if k < 4:
        stop(8.0, 0.6 + BAY * (k + 0.5), IZ1 - 0.5, "x")
for (y, x, z, dx, dz) in ((0.0, -3.4, 33.6, 0, 1), (0.0, 2.4, 36.5, 1, 0), (0.0, 12.4, 36.5, 1, 0), (0.0, 16.0, 38.2, 0, 1), (0.0, 4.4, 31.5, -1, 0), (4.0, 0.6, 39.9, -1, 0), (4.0, 2.2, 31.6, 1, 0), (4.0, 9.0, 31.6, 1, 0), (8.0, 16.0, 34.0, 0, -1), (8.0, 9.0, 31.4, -1, 0)):
    arrow(y, x, z, dx, dz)
deck_text(0.0, "SLOW", -3.4, 36.0, 0.16, "+z")
deck_text(0.0, "UP", 16.0, 40.6, 0.2, "-x", YEL)
deck_text(4.0, "UP", 0.4, 36.6, 0.2, "+x", YEL)
deck_text(4.0, "SLOW", 13.9, 31.6, 0.16, "+x")
deck_text(8.0, "END", 5.2, 31.4, 0.16, "-x", YEL)
for k in range(8):  # the walkway to the side door
    line(0.0, 15.75, 17.3, 28.3 + 0.62 * k, 28.6 + 0.62 * k, YEL)
for z in (28.6, 29.4, 30.6, 31.4):  # rumble strips inside the gate
    line(0.0, -5.4, -5.28, z - 0.3, z + 0.3, YEL)

# ---------------------------------------------------------------- the ramps
UPS = ((R1, lambda x: 4.0 * (RX1 - x) / (RX1 - RX0), -1), (R2, lambda x: 4.0 + 4.0 * (x - RX0) / (RX1 - RX0), 1))


def slope_pts(f, x0, x1, z0, z1, t=0.014):
    return [(x, f(x) + d, z) for x in (x0, x1) for z in (z0, z1) for d in (-0.012, t)]


for ((z0, z1), f, dr) in UPS:
    zm = (z0 + z1) / 2
    for (a, b) in ((z0 + 0.12, z0 + 0.24), (z1 - 0.24, z1 - 0.12)):
        _hull("RampLine", slope_pts(f, RX0 + 0.3, RX1 - 0.3, a, b), YEL, False)
    for k in range(22):  # grip ribs, left out where the arrows are
        x = RX0 + 0.75 + 0.5 * k
        if min(abs(x - c) for c in (5.0, 11.0)) > 1.3:
            _hull("RampRib", slope_pts(f, x - 0.04, x + 0.04, z0 + 0.4, z1 - 0.4, 0.01), DARK, False)
    for x in (5.0, 11.0):
        _hull("RampArrow", slope_pts(f, x - dr * 1.0, x + dr * 0.3, zm - 0.1, zm + 0.1), WHITE, False)
        _hull("RampArrow", [(x + dr * a, f(x + dr * a) + d, zm + b) for (a, b) in ((0.31, -0.4), (0.31, 0.4), (1.05, 0.0)) for d in (-0.012, 0.014)], WHITE, False)


def hazard(W, a0, a1, y0, y1, d0=0.0, w=0.3):
    """A yellow edge with raked dark stripes."""
    W.box("EdgePlate", a0, a1, y0, y1, d0, d0 + 0.02, YEL)
    n = int((a1 - a0) / (2 * w))
    g = (a1 - a0) / n
    for k in range(n):
        a = a0 + g * k + 0.03
        W.pts("EdgeStripe", [(a + p, y, d) for (p, y) in ((0.0, y0 + 0.01), (g * 0.42, y0 + 0.01), (g * 0.35, y1 - 0.01), (g * 0.77, y1 - 0.01)) for d in (d0 + 0.02, d0 + 0.03)], DARK)


hx0, hx1, hz0, hz1 = HOLE
hazard(WF("z", RX1, -1), R1[0] + 0.05, IZ1 - 0.05, 3.64, 3.96)   # over the foot of the first ramp
hazard(WF("z", RX0, 1), R2[0] + 0.05, R2[1] - 0.05, 7.64, 7.96)  # and of the second
hazard(WF("x", R2[0], 1), RX0 + 0.05, RX1 - 0.4, 7.64, 7.96)
for (W, f0, z) in ((WF("x", R1[0], -1), UPS[0][1], 0.0), (WF("x", R2[0], -1), UPS[1][1], 4.0)):  # a raked stripe up each ramp's flank
    (xa, xb) = (RX0 + 0.05, RX1 - 1.7) if z == 0.0 else (RX0 + 1.7, RX1 - 0.05)
    col = LEVELS[1][1] if z == 0.0 else LEVELS[2][1]
    cap = 3.58 if z == 0.0 else 7.58
    lim = lambda x: min(f0(x) - 0.12, cap)
    xk = RX1 - 12.0 * (cap + 0.12) / 4.0 if z == 0.0 else RX0 + 12.0 * (cap + 0.12 - 4.0) / 4.0
    xs = sorted((xa, xk, xb))
    for (p, q) in zip(xs, xs[1:]):
        W.pts("FlankStripe", [(x, lim(x) - h, d) for x in (p, q) for h in (0.0, 0.34) for d in (0.0, 0.02)], col)
sign_text(WF("x", R1[0], -1), "LEVEL 2", 5.0, 1.5, 0.11, WHITE, 0.0, 0.02, "WallLetter")
sign_text(WF("x", R2[0], -1), "LEVEL 3", 11.0, 5.5, 0.11, WHITE, 0.0, 0.02, "WallLetter")

# ---------------------------------------------------------------- the hole in deck 2: rebar, rubble under it
r = rnd(2031)
for (W, a0, a1) in ((WF("x", hz0, 1), hx0, hx1), (WF("x", hz1, -1), hx0, hx1), (WF("z", hx0, 1), hz0, hz1), (WF("z", hx1, -1), hz0, hz1)):
    a = a0 + 0.2
    while a < a1 - 0.2:  # torn concrete under the lip, bent bars out of it
        w = r.uniform(0.18, 0.4)
        e = min(a + w, a1 - 0.06)
        W.pts("TornEdge", [(a, 3.62, 0.0), (e, 3.62, 0.0), (a, 3.9, 0.0), (e, 3.94, 0.0), ((a + e) / 2 - 0.05, 3.68, r.uniform(0.08, 0.2)), ((a + e) / 2 + 0.05, 3.8, r.uniform(0.06, 0.14))], CON)
        if r.random() < 0.65:
            q, d1 = (a + e) / 2, r.uniform(0.25, 0.45)
            W.tube("Rebar", (q, 3.76, 0.0), (q + r.uniform(-0.06, 0.06), 3.74, d1), 0.012, "rust", 6)
            W.tube("Rebar", (q, 3.755, d1 - 0.03), (q + r.uniform(-0.15, 0.15), 3.74 - r.uniform(0.1, 0.3), d1 + 0.1), 0.012, "rust", 6)
        a = e + r.uniform(0.02, 0.2)
low_rubble((13.6, P0, 27.2), 1.3, 2032, 22, 0, CON)

# ---------------------------------------------------------------- walls and piers: a color and a number per level
WALLS = ((IW, IZ0, IZ1, [GATE]), (IE, IZ0, IZ1, [SIDE] + SLITS_E), (IS, IX0, IX1, SLITS_S), (IN, IX0, IX1, []))
for (y, col, num) in LEVELS:
    base = P0 if y == 0.0 else y
    for (W, a0, a1, holes) in WALLS:
        if W is IN:  # the first ramp lies along it; level 2's wall there is over the ramp
            spans = [(IX0, RX0 - 0.1), (RX1 + 0.1, IX1)] if y < 8.0 else [(IX0, IX1)]
        else:
            spans = [(a0, a1)]
        for (b0, b1) in spans:
            band(W, b0, b1, base, y + 0.14, 0.03, "city_stone", _g(holes, 0.16))
            band(W, b0, b1, y + 0.7, y + 1.15, 0.015, col, _g(holes, 0.18) + ([(36.5, 41.6, y, y + 3.3)] if W is IW else []))
    for (px, pz_) in PIERS:
        for W in (WF("x", pz_ - 0.4, -1), WF("x", pz_ + 0.4, 1), WF("z", px - 0.4, -1), WF("z", px + 0.4, 1)):
            c = px if W.axis == "x" else pz_
            W.box("PierBand", c - 0.4, c + 0.4, y + 1.3, y + 2.5, 0.0, 0.015, col)
            sign_text(W, num, c, y + 1.9, 0.15, WHITE if num != "3" else "black", 0.015, 0.015, "PierNumber")
            hazard(W, c - 0.4, c + 0.4, base + 0.005, y + 0.62, 0.0, 0.13)
        for (sx, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):  # rubber corner guards
            ex, ez = px + sx * 0.405, pz_ + sz * 0.405
            box("CornerGuard", ex - 0.035, ex + 0.035, base, y + 1.2, ez - 0.035, ez + 0.035, "rubber", collide=False)
sign_text(IN, "LEVEL 3", 6.0, 10.2, 0.16, YEL, 0.0, 0.02, "WallLetter")
sign_text(IS, "GOD HELP YOUR CAR", 6.0, 2.6, 0.085, YEL, 0.0, 0.02, "WallLetter")
sign_text(IE, "NO PEEING", 34.6, 2.3, 0.085, WHITE, 0.0, 0.02, "WallLetter")
sign_text(IW, "LOST", 29.4, 6.6, 0.16, WHITE, 0.0, 0.02, "WallLetter")
sign_text(IW, "STILL LOST", 29.4, 10.6, 0.13, "city_panel_orange", 0.0, 0.02, "WallLetter")

# The baffle: chevrons turning you round it, a lit board, scrapes
for (W, way) in ((BW, 1), (BE, -1)):
    band(W, BAF[2], BAF[3], P0, 0.14, 0.03, "city_stone")
hazard(BW, BAF[2] + 0.05, BAF[3] - 0.05, 0.2, 0.55, 0.0, 0.3)
for k in range(5):
    a = 27.4 + 1.25 * k
    for s in (-1, 1):
        BW.pts("Chevron", [(a + p, 1.5 + s * q, d) for (p, q) in ((0.0, 0.5), (0.34, 0.5), (0.5, 0.0), (0.84, 0.0)) for d in (0.0, 0.02)], YEL)
BW.box("FreeBoard", 28.2, 31.8, 2.5, 3.3, 0.0, 0.08, "black")
sign_text(BW, "SPACES", 30.0, 3.07, 0.05, "poster_lit", 0.08, 0.015, "BoardLetter")
sign_text(BW, "999", 30.0, 2.72, 0.07, "neon_green", 0.08, 0.015, "BoardLetter")
sign_text(BE, "WAY OUT", 30.0, 2.6, 0.12, WHITE, 0.0, 0.02, "WallLetter")
hazard(BE, BAF[2] + 0.05, BAF[3] - 0.05, 0.2, 0.55, 0.0, 0.3)
for W in (WF("x", BAF[2], -1), WF("x", BAF[3], 1)):
    hazard(W, BAF[0] + 0.02, BAF[1] - 0.02, 0.2, 2.4, 0.0, 0.1)

# ---------------------------------------------------------------- the stair core (west wall, every level): all out of order
for (y, col, num) in LEVELS:
    b = P0 if y == 0.0 else y
    IW.box("CorePanel", 36.7, 41.4, b, y + 3.1, 0.0, 0.04, col)
    for a in (37.3, 38.9):  # two elevators: a steel frame, two leaves, one pair jammed ajar
        for (p0, p1, q0, q1) in ((a - 0.1, a, b, y + 2.3), (a + 1.2, a + 1.3, b, y + 2.3), (a, a + 1.2, y + 2.2, y + 2.3)):
            IW.box("LiftFrame", p0, p1, q0, q1, 0.04, 0.12, "chrome")
        gap = 0.07 if (a > 38) == (num != "2") else 0.004
        IW.box("LiftVoid", a, a + 1.2, b, y + 2.2, 0.04, 0.05, "black")
        for (p0, p1) in ((a + 0.01, a + 0.6 - gap), (a + 0.6 + gap, a + 1.19)):
            IW.box("LiftLeaf", p0, p1, b + 0.01, y + 2.19, 0.05, 0.08, "steel")
        IW.box("LiftLamp", a + 0.3, a + 0.9, y + 2.42, y + 2.64, 0.04, 0.09, "black")
        sign_text(IW, "OUT", a + 0.6, y + 2.53, 0.028, "neon_red", 0.09, 0.01, "LiftLetter")
    IW.box("LiftButtons", 38.64, 38.76, y + 1.05, y + 1.35, 0.04, 0.06, "chrome")
    for q in (1.13, 1.27):
        disc(IW, 38.7, y + q, 0.025, 0.06, 0.072, "marquee" if num != "3" else "bulb_dead", "LiftButton", 10)
    for (p0, p1, q0, q1) in ((40.3, 40.4, b, y + 2.25), (41.2, 41.3, b, y + 2.25), (40.4, 41.2, y + 2.15, y + 2.25)):
        IW.box("CoreFrame", p0, p1, q0, q1, 0.04, 0.11, WHITE)
    IW.box("CoreDoor", 40.4, 41.2, b + 0.01, y + 2.15, 0.04, 0.07, "city_doorpaint")
    IW.box("CorePush", 40.48, 41.12, y + 1.0, y + 1.08, 0.07, 0.11, "chrome")
    for (q, tilt) in ((0.75, 9.0), (1.5, -7.0)):
        IW.obox("CorePlank", 40.8, y + q, 0.135, 0.62, 0.08, 0.018, "city_oak", tilt=tilt)
    sign_text(IW, "STAIRS", 40.8, y + 2.53, 0.034, WHITE if num != "3" else "black", 0.04, 0.015, "CoreLetter")
    sign_text(IW, "LEVEL " + num, 39.05, y + 2.9, 0.045, WHITE if num != "3" else "black", 0.04, 0.015, "CoreLetter")

for y in (0.0, 4.0, 8.0):  # a fire hose behind glass on every level
    for (p0, p1, q0, q1) in ((15.5, 15.56, 1.3, 2.3), (16.24, 16.3, 1.3, 2.3), (15.56, 16.24, 1.3, 1.36), (15.56, 16.24, 2.24, 2.3)):
        IN.box("HoseBox", p0, p1, y + q0, y + q1, 0.0, 0.2, "red")
    IN.box("HoseBack", 15.56, 16.24, y + 1.36, y + 2.24, 0.0, 0.03, "cream")
    for (q, d0, d1, mk) in ((0.27, 0.03, 0.12, "red"), (0.2, 0.12, 0.135, "cream"), (0.07, 0.135, 0.15, "brass")):
        disc(IN, 15.9, y + 1.8, q, d0, d1, mk, "HoseReel", 18)
    IN.box("HoseBar", 15.56, 16.24, y + 1.78, y + 1.82, 0.16, 0.2, "red")
    for (q0, q1) in ((1.37, 1.775), (1.825, 2.23)):
        IN.box("HoseBar", 15.88, 15.92, y + q0 - 0.01, y + q1 + 0.01, 0.16, 0.2, "red")
        for (p0, p1) in ((15.57, 15.875), (15.925, 16.23)):
            IN.box("HosePane", p0, p1, y + q0, y + q1, 0.17, 0.18, "city_glass")
    sign_text(IN, "FIRE", 15.9, y + 2.42, 0.03, "red", 0.0, 0.015, "FireLetter")

# ---------------------------------------------------------------- ceilings: beams, sprinkler pipes, ducts, lights
CEIL = ((3.6, [HOLE, (RX0, RX1, R1[0], R1[1])]), (7.6, [(RX0, RX1, R2[0], R2[1])]), (11.6, []))
for (top, holes) in CEIL:
    for z in (27.0, 33.5):
        for (x0, x1, _a, _b) in rect_minus(IX0, IX1, z - 0.3, z + 0.3, holes):
            if _b - _a > 0.5:
                box("Beam", x0, x1, top - 0.22, top, _a, _b, WHITE, collide=False)
    zp = 24.7 if top != 3.6 else 24.5  # the red sprinkler main, its drops, hangers
    tube("SprinklerMain", (IX0, top - 0.16, zp), (IX1, top - 0.16, zp), 0.05, "red", 10)
    for k in range(8):
        x = IX0 + 1.5 + 2.9 * k
        tube("PipeHanger", (x, top, zp), (x, top - 0.12, zp), 0.012, "steel_dk", 6)
        tube("SprinklerHead", (x + 0.8, top - 0.2, zp), (x + 0.8, top - 0.3, zp), 0.02, "brass", 8)
    for (z, rr, mk) in ((30.2, 0.07, "pipe"), (30.45, 0.04, "steel")):
        tube("ServicePipe", (IX0, top - 0.12, z), (IX1, top - 0.12, z), rr, mk, 10)
    for k in range(6):
        x = IX0 + 2.0 + 3.8 * k
        box("PipeStrap", x - 0.03, x + 0.03, top - 0.21, top, 30.09, 30.53, "steel_dk", collide=False)
for (px, pz_) in PIERS:  # a drain down each pier, deck by deck
    for (y0, y1) in ((P0, 3.38), (4.0, 7.38), (8.0, 11.38)):
        s = 1 if px > 6 else -1
        tube("Drain", (px + s * 0.49, y0, pz_ + 0.22), (px + s * 0.49, y1, pz_ + 0.22), 0.06, "pipe", 10)
        for q in (0.9, 2.8):
            box("DrainClip", min(px + s * 0.4, px + s * 0.56), max(px + s * 0.4, px + s * 0.56), y0 + q, y0 + q + 0.05, pz_ + 0.14, pz_ + 0.3, "steel_dk", collide=False)

LAMPS = ((-3.4, 3.6, 25.4, "x", "on"), (-3.4, 3.6, 32.0, "z", "on"), (-2.6, 3.6, 38.4, "x", "flicker"), (3.0, 3.6, 28.8, "x", "on"), (9.0, 3.6, 28.8, "x", "on"), (5.0, 3.6, 35.6, "x", "on"), (11.0, 3.6, 35.6, "x", "on"), (16.2, 3.6, 31.6, "z", "on"), (16.0, 3.6, 40.4, "z", "on"),
         (-3.0, 7.6, 28.8, "z", "on"), (-2.4, 7.6, 38.4, "x", "on"), (4.0, 7.6, 28.8, "x", "flicker"), (10.5, 7.6, 31.8, "x", "on"), (15.8, 7.6, 34.6, "z", "on"), (5.0, 7.6, 40.6, "x", "on"), (11.5, 7.6, 40.6, "x", "on"),
         (-3.0, 11.6, 29.0, "z", "on"), (4.0, 11.6, 28.8, "x", "on"), (11.5, 11.6, 28.8, "x", "on"), (5.5, 11.6, 36.6, "x", "on"), (14.0, 11.6, 36.6, "x", "flicker"), (3.0, 11.6, 40.8, "x", "on"), (-3.0, 11.6, 39.0, "z", "on"))
for (x, top, z, ax, state) in LAMPS:
    linear_light((x, top, z), 1.8, ax, drop=0.3, state=state, energy=1.5, rng=8.5)
for (x, top, z, tilt) in ((-3.4, 3.6, 29.0, 0.0), (15.0, 7.6, 24.4, 14.0), (8.0, 11.6, 33.0, 0.0)):
    linear_light((x, top, z), 1.8, "x", drop=0.3, live=False, tilt=tilt)

# ---------------------------------------------------------------- oil, tire marks, cones, leaks, weeds
r = rnd(2051)
for (y, x, z) in ((0.0, 2.0, 25.8), (0.0, 10.1, 26.2), (0.0, 6.0, 33.5), (4.0, 7.4, 26.0), (4.0, -3.2, 25.5), (8.0, 4.7, 26.0), (8.0, 12.0, 32.0), (0.0, 15.6, 34.0)):
    for _k in range(3):
        a, b = x + r.uniform(-0.35, 0.35), z + r.uniform(-0.35, 0.35)
        q = r.uniform(0.12, 0.34)
        n = 12
        _hull("OilSpot", [(a + q * r.uniform(0.85, 1.1) * math.cos(2 * math.pi * i / n), TOP[y] + d, b + q * math.sin(2 * math.pi * i / n)) for i in range(n) for d in (-0.005, 0.008 + 0.003 * _k)], "black", False)
for (y, x, z, yaw) in ((0.0, -4.9, 33.4, 30.0), (0.0, 1.2, 35.2, 110.0), (4.0, 10.9, 25.0, 60.0), (4.0, 10.8, 27.6, 10.0), (8.0, 14.9, 33.6, 80.0)):  # cones, knocked over
    c_, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    Q = lambda t, h, w: (x + c_ * t - s_ * w, TOP[y] + h, z + s_ * t + c_ * w)
    n = 10
    ringp = lambda t, rr, lift: [Q(t, lift + rr * math.sin(2 * math.pi * i / n), rr * math.cos(2 * math.pi * i / n)) for i in range(n)]
    cy_ = lambda t: 0.135 - 0.105 * t / 0.42  # its side lies on the deck
    cr = lambda t: 0.12 - 0.095 * t / 0.42
    for (t0, t1, mk) in ((0.0, 0.16, "orange"), (0.16, 0.27, "paper"), (0.27, 0.42, "orange")):
        _hull("Cone", ringp(t0, cr(t0), cy_(t0)) + ringp(t1, cr(t1), cy_(t1)), mk, False)
    _hull("ConeFoot", [Q(t, h, w) for t in (-0.03, 0.0) for h in (0.0, 0.3) for w in (-0.15, 0.15)], "rubber", False)
vine(FN, 16.4, 0.1, 6.0, 2061, spread=0.6)
vine(FS, -4.9, 0.1, 5.0, 2062, spread=0.5)
for (W, a0, a1, s) in ((FW, Z0, ga0 - 0.6, 2063), (FW, ga1 + 0.6, Z1, 2064), (FN, X0, X1, 2065), (FS, X0, X1, 2066), (FE, SIDE[1] + 1.0, Z1, 2067)):
    weeds_along(W, a0, a1, s)
for (W, a0, a1, y1) in ((FS, X0 + 0.5, X1 - 0.8, 12.1), (FE, Z0 + 0.5, Z1 - 0.8, 12.1), (FS, X0 + 2.5, X1 - 2.0, 8.9), (FW, Z0 + 0.4, ga0 - 1.2, 3.4), (FN, X0 + 0.6, X1 - 0.8, 3.4)):
    a = a0
    while a < a1:
        w = r.uniform(0.25, 0.6)
        streak(W, a, a + w, y1 - r.uniform(0.9, 2.4), y1, 0.06)
        a += w + r.uniform(1.4, 3.2)
for (x, z) in ((1.5, 27.5), (9.0, 38.0), (14.0, 30.0)):
    tube("Vent", (x, 12.0, z), (x, 12.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 12.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)
