# SUDS-O-MAT, detail pass. Run from laundromat.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (washers, dryers, folding table, the fallen bathtub, a cart, rubble). Godot
# world coordinates (lib.py). Names used from laundromat.py: T, X1, Z1, PZ, AX, TOP, SL, SX0,
# SX1, STAIR_HOLE, the openings and WIN_* tables.
CITY.update({"plaster_rose": ("plaster", 0.5, (1.0, 0.84, 0.80)), "plaster_blue": ("plaster", 0.5, (0.80, 0.88, 1.0)),
             "tile_cream": ("tile", 1.0, (0.95, 0.92, 0.84)), "carpet_rust": ("fabric", 0.6, (0.62, 0.34, 0.26))})
COLORS.update(roles({"enamel_w": "trim_white", "lm_chrome": "chrome", "lm_dark": "trim_charcoal", "lm_blue": "sky", "lm_rail": "trim_charcoal",
                     "soap": "orange", "cloth1": "red", "cloth2": "denim", "cloth3": "yellow", "cloth4": "trim_green",
                     "curtain_a": "orange", "curtain_b": "trim_green", "brassy": "brass"}))


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < 8.0


def _rule(shell, base, c, n):
    if shell == "ramp" or base == "WallRail":
        return None  # visible steps and railings replace them
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_plaster_blue" if c.y < 4.0 else "city_brick"
        if c.y < 4.0:
            return "city_tile_cream" if c.y < 1.4 else "city_plaster_cream"
        if c.z > PZ + 0.15:
            return "city_plaster_cream"
        return "city_plaster_rose" if c.x < AX + 0.15 else "city_plaster_green"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar" if shell == "roof" else "city_wood"
        return "city_plaster" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner")]
