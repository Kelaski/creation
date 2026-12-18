# walk_break: sidewalk heaved by a root that won. Flags with tooled edges, one snapped, one gone to weeds,
# one somebody's dog crossed while it was wet, next to a solemn inscription.
COLORS.update(roles({"wb_fl": "stone", "wb_side": "stone_dk", "wb_fl2": "concrete", "wb_soil": "soil", "wb_dirt": "dirt", "wb_paw": "concrete_dk", "wb_root": "wood", "wb_gum": "pink", "wb_ant": "black", "wb_crisp": "amber", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "wb_y": "amber", "wb_g": "green_dk"}))


def wb_flag(x, z, hw, hd, y, yaw, tip, lean, mk="wb_fl"):
    """A concrete flag: rounded arrises, a tooled border groove."""
    with sub((x, y, z), yaw=yaw, pitch=lean, roll=tip):
        P = rrect(-hw, hw, -hd, hd, 0.018, 3)
        q = lambda d, h: [(a * (1 - d / hw), h, b * (1 - d / hd)) for (a, b) in P]
        loft_rings("Flag", [q(0.006, -0.03), q(0, -0.02), q(0, 0.016), q(0.008, 0.024), q(0.034, 0.024), q(0.038, 0.0205), q(0.047, 0.0205), q(0.051, 0.0245)], mk, sharp=50)


def wb_paw(x, z, yaw):
    with sub((x, 0.0245, z), yaw=yaw):
        blot("Paw", (0, -0.002, 0.012), 0.023, 0.019, 3, "wb_paw", 0.0095, 0.15, 20)
        for (a, b) in ((-0.026, -0.008), (-0.0095, -0.025), (0.0095, -0.025), (0.026, -0.008)):
            blot("Paw", (a, -0.002, b), 0.009, 0.0115, 4, "wb_paw", 0.0095, 0.05, 14)


