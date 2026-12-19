# billboard_roof: a rooftop advertising board on three steel skids, held down by concrete blocks.
# An open steel frame with a catwalk to change the sheets from; the paper is coming off at the
# corners, a bill poster left bucket, broom and lunch behind. Three spun-steel floods stand out on
# arms and light the face from below: two work, the third hangs by its cable.
# 5.8 m wide, frame top 5.08 m, the collision and the outline of the old one. Board: BoardKit
# paints it; nothing but loose paper may lie on it, and only at the rim, clear of the text.
COLORS.update(roles({"bb_paint": "green_deep", "bb_iron": "iron", "bb_zinc": "steel_dk", "bb_sheet": "steel", "bb_white": "white", "bb_paper": "paper", "bb_old": "wall_mustard", "bb_old2": "wall_terracotta",
                     "bb_conc": "concrete_dk", "bb_ink": "black", "bb_red": "red_dk", "bb_yel": "amber", "bb_rub": "rubber", "bb_wood": "wood", "bb_blue": "navy", "bb_glue": "wall_cream"}))


def billboard_roof():
    at()
    HW, BX, BY0, BY1 = 2.88, 2.75, 1.45, 4.95
    FY0, FY1 = BY0 - 0.13, BY1 + 0.13
    XS = (-2.4, 0.0, 2.4)
    Z = (0, 0, 1)
    board_frame(BX, BY0, BY1, "bb_paint", "bb_sheet", "bb_wood")
    # --- skids, pads, ties ---------------------------------------------------------------------------------------------
    for x in XS:
        beam("Skid", (x, 0.08, -0.9), (x, 0.08, 2.7), i_poly(0.2, 0.12, 0.014), (1, 0, 0), "bb_paint", rust_=(8 + x, 0.2), L=0.17)
        for z in (-0.7, 0.4, 1.5, 2.5):
            rb("SkidPad", x - 0.17, x + 0.17, 0.0, 0.0215, z - 0.16, z + 0.16, 0.006, "bb_rub")
    for (z0, sg) in ((-0.86, 1), (1.96, 1), (2.62, -1)):
        beam("Tie", (-2.62, 0.18, z0), (2.62, 0.18, z0), c_poly(0.12, 0.084, 0.01), (0, 0, sg), "bb_paint", v=(0, 1, 0) if sg > 0 else (0, -1, 0), rust_=(9 + z0, 0.16), L=0.16)
        for x in XS:
            for dx in (-0.06, 0.06):
                hexbolt("TieBolt", (x + dx, 0.222, z0 + sg * 0.06), (0, 1, 0), 0.013, "rust")
    # --- uprights on base plates, gussets, girts ---------------------------------------------------------------------------
    for x in XS:
        beam("Post", (x, 0.15, 0.08), (x, 5.08, 0.08), i_poly(0.17, 0.2, 0.014), (1, 0, 0), "bb_paint", v=(0, 0, 1), rust_=(20 + x, 0.27), L=0.2)
        rb("PostPlate", x - 0.15, x + 0.15, 0.138, 0.162, -0.09, 0.25, 0.004, "bb_iron")
        rb("PostCap", x - 0.1, x + 0.1, 5.06, 5.098, -0.035, 0.195, 0.004, "bb_iron")
        for (dx, dz) in ((-0.11, -0.13), (0.11, -0.13), (-0.11, 0.13), (0.11, 0.13)):
            hexbolt("PlateBolt", (x + dx, 0.162, 0.08 + dz), (0, 1, 0), 0.015, "rust")
        for sg in (-1, 1):
            tri = [(0.0, 0.16), (0.135, 0.16), (0.135, 0.18), (0.02, 0.38), (0.0, 0.38)]
            slab("PostGusset", tri if sg > 0 else [(-u, v) for (u, v) in tri][::-1], lambda u, v, w: (x + u, v, 0.08 + w), -0.006, 0.006, "bb_paint")
    for y in (FY0 + 0.3, (FY0 + FY1) / 2, FY1 - 0.3):
        beam("Girt", (-HW + 0.07, y, -0.074), (HW - 0.07, y, -0.074), c_poly(0.061, 0.14, 0.008), (0, 0, 1), "bb_paint", v=(0, 1, 0), rust_=(31 + y, 0.2), L=0.16)
        for x in XS:
            for sg in (-1, 1):
                beam("GirtClip", (x + sg * 0.085, y - 0.05, -0.0265), (x + sg * 0.085, y + 0.05, -0.0265), l_poly(0.07, 0.07, 0.008), (sg, 0, 0), "bb_zinc", v=(0, 0, 1))
                hexbolt("GirtBolt", (x + sg * 0.13, y, -0.0185), (0, 0, 1), 0.011, "rust")
    # --- raking stays: paired angles with a strut, a knee and crossed rods between the bays ----------------------------------
    stay_z = lambda y: 0.18 + (4.6 - y) / 4.4 * 2.32
    for x in XS:
        for sg in (-1, 1):
            beam("Stay", (x + sg * 0.007, 4.64, 0.16), (x + sg * 0.007, 0.2, 2.5), [(0.0, -0.035), (0.045, -0.035), (0.045, -0.026), (0.009, -0.026), (0.009, 0.035), (0.0, 0.035)] if sg > 0 else [(0.0, -0.035), (0.0, 0.035), (0.009, 0.035), (0.009, -0.026), (0.045, -0.026), (0.045, -0.035)], (sg, 0, 0), "bb_paint", v=(0, 0.466, 0.885), rust_=(40 + x + sg, 0.25), L=0.16)
        plt = lambda poly: slab("StayPlate", poly, lambda u, v, w: (x + w, v, u), -0.0072, 0.0072, "bb_zinc")
        plt([(0.1775, 4.34), (0.19, 4.28), (0.38, 4.28), (0.39, 4.33), (0.24, 4.72), (0.1775, 4.74)][::-1])
        plt([(2.2, 0.13), (2.58, 0.13), (2.6, 0.2), (2.5, 0.36), (2.36, 0.46), (2.24, 0.34)])
        plt([(stay_z(2.4) - 0.14, 2.33), (stay_z(2.4) + 0.0, 2.3), (stay_z(2.4) + 0.04, 2.36), (stay_z(2.4) - 0.04, 2.5), (stay_z(2.4) - 0.14, 2.46)])
        for (y, z) in ((4.6, 0.185), (4.42, 0.28), (0.4, 2.395), (0.26, 2.468), (2.4, stay_z(2.4))):
            for sg in (-1, 1):
                hexbolt("StayBolt", (x + sg * 0.016, y, z), (sg, 0, 0), 0.013, "rust")
        tb("Strut", (x, 2.4, 0.17), (x, 2.4, stay_z(2.4) - 0.1), 0.03, "bb_paint", 20)
        tb("Knee", (x, 0.32, 0.17), (x, 2.36, stay_z(2.4) - 0.1), 0.026, "bb_paint", 20)
    for (xa, xb) in ((XS[0], XS[1]), (XS[1], XS[2])):
        for (k, (x0, x1)) in enumerate(((xa, xb), (xb, xa))):
            off = 0.036 * (1 if k else -1)
            s0, s1 = (1 if x1 > x0 else -1), (1 if x0 > x1 else -1)
            a, b = Vector((x0 + s0 * 0.026, 4.3, stay_z(4.3) + off)), Vector((x1 + s1 * 0.026, 0.6, stay_z(0.6) + off))
            if xa == 0.0 and k == 1:     # one rod let go at its low end and swings loose
                d = (b - a).normalized()
                c = a + d * 1.2
                sweep_tube("TieRod", [tuple(a), tuple(a + d * 0.5), tuple(c + Vector((0.1, -0.06, 0))), (c.x + 0.32, c.y - 0.75, c.z + 0.16), (c.x + 0.3, c.y - 1.5, c.z + 0.2)], 0.01, "rust", 8)
                continue
            tb("TieRod", tuple(a), tuple(b), 0.01, "bb_zinc", 10)
            t = 0.3 if k else 0.7
            m, d = a.lerp(b, t), (b - a).normalized()
            e = d.cross(Vector((0, 0, 1))).normalized()
            for q in (-1, 1):
                tb("Turnbuckle", tuple(m + e * 0.018 * q), tuple(m + d * 0.16 + e * 0.018 * q), 0.0075, "bb_zinc", 8)
            for q in (0.0, 0.16):
                tb("Turnbuckle", tuple(m + d * (q - 0.016)), tuple(m + d * (q + 0.016)), 0.028, "bb_zinc", 12)
    # --- concrete ballast, cast with chipped arrises, one block cracked ------------------------------------------------------------
    for (k, cx) in enumerate((-1.2, 1.2)):
        for (j, (x0, x1, y0, y1, z0, z1)) in enumerate(((cx - 0.45, cx + 0.45, 0.22, 0.52, 1.92, 2.66), (cx - 0.42 + 0.06 * k, cx + 0.3 + 0.06 * k, 0.52, 0.8, 1.96, 2.62))):
            o = rb("Ballast", x0, x1, y0, y1, z0, z1, 0.022, "bb_conc")
            densify(o, 0.07)
            for v in o.data.vertices:
                p = b2g(v.co)
                e = sorted((min(p.x - x0, x1 - p.x), min(p.y - y0, y1 - p.y), min(p.z - z0, z1 - p.z)))
                if e[1] < 0.03 and N3(p, 6, 3 + k) > 0.12 and p.y > y0 + 0.02:
                    mid = Vector(((x0 + x1) / 2, p.y, (z0 + z1) / 2))
                    v.co = V3(p + (mid - p).normalized() * 0.03 + Vector((0, -0.012, 0)))
            paint_rules(o, [("dust", lambda p, n: N3(p, 3, 5) + 0.35 * N3(p, 9, 2) - 0.16, ["bb_conc"])])
        for dx in (-0.2, 0.2):
            X = cx + dx + 0.03 * k
            sweep_tube("BallastEye", [(X - 0.045, 0.79, 2.29), (X - 0.045, 0.83, 2.29), (X - 0.03, 0.855, 2.29), (X, 0.866, 2.29), (X + 0.03, 0.855, 2.29), (X + 0.045, 0.83, 2.29), (X + 0.045, 0.79, 2.29)], 0.011, "rust", 10)
    text_mesh("BallastText", "DO NOT SIT", 0.1, lambda u, v, w: (-1.2 - u, 0.36 + v, 1.92 - w), 0.006, "bb_yel", bold=0.02)
    # --- the catwalk: arms, knees, an open grating to stand on, toe board, ladder -----------------------------------------------------
    for x in XS:
        beam("WalkArm", (x, 0.945, -1.0), (x, 0.945, -0.013), c_poly(0.06, 0.088, 0.009), (1, 0, 0), "bb_paint", v=(0, 1, 0), rust_=(50 + x, 0.2))
        tb("WalkKnee", (x + 0.032, 0.36, -0.01), (x + 0.032, 0.915, -0.82), 0.024, "bb_paint", 18)
    for z in (-0.994, -0.69, -0.386):
        beam("WalkBearer", (-2.95, 0.99, z), (2.95, 0.99, z), [(-0.006, 0.0), (0.006, 0.0), (0.006, 0.045), (-0.006, 0.045)], (0, 0, 1), "bb_zinc", v=(0, 1, 0))
    for k in range(9):
        z = -0.994 + 0.608 * (k + 0.5 if k < 4 else k + 0.5) / 9
        bx("GrateBar", (0.0, 1.0175, z), (2.94, 0.011, 0.0035), "bb_zinc")
    for k in range(48):
        x = -2.93 + 5.86 * k / 47
        if k in (30, 31):
            continue          # two bars kicked out
        bx("GrateCross", (x, 1.02, -0.69), (0.0045, 0.0125, 0.302), "rust" if k % 11 == 4 else "bb_zinc")
    o = beam("ToeBoard", (-2.95, 1.07, -1.0055), (2.95, 1.07, -1.0055), [(-0.005, -0.06), (0.005, -0.06), (0.005, 0.06), (-0.005, 0.06)], (0, 0, 1), "bb_paint", v=(0, 1, 0), rust_=(60, 0.3), L=0.1)
    sag = []
    for k in range(5):
        x = -2.8 + 1.4 * k
        sweep_tube("LifeEye", [(x, FY0 + 0.02, -0.3), (x, FY0 + 0.02, -0.385)], 0.011, "bb_zinc", 10)
        sweep_tube("LifeRing", [(x, FY0 + 0.02 + 0.02 * math.cos(q * math.pi / 5), -0.402 + 0.02 * math.sin(q * math.pi / 5)) for q in range(10)], 0.0065, "bb_zinc", 8, closed=True)
        if k:
            sag += [(x - 1.4 + 1.4 * q / 6, FY0 + 0.008 - 0.09 * math.sin(math.pi * q / 6), -0.405) for q in range(1 if k > 1 else 0, 7)]
    sweep_tube("Lifeline", sag, 0.0065, "bb_yel", 8)
    for z in (-0.92, -0.5):
        sweep_tube("Ladder", [(2.99, 0.0, z), (2.99, 1.62, z), (2.985, 1.7, z), (2.95, 1.74, z), (2.9, 1.74, z), (2.872, 1.7, z), (2.87, 1.6, z), (2.87, 1.02, z)], 0.019, "bb_paint", 16)
        tb("LadderFoot", (2.99, 0.0, z), (2.99, 0.014, z), 0.045, "bb_rub", 20)
    for k in range(5):
        tb("Rung", (2.99, 0.2 + k * 0.2, -0.92), (2.99, 0.2 + k * 0.2, -0.5), 0.013, "rust" if k == 1 else "bb_zinc", 14)
    # --- the floods: an arm each out from the catwalk, a spun reflector aimed at the middle of its third ---------------------------------
    LC = {}
    for (x, dead) in ((-2.0, True), (0.0, False), (2.0, False)):
        sweep_tube("LampArm", [(x, 0.955, -0.97), (x, 0.965, -1.3), (x, 0.985, -1.62), (x, 1.0, -1.72), (x, 1.03, -1.79), (x, 1.085, -1.81)], 0.021, "bb_paint", 16)
        rb("ArmClamp", x - 0.035, x + 0.035, 0.915, 0.997, -1.018, -0.96, 0.006, "bb_iron")
        hexbolt("ClampBolt", (x, 0.957, -1.018), (0, 0, -1), 0.011, "rust")
        if not dead:
            c = Vector((x, 1.21, -1.76))
            aim = Vector((0, math.sin(math.radians(50)), math.cos(math.radians(50))))
            o, _ = flood_shade("Flood", tuple(c), tuple(aim), "bb_paint", "bb_white", "flood")
            rust_on(o, "bb_paint", 70 + x, 0.28, k=9, L=0.04)
            LC[x] = c
            e = Vector((0, aim.z, -aim.y))
            for s in (-1, 1):      # its yoke
                sweep_tube("Yoke", [(x, 1.075, -1.81), (x + s * 0.05, 1.085, -1.808), (x + s * 0.072, 1.11, -1.803), tuple(c - aim * 0.1 + Vector((s * 0.06, 0, 0))), tuple(c - aim * 0.1 + Vector((s * 0.03, 0, 0)))], 0.0085, "bb_iron", 10)
            sweep_tube("LampCord", [tuple(c - aim * 0.13), tuple(c - aim * 0.17 + Vector((0.01, 0, 0))), (x + 0.03, 1.02, -1.86), (x + 0.032, 0.985, -1.72), (x + 0.02, 0.955, -1.4), (x + 0.022, 0.95, -1.05)], 0.007, "bb_rub", 8)
        else:      # this one hangs by its cord, its bulb long gone
            c = Vector((x + 0.05, 0.72, -1.84))
            o, _ = flood_shade("Flood", tuple(c), (0.35, -1.0, 0.2), "bb_paint", "bb_white", "flood", dead=True)
            rust_on(o, "bb_paint", 77, 0.14, k=9, L=0.04)
            n_ = Vector((0.35, -1.0, 0.2)).normalized()
            sweep_tube("LampCord", [(x + 0.022, 0.95, -1.05), (x + 0.02, 0.955, -1.45), (x + 0.012, 0.995, -1.76), (x - 0.0, 1.105, -1.815), (x - 0.02, 1.1, -1.86), tuple(c - n_ * 0.22 + Vector((-0.01, 0.0, 0))), tuple(c - n_ * 0.13)], 0.007, "bb_rub", 8)
            sweep_tube("Yoke", [(x, 1.075, -1.81), (x + 0.04, 1.085, -1.805), (x + 0.08, 1.12, -1.8), (x + 0.1, 1.18, -1.83)], 0.0085, "rust", 10)
    tb("LampConduit", (-2.06, 1.143, -0.985), (2.06, 1.143, -0.985), 0.013, "bb_zinc", 14)
    for x in (-2.0, -1.0, 0.0, 1.0, 2.0):
        rb("ConduitSaddle", x - 0.014, x + 0.014, 1.09, 1.16, -1.004, -0.972, 0.004, "bb_iron")
    # --- the feed: a disconnect on the tail tie, conduit to a box on the middle upright ---------------------------------------------------
    rb("Disconnect", 0.16, 0.42, 0.222, 0.66, 2.5, 2.62, 0.012, "bb_zinc")
    with sub((0.178, 0.45, 2.618), yaw=-105):          # its door hangs open
        rb("DisconnectDoor", 0.0, 0.225, -0.195, 0.195, 0.0, 0.01, 0.004, "bb_zinc")
        slab("DoorSign", [(0.06, -0.06), (0.17, -0.06), (0.115, 0.05)], lambda u, v, w: (u, v, 0.01 + w), -0.002, 0.0062, "bb_yel")
        slab("DoorSign", [(0.107, -0.048), (0.122, -0.048), (0.122, -0.038), (0.107, -0.038)], lambda u, v, w: (u, v, 0.01 + w), 0.004, 0.0125, "bb_ink")
        slab("DoorSign", [(0.109, -0.03), (0.12, -0.03), (0.1235, 0.012), (0.106, 0.012)], lambda u, v, w: (u, v, 0.01 + w), 0.004, 0.0125, "bb_ink")
    rb("DisconnectIn", 0.178, 0.402, 0.262, 0.638, 2.612, 2.6265, 0.003, "bb_ink")
    for k in range(3):
        tb("Fuse", (0.225 + 0.065 * k, 0.34, 2.638), (0.225 + 0.065 * k, 0.47 - (0.03 if k == 1 else 0), 2.638), 0.015, "bb_glue" if k != 1 else "rust", 14)
        for y in (0.335, 0.465):
            rb("FuseClip", 0.209 + 0.065 * k, 0.241 + 0.065 * k, y - 0.012, y + 0.012, 2.622, 2.64, 0.002, "brass")
    tb("DisconnectHandle", (0.415, 0.5, 2.56), (0.445, 0.5, 2.56), 0.02, "bb_iron", 16)
    tb("DisconnectHandle", (0.44, 0.495, 2.56), (0.452, 0.61, 2.56), 0.011, "bb_red", 14)
    rb("JBox", -0.13, 0.13, 1.42, 1.76, 0.174, 0.33, 0.012, "bb_zinc")
    rb("JBoxLid", -0.122, 0.122, 1.43, 1.75, 0.326, 0.338, 0.005, "bb_zinc")
    for (dx, dy) in ((-0.1, -0.14), (0.1, -0.14), (-0.1, 0.14), (0.1, 0.14)):
        tb("JBoxScrew", (dx, 1.59 + dy, 0.336), (dx, 1.59 + dy, 0.343), 0.008, "rust", 10)
    sweep_tube("Conduit", [(0.07, 1.43, 0.25), (0.07, 0.33, 0.29), (0.07, 0.22, 0.3), (0.07, 0.17, 0.34), (0.07, 0.158, 0.42), (0.07, 0.158, 1.84), (0.07, 0.17, 1.9), (0.07, 0.225, 1.93), (0.07, 0.237, 1.99), (0.07, 0.237, 2.45), (0.085, 0.237, 2.52), (0.13, 0.237, 2.555), (0.18, 0.25, 2.56)], 0.0135, "bb_zinc", 12)
    # --- the face comes off: torn corners, an older sheet under each; nothing near the text ---------------------------------------------------
    paper_flap(-BX, BY1, 1, -1, 0.62, 0.42, 3, old="bb_old2", lift=0.16)
    paper_flap(BX, BY0, -1, 1, 0.5, 0.5, 7, old="bb_old", lift=0.18)
    paper_flap(-BX, BY0, 1, 1, 0.3, 0.26, 11, old="bb_old", lift=0.12)
    paper_flap(BX, BY1, -1, -1, 0.22, 0.2, 13, old="bb_old2", lift=0.1)
    with sub((1.95, FY0 + 0.015, -0.312)):
        slab("OpPlate", rrect(-0.42, 0.42, -0.052, 0.052, 0.014, 4), lambda u, v, w: (-u, v, -w), -0.006, 0.013, "bb_blue")
        text_mesh("OpText", "GORP OUTDOOR ADS", 0.058, lambda u, v, w: (-u, v, -0.0127 - w), 0.006, "bb_paper", bold=0.015)
        for s in (-1, 1):
            tb("OpBolt", (s * 0.395, 0, -0.01), (s * 0.395, 0, -0.021), 0.011, "rust", 12)
    # --- left behind: the bill poster's bucket and broom, a lunch pail, pigeons with a view ------------------------------------------------------
    hoop("Bucket", [(1.033, 0.0), (1.033, 0.085), (1.24, 0.118), (1.244, 0.124), (1.25, 0.122), (1.25, 0.113), (1.044, 0.08), (1.042, 0.0)], (1.1, 0, -0.62), "y", "bb_zinc", 32)
    tb("BucketFloor", (1.1, 1.032, -0.62), (1.1, 1.046, -0.62), 0.083, "bb_zinc", 32)
    revolve("Glue", [(1.04, 0.0), (1.04, 0.095), (1.19, 0.108), (1.2, 0.09), (1.196, 0.04), (1.2, 0.0)], (1.1, 0, -0.62), "y", "bb_glue", 28)
    sweep_tube("BucketBail", [(1.1 + 0.125 * math.cos(q * math.pi / 10), 1.238 - 0.075 * math.sin(q * math.pi / 10), -0.62 - 0.1 * math.sin(q * math.pi / 10)) for q in range(11)], 0.0045, "bb_iron", 8)
    slab("GlueRun", [(-0.016, -0.13), (0.0, -0.15), (0.016, -0.13), (0.02, 0.0), (-0.02, 0.0)], lambda u, v, w: (1.1 + u, 1.2465 + v, -0.62 - 0.1225 - 0.16 * v - w), -0.004, 0.0065, "bb_glue")
    tb("BroomPole", (0.83, 1.0435, -0.8), (-0.62, 1.0435, -0.74), 0.0125, "bb_wood", 14)
    with sub((-0.62, 1.062, -0.74), yaw=90 + 2.4):
        rb("BroomHead", -0.15, 0.15, -0.028, 0.028, -0.03, 0.02, 0.01, "bb_wood")
        loft_rings("Bristles", [[(u * (1 + 0.1 * e), v * (1 + 0.1 * e), -0.028 - e * 0.09) for (u, v) in rrect(-0.14, 0.14, -0.022, 0.022, 0.008, 2)] for e in (0.0, 0.5, 1.0)], "bb_glue")
    rb("LunchPail", -1.0, -0.72, 1.0325, 1.2, -0.62, -0.47, 0.018, "bb_red")
    loft_rings("LunchLid", [[(x, 1.197 + 0.066 * math.sin(q * math.pi / 10), -0.545 - 0.076 * math.cos(q * math.pi / 10)) for q in range(11)] for x in (-1.003, -0.717)], "bb_red")
    for x in (-0.94, -0.78):
        rb("LunchClasp", x - 0.012, x + 0.012, 1.17, 1.215, -0.631, -0.612, 0.003, "brass")
    sweep_tube("LunchHandle", [(-0.92, 1.258, -0.545), (-0.915, 1.29, -0.545), (-0.89, 1.302, -0.545), (-0.83, 1.302, -0.545), (-0.805, 1.29, -0.545), (-0.8, 1.258, -0.545)], 0.006, "bb_iron", 10)
    pigeon((-1.92, FY1 + 0.024, -0.2), 20)
    pigeon((-1.6, FY1 + 0.024, -0.18), 200)
    pigeon((2.25, FY1 + 0.024, -0.2), -60)
    for (x, r_) in ((-1.75, 0.035), (2.1, 0.03), (0.5, 0.022)):
        o = blot("Lime", (x, FY1 + 0.0185, -0.2), r_, r_ * 0.8, 3 + x, "bb_white", 0.0075, 0.5, 18)
        slab("LimeRun", [(x - 0.011, FY1 + 0.005 - 0.11), (x, FY1 - 0.125), (x + 0.011, FY1 - 0.1), (x + 0.013, FY1 - 0.005), (x - 0.013, FY1 - 0.005)], lambda u, v, w: (u, v, -0.318 - w), -0.02, 0.0062, "bb_white")
    parts = [box_pts(-HW - 0.02, HW + 0.02, FY0 - 0.02, FY1 + 0.02, -0.335, 0.18), box_pts(-2.83, 2.83, FY0 - 0.05, FY0 + 0.05, -0.44, -0.33), box_pts(-2.95, 2.95, 0.99, 1.02, -1.0, -0.38),
             box_pts(-0.45 - 1.2, 0.45 - 1.2, 0.14, 0.8, 1.92, 2.66), box_pts(-0.45 + 1.2, 0.45 + 1.2, 0.14, 0.8, 1.92, 2.66)]
    for x in XS:
        parts.append(box_pts(x - 0.1, x + 0.1, 0.0, 0.14, -0.9, 2.7))
        parts.append(box_pts(x - 0.09, x + 0.09, 0.14, FY0, -0.02, 0.18))
        parts.append(box_pts(x - 0.04, x + 0.04, 0.9, 0.99, -1.0, -0.01))
        parts.append([(x + dx, y, z) for dx in (-0.05, 0.05) for (y, z) in ((4.6, 0.13), (4.6, 0.28), (0.14, 2.4), (0.14, 2.6))])
    col_parts(parts)
