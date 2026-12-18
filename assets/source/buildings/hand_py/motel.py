# STARLITE MOTEL, the hand-shaped parts (run from blockout_py/motel_detail.py after bldkit.py and
# hand_py/laundromat.py, whose general tools (K, run, tiles, peel, skirt, curtains ...) it uses): a
# 1950s motor court. Crazy-paved fieldstone on the street front and round the foot of every wall,
# pink stucco that has cracked and let go in patches, a turquoise board fascia, tin starbursts,
# louvered shutters, a balcony on steel posts. Inside every room has its own paper or boards. Same
# collision as before. World coordinates, meters.
COLORS.update(roles({
    "m_pk": "wall_terracotta", "m_pk2": "wall_mauve", "m_pk3": "stone", "m_tq": "patina", "m_tq2": "patina_lt", "m_tqd": "bronze", "m_cr": "wall_cream", "m_wh": "trim_white",
    "m_s1": "stone_dk", "m_s2": "stone", "m_s3": "wood_dk", "m_s4": "copper", "m_s5": "concrete_dk", "m_s6": "concrete", "m_s7": "brick_dk", "m_s8": "wood", "m_mo": "mortar", "m_mod": "dirt",
    "m_ye": "amber", "m_br": "brass", "m_or": "orange", "m_rd": "red_dk", "m_red": "red", "m_bk": "black", "m_gm": "gunmetal", "m_st": "steel", "m_sd": "steel_dk", "m_sl": "steel_lt", "m_ch": "chrome",
    "m_wd": "wood", "m_wdk": "wood_dk", "m_wlt": "wood_lt", "m_ca": "caramel", "m_so": "soil", "m_ru": "rust", "m_bi": "brick", "m_bd": "brick_dk", "m_pa": "paper", "m_mu": "wall_mustard",
    "m_nv": "trim_navy", "m_de": "denim", "m_sk": "sky", "m_sk2": "wall_sky", "m_sg": "wall_sage", "m_gn": "trim_green", "m_ma": "maroon", "m_cn": "concrete", "m_cd": "concrete_dk", "m_ph": "pink", "m_li": "wall_mauve", "m_tc": "wall_terracotta"}))


# ------------------------------------------------------------------------------ flat shapes
def clip_half(P, n, c):
    """Convex polygon P kept where n . p <= c."""
    out = []
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]
        dp, dq = n[0] * p[0] + n[1] * p[1] - c, n[0] * q[0] + n[1] * q[1] - c
        if dp <= 0:
            out.append(p)
        if (dp < 0 < dq) or (dq < 0 < dp):
            t = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def area(P):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2


def clean(P, e=0.012):
    out = []
    for p in P:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > e:
            out.append(p)
    while len(out) > 2 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= e:
        out.pop()
    return out


def poly_minus(P, holes):
    """Convex pieces of P outside the holes (rectangles)."""
    parts = [P]
    for (a0, a1, b0, b1) in holes:
        new = []
        for q in parts:
            if max(p[0] for p in q) <= a0 or min(p[0] for p in q) >= a1 or max(p[1] for p in q) <= b0 or min(p[1] for p in q) >= b1:
                new.append(q)
                continue
            for (n, c) in (((1, 0), a0), ((-1, 0), -a1), ((0, 1), b0), ((0, -1), -b1)):
                s = clip_half(q, n, c)
                if len(s) > 2 and area(s) > 0.0004:
                    new.append(s)
                q = clip_half(q, (-n[0], -n[1]), -c)
                if len(q) < 3:
                    break
        parts = new
    return parts


def crazy(x0, x1, y0, y1, s, seed, jit=0.42, flat=1.35):
    """Crazy paving: the rectangle cut into convex stones about s across, flat times wider than high."""
    r = rnd(seed)
    dx, dy = s * flat, s
    nx, ny = max(1, round((x1 - x0) / dx)), max(1, round((y1 - y0) / dy))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    pts = {(i, j): (x0 + dx * (i + 0.5 + (0.25 if j % 2 else -0.25) + r.uniform(-jit, jit)), y0 + dy * (j + 0.5 + r.uniform(-jit, jit) * 0.9)) for i in range(-1, nx + 1) for j in range(-1, ny + 1)}
    out = []
    for (i, j), p in pts.items():
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for di in range(-3, 4):
            for dj in range(-3, 4):
                q = pts.get((i + di, j + dj))
                if q is None or (di, dj) == (0, 0) or len(P) < 3:
                    continue
                n = (q[0] - p[0], q[1] - p[1])
                P = clip_half(P, n, (q[0] ** 2 + q[1] ** 2 - p[0] ** 2 - p[1] ** 2) / 2)
        if len(P) > 2 and area(P) > 0.001:
            out.append(P)
    return out


STONES = (("m_s1", 0.34), ("m_s8", 0.24), ("m_s5", 0.13), ("m_s3", 0.11), ("m_s4", 0.07), ("m_s2", 0.06), ("m_s7", 0.05))


def inset(P, e):
    """A convex, counterclockwise outline drawn in by e; never turns inside out."""
    Q = P
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-6 or len(Q) < 3:
            continue
        n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
        Q = clip_half(Q, n, n[0] * a[0] + n[1] * a[1] - e)
    return Q


