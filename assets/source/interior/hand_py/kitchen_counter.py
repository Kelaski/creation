# kitchen_counter: the laundromat flat's 1950s kitchen run. Mint painted doors, red worktop with a
# ribbed chrome edge, an enamel sink with its drainer, open shelves round the end. One door hangs by a
# hinge with its panel kicked in, a drawer is gone, the washing up is still waiting.
# 2.6 x 0.95 x 0.7 m, front to -z.
COLORS.update(roles({"ka_pt": "patina", "ka_lt": "patina_lt", "ka_in": "bronze", "ka_top": "red_dk", "ka_ch": "steel_lt", "ka_st": "steel", "ka_dk": "gunmetal", "ka_black": "black", "ka_en": "white",
                     "ka_cream": "wall_cream", "ka_wood": "wood", "ka_wood2": "wood_dk", "ka_board": "cardboard", "ka_brass": "brass", "ka_red": "red_dk", "ka_navy": "navy", "ka_paper": "paper", "ka_grout": "mortar",
                     "ka_pot": "wall_terracotta", "ka_soil": "soil", "ka_moss": "moss", "ka_toast": "caramel", "ka_burnt": "trim_brown", "ka_muck": "dirt", "ka_grn": "green_deep", "ka_or": "orange", "ka_rust": "rust", "ka_stalk": "wood_lt"}))


