# shelf_looted_b: the fire station's stores rack. Slotted red angle iron with plywood boards: rolled hoses,
# couplings, bins nobody can tell apart, three cans of red. One board went wrong: a can of paint tipped
# over and ran down the front, the first aid tin lost its bandage. 1.7 x 1.8 x 0.6 m, front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/shelf_looted.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"sb_fr": "red_dk", "sb_fr2": "maroon", "sb_hole": "gunmetal", "sb_ply": "cardboard", "sb_gr": "wood", "sb_edge": "wood", "sb_back": "wood", "sb_backg": "wood_dk", "sb_st": "steel_lt", "sb_paint": "red", "sb_paint2": "red_dk",
                     "sb_hose": "wall_cream", "sb_hose2": "wall_mustard", "sb_stripe": "navy", "sb_brass": "brass", "sb_blk": "black", "sb_rope": "wood_lt", "sb_rope2": "cardboard", "sb_b1": "denim", "sb_b2": "green_dk", "sb_b3": "amber", "sb_tin": "white",
                     "sb_cross": "green_dk", "sb_paper": "paper", "sb_ink": "navy", "sb_or": "orange", "sb_steel": "steel", "sb_wood": "wood"}))


def sb_hose(c, turns, r0, step, mk, yaw=0.0, pitch=0.0):
    """A rolled hose standing on edge, its spiral to the front, the coupling hanging off its end."""
    m, w = int(turns * 22), 0.036
    A = [2 * math.pi * turns * i / m for i in range(m + 1)]
    end = math.radians(-35) - A[-1]                            # the loose end comes down at the front right
    pt = lambda a: ((r0 + step * a / (2 * math.pi)) * math.cos(a + end), (r0 + step * a / (2 * math.pi)) * math.sin(a + end))
    low = min(pt(a)[1] for a in A) - 0.0125
    rings = []
    for a in A:
        (x, y), q = pt(a), a + end
        rings.append([(-(x + math.cos(q) * k), y + math.sin(q) * k - low, z) for (k, z) in ((-0.007, -w), (0.007, -w), (0.0125, -w + 0.012), (0.0125, w - 0.012), (0.007, w), (-0.007, w), (-0.0125, w - 0.012), (-0.0125, -w + 0.012))])
    with sub(c, yaw=yaw, pitch=pitch):
        bands("Hose", rings, [mk if (i // 3) % 15 != 5 else "sb_stripe" for i in range(m)], sharp=80)
        (x, y), q = pt(A[-1]), A[-1] + end
        d = Vector((math.sin(q), math.cos(q), 0))
        p = Vector((-x, y - low, 0))
        e = lambda k: tuple(p + d * k)
        tb("HoseCoupling", e(-0.02), e(0.022), 0.028, "sb_brass", 14)
        tb("HoseCoupling", e(0.02), e(0.05), 0.033, "sb_brass", 8)
        tb("HoseCoupling", e(0.045), e(0.0565), 0.024, "sb_blk", 14)


def sb_coupling(c, r=0.036, **turn):
    """A brass hose coupling: ribbed tail, swivel ring with its lugs, a really open mouth."""
    with sub(c, **turn):
        prof = [(0.0, r * 0.82), (0.012, r * 0.86), (0.016, r * 0.74), (0.028, r * 0.84), (0.036, r), (0.066, r), (0.07, r * 0.94), (0.07, r * 0.74), (0.03, r * 0.7)]
        turned("Coupling", prof, ["sb_brass"] * 7 + ["sb_blk"], 14)
        for a in range(3):
            a = 2 * math.pi * a / 3 + 0.4
            tb("CouplingLug", (r * 0.95 * math.cos(a), 0.051, r * 0.95 * math.sin(a)), (r * 1.22 * math.cos(a), 0.051, r * 1.22 * math.sin(a)), 0.0085, "sb_brass", 6, r1=0.0065)


def sb_paintcan(c, mk, text, r=0.078, h=0.165, lid=True, drip=3, **turn):
    with sub(c, **turn):
        prof = [(0.004, r - 0.008), (0.0, r), (0.006, r + 0.002), (0.01, r - 0.001), (0.03, r - 0.001), (h - 0.035, r - 0.001), (h - 0.008, r - 0.001), (h - 0.004, r + 0.003), (h, r + 0.002), (h, r - 0.01)] + ([(h - 0.005, r - 0.012), (h - 0.005, 0.0)] if lid else [(h - 0.06, r - 0.012), (h - 0.06, 0.0)])
        turned("PaintCan", prof, ["sb_st"] * 4 + ["sb_paper"] + ["sb_st"] * 4 + (["sb_st"] * 2 if lid else [mk] * 2), 20)
        on = lambda u, v, w: (-(r - 0.001 + w) * math.sin(u / r), v, -(r - 0.001 + w) * math.cos(u / r))
        bands("PaintSwatch", [[on(u, v, w) for (v, w) in ((0.036, -0.003), (0.036, 0.0063), (0.074, 0.0063), (0.074, -0.003))] for u in [-0.05 + 0.0125 * i for i in range(9)]], [mk] * 8, sharp=50)
        printed("PaintText", text, 0.024, lambda u, v, w: on(u, 0.1 + v, w), "sb_ink")
        rnd = random.Random(drip)
        for i in range(drip):                                  # runs down from the rim
            u, ln, q = rnd.uniform(-0.07, 0.08), rnd.uniform(0.025, 0.07), rnd.uniform(0.004, 0.0065)
            loft_rings("PaintRun", [[on(u + q * k * a, y, b) for (a, b) in ((-1, -0.002), (-0.8, 0.0055), (0.8, 0.0055), (1, -0.002))] for (y, k) in ((h - 0.004, 1.3), (h - 0.02, 0.9), (h - ln, 0.8), (h - ln - 0.008, 1.1), (h - ln - 0.014, 0.4))], mk, sharp=60)
        for s in (-1, 1):
            tb("CanEar", (s * (r - 0.004), h - 0.028, 0), (s * (r + 0.008), h - 0.028, 0), 0.008, "sb_st", 8)
        sweep_tube("CanBail", smooth_path([((r + 0.005) * math.cos(a), h - 0.028 - 0.062 * math.sin(a), -(r + 0.012) * math.sin(a)) for a in [math.pi * i / 6 for i in range(7)]], 2), 0.0027, "sb_steel", 5)


def sb_bin(c, w, h, d, mk, label, fill, seed, yaw=0.0):
    """An open-fronted parts bin, its label on the lip, something in it."""
    with sub(c, yaw=yaw):
        t = 0.007
        sd = [(d / 2, 0.0), (d / 2, h), (d / 2 - 0.07, h), (-d / 2 + 0.03, h * 0.58), (-d / 2, h * 0.52), (-d / 2, 0.0)]
        for s in (-1, 1):
            x = s * (w / 2 - t / 2)
            drawn("Bin", sd, lambda u, v, q, x=x, s=s: (x + s * q, v, u), -t / 2, t / 2, mk, b=0.002, back=True)
        rb("Bin", -w / 2 + t, w / 2 - t, 0.0, t, -d / 2, d / 2, 0.0, mk)
        rb("Bin", -w / 2 + t, w / 2 - t, t, h, d / 2 - t, d / 2, 0.002, mk)
        rb("Bin", -w / 2 + t, w / 2 - t, 0.0, h * 0.52, -d / 2, -d / 2 + t, 0.002, mk)
        rb("BinLip", -w / 2 - 0.002, w / 2 + 0.002, h * 0.5, h * 0.5 + 0.014, -d / 2 - 0.0065, -d / 2 + t, 0.003, mk)
        f = FR(-d / 2)
        drawn("BinLabel", quad(-w * 0.38, w * 0.38, h * 0.12, h * 0.42), f, -0.002, 0.0064, "sb_paper", shapes=[("sb_ink", quad(-w * 0.38, w * 0.38, h * 0.12, h * 0.15))], b=0.0008)
        printed("BinText", label, 0.024, lambda u, v, q: f(u, h * 0.285 + v, 0.006 + q), "sb_ink")
        n, R = 6, []
        for j in range(n + 1):
            z = -d / 2 + t + (d - 2 * t) * j / n
            R.append([(-w / 2 + t + (w - 2 * t) * i / 8, h * 0.4 + h * 0.25 * j / n + 0.012 * N3((i, j, seed), 0.7, seed), z) for i in range(9)])
        o = obj_from("BinFill", skin(R, closed=False), [fill], sharp=20)
        if sum(q.normal.z for q in o.data.polygons) < 0:
            o.data.flip_normals()
        rnd = random.Random(seed)
        for i in range(5):
            x, z = rnd.uniform(-w / 2 + 0.035, w / 2 - 0.035), rnd.uniform(-d / 2 + 0.04, d / 2 - 0.05)
            y, a = h * 0.4 + h * 0.25 * (z + d / 2) / d + 0.004, rnd.uniform(0, 6)
            if label == "BOLTS":
                p, e = Vector((x, y, z)), Vector((math.cos(a) * 0.04, 0.016, math.sin(a) * 0.04))
                tb("Bolt", tuple(p), tuple(p + e), 0.005, fill, 6)
                tb("Bolt", tuple(p + e * 0.95), tuple(p + e * 1.2), 0.0105, fill, 6)
            else:
                with sub((x, y, z), yaw=a * 57, pitch=rnd.uniform(-35, 35)):
                    hoop("Nut", [(-0.005, 0.0075), (-0.005, 0.0155), (0.007, 0.0155), (0.007, 0.0075)], (0, 0, 0), "y", fill, 6)


def shelf_looted_b():
    at()
    X, Z, T = 0.846, 0.288, 0.0045
    Y = (0.14, 0.575, 0.995, 1.41)                             # the boards' tops
    # --- four posts of slotted angle -----------------------------------------------------------------------------------
    for sx in (-1, 1):
        for sz in (-1, 1):
            a, b = sorted((sx * X, sx * (X - 0.042)))
            mid = sx * (X - 0.022)
            hs = [("sb_hole", quad(mid - 0.0055, mid + 0.0055, y, y + 0.026)) for y in [0.05 + 0.073 * i for i in range(24)]]
            wr = [("sb_hole", blob(sx * (X - 0.02), 0.75 + 0.3 * sx, 0.011, 0.05, 4 + sx)), ("sl_rust", blob(mid, 0.0, 0.04, 0.03, 6 + sx))]
            drawn("Angle", quad(a, b, 0.0, 1.79), lambda u, v, w, sz=sz: (u, v, sz * (Z + w)), -T * 0.5, 0.0, "sb_fr", shapes=wr + hs, b=0.001)
            noback(bx("AngleCore", (mid, 0.895, sz * (Z - T * 0.7)), (0.0145, 0.8945, T * 0.3), "sb_fr"), (0, 0, sz))
            a, b = sorted((sz * (Z - T * 0.5 - 0.0002), sz * (Z - 0.042)))
            mid = sz * (Z - 0.022)
            hs = [("sb_hole", quad(mid - 0.0055, mid + 0.0055, y, y + 0.026)) for y in [0.05 + 0.073 * i for i in range(24)]]
            drawn("Angle", quad(a, b, 0.0, 1.79), lambda u, v, w, sx=sx: (sx * (X + w), v, u), -T * 0.5, 0.0, "sb_fr", shapes=hs, b=0.0)
            noback(bx("AngleCore", (sx * (X - T * 0.7), 0.895, mid), (T * 0.3, 0.8945, 0.0145), "sb_fr"), (sx, 0, 0))
            rb("PostFoot", min(sx * (X + 0.0057), sx * (X - 0.05)), max(sx * (X + 0.0057), sx * (X - 0.05)), 0.0, 0.008, min(sz * (Z + 0.007), sz * (Z - 0.05)), max(sz * (Z + 0.007), sz * (Z - 0.05)), 0.0, "sb_steel")
    # --- rails and boards ------------------------------------------------------------------------------------------------
    flat = lambda u, v, w: (-u, w, v)
    for i, y in enumerate(Y):
        for s in (-1, 1):
            loft_rings("Rail", [[(x, y + b, s * a) for (a, b) in ((Z - 0.006, -0.066), (Z - 0.006, -0.018), (Z - 0.01, -0.018), (Z - 0.01, -0.062), (Z - 0.034, -0.062), (Z - 0.034, -0.066))] for x in (-X + 0.006, X - 0.006)], "sb_fr", sharp=30)
            loft_rings("Rail", [[(s * a, y + b, z) for (a, b) in ((X - 0.006, -0.066), (X - 0.006, -0.018), (X - 0.01, -0.018), (X - 0.01, -0.062), (X - 0.034, -0.062), (X - 0.034, -0.066))] for z in (-Z + 0.011, Z - 0.011)], "sb_fr", sharp=30)
            for q in (-0.028, -0.052):
                tb("RailBolt", (s * (X - 0.022), y + q, -Z + 0.002), (s * (X - 0.022), y + q, -Z - 0.0085), 0.0095, "sb_st", 6)
        gr = grain(-0.26, 0.24, -0.78, 0.78, 9, 31 + i, "sb_gr", 0.006, 0.15, 0.5, flat=True)
        st = [[], [("sl_dust", circ(0.16, -0.14, 0.085, n=18)), ("sb_ply", circ(0.16, -0.14, 0.076, n=18))], [], []][i]
        drawn("Plywood", quad(-X + 0.013, X - 0.013, -Z + 0.0065, 0.262), lambda u, v, w, y=y: flat(u, v, y + w), -0.0172, 0.0, "sb_ply", shapes=gr + st, b=0.003, edge="sb_edge")
        noback(noback(bx("PlyBelow", (0, y - 0.0145, -0.0097), (X - 0.013, 0.003, 0.2717), "sb_edge"), (0, 1, 0)), (0, 0, -1))
    # --- a plywood back, crossed straps behind it ---------------------------------------------------------------------------
    gr = grain(-0.8, 0.8, 0.12, 1.7, 22, 9, "sb_backg", 0.007, 0.12, 0.4)
    drawn("BackPly", quad(-0.832, 0.832, 0.1, 1.74), FR(0.262), -0.005, 0.0, "sb_back", shapes=gr, b=0.003)
    drawn("BackPly", quad(-0.832, 0.832, 0.1, 1.74), lambda u, v, w: (u, v, 0.274 + w), -0.007, 0.0, "sb_back", b=0.003)
    text_mesh("Stencil", "PUT IT BACK", 0.085, lambda u, v, w: FR(0.262)(-0.13 + u, 1.25 + v, w), 0.0065, "sl_let", 0.02, res=1)
    for s in (-1, 1):
        a, b = Vector((-s * 0.826, 0.17, 0.0)), Vector((s * 0.826, 1.66, 0.0))
        n = Vector((-(b - a).y, (b - a).x, 0)).normalized() * 0.016
        z0 = 0.2905 if s > 0 else 0.296
        loft_rings("Strap", [[tuple(p + n * q + Vector((0, 0, z))) for (q, z) in ((-1, z0), (1, z0), (1, z0 + 0.004), (-1, z0 + 0.004))] for p in (a, b)], "sb_fr2", sharp=30)
    # --- bottom: hoses on edge, an extinguisher, a crate of couplings ----------------------------------------------------------
    y = Y[0]
    sb_hose((0.615, y, -0.12), 4.4, 0.036, 0.0262, "sb_hose", pitch=2)
    sb_hose((0.245, y, -0.08), 4.4, 0.036, 0.0252, "sb_hose2", yaw=-7, pitch=4)
    for u in (-0.43, -0.075):
        with sub((-u, y, -0.11)):
            drawn("Chock", [(-0.035, 0), (0.035, 0), (0.0, 0.032)], FR(0.0), -0.05, 0.03, "sb_wood", b=0.002, back=True)
    with sub((-0.085, y, -0.1), yaw=14):
        turned("Extinguisher", [(0.0, 0.05), (0.006, 0.058), (0.05, 0.058), (0.2, 0.058), (0.232, 0.05), (0.252, 0.03), (0.262, 0.02), (0.275, 0.02)], ["sb_blk", "sb_blk"] + ["sb_paint"] * 4 + ["sb_st"], 22)
        rb("ExtValve", -0.02, 0.02, 0.27, 0.296, -0.018, 0.022, 0.005, "sb_st")
        bx("ExtLever", (0, 0.309, 0.018), (0.008, 0.004, 0.047), "sb_blk", pitch=-10)
        bx("ExtLever", (0, 0.291, 0.04), (0.008, 0.004, 0.034), "sb_blk", pitch=14)
        sweep_tube("ExtHose", smooth_path([(-0.015, 0.283, 0.0), (-0.05, 0.28, -0.006), (-0.074, 0.23, -0.01), (-0.073, 0.12, -0.012), (-0.071, 0.07, -0.012)], 3), 0.0085, "sb_blk", 8)
        tb("ExtHorn", (-0.071, 0.085, -0.012), (-0.07, 0.02, -0.012), 0.0095, "sb_blk", 12, r1=0.018)
        lab = lambda u, v, w: (-(0.058 + w) * math.sin(u / 0.058), 0.13 + v, -(0.058 + w) * math.cos(u / 0.058))
        bands("ExtLabel", [[lab(u, v, w) for (v, w) in ((-0.045, -0.003), (-0.045, 0.0063), (0.045, 0.0063), (0.045, -0.003))] for u in [-0.044 + 0.011 * i for i in range(9)]], ["sb_paper"] * 8, sharp=50)
        printed("ExtText", "USUALLY", 0.0135, lambda u, v, w: lab(u, v + 0.018, 0.006 + w), "sb_paint2")
        printed("ExtText", "WORKS", 0.0165, lambda u, v, w: lab(u, v - 0.012, 0.006 + w), "sb_paint2")
    with sub((-0.5, y, -0.06), yaw=5):           # (no backs: the packing hides them)
        for (a, b, h) in ((0.0, 0.052, 0), (0.06, 0.112, 0), (0.12, 0.165, 0)):
            for s in (-1, 1):
                nails = [("sb_hole", circ(q * 0.215, (a + b) / 2, 0.004, n=6)) for q in (-1, 1)]
                drawn("CrateSlat", quad(-0.235, 0.235, a, b), lambda u, v, w, s=s: (s * -u, v, s * (-0.15 - w)), -0.012, 0.0, "sb_wood", shapes=grain(a + 0.006, b - 0.006, -0.2, 0.2, 2, int(a * 100) + s, "sb_backg", 0.004, 0.2, 0.5, flat=True) + (nails if s > 0 else []), b=0.002)
                rb("CrateSlat", min(s * 0.223, s * 0.234), max(s * 0.223, s * 0.234), a, b, -0.139, 0.139, 0.0, "sb_wood")
        rb("CratePacking", -0.222, 0.222, 0.0005, 0.098, -0.137, 0.137, 0.0, "sb_backg")
        for (x, z, yy, p, r, w) in ((-0.15, -0.07, 0.096, 0, 0, 10), (-0.04, -0.075, 0.13, 80, 0, 30), (0.07, -0.06, 0.096, 0, 0, 50), (0.165, -0.07, 0.11, 35, 20, 0), (-0.1, 0.05, 0.13, 70, 0, -60), (0.03, 0.05, 0.096, 0, 0, 15), (0.14, 0.05, 0.13, 85, 0, 100)):
            sb_coupling((x, yy, z), 0.038, pitch=p, roll=r, yaw=w)
        text_mesh("CrateText", "HEAVY", 0.032, lambda u, v, w: FR(-0.15)(u, 0.086 + v, w), 0.0065, "sb_blk", 0.0, res=1)
    # --- second: bins and three cans of red ------------------------------------------------------------------------------------
    y = Y[1]
    for k, (u, mk, lb, fill, yw) in enumerate(((-0.695, "sb_b1", "NUTS", "sb_st", 2), (-0.46, "sb_b2", "BOLTS", "sb_steel", -3), (-0.215, "sb_b3", "NUTS?", "sb_brass", 6))):
        sb_bin((-u, y, -0.1), 0.215, 0.2, 0.27, mk, lb, fill, 3 + k, yw)
    sb_paintcan((-0.37, y, -0.1), "sb_paint", "RED", yaw=6)
    sb_paintcan((-0.56, y, -0.12), "sb_paint2", "REDDER", drip=4, yaw=-8)
    sb_paintcan((-0.74, y, -0.06), "sb_paint", "RED 2", drip=2, yaw=-3)
    # --- third: where it all went wrong ------------------------------------------------------------------------------------------
    y = Y[2]
    with sub((-0.22, y + 0.081, 0.03), yaw=-68):
        with sub((0, 0, 0), pitch=-90):
            sb_paintcan((0, -0.08, 0), "sb_paint", "RED", lid=False, drip=0)
    pool = [(0.2, 0.02), (0.14, -0.02), (0.11, -0.1), (0.16, -0.16), (0.15, -0.22), (0.17, -0.283), (0.2, -0.283), (0.212, -0.25), (0.235, -0.24), (0.25, -0.283), (0.31, -0.283), (0.325, -0.24), (0.36, -0.22), (0.375, -0.283), (0.395, -0.283), (0.405, -0.2), (0.47, -0.16), (0.48, -0.09), (0.42, -0.03), (0.33, 0.01)]
    drawn("PaintPool", pool[::-1], lambda u, v, w: flat(u, v, y + w), -0.002, 0.0065, "sb_paint", b=0.003)
    for (u0, u1, ln) in ((0.17, 0.2, 0.1), (0.25, 0.31, 0.2), (0.375, 0.395, 0.07)):      # over the edge, down the rail
        c, h = (u0 + u1) / 2, (u1 - u0) / 2
        rows = [(y + 0.0062, 1.0, 0.0), (y + 0.001, 1.0, 0.0085), (y - 0.03, 0.8, 0.0085), (y - ln * 0.7, 0.62, 0.0085), (y - ln, 0.75, 0.0105), (y - ln - 0.014, 0.35, 0.006)]
        noback(loft_rings("PaintRun", [[(-(c + h * k * a), yy, -0.2815 - b * q) for (a, b) in ((1, -0.1), (0.75, 1), (-0.75, 1), (-1, -0.1))] for (yy, k, q) in rows], "sb_paint", sharp=60))
    with sub((-0.5, y + 0.0065, -0.12), yaw=62):                  # the brush, set in it for good
        loft_rings("BrushGrip", [[(a * w, 0.012 + b * t, z) for (a, b) in circ(0, 0, 1, n=8)] for (z, w, t) in ((-0.17, 0.007, 0.005), (-0.16, 0.011, 0.007), (-0.1, 0.009, 0.007), (-0.05, 0.02, 0.009))], "sb_b3", sharp=60)
        rb("BrushBand", -0.024, 0.024, 0.002, 0.021, -0.05, -0.015, 0.003, "sb_st")
        loft_rings("Bristles", [[(a * w, 0.011 + b * t, z) for (a, b) in rrect(-1, 1, -1, 1, 0.3, 2)] for (z, w, t) in ((-0.018, 0.022, 0.0085), (0.02, 0.026, 0.009), (0.045, 0.02, 0.004))], "sb_paint2", sharp=50)
    with sub((-0.685, y, 0.06), yaw=12):                          # a cone that has seen traffic
        loft_rings("ConeFoot", [[(a, b, c) for (a, c) in rrect(-0.1 + i, 0.1 - i, -0.1 + i, 0.1 - i, 0.02, 3)] for (b, i) in ((0.0, 0.004), (0.004, 0.0), (0.016, 0.0), (0.02, 0.005))], "sb_or", sharp=40)
        turned("Cone", [(0.015, 0.078), (0.03, 0.072), (0.11, 0.05), (0.18, 0.031), (0.255, 0.013), (0.262, 0.009), (0.2, 0.004)], ["sb_or", "sb_or", "sb_tin", "sb_or", "sb_or", "sb_blk"], 20, sharp=50, dent=lambda p: (p[0] + 0.25 * max(0.0, p[1] - 0.12), p[1], p[2]))
    with sub((0.6, y, -0.07), yaw=9):                             # the first aid tin
        rg = lambda i, yy: [(a, yy, c) for (a, c) in rrect(-0.17 + i, 0.17 - i, -0.095 + i, 0.095 - i, 0.03 - i * 0.5, 4)]
        bands("AidTin", [rg(0.006, 0.0), rg(0.0, 0.006), rg(0.0, 0.17), rg(0.005, 0.173), rg(0.005, 0.17), rg(0.007, 0.05)], ["sb_tin"] * 4 + ["sb_steel"], sharp=40)
        with sub((0, 0.176, 0.092), pitch=15):
            rl = lambda i, yy: [(a, yy, c - 0.095) for (a, c) in rrect(-0.172 + i, 0.172 - i, -0.097 + i, 0.097 - i, 0.031 - i * 0.5, 4)]
            bands("AidLid", [rl(0.005, 0.004), rl(0.003, 0.0), rl(0.0, 0.002), rl(0.0, 0.03), rl(0.004, 0.036), rl(0.012, 0.039)], ["sb_steel"] + ["sb_tin"] * 4, sharp=40)
        f = FR(-0.095)
        cr = [(0.015, 0.015), (0.015, 0.042), (-0.015, 0.042), (-0.015, 0.015), (-0.042, 0.015), (-0.042, -0.015), (-0.015, -0.015), (-0.015, -0.042), (0.015, -0.042), (0.015, -0.015), (0.042, -0.015), (0.042, 0.015)]
        drawn("AidCross", [(0.085 + a, 0.085 + b) for (a, b) in cr], f, -0.002, 0.0064, "sb_cross", b=0.001)
        text_mesh("AidText", "FIRST", 0.03, lambda u, v, w: f(-0.055 + u, 0.106 + v, w), 0.0065, "sb_cross", 0.02, res=1)
        text_mesh("AidText", "AID-ISH", 0.024, lambda u, v, w: f(-0.055 + u, 0.064 + v, w), 0.0065, "sb_cross", 0.02, res=1)
        W_ = [(0.164, -0.03), (0.176, -0.085), (0.174, -0.1005), (0.16, -0.103), (0.1, -0.1035), (0.02, -0.104), (0.0095, -0.108), (0.0075, -0.125), (0.0075, -0.2)]     # the bandage, over the rim and along the board
        bands("Bandage", [[(-0.142 + a * 0.0175, yy + b * 0.002 * (1 if i > 5 else 0), z - b * 0.002 * (0 if i > 5 else 1)) for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i, (yy, z) in enumerate(W_)], ["sb_paper"] * 8, sharp=50)
        with sub((-0.142, 0.0275, -0.212), roll=90):
            hoop("BandageRoll", [(-0.018, 0.009), (-0.018, 0.026), (0.018, 0.026), (0.018, 0.009)], (0, 0, 0), "y", "sb_paper", 16)
    # --- top: boots, rope, a helmet ------------------------------------------------------------------------------------------------
    y = Y[3]
    rubber_boot((0.68, y, -0.06), 8)
    rubber_boot((0.53, y, -0.03), -12)
    with sub((0.16, y, -0.04)):
        for i, (r, dx) in enumerate(((0.14, 0.0), (0.143, 0.005), (0.136, -0.005), (0.139, 0.004), (0.13, 0.0))):      # laid rope, coiled
            m, R = 28, []
            for k in range(m + 1):
                a = 2 * math.pi * k / m
                u, q = Vector((math.cos(a), 0, math.sin(a))), Vector((dx + r * math.cos(a), 0.0165 + i * 0.0285, r * math.sin(a)))
                R.append([tuple(q + u * (0.0165 * (1 + 0.05 * math.cos(3 * b - 10 * a)) * math.cos(b)) + Vector((0, 0.0165 * (1 + 0.05 * math.cos(3 * b - 10 * a)) * math.sin(b), 0))) for b in [2 * math.pi * j / 7 for j in range(7)]])
            weld(bands("Rope", R, ["sb_rope" if (k // 2 + i) % 5 else "sb_rope2" for k in range(m)], cap=(False, False), sharp=80))
        sweep_tube("RopeTie", smooth_path([(0.0, 0.001, -0.112), (0.0, 0.07, -0.108), (0.0, 0.148, -0.125), (0.0, 0.15, -0.148), (0.0, 0.08, -0.168), (0.0, 0.01, -0.162)], 3), 0.009, "sb_b1", 7)
        sweep_tube("RopeEnd", smooth_path([(-0.1, 0.07, -0.13), (-0.14, 0.04, -0.15), (-0.18, 0.018, -0.14), (-0.23, 0.0165, -0.15)], 3), 0.015, "sb_rope", 8)
    fire_helmet((-0.3, y, -0.03), -16, "wa_helm")
    sb_coupling((-0.53, y, -0.12), 0.042, yaw=20)
    sb_coupling((-0.62, y, -0.03), 0.042, yaw=70)
    sb_coupling((-0.64, y + 0.043, -0.16), 0.038, pitch=90, yaw=35)
    with sub((-0.765, y, -0.04)):                                 # the handbell from before the siren
        turned("Bell", [(0.0, 0.052), (0.004, 0.056), (0.02, 0.05), (0.05, 0.036), (0.085, 0.031), (0.1, 0.02), (0.106, 0.009)], ["sb_brass"] * 6, 20, sharp=60)
        turned("BellGrip", [(0.1, 0.008), (0.115, 0.012), (0.15, 0.0145), (0.185, 0.011), (0.2, 0.014), (0.21, 0.006)], ["sb_wood"] * 5, 12, sharp=60)
    # the tag on the bad board's rail
    f = FR(-0.283)
    drawn("RailSign", rrect(-0.44, -0.16, Y[2] - 0.062, Y[2] - 0.02, 0.006, 2), f, -0.001, 0.0065, "sb_b3", b=0.001)
    text_mesh("RailText", "KEEP TIDY", 0.026, lambda u, v, w: f(-0.3 + u, Y[2] - 0.041 + v, 0.006 + w), 0.0065, "sb_blk", 0.015, res=1)
    colbox(0, -0.85, 0.85, 0.0, 1.8, -0.3, 0.3)