def fieldstone(W, a0, a1, y0, y1, holes, seed, s=0.34, gone=None, d=0.0, rise=0.026, keys=STONES, bed="m_mod", base="Fieldstone"):
    """Crazy-paved stone veneer on face W in a bed of dark mortar, each stone its own thickness."""
    r = rnd(seed)
    B = Batch(base, 50)
    for (x0, x1, v0, v1) in rect_minus(a0, a1, y0, y1, holes):
        if gone is None:
            B.face([W.P(x0, v0, d + 0.0085), W.P(x1, v0, d + 0.0085), W.P(x1, v1, d + 0.0085), W.P(x0, v1, d + 0.0085)], bed, tuple(Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))))
    for P in crazy(a0, a1, y0, y1, s, seed):
        c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
        mk, t = r.choices([k for k, _w in keys], [w for _k, w in keys])[0], rise + r.choice((-0.006, 0.0, 0.006, 0.012))
        if gone and gone(*c):
            continue
        for q in poly_minus(P, holes):
            if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:
                q = q[::-1]
            q = clean(q, 0.03)
            if len(q) < 3 or area(q) < 0.004:
                continue
            q = clean(inset(q, 0.009), 0.012)
            w = min(max(p[0] for p in q) - min(p[0] for p in q), max(p[1] for p in q) - min(p[1] for p in q)) if len(q) > 2 else 0
            if w < 0.035 or area(q) < 0.003:
                continue
            e = min(0.013, w * 0.2)      # one sloping edge down into the bed
            m_, f_ = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)), min(0.4, 2.2 * e / w)
            hi = [(p[0] + (m_[0] - p[0]) * f_, p[1] + (m_[1] - p[1]) * f_) for p in q]
            o_, u_ = Vector(W.P(0, 0, 0)), [Vector(W.P(*p)) for p in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
            flip = (u_[0] - o_).cross(u_[1] - o_).dot(u_[2] - o_) < 0
            lo, top = [B.bm.verts.new(g2b(W.P(p[0], p[1], d + 0.003))) for p in q], [B.bm.verts.new(g2b(W.P(p[0], p[1], d + t))) for p in hi]
            k = B.k(mk)
            for f in [top] + [[lo[i], lo[(i + 1) % len(q)], top[(i + 1) % len(q)], top[i]] for i in range(len(q))]:
                B.bm.faces.new(f[::-1] if flip else f).material_index = k
    return B.done()


def ragged(a, y, rx, ry, seed, n=30):
    """A ragged outline, all bays and tongues, the way a coat of stucco lets go."""
    return [(a + rx * k * _c(t), y + ry * k * _s(t)) for t in [2 * _pi * i / n for i in range(n)]
            for k in [max(0.35, 0.8 + 0.75 * H.N3((_c(t) * 0.8, _s(t) * 0.8, seed * 1.7), 1.0, 1) + 0.4 * H.N3((_c(t) * 2.4, _s(t) * 2.4, seed * 1.7), 1.0, 2))]]


def bare(W, a, y, rx, ry, seed, holes, d, brick=True):
    """Stucco fallen off: a thin broken lip, the dark scratch coat, courses of brick showing in it."""
    P = ragged(a, y, rx, ry, seed)
    bb = (min(p[0] for p in P) - 0.03, max(p[0] for p in P) + 0.03, min(p[1] for p in P) - 0.03, max(p[1] for p in P) + 0.03)
    if any(bb[0] < h[1] and bb[1] > h[0] and bb[2] < h[3] and bb[3] > h[2] for h in holes):
        print("BARE skipped", W.axis, W.plane, a, y)
        return
    K.plate("StuccoLip", H.offset2d(P, -0.016), [], W.P, d - 0.004, d + 0.0085, "m_mo")
    K.plate("StuccoGone", P, [], W.P, d, d + 0.0165, "m_mod")
    r = rnd(seed)

    def inside(u, v):
        c = False
        for p, q in zip(P, P[1:] + P[:1]):
            if (p[1] > v) != (q[1] > v) and u < (q[0] - p[0]) * (v - p[1]) / (q[1] - p[1]) + p[0]:
                c = not c
        return c
    B = Batch("BareBrick")
    for j in range(math.floor(bb[2] / 0.09), math.ceil(bb[3] / 0.09)):
        for i in range(math.floor(bb[0] / 0.23) - 1, math.ceil(bb[1] / 0.23) + 1):
            u0, v0 = i * 0.23 + (0.115 if j % 2 else 0.0) + 0.006, j * 0.09 + 0.006
            cells = [k for k in range(4) if all(inside(u0 + 0.218 * (k + e) / 4, v) for e in (0, 1) for v in (v0, v0 + 0.078))]
            if cells and r.random() < 0.94:
                p, q = u0 + 0.218 * cells[0] / 4, u0 + 0.218 * (cells[-1] + 1) / 4
                B.plate(W.P, [(p, v0), (q, v0 + r.uniform(0, 0.004)), (q, v0 + 0.078), (p, v0 + 0.078)], d + 0.01, d + 0.026 + r.choice((0.0, 0.004)), r.choice(("m_bi", "m_bi", "m_bd")), 0.0)
    B.done()


def crack(W, pts, d, w=0.011, mk="m_mod"):
    """A crack in the coat: a thin dark zigzag that tapers off."""
    B = Batch("StuccoCrack", 60)
    n = len(pts) - 1
    for i in range(n):
        (a, b), (e, f) = pts[i], pts[i + 1]
        L = math.hypot(e - a, f - b) or 1
        nx, ny = -(f - b) / L, (e - a) / L
        h0, h1 = w * (1 - i / n) / 2 + 0.001, w * (1 - (i + 1) / n) / 2 + 0.001
        B.face([W.P(a + nx * h0, b + ny * h0, d), W.P(a - nx * h0, b - ny * h0, d), W.P(e - nx * h1, f - ny * h1, d), W.P(e + nx * h1, f + ny * h1, d)], mk, tuple(Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))))
    B.done()


