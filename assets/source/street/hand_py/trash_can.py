# trash_can: a town litter bin, a pressed-steel basket with scale-shaped holes cut right through,
# between hoops on three feet, a stepped rain hood on four posts. Kicked in on one side, the door at
# the back sprung open on its hinge, the last bag slumped inside. Walk-through, 0.6 x 1.0 x 0.6 m,
# the plate towards the road (-z).
COLORS.update(roles({"tc_paint": "green_deep", "tc_fade": "green_dk", "tc_in": "iron", "tc_liner": "black", "tc_bag": "trim_charcoal", "tc_iron": "iron", "tc_plate": "paper", "tc_ink": "green_deep",
                     "tc_can": "red_dk", "tc_can2": "steel_lt", "tc_cup": "paper", "tc_news": "stone", "tc_gum": "stone_dk"}))


def tc_dent(p):
    """The kick: pressed in low on the right front, the hoops bent with the sheet."""
    q = Vector(p)
    d = Vector((0.62, 0.0, -0.78))
    s = max(0.0, (q.x * d.x + q.z * d.z) / 0.26 - 0.55) / 0.45
    k = 0.075 * math.exp(-((q.y - 0.36) / 0.15) ** 2) * min(1.0, s) ** 1.4
    return tuple(q - d * k)


def tc_in(p, r):
    """What stands inside (radius r) gives way to the same kick, and a little more."""
    k = 0.25 / r
    d = Vector(tc_dent((p[0] * k, p[1], p[2] * k))) - Vector((p[0] * k, p[1], p[2] * k))
    return tuple(Vector(p) + d * 1.12)


