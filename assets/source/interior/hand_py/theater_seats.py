# theater_seats: four picture-palace seats bolted in a row: cast iron standards with a sunburst in the
# casting, buttoned wine velvet in walnut shells, sprung seats that tip up. One is down with a tub of
# popcorn, one hangs by a single hinge, one back has lost its stuffing. 2.3 x 1.0 x 0.7 m, front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/sofa.py", encoding="utf-8").read())      # puff() and piping(), the cushion tools
COLORS.update(roles({"ts_v": "maroon", "ts_lt": "red_dk", "ts_dk": "black", "ts_iron": "gunmetal", "ts_br": "brass", "ts_w": "wood_dk", "ts_wl": "wood", "ts_foam": "wall_mustard", "ts_red": "red", "ts_pa": "paper",
                     "ts_pop": "wall_cream", "ts_pop2": "amber", "ts_gum": "pink", "ts_st": "steel", "ts_card": "wood_lt"}))


def ts_popcorn(c, seed, s=0.013):
    """One popped kernel: a few lobes grown out of a yellow heart."""
    r = rng(seed)
    n = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)) for _ in range(5)]

    def f(p, i, k):
        d = Vector(p).normalized()
        q = 0.62 + sum(0.55 * max(0.0, d.dot(Vector(a).normalized())) ** 5 for a in n)
        return (c[0] + p[0] * q, c[1] + p[1] * q, c[2] + p[2] * q)
    revolve("Popcorn", [(-s, 0.0), (-s * 0.6, s * 0.8), (s * 0.1, s), (s * 0.7, s * 0.7), (s, 0.0)], (0, 0, 0), "y", "ts_pop" if seed % 4 else "ts_pop2", 8, deform=f, sharp=180)


def ts_tub(c, yaw=0.0, full=True, seed=1, pitch=0.0, roll=0.0):
    """A striped popcorn tub, rolled rim, its heap of popcorn."""
    with sub(c, yaw=yaw, pitch=pitch, roll=roll):
        n = 32
        for q in range(2):
            for k in range(8):                              # eight red and eight white staves, one skin each
                a0 = 2 * math.pi * (2 * k + q) / 16
                cols = [[(r * math.cos(a0 + math.pi / 8 * i / 3), y, r * math.sin(a0 + math.pi / 8 * i / 3)) for i in range(4)] for (y, r) in ((0.0, 0.064), (0.1, 0.0785), (0.19, 0.0915))]
                o = obj_from("TubStave", skin(cols[::-1], closed=False), ["ts_red" if q else "ts_pa"], sharp=60)
                thicken(o, 0.003)
        revolve("TubBottom", [(0.004, 0.0), (0.004, 0.0625), (0.008, 0.0625), (0.008, 0.0)], (0, 0, 0), "y", "ts_pa", 24)
        sweep_tube("TubRim", [(0.0915 * math.cos(a), 0.19, 0.0915 * math.sin(a)) for a in [2 * math.pi * i / 32 for i in range(32)]], 0.0045, "ts_pa", 8, closed=True)
        if full:
            revolve("TubHeap", [(0.165, 0.086), (0.19, 0.084), (0.206, 0.06), (0.214, 0.03), (0.215, 0.0)], (0, 0, 0), "y", "ts_pop2", 24)
            r = rng(seed)
            for k in range(30):
                a, d = k * 2.4, 0.078 * math.sqrt((k + 0.5) / 30)
                ts_popcorn((d * math.cos(a), 0.213 - 0.018 * (d / 0.078) ** 2 + r.uniform(-0.002, 0.004), d * math.sin(a)), seed + k)


