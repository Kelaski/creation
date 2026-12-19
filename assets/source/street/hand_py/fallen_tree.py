# fallen_tree: a big street tree blown over across the road. The root plate has torn the pavement and a water
# pipe up with it (and turned out a mole), it landed on a mailbox and a street sign, and the tree house in its
# crown is now a bungalow. Trunk and root plate carry the old collision exactly; crown and limbs are soft.
COLORS.update(roles({"bark": "wood_dk", "leaf_dk": "green_deep", "leaf": "green_dk", "leaf_lt": "leaf", "ft_moss": "moss", "ft_soil": "soil", "ft_soil2": "dirt", "ft_root": "wood", "ft_cut": "cardboard", "ft_slab": "concrete", "ft_slab2": "concrete_dk", "ft_dead": "caramel", "ft_dead2": "rust", "ft_dead3": "wood", "ft_pipe": "copper", "ft_ir": "gunmetal",
                     "ft_mail": "denim", "ft_flag": "red_dk", "ft_post": "wood_lt", "ft_env": "paper", "ft_pole": "steel", "ft_sign": "green_dk", "ft_wh": "paper", "ft_ink": "black", "ft_pl": "wood_lt", "ft_pl2": "wall_cream", "ft_rope": "wall_mustard", "ft_tire": "black", "ft_fun": "caramel", "ft_fun2": "wall_cream",
                     "ft_mole": "wood_dk", "ft_nose": "pink", "ft_hat": "amber", "ft_lens": "wall_cream", "ft_cone": "orange", "ft_curt": "red_dk", "leaf2": "leaf", "moss": "moss", "cream": "wall_cream", "beige": "red_dk"}))
FT_SEGS = [((0.0, 0.62, -4.0), 0.5), ((0.05, 0.6, -2.2), 0.44), ((-0.05, 0.66, -0.4), 0.39), ((0.08, 0.78, 1.4), 0.32), ((0.0, 0.95, 3.0), 0.24), ((-0.1, 1.15, 4.3), 0.15)]


def ft_at(z):
    """The trunk's centre (x, y) and radius at z."""
    for (a, ra), (b, rb_) in zip(FT_SEGS, FT_SEGS[1:]):
        if z <= b[2]:
            t = max(0.0, (z - a[2]) / (b[2] - a[2]))
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ra + (rb_ - ra) * t
    return FT_SEGS[-1][0][0], FT_SEGS[-1][0][1], FT_SEGS[-1][1]