cut_levels(_walls, (1.4, 4.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("laundromat")

box("FloorPlate", T, X1 - T, 0.0, 0.015, T, PZ, "city_lino", collide=False)
box("FloorPlate", T, X1 - T, 0.0, 0.015, PZ + T, SL[0] - 0.1, "city_concrete", collide=False)
box("FloorPlate", T, STAIR_HOLE[0], 0.0, 0.015, SL[0] - 0.1, Z1 - T, "city_concrete", collide=False)
box("FloorPlate", STAIR_HOLE[1], X1 - T, 0.0, 0.015, SL[0] - 0.1, Z1 - T, "city_concrete", collide=False)

# ---------------------------------------------------------------- the stair
stairs("x", SL[0], SL[1], SX0, SX1, 0.0, 4.0)
RZ = SL[0] - 0.05
for y in (4.98, 4.62, 4.26):
    tube("StairRail", (STAIR_HOLE[0], y, RZ), (STAIR_HOLE[1] + 0.05, y, RZ), 0.025 if y > 4.9 else 0.016, "lm_rail", 6)
    tube("StairRail", (STAIR_HOLE[1] + 0.05, y, RZ), (STAIR_HOLE[1] + 0.05, y, SL[1] - 0.02), 0.025 if y > 4.9 else 0.016, "lm_rail", 6)
for k in range(6):
    x = STAIR_HOLE[0] + 0.02 + (STAIR_HOLE[1] - STAIR_HOLE[0]) * k / 5
    tube("StairBaluster", (x, 4.0, RZ), (x, 4.98, RZ), 0.02, "lm_rail", 6)
tube("StairBaluster", (STAIR_HOLE[1] + 0.05, 4.0, SL[1] - 0.05), (STAIR_HOLE[1] + 0.05, 4.98, SL[1] - 0.05), 0.02, "lm_rail", 6)
WBi = WF("x", Z1 - T, -1)   # the back wall, inside: a handrail up the stair
tube("StairHandrail", (SX0, 0.95, Z1 - T - 0.06), (SX1, 4.95, Z1 - T - 0.06), 0.022, "city_wood_dark", 6)

# ---------------------------------------------------------------- facades
WF_F = WF("x", 0.0, -1)
WF_B = WF("x", Z1, 1)
WF_W = WF("z", 0.0, -1)
WF_E = WF("z", X1, 1)


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _slots(side):
    out = []
    for (s, f, c) in WIN_SLOTS:
        if s == side:
            out.append((c - WIN_W, c + WIN_W) + _wy(s, f))
    return out


SIDES = ((WF_F, 0.0, X1, [DOOR_FRONT] + CORNER_F + _slots("F"), (0.0, CORNER_F[1][0] - 0.2)),
         (WF_B, 0.0, X1, BLOWN_BACK + [SLIDE_HOLE] + _slots("S"), None),
         (WF_W, 0.0, Z1, BLOWN_W + _slots("W"), None),
         (WF_E, 0.0, Z1, CORNER_E + _slots("E"), (CORNER_E[1][1] + 0.2, Z1)))
for (W, a0, a1, holes, cor) in SIDES:
    g = _grow(holes, 0.5 if W in (WF_B, WF_W) else 0.14)
    band(W, a0, a1, 0.0, 0.4, 0.04, "city_concrete", g)
    band(W, a0, a1, 3.85, 4.1, 0.05, "city_stone", g)
    c0, c1 = cor if cor else (a0, a1)
    cornice(W, c0, c1, TOP, T, "city_stone", grow=0.05, ridge=True)
# The shopfront: a white fascia over the windows and door (the sign hangs on it), blue tile
# pilasters at the corners and beside the door.
for a in (0.0, 3.4, 5.3, X1 - 0.3):
    WF_F.box("Pilaster", a, a + 0.3, 0.4, 2.9, 0.0, 0.06, "lm_blue")

# ---------------------------------------------------------------- windows
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 7200 + i, lit=(i in (1, 5)), inside=True)
i = 0
for (W, opens) in ((WF_F, F_OPEN), (WF_B, S_OPEN), (WF_W, W_OPEN), (WF_E, E_OPEN)):
    for (a0, a1, y0, y1) in opens:
        window_open(W, a0, a1, y0, y1, T, 7300 + i)
        i += 1
ac_unit(WF_B, 6.5, 4.25, 7401)
ac_unit(WF_W, 5.4, 4.25, 7402)

# ---------------------------------------------------------------- doors
doorway(WF_F, DOOR_FRONT[0], DOOR_FRONT[1], 2.4, T, mk="lm_chrome", step=0.6, state="empty")
doorway(WF("x", PZ, -1), DOOR_BACK[0], DOOR_BACK[1], 2.3, T, mk="frame", state="working", paint="paintwood")
doorway(WF("x", PZ + T, 1), DOOR_A[0], DOOR_A[1], 2.3, T, mk="city_wood_dark", y=4.0, state="working", paint="paintwood_green")
doorway(WF("x", PZ + T, 1), DOOR_B[0], DOOR_B[1], 2.3, T, mk="city_wood_dark", y=4.0, state="broken")
WF_F.box("DoorLampBase", 4.36, 4.64, 2.6, 2.78, 0.0, 0.06, "steel_dk")
WF_F.box("DoorLampGlass", 4.4, 4.6, 2.62, 2.76, 0.06, 0.12, "sec_light")

# ---------------------------------------------------------------- blown walls, slide hole
ragged_breach(WF_W, ragged_rects(BLOWN_W, 7501), 7502, "brick", "city_plaster_blue")
for _q in BLOWN_W:
    glass_record(WF_W, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_W.inner(T), ragged_rects(BLOWN_W, 7503), 7504, "brick", "city_plaster_cream")
ragged_breach(WF_B, ragged_rects(BLOWN_BACK, 7505), 7506, "brick", "city_plaster_blue")
for _q in BLOWN_BACK:
    glass_record(WF_B, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_B.inner(T), ragged_rects(BLOWN_BACK, 7507), 7508, "brick", "city_plaster_cream")
rubble((-0.9, 0.0, 3.5), 1.1, 7511, n=12, h=0.3)
rubble((0.9, 0.0, 3.4), 0.6, 7512, n=7, h=0.2)
rubble((1.5, 0.0, Z1 + 0.9), 1.0, 7513, n=11, h=0.28)
r = rnd(7521)
for k in range(14):
    side = r.choice(("l", "r", "t", "t"))
    if side == "t":
        a, y = r.uniform(SLIDE_HOLE[0], SLIDE_HOLE[1]), SLIDE_HOLE[3] + r.uniform(0.0, 0.1)
    else:
        a, y = (SLIDE_HOLE[0] - r.uniform(0.0, 0.07)) if side == "l" else (SLIDE_HOLE[1] + r.uniform(0.0, 0.07)), r.uniform(0.2, SLIDE_HOLE[3])
    for W in (WF_B, WF_B.inner(T)):
        W.obox("BrokenBrick", a, y, 0.02, r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
for (a, sd) in ((7.3, 31), (8.15, 32), (8.85, 34)):
    tuft("Weeds", WF_B.P(a, 0.0, 0.5), 0.75, 7530 + sd)

# ---------------------------------------------------------------- apartment B's torn corner
r = rnd(7551)
for (W, steps) in ((WF_F, CORNER_F), (WF_E, CORNER_E)):
    for (a0, a1, y0, _y1) in steps:
        for k in range(int((a1 - a0) / 0.22)):
            a = a0 + 0.1 + k * 0.22
            for V in (W, W.inner(T)):
                V.obox("BrokenBrick", a, y0 + r.uniform(-0.03, 0.05), 0.02, 0.1, r.uniform(0.03, 0.05), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-14, 14))
for k in range(5):
    x = r.uniform(CORNER[0] + 0.2, CORNER[1] - 0.2)
    tube("Rebar", (x, 7.85, CORNER[3]), (x + r.uniform(-0.15, 0.15), 7.85 - r.uniform(0.2, 0.55), CORNER[3] - r.uniform(0.15, 0.45)), 0.012, "rust", 4)
    z = r.uniform(CORNER[2] + 0.2, CORNER[3] - 0.2)
    tube("Rebar", (CORNER[0], 7.85, z), (CORNER[0] + r.uniform(0.15, 0.45), 7.85 - r.uniform(0.2, 0.55), z + r.uniform(-0.15, 0.15)), 0.012, "rust", 4)
obox("HangingSlab", (7.6, 7.85, CORNER[3] - 0.35), (0.6, 0.12, 0.35), "city_concrete", pitch=-48, pivot=(7.6, 7.85, CORNER[3]))
rubble((7.7, 4.0, 1.3), 0.8, 7552, n=10, h=0.3)
rubble((X1 - 0.9, 0.0, -0.95), 0.8, 7553, n=9, h=0.28)   # kept off the side street's pavement


# ---------------------------------------------------------------- apartment A's caved floor, the tub
def _torn_edge(hole, y, seed, top):
    x0, x1, z0, z1 = hole
    r = rnd(seed)
    for (ax, e, u0, u1, s) in (("x", z0, x0, x1, -1), ("x", z1, x0, x1, 1), ("z", x0, z0, z1, -1), ("z", x1, z0, z1, 1)):
        u = u0 + 0.1
        while u < u1 - 0.1:
            L = r.uniform(0.25, 0.6)
            jut = r.uniform(0.04, 0.2)
            mid = u + L / 2
            c = (mid, y - 0.14, e - s * jut / 2) if ax == "x" else (e - s * jut / 2, y - 0.14, mid)
            h = (L / 2, 0.12, jut / 2 + 0.06) if ax == "x" else (jut / 2 + 0.06, 0.12, L / 2)
            tip = r.uniform(8, 26) * (1 if s < 0 else -1)
            # a broken piece of the slab itself: its concrete with the slab's own finish still
            # on top (roofing on a roof, the floor's on a floor), both tipped about one center
            pit, rol = (tip if ax == "x" else 0), (-tip if ax == "z" else 0)
            obox("SlabEdge", (c[0], c[1] - 0.025, c[2]), (h[0], 0.095, h[2]), "city_concrete", pitch=pit, roll=rol, pivot=c)
            obox("SlabEdgeTop", (c[0], c[1] + 0.095, c[2]), (h[0] + 0.004, 0.025, h[2] + 0.004), top, pitch=pit, roll=rol, pivot=c)
            if top == "city_roof_tar" and r.random() < 0.45:   # torn roofing hanging in off the break
                fl = r.uniform(0.18, 0.34)
                fc = (mid, y - 0.03, e - s * (jut + fl / 2)) if ax == "x" else (e - s * (jut + fl / 2), y - 0.03, mid)
                fh = (L / 2 - 0.04, 0.008, fl / 2) if ax == "x" else (fl / 2, 0.008, L / 2 - 0.04)
                fp = (mid, y - 0.03, e - s * jut) if ax == "x" else (e - s * jut, y - 0.03, mid)
                ft = r.uniform(25, 55) * (1 if s < 0 else -1)
                obox("RoofFlap", fc, fh, "city_roof_tar", pitch=ft if ax == "x" else 0, roll=-ft if ax == "z" else 0, pivot=fp)
            if r.random() < 0.6:
                p = (mid, y - 0.2, e) if ax == "x" else (e, y - 0.2, mid)
                q = (p[0] + (0 if ax == "x" else -s * r.uniform(0.2, 0.45)), p[1] - r.uniform(0.2, 0.6), p[2] + (-s * r.uniform(0.2, 0.45) if ax == "x" else 0))
                tube("Rebar", p, q, 0.012, "rust", 4)
            u += L


_torn_edge(CAVE_FLOOR, 4.0, 7561, "city_wood")
rubble((2.72, 0.0, 3.85), 0.55, 7562, n=12, h=0.3)
# The cast iron bathtub that came down with the floor: it landed square on its claw feet under
# the hole, cracking the tiles, and the slab's chunks and a joist came down into and over it.
# A real hollow shell (wall segments round a floor), a rolled rim, taps, a waste, a plug chain.
def _rr(x0, x1, z0, z1, r, n=4):
    out = []
    for (cx, cz, a0) in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


TX0, TX1, TZ0, TZ1 = 1.5, 2.26, 3.04, 4.56
with clutter("Tub", col=("hull", ("TubBody",)), separate=True):
    _ot, _ob = _rr(TX0, TX1, TZ0, TZ1, 0.3), _rr(TX0 + 0.07, TX1 - 0.07, TZ0 + 0.09, TZ1 - 0.09, 0.24)
    _it, _ib = _rr(TX0 + 0.06, TX1 - 0.06, TZ0 + 0.06, TZ1 - 0.06, 0.24), _rr(TX0 + 0.14, TX1 - 0.14, TZ0 + 0.17, TZ1 - 0.17, 0.17)
    _rim = _rr(TX0 - 0.035, TX1 + 0.035, TZ0 - 0.035, TZ1 + 0.035, 0.33)
    hull("TubBody", [(x, y, z) for (x, z) in _ob for y in (0.17, 0.3)], "enamel_w", collide=False)
    for i in range(len(_ot)):
        k = (i + 1) % len(_ot)
        hull("TubBody", [(x, 0.66, z) for (x, z) in (_ot[i], _ot[k], _it[i], _it[k])] + [(x, 0.2, z) for (x, z) in (_ob[i], _ob[k])]
             + [(x, 0.3, z) for (x, z) in (_ib[i], _ib[k])], "enamel_w", collide=False)
        hull("TubRim", [(x, y, z) for (x, z) in (_rim[i], _rim[k], _it[i], _it[k]) for y in (0.655, 0.7)], "enamel_w", collide=False)
    hull("TubScum", [(x, y, z) for (x, z) in _rr(TX0 + 0.16, TX1 - 0.16, TZ0 + 0.2, TZ1 - 0.2, 0.15) for y in (0.29, 0.31)], "city_grime", collide=False)
    for (x, z) in ((TX0 + 0.15, TZ0 + 0.22), (TX1 - 0.15, TZ0 + 0.22), (TX0 + 0.15, TZ1 - 0.22), (TX1 - 0.15, TZ1 - 0.22)):
        ball("TubFoot", (x, 0.065, z), 0.065, "lm_chrome", 4, 8)
        tube("TubAnkle", (x, 0.09, z), ((x + (TX0 + TX1) / 2) / 2, 0.24, z), 0.035, "lm_chrome", 6)
    # taps and spout on the end's rim, the overflow plate, the waste, a plug on its chain
    _tz = TZ1 - 0.02
    for (dx, mk) in ((-0.13, "sign_red"), (0.13, "lm_blue")):
        tube("TubTap", ((TX0 + TX1) / 2 + dx, 0.7, _tz), ((TX0 + TX1) / 2 + dx, 0.8, _tz), 0.018, "lm_chrome", 6)
        tube("TubTapHead", ((TX0 + TX1) / 2 + dx - 0.045, 0.815, _tz), ((TX0 + TX1) / 2 + dx + 0.045, 0.815, _tz), 0.014, "lm_chrome", 5)
        tube("TubTapHead", ((TX0 + TX1) / 2 + dx, 0.815, _tz - 0.045), ((TX0 + TX1) / 2 + dx, 0.815, _tz + 0.045), 0.014, "lm_chrome", 5)
        ball("TubTapCap", ((TX0 + TX1) / 2 + dx, 0.835, _tz), 0.02, mk, 3, 6)
    tube("TubSpout", ((TX0 + TX1) / 2, 0.7, _tz), ((TX0 + TX1) / 2, 0.78, _tz), 0.022, "lm_chrome", 6)
    tube("TubSpout", ((TX0 + TX1) / 2, 0.775, _tz + 0.01), ((TX0 + TX1) / 2, 0.75, _tz - 0.16), 0.02, "lm_chrome", 6)
    tube("TubOverflow", ((TX0 + TX1) / 2, 0.52, TZ1 - 0.085), ((TX0 + TX1) / 2, 0.52, TZ1 - 0.1), 0.04, "lm_chrome", 8)
    tube("TubWaste", ((TX0 + TX1) / 2, 0.28, TZ1 - 0.36), ((TX0 + TX1) / 2, 0.33, TZ1 - 0.36), 0.035, "lm_chrome", 8)
    tube("TubPlugChain", ((TX0 + TX1) / 2, 0.51, TZ1 - 0.1), ((TX0 + TX1) / 2 + 0.12, 0.32, TZ1 - 0.5), 0.006, "lm_chrome", 4)
    tube("TubPlug", ((TX0 + TX1) / 2 + 0.12, 0.285, TZ1 - 0.5), ((TX0 + TX1) / 2 + 0.12, 0.345, TZ1 - 0.5), 0.03, "lm_dark", 8)
    tube("TubWastePipe", ((TX0 + TX1) / 2, -0.01, TZ1 - 0.36), ((TX0 + TX1) / 2, 0.21, TZ1 - 0.36), 0.03, "lm_chrome", 6)
    # what came down with it: slab chunks in the basin, a snapped joist across the rim
    obox("TubChunk", (TX0 + 0.3, 0.345, TZ0 + 0.5), (0.13, 0.06, 0.17), "concrete", yaw=25, pivot=(TX0 + 0.3, 0.31, TZ0 + 0.5))
    obox("TubChunk", (TX1 - 0.27, 0.33, TZ0 + 0.85), (0.09, 0.05, 0.11), "concrete", yaw=-40, pivot=(TX1 - 0.27, 0.31, TZ0 + 0.85))
    obox("TubChunk", (TX0 + 0.36, 0.318, TZ0 + 1.02), (0.07, 0.04, 0.06), "city_brick", yaw=70, pivot=(TX0 + 0.36, 0.31, TZ0 + 1.02))
    obox("TubJoist", ((TX0 + TX1) / 2 - 0.05, 0.75, TZ0 + 0.42), (0.62, 0.05, 0.035), "city_wood_dark", yaw=18, pivot=((TX0 + TX1) / 2 - 0.05, 0.7, TZ0 + 0.42))
for (x, z, w, d, yw) in ((TX0 - 0.1, TZ0 + 0.1, 0.5, 0.012, 30), (TX1 + 0.12, TZ1 - 0.3, 0.42, 0.012, -55), (TX0 + 0.3, TZ1 + 0.2, 0.36, 0.01, 80)):
    obox("TileCrack", (x, 0.018, z), (w / 2, 0.003, d), "lm_dark", yaw=yw)
# apartment B's kitchen table: a small laminate table on steel legs, a stool pushed back, one tipped
with clutter("KitchenTable", col=("box", ("KitchenTop",)), separate=True):
    rbox("KitchenTop", 5.7, 6.75, 4.7, 4.76, 3.05, 3.8, 0.02, "enamel_w")
    rbox("KitchenApron", 5.76, 6.69, 4.62, 4.7, 3.11, 3.74, 0.015, "lm_dark")
    for (x, z) in ((5.8, 3.15), (6.65, 3.15), (5.8, 3.7), (6.65, 3.7)):
        tube("KitchenLeg", (x, 4.012, z), (x, 4.63, z), 0.025, "lm_chrome", 8)
tube("StoolSeat", (6.2, 4.44, 4.25), (6.2, 4.5, 4.25), 0.17, "lm_blue", 14)
tube("StoolLeg", (6.2, 4.012, 4.25), (6.2, 4.44, 4.25), 0.03, "lm_chrome", 8)
tube("StoolFoot", (6.2, 4.012, 4.25), (6.2, 4.03, 4.25), 0.15, "lm_chrome", 12)
tube("StoolSeatTipped", (5.2, 4.18, 3.3), (5.26, 4.18, 3.3), 0.17, "lm_blue", 14)
tube("StoolLegTipped", (5.26, 4.18, 3.3), (5.68, 4.05, 3.36), 0.03, "lm_chrome", 8)
tube("TornPipe", (2.9, 3.7, 4.4), (2.7, 3.0, 4.2), 0.03, "pipe", 6)
tube("TornPipe", (1.5, 3.7, 3.2), (1.62, 3.2, 3.3), 0.03, "pipe", 6)

# ---------------------------------------------------------------- the wash hall
def washer(z0, seed, open_door=False, gone=False):
    """A front-loader against the east wall, its door facing west."""
    r = rnd(seed)
    x0, x1 = 8.04, X1 - T - 0.01
    z1 = z0 + 0.8
    zc = (z0 + z1) / 2
    if gone:  # torn out: the hoses and the dark patch on the wall stay
        tube("WasherHose", (x1 - 0.02, 0.5, zc - 0.1), (x1 - 0.3, 0.05, zc - 0.25), 0.02, "lm_dark", 5)
        tube("WasherHose", (x1 - 0.02, 0.6, zc + 0.1), (x1 - 0.2, 0.05, zc + 0.3), 0.02, "lm_dark", 5)
        return
    rbox("WasherBody", x0, x1, 0.015, 0.95, z0 + 0.01, z1 - 0.01, 0.04, "enamel_w")
    box("WasherPanel", x0 - 0.012, x0 + 0.02, 0.78, 0.92, z0 + 0.06, z1 - 0.06, "lm_dark", collide=False)
    tube("WasherKnob", (x0 - 0.012, 0.85, z1 - 0.18), (x0 - 0.04, 0.85, z1 - 0.18), 0.035, "lm_chrome", 8)
    box("WasherSlot", x0 - 0.02, x0 + 0.02, 0.81, 0.89, z0 + 0.12, z0 + 0.2, "lm_chrome", collide=False)
    tube("WasherRing", (x0 + 0.02, 0.44, zc), (x0 - 0.03, 0.44, zc), 0.25, "lm_chrome", 16)
    # a coin laundry's machine: kick plate, soap drawer, number plate, the control riser at the
    # back with its dials, the coin box on the top
    box("WasherKick", x0 - 0.012, x0 + 0.02, 0.03, 0.12, z0 + 0.04, z1 - 0.04, "lm_dark", collide=False)
    box("WasherDrawer", x0 - 0.028, x0 + 0.02, 0.8, 0.9, z0 + 0.26, z0 + 0.46, "lm_chrome", collide=False)
    box("WasherNumber", x0 - 0.01, x0 + 0.02, 0.14, 0.2, zc - 0.06, zc + 0.06, "lm_blue", collide=False)
    box("WasherRiser", x1 - 0.14, x1 - 0.004, 0.95, 1.09, z0 + 0.03, z1 - 0.03, "enamel_w", collide=False)
    box("WasherRiserFace", x1 - 0.152, x1 - 0.13, 0.985, 1.065, z0 + 0.07, z1 - 0.07, "lm_dark", collide=False)
    for dz in (-0.16, 0.16):
        tube("WasherDial", (x1 - 0.152, 1.025, zc + dz), (x1 - 0.18, 1.025, zc + dz), 0.028, "lm_chrome", 8)
    box("WasherCoinBox", x0 + 0.04, x0 + 0.2, 0.95, 1.12, z1 - 0.3, z1 - 0.1, "lm_chrome", collide=False)
    box("WasherCoinSlot", x0 + 0.028, x0 + 0.05, 1.04, 1.09, z1 - 0.215, z1 - 0.185, "lm_dark", collide=False)
    if not open_door:
        box("WasherHandle", x0 - 0.06, x0 - 0.02, 0.4, 0.48, zc + 0.2, zc + 0.26, "lm_chrome", collide=False)
    if open_door:
        tube("WasherDrum", (x0 + 0.02, 0.44, zc), (x0 - 0.034, 0.44, zc), 0.19, "lm_dark", 14)
        tube("WasherDoor", (x0 - 0.3, 0.44, z0 + 0.04), (x0 - 0.3, 0.44, z0 + 0.075), 0.23, "lm_chrome", 16)
        tube("WasherDoorGlass", (x0 - 0.3, 0.44, z0 + 0.03), (x0 - 0.3, 0.44, z0 + 0.085), 0.17, "city_glass", 14)
        obox("Cloth", (x0 - 0.2, 0.3, zc), (0.2, 0.02, 0.12), r.choice(("cloth1", "cloth2", "cloth3")), roll=-55, yaw=r.uniform(-15, 15))
    else:
        tube("WasherGlass", (x0 + 0.02, 0.44, zc), (x0 - 0.042, 0.44, zc), 0.19, "city_glass_dirty", 14)


WASH = [(0.8, False, False), (1.6, True, False), (2.4, False, False), (3.2, False, True), (4.0, False, False), (4.8, True, False), (5.6, False, False)]
with clutter("Washers", col=("box", ("WasherBody",)), separate=True):
    for k, (z0, od, gone) in enumerate(WASH[:3]):
        washer(z0, 7600 + k, od, gone)
washer(*([WASH[3][0], 7603] + list(WASH[3][1:])))
with clutter("Washers", col=("box", ("WasherBody",)), separate=True):
    for k, (z0, od, gone) in enumerate(WASH[4:]):
        washer(z0, 7604 + k, od, gone)
WEi = WF("z", X1 - T, -1)
for k in range(7):  # the machine numbers over the row
    WEi.box("MachineTag", 0.8 + 0.8 * k + 0.3, 0.8 + 0.8 * k + 0.5, 2.5, 2.7, 0.0, 0.015, "lm_blue")
# Dryers, stacked two high on the back partition east of the door.
WPi = WF("x", PZ, -1)
with clutter("Dryers", col=("box", ("DryerBody",)), separate=True):
    rbox("DryerBody", 5.05, 8.55, 0.015, 1.95, PZ - 0.62, PZ - 0.01, 0.04, "enamel_w")   # to the end wall: no dead pocket beside it
    for k in range(5):
        xc = 5.4 + 0.7 * k
        box("DryerSeam", xc + 0.345, xc + 0.355, 0.05, 1.9, PZ - 0.632, PZ - 0.6, "lm_dark", collide=False) if k < 4 else None
        for (yc, dead) in ((0.55, False), (1.45, k == 2)):
            tube("DryerRing", (xc, yc, PZ - 0.6), (xc, yc, PZ - 0.65), 0.24, "lm_chrome", 16)
            tube("DryerGlass", (xc, yc, PZ - 0.6), (xc, yc, PZ - 0.662), 0.18, "lm_dark" if dead else "city_glass_dirty", 14)
        box("DryerPanel", xc - 0.28, xc + 0.28, 0.93, 1.07, PZ - 0.632, PZ - 0.6, "lm_dark", collide=False)
        box("DryerCoin", xc - 0.2, xc - 0.1, 0.96, 1.04, PZ - 0.646, PZ - 0.6, "lm_chrome", collide=False)
        tube("DryerDial", (xc + 0.12, 1.0, PZ - 0.632), (xc + 0.12, 1.0, PZ - 0.662), 0.03, "lm_chrome", 8)
        for yc in (0.55, 1.45):
            box("DryerHandle", xc + 0.2, xc + 0.25, yc - 0.05, yc + 0.05, PZ - 0.685, PZ - 0.6, "lm_chrome", collide=False)
        tube("DryerStub", (xc, 1.95, PZ - 0.3), (xc, 2.06, PZ - 0.3), 0.06, "lm_chrome", 8)
    # the kick plate along the bank and the exhaust: a stub off each machine into one duct that
    # runs along the top, turns up at the end wall and goes out through the partition
    box("DryerKick", 5.07, 8.53, 0.03, 0.12, PZ - 0.632, PZ - 0.6, "lm_dark", collide=False)
    tube("DryerDuct", (5.3, 2.1, PZ - 0.3), (8.2, 2.1, PZ - 0.3), 0.09, "lm_chrome", 10)
    tube("DryerDuct", (8.2, 2.02, PZ - 0.3), (8.2, 2.6, PZ - 0.3), 0.09, "lm_chrome", 10)
    tube("DryerDuct", (8.2, 2.55, PZ - 0.38), (8.2, 2.55, PZ - 0.005), 0.09, "lm_chrome", 10)
    for x in (6.0, 7.2):
        tube("DryerDuctBand", (x - 0.02, 2.1, PZ - 0.3), (x + 0.02, 2.1, PZ - 0.3), 0.1, "lm_dark", 10)
# The folding table in the middle, a basket and folded piles on it.
with clutter("FoldTable", col=("box", ("FoldTop",)), separate=True):
    rbox("FoldTop", 4.3, 6.3, 0.82, 0.88, 2.6, 3.6, 0.02, "enamel_w")
    box("FoldEdge", 4.29, 6.31, 0.83, 0.87, 2.59, 2.6, "lm_blue", collide=False)
    for x in (4.42, 6.18):
        for z in (2.72, 3.48):
            tube("FoldLeg", (x, 0.015, z), (x, 0.82, z), 0.025, "lm_chrome", 6)
    tube("FoldBrace", (4.42, 0.25, 3.1), (6.18, 0.25, 3.1), 0.015, "lm_chrome", 5)
rbox("Basket", 4.5, 5.05, 0.88, 1.14, 2.75, 3.15, 0.04, "lm_blue")
rbox("BasketRim", 4.47, 5.08, 1.11, 1.15, 2.72, 3.18, 0.018, "lm_blue")
for x in (4.5, 5.05):
    box("BasketGrip", x - 0.009, x + 0.009, 1.02, 1.07, 2.87, 3.03, "lm_dark", collide=False)
rbox("BasketCloth", 4.56, 4.99, 1.1, 1.21, 2.81, 3.09, 0.05, "cloth1")
rbox("BasketCloth", 4.62, 4.86, 1.17, 1.26, 2.84, 3.0, 0.04, "cloth3")
r = rnd(7701)
for k in range(4):
    rbox("FoldedPile", 5.4 + 0.02 * k, 5.9 - 0.02 * k, 0.88 + 0.05 * k, 0.93 + 0.05 * k, 2.9, 3.3, 0.015, r.choice(("cloth1", "cloth2", "cloth3", "cloth4")))
# A wire cart (solid) and one tipped over by the blast.
with clutter("Cart", col=("box", ("CartBasket",)), separate=True):
    rbox("CartBasket", 5.9, 6.5, 0.42, 0.82, 0.9, 1.6, 0.03, "lm_chrome")
    rbox("CartInside", 5.94, 6.46, 0.5, 0.825, 0.94, 1.56, 0.02, "cloth2")
    # a wire basket: the top rim, the open slots down every side
    for (pa, pb) in (((5.9, 0.9), (6.5, 0.9)), ((6.5, 0.9), (6.5, 1.6)), ((6.5, 1.6), (5.9, 1.6)), ((5.9, 1.6), (5.9, 0.9))):
        tube("CartRim", (pa[0], 0.83, pa[1]), (pb[0], 0.83, pb[1]), 0.018, "lm_chrome", 6)
    for k in range(5):
        zc_ = 1.0 + 0.125 * k
        box("CartSlot", 5.891, 5.91, 0.48, 0.76, zc_ - 0.03, zc_ + 0.03, "lm_dark", collide=False)
        box("CartSlot", 6.49, 6.509, 0.48, 0.76, zc_ - 0.03, zc_ + 0.03, "lm_dark", collide=False)
    for k in range(4):
        xc_ = 6.0 + 0.133 * k
        box("CartSlot", xc_ - 0.03, xc_ + 0.03, 0.48, 0.76, 0.891, 0.91, "lm_dark", collide=False)
        box("CartSlot", xc_ - 0.03, xc_ + 0.03, 0.48, 0.76, 1.59, 1.609, "lm_dark", collide=False)
    for x in (5.96, 6.44):
        for z in (0.96, 1.54):
            tube("CartLeg", (x, 0.07, z), (x, 0.42, z), 0.015, "lm_chrome", 5)
            ball("CartWheel", (x, 0.045, z), 0.03, "lm_dark", 3, 6)
    tube("CartPole", (6.44, 0.82, 1.54), (6.44, 1.7, 1.54), 0.012, "lm_chrome", 5)
    tube("CartBar", (6.44, 1.7, 1.54), (5.96, 1.7, 1.54), 0.012, "lm_chrome", 5)
obox("CartTipped", (1.4, 0.32, 1.5), (0.3, 0.2, 0.35), "lm_chrome", roll=82, yaw=25)
# the soap dispenser, the change machine and a price board on the back partition west of the door
WPi.box("SoapMachine", 1.0, 1.9, 0.9, 2.0, 0.0, 0.22, "enamel_w")
for k in range(4):
    WPi.box("SoapBox", 1.08 + 0.2 * k, 1.24 + 0.2 * k, 1.4, 1.85, 0.22, 0.232, ("soap", "lm_blue", "cloth3", "cloth1")[k])
    WPi.tube("SoapKnob", (1.16 + 0.2 * k, 1.2, 0.22), (1.16 + 0.2 * k, 1.2, 0.25), 0.03, "lm_chrome", sides=8)
WPi.box("SoapTray", 1.1, 1.8, 0.95, 1.08, 0.22, 0.27, "lm_dark")
WPi.box("SoapHeader", 1.05, 1.85, 1.88, 1.97, 0.22, 0.235, "lm_blue")
WPi.box("SoapCrown", 0.98, 1.92, 2.0, 2.04, 0.0, 0.25, "lm_chrome")
WPi.box("SoapCoin", 1.4, 1.5, 1.27, 1.35, 0.22, 0.24, "lm_chrome")
WPi.box("ChangeMachine", 2.2, 2.9, 1.0, 1.9, 0.0, 0.18, "lm_blue")
WPi.box("ChangeSlot", 2.4, 2.7, 1.45, 1.55, 0.18, 0.19, "lm_dark")
WPi.box("ChangeSlotLip", 2.38, 2.72, 1.42, 1.45, 0.18, 0.21, "lm_chrome")
WPi.box("ChangePlacard", 2.28, 2.82, 1.62, 1.84, 0.18, 0.192, "enamel_w")
for row in range(3):
    WPi.box("ChangeInk", 2.33, 2.33 + (0.42, 0.3, 0.36)[row], 1.78 - 0.06 * row - 0.025, 1.78 - 0.06 * row, 0.192, 0.2, "lm_dark")
WPi.box("ChangeCup", 2.38, 2.72, 1.08, 1.24, 0.18, 0.25, "lm_chrome")
WPi.box("ChangeCupHole", 2.42, 2.68, 1.12, 1.21, 0.25, 0.259, "lm_dark")
WPi.tube("ChangeLock", (2.82, 1.33, 0.18), (2.82, 1.33, 0.2), 0.025, "lm_chrome", sides=8)
WPi.box("ChangeCrown", 2.18, 2.92, 1.9, 1.94, 0.0, 0.2, "lm_chrome")
WPi.box("PriceBoard", 5.2, 7.6, 2.3, 3.1, 0.0, 0.03, "lm_dark")
for row in range(3):
    WPi.box("PriceLine", 5.35, 5.35 + r.uniform(1.0, 1.9), 2.9 - 0.2 * row - 0.06, 2.9 - 0.2 * row, 0.03, 0.036, "enamel_w")
clock(WPi, 4.0, 2.85, r=0.2)
WF_F.inner(T).box("ExitSign", 4.2, 4.8, 2.62, 2.84, 0.0, 0.08, "exit")
for p in range(14):  # clothes and paper on the floor
    px, pz, yaw = r.uniform(0.7, 7.6), r.uniform(0.7, 6.4), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz) and not (1.0 < px < 3.4 and 2.6 < pz < 5.2) and not (4.1 < px < 6.6 and 0.7 < pz < 3.8):
        if p % 3 == 0:
            obox("Cloth", (px, 0.03, pz), (0.22, 0.012, 0.16), r.choice(("cloth1", "cloth2", "cloth3", "cloth4")), yaw=yaw)
        else:
            obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)
