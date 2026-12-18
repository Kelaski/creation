# teacher_desk: the chief's (and the motel manager's) tanker desk, 1.6 x 0.79 x 0.8 m, drawers on +z,
# visitors' side -z: rounded steel with a pinched chrome waist, linoleum top, one drawer out with files,
# a cup ring colony, a typewriter mid-complaint, a lamp, a tray of paperwork nobody did.
exec(open(ROOT + "assets/source/interior/hand_py/sofa.py", encoding="utf-8").read())      # puff() and piping()
COLORS.update(roles({"td_g": "green_deep", "td_gl": "wall_sage", "td_top": "maroon", "td_ch": "steel_lt", "td_st": "steel", "td_dk": "gunmetal", "td_pa": "paper", "td_ye": "wall_mustard", "td_k": "black", "td_red": "red", "td_blue": "navy", "td_w": "wood", "td_br": "brass", "td_man": "cardboard", "td_mug": "white", "td_cof": "soil", "td_tw": "patina"}))


def td_sheet(c, yaw, w, h, t, mk="td_pa", lines=0):
    with sub(c, yaw=yaw):
        rb("Sheet", -w / 2, w / 2, 0.0, t, -h / 2, h / 2, 0.0, mk)
        for i in range(lines):
            z = -h / 2 + h * (0.18 + 0.64 * i / max(1, lines - 1))
            q = w * (0.36 if i % 3 != 2 else 0.2)
            rb("SheetLine", -w * 0.36, -w * 0.36 + 2 * q, 0.0, t + 0.0062, z - 0.004, z + 0.004, 0.0, "td_st")


