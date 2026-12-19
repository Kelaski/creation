# bush: a hydrangea gone wild, heavy with mophead flowers, some browned. Somebody is keeping watch from
# inside it: a pair of binoculars pokes out, boots show underneath, a lunch box waits beside.
COLORS.update(roles({"bark": "wood", "leaf_dk": "green_deep", "leaf": "green_dk", "leaf_lt": "leaf", "bu_a": "pink", "bu_b": "lilac", "bu_c": "sky", "bu_d": "wall_cream", "bu_old": "caramel", "bu_st": "gunmetal", "bu_lens": "glass_paint", "bu_boot": "wood_dk", "bu_sole": "rubber", "bu_ball": "leaf_lt",
                     "bu_box": "red_dk", "bu_tin": "steel", "bu_wh": "paper"}))


def bush():
    at()
    rnd = random.Random(744)
    for k in range(8):
        a = k * 0.83
        limb3("Stem", [(0.07 * math.cos(a), -0.012, 0.07 * math.sin(a)), (0.16 * math.cos(a), 0.22, 0.16 * math.sin(a)), (0.34 * math.cos(a), 0.5, 0.34 * math.sin(a))], 0.022, 0.012, k, sides=9)
    C = [((0.0, 0.7, 0.0), (0.58, 0.47, 0.56)), ((0.34, 0.56, -0.2), (0.4, 0.36, 0.42)), ((-0.36, 0.54, 0.16), (0.4, 0.35, 0.42)), ((0.16, 0.5, 0.36), (0.38, 0.32, 0.34)), ((-0.24, 0.5, -0.34), (0.38, 0.32, 0.36)), ((0.06, 0.95, 0.08), (0.34, 0.26, 0.34))]
    foliage("Leaves", C, 741, L=0.15, W=0.105, dens=170, fold=0.3, hang=0.5)
    bms = {}
    heads = [((0.02, 1.16, 0.06), 0.1), ((0.36, 0.93, -0.22), 0.1), ((-0.36, 0.88, 0.1), 0.105), ((0.4, 0.8, 0.26), 0.09), ((-0.12, 1.02, -0.36), 0.1), ((-0.1, 0.94, 0.45), 0.1), ((0.68, 0.64, -0.26), 0.092), ((-0.7, 0.62, 0.24), 0.095), ((0.22, 0.66, 0.66), 0.09), ((-0.5, 0.64, -0.46), 0.095), ((0.45, 0.6, -0.56), 0.09), ((-0.42, 0.56, 0.55), 0.085), ((0.1, 0.52, -0.69), 0.075), ((-0.5, 0.95, -0.2), 0.08)]
    for q, (c, r) in enumerate(heads):
        mk = ("bu_a", "bu_b", "bu_c", "bu_a", "bu_old", "bu_b", "bu_c")[q % 7]
        ball3("BloomHeart", c, r * 0.86, mk, 14, 0.82, rings=7)
        for i, s in enumerate(on_ball(46, q, -0.6)):
            floret(bms, (c[0] + s.x * r * 0.9, c[1] + s.y * r * 0.78, c[2] + s.z * r * 0.9), (s.x + rnd.uniform(-0.25, 0.25), s.y + 0.12, s.z + rnd.uniform(-0.25, 0.25)), r * 0.34, mk if i % 6 else ("bu_d" if mk != "bu_old" else "bu_a"), seed=i)
    bloom_out("Bloom", bms)
    # the watcher
    with sub((0.05, 0.6, -0.62), yaw=6, pitch=-3):
        for s in (-1, 1):
            revolve("Binoculars", [(0.16, 0.0), (0.16, 0.024), (0.05, 0.026), (0.02, 0.036), (-0.045, 0.039), (-0.05, 0.042), (-0.062, 0.042), (-0.062, 0.034), (-0.048, 0.033), (-0.048, 0.0)], (s * 0.046, 0, 0), "z", "bu_st", 24)
            revolve("BinoLens", [(-0.046, 0.0), (-0.046, 0.0325), (-0.053, 0.03), (-0.057, 0.0)], (s * 0.046, 0, 0), "z", "bu_lens", 24)
        tb("BinoHinge", (0, 0.004, -0.02), (0, 0.004, 0.1), 0.013, "bu_st", 14)
        rb("BinoBridge", -0.04, 0.04, -0.006, 0.012, 0.005, 0.03, 0.003, "bu_st")
    for (x, yw) in ((-0.06, 12), (0.2, -16)):
        with sub((x, 0.0, -0.5), yaw=yw):
            loft_rings("BootSole", [[(a, y, b) for (a, b) in rrect(-0.056, 0.056, -0.176, 0.137, 0.049, 6)] for y in (0.0, 0.022)], "bu_sole", sharp=40)
            loft_rings("Boot", [[(a * k, y, b) for (a, b) in rrect(-0.048, 0.048, -0.162 * f, 0.125, 0.043, 6)] for (y, k, f) in ((0.016, 1.0, 1.0), (0.05, 1.0, 0.98), (0.075, 0.93, 0.8), (0.1, 0.9, 0.2), (0.2, 0.92, -0.05), (0.3, 1.0, -0.08))], "bu_boot", sharp=60)
            for j in range(3):
                tb("BootLace", (-0.022, 0.08 + 0.013 * j, -0.12 + 0.035 * j), (0.022, 0.08 + 0.013 * j, -0.12 + 0.035 * j), 0.0055, "bu_wh", 8)
    with sub((0.56, 0.0, -0.6), yaw=24):
        rb("LunchBox", -0.1, 0.1, 0.0, 0.07, -0.05, 0.05, 0.01, "bu_box")
        loft_rings("LunchLid", [[(x, 0.066 + 0.045 * math.sin(t), 0.05 * math.cos(t)) for t in [math.pi * i / 12 for i in range(13)]] for x in (-0.1, 0.1)], "bu_tin", sharp=40)
        sweep_tube("LunchGrip", smooth_path([(-0.04, 0.108, 0), (-0.035, 0.135, 0), (0.035, 0.135, 0), (0.04, 0.108, 0)], 4), 0.006, "bu_sole", 8)
        for x in (-0.06, 0.06):
            rb("LunchLatch", x - 0.01, x + 0.01, 0.048, 0.082, -0.0575, -0.045, 0.002, "bu_tin")
    for k in range(16):
        a = k * 2.4
        r = 0.6 + 0.012 * k
        leaf3("Petal", (r * math.cos(a), 0.018, r * math.sin(a)), a * 50, 6, 0.04, 0.032, ("bu_a", "bu_b", "bu_old")[k % 3], 0.4, 0.3, n=3)
    ball3("TennisBall", (-0.62, 0.033, -0.42), 0.033, "bu_ball", 18)
