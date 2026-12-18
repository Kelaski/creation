# camp_tent: somebody moved out of their house and into the yard. A sagging canvas ridge tent, patched,
# its doors rolled and tied back on a made bed with a bear in it; a cold fire with a pot of beans on a
# tripod, a marshmallow still on its stick; a crate with the lit storm lantern (the scene's LanternLight
# sits in its globe) and a mug. Walls too steep to stand on; the old collision.
COLORS.update(roles({"ct_c": "wall_mustard", "ct_c2": "wall_sage", "ct_p": "denim", "ct_p2": "red_dk", "ct_pole": "wood_dk", "ct_rope": "wall_cream", "ct_peg": "wood", "ct_st": "steel_dk", "ct_stl": "steel", "ct_sheet": "navy", "ct_bed": "red_dk",
                     "ct_bl": "denim", "ct_wh": "paper", "ct_bear": "wood", "ct_bear2": "cardboard", "ct_ink": "black", "ct_pack": "green_deep", "ct_lea": "wood_dk", "ct_rock": "stone_dk", "ct_rock2": "concrete_dk", "ct_ash": "stone",
                     "ct_soot": "black", "ct_bean": "copper", "ct_w": "wood", "ct_d": "wood_dk", "ct_g": "stone_dk", "ct_lan": "green_deep", "ct_brass": "brass", "ct_mug": "paper", "ct_tea": "soil", "ct_lbl": "red_dk", "ct_yel": "amber", "ct_jug": "navy"}))