# the back room: a water heater and a mop bucket by the stair
tube("WaterHeater", (0.75, 0.015, 8.0), (0.75, 1.6, 8.0), 0.3, "enamel_w", 14)
tube("WaterHeaterPipe", (0.75, 1.6, 8.0), (0.75, 3.7, 8.0), 0.03, "pipe", 6)
tube("MopBucket", (7.2, 0.015, 8.0), (7.2, 0.35, 8.0), 0.16, "cloth3", 10)
tube("Mop", (7.25, 0.1, 8.02), (7.6, 1.5, 7.6), 0.014, "city_wood", 5)

# ---------------------------------------------------------------- the apartments
def curtains(W, a0, a1, y0, y1, mk, torn=False):
    W.box("CurtainRod", a0 - 0.3, a1 + 0.3, y1 + 0.3, y1 + 0.33, 0.1, 0.13, "brassy")
    W.box("Curtain", a0 - 0.3, a0 - 0.05, y0 - 0.3 + (0.5 if torn else 0.0), y1 + 0.3, 0.11, 0.14, mk)
    if not torn:
        W.box("Curtain", a1 + 0.05, a1 + 0.3, y0 - 0.3, y1 + 0.3, 0.11, 0.14, mk)


WFi = WF("x", T, 1)
for (c, mk, torn) in ((1.5, "curtain_a", False), (3.2, "curtain_a", True), (5.7, "curtain_b", True)):
    curtains(WFi, c - WIN_W, c + WIN_W, 5.0, 6.4, mk, torn)
