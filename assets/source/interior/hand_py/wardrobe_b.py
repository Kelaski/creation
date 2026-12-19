# wardrobe_b: a motel room's built-in from 1962. Teak laminate, two sliding doors with a starburst print;
# the front one has jumped its track and leans against the case with a fist hole in it. Behind: bare wire
# hangers, the ironing board, a room safe somebody opened. 1.6 x 2.0 x 0.6 m, front to -z.
# The tools are wardrobe.py's.
exec(open(ROOT + "assets/source/interior/hand_py/wardrobe.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"wb_teak": "copper", "wb_gr": "trim_brown", "wb_in": "wall_cream", "wb_door": "patina", "wb_band": "wall_cream", "wb_star": "orange", "wb_star2": "maroon", "wb_chip": "cardboard", "wb_chip2": "wood_dk", "wb_al": "steel_lt",
                     "wb_dk": "gunmetal", "wb_black": "black", "wb_brass": "brass", "wb_safe": "steel_dk", "wb_paper": "paper", "wb_red": "red_dk", "wb_ib": "sky", "wb_ib2": "navy", "wb_leg": "steel", "wb_bl": "maroon", "wb_bl2": "amber", "wb_pil": "white",
                     "wb_grime": "stone_dk"}))


def wb_star(u, v, r, n=8, rot=0.0, wa=0.135):
    """An atomic starburst: n long thin points, short ones between."""
    P_ = []
    for i in range(n * 2):
        a = rot + math.pi * i / n
        R_ = r if i % 2 == 0 else r * 0.55
        b = a + math.pi / n / 2
        P_ += [(u + R_ * math.cos(a), v + R_ * math.sin(a)), (u + r * wa * 1.6 * math.cos(b), v + r * wa * 1.6 * math.sin(b))]
    return P_


