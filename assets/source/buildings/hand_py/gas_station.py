# AL'S GAS & REPAIR, the hand-shaped parts (run from blockout_py/gas_station_detail.py after
# bldkit.py): a 1940s filling station in white and orange porcelain enamel, its sheets chipped to
# rust and some fallen off the brick; an enamel-shingled A-frame canopy; glazed sectional bay doors;
# two fat old pumps; a price pylon. Same collision as before. World coordinates, meters.
STYLE["SHADE_MIN"] = 0.54   # the wrecked car's darkest shade: lower, 8-bit rounding moves it off the palette
PYX, PYZ = (8.55, 9.75), 0.35
COLORS.update(roles({
    "g_wh": "wall_cream", "g_wh2": "plaster_white", "g_wh3": "concrete", "g_or": "orange", "g_or2": "copper", "g_rd": "red", "g_rdk": "red_dk",
    "g_st": "steel", "g_sd": "steel_dk", "g_ch": "steel_lt", "g_gm": "gunmetal", "g_bk": "black", "g_rb": "rubber",
    "g_gl": "glass_paint", "g_gl2": "denim", "g_in": "soil", "g_ye": "amber", "g_pa": "paper", "g_wd": "wood_dk", "g_wl": "wood",
    "g_tarp": "navy", "g_tarp2": "denim", "g_cd": "concrete_dk", "g_br": "brass",
    "g_gn": "trim_green", "g_gn2": "green_deep", "g_gn3": "patina", "g_bl": "wall_cream", "g_bl2": "stone", "g_pn": "wood", "g_pn2": "wood_dk", "g_pn3": "trim_brown",
    "g_w1": "wall_mustard", "g_w2": "wall_cream", "g_ct": "plaster_white", "g_ct2": "stone"}))
_c, _s, _pi = math.cos, math.sin, math.pi
G_RUST = {"stain": "hstain", "rust": "hrust"}


def gs_coping(W, a0, a1, top, t, n, seed, up):
    """Sheet steel rolled over a pent wall top, in n jointed lengths; the walls along x overhang."""
    e = 0.06 if W.axis == "x" else -0.012
    L0, L1 = a0 - e, a1 + e
    back = top - t * PENT_TAN
    for i in range(n):
        u, v = L0 + (L1 - L0) * i / n, L0 + (L1 - L0) * (i + 1) / n - 0.004
        ring = [(top - 0.16, 0.034), (top - 0.17, 0.05), (top - 0.15, 0.062)]
        ring += [(top - 0.055 + up + 0.055 * _s(q), 0.005 + 0.057 * _c(q)) for q in [_pi / 2 * k / 6 for k in range(7)]]
        ring += [(back + up + 0.002, -t - 0.012), (back - 0.07, -t - 0.012), (top - 0.07, 0.0)]
        o = H.loft_rings("Coping", [[W.P(a, y, d) for (y, d) in ring] for a in (u, v)], "g_ch")
        H.rust_on(o, "g_ch", seed + i, 0.56, k=2.6, L=0.2, **G_RUST)


def gs_wall(W, a0, a1, holes):
    """The enamel: orange to 1 m, white above, three speed lines under a rolled steel coping."""
    seed = {("x", -1): 11, ("x", 1): 12, ("z", -1): 13, ("z", 1): 14}[(W.axis, W.out)]
    cor = 0.0145 if W.axis == "x" else 0.0     # the walls along x own the corners
    gap = [(1.85, 4.15, 3.4, 3.73)] if (W.axis, W.out) == ("x", 1) else []      # the trim went with the blown wall under it
    enamel(W, a0 - cor, a1 + cor, 0.008, 1.0, holes, 1.0, 1.0, 900 + seed, lambda a, y, r: "g_or" if r.random() < 0.85 else "g_or2", gone=0.05, hurt=0.6)
    enamel(W, a0 - cor, a1 + cor, 1.0, 3.42, holes, 1.0, 0.807, 930 + seed, lambda a, y, r: r.choice(("g_wh", "g_wh", "g_wh", "g_wh", "g_wh3", "g_wh2")), gone=0.06, hurt=0.26)
    enamel(W, a0 - cor, a1 + cor, 3.72, 4.46, [], 1.0, 0.74, 960 + seed, lambda a, y, r: r.choice(("g_wh", "g_wh", "g_wh", "g_wh", "g_wh3")), gone=0.0, hurt=0.3)
    enamel(W, a0 - cor, a1 + cor, 3.42, 3.72, gap, 2.0, 0.3, 950 + seed, lambda a, y, r: "g_wh", gone=0.0, hurt=0.0, t=0.013)
    if W.axis == "x":      # the corners are rolled: a round steel bead closes the sheets
        for a in (a0, a1):
            for (y0, y1, mk) in ((0.008, 1.0, "g_or"), (1.0, 3.42, "g_wh"), (3.72, 4.46, "g_wh")):
                o = H.revolve("CornerBead", [(y0, 0.0), (y0, 0.036), (y1 - 0.013, 0.036), (y1 - 0.013, 0.0)], W.P(a, 0.0, 0.0), "y", mk, 20)
                H.rust_on(o, mk, seed + int(y0 * 3), 0.5, k=3.0, L=0.12, **G_RUST)
    r = rnd(seed)
    for k, y in enumerate((3.484, 3.56, 3.645)):      # half-round ribs in three lengths each
        cuts = sorted(round(r.uniform(a0 + 1, a1 - 1), 1) + 0.047 for _ in range(2))
        e = 0.03 if W.axis == "x" else 0.0068
        runs = ((a0 - e, 1.83 - 0.1 * k), (4.17 + 0.12 * k, cuts[1]), (cuts[1] + 0.006, a1 + e)) if gap else ((a0 - e, cuts[0]), (cuts[0] + 0.006, cuts[1]), (cuts[1] + 0.006, a1 + e))
        for (u, v) in runs:
            if v - u > 0.05:
                H.sweep_tube("SpeedLine", [W.P(u, y, 0.008), W.P(v, y, 0.008)], 0.034, "g_or" if k != 1 else "g_rd", 14)
    gs_coping(W, a0, a1, TOP, T, 4, seed, 0.0155 if W.axis == "x" else 0.008)


def _door_section(F, x0, x1, y0, y1, n, glass, seed, mk="g_wh", gone=()):
    """One section of a sectional door: stiles and rails round n lights (panels or glass)."""
    r = rnd(seed)
    B = Batch("BaySection")
    st, ra, G = 0.07, 0.065, 0.004
    w = (x1 - x0 - st) / n
    B.plate(F, [(x0, y0 + G), (x1, y0 + G), (x1, y0 + ra), (x0, y0 + ra)], 0.0, 0.05, mk, 0.005)
    B.plate(F, [(x0, y1 - ra), (x1, y1 - ra), (x1, y1 - G), (x0, y1 - G)], 0.0, 0.05, mk, 0.005)
    for i in range(n + 1):
        u = x0 + w * i
        B.plate(F, [(u, y0 + ra - 0.004), (u + st, y0 + ra - 0.004), (u + st, y1 - ra + 0.004), (u, y1 - ra + 0.004)], 0.0, 0.0435, mk, 0.005)
    for i in range(n):
        u, v = x0 + w * i + st - 0.004, x0 + w * (i + 1) + 0.004
        b, t = y0 + ra - 0.004, y1 - ra + 0.004
        q = [(u, b), (v, b), (v, t), (u, t)]
        if not glass:
            B.plate(F, q, 0.0, 0.022, mk, 0.004)
            B.plate(F, [(u + 0.05, b + 0.05), (v - 0.05, b + 0.05), (v - 0.05, t - 0.05), (u + 0.05, t - 0.05)], 0.0, 0.036, mk, 0.012)
        elif i in gone:      # smashed: the dark behind, teeth left in the putty
            B.plate(F, q, 0.0, 0.004, "g_bk", 0.0)
            for _ in range(5):
                e, f = r.choice("btlr"), r.random()
                a, L, c = r.uniform(0.04, 0.1), r.uniform(0.05, 0.16), r.uniform(-0.04, 0.04)
                if e in "bt":
                    yy, sg = (b, 1) if e == "b" else (t, -1)
                    x = u + 0.1 + (v - u - 0.2) * f
                    tri = [(x - a, yy), (x + a, yy), (x + c, yy + sg * L)]
                else:
                    xx, sg = (u, 1) if e == "l" else (v, -1)
                    y = b + 0.1 + (t - b - 0.2) * f
                    tri = [(xx, y - a), (xx, y + a), (xx + sg * L, y + c)]
                B.plate(F, tri, 0.01, 0.018, "g_gl2", 0.0)
        else:
            B.plate(F, q, 0.0, 0.014, "g_gl", 0.0)
            h = t - b - 0.024
            for (o0, ww) in ((0.06, 0.1), (0.2, 0.035)):     # sky in the pane
                a, k = u + o0, 0.8 * h
                k = min(k, v - u - o0 - ww - 0.01)
                B.plate(F, [(a, b + 0.012), (a + ww, b + 0.012), (a + ww + k, t - 0.012), (a + k, t - 0.012)], 0.0145, 0.0205, "g_gl2", 0.0)
    return B.done()


