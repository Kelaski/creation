# tree_c: the half-dead elm. Lightning split it: one side still in leaf, the other bare and gray with
# crows on it, bracket fungus up the scar, sneakers over a branch, a lost-cat notice (the cat is up there).
COLORS.update(roles({"bark": "stone_dk", "tc_scar": "wood_lt", "tc_char": "black", "leaf_dk": "green_deep", "leaf": "moss", "leaf_lt": "leaf", "tc_moss": "moss", "tc_fun": "caramel", "tc_fun2": "wall_cream", "tc_crow": "black", "tc_beak": "stone_dk", "tc_sh": "red_dk", "tc_sole": "paper", "tc_ink": "black", "tc_cat": "orange",
                     "tc_cat2": "wall_cream", "tc_eye": "leaf_lt", "tc_pin": "steel", "cream": "wall_cream", "beige": "caramel", "tc_lf": "wood"}))


def tree_c():
    at()
    limb3("Trunk", [(0, -0.015, 0), (0.0, 0.5, 0.02), (0.05, 1.3, 0.0), (-0.02, 2.2, 0.0), (-0.25, 3.0, 0.05), (-0.5, 4.1, 0.08)], 0.235, 0.07, 14, sides=28, ridge=0.07, k=7, flare=[(40, 0.32), (110, 0.28), (175, 0.22), (250, 0.36), (330, 0.28)], flare_h=0.17, moss="tc_moss", moss_at=0.36)
    # the dead half
    limb3("Dead", [(0.0, 1.85, 0.0), (0.22, 2.35, -0.03), (0.55, 3.0, -0.02), (0.8, 3.8, 0.05), (1.0, 4.6, 0.0), (0.95, 5.05, 0.05)], 0.135, 0.012, 15, sides=18, ridge=0.08)
    for (P, r, sd) in (([(0.45, 2.8, -0.02), (0.8, 3.0, -0.35), (1.25, 3.2, -0.55), (1.6, 3.55, -0.6)], 0.06, 1), ([(0.66, 3.35, 0.0), (0.95, 3.6, 0.35), (1.2, 4.0, 0.65), (1.3, 4.35, 0.75)], 0.05, 2), ([(0.85, 4.0, 0.03), (1.2, 4.3, -0.2), (1.5, 4.7, -0.3)], 0.034, 3),
                       ([(1.05, 3.1, -0.46), (1.35, 3.05, -0.8), (1.6, 3.15, -1.1)], 0.028, 4), ([(1.08, 3.78, 0.5), (1.5, 3.85, 0.6), (1.85, 4.05, 0.62)], 0.026, 5), ([(0.75, 3.7, 0.04), (0.55, 4.2, -0.3), (0.5, 4.65, -0.45)], 0.03, 6), ([(1.35, 3.28, -0.57), (1.7, 3.3, -0.4), (1.9, 3.42, -0.3)], 0.02, 7)):
        limb3("Dead", P, r, 0.007, 60 + sd, sides=10, ridge=0.08)
    for (P, r, sd) in (([(-0.12, 2.6, 0.02), (-0.6, 3.0, -0.35), (-1.0, 3.4, -0.6)], 0.07, 1), ([(-0.05, 2.4, 0.0), (-0.45, 2.8, 0.45), (-0.8, 3.3, 0.8)], 0.07, 2), ([(-0.3, 3.2, 0.05), (-0.85, 3.5, 0.1), (-1.35, 3.8, 0.1)], 0.055, 3)):
        limb3("Limb", P, r, 0.022, 80 + sd, sides=12, ridge=0.08)
    # the lightning scar down the front, bare wood with a charred edge
    c = lambda y: (0.05 * math.sin(min(y, 1.3) / 1.3 * math.pi / 2) - 0.07 * max(0.0, y - 1.3) / 0.9, 0.222 - 0.012 * y)
    for (mk, w, pr, sd) in (("tc_char", 0.1, 0.005, 1), ("tc_scar", 0.07, 0.014, 2)):
        rings = []
        for i in range(25):
            y = 0.32 + 0.03 * sd + (1.67 - 0.06 * sd) * i / 24
            x0, r = c(y)
            ww = w * (0.25 + 0.75 * math.sin(math.pi * i / 24) ** 0.6) * (1 + 0.35 * N3((y * 3, 1, 0), 1.0, 1) + 0.5 * N3((y * 13, sd, 0), 1.0, sd))
            xo = 0.045 * math.sin(y * 4.3) + 0.02 * math.sin(y * 11)
            rings.append([(x0 + (r + q) * math.sin((xo + u) / r), y, -(r + q) * math.cos((xo + u) / r)) for (u, q) in ((-ww, -0.03 - 0.008 * sd), (-ww * 0.8, pr * 0.8), (0, pr), (ww * 0.8, pr * 0.8), (ww, -0.03 - 0.008 * sd))])
        noback(loft_rings("Scar", rings, mk, sharp=50))
    for (a, y, r, s) in ((-60, 0.75, 0.1, 1), (-52, 0.92, 0.075, 2), (-66, 1.06, 0.06, 3), (-128, 0.55, 0.085, 4), (-122, 1.35, 0.07, 5), (-118, 1.47, 0.05, 6)):
        x0, rt = c(y)
        p = (x0 + (rt - 0.005) * math.cos(math.radians(a)), y, (rt - 0.005) * math.sin(math.radians(a)))
        revolve("Bracket", [(-0.012, 0.0), (-0.008, r * 0.85), (0.004, r), (0.018, r * 0.82), (0.034, r * 0.4), (0.038, 0.0)], p, "y", "tc_fun", 26, sharp=70)
        hoop("BracketRim", [(-0.0105, r * 0.9), (0.003, r * 1.015), (0.0145, r * 0.95), (0.003, r * 0.9)], p, "y", "tc_fun2", 26, sharp=70)
    # crows
    for (p, yw) in (((1.25, 3.222, -0.55), 150), ((1.2, 4.085, 0.65), 40), ((1.62, 3.955, 0.61), 100)):
        pigeon(p, yw, "tc_crow", "tc_beak", "tc_beak")
    # sneakers, thrown long ago
    for s, (dx, dy, dz, yw) in enumerate(((0.035, -0.42, 0.05, 30), (-0.03, -0.55, -0.04, 200))):
        a = Vector((1.5, 3.4, -0.6))
        e = a + Vector((dx, dy, dz))
        sweep_tube("Lace", [tuple(a + Vector((0, 0.028, 0))), tuple(a + Vector((dx * 0.7, 0.0, dz * 0.8))), tuple(e)], 0.0045, "tc_sole", 6)
        with sub((e.x, e.y - 0.05, e.z), yaw=yw, pitch=62):
            loft_rings("Sneaker", [[(x * k, y, z * (0.6 + 0.4 * k) + dz_) for (x, z) in rrect(-0.042, 0.042, -0.13 * f, 0.06, 0.035, 5)] for (y, k, f, dz_) in ((-0.03, 1.0, 1.0, 0), (0.0, 0.98, 0.95, 0), (0.025, 0.85, 0.55, 0.005), (0.06, 0.8, 0.2, 0.01))], "tc_sh", sharp=60)
            loft_rings("SneakerSole", [[(x, y, z) for (x, z) in rrect(-0.048, 0.048, -0.138, 0.067, 0.038, 5)] for y in (-0.052, -0.028)], "tc_sole", sharp=40)
    # the notice, and its subject
    with sub((0.212, 1.45, -0.106), yaw=-56, roll=4):
        rb("CatNotice", -0.075, 0.075, -0.1, 0.1, -0.012, 0.006, 0.002, "tc_sole")
        text_mesh("CatText", "LOST", 0.05, lambda u, v, w: (-u, 0.062 + v, -0.012 - w), 0.0065, "tc_sh", bold=0.05, res=2)
        rb("CatPicture", -0.045, 0.045, -0.04, 0.032, -0.0185, -0.005, 0.002, "tc_cat")
        for s in (-1, 1):
            tb("CatPicEar", (s * 0.022, 0.0, -0.015), (s * 0.022, 0.0, -0.0255), 0.0075, "tc_ink", 10)
        text_mesh("CatText", "MR. SOCKS", 0.022, lambda u, v, w: (-u, -0.066 + v, -0.012 - w), 0.0065, "tc_ink", bold=0.06, res=2)
        tb("CatPin", (0, 0.092, -0.005), (0, 0.092, -0.021), 0.007, "tc_pin", 12)
    with sub((0.42, 2.82, -0.02), yaw=-62, pitch=0):
        with sub((0, 0.0, 0), roll=0.0):
            loft_rings("Cat", [[(x * k, 0.055 + y * k + dy, z) for (x, y) in rrect(-0.06, 0.06, -0.055, 0.055, 0.045, 5)] for (z, k, dy) in ((-0.1, 0.5, 0.06), (-0.07, 0.85, 0.05), (0.0, 1.0, 0.03), (0.08, 1.05, 0.0), (0.12, 0.7, -0.01))], "tc_cat", sharp=80)
            ball3("CatHead", (0, 0.16, -0.12), 0.058, "tc_cat", 18, 0.9)
            for s in (-1, 1):
                tb("CatEar", (s * 0.033, 0.195, -0.118), (s * 0.042, 0.24, -0.12), 0.019, "tc_cat", 10, r1=0.002)
                tb("CatEye", (s * 0.022, 0.168, -0.165), (s * 0.024, 0.168, -0.1795), 0.0115, "tc_eye", 14)
                tb("CatPupil", (s * 0.023, 0.168, -0.175), (s * 0.0235, 0.168, -0.1865), 0.005, "tc_ink", 10)
                sweep_tube("CatPaw", [(s * 0.035, 0.07, -0.08), (s * 0.038, 0.0, -0.11), (s * 0.038, -0.05, -0.1)], 0.02, "tc_cat2", 10, r1=0.018)
            ball3("CatMuzzle", (0, 0.145, -0.165), 0.023, "tc_cat2", 14, 0.8)
            sweep_tube("CatTail", smooth_path([(0, 0.04, 0.11), (0.03, 0.02, 0.19), (0.04, -0.1, 0.21), (0.02, -0.18, 0.18)], 4), 0.016, "tc_cat", 10, r1=0.011)
    foliage("Crown", [((-0.65, 3.85, 0.05), (1.0, 0.75, 0.95)), ((-1.15, 3.6, -0.5), (0.72, 0.55, 0.68)), ((-0.9, 3.55, 0.8), (0.75, 0.55, 0.68)), ((-1.45, 3.95, 0.15), (0.55, 0.45, 0.55)), ((-0.3, 3.6, -0.75), (0.6, 0.45, 0.55)), ((-0.6, 4.55, 0.05), (0.72, 0.5, 0.68)), ((-0.1, 4.25, 0.45), (0.5, 0.4, 0.5))], 273, L=0.2, W=0.115, dens=98, bare=0.08)
    toadstools([(0.5, -0.12, 0.08), (0.44, -0.22, 0.055)], 7)
    for k in range(12):
        a = k * 2.4
        r = 0.55 + 0.06 * k
        leaf3("FallenLeaf", (r * math.cos(a), 0.022 + 0.004 * (k % 3), r * math.sin(a)), a * 70, 5, 0.1, 0.05, "tc_lf", 0.5, 0.35, n=4)
    for (a, r) in ((0.9, 0.75), (3.9, 0.9)):     # dropped twigs
        limb3("DeadTwig", [(r * math.cos(a), 0.012, r * math.sin(a)), (r * math.cos(a) + 0.2, 0.026, r * math.sin(a) + 0.08), (r * math.cos(a) + 0.42, 0.014, r * math.sin(a) + 0.05)], 0.016, 0.006, 90, sides=8)
    recenter(2.3, 3.4)
    col_parts([[(0.25 * math.cos(2 * math.pi * i / 12), y, 0.25 * math.sin(2 * math.pi * i / 12)) for y in (0.0, 3.2) for i in range(12)]])
