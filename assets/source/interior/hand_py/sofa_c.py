# sofa_c: the firehouse crew's leather club sofa: oxblood hide gone tan where three big people always
# sit, fat square arms, pillow-top back, a footrest that fell out and stays out of line, a red fire
# blanket over one arm, a game controller and a helmet left on it. 2 x 0.88 x 0.88 m, front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/sofa.py", encoding="utf-8").read())      # puff() and piping(), the cushion tools
COLORS.update(roles({"sc_l": "maroon", "sc_tan": "brick", "sc_dk": "wood_dk", "sc_blk": "black", "sc_in": "wall_cream", "sc_st": "steel", "sc_gun": "gunmetal", "sc_red": "red", "sc_redk": "red_dk",
                     "sc_yel": "amber", "sc_pa": "paper", "sc_gr": "concrete_dk", "sc_tape": "steel_lt", "sc_br": "brass", "sc_can": "green_deep"}))


def sofa_c():
    at()
    l, tan, dk = "sc_l", "sc_tan", "sc_dk"

    def hide(o, seed, rub=lambda p, n: 0.0, extra=(), L=0.06):
        """Leather: rubbed down to tan where bodies go, cracked dark in a few creases."""
        densify(o, L)
        paint_rules(o, list(extra) + [(tan, lambda p, n: rub(p, n) + 0.42 * N3(p, 5, seed) + 0.18 * N3(p, 16, seed + 2) - 0.4, [l]),
                                      (dk, lambda p, n: 0.6 * N3(p, 4, seed + 6) + 0.2 * N3(p, 15, seed + 1) - 0.42, [l])])
        return o
    # --- block feet and the base with its sagging front ---------------------------------------------------------------------
    for (x, z) in ((-0.86, -0.33), (0.86, -0.33), (-0.86, 0.34), (0.86, 0.34), (0.0, 0.34)):
        rb("Foot", x - 0.04, x + 0.04, 0.0, 0.075, z - 0.04, z + 0.04, 0.008, "sc_blk")
    rr = []
    for (y, i) in ((0.066, 0.03), (0.07, 0.008), (0.085, 0.0), (0.27, 0.0), (0.3, 0.012), (0.31, 0.04)):
        rr.append([(x, y, z) for (x, z) in dense_rrect(-0.93 + i, 0.93 - i, -0.375 + i, 0.41 - i, 0.03, 4, 14, 5)])
    hide(obj_from("Base", skin(rr, closed=True, cap0=True, cap1=True), [l], sharp=50), 3, L=0.09)
    # the footrest of the left seat: a padded flap on its scissor arms, dropped at one corner
    for s in (-1, 1):
        x = 0.49 + s * 0.2
        for (a, b) in (((x, 0.14, -0.36), (x, 0.205, -0.405)), ((x, 0.225, -0.36), (x, 0.16, -0.405))):
            beam("Scissor", a, b, [(-0.011, -0.003), (0.011, -0.003), (0.011, 0.003), (-0.011, 0.003)], (1, 0, 0), "sc_st", v=(0, 1, 0))
        tb("ScissorPin", (x - 0.007, 0.1835, -0.3825), (x + 0.007, 0.1835, -0.3825), 0.007, "sc_gun", 12)
    with sub((0.0, 0.0, 0.0)):
        rings = []
        c0 = (0.49, 0.185)
        sk = math.radians(-2.2)
        for (z, k) in ((-0.394, 0.9), (-0.396, 0.97), (-0.404, 1.0), (-0.418, 1.0), (-0.43, 0.985), (-0.437, 0.95), (-0.4405, 0.86), (-0.4425, 0.7), (-0.4435, 0.4)):
            rings.append([(c0[0] + a * k * math.cos(sk) - b * k * math.sin(sk), c0[1] + a * k * math.sin(sk) + b * (1 - (1 - k) * 1.0) * math.cos(sk), z - 0.0) for (a, b) in dense_rrect(-0.255, 0.255, -0.09, 0.09, 0.03, 4, 8, 4)])
        hide(obj_from("Footrest", skin(rings, closed=True, cap0=True, cap1=True), [l], sharp=55), 12, lambda p, n: 0.2 if p.y > 0.24 else 0.0)
    # --- fat arms: a square body under a pillow strapped on top ---------------------------------------------------------------
    for s in (-1, 1):
        rr = []
        for (y, i) in ((0.06, 0.03), (0.064, 0.008), (0.08, 0.0), (0.44, 0.0), (0.47, 0.012), (0.48, 0.04)):
            rr.append([(s * 0.865 + x, y, z) for (x, z) in dense_rrect(-0.11 + i, 0.11 - i, -0.43 + i, 0.425 - i, 0.035, 4, 3, 7)])
        hide(obj_from("Arm", skin(rr, closed=True, cap0=True, cap1=True), [l], sharp=50), 20 + s, lambda p, n: 0.25 * max(0, -n.z) * (1 if p.y > 0.35 else 0), L=0.07)
        o = puff("ArmPad", (s * 0.865, 0.515, -0.01), 0.117, 0.05, 0.424, 0.035, l, 25 + s, 0.018, lambda x, z, s=s: 0.016 * math.exp(-(((z + 0.12) / 0.16) ** 2)), 7, None, 0.004)
        hide(o, 28 + s, lambda p, n: 0.42 * max(0.0, n.y) * math.exp(-((p.z + 0.12) / 0.22) ** 2), L=0.05)
        piping("ArmSeam", (s * 0.865, 0.515, -0.01), 0.1185, 0.4255, -0.018, dk, None, 0.0052, 0.06, 5)
        for k in range(6):                                  # stitched front panel with studs
            ball3("Stud", (s * 0.865 + (-0.08 if k < 3 else 0.08), 0.14 + 0.12 * (k % 3), -0.4305), 0.011, "sc_br", 10, 0.6, rings=4)
    # --- the seats ------------------------------------------------------------------------------------------------------------
    pit = lambda a: (lambda x, z: a * math.exp(-((x / 0.14) ** 2 + ((z - 0.02) / 0.16) ** 2)))
    tops = []
    for k in range(3):
        c = (-0.49 + 0.49 * k, 0.375, -0.1 - (0.012 if k == 1 else 0.0))
        sg_ = pit((0.045, 0.03, 0.052)[k])
        o = puff("Seat", c, 0.2425, 0.078, 0.318, 0.034, l, 33 + k, 0.03, sg_, 8, None, 0.005)
        ex = []
        if k == 1:                                          # the seam let go: the filling looks out of the front edge
            ex = [("sc_in", lambda p, n: 0.011 - abs(p.y - 0.41 - 0.006 * math.sin(p.x * 60)) - 0.5 * max(0.0, abs(p.x - 0.05) - 0.07) if n.z < -0.2 else -1.0, [l, tan, dk])]
            fine(o, lambda p: abs(p.y - 0.41) - 0.01 + (0 if p.z < -0.35 and abs(p.x - 0.05) < 0.12 else 9), 0.014, 0.02)
        hide(o, 36 + 2 * k, lambda p, n, c=c: 0.62 * max(0.0, n.y) * math.exp(-(((p.x - c[0]) / 0.15) ** 2 + ((p.z - c[2]) / 0.22) ** 2)), ex, 0.05)
        piping("SeatSeam", c, 0.2445, 0.3205, 0.034, dk, None, 0.0062, 0.06, 5)
        tops.append((c, sg_))
    # --- the back: a shell behind, three pillow tops folded over it ---------------------------------------------------------------
    rr = []
    for (y, z0, z1) in ((0.28, 0.27, 0.43), (0.5, 0.28, 0.433), (0.72, 0.315, 0.436), (0.765, 0.33, 0.43), (0.775, 0.35, 0.41)):
        rr.append([(x, y, z) for (x, z) in dense_rrect(-0.75, 0.75, z0, z1, 0.02, 4, 12, 1)])
    hide(obj_from("Shell", skin(rr, closed=True, cap0=True, cap1=True), [l], sharp=50), 50, L=0.1)
    for k in range(3):
        cx = -0.49 + 0.49 * k
        hw = 0.2435
        prof = [(0.4, 0.262, 0.0), (0.4, 0.2, 0.5), (0.425, 0.165, 1.0), (0.48, 0.152, 1.0), (0.55, 0.158, 1.0), (0.605, 0.18, 1.0), (0.628, 0.192, 0.6), (0.645, 0.18, 1.0), (0.69, 0.162, 1.0), (0.75, 0.165, 1.0),
                (0.805, 0.195, 1.0), (0.842, 0.25, 1.0), (0.855, 0.31, 1.0), (0.845, 0.37, 1.0), (0.81, 0.412, 1.0), (0.77, 0.425, 0.7), (0.745, 0.418, 0.0)]      # a lumbar roll, a deep fold, the headrest over the top
        lean = (0.0, 0.012, -0.004)[k]
        rr = []
        nx = 14
        for i in range(nx + 1):
            u = -1 + 2 * i / nx
            f = (1 - abs(u) ** 5) ** 0.5
            row = []
            for (y, z, full) in smooth_path(prof, 2):
                zc, yc = 0.3, 0.63
                e = 0.8 + 0.2 * f
                row.append((cx + hw * u * (1.0 if abs(u) < 0.99 else 0.985), yc + (y - yc) * (0.96 + 0.04 * f) - (0.016 * math.exp(-((u + 0.1) / 0.5) ** 2) if y > 0.8 else 0.0), zc + (z - zc) * e + lean + 0.006 * N3((u * 2 + k * 5, y * 6, 1), 1.3, 60 + k)))
            rr.append(row)
        o = obj_from("BackPillow", skin(rr, closed=True, cap0=True, cap1=True), [l], sharp=66)
        hide(o, 62 + 3 * k, lambda p, n, cx=cx: 0.5 * math.exp(-(((p.x - cx) / 0.13) ** 2 + ((p.y - 0.8) / 0.08) ** 2)) + 0.36 * math.exp(-(((p.x - cx) / 0.13) ** 2 + ((p.y - 0.53) / 0.07) ** 2)), L=0.05)
    # --- what the crew left: blanket over the right arm, a helmet, the controller, a soda -------------------------------------------
    N_ = 18
    ax = -0.865
    cs = [(ax - 0.1235, y) for (y) in (0.17, 0.25, 0.33, 0.41, 0.47)] + [(ax - 0.125, 0.53), (ax - 0.112, 0.565), (ax - 0.08, 0.5835), (ax, 0.588), (ax + 0.08, 0.5835), (ax + 0.112, 0.565), (ax + 0.1275, 0.53), (ax + 0.1285, 0.495)]
    P = smooth_path([(x, y, 0.0) for (x, y) in cs], 3)

    def th(i, j):
        u = i / N_
        p = P[j]
        q0, q1 = P[max(0, j - 1)], P[min(len(P) - 1, j + 1)]
        t = Vector((q1[0] - q0[0], q1[1] - q0[1], 0)).normalized()
        n_ = Vector((-t.y, t.x, 0))
        w = 0.0035 + 0.003 * math.sin(u * 17 + j * 0.15)
        return (max(-0.995, p[0] + n_.x * w), p[1] + n_.y * w + (0.03 * math.sin(u * 2.6) if j < 4 else 0.0), 0.02 + 0.3 * u + 0.03 * (1 - j / len(P)))
    bm = skin([[th(i, j) for i in range(N_ + 1)] for j in range(len(P))], closed=False)
    o = obj_from("Blanket", bm, ["sc_red"], sharp=80)
    densify(o, 0.05)
    paint_rules(o, [("sc_yel", lambda p, n: 0.011 - abs((p.z - 0.02 + 0.0) - 0.06), ["sc_red"]), ("sc_yel", lambda p, n: 0.011 - abs(p.z - 0.29), ["sc_red"])])
    thicken(o, 0.008)
    # the helmet: a leather-style fire helmet, brim long at the back, its front shield on a brass holder
    with sub((0.49, 0.437, -0.06), yaw=-24, pitch=4, roll=3):
        dome = [(0.0, 0.118), (0.02, 0.121), (0.06, 0.115), (0.1, 0.094), (0.125, 0.064), (0.139, 0.03), (0.142, 0.0)]
        revolve("Dome", dome, (0, 0.012, 0), "y", "sc_gun", 32, deform=lambda p, i, k: (p[0] * 0.88, p[1], p[2] * 1.1), sharp=60)
        rr = []
        for (r, y) in ((0.104, 0.01), (0.118, 0.02), (0.14, 0.014), (0.165, 0.004), (0.17, -0.002), (0.163, -0.003), (0.138, 0.005), (0.104, 0.004)):
            ring = []
            for q in range(40):
                a = 2 * math.pi * q / 40
                back = max(0.0, math.cos(a)) ** 2
                rx, rz = r * 0.9, r * 1.08 + (0.065 * back if r > 0.13 else 0.0)
                ring.append((rx * math.sin(a), y - 0.022 * back * (r > 0.13) + 0.006 * abs(math.sin(a)) * (r > 0.13) + 0.004, rz * math.cos(a)))
            rr.append(ring)
        loft_rings("Brim", rr, "sc_gun", cap=False, sharp=60)
        for a in range(4):                                  # ribs over the comb
            t = math.pi * a / 4
            sweep_tube("Rib", [(0.88 * 1.01 * r_ * math.sin(t) * s_, 0.0125 + y_, 1.1 * 1.01 * r_ * math.cos(t) * s_) for (y_, r_, s_) in [(d[0], d[1], 1) for d in dome[1:]] + [(d[0], d[1], -1) for d in dome[1:-1][::-1]]], 0.0045, "sc_blk", 8)
        slab("Shield", [(-0.036, 0.03), (0.0, 0.016), (0.036, 0.03), (0.043, 0.1), (0.024, 0.114), (0.0, 0.122), (-0.024, 0.114), (-0.043, 0.1)], lambda u, v_, w: (-u, v_, -0.139 + 0.0 - w), -0.003, 0.0065, "sc_redk")
        text_mesh("ShieldNo", "7", 0.062, lambda u, v_, w: (-u, 0.07 + v_, -0.1453 - w), 0.0062, "sc_pa", bold=0.04)
        tb("ShieldArm", (0, 0.118, -0.137), (0, 0.139, -0.04), 0.0055, "sc_br", 10)
        ball3("ShieldKnob", (0, 0.124, -0.138), 0.0105, "sc_br", 14)
    with sub((-0.02, 0.452, -0.16), yaw=-24, pitch=-3):
        rr = []
        for (y, k) in ((0.0, 0.88), (0.004, 0.97), (0.014, 1.0), (0.024, 0.97), (0.03, 0.86)):
            P_ = []
            for q in range(36):
                a = 2 * math.pi * q / 36
                grip = 0.022 * max(0.0, abs(math.cos(a)) - 0.35) * (1 if math.sin(a) < 0.3 else 0.2)
                P_.append(((0.072 * math.cos(a) + 0.0) * k, y, (0.043 * math.sin(a) - 2.2 * grip + 0.006) * k))
            rr.append(P_)
        loft_rings("Pad", rr, "sc_gr", sharp=55)
        for s in (-1, 1):
            tb("PadStick", (s * 0.022, 0.028, -0.012), (s * 0.022, 0.041, -0.012), 0.0055, "sc_blk", 12)
            revolve("PadCap", [(0.04, 0), (0.04, 0.0095), (0.0435, 0.0105), (0.046, 0.0085), (0.0455, 0.0)], (s * 0.022, 0, -0.012), "y", "sc_blk", 16)
        for (a, mk) in ((0, "sc_redk"), (90, "sc_yel"), (180, "sc_can"), (270, "sc_pa")):
            tb("PadKey", (-0.047 + 0.0105 * math.cos(math.radians(a)), 0.028, 0.018 + 0.0105 * math.sin(math.radians(a))), (-0.047 + 0.0105 * math.cos(math.radians(a)), 0.0345, 0.018 + 0.0105 * math.sin(math.radians(a))), 0.0043, mk, 10)
        for (hx, hz) in ((0.013, 0.0045), (0.0045, 0.013)):
            rb("PadCross", 0.047 - hx, 0.047 + hx, 0.027, 0.0345 + 0.0004 * (hx > 0.01), 0.018 - hz, 0.018 + hz, 0.0008, "sc_blk")
    sweep_tube("PadCord", smooth_path([(-0.037, 0.468, -0.118), (-0.05, 0.489, -0.075), (-0.1, 0.493, -0.02), (-0.18, 0.496, -0.03), (-0.232, 0.487, -0.1), (-0.245, 0.48, -0.2), (-0.245, 0.478, -0.33), (-0.245, 0.43, -0.428), (-0.246, 0.3, -0.432), (-0.24, 0.12, -0.425), (-0.2, 0.0055, -0.41), (-0.05, 0.0055, -0.36), (0.1, 0.0055, -0.3)], 5), 0.0042, "sc_blk", 7)
    with sub((0.865, 0.5725, 0.2)):                            # a can of something, on its own ring mark
        revolve("Can", [(0.0, 0.0), (0.0, 0.024), (0.006, 0.0315), (0.104, 0.0315), (0.114, 0.027)], (0, 0, 0), "y", "sc_can", 26)
        revolve("CanTop", [(0.1135, 0.0272), (0.1165, 0.0275), (0.1165, 0.0245), (0.112, 0.0235), (0.112, 0.0)], (0, 0, 0), "y", "sc_st", 26)
        revolve("CanBand", [(0.038, 0.031), (0.038, 0.0382), (0.066, 0.0382), (0.066, 0.031)], (0, 0, 0), "y", "sc_yel", 26)
    colbox(0, -0.98, 0.98, 0.0, 0.88, -0.44, 0.44)
