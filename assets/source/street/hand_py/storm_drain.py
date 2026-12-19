# storm_drain: a curb drain that has had enough: bars clogged with leaves, a tide of silt, and a rubber duck
# that has been trying to go home since the last storm. The curb side is -z.
COLORS.update(roles({"sd_silt": "dirt", "sd_wet": "soil", "sd_fr": "steel_dk", "sd_ir": "gunmetal", "sd_pit": "black", "sd_rust": "rust", "sd_la": "caramel", "sd_lb": "rust", "sd_lc": "wood", "sd_can": "red_dk", "sd_tin": "steel_lt", "sd_dk": "amber", "sd_bk": "orange", "sd_eye": "black", "sd_st": "paper", "sd_fi": "denim",
                     "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "bark": "wood_dk"}))


def sd_duck(s):
    """A bath duck facing -z, s its body's half length."""
    R = []
    for (z, y, w, h) in ((0.98, 0.62, 0.05, 0.04), (0.9, 0.52, 0.2, 0.14), (0.7, 0.36, 0.48, 0.32), (0.35, 0.3, 0.7, 0.42), (0.0, 0.3, 0.76, 0.46), (-0.35, 0.32, 0.68, 0.46), (-0.65, 0.36, 0.48, 0.38), (-0.84, 0.38, 0.2, 0.2), (-0.88, 0.38, 0.03, 0.03)):
        R.append([(s * w * math.cos(t), s * (y + h * math.sin(t)), s * z) for t in [2 * math.pi * i / 22 for i in range(22)]])
    loft_rings("Duck", R, "sd_dk", sharp=80)
    ball3("DuckHead", (0, 1.08 * s, -0.42 * s), 0.46 * s, "sd_dk", 24)
    for q in (-1, 1):
        ball3("DuckEye", (q * 0.22 * s, 1.2 * s, -0.79 * s), 0.085 * s, "sd_eye", 12)
        leaf3("DuckWing", (q * 0.7 * s, 0.42 * s, -0.25 * s), -90 + q * 8, 16, 0.85 * s, 0.4 * s, "sd_dk", -0.3, 0.1, n=6, t=0.12 * s)
    loft_rings("DuckBill", [[(s * w * math.cos(t), s * (1.0 + y + h * math.sin(t)), s * z) for t in [2 * math.pi * i / 16 for i in range(16)]] for (z, y, w, h) in ((-0.78, 0.0, 0.17, 0.1), (-0.95, 0.0, 0.2, 0.075), (-1.08, 0.03, 0.19, 0.045), (-1.14, 0.05, 0.1, 0.02))], "sd_bk", sharp=70)


def storm_drain():
    at()
    blot("Silt", (0.03, -0.004, 0.42), 0.5, 0.2, 7, "sd_silt", 0.0105, 0.35, 80)
    blot("SiltWet", (0.07, -0.004, 0.38), 0.31, 0.13, 9, "sd_wet", 0.0245, 0.4, 70)
    rb("Pit", -0.55, 0.55, -0.006, 0.0135, -0.235, 0.235, 0.002, "sd_pit")
    O, I_ = rrect(-0.6, 0.6, -0.28, 0.28, 0.02, 4), rrect(-0.535, 0.535, -0.215, 0.215, 0.012, 4)
    R = [[(o[0], -0.006, o[1]), (o[0], 0.0285, o[1]), (o[0] * 0.9945, 0.0335, o[1] * 0.988), (i[0] * 1.012, 0.0335, i[1] * 1.03), (i[0], 0.029, i[1]), (i[0], -0.006, i[1])] for (o, i) in zip(O, I_)]
    loft_rings("Frame", R + [R[0]], "sd_fr", cap=False, sharp=40)
    for k in range(15):         # cast bars, one broken out
        x = -0.49 + k * 0.07
        for (z0, z1) in (((-0.222, -0.14), (0.1, 0.222)) if k == 10 else ((-0.222, 0.222),)):
            rb("Bar", x - 0.0125, x + 0.0125, 0.002, 0.0275, z0, z1, 0.005, "sd_rust" if k == 10 else "sd_ir")
    for z in (-0.075, 0.075):
        rb("CrossBar", -0.54, 0.54, 0.0, 0.0205, z - 0.011, z + 0.011, 0.003, "sd_ir")
    for (x, z) in ((-0.568, -0.248), (0.568, -0.248), (-0.568, 0.248), (0.568, 0.248)):
        hexbolt("Bolt", (x, 0.0335, z), (0, 1, 0), 0.012, "sd_rust", 0.009)
    with sub((0.215, 0.018, 0.01), yaw=-38, roll=-12, pitch=12):      # stuck in the gap
        sd_duck(0.08)
    rnd = random.Random(16)
    for k in range(50):
        x, z = rnd.uniform(-0.52, 0.5), rnd.choice((-0.19, -0.17, 0.0, 0.16, 0.2)) + rnd.gauss(0, 0.035)
        if math.hypot(x - 0.215, z) < 0.1:
            continue
        leaf3("DrainLeaf", (x, 0.036 + rnd.uniform(0, 0.02), z), rnd.uniform(0, 360), rnd.uniform(-4, 18), rnd.uniform(0.07, 0.12), rnd.uniform(0.04, 0.065), ("sd_la", "sd_lb", "sd_lc")[k % 3], 0.5, 0.3, n=4, t=0.003, wave=0.05)
    limb3("Twig", [(-0.5, 0.042, 0.13), (-0.25, 0.055, 0.04), (0.02, 0.04, 0.1)], 0.0095, 0.004, 3, sides=8)
    limb3("Twig", [(-0.26, 0.054, 0.05), (-0.18, 0.066, -0.06), (-0.15, 0.06, -0.13)], 0.006, 0.003, 4, sides=7)
    with sub((-0.37, 0.064, -0.06), yaw=24, roll=90):
        revolve("Can", [(-0.058, 0.0), (-0.058, 0.02), (-0.055, 0.026), (-0.046, 0.0315), (0.046, 0.0315), (0.055, 0.026), (0.058, 0.026), (0.058, 0.0225), (0.052, 0.022), (0.052, 0.0)], (0, 0, 0), "y", "sd_can", 24, deform=lambda p, i=0, k=0: (p[0] * (1 - 0.3 * math.exp(-(p[1] / 0.03) ** 2)), p[1], p[2]))
        for y in (-0.0565, 0.0565):
            hoop("CanRim", [(y - 0.004, 0.0235), (y - 0.004, 0.0285), (y + 0.004, 0.0285), (y + 0.004, 0.0235)], (0, 0, 0), "y", "sd_tin", 24)
    with sub((-0.28, 0.0, 0.43), yaw=-10):       # the notice, come off the curb (read from the road, +z)
        rb("Plaque", -0.13, 0.13, 0.002, 0.024, -0.075, 0.075, 0.006, "sd_fi")
        text_mesh("PlaqueText", "NO DUMPING", 0.03, lambda u, v, w: (u, 0.024 + w, -0.036 - v), 0.0065, "sd_st", bold=0.04, res=2)
        text_mesh("PlaqueText", "DUCKS LIVE HERE", 0.0215, lambda u, v, w: (u, 0.024 + w, 0.042 - v), 0.0065, "sd_st", bold=0.04, res=2)
        for (P, h) in (([(0.04 * math.cos(t) - 0.01, 0.0165 * math.sin(t)) for t in [2 * math.pi * i / 20 for i in range(20)]], 0.0308), (((0.022, 0.0), (0.056, -0.018), (0.05, 0.0), (0.056, 0.018)), 0.0302)):
            loft_rings("PlaqueFish", [[(x, y, z) for (x, z) in P] for y in (0.02, h)], "sd_st", sharp=40)
    for (x, z, h, k) in ((-0.59, 0.1, 0.2, 1), (0.57, -0.1, 0.18, 2), (0.34, 0.36, 0.2, 3)):
        weeds((x, 0.006, z), 7, h, 6710 + k, r=0.03)
    grit3("Pebble", (0.05, 0.004, 0.36), 0.05, 0.4, 24, 5, ("sd_silt", "sd_fr", "sd_wet"), 0.009, 0.02, 0.5)