def kitchen_counter():
    at()
    ZF = -0.31                                                # the cabinet's front edge
    ZP = ZF - 0.0065                                          # the face frame's front
    T = 0.934                                                 # the worktop
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a flat front: u to the reader's right
    flat = lambda u, v, w: (u, w, v)                          # a flat top: (x, z) and the height

    def spots(o, mk, keys, S, seed=1, L=0.018, rough=0.45):
        """A few worn places, each a wandering blob (center, radius), and no more."""
        densify(o, 0.1)
        f = lambda p, n=None: max(r * (1 + rough * (N3(p, 0.6 / r, seed) + 0.6 * N3(p, 1.7 / r, seed + 3))) - (p - Vector(c)).length for (c, r) in S)
        fine(o, f, L, 0.07)
        paint_rules(o, [(mk, f, list(keys))])
        return o

    def band(o, mk, pick):
        """Paints the faces whose middle pick(x, y, z) takes, in the frame the piece was built in."""
        R_, o_ = _XF[0] or (_rot(), Vector((0.0, 0.0, 0.0)))
        o.data.materials.append(mat(mk))
        k, inv = len(o.data.materials) - 1, R_.transposed()
        for f in o.data.polygons:
            if pick(*(inv @ (b2g(f.center) - o_))):
                f.material_index = k
        return o

    def faces_to(o, d, pick=lambda p: True):
        """Turns an open skin so that the faces picked look along d."""
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        if sum(b2g(f.normal).dot(Vector(d)) * f.calc_area() for f in bm.faces if pick(b2g(f.calc_center_median()))) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
        return o

    # --- the cabinet: a box, its face frame with two openings, a liner behind each ---------------------------------
    XE = -0.84                                                # where the open shelves begin
    ring = lambda ins, z: [(x, y, z) for (x, y) in rrect(XE + ins, 1.28 - ins, 0.09 + ins, 0.884 - ins, 0.006, 2)]
    o = obj_from("Cabinet", skin([ring(0.0, ZF), ring(0.0, 0.0), ring(0.0, 0.33), ring(0.006, 0.336)], closed=True, cap1=True), ["ka_pt"], sharp=15)
    noback(o, (0, 1, 0))                                      # open under the worktop: the sink hangs into it
    spots(o, "ka_wood", ["ka_pt"], [((1.28, 0.1, -0.25), 0.05)], 4, L=0.03)
    hole, slot = rrect(-0.1, 0.33, 0.135, 0.665, 0.008, 2), rrect(0.425, 0.775, 0.325, 0.475, 0.006, 2)
    o = noback(plate("FaceFrame", rrect(-1.274, -XE - 0.006, 0.096, 0.878, 0.005, 2), [hole[::-1], slot[::-1]], F(ZF), -0.004, 0.0065, "ka_pt", sharp=15))
    spots(o, "ka_wood", ["ka_pt"], [((-0.355, 0.6, ZP), 0.03)], 9)
    for (poly, dz, mk) in ((hole, 0.2, "ka_in"), (slot, 0.1, "ka_wood2")):
        cv = sum(p[1] for p in poly) / len(poly)
        o = obj_from("Liner", skin([[(-u, v, z) for (u, v) in poly] for z in (ZF + 0.0042, dz)], closed=True, cap1=True), [mk], sharp=40)
        faces_to(o, (0, 1, 0), lambda p, cv=cv: p.y < cv - 0.06)
    bx("Toe", (0.046, 0.048, 0.0325), (1.216, 0.048, 0.2875), "ka_dk")

    # --- the open end: shelves with a round corner, scalloped paper along their edges -------------------------------
    R = 0.18
    edge = [(-1.278, 0.33)] + [(-1.278 + R - R * math.cos(a), -0.316 + R - R * math.sin(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]] + [(XE - 0.001, -0.316)]
    bx("ShelfBack", ((XE - 1.268) / 2, 0.497, 0.3285), ((XE + 1.276) / 2, 0.387, 0.0065), "ka_pt")
    for (y, t) in ((0.092, 0.022), (0.36, 0.018), (0.62, 0.018)):
        poly = [(XE + 0.004, 0.33)] + edge + [(XE + 0.004, -0.316)]
        weld(loft_rings("Shelf", [[(x, yy, z) for (x, z) in poly] for yy in (y, y + t)], "ka_pt", sharp=40))
    P_ = [Vector((x, 0.0, z)) for (x, z) in edge]
    Ls = [0.0]
    for a, b in zip(P_, P_[1:]):
        Ls.append(Ls[-1] + (b - a).length)

    def along(s, w):
        """A point s along the shelf's edge, w out from it."""
        i = next((k for k in range(1, len(P_)) if s <= Ls[k]), len(P_) - 1)
        a, b = P_[i - 1], P_[i]
        d = (b - a).normalized()
        return a + d * (s - Ls[i - 1]) + Vector((d.z, 0, -d.x)) * w
    for (y, s0, s1) in ((0.6318, 0.02, Ls[-1] - 0.012), (0.3718, 0.02, Ls[-1] - 0.16)):
        n = round((s1 - s0) / 0.068)
        w_ = (s1 - s0) / n
        for i in range(n):                                    # every other scallop has a red dot in it
            c = s0 + w_ * (i + 0.5)
            q = [(c + w_ / 2, 0.0), (c - w_ / 2, 0.0)] + [(c - w_ / 2 * math.cos(math.pi * k / 4), -0.016 - 0.02 * math.sin(math.pi * k / 4)) for k in range(5)]
            slab("ShelfPaper", q[::-1], lambda u, v, w, y=y: tuple(along(u, w) + Vector((0, y + v, 0))), -0.001, 0.0065, "ka_paper")
            h = Vector((0, y - 0.0165, 0))
            if i % 2 == 0:
                tb("PaperDot", tuple(along(c, 0.005) + h), tuple(along(c, 0.0125) + h), 0.0095, "ka_red", 6)

    def can(x, y, z, r, h, mk):
        o = revolve("Tin", [(0, 0), (0, r + 0.001), (0.014, r), (h - 0.014, r), (h, r + 0.001), (h - 0.006, r - 0.006), (h - 0.006, 0)], (x, y, z), "y", "ka_ch", 14)
        band(o, mk, lambda px, py, pz: y + 0.015 < py < y + h - 0.015)
    can(-1.0, 0.637, -0.12, 0.04, 0.115, "ka_navy")
    can(-1.1, 0.637, -0.06, 0.04, 0.115, "ka_or")
    can(-1.05, 0.7505, -0.09, 0.04, 0.1, "ka_grn")
    revolve("Jar", [(0, 0), (0, 0.046), (0.006, 0.05), (0.1, 0.05), (0.118, 0.04), (0.125, 0.04), (0.125, 0)], (-1.18, 0.637, 0.07), "y", "ka_moss", 16)
    revolve("JarLid", [(0.124, 0), (0.124, 0.044), (0.145, 0.044), (0.148, 0.04), (0.148, 0)], (-1.18, 0.637, 0.07), "y", "ka_brass", 18)
    for (x, w, h, mk, lean) in ((-0.866, 0.034, 0.19, "ka_navy", 0), (-0.904, 0.03, 0.17, "ka_red", 0), (-0.943, 0.036, 0.2, "ka_brass", 0), (-1.01, 0.028, 0.18, "ka_grn", -11)):       # cookbooks
        with sub((x, 0.3775, -0.08), roll=lean):
            bx("BookPages", (0, h / 2, -0.058), (w / 2 - 0.0065, h / 2 - 0.0065, 0.07), "ka_paper")
            c_ = [(-w / 2, 0.02), (-w / 2, -0.13), (-w / 4, -0.1365), (w / 4, -0.1365), (w / 2, -0.13), (w / 2, 0.02), (w / 2 - 0.004, 0.02), (w / 2 - 0.004, -0.127), (-w / 2 + 0.004, -0.127), (-w / 2 + 0.004, 0.02)]
            loft_rings("BookCover", [[(px, yy, pz) for (px, pz) in c_] for yy in (0.0, h)], mk, sharp=50)
            for q in (0.16, 0.8):
                bx("BookBand", (0, h * q, -0.139), (w / 4, 0.0035, 0.0045), "ka_paper")
    with sub((-1.14, 0.377, 0.06), yaw=14):                   # a box of oats
        bx("OatBox", (0, 0.1, 0), (0.06, 0.1, 0.03), "ka_or")
        slab("OatLabel", rrect(-0.046, 0.046, 0.05, 0.17, 0.02, 5), F(-0.03), -0.002, 0.0065, "ka_cream")
        fr = _XF[0]
        tp = lambda dv: (lambda u, v, w: tuple(fr[0] @ Vector((-u, dv + v, -0.0362 - w)) + fr[1]))
        with world():
            text_mesh("OatText", "OATS", 0.034, tp(0.125), 0.0062, "ka_red", 0.02, res=2)
            text_mesh("OatText", "PROBABLY", 0.014, tp(0.083), 0.0062, "ka_navy", 0.0, res=1)
    o = revolve("MixBowl", [(0, 0), (0, 0.064), (0.03, 0.1), (0.06, 0.126), (0.085, 0.137), (0.108, 0.145), (0.109, 0.138), (0.04, 0.0)], (-1.03, 0.1135, -0.03), "y", "ka_cream", 26)
    band(o, "ka_red", lambda x, y, z: 0.174 < y < 0.198 and math.hypot(x + 1.03, z + 0.03) > 0.126)
    revolve("MixBowl", [(0.01, 0), (0.03, 0.08), (0.07, 0.104), (0.092, 0.109), (0.092, 0.103), (0.04, 0)], (-1.03, 0.148, -0.03), "y", "ka_navy", 18)

    # --- doors and drawers -----------------------------------------------------------------------------------------
    def front(x0, x1, y0, y1, S=(), seed=1, z=ZP, panel=True):
        o_ = lambda i: rrect(x0 + i, x1 - i, y0 + i, y1 - i, max(0.004, 0.013 - i * 0.2), 1)
        steps = ((-0.002, 0.0), (0.013, 0.0), (0.018, 0.005), (0.018, 0.045), (0.0112, 0.05), (0.0112, 0.062), (0.0182, 0.067)) if panel else ((-0.002, 0.0), (0.013, 0.0), (0.0178, 0.005), (0.0178, 0.02), (0.0235, 0.0235))
        o = loft_rings("Front", [[(x, y, z - w) for (x, y) in o_(i)] for (w, i) in steps], "ka_pt", sharp=12)
        noback(o)
        if S:                                                 # knocked down to the wood, by feet and buckets
            spots(o, "ka_wood", ["ka_pt"], [((x, y, z - 0.018), r) for (x, y, r, k) in S], seed, L=0.03)
        return o

    def knob(x, y, z=ZP - 0.0178):
        revolve("KnobPlate", [(0.002, 0), (0.002, 0.03), (-0.003, 0.0305), (-0.005, 0.026), (-0.0035, 0.022), (-0.007, 0)], (x, y, z), "z", "ka_ch", 18)
        revolve("Knob", [(-0.006, 0), (-0.006, 0.009), (-0.013, 0.0085), (-0.0195, 0.0175), (-0.026, 0.0155), (-0.028, 0)], (x, y, z), "z", "ka_ch", 14)

    def pull(x, y, z=ZP - 0.0235):
        with sub((x, y, z)):
            for s in (-1, 1):
                tb("PullFoot", (s * 0.042, 0, 0.002), (s * 0.042, 0, -0.005), 0.0125, "ka_ch", 9, r1=0.0095)
            sweep_tube("Pull", smooth_path([(-0.042, 0, 0), (-0.04, 0, -0.016), (-0.022, 0, -0.0235), (0, 0, -0.025), (0.022, 0, -0.0235), (0.04, 0, -0.016), (0.042, 0, 0)], 1), 0.0055, "ka_ch", 8)

    def hinge(x, y, s):
        bx("HingeLeaf", (x + s * 0.013, y, ZP - 0.0025), (0.013, 0.024, 0.0045), "ka_ch")
        tb("HingePin", (x, y - 0.026, ZP - 0.0105), (x, y + 0.026, ZP - 0.0105), 0.0065, "ka_ch", 8)
        for q in (-1, 1):
            tb("HingeScrew", (x + s * 0.016, y + q * 0.014, ZP - 0.006), (x + s * 0.016, y + q * 0.014, ZP - 0.0095), 0.004, "ka_dk", 5)
    front(0.715, 1.235, 0.125, 0.675, ((1.2, 0.135, 0.04, 1), (0.73, 0.14, 0.025, 1)), 3)
    front(0.715, 1.235, 0.705, 0.86, (), 7, panel=False)
    front(0.135, 0.655, 0.125, 0.675, ((0.61, 0.13, 0.035, 1),), 11)
    front(-0.365, 0.655, 0.705, 0.86, ((0.35, 0.715, 0.03, 1),), 14, panel=False)
    knob(0.775, 0.585)
    knob(0.2, 0.585)
    for (x, y) in ((1.2415, 0.22), (1.2415, 0.58), (0.6615, 0.22), (0.6615, 0.58)):
        hinge(x, y, 1)
    hinge(-0.369, 0.21, -1)
    pull(0.975, 0.783)
    for k, (a, b, tl) in enumerate(((0.125, 0.3, 0.0), (0.506, 0.669, 2.2), (0.705, 0.86, 0.0))):
        with sub((-0.6, (a + b) / 2, 0), roll=tl):
            front(-0.2, 0.2, (a - b) / 2, (b - a) / 2, (), 20 + k, panel=False)
            pull(0, 0)
    # the gap where the third drawer was: its runners and a spoon nobody collected
    for s in (-1, 1):
        rb("Runner", -0.6 + s * 0.166 - 0.008, -0.6 + s * 0.166 + 0.008, 0.323, 0.35, ZF + 0.02, 0.08, 0.0, "ka_wood")
    with sub((-0.6, 0.3245, -0.2), yaw=28):
        tb("SpoonStem", (0, 0.0045, -0.07), (0, 0.0055, 0.05), 0.0046, "ka_ch", 8)
        revolve("SpoonBowl", [(0, 0), (0.001, 0.012), (0.007, 0.017), (0.0085, 0.015), (0.004, 0)], (0, 0.0, -0.085), "y", "ka_ch", 12, deform=lambda p, i, k: (p[0], p[1], -0.085 + (p[2] + 0.085) * 1.5))

    # the hanging door: its upper hinge tore out, its panel is kicked in
    with sub((-0.372, 0.125, -0.0245), roll=-11.5):
        w_, h_ = 0.5, 0.55
        rag = [(0.13, 0.075), (0.2, 0.1), (0.25, 0.07), (0.33, 0.105), (0.41, 0.085), (0.425, 0.2), (0.39, 0.25), (0.428, 0.31), (0.42, 0.44), (0.36, 0.47), (0.3, 0.425), (0.24, 0.475), (0.15, 0.46), (0.085, 0.47), (0.075, 0.36), (0.11, 0.3), (0.08, 0.24), (0.09, 0.14)]
        pl = lambda u, v, w: (-u, v, ZP - w)
        outl = [(u - w_, v) for (u, v) in rrect(0, w_, 0, h_, 0.013, 3)]
        plate("HangingDoor", outl, [[(u - w_, v) for (u, v) in rag][::-1]], pl, 0.0, 0.0125, "ka_pt", sharp=40)
        frame_ring("DoorStile", outl, pl, 0.006, 0.019, 0.052, "ka_pt", grip=0.0)
        for (a, b, c) in (((0.2, 0.1), (0.25, 0.07), (0.215, 0.17)), ((0.39, 0.25), (0.428, 0.31), (0.33, 0.29)), ((0.3, 0.425), (0.24, 0.475), (0.262, 0.36))):     # splinters of ply
            q = [(a[0] - w_, a[1]), (b[0] - w_, b[1]), (c[0] - w_, c[1])]
            ar = sum(q[i][0] * q[(i + 1) % 3][1] - q[(i + 1) % 3][0] * q[i][1] for i in range(3))
            slab("Splinter", q if ar > 0 else q[::-1], pl, 0.003, 0.0095, "ka_board")
        for y in (0.455, 0.485):                              # where the hinge was screwed
            tb("ScrewHole", (0.024, y, ZP - 0.012), (0.024, y, ZP - 0.0255), 0.0045, "ka_black", 10)
    # what it hides: the trap dripping into a bucket, a tin of scouring powder
    sweep_tube("Waste", smooth_path([(-0.06, 0.68, -0.08), (-0.06, 0.54, -0.08), (-0.065, 0.48, -0.08), (-0.1, 0.455, -0.07), (-0.135, 0.48, -0.06), (-0.14, 0.53, -0.04), (-0.145, 0.545, 0.02), (-0.145, 0.545, 0.205)], 1), 0.02, "ka_st", 10)
    for (y0, y1) in ((0.585, 0.615), (0.52, 0.545)):
        tb("TrapNut", (-0.06, y0, -0.08), (-0.06, y1, -0.08), 0.028, "ka_brass", 8)
    revolve("Bucket", [(0, 0), (0, 0.075), (0.168, 0.1), (0.173, 0.105), (0.178, 0.1), (0.13, 0.088), (0.13, 0)], (-0.1, 0.1345, -0.09), "y", "ka_st", 20)
    can(-0.265, 0.1345, -0.1, 0.045, 0.2, "ka_or")

    # --- the worktop: a red laminate slab, a ribbed chrome band, scorched where a pan stood --------------------------
    TR = 0.19
    tarc = [(-1.29 + TR - TR * math.cos(a), -0.3385 + TR - TR * math.sin(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]]
    tarc2 = [(1.278 + 0.012 * math.sin(a), -0.3265 - 0.012 * math.cos(a)) for a in [math.pi / 2 * i / 3 for i in range(4)]]
    plan = [(-1.29, 0.338)] + tarc + tarc2 + [(1.29, 0.338)]
    o = plate("Worktop", plan, [rrect(-0.33, 0.59, -0.245, 0.225, 0.03, 3)[::-1]], flat, 0.884, T, "ka_top", sharp=40)
    densify(o, 0.25)
    burn = lambda p, n=None: 0.0065 * (1 + 0.9 * N3(p, 14, 2)) - abs(math.hypot(p.x + 0.62, p.z + 0.17) - 0.085) - 10 * abs(p.y - T)
    fine(o, burn, 0.024, 0.04)
    paint_rules(o, [("ka_black", burn, ["ka_top"])])
    sec = [(-0.0015, 0.8775), (0.009, 0.8775), (0.0115, 0.881), (0.0115, 0.895), (0.007, 0.8985), (0.0115, 0.902), (0.0115, 0.916), (0.007, 0.9195), (0.0115, 0.923), (0.0115, 0.937), (0.009, 0.9405), (-0.0015, 0.9405)]
    wrap_bar("ChromeEdge", plan, sec, "ka_ch", sharp=50)

    # --- the sink: one enamel casting, bowl and drainer ------------------------------------------------------------
    so = lambda i: rrect(-0.36 + i, 0.62 - i, -0.278 + i, 0.258 - i, 0.04, 4)
    sb = lambda i: rrect(0.085 + i, 0.575 - i, -0.228 + i, 0.14 - i, max(0.03, 0.055 - i * 0.2), 4)
    rr = [(so(0.004), T - 0.003), (so(0.0), T + 0.003), (so(0.001), T + 0.01), (so(0.007), T + 0.0145), (so(0.018), T + 0.0145), (so(0.026), T + 0.0075), (sb(-0.02), T + 0.0075), (sb(-0.004), T + 0.006), (sb(0.003), T - 0.004), (sb(0.008), T - 0.02), (sb(0.02), T - 0.13), (sb(0.035), T - 0.16), (sb(0.07), T - 0.17)]
    o = obj_from("Sink", skin([[(x, y, z) for (x, z) in q] for (q, y) in rr], closed=True, cap1=True), ["ka_en"], sharp=48)
    faces_to(o, (0, 1, 0), lambda p: p.y > T + 0.006)
    spots(o, "ka_black", ["ka_en"], [((0.335, T + 0.005, -0.235), 0.02), ((-0.35, T + 0.012, -0.262), 0.018)], 6, L=0.026)
    D = T + 0.0075
    for k in range(8):                                        # the drainer's ribs
        z = -0.205 + k * 0.047
        tb("DrainRib", (-0.315, D - 0.001, z), (0.03, D - 0.001, z), 0.0065, "ka_en", 6)
    # a green pond with the washing up in it
    loft_rings("Pond", [[(x, y, z) for (x, z) in sb(i)] for (i, y) in ((0.013, T - 0.085), (0.0135, T - 0.07))], "ka_moss", sharp=50)
    for (x, z, r) in ((0.16, -0.12, 0.02), (0.185, -0.1, 0.014), (0.5, 0.06, 0.018)):
        revolve("Suds", [(-0.004, r), (r * 0.5, r * 0.85), (r * 0.8, r * 0.45), (r * 0.9, 0)], (x, T - 0.07, z), "y", "ka_en", 8)

    def dish(c, r, b="ka_navy", yaw=0.0, pitch=0.0, roll=0.0):
        with sub(c, yaw=yaw, pitch=pitch, roll=roll):
            o = revolve("Plate", [(0.0, 0.0), (0.0, r * 0.55), (0.0175, r), (0.0205, r * 0.97), (0.0165, r * 0.84), (0.0115, r * 0.66), (0.0075, 0.0)], (0, 0, 0), "y", "ka_en", 20)
            band(o, b, lambda x, y, z: y > 0.0125 and r * 0.68 < math.hypot(x, z) < r * 0.82)
    dish((0.425, T - 0.092, -0.06), 0.115, roll=-24, pitch=8)
    dish((0.385, T - 0.05, -0.045), 0.11, "ka_red", roll=-18, pitch=10)
    with sub((0.24, T - 0.075, 0.04), yaw=-60, pitch=-22):     # a pan left to soak, its handle over the rim
        revolve("Pan", [(0, 0), (0, 0.07), (0.005, 0.076), (0.05, 0.08), (0.054, 0.083), (0.056, 0.079), (0.05, 0.075), (0.012, 0.07), (0.012, 0)], (0, 0, 0), "y", "ka_st", 20)
        sweep_tube("PanHandle", smooth_path([(0, 0.044, -0.076), (0, 0.052, -0.1), (0, 0.058, -0.2)], 2), 0.0085, "ka_black", 8)
    # the tap: a bridge on two legs, cross handles, a swan neck
    zt = 0.195
    for s, turn in ((-1, 20), (1, -8)):
        x = 0.33 + s * 0.085
        revolve("TapLeg", [(-0.002, 0), (-0.002, 0.024), (0.006, 0.024), (0.012, 0.015), (0.05, 0.013), (0.055, 0.018), (0.07, 0.018), (0.088, 0.009), (0.088, 0)], (x, D, zt), "y", "ka_ch", 10)
        with sub((x, D + 0.092, zt), yaw=turn):
            for q in (0, 90):
                with sub((0, 0, 0), yaw=q):
                    tb("TapCross", (-0.027, 0, 0), (0.027, 0, 0), 0.0062, "ka_ch", 8)
                    for e in (-1, 1):
                        ball3("TapEnd", (e * 0.029, 0, 0), 0.0092, "ka_ch", 7, rings=3)
            revolve("TapButton", [(-0.008, 0), (-0.008, 0.013), (0.007, 0.013), (0.01, 0.009), (0.01, 0)], (0, 0, 0), "y", "ka_red" if s > 0 else "ka_navy", 12)
    tb("TapBridge", (0.245, D + 0.032, zt), (0.415, D + 0.032, zt), 0.0105, "ka_ch", 12)
    revolve("TapHub", [(0.014, 0), (0.014, 0.018), (0.02, 0.021), (0.048, 0.021), (0.058, 0.0145), (0.058, 0)], (0.33, D, zt), "y", "ka_ch", 16)
    pipe("Spout", smooth_path([(0.33, D + 0.055, zt), (0.33, D + 0.17, zt), (0.33, D + 0.225, zt - 0.035), (0.33, D + 0.24, zt - 0.09), (0.33, D + 0.22, zt - 0.145), (0.33, D + 0.175, zt - 0.165)], 3), 0.0115, "ka_ch", t=0.003, depth=0.03, sides=10, inner="ka_black")
    blot("RustRun", (0.33, D - 0.004, 0.158), 0.016, 0.034, 3, "ka_rust", h=0.0105, sides=11)

    # --- the dish rack on the drainer: red-dipped wire, three plates, a cup -----------------------------------------
    with sub((-0.145, D + 0.0065, -0.035), yaw=4):
        base, topr = rrect(-0.145, 0.145, -0.16, 0.16, 0.03, 4), rrect(-0.16, 0.16, -0.175, 0.175, 0.035, 4)
        sweep_tube("RackWire", [(x, 0.004, z) for (x, z) in base], 0.0038, "ka_red", 6, closed=True)
        sweep_tube("RackWire", [(x, 0.085, z) for (x, z) in topr], 0.0046, "ka_red", 6, closed=True)
        for k in range(6):
            x = -0.11 + k * 0.044
            sweep_tube("RackWire", [(x * 1.1, 0.085, -0.175), (x, 0.004, -0.16), (x, 0.004, 0.16), (x * 1.1, 0.085, 0.175)], 0.0029, "ka_red", 4)
        for z in (-0.09, 0.0, 0.09):
            sweep_tube("RackWire", [(-0.16, 0.085, z * 1.08), (-0.145, 0.004, z), (0.145, 0.004, z), (0.16, 0.085, z * 1.08)], 0.0029, "ka_red", 4)
        for (x, r, lean, b) in ((0.085, 0.105, 76, "ka_navy"), (0.035, 0.105, 74, "ka_red"), (-0.015, 0.095, 78, "ka_navy")):
            dish((x, 0.006 + r, 0.015), r, b, roll=lean)
        with sub((-0.092, 0.008, -0.07), yaw=30):               # a cup upside down
            revolve("Cup", [(0, 0.036), (0.002, 0.039), (0.05, 0.036), (0.07, 0.026), (0.074, 0.02), (0.08, 0.02), (0.08, 0.016), (0.074, 0.0)], (0, 0, 0), "y", "ka_brass", 13)
            sweep_tube("CupEar", smooth_path([(0.034, 0.016, 0), (0.054, 0.016, 0), (0.06, 0.034, 0), (0.048, 0.052, 0), (0.032, 0.054, 0)], 2), 0.0045, "ka_brass", 6)

    # --- the tiled upstand: cream and black, one tile gone --------------------------------------------------------
    bx("TileBed", (0, (T + 1.054) / 2, 0.3265), (1.27, (1.058 - T) / 2, 0.004), "ka_grout")
    for k in range(26):
        x = -1.2375 + k * 0.099
        if k == 7:
            continue
        tl = lambda u, v, w, x=x: (x - u, 0.9915 + v * 1.125, 0.3225 - w)
        loft_rings("Tile", [[tl(u, v, w) for (u, v) in ((i - 0.0475, i - 0.0475), (0.0475 - i, i - 0.0475), (0.0475 - i, 0.0475 - i), (i - 0.0475, 0.0475 - i))] for (w, i) in ((-0.002, 0.0), (0.0065, 0.0), (0.0095, 0.005))], "ka_cream" if k % 2 else "ka_black", sharp=35)
    wrap_bar("TileCap", [(-1.2895, 0.33), (1.2895, 0.33)], [(-0.0095, 1.0455), (0.0135, 1.0455), (0.0165, 1.05), (0.0165, 1.058), (0.011, 1.0635), (-0.0095, 1.0635)], "ka_red", sharp=45)
    with sub((-0.45, T + 0.004, 0.235), yaw=33, roll=2):       # and here it is
        q = [(-0.047, -0.047), (0.047, -0.047), (0.047, 0.01), (0.01, 0.047), (-0.047, 0.047)]
        loft_rings("LooseTile", [[(u, w, v) for (u, v) in q] for w in (-0.003, 0.008)], "ka_cream", sharp=35)

    # --- canisters: flour, sugar and the other one -----------------------------------------------------------------
    def canister(x, z, r, h, words, off=False):
        o = revolve("Canister", [(0, 0), (0, r), (h * 0.16, r), (h * 0.18, r + 0.003), (h * 0.2, r), (h, r), (h * 0.8, 0)], (x, T - 0.001, z), "y", "ka_cream", 26)
        band(o, "ka_red", lambda px, py, pz: py < T + h * 0.15)
        for (t, size, v) in words:
            text_mesh("CanisterText", t, size, lambda u, v_, w, v=v: (x - (r + w) * math.sin(u / r), T + h * v + v_, z - (r + w) * math.cos(u / r)), 0.0062, "ka_navy", 0.02, res=2)
        with sub((x - 0.004, T + h + 0.019, z - 0.006) if off else (x, T + h, z), pitch=-13 if off else 0):
            revolve("Lid", [(-0.012, 0.0), (-0.012, r + 0.0062), (0.002, r + 0.0062), (0.0065, r + 0.002), (0.013, r * 0.7), (0.016, 0.0)], (0, 0, 0), "y", "ka_red", 26)
            revolve("LidKnob", [(0.012, 0.0), (0.012, 0.008), (0.021, 0.0075), (0.03, 0.0135), (0.039, 0.006), (0.04, 0.0)], (0, 0, 0), "y", "ka_brass", 12)
    canister(-0.665, 0.18, 0.083, 0.215, (("FLOUR", 0.034, 0.53),))
    canister(-0.845, 0.2, 0.073, 0.18, (("SUGAR", 0.031, 0.53),))
    canister(-1.005, 0.215, 0.064, 0.15, (("NOT", 0.022, 0.62), ("SUGAR", 0.022, 0.4)), off=True)

    # --- a board with bread gone green, the knife still in the loaf -------------------------------------------------
    with sub((-0.93, T, -0.12), yaw=-12):
        loft_rings("CutBoard", [[(x, y, z) for (x, z) in rrect(-0.17 + i, 0.17 - i, -0.1 + i, 0.1 - i, 0.02, 4)] for (y, i) in ((-0.001, 0.003), (0.003, 0.0), (0.015, 0.0), (0.019, 0.004))], "ka_board", sharp=45)
        B = 0.019
        prof = [(-0.034, 0.0), (0.034, 0.0), (0.04, 0.012), (0.04, 0.045), (0.05, 0.056), (0.049, 0.072), (0.034, 0.086), (0.0, 0.092), (-0.034, 0.086), (-0.049, 0.072), (-0.05, 0.056), (-0.04, 0.045), (-0.04, 0.012)]
        loft_rings("Loaf", [[(x, B - 0.001 + y * k, z * k) for (z, y) in prof] for (x, k) in ((-0.145, 0.8), (-0.14, 0.93), (-0.125, 1.0), (-0.06, 1.02), (0.02, 1.0))], "ka_toast", sharp=60)
        loft_rings("Crumb", [[(x, B + 0.0065 + y * 0.855, z * 0.85) for (z, y) in prof] for x in (0.012, 0.0265)], "ka_stalk", sharp=40)
        for (y, z, r) in ((0.06, 0.012, 0.02), (0.035, -0.015, 0.014)):
            revolve("Mold", [(-0.002, r), (0.005, r * 0.8), (0.0085, 0)], (0.0265, B + y, z), "x", "ka_moss", 14, deform=lambda p, i, k: (p[0], p[1] + 0.005 * N3(p, 60, 1), p[2] + 0.005 * N3(p, 55, 2)), sharp=70)
        with sub((0.1, B + 0.0052, 0.0), yaw=8, roll=-90):     # a slice that fell over
            loft_rings("Slice", [[(q, y * 0.95 - 0.045, z * 0.95) for (z, y) in prof] for q in (-0.006, 0.006)], "ka_toast", sharp=40)
            loft_rings("SliceCrumb", [[(q, y * 0.82 - 0.039, z * 0.8) for (z, y) in prof] for q in (-0.0128, 0.0)], "ka_stalk", sharp=40)
        with sub((-0.055, B + 0.093, 0.0), roll=-14):
            slab("Blade", [(-0.02, -0.055), (0.012, -0.055), (0.018, 0.04), (-0.018, 0.04)], lambda u, v, w: (w, v, u), -0.0032, 0.0032, "ka_ch")
            loft_rings("KnifeGrip", [[(x, y, z) for (x, z) in rrect(-0.0085 * k, 0.0085 * k, -0.0145 * k, 0.0145 * k, 0.006 * k, 3)] for (y, k) in ((0.036, 1.0), (0.06, 0.9), (0.1, 1.05), (0.125, 1.1), (0.131, 0.8))], "ka_wood2", sharp=50)

    # --- a plant that gave up -------------------------------------------------------------------------------------
    c = (-1.175, T, 0.13)
    revolve("Pot", [(0, 0), (0, 0.048), (0.075, 0.062), (0.076, 0.068), (0.1, 0.071), (0.1, 0.061), (0.088, 0)], (c[0], T - 0.001, c[2]), "y", "ka_pot", 20)
    revolve("PotSoil", [(0.08, 0.0), (0.08, 0.057), (0.095, 0.0555), (0.099, 0.03), (0.0975, 0)], (c[0], T - 0.001, c[2]), "y", "ka_soil", 14)
    for k, (a, rch, h) in enumerate(((20, 0.07, 0.17), (110, 0.055, 0.2), (205, 0.065, 0.14), (300, 0.085, 0.185))):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        Q = smooth_path([(c[0], T + 0.09, c[2]), (c[0] + dx * rch * 0.25, T + 0.09 + h * 0.6, c[2] + dz * rch * 0.25), (c[0] + dx * rch * 0.7, T + 0.085 + h, c[2] + dz * rch * 0.7), (c[0] + dx * rch * 1.15, T + 0.05 + h * 0.85, c[2] + dz * rch * 1.15)], 3)
        sweep_tube("Stalk", Q, 0.0036, "ka_muck", 4, r1=0.0018)
        leaf3("DeadLeaf", Q[-1], a, -62, 0.075, 0.032, ("ka_toast", "ka_muck")[k % 2], droop=0.25, fold=0.5, n=3)
        leaf3("DeadLeaf", Q[5], a + 130, -35, 0.055, 0.026, ("ka_muck", "ka_toast")[k % 2], droop=0.6, fold=0.5, n=3)

    # --- the toaster: a chrome loaf with black ends, two slices it never let go --------------------------------------
    with sub((1.0, T, 0.03), yaw=-9):
        sp = lambda i: rrect(-0.082 + i, 0.082 - i, 0.014 + i, 0.188 - i, 0.06 - i * 0.5, 5, 0.02)
        loft_rings("Toaster", [[(x, y, z) for (z, y) in sp(i)] for (x, i) in ((-0.126, 0.0), (0.126, 0.0))], "ka_ch", sharp=50)
        for q in range(3):                                    # streamlining pressed along its flanks
            tb("ToasterRib", (-0.1 + q * 0.014, 0.062 + q * 0.018, -0.081), (0.1 - q * 0.014, 0.062 + q * 0.018, -0.081), 0.0062, "ka_ch", 8)
        for s in (-1, 1):
            loft_rings("ToasterEnd", [[(s * x, y, z) for (z, y) in sp(i)] for (x, i) in ((0.12, 0.008), (0.12, -0.0065), (0.147, -0.0065), (0.157, 0.006))], "ka_black", sharp=45)
            for z in (-0.055, 0.055):
                tb("ToasterFoot", (s * 0.11, -0.001, z), (s * 0.11, 0.02, z), 0.012, "ka_black", 10)
        tb("Lever", (-0.172, 0.108, -0.02), (-0.172, 0.108, 0.02), 0.0095, "ka_black", 8)
        bx("LeverArm", (-0.16, 0.108, 0), (0.01, 0.004, 0.006), "ka_ch")
        slab("LeverSlot", rrect(-0.005, 0.005, 0.05, 0.15, 0.004, 3), lambda u, v, w: (-0.156 - w, v, u), -0.003, 0.0085, "ka_ch")
        for z in (-0.03, 0.03):
            frame_ring("SlotRim", rrect(-0.099, 0.099, z - 0.0205, z + 0.0205, 0.008, 2), lambda u, v, w: (u, 0.186 + w, v), -0.004, 0.0145, 0.0055, "ka_ch", grip=0.0)
            slab("Slot", rrect(-0.0925, 0.0925, z - 0.014, z + 0.014, 0.004, 1), lambda u, v, w: (u, 0.186 + w, v), 0.003, 0.0082, "ka_black")
        for (z, up, tl, mk) in ((-0.03, 0.044, 5, "ka_burnt"), (0.03, 0.028, -2, "ka_black")):
            with sub((0.008, 0.19 + up, z), roll=tl):
                T_ = [(-0.052, -0.04), (0.052, -0.04), (0.052, 0.005), (0.06, 0.014), (0.06, 0.027), (0.046, 0.038), (0.0, 0.042), (-0.046, 0.038), (-0.06, 0.027), (-0.06, 0.014), (-0.052, 0.005)]
                loft_rings("Toast", [[(x * k, y * k, w) for (x, y) in T_] for (w, k) in ((-0.0075, 0.95), (-0.005, 1.0), (0.005, 1.0), (0.0075, 0.95))], mk, sharp=50)
    sweep_tube("Cord", smooth_path([(0.848, T + 0.035, 0.0), (0.815, T + 0.012, 0.01), (0.79, T + 0.005, 0.08), (0.82, T + 0.005, 0.18), (0.93, T + 0.005, 0.225), (1.05, T + 0.005, 0.21), (1.14, T + 0.006, 0.23), (1.16, T + 0.03, 0.262), (1.16, T + 0.064, 0.28)], 2), 0.0048, "ka_black", 6)
    bx("Socket", (1.16, T + 0.065, 0.3085), (0.035, 0.035, 0.008), "ka_ch")
    tb("Plug", (1.16, T + 0.065, 0.302), (1.16, T + 0.065, 0.274), 0.0155, "ka_black", 16)
    # a jam jar with the knife left in it
    o = revolve("Jam", [(0, 0), (0, 0.036), (0.016, 0.036), (0.048, 0.036), (0.06, 0.035), (0.068, 0.031), (0.08, 0.031), (0.08, 0)], (0.78, T - 0.001, -0.16), "y", "ka_red", 18)
    band(o, "ka_paper", lambda x, y, z: T + 0.016 < y < T + 0.046)
    band(o, "ka_ch", lambda x, y, z: y > T + 0.067)
    with sub((0.78, T + 0.078, -0.16), roll=12, yaw=40):
        tb("JamKnife", (0.0, -0.005, 0), (0.0, 0.095, 0), 0.0042, "ka_ch", 8)
        loft_rings("JamGrip", [[(x, y, z) for (x, z) in rrect(-0.006, 0.006, -0.01, 0.01, 0.004, 2)] for y in (0.085, 0.165)], "ka_cream", sharp=45)

    # --- the towel shut in the top drawer --------------------------------------------------------------------------
    o = cloth("TeaTowel", lambda v: -0.74 - 0.012 * v, lambda v: -0.575 + 0.01 * v, lambda x: 0.712, 0.33, -0.3555, "ka_en", 4, nx=8, ny=11, amp=0.0062, t=0.004)
    band(o, "ka_navy", lambda x, y, z: 0.442 < y < 0.472 or y < 0.412)
    for o in [o for o in S["coll"].objects if o.type == "MESH"]:      # the undersides nobody can see
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        gone = [f for f in bm.faces if b2g(f.normal).y < -0.95 and any(-0.0035 < b2g(f.calc_center_median()).y - y < 0.0012 for y in (T, 0.638, 0.378, 0.114, 0.1345, 0.0))]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    colbox(0, -1.3, 1.3, 0.0, 0.94, -0.35, 0.35)
