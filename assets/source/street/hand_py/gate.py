# gate: the road gate, shut for good (12 m). Two sliding leaves of wavy painted tin in welded frames, welded
# shut again with a beam, scrap plates and far too many locks; razor wire on top; plastered piers at the ends.
# Solid: nothing sees through. Inner face -z, nothing nearer than z -0.265.
exec(open(ROOT + "assets/source/street/hand_py/fence_panel.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"gt_fr": "gunmetal", "gt_sh": "green_deep", "gt_sh2": "denim", "gt_yel": "amber", "gt_blk": "black", "gt_st": "steel_dk", "gt_lt": "steel", "gt_wh": "paper", "gt_red": "red_dk", "gt_wood": "wood", "gt_wood2": "wood_dk", "gt_brass": "brass", "gt_tag": "orange", "gt_tag2": "pink", "gt_wire": "steel", "gt_ink": "black", "gt_pl": "steel_dk", "gt_pl2": "wall_terracotta"}))


def gt_sheet(x0, x1, y0, y1, mk, seed):
    """Corrugated sheeting, one skin a side (4 cm deep waves of 15 cm), rusting from the bottom up."""
    n = max(8, round((x1 - x0) / 0.15) * 6)
    for s in (-1, 1):
        G = []
        for y in ((y0, y1) if s > 0 else (y0, y0 + 0.35, y0 + 0.8, (y0 + y1) / 2, y1 - 0.7, y1)):
            G.append([(x0 + (x1 - x0) * i / n, y, s * 0.02 + 0.016 * math.sin(2 * math.pi * i / 6)) for i in range(n + 1)])
        bm = skin(G, closed=False)
        bm.normal_update()
        if sum(b2g(f.normal).z * f.calc_area() for f in bm.faces) * s < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        o = obj_from("Sheet", bm, [mk], sharp=60)
        if s > 0:
            continue
        densify(o, 0.5)
        f = lambda p: N3((p.x * 1.6, p.y * 0.5, 0), 1.0, seed) + 0.35 * N3(p, 5, 3) - 0.5 + 0.75 * max(0.0, 1 - (p.y - y0) / 1.1) + 0.3 * max(0.0, 1 - (y1 - p.y) / 0.5)
        paint_rules(o, [("stain", lambda p, n_: f(p) + 0.1, [mk]), ("rust", lambda p, n_: f(p), [mk, "stain"])])


def gt_lock(c, s, mk, yaw=0.0, roll=0.0):
    """A padlock hanging from c (its shackle's top)."""
    with sub(c, yaw=yaw, roll=roll):
        sweep_tube("Shackle", [(-0.3 * s, -1.0 * s, 0), (-0.3 * s, -0.4 * s, 0)] + [(0.3 * s * math.cos(a), -0.3 * s + 0.3 * s * math.sin(a), 0) for a in [math.pi - math.pi * i / 8 for i in range(9)]] + [(0.3 * s, -1.0 * s, 0)], 0.085 * s, "gt_lt", 10)
        o = rb("Padlock", -0.5 * s, 0.5 * s, -1.75 * s, -0.8 * s, -0.17 * s, 0.17 * s, 0.07 * s, mk)
        tb("Keyhole", (0, -1.2 * s, -0.16 * s), (0, -1.2 * s, -0.17 * s - 0.0072), 0.1 * s, "gt_ink", 14)
        rb("Keyhole", -0.04 * s, 0.04 * s, -1.45 * s, -1.2 * s, -0.17 * s - 0.0066, -0.16 * s, 0.0, "gt_ink")


def gt_chain(P, pitch=0.062, r=0.0075, mk="gt_lt"):
    """A chain of real links along P."""
    S_ = smooth_path(P, 8)
    Q, left = [], 0.0
    for a, b in zip(S_, S_[1:]):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        while left < L:
            Q.append((a.lerp(b, left / L), (b - a).normalized()))
            left += pitch
        left -= L
    for k, (p, d) in enumerate(Q):
        s = d.cross(Vector((0, 0, 1)))
        s = (s if s.length > 0.1 else Vector((1, 0, 0))).normalized()
        u = s if k % 2 else d.cross(s).normalized()
        sweep_tube("Chain", [tuple(p + d * (0.026 * math.sin(a) + 0.015 * (1 if math.sin(a) > 0 else -1)) + u * 0.0195 * math.cos(a)) for a in [2 * math.pi * (i + 0.5) / 10 for i in range(10)]], r, mk, 6, closed=True)


def gate():
    at()
    for s in (-1, 1):                   # --- end piers, the wall's
        x = s * 5.85
        rb("EndCore", x - 0.124, x + 0.124, 0.5, 5.92, -0.212, 0.187, 0.0, "fp_mort")
        o = rb("EndBase", x - 0.15, x + 0.15, 0.0, 0.64, -0.24, 0.235, 0.02, "fp_con")
        densify(o, 0.1)
        paint_rules(o, [("fp_con2", lambda p, n: N3(p, 3, 5) - 0.1, ["fp_con"]), ("fp_moss", lambda p, n: 0.12 + 0.15 * N3(p, 5, 3) - p.y, ["fp_con", "fp_con2"])])
        n = 35
        h = (5.9 - 0.64) / n

        def gone(px, y, pz, x=x, s=s):
            return N3((px * 1.6, y * 0.8, pz * 1.6 + s), 1.0, 31) + 0.18 * N3((px * 5, y * 4, pz * 5), 1.0, 2) - 0.36
        front = fp_side("EndPlaster", (x, 0, 0), 0, -0.14, 0.14, 0.62, 5.91, 0.232, gone, 41 + s)
        road = fp_side("EndPlaster", (x, 0, 0), 90 * s, -0.232 if s > 0 else -0.2, 0.2 if s > 0 else 0.232, 0.62, 5.91, 0.14, gone, 51 + s)
        for j in range(n):
            y = 0.64 + j * h
            near = lambda f, us: any(f(u, y + h * v) > -0.06 for u in us for v in (-0.2, 0.5, 1.2))
            for (a, b, q) in (((-0.135, 0.03, 0), (0.03, 0.135, 1)) if j % 2 else ((-0.135, -0.04, 0), (-0.04, 0.135, 1))):
                t = 0.8 * math.sin(j * 7.7 + s * 3 + q * 2)
                if near(front, (a, (a + b) / 2, b)):
                    with sub((x, 0, 0)):
                        fp_brick("fp_br3" if t > 0.45 else ("fp_br2" if t < -0.6 else "fp_br"), a + 0.005, b - 0.005, y + 0.006, y + h - 0.006, -0.22, j * 5 + q, -0.208)
            if near(road, (-0.2, -0.1, 0.0, 0.1, 0.2)):
                with sub((x, 0, 0), yaw=90 * s):       # the side that faces the road (-z turned to look at the leaves)
                    fp_brick("fp_br" if j % 3 else "fp_br3", -0.2, 0.2, y + 0.006, y + h - 0.006, -0.131, j + 300, -0.119)
        o = loft_rings("EndCap", [[(x + a * f, y, b * f) for (a, b) in dense_rrect(-0.15, 0.15, -0.25, 0.245, 0.02, 3, 3, 4)] for (f, y) in ((0.92, 5.89), (1.0, 5.91), (1.0, 5.98), (0.93, 6.0), (0.35, 6.05))], "fp_con", sharp=40)
        paint_rules(o, [("fp_moss", lambda p, n: N3(p, 5, 3) - 0.05, ["fp_con"])])
    for s in (-1, 1):                   # --- the leaves
        x0, x1 = (0.03, 5.725) if s > 0 else (-5.725, -0.03)
        xm = (x0 + x1) / 2
        gt_sheet(x0 + 0.05, x1 - 0.05, 0.3, 5.6, "gt_sh" if s < 0 else "gt_sh2", 3 + s)
        for (y, h) in ((0.3, 0.07), (2.95, 0.062), (5.6, 0.07)):
            o = rb("DoorRail", x0 + 0.015, x1 - 0.015, y - h, y + h, -0.056, 0.056, 0.012, "gt_fr")
            noback(o)                   # the side that faces away from the town is never seen
        for xx in (x0 + 0.055, x1 - 0.055) + ((x0 + 1.95, x1 - 1.95) if s > 0 else (x0 + 1.95, x1 - 1.95)):
            o = rb("DoorStile", xx - 0.05, xx + 0.05, 0.24, 5.66, -0.0625, 0.0625, 0.012, "gt_fr")
            noback(o)
        # kick plate with hazard stripes worn through
        o = rb("KickPlate", x0 + 0.1, x1 - 0.1, 0.42, 0.9, -0.073, -0.04, 0.004, "gt_blk")
        rust_on(o, "gt_blk", 31 + s, 0.3, k=3, L=0.2)
        a0, a1, w = x0 + 0.115, x1 - 0.115, 0.22
        for k in range(-2, 14):
            q = a0 + k * 2 * w
            P_ = []                     # a slanted bar of yellow, cut off square at the plate's ends
            for (x, y) in ((q, 0.432), (q + w, 0.432), (q + w + 0.4, 0.888), (q + 0.4, 0.888)):
                P_.append((x, y))
            for (lim, sg) in ((a0, 1), (a1, -1)):
                out = []
                for i in range(len(P_)):
                    (xa, ya), (xb, yb) = P_[i], P_[(i + 1) % len(P_)]
                    da, db = (xa - lim) * sg, (xb - lim) * sg
                    if da >= 0:
                        out.append((xa, ya))
                    if da * db < 0:
                        t = da / (da - db)
                        out.append((xa + (xb - xa) * t, ya + (yb - ya) * t))
                P_ = out
                if not P_:
                    break
            if len(P_) < 3 or max(x for x, y in P_) - min(x for x, y in P_) < 0.05:
                continue
            o = slab("KickStripe", P_, lambda u, v, w_: (u, v, w_), -0.0795, -0.06, "gt_yel")
            rust_on(o, "gt_yel", 50 + k + 20 * s, 0.22, k=4, L=0.13, stain="gt_blk")
        for k in range(12):
            for y in (0.45, 0.87):
                ball3("KickRivet", (x0 + 0.16 + k * (x1 - x0 - 0.32) / 11, y, -0.0795), 0.0105, "gt_st", 8, 0.7, rings=4)
        for xx in (x0 + 0.6, x1 - 0.6):       # wheels on the rail, one flat spot of grease
            for q in (-1, 1):
                slab("WheelFork", [(-0.06, 0.1), (0.06, 0.1), (0.075, 0.27), (-0.075, 0.27)], lambda u, v, w, q=q: (xx + u, v, q * 0.04 + w), -0.006, 0.006, "gt_st")
            hoop("Wheel", [(-0.034, 0.0), (-0.034, 0.1), (-0.03, 0.108), (-0.016, 0.1), (0.016, 0.1), (0.03, 0.108), (0.034, 0.1), (0.034, 0.0)], (xx, 0.13, 0), "z", "gt_blk", 24)
            tb("WheelAxle", (xx, 0.13, -0.064), (xx, 0.13, 0.064), 0.031, "gt_lt", 12)
    o = rb("GroundRail", -5.708, 5.708, 0.0, 0.038, -0.035, 0.035, 0.008, "gt_st")
    noback(o, (0, -1, 0))
    noback(rb("GroundPlate", -5.72, 5.72, 0.0, 0.0285, -0.1, 0.1, 0.003, "gt_fr"), (0, -1, 0))      # the undersides lie on the road
    # --- welded shut: meeting stile, a railway beam across, odd plates ------------------------------------------------------------
    rb("MeetStile", -0.09, 0.09, 0.28, 5.62, -0.0835, -0.05, 0.01, "gt_fr")
    for k in range(7):
        y = 0.7 + k * 0.75
        for q in (-1, 1):                     # weld beads
            ball3("Weld", (q * 0.092, y, -0.068), 0.016, "gt_lt", 8, 1.6, rings=4)
            ball3("Weld", (q * 0.093, y + 0.035, -0.068), 0.014, "gt_lt", 8, 1.6, rings=4)
    with sub((0.1, 1.62, -0.11), roll=-1.6):
        beam("BarBeam", (-2.2, 0, 0), (2.2, 0, 0), i_poly(0.07, 0.2, 0.016), (0, 0, 1), "gt_pl2", v=(0, 1, 0), rust_=(3, 0.16), L=0.14)
        for x in (-1.75, 0.0, 1.6):
            for q in (-1, 1):
                sweep_tube("BeamStrap", smooth_path([(x, q * 0.16, 0.055), (x, q * 0.145, -0.015), (x, q * 0.112, -0.05), (x, 0.0, -0.052)], 4), 0.011, "gt_st", 10)
                hexbolt("BeamNut", (x, q * 0.165, 0.045), (0, 0, -1), 0.02, "rust")
    for (x, y, w, h, rr, mk, sd) in ((-2.35, 2.35, 0.42, 0.3, 4, "gt_pl", 1), (1.75, 4.65, 0.46, 0.34, -6, "gt_pl2", 2), (4.4, 2.3, 0.36, 0.42, 3, "gt_pl", 3), (-4.5, 4.55, 0.4, 0.3, -4, "gt_pl", 4)):
        with sub((x, y, 0), roll=rr):         # patches over somebody's holes
            o = loft_rings("Patch", [[(a * f, b * f, z) for (a, b) in rrect(-w, w, -h, h, 0.03, 3)] for (f, z) in ((1.0, -0.036), (1.0, -0.066), (0.99, -0.072))], mk, sharp=35)
            rust_on(o, mk, 20 + sd, 0.2, k=3, L=0.1)
            for q in range(4):
                for t in (-1, 1):
                    ball3("PatchRivet", (-w + 0.05 + q * (2 * w - 0.1) / 3, t * (h - 0.045), -0.072), 0.0155, "gt_lt", 10, 0.7, rings=4)
    with sub((-4.1, 1.75, 0), roll=-13):      # planks nailed on by somebody without a welder
        board("Plank", (-0.95, 0, -0.077), (0.95, 0, -0.077), 0.2, 0.03, (0, 0, -1), "gt_wood", "gt_wood2", 4, 0.0, nails=(0.12, 1.78))
    with sub((-4.1, 1.75, 0), roll=17):
        board("Plank", (-0.9, 0, -0.108), (0.9, 0, -0.108), 0.18, 0.03, (0, 0, -1), "gt_wood", "gt_wood2", 9, 0.0, nails=(0.12, 1.68))
    # --- locks: a chain through a ring each side, and every padlock in town ------------------------------------------------------------------
    for q in (-1, 1):
        sweep_tube("LockRing", [(q * 0.26 + 0.055 * math.cos(a), 2.62 + 0.055 * math.sin(a), -0.092) for a in [2 * math.pi * i / 20 for i in range(20)]], 0.012, "gt_st", 10, closed=True)
        rb("LockPlate", q * 0.26 - 0.07, q * 0.26 + 0.07, 2.53, 2.7, -0.078, -0.05, 0.006, "gt_st")
    gt_chain([(-0.26, 2.59, -0.112), (-0.13, 2.47, -0.118), (0.0, 2.43, -0.12), (0.13, 2.47, -0.118), (0.26, 2.59, -0.112)])
    gt_chain([(-0.27, 2.585, -0.14), (-0.15, 2.38, -0.142), (0.0, 2.3, -0.144), (0.15, 2.38, -0.142), (0.27, 2.585, -0.14)])
    for (x, y, sz, mk, rr) in ((-0.15, 2.4, 0.085, "gt_brass", 6), (0.0, 2.31, 0.11, "gt_red", -3), (0.14, 2.4, 0.07, "gt_st", -8), (-0.06, 2.45, 0.05, "gt_brass", 3), (0.21, 2.5, 0.05, "gt_tag2", 5)):
        gt_lock((x, y, -0.158 - 0.2 * sz), sz, mk, roll=rr)
    # --- signs -------------------------------------------------------------------------------------------------------------------------------
    with sub((-3.0, 3.85, 0), roll=-3):
        rb("ClosedPlate", -0.95, 0.95, -0.36, 0.36, -0.082, -0.036, 0.012, "gt_wh")
        for (a, b, c, d) in ((-0.91, 0.91, 0.295, 0.325), (-0.91, 0.91, -0.325, -0.295), (-0.91, -0.88, -0.295, 0.295), (0.88, 0.91, -0.295, 0.295)):
            rb("ClosedBorder", a, b, c, d, -0.0885, -0.075, 0.0, "gt_red")
        text_mesh("ClosedText", "ROAD CLOSED", 0.18, lambda u, v, w: (-u, 0.1 + v, -0.082 - w), 0.0068, "gt_red", bold=0.03, res=4)
        text_mesh("ClosedText", "SO IS THE ONE BEHIND YOU", 0.094, lambda u, v, w: (-u, -0.16 + v, -0.082 - w), 0.0068, "gt_ink", bold=0.02, res=3)
        for (a, b) in ((-0.8, 0.0), (0.8, 0.0)):
            hexbolt("SignBolt", (a * 1.06, b - 0.17 + 0.17 * 1, -0.082), (0, 0, -1), 0.017, "rust")
    with sub((3.0, 3.75, 0), roll=5):         # no entry, hung a little off
        loft_rings("NoEntry", [[(r * math.cos(a), r * math.sin(a), z) for a in [2 * math.pi * i / 56 for i in range(56)]] for (r, z) in ((0.46, -0.05), (0.46, -0.08), (0.452, -0.084))], "gt_red", sharp=40)
        hoop("NoEntryRim", [(-0.07, 0.448), (-0.0905, 0.45), (-0.0905, 0.472), (-0.04, 0.474), (-0.04, 0.448)], (0, 0, 0), "z", "gt_wh", 56)
        rb("NoEntryBar", -0.33, 0.33, -0.075, 0.075, -0.0905, -0.075, 0.0, "gt_wh")
        fp_stroke("NoEntryTag", [(-0.3, -0.2), (-0.1, -0.32), (0.1, -0.32), (0.3, -0.2)], 0.02, -0.084, "gt_ink")
        for q in (-1, 1):
            fp_stroke("NoEntryTag", [(q * 0.15, 0.26), (q * 0.15, 0.17)], 0.035, -0.084, "gt_ink")
    # --- razor wire: one long flat coil with barbs, on arms ------------------------------------------------------------------------------------------
    R = 0.145
    n = 46 * 12
    sweep_tube("Wire", [(-5.6 + 11.2 * i / n, 5.83 + R * math.sin(2 * math.pi * i / 12), R * math.cos(2 * math.pi * i / 12)) for i in range(n + 1)], 0.0065, "gt_wire", 5)
    for i in range(0, n, 4):
        a = 2 * math.pi * i / 12
        c = Vector((-5.6 + 11.2 * i / n, 5.83 + R * math.sin(a), R * math.cos(a)))
        t = Vector((0.1, math.cos(a), -math.sin(a))).normalized()
        o_ = Vector((0, math.sin(a), math.cos(a)))
        x_ = Vector((1, 0, 0))
        bm = bmesh.new()
        V = [bm.verts.new(V3(tuple(c + q))) for q in (t * 0.034 + x_ * 0.02, t * -0.034 + x_ * 0.02, t * -0.034 - x_ * 0.02, t * 0.034 - x_ * 0.02, o_ * 0.006, o_ * -0.006)]
        for f in ((0, 4, 3), (3, 4, 2), (2, 4, 1), (1, 4, 0), (3, 5, 0), (2, 5, 3), (1, 5, 2), (0, 5, 1)):
            bm.faces.new([V[k] for k in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        obj_from("Razor", bm, ["gt_wire"], sharp=10)
    for x in (-5.5, -3.7, -1.85, 0.0, 1.85, 3.7, 5.5):
        rb("WireArm", x - 0.014, x + 0.014, 5.62, 5.99, -0.016, 0.016, 0.004, "gt_fr")
    # a boot hangs where somebody almost made it
    with sub((2.55, 5.63, -0.19), yaw=72, roll=168):
        o = loft_rings("Boot", [[(cx + w * math.cos(a), y, w2 * math.sin(a)) for a in [2 * math.pi * i / 18 for i in range(18)]] for (cx, w, w2, y) in ((0.0, 0.058, 0.052, 0.2), (0.0, 0.056, 0.05, 0.12), (0.012, 0.066, 0.048, 0.07), (0.045, 0.1, 0.046, 0.035), (0.05, 0.106, 0.046, 0.005))], "gt_wood2", sharp=60)
        loft_rings("BootSole", [[(0.05 + 0.12 * math.cos(a), y, 0.058 * math.sin(a)) for a in [2 * math.pi * i / 18 for i in range(18)]] for y in (-0.018, 0.022)], "gt_ink", sharp=40)
        tb("BootDark", (0.0, 0.19, 0), (0.0, 0.212, 0), 0.044, "gt_ink", 16)
    # --- tags ----------------------------------------------------------------------------------------------------------------------------------------------
    with sub((4.0, 1.35, 0), roll=4):
        text_mesh("Tag", "LET ME OUT", 0.27, lambda u, v, w: (-u, v, -0.038 - w), 0.014, "gt_tag", bold=0.05, res=4)
        text_mesh("Tag", "(no)", 0.2, lambda u, v, w: (-u - 0.6, v - 0.27, -0.038 - w), 0.014, "gt_tag2", bold=0.04, res=4)
    for k, (x, sd) in enumerate(((-5.3, 1), (-3.1, 2), (-1.2, 3), (1.5, 4), (3.4, 5), (5.2, 6))):
        weeds((x, 0.0, -0.14 - 0.01 * (k % 2)), 6, 0.2 + 0.03 * (k % 3), 8610 + sd, r=0.02)
