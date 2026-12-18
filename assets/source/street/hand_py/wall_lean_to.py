# wall_lean_to: a wood store. Sawn posts, a steep corrugated roof in three mismatched sheets, two bays of
# real split and round logs, the chopping block with its axe, a wheelbarrow loaded and abandoned, a
# shovel, a rake, a hand-painted sign. Roof too steep to stand on; the old collision.
COLORS.update(roles({"wl_w": "wood", "wl_d": "wood_dk", "wl_g": "stone_dk", "wl_bk": "wood_dk", "wl_bk2": "soil", "wl_cut": "cardboard", "wl_ring": "wood_lt", "wl_t1": "steel", "wl_t2": "denim", "wl_t3": "red_dk", "wl_st": "steel_dk",
                     "wl_ed": "steel_lt", "wl_red": "red_dk", "wl_gr": "green_deep", "wl_rub": "black", "wl_in": "iron", "wl_pap": "paper", "wl_haft": "wood_lt"}))


def wl_split(c, yaw, L, r, seed, turn=0.0):
    """A split quarter: bark on its round side, pale faces where the axe went through."""
    with sub(c, yaw=yaw, roll=turn):
        P = [(0.0, 0.0)] + [(r * (1 + 0.04 * math.sin(k * 2 + seed)) * math.cos(a), r * math.sin(a)) for k, a in enumerate([math.radians(20 + 100 * i / 6) for i in range(7)])]
        o = weld(loft_rings("Split", [[(x - 0.0, y - r * 0.5, z + 0.006 * math.sin(x * 60 + seed)) for (x, y) in P] for z in (-L / 2, 0, L / 2)], "wl_cut", sharp=35))
        R_, o_ = _XF[0]
        inv = R_.transposed()
        paint_rules(o, [("wl_bk", lambda p, n=None, *_a: 0.01 if False else (math.hypot((inv @ (p - o_)).x, (inv @ (p - o_)).y + r * 0.5) - r * 0.93), ["wl_cut"])])