def fallen_tree():
    at()
    rnd = random.Random(int(_os.environ.get("WSEED", 431)))
    # --- the trunk: ridged bark swelling into the root plate, moss on what was its north side ------------------------------------
    N, ns = 40, 64
    rings = []
    for j in range(ns + 1):
        z = -4.15 + 8.45 * j / ns
        cx, cy, r = ft_at(z)
        fl = 0.42 * math.exp(-(z + 4.15) / 0.42)
        R = []
        for i in range(N):
            a = 2 * math.pi * i / N
            n = N3((math.cos(a) * 4, z * 0.55, math.sin(a) * 4), 1.0, 5) + 0.5 * N3((math.cos(a) * 9, z * 1.3, math.sin(a) * 9), 1.0, 8)
            w = r * (1.0 + 0.1 * n) + fl * (0.35 + 0.65 * max(0.0, math.cos(a * 3 + 0.6)) ** 2)
            R.append((cx + w * math.cos(a), max(0.012 if z < -3.0 else -9, cy + w * math.sin(a)), z))
        rings.append(R)
    o = weld(loft_rings("Trunk", rings, "bark", sharp=70))
    paint_rules(o, [("ft_moss", lambda p, n: 0.5 * n[1] - 0.45 * n[0] + 0.8 * N3(p, 1.9, 5) + 0.3 * N3(p, 7, 6) - 0.62, ["bark"])])
    # --- the root plate: a tilted cake of soil, roots bursting out, the pavement still on it -------------------------------------------
    with sub((0.0, 0.0, -4.0), pitch=-12.0):
        R = []
        for (r, z) in ((0.35, 0.24), (0.8, 0.2), (1.16, 0.08), (1.27, -0.08), (1.22, -0.24), (0.95, -0.38), (0.5, -0.46), (0.08, -0.48)):
            R.append([(r * math.cos(a) * (1 + 0.13 * N3((math.cos(a) * 2.2, z * 3, math.sin(a) * 2.2), 1.0, 2)), max(0.95 + r * math.sin(a) * (1 + 0.13 * N3((math.cos(a) * 2.2, z * 3, math.sin(a) * 2.2), 1.0, 2)), -0.14 - 0.2 * z), z + 0.07 * N3((r * math.cos(a) * 2, r * math.sin(a) * 2, z), 1.0, 4)) for a in [2 * math.pi * i / 48 for i in range(48)]])
        o = weld(loft_rings("RootPlate", R, "ft_soil", sharp=60))
        densify(o, 0.16)
        for v in o.data.vertices:       # (v.co is already placed: move it in Blender's own axes)
            p = b2g(v.co)
            q = Vector((N3(p, 3.5, 1), N3(p, 3.5, 2), N3(p, 3.5, 3))) * 0.07
            v.co += Vector((q.x, -q.z, q.y if p.y > 0.12 else 0.0))
        paint_rules(o, [("ft_soil2", lambda p, *_n: N3(p, 2.6, 9) + 0.3 * N3(p, 9, 3) - 0.12, ["ft_soil"])])
        for k in range(15):
            a = k * 0.42 + 0.1 + rnd.uniform(-0.1, 0.1)
            L = 1.45 + 0.3 * math.sin(k * 2.3)
            r = 0.085 if k % 3 == 0 else 0.052
            b = rnd.uniform(-0.25, 0.25)
            P = [(0.45 * math.cos(a), 0.95 + 0.45 * math.sin(a), -0.28), (0.95 * math.cos(a), 0.95 + 0.95 * math.sin(a), -0.44), (1.28 * math.cos(a + b * 0.5), 0.95 + 1.28 * math.sin(a + b * 0.5), -0.46 - 0.1 * math.cos(k)), (L * math.cos(a + b), 0.95 + L * math.sin(a + b), -0.42 - 0.22 * math.cos(k * 1.7))]
            P = [(x, max(y, 0.05), z) for (x, y, z) in P]
            limb3("Root", P, r, 0.016, 20 + k, "ft_root", sides=12 if r > 0.06 else 9)
            if k % 2 == 0:
                limb3("Root", [P[2], (P[2][0] * 1.08 + 0.07, P[2][1] + 0.1, P[2][2] - 0.14), (P[2][0] * 1.12 + 0.02, P[2][1] + 0.16, P[2][2] - 0.3)], 0.024, 0.006, 50 + k, "ft_root", sides=8)
        limb3("Root", [(0.0, 0.95, -0.3), (0.06, 0.9, -0.62), (0.0, 0.99, -0.88), (0.14, 1.05, -1.08)], 0.15, 0.02, 41, "ft_root", sides=14)
        for (x, y, rl, pt, k) in ((-0.62, 1.55, 22, 12, 0), (0.55, 0.42, -15, -8, 1), (0.28, 1.78, 48, 18, 2)):       # paving held in the roots
            with sub((x, y, -0.455), roll=rl, pitch=pt):
                P = [(-0.26, -0.2), (0.26, -0.2), (0.26, 0.09), (0.15, 0.13), (0.11, 0.2), (-0.26, 0.2)] if k != 1 else [(-0.26, -0.2), (0.26, -0.2), (0.26, 0.2), (-0.12, 0.2), (-0.17, 0.08), (-0.26, 0.03)]
                o = slab("PavingSlab", P, lambda u, v, w: (u, v, -w), -0.035, 0.035, "ft_slab")
        # a water main, pulled up and bent, still dripping rust
        S_ = smooth_path([(-0.95, 0.62, -0.28), (-0.82, 0.78, -0.55), (-0.5, 0.95, -0.64), (-0.2, 0.72, -0.62), (-0.14, 0.45, -0.72)], 7)
        sweep_tube("Pipe", S_, 0.034, "ft_pipe", 16)
        d = (Vector(S_[-1]) - Vector(S_[-2])).normalized()
        e = Vector(S_[-1])
        hoopP = [(-0.03, 0.033), (-0.03, 0.047), (0.022, 0.05), (0.022, 0.028), (0.0, 0.028)]
        u = d.cross(Vector((1, 0, 0))).normalized()
        v = d.cross(u)
        Rr = [[tuple(e + d * h + (u * math.cos(t) + v * math.sin(t)) * r) for (h, r) in hoopP] for t in [2 * math.pi * i / 22 for i in range(22)]]
        loft_rings("PipeEnd", Rr + [Rr[0]], "ft_pipe", cap=False, sharp=40)
        tb("PipeHole", tuple(e - d * 0.002), tuple(e + d * 0.0065), 0.029, "ft_ink", 18)
    # the hole it left: a crater rim of broken soil and slabs, the mole
    blot("RootHole", (0.0, -0.006, -5.0), 1.32, 0.95, 6, "ft_soil", 0.04, 0.22, 90)
    for k in range(17):
        a = k * 2.4
        q = 0.75 + 0.42 * ((k * 7) % 5) / 5
        r = rnd.uniform(0.05, 0.14)
        with sub((1.12 * q * math.cos(a), 0.02, -5.15 + 0.78 * q * math.sin(a)), yaw=k * 47):
            revolve("Clod", [(-0.02, 0.0), (0.0, r * 0.95), (r * 0.45, r * 0.85), (r * 0.85, r * 0.4), (r * 0.9, 0.0)], (0, 0, 0), "y", "ft_soil2" if k % 3 else "ft_soil", 12, deform=lambda p, *_a: tuple(Vector(p) * (1 + 0.5 * N3((p[0] * 9 + k, p[1] * 9, p[2] * 9), 1.0, k))), sharp=50)
    for (x, z, yw, rl, pt, k) in ((-1.15, -4.35, 24, 9, 0, 1), (1.2, -4.45, -17, -10, 0, 2), (0.85, -5.95, 40, 0, 8, 3)):
        with sub((x, 0.05, z), yaw=yw, roll=rl, pitch=pt):
            rb("HoleSlab", -0.26, 0.26, -0.03, 0.03, -0.19, 0.2, 0.01, "ft_slab" if k % 2 else "ft_slab2")
    with sub((-0.5, 0.03, -5.5), yaw=28):
        revolve("MoleHill", [(-0.03, 0.0), (-0.02, 0.28), (0.02, 0.26), (0.07, 0.17), (0.09, 0.115), (0.085, 0.0)], (0, 0, 0), "y", "ft_soil2", 30, sharp=70, deform=lambda p, *_a: (p[0] * (1 + 0.2 * N3((p[0] * 9, 0, p[2] * 9), 1.0, 2)), p[1] + 0.02 * N3((p[0] * 20, 1, p[2] * 20), 1.0, 3) * (p[1] > 0.03), p[2] * (1 + 0.2 * N3((p[0] * 9, 0, p[2] * 9), 1.0, 2))))
        ball3("Mole", (0, 0.13, 0), 0.085, "ft_mole", 24, 1.25)
        tb("MoleSnout", (0, 0.152, -0.06), (0, 0.148, -0.118), 0.036, "ft_mole", 18, r1=0.02)
        ball3("MoleNose", (0, 0.15, -0.123), 0.018, "ft_nose", 14)
        for s in (-1, 1):
            hoop("MoleGlasses", [(-0.006, 0.02), (-0.006, 0.0265), (0.006, 0.0265), (0.006, 0.02)], (s * 0.032, 0.185, -0.0825), "z", "ft_ink", 20)
            tb("MoleLens", (s * 0.032, 0.185, -0.0735), (s * 0.032, 0.185, -0.085), 0.0215, "ft_lens", 18)
            tb("MoleEye", (s * 0.03, 0.184, -0.084), (s * 0.03, 0.184, -0.0915), 0.0055, "ft_ink", 10)
            tb("MoleArm", (s * 0.065, 0.12, -0.03), (s * 0.12, 0.1, -0.075), 0.023, "ft_mole", 14)
            for q in (-1, 0, 1):
                tb("MoleClaw", (s * 0.118 + q * 0.012, 0.102, -0.074), (s * 0.124 + q * 0.02, 0.084, -0.112), 0.011, "ft_nose", 8, r1=0.002)
        tb("MoleGlasses", (-0.008, 0.187, -0.084), (0.008, 0.187, -0.084), 0.004, "ft_ink", 8)
        revolve("MoleHat", [(0.205, 0.0), (0.2, 0.1), (0.206, 0.106), (0.213, 0.08), (0.25, 0.066), (0.272, 0.035), (0.278, 0.0)], (0, 0, 0.004), "y", "ft_hat", 26, sharp=50)
        tb("MoleLampRim", (0, 0.238, -0.066), (0, 0.24, -0.088), 0.0175, "ft_ir", 16)
        tb("MoleLampGlass", (0, 0.24, -0.084), (0, 0.2406, -0.0945), 0.0135, "ft_lens", 16)
    # --- limbs: two props under the trunk, a third torn off -------------------------------------------------------------------------
    limb3("Limb", [(0.05, 0.62, -2.0), (0.55, 0.52, -1.75), (1.0, 0.24, -1.4), (1.34, 0.02, -1.15)], 0.17, 0.075, 61, sides=16)
    limb3("Limb", [(-0.02, 0.7, 0.1), (-0.6, 0.58, 0.35), (-1.15, 0.28, 0.65), (-1.52, 0.02, 0.92)], 0.15, 0.065, 62, sides=16)
    limb3("LimbStub", [(0.04, 0.85, -1.05), (0.14, 1.1, -1.0), (0.26, 1.36, -0.92)], 0.15, 0.115, 63, sides=18)
    for k in range(15):     # the torn end
        a, r = k * 2.4, 0.095 * math.sqrt((k + 0.5) / 15)
        c = Vector((0.25, 1.33, -0.923)) + Vector((r * math.cos(a), -0.4 * r * math.cos(a), r * math.sin(a)))
        tb("Splinter", tuple(c), tuple(c + Vector((0.06, 0.13, 0.03)) * rnd.uniform(0.6, 1.9)), rnd.uniform(0.018, 0.026), "ft_cut", 8, r1=0.003)
    B = [([(0.0, 0.95, 2.9), (0.7, 1.35, 3.3), (1.25, 1.75, 3.8), (1.7, 1.95, 4.2)], 0.14, 1), ([(0.0, 0.98, 2.9), (-0.7, 0.85, 3.4), (-1.3, 0.55, 3.95), (-1.8, 0.42, 4.4)], 0.13, 2), ([(-0.1, 1.15, 4.2), (0.05, 1.28, 4.8), (0.4, 1.32, 5.5)], 0.13, 3),
         ([(0.08, 0.78, 1.5), (0.75, 0.7, 1.85), (1.3, 0.42, 2.3), (1.75, 0.22, 2.65)], 0.12, 4), ([(0.06, 0.85, 1.5), (-0.4, 1.3, 1.8), (-0.95, 1.8, 2.2), (-1.3, 2.1, 2.5)], 0.12, 5), ([(-0.1, 1.15, 4.2), (-0.5, 1.6, 4.6), (-1.0, 2.1, 5.0)], 0.1, 6)]
    for (P, r, k) in B:
        limb3("Bough", P, r, 0.03, 70 + k, sides=14)
    for k, P in enumerate(([(1.25, 1.75, 3.8), (1.5, 2.2, 3.7), (1.6, 2.6, 3.5)], [(-0.95, 1.8, 2.2), (-1.0, 2.25, 1.95), (-0.95, 2.55, 1.7)], [(1.3, 0.42, 2.3), (1.75, 0.6, 2.05), (2.15, 0.75, 1.95)], [(-1.3, 0.55, 3.95), (-1.75, 0.7, 3.5), (-2.2, 0.95, 3.25)], [(0.4, 1.32, 5.5), (0.5, 1.7, 5.9), (0.45, 2.0, 6.15)], [(-0.5, 1.6, 4.6), (-0.3, 2.1, 4.5), (-0.2, 2.5, 4.3)])):      # bare ends
        limb3("Bough", P, 0.035, 0.008, 80 + k, sides=9)
    # --- the crown: still green where the last roots hold, the rest gone brown --------------------------------------------------------------
    foliage("Crown", [((1.6, 1.85, 4.2), (0.82, 0.62, 0.84)), ((0.5, 1.4, 5.45), (0.86, 0.76, 0.8)), ((-1.2, 2.05, 2.6), (0.74, 0.52, 0.76)), ((0.35, 1.95, 4.65), (0.78, 0.6, 0.76)), ((1.6, 0.66, 2.75), (0.7, 0.5, 0.68)), ((1.35, 1.0, 5.0), (0.72, 0.62, 0.74)), ((0.9, 2.0, 3.75), (0.6, 0.46, 0.6))], 431, L=0.26, W=0.16, dens=62)
    foliage("CrownDry", [((-1.6, 0.74, 4.35), (0.8, 0.62, 0.84)), ((-0.85, 1.8, 4.85), (0.8, 0.64, 0.78)), ((-0.6, 0.8, 5.4), (0.78, 0.66, 0.72)), ((0.35, 0.62, 5.05), (0.66, 0.5, 0.64)), ((-1.45, 1.5, 4.0), (0.6, 0.48, 0.6))], 433, L=0.24, W=0.13, dens=58, mks=("ft_dead3", "ft_dead", "ft_dead2"), core="ft_dead3", bare=0.12, hang=0.8)
    # --- the tree house, now a bungalow -------------------------------------------------------------------------------------------------
    with sub((-0.02, 1.12, 1.95), yaw=8, roll=11, pitch=-6):
        for k in range(6):
            z = -0.42 + 0.165 * k
            board("HousePlank", (-0.52 + 0.05 * (k % 3), 0.09, z), (0.5 - 0.06 * ((k * 2) % 3), 0.09, z), 0.15, 0.026, (0, 1, 0), "ft_pl", "ft_slab2", 90 + k, 0.0, nails=(0.1, 0.8))
        for x in (-0.34, 0.02, 0.34):
            board("HouseJoist", (x, 0.034, -0.46), (x, 0.034, 0.46), 0.05, 0.09, (0, 1, 0), "ft_post", "ft_slab2", 98 + x, 0.0)
        for (x, z, h, rl) in ((-0.42, -0.4, 0.62, 4), (0.4, -0.4, 0.55, -6), (-0.42, 0.36, 0.66, 2), (0.4, 0.36, 0.3, 9)):
            with sub((x, 0.1, z), roll=rl):
                rb("HousePost", -0.027, 0.027, -0.004, h, -0.027, 0.027, 0.004, "ft_post")
        for k in range(4):              # one wall left, with its window gap
            y = 0.2 + 0.125 * k
            for (a, b) in (((-0.49, 0.47),) if k in (0, 3) else ((-0.49, -0.17), (0.15, 0.47))):
                board("HouseWall", (a + 0.012 * (k % 2), y, -0.44), (b, y + 0.006 * k, -0.44), 0.115, 0.022, (0, 0, -1), ("ft_curt", "ft_pl2", "ft_mail", "ft_pl2")[k], "ft_pl", 110 + k, 0.0, nails=(0.06, b - a - 0.06))
        sweep_tube("CurtainRod", [(-0.2, 0.515, -0.415), (0.18, 0.52, -0.415)], 0.006, "ft_ir", 8)
        for (a, b, sd) in ((-0.18, -0.07, 1), (0.06, 0.16, 2)):
            cloth("Curtain", lambda v, a=a: a, lambda v, b=b: b - 0.02 * v, lambda x: 0.512, 0.2, -0.408, "ft_curt", sd, nx=10, ny=6, amp=0.012)
        with sub((0.02, 0.7, -0.452), roll=-13):
            board("HouseSign", (-0.36, 0, 0), (0.36, 0, 0), 0.2, 0.02, (0, 0, -1), "ft_pl2", "ft_pl", 130, 0.0, nails=(0.04, 0.68))
            text_mesh("HouseSignText", "TREE HOUSE", 0.07, lambda u, v, w: (-u, 0.038 + v, -0.01 - w), 0.0065, "ft_ink", bold=0.03, res=2)
            text_mesh("HouseSignText", "BUNGALOW", 0.07, lambda u, v, w: (-u, -0.045 + v, -0.01 - w), 0.0065, "ft_flag", bold=0.03, res=2)
            loft_rings("HouseStrike", [[(x, 0.038 + 0.012 * x + q, -0.012 - h) for (q, h) in ((-0.007, 0.0), (-0.006, 0.0135), (0.006, 0.0135), (0.007, 0.0))] for x in (-0.27, 0.0, 0.27)], "ft_flag", sharp=40)
    # tire swing: rope over the green bough, tire on the ground
    S_ = smooth_path([(1.28, 1.7, 3.72), (1.36, 1.2, 3.5), (1.42, 0.6, 3.3), (1.3, 0.18, 3.1), (1.22, 0.1, 2.85), (1.24, 0.13, 2.45)], 6)
    sweep_tube("SwingRope", S_, 0.014, "ft_rope", 10)
    sweep_tube("SwingKnot", [(1.25 + 0.06 * math.cos(t) * 0.75, 1.745 + 0.07 * math.sin(t), 3.77 + 0.05 * math.cos(t) - 0.011 * (t - 6)) for t in [0.42 * i for i in range(30)]], 0.0145, "ft_rope", 8)
    # --- what it landed on: a mailbox, flat at one end, letters everywhere; the street sign -------------------------------------------
    with sub((-0.62, 0.0, -1.3), yaw=12):
        with sub((-0.04, 0.16, 0.0), roll=62):
            board("MailPost", (0, -0.16, 0), (0, 0.42, 0), 0.085, 0.085, (0, 0, -1), "ft_post", "ft_slab2", 7, 0.0)
        with sub((-0.26, 0.015, -0.02), yaw=-8, roll=-7):
            arch = lambda w, h: [(-w, 0.0)] + [(w * math.cos(t) * -1, h * 0.55 + h * 0.45 * math.sin(t)) for t in [math.pi * i / 14 for i in range(15)]] + [(w, 0.0)]
            S2 = [(-0.27, 0.13, 0.235), (-0.1, 0.13, 0.22), (0.05, 0.145, 0.15), (0.17, 0.155, 0.1), (0.26, 0.15, 0.115)]
            loft_rings("Mailbox", [[(x, y, z) for (x, y) in arch(w, h)] for (z, w, h) in S2], "ft_mail", sharp=40)
            loft_rings("MailboxMouth", [[(x, 0.013 + y, z) for (x, y) in arch(0.115, 0.205)] for z in (-0.2785, -0.262)], "ft_ink", sharp=40)
            loft_rings("MailboxRim", [[(x * k, y * k + (1 - k) * 0.1, z) for (x, y) in arch(0.134, 0.24)] for (k, z) in ((1.0, -0.262), (1.0, -0.284), (0.87, -0.284), (0.87, -0.262))], "ft_mail", cap=False, sharp=40)
            with sub((0.0, 0.004, -0.283), pitch=-82, roll=6):
                loft_rings("MailboxDoor", [[(x, y, z) for (x, y) in arch(0.128, 0.23)] for z in (-0.011, 0.0)], "ft_mail", sharp=40)
                tb("MailboxPull", (0, 0.2, -0.008), (0, 0.2, -0.03), 0.012, "ft_pole", 12)
            with sub((-0.141, 0.12, 0.0), pitch=35):
                rb("MailFlag", -0.0075, 0.005, -0.01, 0.17, -0.011, 0.011, 0.002, "ft_flag")
                rb("MailFlag", -0.0075, 0.005, 0.1, 0.17, -0.085, 0.0, 0.002, "ft_flag")
            for (x, y, yw, p_) in ((-0.03, 0.05, 8, -5), (0.03, 0.085, -14, -10), (0.0, 0.12, 4, -3)):
                with sub((x, y, -0.3), yaw=yw, pitch=p_):
                    rb("Letter", -0.075, 0.075, -0.003, 0.003, -0.05, 0.05, 0.001, "ft_env")
    for (x, z, yw, s) in ((-0.98, -1.85, 20, 1), (-1.3, -1.6, -35, 0), (-0.72, -2.05, 70, 1), (-1.5, -2.05, 10, 0), (-1.22, -1.1, 50, 1)):
        with sub((x, 0.0115, z), yaw=yw, roll=2):
            rb("Letter", -0.075, 0.075, -0.006, 0.003, -0.05, 0.05, 0.001, "ft_env")
            rb("Stamp", -0.065, -0.043, 0.0005, 0.0098, 0.018, 0.042, 0.001, "ft_flag")
            for q in (0.012, -0.004):
                rb("LetterLine", -0.01, 0.045 - 0.2 * abs(q), 0.0005, 0.0096, q - 0.003, q + 0.003, 0.0005, "ft_ink")
    sweep_tube("SignPole", smooth_path([(0.98, -0.01, 0.75), (0.95, 0.3, 0.68), (0.85, 0.5, 0.5), (0.7, 0.6, 0.28), (0.82, 0.78, -0.1), (0.98, 0.98, -0.45)], 6), 0.027, "ft_pole", 18)
    with sub((0.99, 1.0, -0.47), yaw=-66, roll=22):
        for (yw, t_, y) in ((0, "ELM ST", 0.06), (78, "OAK AV", 0.2)):
            with sub((0, y, 0), yaw=yw):
                slab("SignBlade", rrect(-0.3, 0.3, -0.058, 0.058, 0.014, 4), lambda u, v, w: (u, v, w), -0.006, 0.006, "ft_sign")
                for s in (-1, 1):
                    text_mesh("SignText", t_, 0.072, lambda u, v, w, s=s: (s * u, v, s * (0.006 + w)), 0.0065, "ft_wh", bold=0.02, res=2)
        # the blades stand on the pole's cap, one clamped over the other: nothing runs through the names
        tb("SignCap", (0, -0.05, 0), (0, -0.008, 0), 0.031, "ft_pole", 18)
        rb("SignSaddle", -0.07, 0.07, -0.012, 0.0165, -0.0135, 0.0135, 0.004, "ft_pole")
        rb("SignCross", -0.026, 0.026, 0.1035, 0.157, -0.026, 0.026, 0.005, "ft_pole")
    # --- small life --------------------------------------------------------------------------------------------------------------------
    for (z, a, r) in ((-2.95, 62, 0.15), (-2.62, 48, 0.12), (-2.35, 66, 0.1), (-3.2, 40, 0.1), (0.55, 130, 0.09), (0.75, 118, 0.07)):
        cx, cy, rr = ft_at(z)
        ar = math.radians(a)
        p = (cx + rr * 0.93 * math.cos(ar), cy + rr * 0.93 * math.sin(ar), z)
        revolve("Bracket", [(-0.016, 0.0), (-0.01, r * 0.85), (0.005, r), (0.024, r * 0.8), (0.04, r * 0.38), (0.044, 0.0)], p, "y", "ft_fun", 26, sharp=70)
        hoop("BracketRim", [(-0.014, r * 0.9), (0.004, r * 1.02), (0.0185, r * 0.95), (0.004, r * 0.9)], p, "y", "ft_fun2", 26, sharp=70)
    for k in range(46):
        x, z = rnd.uniform(-2.3, 2.3), rnd.uniform(1.0, 6.0)
        leaf3("FallenLeaf", (x, 0.012 + 0.004 * (k % 3), z), rnd.uniform(0, 360), rnd.uniform(0, 14), 0.14, 0.08, ("ft_dead", "ft_dead2", "leaf2")[k % 3], 0.5, 0.3, n=3, t=0.003)
    with sub((1.75, 0.0, -0.3), yaw=12):            # somebody put a cone out
        loft_rings("ConeBase", [[(x, y, z) for (x, z) in rrect(-w, w, -w, w, 0.03, 5)] for (y, w) in ((0.0, 0.17), (0.028, 0.17), (0.036, 0.155))], "ft_ink", sharp=40)
        revolve("Cone", [(0.03, 0.0), (0.03, 0.13), (0.5, 0.03), (0.505, 0.024), (0.5, 0.018), (0.42, 0.028), (0.42, 0.0)], (0, 0, 0), "y", "ft_cone", 30)
        for (y0, y1) in ((0.2, 0.28), (0.34, 0.4)):
            rr = lambda y: 0.13 - (y - 0.03) * 0.2128
            hoop("ConeBand", [(y0, rr(y0) - 0.004), (y0, rr(y0) + 0.0065), (y1, rr(y1) + 0.0065), (y1, rr(y1) - 0.004)], (0, 0, 0), "y", "ft_wh", 30)
    for (x, z, h, k) in ((1.35, -3.0, 0.3, 1), (-1.35, -2.6, 0.3, 2), (1.1, 1.3, 0.28, 3), (-0.9, 2.9, 0.3, 4), (1.6, -5.3, 0.32, 5), (-1.55, -4.8, 0.3, 6)):
        weeds((x, -0.004, z), 9, h, 4330 + k, r=0.05, mks=("leaf2", "leaf2", "moss"))
    parts = []
    for k in range(len(FT_SEGS) - 2):
        (a, ra), (b, rb_) = FT_SEGS[k], FT_SEGS[k + 1]
        parts.append(ring_pts(a, b, ra, rb_, 8))
    parts.append([tuple(_rot(0, -12, 0) @ Vector(p) + Vector((0.0, 0.0, -4.0))) for p in ring_pts((0.0, 0.95, -0.45), (0.0, 0.95, 0.2), 1.25, 1.35, 10)])
    at()
    col_parts(parts)
