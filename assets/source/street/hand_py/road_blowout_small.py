# road_blowout_small: a pothole old enough to have a birthday. Somebody brought a cake.
exec(open(ROOT + "assets/source/street/hand_py/road_blowout.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"pb_plate": "steel_lt", "pb_cake": "pink", "pb_spg": "wall_cream", "pb_jam": "red_dk", "pb_wh": "paper", "pb_can": "blue", "pb_hat": "purple", "pb_hat2": "amber", "pb_ink": "black", "pb_dead": "caramel"}))


def road_blowout_small():
    at()
    R = 0.74
    road_hole(R, int(_os.environ.get("WSEED", 6200)))
    with sub((0.05, 0.0568, 0.0), yaw=12, roll=2):
        revolve("Plate", [(0.0, 0.0), (0.0, 0.17), (0.008, 0.2), (0.012, 0.203), (0.016, 0.2), (0.0105, 0.17), (0.0105, 0.0)], (0, 0, 0), "y", "pb_plate", 40, sharp=50)
        A0, A1 = math.radians(-52), math.radians(-52 - 318)         # one slice gone
        def cake(base, r, y0, y1, mk, rim=0.0):
            as_ = [A0 + (A1 - A0) * i / 44 for i in range(45)]
            P = [(0.0, 0.0)] + [(r * math.cos(a), r * math.sin(a)) for a in as_]
            loft_rings(base, [[(x * f, y, z * f) for (x, z) in P] for (f, y) in (((1.0, y0), (1.0, y1 - rim), (1 - rim * 0.35 / r, y1 - rim * 0.3), (1 - rim / r, y1)) if rim else ((1.0, y0), (1.0, y1)))], mk, sharp=45)
        cake("CakeSponge", 0.142, 0.009, 0.05, "pb_spg")
        cake("CakeJam", 0.1435, 0.0502, 0.0563, "pb_jam")
        cake("CakeSponge", 0.142, 0.0565, 0.1, "pb_spg")
        as_ = [A0 - 0.07 + (A1 - A0 + 0.14) * i / 88 for i in range(89)]          # icing: over the top and running down the side in drips
        T = []
        for i, a in enumerate(as_):
            dr = 0.028 + 0.026 * abs(math.sin(i * 0.43)) ** 3 + 0.016 * abs(math.sin(i * 0.17 + 1))
            T.append([(r * math.cos(a), y, r * math.sin(a)) for (r, y) in ((0.0, 0.101), (0.0, 0.114), (0.138, 0.114), (0.1475, 0.109), (0.1505, 0.1), (0.1505, 0.1 - dr + 0.005), (0.149, 0.1 - dr), (0.1418, 0.1 - dr + 0.004), (0.1418, 0.101))])
        loft_rings("CakeIcing", T, "pb_cake", sharp=50)
        for i in range(13):
            a = A0 - 0.2 - (2 * math.pi - 1.12) * i / 12
            revolve("CakeRose", [(0.11, 0.0), (0.111, 0.0135), (0.12, 0.015), (0.129, 0.009), (0.137, 0.0)], (0.123 * math.cos(a), 0, 0.123 * math.sin(a)), "y", "pb_wh", 12)
        for (s_, u0, h) in (("10", 0.0, 0.1),):
            text_mesh("CandleNumber", s_, 0.088, lambda u, v, w: (-u * 1.0 - 0.012, 0.163 + v, 0.018 - w), 0.014, "pb_can", bold=0.07, res=5)
            for dx in (-0.034, 0.018):
                tb("CandlePin", (dx, 0.1, 0.011), (dx, 0.142, 0.011), 0.0034, "pb_wh", 8)
                tb("CandleWick", (dx, 0.195, 0.011), (dx + 0.002, 0.211, 0.0115), 0.0022, "pb_ink", 6)
        text_mesh("CakeText", "HAPPY", 0.036, lambda u, v, w: (-u, 0.114 + w, -0.038 + v), 0.0065, "pb_jam", bold=0.03, res=3)
        text_mesh("CakeText", "HOLE", 0.036, lambda u, v, w: (-u, 0.114 + w, -0.082 + v), 0.0065, "pb_jam", bold=0.03, res=3)
    with sub((0.5, 0.09, -0.4), yaw=50, roll=83):          # a party hat
        revolve("Hat", [(-0.07, 0.0), (-0.07, 0.066), (0.085, 0.004), (0.086, 0.0)], (0, 0, 0), "y", "pb_hat", 26)
        for k in range(3):
            y = -0.05 + 0.042 * k
            r = 0.066 - (y + 0.07) * 0.4
            hoop("HatBand", [(y - 0.0055, r - 0.004), (y - 0.0055, r + 0.0085), (y + 0.0055, r + 0.0045), (y + 0.0055, r - 0.006)], (0, 0, 0), "y", "pb_hat2", 26)
        ball3("HatPom", (0, 0.094, 0), 0.0155, "pb_hat2", 14)
    with sub((-0.62, 0.065, 0.36), yaw=-35):          # a blower, gone flat
        tb("BlowerPipe", (0, 0.006, 0), (0.075, 0.006, 0), 0.0075, "pb_wh", 12)
        sweep_tube("BlowerRoll", [((0.016 + 0.0026 * t) * math.cos(t) * -1 - 0.034, 0.006 + 0.0 * t, (0.016 + 0.0026 * t) * math.sin(t)) for t in [0.35 * i for i in range(40)]], 0.0062, "pb_jam", 8)
    for k, (x, z) in enumerate(((-0.42, -0.2), (0.35, 0.42), (-0.15, 0.5), (-0.5, 0.15), (0.2, -0.5), (0.62, 0.1))):
        weeds((x, 0.014, z), 8, 0.17 + 0.035 * (k % 4), 6240 + k, r=0.04)
    rnd = random.Random(9)
    for k in range(26):         # confetti
        a, q = rnd.uniform(0, 6.28), rnd.uniform(0.25, 0.95)
        with sub((q * math.cos(a), 0.0535 if q < 0.36 else (0.037 if q < 0.62 else 0.0215), q * math.sin(a) * 0.85), yaw=rnd.uniform(0, 180), roll=rnd.uniform(-16, 16)):
            rb("Confetti", -0.013, 0.013, -0.002, 0.002, -0.006, 0.006, 0.0005, ("pb_hat", "pb_hat2", "pb_can", "pb_cake")[k % 4])