def wall_lean_to():
    at()
    ZB, ZF = 0.55, -0.55
    P0, P1 = (0.80, ZF - 0.14), (2.47, ZB - 0.01)
    up = lambda z: P0[0] + (z - P0[1]) / (P1[1] - P0[1]) * (P1[0] - P0[0])     # the roof's height at z
    for x in (-1.42, 0.0, 1.42):
        board("StorePost", (x, 0.0, ZB - 0.07), (x, up(ZB - 0.07) - 0.1, ZB - 0.07), 0.09, 0.085, (0, 0, 1), "wl_w", "wl_g", x * 3 + 1, 0.0, r=0.008)
        board("StorePost", (x, 0.0, ZF + 0.06), (x, up(ZF + 0.06) - 0.1, ZF + 0.06), 0.09, 0.085, (0, 0, -1), "wl_w", "wl_g", x * 3 + 2, 0.0, r=0.008)
        a, b = Vector((x, up(ZF - 0.1) - 0.112, ZF - 0.1)), Vector((x, up(ZB - 0.02) - 0.112, ZB - 0.02))
        board("Rafter", tuple(a), tuple(b), 0.07, 0.075, (0, 0.55, -0.84), "wl_d", "wl_g", x * 5, -0.1)
    for z in (-0.5, -0.05, 0.42):
        board("Purlin", (-1.53, up(z) - 0.071, z), (1.53, up(z) - 0.071, z), 0.06, 0.04, (0, 0.596, -0.803), "wl_w", "wl_g", z * 9, 0.0)
    for (x0, x1, mk, off, sd, lv) in ((-1.59, -0.5, "wl_t1", 0.006, 2, 0.3), (0.46, 1.59, "wl_t3", 0.006, 5, 0.24), (-0.57, 0.53, "wl_t2", 0.028, 9, 0.34)):
        tin_sheet("Roof", x0, x1, P0, P1, mk, off, seed=sd, level=lv)
    nrm = Vector((0, 0.596, -0.803)) if False else Vector((0, (P1[1] - P0[1]), -(P1[0] - P0[0]))).normalized()
    for x in (-1.45, -1.07, -0.69, -0.35, 0.03, 0.35, 0.69, 1.07, 1.45):
        for z in (-0.5, -0.05, 0.42):
            h = 0.046 if abs(x) < 0.5 else 0.024
            p = Vector((x, up(z), z)) + nrm * (h - 0.012)
            hexbolt("RoofScrew", tuple(p), tuple(nrm), 0.013, "wl_st", 0.016)
    for k in range(5):
        y = 0.2 + k * 0.46
        board("BackRail", (-1.5, y, ZB - 0.0145), (1.5, y, ZB - 0.0145), 0.12, 0.022, (0, 0, 1), "wl_w", "wl_g", 30 + k, 0.05, nails=(0.08, 1.5, 2.92))
    for sx in (-1, 1):
        for k in range(5):
            y = 0.16 + k * 0.3
            z0 = max(ZF + 0.02, P0[1] + (y + 0.2 - P0[0]) / (P1[0] - P0[0]) * (P1[1] - P0[1]))
            board("SideSlat", (sx * 1.476, y, z0), (sx * 1.476, y, ZB - 0.03), 0.12, 0.022, (sx, 0, 0), "wl_w", "wl_g", 40 + k + sx, 0.05, nails=(0.05, ZB - 0.08 - z0))
    # --- the stack: rows shrink as the roof comes down
    r = random.Random(3)
    for (x0, top) in ((-1.34, 4), (0.08, 3)):
        for row in range(top):
            zf = ZF + 0.14 + 0.145 * row * 0.62 + (0.1 if row == top - 1 else 0.0)
            for k in range(6):
                x = x0 + 0.125 + k * 0.2 + (0.09 if row % 2 else 0.0)
                if x > x0 + 1.17 or (row == top - 1 and k in (1, 4)):
                    continue
                y = 0.094 + row * 0.165
                f = zf + r.uniform(0.0, 0.05)
                L = ZB - 0.1 - f - 0.019 * ((k * 2 + row * 3 + (2 if x0 > 0 else 0)) % 5)
                if (k + row * 2 + int(x0 > 0)) % 3 == 1:
                    wl_split((x, y + 0.006, f + L / 2), r.uniform(-2, 2), L, 0.165, k + row * 5, r.uniform(-30, 30) + 180 * (k % 2))
                    wl_split((x, y - 0.006, f + L / 2 + 0.02), r.uniform(-2, 2), L, 0.15, k + row * 7, r.uniform(-30, 30) + 180 * ((k + 1) % 2))
                else:
                    log3("Log", (x, y, f + L / 2), r.uniform(-1.5, 1.5), L, r.uniform(0.09, 0.099), k + row * 6, "wl_bk" if (k + row) % 3 else "wl_bk2", "wl_cut", "wl_ring")
    for (x, z, yw, sd) in ((0.95, -0.98, 30, 1), (0.48, -1.24, -50, 2), (1.3, -1.36, 80, 3)):
        log3("Log", (x, 0.088, z), yw, 0.44, 0.088, sd, "wl_bk", "wl_cut", "wl_ring")
    wl_split((-0.06, 0.075, -1.52), 40, 0.4, 0.15, 4, 10)
    wl_split((-0.98, 0.075, -1.3), -20, 0.4, 0.15, 5, 170)
    for k in range(9):
        a = r.uniform(0, 6.28)
        q = r.uniform(0.3, 0.46)
        with sub((-0.5 + q * math.cos(a), 0.0, -1.2 + q * math.sin(a)), yaw=r.uniform(0, 360)):
            rb("Chip", -0.035, 0.035, 0.0, 0.009, -0.014, 0.014, 0.002, "wl_cut")
    # --- the chopping block and the axe left in it
    def blk(p, i=0, k=0):
        a = math.atan2(p[2], p[0])
        f = 1 + 0.05 * math.sin(a * 3) + 0.05 * N3((math.cos(a) * 3, p[1] * 3, math.sin(a) * 3), 1.0, 2) + 0.12 * max(0.0, 1 - p[1] / 0.12) * (0.5 + 0.5 * math.sin(a * 5))
        return (p[0] * f, p[1], p[2] * f)
    revolve("ChopBlock", [(0.0, 0.0), (0.0, 0.215), (0.1, 0.212), (0.25, 0.21), (0.412, 0.208), (0.42, 0.2), (0.42, 0.0)], (-0.5, 0, -1.2), "y", "wl_bk", 34, deform=blk)
    revolve("ChopTop", [(0.415, 0.0), (0.415, 0.186), (0.4275, 0.184), (0.4275, 0.0)], (-0.5, 0, -1.2), "y", "wl_cut", 34, deform=blk)
    for q in (0.06, 0.115):
        hoop("ChopRing", [(0.427, q), (0.427, q + 0.011), (0.4345, q + 0.011), (0.4345, q)], (-0.5, 0, -1.2), "y", "wl_ring", 34)
    with sub((-0.5, 0.418, -1.2), yaw=24, roll=-34):
        def hd(u, w, h0, h1):
            return [(u, h0, -w), (u, h0, w), (u, h1, w), (u, h1, -w)]
        # blade down into the wood: local -y is the cutting edge, local x runs along the haft's plane
        weld(loft_rings("AxeHead", [[(x, y, s * w) for (x, s) in ((a, -1), (b, -1), (b, 1), (a, 1))] for (y, a, b, w) in ((-0.03, -0.062, 0.062, 0.002), (0.005, -0.056, 0.056, 0.0085))], "wl_ed", sharp=30))
        weld(loft_rings("AxeHead", [[(x, y, s * w) for (x, s) in ((a, -1), (b, -1), (b, 1), (a, 1))] for (y, a, b, w) in ((0.004, -0.063, 0.063, 0.0145), (0.06, -0.036, 0.034, 0.018), (0.1, -0.034, 0.032, 0.024), (0.15, -0.034, 0.032, 0.024))], "wl_red", sharp=30))
        hf = smooth_path([(-0.045, 0.118, 0.0), (0.12, 0.122, 0.0), (0.4, 0.105, 0.0), (0.6, 0.118, 0.0), (0.7, 0.095, 0.0)], 4)
        R = []
        for i, p in enumerate(hf):
            w = 0.0185 + (0.006 if i > len(hf) - 3 else 0)
            R.append([(p[0], p[1] + w * math.cos(t), 0.0115 * math.sin(t)) for t in [2 * math.pi * q / 14 for q in range(14)]])
        loft_rings("AxeHaft", R, "wl_haft", sharp=60)
    # --- the sign
    with sub((-0.62, 0.0, 0.0)):
        z = ZF + 0.02
        board("SignBoard", (-0.36, 0.62, ZF + 0.0065), (0.36, 0.645, ZF + 0.0065), 0.2, 0.02, (0, 0, -1), "wl_w", "wl_g", 77, -0.2, nails=(0.04, 0.68))
        text_mesh("SignText", "FIREWOOD", 0.085, lambda u, v, w: (-u, 0.668 + v - u * 0.034, ZF - 0.0035 - w), 0.0065, "wl_pap", bold=0.03, res=3)
        text_mesh("SignText", "NOT FOR FIRES", 0.045, lambda u, v, w: (-u, 0.59 + v - u * 0.034, ZF - 0.0035 - w), 0.0065, "wl_red", bold=0.03, res=3)
        for x in (-0.3, 0.3):
            rb("SignBatten", x - 0.02, x + 0.02, 0.56, up(ZF + 0.03) - 0.05, ZF + 0.0165, ZF + 0.04, 0.003, "wl_d")
    # --- shovel and rake on the west end
    a, b = Vector((-1.74, 0.24, 0.08)), Vector((-1.505, 1.28, 0.2))
    d = (b - a).normalized()
    tb("ShovelHaft", tuple(a), tuple(b), 0.0155, "wl_haft", 14)
    with sub(tuple(a), roll=-13):
        weld(loft_rings("ShovelBlade", [[(0.012 * (1 - s * s) * 2 + q * 0.0035, y, 0.02 * 0 + w * s) for (s, q) in ((-1, -1), (-0.5, -1), (0, -1), (0.5, -1), (1, -1), (1, 1), (0.5, 1), (0, 1), (-0.5, 1), (-1, 1))] for (y, w) in ((0.03, 0.02), (0.015, 0.09), (-0.12, 0.098), (-0.2, 0.07), (-0.235, 0.015))], "wl_st", sharp=50))
        tb("ShovelSocket", (0.005, -0.03, 0), (0.0, 0.14, 0), 0.0205, "wl_st", 16)
    tb("RakeHaft", (-1.735, 0.06, -0.26), (-1.505, 1.24, -0.16), 0.0135, "wl_haft", 14)
    rb("RakeHead", -1.752, -1.727, 0.042, 0.066, -0.46, -0.06, 0.004, "wl_st")
    for k in range(10):
        z = -0.45 + k * 0.0422
        sweep_tube("RakeTine", [(-1.74, 0.052, z), (-1.775, 0.048, z), (-1.79, 0.008, z)], 0.0048, "wl_st", 8)
    # --- the wheelbarrow and its load
    with sub((2.05, 0.0, 0.1)):
        o = loft_rings("BarrowTray", [[(x, y, z + dz) for (x, z) in rrect(-w, w, -d_, d_, rr, 5)] for (y, w, d_, rr, dz) in ((0.3, 0.17, 0.25, 0.05, 0.04), (0.315, 0.19, 0.27, 0.06, 0.04), (0.55, 0.3, 0.42, 0.09, 0.0), (0.56, 0.316, 0.436, 0.1, 0.0), (0.572, 0.312, 0.432, 0.1, 0.0), (0.566, 0.29, 0.41, 0.085, 0.0), (0.33, 0.18, 0.26, 0.055, 0.04), (0.325, 0.16, 0.24, 0.05, 0.04))], "wl_gr", sharp=50)
        rust_on(o, "wl_gr", 7, 0.25, k=4.0)
        revolve("BarrowTire", [(-0.035, 0.14), (-0.042, 0.165), (-0.03, 0.192), (0.0, 0.2), (0.03, 0.192), (0.042, 0.165), (0.035, 0.14), (0.0, 0.135), (-0.035, 0.14)], (0, 0.2, -0.6), "x", "wl_rub", 40) if False else hoop("BarrowTire", [(-0.035, 0.145), (-0.042, 0.165), (-0.03, 0.192), (0.0, 0.2), (0.03, 0.192), (0.042, 0.165), (0.035, 0.145)], (0, 0.2, -0.6), "x", "wl_rub", 40)
        hoop("BarrowRim", [(-0.022, 0.13), (-0.022, 0.15), (0.022, 0.15), (0.022, 0.13)], (0, 0.2, -0.6), "x", "wl_red", 40)
        for k in range(6):
            t = k * math.pi / 3
            tb("BarrowSpoke", (0, 0.2, -0.6), (0, 0.2 + 0.138 * math.sin(t), -0.6 + 0.138 * math.cos(t)), 0.0075, "wl_red", 10)
        tb("BarrowHub", (-0.045, 0.2, -0.6), (0.045, 0.2, -0.6), 0.028, "wl_red", 18)
        tb("BarrowAxle", (-0.1, 0.2, -0.6), (0.1, 0.2, -0.6), 0.01, "wl_st", 12)
        for sx in (-1, 1):
            sweep_tube("BarrowFrame", smooth_path([(sx * 0.09, 0.2, -0.62), (sx * 0.1, 0.225, -0.45), (sx * 0.15, 0.285, -0.2), (sx * 0.2, 0.29, 0.25), (sx * 0.26, 0.36, 0.6), (sx * 0.28, 0.44, 0.86)], 4), 0.0155, "wl_st", 12)
            tb("BarrowGrip", (sx * 0.276, 0.425, 0.81), (sx * 0.29, 0.475, 0.97), 0.0228, "wl_rub", 14)
            sweep_tube("BarrowLeg", [(sx * 0.19, 0.29, 0.1), (sx * 0.225, 0.02, 0.22), (sx * 0.225, 0.0115, 0.3), (sx * 0.215, 0.03, 0.36), (sx * 0.205, 0.295, 0.38)], 0.0115, "wl_st", 10)
        for (x, y, z, yw, sd) in ((-0.1, 0.415, 0.02, 2, 1), (0.1, 0.42, 0.04, -3, 2), (-0.13, 0.57, 0.0, 5, 3), (0.06, 0.585, 0.02, -8, 4), (-0.01, 0.71, -0.02, 10, 5)):
            log3("Log", (x, y, z), yw, 0.46, 0.085, sd, "wl_bk" if sd % 2 else "wl_bk2", "wl_cut", "wl_ring")
    # --- the folded tarp in the half-empty bay, the paraffin can out front
    for k in range(3):
        with sub((1.16, 0.518 + 0.03 * k, 0.16), yaw=4 - 5 * k):
            rb("Tarp", -0.17, 0.17, 0.0, 0.03, -0.24, 0.24, 0.013, "wl_gr")
    with sub((0.2, 0, -0.86), yaw=20):
        revolve("ParaffinCan", [(0.0, 0.0), (0.0, 0.094), (0.006, 0.1), (0.014, 0.096), (0.235, 0.096), (0.243, 0.1), (0.25, 0.094), (0.275, 0.04), (0.28, 0.03), (0.31, 0.028), (0.31, 0.0)], (0, 0, 0), "y", "wl_red", 36)
        tb("CanCap", (0, 0.305, 0), (0, 0.33, 0), 0.034, "wl_st", 20)
        sweep_tube("CanGrip", smooth_path([(-0.08, 0.255, 0), (-0.085, 0.33, 0), (0.0, 0.375, 0), (0.085, 0.33, 0), (0.08, 0.255, 0)], 4), 0.0058, "wl_st", 10)
        rb("CanLabel", -0.05, 0.05, 0.08, 0.17, -0.1025, -0.07, 0.002, "wl_pap")
        text_mesh("CanText", "SPICY", 0.028, lambda u, v, w: (-u, 0.135 + v, -0.1025 - w), 0.0065, "wl_red", bold=0.04, res=2)
        text_mesh("CanText", "WATER", 0.026, lambda u, v, w: (-u, 0.1 + v, -0.1025 - w), 0.0065, "wl_red", bold=0.04, res=2)
    for (x, z, h, k) in ((-1.85, -0.5, 0.4, 1), (1.7, 0.5, 0.42, 2), (0.6, -0.72, 0.32, 3), (-1.62, 0.45, 0.4, 4)):
        weeds((x, 0.0, z), 7, h, 8420 + k)
    col_parts([[(x, y, z) for x in (-1.5, 1.5) for (y, z) in ((0.0, ZF - 0.14), (0.79, ZF - 0.14), (0.0, ZB), (2.47, ZB))],
               box_pts(-0.74, -0.26, 0.0, 0.44, -1.44, -0.96), box_pts(1.72, 2.38, 0.0, 0.3, -0.72, 0.56) + [(2.05, 0.78, -0.5), (2.05, 0.78, 0.4)]])