def gs_bays():
    # bay B: shut; a bumper has stove in its two lowest sections, one above hangs skew in its tracks
    x0, x1, _y, top = BAY_B
    F = lambda u, v, w: WF_F.P(u, v, 0.024 + w)
    h = top / 5
    for k in range(5):
        tl = math.radians((0, 0, 0.7, 0, 0)[k])
        cx, cy = (x0 + x1) / 2, h * (k + 0.5)
        G = lambda u, v, w, t=tl, cy=cy: F(cx + (u - cx) * _c(t) - (v - cy) * _s(t), cy + (u - cx) * _s(t) + (v - cy) * _c(t), w + (0.012 if t else 0.0))
        o = _door_section(G, x0, x1, h * k, h * (k + 1), 4, k in (2, 3), 6410 + k, gone={2: (1,), 3: (0, 3)}.get(k, ()))
        if k in (0, 1, 4):
            H.rust_on(o, "g_wh", 6420 + k, 0.6 if k else 0.48, low=0.0 if k == 0 else None, k=3.4, L=0.06, **G_RUST)
        if k < 2:
            for v in o.data.vertices:
                p = b2g(v.co)
                d = math.hypot((p.x - 5.25) / 0.7, (p.y - 0.62) / 0.5)
                if d < 1:
                    out = GZ0 - p.z        # squashed flat towards the wall, never through it
                    v.co = g2b((p.x, p.y, GZ0 - (0.026 + (out - 0.026) * (1 - 0.75 * (1 - d * d)))))
            H.resharp(o, 60.0)      # its soft edges follow the dent; only the real corners stay hard
    H.text_mesh("BayNo", "2", 0.3, lambda u, v, w: F(x1 - 0.42 - u, 2.88 + v, 0.0355 + w), 0.0095, "g_or", bold=0.02)
    H.rb("BayHandle", 4.28, 4.5, 0.955, 0.985, GZ0 - 0.13, GZ0 - 0.105, 0.01, "g_gm")
    for x in (4.3, 4.48):
        H.tb("BayHandle", (x, 0.97, GZ0 - 0.065), (x, 0.97, GZ0 - 0.115), 0.009, "g_gm", 8)
    H.rb("BaySeal", x0, x1, 0.012, 0.04, GZ0 - 0.09, GZ0 - 0.01, 0.012, "g_rb")
    # its inside: plain steel sections between stiles, hinges, rollers in a pair of tracks
    Fi = lambda u, v, w: (u, v, GZ0 + T + w)
    for k in range(5):
        B = Batch("BayInside")
        y0, y1 = h * k + (0.018 if k == 0 else 0.004), h * (k + 1) - 0.004
        B.plate(Fi, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.0, 0.016, "g_ch", 0.004)
        for u in (x0 + 0.02, x0 + 0.77, x0 + 1.52, x1 - 0.1):
            B.plate(Fi, [(u, y0 + 0.008), (u + 0.08, y0 + 0.008), (u + 0.08, y1 - 0.008), (u, y1 - 0.008)], 0.0, 0.05, "g_st", 0.008)
            if k:
                B.plate(Fi, [(u + 0.012, y0 - 0.06), (u + 0.068, y0 - 0.06), (u + 0.068, y0 + 0.06), (u + 0.012, y0 + 0.06)], 0.04, 0.058, "g_gm", 0.003)
        o = B.done()
        H.rust_on(o, "g_ch", 6440 + k, 0.6, low=0.02 if k == 0 else None, k=2.8, L=0.09, **G_RUST)
    zi = GZ0 + T
    for x in (x0 - 0.05, x1 + 0.05):
        H.sweep_tube("BayTrack", H.smooth_path([(x, 0.03, zi + 0.04), (x, 1.5, zi + 0.04), (x, 2.78, zi + 0.06), (x, 3.14, zi + 0.4), (x, 3.26, zi + 1.0), (x, 3.26, zi + 1.6)], 5), 0.022, "g_st", 8)
        H.tb("BayHang", (x, 3.26, zi + 1.55), (x, ROOF - 0.29, zi + 1.55), 0.012, "g_st", 6)
    # bay A: the same door run up its tracks and jammed; its last two sections droop in the opening
    a0, a1 = BAY_A[0], BAY_A[1]
    for k, (y, z, tilt) in enumerate(((2.72, GZ0 + 0.42, -34), (3.12, GZ0 + 0.93, -66))):
        R = _rot(0, tilt, 0)
        G = lambda u, v, w, R=R, y=y, z=z: tuple(Vector((u, y, z)) + R @ Vector((0, v, -w)))
        _door_section(G, a0 + 0.06, a1 - 0.06, -0.3, 0.3, 4, k == 1, 6430 + k, gone=(1, 2))
        B = Batch("BayBack")
        B.plate(lambda u, v, w, G=G: G(u, v, -w), [(a0 + 0.06, -0.296), (a1 - 0.06, -0.296), (a1 - 0.06, 0.296), (a0 + 0.06, 0.296)], 0.0, 0.006, "g_wl", 0.0)
        B.done()
    zi = GZ0 + T
    for x in (a0 + 0.03, a1 - 0.03):
        H.sweep_tube("BayTrack", H.smooth_path([(x, 1.2, zi + 0.04), (x, 2.2, zi + 0.04), (x, 2.78, zi + 0.14), (x, 3.14, zi + 0.5), (x, 3.26, zi + 1.1), (x, 3.26, zi + 2.0)], 5), 0.022, "g_st", 8)
        H.tb("BayHang", (x, 3.26, zi + 1.95), (x, ROOF - 0.29, zi + 1.95), 0.012, "g_st", 6)
        H.tb("BayHang", (x, 1.25, zi + 0.04), (x, 1.25, zi - 0.01), 0.018, "g_st", 8)
    H.tb("BayShaft", (a0 - 0.1, 3.42, zi + 0.12), (a1 + 0.1, 3.42, zi + 0.12), 0.014, "g_gm", 10)
    for (u, v) in ((a0 + 0.2, a0 + 0.95), (a1 - 0.95, a1 - 0.2)):
        n = 22
        H.revolve("BaySpring", [(q * (v - u) / (2 * n), 0.036 if q % 2 else 0.046) for q in range(2 * n + 1)], (u, 3.42, zi + 0.12), "x", "g_st", 12)
    for x in (a0 - 0.08, a1 + 0.08):
        H.rb("BayBracket", x - 0.015, x + 0.015, 3.34, 3.5, zi - 0.005, zi + 0.16, 0.006, "g_gm")
    # a gooseneck lamp over the office door, its bulb at (7.8, 2.72, GZ0 - 0.34)
    lx, ly, lz = 7.8, 2.74, GZ0 - 0.34
    H.sweep_tube("DoorNeck", H.smooth_path([(lx, ly + 0.28, GZ0 - 0.02), (lx, ly + 0.36, GZ0 - 0.12), (lx, ly + 0.3, GZ0 - 0.3), (lx, ly + 0.1, lz)], 6), 0.013, "g_gm", 10)
    H.revolve("DoorNeckPlate", [(0.0, 0.0), (0.0, 0.045), (-0.014, 0.045), (-0.02, 0.0)], (lx, ly + 0.28, GZ0 - 0.02), "z", "g_gm", 18)
    H.revolve("DoorShade", [(0.11, 0.0), (0.11, 0.014), (0.1, 0.034), (0.06, 0.04), (0.04, 0.07), (-0.02, 0.145), (-0.026, 0.145), (0.032, 0.066), (0.054, 0.03), (0.054, 0.0)], (lx, ly, lz), "y", "g_or", 28)
    H.revolve("DoorBulb", [(-0.045, 0.0), (-0.04, 0.02), (-0.015, 0.034), (0.015, 0.03), (0.04, 0.016), (0.056, 0.014), (0.056, 0.0)], (lx, ly, lz), "y", "sec_light", 16)


