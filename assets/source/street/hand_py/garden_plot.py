# garden_plot: a vegetable bed that outlived its gardener. Old boards round mounded rows: cabbages (two
# bolted), a bean wigwam, staked tomatoes, a pumpkin vine over the edge, seed packets with opinions, a
# gnome on guard duty. Can and hose beside it. The old collision.
COLORS.update(roles({"gp_w": "wood", "gp_d": "wood_dk", "gp_g": "stone_dk", "gp_soil": "soil", "gp_soil2": "wood_dk", "gp_lf": "leaf", "gp_ll": "leaf_lt", "gp_gd": "green_deep", "gp_cb": "leaf_lt", "gp_tom": "red_dk", "gp_tom2": "leaf_lt",
                     "gp_pk": "orange", "gp_yl": "amber", "gp_cane": "wood_lt", "gp_pap": "paper", "gp_ink": "black", "gp_st": "steel", "gp_std": "steel_dk", "gp_hose": "green_deep", "gp_brass": "brass", "gp_hat": "red_dk",
                     "gp_coat": "navy", "gp_skin": "cardboard", "gp_beard": "stone", "gp_boot": "black", "gp_tw": "wall_cream"}))


def gp_ground(x, z):
    """The soil's height: three mounded rows, lumpy."""
    r = max(0.0, math.cos((z / 0.38) * math.pi) * 0.5 + 0.5) if abs(z) < 0.57 else 0.0
    e = min(1.0, (1.66 - abs(x)) / 0.12)
    return 0.235 + 0.075 * r * max(0.0, e) + 0.012 * N3((x * 7, 0, z * 9), 1.0, 2)


def gp_cabbage(x, z, k, bolt=False):
    y = gp_ground(x, z)
    ball3("Cabbage", (x, y + 0.09, z), 0.088, "gp_cb", 20, 0.92)
    for j in range(5):
        leaf3("CabbageLeaf", (x + 0.028 * math.cos(j * 1.257 + k), y + 0.012, z + 0.028 * math.sin(j * 1.257 + k)), math.degrees(j * 1.257 + k), 52, 0.19, 0.17, "gp_cb" if j % 2 else "gp_lf", -0.25, 0.35, 5, 0.004, 0.6, 0.06)
    for j in range(6):
        leaf3("CabbageLeaf", (x + 0.03 * math.cos(j * 1.047 + k + 0.5), y + 0.01, z + 0.03 * math.sin(j * 1.047 + k + 0.5)), math.degrees(j * 1.047 + k + 0.5), 28, 0.2, 0.15, "gp_lf" if j % 2 else "gp_gd", 0.5, 0.25, 5, 0.004, 0.6, 0.08)
    if bolt:
        p = smooth_path([(x, y + 0.14, z), (x + 0.015, y + 0.34, z + 0.01), (x - 0.01, y + 0.52, z + 0.02)], 4)
        sweep_tube("Bolt", p, 0.009, "gp_lf", 8)
        for j in range(9):
            a = j * 2.4
            h = y + 0.36 + j * 0.02
            c = (x - 0.004 + 0.045 * math.cos(a), h + 0.02, z + 0.015 + 0.045 * math.sin(a))
            tb("BoltTwig", (x, h - 0.01, z + 0.013), c, 0.0035, "gp_lf", 6)
            ball3("BoltFlower", c, 0.015, "gp_yl", 8, 0.8, rings=5)


def gp_spray(base, c, a0, n, L, W, seed, up=25, mks=("gp_lf", "gp_gd", "gp_ll")):
    for j in range(n):
        a = a0 + j * 360 / n + 20 * math.sin(seed + j * 2)
        leaf3(base, c, a, up + 18 * math.sin(seed * 2 + j), L * (0.85 + 0.2 * math.sin(seed + j * 3)), W, mks[(seed + j) % len(mks)], 0.7, 0.2, 4)


