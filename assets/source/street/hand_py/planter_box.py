# planter_box: a cast street planter with a wave pattern, cracked at one corner. Nobody waters it, so the
# tomatoes took over: a vine on canes, a scarecrow hand-puppet on guard, ivy over the rim.
COLORS.update(roles({"pb": "concrete", "pb_dk": "concrete_dk", "pb_lt": "stone", "pb_soil": "soil", "pb_in": "asphalt", "pb_re": "rust", "pb_cane": "wall_mustard", "pb_tw": "paper", "pb_vine": "green_dk", "pb_tom": "red_dk", "pb_tomg": "leaf_lt", "pb_tomo": "orange", "pb_fl": "amber", "pb_ivy": "green_deep", "pb_ivy2": "green_dk",
                     "pb_puf": "wood_lt", "pb_red": "red_dk", "pb_blue": "denim", "pb_ink": "black", "pb_hat": "caramel", "pb_wh": "paper", "pb_w": "wood", "pb_moss": "moss", "leaf": "leaf", "leaf_dk": "green_dk", "leaf_lt": "leaf_lt", "moss": "moss", "pb_trow": "steel", "pb_cup": "paper"}))


def planter_box():
    at()
    for x in (-0.62, 0.62):
        rb("Foot", x - 0.12, x + 0.12, -0.01, 0.07, -0.29, 0.29, 0.012, "pb_dk")
    # trough: one hollow casting, splayed, with a rolled rim
    S_ = [(0.052, 0.83, 0.285), (0.06, 0.842, 0.297), (0.2, 0.858, 0.313), (0.4, 0.88, 0.335), (0.415, 0.9, 0.35), (0.43, 0.925, 0.375), (0.485, 0.93, 0.38), (0.5, 0.915, 0.365), (0.5, 0.86, 0.31), (0.485, 0.845, 0.295), (0.36, 0.835, 0.285)]
    o = loft_rings("Trough", [[(x, y, z) for (x, z) in rrect(-hx, hx, -hz, hz, 0.06 if i < 8 else 0.035, 8)] for i, (y, hx, hz) in enumerate(S_)], "pb", sharp=35)
    densify(o, 0.06)
    for v in o.data.vertices:       # a corner knocked off, arrises chipped
        p = b2g(v.co)
        d = (p - Vector((0.95, 0.52, -0.4))).length
        if d < 0.17:
            v.co = V3(p + Vector((-0.55, -0.6, 0.4)).normalized() * (0.17 - d) * (0.75 + 0.5 * N3(p, 14, 3)))
        elif p.y > 0.42 and N3(p, 7, 5) > 0.42:
            v.co = V3(p + Vector((0, -0.012, 0)))
    paint_rules(o, [("pb_lt", lambda p, *_n: 0.5 * N3(p, 9, 8) + 0.09 - (p - Vector((0.95, 0.52, -0.4))).length + 0.1, ["pb"]), ("pb_dk", lambda p, *_n: N3((p.x * 5, p.y * 1.2, p.z * 5), 1.0, 3) - 0.42 + 0.35 * max(0.0, 0.2 - p.y), ["pb"]), ("pb_moss", lambda p, n: N3(p, 5, 6) + 0.3 * N3(p, 15, 7) - 0.36 - 0.6 * p.y + 0.5 * p.z, ["pb"])])
    for s in (-1, 1):           # waves cast into the long sides
        for r_ in range(3):
            y0 = 0.14 + 0.085 * r_
            zf = lambda y: 0.297 + (y - 0.06) * 0.112
            sweep_tube("Wave", [(x, y0 + 0.024 * math.sin(x * 13 + r_ * 1.1), s * (zf(y0 + 0.024 * math.sin(x * 13 + r_ * 1.1)) + 0.001)) for x in [-0.76 + 1.44 * i / 60 for i in range(61)]], 0.0115, "pb_dk", 8)
    P = [(0.78, 0.4, -0.337), (0.765, 0.33, -0.329), (0.79, 0.27, -0.322), (0.77, 0.2, -0.315), (0.785, 0.13, -0.307)]
    sweep_tube("Crack", P, 0.0075, "pb_in", 6, r1=0.002)
    tb("Rebar", (0.8, 0.437, -0.27), (0.935, 0.45, -0.385), 0.0085, "pb_re", 10)
    for (x, z, r, k) in ((1.04, -0.5, 0.062, 1), (0.9, -0.53, 0.035, 2), (1.1, -0.38, 0.03, 3)):
        with sub((x, r * 0.45, z), yaw=k * 70):
            revolve("Chunk", [(-r * 0.6, 0.0), (-r * 0.5, r * 0.7), (0.0, r), (r * 0.5, r * 0.6), (r * 0.6, 0.0)], (0, 0, 0), "y", "pb_lt" if k % 2 else "pb", 9, deform=lambda p, *_a: tuple(Vector(p) * (1 + 0.6 * N3((p[0] * 16 + k, p[1] * 16, p[2] * 16), 1.0, k))), sharp=30)
    o = loft_rings("Soil", [[(x * f, 0.44 + h, z * f) for (x, z) in rrect(-0.852, 0.852, -0.302, 0.302, 0.04, 8)] for (f, h) in ((1.0, -0.06), (1.0, 0.0), (0.75, 0.018), (0.4, 0.028), (0.05, 0.03))], "pb_soil", sharp=60)
    # canes: a tepee tied at the top
    top = Vector((-0.3, 0.94, 0.02))
    feet = [(-0.62, 0.17), (-0.64, -0.17), (0.02, 0.18), (0.04, -0.16)]
    for k, (x, z) in enumerate(feet):
        a = Vector((x, 0.42, z))
        d = (top + Vector((0.012 * (k % 2), 0, 0.02 * (k - 1.5) * 0.7)) - a)
        b = a + d * 1.07
        tb("Cane", tuple(a), tuple(b), 0.0095, "pb_cane", 12)
        for q in (0.25, 0.52, 0.8):
            c = a.lerp(b, q)
            tb("CaneNode", tuple(c - d * 0.008), tuple(c + d * 0.008), 0.0122, "pb_cane", 12)
    sweep_tube("Twine", [(top.x + 0.004 + 0.034 * math.cos(t), top.y - 0.012 + 0.0028 * t, top.z + 0.036 * math.sin(t)) for t in [0.35 * i for i in range(50)]], 0.0036, "pb_tw", 6)
    rnd = random.Random(6)
    nv = 0
    for k, (x, z) in enumerate(feet):       # vines winding up
        a = Vector((x, 0.42, z))
        V_ = [tuple(a.lerp(top, t) + Vector((0.026 * math.cos(t * 17 + k), 0, 0.026 * math.sin(t * 17 + k)))) for t in [0.9 * i / 26 for i in range(27)]]
        sweep_tube("Vine", V_, 0.0062, "pb_vine", 8, r1=0.0035)
        for i in range(2, 27, 3):
            p = Vector(V_[i])
            for s in (0, 1):
                a_ = rnd.uniform(0, 360)
                d = Vector((math.cos(math.radians(a_)), 0.25, math.sin(math.radians(a_))))
                q = p + d * 0.05
                sweep_tube("LeafStalk", [tuple(p), tuple(q)], 0.003, "pb_vine", 6)
                for (da, l) in ((0, 0.12), (62, 0.085), (-62, 0.085)):
                    leaf3("TomatoLeaf", tuple(q), a_ + da, rnd.uniform(-12, 12), l, l * 0.5, ("leaf_dk", "leaf", "leaf")[(i + s) % 3], 0.6, 0.25, n=4, t=0.003, wave=0.06)
            if i % 2 == 0:
                a_ = rnd.uniform(0, 6.28)
                c = p + Vector((0.05 * math.cos(a_), -0.045, 0.05 * math.sin(a_)))
                mk = ("pb_tom", "pb_tom", "pb_tomo", "pb_tomg")[nv % 4]
                r = (0.034, 0.03, 0.028, 0.022)[nv % 4]
                nv += 1
                sweep_tube("TomatoStalk", [tuple(p), tuple(c + Vector((0, r * 1.15, 0)))], 0.0032, "pb_vine", 6)
                revolve("Tomato", [(-r * 0.86, 0.0), (-r * 0.84, r * 0.35), (-r * 0.5, r * 0.85), (0.0, r * 1.02), (r * 0.5, r * 0.86), (r * 0.8, r * 0.45), (r * 0.74, 0.0)], tuple(c), "y", mk, 18, sharp=80)
                for j in range(5):
                    leaf3("TomatoCalyx", tuple(c + Vector((0, r * 0.82, 0))), j * 72 + 10, 14, r * 0.95, 0.011, "pb_vine", 0.6, 0.2, n=2, t=0.0025)
    # the guard: a sock puppet on a trowel-planted stick, straw hat
    with sub((0.42, 0.45, -0.1), yaw=10, roll=-4):
        tb("GuardStick", (0, -0.03, 0), (0, 0.28, 0), 0.0095, "pb_w", 12)
        tb("GuardArms", (-0.115, 0.185, 0.0), (0.115, 0.185, 0.0), 0.0075, "pb_w", 10)
        loft_rings("GuardCoat", [[(0.5 * w * math.cos(t), y, 0.5 * d * math.sin(t)) for t in [2 * math.pi * i / 22 for i in range(22)]] for (y, w, d) in ((0.06, 0.15, 0.085), (0.065, 0.16, 0.095), (0.14, 0.13, 0.08), (0.2, 0.1, 0.07), (0.22, 0.05, 0.05))], "pb_blue", sharp=60)
        for s in (-1, 1):
            tb("GuardSleeve", (s * 0.03, 0.187, 0), (s * 0.098, 0.185, 0), 0.027, "pb_blue", 16, r1=0.022)
            tb("GuardGlove", (s * 0.097, 0.185, 0), (s * 0.13, 0.186, 0), 0.0165, "pb_red", 14, r1=0.019)
            ball3("GuardThumb", (s * 0.112, 0.204, -0.004), 0.0085, "pb_red", 10)
            tb("GuardEye", (s * 0.019, 0.277, -0.034), (s * 0.02, 0.277, -0.0475), 0.0115, "pb_wh" if s > 0 else "pb_ink", 16)
        tb("GuardPupil", (0.02, 0.277, -0.044), (0.0205, 0.277, -0.054), 0.0055, "pb_ink", 10)
        ball3("GuardHead", (0, 0.265, 0.0), 0.046, "pb_puf", 22, 1.06)
        sweep_tube("GuardFrown", [(0.02 * q, 0.243 - 0.007 * q * q, -0.0405 + 0.006 * q * q) for q in [i / 5 - 1 for i in range(11)]], 0.0032, "pb_ink", 6)
        revolve("GuardHat", [(0.293, 0.0), (0.289, 0.085), (0.294, 0.088), (0.303, 0.05), (0.335, 0.041), (0.345, 0.03), (0.347, 0.0)], (0, 0, 0), "y", "pb_hat", 30, sharp=50, deform=lambda p, *_a: (p[0], p[1] + 0.007 * math.sin(math.atan2(p[2], p[0]) * 3) * min(1, math.hypot(p[0], p[2]) / 0.08), p[2]))
        hoop("GuardBand", [(0.302, 0.046), (0.302, 0.0565), (0.314, 0.0535), (0.314, 0.044)], (0, 0, 0), "y", "pb_red", 26)
    with sub((0.62, 0.44, 0.13), yaw=25, pitch=0, roll=12):     # trowel left standing
        tb("TrowelGrip", (0, 0.1, 0), (0, 0.2, 0), 0.0145, "pb_red", 16, r1=0.0125)
        tb("TrowelNeck", (0, 0.03, 0), (0, 0.102, 0), 0.006, "pb_trow", 10)
        loft_rings("TrowelBlade", [[(0.5 * w * u, y, 0.012 * (u * u) + o_) for (u, o_) in ((-1, 0.0), (-0.5, 0.0), (0, 0.0), (0.5, 0.0), (1, 0.0), (1, 0.004), (0, 0.004), (-1, 0.004))] for (y, w) in ((-0.05, 0.03), (0.0, 0.062), (0.035, 0.06), (0.042, 0.03))], "pb_trow", sharp=40)
    # ivy out of the far corner, over the rim and down
    for k in range(6):
        x = 0.34 + k * 0.085
        s = 1
        e = 0.12 + 0.07 * ((k * 5) % 4)
        V_ = smooth_path([(x - 0.02, 0.445, 0.2), (x, 0.485, 0.27), (x + 0.006, 0.512, 0.34), (x + 0.01, 0.485, 0.39), (x + 0.02 * (k % 3 - 1), 0.43, 0.388), (x + 0.02, 0.36, 0.348), (x + 0.03 * (k % 2), e, 0.335 - (0.36 - e) * 0.1)], 5)
        sweep_tube("IvyVine", V_, 0.005, "pb_ivy2", 7, r1=0.0025)
        for j in range(1, len(V_), 2):
            p = Vector(V_[j])
            over = p.z > 0.33 and p.y < 0.47
            for (da, l) in ((0, 0.055), (48, 0.042), (-48, 0.042)):
                with sub(tuple(p), yaw=0, pitch=(-78 if over else 0), roll=0):
                    leaf3("IvyLeaf", (0.012 * (1 if j % 4 == 1 else -1), 0.006 + 0.0015 * ((j + k) % 3), 0.0), 90 + (35 if j % 4 == 1 else -35) + da, 10, l, 0.03, "pb_ivy" if (j + k) % 3 else "pb_ivy2", 0.3, 0.2, n=3, t=0.003)
    with sub((-0.8, 0.5, 0.33), yaw=15):        # a cup on the rim
        revolve("Cup", [(0.0, 0.0), (0.0, 0.026), (0.004, 0.028), (0.094, 0.037), (0.097, 0.04), (0.1, 0.0385), (0.1, 0.0345), (0.064, 0.0312), (0.064, 0.0)], (0, 0, 0), "y", "pb_cup", 24)
        hoop("CupSleeve", [(0.03, 0.0295), (0.03, 0.037), (0.07, 0.041), (0.07, 0.034)], (0, 0, 0), "y", "pb_hat", 24)
        tb("CupDrink", (0, 0.055, 0), (0, 0.072, 0), 0.0325, "pb_soil", 20)
    with sub((-0.77, 0.43, -0.2), yaw=-8, roll=3):
        board("LabelStick", (0, -0.03, 0.0078), (0, 0.16, 0.0078), 0.02, 0.01, (0, 0, -1), "pb_w", None, 3)
        board("Label", (-0.085, 0.15, 0), (0.085, 0.15, 0), 0.085, 0.009, (0, 0, -1), "pb_puf", None, 5)
        text_mesh("LabelText", "NOT YOUR", 0.025, lambda u, v, w: (-u, 0.168 + v, -0.0045 - w), 0.0065, "pb_ink", bold=0.05, res=2)
        text_mesh("LabelText", "TOMATOES", 0.025, lambda u, v, w: (-u, 0.133 + v, -0.0045 - w), 0.0065, "pb_red", bold=0.05, res=2)
    for (x, z, h, k) in ((0.75, -0.14, 0.2, 1), (0.22, 0.2, 0.18, 2), (-0.2, -0.22, 0.16, 3)):
        weeds((x, 0.435, z), 8, h, 7720 + k, r=0.035)
    for (x, z, h, k) in ((-0.8, -0.42, 0.2, 4), (0.3, 0.42, 0.22, 5)):
        weeds((x, -0.004, z), 7, h, 7720 + k, r=0.035)
    col_parts([box_pts(-0.93, 0.93, 0.0, 0.5, -0.38, 0.38)])
