# mall_bench: the laundromat's waiting bench: scooped oak slats on two cast legs with a curl at the arm,
# one slat snapped, hearts and tallies cut into the back, a bag of washing, odd socks and a magazine.
# 1.9 x 0.9 x 0.6 m, front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/sofa.py", encoding="utf-8").read())      # puff() and piping()
COLORS.update(roles({"mb_w": "wood", "mb_wd": "wood_dk", "mb_wl": "wood_lt", "mb_i": "green_deep", "mb_st": "steel_lt", "mb_bag": "wall_sky", "mb_bagd": "denim", "mb_pa": "paper", "mb_red": "red", "mb_ye": "amber", "mb_pk": "pink", "mb_k": "black", "mb_bl": "navy", "mb_gum": "lilac"}))


def mb_profile(n=3):
    """The sitter's line: (z, y) from the front roll over the seat and up the back."""
    return smooth_path([(-0.262, 0.395, 0), (-0.25, 0.437, 0), (-0.2, 0.457, 0), (-0.05, 0.446, 0), (0.1, 0.437, 0), (0.17, 0.455, 0), (0.21, 0.52, 0), (0.245, 0.65, 0), (0.285, 0.8, 0), (0.312, 0.862, 0)], n)


def mall_bench():
    at()
    P_ = mb_profile(4)
    L_ = [0.0]
    for i in range(1, len(P_)):
        L_.append(L_[-1] + math.dist(P_[i - 1], P_[i]))

    def on(d):
        d = max(0.0, min(L_[-1] - 1e-6, d))
        i = max(j for j in range(len(L_) - 1) if L_[j] <= d)
        f = (d - L_[i]) / (L_[i + 1] - L_[i])
        a, b = Vector(P_[i]), Vector(P_[i + 1])
        t = (b - a).normalized()
        return a.lerp(b, f), t
    # --- the slats: eleven, each turned to the curve, rounded, grained ------------------------------------------------------------
    n = 11
    wd = L_[-1] / n
    r = rng(4)

    def slat(k, x0, x1, seed, jag0=False, jag1=False, drop=0.0):
        c, t = on(wd * (k + 0.5))
        nrm = Vector((-t.y, t.x, 0))                           # up out of the seat
        hw = wd / 2 - 0.005
        rr = []
        xs = [x0, x0 + 0.004] + [x0 + (x1 - x0) * q / 5 for q in range(1, 5)] + [x1 - 0.004, x1]
        for i, x in enumerate(xs):
            g = 0.82 if i in (0, len(xs) - 1) and not (jag0 and i == 0) and not (jag1 and i == len(xs) - 1) else 1.0
            ring = []
            for (a, b) in dense_rrect(-hw, hw, -0.0125, 0.0125, 0.008, 4, 2, 1):
                xx = x
                if (jag1 and i == len(xs) - 1) or (jag0 and i == 0):
                    xx += (1 if jag1 else -1) * (0.035 * N3((a * 90, b * 60, seed), 1.0, seed) + 0.02 * math.sin(a * 260))
                q = c + t * (a * g) + nrm * (b * g)
                ring.append((xx, q.y - drop * abs(x - (x0 if jag1 else x1)) , q.x))
            rr.append(ring)
        o = obj_from("Slat", skin(rr, closed=True, cap0=True, cap1=True), ["mb_w"], sharp=50)
        densify(o, 0.09)
        ends = [("mb_wl", lambda p, n_: (p.x - x1 + 0.055 if jag1 else x0 + 0.055 - p.x) + 0.03 * N3(p, 30, seed), ["mb_w"])] if (jag0 or jag1) else []
        paint_rules(o, ends + [("mb_wl", lambda p, n_: 0.6 * N3((p.x * 0.14, p.y, p.z), 9, 90 + seed) + 0.2 * N3(p, 18, 3) - 0.33 + 0.12 * (n_.y > 0.7) - 0.18 * abs(p.x), ["mb_w"]), ("mb_wd", lambda p, n_: N3((p.x * 0.07, p.y, p.z), 24, 20 + seed) - 0.42, ["mb_w"])])
        resharp(o, 50.0)
    for k in range(n):
        j = r.uniform(-0.006, 0.006)
        if k == 3:                                               # snapped: the left half hangs, the right is a stub
            slat(k, -0.95 + j, -0.16, k, jag1=True, drop=0.07)
            slat(k, 0.43, 0.95 + j, k + 30, jag0=True)
        else:
            slat(k, -0.95 + j, 0.95 + j, k)
    # --- cast legs: an S from the front foot to the back foot, the curve above it, an arm with a curl --------------------------------
    for x in (-0.72, 0.72):
        sec = lambda w, h: dense_rrect(-w, w, -h, h, min(w, h) * 0.6, 3, 1, 1)

        def cast(name, path, ws, hw=0.02):
            path = [Vector(p) for p in path]
            rr = []
            for i, p in enumerate(path):
                t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                nn = Vector((0, t.z, -t.y))
                w = ws[0] + (ws[1] - ws[0]) * i / (len(path) - 1)
                rr.append([tuple(p + Vector((a, 0, 0)) + nn * b) for (a, b) in sec(hw, w)])
            o = obj_from(name, skin(rr, closed=True, cap0=True, cap1=True), ["mb_i"], sharp=50)
            rust_on(o, "mb_i", int(x * 10) + len(name), 0.3, low=0.04, stain="gunmetal", L=0.07)
            return o
        rail = []
        for i in range(17):                                       # the rib the slats are screwed to, right under them
            c, t = on(L_[-1] * (0.02 + 0.95 * i / 16))
            nrm = Vector((-t.y, t.x, 0))
            q = c - nrm * 0.0285
            rail.append((x, q.y, q.x))
        cast("SeatRib", rail, (0.017, 0.015), 0.016)
        cast("FrontLeg", smooth_path([(x, 0.02, -0.235), (x, 0.06, -0.215), (x, 0.17, -0.17), (x, 0.3, -0.18), (x, 0.415, -0.215)], 4), (0.022, 0.017))
        cast("BackLeg", smooth_path([(x, 0.02, 0.275), (x, 0.06, 0.258), (x, 0.17, 0.205), (x, 0.3, 0.17), (x, 0.43, 0.2), (x, 0.52, 0.24)], 4), (0.022, 0.016))
        cast("Stretcher", smooth_path([(x, 0.215, -0.175), (x, 0.265, -0.08), (x, 0.28, 0.02), (x, 0.26, 0.12), (x, 0.215, 0.19)], 4), (0.013, 0.013), 0.014)
        curl = []
        for i in range(16):
            a = -0.4 + i * 0.36
            q = 0.068 * (1 - i / 22)
            curl.append((x, 0.338 + q * math.sin(a), 0.02 + q * math.cos(a)))
        sweep_tube("Scroll", curl, 0.0095, "mb_i", 10)
        for (z, sg) in ((-0.235, -1), (0.275, 1)):
            rb("FootPad", x - 0.034, x + 0.034, 0.0, 0.028, z - 0.04, z + 0.04, 0.01, "mb_i")
            hexbolt("FootBolt", (x, 0.027, z + sg * 0.022), (0, 1, 0), 0.0085, "rust")
        ax = x
        for k in range(n):                                          # carriage bolts through every slat
            c, t = on(wd * (k + 0.5))
            nrm = Vector((-t.y, t.x, 0))
            q = c + nrm * 0.0125
            if k == 3:
                if x < 0:
                    q = q + Vector((0, -0.016, 0))
            tb("BoltHead", (ax, q.y - nrm.y * 0.004, q.x - nrm.x * 0.004), (ax, q.y + nrm.y * 0.0045, q.x + nrm.x * 0.0045), 0.0098, "mb_st", 10, r1=0.006)
    # --- what was cut into the back, filled in with a pen -------------------------------------------------------------------------------------
    c, t = on(wd * 8.5)
    nrm = Vector((-t.y, t.x, 0))
    face = lambda u, v, w: (u, c.y + t.y * v + nrm.y * (0.0125 + w), c.x + t.x * v + nrm.x * (0.0125 + w))
    text_mesh("Carving", "STILL WAITING", 0.052, lambda u, v, w: face(0.1 - u, v - 0.002, w - 0.0005), 0.0065, "mb_k", bold=0.02)
    c2, t2 = on(wd * 9.5)
    n2 = Vector((-t2.y, t2.x, 0))
    f2 = lambda u, v, w: (u, c2.y + t2.y * v + n2.y * (0.0125 + w), c2.x + t2.x * v + n2.x * (0.0125 + w))
    for j in range(9):                                               # days, in fives
        if j % 5 == 4:
            slab("Tally", [(-0.052, -0.016), (-0.046, -0.02), (0.018, 0.016), (0.012, 0.02)], lambda u, v, w, j=j: f2(0.5 - 0.016 * j + 0.04 - u * 1.0, v, w), -0.0005, 0.0125, "mb_k")
        else:
            slab("Tally", [(-0.0028, -0.02), (0.0028, -0.02), (0.0028, 0.02), (-0.0028, 0.02)], lambda u, v, w, j=j: f2(0.5 - 0.016 * j - u, v, w), -0.0005, 0.006, "mb_k")
    # --- the washing: a drawstring bag, slumped, a shirt sleeve out of its mouth, odd socks, a magazine ---------------------------------------------
    bx_, bz = 0.56, -0.03
    prof = [(0.45, 0.0), (0.45, 0.1), (0.456, 0.14), (0.485, 0.165), (0.54, 0.172), (0.6, 0.16), (0.66, 0.13), (0.7, 0.085), (0.715, 0.052), (0.728, 0.046), (0.745, 0.06), (0.768, 0.078), (0.773, 0.07), (0.755, 0.05), (0.735, 0.03), (0.732, 0.0)]

    def bag(p, i, k):
        d = math.hypot(p[0], p[2])
        a = math.atan2(p[2], p[0])
        y = p[1]
        f = 1 + 0.05 * N3((p[0] * 9, y * 9, p[2] * 9), 1.0, 5) + (0.07 * math.sin(11 * a) * max(0.0, 1 - abs(y - 0.715) / 0.07)) + 0.02 * math.sin(7 * a + y * 20)
        s_ = (y - 0.45) / 0.32
        q = Vector((p[0] * f, y, p[2] * f * 0.86))
        return (bx_ + q.x + 0.035 * s_ * s_, max(0.4525, y + 0.012 * math.sin(2 * a) * s_), bz + q.z + 0.03 * s_)
    o = revolve("WashBag", prof, (0, 0, 0), "y", "mb_bag", 40, deform=bag, sharp=75)
    densify(o, 0.04)
    paint_rules(o, [("mb_bagd", lambda p, n_: 0.026 - abs(p.y - 0.565), ["mb_bag"]), ("mb_bagd", lambda p, n_: 0.009 - abs(p.y - 0.615), ["mb_bag"])])
    cx_, cz_ = bx_ + 0.035 * 0.72, bz + 0.026
    sweep_tube("BagCord", [(cx_ + 0.056 * math.cos(a), 0.724 + 0.004 * math.sin(2 * a), cz_ + 0.05 * math.sin(a)) for a in [2 * math.pi * i / 24 for i in range(24)]], 0.0055, "mb_pa", 7, closed=True)
    sweep_tube("BagCord", smooth_path([(cx_ - 0.02, 0.724, cz_ - 0.05), (cx_ - 0.035, 0.7, cz_ - 0.1), (cx_ - 0.05, 0.63, cz_ - 0.155), (cx_ - 0.045, 0.565, cz_ - 0.163), (cx_ - 0.065, 0.52, cz_ - 0.168)], 4), 0.0048, "mb_pa", 7)
    ball3("CordKnot", (cx_ - 0.065, 0.515, cz_ - 0.168), 0.0105, "mb_pa", 10, 1.1, rings=5)

    def sock(c, yaw, mk, band, lift=0.0):
        with sub(c, yaw=yaw):
            path = [(0.0, 0.0, 0.1), (0.0, 0.0, 0.06), (0.0, 0.001, 0.0), (0.006, 0.0, -0.045), (0.03, 0.0, -0.075), (0.07, 0.0, -0.085), (0.1, 0.0, -0.08)]
            ws = [0.031, 0.029, 0.027, 0.032, 0.033, 0.029, 0.017]
            pp = smooth_path(path, 3)
            rr = []
            for i, p in enumerate(pp):
                t_ = (Vector(pp[min(i + 1, len(pp) - 1)]) - Vector(pp[max(i - 1, 0)])).normalized()
                s_ = Vector((t_.z, 0, -t_.x))
                f = i / (len(pp) - 1) * (len(ws) - 1)
                w = ws[int(f)] + (ws[min(int(f) + 1, len(ws) - 1)] - ws[int(f)]) * (f - int(f))
                rr.append([tuple(Vector(p) + s_ * (w * math.cos(b)) + Vector((0, 0.0105 + 0.0105 * math.sin(b) + 0.002 * math.sin(i), 0))) for b in [2 * math.pi * q / 14 for q in range(14)]])
            o = obj_from("Sock", skin(rr, closed=True, cap0=True, cap1=True), [mk], sharp=70)
            densify(o, 0.02)
            yy = math.radians(yaw)
            loc = lambda p: ((p.x - c[0]) * math.sin(yy) + (p.z - c[2]) * math.cos(yy))
            paint_rules(o, [(band, lambda p, n_: 0.006 - abs(loc(p) - 0.083), [mk]), (band, lambda p, n_: 0.006 - abs(loc(p) - 0.062), [mk])])
    sock((0.22, 0.4625, -0.1), 24, "mb_pa", "mb_red")
    sock((0.86, 0.0, -0.16), -60, "mb_ye", "mb_bl")
    with sub((-0.44, 0.4585, -0.13), yaw=-17, pitch=-3):
        for s in (-1, 1):                                           # an open magazine, spine up: two leaves
            rr = []
            for (u, y) in ((0.0, 0.036), (0.02, 0.04), (0.06, 0.028), (0.115, 0.008), (0.135, 0.002)):
                rr.append([(s * u, y + d, z) for (d, z) in ((0.0, -0.1), (0.007, -0.1), (0.007, 0.1), (0.0, 0.1))])
            obj_from("Magazine", skin(rr, closed=True, cap0=True, cap1=True), ["mb_red"], sharp=50)
        text_mesh("MagTitle", "LINT", 0.05, lambda u, v, w: (-0.066 - u * 0.95, 0.0335 - u * 0.345 + w, v - 0.055), 0.0062, "mb_pa", bold=0.03)
    for (x, k) in ((-0.2, 2), (0.15, 5)):                            # gum under the front edge, of course
        ball3("Gum", (x, 0.4, -0.2575), 0.012, "mb_pk" if k == 2 else "mb_gum", 10, 0.8, rings=5)
    colhull(0, [(x, y, z) for x in (-0.95, 0.95) for (y, z) in ((0.0, -0.25), (0.0, 0.3), (0.47, -0.25), (0.47, 0.2), (0.86, 0.345))])
