# road_blowout: a blast hole in the road that the town has quietly given up on. Asphalt peeled back in slabs
# over its gravel bed, scorched tar, cracks running out; in the middle, the city's newest park: one sapling,
# one bench made for a doll, one sign.
COLORS.update(roles({"rb_burn": "black", "rb_grav": "stone_dk", "rb_dirt": "dirt", "rb_soil": "soil", "rb_asp": "asphalt", "rb_side": "gunmetal", "rb_line": "amber", "rb_crk": "black", "rb_grit": "stone_dk", "rb_grit2": "asphalt", "rb_w": "wood_lt", "rb_w2": "wood", "rb_wh": "paper", "rb_red": "red_dk", "rb_gr": "green_dk", "rb_ink": "black", "rb_rope": "wall_cream",
                     "bark": "wood_dk", "leaf_dk": "green_dk", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "rb_fl": "amber", "rb_fl2": "pink"}))


def road_hole(R, seed, rings_=2):
    """The broken ground itself: burn, gravel, dirt, dark soil, then the road thrown back round the rim."""
    rnd = random.Random(seed)
    blot("Burn", (0, -0.004, 0), R * 1.36, R * 1.2, seed + 1, "rb_burn", 0.0115, 0.45, 110)
    blot("Gravel", (0, -0.004, 0), R * 1.12, R * 0.98, seed + 2, "rb_grav", 0.0245, 0.25, 96)
    blot("Dirt", (0, -0.004, 0), R * 0.92, R * 0.8, seed + 3, "rb_dirt", 0.0385, 0.25, 90)
    blot("Soil", (R * 0.06, -0.004, -R * 0.04), R * 0.62, R * 0.52, seed + 4, "rb_soil", 0.054, 0.35, 80)
    grit3("Pebble", (0, 0.015, 0), R * 0.5, R * 1.15, int(60 * R), seed + 5, ("rb_grit", "rb_dirt", "rb_grit"), 0.012, 0.034, 0.88)
    n = int(7 + R * 4)
    for j in range(rings_):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * j + rnd.uniform(-0.16, 0.16)) / n
            q = R * (0.98 + 0.27 * j) * rnd.uniform(0.95, 1.06)
            if rnd.random() < 0.12 + 0.2 * j:
                continue
            s = (0.17 + 0.07 * R) * rnd.uniform(0.75, 1.15) * (1 - 0.22 * j)
            t = 0.048 - 0.012 * j
            tip = rnd.uniform(7, 15) if j == 0 else rnd.uniform(-5, 4)
            # tipped up toward the hole: +x of the slab points outward
            o = broken_slab("Slab", shatter(s, seed + 40 * j + k, rnd.choice((5, 6, 7)), rnd.uniform(0.75, 1.2)), t, "rb_asp", "rb_side", seed + k, (q * math.cos(a), 0.008 + (math.sin(math.radians(abs(tip))) * s * 0.75), q * math.sin(a) * 0.88), yaw=-math.degrees(a), tip=-tip, lean=rnd.uniform(-4, 4))
    grit3("Crumb", (0, 0.0, 0), R * 1.1, R * 1.75, int(46 * R), seed + 6, ("rb_side", "rb_grit2", "rb_grit"), 0.012, 0.042, 0.9)
    m = int(5 + R * 2)
    for k in range(m):
        a = 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / m
        r0, r1 = R * 1.15, R * rnd.uniform(1.55, 1.95)
        b = rnd.uniform(-0.25, 0.25)
        P = [(r0 * math.cos(a), r0 * math.sin(a) * 0.9), ((r0 + r1) / 2 * math.cos(a + b * 0.8), (r0 + r1) / 2 * math.sin(a + b * 0.8) * 0.9), (r1 * math.cos(a + b), r1 * math.sin(a + b) * 0.9)]
        crack3("Crack", P, 0.02 + 0.006 * R, seed + 70 + k, "rb_crk", h=0.0155, taper=1)
        q = Vector(P[1])
        crack3("Crack", [tuple(q), tuple(q + Vector((math.cos(a + 0.9), math.sin(a + 0.9))) * R * 0.28)], 0.011, seed + 90 + k, "rb_crk", h=0.0155, taper=1)


def rb_plant(x, z, k, h):
    sweep_tube("FlowerStem", smooth_path([(x, 0.02, z), (x + 0.01, h * 0.6, z), (x - 0.005, h, z + 0.01)], 4), 0.004, "rb_gr", 7)
    for j in range(5):
        leaf3("FlowerLeaf", (x, 0.05, z), j * 72 + 31 * k, 24, 0.11, 0.035, "rb_gr", 0.9, 0.3, n=4, t=0.0035, wave=0.1)


