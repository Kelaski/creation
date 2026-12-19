# bookcase_b: the flats over the laundromat. A thrift-shop bookcase in mint over somebody's older pink, one
# shelf done in yellow when the mint ran out, wallpaper for a back, a scalloped rail: paperbacks, records, a
# plant that gave up, a china cat, a lamp that is not lit. 1.5 x 1.8 x 0.6 m, front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/bookcase.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"bb_pt": "patina", "bb_old": "wall_terracotta", "bb_wood": "wood", "bb_ye": "amber", "bb_wp": "wall_cream", "bb_wp2": "wall_terracotta", "bb_fl": "red_dk", "bb_leaf": "green_dk", "bb_dust": "patina_lt", "bb_yd": "wall_mustard",
                     "bb_p1": "red_dk", "bb_p2": "orange", "bb_p3": "sky", "bb_p4": "purple", "bb_p5": "wall_mustard", "bb_p6": "denim", "bb_p7": "pink", "bb_p8": "green_dk", "bb_p9": "white", "bb_p10": "teal", "bb_p11": "maroon", "bb_p12": "black",
                     "bb_cat": "white", "bb_cat2": "gunmetal", "bb_nose": "wall_terracotta", "bb_eye": "leaf_lt", "bb_gold": "brass", "bb_lamp": "wall_terracotta", "bb_lamp2": "maroon", "bb_shade": "wall_mustard", "bb_shin": "stone_dk", "bb_bulb": "stone", "bb_cord": "trim_brown",
                     "bb_pot": "orange", "bb_soil": "soil", "bb_stalk": "dirt", "bb_dead": "caramel", "bb_vinyl": "iron", "bb_paper": "paper"}))


def bb_chip(u, v, ru, rv, seed):
    """Mint knocked off: the old pink, and the wood where it went deeper."""
    a = blob(u, v, ru, rv, seed, 13, 0.28)
    return [("bb_old", a), ("bb_wood", [(u + (x - u) * 0.72, v + (y - v) * 0.74) for (x, y) in a])]