# ------------------------------------------------------------------------------ window and door trim
def sill_lintel(W, a0, a1, y0, y1, mk=None, sill=True, lintel=True):
    """The casing round a window (detail.py's window makers call this): broad cream boards with a
    stepped head and a sloped sill, proud of the stucco and of the fieldstone."""
    seed = int(a0 * 37 + y0 * 11 + W.plane * 5 + (3 if W.axis == "x" else 0))
    w = 0.05
    B = Batch("Casing")
    for (u, v) in ((a0 - 0.165, a0 - 0.068), (a1 + 0.068, a1 + 0.165)):
        B.plate(W.P, [(u, y0 - 0.005), (v, y0 - 0.005), (v, y1 - 0.0005), (u, y1 - 0.0005)], 0.0, w, "m_cr", 0.01)
    if lintel:
        B.plate(W.P, [(a0 - 0.205, y1), (a1 + 0.205, y1), (a1 + 0.205, y1 + 0.11), (a0 - 0.205, y1 + 0.11)], 0.0, w + 0.024, "m_cr", 0.01)
        B.plate(W.P, [(a0 - 0.165, y1 + 0.1), (a1 + 0.165, y1 + 0.1), (a1 + 0.12, y1 + 0.17), (a0 - 0.12, y1 + 0.17)], 0.0, w - 0.008, "m_cr", 0.008)
        W.proud("lintel", a0 - 0.2, a1 + 0.2, y1, y1 + 0.11, w)
    wood(B.done(), "m_cr", seed, 0.36, W.axis)
    if sill:
        o = run("CasingSill", W, a0 - 0.21, a1 + 0.21, [(0.0, y0 - 0.115), (0.05, y0 - 0.115), (0.056, y0 - 0.085), (0.094, y0 - 0.072), (0.104, y0 - 0.06), (0.104, y0 - 0.036), (0.096, y0 - 0.026), (0.0, y0 - 0.002)], "m_cr")[0]
        wood(o, "m_cr", seed + 3, 0.3, W.axis)
        W.proud("sill", a0 - 0.2, a1 + 0.2, y0 - 0.06, y0 - 0.034, 0.09)


def trim_hole(a0, a1, y0, y1):
    return (a0 - 0.158, a1 + 0.158, y0 - 0.108, y1 + 0.162)


def door_hole(q, m=0.13):
    return (q[0] - m, q[1] + m, q[2] - 0.1, q[3] + 0.125)


def door_boards(W, a0, a1, h, y=0.0, mk="m_cr", d=0.05, foot="m_tqd"):
    """Flat boards over a doorway's plain architrave: a kick block, a head with clipped corners."""
    B = Batch("DoorBoard")
    for (u, v, s) in ((a0 - 0.142, a0 - 0.009, 0), (a1 + 0.009, a1 + 0.142, 1)):
        B.plate(W.P, [(u, y + 0.19), (v, y + 0.19), (v, y + h + 0.008), (u, y + h + 0.008)], 0.0, d, mk, 0.008)
        B.plate(W.P, [(u - 0.007 * (1 - s), y + 0.018), (v + 0.007 * s, y + 0.018), (v + 0.007 * s, y + 0.19), (u - 0.007 * (1 - s), y + 0.19)], 0.0, d + 0.008, foot, 0.008)
    B.plate(W.P, [(a0 - 0.175, y + h + 0.0095), (a1 + 0.175, y + h + 0.0095), (a1 + 0.175, y + h + 0.09), (a1 + 0.115, y + h + 0.145), (a0 - 0.115, y + h + 0.145), (a0 - 0.175, y + h + 0.09)], 0.0, d + 0.008, mk, 0.008)
    wood(B.done(), mk, int(a0 * 31 + y * 7 + W.plane), 0.36, "y")