def walk_break():
    at()
    rnd = random.Random(65)
    blot("Bed", (0, -0.004, 0), 1.6, 0.96, 8, "wb_dirt", 0.0115, 0.12, 110)
    F, k = {}, 0
    for i in range(4):
        for j in range(2):
            x, z = -1.2 + i * 0.8, -0.4 + j * 0.8
            k += 1
            if k == 4:          # the missing one
                blot("Soil", (x, -0.004, z), 0.37, 0.36, 5, "wb_soil", 0.024, 0.16, 60)
                continue
            if k == 5:          # snapped across by the root
                a = [(-0.385, -0.385), (0.02, -0.385), (-0.03, -0.24), (0.035, -0.1), (-0.02, 0.06), (0.04, 0.2), (0.0, 0.385), (-0.385, 0.385)]
                b = [(0.385, -0.385), (0.385, 0.385), (0.016, 0.385), (0.056, 0.2), (-0.004, 0.06), (0.051, -0.1), (-0.014, -0.24), (0.036, -0.385)]
                for (P, tip) in ((a, 5.5), (b, -6)):
                    broken_slab("Flag", P, 0.05, "wb_fl", "wb_side", 31, (x, 0.032, z), tip=tip, lean=0.8, edge=0.008)
                continue
            tip, lean = {1: (1.6, -1.2), 2: (-1.8, 1.4), 3: (-3.2, 2.2), 6: (3.4, -2.2), 7: (-1.2, -1.0), 8: (1.4, 1.2)}[k]
            y = 0.03 + (abs(tip) + abs(lean)) * 0.0045
            F[k] = ((x, y, z), dict(yaw=rnd.uniform(-2.2, 2.2), roll=tip, pitch=lean))
            wb_flag(x, z, 0.385, 0.385, y, F[k][1]["yaw"], tip, lean, "wb_fl" if k % 3 else "wb_fl2")
    limb3("Root", [(-1.0, 0.0, 0.93), (-0.72, 0.03, 0.62), (-0.4, 0.06, 0.3), (-0.05, 0.085, 0.02), (0.28, 0.09, -0.14), (0.45, 0.085, -0.4), (0.4, 0.03, -0.75), (0.5, 0.0, -0.95)], 0.052, 0.022, 4, "wb_root", sides=14)
    limb3("Root", [(-0.45, 0.05, 0.36), (-0.62, 0.045, 0.2), (-0.72, 0.03, 0.1), (-0.95, 0.0, 0.02)], 0.028, 0.01, 5, "wb_root", sides=11)
    limb3("Root", [(0.0, 0.08, 0.0), (0.3, 0.06, 0.02), (0.8, 0.035, 0.0), (1.3, 0.0, 0.03)], 0.026, 0.009, 6, "wb_root", sides=10)
    with sub(F[7][0], **F[7][1]):           # the dog's
        for (a, b) in ((-0.28, -0.25), (-0.17, -0.12), (-0.04, -0.06), (0.06, 0.08), (0.19, 0.13), (0.29, 0.27)):
            wb_paw(a, b, -133)
    with sub(F[8][0], **F[8][1]):
        text_mesh("FlagText", "GUS WUZ", 0.1, lambda u, v, w: (-u, 0.0245 + w, 0.07 + v), 0.0068, "wb_paw", bold=0.0, res=3)
        text_mesh("FlagText", "HEER '61", 0.1, lambda u, v, w: (-u, 0.0245 + w, -0.1 + v), 0.0068, "wb_paw", bold=0.0, res=3)
    with sub(F[1][0], **F[1][1]):           # ants and the crisp they are stealing
        S_ = smooth_path([(0.3, 0, 0.3), (0.12, 0, 0.16), (0.1, 0, -0.05), (-0.1, 0, -0.14), (-0.22, 0, -0.3)], 5)
        for i in range(len(S_) - 1):
            a, b = Vector(S_[i]), Vector(S_[i + 1])
            with sub((a.x, 0.0245, a.z), yaw=math.degrees(math.atan2(-(b - a).z, (b - a).x))):
                for (q, r) in ((-0.0115, 0.0068), (0.0, 0.0048), (0.0105, 0.0056)):
                    ball3("Ant", (q, 0.0055, 0), r, "wb_ant", 8, 0.85, rings=4)
        with sub((S_[10][0], 0.039, S_[10][2]), yaw=30, roll=9):
            G = [[(0.034 * u, 0.012 * u * u - 0.004 * v * v, 0.026 * v * math.sqrt(max(0.0, 1 - 0.55 * u * u))) for v in [i / 5 - 1 for i in range(11)]] for u in [i / 5 - 1 for i in range(11)]]
            thicken(obj_from("Crisp", skin(G, closed=False), ["wb_crisp"], sharp=80), 0.003)
    with sub(F[2][0], **F[2][1]):
        ball3("Gum", (0.1, 0.0265, -0.12), 0.018, "wb_gum", 14, 0.4)
        ball3("Gum", (-0.2, 0.0265, 0.2), 0.014, "wb_gum", 14, 0.4)
    bms = {}
    for q in range(6):          # the bed that grew
        a, r = q * 2.4, 0.1 * math.sqrt(q)
        weeds((-0.4 + r * math.cos(a) - 0.05, 0.01, 0.55 + r * math.sin(a)), 9, rnd.uniform(0.22, 0.4), 6520 + q, r=0.05)
    for q, (dx, dz, h) in enumerate(((-0.14, 0.62, 0.2), (-0.16, 0.36, 0.23), (-0.3, 0.74, 0.17))):
        sweep_tube("DandelionStem", smooth_path([(dx, 0.01, dz), (dx + 0.01, h * 0.5, dz), (dx, h, dz + 0.01)], 4), 0.0045, "wb_g", 8)
        for j in range(6):
            leaf3("DandelionLeaf", (dx, 0.022, dz), j * 60 + 20 * q, 22, 0.12, 0.038, "wb_g", 0.9, 0.3, n=5, t=0.0035, wave=0.12)
        for (n_, r, y, l) in ((11, 0.032, 0.004, 0.15), (9, 0.025, 0.0085, 0.45), (6, 0.016, 0.0125, 0.8)):
            floret(bms, (dx, h + y, dz + 0.01), (0.1, 1, 0.05), r, "wb_y", petals=n_, w=0.8, lift=l, seed=n_)
    bloom_out("Dandelion", bms)
    for q, (a, b) in enumerate(((-1.6, -0.3), (-0.8, -0.8), (-0.8, 0.82), (0.0, -0.82), (0.8, 0.84), (1.6, 0.1), (0.8, 0.02), (1.2, -0.82))):
        weeds((a, 0.0, b), 8, rnd.uniform(0.12, 0.22), 6540 + q, r=0.035)
    grit3("Chip", (-0.1, 0.008, 0.0), 0.3, 1.0, 34, 8, ("wb_side", "wb_fl", "wb_fl2"), 0.01, 0.032, 0.8)