def gs_canopy():
    x0, x1, z0, z1 = CAN
    ye, yr, zc = CAN_Y[1], CAN_RIDGE, CAN_ZC
    L = math.hypot(zc - z0, yr - ye)
    r = rnd(7001)
    rows, w = 9, 0.5
    spots, hurtkeys = [], set()
    good, bad = Batch("Shingle"), Batch("ShingleHurt")
    for s in (-1, 1):
        e = Vector((0, ye, zc + s * (zc - z0)))
        up = Vector((0, yr - ye, -s * (zc - z0))) / L
        nn = Vector((0, zc - z0, s * (yr - ye))) / L
        hole = (6.6, 2.5) if s < 0 else (3.0, 2.1)     # where a patch has blown off: the boards
        for j in range(rows):
            v0, v1 = L * j / rows - 0.035, L * (j + 1) / rows - 0.02
            off = 0.0 if j % 2 else w / 2
            for i in range(int((x1 - x0) / w) + 1):
                u0, u1 = x0 + i * w - off if i else x0 - 0.024, min(x1 + 0.024, x0 + (i + 1) * w - off)
                u1 = x1 + 0.024 if u1 > x1 - 0.1 else u1
                if u1 - u0 < 0.1:
                    continue
                um, vm = (u0 + u1) / 2, (v0 + v1) / 2
                q = math.hypot((um - hole[0]) / 0.75, (vm - hole[1]) / 0.5)
                if q < 1 or r.random() < 0.015:
                    continue
                loose = (r.random() < 0.06 or q < 1.5) and x0 + 0.1 < u0 and u1 < x1 - 0.1
                slip, tw = (r.uniform(-0.06, 0.02), math.radians(r.uniform(-9, 9))) if loose else (0.0, 0.0)

                def place(u, v, ww, um=um, vm=vm, slip=slip, tw=tw):
                    du, dv = u - um, v - vm
                    u2, v2 = um + du * _c(tw) - dv * _s(tw), vm + slip + du * _s(tw) + dv * _c(tw)
                    lift = 0.026 * (1 - (dv + (v1 - v0) / 2) / (v1 - v0)) + 0.007 + (0.034 if tw else 0.0)   # each laps over the one below
                    return tuple(Vector((u2, 0, 0)) + e + up * v2 + nn * (lift + ww))
                hurt = r.random() < 0.2
                mk = "g_or" if r.random() < 0.72 else ("g_or2" if r.random() < 0.8 else "g_rd")
                (bad if hurt else good).plate(place, [(u0 + 0.003, v0), (u1 - 0.003, v0), (u1 - 0.003, v1), (u0 + 0.003, v1)], -0.012, 0.008, mk, 0.005)
                if hurt:
                    hurtkeys.add(mk)
                    for _ in range(r.randint(1, 2)):
                        spots.append((place(r.uniform(u0, u1), v0 + r.uniform(0, 0.1), 0.008), r.uniform(0.03, 0.085)))
    good.done()
    chips(bad.done(), spots, list(hurtkeys), L=0.036)
    n = 6       # the ridge roll, each length lapped into the next
    for i in range(n):
        a, b = x0 - 0.09 + (x1 - x0 + 0.18) * i / n, x0 - 0.09 + (x1 - x0 + 0.18) * (i + 1) / n + 0.015
        rg = [[(x, yr - 0.012 + (0.07 + 0.009 * q) * _s(t), zc + (0.07 + 0.009 * q) * _c(t)) for t in [-0.9 + (_pi + 1.8) * k / 18 for k in range(19)]] for q, x in enumerate((a, b))]
        o = H.loft_rings("RidgeRoll", rg, "g_wh")
        H.rust_on(o, "g_wh", 7100 + i, 0.56, k=2.6, L=0.1, **G_RUST)
    for s, z in ((-1, z0), (1, z1)):        # gutters, really hollow, hung on straps; the fascia
        zz = z + s * 0.085
        prof = [(0.062 * _c(t), 0.062 * _s(t)) for t in [_pi + _pi * k / 12 for k in range(13)]]
        ring = prof + [(a * 0.86, b * 0.86) for (a, b) in prof[::-1]]
        o = H.loft_rings("Gutter", [[(x, ye - 0.02 + b, zz + a) for (a, b) in ring] for x in (x0 - 0.075, x1 + 0.075)], "g_wh")
        H.rust_on(o, "g_wh", 7120 + s, 0.52, k=2.6, L=0.12, **G_RUST)
        for i in range(7):
            x = x0 + 0.3 + i * (x1 - x0 - 0.6) / 6
            arc = [_pi + _pi * k / 8 for k in range(9)]
            arc = arc if s > 0 else arc[::-1]
            H.sweep_tube("GutterStrap", [(x, ye + 0.02, z + s * 0.005)] + [(x, ye - 0.02 + 0.069 * _s(t), zz + 0.069 * _c(t)) for t in arc], 0.006, "g_gm", 6)
        B = Batch("Fascia")
        for i in range(5):
            u, v = x0 + (x1 - x0) * i / 5 + 0.002, x0 + (x1 - x0) * (i + 1) / 5 - 0.002
            B.plate(lambda a, b, c, s=s, z=z: (a, b, z + s * c), [(u, CAN_Y[0] - 0.05), (v, CAN_Y[0] - 0.05), (v, ye), (u, ye)], 0.0, 0.02, "g_or", 0.005)
        B.done()
    tan = (yr - ye) / (zc - z0)
    for (x, s) in ((x0, -1), (x1, 1)):      # gables: lapped boards, rake boards, a round louvered vent
        B = Batch("GableBoard")
        k, y = 0, ye
        while y < yr - 0.2:
            y2 = y + 0.15
            d0, d1 = (zc - z0) - (y - ye) / tan - 0.03, (zc - z0) - (y2 - ye) / tan - 0.03
            c = r.uniform(-d1 * 0.6, d1 * 0.6)
            for side, (a, b, b2, a2) in enumerate(((-d0, c - 0.003, c - 0.003, -d1), (c + 0.003, d0, d1, c + 0.003))):
                if (k, s, side) != (3, 1, 1):      # one board gone on the east gable
                    B.plate(lambda u, v, ww, y=y: (x + s * (ww + 0.016 * (1 - (v - y) / 0.15)), v, zc + u), [(a, y + 0.002), (b, y + 0.002), (b2, y2 + 0.01), (a2, y2 + 0.01)], -0.004, 0.012, "g_wh" if r.random() < 0.8 else "g_wh2", 0.003)
            y, k = y2, k + 1
        B.done()
        for q in (-1, 1):
            P0, P1 = Vector((x, ye - 0.06, zc + q * (zc - z0 + 0.05))), Vector((x, yr + 0.03, zc))
            d = (P1 - P0).normalized()
            m = Vector((0, d.z, -d.y))
            m = m if m.y < 0 else -m
            rg = [[tuple(p + m * v + Vector((s * u, 0, 0))) for (u, v) in H.rrect(-0.02, 0.06 + 0.006 * (q > 0), 0.0, 0.17, 0.014, 2)] for p in (P0, P1)]
            o = H.loft_rings("Rake", rg, "g_or")
            H.rust_on(o, "g_or", 7150 + q, 0.58, k=3.0, L=0.1, **G_RUST)
        c = (x, 4.78, zc)
        o = H.revolve("GableVent", [(a * s, b) for (a, b) in ((-0.02, 0.321), (0.05, 0.321), (0.058, 0.305), (0.05, 0.275), (0.02, 0.264), (-0.02, 0.264))], c, "x", "g_or", 36)
        H.noback(o, (-s, 0, 0))
        o = H.revolve("GableDark", [(a * s, b) for (a, b) in ((-0.012, 0.269), (0.037, 0.269), (0.037, 0.0))], c, "x", "g_bk", 36)
        H.noback(o, (-s, 0, 0))
        for j in range(5):
            yy = -0.2 + j * 0.1
            H.bx("GableSlat", (x + s * 0.05, 4.78 + yy, zc), (0.022, 0.005, math.sqrt(0.278 ** 2 - yy * yy)), "g_wh", roll=s * 32)
    B = Batch("Soffit")         # beadboard, some of it sprung
    n = 30
    for i in range(n):
        u, v = x0 + 0.02 + (x1 - x0 - 0.04) * i / n, x0 + 0.02 + (x1 - x0 - 0.04) * (i + 1) / n - 0.005
        for (a, b) in (((z0 + 0.04, z0 + 0.5), (z0 + 1.7, z1 - 0.04)) if i in (25, 26, 27) else ((z0 + 0.04, z1 - 0.04),)):
            B.plate(lambda p, q, ww: (p, CAN_Y[0] - ww, q), [(u, a), (v, a), (v, b), (u, b)], 0.0, 0.018 if i % 2 else 0.011, "g_wh" if r.random() < 0.75 else "g_wh2", 0.004)
    for (u, dy) in ((8.03, 0.3), (8.33, 0.55)):     # two hang by their far nails
        R = lambda p, q, ww, dy=dy: (p, CAN_Y[0] - 0.019 - ww - dy * (2.32 - q) / 1.2, q)
        B.plate(R, [(u, 1.12), (u + 0.28, 1.12), (u + 0.28, 2.32), (u, 2.32)], 0.0, 0.014, "g_wh", 0.004)
        B.plate(lambda p, q, ww, R=R: R(p, q, -ww), [(u, 1.12), (u + 0.28, 1.12), (u + 0.28, 2.32), (u, 2.32)], 0.0, 0.006, "g_wl", 0.0)
    B.done()
    for (x, z, live) in ((3.3, 1.7, True), (6.7, 1.7, False), (3.3, 3.9, False), (6.7, 3.9, True)):     # tube boxes
        y = CAN_Y[0]
        out, inn = H.rrect(-0.7, 0.7, -0.15, 0.15, 0.05, 4), H.rrect(-0.67, 0.67, -0.12, 0.12, 0.035, 4)
        H.loft_rings("TubeTray", [[(x + u, yy, z + v) for (u, v) in P_] for (P_, yy) in ((out, y - 0.005), (out, y - 0.085), (inn, y - 0.085), (inn, y - 0.03))], "g_wh2")
        for (q, dz) in enumerate((-0.055, 0.055)):
            if not live and q == 1:
                continue
            for e in (-0.62, 0.62):
                H.rb("TubeSocket", x + e - 0.02, x + e + 0.02, y - 0.088, y - 0.024, z + dz - 0.022, z + dz + 0.022, 0.006, "g_sd")
            H.tb("TubeLamp", (x - 0.605, y - 0.062, z + dz), (x + 0.605, y - 0.062, z + dz), 0.017, "tube" if live else "bulb_dead", 14)
    for x in COLS:      # columns: enamel sleeves with round corners, a steel foot, a flared head
        for (a, b, mk, sd) in ((0.39, 1.0, "g_or", 1), (1.0, 3.13, "g_wh", 2)):
            P_ = H.dense_rrect(-0.27, 0.27, -0.27, 0.27, 0.07, 4, 5, 5)
            bm = H.skin([[(x + u, a + (b - a) * q / 6, zc + v) for (u, v) in P_] for q in range(7)])
            H.dent(bm, [((x + 0.27, a + 0.35, zc - 0.1), 0.22, 0.014)])
            o = H.obj_from("Sleeve", bm, [mk])
            H.rust_on(o, mk, 7200 + sd + int(x * 10), 0.58, low=a, k=3.6, L=0.06, **G_RUST)
        sq = lambda q, rr: [(x + u, zc + v) for (u, v) in H.rrect(-q, q, -q, q, rr, 4)]
        ringed = lambda rr, prof: [[(u, yy, v) for (u, v) in sq(q, rr)] for (yy, q) in prof]
        H.loft_rings("ColFoot", ringed(0.08, ((0.14, 0.33), (0.34, 0.33), (0.38, 0.315), (0.41, 0.265))), "g_cd")
        H.loft_rings("ColHead", ringed(0.09, ((3.1, 0.262), (3.12, 0.29), (3.2, 0.3), (3.36, 0.36), (3.46, 0.48), (3.485, 0.5), (3.495, 0.5))), "g_wh")
        H.loft_rings("ColBand", ringed(0.075, ((0.97, 0.262), (0.972, 0.284), (1.028, 0.284), (1.03, 0.262))), "g_ch")
    W = WF("x", CAN[2], -1)     # the sign band: a steel coping, an orange lip round its face
    gs_coping(W, 1.5, 8.5, 5.05, 0.2, 3, 7160, 0.014)
    H.frame_ring("BandLip", [(1.448, ye + 0.02), (8.545, ye + 0.02), (8.545, 4.9), (1.448, 4.9)], W.P, 0.0, 0.05, 0.1, "g_or")
    P_ = H.rrect(ISLAND[0] - 0.02, ISLAND[1] + 0.02, ISLAND[2] - 0.02, ISLAND[3] + 0.02, 0.05, 5)     # the island's curb
    Pi = H.offset2d(P_, -0.03)
    o = H.loft_rings("IslandCurb", [[(u, yy, v) for (u, v) in Q] for (Q, yy) in ((P_, 0.008), (P_, 0.13), (Pi, 0.158))], "g_ye")
    H.noback(o, (0, -1, 0))
    H.densify(o, 0.06)
    H.paint_rules(o, [("g_cd", lambda p, n: 0.33 - abs(p.z - zc) if n.y > 0.9 else -1.0, ["g_ye"]),
                      ("g_bk", lambda p, n: 0.5 * _s((p.x + p.z * 0.7 + p.y) * 9.0) + 0.02, ["g_ye"]),
                      ("g_cd", lambda p, n: H.N3(p, 3.2, 4) + 0.3 * H.N3(p, 11, 2) - 0.25, ["g_ye", "g_bk"])])