def theater_seats():
    at()
    v, lt = "ts_v", "ts_lt"
    xs = (-0.84, -0.28, 0.28, 0.84)

    def velvet(o, seed, extra=(), L=0.05):
        densify(o, L)
        paint_rules(o, list(extra) + [(lt, lambda p, n: N3(p, 3.6, seed) + 0.2 * N3(p, 12, seed + 1) - 0.3, [v]), ("ts_dk", lambda p, n: 0.6 * N3(p, 5, seed + 4) + 0.2 * N3(p, 17, seed + 2) - 0.44, [v])])
        return o

    def polish(o, seed, L=0.08):
        densify(o, L)
        paint_rules(o, [("ts_wl", lambda p, n: 0.8 * N3(p, 4, seed) + 0.25 * N3(p, 15, seed + 1) - 0.36, ["ts_w"])])
        return o
    # --- the five standards: cast in one, foot, stem, arm, with a sunburst in each side -------------------------------------
    edge = smooth_path([(0.19, 0.0), (0.185, 0.03), (0.1, 0.055), (0.075, 0.12), (0.1, 0.25), (0.12, 0.36), (0.175, 0.45), (0.215, 0.56), (0.17, 0.592), (0.0, 0.585), (-0.2, 0.585), (-0.235, 0.57), (-0.225, 0.545), (-0.14, 0.52), (-0.07, 0.43), (-0.03, 0.3),
                        (-0.02, 0.14), (-0.05, 0.06), (-0.13, 0.03), (-0.14, 0.0)], 5)     # (z, y)
    for k in range(5):
        x = -1.12 + 0.56 * k
        outer = k in (0, 4)
        hw = 0.0135
        cz = sum(p[0] for p in edge) / len(edge)
        cy = sum(p[1] for p in edge) / len(edge)
        rr = []
        for (dx, kk) in ((-hw - 0.004, 0.0), (-hw, 0.004), (hw, 0.004), (hw + 0.004, 0.0)):
            ring = []
            for i in range(len(edge)):
                a, b, c_ = edge[i - 1], edge[i], edge[(i + 1) % len(edge)]
                t = Vector((c_[0] - a[0], c_[1] - a[1])).normalized() if 0 < i < len(edge) - 1 else Vector((0, 1 if i == 0 else -1))
                ring.append((x + dx, max(0.0, b[1] + t.x * kk), b[0] - t.y * kk))
            rr.append(ring)
        o = obj_from("Standard", skin(rr, closed=True, cap0=True, cap1=True), ["ts_iron"], sharp=32)
        densify(o, 0.09)
        paint_rules(o, [("rust", lambda p, n, k=k: 0.5 * N3(p, 6, 30 + k) + 0.2 * N3(p, 18, 3) - 0.24 - 0.5 * p.y, ["ts_iron"])])
        for s in (-1, 1):
            fx = x + s * (hw + 0.004)
            with sub((fx, 0.5, -0.015)):                     # the sunburst: hub and nine rays
                revolve("SunHub", [(0.0, 0.02), (0.006, 0.02), (0.011, 0.014), (0.0125, 0.0)] if s > 0 else [(-0.0125, 0.0), (-0.011, 0.014), (-0.006, 0.02), (0.0, 0.02)], (0, 0, 0), "x", "ts_br", 18)
                for i in range(16):
                    a = math.radians(22.5 * i)
                    d, w = (0.06, 0.15) if i % 2 == 0 else (0.043, 0.12)
                    slab("SunRay", [(0.022 * math.cos(a - w * 1.6), 0.022 * math.sin(a - w * 1.6)), (d * math.cos(a), d * math.sin(a)), (0.022 * math.cos(a + w * 1.6), 0.022 * math.sin(a + w * 1.6))],
                         lambda u, w_, t, s=s: (s * t, w_, s * u), -0.002, 0.0062, "ts_br")
        for z in (-0.1, 0.15):
            rb("FootLug", x - 0.04, x + 0.04, 0.0, 0.016, z - 0.026, z + 0.026, 0.005, "ts_iron")
            for s in (-1, 1):
                hexbolt("FootBolt", (x + s * 0.029, 0.015, z), (0, 1, 0), 0.008, "rust")
        # armrest: a walnut paddle, worn at the front end
        if k != 3:
            rr = []
            for (z, w, h) in ((-0.262, 0.016, 0.008), (-0.255, 0.026, 0.0125), (-0.22, 0.033, 0.0155), (-0.12, 0.032, 0.0155), (0.02, 0.027, 0.0145), (0.14, 0.023, 0.013), (0.165, 0.02, 0.0115), (0.17, 0.012, 0.006)):
                rr.append([(x + a, 0.6145 + 0.012 * (1 - ((z + 0.06) / 0.2) ** 2) * 0.5 + b, z) for (a, b) in dense_rrect(-w, w, -h, h, min(h * 0.8, 0.011), 4, 1, 1)])
            polish(obj_from("Armrest", skin(rr, closed=True, cap0=True, cap1=True), ["ts_w"], sharp=50), 60 + k)
        else:                                               # this one snapped: the stub and its two screws
            o = rb("ArmStub", x - 0.023, x + 0.023, 0.59, 0.622, 0.03, 0.16, 0.007, "ts_w")
            for (dx, dz, h) in ((-0.012, 0.022, 0.03), (0.002, 0.012, 0.05), (0.013, 0.02, 0.026)):
                tb("ArmSplinter", (x + dx, 0.605, 0.04), (x + dx, 0.608, dz - h * 0.6), 0.0085, "ts_card", 5, r1=0.0012)
            hexbolt("ArmScrew", (x, 0.588, -0.12), (0, 1, 0), 0.006, "ts_st")
            sweep_tube("ArmGum", [(x - 0.004, 0.59, -0.18), (x + 0.004, 0.591, -0.176)], 0.008, "ts_gum", 8)
    # --- seats ----------------------------------------------------------------------------------------------------------------------
    B0, B1 = Vector((0.0, 0.4, 0.165)), Vector((0.0, 0.985, 0.305))
    bu = (B1 - B0).normalized()
    bn = Vector((0, -bu.z, bu.y)) * -1                       # out of the back towards the sitter (-z)
    if bn.z > 0:
        bn = -bn
    H = (B1 - B0).length
    for (k, x) in enumerate(xs):
        def bk(u, w, t, x=x):                               # u across, w up the back, t towards the sitter
            q = B0 + bu * w + bn * t
            return (x + u, q.y, q.z)
        crest = lambda u: H - 0.055 * (abs(u) / 0.25) ** 2.4           # the top is a low arch
        arc = lambda u: 0.03 * (u / 0.25) ** 2                             # and it wraps the sitter a little
        # shell of bent walnut ply
        rr = []
        for (t, g) in ((-0.0455, 0.008), (-0.044, 0.0), (-0.032, 0.0), (-0.0305, 0.008)):
            ring = []
            for (a, b) in dense_rrect(-0.25 + g, 0.25 - g, g, 1.0 - g * 1.6, 0.06, 5, 8, 8):
                ring.append(bk(a, b * crest(a), t + arc(a)))
            rr.append(ring)
        polish(obj_from("BackShell", skin(rr, closed=True, cap0=True, cap1=True), ["ts_w"], sharp=45), 70 + k, 0.1)
        # velvet pad, buttoned in diamonds
        btn = [(-0.11, 0.17), (0.11, 0.17), (0.0, 0.29), (-0.11, 0.41), (0.11, 0.41), (0.0, 0.5)]
        gut = (k == 3)
        rings = []
        prof = [(-0.034, 0.02), (-0.01, 0.002), (0.012, 0.0), (0.03, 0.008), (0.042, 0.025), (0.049, 0.05), (0.052, 0.085), (0.053, 0.125), (0.053, 0.165)]
        for (t, g) in prof:
            ring = []
            for (a, b) in dense_rrect(-0.222 + g, 0.222 - g, 0.02 + g, 0.96 - g * 1.75, max(0.012, 0.055 - g * 0.5), 4, 10, 12):
                w = b * crest(a)
                d = 0.0
                for (bx_, bw) in btn:
                    q = math.hypot(a - bx_, w - bw)
                    d += 0.024 * math.exp(-(q / 0.034) ** 2)
                for (i, j) in ((0, 2), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5)):        # the pleats run from button to button
                    (ax, ay), (bx2, by) = btn[i], btn[j]
                    L_ = math.hypot(bx2 - ax, by - ay)
                    s_ = max(0.0, min(1.0, ((a - ax) * (bx2 - ax) + (w - ay) * (by - ay)) / L_ ** 2))
                    q = math.hypot(a - ax - s_ * (bx2 - ax), w - ay - s_ * (by - ay))
                    d += 0.009 * math.exp(-(q / 0.012) ** 2)
                if t > 0.02:
                    tt = t + 0.012 - d
                else:
                    tt = t
                ring.append(bk(a, w, tt + arc(a)))
            rings.append(ring)
        o = obj_from("BackPad", skin(rings, closed=True, cap0=True, cap1=True), [v], sharp=68)
        ex = []
        if gut:                                             # ripped: foam stands in a long tear
            ex = [("ts_foam", lambda p, n, x=x: 0.026 - abs((p.x - x + 0.04) - 0.32 * (p.y - 0.7)) * 0.9 - 0.1 * max(0.0, abs(p.y - 0.7) - 0.09) + 0.008 * math.sin(p.y * 70) if n.z < -0.3 and abs(p.y - 0.7) < 0.15 else -1.0, [v, lt, "ts_dk"])]
            fine(o, lambda p, x=x: abs((p.x - x + 0.04) - 0.32 * (p.y - 0.7)) - 0.028 if abs(p.y - 0.7) < 0.15 and p.z < 0.28 else 1.0, 0.018, 0.02)
        velvet(o, 80 + 3 * k, ex, 0.06)
        noback(o, tuple(-bn))
        for (a, w) in btn:
            if gut and (a, w) == btn[2]:
                continue
            q = bk(a, w, 0.0445 + arc(a))
            ball3("Button", q, 0.0105, "ts_br", 12, 0.8, rings=5)
        with sub((x, 0.885, 0.0)):                            # brass number on the back of the shell
            c = B0 + bu * 0.5 + bn * -0.0455
            pl = lambda u, w, t, x=x: tuple(Vector((u, 0, 0)) + (c - Vector((0, 0.885, 0))) + bu * w - bn * t)
            slab("SeatPlate", [(0.028 * math.cos(a), 0.02 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(20)]], lambda u, w, t: pl(u, w, t), -0.002, 0.0062, "ts_br")
            text_mesh("SeatNo", "%d" % (12 + k), 0.024, lambda u, w, t: pl(u, w, 0.006 + t), 0.0062, "ts_dk", bold=0.03)
        for s in (-1, 1):                                     # the back hangs on a lug at either side
            rb("BackLug", x + min(s * 0.238, s * 0.268), x + max(s * 0.238, s * 0.268), 0.44, 0.54, 0.185, 0.215, 0.004, "ts_iron")
        # the seat: sprung pad in a walnut pan, hung on a bar; down, tipped up or hanging by one hinge
        down = k == 1
        piv = Vector((0.0, 0.412, 0.1))
        ang = (math.radians(74), 0.0, math.radians(77), math.radians(38))[k]
        lop = math.radians(-9) if k == 3 else 0.0

        def st(u, w, t, x=x, ang=ang, lop=lop, piv=piv):     # u across, w forward from the hinge, t up out of the pad
            y, z = t * math.cos(ang) + w * math.sin(ang), -w * math.cos(ang) + t * math.sin(ang)
            y += u * math.sin(lop) if lop else 0.0
            return (x + u, piv.y + y, piv.z + z)
        rr = []
        for (t, g) in ((-0.036, 0.05), (-0.034, 0.015), (-0.026, 0.0), (-0.004, 0.0), (0.0, 0.004), (0.0, 0.03)):
            rr.append([st(a, b, t) for (a, b) in dense_rrect(-0.236 + g, 0.236 - g, -0.005 + g, 0.4 - g, 0.05, 5, 6, 6)])
        polish(obj_from("SeatPan", skin(rr, closed=True, cap0=True, cap1=True), ["ts_w"], sharp=45), 100 + k, 0.1)
        rings = []
        for (t, g) in ((-0.006, 0.012), (0.012, 0.0), (0.035, 0.0), (0.052, 0.012), (0.061, 0.032), (0.066, 0.065), (0.068, 0.11), (0.068, 0.16)):
            rings.append([st(a, b, t - (0.02 * math.exp(-((a / 0.1) ** 2 + ((b - 0.18) / 0.1) ** 2)) if t > 0.05 else 0.0) + (0.005 * N3((a * 9, b * 9, k), 1.0, 5) if t > 0.05 else 0)) for (a, b) in dense_rrect(-0.222 + g, 0.222 - g, 0.012 + g, 0.386 - g, 0.045, 4, 8, 7)])
        velvet(obj_from("SeatPad", skin(rings, closed=True, cap0=True, cap1=True), [v], sharp=66), 110 + 4 * k)
        P_ = [st(a, b, 0.0345) for (a, b) in dense_rrect(-0.2235, 0.2235, 0.0105, 0.3875, 0.046, 4, 5, 4)]
        sweep_tube("SeatWelt", P_, 0.0055, "ts_dk", 6, closed=True)
        for s in (-1, 1):
            if k == 3 and s < 0:
                continue                                      # the hinge that gave up
            e = st(s * 0.23, 0.03, -0.02)
            tb("HingePin", (x + s * 0.205, e[1], e[2]), (x + s * 0.275, e[1], e[2]), 0.0125, "ts_st", 12)
            revolve("HingeCap", [(0.0, 0.02), (0.008, 0.02), (0.011, 0.014), (0.011, 0.0)] if s < 0 else [(-0.011, 0.0), (-0.011, 0.014), (-0.008, 0.02), (0.0, 0.02)], (x + s * 0.2625, e[1], e[2]), "x", "ts_iron", 16)
        if k == 2:                                            # gum under the tipped seat, of course
            for (a, b, g_) in ((-0.08, 0.3, 0.011), (0.1, 0.24, 0.009), (0.03, 0.34, 0.012)):
                ball3("Gum", st(a, b, -0.036), g_, "ts_gum" if a < 0.05 else "ts_pa", 10, 0.9, rings=5)
    # --- what the last audience left --------------------------------------------------------------------------------------------------------
    ts_tub((xs[1] + 0.02, 0.4655, -0.09), 12, True, 5)
    r = rng(8)
    for (cx, cy, cz) in ((-0.42, 0.489, -0.05), (-0.4, 0.49, -0.18), (-0.17, 0.489, -0.2), (-0.5, 0.013, -0.24), (-0.36, 0.013, -0.27), (-0.12, 0.013, -0.19), (0.1, 0.013, -0.28), (-0.2, 0.013, -0.3), (0.36, 0.013, -0.22), (-0.62, 0.013, -0.12)):
        ts_popcorn((cx, cy, cz), int(cx * 100) + 777, 0.0135)
    with sub((0.66, 0.0, -0.22), yaw=35):                     # a ticket stub and an empty cup on the floor
        rb("Ticket", -0.045, 0.045, 0.0, 0.0075, -0.022, 0.022, 0.0, "ts_pop2")
        text_mesh("TicketText", "ADMIT 1", 0.018, lambda u, w, t: (-u, 0.0073 + t, -w), 0.0062, "ts_dk", bold=0.02)
    with sub((0.93, 0.0365, -0.16), yaw=62, roll=86):
        revolve("Cup", [(-0.06, 0.0), (-0.06, 0.027), (0.06, 0.0365), (0.06, 0.033), (-0.053, 0.0235), (-0.053, 0.0)], (0, 0, 0), "y", "ts_red", 22)
        revolve("CupBand", [(-0.02, 0.029), (-0.02, 0.0362), (0.015, 0.0388), (0.015, 0.031)], (0, 0, 0), "y", "ts_pa", 22)
    colhull(0, [(x, y, z) for x in (-1.15, 1.15) for (y, z) in ((0.0, 0.1), (0.0, 0.36), (0.53, 0.1), (0.98, 0.36))])
    colbox(1, -1.15, 1.15, 0.0, 0.5, -0.32, 0.1)