WWi = WF("z", T, 1)
curtains(WWi, 5.4 - WIN_W, 5.4 + WIN_W, 5.0, 6.4, "curtain_a")
# rugs (apartment A's hangs into the hole), pictures, wall cabinets over A's kitchen counter
box("Rug", 0.6, 1.38, 4.0, 4.012, 5.0, 6.9, "city_carpet_rust", collide=False)
box("Rug", 5.2, 7.6, 4.0, 4.012, 2.6, 4.4, "city_carpet_rust", collide=False)
WAi = WF("z", AX, -1)   # the wall between the apartments, A's side
WAi.box("WallCabinet", 0.8, 3.2, 5.5, 6.2, 0.0, 0.32, "city_oak")
for a in (1.4, 2.0, 2.6):
    WAi.box("WallCabinetSeam", a - 0.006, a + 0.006, 5.52, 6.18, 0.32, 0.326, "city_wood_dark")
WAi.box("PictureFrame", 4.6, 5.4, 5.5, 6.1, 0.0, 0.03, "city_oak")
WAi.box("Picture", 4.65, 5.35, 5.55, 6.05, 0.03, 0.036, "poster2")
WBa = WF("z", AX + T, 1)  # B's side
WBa.box("PictureFrame", 3.2, 4.0, 5.5, 6.1, 0.0, 0.03, "city_oak")
WBa.box("Picture", 3.25, 3.95, 5.55, 6.05, 0.03, 0.036, "poster1")
WHi = WF("x", PZ + T, 1)  # the hall: a mailbox row and a notice board
WHi.box("Mailboxes", 3.4, 4.6, 5.2, 5.7, 0.0, 0.1, "lm_chrome")
for k in range(4):
    WHi.box("MailSlot", 3.48 + 0.28 * k, 3.68 + 0.28 * k, 5.5, 5.53, 0.1, 0.106, "lm_dark")