def shutter(W, a0, a1, y0, y1, seed, tilt=0.0, pivot=None):
    """A louvered shutter; tilt: hanging from one screw at pivot (a, y)."""
    R_ = math.radians(tilt)
    pu, pv = pivot or (a0, y1)
    P = lambda u, v, w: W.P(pu + (u - pu) * _c(R_) - (v - pv) * _s(R_), pv + (u - pu) * _s(R_) + (v - pv) * _c(R_), w + (0.034 if tilt else 0.0))
    r = rnd(seed)
    B = Batch("Shutter")
    for (u, v) in ((a0, a0 + 0.05), (a1 - 0.05, a1)):
        B.plate(P, [(u, y0), (v, y0), (v, y1), (u, y1)], 0.008, 0.045, "m_tq", 0.006)
    m = (y0 + y1) / 2
    for (p, q) in ((y0, y0 + 0.08), (m - 0.035, m + 0.035), (y1 - 0.06, y1)):
        B.plate(P, [(a0 + 0.045, p), (a1 - 0.045, p), (a1 - 0.045, q), (a0 + 0.045, q)], 0.01, 0.04, "m_tq", 0.005)
    B.plate(P, [(a0 + 0.03, y0 + 0.065), (a1 - 0.03, y0 + 0.065), (a1 - 0.03, y1 - 0.045), (a0 + 0.03, y1 - 0.045)], 0.002, 0.0085 if tilt else 0.0215, "m_tqd", 0.0)
    for (p, q) in ((y0 + 0.08, m - 0.035), (m + 0.035, y1 - 0.06)):
        n = round((q - p) / 0.062)
        for k in range(n):
            if r.random() < 0.07:
                continue
            v = p + (q - p) * (k + 0.5) / n
            tw = r.uniform(-0.012, 0.012) if r.random() < 0.12 else 0.0
            S4 = lambda u, t: [P(u, v - 0.026 + t, 0.034), P(u, v - 0.021 + t, 0.04), P(u, v + 0.026 + t, 0.028), P(u, v + 0.021 + t, 0.023)]
            e0, e1 = S4(a0 + 0.048, -tw), S4(a1 - 0.048, tw)
            for i in (0, 1):
                B.face([e0[i], e1[i], e1[i + 1], e0[i + 1]], "m_tq", tuple(Vector(W.P(0, 0.4 if i else -0.6, 1)) - Vector(W.P(0, 0, 0))))
    o = B.done()
    peel(o, ["m_tq"], seed, 0.36, under="m_s1", axis=W.axis, L=0.25)


def shutters(W, a0, a1, y0, y1, seed):
    r = rnd(seed)
    for s in (-1, 1):
        u = (a0 - 0.559, a0 - 0.214) if s < 0 else (a1 + 0.214, a1 + 0.559)
        q = r.random()
        if q < 0.1:         # gone: its ghost in the sun-bleached coat
            B = Batch("ShutterGhost")
            B.plate(W.P, [(u[0], y0 - 0.02), (u[1], y0 - 0.02), (u[1], y1 + 0.02), (u[0], y1 + 0.02)], 0.01, 0.0215, "m_cr", 0.0)
            B.done()
            continue
        shutter(W, u[0], u[1], y0 - 0.03, y1 + 0.03, seed * 7 + s, tilt=-s * r.uniform(3, 7) if q < 0.32 else 0.0, pivot=(u[0] if s > 0 else u[1], y1))


# ------------------------------------------------------------------------------ the four sides
FOOT = 0.8
COAT = 0.014


def stucco(W, a0, a1, y0, y1, holes, seed, gone=None):
    """The coat in big fields between joints, rain and soot run down it."""
    r = rnd(seed)
    n, B = max(1, round((a1 - a0) / 2.3)), Batch("Stucco")
    ys = [y0, 3.9, y1] if y0 < 3.0 else [y0, y1]
    for (v0, v1) in zip(ys, ys[1:]):
        for i in range(n):
            u0, u1 = a0 + (a1 - a0) * i / n + (0.004 if i else 0.0), a0 + (a1 - a0) * (i + 1) / n - (0.004 if i < n - 1 else 0.0)
            for (p, q, m, t) in rect_minus(u0, u1, v0, v1, holes):
                if q - p > 0.02 and t - m > 0.02:
                    B.plate(W.P, [(p, m), (q, m), (q, t), (p, t)], 0.0, COAT, "m_pk", 0.0)
    o = B.done()
    K.densify(o, 0.9)
    ax = 0 if W.axis == "x" else 2
    tops = [(7.7, 1.9, 0.0)] + [(h[2], 0.9, h) for h in holes if h[2] > 0.5]

    def f(p, nn=None):
        best = -1.0
        for (t, L, h) in tops:
            if p[1] > t + 0.01 or h and not h[0] - 0.1 < p[ax] < h[1] + 0.1:
                continue
            k = H.N3((p[ax] * 4.2 + seed, 0.0, t), 1.0, 3) + 0.4 * H.N3((p[ax] * 13, p[1] * 0.4, seed), 1.0, 5)
            best = max(best, k - 0.13 - (t - p[1]) / L * 0.42)
        return best
    foot = lambda p, nn=None: H.N3((p[ax] * 1.6, 0.0, seed), 1.0, 8) * 0.5 + 0.5 * H.N3(p, 2.6, seed) + 0.34 - (p[1] - FOOT) * 0.75
    K.fine(o, lambda p: max(f(p), foot(p)), 0.3, 0.05)
    K.paint_rules(o, [("m_s1", f, ["m_pk"]), ("m_s1", foot, ["m_pk"])])


