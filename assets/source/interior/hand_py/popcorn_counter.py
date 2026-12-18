# popcorn_counter: the cinema's candy stand: a bowed front of red and cream staves between brass rails,
# a glass candy case let into it, a marble top, and the red and brass popcorn cart of a machine with
# its kettle tipped. Boxes our own: CHOC ROCKS, GOO GOBS, SOUR FACE. Front to -z; the marquee glows.
exec(open(ROOT + "assets/source/interior/hand_py/theater_seats.py", encoding="utf-8").read())      # popcorn and tubs
COLORS.update(roles({"pc_r": "red", "pc_rd": "red_dk", "pc_c": "wall_cream", "pc_br": "brass", "pc_m": "stone", "pc_mv": "stone_dk", "pc_k": "black", "pc_w": "wood_dk", "pc_st": "steel_lt", "pc_sd": "steel", "pc_pa": "paper",
                     "pc_in": "white", "pc_bl": "navy", "pc_gr": "green", "pc_or": "orange", "pc_pu": "purple", "pc_ye": "amber", "pc_pk": "pink", "pc_cu": "copper"}))


def pc_box(c, w, h, d, mk, name, ink, yaw=0.0, pitch=0.0, roll=0.0, sz=0.026):
    """A candy box with its name across the front."""
    with sub(c, yaw=yaw, pitch=pitch, roll=roll):
        rb("CandyBox", -w, w, 0.0, h, -d, d, 0.002, mk)
        rb("CandyBand", -w + 0.006, w - 0.006, h * 0.3, h * 0.74, -d - 0.0065, -d + 0.003, 0.0, ink)
        text_mesh("CandyName", name, sz, lambda u, v, t: (-u, h * 0.52 + v, -d - 0.0063 - t), 0.0062, mk if ink != "pc_pa" else "pc_k", bold=0.03)


