# bench: a park bench on three cast-iron frames with scrolls, its slats chipped from green paint to
# gray wood. One seat slat snapped and hangs, the plaque remembers Doris. bench_b is the same
# casting in black and red with a back slat gone, a newspaper bed and somebody's blanket.
# 1.8 x 0.85 x 0.6 m, solid (the old collision), the seat edge to -z.
COLORS.update(roles({"bn_iron": "green_deep", "bn_iron_b": "iron", "bn_paint": "green_dk", "bn_paint_b": "red_dk", "bn_wood": "wood_lt", "bn_wood2": "wood", "bn_split": "cardboard", "bn_bolt": "steel_dk",
                     "bn_brass": "brass", "bn_ink": "black", "bn_gum": "pink", "bn_lime": "white", "bn_conc": "concrete_dk", "bn_news": "wall_cream", "bn_blank": "wall_mauve", "bn_blank2": "maroon", "bn_photo": "stone_dk", "bn_cup": "paper"}))


def bn_spline(pts, n=5):
    """Catmull-Rom through 2D points."""
    q = [Vector((a, b)) for (a, b) in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * q[i]) + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return out + [q[-2]]


def bn_bar(base, x, pts, w, t, mk, t1=None, n=5):
    """A cast bar in the plane at x, along a curve (z, y): w wide along x, t thick (to t1)."""
    path = bn_spline(pts, n)
    rings = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        e = Vector((-d.y, d.x))
        k = i / (len(path) - 1)
        th = t + ((t1 if t1 is not None else t) - t) * k
        rings.append([(x + a, p.y + e.y * b, p.x + e.x * b) for (a, b) in rrect(-w / 2, w / 2, -th / 2, th / 2, min(w, th) * 0.32, 3)])
    return loft_rings(base, rings, mk, sharp=50)