def _pump(x, seed, smashed):
    zc = CAN_ZC
    with clutter("Pump", col=("fixed", (x - 0.34, x + 0.34, 0.16, 1.7, zc - 0.26, zc + 0.26)), separate=True):
        with H.sub((x, 0.158, zc), yaw=4 if smashed else -2):
            H.loft_rings("PumpFoot", [[(u, y, v) for (u, v) in H.rrect(-q, q, -q * 0.77, q * 0.77, 0.07, 5)] for (y, q) in ((-0.008, 0.36), (0.1, 0.36), (0.13, 0.345), (0.14, 0.31))], "g_gm")
            S_ = [(0.12, 0.325, 0.245), (0.72, 0.325, 0.245), (1.18, 0.325, 0.245), (1.3, 0.318, 0.238), (1.4, 0.29, 0.222), (1.47, 0.235, 0.2), (1.5, 0.17, 0.16), (1.51, 0.08, 0.08)]
            bm = H.skin([[(u, y, v) for (u, v) in H.dense_rrect(-a, a, -b, b, b * 0.36, 5, 6, 4)] for (y, a, b) in S_])
            if smashed:
                H.dent(bm, [((-0.33, 0.5, 0.05), 0.25, 0.05), ((0.2, 1.4, -0.2), 0.2, 0.05)])
            o = H.obj_from("PumpShell", bm, ["g_or"])
            H.rust_on(o, "g_or", seed, 0.56, low=0.14, k=4.4, L=0.04, **G_RUST)
            for y in (0.7, 1.22):
                H.loft_rings("PumpTrim", [[(u, y + dy, v) for (u, v) in H.rrect(-a, a, -a * 0.755, a * 0.755, 0.09, 6)] for (dy, a) in ((-0.022, 0.318), (-0.016, 0.338), (0.016, 0.338), (0.022, 0.318))], "g_ch")
            for s in (-1, 1):
                F = lambda u, v, w, s=s: (u * s, v, s * (0.243 + w))
                # the meter window: a chrome ring, a cream dial plate, number wheels
                H.frame_ring("PumpDial", H.rrect(-0.23, 0.23, 0.78, 1.15, 0.06, 5), F, 0.0, 0.024, 0.026, "g_ch")
                B = Batch("PumpFace")
                B.plate(F, H.rrect(-0.208, 0.208, 0.802, 1.128, 0.04, 4), 0.0, 0.008, "g_pa", 0.0)
                for y in (1.06, 0.965):
                    for j in range(4):
                        B.plate(F, H.rrect(-0.15 + j * 0.075, -0.085 + j * 0.075, y - 0.037, y + 0.037, 0.008, 2), 0.0, 0.0145, "g_bk", 0.002)
                B.done()
                for (y, t) in ((1.06, "0 00" if smashed else "3 49"), (0.965, "99 9" if smashed else "08 5")):
                    for j, ch in enumerate(t):
                        if ch != " ":
                            H.text_mesh("PumpNum", ch, 0.05, lambda u, v, w, j=j, y=y: F(-0.1175 + j * 0.075 + u, y + v, 0.0135 + w), 0.0085, "g_pa", bold=0.004)
                H.text_mesh("PumpSay", "OUCH" if smashed else "THIS SALE", 0.034, lambda u, v, w: F(u, 0.86 + v, 0.007 + w), 0.008, "g_rdk", bold=0.006)
                if smashed and s < 0:       # its works: the door hangs open
                    H.frame_ring("PumpDoorway", H.rrect(-0.24, 0.24, 0.17, 0.64, 0.03, 4), F, -0.01, 0.018, 0.02, "g_gm")
                    B = Batch("PumpHole")
                    B.plate(F, H.rrect(-0.222, 0.222, 0.188, 0.622, 0.02, 3), 0.0, 0.0095, "g_bk", 0.0)
                    B.done()
                    for (q, (u, y, rr)) in enumerate(((-0.1, 0.47, 0.085), (0.06, 0.5, 0.06), (0.09, 0.34, 0.1))):
                        H.revolve("PumpGear", [(0.0, rr), (-0.022, rr), (-0.022, rr * 0.3), (-0.034, rr * 0.28), (-0.034, 0.0)], F(u, y, 0.007 + 0.006 * q), "z", "g_br" if q % 2 else "g_st", 22)
                    H.sweep_tube("PumpPipe", H.smooth_path([F(-0.19, 0.2, 0.012), F(-0.17, 0.3, 0.02), F(-0.08, 0.3, 0.025), F(-0.04, 0.2, 0.012)], 5), 0.016, "g_st", 10)
                    with H.sub((0.25, 0.405, -0.262), yaw=78):
                        H.rb("PumpDoor", 0.0, 0.46, -0.225, 0.225, -0.008, 0.008, 0.007, "g_wh")
                else:
                    B = Batch("PumpDoor")
                    B.plate(F, H.rrect(-0.24, 0.24, 0.17, 0.64, 0.03, 4), 0.0, 0.014, "g_wh", 0.005)
                    H.rust_on(B.done(), "g_wh", seed + 5 + s, 0.6, low=0.17, k=5.0, L=0.035, **G_RUST)
                    H.text_mesh("PumpBrand", "AL'S", 0.12, lambda u, v, w: F(u, 0.48 + v, 0.0135 + w), 0.009, "g_or", bold=0.012)
                    H.text_mesh("PumpBrand", "MOSTLY GAS", 0.042, lambda u, v, w: F(u, 0.34 + v, 0.0135 + w), 0.008, "g_rdk", bold=0.004)
                # the hose: out of the side, a long belly, up to the nozzle in its boot
                z = s * 0.1
                H.revolve("PumpGland", [(0.0, 0.05), (0.02, 0.05), (0.03, 0.034), (0.06, 0.032), (0.06, 0.0)], (0.318, 1.08, z), "x", "g_ch", 18)
                if not (smashed and s > 0):
                    H.sweep_tube("PumpHose", H.smooth_path([(0.37, 1.08, z), (0.43, 1.04, z), (0.46, 0.8, z + s * 0.01), (0.46, 0.34, z + s * 0.03), (0.42, 0.16, z + s * 0.06), (0.385, 0.3, z + s * 0.09), (0.38, 0.62, z + s * 0.07)], 6), 0.02, "g_rb", 12)
                    H.revolve("PumpBoot", [(0.0, 0.0), (0.0, 0.042), (0.12, 0.05), (0.12, 0.042), (0.01, 0.034), (0.01, 0.0)], (0.37, 0.7, z + s * 0.06), "y", "g_gm", 18)
                    H.sweep_tube("PumpNozzle", H.smooth_path([(0.38, 0.6, z + s * 0.07), (0.372, 0.74, z + s * 0.06), (0.372, 0.86, z + s * 0.06), (0.4, 0.93, z + s * 0.06)], 5), 0.027, "g_ch", 12)
                    H.sweep_tube("PumpLever", H.smooth_path([(0.372, 0.74, z + s * 0.06), (0.42, 0.76, z + s * 0.06), (0.43, 0.85, z + s * 0.06), (0.385, 0.9, z + s * 0.06)], 4), 0.006, "g_st", 8)
            # the globe: a milk glass lollipop in a brass collar, dead; the second pump's is smashed
            H.revolve("PumpNeck", [(1.49, 0.11), (1.52, 0.11), (1.535, 0.085), (1.575, 0.08), (1.585, 0.1), (1.6, 0.1), (1.6, 0.0)], (0, 0, 0), "y", "g_br", 28)
            if not smashed:
                H.revolve("PumpGlobe", [(-0.055, 0.0), (-0.055, 0.13), (-0.05, 0.168), (-0.025, 0.185), (0.025, 0.185), (0.05, 0.168), (0.055, 0.13), (0.055, 0.0)], (0, 1.765, 0), "z", "bulb_dead", 36)
                for s in (-1, 1):
                    H.text_mesh("GlobeText", "AL'S", 0.105, lambda u, v, w, s=s: (s * u, 1.765 + v, s * (0.054 + w)), 0.009, "g_or", bold=0.01)
            else:
                for (a, hh) in ((0.3, 0.13), (1.5, 0.08), (2.6, 0.16), (3.8, 0.06), (5.1, 0.11)):
                    H.slab("PumpGlobe", [(-0.045, 0.0), (0.045, 0.0), (0.012, hh)], lambda u, v, w, a=a: ((0.085 + w) * _c(a) - u * _s(a), 1.596 + v, (0.085 + w) * _s(a) + u * _c(a)), 0.0, 0.008, "bulb_dead")


