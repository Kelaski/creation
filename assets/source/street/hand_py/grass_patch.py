# grass_patch: a clump nobody has mown since the town emptied: three lengths of grass, seed heads, dandelions
# (one blown), a lost golf ball's worth of hope and a snail on his way through.
COLORS.update(roles({"leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "gp_dry": "caramel", "gp_seed": "cardboard", "gp_y": "amber", "gp_g": "green_dk", "gp_puff": "paper", "gp_can": "red_dk", "gp_tin": "steel_lt", "gp_shell": "wood", "gp_shell2": "wall_cream", "gp_body": "cardboard", "gp_ink": "black"}))


def grass_patch():
    at()
    rnd = random.Random(61)
    for k in range(26):
        a = k * 2.4
        r = 0.145 * math.sqrt(k)
        x, z = r * math.cos(a) * 0.95, r * math.sin(a) * 0.95
        weeds((x, -0.004, z), 13 if k < 10 else 10, (0.5 if k < 6 else 0.36) * rnd.uniform(0.8, 1.15), 700 + k, r=0.06, base="Blades")
    for k in range(9):       # seed heads
        a = k * 2.2 + 0.4
        x, z = 0.36 * math.cos(a) * rnd.uniform(0.3, 1), 0.36 * math.sin(a) * rnd.uniform(0.3, 1)
        lx, lz = 0.12 * math.cos(a), 0.12 * math.sin(a)
        h = rnd.uniform(0.42, 0.56)
        P = [(x, 0.0, z), (x + lx * 0.3, h * 0.6, z + lz * 0.3), (x + lx, h, z + lz)]
        sweep_tube("SeedStem", smooth_path(P, 4), 0.0035, "gp_dry", 6)
        d = (Vector(P[2]) - Vector(P[1])).normalized()
        for j in range(7):
            c = Vector(P[2]) + d * (0.013 * j - 0.03)
            for s in (-1, 1):
                sd = d.cross(Vector((math.cos(a + j * 0.9), 0.2, math.sin(a + j * 0.9)))).normalized() * s
                tb("Seed", tuple(c), tuple(c + sd * 0.0125 + d * 0.016), 0.0045, "gp_seed", 6, r1=0.001)
    bms = {}
    for (k, (x, z, h)) in enumerate(((0.52, -0.3, 0.2), (-0.45, -0.42, 0.17), (-0.6, 0.25, 0.22), (0.3, 0.56, 0.18), (0.62, 0.2, 0.25))):
        sweep_tube("DandelionStem", smooth_path([(x, -0.004, z), (x + 0.012, h * 0.5, z), (x, h, z + 0.01)], 4), 0.0045, "gp_g", 8)
        for j in range(6):
            leaf3("DandelionLeaf", (x, 0.004, z), j * 60 + 20 * k, 22, 0.13, 0.04, "gp_g", 0.9, 0.3, n=5, t=0.0035, wave=0.12)
        if k in (1, 4):      # a clock
            ball3("Clock", (x, h + 0.022, z + 0.01), 0.014, "gp_seed", 10)
            for s in on_ball(34, k, -0.85 if k == 1 else 0.1):
                c = Vector((x, h + 0.022, z + 0.01))
                tb("ClockRay", tuple(c + s * 0.01), tuple(c + s * 0.036), 0.0012, "gp_puff", 4)
                floret(bms, tuple(c + s * 0.035), tuple(s), 0.0105, "gp_puff", petals=5, w=0.4, lift=0.5)
        else:
            revolve("DandelionCup", [(-0.012, 0.0), (-0.01, 0.008), (0.004, 0.012), (0.004, 0.0)], (x, h, z + 0.01), "y", "gp_g", 12)
            for (n_, r, y, l) in ((11, 0.033, 0.004, 0.15), (9, 0.026, 0.0085, 0.45), (6, 0.017, 0.0125, 0.8)):
                floret(bms, (x, h + y, z + 0.01), (0.1, 1, 0.05), r, "gp_y", petals=n_, w=0.8, lift=l, seed=n_)
    bloom_out("Dandelion", bms)
    with sub((-0.22, 0.0, -0.62), yaw=35):     # the snail
        sweep_tube("Snail", smooth_path([(0.065, 0.006, 0), (0.0, 0.0125, 0), (-0.05, 0.014, 0), (-0.072, 0.03, 0)], 4), 0.012, "gp_body", 12, r1=0.011)
        for s in (-1, 1):
            tb("SnailHorn", (-0.074, 0.034, s * 0.004), (-0.09, 0.056, s * 0.011), 0.0026, "gp_body", 8)
            ball3("SnailEye", (-0.0905, 0.057, s * 0.0112), 0.0042, "gp_ink", 8, rings=5)
        sweep_tube("SnailShell", [((0.03 - 0.0034 * t) * math.cos(t) + 0.008, 0.042 + (0.03 - 0.0034 * t) * math.sin(t), 0.006 * math.sin(t * 0.5)) for t in [8.2 * i / 40 for i in range(41)]], 0.0165, "gp_shell", 12, r1=0.005)
        for s in (-1, 1):
            tb("SnailEye2", (0.009, 0.043, s * 0.004), (0.009, 0.043, s * 0.0185), 0.0065, "gp_shell2", 12)
    with sub((0.42, 0.03, -0.62), yaw=-30, roll=90):     # a flattened can
        revolve("Can", [(-0.058, 0.0), (-0.058, 0.02), (-0.055, 0.026), (-0.046, 0.0315), (0.046, 0.0315), (0.055, 0.026), (0.058, 0.026), (0.058, 0.0225), (0.052, 0.022), (0.052, 0.0)], (0, 0, 0), "y", "gp_can", 24, deform=lambda p, i=0, k=0: (p[0] * (1 - 0.35 * math.exp(-(p[1] / 0.03) ** 2)), p[1], p[2]))
        for y in (-0.0565, 0.0565):
            hoop("CanRim", [(y - 0.004, 0.0235), (y - 0.004, 0.0285), (y + 0.004, 0.0285), (y + 0.004, 0.0235)], (0, 0, 0), "y", "gp_tin", 24)