def camp_tent():
    at()
    HX, HZ, RY = 1.0, 1.2, 1.5
    # --- poles, ridge rope, guys
    for sz in (-1, 1):
        z = sz * (HZ + 0.035)
        tb("TentPole", (0, 0, z), (0, RY + 0.12, z), 0.021, "ct_pole", 16)
        tb("PoleFerrule", (0, RY + 0.05, z), (0, RY + 0.125, z), 0.0278, "ct_brass", 16)
        tb("PoleSpike", (0, RY + 0.12, z), (0, RY + 0.2, z), 0.0085, "ct_st", 10, r1=0.003)
        e = Vector((0, 0.055, sz * (HZ + 1.28)))
        sweep_tube("Guy", [(0, RY + 0.13, z), tuple(Vector((0, RY + 0.13, z)).lerp(e, 0.5) - Vector((0, 0.02, 0))), tuple(e)], 0.0058, "ct_rope", 8)
        sweep_tube("GuyLoop", [(0.026 * math.cos(t), RY + 0.133, z + 0.026 * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]], 0.0062, "ct_rope", 8, closed=True)
        tb("Peg", (0, 0.11, sz * (HZ + 1.245)), (0, -0.01, sz * (HZ + 1.3)), 0.0125, "ct_peg", 12)
        q = Vector((0, RY + 0.13, z)).lerp(e, 0.62)
        rb("GuySlider", -0.012, 0.012, q.y - 0.045, q.y + 0.012, q.z - 0.0075, q.z + 0.0075, 0.003, "ct_peg")
    sweep_tube("RidgeRope", [(0, RY + 0.135, -HZ - 0.03), (0, RY + 0.022, -HZ + 0.12), (0, RY + 0.004, -0.6), (0, RY - 0.008, 0), (0, RY + 0.004, 0.6), (0, RY + 0.022, HZ - 0.12), (0, RY + 0.135, HZ + 0.03)], 0.0075, "ct_rope", 8)
    # --- the canvas: one sheet over the ridge, sagging between its pegs

    def skn(s, z):
        a = abs(s)
        w = z / HZ
        sag = 0.055 * math.sin(math.pi * min(1, a * 1.02)) * (1 - 0.5 * w * w) + 0.01 * math.sin(z * 17) * a * (1 - a) * 4
        hem = 0.035 * a ** 6 * (0.5 - 0.5 * math.cos((z + 0.9) / 0.9 * 2 * math.pi))
        rdg = 0.022 * (1 - w * w) * (1 - a) ** 3
        n = Vector((math.copysign(RY, s), HX, 0)).normalized()
        return Vector((s * HX, RY * (1 - a) - rdg + hem, z)) - n * sag
    nz, ns = 28, 22
    R = [[tuple(skn(-1 + 2 * i / ns, -HZ + 2 * HZ * j / nz)) for i in range(ns + 1)] for j in range(nz + 1)]
    bm = skin(R, closed=False)
    if sum(b2g(f.normal).y for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from("TentSkin", bm, ["ct_c"], sharp=80)
    thicken(o, 0.008)
    weld(o)
    densify(o, 0.06)
    paint_rules(o, [("ct_c2", lambda p, *_n: 0.2 + 0.1 * N3((p.x * 4, 0, p.z * 4), 1.0, 2) - p.y, ["ct_c"])])
    for z in (-0.6, 0.0, 0.6):        # seams
        for s in (-1, 1):
            L = []
            for i in range(13):
                q = s * (0.02 + 0.96 * i / 12)
                n = Vector((s * RY, HX, 0)).normalized()
                L.append(tuple(skn(q, z) + n * 0.005))
            sweep_tube("TentSeam", L, 0.0055, "ct_c2", 6)
    for (s0, z0, w, h, mk, sd) in ((-0.55, -0.28, 0.17, 0.15, "ct_p", 1), (0.42, 0.3, 0.2, 0.14, "ct_p2", 2), (-0.3, 0.86, 0.12, 0.13, "ct_p2", 3)):   # patches, stitched on
        sg = 1 if s0 > 0 else -1
        n = Vector((sg * RY, HX, 0)).normalized()
        G = [[tuple(skn(s0 + h * (j / 4 - 0.5) + 0.03 * (i / 4 - 0.5), z0 + w * 2 * (i / 4 - 0.5)) + n * 0.011) for i in range(5)] for j in range(5)]
        bm = skin(G, closed=False)
        if sum(b2g(f.normal).dot(n) for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        o = obj_from("Patch", bm, [mk], sharp=80)
        thicken(o, 0.0065)
        noback(weld(o), tuple(-n))
        for k in range(16):
            e, f = divmod(k, 4)
            t = (f + 0.5) / 4 - 0.5
            j, i = ((-0.5, t), (t, 0.5), (0.5, t), (t, -0.5))[e]
            c = skn(s0 + h * j + 0.03 * i, z0 + w * 2 * i) + n * 0.0115
            dv = (skn(s0 + h * j * 1.2 + 0.03 * i, z0 + w * 2 * i * 1.2) - skn(s0 + h * j * 0.8 + 0.03 * i, z0 + w * 2 * i * 0.8)).normalized() * 0.013
            tb("Stitch", tuple(c - dv), tuple(c + dv), 0.0035, "ct_rope", 6)
    # --- the back, and the two doors drawn aside
    ed_ = lambda y: HX * (1 - y / RY) - 0.012 - 0.05 * math.sin(math.pi * y / RY) * 0.5
    R = [[(ed_(y) * (-1 + 2 * i / 12), y, HZ - 0.03 + 0.02 * math.sin(i * 1.3) * (1 - y / RY)) for i in range(13)] for y in [0.004 + (RY - 0.06) * j / 10 for j in range(11)]]
    o = obj_from("TentBack", skin(R, closed=False), ["ct_c2"], sharp=80)
    thicken(o, 0.008)
    weld(o)

    def op(y):     # the doorway's half width
        t = max(0.0, min(1.0, (1.22 - y) / 1.22))
        return 0.012 + 0.44 * math.sin(min(1.0, t * 1.7) * math.pi / 2) ** 1.3 + (0.06 * max(0.0, (0.5 - y) / 0.5))
    for s in (-1, 1):
        ys = [0.004 + (RY - 0.08) * j / 14 for j in range(15)]
        R = [[(s * (op(y) + (ed_(y) - op(y)) * i / 8), y, -HZ + 0.03 - 0.016 * math.sin(i * 2.1 + y * 3) * (1 - y / RY)) for i in range(9)] for y in ys]
        o = obj_from("TentDoor", skin(R, closed=False), ["ct_c"], sharp=80)
        thicken(o, 0.008)
        weld(o)
        sweep_tube("DoorRoll", [(s * op(y), y, -HZ + 0.008) for y in [0.03 + 1.1 * j / 12 for j in range(13)]], 0.036, "ct_c", 14)
        for y in (0.35, 0.72):
            x = op(y)
            sweep_tube("DoorTie", [(s * x + 0.044 * math.cos(t), y + 0.01 * math.sin(t), -HZ + 0.008 + 0.044 * math.sin(t)) for t in [2 * math.pi * i / 14 for i in range(14)]], 0.0065, "ct_rope", 8, closed=True)
            for q in (-1, 1):
                sweep_tube("DoorTie", [(s * x, y, -HZ - 0.037), (s * x + q * 0.02, y - 0.03, -HZ - 0.047), (s * x + q * 0.025, y - 0.09, -HZ - 0.04)], 0.0055, "ct_rope", 8)
    for s in (-1, 1):
        for z in (-0.9, 0.0, 0.9):
            e = (s * (HX + 0.4), 0.05, z * 1.05)
            sweep_tube("WallGuy", [tuple(skn(s * 0.965, z)), ((s * (HX + 0.2)), 0.05, z * 1.02), e], 0.0052, "ct_rope", 8)
            tb("Peg", (s * (HX + 0.375), 0.1, z * 1.045), (s * (HX + 0.425), -0.01, z * 1.055), 0.0115, "ct_peg", 12)
            tb("Grommet", tuple(skn(s * 0.965, z) + Vector((s * 0.83, 0.55, 0)) * 0.004), tuple(skn(s * 0.965, z) + Vector((s * 0.83, 0.55, 0)) * 0.0125), 0.017, "ct_brass", 16)
    # --- inside: groundsheet, the bed, the bear, the pack
    rb("Groundsheet", -0.86, 0.86, 0.0, 0.014, -HZ + 0.06, HZ - 0.07, 0.005, "ct_sheet")
    with sub((-0.4, 0.0, 0.0)):
        loft_rings("Bedroll", [[(x, y, z) for (x, y) in rrect(-0.29, 0.29, 0.011, 0.085, 0.035, 5)] for z in (-0.98, -0.95, 0.95, 0.98)], "ct_bed", sharp=60)
        bm = skin([[(-0.315 + 0.63 * i / 14, (0.145 if 0 < i < 14 else 0.03) + 0.028 * math.sin(math.pi * i / 14) + (0.014 * N3((i * 0.45, j * 0.5, 2), 1.0, 3) if 0 < i < 14 else 0), -0.42 + 1.38 * j / 16) for i in range(15)] for j in range(17)], closed=False)
        o = obj_from("Blanket", bm, ["ct_bl"], sharp=80)
        thicken(o, 0.02)
        weld(o)
        bm = skin([[(-0.318 + 0.636 * i / 14, (0.16 if 0 < i < 14 else 0.04) + 0.028 * math.sin(math.pi * i / 14), -0.5 + 0.17 * j / 4) for i in range(15)] for j in range(5)], closed=False)
        o = obj_from("SheetFold", bm, ["ct_wh"], sharp=80)
        thicken(o, 0.016)
        weld(o)
        loft_rings("Pillow", [[(x * k, 0.085 + y0, -0.75 + z * k2) for (x, z) in rrect(-0.23, 0.23, -0.14, 0.14, 0.05, 6)] for (y0, k, k2) in ((0.0, 0.8, 0.8), (0.03, 0.98, 0.98), (0.05, 1.0, 1.0), (0.085, 0.9, 0.88), (0.1, 0.6, 0.6))], "ct_wh", sharp=70)
        with sub((0.0, 0.235, -0.68), pitch=22):       # tucked in, looking at the door
            ball3("Bear", (0, 0, 0), 0.088, "ct_bear", 24, 0.95)
            for s in (-1, 1):
                ball3("Bear", (s * 0.066, 0.066, 0.01), 0.032, "ct_bear", 16)
                ball3("BearEar", (s * 0.067, 0.067, -0.012), 0.0215, "ct_bear2", 14)
                tb("BearEye", (s * 0.032, 0.02, -0.076), (s * 0.033, 0.0205, -0.0875), 0.0105, "ct_ink", 14)
            ball3("BearSnout", (0, -0.02, -0.07), 0.037, "ct_bear2", 18, 0.85)
            ball3("BearNose", (0, -0.006, -0.1055), 0.0115, "ct_ink", 12, 0.75)
        for s in (-1, 1):
            ball3("BearPaw", (s * 0.085, 0.215, -0.47), 0.034, "ct_bear", 16)
    with sub((0.28, 0.012, 0.66), yaw=8):
        loft_rings("Pack", [[(x, y, z) for (x, z) in rrect(-w, w, -d, d, 0.05, 5)] for (y, w, d) in ((0.0, 0.14, 0.1), (0.03, 0.172, 0.13), (0.3, 0.17, 0.135), (0.4, 0.14, 0.11), (0.43, 0.09, 0.07))], "ct_pack", sharp=60)
        loft_rings("PackFlap", [[(x, y, z) for (x, z) in rrect(-w, w, -d, d * 0.8, 0.05, 5)] for (y, w, d) in ((0.31, 0.182, 0.15), (0.4, 0.162, 0.135), (0.452, 0.1, 0.08))], "ct_c", sharp=60)
        loft_rings("PackPocket", [[(x, y, z - 0.14) for (x, z) in rrect(-w, w, -0.04, 0.04, 0.025, 4)] for (y, w) in ((0.05, 0.1), (0.065, 0.11), (0.2, 0.11), (0.215, 0.1))], "ct_pack", sharp=60)
        for s in (-1, 1):
            rb("PackStrap", s * 0.09 - 0.012, s * 0.09 + 0.012, 0.2, 0.36, -0.166, -0.13, 0.003, "ct_lea")
            rb("PackBuckle", s * 0.09 - 0.018, s * 0.09 + 0.018, 0.235, 0.262, -0.173, -0.16, 0.003, "ct_brass")
        log3("BedRollUp", (0, 0.505, 0), 90, 0.36, 0.062, 3, "ct_p2", "ct_wh", "ct_p2")
    # --- the fire
    FX, FZ = 0.3, -2.6
    for k in range(10):
        a = 2 * math.pi * k / 10
        r = 0.085 + 0.018 * math.sin(k * 2.7)

        def stone(p, i=0, j=0, k=k):
            f = 1 + 0.05 * N3((p[0] * 7 + k, p[1] * 7, p[2] * 7), 1.0, k + 1)
            return (p[0] * f, p[1] * 0.8 * f, p[2] * f)
        revolve("FireStone", [(-r * math.cos(math.pi * i / 7), r * 1.2 * math.sin(math.pi * i / 7) if 0 < i < 7 else 0.0) for i in range(8)], (FX + 0.41 * math.cos(a), r * 0.62, FZ + 0.41 * math.sin(a)), "y", "ct_rock" if k % 3 else "ct_rock2", 16, deform=stone, sharp=40)
    blot("AshBed", (FX, 0.0, FZ), 0.36, 0.36, 3, "ct_soot", 0.016, 0.08, 40)
    blot("Ash", (FX, 0.006, FZ), 0.26, 0.24, 5, "ct_ash", 0.026, 0.25, 40)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.4
        d = Vector((math.cos(a), 0, math.sin(a)))
        p, q = Vector((FX, 0.15, FZ)) + d * 0.02, Vector((FX, 0.05, FZ)) + d * 0.29
        tb("Charred", tuple(p), tuple(p.lerp(q, 0.6)), 0.024, "ct_soot", 12, r1=0.034)
        tb("FireLog", tuple(p.lerp(q, 0.56)), tuple(q), 0.032, "ct_d", 12, r1=0.034)
    top = Vector((FX, 1.15, FZ))
    for k in range(3):
        a = math.radians(k * 120 + 10)
        f = Vector((FX + 0.54 * math.cos(a), -0.01, FZ + 0.54 * math.sin(a)))
        tb("Tripod", tuple(f), tuple(top + (top - f) * 0.05), 0.0105, "ct_st", 12)
    sweep_tube("TripodTie", [(FX + 0.034 * math.cos(i * 0.7), 1.125 + i * 0.0018, FZ + 0.034 * math.sin(i * 0.7)) for i in range(28)], 0.0055, "ct_rope", 8)
    for k in range(8):           # chain
        y = 1.11 - k * 0.046
        with sub((FX, y, FZ), yaw=90 * (k % 2)):
            sweep_tube("PotChain", [(0.0105 * math.cos(t), 0.0285 * math.sin(t), 0) for t in [2 * math.pi * i / 14 for i in range(14)]], 0.0042, "ct_st", 6, closed=True)
    revolve("Pot", [(0.35, 0.0), (0.352, 0.09), (0.375, 0.135), (0.43, 0.158), (0.54, 0.162), (0.572, 0.164), (0.578, 0.172), (0.588, 0.172), (0.59, 0.156), (0.52, 0.152), (0.5, 0.0)], (FX, 0, FZ), "y", "ct_soot", 40)
    revolve("Beans", [(0.505, 0.0), (0.505, 0.15), (0.545, 0.1505), (0.552, 0.1), (0.552, 0.0)], (FX, 0, FZ), "y", "ct_bean", 36)
    rnd = random.Random(8)
    for k in range(16):
        a, q = rnd.uniform(0, 6.28), 0.125 * math.sqrt(rnd.random())
        with sub((FX + q * math.cos(a), 0.554, FZ + q * math.sin(a)), yaw=rnd.uniform(0, 180)):
            ball3("Bean", (0, 0, 0), 0.0125, "ct_bean" if k % 3 else "ct_lbl", 10, 0.8, rings=5)
    sweep_tube("PotBail", smooth_path([(FX - 0.17, 0.57, FZ), (FX - 0.14, 0.68, FZ), (FX, 0.742, FZ), (FX + 0.14, 0.68, FZ), (FX + 0.17, 0.57, FZ)], 5), 0.0062, "ct_st", 10)
    sweep_tube("Ladle", smooth_path([(FX + 0.06, 0.53, FZ - 0.05), (FX + 0.11, 0.64, FZ - 0.09), (FX + 0.18, 0.77, FZ - 0.14), (FX + 0.2, 0.785, FZ - 0.16)], 4), 0.0075, "ct_stl", 10)
    # a marshmallow, waiting
    sweep_tube("Stick", smooth_path([(FX - 0.82, 0.012, FZ + 0.1), (FX - 0.45, 0.145, FZ + 0.05), (FX - 0.12, 0.27, FZ + 0.015)], 5), 0.0072, "ct_d", 10)
    d = Vector((0.33, 0.125, -0.035)).normalized()
    c = Vector((FX - 0.12, 0.27, FZ + 0.015))
    tb("Marshmallow", tuple(c - d * 0.045), tuple(c + d * 0.0), 0.0245, "ct_wh", 18)
    tb("MarshTop", tuple(c - d * 0.002), tuple(c + d * 0.016), 0.0245, "ct_bear", 18, r1=0.019)
    # --- the crate, its lantern and mug
    CX, CZ = -1.1, -2.3
    for k in range(3):
        y = 0.055 + 0.112 * k
        for s in (-1, 1):
            board("CrateSlat", (CX - 0.255, y, CZ + s * 0.2085), (CX + 0.255, y, CZ + s * 0.2085), 0.1, 0.015, (0, 0, s), "ct_w", "ct_g", k * 3 + s, 0.05, nails=(0.025, 0.485))
            board("CrateSlat", (CX + s * 0.2475, y, CZ - 0.2), (CX + s * 0.2475, y, CZ + 0.2), 0.1, 0.015, (s, 0, 0), "ct_w", "ct_g", k * 3 + s + 9, 0.05)
    for sx in (-1, 1):
        for sz in (-1, 1):
            rb("CratePost", CX + sx * 0.215 - 0.022, CX + sx * 0.215 + 0.022, 0.0, 0.342, CZ + sz * 0.178 - 0.0195, CZ + sz * 0.178 + 0.0195, 0.003, "ct_d")
    for k in range(4):
        z = CZ - 0.165 + k * 0.11
        board("CrateTop", (CX - 0.262, 0.35, z), (CX + 0.262, 0.35, z), 0.106, 0.018, (0, 1, 0), "ct_w", "ct_g", 30 + k, 0.05, nails=(0.03, 0.494))
    LX, LZ, T = CX - 0.08, CZ + 0.03, 0.359
    revolve("LanternTank", [(T, 0.0), (T, 0.07), (T + 0.006, 0.076), (T + 0.03, 0.076), (T + 0.044, 0.062), (T + 0.054, 0.04), (T + 0.066, 0.04), (T + 0.066, 0.0)], (LX, 0, LZ), "y", "ct_lan", 32)
    tb("LanternCap", (LX + 0.052, T + 0.034, LZ - 0.02), (LX + 0.056, T + 0.058, LZ - 0.021), 0.0125, "ct_brass", 14)
    revolve("LanternGlobe", [(T + 0.064, 0.0), (T + 0.064, 0.034), (T + 0.085, 0.048), (T + 0.115, 0.054), (T + 0.145, 0.05), (T + 0.18, 0.036), (T + 0.19, 0.033), (T + 0.19, 0.0)], (LX, 0, LZ), "y", "lamp_glow", 32)
    revolve("LanternHood", [(T + 0.186, 0.0), (T + 0.186, 0.052), (T + 0.194, 0.054), (T + 0.212, 0.034), (T + 0.22, 0.032), (T + 0.246, 0.032), (T + 0.252, 0.044), (T + 0.26, 0.04), (T + 0.268, 0.018), (T + 0.27, 0.0)], (LX, 0, LZ), "y", "ct_lan", 32)
    for s in (-1, 1):
        sweep_tube("LanternFrame", smooth_path([(LX + s * 0.064, T + 0.036, LZ), (LX + s * 0.082, T + 0.07, LZ), (LX + s * 0.08, T + 0.18, LZ), (LX + s * 0.062, T + 0.225, LZ), (LX + s * 0.03, T + 0.238, LZ)], 4), 0.0065, "ct_lan", 10)
    for t in (0.35, 1.57, 2.79):     # the globe's guard wires
        R = [((r_ + 0.006) * math.cos(t + 0.0), y, (r_ + 0.006) * math.sin(t + 0.0)) for (y, r_) in ((T + 0.066, 0.036), (T + 0.085, 0.048), (T + 0.115, 0.054), (T + 0.145, 0.05), (T + 0.18, 0.038), (T + 0.19, 0.036))]
        for s in (-1, 1):
            sweep_tube("GlobeWire", [(LX + s * x, y, LZ + s * z) for (x, y, z) in R], 0.0028, "ct_st", 6)
    sweep_tube("LanternBail", smooth_path([(LX - 0.083, T + 0.15, LZ), (LX - 0.1, T + 0.1, LZ + 0.05), (LX - 0.06, T + 0.035, LZ + 0.094), (LX, T + 0.0065, LZ + 0.108), (LX + 0.06, T + 0.035, LZ + 0.094), (LX + 0.1, T + 0.1, LZ + 0.05), (LX + 0.083, T + 0.15, LZ)], 4), 0.0042, "ct_st", 8)
    MX, MZ = CX + 0.15, CZ - 0.08
    revolve("Mug", [(T, 0.0), (T, 0.036), (T + 0.004, 0.039), (T + 0.078, 0.041), (T + 0.083, 0.043), (T + 0.083, 0.037), (T + 0.055, 0.036)], (MX, 0, MZ), "y", "ct_mug", 28)
    revolve("Tea", [(T + 0.05, 0.0), (T + 0.062, 0.0), (T + 0.062, 0.0365), (T + 0.05, 0.0365)], (MX, 0, MZ), "y", "ct_tea", 28)
    hoop("MugBand", [(T + 0.074, 0.0405), (T + 0.074, 0.047), (T + 0.085, 0.0485), (T + 0.085, 0.0425)], (MX, 0, MZ), "y", "ct_sheet", 28)
    sweep_tube("MugGrip", smooth_path([(MX + 0.037, T + 0.066, MZ), (MX + 0.065, T + 0.066, MZ), (MX + 0.072, T + 0.042, MZ), (MX + 0.062, T + 0.02, MZ), (MX + 0.036, T + 0.018, MZ)], 4), 0.0058, "ct_mug", 10)
    # --- firewood, the jug, the tins, a notice
    for (x, y, z, yw, sd) in ((1.2, 0.072, -2.2, 20, 1), (1.36, 0.074, -2.3, 17, 2), (1.5, 0.07, -2.42, 24, 3), (1.28, 0.2, -2.25, 16, 4), (1.43, 0.198, -2.36, 22, 5)):
        log3("Log", (x, y, z), yw, 0.5, 0.072, sd, "ct_d", "ct_bear2", "ct_w", sides=16)
    with sub((1.42, 0, -1.38), yaw=-14):
        loft_rings("Jug", [[(x, y, z) for (x, z) in rrect(-w, w, -d, d, 0.035, 5)] for (y, w, d) in ((0.0, 0.14, 0.075), (0.014, 0.155, 0.088), (0.3, 0.155, 0.088), (0.36, 0.12, 0.07), (0.385, 0.07, 0.045))], "ct_jug", sharp=60)
        tb("JugCap", (-0.03, 0.38, 0), (-0.03, 0.425, 0), 0.032, "ct_yel", 20)
        sweep_tube("JugGrip", smooth_path([(0.03, 0.375, 0), (0.05, 0.435, 0), (0.12, 0.425, 0), (0.135, 0.325, 0)], 4), 0.0125, "ct_jug", 12)
        rb("JugLabel", -0.1, 0.1, 0.1, 0.22, -0.0945, -0.07, 0.002, "ct_wh")
        text_mesh("JugText", "DO NOT", 0.036, lambda u, v, w: (-u, 0.182 + v, -0.0945 - w), 0.0065, "ct_lbl", bold=0.04, res=2)
        text_mesh("JugText", "DRINK", 0.036, lambda u, v, w: (-u, 0.135 + v, -0.0945 - w), 0.0065, "ct_lbl", bold=0.04, res=2)
    for (x, z, yw, rl, mk, tx) in ((-0.42, -1.66, 10, 0, "ct_lbl", "BEANS"), (-0.27, -1.72, -15, 0, "ct_bl", "BEANS"), (-0.06, -1.7, 25, 90, "ct_lbl", "BEANS")):
        with sub((x, 0.0468 if rl else 0.0, z), yaw=yw, roll=rl):
            revolve("Tin", [(0.0, 0.0), (0.0, 0.04), (0.003, 0.043), (0.008, 0.043), (0.011, 0.04), (0.104, 0.04), (0.107, 0.043), (0.112, 0.043), (0.112, 0.034), (0.02, 0.033), (0.02, 0.0)], (0, 0, 0), "y", "ct_stl", 28)
            hoop("TinLabel", [(0.018, 0.0403), (0.018, 0.0465), (0.097, 0.0465), (0.097, 0.0403)], (0, 0, 0), "y", mk, 28)
            text_mesh("TinText", tx, 0.02, lambda u, v, w: ((0.0465 + w) * math.cos(-math.pi / 2 - u / 0.0465), 0.058 + v, (0.0465 + w) * math.sin(-math.pi / 2 - u / 0.0465)), 0.0065, "ct_wh", bold=0.04, res=2)
    with sub((-1.28, 0.0, -1.5), yaw=14, roll=3):
        board("NoticePost", (0, -0.012, 0.016), (0, 0.62, 0.016), 0.045, 0.03, (0, 0, -1), "ct_d", "ct_g", 5, 0.0)
        board("Notice", (-0.2, 0.5, -0.0065), (0.2, 0.5, -0.0065), 0.2, 0.015, (0, 0, -1), "ct_w", "ct_g", 8, 0.0, nails=(0.2,))
        text_mesh("NoticeText", "VACANCY", 0.058, lambda u, v, w: (-u, 0.535 + v, -0.014 - w), 0.0065, "ct_lbl", bold=0.04, res=3)
        text_mesh("NoticeText", "1 BED, 1 BEAR", 0.036, lambda u, v, w: (-u, 0.458 + v, -0.014 - w), 0.0065, "ct_ink", bold=0.04, res=3)
    for (x, z, h, k) in ((1.5, 0.6, 0.36, 1), (-1.5, 1.0, 0.38, 2), (0.9, -3.2, 0.3, 3), (-1.72, -1.3, 0.34, 4), (0.95, 1.32, 0.3, 5)):
        weeds((x, 0.0, z), 7, h, 8530 + k)
    col_parts([[(x, 0.0, z) for x in (-HX, HX) for z in (-HZ, HZ)] + [(0.0, RY, -HZ), (0.0, RY, HZ)],
               box_pts(CX - 0.26, CX + 0.26, 0.0, 0.36, CZ - 0.22, CZ + 0.22), box_pts(FX - 0.5, FX + 0.5, 0.0, 0.16, FZ - 0.5, FZ + 0.5),
               box_pts(1.24, 1.61, 0.0, 0.46, -1.46, -1.29)])