def popcorn_counter():
    at()
    # --- body: kick, a frame, a stave front with a candy case left of the middle ------------------------------------------------
    o = rb("Kick", -0.94, 0.94, 0.0, 0.11, -0.31, 0.34, 0.006, "pc_k")
    CX0, CX1, CY0, CY1 = 0.1, 0.84, 0.34, 0.83               # the candy case (customer's left is +x)
    n = 40
    X0, X1 = -0.965, 0.965
    for k in range(24):                                        # bowed staves, each one real
        a, b = X0 + (X1 - X0) * k / 24, X0 + (X1 - X0) * (k + 1) / 24
        inside = a > CX0 - 0.03 and b < CX1 + 0.03
        spans = [(0.1, CY0 - 0.02), (CY1 + 0.02, 0.945)] if inside else [(0.1, 0.945)]
        for (y0, y1) in spans:
            if (k, y0) == (3, 0.1):
                y0 = 0.31                                      # kicked in: the bottom of this one is gone
            m, hw = (a + b) / 2, (b - a) / 2 - 0.0012
            rr = []
            for y in ((y0, y1) if y1 - y0 < 0.15 else (y0, y0 + (y1 - y0) * 0.5, y1)):
                rr.append([(m + u, y, z) for (u, z) in ((-hw, -0.33), (-hw, -0.35), (-hw * 0.72, -0.3595), (0.0, -0.3625), (hw * 0.72, -0.3595), (hw, -0.35), (hw, -0.33))][::-1])
            o = obj_from("Stave", skin(rr, closed=True, cap0=True, cap1=True), ["pc_r" if k % 2 else "pc_c"], sharp=50)
            if k % 2 == 0 or k in (3, 9, 17):
                rust_on(o, "pc_r" if k % 2 else "pc_c", 20 + k, 0.42, low=0.12, stain="wood_lt", rust="wood_dk", L=0.12)
    tb("Splinter", (X0 + 1.93 * 3.5 / 24 - 0.02, 0.32, -0.345), (X0 + 1.93 * 3.5 / 24 - 0.022, 0.27, -0.345), 0.012, "pc_w", 5, r1=0.002)
    tb("Splinter", (X0 + 1.93 * 3.5 / 24 + 0.02, 0.32, -0.345), (X0 + 1.93 * 3.5 / 24 + 0.018, 0.285, -0.345), 0.012, "pc_w", 5, r1=0.002)
    for (x0, x1, y0, y1) in ((-0.95, CX0 - 0.01, 0.108, 0.936), (CX0 - 0.028, 0.95, CY1 + 0.012, 0.936), (CX0 - 0.028, 0.95, 0.108, CY0 - 0.012), (CX1 + 0.015, 0.95, CY0 - 0.012, CY1 + 0.012)):
        rb("Backing", x0, x1, y0, y1, -0.342, -0.3, 0.0, "pc_w")
    for s in (-1, 1):
        o = rb("SidePanel", min(s * 0.94, s * 0.97), max(s * 0.94, s * 0.97), 0.1, 0.945, -0.335, 0.36, 0.003, "pc_rd")
        rust_on(o, "pc_rd", 60 + s, 0.36, low=0.12, stain="wood_dk", rust="wood", L=0.14)
        for (a, b, c_, d) in ((-0.29, 0.3, 0.2, 0.22), (-0.29, 0.3, 0.83, 0.85), (-0.29, -0.27, 0.2, 0.85), (0.28, 0.3, 0.2, 0.85)):
            rb("SideTrim", min(s * 0.965, s * 0.9785), max(s * 0.965, s * 0.9785), c_, d, a, b, 0.002, "pc_br")
    rb("BackPanel", -0.942, 0.942, 0.1, 0.945, 0.335, 0.357, 0.002, "pc_w")
    for (y, r_) in ((0.135, 0.016), (0.915, 0.016)):            # brass rails with their stand-offs
        P_ = [(-0.975, y, -0.22), (-0.982, y, -0.34), (-0.955, y, -0.385)] + [(x, y, -0.389) for x in (-0.6, -0.2, 0.2, 0.6)] + [(0.955, y, -0.385), (0.982, y, -0.34), (0.975, y, -0.22)]
        sweep_tube("FrontRail", smooth_path(P_, 3), r_ * 0.75, "pc_br", 12)
        for x in (-0.82, -0.3, 0.02, 0.9):
            tb("RailPost", (x, y, -0.35), (x, y, -0.385), 0.0075, "pc_br", 10)
            tb("RailRose", (x, y, -0.352), (x, y, -0.3665), 0.0165, "pc_br", 16)
    # --- the candy case -----------------------------------------------------------------------------------------------------------------
    for (x0, x1, y0, y1) in ((CX0 - 0.022, CX1 + 0.022, CY0 - 0.022, CY0 - 0.002), (CX0 - 0.022, CX1 + 0.022, CY1 + 0.002, CY1 + 0.022), (CX0 - 0.022, CX0 + 0.004, CY0 + 0.002, CY1 - 0.002), (CX1 - 0.004, CX1 + 0.022, CY0 + 0.002, CY1 - 0.002)):
        rb("CaseFrame", x0, x1, y0, y1, -0.3715, -0.318, 0.003, "pc_br")
    rb("CaseBack", CX0 - 0.01, CX1 + 0.01, CY0 - 0.01, CY1 + 0.01, -0.06, -0.04, 0.0, "pc_in")
    rb("CaseFloor", CX0 - 0.01, CX1 + 0.01, CY0 - 0.013, CY0 + 0.0045, -0.329, -0.05, 0.0, "pc_in")
    rb("CaseRoof", CX0 - 0.01, CX1 + 0.01, CY1 - 0.0045, CY1 + 0.013, -0.329, -0.05, 0.0, "pc_in")
    for (x0, x1) in ((CX0 - 0.015, CX0 + 0.0045), (CX1 - 0.0045, CX1 + 0.015)):
        rb("CaseSide", x0, x1, CY0, CY1, -0.321, -0.05, 0.0, "pc_in")
    tb("CaseTube", (CX0 + 0.05, CY1 - 0.026, -0.29), (CX1 - 0.05, CY1 - 0.026, -0.29), 0.0115, "ad_glow", 14)
    for x in (CX0 + 0.034, CX1 - 0.034):
        rb("TubeClip", x - 0.02, x + 0.02, CY1 - 0.041, CY1 - 0.002, -0.304, -0.276, 0.003, "pc_sd")
    rb("CaseShelf", CX0 + 0.002, CX1 - 0.002, 0.575, 0.585, -0.27, -0.055, 0.001, "pc_st")
    rb("CaseGlass", CX0, CX1, CY0, CY1, -0.3475, -0.3425, 0.0, "city_glass")
    kinds = (("pc_bl", "CHOC ROCKS", "pc_ye"), ("pc_gr", "GOO GOBS", "pc_pa"), ("pc_pu", "SOUR FACE", "pc_ye"), ("pc_or", "NUT BUDGET", "pc_pa"))
    for (j, y) in enumerate((CY0 + 0.0045, 0.585)):
        for i in range(4):
            x = CX0 + 0.105 + 0.178 * i
            mk, nm, ink = kinds[(i + j * 2) % 4]
            if (i, j) in ((1, 1),):
                continue                                       # sold out
            for q in range(2 if (i + j) % 3 else 1):
                pc_box((x + 0.006 * q, y, -0.215 + 0.052 * q), 0.07, 0.125, 0.02, mk, nm, ink, yaw=(4, -6, 9, -2)[i] * (1 - q), sz=0.019)
    pc_box((CX0 + 0.29, 0.6065, -0.17), 0.07, 0.125, 0.02, "pc_bl", "CHOC ROCKS", "pc_ye", yaw=24, pitch=88, sz=0.019)
    # --- marble top, chipped at one corner ------------------------------------------------------------------------------------------------
    chip = [(-1.0, -0.39), (-0.99, -0.4), (0.86, -0.4), (0.885, -0.378), (0.915, -0.37), (0.935, -0.34), (0.97, -0.33), (1.0, -0.3), (1.0, 0.39), (0.99, 0.4), (-0.99, 0.4), (-1.0, 0.39)]
    cx, cz = 0.0, 0.0
    rr = []
    for (y, k) in ((0.94, 0.996), (0.944, 1.0), (0.992, 1.0), (1.0, 0.993)):
        rr.append([(x * (1 - (1 - k) * 0.6), y, z * k) for (x, z) in chip])
    o = obj_from("Top", skin(rr, closed=True, cap0=True, cap1=True), ["pc_m"], sharp=35)
    densify(o, 0.09)
    fine(o, lambda p: abs(N3((p.x * 1.6 + 3, 2.0, p.z * 2.2), 1.6, 9)) - 0.03, 0.035, 0.03)
    paint_rules(o, [("pc_mv", lambda p, n: 0.03 - abs(N3((p.x * 1.6 + 3, 2.0, p.z * 2.2), 1.6, 9)), ["pc_m"])])
    # --- the popcorn machine ------------------------------------------------------------------------------------------------------------------
    X = -0.42
    Z = 0.02
    for (y0, y1, hx, hz, r_, mk) in ((1.0, 1.018, 0.35, 0.3, 0.02, "pc_br"), (1.018, 1.115, 0.335, 0.285, 0.015, "pc_r"), (1.115, 1.13, 0.345, 0.295, 0.02, "pc_br")):
        rr = [[(X + x, y, Z + z) for (x, z) in dense_rrect(-hx + g, hx - g, -hz + g, hz - g, r_, 4, 4, 4)] for (y, g) in ((y0 - 0.002, 0.004), (y0 + 0.003, 0.0), (y1 - 0.003, 0.0), (y1, 0.004))]
        o = loft_rings("MachineBase", rr, mk, sharp=40)
        if mk == "pc_r":
            rust_on(o, mk, 77, 0.36, stain="pc_rd", rust="wood_dk", L=0.09)
    rb("ServeDrawer", X - 0.24, X + 0.24, 1.033, 1.1, -0.2815, -0.26, 0.004, "pc_rd")
    tb("DrawerPull", (X - 0.06, 1.067, -0.3), (X + 0.06, 1.067, -0.3), 0.0065, "pc_br", 10)
    for s in (-1, 1):
        tb("DrawerPullFoot", (X + s * 0.05, 1.067, -0.275), (X + s * 0.05, 1.067, -0.3), 0.0055, "pc_br", 8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            q = (X + sx * 0.315, 0, Z + sz * 0.265)
            revolve("MachinePost", [(1.128, 0.0), (1.128, 0.02), (1.142, 0.02), (1.15, 0.0125), (1.35, 0.0125), (1.36, 0.0165), (1.372, 0.0165), (1.382, 0.0125), (1.6, 0.0125), (1.612, 0.02), (1.626, 0.02), (1.626, 0.0)], q, "y", "pc_br", 14)
    for (x0, x1, z0, z1) in ((X - 0.3, X + 0.3, Z - 0.268, Z - 0.262), (X - 0.318, X - 0.312, Z - 0.25, Z + 0.25), (X + 0.312, X + 0.318, Z - 0.25, Z + 0.25)):
        rb("MachineGlass", x0, x1, 1.128, 1.62, z0, z1, 0.0, "city_glass")
    for s in (-1, 1):                                            # service side: one door open a crack, one gone
        if s < 0:
            with sub((X - 0.3, 0, Z + 0.265), yaw=-16):
                rb("MachineGlass", 0.0, 0.29, 1.135, 1.612, -0.003, 0.003, 0.0, "city_glass")
                tb("DoorKnob", (0.268, 1.37, 0.0), (0.268, 1.37, 0.026), 0.009, "pc_br", 12)
    roof = [(1.624, 0.36, 0.31, 0.03), (1.63, 0.368, 0.318, 0.035), (1.655, 0.368, 0.318, 0.035), (1.664, 0.35, 0.3, 0.035), (1.69, 0.315, 0.262, 0.05), (1.705, 0.27, 0.215, 0.06)]
    o = loft_rings("MachineRoof", [[(X + x, y, Z + z) for (x, z) in dense_rrect(-hx, hx, -hz, hz, r_, 5, 5, 5)] for (y, hx, hz, r_) in roof], "pc_r", sharp=40)
    rust_on(o, "pc_r", 81, 0.34, stain="pc_rd", rust="wood_dk", L=0.09)
    P_ = [(X + x, 1.642, Z + z) for (x, z) in dense_rrect(-0.369, 0.369, -0.319, 0.319, 0.035, 5, 2, 2)]
    sweep_tube("RoofBand", P_, 0.0075, "pc_br", 8, closed=True)
    # marquee: a lit cream panel in a brass frame with a ring of bulbs
    rr = []
    def arch(hw, y0, y1, g, n=14):
        out = [(-hw + g, y0 + g), (hw - g, y0 + g)]
        for i in range(n + 1):
            a = math.pi * i / n
            out.append(((hw - g) * math.cos(a), y1 - g - 0.07 + (0.07) * math.sin(a)))
        return out
    slab("MarqueeCase", arch(0.3, 1.7, 1.885, 0.0), lambda u, v, t: (X + u, v, Z - 0.02 + t), -0.028, 0.028, "pc_br")
    slab("MarqueeLit", arch(0.3, 1.7, 1.885, 0.026), lambda u, v, t: (X - u, v, Z - 0.0475 - t), -0.004, 0.0065, "ad_glow")
    text_mesh("MarqueeText", "POPCORN", 0.081, lambda u, v, t: (X - u, 1.785 + v, Z - 0.054 - t), 0.0065, "pc_rd", bold=0.03)
    A = arch(0.3, 1.7, 1.885, 0.0125, 22)
    L_ = [0.0]
    for i in range(1, len(A) + 1):
        L_.append(L_[-1] + math.dist(A[i - 1], A[i % len(A)]))
    for k in range(24):
        d = L_[-1] * k / 24
        i = max(j for j in range(len(L_)) if L_[j] <= d + 1e-9)
        f = (d - L_[i]) / max(1e-9, L_[min(i + 1, len(L_) - 1)] - L_[i])
        u = A[i % len(A)][0] + (A[(i + 1) % len(A)][0] - A[i % len(A)][0]) * f
        v = A[i % len(A)][1] + (A[(i + 1) % len(A)][1] - A[i % len(A)][1]) * f
        dead = k in (4, 5, 13, 19)
        ball3("MarqueeBulb", (X - u, v, Z - 0.0545), 0.0088, "pc_mv" if dead else "flood", 10, 1.0, rings=5)
    # kettle: copper pot tipped on its yoke, steam hood pipe, lamp over the heap
    tb("KettleBar", (X - 0.3, 1.52, Z + 0.03), (X + 0.3, 1.52, Z + 0.03), 0.0085, "pc_sd", 10)
    for s in (-1, 1):
        tb("KettleHanger", (X + s * 0.13, 1.52, Z + 0.03), (X + s * 0.13, 1.63, Z + 0.03), 0.0075, "pc_sd", 10)
    with sub((X, 1.5, Z + 0.03), pitch=24):
        revolve("Kettle", [(-0.085, 0.0), (-0.085, 0.07), (-0.075, 0.095), (-0.04, 0.112), (0.03, 0.115), (0.036, 0.122), (0.042, 0.122), (0.042, 0.107), (0.03, 0.104), (-0.04, 0.1), (-0.07, 0.07), (-0.073, 0.0)], (0, 0, 0), "y", "pc_cu", 32)
        tb("KettleHandle", (0.1, -0.02, 0.05), (0.15, -0.015, 0.15), 0.0075, "pc_k", 10)
    tb("LampStem", (X + 0.2, 1.63, Z - 0.1), (X + 0.2, 1.59, Z - 0.1), 0.008, "pc_sd", 10)
    revolve("LampCup", [(1.595, 0.0), (1.595, 0.02), (1.575, 0.036), (1.555, 0.042), (1.555, 0.038), (1.573, 0.032), (1.588, 0.0)], (X + 0.2, 0, Z - 0.1), "y", "pc_st", 22)
    ball3("LampBulb", (X + 0.2, 1.563, Z - 0.1), 0.0175, "flood", 14, 1.0, rings=7)
    # what is left of the last batch: a drift in one corner
    R = rng(5)
    hp = lambda x, z: 1.145 + 0.16 * math.exp(-(((x + 0.16) / 0.17) ** 2 + ((z - 0.08) / 0.16) ** 2)) + 0.07 * math.exp(-(((x - 0.14) / 0.14) ** 2 + ((z + 0.1) / 0.12) ** 2))
    rr = []
    for j in range(13):
        rr.append([(X - 0.3 + 0.6 * i / 14, hp(-0.3 + 0.6 * i / 14, -0.25 + 0.5 * j / 12) - 0.006 + R.uniform(-0.003, 0.003), Z - 0.25 + 0.5 * j / 12) for i in range(15)])
    bm = skin(rr, closed=False)
    o = obj_from("Heap", bm, ["ts_pop2"], sharp=180)
    thicken(o, 0.004)
    for k in range(120):
        a, b = R.gauss(-0.14, 0.11), R.gauss(0.05, 0.1)
        if k % 4 == 0:
            a, b = R.uniform(-0.28, 0.28), R.uniform(-0.23, 0.23)
        a, b = max(-0.285, min(0.285, a)), max(-0.235, min(0.235, b))
        ts_popcorn((X + a, hp(a, b) + 0.002, Z + b), 300 + k, 0.0135)
    tb("ScoopHandle", (X + 0.11, 1.27, Z - 0.02), (X + 0.19, 1.38, Z + 0.03), 0.009, "pc_w", 10)
    with sub((X + 0.09, 1.235, Z - 0.035), yaw=-58, pitch=48):
        rr = [[(0.04 * math.cos(a), 0.028 * math.sin(a), z) for a in [math.pi + math.pi * i / 12 for i in range(13)]] for z in (-0.07, 0.0, 0.05)]
        o = obj_from("Scoop", skin(rr, closed=False), ["pc_st"], sharp=60)
        thicken(o, 0.0035)
    # --- on the counter: tub stacks, a bell, a till tape, a spill, a napkin box ---------------------------------------------------------------------
    for (x, z, n) in ((0.16, 0.17, 4), (0.385, 0.2, 3)):
        for i in range(n):
            ts_tub((x + 0.003 * (i % 2), 0.9995 + 0.043 * i, z), 11 * i, False)
    ts_tub((0.32, 1.0885, -0.12), 20, False, 9, roll=90)
    for k in range(26):
        a, d = R.uniform(-0.9, 0.5), R.uniform(0.02, 0.25)
        ts_popcorn((0.23 - d * math.cos(a), 1.012, -0.14 - 0.6 * d * math.sin(a)), 500 + k, 0.0135)
    revolve("BellBase", [(0.9995, 0.0), (0.9995, 0.044), (1.008, 0.044), (1.012, 0.034), (1.012, 0.0)], (0.62, 0, -0.26), "y", "pc_k", 24)
    revolve("Bell", [(1.016, 0.036), (1.019, 0.0385), (1.03, 0.035), (1.043, 0.022), (1.049, 0.0)], (0.62, 0, -0.26), "y", "pc_br", 26)
    tb("BellPin", (0.62, 1.01, -0.26), (0.62, 1.058, -0.26), 0.0045, "pc_br", 10)
    with sub((0.76, 0.9995, 0.1), yaw=-14):
        rb("NapkinBox", -0.075, 0.075, 0.0, 0.135, -0.055, 0.055, 0.008, "pc_st")
        rb("NapkinSlot", -0.052, 0.052, 0.028, 0.11, -0.0615, -0.04, 0.0, "pc_k")
        rb("Napkin", -0.045, 0.04, 0.035, 0.1, -0.068, -0.05, 0.001, "pc_pa")
        slab("NapkinTongue", [(-0.04, 0.0), (0.035, 0.0), (0.028, 0.05), (-0.03, 0.044)], lambda u, v, t: (u, 0.045 - v * 0.45 + t, -0.066 - v * 0.8), -0.0015, 0.0015, "pc_pa")
    colbox(0, -1.0, 1.0, 0.0, 1.0, -0.4, 0.4)
    colbox(1, -0.77, -0.07, 1.0, 1.7, -0.28, 0.32)
