# tree_pit: a street tree's iron grate, sun-ray slots round the trunk, one quarter heaved up by a root.
# The tree itself is a dead stick, still staked, with a plaster, a get-well balloon and suckers that
# have not given up.
COLORS.update(roles({"bark": "wood_dk", "tp_ir": "gunmetal", "tp_fr": "steel_dk", "tp_soil": "soil", "tp_cut": "cardboard", "tp_st": "wood_lt", "tp_tie": "rubber", "tp_pl": "caramel", "tp_pl2": "wall_cream", "tp_bal": "red_dk", "tp_str": "paper", "tp_tag": "paper", "tp_ink": "black", "tp_can": "denim", "tp_tin": "steel_lt", "tp_gum": "pink",
                     "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "tp_sk": "leaf_lt", "tp_butt": "wall_cream"}))


def tp_quarter():
    """One quarter of the grate, its inner corner at the origin, 0.66 m a side, slots fanning from the trunk."""
    N, r0 = 0.664, 0.2
    cut = lambda a, r: (r * math.cos(a), r * math.sin(a))
    edge = lambda a: N / max(math.cos(a), math.sin(a))
    nb = 9
    T, B = 0.03, 0.004
    H_ = math.pi / 2

    def bar(P):
        loft_rings("Grate", [[(x, B, z) for (x, z) in P], [(x, T - 0.003, z) for (x, z) in P]] + [[(x + (cx_ - x) * k, T, z + (cz_ - z) * k) for (x, z) in P] for (cx_, cz_, k) in [(sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P), 0.02)]], "tp_ir", sharp=35)
    for k in range(nb + 1):         # rays
        a = H_ * k / nb
        w0, w1 = 0.0085, 0.02
        a = min(max(a, 0.045), H_ - 0.045)
        c, s = math.cos(a), math.sin(a)
        e = edge(a) - 0.012
        bar([(c * r0 + s * w0, s * r0 - c * w0), (c * e + s * w1, s * e - c * w1), (c * e - s * w1, s * e + c * w1), (c * r0 - s * w0, s * r0 + c * w0)][::1])
    # rims: the trunk ring, a middle ring and the outside frame, a little lower than the rays
    for (ra, rb_) in ((0.185, 0.222), (0.43, 0.456)):
        n = 22
        loft_rings("GrateRing", [[(*[q for q in (cut(a, ra)[0],)], 0.002, cut(a, ra)[1]), (cut(a, rb_)[0], 0.002, cut(a, rb_)[1]), (cut(a, rb_)[0], 0.0235, cut(a, rb_)[1]), (cut(a, ra)[0], 0.0235, cut(a, ra)[1])] for a in [0.012 + (H_ - 0.024) * i / n for i in range(n + 1)]], "tp_ir", sharp=35)
    rb("GrateFrame", N - 0.034, N, 0.0, 0.0365, 0.004, N, 0.004, "tp_ir")
    rb("GrateFrame", 0.004, N - 0.03, 0.0, 0.0365, N - 0.034, N, 0.004, "tp_ir")
    rb("GrateFrame", r0 - 0.005, N - 0.03, 0.0, 0.0365, 0.003, 0.021, 0.004, "tp_ir")
    rb("GrateFrame", 0.003, 0.021, 0.0, 0.0365, r0 - 0.005, N - 0.03, 0.004, "tp_ir")


def tree_pit():
    at()
    for s in (-1, 1):           # the angle iron it sits in
        rb("PitFrame", -0.69, 0.69, -0.012, 0.026, *sorted((s * 0.69, s * 0.671)), 0.003, "tp_fr")
        rb("PitFrame", *sorted((s * 0.69, s * 0.671)), -0.012, 0.026, -0.672, 0.672, 0.003, "tp_fr")
    blot("PitSoil", (0.0, -0.006, 0.0), 0.655, 0.655, 3, "tp_soil", 0.0145, 0.02, 80)
    for k in range(4):
        heave = k == 2
        with sub((0, 0.008 + (0.004 if heave else 0.0), 0), yaw=90 * k, pitch=0):
            if heave:
                with sub((0.004, 0.0, 0.004), yaw=0, roll=5.5, pitch=-5.5):
                    tp_quarter()
            else:
                tp_quarter()
    limb3("Root", [(0.08, 0.03, 0.1), (-0.22, 0.032, -0.2), (-0.42, 0.045, -0.36), (-0.6, 0.0, -0.55)], 0.034, 0.016, 5, sides=12)
    revolve("Mound", [(0.0, 0.2), (0.012, 0.19), (0.04, 0.13), (0.056, 0.07), (0.058, 0.0)], (0, 0, 0), "y", "tp_soil", 30, deform=lambda p, *_a: (p[0], p[1] + 0.012 * N3((p[0] * 14, 0, p[2] * 14), 1.0, 2) * (1 if p[1] > 0.02 else 0), p[2]))
    limb3("Trunk", [(0.0, 0.02, 0.0), (0.012, 0.2, 0.004), (0.0, 0.4, -0.004), (0.03, 0.585, 0.0)], 0.058, 0.045, 3, sides=20, flare=((30, 0.05), (150, 0.04), (270, 0.05)), flare_h=0.1)
    # snapped: long splinters, pale inside
    rnd = random.Random(8)
    tb("TrunkHeart", (0.029, 0.565, 0.0), (0.031, 0.592, 0.0), 0.039, "tp_cut", 18)
    for k in range(13):
        a, r = k * 2.4, 0.036 * math.sqrt((k + 0.5) / 13)
        c = (0.03 + r * math.cos(a), 0.575, r * math.sin(a))
        h = rnd.uniform(0.03, 0.085) * (1.5 if math.cos(a - 0.5) > 0.3 else 0.8)
        tb("Splinter", c, (c[0] + 0.012 + rnd.uniform(-0.008, 0.008), c[1] + h, c[2] + rnd.uniform(-0.008, 0.008)), rnd.uniform(0.009, 0.013), "tp_cut", 7, r1=0.0015)
    limb3("Twig", [(0.04, 0.5, 0.0), (0.12, 0.56, -0.05), (0.2, 0.66, -0.07)], 0.015, 0.007, 12, sides=9)
    limb3("Twig", [(-0.01, 0.42, 0.0), (-0.09, 0.5, 0.05), (-0.13, 0.6, 0.05)], 0.013, 0.006, 13, sides=9)
    for k, (a0, a1) in enumerate(((40, -38), (-40, 42))):      # crossed plasters
        P = []
        for i in range(9):
            t = i / 8 - 0.5
            an = math.radians(-90 + 62 * t)
            P.append((an, 0.3 + (0.085 * t) * (1 if k else -1) * 1.3))
        R = []
        for (an, y) in P:
            rr = 0.057 + 0.007 * k
            ny, up = 0.017, 1 if k else -1
            R.append([(0.006 + q * math.cos(an), y + h, q * math.sin(an)) for (q, h) in ((rr, -ny), (rr + 0.006, -ny * 0.9), (rr + 0.0068, 0), (rr + 0.006, ny * 0.9), (rr, ny), (rr - 0.012, 0))])
        loft_rings("Plaster", R, "tp_pl" if k else "tp_pl2", sharp=50)
    # two stakes, rubber ties
    for (x, z, h, k) in ((0.24, 0.02, 0.97, 1), (-0.235, -0.02, 0.82, 2)):
        tb("Stake", (x, 0.0, z), (x * 0.97, h - 0.03, z), 0.0235, "tp_st", 18)
        tb("Stake", (x * 0.97, h - 0.031, z), (x * 0.97, h, z), 0.0235, "tp_st", 18, r1=0.017)
        y = 0.43 if k == 1 else 0.4
        s = 1 if x > 0 else -1
        A, B = Vector((x * 0.985, y, z)), Vector((0.004, y, 0.0))
        lp = []
        for i in range(28):         # one loop round both, pinched in the middle
            t = 2 * math.pi * i / 28
            u = 0.5 + 0.5 * math.cos(t)
            c = B.lerp(A, u)
            r = 0.064 if u < 0.5 else 0.033
            lp.append((c.x + s * math.cos(t) * r * abs(math.cos(t)) ** 0.5, y, c.z + math.sin(t) * (0.016 + (r - 0.016) * abs(2 * u - 1) ** 2 + 0.02 * abs(2 * u - 1))))
        sweep_tube("Tie", lp, 0.0085, "tp_tie", 8, closed=True)
    # get well soon
    S_ = smooth_path([(0.233, 0.9, 0.02), (0.262, 0.885, -0.02), (0.31, 0.8, -0.07), (0.335, 0.7, -0.1), (0.35, 0.56, -0.11)], 5)
    sweep_tube("String", S_, 0.0024, "tp_str", 6)
    sweep_tube("String", [(0.233 + 0.0255 * math.cos(t), 0.9 + 0.003 * math.sin(2 * t), 0.02 + 0.0255 * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]], 0.0026, "tp_str", 6, closed=True)
    with sub((0.35, 0.47, -0.11), yaw=15, roll=8):        # gone soft, hanging
        revolve("Balloon", [(-0.115, 0.0), (-0.11, 0.03), (-0.085, 0.066), (-0.04, 0.084), (0.0, 0.08), (0.045, 0.054), (0.07, 0.026), (0.083, 0.009), (0.09, 0.008), (0.098, 0.015), (0.098, 0.0)], (0, 0, 0), "y", "tp_bal", 30, sharp=70, deform=lambda p, *_a: (p[0] * (1 + 0.04 * math.sin(math.atan2(p[2], p[0]) * 5) * (1 if p[1] > 0.01 else 0)), p[1], p[2] * 0.9))
        text_mesh("BalloonText", "GET WELL", 0.028, lambda u, v, w: (-u, -0.032 + v, -0.9 * math.sqrt(max(1e-5, 0.0835 ** 2 - u * u)) - w + 0.001), 0.0065, "tp_str", bold=0.05, res=2)
        text_mesh("BalloonText", "SOON", 0.028, lambda u, v, w: (-u, -0.066 + v, -0.9 * math.sqrt(max(1e-5, 0.077 ** 2 - u * u)) - w + 0.002), 0.0065, "tp_str", bold=0.05, res=2)
    for (k, (x, z, dx, dz, h)) in enumerate(((0.09, -0.06, 0.1, -0.07, 0.4), (-0.09, 0.05, -0.1, 0.05, 0.3), (-0.02, 0.11, -0.03, 0.12, 0.36), (0.07, 0.1, 0.1, 0.1, 0.27))):
        P = [(x * 0.7, 0.02, z * 0.7), (x + dx * 0.4, h * 0.55, z + dz * 0.4), (x + dx, h, z + dz)]
        S_ = smooth_path(P, 5)
        sweep_tube("Sucker", S_, 0.0062, "tp_sk", 8, r1=0.003)
        for j in range(2, len(S_)):
            leaf3("SuckerLeaf", S_[j], 137 * j + 50 * k, 28, 0.085, 0.05, ("leaf", "leaf_lt")[j % 2], 0.5, 0.28, n=4, t=0.003)
    with sub((-0.34, 0.076, 0.3), yaw=30, roll=90):
        revolve("Can", [(-0.058, 0.0), (-0.058, 0.02), (-0.055, 0.026), (-0.046, 0.0315), (0.046, 0.0315), (0.055, 0.026), (0.058, 0.026), (0.058, 0.0225), (0.052, 0.022), (0.052, 0.0)], (0, 0, 0), "y", "tp_can", 24)
        for y in (-0.0565, 0.0565):
            hoop("CanRim", [(y - 0.004, 0.0235), (y - 0.004, 0.0285), (y + 0.004, 0.0285), (y + 0.004, 0.0235)], (0, 0, 0), "y", "tp_tin", 24)
    for (x, z, yw) in ((0.4, -0.3, 20), (0.46, -0.2, 110)):
        c, s = math.cos(math.radians(yw)), math.sin(math.radians(yw))
        tb("Butt", (x - 0.016 * c, 0.047, z - 0.016 * s), (x + 0.016 * c, 0.047, z + 0.016 * s), 0.0065, "tp_butt", 10)
        tb("ButtTip", (x + 0.016 * c, 0.047, z + 0.016 * s), (x + 0.03 * c, 0.046, z + 0.03 * s), 0.0063, "tp_pl", 10)
    for (x, z, h, k) in ((-0.5, -0.28, 0.2, 1), (-0.22, 0.52, 0.24, 2), (0.55, -0.48, 0.2, 3), (0.42, 0.55, 0.26, 4), (0.5, 0.12, 0.16, 5)):
        weeds((x, 0.0, z), 7, h, 7810 + k, r=0.035)
    col_parts([[(0.02 + 0.08 * math.cos(2 * math.pi * i / 6), y, 0.08 * math.sin(2 * math.pi * i / 6)) for y in (0.0, 0.6) for i in range(6)]])