def gp_gnome(c, yaw):
    with sub(c, yaw=yaw):
        for s in (-1, 1):
            loft_rings("GnomeBoot", [[(s * 0.032 + x, y, z - 0.012) for (x, z) in rrect(-w, w, -d, d * 0.7, 0.014, 4)] for (y, w, d) in ((0.0, 0.026, 0.05), (0.016, 0.027, 0.052), (0.034, 0.022, 0.03), (0.06, 0.02, 0.024))], "gp_boot", sharp=60)
        revolve("GnomeCoat", [(0.045, 0.0), (0.045, 0.066), (0.07, 0.07), (0.12, 0.064), (0.165, 0.05), (0.185, 0.03), (0.185, 0.0)], (0, 0, 0), "y", "gp_coat", 26)
        hoop("GnomeBelt", [(0.085, 0.066), (0.085, 0.076), (0.104, 0.074), (0.104, 0.064)], (0, 0, 0), "y", "gp_boot", 26)
        rb("GnomeBuckle", -0.014, 0.014, 0.082, 0.107, -0.083, -0.07, 0.003, "gp_brass")
        ball3("GnomeHead", (0, 0.212, 0), 0.045, "gp_skin", 20)
        loft_rings("GnomeBeard", [[(w * math.cos(t), y, z + d * math.sin(t)) for t in [2 * math.pi * i / 18 for i in range(18)]] for (y, w, d, z) in ((0.21, 0.044, 0.024, -0.028), (0.18, 0.046, 0.03, -0.04), (0.15, 0.032, 0.02, -0.056), (0.115, 0.012, 0.01, -0.072), (0.1, 0.003, 0.003, -0.074))], "gp_beard", sharp=70)
        ball3("GnomeNose", (0, 0.215, -0.052), 0.0135, "gp_skin", 14)
        for s in (-1, 1):
            ball3("GnomeEye", (s * 0.017, 0.229, -0.0415), 0.0062, "gp_boot", 10)
            sweep_tube("GnomeArm", smooth_path([(s * 0.045, 0.165, 0), (s * 0.078, 0.14, -0.015), (s * 0.07, 0.125, -0.055)], 4), 0.0155, "gp_coat", 12)
            ball3("GnomeHand", (s * 0.069, 0.126, -0.066), 0.0165, "gp_skin", 12)
        revolve("GnomeHat", [(0.232, 0.0), (0.232, 0.05), (0.242, 0.052), (0.252, 0.046), (0.3, 0.028), (0.345, 0.012), (0.36, 0.0)], (0, 0, 0), "y", "gp_hat", 24, deform=lambda p, i=0, k=0: (p[0] + 1.6 * max(0, p[1] - 0.25) ** 2, p[1], p[2]))
        tb("GnomeFork", (0.069, 0.0, -0.072), (0.069, 0.22, -0.072), 0.0055, "gp_cane", 8)       # his pitchfork
        tb("GnomeFork", (0.047, 0.22, -0.072), (0.091, 0.22, -0.072), 0.005, "gp_std", 8)
        for x in (0.049, 0.069, 0.089):
            tb("GnomeTine", (x, 0.218, -0.072), (x, 0.268, -0.072), 0.0045, "gp_std", 8, r1=0.0015)


