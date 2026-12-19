# clothesline: somebody's last wash day. Two steel T-posts, sagging lines, the wash still pegged out:
# heart-print boxers for a very large man, odd socks, long johns, a cape made from a towel. One line has
# snapped; a wicker basket has tipped over. Only the posts and basket are solid, as before.
COLORS.update(roles({"cl_p": "steel", "cl_c": "concrete", "cl_tw": "wall_cream", "cl_w": "paper", "cl_b": "denim", "cl_r": "red_dk", "cl_y": "wall_mustard", "cl_g": "green_deep", "cl_pk": "pink", "cl_peg": "wood_lt", "cl_wk": "wood", "cl_wk2": "wood_dk",
                     "cl_cane": "wood_dk", "cl_n": "navy", "cl_g2": "stone_dk", "cl_br": "brass", "cl_o": "orange"}))


def clothesline():
    at()
    for sx in (-1, 1):
        x = sx * 2.3
        revolve("Footing", [(0.0, 0.0), (0.0, 0.17), (0.03, 0.172), (0.055, 0.15), (0.065, 0.06), (0.065, 0.0)], (x, 0, 0), "y", "cl_c", 26, deform=lambda p, i=0, k=0: (p[0] * (1 + 0.04 * N3((p[0] * 9, p[1] * 9, p[2] * 9), 1.0, 3)), p[1], p[2] * (1 + 0.04 * N3((p[0] * 9, p[1] * 9, p[2] * 9 + 5), 1.0, 3))))
        o = revolve("Post", [(0.05, 0.0), (0.05, 0.034), (0.4, 0.034), (0.8, 0.034), (1.2, 0.034), (1.6, 0.034), (2.06, 0.034), (2.06, 0.0)], (x, 0, 0), "y", "cl_p", 20)
        rust_on(o, "cl_p", 4 + sx, 0.2, k=5.0)
        o = weld(loft_rings("PostTee", [[(x + 0.028 * math.cos(t), 2.08 + 0.028 * math.sin(t), z) for t in [2 * math.pi * i / 18 for i in range(18)]] for z in (-0.5, -0.3, -0.1, 0.1, 0.3, 0.5)], "cl_p", sharp=50))
        rust_on(o, "cl_p", 8 + sx, 0.15, k=5.0)
        for sz in (-1, 1):
            tb("TeeBrace", (x, 1.73, sz * 0.02), (x, 2.065, sz * 0.33), 0.0125, "cl_p", 12)
            revolve("TeeCap", [(0.0, 0.0), (0.0, 0.033), (0.02, 0.033), (0.028, 0.02), (0.03, 0.0)] if sz > 0 else [(-0.03, 0.0), (-0.028, 0.02), (-0.02, 0.033), (0.0, 0.033), (0.0, 0.0)], (x, 2.08, sz * 0.497), "z", "cl_n", 18)
        for z in (-0.42, 0.0, 0.42):       # eye bolts through the bar
            tb("EyeBolt", (x + sx * 0.04, 2.08, z), (x - sx * 0.035, 2.08, z), 0.006, "cl_br", 10)
            sweep_tube("Eye", [(x - sx * (0.048 + 0.0) + 0.014 * math.cos(t), 2.08 + 0.014 * math.sin(t), z) for t in [2 * math.pi * i / 14 for i in range(14)]], 0.0038, "cl_br", 8, closed=True)

    def ln(sag):
        return lambda x: 2.08 - sag * (1 - (x / 2.25) ** 2)
    ya, yb, yc = ln(0.22), ln(0.3), ln(0.2)
    for (z, f) in ((-0.42, ya), (0.0, yb)):
        sweep_tube("Line", [(-2.25 + 4.5 * i / 30, f(-2.25 + 4.5 * i / 30), z) for i in range(31)], 0.0045, "cl_tw", 8)
        for s in (-1, 1):                  # the knots
            ball3("Knot", (s * 2.24, f(2.24) + 0.001, z), 0.0135, "cl_tw", 10, rings=6)
    sweep_tube("Line", smooth_path([(-2.25, 2.08, 0.42), (-2.215, 1.6, 0.43), (-2.19, 0.9, 0.45), (-2.17, 0.25, 0.46), (-2.1, 0.02, 0.5), (-1.8, 0.0065, 0.62), (-1.4, 0.0065, 0.55), (-1.1, 0.0065, 0.75), (-0.75, 0.0065, 0.7)], 6), 0.0045, "cl_tw", 8)
    sweep_tube("Line", smooth_path([(2.25, 2.08, 0.42), (2.232, 1.75, 0.424), (2.225, 1.4, 0.428), (2.21, 1.22, 0.43)], 5), 0.0045, "cl_tw", 8)

    def peg(x, f, z):
        y = f(x)
        for s in (-1, 1):
            noback(rb("Peg", x - 0.007, x + 0.007, y - 0.045, y + 0.04, z + s * 0.009 - 0.0055, z + s * 0.009 + 0.0055, 0.002, "cl_peg"), (0, 0, -s))
        tb("PegSpring", (x - 0.0105, y + 0.013, z), (x + 0.0105, y + 0.013, z), 0.0062, "cl_p", 10)

    def flat(x, f, z, w, h, mk, seed, amp=0.022, stripes=None):
        o = cloth("Towel", lambda v: x - w / 2, lambda v: x + w / 2, lambda q: f(q) + 0.001, h, z, mk, seed, 14, 12, amp)
        if stripes:
            densify(o, 0.04)
            paint_rules(o, [(stripes, lambda p, *_n: 0.018 - abs((f(p.x) - p.y) / h % 0.28 - 0.14) * h, [mk])])
        peg(x - w / 2 + 0.06, f, z)
        peg(x + w / 2 - 0.06, f, z)
        return o

    def shirt(x, f, z, mk, seed, print_=None):
        cloth("Shirt", lambda v: x - 0.2 - 0.015 * v, lambda v: x + 0.2 + 0.015 * v, lambda q: f(q) + 0.001 - 0.07 * max(0.0, 1 - ((q - x) / 0.085) ** 2) ** 0.5 - 0.1 * max(0, abs(q - x) - 0.085), 0.56, z, mk, seed, 18, 12, 0.02)
        for s in (-1, 1):
            R = []
            for j in range(6):
                v = j / 5
                a = Vector((x + s * 0.185, f(x) - 0.012, z)).lerp(Vector((x + s * 0.3, f(x) - 0.3, z)), v)
                b = Vector((x + s * 0.185, f(x) - 0.2, z)).lerp(Vector((x + s * 0.2, f(x) - 0.36, z + 0.02)), v)
                R.append([tuple(a.lerp(b, i / 4) + Vector((0, 0, 0.012 * math.sin(i * 1.7 + j + seed) + (0.012 if s > 0 else -0.012)))) for i in range(5)])
            o = obj_from("Sleeve", skin(R, closed=False), [mk], sharp=80)
            thicken(o, 0.005)
            weld(o)
            peg(x + s * 0.15, f, z)
        if print_:
            for (k, s_) in enumerate(print_):
                w0 = lambda q, yy: 0.02 * (0.15 + 0.85 * (f(q) - yy) / 0.56) * (math.sin(q * 21 + seed * 2.1 + (f(q) - yy) / 0.56 * 0.8) + 0.5 * math.sin(q * 43 + seed + (f(q) - yy) / 0.56)) + 0.05 * ((f(q) - yy) / 0.56) ** 2 * math.sin(seed * 1.7)
                text_mesh("ShirtText", s_, 0.07, lambda u, v, w: (x - u, f(x) - 0.2 - 0.09 * k + v, z + w0(x - u, f(x) - 0.2 - 0.09 * k + v) - 0.0045 - w), 0.0075, "cl_r", bold=0.03, res=3)

    def sock(x, f, z, mk, toe, seed):
        y = f(x)
        P = smooth_path([(x, y + 0.002, z), (x + 0.003, y - 0.08, z + 0.004), (x, y - 0.16, z), (x + 0.018, y - 0.205, z), (x + 0.06, y - 0.222, z), (x + 0.1, y - 0.226, z)], 4)
        n = len(P)
        R = []
        for i, p in enumerate(P):
            a, b = Vector(P[max(0, i - 1)]), Vector(P[min(n - 1, i + 1)])
            d = (b - a).normalized()
            u = d.cross(Vector((0, 0, 1))).normalized()
            w = 0.034 * (1.12 if 8 < i < 14 else 1.0) * (0.35 if i == n - 1 else 1.0)
            R.append([tuple(Vector(p) + u * w * math.cos(t) + Vector((0, 0, 1)) * 0.011 * math.sin(t)) for t in [2 * math.pi * q / 14 for q in range(14)]])
        loft_rings("Sock", R[:n - 4], mk, sharp=70)
        loft_rings("SockToe", R[n - 5:], toe, sharp=70)
        peg(x, f, z)

    # front line: a striped towel, the dad shirt, odd socks, the cape
    flat(-1.72, ya, -0.42, 0.5, 0.6, "cl_w", 2, stripes="cl_b")
    shirt(-0.98, ya, -0.42, "cl_y", 5, ("I PEAKED", "IN '62"))
    for (k, x, a, b) in ((0, -0.42, "cl_r", "cl_w"), (1, -0.2, "cl_g", "cl_o"), (2, 0.02, "cl_w", "cl_r")):
        sock(x, ya, -0.42, a, b, k)
    o = cloth("Cape", lambda v: 0.62 - 0.2 - 0.14 * v, lambda v: 0.62 + 0.2 + 0.14 * v, lambda q: ya(q) + 0.001, 0.82, -0.42, "cl_r", 9, 18, 14, 0.036)
    peg(0.46, ya, -0.42)
    peg(0.78, ya, -0.42)
    flat(1.52, ya, -0.42, 0.46, 0.52, "cl_pk", 12)
    # middle line: long johns, the boxers, a vest
    X = -1.35
    cloth("LongJohns", lambda v: X - 0.19, lambda v: X + 0.19, lambda q: yb(q) + 0.001, 0.36, 0.0, "cl_r", 3, 12, 8, 0.014)
    for s in (-1, 1):
        cloth("LongJohns", lambda v: X + (0.004 if s > 0 else -0.185) + s * 0.03 * v, lambda v: X + (0.185 if s > 0 else -0.004) + s * 0.03 * v - s * 0.0, lambda q: yb(q) - 0.35, 0.56, 0.0, "cl_r", 3 + s, 7, 10, 0.012)
        for q in (0, 1):
            peg(X + s * 0.15, yb, 0.0) if q == 0 else None
    for k in range(4):
        tb("Button", (X, yb(X) - 0.06 - 0.075 * k, -0.03), (X, yb(X) - 0.06 - 0.075 * k, 0.012), 0.0095, "cl_w", 12)
    X2 = 0.1
    BW = 0.44
    o = cloth("Boxers", lambda v: X2 - BW * (0.86 + 0.14 * v), lambda v: X2 + BW * (0.86 + 0.14 * v), lambda q: yb(q) + 0.001, 0.36, 0.0, "cl_w", 7, 22, 8, 0.02)
    hb = [o]
    for s in (-1, 1):
        hb.append(cloth("Boxers", lambda v: X2 + (0.012 + 0.02 * v if s > 0 else -BW - 0.03 * v), lambda v: X2 + (BW + 0.03 * v if s > 0 else -0.012 - 0.02 * v), lambda q: yb(q) - 0.35, 0.3, 0.0, "cl_w", 7, 12, 7, 0.026))
    def hearts(p, *_n):
        a, b = p.x / 0.135, (yb(p.x) - p.y) / 0.135
        j = math.floor(b)
        u = (a + 0.5 * (j % 2)) % 1.0 - 0.5
        v = b - j - 0.45
        u, v = u * 2.9, -v * 2.9
        return -((u * u + v * v - 0.62) ** 3 - u * u * v * v * v * 1.6) * 0.4
    for o in hb:
        densify(o, 0.018)
        paint_rules(o, [("cl_r", hearts, ["cl_w"])])
    for s in (-0.36, 0.0, 0.36):
        peg(X2 + s, yb, 0.0)
    shirt(1.42, yb, 0.0, "cl_b", 14)
    # the prop pole with its fork under the middle line
    xp = 0.86
    b = (xp, yb(xp) - 0.02, 0.0)
    tb("PropPole", (0.74, 0.0, 0.34), b, 0.0135, "cl_cane", 12)
    for s in (-1, 1):
        sweep_tube("PropFork", [(b[0], b[1] - 0.03, 0.004), (b[0] + 0.004, b[1] + 0.005, s * 0.022), (b[0] + 0.006, b[1] + 0.055, s * 0.03)], 0.0075, "cl_cane", 10)
    # the peg bag on its post
    o = sack("PegBag", (-2.205, 1.42, -0.055), 0.07, 0.17, 5, "cl_y", "cl_r", 24)
    sweep_tube("PegBagLoop", smooth_path([(-2.205, 1.59, -0.055), (-2.24, 1.68, -0.04), (-2.305, 1.72, -0.037), (-2.338, 1.71, 0.0), (-2.305, 1.715, 0.037), (-2.25, 1.67, 0.02), (-2.205, 1.59, -0.05)], 4), 0.004, "cl_tw", 8)
    # the basket on its side: woven bands over stakes, hollow, the wash spilling out
    with sub((1.2, 0.245, 0.95), yaw=25, roll=84):
        def R_(y):
            return 0.2 + 0.05 * (y + 0.18) / 0.36
        o = hoop("BasketIn", [(-0.185, R_(-0.18) - 0.012), (-0.185, R_(-0.18) - 0.004), (0.185, R_(0.18) - 0.004), (0.185, R_(0.18) - 0.012)], (0, 0, 0), "y", "cl_wk2", 40)
        tb("BasketFloor", (0, -0.19, 0), (0, -0.175, 0), 0.197, "cl_wk2", 40)
        for k in range(9):
            y = -0.17 + k * 0.0425
            o = sweep_tube("BasketBand", [((R_(y) + 0.006 * (1 if (i + k) % 2 else -1) + 0.004) * math.cos(i * math.pi / 20), y, (R_(y) + 0.006 * (1 if (i + k) % 2 else -1) + 0.004) * math.sin(i * math.pi / 20)) for i in range(40)], 0.0175, "cl_wk" if k % 4 else "cl_wk2", 6, closed=True)
        for y, r in ((-0.188, R_(-0.18) + 0.004), (0.197, R_(0.18) + 0.004)):
            sweep_tube("BasketRim", [(r * math.cos(i * math.pi / 20), y, r * math.sin(i * math.pi / 20)) for i in range(40)], 0.0185, "cl_wk2", 10, closed=True)
        for s in (-1, 1):
            sweep_tube("BasketHandle", smooth_path([(-0.07, 0.19, s * 0.25), (-0.06, 0.24, s * 0.262), (0.0, 0.262, s * 0.268), (0.06, 0.24, s * 0.262), (0.07, 0.19, s * 0.25)], 3), 0.0105, "cl_wk2", 10)
    for (x, z, r, h, mk, sd) in ((0.98, 1.02, 0.16, 0.17, "cl_w", 1), (0.75, 1.08, 0.19, 0.14, "cl_b", 2), (0.42, 1.2, 0.15, 0.09, "cl_pk", 3), (0.74, 1.3, 0.12, 0.075, "cl_w", 4)):
        def put(p, i=0, k=0, sd=sd, h=h):
            a = math.atan2(p[2], p[0])
            q = math.hypot(p[0], p[2])
            f = 1 + 0.22 * math.sin(a * 3 + sd * 2) + 0.1 * math.sin(a * 7 + sd + q * 20)
            return (p[0] * f, max(-0.0085, p[1] * (1 + 0.3 * math.sin(a * 5 + q * 26 + sd))), p[2] * f)
        noback(revolve("Heap", [(-0.0085, 0.0), (-0.0085, r), (0.012, r * 1.02), (h * 0.35, r * 0.9), (h * 0.62, r * 0.68), (h * 0.85, r * 0.42), (h, r * 0.18), (h * 0.99, 0.0)], (x, -0.0005 * (sd - 1), z), "y", mk, 34, deform=put, sharp=60), (0, -1, 0))
    for (x, z, h, k) in ((-2.2, 0.28, 0.3, 1), (2.44, -0.2, 0.34, 2), (0.0, 0.45, 0.26, 3), (-1.0, -0.6, 0.3, 4), (1.6, 1.05, 0.22, 5)):
        weeds((x, 0.0, z), 6, h, 8330 + k)
    col_parts([box_pts(-2.36, -2.24, 0.0, 1.9, -0.06, 0.06) + [(-2.3, 2.12, 0.0)], box_pts(2.24, 2.36, 0.0, 1.9, -0.06, 0.06) + [(2.3, 2.12, 0.0)],
               box_pts(0.98, 1.42, 0.0, 0.46, 0.72, 1.18)])