def gs_pumps():
    _pump(4.0, 31, False)
    _pump(6.0, 57, True)
    zc = CAN_ZC
    # pump 2's torn hose across the forecourt, its nozzle still on
    H.sweep_tube("HoseLoose", H.smooth_path([(6.37, 1.23, zc + 0.12), (6.46, 1.1, zc + 0.16), (6.56, 0.5, zc + 0.36), (6.66, 0.04, zc + 0.75), (6.95, 0.032, 4.2), (7.5, 0.032, 4.75), (8.1, 0.032, 4.7), (8.45, 0.032, 4.35)], 7), 0.02, "g_rb", 12)
    H.sweep_tube("NozzleLoose", H.smooth_path([(8.43, 0.034, 4.37), (8.53, 0.036, 4.22), (8.58, 0.05, 4.1), (8.62, 0.04, 4.0)], 4), 0.028, "g_ch", 12)
    # between the pumps an oil bottle rack; by the first one a squeegee in its bucket
    for (x, z) in ((4.85, zc - 0.14), (5.15, zc - 0.14), (4.85, zc + 0.14), (5.15, zc + 0.14)):
        H.tb("RackLeg", (x, 0.15, z), (x, 0.62, z), 0.009, "g_gm", 8)
    for y in (0.24, 0.5):
        H.sweep_tube("RackRail", [(4.85, y, zc - 0.14), (5.15, y, zc - 0.14), (5.15, y, zc + 0.14), (4.85, y, zc + 0.14)], 0.008, "g_gm", 8, closed=True)
    H.sweep_tube("RackGrip", H.smooth_path([(5.0, 0.5, zc - 0.14), (5.0, 0.74, zc - 0.1), (5.0, 0.78, zc), (5.0, 0.74, zc + 0.1), (5.0, 0.5, zc + 0.14)], 4), 0.009, "g_gm", 8)
    H.rb("RackFloor", 4.855, 5.145, 0.236, 0.246, zc - 0.135, zc + 0.135, 0.003, "g_gm")
    for i in range(3):
        for j in range(2):
            if (i, j) != (1, 0):
                H.revolve("OilBottle", [(0.0, 0.0), (0.0, 0.038), (0.17, 0.038), (0.22, 0.02), (0.3, 0.012), (0.3, 0.0)], (4.91 + i * 0.09, 0.244, zc - 0.07 + j * 0.14), "y", ("g_gl2", "g_ye", "g_wd")[(i + j) % 3], 16)
    bx, bz = 3.25, zc + 0.12
    H.revolve("Bucket", [(0.0, 0.0), (0.0, 0.1), (0.24, 0.13), (0.245, 0.136), (0.25, 0.13), (0.05, 0.095), (0.05, 0.0)], (bx, 0.156, bz), "y", "g_gl2", 26)
    H.tb("Squeegee", (bx + 0.04, 0.2, bz - 0.02), (bx - 0.14, 0.78, bz - 0.06), 0.011, "g_wl", 10)
    with H.sub((bx - 0.14, 0.78, bz - 0.06), roll=16):
        H.rb("SqueegeeHead", -0.015, 0.015, -0.005, 0.03, -0.1, 0.1, 0.008, "g_rb")


def gs_pylon():
    X, Z = PYX, PYZ
    with clutter("Pylon", col=("hull", ("PylonPost", "PylonCap")), separate=True):
        for x in X:
            o = H.revolve("PylonPost", [(0.0, 0.0), (0.0, 0.09), (1.5, 0.09), (3.0, 0.09), (5.9, 0.09), (5.9, 0.0)], (x, 0.0, Z), "y", "g_wh", 22)
            H.rust_on(o, "g_wh", int(x * 10), 0.56, low=0.2, k=3.2, L=0.1, **G_RUST)
        hull("PylonCap", [(x, 5.9, z) for x in (X[0] - 0.12, X[1] + 0.12) for z in (Z - 0.14, Z + 0.14)]
             + [(x, 6.14, Z) for x in (X[0] - 0.12, X[1] + 0.12)], "g_or", collide=False)
    for x in X:
        o = H.loft_rings("PylonFoot", [[(x + u, y, Z + v) for (u, v) in H.rrect(-q, q, -q, q, 0.05, 4)] for (y, q) in ((0.0, 0.2), (0.2, 0.2), (0.25, 0.17))], "g_cd")
        H.noback(o, (0, -1, 0))
        for (u, v) in ((-0.13, -0.13), (0.13, -0.13), (0.13, 0.13), (-0.13, 0.13)):
            H.hexbolt("PylonBolt", (x + u, 0.2525, Z + v), (0, 1, 0), 0.018, "g_gm")
    # the brand: an enamel can with round corners, a drop of oil wearing wings
    cx = (X[0] + X[1]) / 2
    P_ = H.rrect(X[0] - 0.1, X[1] + 0.1, 4.5, 5.89, 0.14, 8)
    Pi = H.offset2d(P_, -0.02)
    H.loft_rings("PylonBox", [[(u, v, Z + w) for (u, v) in Q] for (Q, w) in ((Pi, -0.12), (P_, -0.1), (P_, 0.1), (Pi, 0.12))], "g_wh")
    for s in (-1, 1):
        F = lambda u, v, w, s=s: (cx + s * u, 5.22 + v, Z + s * (0.119 + w))
        H.frame_ring("PylonRim", H.rrect(-0.66, 0.66, -0.66, 0.62, 0.1, 6), F, 0.0, 0.016, 0.035, "g_or")
        B = Batch("PylonMark")
        B.plate(F, [(0.0, 0.5)] + [(0.27 * _c(t), -0.08 + 0.27 * _s(t)) for t in [0.45 - (_pi + 0.9) * k / 22 for k in range(23)]], 0.0, 0.022, "g_or", 0.006)
        for q in (-1, 1):
            for k in range(3):
                y = 0.1 - k * 0.11
                B.plate(F, [(q * 0.2, y + 0.05), (q * (0.56 - k * 0.08), y + 0.1), (q * (0.5 - k * 0.08), y), (q * 0.2, y - 0.045)], 0.0, 0.0145, "g_rd" if k % 2 else "g_rdk", 0.003)
        B.done()
        H.text_mesh("PylonText", "AL'S", 0.17, lambda u, v, w: F(u, -0.09 + v, 0.0215 + w), 0.012, "g_pa", bold=0.012)
        H.text_mesh("PylonText", "GAS-ISH", 0.16, lambda u, v, w: F(u, -0.5 + v, w), 0.014, "g_rdk", bold=0.01)
    # the price box: lit digits of seven bent tubes each, dead ones gray
    P_ = H.rrect(X[0] - 0.06, X[1] + 0.06, 2.9, 4.4, 0.07, 6)
    Pi = H.offset2d(P_, -0.02)
    H.loft_rings("PriceBox", [[(u, v, Z + w) for (u, v) in Q] for (Q, w) in ((Pi, -0.13), (P_, -0.11), (P_, 0.11), (Pi, 0.13))], "g_bk")
    H.frame_ring("PriceRim", P_, lambda u, v, w: (u, v, Z - 0.112 - w), 0.0, 0.032, 0.03, "g_ch")
    w, h = 0.2, 0.32
    ON = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "9": "abfgcd"}
    SEGS = {"a": ((0.18, 0), (0.82, 0)), "d": ((0.18, 1), (0.82, 1)), "g": ((0.18, 0.5), (0.82, 0.5)), "f": ((0, 0.12), (0, 0.4)),
            "e": ((0, 0.6), (0, 0.88)), "b": ((1, 0.12), (1, 0.4)), "c": ((1, 0.6), (1, 0.88))}
    for (txt, dead, y, lab) in (("349", {(0, "g"), (2, "a")}, 4.24, "GAS"), ("3 9", set(), 3.8, "OIL"), ("412", {(1, "b"), (1, "c")}, 3.36, "AIR")):
        for i, ch in enumerate(txt):
            if ch == " ":
                continue
            xx = X[1] - 0.05 - i * 0.29
            for k, ((u0, v0), (u1, v1)) in SEGS.items():
                lit = k in ON[ch] and (i, k) not in dead
                H.sweep_tube("PriceSeg" if lit else "PriceSegDead", [(xx - u0 * w, y - v0 * h, Z - 0.139), (xx - u1 * w, y - v1 * h, Z - 0.139)], 0.0165, "lit" if lit else "g_gm", 8)
        H.text_mesh("PriceLabel", lab, 0.09, lambda u, v, q, y=y: (X[0] + 0.13 - u, y - h / 2 + v, Z - 0.129 - q), 0.009, "g_pa", bold=0.006)


def _tire(c, axis, R=0.33, w=0.2):
    prof = [(-w / 2 + 0.02, R * 0.56), (-w / 2, R * 0.66), (-w / 2 - 0.005, R * 0.8), (-w / 2 + 0.02, R * 0.95), (-w / 2 + 0.045, R), (-0.012, R), (-0.01, R - 0.014),
            (0.01, R - 0.014), (0.012, R), (w / 2 - 0.045, R), (w / 2 - 0.02, R * 0.95), (w / 2 + 0.005, R * 0.8), (w / 2, R * 0.66), (w / 2 - 0.02, R * 0.56), (0.03, R * 0.74), (-0.03, R * 0.74)]
    return H.hoop("Tire", prof, c, axis, "g_rb", 34)


