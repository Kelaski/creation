# The diner's sign: a red enamel name board with a rolled steel rim; under it DINER bent from red
# neon over its own painted letters on a maroon pan; beside them a pressed enamel coffee cup in an
# amber outline, its steam in green with one curl dead. Run by blockout_py/signs.py; same envelope,
# face and paint as the first one. The tubes have blacked ends and glass posts; the lights sit on them.
COLORS.update(roles({"cf_ch": "steel_lt", "cf_st": "steel", "cf_gm": "gunmetal", "cf_ma": "maroon", "cf_cr": "wall_cream", "cf_wh": "trim_white", "cf_br": "wood_dk", "cf_dd": "stone_dk", "cf_mt": "green_deep"}))


def _cf_bend(pts, r=0.05, k=4, closed=False):
    """A polyline with its corners rounded to radius about r, as bent glass is."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        if not closed and i in (0, n - 1):
            out.append(p)
            continue
        a, b, c = Vector((*pts[i - 1], 0)), Vector((*p, 0)), Vector((*pts[(i + 1) % n], 0))
        ra, rc = min(r, (a - b).length * 0.45), min(r, (c - b).length * 0.45)
        s, e = b + (a - b).normalized() * ra, b + (c - b).normalized() * rc
        for q in range(k + 1):
            t = q / k
            v = s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t
            out.append((v.x, v.y))
    return out


def _cf_sweep(base, path, r, mk, sides=10, closed=False, r1=None):
    """H.sweep_tube with its ring carried along the path, so steep bends never pinch."""
    Q = [Vector(p) for p in path]
    m, rings, u = len(Q), [], None
    for k, c in enumerate(Q):
        a = Q[k - 1] if k or closed else c
        b = Q[(k + 1) % m] if k < m - 1 or closed else c
        t = (b - a).normalized()
        if u is None:
            n = sum(((Q[i] - Q[i - 1]).cross(Q[i + 1] - Q[i]) for i in range(1, m - 1)), Vector())
            u = n if n.length > 1e-6 else t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0)))
        u = (u - t * u.dot(t)).normalized()
        v, q = t.cross(u), r if r1 is None else r + (r1 - r) * k / (m - 1)
        rings.append([tuple(c + (u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides)) * q) for i in range(sides)])
    if closed:
        rings.append(rings[0])
    return H.loft_rings(base, rings, mk, cap=not closed)


def _cf_tube(base, pts, z, mk, back, r, closed=False, posts=1):
    """One bent tube at depth z; its ends are blacked out and turn in to the metal at `back`."""
    P_ = [(x, y, z) for (x, y) in pts]
    _cf_sweep(base, P_, r, mk, 10, closed=closed)
    if not closed:
        for (a, b) in ((P_[0], P_[1]), (P_[-1], P_[-2])):
            d = (Vector(a) - Vector(b)).normalized()
            e = Vector(a) + d * 0.024
            _cf_sweep("NeonEnd", [a, tuple(Vector(a) + d * 0.014), tuple(e + Vector((0, 0, 0.022))), (e.x, e.y, back + 0.024)], r * 0.95, "cf_gm", 10)
    for k in range(posts):
        (x, y, _) = P_[int(len(P_) * (k + 0.5) / posts)]
        H.tb("NeonPost", (x, y, back + 0.004), (x, y, z + r * 0.6), 0.007, "cf_ch", 8)


def _cf_stripe(base, pts, z0, z1, w, mk, closed=False):
    """A painted metal stroke w wide behind a tube, from z0 (bedded) out to z1."""
    rings, n = [], len(pts)
    for i, p in enumerate(pts):
        a = pts[i - 1] if i or closed else p
        b = pts[(i + 1) % n] if i < n - 1 or closed else p
        t = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        s = Vector((-t.y, t.x, 0)) * w / 2
        rings.append([(p[0] + s.x, p[1] + s.y, z0), (p[0] + s.x, p[1] + s.y, z1), (p[0] - s.x, p[1] - s.y, z1), (p[0] - s.x, p[1] - s.y, z0)])
    if closed:
        rings.append(rings[0])
    H.loft_rings(base, rings, mk, cap=not closed, sharp=30)


def _cf_pan(base, P_, d0, d1, mk, rim, roll=0.018):
    """An enamel pan with its edge turned over, in a round steel rim."""
    F = lambda u, v, w: (u, v, -w)
    H.loft_rings(base, [[F(u, v, w) for (u, v) in q] for (q, w) in ((P_, d0), (P_, d1 - 0.012), (H.offset2d(P_, 0.004), d1 - 0.004), (H.offset2d(P_, 0.013), d1))], mk)
    _cf_sweep(base + "Roll", [F(u, v, d1 - roll * 0.9) for (u, v) in H.offset2d(P_, -roll * 0.35)], roll, rim, 10, closed=True)


def sign_coffee():
    D = 0.13
    F = lambda u, v, w: (u, v, -w)
    for x in (-2.3, -0.6, 0.9, 2.2):
        H.noback(H.rb("BackPost", x - 0.04, x + 0.04, -0.85, 1.25, -0.087, 0.0, 0.006, "cf_gm"), (0, 0, 1))
    # the name board
    BX0, BX1, BY0, BY1 = -1.25, 2.6, 0.32, 1.3
    P_ = H.rrect(BX0 + 0.02, BX1 - 0.02, BY0 + 0.02, BY1 - 0.02, 0.22, 9)
    _cf_pan("PaintBoard", P_, 0.085, D, "paint", "cf_ch", 0.02)
    H.frame_ring("Rim", H.offset2d(P_, 0.045), F, D - 0.004, D + 0.0085, 0.022, "cf_cr")
    for x in (BX0 + 0.2, BX1 - 0.2):
        for y in (BY0 + 0.2, BY1 - 0.2):
            H.revolve("Rivet", [(0.002, 0.02), (-0.005, 0.018), (-0.01, 0.009), (-0.011, 0.0)], (x, y, -D), "z", "cf_gm", 14)
    for (x, y, rr) in ((2.36, 0.62, 0.05), (-1.02, 0.95, 0.055), (1.9, 0.5, 0.035), (-0.55, 1.12, 0.03)):
        pts = [(x + rr * (1 + 0.28 * math.sin(3 * t + x) + 0.15 * math.sin(5 * t)) * math.cos(t), y + rr * 0.8 * (1 + 0.25 * math.sin(2 * t + y * 9)) * math.sin(t)) for t in [2 * math.pi * k / 18 for k in range(18)]]
        B = Batch("Chip")
        B.plate(F, [(x + (u - x) * 1.35, y + (v - y) * 1.35) for (u, v) in pts], D - 0.002, D + 0.0065, "hstain", 0.0)
        B.plate(F, pts, D, D + 0.0125, "hrust", 0.0)
        B.done()
    # DINER
    PX0, PX1, PY0, PY1 = -1.25, 2.6, -0.62, 0.22
    zf, ZN = -D + 0.012, -D - 0.07
    _cf_pan("NeonPanel", H.rrect(PX0 + 0.02, PX1 - 0.02, PY0 + 0.02, PY1 - 0.02, 0.12, 7), 0.085, -zf, "cf_ma", "cf_ch", 0.017)
    q8 = [math.pi / 2 - math.pi * k / 12 for k in range(13)]
    bow = lambda x, y, rx, ry: [(x + rx * math.cos(t), y + ry * math.sin(t)) for t in q8]
    word = (("D", [([(0, 0), (0, 1)] + bow(0.45, 0.5, 0.55, 0.5), True)]), ("I", [([(0.5, 0), (0.5, 1)], False)]),
            ("N", [([(0, 0), (0, 1), (1, 0), (1, 1)], False)]), ("E", [([(1, 1), (0, 1), (0, 0), (1, 0)], False), ([(0.14, 0.5), (0.82, 0.5)], False)]),
            ("R", [([(0, 0), (0, 1)] + bow(0.5, 0.74, 0.5, 0.26) + [(0.14, 0.48)], False), ([(0.52, 0.36), (1, 0)], False)]))
    W_, Hh, step, x0, y0 = 0.42, 0.52, 0.66, PX1 - 0.42, PY0 + 0.16
    mids = []
    for i, (ch, strokes) in enumerate(word):
        X = lambda u, i=i: x0 - i * step - u * W_      # the reader's left is +x
        mids.append((X(0.5), y0 + Hh / 2))
        for j, (pts, closed) in enumerate(strokes):
            xy = _cf_bend([(X(u), y0 + v * Hh) for (u, v) in pts], 0.05, 3, closed) if ch not in "DR" or len(pts) < 4 else [(X(u), y0 + v * Hh) for (u, v) in pts]
            _cf_stripe("LetterPaint", xy, zf + 0.01 + 0.006 * j, zf - 0.009 - 0.0065 * j, 0.1 - 0.012 * j, "cf_cr", closed)
            _cf_tube("NeonDead" if i == 3 else "Neon", xy, ZN, "cf_dd" if i == 3 else "neon_red", zf, 0.029, closed, 2 if len(pts) > 2 else 1)
    lx = [m[0] for m in mids]
    sign_lamp((lx[1], mids[1][1], ZN), (lx[1], mids[1][1], -D), "red", 2.2)
    sign_lamp((lx[4] + 0.5 * W_, mids[4][1], ZN), (lx[4] + 0.5 * W_, mids[4][1], -D), "red", 2.2, flicker=True)
    # the cup
    CX, CY, ZC = -2.3, 0.0, -D - 0.06
    _cf_pan("CupPanel", H.rrect(CX - 0.83, CX + 0.83, -0.83, 1.48, 0.34, 10), 0.085, -zf, "cf_mt", "cf_ch", 0.02)
    cup = [(0.45, 0.15), (0.43, -0.1), (0.34, -0.33), (0.2, -0.44), (-0.2, -0.44), (-0.34, -0.33), (-0.43, -0.1), (-0.45, 0.15)]
    P_ = [(CX + u, v) for (u, v) in cup]
    H.loft_rings("CupBody", [[F(u, v, w) for (u, v) in q] for (q, w) in ((P_, -zf - 0.011), (P_, -zf + 0.0125), (H.offset2d(P_, 0.03), -zf + 0.026), (H.offset2d(P_, 0.09), -zf + 0.034))], "cf_cr")
    el = lambda a, b, y, n=24: [(CX + a * math.cos(2 * math.pi * k / n), y + b * math.sin(2 * math.pi * k / n)) for k in range(n)]
    B = Batch("CupRim")
    B.plate(F, el(0.47, 0.085, 0.15), -zf - 0.004, -zf + 0.042, "cf_wh", 0.008)
    B.plate(F, el(0.41, 0.058, 0.15), -zf + 0.03, -zf + 0.05, "cf_br", 0.0)
    B.plate(F, el(0.66, 0.085, -0.54), -zf - 0.004, -zf + 0.018, "cf_wh", 0.008)
    B.plate(F, el(0.3, 0.04, -0.5), -zf + 0.01, -zf + 0.026, "cf_cr", 0.004)
    B.done()
    ear = [(CX - 0.41, 0.06), (CX - 0.64, 0.05), (CX - 0.7, -0.14), (CX - 0.58, -0.28), (CX - 0.36, -0.28)]
    ear = _cf_bend(ear, 0.11, 4)
    _cf_stripe("CupEar", ear, zf + 0.004, zf - 0.016, 0.1, "cf_cr")
    _cf_tube("Neon", _cf_bend([(CX + 0.5, 0.2), (CX + 0.47, -0.12), (CX + 0.32, -0.42), (CX - 0.32, -0.42), (CX - 0.47, -0.12), (CX - 0.5, 0.2)], 0.14, 4), ZC, "neon_amber", zf, 0.025, False, 2)
    _cf_tube("Neon", [(CX + 0.5 * math.cos(t), 0.2 - 0.05 * math.sin(t)) for t in [0.25 + (math.pi - 0.5) * k / 10 for k in range(11)]], ZC - 0.0, "neon_amber", zf, 0.02, False, 1)
    _cf_tube("Neon", [(p[0] - 0.03 if 0 < i < len(ear) - 1 else p[0], p[1]) for i, p in enumerate(ear)][2:-2], ZC, "neon_amber", zf, 0.023, False, 1)
    _cf_tube("Neon", [(CX + 0.68 * math.cos(t), -0.53 - 0.11 * math.sin(t)) for t in [0.15 + (math.pi - 0.3) * k / 14 for k in range(15)]], ZC, "neon_amber", zf, 0.023, False, 2)
    for k, dx in enumerate((0.26, 0.0, -0.26)):
        dead = k == 2
        pts = [(CX + dx + 0.07 * math.sin(q * 0.75 + k), 0.36 + 0.066 * q - (0.1 if k != 1 else 0.0) * (q / 13)) for q in range(14)]
        _cf_tube("NeonDead" if dead else "Neon", pts, ZC, "cf_dd" if dead else "neon_green", zf, 0.021, False, 2)
    sign_lamp((CX, -0.42, ZC), (CX, -0.42, -D), "amber", 1.8)
    sign_lamp((CX + 0.0, 0.75, ZC), (CX + 0.0, 0.75, -D), "green", 1.4)
    # the two lamps over the name
    for x in (0.0, 1.5):
        H.noback(H.rb("LampFoot", x - 0.12, x + 0.12, BY1 - 0.02, BY1 + 0.05, -0.38, 0.0, 0.012, "cf_gm"), (0, 0, 1))
        gooseneck(x, BY1 + 0.05, -D, False, reach=1.1, rise=0.22)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.6, BY1 - BY0 - 0.3)
    sign_join()