r = rnd(7801)
for p in range(16):
    px, pz, yaw = r.uniform(0.6, 8.4), r.uniform(0.6, 8.8), r.uniform(0, 180)
    in_hole = 1.1 < px < 3.3 and 2.7 < pz < 4.9
    in_corner = px > 6.4 and pz < 2.6
    on_rug = (0.5 < px < 1.5 and 4.9 < pz < 7.0) or (5.1 < px < 7.7 and 2.5 < pz < 4.5)
    in_wall = abs(pz - PZ - 0.15) < 0.4 or abs(px - AX - 0.15) < 0.4
    if clear_of(SPOTS, px, 4.0, pz) and not (in_hole or in_corner or on_rug or in_wall):
        obox("Paper", (px, 4.008, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)


# ---------------------------------------------------------------- lights
def dome_lamp(x, y, z, state="on", rng=5.5, **kw):
    """A ceiling dome lamp, its bulb in the glass; state "dead" leaves it dark."""
    tube("DomeBase", (x, y, z), (x, y - 0.035, z), 0.17, "fixture", 12)
    ball("DomeGlass", (x, y - 0.07, z), 0.13, "bulb_dead" if state == "dead" else "lit", 4, 12)
    if state != "dead":
        fixture_light("bulb", (x, y - 0.1, z), state, rng=rng, **kw)


tube_light((4.5, 3.695, 1.8), 1.2, "x", 7901)
tube_light((6.4, 3.695, 5.0), 1.2, "x", 7903)
tube_light((2.6, 3.695, 6.0), 1.2, "x", 7904, dead=True)
light_over("tube", [(4.5, 3.7, 1.8)], "on", rng=7.0, shop=True, shadow=True)
light_over("tube", [(6.4, 3.7, 5.0)], "flicker", rng=6.0)
dome_lamp(5.6, 3.7, 8.25, "on", rng=5.0)        # the corridor
dome_lamp(1.4, 3.7, 9.2, "dead")                # the back room
dome_lamp(2.6, 7.7, 1.8, "on")                  # apartment A
dome_lamp(6.2, 7.7, 4.6, "flicker")             # apartment B
dome_lamp(4.5, 7.7, 8.25, "on", rng=5.0)        # the hall
dome_lamp(1.4, 7.7, 9.9, "blink", rng=4.5)      # the landing

# ---------------------------------------------------------------- pipes, vines, weeds, grime, the roof
downpipe(WF_B, 4.4, TOP - 0.55)
downpipe(WF_W, 7.0, TOP - 0.55)
downpipe(WF_E, 0.5 + 6.6, TOP - 0.55)
vine(WF_B, 8.4, 0.1, 5.5, 7951, spread=0.35)
vine(WF_W, 10.2, 0.1, 4.5, 7952, spread=0.4)
for (W, a0, a1, s) in ((WF_B, 3.4, X1, 7961), (WF_W, 5.6, Z1, 7962), (WF_E, 0.0, 7.2, 7963), (WF_F, 0.0, 3.5, 7964), (WF_F, 5.5, X1, 7965)):
    weeds_along(W, a0, a1, s)
r = rnd(7971)
for (W, a0, a1) in ((WF_F, 0.0, 5.6), (WF_B, 0.0, X1), (WF_W, 3.2, Z1), (WF_E, 3.4, Z1)):   # none on the torn corner
    a = a0 + 0.4
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.9)
        streak(W, a, a + w, TOP - 0.55 - r.uniform(1.0, 2.4), TOP - 0.86, 0.06)
        a += w + r.uniform(0.8, 2.4)
for (x, z) in ((2.0, 2.0), (4.4, 6.0), (7.4, 9.4), (1.6, 9.0)):
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.08, "steel", 8)
    obox("VentCap", (x, 8.34, z), (0.16, 0.04, 0.16), "steel", yaw=22)
for (x, z) in ((0.8, 0.8), (8.2, 10.2), (0.8, 10.2)):
    box("Drain", x - 0.15, x + 0.15, 8.0, 8.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
# a clothes line between two short posts, a few rags still pegged on it (low)
for x in (2.6, 6.2):
    tube("LinePost", (x, 8.0, 7.6), (x, 8.45, 7.6), 0.025, "steel", 6)
tube("ClothesLine", (2.6, 8.43, 7.6), (6.2, 8.43, 7.6), 0.006, "lm_dark", 4)
for (x, mk) in ((3.3, "cloth1"), (4.2, "cloth3"), (5.3, "cloth2")):
    box("Rag", x - 0.18, x + 0.18, 8.12, 8.42, 7.595, 7.605, mk, collide=False)
box("Puddle", 3.2, 5.2, 8.008, 8.01, 2.6, 4.0, "city_grime", collide=False)