def _gs_car(cx, cz):
    """The job Al never finished: a sedan nose-in, resprayed mint."""
    with bpy.data.libraries.load(ROOT + "assets/source/street/car_a.blend", link=False) as (a, b):
        b.objects = [n for n in a.objects if n == "SM_car_a"]
    o = b.objects[0]
    S["coll"].objects.link(o)
    o["hand"] = 1
    me = o.data
    me.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    for v in me.vertices:
        p = (v.co.x, v.co.z, -v.co.y)
        v.co = g2b((cx + p[0] * 0.93, 0.016 + p[1] * 0.995, cz + p[2] * 0.925))
    m = o.modifiers.new("d", "DECIMATE")       # it stands in a dark bay: a third of the street car's mesh
    m.ratio = 0.39
    H.apply_mods(o)
    me = o.data
    bm = bmesh.new()       # a pillar seal, squeezed flush with its glass by the scale: under the tarp, so out it goes
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    q = Vector((2.73, 1.17, 10.51))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (b2g(f.calc_center_median()) - q).length < 0.16 and abs(f.normal.x) > 0.9], context="FACES")
    bm.to_mesh(me)
    bm.free()
    ca = me.color_attributes.active_color or me.color_attributes[0]
    buf = [0.0] * (len(ca.data) * 4)
    ca.data.foreach_get("color", buf)
    import json
    SW = {k: v["color"] for k, v in json.load(open(ROOT + "assets/source/style/palette.json", encoding="utf-8"))["swatches"].items()}
    spray = {"red": "patina", "red_dk": "patina", "maroon": "patina", "brick": "patina_lt", "brick_dk": "patina_lt", "wall_terracotta": "patina_lt", "pink": "patina_lt", "copper": "patina_lt", "orange": "patina_lt", "neon_red": "patina"}
    seen = {}

    def respray(q):      # the swatch and the shade on it: the swatch changes, the shade stays
        best = None
        for k, c in SW.items():
            d = sum(x * x for x in c)
            if d < 1e-6:
                continue
            t = min(0.97, max(0.8, sum(x * y for x, y in zip(q, c)) / d))
            e = sum((x - t * y) ** 2 for x, y in zip(q, c))
            if best is None or e < best[0]:
                best = (e, k, t)
        return [x * best[2] for x in SW[spray.get(best[1], best[1])]]
    for i in range(0, len(buf), 4):
        q = tuple(round(x, 3) for x in buf[i:i + 3])
        if q not in seen:
            seen[q] = respray(q)
        buf[i:i + 3] = seen[q]
    ca.data.foreach_set("color", buf)


def _gs_tarp(cx):
    """A tarp over the car's back half: along the roof, down the rear glass, over the trunk."""
    nx, nz = 26, 30
    prof = [(9.75, 1.45), (10.2, 1.465), (10.9, 1.46), (11.3, 1.385), (11.7, 1.14), (12.0, 1.01), (12.3, 0.975), (12.42, 0.82), (12.46, 0.55), (12.5, 0.3)]

    def top(z):
        for (a, b) in zip(prof, prof[1:]):
            if z <= b[0]:
                k = (z - a[0]) / (b[0] - a[0])
                return a[1] + (b[1] - a[1]) * k
        return prof[-1][1]
    bm = bmesh.new()
    V = []
    for j in range(nz + 1):
        z = 9.75 + 2.75 * j / nz
        row = []
        for i in range(nx + 1):
            u = -1 + 2 * i / nx
            au = abs(u)
            hw = 0.62 + 0.18 * min(1.0, max(0.0, (z - 11.3) / 0.5))
            if au < 0.6:
                x, y = hw * au / 0.6, top(z)
            else:
                k = (au - 0.6) / 0.4
                x, y = hw + (0.96 - hw) * min(1.0, k * 1.7), top(z) - (0.62 + 0.12 * _s(z * 5)) * k ** 1.25
            y = max(0.12, y + 0.016 + 0.02 * _s(z * 9 + u * 7) * au)
            x += 0.035 * _s(z * 13 + 1) * max(0.0, au - 0.6) * 2
            row.append(bm.verts.new(g2b((cx + math.copysign(x, u), y, z + 0.02 * _s(u * 11)))))
        V.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new([V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]])
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = H.obj_from("Tarp", bm, ["g_tarp"], 60)
    H.thicken(o, 0.008, inner=0, rim=0)
    H.apply_mods(o)
    H.rust_on(o, "g_tarp", 5, 0.56, k=2.2, L=0.12, stain="g_tarp2", rust="g_cd")
    return top


def gs_garage():
    x0, x1, z0, z1 = 2.6, 4.3, 8.2, 12.3
    cx = (x0 + x1) / 2
    with clutter("Car", col=("fixed", (x0, x1, 0.36, 1.5, z0, z1)), separate=True):
        _gs_car(cx, (z0 + z1) / 2)
    with clutter("CarTarp", separate=True):
        top = _gs_tarp(cx)
    for (x, z, q) in ((3.3, 10.8, 0.14), (3.62, 10.5, 0.1), (3.05, 12.15, 0.11), (3.75, 12.12, 0.13)):
        H.broken_slab("RoofChunk", H.shatter(q * 1.6, int(x * 90)), 0.07, "g_cd", "concrete", int(z * 10), (x, top(z) + 0.02, z), yaw=x * 80, tip=3)
    # a chain hoist: an I-beam across the bay on hangers, its trolley and drum, a real chain, a hook
    H.beam("HoistBeam", (x0 - 0.3, 3.36, 8.97), (x1 + 0.3, 3.36, 8.97), H.i_poly(0.12, 0.2, 0.016), (0, 0, 1), "g_or2", v=(0, 1, 0))
    for x in (x0 - 0.15, x1 + 0.15):
        H.tb("HoistHang", (x, 3.44, 8.97), (x, ROOF - 0.29, 8.97), 0.016, "g_gm", 10)
    H.rb("HoistTrolley", cx - 0.09, cx + 0.09, 3.14, 3.268, 8.88, 9.06, 0.02, "g_gm")
    H.revolve("HoistDrum", [(-0.1, 0.0), (-0.1, 0.12), (-0.08, 0.14), (0.08, 0.14), (0.1, 0.12), (0.1, 0.0)], (cx, 3.04, 8.97), "z", "g_ye", 28)
    H.chain("HoistChain", (cx, 2.92, 8.97), (cx, 2.22, 8.97), 0.0, 18, "g_st", 0.007)
    H.sweep_tube("HoistHook", H.smooth_path([(cx, 2.25, 8.97), (cx, 2.17, 8.97), (cx + 0.05, 2.1, 8.97), (cx, 2.04, 8.97), (cx - 0.05, 2.08, 8.97)], 5), 0.014, "g_gm", 10)
    # the bench: a scarred plank top on angle iron, a slatted shelf, a vise, a toolbox, a drawer out
    with clutter("Workbench", col=("box", ("BenchTop",)), separate=True):
        rbox("BenchTop", T + 0.01, 0.98, 0.84, 0.92, 7.5, 9.0, 0.02, "city_wood")
        for z in (7.57, 8.93):
            for x in (T + 0.07, 0.91):
                H.rb("BenchLeg", x - 0.025, x + 0.025, 0.012, 0.845, z - 0.025, z + 0.025, 0.006, "g_gm")
        for k in range(3):
            H.rb("BenchShelf", T + 0.06 + k * 0.2, T + 0.25 + k * 0.2, 0.26, 0.285, 7.53, 8.97, 0.006, "g_wl")
    H.rb("Toolbox", 0.42, 0.86, 0.918, 1.1, 7.62, 8.2, 0.02, "g_rd")
    H.loft_rings("ToolboxLid", [[(0.64 + u, 1.1 + v, z) for (u, v) in ((-0.22, -0.01), (0.22, -0.01), (0.21, 0.05), (0.12, 0.09), (-0.12, 0.09), (-0.21, 0.05))] for z in (7.612, 8.208)], "g_rdk")
    H.rb("ToolboxDrawer", 0.84, 0.96, 0.95, 1.01, 7.66, 8.16, 0.006, "g_rdk")
    H.sweep_tube("ToolboxGrip", H.smooth_path([(0.64, 1.185, 7.78), (0.64, 1.24, 7.8), (0.64, 1.24, 8.02), (0.64, 1.185, 8.04)], 4), 0.011, "g_ch", 10)
    H.rb("Vise", 0.62, 0.92, 0.918, 0.98, 8.5, 8.76, 0.02, "g_gl2")
    H.rb("ViseJaw", 0.64, 0.76, 0.97, 1.1, 8.52, 8.74, 0.02, "g_gl2")
    H.rb("ViseJaw", 0.84, 0.92, 0.975, 1.1, 8.52, 8.74, 0.02, "g_gl2")
    H.tb("ViseScrew", (0.7, 1.02, 8.63), (1.04, 1.02, 8.63), 0.017, "g_st", 14)
    H.tb("ViseBar", (1.02, 0.93, 8.6), (1.02, 1.11, 8.66), 0.008, "g_ch", 10)
    for (x, z, mk, hh) in ((0.5, 7.7, "g_ye", 0.22), (0.68, 7.84, "g_rd", 0.2), (0.5, 8.3, "g_gl2", 0.24), (0.72, 8.45, "g_ye", 0.18), (0.5, 8.75, "g_or", 0.21)):
        H.revolve("OilCan", [(0.0, 0.0), (0.0, 0.07), (0.008, 0.074), (0.016, 0.07), (hh - 0.016, 0.07), (hh - 0.008, 0.074), (hh, 0.07), (hh - 0.006, 0.064), (hh - 0.006, 0.0)], (x, 0.283, z), "y", mk, 22)
    # the tool board: every wrench's outline painted on, most wrenches gone
    W = WF("z", T + LINE, 1)
    B = Batch("Peg")
    B.plate(W.P, [(10.5, 1.3), (12.0, 1.3), (12.0, 2.3), (10.5, 2.3)], 0.0, 0.02, "g_wl", 0.004)
    for (a, b, c, d) in ((10.46, 12.04, 1.26, 1.3), (10.46, 12.04, 2.3, 2.34), (10.46, 10.5, 1.3, 2.3), (12.0, 12.04, 1.3, 2.3)):
        B.plate(W.P, [(a, c), (b, c), (b, d), (a, d)], 0.0, 0.032, "g_wd", 0.005)
    B.done()
    wrench = lambda a, y, L, k=1.0: [(a - 0.016 * k, y), (a + 0.016 * k, y), (a + 0.013 * k, y - L + 0.07), (a + 0.04 * k, y - L + 0.04), (a + 0.036 * k, y - L), (a + 0.012, y - L + 0.028),
                                     (a - 0.012, y - L + 0.028), (a - 0.036 * k, y - L), (a - 0.04 * k, y - L + 0.04), (a - 0.013 * k, y - L + 0.07)]
    for k in range(7):
        a, L = 10.64 + 0.19 * k, (0.5, 0.45, 0.4, 0.36, 0.32, 0.28, 0.25)[k]
        H.plate("ToolGhost", wrench(a, 2.2, L, 1.5), [], W.P, 0.018, 0.027, "g_pa")
        if k in (1, 4, 6):
            H.plate("Wrench", wrench(a, 2.187, L), [], W.P, 0.0245, 0.042, "g_ch")
    H.hoop("FanBelt", [(0.02, 0.185), (0.02, 0.2), (0.045, 0.2), (0.045, 0.185)], (T + LINE, 1.6, 11.72), "x", "g_rb", 40)
    with clutter("TireStack", col=("fixed", (0.478, 1.172, 0.016, 0.886, 11.42, 12.08)), separate=True):
        for k in range(4):
            _tire((0.825 + (0.02, -0.025, 0.03, -0.01)[k], 0.016 + 0.105 + 0.21 * k, 11.75 + (0.0, 0.02, -0.02, 0.01)[k]), "y")
    with H.sub((PX - 0.2, 0.335, 9.5), roll=-14):
        _tire((0, 0, 0), "x")
    # a creeper, a drip tray of black oil, a hose reel on the back wall
    for x in (4.5, 4.64, 4.78):
        H.rb("Creeper", x, x + 0.12, 0.075, 0.095, 11.0, 12.1, 0.006, "g_wl")
    for z in (11.1, 12.0):
        H.rb("CreeperBar", 4.5, 4.9, 0.05, 0.077, z - 0.03, z + 0.03, 0.005, "g_rdk")
        for x in (4.54, 4.86):
            H.tb("CreeperWheel", (x - 0.012, 0.036, z), (x + 0.012, 0.036, z), 0.021, "g_gm", 14)
    H.rb("CreeperPad", 4.52, 4.88, 0.09, 0.14, 11.02, 11.25, 0.02, "g_rdk")
    H.revolve("DripTray", [(0.0, 0.0), (0.0, 0.25), (0.07, 0.3), (0.076, 0.306), (0.08, 0.3), (0.03, 0.25), (0.03, 0.0)], (5.4, 0.016, 8.6), "y", "g_st", 32)
    H.revolve("DripOil", [(0.025, 0.26), (0.041, 0.262), (0.041, 0.0)], (5.4, 0.016, 8.6), "y", "g_bk", 32)
    z = GZ1 - T - LINE
    H.revolve("HoseReel", [(0.0, 0.08), (-0.03, 0.08), (-0.03, 0.25), (-0.045, 0.25), (-0.045, 0.1), (-0.15, 0.1), (-0.15, 0.25), (-0.165, 0.25), (-0.165, 0.0)], (5.9, 2.25, z), "z", "g_rd", 36)
    for k in range(5):
        H.hoop("ReelHose", [(0.018 * _c(t), 0.16 + 0.018 * _s(t) + 0.012 * (k % 2)) for t in [2 * _pi * q / 8 for q in range(8)]], (5.9, 2.25, z - 0.064 - 0.0175 * k), "z", "g_rb", 30)
    H.sweep_tube("ReelTail", H.smooth_path([(5.728, 2.25, z - 0.1), (5.72, 1.7, z - 0.07), (5.75, 1.2, z - 0.05), (5.8, 0.95, z - 0.06)], 5), 0.018, "g_rb", 10)
    # the sign every shop has
    WP = WF("z", PX - LINE, -1)
    B = Batch("ShopSign")
    B.plate(WP.P, H.rrect(11.9, 13.3, 1.75, 2.55, 0.05, 4), 0.0, 0.014, "g_wh", 0.004)
    B.done()
    for (t, y, h, mk) in (("LABOR: 2 CANS", 2.37, 0.1, "g_rdk"), ("IF YOU WATCH: 4", 2.16, 0.085, "g_bk"), ("IF YOU HELP: 9", 1.96, 0.085, "g_bk")):
        H.text_mesh("ShopText", t, h, lambda u, v, w, y=y: WP.P(12.6 + u, y + v, 0.0135 + w), 0.008, mk, bold=0.004)