def garden_plot():
    at()
    for sz in (-1, 1):
        for q, y in enumerate((0.08, 0.25)):
            for (a, b) in ((-1.722, -0.002 if q else -0.3), (0.002 if q else -0.296, 1.722)):
                board("BedBoard", (a, y, sz * 0.63), (b, y, sz * 0.63), 0.163, 0.04, (0, 0, sz), "gp_w", "gp_g", a * 3 + y * 9 + sz, 0.03, L=0.16, r=0.006, nails=(0.05, b - a - 0.05))
    for sx in (-1, 1):
        for y in (0.08, 0.25):
            board("BedEnd", (sx * 1.7, y, -0.609), (sx * 1.7, y, 0.609), 0.163, 0.04, (sx, 0, 0), "gp_w", "gp_g", sx + y * 7, 0.03, L=0.16, r=0.006)
    for x in (-1.68, -0.6, 0.6, 1.68):
        for sz in (-1, 1):
            h = 0.4 + 0.03 * math.sin(x * 3 + sz)
            board("BedStake", (x, -0.015, sz * 0.677), (x, h, sz * 0.677), 0.058, 0.054, (0, 0, sz), "gp_d", "gp_g", x * 4 + sz, -0.1)
    nx, nz = 66, 30
    bm = skin([[(-1.685 + 3.37 * i / nx, gp_ground(-1.685 + 3.37 * i / nx, -0.612 + 1.224 * j / nz), -0.612 + 1.224 * j / nz) for i in range(nx + 1)] for j in range(nz + 1)], closed=False)
    if sum(b2g(f.normal).y for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from("BedSoil", bm, ["gp_soil"], sharp=75)
    paint_rules(o, [("gp_soil2", lambda p, *_n: 0.262 - p.y + 0.02 * N3((p.x * 9, 0, p.z * 9), 1.0, 5), ["gp_soil"])])
    for k in range(5):
        gp_cabbage(-1.38 + k * 0.5, -0.38, k, k in (1, 4))
    # the bean wigwam: five canes tied at the top, a vine up each
    for k in range(5):
        a = k * 1.2566
        foot = Vector((-0.95 + 0.3 * math.cos(a), gp_ground(-0.95 + 0.3 * math.cos(a), 0.14 * math.sin(a)) - 0.03, 0.14 * math.sin(a)))
        top = Vector((-0.95 - 0.035 * math.cos(a), 1.78, -0.025 * math.sin(a)))
        tb("Cane", tuple(foot), tuple(top), 0.0095, "gp_cane", 10)
        d = top - foot
        e = d.cross(Vector((0, 0, 1))).normalized()
        f = d.cross(e).normalized()
        pts = [tuple(foot + d * (0.84 * i / 40) + (e * math.cos(i * 0.75 + k) + f * math.sin(i * 0.75 + k)) * 0.015) for i in range(41)]
        sweep_tube("BeanVine", pts, 0.0052, "gp_lf", 6)
        for j in range(8):
            p = Vector(pts[4 + j * 4])
            aa = math.degrees(a) + 100 * math.sin(j * 2.1 + k)
            for q in (-40, 0, 40):
                leaf3("BeanLeaf", tuple(p), aa + q, 20 - abs(q) * 0.4, 0.1 - 0.0005 * abs(q) * j / 4, 0.065, ("gp_lf", "gp_gd", "gp_ll")[(j + k) % 3], 0.9, 0.2, 3)
            if j in (2, 5) and k % 2 == 0:
                c = Vector((math.cos(math.radians(aa + 70)), 0, math.sin(math.radians(aa + 70))))
                sweep_tube("BeanPod", [tuple(p), tuple(p + c * 0.03 - Vector((0, 0.02, 0))), tuple(p + c * 0.042 - Vector((0, 0.08, 0))), tuple(p + c * 0.035 - Vector((0, 0.14, 0)))], 0.0065, "gp_ll", 8)
    sweep_tube("CaneTie", [(-0.95 + 0.028 * math.cos(i * 0.6), 1.655 + i * 0.0016, 0.024 * math.sin(i * 0.6)) for i in range(34)], 0.0045, "gp_tw", 6)
    # tomatoes
    for k, x in enumerate((0.15, 0.72, 1.28)):
        g = gp_ground(x, 0)
        board("TomatoStake", (x, g - 0.03, 0.012), (x + 0.015, 1.12 + 0.05 * k, 0.012), 0.026, 0.022, (0, 0, 1), "gp_d", "gp_g", k, 0.0)
        stem = smooth_path([(x - 0.02, g - 0.01, -0.02), (x + 0.025, 0.55, -0.012), (x - 0.008, 0.8, -0.016), (x + 0.02, 1.02 + 0.04 * k, -0.01)], 5)
        sweep_tube("TomatoStem", stem, 0.0085, "gp_lf", 8)
        for j in range(6):
            p = stem[min(len(stem) - 1, 3 + j * 2)]
            gp_spray("TomatoLeaf", p, j * 47 + k * 31, 4, 0.17 - 0.012 * j, 0.075, j + k * 3, 14)
        for j in range(5):
            a = j * 2.2 + k
            p = Vector(stem[4 + j * 2 if 4 + j * 2 < len(stem) else -1])
            c = p + Vector((0.08 * math.cos(a), -0.07, -0.05 - 0.06 * abs(math.sin(a))))
            sweep_tube("Truss", [tuple(p), tuple(p.lerp(c, 0.6) + Vector((0, 0.045, 0))), tuple(c + Vector((0, 0.028, 0)))], 0.0035, "gp_lf", 6)
            ball3("Tomato", tuple(c), 0.034 - 0.003 * (j % 3), "gp_tom2" if (j + k) % 4 == 3 else "gp_tom", 16, 0.88)
        for y in (0.6, 0.85):
            sweep_tube("StakeTie", [(x + 0.006 + 0.027 * math.cos(t), y, 0.0 + 0.032 * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]], 0.0035, "gp_tw", 6, closed=True)
    # the pumpkin vine, off over the edge
    vine = smooth_path([(-1.4, gp_ground(-1.4, 0.38), 0.38), (-0.8, 0.325, 0.43), (-0.2, 0.32, 0.33), (0.35, 0.33, 0.45), (0.68, 0.355, 0.62), (0.8, 0.31, 0.72), (0.88, 0.1, 0.78), (1.0, 0.015, 0.88), (1.4, 0.012, 0.95)], 6)
    sweep_tube("PumpkinVine", vine, 0.0105, "gp_gd", 9)
    for j in range(3, len(vine) - 2, 3):
        p = vine[j]
        a = 90 + 75 * math.sin(j * 1.7)
        q = (p[0] + 0.05 * math.cos(math.radians(a)), p[1] + 0.085, p[2] + 0.05 * math.sin(math.radians(a)))
        sweep_tube("VineStalk", [p, (p[0] + 0.01, p[1] + 0.05, p[2]), q], 0.005, "gp_lf", 6)
        for s in (-62, 0, 62):
            leaf3("VineLeaf", q, a + s, 8, 0.15 if s == 0 else 0.115, 0.12, ("gp_lf", "gp_gd", "gp_ll")[j % 3], 0.6, 0.15, 4, 0.0035, 0.6, 0.05)
    for (x, y, z, r, tl) in ((-0.45, gp_ground(-0.45, 0.4) + 0.1, 0.4, 0.135, 10), (1.4, 0.135, 1.02, 0.185, -14)):
        with sub((x, y, z), roll=tl, yaw=tl * 9):
            ball3("Pumpkin", (0, 0, 0), r, "gp_pk", 48, 0.76, 10, 0.12, 12)
            sweep_tube("PumpkinStem", smooth_path([(0, r * 0.58, 0), (0.006, r * 0.78, 0.004), (0.03, r * 0.95, 0.012)], 3), 0.015, "gp_lf", 10)
    # seed packets on sticks at the row ends
    for (z, a, b, mk) in ((-0.38, "CABBAGE", "(REVENGE)", "gp_lf"), (0.0, "BEANS", "& HOPE", "gp_tom"), (0.38, "GOURD", "LUCK", "gp_pk")):
        with sub((1.58, gp_ground(1.58, z) - 0.02, z), yaw=90 + z * 20, roll=z * 14):
            board("LabelStick", (0, 0, 0.004), (0, 0.3, 0.004), 0.016, 0.007, (0, 0, 1), "gp_cane", "gp_g", z * 9)
            rb("SeedPacket", -0.055, 0.055, 0.16, 0.315, -0.0065, 0.0, 0.002, "gp_pap")
            rb("PacketBand", -0.0551, 0.0551, 0.245, 0.3, -0.013, -0.006, 0.001, mk)
            text_mesh("PacketText", a, 0.021, lambda u, v, w: (-u, 0.272 + v, -0.013 - w), 0.0065, "gp_pap", bold=0.04, res=2)
            text_mesh("PacketText", b, 0.017, lambda u, v, w: (-u, 0.2 + v, -0.0065 - w), 0.0065, "gp_ink", bold=0.04, res=2)
    gp_gnome((0.95, gp_ground(0.95, 0.38) - 0.008, 0.38), 165)
    # the trowel
    with sub((-0.28, gp_ground(-0.28, -0.12) - 0.05, -0.13), roll=-16, pitch=10):
        weld(loft_rings("TrowelBlade", [[(w * x, y, 0.004 * (1 - x * x) * 2 + s * 0.002) for (x, s) in ((-1, -1), (0, -1), (1, -1), (1, 1), (0, 1), (-1, 1))] for (y, w) in ((0.0, 0.006), (0.04, 0.028), (0.13, 0.034), (0.15, 0.02))], "gp_std", sharp=60))
        sweep_tube("TrowelNeck", [(0, 0.14, 0.005), (0, 0.175, 0.012), (0, 0.21, 0.004)], 0.006, "gp_std", 10)
        revolve("TrowelGrip", [(0.2, 0.0), (0.2, 0.011), (0.23, 0.0145), (0.27, 0.0135), (0.31, 0.016), (0.325, 0.01), (0.327, 0.0)], (0, 0, 0.004), "y", "gp_tom", 16)
    # the watering can
    with sub((-2.15, 0, 0.25), yaw=-12):
        o = revolve("CanBody", [(0.0, 0.0), (0.0, 0.138), (0.008, 0.144), (0.02, 0.14), (0.12, 0.134), (0.26, 0.125), (0.272, 0.13), (0.284, 0.125), (0.29, 0.1), (0.29, 0.0)], (0, 0, 0), "y", "gp_st", 40)
        rust_on(o, "gp_st", 6, 0.28, k=6.0)
        sweep_tube("CanSpout", smooth_path([(0.115, 0.05, 0), (0.19, 0.1, 0), (0.27, 0.23, 0), (0.335, 0.325, 0)], 5), 0.0205, "gp_st", 14)
        d = Vector((0.57, 0.82, 0)).normalized()
        a = Vector((0.33, 0.318, 0))
        tb("CanRose", tuple(a), tuple(a + d * 0.045), 0.02, "gp_brass", 24, r1=0.05)
        tb("CanRose", tuple(a + d * 0.045), tuple(a + d * 0.053), 0.05, "gp_brass", 24)
        for q in range(7):
            t = q * 1.047
            off = Vector((-d.y, d.x, 0)) * 0.028 * math.cos(t) * (q < 6) + Vector((0, 0, 1)) * 0.028 * math.sin(t) * (q < 6)
            tb("RoseHole", tuple(a + d * 0.05 + off), tuple(a + d * 0.0595 + off), 0.005, "gp_ink", 8)
        sweep_tube("CanHandle", smooth_path([(0.07, 0.286, 0), (0.03, 0.39, 0), (-0.08, 0.405, 0), (-0.17, 0.33, 0), (-0.19, 0.21, 0), (-0.134, 0.1, 0)], 5), 0.0105, "gp_st", 12)
        tb("CanBrace", (0.11, 0.245, 0), (0.255, 0.215, 0), 0.0055, "gp_st", 8)
    # the hose: coiled, its nozzle off toward the bed
    P = [(-2.2 + (0.3 - 0.0012 * i) * math.cos(i * 0.2094), 0.019 + 0.0345 * i / 30, -0.5 + (0.3 - 0.0012 * i) * math.sin(i * 0.2094)) for i in range(0, 106)][::-1]
    P += [(-1.895, 0.019, -0.58), (-1.88, 0.019, -0.72), (-1.84, 0.019, -0.84)]
    sweep_tube("Hose", P, 0.0165, "gp_hose", 9)
    tb("HoseNozzle", (-1.845, 0.019, -0.83), (-1.825, 0.0195, -0.885), 0.0195, "gp_brass", 16)
    tb("HoseNozzle", (-1.825, 0.0195, -0.885), (-1.795, 0.02, -0.965), 0.0145, "gp_brass", 16, r1=0.0095)
    for (x, y, z, h, k) in ((-1.5, 0, 0.85, 0.4, 1), (0.2, 0, -0.85, 0.46, 2), (1.95, 0, 0.2, 0.34, 3), (0.45, gp_ground(0.45, 0.19), 0.19, 0.28, 4), (-0.5, gp_ground(-0.5, 0.02), 0.02, 0.26, 5), (1.35, gp_ground(1.35, -0.42), -0.42, 0.3, 6)):
        weeds((x, y, z), 7, h, 8270 + k)
    col_parts([box_pts(-1.78, 1.78, 0.0, 0.34, -0.71, 0.71), box_pts(-2.3, -2.0, 0.0, 0.32, 0.1, 0.4)])