def facade(W, a0, a1, holes, cut, seed, m=(1, 1), torn=None, foot=True, stone=False, spots=(), cracks=()):
    """One side. holes: what the trims leave free; cut: the blown walls' broken brick; m: the
    corners' miters (1 outer, -1 inner); torn: (0 left / 1 right end, where the roof edge stops)."""
    hs = list(holes) + list(cut)
    c = COAT + 0.0005 if W.axis == "x" else 0.0
    u0, u1 = a0 - (c if m[0] > 0 else 0), a1 + (c if m[1] > 0 else 0)
    k = 0.041 if W.axis == "x" else 0.0
    if stone:
        fieldstone(W, a0 - k, a1 + k, 0.004, 7.74, hs, seed, 0.36)
    else:
        e0, e1 = a0 - (k if m[0] > 0 else 0), a1 + (k if m[1] > 0 else 0)
        fieldstone(W, e0, e1, 0.004, FOOT, hs, seed, 0.3)
        for (x0, x1, v0, v1) in rect_minus(a0, a1, FOOT, FOOT + 0.062, hs):
            if x1 - x0 > 0.06 and v1 - v0 > 0.06:
                o = run("FootCap", W, x0, x1, [(0.0, FOOT), (0.062, FOOT), (0.07, FOOT + 0.008), (0.07, FOOT + 0.035), (0.06, FOOT + 0.045), (0.0, FOOT + 0.06)], "m_cn", m[0] if x0 < a0 + 0.001 else 0, m[1] if x1 > a1 - 0.001 else 0)
        stucco(W, u0, u1, FOOT + 0.055, 7.74, hs, seed)
        for i, (a, y, rx, ry) in enumerate(spots):
            bare(W, a, y, rx, ry, seed * 10 + i, hs, COAT)
        for pts in cracks:
            crack(W, pts, COAT + 0.0065)
    t0, t1 = (torn[1] if torn and torn[0] == 0 else a0), (torn[1] if torn and torn[0] == 1 else a1)
    m0, m1 = (0 if torn and torn[0] == 0 else m[0]), (0 if torn and torn[0] == 1 else m[1])
    fascia(W, t0, t1, m0, m1, seed)


def fascia(W, a0, a1, m0, m1, seed):
    """The roof edge: turquoise boards and battens between a drip rail and a cream steel coping."""
    c = 0.036 if W.axis == "x" else 0.0
    u0, u1 = a0 - (c if m0 > 0 else 0 if m0 else -0.012), a1 + (c if m1 > 0 else 0 if m1 else -0.012)
    r = rnd(seed + 50)
    B = Batch("FasciaBoard")
    lo = 7.748 if W.axis == "x" else 7.74
    n = round((u1 - u0) / 0.3)
    for i in range(n):
        p, q = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        if r.random() < 0.025:
            continue
        dy = -r.uniform(0.015, 0.035) if r.random() < 0.05 else 0.0
        B.plate(W.P, [(p + 0.002, lo + dy), (q - 0.002, lo + dy), (q - 0.002, 8.43), (p + 0.002, 8.43)], 0.0, 0.035, "m_tq" if r.random() < 0.9 else "m_tq2", 0.004)
        if i and r.random() > 0.04:
            B.plate(W.P, [(p - 0.024, 7.76), (p + 0.024, 7.76), (p + 0.024, 8.43), (p - 0.024, 8.43)], 0.03, 0.06, "m_tq", 0.008)
    peel(B.done(), ["m_tq", "m_tq2"], seed, 0.36, under="m_s1", k=(4.0, 1.6), axis=W.axis, L=0.35)
    for o in run("FasciaRail", W, a0, a1, [(0.0, 7.69), (0.03, 7.69), (0.034, 7.7), (0.075, 7.716), (0.084, 7.73), (0.084, 7.752), (0.07, 7.765), (0.0, 7.772)], "m_cr", m0, m1, joints=max(1, round((a1 - a0) / 4))):
        wood(o, "m_cr", seed + 31, 0.42, W.axis)
    back, up = TOP - T * PENT_TAN, 0.0155 if W.axis == "x" else 0.008
    b0, b1 = a0 + (0.0 if m0 else 0.009), a1 - (0.0 if m1 else 0.009)
    prof = [(0.01, 8.4), (0.1, 8.372), (0.108, 8.362), (0.116, 8.37), (0.116, 8.43)]
    prof += [(0.004 + 0.112 * _c(q), 8.45 + (TOP - 8.45 + up) * _s(q) ** 1.2) for q in [_pi / 2 * k / 6 for k in range(1, 7)]]
    prof += [(-T - 0.012, back + up + 0.002), (-T - 0.012, back - 0.07), (0.01, TOP - 0.07)]
    for i, o in enumerate(run("Coping", W, b0, b1, prof, "m_wh", m0, m1, joints=max(1, round((a1 - a0) / 4)))):
        K.rust_on(o, "m_wh", seed + i, 0.42, k=2.4, L=0.7, **L_RUST)


# ------------------------------------------------------------------------------ things on the walls
def starburst(W, a, y, R, seed, d=0.03, mk="m_ye", turn=0.0):
    """A tin star on a standoff: long and short folded points round a spun hub."""
    r = rnd(seed)
    B = Batch("StarPoint", 20)
    want = tuple(Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0)))
    for k in range(16):
        t = 2 * _pi * k / 16 + turn
        L = R * (1.0 if k % 4 == 0 else 0.72 if k % 2 == 0 else 0.46)
        if k % 4 and r.random() < 0.08:
            continue
        bend = r.uniform(0.03, 0.08) if r.random() < 0.15 else 0.0
        w = 0.075 * R / 0.5
        pt = lambda l, s, h: W.P(a + l * _c(t) - s * _s(t), y + l * _s(t) + s * _c(t), d + h)
        q0 = R * 0.12
        ridge, tip = pt(L * 0.24, 0, 0.052), pt(L, 0, 0.02 + bend)
        for s in (-1, 1):
            B.face([pt(q0, 0, 0.045), pt(L * 0.2, s * w * 0.5, 0.02), ridge], mk, want)
            B.face([pt(L * 0.2, s * w * 0.5, 0.02), tip, ridge], mk, want)
        B.face([pt(q0, 0, 0.012), pt(L * 0.2, -w * 0.5, 0.0195), tip], mk, tuple(-x for x in want))
        B.face([pt(q0, 0, 0.012), pt(L * 0.2, w * 0.5, 0.0195), tip], mk, tuple(-x for x in want))
    o = B.done()
    ax, sg = ("z" if W.axis == "x" else "x"), W.out
    c = W.P(a, y, 0.0)
    h = 0.17 * R
    K.revolve("StarHub", [(0.0, h * 0.5), (sg * (d + 0.012), h * 0.5), (sg * (d + 0.02), h), (sg * (d + 0.05), h * 1.02), (sg * (d + 0.075), h * 0.7), (sg * (d + 0.085), 0.0)], c, ax, "m_cr", 20)