LINE = 0.014      # how far the rooms' lining stands off the wall


def _lining(W, base, rects, poly, pick, seed, t=LINE, bevel=0.004, lost=None):
    """Pieces of wall lining: poly(a, b, c, d) -> outline of the piece cut to that rectangle."""
    B = Batch(base)
    r = rnd(seed)
    for (a, b, c, d) in rects:
        if b - a > 0.02 and d - c > 0.02 and not (lost and lost((a + b) / 2, (c + d) / 2, r)):
            B.plate(W.P, [(a, c), (b, c), (b, d), (a, d)], 0.0, t, pick(a, c, r), bevel)
    return B.done()


_in = lambda hs: [(a + 0.007, b - 0.007, c + 0.007, d - 0.007) for (a, b, c, d) in hs]      # so two layers never end in one plane


def gs_rooms(FW, BW, WW, EW, holes):
    """The rooms' own finishes. The shop: painted block, green under a black band, cream over it,
    under a ribbed steel deck. The office: grooved wood paneling, faded striped paper coming off
    the wall, a ceiling of square tiles in a steel grid with some gone."""
    hF, hB, hW, hE, hP = holes
    top = ROOF - 0.3
    # the shop
    z0, z1 = GZ0 + T, GZ1 - T
    green = lambda a, y, r: "g_gn2" if r.random() < 0.1 else "g_gn"
    cream = lambda a, y, r: ("g_bl", "g_bl", "g_bl", "g_bl2")[r.randrange(4)]
    for n, (W, a0, a1, hs) in enumerate(((FW, T, PX, hF), (BW, T, PX, hB), (WW, z0, z1, hW), (WF("z", PX, -1), z0, z1, hP))):
        low, high = [], []
        for j in range(12):
            y0 = 0.018 + j * 0.306
            y1 = min(y0 + 0.295, top - 0.004)
            off = 0.0 if j % 2 else 0.3
            k = -1
            while a0 + k * 0.6 + off < a1:
                u, v = max(a0 + 0.002, a0 + k * 0.6 + off), min(a1 - 0.002, a0 + (k + 1) * 0.6 + off - 0.011)
                k += 1
                if v - u > 0.03:
                    (low if j < 4 else high).extend(rect_minus(u, v, y0, y1, hs))
        o = _lining(W, "BlockLow", low, None, green, 7300 + n)
        H.rust_on(o, "g_gn", 7310 + n, 0.62, low=0.02, k=2.2, L=0.14, stain="g_gn3", rust="g_cd")
        _lining(W, "BlockHigh", high, None, cream, 7320 + n)
        band = []
        for (a, b, c, d) in rect_minus(a0 + 0.0095, a1 - 0.0095, 1.208, 1.283, _in(hs)):
            band.append((a, b, c, d))
        _lining(W, "BlockBand", band, None, lambda a, y, r: "g_bk", 7330 + n, t=LINE + 0.0075, bevel=0.002)
    B = Batch("Deck")      # the deck's ribs run across the shop
    z = z0 + 0.05
    while z < z1 - 0.2:
        for (a, b, c, d) in rect_minus(T, PX, z, z + 0.13, [(CAVE[0] - 0.12, CAVE[1] + 0.09, CAVE[2] - 0.12, z1 + 1)]):
            B.plate(lambda p, q, w: (p, top - w, q), [(a, c), (b, c), (b, d), (a, d)], 0.0, 0.034, "g_bl2", 0.02)
        z += 0.26
    H.rust_on(B.done(), "g_bl2", 7340, 0.6, k=1.4, L=0.2, **G_RUST)
    for x in (1.3, 3.4):       # two steel joists carry it
        H.beam("DeckJoist", (x, top - 0.115, z0), (x, top - 0.115, CAVE[2] + 0.0 if x > 4.2 else z1), H.i_poly(0.1, 0.16, 0.014), (1, 0, 0), "g_gm", v=(0, 1, 0))
    # the office
    for n, (W, a0, a1, hs) in enumerate(((FW, PX + T, X1 - T, hF), (BW, PX + T, X1 - T, hB), (EW, z0, z1, hE), (WF("z", PX + T, 1), z0, z1, hP))):
        wood, paper = [], []
        m = max(1, round((a1 - a0) / 0.2))
        w = (a1 - a0) / m
        for k in range(m):
            wood += rect_minus(a0 + k * w + 0.005, a0 + (k + 1) * w - 0.005, 0.1, 1.05, hs)
        _lining(W, "Panel", wood, None, lambda a, y, r: ("g_pn", "g_pn", "g_pn2")[r.randrange(3)], 7350 + n, bevel=0.006)
        m = max(1, round((a1 - a0) / 0.14))
        w = (a1 - a0) / m
        rp = rnd(7360 + n)
        for k in range(m):      # paper: stripes hung in widths of four, some torn off part way up
            if k % 4 == 0:
                torn = rp.uniform(1.5, 2.6) if rp.random() < 0.3 else 0.0
            for q in rect_minus(a0 + k * w, a0 + (k + 1) * w, max(1.12, torn + 0.09 * _s(k * 2.3) if torn else 1.12), top - 0.002, hs):
                paper.append(q + (k,))
        B = Batch("Wallpaper")
        for (a, b, c, d, k) in paper:
            if d - c > 0.02:
                B.plate(W.P, [(a, c), (b, c), (b, d), (a, d)], 0.0, 0.0065, "g_w1" if k % 2 else "g_w2", 0.0)
        B.done()
        for (y0, y1, t, mk) in ((0.018, 0.1, 0.022, "g_pn3"), (1.05, 1.12, 0.03, "g_pn3")):
            _lining(W, "PanelRail", rect_minus(a0 + 0.0095, a1 - 0.0095, y0, y1, _in(hs)), None, lambda a, y, r, mk=mk: mk, 7370 + n, t=t, bevel=0.008)
    B, G = Batch("CeilTile"), Batch("CeilGrid")
    xs, zs = [PX + T + (X1 - PX - 2 * T) * i / 5 for i in range(6)], [z0 + (z1 - z0) * i / 13 for i in range(14)]
    r = rnd(7380)
    for i in range(5):
        for j in range(13):
            q = r.random()
            if q > 0.07:
                B.plate(lambda p, w0, w: (p, top - w, w0), [(xs[i] + 0.008, zs[j] + 0.008), (xs[i + 1] - 0.008, zs[j] + 0.008), (xs[i + 1] - 0.008, zs[j + 1] - 0.008), (xs[i] + 0.008, zs[j + 1] - 0.008)], 0.0, 0.0095, "g_ct" if q < 0.85 else "g_ct2", 0.005)
    for x in xs[1:-1]:
        G.plate(lambda p, q, w: (p, top - w, q), [(x - 0.013, z0), (x + 0.013, z0), (x + 0.013, z1), (x - 0.013, z1)], 0.0, 0.024, "g_ch", 0.003)
    for z in zs[1:-1]:
        G.plate(lambda p, q, w: (p, top - w, q), [(PX + T, z - 0.012), (X1 - T, z - 0.012), (X1 - T, z + 0.012), (PX + T, z + 0.012)], 0.0, 0.0175, "g_ch", 0.003)
    B.done()
    G.done()