def bn_curl(c, r0, r1, a0, a1, n=13):
    return [(c[0] + (r0 + (r1 - r0) * k / n) * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + (r0 + (r1 - r0) * k / n) * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def bn_slat(base, x0, x1, c, pitch, h, t, paint, seed, sag=0.0, bare=0.0, ends=(False, False)):
    """One board along x: c is its (y, z) center, h across, t thick, softened edges, bowed by years;
    a True end is a break, left splintered."""
    n = max(3, int((x1 - x0) / 0.12))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    rings = []
    sec = rrect(-h / 2, h / 2, -t / 2, t / 2, 0.007, 3)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        bow = 0.003 * math.sin(x * 3.1 + seed) + sag * ((x - x0) / (x1 - x0)) ** 1.6
        ring = []
        for (j, (a, b)) in enumerate(sec):
            xx = x
            if (i == n and ends[1]) or (i == 0 and ends[0]):
                xx += (0.05 * math.sin(a * 260 + seed) + 0.03 * math.sin(a * 610)) * (1 if i else -1) * 0.8
            ring.append((xx, c[0] + bow + b * cp + a * sp, c[1] + a * cp - b * sp))
        rings.append(ring)
    o = loft_rings(base, rings, paint, sharp=45)
    densify(o, 0.06)
    g = lambda p, k: N3((p.x * 1.6, p.y * 11, p.z * 11), 1.0, seed * 1.7) + 0.5 * N3((p.x * 5, p.y * 34, p.z * 34), 1.0, seed) - 0.27 + bare + k
    tips = lambda p: max([0.12 - abs(p.x - e) / 0.35 for (e, br) in ((x0, ends[0]), (x1, ends[1])) if br] + [-1.0])
    paint_rules(o, [("bn_wood", lambda p, n_: max(g(p, 0.0), tips(p)), [paint]), ("bn_wood2", lambda p, n_: N3((p.x * 2, p.y * 40, p.z * 40), 1.0, seed + 5) - 0.22, ["bn_wood"])])
    return o


SEAT = [(-0.238, 0.449, 10), (-0.163, 0.4435, 4), (-0.088, 0.437, 3), (-0.013, 0.433, 2), (0.062, 0.4335, -3)]       # z, y, pitch
BACK = [(0.541, 0.166, 76), (0.643, 0.193, 74), (0.745, 0.226, 70)]                                             # y, z, pitch


def bn_make(v):
    iron, paint = ("bn_iron", "bn_paint") if v == 0 else ("bn_iron_b", "bn_paint_b")
    at()
    for x in (-0.82, 0.0, 0.82):
        mid = x == 0.0
        w = 0.042
        rear = [(0.262, 0.012), (0.238, 0.1), (0.196, 0.22), (0.168, 0.33), (0.165, 0.42), (0.18, 0.52), (0.209, 0.64), (0.243, 0.755), (0.262, 0.81), (0.283, 0.833), (0.297, 0.818), (0.287, 0.8)]
        parts = [bn_bar("Frame", x, rear, w, 0.036, iron, 0.019)]
        parts.append(bn_bar("Frame", x, [(-0.235, 0.418), (-0.16, 0.413), (-0.05, 0.404), (0.06, 0.402), (0.175, 0.408)], w, 0.03, iron))
        if mid:
            parts.append(bn_bar("Frame", x, [(-0.252, 0.012), (-0.232, 0.1), (-0.212, 0.22), (-0.216, 0.33), (-0.228, 0.418)], w, 0.032, iron))
        else:
            parts.append(bn_bar("Frame", x, [(-0.252, 0.012), (-0.232, 0.1), (-0.212, 0.22), (-0.216, 0.33), (-0.232, 0.44), (-0.252, 0.53), (-0.258, 0.585), (-0.238, 0.624), (-0.19, 0.637), (-0.08, 0.632), (0.06, 0.63), (0.2, 0.626)], w, 0.032, iron, 0.026))
            o = bn_bar("ArmPad", x, [(-0.262, 0.606), (-0.235, 0.638), (-0.18, 0.651), (-0.07, 0.646), (0.06, 0.643), (0.17, 0.641)], 0.058, 0.017, iron, 0.014)
            parts.append(o)
            parts.append(bn_bar("Scroll", x, [(0.186, 0.6), (0.12, 0.585), (0.03, 0.5)] + bn_curl((-0.055, 0.532), 0.066, 0.018, -35, -395, 12), 0.026, 0.017, iron, 0.011, 3))
            parts.append(bn_bar("Scroll", x, [(-0.243, 0.5), (-0.2, 0.478)] + bn_curl((-0.172, 0.515), 0.036, 0.013, -90, 180, 8), 0.024, 0.014, iron, 0.01, 3))
        parts.append(bn_bar("Scroll", x, [(-0.212, 0.2), (-0.15, 0.27)] + bn_curl((-0.102, 0.318), 0.058, 0.017, 130, -190, 11), 0.026, 0.017, iron, 0.011, 3))
        parts.append(bn_bar("Scroll", x, [(0.2, 0.2), (0.13, 0.27)] + bn_curl((0.07, 0.318), 0.058, 0.017, 50, 370, 11), 0.026, 0.017, iron, 0.011, 3))
        parts.append(bn_bar("Scroll", x, [(-0.215, 0.195), (-0.1, 0.228), (0.0, 0.236), (0.1, 0.228), (0.2, 0.195)], 0.026, 0.016, iron))
        tb("Rosette", (x - 0.02, 0.247, -0.016), (x + 0.02, 0.247, -0.016), 0.026, iron, 24)
        tb("RosetteHub", (x - 0.026, 0.247, -0.016), (x + 0.026, 0.247, -0.016), 0.011, "rust", 14)
        for (k, o) in enumerate(parts):
            rust_on(o, iron, 3 + k * 5 + int(x * 10), 0.28, low=0.03, k=10, L=0.05)
        for z in (-0.252, 0.262):
            o = rb("FootPad", x - 0.045, x + 0.045, 0.0, 0.018, z - 0.034, z + 0.034, 0.006, "rust" if z > 0 else iron)
            tb("FootBolt", (x + 0.03, 0.014, z), (x + 0.03, 0.027, z), 0.009, "rust", 6)
    bolts = []
    for i, (z, y, pt) in enumerate(SEAT):
        if v == 0 and i == 1:     # snapped left of the middle: the long end hangs to the rail, the short one kicked up
            bn_slat("Slat", -0.885, -0.31, (y, z), pt, 0.062, 0.027, paint, 2, sag=-0.05, bare=0.12, ends=(False, True))
            bn_slat("Slat", -0.2, 0.885, (y, z), pt, 0.062, 0.027, paint, 3, bare=0.04, ends=(True, False))
        else:
            bn_slat("Slat", -0.885, 0.885, (y, z), pt, 0.062, 0.027, paint, 10 + i + 40 * v, bare=0.08 if i == 0 else 0.0)
        for x in (-0.82, 0.0, 0.82):
            bolts.append(((x, y + 0.0125, z), (0.0, 1.0, math.sin(math.radians(pt)) * -0.1)))
    for i, (y, z, pt) in enumerate(BACK):
        if v == 1 and i == 1:     # one end let go: it hangs on its last bolt, down behind the seat
            at((0.82, y, z), roll=0.0)
            at()
            bn_slat("BackSlat", 0.42, 0.885, (y, z), pt, 0.078, 0.026, paint, 25, bare=0.1, ends=(True, False))
            bolts.append(((0.82, y + 0.003, z - 0.0125), (0, 0.25, -1)))
            for x in (-0.82, 0.0):      # the empty holes
                tb("EmptyBolt", (x, y, z - 0.004), (x, y + 0.004, z - 0.018), 0.005, "rust", 8)
            continue
        bn_slat("BackSlat", -0.885, 0.885, (y, z), pt, 0.078, 0.026, paint, 20 + i + 40 * v, bare=0.05 if i == 2 else 0.0)
        for x in (-0.82, 0.0, 0.82):
            bolts.append(((x, y + 0.003, z - 0.0125), (0, 0.25, -1)))
    for k, (c, d) in enumerate(bolts):     # domed carriage bolts
        d = Vector(d).normalized()
        c = Vector(c)
        tb("Bolt", tuple(c - d * 0.004), tuple(c + d * 0.0075), 0.0105, "rust" if k % 4 == 1 else "bn_bolt", 12)
        tb("BoltDome", tuple(c + d * 0.007), tuple(c + d * 0.011), 0.0095, "rust" if k % 4 == 1 else "bn_bolt", 12, r1=0.005)
    # gum under the seat edge, a dropping, weeds where nobody mows
    if v == 0:
        # the plaque on the middle back slat, tilted with it
        y, z, pt = BACK[1]
        n_ = Vector((0, math.cos(math.radians(pt)), -math.sin(math.radians(pt))))
        up = Vector((0, math.sin(math.radians(pt)), math.cos(math.radians(pt))))
        pl = lambda a, b, w: tuple(Vector((-a - 0.3, y, z)) + up * b + n_ * (0.0115 + w))
        slab("Plaque", rrect(-0.115, 0.115, -0.031, 0.031, 0.007, 4), pl, -0.004, 0.0095, "bn_brass")
        text_mesh("PlaqueText", "DORIS SAT HERE", 0.0145, lambda a, b, w: pl(a, b + 0.0115, w + 0.0092), 0.0025, "bn_ink", bold=0.012)
        text_mesh("PlaqueText", "AND DISAPPROVED", 0.0115, lambda a, b, w: pl(a, b - 0.0125, w + 0.0092), 0.0025, "bn_ink")
        for (s, t) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            tb("PlaqueScrew", pl(s * 0.106, t * 0.023, 0.008), pl(s * 0.106, t * 0.023, 0.0118), 0.0045, "bn_bolt", 10)
        blot("Dropping", (0.46, 0.4455, 0.058), 0.026, 0.02, 4.4, "bn_lime", 0.0068, 0.5, 20)
        for (a, b, c_) in (((0.1, 0.0), (0.128, 0.0), 0), ((0.114, -0.013), (0.114, 0.013), 0), ((0.15, -0.01), (0.15, 0.012), 0), ((0.15, -0.01), (0.17, -0.004), 0)):     # somebody's initials
            p0, p1 = (a[0] + 0.1, 0.4515 - 0.0, -0.088 + a[1]), (b[0] + 0.1, 0.4515, -0.088 + b[1])
            tb("Carving", p0, p1, 0.0024, "bn_ink", 6)
        tb("Gum", (-0.55, 0.429, -0.262), (-0.55, 0.43, -0.274), 0.012, "bn_gum", 12, r1=0.006)
    else:
        # the newspaper bed: sheets lapped along the seat, the blanket bunched at one end and hanging off
        for (k, (x, yw, w_)) in enumerate(((-0.12, 4, 0.2), (0.2, -5, 0.19), (0.46, 3, 0.17))):
            base_y = 0.4705 + 0.005 * k
            f = lambda a, b, w, x=x, yw=yw, by=base_y, k=k: (x + a * math.cos(math.radians(yw)) + b * math.sin(math.radians(yw)),
                                                         by + w + 0.004 * N3((a * 2, k, b), 9, 2) - (0.0 if b > -0.205 else 1.9 * (-0.205 - b)) + 0.05 * max(0.0, b - 0.11), -0.07 + (b if b > -0.21 else -0.21 - (-0.21 - b) * 0.1) - a * math.sin(math.radians(yw)))
            with world():
                lay(slab("News", rrect(-w_, w_, -0.25 - 0.015 * k, 0.15, 0.004, 2), lambda a, b, w: (a, w, b), -0.0024, 0.0035, "bn_news"), lambda a, w, b, f=f: f(a, b, w), 0.05)
                for r in range(5):
                    for c_ in range(2):
                        lay(slab("NewsLine", rrect(-w_ * 0.88 + c_ * w_ * 0.95, -w_ * 0.88 + c_ * w_ * 0.95 + w_ * 0.78, -0.13 + 0.047 * r, -0.13 + 0.047 * r + (0.026 if (r + k) % 3 == 0 and c_ == 0 else 0.009), 0.002, 1), lambda a, b, w: (a, w, b), 0.0034, 0.0115, "bn_photo" if r % 3 else "bn_ink"), lambda a, w, b, f=f: f(a, b, w), 0.06)
        def cloth(a, b, w):
            x = -0.62 + a + 0.015 * math.sin(b * 22)
            fold = 0.022 * (0.5 + 0.5 * math.sin(a * 34 + 1.4 * math.sin(b * 9))) * (0.6 + 0.6 * max(0.0, min(1.0, (b + 0.3) / 0.3)))
            z = -0.07 + b
            y = 0.467 + fold
            if z < -0.262:       # over the edge, down towards the ground
                d = -0.262 - z
                return (x + 0.1 * d * math.sin(a * 9), 0.452 - d * 0.97, -0.277 - fold * 0.55 - w)
            e = max(0.0, min(1.0, (z + 0.262) / 0.03))
            return (x, 0.452 + (y - 0.452) * e + w * e, z - w * (1 - e) - (0.015 + fold * 0.55) * (1 - e))
        with world():
            o = slab("Blanket", rrect(-0.17, 0.17, -0.4, 0.15, 0.02, 3), lambda a, b, w: (a, w, b), -0.002, 0.005, "bn_blank")
            lay(o, lambda a, w, b: (a, w, b), 0.025)
            paint_rules(o, [("bn_blank2", lambda p, n: max(0.012 - abs(abs(p.x) - 0.105), 0.013 - abs(p.z + 0.34), 0.007 - abs(p.z + 0.305), 0.013 - abs(p.z - 0.07)), ["bn_blank"])])
            lay(o, lambda a, w, b: cloth(a, b, w), 0.03)
        hoop("Cup", [(0.0, 0.026), (0.0, 0.03), (0.092, 0.039), (0.095, 0.0415), (0.098, 0.039), (0.095, 0.037), (0.004, 0.026)], (0.75, 0.4475, 0.01), "y", "bn_cup", 28)
        tb("CupBase", (0.75, 0.45, 0.01), (0.75, 0.455, 0.01), 0.0275, "bn_photo", 24)
    for (x, z, n, h, sd) in ((-0.87, -0.23, 8, 0.2, 3), (0.84, 0.21, 9, 0.24, 4), (0.03, 0.2, 7, 0.17, 5), (-0.79, 0.24, 6, 0.13, 6)):
        weeds((x, 0.0, z), n, h, sd, r=0.03)
    keep_collision("bench")


def bench():
    bn_make(0)
