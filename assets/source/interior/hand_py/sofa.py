# sofa: the laundromat flats' mustard couch: rolled arms, a button-tufted back, three seat cushions
# that have had a life (one sat through, one split over its spring with the wadding out, one turned
# over), a crocheted throw on the back and a remote nobody will find. 2 x 0.88 x 0.88 m, front to -z.
COLORS.update(roles({"so_f": "brass", "so_lt": "wood_lt", "so_dk": "caramel", "so_pipe": "wood_dk", "so_wood": "wood_dk", "so_stuff": "paper", "so_in": "soil", "so_steel": "steel", "so_black": "black",
                     "so_red": "red_dk", "so_grn": "green_deep", "so_cream": "wall_cream", "so_tl": "navy", "so_st": "steel_lt", "so_patch": "denim"}))


def puff(base, c, hx, hy, hz, r, mk, seed, crown=0.03, sag=None, n=9, put=None, wob=0.006, sharp=70, bottom=True):
    """A stuffed cushion: a rounded box whose faces belly out by crown, a little uneven. sag(x, z) -> m
    pushes its top down. put bends or tilts the finished points. Local frame: y up, centered on c."""
    put = put or (lambda p: p)
    rings = []
    prof = [(-hy, r + 0.03), (-hy + r * 0.3, r * 0.3), (-hy + r, 0.0), (0.0, -0.006), (hy - r, 0.0), (hy - r * 0.3, r * 0.3), (hy, r)]
    if hy <= r * 1.02:
        prof = [(-hy, r + 0.03), (-hy * 0.7, r * 0.3), (0.0, -0.004), (hy * 0.7, r * 0.3), (hy, r)]
    for (y, i) in prof:
        rings.append((y, i, 0.0))
    for k in (0.75, 0.5, 0.25):
        rings.append((hy, r + (1 - k) * (min(hx, hz) - r - 0.02), 1.0))
    out = []
    for (y, i, top) in rings:
        ring = []
        for (x, z) in dense_rrect(-hx + i, hx - i, -hz + i, hz - i, max(0.015, 0.06 - i), 4, n, n):
            a, b = abs(x) / hx, abs(z) / hz
            e = (1 - min(1, a) ** 2.6) * (1 - min(1, b) ** 2.6)
            yy = y + (crown * e if y >= hy - 1e-6 else 0.0)
            f = 1 + 0.02 * math.cos(math.pi * y / (2 * hy))
            px, pz = x * f, z * f
            if sag and y > 0:
                yy -= sag(x, z) * (y / hy)
            q = (px * 3.1 + seed, yy * 4.0, pz * 3.1)
            yy += wob * N3(q, 2.4, seed) * (1.0 if y > -hy + 1e-6 else 0.0)
            ring.append(put((c[0] + px, c[1] + yy, c[2] + pz)))
        out.append(ring)
    return obj_from(base, skin(out, closed=True, cap0=bottom, cap1=True), [mk], sharp=sharp)


def piping(base, c, hx, hz, y, mk, put=None, r=0.0058, rr=0.06, n=6, sag=None):
    put = put or (lambda p: p)
    P = [put((c[0] + x, c[1] + y - (sag(x, z) if sag else 0.0), c[2] + z)) for (x, z) in dense_rrect(-hx, hx, -hz, hz, rr, 4, n, n)]
    sweep_tube(base, P, r, mk, 6, closed=True)


def worn(o, base, lt, dk, seed, level=0.28, L=0.06, extra=()):
    densify(o, L)
    paint_rules(o, list(extra) + [(lt, lambda p, n: N3(p, 4.2, seed) + 0.3 * N3(p, 13, seed + 3) - level + 0.25 * max(0.0, n.y - 0.6), [base]),
                                  (dk, lambda p, n: N3(p, 3.4, seed + 8) + 0.35 * N3(p, 11, seed + 5) - level - 0.06 + 0.45 * max(0.0, 0.2 - p.y) * 4, [base])])
    return o