def gs_clock(W, a, y, R=0.2):
    """A shop clock, stopped: a steel case, a cream dial with its ticks, two hands."""
    ax = "x" if W.axis == "z" else "z"
    s = W.out
    H.revolve("Clock", [(-0.004 * s, R + 0.02), (0.03 * s, R + 0.028), (0.05 * s, R + 0.02), (0.054 * s, R + 0.006), (0.046 * s, R - 0.006), (0.03 * s, R - 0.008), (0.03 * s, 0.0)], W.P(a, y, 0.0), ax, "g_gm", 48)
    H.revolve("ClockDial", [(0.02 * s, 0.0), (0.02 * s, R - 0.007), (0.0375 * s, R - 0.007), (0.0375 * s, 0.0)], W.P(a, y, 0.0), ax, "g_pa", 48)
    B = Batch("ClockTick")
    for k in range(12):
        t = 2 * _pi * k / 12
        L, w = (0.045, 0.008) if k % 3 == 0 else (0.025, 0.005)
        F = lambda u, v, q, t=t: W.P(a + u * _c(t) - v * _s(t), y + u * _s(t) + v * _c(t), q)
        B.plate(F, [(R - 0.02 - L, -w), (R - 0.02, -w), (R - 0.02, w), (R - 0.02 - L, w)], 0.036, 0.0445, "g_bk", 0.0)
    for (t, L, w, q) in ((2.2, 0.095, 0.009, 0.05), (-0.5, 0.145, 0.006, 0.057)):
        F = lambda u, v, d, t=t: W.P(a + u * _c(t) - v * _s(t), y + u * _s(t) + v * _c(t), d)
        B.plate(F, [(-0.03, -w), (L, -w * 0.5), (L, w * 0.5), (-0.03, w)], 0.036, q, "g_bk", 0.0)
    B.done()


def gs_back():
    """The sides nobody sees from the street: a painted ad, hubcaps, a meter, downpipes."""
    for (t, x, y, h, mk) in (("BRAKES", 6.2, 3.0, 0.42, "g_rdk"), ("MOSTLY FIXED", 6.2, 2.62, 0.2, "g_gl2")):
        H.text_mesh("WallAd", t, h, lambda u, v, w, x=x, y=y: WF_B.P(x + u, y + v, 0.0215 + w), 0.0085, mk, bold=0.01)
    r = rnd(6990)       # the hubcap collection, high on the west wall
    for k, (z, y) in enumerate(((10.9, 2.75), (11.35, 2.45), (11.35, 3.02), (11.85, 2.75), (12.3, 2.4), (12.35, 3.0), (12.85, 2.7), (13.4, 2.95), (13.35, 2.4), (13.95, 2.7))):
        R = r.uniform(0.17, 0.21)
        if k == 6:      # one missing: its clean ghost and a nail
            H.revolve("HubGhost", [(0.0, R), (-0.031, R), (-0.031, 0.0)], (0.0, y, z), "x", "g_pa", 32)
            H.tb("HubNail", (-0.025, y, z), (-0.07, y, z), 0.006, "g_gm", 8)
            continue
        D = r.uniform(0.02, 0.05)
        H.revolve("Hubcap", [(0.0, R * 0.96), (-0.022, R), (-0.034, R * 0.94), (-0.03, R * 0.7), (-0.04 - D * 0.4, R * 0.55), (-0.045 - D * 0.8, R * 0.3), (-0.05 - D, 0.0)], (-0.015, y, z), "x", ("g_st", "g_sd", "g_ch")[k % 3], 32)
        if k % 2:
            H.revolve("HubcapEye", [(0.02, R * 0.24), (-0.012, R * 0.2), (-0.016, 0.0)], (-0.062 - D * 0.8, y, z), "x", ("g_rd", "g_gl2", "g_or")[k % 3], 20)
    # east wall: the electric meter, high, its conduit up to a weatherhead and down to the ground
    H.rb("MeterBox", X1 + 0.015, X1 + 0.14, 2.25, 2.65, 13.95, 14.25, 0.015, "g_st")
    H.revolve("MeterGlass", [(0.0, 0.105), (0.02, 0.105), (0.06, 0.09), (0.085, 0.05), (0.09, 0.0)], (X1 + 0.138, 2.5, 14.1), "x", "g_ch", 30)
    H.sweep_tube("Conduit", H.smooth_path([(X1 + 0.075, 2.64, 14.1), (X1 + 0.075, 3.3, 14.1), (X1 + 0.075, 4.1, 14.1), (X1 + 0.12, 4.28, 14.1), (X1 + 0.22, 4.24, 14.1)], 5), 0.022, "g_st", 12)
    H.sweep_tube("Conduit", [(X1 + 0.06, 2.26, 14.1), (X1 + 0.06, 0.0, 14.1)], 0.018, "g_st", 12)
    for y in (0.6, 1.7, 3.2, 3.95):
        H.rb("ConduitClip", X1 + 0.015, X1 + 0.104, y - 0.012, y + 0.012, 14.065, 14.135, 0.005, "g_gm")
    q = WF_B.P
    for x in (0.5, 9.5):        # downpipes: an outlet box, a round pipe in straps, a kicked foot
        H.loft_rings("Hopper", [[q(x + u, y, 0.1 + v) for (u, v) in H.rrect(-s * 1.4, s * 1.4, -s, s, 0.03, 4)] for (y, s) in ((4.0, 0.045), (4.12, 0.075), (4.28, 0.078), (4.3, 0.085), (4.32, 0.085))], "g_st")
        o = H.sweep_tube("Pipe", H.smooth_path([q(x, 4.02, 0.1), q(x, 2.0, 0.1), q(x, 0.4, 0.1), q(x, 0.22, 0.14), q(x, 0.12, 0.26)], 5), 0.045, "g_st", 16)
        H.rust_on(o, "g_st", int(x), 0.56, k=3.2, L=0.12, **G_RUST)
        for y in (0.7, 2.1, 3.5):
            H.hoop("PipeStrap", [(-0.014, 0.044), (-0.014, 0.057), (0.014, 0.057), (0.014, 0.044)], q(x, y, 0.1), "y", "g_gm", 18)
            H.rb("PipeStrap", x - 0.07, x + 0.07, y - 0.013, y + 0.013, GZ1 + 0.012, GZ1 + 0.06, 0.004, "g_gm")


def gs_roof():
    for (x, z, h) in ((2.0, 9.0, 0.36), (8.4, 13.4, 0.3)):      # vents: a flashed boot, a pipe, a rain hat on three legs
        o = H.revolve("Vent", [(-0.004, 0.2), (0.012, 0.2), (0.03, 0.12), (0.07, 0.09), (0.09, 0.08), (h, 0.08), (h, 0.07), (h - 0.1, 0.07), (h - 0.1, 0.0)], (x, ROOF, z), "y", "g_st", 24)
        H.rust_on(o, "g_st", int(x), 0.5, k=4.0, L=0.07, **G_RUST)
        for a in (0.4, 2.5, 4.6):
            H.tb("VentLeg", (x + 0.083 * _c(a), ROOF + h - 0.05, z + 0.083 * _s(a)), (x + 0.1 * _c(a), ROOF + h + 0.075, z + 0.1 * _s(a)), 0.006, "g_gm", 6)
        H.revolve("VentHat", [(0.06, 0.16), (0.066, 0.165), (0.12, 0.05), (0.125, 0.0), (0.115, 0.0), (0.11, 0.045), (0.058, 0.155)][::-1], (x, ROOF + h, z), "y", "g_ch", 24)
    for (x, z) in ((0.8, 7.8), (9.2, 14.2)):        # drains: a sump ring under a slotted dome
        H.revolve("Drain", [(-0.004, 0.16), (0.014, 0.16), (0.02, 0.15), (0.02, 0.1), (0.008, 0.095), (0.008, 0.0)], (x, ROOF, z), "y", "g_gm", 24)
        for k in range(6):
            a = _pi * k / 6
            H.sweep_tube("DrainCage", [(x + 0.085 * _c(t) * _c(a), ROOF + 0.008 + 0.07 * _s(t), z + 0.085 * _c(t) * _s(a)) for t in [_pi * q / 8 for q in range(9)]], 0.005, "g_gm", 6)
    for (x, y, z, pit, rol) in ((7.6, 0.104, 8.4, 0, 0), (8.2, 0.104, 8.85, 0, 0), (7.5, 0.104, 9.14, 0, 0)):     # old tires, thrown up here for good
        with H.sub((x, ROOF + y, z), yaw=x * 50, pitch=pit, roll=rol):
            _tire((0, 0, 0), "y")