def teacher_desk():
    at()
    TOP = 0.755
    # --- two pedestals with rounded corners, on chrome glides, and the panel between them --------------------------------------------
    for s in (-1, 1):
        x0, x1 = (0.33, 0.745) if s > 0 else (-0.745, -0.33)
        sec = lambda g: dense_rrect(x0 + g, x1 - g, -0.335 + g, 0.335 - g, 0.045, 6, 2, 2)
        rr = [[(x, y, z) for (x, z) in sec(g)] for (y, g) in ((0.075, 0.02), (0.075, 0.004), (0.081, 0.0), (0.4, 0.0), (0.69, 0.0), (0.696, 0.004), (0.696, 0.02))]
        o = loft_rings("Pedestal", rr, "td_g", sharp=50)
        rust_on(o, "td_g", 4 + s, 0.62, low=0.07, stain="gunmetal", L=0.07)
        rr = [[(x, y, z) for (x, z) in dense_rrect(x0 + 0.02, x1 - 0.02, -0.315, 0.315, 0.04, 5, 1, 1)] for y in (0.032, 0.0765)]
        loft_rings("Plinth", rr, "td_dk", sharp=50)
        for x in (x0 + 0.06, x1 - 0.06):
            for z in (-0.26, 0.26):
                revolve("Glide", [(0.0, 0.0), (0.0, 0.019), (0.006, 0.023), (0.012, 0.02), (0.034, 0.011), (0.034, 0.0)], (x, 0, z), "y", "td_ch", 16)
        # the flutes pressed into the visitors' side
        for k in range(5):
            x = x0 + 0.075 + (x1 - x0 - 0.15) * k / 4
            tb("Flute", (x, 0.16, -0.3345), (x, 0.6, -0.3345), 0.0115, "td_g", 12)
            for y in (0.16, 0.6):
                ball3("FluteEnd", (x, y, -0.3345), 0.0115, "td_g", 12, 1.0, rings=6)
    o = rb("Modesty", -0.34, 0.34, 0.17, 0.694, -0.302, -0.29, 0.002, "td_g")
    rust_on(o, "td_g", 12, 0.62, stain="gunmetal", L=0.09)
    rb("Modesty", -0.3, 0.3, 0.24, 0.62, -0.31, -0.3005, 0.004, "td_gl")
    # --- the waist: a chrome band all round under the top -----------------------------------------------------------------------------------
    rr = [[(x, y, z) for (x, z) in dense_rrect(-0.772 + g, 0.772 - g, -0.372 + g, 0.372 - g, 0.06, 8, 4, 3)] for (y, g) in ((0.694, 0.03), (0.694, 0.004), (0.698, 0.0), (0.7055, 0.0), (0.708, 0.004), (0.713, 0.004), (0.7155, 0.0), (0.722, 0.0), (0.725, 0.005), (0.725, 0.03))]
    loft_rings("Waist", rr, "td_ch", sharp=50)
    rr = [[(x, y, z) for (x, z) in dense_rrect(-0.8 + g, 0.8 - g, -0.4 + g, 0.4 - g, 0.075, 9, 4, 3)] for (y, g) in ((0.724, 0.04), (0.724, 0.008), (0.727, 0.002), (0.732, 0.0), (0.745, 0.0), (0.751, 0.003), (0.7545, 0.009), (0.7545, 0.02), (0.75, 0.0215))]
    o = loft_rings("TopRim", rr, "td_g", sharp=50, cap=False)
    rust_on(o, "td_g", 23, 0.6, stain="gunmetal", L=0.07)
    rr = [[(x, TOP, z) for (x, z) in dense_rrect(-0.8 + g, 0.8 - g, -0.4 + g, 0.4 - g, 0.058, 9, 4, 3)] for g in (0.021,)]
    pts = [(x, z) for (x, _, z) in rr[0]]
    o = slab("TopPad", pts, lambda u, v, w: (u, w, v), 0.737, TOP, "td_top")
    densify(o, 0.06)
    paint_rules(o, [("td_dk", lambda p, n: (0.5 * N3(p, 3.2, 7) + 0.2 * N3(p, 11, 2) - 0.34 + 0.25 * max(0.0, p.z - 0.16) - 0.1 * abs(p.x)) if n.y > 0.5 else -1.0, ["td_top"])])
    # --- drawers on the sitter's side: three a side and the pencil drawer; the right middle one is out ----------------------------------------
    def front(x0, x1, y0, y1, z, label, yaw=0.0):
        with sub(((x0 + x1) / 2, (y0 + y1) / 2, z), yaw=yaw):
            hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
            f = lambda u, v, w: (u, v, w)
            rr = [[(u, v, w) for (u, v) in dense_rrect(-hx + g, hx - g, -hy + g, hy - g, 0.014, 4, 2, 1)] for (w, g) in ((-0.014, 0.0), (0.006, 0.0), (0.011, 0.002), (0.013, 0.006), (0.013, 0.02), (0.0065, 0.026), (0.0065, 0.04))]
            o = loft_rings("DrawerFront", rr, "td_gl", sharp=50)
            rust_on(o, "td_gl", int(90 * x0 + 70 * y0) % 90, 0.64, stain="td_st", L=0.06)
            # a cast pull: a bar on two posts over a dished back plate
            for k in (-1, 1):
                tb("PullPost", (0.048 * k, 0.0, 0.006), (0.048 * k, 0.0, 0.032), 0.0065, "td_ch", 10)
            tb("Pull", (-0.058, 0.0, 0.032), (0.058, 0.0, 0.032), 0.0075, "td_ch", 12)
            for k in (-1, 1):
                ball3("PullEnd", (0.058 * k, 0.0, 0.032), 0.0082, "td_ch", 10, 1.0, rings=5)
            if label and hy > 0.07:
                rb("LabelHolder", -0.04, 0.04, 0.032, 0.06, 0.005, 0.0135, 0.001, "td_ch")
                rb("Label", -0.034, 0.034, 0.0385, 0.0535, 0.0105, 0.0202, 0.0, "td_pa")
                text_mesh("LabelText", label, 0.0125, lambda u, v, w: f(u, v + 0.046, 0.0198 + w), 0.0064, "td_k", bold=0.02)
    for s, names in ((-1, ("OUT", "WAY OUT", "SNACKS")), (1, ("LIES", "BILLS", "NAPS"))):
        x0, x1 = (0.36, 0.715) if s > 0 else (-0.715, -0.36)
        for k, (y0, y1) in enumerate(((0.1, 0.375), (0.39, 0.53), (0.545, 0.68))):
            dz = 0.19 if (s, k) == (1, 1) else 0.0
            front(x0, x1, y0, y1, 0.3445 + dz, names[k], 0.0)
            if dz:                                                     # the open drawer: a real tray with folders
                a0, a1, b0, b1, z0, z1 = x0 + 0.02, x1 - 0.02, y0 + 0.015, y1 - 0.02, 0.3, 0.34 + dz
                rb("DrawerFloor", a0, a1, b0, b0 + 0.007, z0, z1, 0.0, "td_st")
                rb("DrawerSide", a0, a0 + 0.007, b0, b1, z0, z1, 0.0, "td_st")
                rb("DrawerSide", a1 - 0.007, a1, b0, b1, z0, z1, 0.0, "td_st")
                r = rng(5)
                for j in range(9):
                    z = 0.345 + j * 0.0225
                    h = 0.1 + r.uniform(-0.01, 0.012)
                    with sub(((a0 + a1) / 2 + r.uniform(-0.008, 0.008), b0 + 0.006, z), pitch=r.uniform(4, 12)):
                        rb("Folder", -0.14, 0.14, 0.0, h, -0.0035, 0.0035, 0.0, "td_man" if j % 3 else "td_ye")
                        t = -0.1 + 0.07 * (j % 4)
                        rb("FolderTab", t - 0.024, t + 0.024, h - 0.003, h + 0.014, -0.0035, 0.0035, 0.0, "td_man" if j % 3 else "td_ye")
                        rb("FolderTag", t - 0.016, t + 0.016, h - 0.004, h + 0.0075, 0.0028, 0.0098, 0.0, "td_red" if j % 4 == 1 else "td_pa")
    rb("PencilRail", -0.335, 0.335, 0.6, 0.694, 0.28, 0.326, 0.003, "td_g")
    front(-0.3, 0.3, 0.61, 0.682, 0.3325, "", 0.0)
    # --- on the desk -----------------------------------------------------------------------------------------------------------------------------
    # blotter with leather corners, a calendar sheet full of crosses
    with sub((-0.06, TOP, 0.18), yaw=-4):
        rb("Blotter", -0.25, 0.25, -0.001, 0.0075, -0.165, 0.165, 0.002, "td_blue")
        td_sheet((0.0, 0.0065, 0.0), 0, 0.45, 0.29, 0.0075)
        for i in range(7):
            for j in range(4):
                x, z = -0.18 + 0.06 * i, -0.07 + 0.056 * j
                k = i + 7 * j
                if k < 16:
                    for q in (-1, 1):
                        with sub((x, 0.0135, z), yaw=45 * q):
                            rb("DayCross", -0.017, 0.017, 0.0, 0.0068 + 0.0062 * (q > 0), -0.0022, 0.0022, 0.0, "td_red")
                else:
                    rb("Day", x - 0.006, x + 0.006, 0.0135, 0.0203, z - 0.006, z + 0.006, 0.0, "td_st")
        text_mesh("Month", "MONDAY AGAIN", 0.034, lambda u, v, w: (u, 0.0135 + w, -0.118 - v), 0.0068, "td_k", bold=0.02)
        for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            slab("BlotterCorner", [(0.257 * a, 0.172 * b), (0.19 * a, 0.172 * b), (0.257 * a, 0.105 * b)], lambda u, v, w: (u, w, v), 0.0062, 0.0215, "td_w")
    # the typewriter: carriage, platen, keys in rows, a complaint half out of it
    with sub((0.0, TOP, -0.17), yaw=186):
        prof = [(-0.15, 0.0), (0.155, 0.0), (0.165, 0.012), (0.163, 0.03), (0.135, 0.046), (0.05, 0.062), (0.03, 0.1), (-0.03, 0.118), (-0.1, 0.116), (-0.145, 0.095), (-0.156, 0.05)]
        rr = []
        pp = dense_poly(prof, 0.012) if "dense_poly" in globals() else prof
        for (x, q) in ((-0.165, 0.9), (-0.158, 0.97), (-0.145, 1.0), (0.145, 1.0), (0.158, 0.97), (0.165, 0.9)):
            rr.append([(x, 0.012 + 0.052 + (y - 0.052) * q, -z * q) for (z, y) in pp])
        o = obj_from("TypewriterBody", skin(rr, closed=True, cap0=True, cap1=True), ["td_tw"], sharp=40)
        for (x, z) in ((-0.13, -0.12), (0.13, -0.12), (-0.13, 0.12), (0.13, 0.12)):
            tb("TypewriterFoot", (x, 0.0, z), (x, 0.016, z), 0.011, "td_k", 12)
        for r_ in range(4):                                                  # keys stand on the sloping bed
            z = -0.137 + 0.0235 * r_
            y = 0.012 + 0.034 + 0.0062 * r_ + 0.012
            for k in range(10):
                x = -0.108 + 0.0235 * k + 0.006 * (r_ % 2)
                tb("KeyStem", (x, y - 0.03, z), (x, y + 0.004, z), 0.003, "td_ch", 6)
                revolve("Key", [(0.0, 0.0), (0.0, 0.0085), (0.003, 0.0092), (0.0055, 0.0082), (0.0045, 0.0)], (x, y + 0.002, z), "y", "td_red" if (r_, k) == (3, 9) else "td_pa", 12)
        tb("Platen", (-0.185, 0.135, 0.055), (0.185, 0.135, 0.055), 0.021, "td_k", 22)
        for s in (-1, 1):
            rb("CarriageEnd", s * 0.172 - 0.007, s * 0.172 + 0.007, 0.112, 0.162, 0.03, 0.088, 0.006, "td_ch")
            tb("PlatenKnob", (s * 0.18, 0.135, 0.055), (s * 0.205, 0.135, 0.055), 0.0165, "td_k", 18)
        sweep_tube("ReturnLever", smooth_path([(-0.178, 0.15, 0.04), (-0.185, 0.165, 0.01), (-0.2, 0.17, -0.03), (-0.215, 0.168, -0.055)], 4), 0.0045, "td_ch", 8)
        rr = []
        for i in range(8):
            a = math.radians(-10 + 15 * i)
            rr.append((0.135 + 0.024 * math.sin(a), 0.055 - 0.024 * math.cos(a)) if i < 5 else (0.135 + 0.0265 + 0.045 * (i - 4.4), 0.055 - 0.011 + 0.011 * (i - 4) ** 1.2))
        rr = rr[2:]
        o = obj_from("LetterPaper", skin([[(x, y, z) for x in (-0.095, -0.03, 0.03, 0.095)] for (y, z) in rr], closed=False), ["td_pa"], sharp=80)
        thicken(o, 0.0045)
        a, b = rr[-1], rr[-2]
        L = math.dist(a, b)
        dn = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        nn = (dn[1], -dn[0])
        if nn[1] > 0:
            nn = (-nn[0], -nn[1])
        text_mesh("LetterText", "DEAR SIRS: NO.", 0.02, lambda u, v, w: (-u, a[0] + dn[0] * (0.022 - v) + nn[0] * (w + 0.003), a[1] + dn[1] * (0.022 - v) + nn[1] * (w + 0.003)), 0.0075, "td_k", bold=0.02)
    # banker's lamp, switched off and dusty
    with sub((0.6, TOP, -0.2), yaw=200):
        revolve("LampFoot", [(0.0, 0.0), (0.0, 0.078), (0.006, 0.082), (0.014, 0.078), (0.02, 0.05), (0.03, 0.018), (0.034, 0.0)], (0, 0, 0), "y", "td_br", 32)
        sweep_tube("LampStem", smooth_path([(0.0, 0.028, 0.0), (0.0, 0.13, 0.0), (0.0, 0.2, 0.008), (0.0, 0.25, 0.03), (0.0, 0.268, 0.062)], 4), 0.0075, "td_br", 12)
        path = []
        for i in range(13):
            a = math.radians(-8 + 196 * i / 12)
            path.append((0.072 * math.cos(a), 0.212 + 0.062 * math.sin(a)))
        rr = []
        for (x, q) in ((-0.135, 0.5), (-0.132, 0.78), (-0.122, 0.94), (-0.105, 1.0), (0.105, 1.0), (0.122, 0.94), (0.132, 0.78), (0.135, 0.5)):
            rr.append([(x, 0.212 + (y - 0.212) * q, -0.062 - z * q) for (z, y) in path])
        o = obj_from("LampShade", skin(rr, closed=False), ["td_g"], sharp=60)
        thicken(o, 0.0045)
        tb("LampTube", (-0.095, 0.222, -0.062), (0.095, 0.222, -0.062), 0.0125, "td_mug", 14)
        for s in (-1, 1):
            tb("LampSocket", (s * 0.094, 0.222, -0.062), (s * 0.131, 0.222, -0.062), 0.0145, "td_br", 14)
        tb("LampChain", (0.06, 0.15, -0.062), (0.06, 0.212, -0.062), 0.0022, "td_br", 6)
        ball3("ChainBall", (0.06, 0.148, -0.062), 0.006, "td_br", 10, 1.0, rings=5)
    # paperwork in two trays, a spike, a mug and its rings
    with sub((-0.6, TOP, -0.15), yaw=5):
        r = rng(9)
        for k in range(2):
            y = 0.0 if k == 0 else 0.093
            rb("TrayFloor", -0.125, 0.125, y, y + 0.007, -0.165, 0.165, 0.0, "td_dk")
            rb("TrayWall", -0.132, -0.1245, y, y + 0.05, -0.165, 0.165, 0.002, "td_dk")
            rb("TrayWall", 0.1245, 0.132, y, y + 0.05, -0.165, 0.165, 0.002, "td_dk")
            rb("TrayWall", -0.132, 0.132, y, y + 0.05, -0.172, -0.1645, 0.002, "td_dk")
            yy = y + 0.0065
            for j in range(5 if k == 0 else 8):
                t = (0.013, 0.008, 0.016, 0.0095)[(j + k) % 4]
                if k == 0 and yy > 0.07:
                    break
                with sub((r.uniform(-0.01, 0.01), yy - 0.0005, r.uniform(-0.002, 0.012)), yaw=r.uniform(-2.2, 2.2)):
                    rb("Paper", -0.103, 0.103, 0.0, t, -0.142, 0.142, 0.0, ("td_pa", "td_man", "td_pa", "td_ye")[j % 4])
                yy += t
            if k == 0:
                for (x, z) in ((-0.128, -0.15), (0.128, -0.15), (-0.128, 0.15), (0.128, 0.15)):
                    tb("TrayPost", (x, 0.046, z), (x, 0.095, z), 0.0045, "td_dk", 8)
        with sub((0.0, yy, 0.02), yaw=-12):
            text_mesh("Stamp", "LATER", 0.044, lambda u, v, w: (u, w - 0.0005, -v), 0.0068, "td_red", bold=0.04)
    mug = (0.38, TOP, 0.2)
    with sub(mug, yaw=-50):
        revolve("Mug", [(0.0, 0.0), (0.0, 0.034), (0.005, 0.039), (0.092, 0.041), (0.0955, 0.0395), (0.0955, 0.0365), (0.092, 0.035), (0.075, 0.0345), (0.075, 0.0)], (0, 0, 0), "y", "td_mug", 30)
        revolve("Coffee", [(0.07, 0.0), (0.07, 0.034), (0.0815, 0.0348), (0.0815, 0.0)], (0, 0, 0), "y", "td_cof", 28)
        sweep_tube("MugHandle", smooth_path([(0.038, 0.076, 0.0), (0.062, 0.076, 0.0), (0.071, 0.052, 0.0), (0.06, 0.026, 0.0), (0.037, 0.022, 0.0)], 4), 0.0058, "td_mug", 10)
        text_on = lambda u, v, w: (-(0.0402 + w) * math.sin(u / 0.04), 0.047 + v, -(0.0402 + w) * math.cos(u / 0.04))
        text_mesh("MugText", "BOSS?", 0.026, lambda u, v, w: text_on(u, v, w), 0.0068, "td_red", bold=0.03)
    for (x, z, g) in ((0.47, 0.28, 0.3), (0.33, 0.3, 2.0), (0.5, 0.12, 4.0)):
        n = 30
        rr = []
        for i in range(n - 6):
            a = g + 2 * math.pi * i / n
            rr.append([(x + q * math.cos(a), TOP + y, z + q * math.sin(a)) for (q, y) in ((0.0345, -0.002), (0.0352, 0.0055), (0.0375, 0.0066), (0.0398, 0.0055), (0.0405, -0.002))])
        obj_from("CoffeeRing", skin(rr, closed=False), ["td_cof"], sharp=80)
    with sub((0.66, TOP, 0.12)):
        revolve("SpikeFoot", [(0.0, 0.0), (0.0, 0.042), (0.008, 0.042), (0.012, 0.034), (0.012, 0.0)], (0, 0, 0), "y", "td_dk", 24)
        r = rng(3)
        for j in range(6):
            with sub((r.uniform(-0.004, 0.004), 0.0118 + 0.0072 * j, r.uniform(-0.004, 0.004)), yaw=r.uniform(0, 90)):
                rb("Receipt", -0.032, 0.032, 0.0, 0.0072, -0.045, 0.045, 0.0, ("td_pa", "td_ye", "td_pa")[j % 3])
        tb("Spike", (0, 0.05, 0), (0, 0.125, 0), 0.0032, "td_ch", 8, r1=0.0006)
    colbox(0, -0.8, 0.8, 0.0, 0.79, -0.4, 0.4)