def trash_can():
    at()
    R = 0.248
    cyl = lambda u, v, w: tc_dent(((R + w) * math.sin(u / R), v, -(R + w) * math.cos(u / R)))
    # --- the basket: one sheet, holes like fish scales cut through it -----------------------------------
    half = math.pi * R - 0.112    # the door's opening at the back
    pitch, rows = 0.0725, 10
    n = int(2 * (half - 0.03) / pitch)
    pitch = 2 * (half - 0.03) / n

    def scale(cu, cv, r):
        top = [(cu + r * math.cos(math.radians(a)), cv + r * math.sin(math.radians(a))) for a in range(0, 181, 30)]
        return top + [(cu - r * 0.62, cv - r * 0.55), (cu, cv - r * 1.12), (cu + r * 0.62, cv - r * 0.55)]
    holes = []
    for j in range(rows):
        for i in range(n - (j % 2)):
            cu = -half + 0.03 + pitch * (i + 0.5 + 0.5 * (j % 2))
            cv = 0.185 + 0.0555 * j
            if abs(cu) < 0.118 and 0.46 < cv < 0.69:
                continue    # behind the plate the sheet is whole
            holes.append(scale(cu, cv, 0.0245))
    flat = []
    for k in range(57):
        flat.append((-half + 2 * half * k / 56, 0.085))
    out = flat + [(u, 0.782) for (u, v) in reversed(flat)]
    o = plate("Basket", out, holes, lambda u, v, w: (u, v, w), -0.003, 0.003, "tc_paint", sharp=44)
    lay(o, cyl, 0.05)
    wornout = lambda p, k: 1.2 * N3(p, 6, 3) + 0.45 * N3(p, 17, 8) - 0.5 + k + 0.75 * max(0.0, 1 - (p.y - 0.09) / 0.13) + 0.9 * max(0.0, 1 - (Vector(p) - Vector((0.13, 0.36, -0.15))).length / 0.1)

    def rustier(o, L=0.05, k=0.0):
        densify(o, L)
        paint_rules(o, [("stain", lambda p, n: wornout(p, 0.1 + k), ["tc_paint", "tc_fade"]), ("rust", lambda p, n: wornout(p, -0.03 + k), ["tc_paint", "tc_fade", "stain"])])
    paint_rules(o, [("stain", lambda p, n: wornout(p, 0.1), ["tc_paint"]), ("rust", lambda p, n: wornout(p, -0.03), ["tc_paint", "stain"])])
    # --- hoops, floor, feet ------------------------------------------------------------------------------
    def ring(base, prof, sides=64, mk="tc_paint"):
        o = hoop(base, prof, (0, 0, 0), "y", mk, sides, deform=lambda p, i, k: tc_dent(p))
        rustier(o)
        return o
    band = lambda y0, y1, r0=R - 0.006, r1=R + 0.013, c=0.004: [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)]
    ring("HoopLow", band(0.066, 0.104))
    ring("HoopMid", band(0.444, 0.468, R + 0.001, R + 0.012))
    ring("HoopPlate", band(0.694, 0.716, R + 0.001, R + 0.012))
    ring("Rim", [(0.766, R - 0.016), (0.766, R + 0.012), (0.772, R + 0.018), (0.79, R + 0.02), (0.801, R + 0.015), (0.805, R + 0.005), (0.801, R - 0.008), (0.79, R - 0.016)])
    revolve("Floor", [(0.07, 0.0), (0.07, R - 0.004), (0.084, R - 0.004), (0.084, 0.0)], (0, 0, 0), "y", "tc_iron", 48)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        x, z = 0.205 * math.cos(a), 0.205 * math.sin(a)
        revolve("Foot", [(0.0, 0.0), (0.0, 0.034), (0.006, 0.036), (0.012, 0.03), (0.016, 0.015), (0.072, 0.015), (0.072, 0.0)], (x, 0, z), "y", "rust" if k == 1 else "tc_iron", 24)
        tb("FootBolt", (x * 1.1, 0.008, z * 1.1), (x * 1.1, 0.017, z * 1.1), 0.006, "rust", 6)
    # --- the liner, really open, with the last bag in it ---------------------------------------------------
    hoop("Liner", [(0.084, 0.205)] + [(y, 0.2085) for y in (0.17, 0.24, 0.3, 0.35, 0.4, 0.46, 0.54)] + [(0.69, 0.212), (0.7, 0.218), (0.704, 0.214), (0.7, 0.206), (0.69, 0.204)] + [(y, 0.2) for y in (0.54, 0.46, 0.4, 0.35, 0.3, 0.24, 0.17)] + [(0.094, 0.197)], (0, 0, 0), "y", "tc_liner", 40,
         deform=lambda p, i, k: tc_in(p, 0.212))
    sag = lambda p, i, k: tc_in((p[0] * (1 + 0.11 * N3(p, 9, 2)), p[1] + 0.05 * N3((p[0], 0, p[2]), 10, 5), p[2] * (1 + 0.11 * N3(p, 9, 7))), 0.175)
    revolve("BagIn", [(0.1, 0.0), (0.1, 0.15), (0.2, 0.168), (0.4, 0.165), (0.5, 0.155), (0.56, 0.125), (0.585, 0.07), (0.6, 0.035), (0.63, 0.022), (0.655, 0.045), (0.675, 0.06), (0.665, 0.02), (0.66, 0.0)], (0, 0, 0), "y", "tc_bag", 40, deform=sag, sharp=70)
    # --- posts and hood ------------------------------------------------------------------------------------
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        with sub((0, 0, 0), yaw=math.degrees(a)):
            o = rb("Post", -0.013, 0.013, 0.7, 0.93, R + 0.0028, R + 0.0255, 0.003, "tc_paint")
            for y in (0.735, 0.79):
                tb("Rivet", (0, y, R + 0.008), (0, y, R + 0.0295 + (0.007 if y > 0.76 else 0)), 0.0065, "tc_iron", 12, r1=0.004)
    ring("HoodBand", [(0.895, R - 0.012), (0.895, R + 0.009), (0.9, R + 0.013), (0.934, R + 0.013), (0.934, R - 0.012)])
    hood = [(0.905, 0.276), (0.903, 0.293), (0.908, 0.299), (0.93, 0.299), (0.938, 0.294), (0.944, 0.28), (0.953, 0.215), (0.956, 0.21), (0.965, 0.205), (0.973, 0.185), (0.979, 0.13), (0.981, 0.126), (0.99, 0.12), (0.996, 0.1), (0.999, 0.05), (1.0, 0.0)]
    bent = lambda p, i, k: (p[0], p[1] - 0.02 * max(0.0, (p[0] * -0.5 + p[2] * 0.86) / 0.3 - 0.55) ** 1.5 * (1 + 0.6 * N3(p, 11, 4)), p[2])
    o = revolve("Hood", [(0.93, 0.0), (0.93, 0.27)] + hood, (0, 0, 0), "y", "tc_paint", 72, deform=bent, sharp=40)
    densify(o, 0.045)
    paint_rules(o, [("tc_fade", lambda p, n: n.y - 0.62 + 0.9 * N3(p, 5, 9) - 0.15, ["tc_paint"]), ("stain", lambda p, n: wornout(p, -0.02) if n.y > -0.5 else -1, ["tc_paint", "tc_fade"]), ("rust", lambda p, n: wornout(p, -0.14) if n.y > -0.5 else -1, ["tc_paint", "tc_fade", "stain"]),
                    ("tc_plate", lambda p, n: max(0.016 - math.hypot(p.x - 0.1, p.z + 0.05), 0.01 - math.hypot(p.x - 0.14, p.z + 0.085), 0.011 - math.hypot(p.x + 0.07, p.z - 0.12)) + 0.006 * N3(p, 60, 1) if n.y > 0.5 else -1, ["tc_paint", "tc_fade", "stain", "rust"])])
    revolve("AshCone", [(0.935, 0.16), (0.9, 0.12), (0.875, 0.05), (0.87, 0.0)], (0, 0, 0), "y", "tc_iron", 40)
    # --- the plate ------------------------------------------------------------------------------------------
    pl = lambda u, v, w: cyl(u, v, w + 0.003)
    pln = dense_rrect(-0.1, 0.1, 0.494, 0.668, 0.014, 4, ku=8, kv=5)
    with world():
        o = lay(slab("Plate", pln, lambda u, v, w: (u, v, w), 0.0028, 0.0115, "tc_plate"), pl)
    wp = lambda p, k: N3(p, 14, 12) + 0.4 * N3(p, 33, 2) - 0.34 + k + 0.22 * max(0.0, 1 - min(math.hypot(abs(p.x) - 0.088, p.y - y) for y in (0.506, 0.656)) / 0.03)
    paint_rules(o, [("stain", lambda p, n: wp(p, 0.07), ["tc_plate"]), ("rust", lambda p, n: wp(p, -0.03), ["tc_plate", "stain"])])
    for (s, y, sz, b) in (("KEEP", 0.634, 0.026, 0.02), ("THE VALLEY", 0.601, 0.017, 0.012), ("CLEAN", 0.567, 0.026, 0.02), ("IT'S WATCHING", 0.538, 0.0115, 0.004)):
        text_on("PlateText", s, sz, lambda u, v, w, y=y: pl(-u, y + v, w + 0.011), 0.0026, "tc_ink", bold=b, L=0.02)
    slab("PlateEye", [(0.035 * math.cos(t), 0.514 + 0.009 * math.sin(t)) for t in [2 * math.pi * i / 20 for i in range(20)]], pl, 0.0107, 0.014, "tc_ink")
    slab("PlateEyeBall", [(0.0065 * math.cos(t), 0.514 + 0.0065 * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]], pl, 0.0135, 0.017, "tc_plate")
    for (u, v) in ((-0.088, 0.506), (0.088, 0.506), (-0.088, 0.656), (0.088, 0.656)):
        tb("PlateScrew", pl(u, v, 0.003), pl(u, v, 0.015), 0.005, "rust", 10)
    # --- the door at the back, ajar -------------------------------------------------------------------------
    a0 = math.pi - 0.112 / R
    hx, hz = R * math.sin(a0), -R * math.cos(a0)      # the hinge line
    for s in (-1, 1):
        rb("DoorPost", s * hx - 0.011, s * hx + 0.011, 0.09, 0.78, hz - 0.011, hz + 0.011, 0.003, "tc_paint")
    with sub((hx, 0, hz + 0.012), yaw=26):
        dw = 0.222
        arc = lambda u, v, w: (-u, v, 0.028 * (1 - ((u - dw / 2) / (dw / 2)) ** 2) + w)
        dh = [scale(0.034 + 0.0725 * (i + 0.5 * (j % 2)), 0.185 + 0.0555 * j, 0.0235) for j in range(rows) for i in range(3 - (j % 2))]
        dout = [(0.008 + (dw - 0.012) * k / 8, 0.115) for k in range(9)] + [(0.008 + (dw - 0.012) * k / 8, 0.755) for k in range(8, -1, -1)]
        fr = _XF[0]
        with world():
            o = lay(plate("Door", dout, [[(u + 0.006, v) for (u, v) in h] for h in dh], lambda u, v, w: (u, v, w), -0.003, 0.003, "tc_paint", sharp=44),
                    lambda u, v, w: tuple(fr[0] @ Vector(arc(u, v, w)) + fr[1]), 0.06)
        rustier(o, 0.06)
        for y in (0.23, 0.6):
            tb("HingePin", (0, y - 0.035, 0.002), (0, y + 0.035, 0.002), 0.009, "tc_iron", 14)
            slab("HingeLeaf", rrect(0.0, 0.05, y - 0.022, y + 0.022, 0.005, 3), arc, 0.0028, 0.015, "tc_iron")
        slab("Latch", rrect(dw - 0.05, dw - 0.008, 0.42, 0.47, 0.008, 4), arc, 0.0005, 0.014, "tc_iron")
        tb("LatchKey", arc(dw - 0.029, 0.445, 0.01), arc(dw - 0.029, 0.445, 0.02), 0.008, "rust", 12)
    # --- what missed it --------------------------------------------------------------------------------------
    def can(c, yaw, mk, crush):
        at(c, yaw=yaw)
        revolve("Can", [(-0.056, 0.0), (-0.056, 0.02), (-0.058, 0.024), (-0.05, 0.031), (0.046, 0.031), (0.056, 0.025), (0.058, 0.025), (0.055, 0.022), (0.053, 0.0)], (0, 0.03, 0), "x", mk, 28,
                deform=lambda p, i, k: (p[0], 0.03 + (p[1] - 0.03) * (1 - crush * math.exp(-(p[0] / 0.025) ** 2)) if p[1] > 0.03 else p[1], p[2]))
        at()
    can((0.215, 0.0, -0.19), 35, "tc_can", 0.55)
    can((-0.23, 0.0, 0.14), -70, "tc_can2", 0.0)
    at((-0.2, 0.0, -0.2), yaw=15)      # a paper cup on its side
    hoop("Cup", [(0.0, 0.026), (0.0, 0.03), (0.095, 0.0405), (0.098, 0.043), (0.101, 0.0405), (0.098, 0.0385), (0.004, 0.026)], (0, 0.0435, 0), "x", "tc_cup", 28)
    tb("CupBase", (0.003, 0.0435, 0), (0.007, 0.0435, 0), 0.0275, "tc_cup", 28)
    at()
    ball = [(0.0, 0.0), (0.0, 0.03), (0.02, 0.047), (0.045, 0.05), (0.07, 0.035), (0.082, 0.0)]
    revolve("PaperBall", ball, (0.07, 0.0, 0.265), "y", "tc_news", 14, deform=lambda p, i, k: (0.07 + (p[0] - 0.07) * (0.8 + 0.5 * N3(p, 45, 1)), p[1] * (0.95 + 0.4 * N3(p, 40, 3)), 0.265 + (p[2] - 0.265) * (0.8 + 0.5 * N3(p, 45, 6))), sharp=15)
    weeds((0.215, 0.0, 0.08), 8, 0.14, 5012)
    weeds((-0.225, 0.0, -0.05), 7, 0.11, 5013)