def sofa():
    at()
    f, lt, dk = "so_f", "so_lt", "so_dk"
    # --- turned feet ------------------------------------------------------------------------------------------------
    for (x, z) in ((-0.87, -0.34), (0.87, -0.34), (-0.87, 0.36), (0.87, 0.36), (0.0, -0.34)):
        revolve("Foot", [(0, 0), (0, 0.017), (0.006, 0.02), (0.02, 0.019), (0.045, 0.028), (0.07, 0.034), (0.082, 0.028), (0.088, 0.032), (0.11, 0.032), (0.11, 0)], (x, 0, z), "y", "so_wood", 20)
    # --- the frame: a padded box, its front rail sagging in the middle, a row of brass nails ------------------------
    rings = []
    for (y, i) in ((0.106, 0.03), (0.11, 0.008), (0.126, 0.0), (0.3, 0.0), (0.335, 0.012), (0.345, 0.04)):
        rings.append([(x, y - 0.014 * (1 - (x / 0.9) ** 2) * (0.0 if y > 0.2 else 1.0), z) for (x, z) in dense_rrect(-0.94 + i, 0.94 - i, -0.415 + i, 0.415 - i, 0.04, 4, 16, 6)])
    worn(obj_from("Frame", skin(rings, closed=True, cap0=True, cap1=True), [f], sharp=50), f, lt, dk, 5, 0.46, 0.09)
    for k in range(43):
        x = -0.78 + k * 1.56 / 42
        if k in (12, 13, 29):
            continue
        ball3("Nail", (x, 0.135 - 0.014 * (1 - (x / 0.9) ** 2), -0.4155), 0.0085, "so_steel", 7, 0.6, rings=3)
    # --- the back: one long padded panel, rolled over at the top, three rows of buttons pulled deep -------------------
    BT = [(-0.63 + 0.18 * i + (0.09 if r_ % 2 else 0.0), 0.53 + 0.1 * r_) for r_ in range(3) for i in range(8) if not (r_ % 2 and i == 7)]

    def back(x, y, tuft=True):
        """Depth of the back's front face at (x, y): tufted, slumped."""
        d = min(math.hypot((x - bx) / 1.0, (y - by) / 0.8) for (bx, by) in BT)
        t = 0.026 * (1 - math.exp(-(d / 0.042) ** 2)) if tuft else 0.0265
        return 0.215 - 0.03 * (y - 0.45) / 0.4 * -1 - t - 0.02 * math.sin(min(1, max(0, (y - 0.4) / 0.45)) * math.pi)
    nx, rows = 66, []
    for j in range(17):
        y = 0.36 + 0.4 * j / 16
        rows.append([(-0.8 + 1.6 * i / nx, y, back(-0.8 + 1.6 * i / nx, y)) for i in range(nx + 1)])
    zt = lambda x: back(x, 0.76)
    for q in range(1, 9):                                       # over the top in a roll
        a = math.pi * q / 8
        rows.append([(x, 0.76 + (0.1 + 0.012 * math.sin(x * 4 + 1)) * math.sin(a), zt(x) + (0.42 - zt(x)) * (1 - math.cos(a)) / 2) for x in [-0.8 + 1.6 * i / nx for i in range(nx + 1)]])
    rows += [[(-0.8 + 1.6 * i / nx, y, 0.43) for i in range(nx + 1)] for y in (0.6, 0.3)]
    ringed = [[(r_[0][0] - 0.0, r_[0][1], r_[0][2])] + r_ for r_ in rows]
    bm = skin(ringed, closed=False)
    worn(obj_from("Back", bm, [f], sharp=80), f, lt, dk, 9, 0.46, 0.08)
    for k, (bx, by) in enumerate(BT):
        if k in (3, 17):
            sweep_tube("Thread", [(bx, by, back(bx, by) + 0.004), (bx + 0.006, by - 0.012, back(bx, by) - 0.012), (bx - 0.004, by - 0.035, back(bx, by - 0.035) - 0.005)], 0.0016, "so_stuff", 5)
            continue
        revolve("Button", [(0.006, 0.0), (0.006, 0.0125), (-0.002, 0.0135), (-0.0075, 0.009), (-0.0085, 0.0)], (bx, by, back(bx, by) - 0.001), "z", dk, 12)
    # --- the arms: rolled, pleated at the front round a button --------------------------------------------------------
    for s in (-1, 1):
        sag_ = 0.014 if s > 0 else 0.0
        sec = [(-0.085, 0.093), (-0.09, 0.2), (-0.088, 0.42), (-0.1, 0.47)] + [(-0.004 + 0.112 * math.cos(q), 0.56 - sag_ + 0.1 * math.sin(q)) for q in [math.radians(208 - 11.5 * k) for k in range(21)]] + [(0.078, 0.47), (0.08, 0.2), (0.08, 0.093)]
        rr = []
        for (z, k) in ((-0.4245, 0.8), (-0.432, 0.9), (-0.434, 0.965), (-0.425, 1.0), (-0.3, 1.0), (-0.1, 0.99), (0.1, 1.0), (0.3, 1.0), (0.415, 1.0), (0.424, 0.95)):
            cy = 0.35
            rr.append([(s * (0.883 + a * k), cy + (b - cy) * k if b > 0.15 else max(0.093, cy + (b - cy) * k), z) for (a, b) in sec])
        o = obj_from("Arm", skin(rr, closed=True, cap0=True, cap1=True), [f], sharp=52)
        worn(o, f, lt, dk, 13 + s, 0.4, 0.07, extra=[("so_stuff", lambda p, n, s=s: 0.045 - math.hypot((p.x - 0.86) * 0.9, (p.z + 0.2) * 0.55) + 0.02 * N3(p, 30, 4) if s > 0 and p.y > 0.6 else -1.0, [f, lt, dk])])
        for q in range(18):                                     # the pleats of the roll's face
            a = 2 * math.pi * q / 18 + 0.1
            c_ = (s * 0.879, 0.555 - sag_, -0.432)
            p0, p1 = [(c_[0] + r_ * math.cos(a), c_[1] + r_ * 0.92 * math.sin(a), -0.4345 + 0.003 * (r_ > 0.05)) for r_ in (0.014, 0.084)]
            tb("Pleat", p0, p1, 0.0048, dk, 6, r1=0.0022)
        revolve("ArmButton", [(0.004, 0), (0.004, 0.0165), (-0.004, 0.0175), (-0.0095, 0.011), (-0.0105, 0)], (s * 0.879, 0.555 - sag_, -0.4345), "z", dk, 18)
    # --- three seat cushions, each with its own trouble ---------------------------------------------------------------
    pit = lambda x, z: 0.05 * math.exp(-((x / 0.13) ** 2 + ((z - 0.02) / 0.17) ** 2))
    cs = [((-0.53, 0.412, -0.1), 3, None, 1.5), ((0.0, 0.405, -0.105), 8, pit, 0.0), ((0.53, 0.413, -0.095), 12, None, -2.0)]
    for k, (c, sd, sg_, yw) in enumerate(cs):
        t = math.radians(yw)

        def put(p, c=c, t=t):
            dx, dz = p[0] - c[0], p[2] - c[2]
            return (c[0] + dx * math.cos(t) - dz * math.sin(t), p[1], c[2] + dx * math.sin(t) + dz * math.cos(t))
        o = puff("Seat", c, 0.26, 0.068, 0.315, 0.026, f, sd, 0.026 if k != 1 else 0.012, sg_, 9, put)
        rip = None
        if k == 2:                                              # split across the middle, wadding pushed up by a spring
            rip = [("so_in", lambda p, n, c=c: 0.062 - abs((p.x - c[0] + 0.02) * 0.42 + (p.z - c[2]) * 0.2) * 1.9 - 0.35 * abs(p.z - c[2] - 0.0) + 0.02 * N3(p, 22, 6) if p.y > c[1] + 0.05 and n.y > 0.5 else -1.0, [f, lt, dk])]
        if k == 0:
            rip = [("so_pipe", lambda p, n, c=c: 0.085 - math.hypot(p.x - c[0] + 0.06, (p.z - c[2] + 0.1) * 1.2) + 0.03 * N3(p, 9, 2) if n.y > 0.4 else -1.0, [f, lt, dk])]
        worn(o, f, lt, dk, 20 + sd, 0.42, 0.055, extra=rip or ())
        for y in (0.05, -0.05):
            piping("Piping", c, 0.263, 0.318, y, dk, put, 0.0075, 0.058, 5, (lambda x, z, s_=sg_: 0.4 * s_(x, z)) if sg_ and y > 0 else None)
    rnd = random.Random(4)                                      # the wadding: soft lumps in and over the tear
    for (x, z, r) in ((0.5, -0.1, 0.05), (0.555, -0.16, 0.042), (0.48, -0.03, 0.042), (0.535, -0.06, 0.036), (0.45, -0.17, 0.028), (0.585, -0.1, 0.028), (0.6, -0.235, 0.022)):
        sd = rnd.randrange(99)
        revolve("Wadding", [(-0.6, 0.0), (-0.45, 0.75), (0.0, 1.0), (0.4, 0.86), (0.75, 0.5), (0.9, 0.0)], (0, 0, 0), "y", "so_stuff", 14,
                deform=lambda p, i, k, r=r, sd=sd, c=(x, 0.489, z): tuple(c[a] + q * r * (1 + 0.45 * N3((p[0] * 1.3 + sd, p[1] * 1.3, p[2] * 1.3), 1.4, 3)) * (0.8 if a == 1 else 1.0) for a, q in enumerate(p)), sharp=80)
    sweep_tube("Spring", [(0.525 + (0.03 - 0.0012 * i / 3) * math.cos(i * math.pi / 5) + i * 0.0006, 0.475 + i * 0.00235, -0.1 + (0.03 - 0.0012 * i / 3) * math.sin(i * math.pi / 5)) for i in range(46)], 0.0032, "so_steel", 7)
    # --- the crocheted throw over the back's left half, in stripes, with a fringe ---------------------------------------
    path = [(y, back(-0.45, y, False) - 0.008) for y in (0.5, 0.56, 0.62, 0.68, 0.74)]
    for q in range(1, 8):
        a = math.pi * q / 8
        path.append((0.76 + 0.123 * math.sin(a), zt(-0.45) + (0.42 - zt(-0.45)) * (1 - math.cos(a)) / 2 + 0.013 * (-math.cos(a))))
    path += [(0.74, 0.4375), (0.66, 0.438), (0.6, 0.438)]
    P = smooth_path([(0.0, y, z) for (y, z) in path], 4)
    bands = ("so_red", "so_cream", "so_tl", "so_cream", "so_grn", "so_cream")
    x0, x1, N_ = -0.72, -0.22, 20
    keys = list(dict.fromkeys(bands))

    def th(i, j, lift=0.0):
        u = i / N_
        p = P[j]
        q0, q1 = P[max(0, j - 1)], P[min(len(P) - 1, j + 1)]
        t = Vector((0, q1[1] - q0[1], q1[2] - q0[2])).normalized()
        n_ = Vector((0, t.z, -t.y))
        w = 0.0035 * math.sin(u * 19 + j * 0.2) + lift
        sk = 0.05 * (0.5 - j / len(P))
        return (x0 + (x1 - x0) * u + sk, p[1] + n_.y * w, min(0.4395, p[2] + n_.z * w))
    bm = skin([[th(i, j) for i in range(N_ + 1)] for j in range(len(P))], closed=False)
    bm.faces.ensure_lookup_table()
    ys = [0.0]                                                  # the stripes run across: one color a row or two, counted along the throw
    for j in range(1, len(P)):
        ys.append(ys[-1] + (Vector(P[j]) - Vector(P[j - 1])).length)
    inv_ = {}
    for j in range(len(P)):
        for i in range(N_ + 1):
            inv_[tuple(round(q, 4) for q in th(i, j))] = j
    for f_ in bm.faces:
        js = [inv_.get(tuple(round(q, 4) for q in b2g(v.co)), 0) for v in f_.verts]
        f_.material_index = min(js) % len(bands)
    o = obj_from("Throw", bm, list(bands), sharp=80)
    thicken(o, 0.007)
    for i in range(0, N_ + 1):
        a = th(i, 0)
        tb("Fringe", (a[0], a[1] + 0.006, a[2] - 0.003), (a[0] + 0.004 * math.sin(i * 2.3), a[1] - 0.045, back(a[0], a[1] - 0.045) - 0.006), 0.0042, "so_cream", 6, r1=0.0055)
    # --- a bolster-like throw pillow, and the remote down the side of the split cushion ----------------------------------
    with sub((0.6, 0.6, 0.06), yaw=-16, pitch=-64, roll=6):
        hp = 0.175
        rings = []
        for (w, k) in ((-0.062, 0.25), (-0.052, 0.55), (-0.03, 0.85), (-0.008, 0.985), (0.0, 1.0), (0.008, 0.985), (0.03, 0.85), (0.052, 0.55), (0.062, 0.25)):
            R_ = []
            for q in range(40):
                a = 2 * math.pi * q / 40
                cx, cz = math.cos(a), math.sin(a)
                m = (abs(cx) ** 5 + abs(cz) ** 5) ** (-0.2)
                pinch = 1 - 0.07 * (1 - abs(math.cos(2 * a)) ) * 0 - 0.06 * abs(math.cos(2 * a)) ** 2
                R_.append((hp * m * cx * k * pinch, w, hp * m * cz * k * pinch))
            rings.append(R_)
        o = obj_from("Pillow", skin(rings, closed=True, cap0=True, cap1=True), ["so_tl"], sharp=80)
        xf = _XF[0]
        inv = xf[0].inverted()
        loc = lambda p: inv @ (Vector(p) - xf[1])
        densify(o, 0.026)
        paint_rules(o, [("so_cream", lambda p, n, c=c: 0.02 - abs(loc(p).x - c), ["so_tl"]) for c in (-0.075, 0.075)] + [("so_red", lambda p, n: 0.024 - abs(loc(p).x), ["so_tl"])])
    with sub((0.265, 0.49, -0.2), yaw=14, roll=58):
        rb("Remote", -0.023, 0.023, -0.009, 0.009, -0.08, 0.08, 0.006, "so_black")
        for i in range(3):
            for j in range(4):
                tb("RemoteKey", (-0.012 + i * 0.012, 0.008, -0.01 + j * 0.017), (-0.012 + i * 0.012, 0.0122, -0.01 + j * 0.017), 0.0042, "so_stuff" if (i, j) != (0, 3) else "so_red", 8)
    colbox(0, -0.98, 0.98, 0.0, 0.88, -0.44, 0.44)