def road_blowout():
    at()
    R = 1.4
    road_hole(R, int(_os.environ.get("WSEED", 6100)))
    rnd = random.Random(61)
    x, z = -0.3, 0.2           # the park
    revolve("Mound", [(0.03, 0.3), (0.062, 0.26), (0.09, 0.14), (0.1, 0.0)], (x, 0, z), "y", "rb_soil", 26, deform=lambda p, *_a: (p[0], p[1] + 0.02 * N3((p[0] * 11, 2, p[2] * 11), 1.0, 3) * (p[1] > 0.03), p[2]))
    limb3("Sapling", [(x, 0.05, z), (x + 0.03, 0.45, z + 0.01), (x - 0.01, 0.85, z - 0.01), (x + 0.03, 1.25, z)], 0.026, 0.011, 3, sides=12)
    for (P, k) in (([(x + 0.02, 0.7, z), (x + 0.15, 0.88, z + 0.06), (x + 0.24, 1.08, z + 0.08)], 1), ([(x, 0.85, z), (x - 0.13, 1.0, z - 0.06), (x - 0.2, 1.17, z - 0.1)], 2), ([(x + 0.01, 1.0, z), (x + 0.02, 1.12, z - 0.12), (x, 1.28, z - 0.17)], 3)):
        limb3("Sapling", P, 0.012, 0.005, 10 + k, sides=8)
    foliage("Leaves", [((x + 0.05, 1.38, z - 0.02), (0.27, 0.24, 0.27)), ((x + 0.25, 1.14, z + 0.09), (0.19, 0.16, 0.19)), ((x - 0.21, 1.22, z - 0.1), (0.19, 0.16, 0.19))], 64, L=0.11, W=0.07, dens=230, fold=0.28)
    tb("Stake", (x + 0.11, 0.02, z - 0.03), (x + 0.1, 0.72, z - 0.025), 0.013, "rb_w", 12)
    sweep_tube("Tie", [(x + 0.06 + 0.062 * math.cos(t), 0.55, z - 0.014 + 0.03 * math.sin(t)) for t in [2 * math.pi * i / 20 for i in range(20)]], 0.005, "rb_red", 8, closed=True)
    with sub((0.45, 0.044, 0.3), yaw=148):        # the bench
        for k in range(3):
            rb("BenchSlat", -0.2, 0.2, 0.135, 0.15, -0.085 + 0.052 * k, -0.041 + 0.052 * k, 0.003, "rb_gr")
        for k in range(2):
            with sub((0, 0.19 + 0.052 * k, 0.083 + 0.012 * k), pitch=-13):
                rb("BenchBack", -0.2, 0.2, -0.021, 0.021, -0.007, 0.007, 0.003, "rb_gr")
        for s in (-1, 1):
            sweep_tube("BenchLeg", smooth_path([(s * 0.15, 0.0, -0.09), (s * 0.15, 0.12, -0.075), (s * 0.15, 0.13, 0.05), (s * 0.15, 0.29, 0.108)], 5), 0.0095, "rb_ink", 8)
            tb("BenchLeg", (s * 0.15, 0.0, 0.07), (s * 0.15, 0.135, 0.05), 0.0095, "rb_ink", 8)
    with sub((-0.72, 0.03, -0.5), yaw=14, roll=-4):
        board("SignPost", (0, -0.01, 0.015), (0, 0.5, 0.015), 0.04, 0.025, (0, 0, -1), "rb_w", "rb_w2", 5, 0.0)
        board("Sign", (-0.24, 0.42, -0.007), (0.24, 0.42, -0.007), 0.25, 0.018, (0, 0, -1), "rb_gr", "rb_w", 6, 0.1, nails=())
        text_mesh("SignText", "CITY PARK", 0.068, lambda u, v, w: (-u, 0.452 + v, -0.016 - w), 0.0068, "rb_wh", bold=0.03, res=3)
        text_mesh("SignText", "NO DIGGING", 0.042, lambda u, v, w: (-u, 0.362 + v, -0.016 - w), 0.0068, "rb_wh", bold=0.03, res=3)
    ps = []                     # its fence: twigs and string
    for k in range(11):
        a = 2 * math.pi * k / 11 + 0.15
        p = Vector((0.0 + 0.82 * math.cos(a), 0.0, 0.0 + 0.68 * math.sin(a)))
        if k == 8:
            continue
        ln = Vector((0.03 * math.sin(k * 2.2), 0, 0.03 * math.cos(k * 1.7)))
        limb3("FencePost", [tuple(p + Vector((0, 0.01, 0))), tuple(p + ln * 0.5 + Vector((0, 0.12, 0))), tuple(p + ln + Vector((0, 0.24, 0)))], 0.011, 0.008, 30 + k, "rb_w2", sides=8)
        ps.append((k, p + ln * 0.82 + Vector((0, 0.2, 0))))
    for (k0, a), (k1, b) in zip(ps, ps[1:] + ps[:1]):
        if (k1 - k0) % 11 == 1:
            sweep_tube("FenceString", [tuple(a.lerp(b, t) - Vector((0, 0.035 * math.sin(math.pi * t), 0))) for t in [i / 8 for i in range(9)]], 0.0035, "rb_rope", 6)
        sweep_tube("FenceString", [tuple(a + Vector((0.0135 * math.cos(t), 0.0006 * t - 0.003, 0.0135 * math.sin(t)))) for t in [0.7 * i for i in range(19)]], 0.0035, "rb_rope", 6)
    bms = {}
    for k, (fx, fz, h) in enumerate(((0.2, -0.42, 0.17), (0.42, -0.2, 0.2), (-0.1, -0.46, 0.15), (-0.52, 0.42, 0.18), (0.08, 0.5, 0.16), (0.62, -0.02, 0.14))):
        rb_plant(fx, fz, k, h)
        for (n_, r, y, l) in ((9, 0.034, 0.002, 0.2), (7, 0.024, 0.008, 0.6)):
            floret(bms, (fx - 0.005, h + y, fz + 0.01), (0.1, 1, -0.3), r, "rb_fl" if k % 2 else "rb_fl2", petals=n_, w=0.8, lift=l, seed=k)
        ball3("FlowerHeart", (fx - 0.005, h + 0.008, fz + 0.01), 0.0105, "rb_red" if k % 2 else "rb_fl", 10, 0.8, rings=5)
    bloom_out("Flower", bms)
    for k in range(13):
        a, q = k * 2.4, R * (0.45 + 0.55 * ((k * 5) % 7) / 7)
        weeds((q * math.cos(a), 0.014, q * math.sin(a) * 0.86), 8, rnd.uniform(0.18, 0.36), 6140 + k, r=0.045)
