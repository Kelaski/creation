# kitchen_counter_b: the diner's steel line. On the left a flat griddle over its cabinet, last breakfast
# still on it; on the right an open work table: a cold well, a board with a cleaver in it, pans on a rail
# and the dry goods on the low shelf. The order slips still hang from the pass above.
# 2.6 x 0.95 x 0.7 m, front to -z.
COLORS.update(roles({"kb_st": "steel", "kb_lt": "steel_lt", "kb_dk": "steel_dk", "kb_gun": "gunmetal", "kb_black": "black", "kb_red": "red_dk", "kb_yel": "amber", "kb_paper": "paper", "kb_navy": "navy",
                     "kb_white": "white", "kb_burnt": "soil", "kb_grease": "wood", "kb_meat": "trim_brown", "kb_bacon": "maroon", "kb_fat": "wall_terracotta", "kb_brass": "brass", "kb_board": "wood_lt",
                     "kb_wood": "wood_dk", "kb_grn": "green_deep", "kb_moss": "moss", "kb_sack": "cardboard", "kb_rust": "rust", "kb_or": "orange"}))


def kitchen_counter_b():
    at()
    T = 0.934                                                 # the worktop
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a flat front: u to the reader's right

    def spots(o, mk, keys, S, seed=1, L=0.03, rough=0.45):
        """A few stained places, each a wandering blob (center, radius), and no more."""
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

    def up(o):
        """Turns an open basin so that its inside shows."""
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        if sum(b2g(f.normal).y * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
        return o

    # --- the worktop: one folded sheet with a rolled front, the cold well cut into it ---------------------------------
    wx0, wx1, wz0, wz1 = -1.2, -0.68, -0.235, 0.175
    plan = lambda i: rrect(-1.299 + i, 1.299 - i, -0.349 + i, 0.336 - i, 0.012, 2)
    plate("TopSheet", plan(0.0055), [rrect(wx0 - 0.002, wx1 + 0.002, wz0 - 0.002, wz1 + 0.002, 0.02, 2)[::-1]], lambda u, v, w: (u, w, v), T - 0.0085, T, "kb_lt", sharp=30)
    hem = [(0.0, 0.885), (0.0, 0.889), (0.0055, 0.896), (0.0055, 0.925), (0.001, 0.932), (-0.008, 0.932), (-0.008, 0.885)]
    q = plan(0.0055)
    loft_rings("Hem", [[tuple(Vector((x, y, z)) + Vector(((1 if x > 0 else -1) * o_, 0, (1 if z > 0 else -1) * o_ if z < 0 else 0.0))) for (o_, y) in hem] for (x, z) in q] + [[tuple(Vector((x, y, z)) + Vector(((1 if x > 0 else -1) * o_, 0, (1 if z > 0 else -1) * o_ if z < 0 else 0.0))) for (o_, y) in hem] for (x, z) in q[:1]], "kb_lt", cap=False, sharp=40)

    # --- the splash, the pass shelf above and its ticket rail --------------------------------------------------------
    slab("WallSheet", rrect(-1.294, 1.294, T, 1.198, 0.004, 1), F(0.329), 0.0, 0.0115, "kb_st")
    SH = 1.198
    loft_rings("PassShelf", [[(x, y, z) for (z, y) in ((0.336, SH), (0.336, SH + 0.022), (0.112, SH + 0.022), (0.104, SH + 0.018), (0.104, SH - 0.014), (0.1105, SH - 0.014), (0.1105, SH))] for x in (-1.299, 1.299)], "kb_lt", sharp=30)
    for x in (-1.2, 0.33, 1.2):                               # gusset brackets
        loft_rings("Bracket", [[(xx, y, z) for (z, y) in ((0.3185, SH + 0.003), (0.3185, 1.03), (0.302, 1.03), (0.13, SH - 0.016), (0.13, SH + 0.003))] for xx in (x - 0.005, x + 0.005)], "kb_dk", sharp=25)
    ZR = 0.0965
    loft_rings("TicketRail", [[(x, y, z) for (z, y) in ((0.105, SH - 0.008), (0.105, SH + 0.015), (ZR - 0.006, SH + 0.015), (ZR - 0.0095, SH + 0.006), (ZR - 0.006, SH - 0.005))] for x in (-1.285, 0.28)], "kb_dk", sharp=40)
    slips = ((0.2, "2 EGGS", 0.0), (0.08, "NO EGGS", -3.0), (-0.07, "PIE", 2.0), (-0.25, "SAME", 0.0), (-0.52, "MORE PIE", -4.0), (-0.8, "SOUP?", 3.0), (-1.1, "HELP", -7.0))
    for k, (x, word, tilt) in enumerate(slips):
        hw, hh = 0.052, 0.14 + 0.02 * (k % 3)
        with sub((x, SH + 0.002, ZR + 0.003), roll=tilt, pitch=-5 - 3 * (k % 2)):
            fr = _XF[0]
            curl = lambda v, k=k: 0.3 * (0.6 + 0.3 * (k % 3)) * max(0.0, -v - 0.06) ** 1.5      # the foot of the slip curls
            rows = [0.0, -0.06, -hh * 0.62, -hh * 0.82, -hh]
            loft_rings("Slip", [[(-hw, v, -curl(v)), (hw, v, -curl(v)), (hw, v, -curl(v) - 0.0045), (-hw, v, -curl(v) - 0.0045)] for v in rows], "kb_paper", sharp=50)
            with world():
                text_mesh("SlipText", word, 0.019 if len(word) < 7 else 0.015, lambda u, v, w: tuple(fr[0] @ Vector((-u, v - 0.04, -0.0042 - w)) + fr[1]), 0.0066, "kb_red" if word in ("HELP", "NO EGGS") else "kb_navy", 0.0, res=2)
            for j in range(2):                                # what else they wanted
                v = -0.07 - j * 0.022
                noback(bx("SlipLine", (0.008 * j, v, -curl(v) - 0.0062), (0.034 - 0.011 * j, 0.0022, 0.0052), "kb_dk", pitch=(0, 10)[j]))

    # --- the griddle: a thick black plate, guards round three sides, a grease trough in front --------------------------
    gx0, gx1 = 0.375, 1.262
    G = T + 0.026
    o = loft_rings("Griddle", [[(x, y, z) for (x, z) in rrect(gx0 + i, gx1 - i, -0.252 + i, 0.262 - i, 0.01, 1)] for (y, i) in ((T - 0.002, 0.0), (G - 0.004, 0.0), (G, 0.004))], "kb_gun", sharp=35)
    spots(o, "kb_burnt", ["kb_gun"], [((1.08, G, -0.02), 0.11), ((0.62, G, 0.03), 0.07)], 8)
    for (xa, xb) in ((gx0 - 0.015, gx0), (gx1, gx1 + 0.015)):      # side guards, their front corners swept down
        loft_rings("Guard", [[(x, y, z) for (z, y) in ((0.318, T - 0.002), (0.318, T + 0.15), (0.06, T + 0.15), (0.03, T + 0.145), (-0.24, T + 0.062), (-0.258, T + 0.05), (-0.258, T - 0.002))] for x in (xa, xb)], "kb_lt", sharp=30)
    loft_rings("Guard", [[(x, y, z) for (z, y) in ((0.262, T - 0.002), (0.262, T + 0.15), (0.275, T + 0.15), (0.3, T + 0.07), (0.3, T - 0.002))] for x in (gx0 - 0.004, gx1 + 0.004)], "kb_lt", sharp=30)
    loft_rings("Trough", [[(x, y, z) for (z, y) in ((-0.334, T - 0.002), (-0.334, T + 0.03), (-0.328, T + 0.03), (-0.326, T + 0.0075), (-0.262, T + 0.0075), (-0.2505, T + 0.018), (-0.2505, T - 0.002))] for x in (gx0, gx1)], "kb_lt", sharp=30)
    for x in (gx0, gx1 - 0.012):
        rb("TroughEnd", x, x + 0.012, T - 0.002, T + 0.0315, -0.336, -0.2495, 0.002, "kb_lt")
    loft_rings("OldGrease", [[(x, T + h * (1 + 0.25 * math.sin(x * 23)), z) for (z, h) in ((-0.327, 0.006), (-0.327, 0.0185), (-0.3, 0.0145), (-0.27, 0.0145), (-0.259, 0.016), (-0.259, 0.006))] for x in [gx0 + 0.011 + (gx1 - gx0 - 0.022) * i / 7 for i in range(8)]], "kb_grease", sharp=60)

    # breakfast, smiling: two eggs and a curl of bacon
    for (x, z, sd) in ((0.965, 0.08, 1), (0.735, 0.09, 5)):
        blot("Egg", (x, G - 0.001, z), 0.066, 0.058, sd, "kb_white", h=0.0085, rough=0.45, sides=22)
        revolve("Yolk", [(0.004, 0.0), (0.004, 0.027), (0.014, 0.024), (0.021, 0.014), (0.0235, 0.0)], (x - 0.004, G, z - 0.004), "y", "kb_yel", 16)
    for (r_, w_, mk, dy) in ((0.17, 0.0125, "kb_bacon", 0.0), (0.146, 0.0085, "kb_fat", 0.0), (0.126, 0.0085, "kb_bacon", 0.0)):
        rings = []
        for i in range(13):
            a = math.pi * (0.16 + 0.68 * i / 12)
            y = G + 0.0045 + 0.005 * math.sin(i * 1.75)
            rings.append([(0.85 + (r_ + e) * math.cos(a), y + h, -0.02 - (r_ + e) * 0.82 * math.sin(a)) for (e, h) in ((-w_, -0.0035), (w_, -0.0035), (w_, 0.0035), (-w_, 0.0035))])
        loft_rings("Bacon", rings, mk, sharp=50)
    for (x, z, n) in ((1.175, 0.16, 2), (1.18, 0.02, 1), (1.165, -0.12, 3)):      # burgers, well done
        for j in range(n):
            revolve("Patty", [(0.0, 0.0), (0.0, 0.044), (0.005, 0.0515), (0.014, 0.0505), (0.019, 0.042), (0.017, 0.0)], (x + 0.006 * j, G - 0.001 + 0.0185 * j, z - 0.005 * j), "y", "kb_meat" if j % 2 == 0 else "kb_burnt", 16, deform=lambda p, i, k: (p[0] + 0.005 * N3(p, 40, 2), p[1], p[2] + 0.005 * N3(p, 37, 5)), sharp=60)
    with sub((0.5, G, -0.02), yaw=-14):                        # the spatula, resting on its blade
        loft_rings("Spatula", [[(x, y + h, z) for (x, h) in ((-w_, 0.0), (w_, 0.0), (w_, 0.005), (-w_, 0.005))] for (z, y, w_) in ((0.15, 0.0005, 0.042), (0.06, 0.001, 0.045), (0.045, 0.004, 0.03), (0.035, 0.009, 0.0125), (-0.03, 0.036, 0.0085))], "kb_lt", sharp=40)
        loft_rings("SpatulaGrip", [[(x, y + 0.0025 + yy, z) for (x, yy) in rrect(-0.0125 * k, 0.0125 * k, -0.0095 * k, 0.0095 * k, 0.006 * k, 2)] for (z, y, k) in ((-0.02, 0.032, 0.8), (-0.05, 0.044, 1.0), (-0.12, 0.072, 0.92), (-0.165, 0.09, 1.1), (-0.17, 0.092, 0.8))], "kb_wood", sharp=50)

    # --- the griddle's cabinet: control panel, four knobs (one gone), the drip drawer, a door ------------------------
    cz = -0.312
    ring = lambda i, z: [(x, y, z) for (x, y) in rrect(0.345 + i, 1.272 - i, 0.145 + i, 0.886 - i, 0.01, 2)]
    o = loft_rings("Cabinet", [ring(0.006, cz), ring(0.0, cz + 0.006), ring(0.0, 0.31)], "kb_st", sharp=25)
    densify(o, 0.25)
    spots(o, "kb_rust", ["kb_st"], [((1.272, 0.15, -0.2), 0.045)], 5)
    o = slab("ControlPanel", rrect(-1.25, -0.367, 0.765, 0.87, 0.012, 3), F(cz), -0.002, 0.0095, "kb_lt")
    spots(o, "kb_grease", ["kb_lt"], [((0.85, 0.872, cz - 0.0095), 0.03)], 2)
    for k, x in enumerate((1.18, 1.03, 0.6, 0.45)):
        y, z = 0.817, cz - 0.0095
        revolve("KnobRing", [(0.002, 0.0), (0.002, 0.0335), (-0.0065, 0.032), (-0.0065, 0.0)], (x, y, z), "z", "kb_red", 20)
        if k == 2:                                            # this one came off in somebody's hand
            tb("KnobStem", (x, y, z), (x, y, z - 0.024), 0.0055, "kb_dk", 8)
            continue
        with sub((x, y, z - 0.0065), roll=(0, 45, 0, -80)[k]):
            revolve("Knob", [(0.001, 0.0), (0.001, 0.026), (-0.011, 0.0235), (-0.013, 0.0)], (0, 0, 0), "z", "kb_black", 20)
            loft_rings("KnobGrip", [[(x_, y_, zz) for (x_, y_) in rrect(-0.0075 + i, 0.0075 - i, -0.0235 + i, 0.0235 - i, 0.005 - i, 2)] for (zz, i) in ((-0.012, 0.0), (-0.023, 0.0), (-0.0255, 0.0025))], "kb_black", sharp=50)
            bx("KnobMark", (0, 0.0125, -0.0275), (0.0016, 0.009, 0.0035), "kb_white")
    slab("NamePlate", rrect(-0.915, -0.715, 0.79, 0.846, 0.008, 3), F(cz - 0.0095), -0.002, 0.0062, "kb_red")
    text_mesh("NameText", "SEARWELL", 0.027, lambda u, v, w: F(cz - 0.0157)(u - 0.815, 0.818 + v, w), 0.0066, "kb_paper", 0.015, res=2)

    def front(x0, x1, y0, y1, S=(), seed=1):
        """A pan-pressed steel front, its field sunk inside a soft rim."""
        o = noback(loft_rings("Front", [[(x, y, cz - w) for (x, y) in rrect(x0 + i, x1 - i, y0 + i, y1 - i, max(0.005, 0.014 - i * 0.2), 2)] for (w, i) in ((-0.002, 0.0), (0.014, 0.0), (0.0195, 0.0055), (0.0195, 0.024), (0.012, 0.029))], "kb_st", sharp=25))
        densify(o, 0.2)                                       # so that the shading runs evenly over the sheet
        return spots(o, "kb_grease", ["kb_st"], S, seed) if S else o

    def handle(x0, x1, y, z, up_=False):
        pts = [(x0, 0, 0.004), (x0, 0, -0.022), (x0 + 0.012, 0, -0.032), (x1 - 0.012, 0, -0.032), (x1, 0, -0.022), (x1, 0, 0.004)]
        sweep_tube("Handle", [(p[0], y, z + p[2]) if not up_ else (y, p[0], z + p[2]) for p in pts], 0.0075, "kb_lt", 8)
    front(0.38, 1.237, 0.655, 0.752, (((0.86, 0.66, cz - 0.0195), 0.03),), 6)
    handle(0.72, 0.9, 0.703, cz - 0.012)
    front(0.38, 1.237, 0.17, 0.64)
    handle(0.36, 0.5, 0.405, cz - 0.0175, up_=True)
    for y in (0.25, 0.56):
        tb("HingePin", (1.2445, y - 0.03, cz - 0.0095), (1.2445, y + 0.03, cz - 0.0095), 0.0085, "kb_dk", 10)
    # what the trough could not hold
    for (x, y1, w_) in ((0.86, 0.47, 0.013), (0.822, 0.53, 0.0085), (0.905, 0.512, 0.0075)):
        loft_rings("Drip", [[(x + e * k, y, cz - 0.011 - h) for (e, h) in ((-w_, 0.0), (-w_ * 0.6, 0.0075), (w_ * 0.6, 0.0075), (w_, 0.0))] for (y, k) in ((0.6085, 0.8), (0.565, 0.7), (y1 + 0.016, 0.8), (y1 + 0.004, 1.1), (y1 - 0.006, 0.5))], "kb_grease", sharp=70)
    # the inspector's verdict, taped to the door
    with sub((0.66, 0.425, cz - 0.0125), roll=3):
        fr = _XF[0]
        tp = lambda du, dv: (lambda u, v, w: tuple(fr[0] @ Vector((-u - du, dv + v, -0.0064 - w)) + fr[1]))
        noback(slab("Notice", rrect(-0.095, 0.095, -0.125, 0.125, 0.003, 1), lambda u, v, w: (-u, v, -w), -0.002, 0.0065, "kb_paper"))
        with world():
            text_mesh("NoticeText", "HEALTH GRADE", 0.0155, tp(0, 0.087), 0.0066, "kb_navy", 0.0, res=2)
            text_mesh("NoticeText", "F", 0.1, tp(0, 0.014), 0.0066, "kb_red", 0.03, res=1)
            text_mesh("NoticeText", "FOR FLAVOR", 0.02, tp(0, -0.07), 0.0066, "kb_navy", 0.0, res=2)
        bx("NoticeLine", (0, -0.1, -0.008), (0.07, 0.0022, 0.0052), "kb_dk")
        for s in (-1, 1):
            bx("Tape", (s * 0.085, 0.122, -0.0085), (0.026, 0.01, 0.005), "kb_yel", roll=s * 38)

    # --- legs on bullet feet ------------------------------------------------------------------------------------------
    for (x, z, h) in ((-1.245, -0.285, 0.89), (-1.245, 0.27, 0.89), (0.39, -0.26, 0.15), (0.39, 0.26, 0.15), (1.225, -0.26, 0.15), (1.225, 0.26, 0.15)):
        o = revolve("Leg", [(0.0, 0.0), (0.0, 0.019), (0.014, 0.0225), (0.04, 0.026), (0.056, 0.0265), (0.06, 0.0205), (h, 0.0205), (h, 0.0)], (x, 0, z), "y", "kb_lt", 14)
        band(o, "kb_dk", lambda px, py, pz: py < 0.0585)

    # --- the open bay: its back sheet, the low shelf, the rail of pans ------------------------------------------------
    bx("BackSheet", (-0.462, 0.545, 0.312), (0.809, 0.342, 0.0045), "kb_dk")
    loft_rings("LowShelf", [[(x, y, z) for (z, y) in ((0.3, 0.2), (0.3, 0.222), (-0.302, 0.222), (-0.31, 0.218), (-0.31, 0.184), (-0.3035, 0.184), (-0.3035, 0.2))] for x in (-1.272, 0.346)], "kb_lt", sharp=30)
    S0 = 0.222
    RY, RZ = 0.842, -0.29
    tb("PanRail", (-1.228, RY, RZ), (0.346, RY, RZ), 0.0075, "kb_lt", 10)
    tb("RailPost", (-0.55, RY, RZ), (-0.55, 0.888, RZ), 0.0065, "kb_lt", 8)

    def hook(x):
        """An S-hook over the rail; whatever hangs from it has its eye at y RY - 0.05."""
        sweep_tube("SHook", [(x, RY - 0.004, RZ + 0.0135), (x, RY + 0.0095, RZ + 0.0095), (x, RY + 0.0135, RZ), (x, RY + 0.0095, RZ - 0.0095), (x, RY - 0.004, RZ - 0.0125), (x, RY - 0.045, RZ - 0.004), (x, RY - 0.056, RZ - 0.002), (x, RY - 0.06, RZ - 0.011), (x, RY - 0.048, RZ - 0.019)], 0.0032, "kb_dk", 5)

    def pan(x, r, hl, mk, tilt=0.0):
        hook(x)
        with sub((x, RY - 0.05, RZ - 0.005), roll=tilt):
            hoop("PanEye", [(-0.004, 0.0085), (-0.004, 0.0165), (0.004, 0.0165), (0.004, 0.0085)], (0, -0.0085, 0), "z", mk, 12)
            loft_rings("PanHandle", [[(xx, y, z) for (xx, z) in rrect(-w_, w_, -0.005, 0.005, 0.0035, 1)] for (y, w_) in ((-0.0235, 0.009), (-0.06, 0.0125), (-hl * 0.7, 0.0115), (-hl, 0.016))], mk, sharp=50)
            c = -hl - r + 0.006
            o = revolve("Pan", [(0.034, 0.0), (0.034, r * 0.78), (-0.012, r), (-0.0155, r - 0.0055), (0.027, r * 0.74), (0.027, 0.0)], (0, c, 0.004), "z", mk, 28)
            return band(o, "kb_burnt", lambda px, py, pz: pz > 0.0 and math.hypot(px, py - c) < r * 0.72 and pz < 0.034)
    pan(0.13, 0.125, 0.15, "kb_gun", 2)
    pan(-0.16, 0.1, 0.14, "kb_gun", -1.5)
    hook(-0.36)                                                # the ladle
    with sub((-0.36, RY - 0.05, RZ - 0.005), roll=-3):
        hoop("PanEye", [(-0.003, 0.0075), (-0.003, 0.014), (0.003, 0.014), (0.003, 0.0075)], (0, -0.0075, 0), "z", "kb_lt", 10)
        loft_rings("LadleArm", [[(xx, y, z + zz) for (xx, zz) in ((-w_, -0.003), (w_, -0.003), (w_, 0.003), (-w_, 0.003))] for (y, w_, z) in ((-0.019, 0.007, 0.0), (-0.06, 0.0095, 0.0), (-0.24, 0.0065, 0.0), (-0.29, 0.0065, 0.004))], "kb_lt", sharp=40)
        revolve("LadleBowl", [(0.0, 0.042), (-0.018, 0.0385), (-0.033, 0.026), (-0.039, 0.0), (-0.032, 0.0), (-0.027, 0.023), (-0.014, 0.035), (0.0, 0.0385)], (0, -0.283, -0.034), "y", "kb_lt", 18)
    hook(-0.47)                                                # the whisk
    with sub((-0.47, RY - 0.05, RZ - 0.005), roll=4):
        hoop("PanEye", [(-0.003, 0.0075), (-0.003, 0.014), (0.003, 0.014), (0.003, 0.0075)], (0, -0.0075, 0), "z", "kb_lt", 10)
        tb("WhiskGrip", (0, -0.018, 0), (0, -0.115, 0), 0.0095, "kb_lt", 10, r1=0.008)
        for a in (0, 60, 120):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            sweep_tube("WhiskWire", [(c * x, y, s * x) for (x, y) in ((0.004, -0.11), (0.02, -0.17), (0.033, -0.225), (0.026, -0.262), (0.0, -0.275 - a * 0.00005), (-0.026, -0.262), (-0.033, -0.225), (-0.02, -0.17), (-0.004, -0.11))], 0.0023, "kb_lt", 4)

    # on the shelf: spuds gone to sprout, cans, the big stockpot
    def tin(x, y, z, r, h, mk, word, yaw=0.0):
        o = revolve("Tin", [(0, 0), (0, r + 0.0015), (0.012, r), (h - 0.012, r), (h, r + 0.0015), (h - 0.006, r - 0.006), (h - 0.006, 0)], (x, y, z), "y", "kb_lt", 22)
        band(o, mk, lambda px, py, pz: y + 0.0125 < py < y + h - 0.0125)
        for (w_, size, v) in word:
            text_mesh("TinText", w_, size, lambda u, v_, w, v=v: (x - (r + w) * math.sin(u / r + yaw), y + h * v + v_, z - (r + w) * math.cos(u / r + yaw)), 0.0062, "kb_paper", 0.015, res=2)
    tin(-0.4, S0 - 0.001, -0.12, 0.078, 0.18, "kb_red", (("BEANS", 0.032, 0.5),), -0.05)
    tin(-0.59, S0 - 0.001, -0.1, 0.078, 0.18, "kb_grn", (("MORE", 0.025, 0.66), ("BEANS", 0.032, 0.4)), 0.08)
    tin(-0.5, S0 + 0.1785, -0.09, 0.078, 0.18, "kb_navy", (("NOT", 0.025, 0.66), ("BEANS", 0.032, 0.4)), -0.12)
    o = sack("Sack", (0.09, S0 - 0.002, 0.02), 0.165, 0.27, 9, "kb_sack", tie="kb_red", sides=26, squash=(1.0, 0.9))
    with sub((-0.135, S0, -0.18), yaw=20):                     # one spud got away
        ball3("Spud", (0, 0.03, 0), 0.034, "kb_sack", 12, squash=0.95, rings=6)
        for (x, z) in ((0.012, -0.018), (-0.014, 0.006), (0.008, 0.016)):
            sweep_tube("Sprout", [(x, 0.052, z), (x * 1.5, 0.078, z * 1.4), (x * 1.2, 0.095, z * 1.9)], 0.0042, "kb_fat", 5, r1=0.002)
    P0 = (-0.96, S0 - 0.001, -0.03)
    revolve("StockPot", [(0.0, 0.0), (0.0, 0.158), (0.008, 0.166), (0.27, 0.166), (0.274, 0.173), (0.281, 0.173), (0.284, 0.166), (0.28, 0.16), (0.2, 0.158), (0.2, 0.0)], P0, "y", "kb_st", 32)
    for s in (-1, 1):
        sweep_tube("PotEar", smooth_path([(P0[0] + s * 0.163, S0 + 0.225, P0[2] - 0.045), (P0[0] + s * 0.2, S0 + 0.228, P0[2] - 0.04), (P0[0] + s * 0.206, S0 + 0.228, P0[2]), (P0[0] + s * 0.2, S0 + 0.228, P0[2] + 0.04), (P0[0] + s * 0.163, S0 + 0.225, P0[2] + 0.045)], 2), 0.0072, "kb_lt", 7)
    with sub((P0[0] + 0.02, S0 + 0.2935, P0[2] - 0.005), roll=7, pitch=-3):      # its lid, dented and askew
        revolve("PotLid", [(-0.003, 0.0), (-0.003, 0.178), (0.006, 0.178), (0.012, 0.165), (0.024, 0.1), (0.03, 0.0)], (0, 0, 0), "y", "kb_st", 30)
        sweep_tube("LidGrip", [(-0.032, 0.022, 0), (-0.028, 0.052, 0), (0.028, 0.052, 0), (0.032, 0.022, 0)], 0.0062, "kb_lt", 7)

    # --- the cold well: a flange, three pans, three things that were food ----------------------------------------------
    frame_ring("WellFlange", rrect(wx0 - 0.016, wx1 + 0.016, wz0 - 0.016, wz1 + 0.016, 0.028, 4), lambda u, v, w: (u, T + w, v), -0.002, 0.0075, 0.022, "kb_st", grip=0.0)
    pw = (wx1 - wx0 - 0.02) / 3
    for k, (fill, mk) in enumerate(((0.035, "kb_red"), (0.055, "kb_yel"), (0.028, "kb_moss"))):
        a, b = wx0 + 0.01 + k * pw, wx0 + 0.01 + (k + 1) * pw
        rr = lambda i: rrect(a + i, b - i, wz0 + 0.01 + i, wz1 - 0.01 - i, max(0.012, 0.028 - i * 0.3), 3)
        ys = ((-0.0, T - 0.012), (-0.0, T + 0.0135), (0.004, T + 0.016), (0.011, T + 0.016), (0.014, T + 0.012), (0.018, T - 0.075))
        up(obj_from("WellPan", skin([[(x, y, z) for (x, z) in rr(i)] for (i, y) in ys], closed=True), ["kb_lt"], sharp=45))
        y = T - fill
        seed = 3 + k
        lump = lambda x, z: 0.011 * N3((x * 22, seed, z * 22), 1.0, seed)
        R_ = [[(x, y - 0.006, z) for (x, z) in rr(0.0165)]]
        for q_ in (0.0, 0.3, 0.6, 0.85):
            cx, cz_ = (a + b) / 2, (wz0 + wz1) / 2
            R_.append([(cx + (x - cx) * (1 - q_), y + (lump(x * (1 - q_), z * (1 - q_)) if q_ else 0.0) + 0.006 * q_, cz_ + (z - cz_) * (1 - q_)) for (x, z) in rr(0.0165)])
        loft_rings("OldFood", R_, mk, sharp=75)
    with sub((-1.105, T - 0.03, -0.05), pitch=-38, yaw=10):    # a spoon standing in the green one
        tb("ServeSpoon", (0, 0.0, 0), (0, 0.2, 0), 0.0055, "kb_lt", 8)
        ball3("SpoonEnd", (0, 0.2, 0), 0.009, "kb_black", 10, rings=5)

    # --- the board: a cleaver, and all that is left of the fish ---------------------------------------------------------
    with sub((-0.36, T, -0.1), yaw=7):
        loft_rings("ChopBoard", [[(x, y, z) for (x, z) in rrect(-0.23 + i, 0.23 - i, -0.135 + i, 0.135 - i, 0.022, 3)] for (y, i) in ((-0.001, 0.003), (0.004, 0.0), (0.022, 0.0), (0.026, 0.004))], "kb_board", sharp=45)
        B = 0.026
        with sub((0.12, B + 0.072, 0.0), roll=9, yaw=14):      # cleaver: its edge is in the wood
            slab("Cleaver", [(-0.075, -0.083), (0.07, -0.083), (0.07, -0.005), (0.062, 0.016), (-0.083, 0.016)], lambda u, v, w: (w, v, u), -0.0034, 0.0034, "kb_lt")
            tb("CleaverHole", (-0.0095, -0.006, 0.048), (0.0095, -0.006, 0.048), 0.0075, "kb_black", 10)
            loft_rings("CleaverGrip", [[(x, 0.0 + y, z) for (x, y) in rrect(-0.0105 * k, 0.0105 * k, -0.0155 * k, 0.0155 * k, 0.007 * k, 2)] for (z, k) in ((-0.07, 0.85), (-0.1, 0.95), (-0.165, 1.0), (-0.195, 1.15), (-0.201, 0.85))], "kb_wood", sharp=50)
        with sub((-0.07, B, 0.0), yaw=12):                     # the fish
            sweep_tube("FishSpine", [(0.08, 0.009, 0), (0.0, 0.0105, 0.006), (-0.09, 0.009, 0.0)], 0.0046, "kb_white", 6, r1=0.0032)
            for k in range(6):
                x, w_ = 0.05 - k * 0.023, 0.044 - k * 0.005
                sweep_tube("FishRib", [(x - 0.012, 0.004, -w_), (x, 0.0115, 0.004), (x - 0.012, 0.004, w_ + 0.004)], 0.0032, "kb_white", 4)
            loft_rings("FishHead", [[(x, 0.0105 + y * k, z * k) for (y, z) in ((-0.0105, 0.0), (-0.008, 0.028), (0.004, 0.033), (0.0125, 0.0), (0.004, -0.033), (-0.008, -0.028))] for (x, k) in ((0.07, 0.95), (0.085, 1.0), (0.115, 0.75), (0.135, 0.3))], "kb_st", sharp=60)
            tb("FishEye", (0.1, 0.014, -0.015), (0.1, 0.0255, -0.017), 0.0065, "kb_black", 10)
            loft_rings("FishTail", [[(x, 0.009 + y, z * k) for (y, z) in ((-0.004, -0.01), (-0.004, 0.01), (0.004, 0.01), (0.004, -0.01))] for (x, k) in ((-0.084, 0.5), (-0.105, 1.8), (-0.128, 3.4))], "kb_st", sharp=50)

    # --- behind it: plates, squeeze bottles, and the bell in front ----------------------------------------------------
    prof = [(0.0, 0.0), (0.0, 0.06)]
    for k in range(5):
        prof += [(0.011 * k + 0.012, 0.1), (0.011 * k + 0.0165, 0.1), (0.011 * k + 0.0165, 0.093)]
    prof += [(0.058, 0.064), (0.056, 0.0)]
    revolve("PlateStack", prof, (0.2, T - 0.001, 0.175), "y", "kb_white", 24)
    for (x, z, mk) in ((0.03, 0.235, "kb_red"), (-0.05, 0.215, "kb_yel")):
        revolve("Squeezer", [(0.0, 0.0), (0.0, 0.029), (0.1, 0.029), (0.112, 0.026), (0.115, 0.0285), (0.127, 0.0285), (0.13, 0.015), (0.172, 0.0045), (0.172, 0.0)], (x, T - 0.001, z), "y", mk, 16)
    c = (0.17, T - 0.001, -0.24)
    revolve("BellFoot", [(0.0, 0.0), (0.0, 0.043), (0.006, 0.043), (0.01, 0.036), (0.012, 0.0)], c, "y", "kb_black", 22)
    revolve("Bell", [(0.0165, 0.0), (0.0165, 0.04), (0.02, 0.0415), (0.033, 0.036), (0.046, 0.023), (0.052, 0.0)], c, "y", "kb_brass", 24)
    revolve("BellButton", [(0.05, 0.0), (0.05, 0.005), (0.06, 0.005), (0.061, 0.009), (0.066, 0.008), (0.067, 0.0)], c, "y", "kb_lt", 12)
    tb("BellStem", (c[0], T + 0.008, c[2]), (c[0], T + 0.02, c[2]), 0.012, "kb_lt", 10)

    for o in [o for o in S["coll"].objects if o.type == "MESH"]:      # the undersides nobody can see
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        gone = [f for f in bm.faces if b2g(f.normal).y < -0.95 and any(-0.0035 < b2g(f.calc_center_median()).y - y < 0.0012 for y in (T, G, S0, 0.0))]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    colbox(0, -1.3, 1.3, 0.0, 0.94, -0.35, 0.35)