def door_lamp(W, a, y, live):
    """A jelly-jar lamp over a door: cast base, ribbed glass, a wire guard."""
    ax, g = ("z" if W.axis == "x" else "x"), W.out
    c = W.P(a, y, 0.0)
    K.revolve("DoorLampBase", [(0.0, 0.0), (0.0, 0.088), (g * 0.024, 0.088), (g * 0.04, 0.075), (g * 0.055, 0.072), (g * 0.055, 0.0)], c, ax, "m_sd", 24)
    K.revolve("DoorLampGlass", [(g * 0.05, 0.058), (g * 0.075, 0.062), (g * 0.12, 0.058), (g * 0.15, 0.04), (g * 0.16, 0.0)], c, ax, "sec_light" if live else "bulb_dead", 20)
    for t in (0.0, _pi / 2):
        K.sweep_tube("DoorLampCage", [W.P(a + 0.072 * _c(q) * _c(t), y + 0.072 * _c(q) * _s(t), 0.05 + (0.06 + 0.07 * _s(q) if 0.01 < q < 3.13 else 0.0)) for q in [_pi * k / 8 for k in range(9)]], 0.005, "m_sd", 6)
    K.hoop("DoorLampCage", [(-0.005, 0.07), (0.0, 0.076), (0.005, 0.07), (0.0, 0.064)], W.P(a, y, 0.105), ax, "m_sd", 24)


def room_number(W, a, y, text, seed):
    """An enamel star plate with the room's number."""
    B = Batch("NumberPlate")
    for t in (0.0, _pi / 4):
        B.plate(W.P, [(a + 0.17 * (1 if k % 2 == 0 else 1) * _c(t + _pi / 2 * k), y + 0.17 * _s(t + _pi / 2 * k)) for k in range(4)], 0.01, 0.024 + (0.0065 if t else 0), "m_ye", 0.004)
    B.plate(W.P, K.rrect(a - 0.115, a + 0.115, y - 0.062, y + 0.062, 0.03, 3), 0.01, 0.038, "m_cr", 0.003)
    B.done()
    say(W, text, a, y, 0.105, 0.037, "m_rd", bold=0.006)


def ad_board(W, a, y, w, h, lines, seed, d=0.008):
    """A painted board on the court wall."""
    P = back_of(W, a, y, d)
    B = Batch("AdBoard")
    B.plate(P, K.rrect(-w / 2, w / 2, -h / 2, h / 2, 0.05, 4), 0.0, 0.04, "m_nv", 0.006)
    B.plate(P, K.rrect(-w / 2 + 0.03, w / 2 - 0.03, -h / 2 + 0.03, h / 2 - 0.03, 0.035, 4), 0.02, 0.0475, "m_cr", 0.0)
    B.plate(P, K.rrect(-w / 2 + 0.045, w / 2 - 0.045, -h / 2 + 0.045, h / 2 - 0.045, 0.028, 4), 0.02, 0.0555, "m_nv", 0.0)
    o = B.done()
    K.rust_on(o, "m_nv", seed, 0.6, k=4.0, L=0.3, **L_RUST)
    for (t, v, size, mk) in lines:
        K.text_mesh("AdText", t, size, lambda p, q, d, v=v: P(p, v + q, 0.055 + d), 0.0085, mk, bold=0.008)


def spout(W, a, ytop, d=0.11):
    """A cream square downspout out of a hopper, strapped to the wall."""
    q = W.P
    sq = lambda y, s, dd: [q(a + u, y, dd + v) for (u, v) in K.rrect(-s, s, -s * 0.75, s * 0.75, 0.012, 2)]
    K.loft_rings("Hopper", [[q(a + u, y, d + v) for (u, v) in K.rrect(-s * 1.3, s * 1.3, -s, s, 0.01, 2)] for (y, s) in ((ytop - 0.42, 0.045), (ytop - 0.3, 0.085), (ytop - 0.12, 0.09), (ytop - 0.115, 0.1), (ytop - 0.085, 0.1))], "m_cr")
    for (y0, y1) in ((ytop - 0.4, 5.1), (5.13, 2.5), (2.53, 0.22)):
        o = K.loft_rings("Pipe", [sq(y0, 0.05, d), sq(y1 + 0.06, 0.05, d), sq(y1, 0.054, d)] + ([] if y1 > 1 else [sq(0.13, 0.054, d + 0.05), [q(a + u, 0.1 + v * 0.8, d + 0.16) for (u, v) in K.rrect(-0.054, 0.054, -0.04, 0.04, 0.012, 2)]]), "m_cr")
        K.rust_on(o, "m_cr", int(a * 3 + y0), 0.45, k=3.0, L=0.6, **L_RUST)
    for y in (1.2, 3.1, 4.6, 6.4):
        W.box("PipeStrap", a - 0.09, a + 0.09, y - 0.014, y + 0.014, 0.0, d + 0.052, "m_sd")


