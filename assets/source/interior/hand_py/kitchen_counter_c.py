# kitchen_counter_c: the firehouse crew's kitchen, built from what the shop had: two lockers in engine red
# with valve wheels for handles, a fire truck's roller shutter (jammed) between them, a butcher block on
# top. The chief's chili has got out of its pot and is on its way down the door. The rookie's mug is gone.
# 2.6 x 0.95 x 0.7 m, front to -z.
COLORS.update(roles({"kc_paint": "red_dk", "kc_wht": "white", "kc_lt": "steel_lt", "kc_st": "steel", "kc_dk": "steel_dk", "kc_gun": "gunmetal", "kc_black": "black", "kc_brass": "brass", "kc_w1": "wood", "kc_w2": "cardboard",
                     "kc_w3": "caramel", "kc_board": "wood_dk", "kc_chili": "brick_dk", "kc_w4": "wood_lt", "kc_bean": "maroon", "kc_navy": "navy", "kc_paper": "paper", "kc_or": "orange", "kc_red": "red",
                     "kc_grn": "green_deep", "kc_leaf": "leaf", "kc_yel": "amber", "kc_in": "maroon", "kc_denim": "denim"}))


def kitchen_counter_c():
    at()
    ZF = -0.31                                                # the cabinet's front edge
    ZP = ZF - 0.0065                                          # the face plate's front
    T = 0.935                                                 # the butcher block
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a flat front: u to the reader's right

    def spots(o, mk, keys, S, seed=1, L=0.03, rough=0.45):
        """A few worn places, each a wandering blob (center, radius), and no more."""
        densify(o, 0.12)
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

    # --- the cabinet: a steel box, its face plate round the shutter's bay, the bay's liner --------------------------
    ring = lambda i, z: [(x, y, z) for (x, y) in rrect(-1.282 + i, 1.282 - i, 0.1 + i, 0.868 - i, 0.01, 2)]
    o = noback(obj_from("Cabinet", skin([ring(0.0, ZF), ring(0.0, 0.0), ring(0.0, 0.336)], closed=True, cap1=True), ["kc_paint"], sharp=15), (0, 1, 0))
    noback(o)                                                 # its back is a sheet of its own, so the wear does not cut it up
    slab("CabinetBack", [(-1.2815, 0.1005), (1.2815, 0.1005), (1.2815, 0.868), (-1.2815, 0.868)], F(0.336), 0.0, 0.004, "kc_paint")
    densify(o, 0.4)
    spots(o, "kc_st", ["kc_paint"], [((1.282, 0.12, -0.24), 0.05), ((-1.282, 0.45, -0.3), 0.04)], 4)
    bay = rrect(-0.43, 0.43, 0.15, 0.81, 0.012, 2)
    o = noback(plate("FacePlate", rrect(-1.274, 1.274, 0.108, 0.862, 0.008, 2), [bay[::-1]], F(ZF), -0.004, 0.0065, "kc_paint", sharp=15))
    o = obj_from("Liner", skin([[(u, v, z) for (u, v) in bay] for z in (ZF + 0.0042, 0.18)], closed=True, cap1=True), ["kc_in"], sharp=15)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    if sum(b2g(f.normal).y * f.calc_area() for f in bm.faces if b2g(f.calc_center_median()).y < 0.3) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    bx("Toe", (0, 0.053, 0.0325), (1.262, 0.053, 0.2925), "kc_gun")

    # --- the roller shutter, jammed half way and crooked, in its two channels ---------------------------------------
    for s in (-1, 1):
        loft_rings("Channel", [[(s * x, y, z) for (x, z) in ((0.455, ZP + 0.002), (0.455, ZP - 0.024), (0.415, ZP - 0.024), (0.415, ZP - 0.016), (0.4455, ZP - 0.016), (0.4455, ZP + 0.002))] for y in (0.135, 0.84)], "kc_lt", sharp=30)
    loft_rings("ShutterBox", [[(x, y, z) for (z, y) in ((ZP + 0.002, 0.775), (ZP + 0.002, 0.852), (ZP - 0.026, 0.852), (ZP - 0.038, 0.84), (ZP - 0.038, 0.787), (ZP - 0.03, 0.775))] for x in (-0.462, 0.462)], "kc_lt", sharp=30)
    with sub((0.0, 0.62, 0.0), roll=2.6):
        prof = []
        n = 5
        for k in range(n):                                    # each slat a shallow bulge with a lip under it
            y = -0.085 + k * 0.053
            prof += [(y, -0.0055), (y + 0.006, -0.0125), (y + 0.026, -0.0155), (y + 0.046, -0.0125), (y + 0.05, -0.0055)]
        out = [(p[0], ZP + 0.001 + p[1]) for p in prof] + [(prof[-1][0], ZP + 0.003), (prof[0][0], ZP + 0.003)]
        o = loft_rings("Shutter", [[(x, y, z) for (y, z) in out] for x in (-0.421, -0.14, 0.14, 0.421)], "kc_lt", sharp=32)
        for v in o.data.vertices:                             # somebody argued with it
            p = b2g(v.co)
            if p.z < ZP - 0.003 and abs(p.x - 0.14) < 0.05:
                v.co = g2b((p.x, p.y, p.z + 0.0065 * math.exp(-((p.y - 0.63) / 0.05) ** 2)))
        rb("ShutterFoot", -0.421, 0.421, -0.128, -0.084, ZP - 0.0174, ZP + 0.0035, 0.006, "kc_st")
        for x in (-0.085, 0.085):
            tb("PullPost", (x, -0.106, ZP - 0.017), (x, -0.106, ZP - 0.034), 0.0075, "kc_dk", 10)
        tb("PullBar", (-0.1, -0.106, ZP - 0.036), (0.1, -0.106, ZP - 0.036), 0.0085, "kc_dk", 12)

    def tin(x, y, z, r, h, mk, word=(), yaw=0.0):
        o = revolve("Tin", [(0, 0), (0, r + 0.0015), (0.012, r), (h - 0.012, r), (h, r + 0.0015), (h - 0.006, r - 0.006), (h - 0.006, 0)], (x, y, z), "y", "kc_lt", 20)
        band(o, mk, lambda px, py, pz: y + 0.0125 < py < y + h - 0.0125)
        for (w_, size, v) in word:
            text_mesh("TinText", w_, size, lambda u, v_, w, v=v: (x - (r + w) * math.sin(u / r + yaw), y + h * v + v_, z - (r + w) * math.cos(u / r + yaw)), 0.0062, "kc_paper", 0.01, res=2)
    B0 = 0.149
    tin(0.27, B0, -0.12, 0.076, 0.165, "kc_chili", (("HOT", 0.04, 0.5),), 0.1)
    tin(0.09, B0, -0.15, 0.076, 0.165, "kc_or", (("HOTTER", 0.028, 0.5),))
    tin(-0.1, B0, -0.12, 0.076, 0.165, "kc_black", (("NO", 0.04, 0.5),), -0.1)
    with sub((-0.29, B0, -0.14), yaw=24):                      # a crate of onions would have been wiser
        for (y0, y1) in ((0.012, 0.062), (0.076, 0.126)):
            for s in (-1, 1):
                bx("CrateSlat", (0, (y0 + y1) / 2, s * 0.075), (0.088, (y1 - y0) / 2, 0.0045), "kc_w2")
                bx("CrateSlat", (s * 0.0835, (y0 + y1) / 2, 0), (0.0045, (y1 - y0) / 2, 0.0705), "kc_w2")
        for (x, z) in ((-0.072, -0.063), (0.072, -0.063), (-0.072, 0.063), (0.072, 0.063)):
            bx("CratePost", (x, 0.066, z), (0.0075, 0.066, 0.0075), "kc_w1")
        for (x, y, z, r_) in ((-0.035, 0.1, -0.03, 0.036), (0.036, 0.102, -0.026, 0.034), (0.0, 0.106, 0.032, 0.036), (0.002, 0.06, 0.0, 0.034)):
            revolve("Onion", [(-r_ * 0.85, 0.0), (-r_ * 0.7, r_ * 0.6), (0.0, r_), (r_ * 0.65, r_ * 0.66), (r_ * 0.95, r_ * 0.2), (r_ * 1.4, 0.0)], (x, y, z), "y", "kc_w3", 10)

    # --- the two lockers: pressed doors with the engine's white stripe, a valve wheel each -----------------------------
    Y0, Y1 = 0.13, 0.845

    def door(x0, x1):
        rr = [(-0.002, 0.0), (0.014, 0.0), (0.0195, 0.0055), (0.0195, 0.045), (0.0125, 0.0505)]
        o = noback(loft_rings("Door", [[(x, y, ZP - w) for (x, y) in rrect(x0 + i, x1 - i, Y0 + i, Y1 - i, max(0.012, 0.032 - i * 0.3), 3)] for (w, i) in rr], "kc_paint", sharp=22))
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for y in (0.665, 0.72):                                # the stripe's edges, cut clean through
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=g2b((0, y, 0)), plane_no=g2b((0, 1, 0)), dist=1e-5)
        bm.to_mesh(o.data)
        bm.free()
        densify(o, 0.2)
        band(o, "kc_wht", lambda x, y, z: 0.665 < y < 0.72)
        return o
    door(0.5, 1.245)
    spots(door(-1.245, -0.5), "kc_st", ["kc_paint", "kc_wht"], [((-0.53, 0.16, ZP - 0.0195), 0.034)], 12)

    def wheel(x, y, turn):
        """A hydrant valve's handwheel on its stem."""
        z = ZP - 0.0125
        revolve("WheelBoss", [(0.002, 0.0), (0.002, 0.034), (-0.004, 0.034), (-0.009, 0.02), (-0.022, 0.015), (-0.022, 0.0)], (x, y, z), "z", "kc_lt", 18)
        with sub((x, y, z - 0.026), roll=turn):
            hoop("WheelRim", [(0.0085 * math.sin(a), 0.066 + 0.0085 * math.cos(a)) for a in [2 * math.pi * k / 6 for k in range(6)]], (0, 0, 0), "z", "kc_brass", 26, sharp=70)
            for q in range(5):
                a = 2 * math.pi * q / 5
                tb("WheelSpoke", (0.012 * math.cos(a), 0.012 * math.sin(a), 0.0015), (0.064 * math.cos(a), 0.064 * math.sin(a), 0.0), 0.0068, "kc_brass", 8, r1=0.0052)
            revolve("WheelHub", [(0.006, 0.0), (0.006, 0.0165), (-0.005, 0.0165), (-0.008, 0.0125), (-0.008, 0.0)], (0, 0, 0), "z", "kc_brass", 16)
            tb("WheelNut", (0, 0, -0.007), (0, 0, -0.0155), 0.0085, "kc_dk", 6)
    wheel(0.635, 0.47, 12)
    wheel(-0.635, 0.47, -20)
    for s in (-1, 1):
        for y in (0.24, 0.6):
            tb("HingePin", (s * 1.2535, y - 0.035, ZP - 0.0085), (s * 1.2535, y + 0.035, ZP - 0.0085), 0.0095, "kc_lt", 10)
    # the house rules, taped up
    with sub((-0.945, 0.475, ZP - 0.0125), roll=-2.5):
        fr = _XF[0]
        tp = lambda dv: (lambda u, v, w: tuple(fr[0] @ Vector((-u, dv + v, -0.0062 - w)) + fr[1]))
        noback(slab("Notice", rrect(-0.13, 0.13, -0.12, 0.12, 0.003, 1), lambda u, v, w: (-u, v, -w), -0.002, 0.0065, "kc_paper"))
        with world():
            for (word, size, v, mk) in (("CHILI RULES", 0.027, 0.08, "kc_red"), ("1. NO SPOONS", 0.0165, 0.035, "kc_navy"), ("2. NO EYE CONTACT", 0.0165, -0.004, "kc_navy"), ("3. RUN", 0.0165, -0.043, "kc_navy")):
                text_mesh("NoticeText", word, size, tp(v), 0.0066, mk, 0.0, res=2)
        noback(bx("NoticeLine", (0, -0.085, -0.0075), (0.085, 0.0022, 0.0055), "kc_dk"))
        for s in (-1, 1):
            bx("Tape", (s * 0.12, 0.117, -0.0085), (0.027, 0.0105, 0.005), "kc_yel", roll=s * 38)

    # --- the butcher block: staves of three woods, their joints staggered --------------------------------------------
    woods = ("kc_w2", "kc_w1", "kc_w2", "kc_w4", "kc_w2", "kc_w1", "kc_w2", "kc_w4")
    zs = [-0.349 + 0.6855 * k / 8 for k in range(9)]
    for k in range(8):
        a, b = zs[k], zs[k + 1]
        cuts = [-1.299, *((-0.45, 0.6), (-0.8, 0.25), (-0.1, 0.9))[k % 3], 1.299]
        for j in range(3):
            x0, x1 = cuts[j], cuts[j + 1]
            za, zb = (a + (0.012 if k == 0 else 0.002)), (b - (0.006 if k == 7 else 0.002))
            sec = [(a, 0.868), (a, T - (0.012 if k == 0 else 0.002)), (za, T), (zb, T), (b, T - 0.002), (b, 0.868)]
            e0, e1 = (0.006 if j == 0 else 0.0015), (0.006 if j == 2 else 0.0015)
            loft_rings("Stave", [[(x, y if y < T - 0.0001 else y - dy, z) for (z, y) in sec] for (x, dy) in ((x0, e0), (x0 + e0, 0.0), (x1 - e1, 0.0), (x1, e1))], woods[(k + 3 * j) % 8], sharp=28)

    # --- the mug board: hooks, names, five mugs and one handle --------------------------------------------------------
    ZB = 0.3145
    for (y0, y1) in ((T, 1.03), (1.032, 1.127), (1.129, 1.224)):
        loft_rings("BackBoard", [[(x, y, z) for (z, y) in ((0.3365, y0), (0.3365, y1), (ZB + 0.003, y1), (ZB, y1 - 0.003), (ZB, y0 + 0.003), (ZB + 0.003, y0))] for x in (-1.295, 1.295)], "kc_board", sharp=30)
    for x in (-1.24, 1.24):
        for y in (0.985, 1.178):
            tb("BoardScrew", (x, y, ZB + 0.002), (x, y, ZB - 0.0055), 0.0075, "kc_brass", 8)
    HY = 1.15

    def mug_hook(x, name):
        tb("HookPlate", (x, HY + 0.004, ZB + 0.002), (x, HY + 0.004, ZB - 0.0065), 0.0135, "kc_brass", 12)
        sweep_tube("MugHook", [(x, HY + 0.004, ZB), (x, HY + 0.002, ZB - 0.034), (x, HY - 0.006, ZB - 0.056), (x, HY - 0.006, ZB - 0.068), (x, HY + 0.004, ZB - 0.076), (x, HY + 0.013, ZB - 0.075)], 0.0042, "kc_brass", 7, r1=0.0036)
        noback(bx("NameTag", (x, 1.198, ZB - 0.002), (0.013 * len(name) * 0.5 + 0.012, 0.0155, 0.0045), "kc_paper"))
        text_mesh("NameText", name, 0.0155, lambda u, v, w: F(ZB - 0.0062)(u - x, 1.198 + v, w), 0.0062, "kc_navy", 0.0, res=2)

    def mug(x, mk, stripe, yaw, k_=1.0):
        """Hung by its ear: the mug lies on its side under the hook."""
        mug_hook(x, names.pop(0))
        with sub((x, HY - 0.0065, ZB - 0.062), yaw=yaw, roll=8):
            r, h, d = 0.04 * k_, 0.088 * k_, -0.0605 * k_
            o = revolve("Mug", [(-h / 2, 0.0), (-h / 2, r * 0.9), (-h / 2 + 0.006, r), (-h * 0.2, r), (h * 0.12, r), (h / 2, r), (h / 2, r - 0.0045), (-h / 2 + 0.01, r - 0.006), (-h / 2 + 0.01, 0.0)], (0, d, 0), "x", mk, 18)
            band(o, stripe, lambda px, py, pz: -h * 0.2 < px < h * 0.12 and math.hypot(py - d, pz) > r * 0.97)
            sweep_tube("MugEar", smooth_path([(-0.024 * k_, d + r * 0.96, 0), (-0.023 * k_, 0.0 * k_ + 0.0, 0), (0.0, 0.0062, 0), (0.023 * k_, 0.0, 0), (0.024 * k_, d + r * 0.96, 0)], 2), 0.0052, mk, 7)
    names = ["CHIEF", "ACE", "DOT", "MOE", "TINY"]
    mug(0.12, "kc_wht", "kc_paint", -20, 1.06)
    mug(-0.08, "kc_denim", "kc_wht", -34)
    mug(-0.28, "kc_yel", "kc_navy", -18)
    mug(-0.48, "kc_grn", "kc_wht", -38)
    mug(-0.68, "kc_wht", "kc_navy", -25, 0.8)
    mug_hook(-0.88, "ROOKIE")                                  # all that came back
    with sub((-0.88, HY - 0.0065, ZB - 0.062), yaw=-25, roll=-6):
        sweep_tube("MugEar", [(-0.024, -0.026, 0), (-0.023, -0.006, 0), (-0.013, 0.005, 0), (0.013, 0.005, 0), (0.023, -0.006, 0), (0.024, -0.026, 0)], 0.0052, "kc_or", 7)
        for s in (-1, 1):
            ball3("MugShard", (s * 0.024, -0.028, 0), 0.0085, "kc_or", 8, squash=0.7, rings=4)

    # --- the hot plate -----------------------------------------------------------------------------------------------
    hx, hz = 0.72, -0.01
    H0 = T + 0.046
    loft_rings("HotPlate", [[(hx + x, y, hz + z) for (x, z) in rrect(-0.27 + i, 0.27 - i, -0.24 + i, 0.24 - i, 0.03, 4)] for (y, i) in ((T + 0.01, 0.006), (T + 0.015, 0.0), (H0 - 0.006, 0.0), (H0, 0.006))], "kc_wht", sharp=45)
    for (x, z) in ((-0.22, -0.19), (0.22, -0.19), (-0.22, 0.19), (0.22, 0.19)):
        tb("PlateFoot", (hx + x, T - 0.002, hz + z), (hx + x, T + 0.013, hz + z), 0.016, "kc_black", 10)
    for k, x in enumerate((0.2, -0.2)):
        with sub((hx + x, T + 0.029, hz - 0.24), roll=(35, -50)[k]):
            revolve("PlateKnob", [(0.002, 0.0), (0.002, 0.0145), (-0.014, 0.0125), (-0.0155, 0.0)], (0, 0, 0), "z", "kc_black", 14)
            bx("KnobMark", (0, 0.0055, -0.0165), (0.0015, 0.0055, 0.004), "kc_red")
    revolve("Burner", [(-0.002, 0.0), (-0.002, 0.2), (0.005, 0.2), (0.0095, 0.19), (0.0095, 0.0)], (hx, H0, hz), "y", "kc_gun", 32)

    # --- the pot, and what is in it -----------------------------------------------------------------------------------
    PB, PR, PH = H0 + 0.0085, 0.185, 0.158                      # its foot, radius and height
    revolve("ChiliPot", [(0.0, 0.0), (0.0, PR - 0.012), (0.01, PR), (PH - 0.006, PR), (PH, PR + 0.007), (PH + 0.006, PR + 0.006), (PH + 0.006, PR - 0.008), (PH - 0.02, PR - 0.01), (PH - 0.02, 0.0)], (hx, PB, hz), "y", "kc_st", 36)
    for s in (-1, 1):
        sweep_tube("PotEar", smooth_path([(hx + s * (PR - 0.003), PB + 0.11, hz - 0.045), (hx + s * (PR + 0.034), PB + 0.114, hz - 0.042), (hx + s * (PR + 0.042), PB + 0.114, hz), (hx + s * (PR + 0.034), PB + 0.114, hz + 0.042), (hx + s * (PR - 0.003), PB + 0.11, hz + 0.045)], 2), 0.0085, "kc_lt", 8)
    text_mesh("PotText", "BATCH 13", 0.031, lambda u, v, w: (hx - (PR + w) * math.sin((u + 0.045) / PR), PB + 0.065 + v, hz - (PR + w) * math.cos((u + 0.045) / PR)), 0.0062, "kc_black", 0.015, res=2)
    # the chili pushes out all round under the lid
    rows = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        w = 0.5 + 0.5 * math.sin(a * 7 + 1.3 * math.sin(a * 3))
        rr, lo = PR + 0.014 + 0.013 * w, PH - 0.012 - 0.012 * w
        rows.append([(hx + q * math.cos(a), PB + y, hz + q * math.sin(a)) for (q, y) in ((PR - 0.03, PH - 0.004), (PR + 0.003, lo), (rr - 0.004, lo + 0.001), (rr, lo + 0.013), (rr - 0.006, PH + 0.0105), (PR - 0.002, PH + 0.009), (PR - 0.05, PH - 0.004))])
    weld(loft_rings("ChiliRing", rows + rows[:1], "kc_chili", cap=False, sharp=75))
    revolve("ChiliFill", [(PH - 0.012, 0.0), (PH - 0.012, PR - 0.042), (PH - 0.003, PR - 0.044), (PH - 0.003, 0.0)], (hx, PB, hz), "y", "kc_chili", 20)
    LY = PB + PH + 0.019
    with sub((hx, LY, hz), roll=3.5, pitch=-2.5):               # the lid, lifting
        revolve("PotLid", [(-0.004, 0.0), (-0.004, PR + 0.0035), (0.003, PR + 0.0065), (0.008, PR), (0.019, PR * 0.72), (0.027, PR * 0.35), (0.029, 0.0)], (0, 0, 0), "y", "kc_st", 40)
        # strapped down, handle to handle, with a cargo strap
        sec = []
        for i in range(17):
            x = -PR - 0.012 + (2 * PR + 0.024) * i / 16
            q = abs(x) / PR
            y = 0.0295 - 0.024 * q ** 1.7 if q < 1 else 0.0
            sec.append([(x, y - 0.003, -0.019), (x, y + 0.0105, -0.019), (x, y + 0.0105, 0.019), (x, y - 0.003, 0.019)])
        ends = [[(s * (PR + e), -0.061, z) for (e, z) in ((0.024, -0.019), (0.031, -0.019), (0.031, 0.019), (0.024, 0.019))] for s in (-1, 1)]
        sec = [ends[0]] + sec + [ends[1]]
        loft_rings("CargoStrap", sec, "kc_or", sharp=40)
        rb("StrapBuckle", -0.034, 0.034, 0.033, 0.05, -0.027, 0.027, 0.004, "kc_dk")
        tb("StrapLever", (-0.026, 0.0525, -0.03), (-0.026, 0.0525, 0.03), 0.0055, "kc_lt", 8)

    def drip(pts, w, mk="kc_chili", t=0.009):
        """A run of chili down whatever it is on: pts (point, outward normal, width factor)."""
        rg = []
        for (p, n, k) in pts:
            p, n = Vector(p), Vector(n).normalized()
            rg.append((p, n, k))
        out = []
        for i, (p, n, k) in enumerate(rg):
            d = (rg[min(i + 1, len(rg) - 1)][0] - rg[max(i - 1, 0)][0]).normalized()
            s = d.cross(n).normalized()
            out.append([tuple(p + s * (w * k * a) + n * (t * h * min(1.0, k))) for (a, h) in ((-1.0, -0.35), (-0.62, 0.8), (0.0, 1.15), (0.62, 0.8), (1.0, -0.35))])
        return weld(loft_rings("ChiliRun", out, mk, sharp=75))
    # down the side of the pot
    for (a, ln, w) in ((-22, 0.075, 0.01), (-152, 0.06, 0.0095), (25, 0.11, 0.011), (-90, 0.035, 0.009)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        pt = lambda y, q=0.0: (hx + (PR + q) * c, PB + y, hz + (PR + q) * s)
        drip([(pt(PH - 0.006, 0.004), (c, 0, s), 1.2), (pt(PH - ln * 0.4), (c, 0, s), 0.8), (pt(PH - ln * 0.8), (c, 0, s), 0.85), (pt(PH - ln), (c, 0, s), 1.25), (pt(PH - ln - 0.012), (c, 0, s), 0.5)], w)
    # the big one: over the hot plate, across the block, over the edge and down the door
    X = hx + 0.09
    ze, zd = hz - 0.24, -0.349
    up, fw = (0, 1, 0), (0, 0, -1)
    drip([((X, PB + PH - 0.004, hz - 0.1655), (0.49, 0, -0.87), 1.1), ((X, PB + 0.11, hz - 0.1605), (0.49, 0, -0.87), 0.75), ((X, PB + 0.04, hz - 0.1605), (0.49, 0, -0.87), 0.7), ((X, PB + 0.012, hz - 0.1605), (0.45, 0.2, -0.87), 0.9), ((X, H0 + 0.0012, hz - 0.19), (0, 0.8, -0.6), 1.3), ((X, H0 + 0.0012, ze + 0.012), up, 1.5), ((X, H0 - 0.005, ze - 0.001), (0, 0.6, -0.8), 1.3),
          ((X, T + 0.016, ze - 0.001), (0, 0.15, -1), 1.2), ((X, T + 0.001, ze - 0.018), (0, 0.8, -0.6), 1.7), ((X + 0.005, T, zd + 0.018), up, 2.0), ((X + 0.005, T - 0.008, zd), (0, 0.7, -0.7), 1.5),
          ((X + 0.005, 0.9, zd), fw, 1.15), ((X + 0.004, 0.872, zd), fw, 1.0), ((X + 0.004, 0.858, zd + 0.008), (0, -0.6, -0.8), 0.95), ((X + 0.004, 0.84, ZP - 0.021), (0, -0.2, -1), 1.0), ((X + 0.004, 0.8, ZP - 0.0195), fw, 1.0)], 0.027, t=0.011)
    drip([((X + 0.004, 0.806, ZP - 0.0195), fw, 1.0), ((X + 0.002, 0.79, ZP - 0.0145), fw, 0.95), ((X, 0.7, ZP - 0.0125), fw, 0.8), ((X + 0.004, 0.6, ZP - 0.0125), fw, 0.75), ((X, 0.5, ZP - 0.0125), fw, 0.8), ((X + 0.002, 0.44, ZP - 0.0125), fw, 1.15), ((X + 0.002, 0.415, ZP - 0.0125), fw, 0.9), ((X + 0.002, 0.404, ZP - 0.0125), fw, 0.4)], 0.027, t=0.013)
    drip([((X - 0.066, T - 0.001, zd + 0.03), up, 0.9), ((X - 0.068, T, zd + 0.017), up, 1.3), ((X - 0.07, T - 0.008, zd), (0, 0.7, -0.7), 1.2), ((X - 0.07, 0.905, zd), fw, 0.8), ((X - 0.07, 0.88, zd), fw, 0.8), ((X - 0.068, 0.8, ZP - 0.024), fw, 0.7), ((X - 0.07, 0.66, ZP - 0.0125), fw, 0.7), ((X - 0.07, 0.6, ZP - 0.0125), fw, 1.2), ((X - 0.07, 0.585, ZP - 0.0125), fw, 0.5)], 0.014)
    blot("ChiliPool", (X - 0.025, T - 0.002, -0.302), 0.1, 0.045, 6, "kc_chili", h=0.0105, rough=0.4, sides=30)
    blot("ChiliPool", (hx - 0.11, H0 - 0.002, hz - 0.185), 0.075, 0.034, 9, "kc_chili", h=0.0105, rough=0.4, sides=24)
    for (x, y, z, a) in ((X + 0.012, 0.52, ZP - 0.022, 70), (X - 0.006, 0.74, ZP - 0.022, 110), (X + 0.008, 0.91, zd - 0.0075, 80)):    # beans, going down with it
        with sub((x, y, z), roll=a):
            ball3("Bean", (0, 0, 0), 0.0105, "kc_bean", 8, squash=1.5, rings=4)
    for (x, z) in ((X - 0.07, -0.3), (X + 0.02, -0.31), (hx - 0.12, None)):
        y = T + 0.0105 if z is not None else H0 + 0.0105
        with sub((x, y, z if z is not None else hz - 0.185), yaw=x * 900):
            revolve("Bean", [(-0.016, 0.0), (-0.011, 0.0085), (0.0, 0.0105), (0.011, 0.0085), (0.016, 0.0)], (0, 0, 0), "x", "kc_bean", 8)

    # --- the extinguisher, for the chili ------------------------------------------------------------------------------
    ex, ez = 0.385, 0.1
    o = revolve("Extinguisher", [(0.0, 0.0), (0.0, 0.048), (0.006, 0.052), (0.06, 0.052), (0.115, 0.052), (0.17, 0.052), (0.192, 0.044), (0.205, 0.026), (0.209, 0.017), (0.222, 0.017), (0.222, 0.0)], (ex, T - 0.001, ez), "y", "kc_red", 26)
    band(o, "kc_paper", lambda x, y, z: T + 0.058 < y < T + 0.115)
    for (w_, size, v) in (("CHILI", 0.023, 0.1), ("ONLY", 0.017, 0.072)):
        text_mesh("ExtText", w_, size, lambda u, v_, w, v=v: (ex - (0.052 + w) * math.sin(u / 0.052 + 0.1), T + v + v_, ez - (0.052 + w) * math.cos(u / 0.052 + 0.1)), 0.0062, "kc_black", 0.015, res=2)
    tb("ExtValve", (ex, T + 0.218, ez), (ex, T + 0.264, ez), 0.0145, "kc_brass", 12)
    for (dy, tl) in ((0.244, 4), (0.262, 14)):
        with sub((ex, T + dy, ez), yaw=-25, roll=tl):
            bx("ExtLever", (0.032, 0.0, 0.0), (0.046, 0.0035, 0.0095), "kc_gun")
    sweep_tube("ExtHose", smooth_path([(ex - 0.01, T + 0.232, ez - 0.008), (ex - 0.045, T + 0.236, ez - 0.025), (ex - 0.073, T + 0.19, ez - 0.032), (ex - 0.071, T + 0.11, ez - 0.03), (ex - 0.066, T + 0.06, ez - 0.026)], 3), 0.0075, "kc_black", 8)
    revolve("ExtHorn", [(0.0, 0.0), (0.0, 0.0155), (0.04, 0.0085), (0.04, 0.0)], (ex - 0.066, T + 0.028, ez - 0.026), "y", "kc_black", 12)

    # --- peppers on the block, the knife beside them ------------------------------------------------------------------
    for (x, z, yw, mk) in ((-0.02, -0.2, 20, "kc_red"), (-0.07, -0.145, -35, "kc_red"), (0.06, -0.14, 80, "kc_leaf")):
        with sub((x, T + 0.0125, z), yaw=yw):
            sweep_tube("Pepper", smooth_path([(-0.04, 0.0, 0.0), (-0.034, 0.0, 0.0), (0.0, 0.002, 0.006), (0.04, -0.002, 0.0), (0.066, -0.009, -0.016)], 2), 0.0135, mk, 8, r1=0.0025)
            revolve("PepperCap", [(-0.009, 0.004), (-0.003, 0.0115), (0.004, 0.014), (0.006, 0.0)], (-0.0405, 0.0, 0.0), "x", "kc_grn", 10)
            sweep_tube("PepperStem", [(-0.046, 0.0, 0.0), (-0.062, 0.004, 0.0), (-0.072, 0.011, 0.002)], 0.0038, "kc_grn", 6)
    with sub((-0.2, T, -0.175), yaw=64):
        slab("KnifeBlade", [(-0.02, -0.01), (0.018, -0.01), (0.018, 0.11), (0.006, 0.15), (-0.02, 0.17)], lambda u, v, w: (u, 0.0055 + w, v), -0.0065, 0.0022, "kc_lt")
        loft_rings("KnifeGrip", [[(x - 0.002, 0.0095 + y, z) for (x, y) in rrect(-0.0135 * k, 0.0135 * k, -0.0095 * k, 0.0095 * k, 0.005 * k, 2)] for (z, k) in ((0.0, 0.9), (-0.03, 0.95), (-0.09, 1.0), (-0.118, 1.1), (-0.123, 0.85))], "kc_black", sharp=50)

    # --- the bowls: one set hard with its spoon, a stack nobody washed -------------------------------------------------
    def bowl(x, y, z, r, mk, yaw=0.0, tilt=0.0):
        with sub((x, y, z), yaw=yaw, roll=tilt):
            return revolve("Bowl", [(0.0, 0.0), (0.0, r * 0.5), (0.009, r * 0.54), (0.034, r * 0.9), (0.058, r), (0.06, r * 0.95), (0.036, r * 0.84), (0.016, 0.0)], (0, 0, 0), "y", mk, 22)
    bowl(-0.5, T - 0.001, -0.14, 0.092, "kc_wht")
    o = revolve("SetChili", [(0.026, 0.0), (0.028, 0.06), (0.0425, 0.079), (0.049, 0.06), (0.052, 0.03), (0.051, 0.0)], (-0.5, T, -0.14), "y", "kc_chili", 22, deform=lambda p, i, k: (p[0], p[1] + (0.004 * N3(p, 40, 3) if k > 2 else 0.0), p[2]), sharp=75)
    for (dx, dz, yw) in ((0.03, -0.02, 30), (-0.035, -0.03, 100), (-0.01, 0.035, 160)):
        with sub((-0.5 + dx, T + 0.0515, -0.14 + dz), yaw=yw):
            revolve("Bean", [(-0.014, 0.0), (-0.009, 0.0075), (0.0, 0.009), (0.009, 0.0075), (0.014, 0.0)], (0, 0, 0), "x", "kc_bean", 8)
    with sub((-0.495, T + 0.04, -0.13), roll=-9, pitch=-6):    # the spoon stands by itself
        loft_rings("SpoonArm", [[(x, y, z + dz) for (x, z) in ((-w_, -0.0032), (w_, -0.0032), (w_, 0.0032), (-w_, 0.0032))] for (y, w_, dz) in ((0.0, 0.005, 0.0), (0.07, 0.0052, 0.0), (0.12, 0.0075, 0.005), (0.15, 0.0115, 0.009), (0.162, 0.008, 0.0105))], "kc_lt", sharp=45)
    for k, mk in enumerate(("kc_denim", "kc_wht", "kc_yel")):
        bowl(-0.78 + 0.004 * k, T - 0.001 + 0.0235 * k, -0.02, 0.088 - 0.001 * k, mk, yaw=40 * k, tilt=(0, 1.5, 4.0)[k])

    # --- the coffee: blue enamel, older than the station ---------------------------------------------------------------
    cx, cz = -1.07, 0.055
    revolve("CoffeePot", [(0.0, 0.0), (0.0, 0.082), (0.006, 0.086), (0.02, 0.086), (0.09, 0.07), (0.165, 0.055), (0.172, 0.059), (0.178, 0.056), (0.178, 0.0)], (cx, T - 0.001, cz), "y", "kc_denim", 30)
    revolve("CoffeeLid", [(0.176, 0.0), (0.176, 0.054), (0.186, 0.05), (0.199, 0.034), (0.206, 0.0)], (cx, T, cz), "y", "kc_denim", 26)
    revolve("LidKnob", [(0.203, 0.0), (0.203, 0.007), (0.21, 0.006), (0.218, 0.0125), (0.227, 0.0105), (0.231, 0.0)], (cx, T, cz), "y", "kc_black", 12)
    spt = [(cx + 0.064, T + 0.075, cz - 0.03), (cx + 0.098, T + 0.1, cz - 0.045), (cx + 0.118, T + 0.148, cz - 0.054), (cx + 0.136, T + 0.168, cz - 0.062)]
    pipe("CoffeeSpout", smooth_path(spt, 3), 0.0155, "kc_denim", t=0.004, depth=0.025, sides=12, inner="kc_black")
    sweep_tube("CoffeeEar", smooth_path([(cx - 0.052, T + 0.15, cz + 0.024), (cx - 0.095, T + 0.158, cz + 0.044), (cx - 0.122, T + 0.12, cz + 0.056), (cx - 0.112, T + 0.07, cz + 0.052), (cx - 0.073, T + 0.048, cz + 0.034)], 3), 0.0085, "kc_denim", 8)
    for (a, y, r_) in ((-100, 0.05, 0.014), (-60, 0.014, 0.012)):   # chipped to the black iron
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        R0 = 0.0795 if y > 0.03 else 0.086
        revolve("EnamelChip", [(0.0, r_), (0.0045, r_ * 0.8), (0.0062, 0.0)], (0, 0, 0), "y", "kc_black", 9, deform=lambda p, i, k, c=c, s=s, y=y, R0=R0: (cx + (R0 - 0.0006 + p[1]) * c - p[0] * s * (1 + 0.2 * math.sin(i * 2.3)), T + y + p[2] * (1 + 0.25 * math.sin(i * 1.7)), cz + (R0 - 0.0006 + p[1]) * s + p[0] * c))

    for o in [o for o in S["coll"].objects if o.type == "MESH"]:      # the undersides nobody can see
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        gone = [f for f in bm.faces if b2g(f.normal).y < -0.95 and any(-0.0035 < b2g(f.calc_center_median()).y - y < 0.0012 for y in (T, H0, B0, 0.0, 0.868))]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    colbox(0, -1.3, 1.3, 0.0, 0.94, -0.35, 0.35)