def bookcase_b():
    at()
    W, ZF, ZB = 0.728, -0.268, 0.287
    for x in (-0.665, 0.665):
        for z in (-0.212, 0.225):
            revolve("TurnedFoot", [(0.0, 0.0), (0.0, 0.02), (0.006, 0.025), (0.022, 0.024), (0.034, 0.02), (0.04, 0.031), (0.058, 0.042), (0.08, 0.046), (0.092, 0.04), (0.104, 0.04), (0.104, 0.0)], (x, 0, z), "y", "bb_pt", 18 if z < 0 else 10, sharp=50)
    hull_case(W, 0.1, 1.772, ZF, ZB, 0.034, "bb_pt", "bb_pt", r=0.006)
    ring = lambda o, y: [(x, y, z) for (x, z) in rrect(-W - o, W + o, ZF - o, ZB, 0.012, 3, 0.012)]
    bands("TopBoard", [ring(0.002, 1.768), ring(0.016, 1.768), ring(0.022, 1.774), ring(0.022, 1.789), ring(0.016, 1.796), ring(0.008, 1.797)], ["bb_pt"] * 5, sharp=35)
    for s in (-1, 1):
        pl = lambda u, v, w, s=s: (s * (W + w), v, u)
        ch = bb_chip(ZF + 0.012, 0.95, 0.022, 0.09, 4 + s) + bb_chip(0.12, 0.135, 0.08, 0.03, 9 + s) + bb_chip(-0.05, 1.72, 0.05, 0.025, 12 + s)
        st = [("bb_old", quad(-0.16, -0.152, 0.22, 1.64)), ("bb_old", quad(0.172, 0.18, 0.22, 1.64)), ("bb_old", quad(-0.152, 0.172, 0.22, 0.228)), ("bb_old", quad(-0.152, 0.172, 1.632, 1.64))]       # a painted line
        drawn("SidePanel", quad(ZF + 0.007, ZB - 0.003, 0.107, 1.762), pl, -0.001, 0.0064, "bb_pt", shapes=st + ch, b=0.003)
    f = FR(ZF)
    for s in (-1, 1):
        a, b = sorted((s * 0.7275, s * 0.689))
        sh = bb_chip(s * 0.725, 0.62 if s > 0 else 1.22, 0.018, 0.06, 21 + s) + bb_chip(s * 0.692, 0.33 if s > 0 else 0.5, 0.014, 0.035, 25 + s) + bb_chip(s * 0.71, 0.11, 0.03, 0.03, 28 + s)
        drawn("Stile", quad(a, b, 0.104, 1.767), f, -0.001, 0.0075, "bb_pt", shapes=sh, b=0.003)
    # scalloped rail at the top, its sister at the foot
    e = 0.688
    q = [(e, 1.765), (-e, 1.765)] + [(-e + 2 * e * i / 54, 1.722 - 0.026 * abs(math.sin(math.pi * 9 * i / 54))) for i in range(55)]
    drawn("ScallopRail", q, f, -0.012, 0.0115, "bb_pt", holes=[circ(-e + 2 * e * (i + 0.5) / 9, 1.734, 0.008, n=10)[::-1] for i in range(9)], shapes=bb_chip(-0.25, 1.704, 0.05, 0.012, 40), b=0.003)
    q = [(e, 0.13), (-e, 0.13)] + [(-e + 2 * e * i / 42, 0.075 + 0.022 * (1 - abs(math.sin(math.pi * 7 * i / 42)))) for i in range(43)]
    drawn("ScallopRail", q, f, -0.012, 0.0115, "bb_pt", shapes=bb_chip(0.32, 0.085, 0.05, 0.012, 38), b=0.003)
    # wallpaper
    wp = [("bb_wp2", quad(-0.66 + 0.11 * i, -0.645 + 0.11 * i, 0.12, 1.75)) for i in range(13)]
    for i in range(12):
        for j in range(10):
            u, v = -0.5975 + 0.11 * i, 0.2 + 0.165 * j + (0.0825 if i % 2 else 0)
            if v < 1.72:
                wp += [("bb_leaf", [(u - 0.016, v - 0.018), (u, v - 0.012), (u + 0.016, v - 0.018), (u, v - 0.004)]), ("bb_fl", circ(u, v + 0.004, 0.0105, n=6))]
    drawn("Wallpaper", quad(-0.6935, 0.6935, 0.11, 1.755), FR(0.2665), -0.004, 0.0, "bb_wp", shapes=wp, b=0.001)
    for i in range(5):
        u0 = -0.72 + 0.288 * i
        drawn("RearPlank", quad(u0 + 0.002, u0 + 0.286, 0.115, 1.755), lambda u, v, w: (u, v, ZB + w), -0.002, 0.0065, "bb_wood", b=0.003)
    # --- boards ---------------------------------------------------------------------------------------------------------
    T = (0.148, 0.505, 0.85, 1.172, 1.475)
    for i, y in enumerate(T):
        bk_board(y, 0, "bb_ye" if i == 2 else "bb_pt", X=0.694, zf=-0.255, t=0.028, gk=None)
    for s in (-0.5, 0.36):                                      # the yellow ran
        with sub((-s, T[2], -0.255)):
            loft_rings("PaintDrip", [[(a * 0.006 * q, y, b) for (a, b) in ((-1, 0.002), (-0.6, -0.0062), (0.6, -0.0062), (1, 0.002))] for (y, q) in ((-0.004, 1.5), (-0.03, 0.9), (-0.046, 1.2), (-0.054, 0.4))], "bb_ye", sharp=60)
    Z = -0.17
    P_ = dict
    ink = lambda k: {"bb_p5": "bb_p1", "bb_p9": "bb_p6", "bb_p3": "bb_p12", "bb_p2": "bb_p12", "bb_p7": "bb_p11", "bb_p10": "bb_p12"}.get(k, "bk_let")

    def pap(k, w, h, t=None, lean=0.0, skip=0.0, dz=0.0, two=None):
        return P_(w=w, h=h, d=0.12, mk="bb_p%d" % k, title=t, ink=ink("bb_p%d" % k), trim=((0.0, 0.13), (0.9, 1.0)) if two else (), tk="bb_p%d" % (two or 9), round_=0.0045, lean=lean, skip=skip, dz=dz, size=min(0.02, w * 0.58))
    # bottom: records
    rnd = random.Random(3)
    u = -0.672
    for i in range(27):
        th = 0.006 if i % 5 else 0.011
        a = 0.0 if i < 14 else 7.0
        if i == 14:
            u += 0.039
        k = "bb_p%d" % ((1, 9, 6, 12, 5, 11, 3, 8, 2, 9, 4, 12, 10, 7)[i % 14])
        with sub((-u, T[0], -0.16 + rnd.uniform(-0.006, 0.01)), roll=-a):
            rb("Record", -th, 0.0, 0.0005, 0.312 + rnd.uniform(-0.002, 0.002), 0.0, 0.312, 0.0, k)
        u += (th + 0.0014) / math.cos(math.radians(a))
    with sub((-0.04, T[0] + 0.0005, -0.205), yaw=5, pitch=13):          # this one faces out
        al = FR(0.0)
        sock = lambda c, s: [(c + s * x, y) for (x, y) in ((-0.028, 0.235), (0.026, 0.235), (0.028, 0.15), (0.05, 0.125), (0.085, 0.115), (0.094, 0.095), (0.08, 0.075), (0.03, 0.072), (-0.012, 0.09), (-0.03, 0.125))]
        art = [("bb_p3", quad(-0.145, 0.145, 0.012, 0.3)), ("bb_p6", [(-0.145, 0.012), (0.145, 0.012), (0.145, 0.06)] + [(0.145 - 0.29 * i / 12, 0.062 + 0.011 * math.sin(i * 1.7)) for i in range(1, 13)])]
        for (c, s) in ((-0.035, -1), (0.035, 1)):
            art += [("bb_p9", sock(c, s)), ("bb_p1", quad(*sorted((c - s * 0.0285, c + s * 0.0265)), 0.205, 0.222)), ("bb_p12", circ(c + s * 0.004, 0.17, 0.005, n=8)), ("bb_p12", circ(c + s * 0.02, 0.17, 0.005, n=8)), ("bb_p1", circ(c + s * 0.012, 0.148, 0.009, 0.005, n=8))]
        drawn("Album", quad(-0.156, 0.156, 0.0, 0.312), al, -0.006, 0.0, "bb_p9", shapes=art, b=0.001, back=True)
        text_mesh("AlbumText", "THE SOGGY", 0.024, lambda a, b, w: al(a, 0.27 + b, w), 0.0055, "bb_p11", 0.02, res=1)
        text_mesh("AlbumText", "SOCKS", 0.036, lambda a, b, w: al(a, 0.036 + b, w), 0.0062, "bk_let", 0.02, res=1)
    with sub((-0.235, T[0] + 0.0005, -0.1), pitch=10, yaw=-6):           # a disc out of its sleeve
        with sub((0, 0.151, 0)):
            revolve("Vinyl", [(0.002, 0), (0.002, 0.15), (-0.002, 0.15), (-0.002, 0.056), (-0.0055, 0.052), (-0.0055, 0.0)], (0, 0, 0), "z", "bb_vinyl", 32, sharp=30)
            revolve("VinylLabel", [(-0.0045, 0), (-0.0045, 0.05), (-0.0118, 0.049), (-0.0118, 0)], (0, 0, 0), "z", "bb_p2", 22)
            tb("VinylHole", (0, 0, 0), (0, 0, -0.0182), 0.005, "bb_vinyl", 8)
    with sub((-0.5, T[0], -0.08), yaw=7):                                # a crate of loose tapes
        for (a, b) in ((0.0, 0.05), (0.06, 0.11)):
            for s in (-1, 1):
                rb("TapeCrate", -0.15, 0.15, a, b, min(s * 0.11, s * 0.1), max(s * 0.11, s * 0.1), 0.0, "bb_wood")
                rb("TapeCrate", min(s * 0.15, s * 0.14), max(s * 0.15, s * 0.14), a, b, -0.1, 0.1, 0.0, "bb_wood")
        rb("TapeCrate", -0.14, 0.14, 0.0, 0.01, -0.1, 0.1, 0.0, "bb_wood")
        for i in range(14):
            with sub((0.125 - i * 0.0193, 0.0105, 0.0), roll=-3):
                k = ("bb_p9", "bb_p12", "bb_p5", "bb_p3", "bb_p1")[i % 5]
                rb("Tape", -0.0078, 0.0078, 0.0, 0.135 + 0.012 * (i % 4 == 2), -0.082, 0.03, 0.0, k)
        printed("CrateText", "MIXED FEELINGS", 0.022, lambda a, b, w: FR(-0.11)(a, 0.085 + b, w), "bk_let")
    # second: the cat among the paperbacks
    bk_row(-0.665, T[1], Z, [pap(1, 0.03, 0.19, "SPIN CYCLE"), pap(5, 0.024, 0.18, "LINT"), pap(6, 0.036, 0.19, "THE BIG SOAK", two=9), pap(2, 0.026, 0.178, "DRY HEAT"), pap(8, 0.032, 0.19, "ODD SOCK OUT"), pap(7, 0.022, 0.175, "FOLD ME"), pap(12, 0.034, 0.188, "STAINED", two=1), pap(9, 0.026, 0.18, "BLEACH!"),
                                pap(4, 0.03, 0.19, "TUMBLE", lean=14), pap(3, 0.022, 0.176, "RINSE", lean=14)])
    bk_stack(0.5, T[1], Z - 0.01, [(0.034, 0.19, 0.125, "bb_p11", "LOVE & LINT", 6, 0.0, P_(ink="bk_let", round_=0.0045, size=0.019)), (0.026, 0.18, 0.12, "bb_p10", "WET PAINT", -9, 0.01, P_(ink="bb_p12", round_=0.0045, size=0.015)), (0.03, 0.19, 0.12, "bb_p5", "HOT IRON", 3, -0.008, P_(ink="bb_p1", round_=0.0045, size=0.017)), (0.022, 0.178, 0.115, "bb_p6", "SUDS", 14, 0.0, P_(ink="bk_let", round_=0.0045, size=0.013))])
    with sub((-0.17, T[1], -0.11), yaw=-14):                             # a china cat that judges you
        K = 20
        sec = [(0.0, 0.056, 0.064, 0.012), (0.005, 0.062, 0.07, 0.012), (0.03, 0.066, 0.073, 0.012), (0.07, 0.06, 0.064, 0.01), (0.11, 0.048, 0.05, 0.006), (0.145, 0.037, 0.038, 0.0), (0.165, 0.033, 0.033, -0.004), (0.178, 0.039, 0.037, -0.008), (0.197, 0.047, 0.043, -0.01), (0.216, 0.046, 0.042, -0.01), (0.232, 0.036, 0.034, -0.009), (0.241, 0.02, 0.02, -0.008)]
        o = loft_rings("ChinaCat", [[(a * math.cos(t), y, c + b * math.sin(t)) for t in [2 * math.pi * i / K for i in range(K)]] for (y, a, b, c) in sec], "bb_cat", sharp=80)
        fr = _XF[0]
        g = lambda p: tuple(fr[0] @ Vector(p) + fr[1])
        densify(o, 0.03)
        spot = lambda c, r: (lambda p, n=None, c=Vector(g(c)), r=r: r * (1 + 0.25 * N3(p, 30, 2)) - (p - c).length)
        for (c, r) in (((-0.055, 0.06, 0.02), 0.042), ((0.035, 0.225, -0.03), 0.034), ((0.02, 0.02, 0.08), 0.045)):
            paint_rules(o, [("bb_cat2", spot(c, r), ["bb_cat"])])
        for s in (-1, 1):
            tip = 0.266 if s > 0 else 0.25
            ear = [(s * 0.043, 0.21), (s * 0.042, tip - 0.005), (s * 0.036, tip), (s * 0.008, 0.234)]
            loft_rings("CatEar", [[(x * k + s * 0.028 * (1 - k), 0.22 + (y - 0.22) * k, -0.01 + q) for (x, y) in ear] for (q, k) in ((-0.011, 0.75), (-0.006, 1.0), (0.005, 1.0), (0.01, 0.8))], "bb_cat2" if s > 0 else "bb_cat", sharp=50)
            with sub((s * 0.0175, 0.203, -0.0495), yaw=-s * 18, pitch=-4):
                drawn("CatEye", circ(0, 0, 0.0095, 0.0065, 12), FR(0.0), -0.006, 0.0025, "bb_eye", shapes=[("bb_cat2", circ(0, 0, 0.0025, 0.006, 8))], b=0.0006)
            loft_rings("CatPaw", [[(s * 0.026 + a * k, 0.012 + b * k * 0.9, z) for (a, b) in circ(0, 0, 0.0155, 0.013, 10)] for (z, k) in ((-0.03, 1.0), (-0.072, 1.0), (-0.079, 0.8), (-0.082, 0.3))], "bb_cat", sharp=70)
            sweep_tube("CatLeg", smooth_path([(s * 0.02, 0.105, -0.034), (s * 0.026, 0.06, -0.05), (s * 0.026, 0.015, -0.055)], 2), 0.0135, "bb_cat", 9)
        ball3("CatNose", (0, 0.1915, -0.053), 0.006, "bb_nose", 8, rings=4)
        sweep_tube("CatMouth", [(-0.011, 0.1825, -0.0505), (-0.005, 0.18, -0.0525), (0.0, 0.186, -0.0535), (0.005, 0.18, -0.0525), (0.011, 0.1825, -0.0505)], 0.0014, "bb_cat2", 4)
        hoop("CatCollar", [(0.152, 0.0345), (0.152, 0.0405), (0.163, 0.0395), (0.163, 0.0325)], (0, 0, -0.002), "y", "bb_gold", 20)
        ball3("CatBell", (0, 0.147, -0.043), 0.0085, "bb_gold", 10, rings=6)
        sweep_tube("CatTail", smooth_path([(0.03, 0.014, 0.07), (0.075, 0.013, 0.05), (0.083, 0.013, 0.0), (0.066, 0.013, -0.05), (0.048, 0.015, -0.074), (0.03, 0.017, -0.084)], 3), 0.0125, "bb_cat2", 9, r1=0.008)
    # third, the yellow one: the lamp, more paperbacks
    with sub((0.47, T[2], -0.07)):
        turned("LampBase", [(0.0, 0.052), (0.005, 0.056), (0.014, 0.054), (0.02, 0.034), (0.034, 0.04), (0.06, 0.055), (0.085, 0.055), (0.11, 0.036), (0.122, 0.02), (0.128, 0.02)], ["bb_gold", "bb_gold", "bb_gold", "bb_lamp", "bb_lamp", "bb_lamp2", "bb_lamp", "bb_lamp", "bb_gold"], 24, sharp=45)
        turned("LampNeck", [(0.12, 0.009), (0.15, 0.009), (0.152, 0.016), (0.172, 0.016), (0.175, 0.012)], ["bb_gold"] * 4, 14)
        turned("DeadBulb", [(0.17, 0.011), (0.182, 0.013), (0.2, 0.023), (0.214, 0.025), (0.228, 0.019), (0.235, 0.006)], ["bb_bulb"] * 5, 14, sharp=80)
        with sub((0, 0.2, 0), roll=11, pitch=-7):                          # its shade has slipped
            n = 40
            pl = lambda r, y, i, d=0.0: ((r + d) * math.cos(2 * math.pi * i / n), y, (r + d) * math.sin(2 * math.pi * i / n))
            zz = lambda i: 0.0028 if i % 2 else 0.0
            rg = [(0.102, -0.06, 0.0), (0.105, -0.06, 0.0), (0.105, -0.05, 0.0), (0.1, -0.05, 1.0), (0.056, 0.05, 1.0), (0.06, 0.05, 0.0), (0.06, 0.058, 0.0), (0.054, 0.058, 0.0), (0.052, 0.05, 0.0), (0.096, -0.052, 0.0), (0.102, -0.06, 0.0)]
            weld(bands("LampShade", [[pl(r, y, i, zz(i) * q) for i in range(n)] for (r, y, q) in rg], ["bb_lamp2", "bb_lamp2", "bb_lamp2", "bb_shade", "bb_lamp2", "bb_lamp2", "bb_lamp2", "bb_shin", "bb_shin", "bb_shin"], cap=(False, False), sharp=28))
            for i in range(3):
                a = 2 * math.pi * i / 3
                tb("ShadeWire", (0, 0.034, 0), (0.0555 * math.cos(a), 0.05, 0.0555 * math.sin(a)), 0.0022, "bb_gold", 5)
            turned("Finial", [(0.026, 0.006), (0.036, 0.009), (0.052, 0.003), (0.058, 0.007), (0.066, 0.002)], ["bb_gold"] * 4, 10)
    sweep_tube("LampCord", smooth_path([(0.42, T[2] + 0.01, -0.05), (0.38, T[2] + 0.0055, -0.09), (0.32, T[2] + 0.0055, -0.15), (0.29, T[2] + 0.0055, -0.225), (0.285, T[2] + 0.004, -0.258), (0.284, T[2] - 0.03, -0.268), (0.287, T[2] - 0.1, -0.265), (0.28, T[2] - 0.14, -0.262)], 3), 0.0042, "bb_cord", 6)
    with sub((0.28, T[2] - 0.14, -0.262), roll=6):                         # the plug hangs in the air
        turned("Plug", [(-0.034, 0.011), (-0.03, 0.0135), (-0.012, 0.0135), (0.0, 0.008), (0.006, 0.005)], ["bb_cord"] * 4, 12)
        for s in (-1, 1):
            rb("PlugPin", s * 0.0065 - 0.001, s * 0.0065 + 0.001, -0.052, -0.03, -0.003, 0.003, 0.0, "bb_gold")
    u = bk_row(-0.18, T[2], Z, [pap(4, 0.034, 0.19, "ROGUE WAVE", two=9), pap(9, 0.026, 0.18, "SHRUNK"), pap(1, 0.03, 0.188, "HER LAST DIME", two=5), pap(3, 0.024, 0.178, "FOAM"), pap(5, 0.034, 0.192, "COLD WATER"), pap(11, 0.028, 0.185, "QUARTERS"), pap(10, 0.022, 0.175, "DRIP"), pap(2, 0.03, 0.19, "ONE GLOVE")]
                 + [pap(6, 0.032, 0.188, "NO REFUNDS", lean=17), pap(7, 0.024, 0.178, "SOFTENER", lean=17), pap(12, 0.028, 0.188, "LOAD 13", lean=17)])
    bk_row(0.49, T[2], Z, [pap(8, 0.034, 0.19, "MOSS", two=5), pap(1, 0.022, 0.176, "ZIP"), pap(5, 0.03, 0.186, "BUTTONS"), pap(6, 0.026, 0.18, "HEMS"), pap(9, 0.03, 0.19, "STATIC", two=6)])
    # fourth: a row with the plant at its end
    bk_row(-0.665, T[3], Z, [pap(3, 0.03, 0.188, "HIGH TIDE", two=6), pap(11, 0.026, 0.18, "RUST"), pap(5, 0.034, 0.192, "PERMANENT PRESS"), pap(12, 0.024, 0.178, "INK"), pap(7, 0.03, 0.188, "BUBBLES"), pap(8, 0.026, 0.182, "DAMP"), pap(9, 0.03, 0.19, "SORTED", two=1), pap(2, 0.022, 0.176, "HUE"), pap(6, 0.034, 0.19, "THE LAST TOWEL"), pap(1, 0.028, 0.184, "CUFFS"), pap(10, 0.024, 0.178, "MINT"), pap(4, 0.03, 0.19, "AGITATOR"),
                                pap(5, 0.026, 0.18, "STARCH", lean=12), pap(3, 0.03, 0.188, "WRUNG", lean=12)])
    c = (-0.33, T[3], -0.09)
    with sub(c):
        turned("Saucer", [(0.0, 0.05), (0.003, 0.066), (0.012, 0.074), (0.014, 0.071), (0.0065, 0.05)], ["bb_pot"] * 4, 22)
        with sub((0, 0.007, 0)):
            turned("Pot", [(0.0, 0.048), (0.004, 0.05), (0.066, 0.061), (0.068, 0.067), (0.09, 0.07), (0.092, 0.067), (0.09, 0.061), (0.079, 0.059)], ["bb_pot"] * 7, 22)
            turned("PotSoil", [(0.07, 0.0595), (0.08, 0.057), (0.085, 0.03), (0.083, 0.001)], ["bb_soil"] * 3, 14)
    for k, (a, rch, h) in enumerate(((15, 0.075, 0.1), (80, 0.06, 0.13), (150, 0.085, 0.11), (215, 0.06, 0.145), (285, 0.09, 0.1), (330, 0.065, 0.08))):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        y0 = T[3] + 0.085
        Q = smooth_path([(c[0] + dx * 0.012, y0, c[2] + dz * 0.012), (c[0] + dx * rch * 0.3, y0 + h * 0.7, c[2] + dz * rch * 0.3), (c[0] + dx * rch * 0.75, y0 + h, c[2] + dz * rch * 0.75), (c[0] + dx * rch * 1.2, y0 + h * 0.7, c[2] + dz * rch * 1.2)], 3)
        sweep_tube("Stalk", Q, 0.0034, "bb_stalk", 5, r1=0.0018)
        leaf3("DeadLeaf", Q[-1], a, -70, 0.085, 0.034, ("bb_dead", "bb_stalk")[k % 2], droop=0.2, fold=0.5, n=4)
        leaf3("DeadLeaf", Q[5], a + 120, -45, 0.06, 0.028, ("bb_stalk", "bb_dead")[k % 2], droop=0.5, fold=0.5, n=4)
    for (x, z, a) in ((-0.21, -0.17, 40), (-0.45, -0.19, 200), (-0.5, -0.1, 100)):      # and what it dropped
        leaf3("DeadLeaf", (x, T[3] + 0.006, z), a, 14, 0.06, 0.028, "bb_dead", droop=0.25, fold=0.4, n=4)
    # top: big flat books, a clock that stopped, a jar of quarters, a radio
    y = T[4]
    e = bk_stack(-0.46, y, Z - 0.01, [(0.03, 0.29, 0.22, "bb_p6", "CLOUDS I HAVE KNOWN", 2, 0.0, P_(ink="bk_let", size=0.015, round_=0.005)), (0.036, 0.27, 0.21, "bb_p1", "SOAP: A HISTORY", -4, 0.0, P_(ink="bk_let", size=0.018, round_=0.005)), (0.026, 0.25, 0.2, "bb_p5", "RUGS", 6, 0.01, P_(ink="bb_p1", size=0.016, round_=0.005))])
    with sub((0.46, e, -0.08), yaw=-9):                                    # the alarm clock
        with sub((0, 0.062, 0)):
            revolve("Clock", [(0.03, 0), (0.03, 0.04), (0.022, 0.048), (-0.018, 0.048), (-0.026, 0.046), (-0.026, 0.041), (-0.018, 0.04)], (0, 0, 0), "z", "bb_p10", 24)
            drawn("ClockFace", circ(0, 0, 0.0415, n=24), FR(-0.018), -0.004, 0.0065, "bb_paper", shapes=[("bb_p12", circ(0.033 * math.cos(math.pi * i / 6), 0.033 * math.sin(math.pi * i / 6), 0.0028, n=6)) for i in range(12)] + [("bb_p12", [(-0.0025, -0.004), (0.0025, -0.004), (0.0015, 0.027), (-0.0015, 0.027)]), ("bb_p12", [(-0.003, 0.002), (0.0, -0.003), (0.02, 0.011), (0.0185, 0.0135)])], b=0.0003)
            for s in (-1, 1):
                tb("ClockLeg", (s * 0.028, -0.034, 0), (s * 0.037, -0.061, 0), 0.0055, "bb_gold", 8)
                with sub((s * 0.024, 0.049, 0), roll=-s * 26):
                    turned("ClockBell", [(0.0, 0.0185), (0.004, 0.019), (0.012, 0.015), (0.018, 0.006)], ["bb_gold"] * 3, 14, sharp=70)
                    tb("ClockPost", (0, -0.01, 0), (0, 0.004, 0), 0.004, "bb_gold", 6)
    bk_row(-0.2, y, Z, [pap(9, 0.03, 0.188, "TIDE TABLES", two=3), pap(4, 0.024, 0.178, "GRIT"), pap(8, 0.032, 0.19, "FERN, RETIRED"), pap(11, 0.026, 0.18, "KNITS"), pap(2, 0.03, 0.186, "SUNDAY WASH", lean=11), pap(6, 0.024, 0.178, "PLAID", lean=11)])
    with sub((-0.2, y, -0.1)):                                             # laundry money
        turned("CoinJar", [(0.0, 0.046), (0.006, 0.052), (0.05, 0.052), (0.1, 0.052), (0.118, 0.042), (0.13, 0.042), (0.13, 0.036), (0.1, 0.034), (0.1, 0.001)], ["bb_bulb", "bb_bulb", "bb_p3", "bb_p3", "bb_p3", "bb_p3", "bb_p3", "bb_bulb"], 22)
        jl = lambda a, b, w: (-(0.052 + w) * math.sin(a / 0.052), 0.073 + b, -(0.052 + w) * math.cos(a / 0.052))
        bands("JarLabel", [[jl(q, v, w) for (v, w) in ((-0.016, -0.003), (-0.016, 0.0063), (0.016, 0.0063), (0.016, -0.003))] for q in [-0.04 + 0.01 * i for i in range(9)]], ["bb_paper"] * 8, sharp=50)
        text_mesh("JarText", "SOCK FUND", 0.0115, lambda a, b, w: jl(a, b, 0.006 + w), 0.003, "bb_p1", 0.02, res=1)
    for (x, z) in ((-0.29, -0.16), (-0.31, -0.11), (-0.15, -0.19)):
        tb("Coin", (x, y - 0.001, z), (x, y + 0.0062, z), 0.0125, "bb_bulb", 14)
    with sub((-0.5, y, -0.06), yaw=-12):                                   # a transistor radio
        pr = FR(-0.04)
        dots = [("bb_p12", circ(-0.065 + 0.0165 * i, 0.04 + 0.0165 * j, 0.005, n=6)) for i in range(6) for j in range(5)]
        drawn("Radio", rrect(-0.11, 0.11, 0.0, 0.135, 0.018, 3), pr, -0.08, 0.0, "bb_p1", shapes=[("bb_paper", rrect(-0.08, 0.035, 0.026, 0.121, 0.008, 2))] + dots + [("bb_paper", quad(0.048, 0.098, 0.095, 0.115)), ("bb_p1", quad(0.079, 0.082, 0.095, 0.115))], b=0.005, back=True)
        for v in (0.062, 0.028):
            revolve("RadioKnob", [(0.002, 0), (0.002, 0.014), (-0.01, 0.0125), (-0.013, 0.009), (-0.013, 0)], (-0.073, v, -0.04), "z", "bb_gold", 14)
        tb("Antenna", (-0.09, 0.13, 0.02), (0.06, 0.225, 0.03), 0.003, "bk_st", 6, r1=0.0018)
    colbox(0, -0.75, 0.75, 0.0, 1.8, -0.3, 0.3)
