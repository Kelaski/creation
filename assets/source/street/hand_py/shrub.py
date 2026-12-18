# shrub: a dried-up berry bush that has caught whatever blew past: a carrier bag, a crisp packet, half a
# kite string. A nest in it, three eggs, one of them a golf ball.
COLORS.update(roles({"bark": "wood_dk", "leaf_dk": "green_dk", "leaf": "moss", "leaf_lt": "leaf", "sh_dry": "caramel", "sh_ber": "red_dk", "sh_bag": "paper", "sh_bagr": "red_dk", "sh_pk": "orange", "sh_pk2": "amber", "sh_nest": "wood", "sh_nest2": "cardboard", "sh_egg": "sky", "sh_golf": "paper", "sh_lf": "caramel"}))


def shrub():
    at()
    rnd = random.Random(104)
    for k in range(9):
        a = k * 0.72
        u = 0.5 + 0.5 * (k % 2)
        limb3("Stem", [(0.03 * math.cos(a), -0.012, 0.03 * math.sin(a)), (0.13 * math.cos(a), 0.16, 0.13 * math.sin(a)), (0.3 * math.cos(a + 0.2), 0.28 + 0.16 * u, 0.3 * math.sin(a + 0.2))], 0.017, 0.007, k, sides=9)
    for k in range(7):        # bare tips
        a = k * 0.92 + 0.3
        limb3("Twig", [(0.28 * math.cos(a), 0.38, 0.28 * math.sin(a)), (0.38 * math.cos(a), 0.52, 0.38 * math.sin(a)), (0.45 * math.cos(a + 0.15), 0.6 + 0.08 * (k % 2), 0.45 * math.sin(a + 0.15))], 0.008, 0.003, 20 + k, sides=7)
    foliage("Leaves", [((-0.13, 0.36, 0.0), (0.31, 0.25, 0.3)), ((0.18, 0.32, -0.08), (0.28, 0.23, 0.28)), ((0.02, 0.4, 0.17), (0.27, 0.22, 0.26)), ((-0.04, 0.34, -0.22), (0.24, 0.2, 0.22))], 101, L=0.085, W=0.045, dens=520, fold=0.3, hang=0.2, out=0.6, bare=0.1)
    for q, s in enumerate(on_ball(15, 5, 0.0)):     # berries in threes
        c = (s.x * 0.37 + 0.0, 0.36 + s.y * 0.24, s.z * 0.37 - 0.02)
        for j in range(3):
            ball3("Berry", (c[0] + 0.02 * math.cos(j * 2.1 + q), c[1] + 0.012 * (j == 1), c[2] + 0.02 * math.sin(j * 2.1 + q)), 0.0145, "sh_ber", 10, rings=5)
    with sub((0.02, 0.585, 0.04)):      # the nest
        for k in range(26):
            a0, r, y = k * 0.83, 0.085 + 0.018 * math.sin(k * 1.9), -0.028 + 0.0021 * k
            sweep_tube("Nest", [(r * math.cos(a0 + t) * (1 + 0.05 * math.sin(t * 3 + k)), y + 0.008 * math.sin(t * 2 + k), r * math.sin(a0 + t)) for t in [2.6 * i / 9 for i in range(10)]], 0.0075, "sh_nest" if k % 3 else "sh_nest2", 6)
        revolve("NestBed", [(-0.045, 0.0), (-0.035, 0.07), (-0.005, 0.085), (-0.018, 0.05), (-0.022, 0.0)], (0, 0, 0), "y", "sh_nest", 20)
        for (x, z, mk) in ((-0.026, 0.01, "sh_egg"), (0.026, 0.014, "sh_egg"), (0.002, -0.03, "sh_golf")):
            ball3("Egg", (x, 0.004, z), 0.023, mk, 16, 1.2 if mk == "sh_egg" else 1.0)
    # the carrier bag, snagged by one handle
    with sub((0.37, 0.5, -0.24), yaw=40):
        o = cloth("CarrierBag", lambda v: -0.1 - 0.02 * v, lambda v: 0.1 + 0.03 * v, lambda x: 0.0, 0.24, 0.0, "sh_bag", 7, nx=12, ny=12, amp=0.03)
        for s in (-1, 1):
            sweep_tube("BagHandle", smooth_path([(s * 0.085, -0.01, 0.0), (s * 0.08, 0.07, -0.01), (s * 0.045, 0.085, 0.0), (s * 0.03, -0.005, 0.005)], 4), 0.0075, "sh_bag", 8)
    with sub((-0.36, 0.49, -0.16), yaw=-50, pitch=-25, roll=15):
        loft_rings("CrispPacket", [[(x, y, z) for (x, z) in rrect(-w, w, -d, d, min(w, d) * 0.6, 4)] for (y, w, d) in ((-0.085, 0.058, 0.0035), (-0.07, 0.056, 0.005), (-0.02, 0.052, 0.021), (0.03, 0.053, 0.019), (0.07, 0.057, 0.006), (0.085, 0.059, 0.0035))], "sh_pk", sharp=50)
        text_mesh("PacketText", "CRUNK", 0.032, lambda u, v, w: (-u, 0.005 + v, -0.0205 - w), 0.0065, "sh_bag", bold=0.06, res=2)
    for k in range(14):
        a = k * 2.4
        r = 0.2 + 0.018 * k
        leaf3("FallenLeaf", (r * math.cos(a), 0.018 + 0.004 * (k % 3), r * math.sin(a)), a * 50, 6, 0.06, 0.032, "sh_lf", 0.4, 0.3, n=3)
    recenter(0.1, 0.3)