def wb_circle(u, v, r, n=20):
    return [(u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def wardrobe_b():
    at()
    W, ZF, ZB = 0.785, -0.268, 0.29
    hull_case(W, 0.075, 1.985, ZF, ZB, 0.034, "wb_teak", "wb_in", r=0.006)
    rb("Plinth", -0.75, 0.75, 0.0, 0.08, -0.22, 0.28, 0.0, "wb_dk")
    for s in (-1, 1):       # laminate sheets on the sides, grain running up
        sh = grain(-0.255, 0.265, 0.1, 1.96, 11, 5 + s, "wb_gr", 0.005) + rust_blob(-0.26, 0.085, 0.05, 0.05, 8 + s, out="wb_chip2", mid="wb_chip") + [("wb_chip", blob(-0.262, 1.2, 0.012, 0.06, 4 + s))]
        drawn("SideSheet", [(-0.262, 0.082), (0.282, 0.082), (0.282, 1.978), (-0.262, 1.978)], lambda u, v, w: (s * (W + w), v, u), -0.001, 0.0065, "wb_teak", shapes=sh, b=0.002)
    cup = [("wb_grime", wb_circle(-0.3, 0.05, 0.05)), ("wb_teak", wb_circle(-0.3, 0.05, 0.042))]
    drawn("TopSheet", [(-0.778, -0.26), (0.778, -0.26), (0.778, 0.282), (-0.778, 0.282)], lambda u, v, w: (u, 1.985 + w, v), -0.001, 0.0065, "wb_teak", shapes=grain(-0.25, 0.27, -0.75, 0.75, 9, 12, "wb_gr", 0.005, flat=True) + cup, b=0.002)
    # --- the two tracks
    for (y0, y1) in ((0.108, 0.13), (1.93, 1.952)):
        for z in (-0.262, -0.232, -0.202):
            rb("Track", -0.752, 0.752, y0, y1, z - 0.002, z + 0.002, 0.0, "wb_al")
        yb = y0 if y0 < 1 else y1 - 0.007
        rb("TrackBed", -0.752, 0.752, yb, yb + 0.007, -0.262, -0.202, 0.0, "wb_al")

    def art(side):
        """The doors' print: a cream band of starbursts, a big one over it."""
        L = [("wb_band", [(-0.39, 0.0), (0.39, 0.0), (0.39, 0.2), (-0.39, 0.2)])]
        for (u, v, r, k, rot) in ((-0.2, 0.1, 0.085, "wb_star", 0.2), (0.0, 0.1, 0.06, "wb_star2", 0.0), (0.2, 0.1, 0.085, "wb_star", 0.5), (0.1 * side, 0.52, 0.2, "wb_star", 0.1), (-0.17 * side, 0.36, 0.09, "wb_band", 0.3), (-0.2 * side, 0.72, 0.07, "wb_band", 0.0)):
            L.append((k, wb_star(u, v, r, rot=rot)))
            if r > 0.1:
                L += [("wb_band", wb_circle(u, v, 0.035)), ("wb_star2", wb_circle(u, v, 0.018, 12))]
        return [(k, [(u, v + 0.95) for (u, v) in o]) for (k, o) in L]

    def door(pl, side, hole, extra):
        drawn("Door", rrect(-0.385, 0.385, 0.0, 1.785, 0.003, 1), pl, 0.0, 0.022, "wb_door", holes=hole, shapes=art(side) + extra, b=0.003, back=True, edge="wb_teak")
        for v in (0.005, 1.78):      # aluminum edge strips
            drawn("DoorStrip", [(-0.3918, v - 0.0125), (0.3918, v - 0.0125), (0.3918, v + 0.0125), (-0.3918, v + 0.0125)], pl, 0.018, 0.0295, "wb_al", b=0.003)
        pu = 0.31 * side
        ring = [[pl(pu + r * math.cos(a), 0.86 + r * math.sin(a), w) for a in [2 * math.pi * i / 18 for i in range(18)]] for (r, w) in ((0.043, 0.02), (0.043, 0.0305), (0.038, 0.033), (0.032, 0.032), (0.028, 0.0292))]
        bands("FingerPull", ring, ["wb_brass"] * 3 + ["wb_dk"], cap=(True, True), sharp=50)

    # the back door, where it belongs
    back = lambda u, v, w: (0.366 - u, 0.138 + v, -0.206 - w)
    door(back, -1, (), rust_blob(-0.38, 0.02, 0.03, 0.04, 3, out="wb_chip2", mid="wb_chip"))
    # the front door: off its track, its foot on the floor, its head against the case
    fist = blob(0.06, 0.62, 0.075, 0.062, 5, 13, 0.3)
    crack = [(0.1, 0.65), (0.2, 0.7), (0.26, 0.69), (0.32, 0.735), (0.255, 0.704), (0.2, 0.712), (0.1, 0.67)]
    crack2 = [(0.02, 0.58), (-0.06, 0.5), (-0.07, 0.43), (-0.13, 0.38), (-0.08, 0.43), (-0.07, 0.505), (0.0, 0.6)]
    with sub((0.2, 0.0355, -0.341), roll=-4.0, pitch=1.6):
        lean = lambda u, v, w: (-u, v, -w)
        door(lean, 1, [fist], [("wb_chip2", blob(0.06, 0.62, 0.1, 0.083, 5, 13, 0.3)), ("wb_chip", crack), ("wb_chip", crack2), ("wb_chip2", blob(-0.37, 0.03, 0.075, 0.1, 9)), ("wb_chip", blob(-0.375, 0.02, 0.06, 0.075, 9))])
        for i in range(5):      # hollow core: its cardboard ribs show in the hole
            u = -0.005 + i * 0.033
            rb("Core", -u - 0.0015, -u + 0.0015, 0.53, 0.71, -0.015, -0.001, 0.0, "wb_chip")
        for u in (-0.3, 0.3):      # its two rollers, still on their brackets
            rb("Roller", -u - 0.02, -u + 0.02, 1.765, 1.81, -0.0005, 0.0078, 0.0, "wb_al")
            tb("RollerWheel", (-u, 1.807, 0.0072), (-u, 1.807, 0.019), 0.015, "wb_black", 10)
    # --- inside
    rb("HatShelf", -0.752, 0.752, 1.62, 1.638, -0.13, 0.277, 0.0, "wb_in")
    tb("Rail", (-0.752, 1.545, 0.02), (0.752, 1.545, 0.02), 0.0125, "wb_al", 10)
    for (x, yaw, w, dr) in ((-0.34, 82, 0.19, 0.1), (-0.41, 97, 0.195, 0.105), (-0.485, 70, 0.19, 0.15)):
        wire_hanger((x, 1.56, 0.02), yaw, 0.0, w, "wb_al", 0.0034, dr)
    garment((-0.59, 1.475, 0.02), 97, "wb_star", h=0.62, w=0.175, d=0.05, strips=((0.3, 0.02, "wb_paper"), (0.4, 0.02, "wb_star2"), (0.5, 0.02, "wb_paper")), seed=4, sleeve=0.24, flare=1.05, n=16, hook=False)       # a shirt somebody left
    wire_hanger((-0.59, 1.56, 0.02), 97, 0.0, 0.15, "wb_al", 0.0034, 0.05)
    with sub((-0.25, 0.1125, -0.1), yaw=20):       # one on the floor
        with sub((0, 0, 0), pitch=-90):
            wire_hanger((0, 0, 0), 0, 0, 0.19, "wb_al", 0.0034)
    for (k, mk) in enumerate(("wb_bl", "wb_bl2", "wb_bl")):       # the spare blanket, folded, and a pillow
        y = 1.637 + k * 0.043
        loft_rings("Blanket", [[(-0.5 + x * q + 0.006 * k, yy, 0.05 + z * q) for (x, z) in dense_rrect(-0.2, 0.2, -0.16, 0.16, 0.03, 2, 3, 2)] for (yy, q) in ((y, 0.94), (y + 0.01, 1.0), (y + 0.034, 1.0), (y + 0.044, 0.94))], mk, sharp=70)
    pillow("Pillow", (-0.5, 0.05), 0.2, 0.14, 0.085, 5, lambda x, z: 1.767, "wb_pil", 3, nu=10, nv=7)
    # the ironing board, stood on its tail against the back
    with sub((-0.36, 0.11, 0.185), roll=3.5, pitch=-3):
        o_ = [(-0.15, 0.0), (0.15, 0.0), (0.155, 0.6), (0.145, 0.85), (0.115, 1.05), (0.07, 1.2), (0.03, 1.25), (-0.03, 1.25), (-0.07, 1.2), (-0.115, 1.05), (-0.145, 0.85), (-0.155, 0.6)]
        st = [("wb_ib2", [(-0.2 + i * 0.07, -0.02), (-0.18 + i * 0.07, -0.02), (-0.18 + i * 0.07, 1.3), (-0.2 + i * 0.07, 1.3)]) for i in range(6)]
        burn = ("wb_chip2", [(-0.045, 0.72), (0.045, 0.72), (0.05, 0.8), (0.03, 0.87), (0.0, 0.91), (-0.03, 0.87), (-0.05, 0.8)])
        drawn("IronBoard", o_, lambda u, v, w: (-u, v, -w), -0.012, 0.016, "wb_ib", shapes=st + [burn], b=0.008, back=True)
        for s in (-1, 1):
            tb("IronLeg", (s * 0.05, 0.1, 0.021), (-s * 0.08, 1.0, 0.021 + 0.012 * s), 0.009, "wb_leg", 6)
        for y in (0.1, 1.0):
            tb("IronLeg", (-0.12, y, 0.02), (0.12, y, 0.02), 0.009, "wb_leg", 6)
    # the safe, opened and empty
    X0, X1, SY, SZ = -0.735, -0.42, 0.1085, -0.14
    ring = lambda i, z: [(x, y, z) for (x, y) in rrect(X0 + i, X1 - i, SY + i, SY + 0.3 - i, 0.014, 2)]
    bands("Safe", [ring(0.004, 0.11), ring(0, 0.105), ring(0, SZ + 0.005), ring(0.005, SZ), ring(0.024, SZ), ring(0.027, SZ + 0.004), ring(0.027, 0.07)], ["wb_safe"] * 5 + ["wb_black"], sharp=40)
    with sub((X0 + 0.006, SY, SZ - 0.004), yaw=22):
        pl = lambda u, v, w: (0.29 - u, v, -w)
        drawn("SafeDoor", rrect(0.0, 0.287, 0.02, 0.28, 0.01, 3), pl, 0.0, 0.026, "wb_safe", b=0.005, back=True)
        tb("SafeDial", pl(0.11, 0.17, 0.024), pl(0.11, 0.17, 0.042), 0.034, "wb_al", 16)
        tb("SafeDial", pl(0.11, 0.17, 0.04), pl(0.11, 0.17, 0.056), 0.02, "wb_black", 12)
        tb("SafeLever", pl(0.11, 0.085, 0.024), pl(0.11, 0.085, 0.05), 0.009, "wb_al", 8)
        sweep_tube("SafeLever", [pl(0.11, 0.085, 0.046), pl(0.145, 0.083, 0.049), pl(0.175, 0.07, 0.047)], 0.0075, "wb_al", 6)
    # --- the notice and the room's key
    nt = lambda u, v, w: back(u + 0.13, v + 1.27, w + 0.022)
    drawn("Notice", rrect(-0.1, 0.1, -0.075, 0.075, 0.002, 1), nt, 0.0, 0.0066, "wb_paper", b=0.0005)
    for (t, v, z, k) in (("HANGERS ARE", 0.035, 0.022, "wb_black"), ("COUNTED", 0.0, 0.031, "wb_red"), ("DAILY", -0.038, 0.022, "wb_black")):
        text_mesh("NoticeText", t, z, lambda u, vv, w: nt(u, v + vv, 0.0062 + w), 0.0066, k, bold=0.015, res=1)
    with sub((-0.768, 1.5, ZF - 0.004)):       # a key on its diamond tag, on a nail in the case's edge
        tb("Nail", (0, 0, 0.01), (0, 0, -0.016), 0.0035, "wb_al", 6)
        sweep_tube("KeyRing", [(0.014 * math.sin(a), -0.011 + 0.014 * math.cos(a), -0.009) for a in [2 * math.pi * i / 12 for i in range(12)]], 0.0022, "wb_al", 4, closed=True)
        with sub((0.0, -0.022, -0.009), roll=5):
            tg = lambda u, v, w: (-u, v, -w)
            drawn("KeyTag", [(-0.034, -0.052), (0.0, -0.125), (0.034, -0.052), (0.008, 0.0), (-0.008, 0.0)], tg, -0.003, 0.004, "wb_red", b=0.0015, back=True)
            text_mesh("TagText", "7", 0.045, lambda u, v, w: tg(u, v - 0.056, 0.0035 + w), 0.0066, "wb_paper", bold=0.02, res=2)
    colbox(0, -0.8, 0.8, 0.0, 2.0, -0.3, 0.3)