def entrance():
    """The lobby's step, its mat, the OFFICE board over the door, the bell."""
    a = (DOOR_LOBBY[0] + DOOR_LOBBY[1]) / 2
    K.rb("StepStone", a - 0.98, a + 0.98, -0.01, 0.06, -0.7, 0.012, 0.014, "m_cn")
    B = Batch("DoorMat")
    for i in range(14):
        B.plate(lambda u, v, w: (u, 0.054 + w, v), [(a - 0.56 + i * 0.08, -0.6), (a - 0.492 + i * 0.08, -0.6), (a - 0.492 + i * 0.08, -0.16), (a - 0.56 + i * 0.08, -0.16)], 0.0, 0.0155, "m_gm" if i % 4 else "m_tqd", 0.004)
    B.done()
    ad_board(WF_F, a, 2.86, 1.3, 0.36, (("OFFICE", 0.0, 0.23, "m_ye"),), 3, d=0.026)
    ad_board(WF_V, 6.75, 2.15, 1.55, 1.15, (("COLOR TV", 0.33, 0.2, "m_ye"), ("POOL", 0.06, 0.2, "m_cr"), ("ICE  AIR", -0.17, 0.15, "m_cr"), ("NO REFUNDS", -0.4, 0.1, "m_or")), 4)


# ------------------------------------------------------------------------------ the balcony
def balcony():
    W, Wb = WF("x", BALC[2], -1), WF("z", 0.0, -1)
    # fascia and a scalloped tin valance, both gone over the blast
    for (V, a0, a1) in ((W, -0.04, RAIL_GAP[0] + 0.1), (W, RAIL_GAP[1] - 0.15, WX), (Wb, BALC[2], CZ)):
        B = Batch("BalcFascia")
        n = max(1, round((a1 - a0) / 2.4))
        for i in range(n):
            u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n - (0.004 if i < n - 1 else 0)
            B.plate(V.P, [(u, 3.66), (v, 3.66), (v, 4.026), (u, 4.026)], 0.0, 0.04, "m_tq", 0.006)
            B.plate(V.P, [(u + 0.007, 3.925), (v - 0.007, 3.925), (v - 0.007, 3.965), (u + 0.007, 3.965)], 0.03, 0.052, "m_cr", 0.005)
        n = round((a1 - a0) / 0.42)
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            B.plate(V.P, [(a - 0.085, 3.8), (a, 3.745), (a + 0.085, 3.8), (a, 3.855)], 0.03, 0.05, "m_ye" if i % 3 == 1 else "m_cr", 0.004)
        peel(B.done(), ["m_tq"], int(a0 * 3) + 5, 0.36, under="m_ru", k=(1.4, 2.0), axis=V.axis, L=0.4)
        B = Batch("Valance")
        n = round((a1 - a0) / 0.21)
        r = rnd(int(a0 * 10) + 77)
        for i in range(n):
            u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            if r.random() < 0.05:
                continue
            m, R = (u + v) / 2, (v - u) / 2
            B.plate(V.P, [(u, 3.67), (u, 3.6)] + [(m - R * _c(q), 3.6 - 0.085 * _s(q)) for q in [_pi * j / 7 for j in range(1, 7)]] + [(v, 3.6), (v, 3.67)], 0.012, 0.02, "m_cr" if i % 2 else "m_tq", 0.0)
        B.done()
    # the soffit: narrow cream boards, some down round the blast
    tiles("SoffitBoard", Ceiling(3.7), 0.0, WX, BALC[2] + 0.01, CZ, 3.2, 0.14, [(5.3, 7.5, BALC[2], BALC[2] + 0.75), (5.9, 7.1, 8, CZ)], lambda a, y, r: "m_cr" if r.random() < 0.85 else "m_s2", 55, w=0.014, b=0.005, g=0.005, chip=0.0)
    for k, x in enumerate(POSTS):       # steel posts: a pinched box, a foot plate with bolts, flat-iron knees
        z = BALC[2] + 0.1
        K.loft_rings("BalcPost", [[(x + u, y, z + v) for (u, v) in K.rrect(-s, s, -s, s, 0.018, 3)] for (y, s) in ((0.16, 0.098), (0.3, 0.084), (3.36, 0.084), (3.5, 0.098), (3.69, 0.098))], "m_tq")
        K.rb("PostFoot", x - 0.15, x + 0.15, 0.0, 0.16, z - 0.15, z + 0.15, 0.02, "m_cn")
        for (p, q) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            K.tb("PostBolt", (x + p * 0.118, 0.155, z + q * 0.118), (x + p * 0.118, 0.18, z + q * 0.118), 0.014, "m_ru", 6)
        for s in (-1, 1):
            if (k == 0 and s < 0) or (k == 3 and s > 0):
                continue
            arc = [(x + s * (0.08 + 0.42 * (1 - _c(q))), 3.16 + 0.52 * _s(q)) for q in [_pi / 2 * i / 7 for i in range(8)]]
            K.loft_rings("PostKnee", [[(p[0] + e * s, p[1], z + w) for (e, w) in ((-0.006, -0.028), (0.008, -0.028), (0.008, 0.028), (-0.006, 0.028))] for p in arc], "m_tq")
    # the railing: pipes, balusters, and an atom of bent rod in every other bay
    z = BALC[2] + 0.05
    rail_ = lambda a, b, y, r_: K.sweep_tube("BalcRail", [(a[0], y, a[1]), (b[0], y, b[1])], r_, "m_tq", 10)
    for (p, q) in (((0.05, z), (RAIL_GAP[0], z)), ((RAIL_GAP[1], z), (WX - 0.005, z)), ((0.05, z), (0.05, CZ - 0.06))):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        di = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        at_ = lambda s, y: (p[0] + di[0] * s, y, p[1] + di[1] * s)
        rail_(p, q, 4.98, 0.026)
        rail_(p, q, 4.14, 0.017)
        n = max(2, round(L / 0.55))
        for i in range(n + 1):
            K.tb("BalcBaluster", at_(L * i / n, 4.0), at_(L * i / n, 4.98), 0.019 if i % 2 == 0 else 0.013, "m_tq", 8)
            if i % 2 == 0:
                K.revolve("BalcFoot", [(4.0, 0.045), (4.012, 0.045), (4.016, 0.02)], (at_(L * i / n, 0)[0], 0.0, at_(L * i / n, 0)[2]), "y", "m_tqd", 12)
        for i in range(n):
            m, h = L * (i + 0.5) / n, L / n / 2
            if i % 2 == 0:
                for s in (-1, 1):
                    K.tb("BalcAtom", at_(m - h, 4.56 - s * 0.4), at_(m + h, 4.56 + s * 0.4), 0.008, "m_tq", 6)
                K.ball3("BalcBead", at_(m, 4.56), 0.034, "m_ye", 12)
            else:
                K.sweep_tube("BalcAtom", [at_(m - h, 4.56), at_(m, 4.96), at_(m + h, 4.56), at_(m, 4.16)], 0.008, "m_tq", 6, closed=True)
    G0, G1 = RAIL_GAP
    for P_ in (((G0 - 0.02, 4.98, z), (G0 + 0.25, 4.95, z - 0.03), (G0 + 0.5, 4.78, z - 0.18), (G0 + 0.68, 4.5, z - 0.42)), ((G0 - 0.02, 4.14, z), (G0 + 0.2, 4.13, z - 0.04), (G0 + 0.45, 4.02, z - 0.28)),
               ((G1 + 0.02, 4.98, z), (G1 - 0.2, 4.97, z - 0.05), (G1 - 0.42, 4.86, z - 0.24), (G1 - 0.6, 4.7, z - 0.48))):
        K.pipe("BalcRailBent", K.smooth_path([Vector(q) for q in P_], 4), 0.0245 if P_[0][1] > 4.5 else 0.016, "m_tq", t=0.006, sides=10)
    with K.sub((6.45, 0.0, 7.35), yaw=-11):      # the length that fell, flat in the court
        for dz in (0.0, 0.84):
            K.sweep_tube("BalcRailFallen", K.smooth_path([Vector((-1.05, 0.028, dz - 0.4)), Vector((0.2, 0.03, dz - 0.42)), Vector((1.05, 0.05, dz - 0.34))], 4), 0.024 if dz else 0.017, "m_tq", 10)
        for k in range(5):
            x = -0.95 + k * 0.47
            K.tb("BalcRailFallen", (x, 0.03, -0.4), (x, 0.032, 0.42), 0.013, "m_tq", 8)
    # the slab's broken lip and its bars
    r = rnd(4101)
    x = G0 + 0.12
    while x < G1 - 0.25:
        L = r.uniform(0.22, 0.45)
        S_ = [(0.0, 4.0 - r.uniform(0.02, 0.08)), (r.uniform(0.02, 0.08), 3.93), (r.uniform(0.05, 0.11), 3.84), (r.uniform(0.0, 0.05), 3.74), (0.0, 3.72)]
        K.slab("SlabEdge", [(-0.06, 4.0 - 0.03), (-0.06, 3.72)] + S_[::-1], lambda d, y, w, x=x: (x + w, y, BALC[2] - d), 0.0, L - 0.01, "m_cn")
        if r.random() < 0.7:
            a = Vector((x + L / 2, 3.85, BALC[2]))
            K.sweep_tube("Rebar", K.smooth_path([a, a + Vector((r.uniform(-0.05, 0.05), -0.02, -0.16)), a + Vector((r.uniform(-0.1, 0.1), -r.uniform(0.15, 0.4), -r.uniform(0.2, 0.36)))], 3), 0.011, "m_ru", 6)
        x += L
    B = Batch("WalkSlab")       # the walk under it, in three pours
    for i in range(5):
        u, v = WX * i / 5 + 0.006, WX * (i + 1) / 5 - 0.006
        B.plate(lambda a, b, w: (a, w, b), [(u, BALC[2] - 0.2), (v, BALC[2] - 0.2), (v, CZ), (u, CZ)], 0.0, 0.015, "m_cn", 0.005)
    B.done()
