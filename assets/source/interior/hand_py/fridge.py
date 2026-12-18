# fridge: a round-shouldered 1950s refrigerator from the flats upstairs, sea-green enamel gone chalky.
# One big door hangs open a hand's width on a lit, half-emptied inside (the bulb in its cage still
# burns); the freezer box behind it is furred with frost. 0.8 x 1.8 x 0.7 m, front to -z.
COLORS.update(roles({"fr_paint": "patina", "fr_fade": "patina_lt", "fr_in": "white", "fr_gask": "rubber", "fr_ch": "steel_lt", "fr_dk": "gunmetal", "fr_wire": "steel",
                     "fr_ice": "trim_white", "fr_mold": "moss", "fr_red": "red_dk", "fr_yel": "amber", "fr_paper": "paper", "fr_ink": "black", "fr_milk": "paper", "fr_blue": "navy",
                     "fr_grn": "green_deep", "fr_tin": "steel_dk", "fr_tape": "wall_mustard", "fr_gold": "brass", "fr_pizza": "cardboard"}))


def fridge():
    at()
    W, H, R = 0.385, 1.79, 0.15
    Y0 = 0.085

    def out(ins, y0=Y0, top=H, r=R):
        return rrect(-W + ins, W - ins, y0 + ins, top - ins, max(0.02, r - ins), 9, rb=0.03)

    def wear_(o, seed, low=0.1):
        densify(o, 0.1)
        ok = ["fr_paint", "fr_fade"]
        rise = lambda p: 0.11 + 0.12 * N3(p, 5, seed) - (p.y - low)
        chip = lambda p: 1.1 * N3(p, 6, seed + 2) + 0.4 * N3(p, 17, seed) - 0.62
        paint_rules(o, [("fr_fade", lambda p, n: p.y - 1.5 + 0.3 * N3(p, 3, seed + 6), ["fr_paint"]),
                        ("stain", lambda p, n: max(rise(p) + 0.03, chip(p) + 0.1), ok), ("rust", lambda p, n: max(rise(p), chip(p)), ok + ["stain"])])
        return o
    # --- the cabinet: one pressed shell, its front rolled in round the opening, the inside its own liner ---------
    f0, b0 = -0.235, 0.335
    rings = []
    for (z, ins) in ((-0.03, 0.062), (f0 + 0.012, 0.05), (f0, 0.042), (f0 - 0.002, 0.02), (f0 + 0.004, 0.006), (f0 + 0.016, 0.0), (0.0, 0.0), (b0 - 0.05, 0.0), (b0 - 0.014, 0.006), (b0 - 0.003, 0.02), (b0, 0.05)):
        rings.append([(x, y, z) for (x, y) in out(ins)])
    bm = skin(rings, closed=True, cap1=True)
    wear_(obj_from("Cabinet", bm, ["fr_paint"], sharp=46), 4)
    lin_ = [[(x, y, z) for (x, y) in out(i)] for (z, i) in ((f0 + 0.004, 0.049), (f0 + 0.02, 0.055), (0.2, 0.062), (0.262, 0.075), (0.275, 0.11))]
    bm = skin(lin_, closed=True, cap1=True)
    flip = [f for f in bm.faces if f.calc_center_median().xz.length > 0 and f.normal.dot(V3((0, 0.94, 0.0)) - f.calc_center_median()) < 0]
    bmesh.ops.reverse_faces(bm, faces=flip)      # it is seen from inside
    o = obj_from("Liner", bm, ["fr_in"], sharp=50)
    densify(o, 0.07)
    paint_rules(o, [("fr_mold", lambda p, n: 0.09 + 0.12 * N3(p, 6, 3) - (p.y - 0.15) - 0.3 * max(0, 0.05 - p.z), ["fr_in"]), ("stain", lambda p, n: 0.5 * N3(p, 7, 8) - 0.27 - 0.2 * p.y + 0.12, ["fr_in"])])
    # feet, kick grille, the dark under it
    rb("Under", -0.33, 0.33, 0.03, 0.12, -0.2, 0.3, 0.01, "fr_dk")
    for (x, z) in ((-0.3, -0.16), (0.3, -0.16), (-0.3, 0.26), (0.3, 0.26)):
        revolve("Foot", [(0, 0), (0.0, 0.03), (0.006, 0.032), (0.018, 0.026), (0.022, 0.012), (0.05, 0.012), (0.05, 0)], (x, 0, z), "y", "fr_dk", 18)
    for k in range(5):
        rb("Grille", -0.31, 0.31, 0.03 + k * 0.0115, 0.0355 + k * 0.0115, -0.214, -0.196, 0.002, "fr_tin")
    # --- inside ------------------------------------------------------------------------------------------------
    # the freezer box under the top, its little door half open, furred with frost
    zf = -0.16
    fz = rrect(-0.27, 0.27, 1.36, 1.645, 0.04, 5)
    ring = [[(x * k, 1.5 + (y - 1.5) * k, z) for (x, y) in fz] for (z, k) in ((0.1, 0.9), (zf, 0.94), (zf - 0.004, 0.98), (zf + 0.006, 1.0), (0.268, 1.0))]
    obj_from("IceBox", skin(ring, closed=True, cap0=True), ["fr_wire"], sharp=45)
    ic = lambda p, i, k: (p[0] * (1 + 0.22 * N3(p, 9, 2)), p[1] + 0.02 * N3(p, 14, 5), p[2] + 0.03 * N3(p, 12, 7))
    for (x, y, rx, ry) in ((-0.12, 1.395, 0.13, 0.034), (0.13, 1.4, 0.1, 0.04), (0.02, 1.6, 0.2, 0.03)):
        revolve("Frost", [(-1, 0), (-0.8, 0.6), (-0.3, 0.95), (0.1, 1), (0.6, 0.8), (0.92, 0.4), (1, 0)], (0, 0, 0), "y", "fr_ice", 22,
                deform=lambda p, i, k, c=(x, y, rx, ry): (c[0] + p[0] * c[2] * (1 + 0.2 * N3(p, 2.1, 3)), c[1] + p[1] * c[3] * (1 + 0.35 * N3(p, 2.6, 5)), -0.075 + p[2] * 0.07), sharp=60)
    with sub((0, 1.348, zf - 0.006), pitch=-32):
        slab("IceDoor", rrect(-0.25, 0.25, 0.004, 0.262, 0.035, 5), lambda u, v, w: (u, v, -w), 0.0, 0.014, "fr_ch")
        for y in (0.07, 0.12, 0.17):
            slab("IceRib", rrect(-0.19, 0.19, y, y + 0.014, 0.0065, 3), lambda u, v, w: (u, v, -w), 0.012, 0.021, "fr_wire")
        tb("IceKnob", (0, 0.225, -0.013), (0, 0.225, -0.036), 0.016, "fr_red", 18, r1=0.02)
    for s in (-1, 1):
        tb("IceHinge", (s * 0.2 - 0.03, 1.35, zf - 0.008), (s * 0.2 + 0.03, 1.35, zf - 0.008), 0.0075, "fr_tin", 12)
    # the bulb: a real one in its socket on the right wall, behind a wire guard
    bx_, by_, bz_ = 0.318, 1.2, 0.02
    tb("BulbPlate", (bx_ + 0.012, by_, bz_), (bx_ - 0.009, by_, bz_), 0.036, "fr_tin", 24)
    tb("BulbSocket", (bx_, by_, bz_), (bx_ - 0.028, by_, bz_), 0.016, "fr_gask", 20)
    revolve("Bulb", [(0.026, 0.0), (0.026, 0.011), (0.036, 0.0125), (0.05, 0.02), (0.064, 0.0245), (0.078, 0.022), (0.087, 0.012), (0.09, 0.0)], (bx_, by_, bz_), "x", "lamp_glow", 20,
            deform=lambda p, i, k: (2 * bx_ - p[0], p[1], p[2]))
    for q in range(4):
        a = math.pi / 4 * (2 * q + 1)
        cy, cz = 0.033 * math.sin(a), 0.033 * math.cos(a)
        sweep_tube("BulbGuard", [(bx_ - 0.002, by_ + cy, bz_ + cz), (bx_ - 0.06, by_ + cy, bz_ + cz), (bx_ - 0.095, by_ + cy * 0.6, bz_ + cz * 0.6), (bx_ - 0.104, by_, bz_)], 0.0022, "fr_wire", 6)
    # two wire shelves; the lower one has dropped at one corner
    for (y, tilt) in ((1.02, 0.0), (0.62, -5.5)):
        with sub((0.0, y, 0.02), roll=tilt):
            hw = 0.318 if not tilt else 0.314
            sweep_tube("ShelfRim", [(x, 0, z) for (x, z) in rrect(-hw, hw, -0.19, 0.235, 0.02, 3)], 0.0055, "fr_wire", 8, closed=True)
            for k in range(15):
                x = -hw + (k + 1) * 2 * hw / 16
                tb("ShelfWire", (x, 0.0, -0.19), (x, 0.0, 0.235), 0.0027, "fr_wire", 6)
            tb("ShelfBar", (-hw, -0.006, 0.02), (hw, -0.006, 0.02), 0.004, "fr_wire", 6)
    for (y, s, z) in ((1.013, -1, -0.12), (1.013, -1, 0.18), (1.013, 1, -0.12), (1.013, 1, 0.18), (0.585, 1, -0.12), (0.585, 1, 0.18), (0.643, -1, -0.12), (0.643, -1, 0.18), (0.613, 1, 0.02)):
        tb("ShelfPeg", (s * 0.336, y - 0.006, z), (s * 0.3, y - 0.006, z), 0.009, "fr_tin", 12)
    # crisper drawer at the bottom, pulled out a little
    dz = -0.02
    bm = skin([[(x * k, y, dz + z * k2) for (x, z) in rrect(-0.29, 0.29, -0.17, 0.21, 0.03, 4)] for (y, k, k2) in ((0.185, 0.93, 0.93), (0.172, 0.9, 0.9), (0.167, 0.88, 0.88))][::-1] +
              [[(x * k, y, dz + z * k) for (x, z) in rrect(-0.29, 0.29, -0.17, 0.21, 0.03, 4)] for (y, k) in ((0.3, 1.0), (0.345, 1.015), (0.35, 1.0), (0.335, 0.975), (0.195, 0.92))], closed=True, cap0=True, cap1=True)
    obj_from("Crisper", bm, ["fr_wire"], sharp=45)
    for (x, z, r, mk, sd) in ((-0.15, -0.06, 0.06, "fr_mold", 2), (0.0, -0.02, 0.07, "fr_grn", 5), (0.15, -0.05, 0.055, "fr_mold", 9), (0.12, 0.09, 0.06, "stain", 4), (-0.1, 0.1, 0.06, "fr_grn", 7)):
        ball3("Veg", (x, 0.245 + r * 0.5, z), r, mk, sides=16, squash=0.85, ribs=5, rib=0.12)
    # food: a milk bottle, a pizza box, jars, a tin with its lid up, something under a cloth of mould
    def jar(x, y, z, r, h, mk, lid, fill=0.7):
        revolve("Jar", [(0, 0), (0, r * 0.9), (r * 0.12, r), (h * fill, r)], (x, y, z), "y", mk, 20)
        revolve("JarTop", [(h * fill - 0.002, r * 0.985), (h * fill, r), (h * 0.86, r), (h * 0.93, r * 0.82), (h * 0.96, r * 0.82), (h * 0.96, 0)], (x, y, z), "y", "fr_paper", 20)
        revolve("JarLid", [(h * 0.94, 0), (h * 0.94, r * 0.9), (h * 0.95, r * 0.92), (h * 1.06, r * 0.92), (h * 1.08, r * 0.86), (h * 1.08, 0)], (x, y, z), "y", lid, 20)
    ys = 1.0262
    revolve("MilkBottle", [(0, 0), (0, 0.037), (0.006, 0.041), (0.13, 0.041), (0.16, 0.034), (0.19, 0.02), (0.215, 0.0175), (0.222, 0.0215), (0.23, 0.0215), (0.23, 0.0)], (-0.22, ys, -0.08), "y", "fr_milk", 24)
    revolve("MilkCap", [(0.2285, 0), (0.2285, 0.023), (0.231, 0.0245), (0.237, 0.0245), (0.239, 0)], (-0.22, ys, -0.08), "y", "fr_blue", 20)
    jar(-0.11, ys, 0.05, 0.042, 0.12, "fr_red", "fr_gold")
    jar(0.0, ys, -0.06, 0.036, 0.1, "fr_yel", "fr_tin", 0.5)
    jar(0.1, ys, 0.09, 0.045, 0.14, "fr_mold", "fr_gold", 0.8)
    with sub((0.0, 0.6262, 0.0), roll=-5.5):
        with sub((-0.06, 0.0, 0.02), yaw=7):
            rb("PizzaBox", -0.17, 0.17, 0.0005, 0.028, -0.17, 0.17, 0.003, "fr_pizza")
            rb("PizzaLid", -0.173, 0.173, 0.034, 0.043, -0.173, 0.173, 0.003, "fr_pizza")
            rb("PizzaSide", -0.163, 0.163, 0.012, 0.0365, -0.163, 0.163, 0.0, "fr_ink")
        o = revolve("MoldBowl", [(0, 0), (0, 0.035), (0.006, 0.04), (0.04, 0.07), (0.06, 0.078), (0.06, 0.073), (0.045, 0.06), (0.045, 0)], (0.205, 0.0005, -0.05), "y", "fr_blue", 28)
        revolve("Mold", [(0.044, 0.066), (0.058, 0.072), (0.085, 0.055), (0.1, 0.03), (0.104, 0)], (0.205, 0.0005, -0.05), "y", "fr_mold", 24, deform=lambda p, i, k: (p[0] + 0.012 * N3(p, 40, 1), p[1] + 0.02 * N3(p, 38, 4), p[2] + 0.012 * N3(p, 40, 8)), sharp=70)
    # --- the door, hung on the right, open enough to look in --------------------------------------------------
    # frame: hinge line at the front right edge; u runs from the hinge (0) to the latch (-0.77)
    A = 11.0
    with sub((W - 0.004, 0.0, f0 - 0.012), yaw=-A):
        dw = 2 * W - 0.006
        DO = lambda ins: [(x - dw / 2 + 0.0, y) for (x, y) in rrect(-dw / 2 + ins, dw / 2 - ins, Y0 + 0.012 + ins, H - 0.004 - ins, max(0.02, R - ins), 9, rb=0.03)]
        dish = lambda x, y: 0.018 * (1 - min(1.0, abs((x + dw / 2) / (dw / 2))) ** 2.4) * (1 - min(1.0, abs((y - 0.94) / 0.85)) ** 4)
        rr = []
        for (z, ins) in ((-0.002, 0.03), (0.0, 0.006), (-0.006, 0.0), (-0.028, 0.0), (-0.044, 0.006), (-0.054, 0.02), (-0.06, 0.045), (-0.064, 0.09), (-0.066, 0.15), (-0.067, 0.24)):
            rr.append([(x, y, z - (dish(x, y) if z < -0.05 else 0)) for (x, y) in DO(ins)])
        o = loft_rings("Door", rr, "fr_paint", sharp=42)
        with world():
            wear_(o, 9, 0.12)
        # the inner panel: a white pressed tray with two shelves of its own, and the rubber round it
        frame_ring("DoorGasket", DO(0.016), lambda u, v, w: (u, v, w), -0.001, 0.0125, 0.026, "fr_gask", grip=0.005)
        o = loft_rings("DoorLiner", [[(x, y, z) for (x, y) in DO(i)] for (z, i) in ((-0.004, 0.044), (0.016, 0.047), (0.03, 0.056), (0.034, 0.07), (0.03, 0.085), (0.016, 0.095), (0.014, 0.11))], "fr_in", sharp=48)
        for (y, h) in ((0.4, 0.08), (0.8, 0.07), (1.2, 0.07)):
            rb("DoorShelf", -dw + 0.115, -0.115, y, y + 0.012, 0.008, 0.088, 0.004, "fr_in")
            sweep_tube("DoorRail", [(-dw + 0.118, y + h, 0.012), (-dw + 0.118, y + h, 0.07), (-dw + 0.135, y + h, 0.084), (-0.135, y + h, 0.084), (-0.118, y + h, 0.07), (-0.118, y + h, 0.012)], 0.0048, "fr_wire", 10)
            for x in (-dw + 0.2, -dw / 2, -0.2):
                tb("DoorPost", (x, y + 0.006, 0.084), (x, y + h, 0.084), 0.0035, "fr_wire", 8)
        for (x, y, r, h, mk) in ((-0.2, 0.412, 0.033, 0.22, "fr_grn"), (-0.29, 0.412, 0.031, 0.2, "fr_grn"), (-0.52, 0.412, 0.034, 0.16, "fr_red"), (-0.6, 0.812, 0.027, 0.13, "fr_yel")):
            revolve("DoorBottle", [(0.0, 0), (0, r * 0.9), (0.006, r), (h * 0.55, r), (h * 0.68, r * 0.8), (h * 0.8, r * 0.38), (h * 0.95, r * 0.36), (h * 0.96, r * 0.46), (h, r * 0.46), (h, 0)], (x, y, 0.047), "y", mk, 20)
        with sub((-0.36, 1.212, 0.047), yaw=12):      # eggs in half a carton
            rb("EggBox", -0.11, 0.11, 0.0, 0.03, -0.024, 0.024, 0.006, "fr_paper")
            for x in (-0.08, -0.027, 0.08):
                revolve("Egg", [(0, 0), (0.004, 0.014), (0.018, 0.0195), (0.037, 0.016), (0.047, 0.008), (0.049, 0)], (x, 0.022, 0), "y", "fr_pizza", 16)
        # the long chrome latch handle, with its backplate, and the maker's script
        ZF = lambda x, y: -0.067 - dish(x, y)
        hx = -dw + 0.085
        for (y, dy) in ((1.22, 1), (0.93, -1)):
            revolve("HandleBoss", [(0.02, 0), (0.02, 0.027), (0.0, 0.03), (-0.012, 0.03), (-0.02, 0.022), (-0.022, 0)], (hx, y, -0.066), "z", "fr_ch", 26)
        sec = [(-0.016, 0.0), (-0.0125, -0.01), (0, -0.015), (0.0125, -0.01), (0.016, 0), (0.0125, 0.007), (0, 0.0095), (-0.0125, 0.007)]
        pts = [(0.895, -0.074, 0.4), (0.905, -0.084, 0.8), (0.93, -0.098, 1.0), (0.98, -0.113, 1.0), (1.075, -0.12, 1.1), (1.17, -0.113, 1.0), (1.22, -0.098, 1.0), (1.245, -0.084, 0.8), (1.255, -0.074, 0.4)]
        o = loft_rings("Handle", [[(hx + a * k, y, z + b * k) for (a, b) in sec] for (y, z, k) in pts], "fr_ch", sharp=50)
        text_on("Badge", "Frostwell", 0.072, lambda u, v, w: (-dw / 2 - u, 1.43 + v + 0.1 * u, ZF(-dw / 2 - u, 1.43) - w), 0.008, "fr_ch", bold=0.02, L=0.04)
        slab("BadgeLine", [(-0.17, -0.006), (0.16, -0.003), (0.16, 0.003), (-0.17, 0.0)], lambda u, v, w: (-dw / 2 - u, 1.375 + v + 0.1 * u, ZF(-dw / 2 - u, 1.375) - w), -0.004, 0.008, "fr_ch")
        # what the family left on it: a drawing, a note, magnets
        xf = _XF[0]
        Q = lambda p: tuple(xf[0] @ Vector(p) + xf[1])      # inside world(): into the door's frame by hand

        def sheet(nm, cx, cy, hw, hh, rot, mk, curl=0.0):
            c, s = math.cos(rot), math.sin(rot)

            def place(u, v, w):
                x, y = cx - (u * c - v * s), cy + (u * s + v * c)
                return (x, y, ZF(x, y) - w - curl * max(0.0, (-v / hh + u / hw) / 2 - 0.35) ** 2)
            with world():
                lay(slab(nm, rrect(-hw, hw, -hh, hh, 0.002, 1), lambda u, v, w: (u, v, w), -0.002, 0.0065, mk), lambda u, v, w: Q(place(u, v, w)), 0.03)
            return place
        pl = sheet("Drawing", -0.3, 0.86, 0.1, 0.13, 0.08, "fr_paper", 0.05)

        def ink(nm, poly, mk, w0=0.006, w1=0.0128):
            a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
            with world():
                lay(slab(nm, poly if a > 0 else poly[::-1], lambda u, v, w: (u, v, w), w0, w1, mk), lambda u, v, w: Q(pl(u, v, w)), 0.03)
        ink("House", [(-0.07, -0.06), (0.0, -0.06), (0.0, 0.01), (-0.07, 0.01)], "fr_red")
        ink("HouseRoof", [(-0.082, 0.017), (0.012, 0.017), (-0.035, 0.06)], "fr_ink")
        ink("Sun", [(0.062 + 0.02 * math.cos(t * math.pi / 8), 0.09 + 0.02 * math.sin(t * math.pi / 8)) for t in range(16)], "fr_yel")
        ink("Grass", [(-0.085, -0.09), (0.085, -0.086), (0.084, -0.072), (0.04, -0.066), (0.0, -0.073), (-0.05, -0.067), (-0.086, -0.074)], "fr_grn")
        for (x, h, mk) in ((0.03, 0.06, "fr_blue"), (0.062, 0.04, "fr_red")):
            ink("Kid", [(x - 0.009, -0.06), (x + 0.009, -0.06), (x + 0.004, -0.06 + h)], mk)
            ink("KidHead", [(x + 0.0095 * math.cos(t * math.pi / 6), -0.05 + h + 0.0095 * math.sin(t * math.pi / 6)) for t in range(12)], "fr_ink")
        nt = sheet("Note", -0.47, 0.66, 0.07, 0.05, -0.12, "fr_tape", 0.03)
        text_on("NoteText", "SOMETHING", 0.019, lambda u, v, w: nt(u, v + 0.016, w + 0.0062), 0.0025, "fr_ink", L=0.03)
        text_on("NoteText", "MOVED", 0.026, lambda u, v, w: nt(u, v - 0.018, w + 0.0062), 0.0025, "fr_ink", bold=0.02, L=0.03)
        for (x, y, mk) in ((-0.31, 0.975, "fr_red"), (-0.465, 0.7, "fr_blue"), (-0.2, 0.6, "fr_yel"), (-0.16, 1.1, "fr_grn")):
            revolve("Magnet", [(0.004, 0), (0.004, 0.016), (-0.005, 0.017), (-0.014, 0.014), (-0.0175, 0.006), (-0.018, 0)], (x, y, ZF(x, y) - 0.003), "z", mk, 18)
    for y in (0.2, 1.62):       # the hinges, wrapped over the corner
        tb("HingePin", (W + 0.003, y, f0 - 0.014), (W + 0.003, y + 0.09, f0 - 0.014), 0.0105, "fr_ch", 18)
        rb("HingeLeaf", W - 0.005, W + 0.0062, y + 0.008, y + 0.082, f0 - 0.012, f0 + 0.055, 0.002, "fr_ch")
        for dy in (0.025, 0.065):
            tb("HingeScrew", (W + 0.004, y + dy, f0 + 0.035), (W + 0.0085, y + dy, f0 + 0.035), 0.0055, "fr_dk", 10)
    colbox(0, -0.4, 0.4, 0.0, 1.8, -0.35, 0.35)
