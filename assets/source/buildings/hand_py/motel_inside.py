# STARLITE MOTEL, inside and on the roof (run from blockout_py/motel_detail.py after hand_py/motel.py):
# a finish for every room (walnut and star paper, slump block, stripes, big discs, the log-walled
# cowboy suite), the lobby's star floor and sputnik lamp, sets, prints, key board, stairs, hatch.
COLORS.update(roles({"m_cu": "copper"}))


# ------------------------------------------------------------------------------ room finishes
def foot_rail(W, a0, a1, y, holes, mk="m_cr", cap=None, cd=0.04):
    skirt(W, a0, a1, y + 0.001, holes, mk, 0.11, 0.026)
    if cap:
        rail(W, a0, a1, cap, holes, mk, "WallCap", cd)


def _out(W):
    return tuple(Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0)))


def paper(W, a0, a1, y0, y1, holes, seed, kind):
    """Wallpaper in strips with a printed motif; some strips torn off from the top."""
    r = rnd(seed)
    n = max(1, round((a1 - a0) / 0.55))
    w = (a1 - a0) / n
    want = _out(W)
    base, D = {"burst": "m_tq2", "stripe": "m_cr", "disc": "m_mu", "leaf": "m_tc"}[kind], 0.0085
    B, M = Batch("Wallpaper"), Batch("PaperPrint")
    free = lambda u, v, e: not any(h[0] - e < u < h[1] + e and h[2] - e < v < h[3] + e for h in holes)
    for i in range(n):
        x, q = a0 + w * i, r.random()
        tops = [y1] * 4
        if q < 0.2:
            m = y1 - r.uniform(0.25, 1.2)
            tops = [m + r.uniform(-0.16, 0.16) for _ in range(4)]
            if free(x + w / 2, m - 0.15, 0.3):      # the torn flap, folded down over its own strip
                L = r.uniform(0.15, 0.35)
                o = K.obj_from("PaperFlap", K.skin([[W.P(x + 0.02 + (w - 0.04) * g, m - 0.17 + dy, dd) for g in (0.0, 0.5, 1.0)] for (dy, dd) in ((0.0, 0.016), (0.05, 0.05), (0.0, 0.09), (-L * 0.6, 0.085), (-L, 0.06))], closed=False), ["m_pa"], 70)
                K.thicken(o, 0.003)
        for c in range(4):
            u0, u1 = x + w * c / 4 + (0.0015 if c == 0 else 0), x + w * (c + 1) / 4 - (0.0015 if c == 3 else 0)
            mk = base if kind != "stripe" else ("m_tc", "m_cr")[c % 2]
            for (p, e, v0, v1) in rect_minus(u0, u1, y0, tops[c], holes):
                if e - p > 0.004 and v1 - v0 > 0.02:
                    B.face([W.P(p, v0, D), W.P(e, v0, D), W.P(e, v1, D), W.P(p, v1, D)], mk, want)
        if kind == "stripe":
            continue
        hh = 0.52
        for j in range(int((y1 - y0) / hh) + 1):
            u, v = x + w * (0.25 if j % 2 else 0.75), y0 + hh * (j + 0.5)
            if v > min(tops) - 0.16 or not free(u, v, 0.15) or r.random() < 0.03:
                continue
            if kind == "burst":
                for t in (0.0, _pi / 2):
                    L, b = 0.13, 0.016
                    M.face([W.P(p, q_, 0.0155) for (p, q_) in [(u + L * _c(t), v + L * _s(t)), (u - b * _s(t), v + b * _c(t)), (u - L * _c(t), v - L * _s(t)), (u + b * _s(t), v - b * _c(t))]], "m_cr", want)
                M.face([W.P(p, q_, 0.022) for (p, q_) in [(u + 0.034 * _c(k * _pi / 2), v + 0.034 * _s(k * _pi / 2)) for k in range(4)]], "m_or", want)
            elif kind == "disc":
                for (q2, dd, mk) in ((0.125, 0.0155, "m_or"), (0.085, 0.022, "m_cr"), (0.048, 0.0285, "m_rd")):
                    M.face([W.P(p, q_, dd) for (p, q_) in circ(u, v, q2, 16 if q2 > 0.1 else 12)], mk, want)
            else:
                for s in (-1, 1):
                    M.face([W.P(p, q_, 0.0155) for (p, q_) in [(u + s * 0.002, v - 0.12), (u + s * 0.07, v - 0.02), (u + s * 0.05, v + 0.07), (u + s * 0.002, v + 0.13)]], "m_ma" if s > 0 else "m_cu", want)
    B.done()
    M.done()


def paneling(W, a0, a1, y0, y1, holes, seed, keys=("m_wdk", "m_wd"), pw=0.2, w=0.014, b=0.006):
    tiles("Paneling", W, a0, a1, y0, y1, pw, y1 - y0, holes, lambda a, y, r: r.choices(keys, (0.72, 0.28))[0], seed, w=w, b=b, g=0.003, chip=0.0, gone=lambda a, y: H.N3((a, seed, 0), 1.7, 3) > 0.66)


def logs(W, a0, a1, y0, y1, holes, seed, ph=0.23):
    """Half-round logs laid up in chinking: the cowboy suite."""
    n = round((y1 - y0) / ph)
    ph = (y1 - y0) / n
    r = rnd(seed)
    want = _out(W)
    B = Batch("Chinking")
    for (x0, x1, v0, v1) in rect_minus(a0, a1, y0, y1, holes):
        B.face([W.P(x0, v0, 0.0085), W.P(x1, v0, 0.0085), W.P(x1, v1, 0.0085), W.P(x0, v1, 0.0085)], "m_s2", want)
    B.done()
    B = Batch("Log", 60)
    al = tuple(Vector(W.P(1, 0, 0)) - Vector(W.P(0, 0, 0)))
    for j in range(n):
        for (x0, x1, v0, v1) in rect_minus(a0, a1, y0 + ph * j + 0.011, y0 + ph * (j + 1) - 0.011, holes):
            if x1 - x0 < 0.05 or v1 - v0 < ph * 0.5:
                continue
            mk = r.choice(("m_wd", "m_wd", "m_ca", "m_wdk"))
            m, h = (v0 + v1) / 2, (v1 - v0) / 2
            pr = [(m - h * _c(q), 0.004 + 0.034 * _s(q)) for q in [_pi * k / 6 for k in range(7)]]
            e0, e1 = [W.P(x0, y, d) for (y, d) in pr], [W.P(x1, y, d) for (y, d) in pr]
            ring = [[B.bm.verts.new(g2b(p)) for p in e] for e in (e0, e1)]
            k = B.k(mk)
            for i in range(6):
                f = B.bm.faces.new([ring[0][i], ring[1][i], ring[1][i + 1], ring[0][i + 1]])
                f.material_index = k
                f.normal_update()
                if f.normal.dot(Vector((want[0], -want[2], want[1]))) < 0:
                    f.normal_flip()
            B.face(e0, mk, tuple(-q for q in al))
            B.face(e1, mk, al)
    B.done()


def slump(W, a0, a1, y0, y1, holes, seed, keys, cut=(), split=None):
    """Painted slump block: long blocks, their edges sagged and soft."""
    tiles("SlumpBlock", W, a0, a1, y0, y1, 0.4, 0.19, holes, lambda a, y, r: (keys[0] if r.random() < 0.9 else keys[1]) if split is None or y < split else (keys[2] if r.random() < 0.9 else keys[3]),
          seed, w=0.013, b=0.011, g=0.004, gone=lost(W, seed, cut, level=0.72), bond=0.5, chip=0.0)


def pads(x0, x1, z0, z1, h, holes, seed, keys=("m_cr", "m_s2"), s=0.6):
    """Acoustic pads stuck up in a grid; some have dropped off."""
    tiles("CeilPad", Ceiling(h), x0, x1, z0, z1, s, s, holes, lambda a, y, r: r.choices(keys, (0.88, 0.12))[0], seed, w=0.013, b=0.006, g=0.006, chip=0.0, gone=lost(Ceiling(h), seed, level=0.58, k=0.9))


def carpet(x0, x1, z0, z1, y, h, mk, mk2, seed, holes=(), worn=((0.0, 0.0),)):
    """Wall to wall carpet, trodden through to its backing along the way in."""
    B = Batch("Carpet")
    for (u0, u1, v0, v1) in rect_minus(x0, x1, z0, z1, holes):
        B.face([(u0, y + h, v0), (u1, y + h, v0), (u1, y + h, v1), (u0, y + h, v1)], mk, (0, 1, 0))
    o = B.done()
    K.densify(o, 0.9)

    def f(p, n=None, e=0.0):
        k = 0.7 * H.N3((p[0], 0.0, p[2]), 1.3, seed) + 0.3 * H.N3((p[0], 0.0, p[2]), 4.5, seed + 3)
        near = max(1.1 - math.hypot(p[0] - q[0], p[2] - q[1]) for q in worn)
        return k + max(0.0, near) * 0.45 - 0.42 + e
    K.fine(o, lambda p: f(p), 0.26, 0.05)
    K.fine(o, lambda p: f(p, None, 0.09), 0.26, 0.05)
    K.paint_rules(o, [(mk2, lambda p, n: f(p, n, 0.09), [mk]), ("m_s1", f, [mk, mk2])])


def lino(x0, x1, z0, z1, seed, star=None):
    """The lobby floor: turquoise and cream squares on the bias round an inlaid star."""
    r = rnd(seed)
    B = Batch("FloorTile", 60)
    F = lambda u, v, w: (u, w, v)
    s = 0.46
    c = lambda p, q: ((p + q) * s / 2, (p - q) * s / 2)
    for i in range(int((x0 + z0) / s) - 1, int((x1 + z1) / s) + 2):
        for j in range(int((x0 - z1) / s) - 2, int((x1 - z0) / s) + 2):
            P_ = [c(i, j), c(i + 1, j), c(i + 1, j + 1), c(i, j + 1)]
            for (n, k) in (((-1, 0), -x0), ((1, 0), x1), ((0, -1), -z0), ((0, 1), z1)):
                P_ = clip_half(P_, n, k) if len(P_) > 2 else P_
            P_ = clean(P_) if len(P_) > 2 else P_
            if len(P_) < 3 or area(P_) < 0.002 or r.random() < 0.035:
                continue
            m = (sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_))
            q = [(p[0] + (m[0] - p[0]) * 0.006, p[1] + (m[1] - p[1]) * 0.006) for p in P_]
            B.plate(F, q, 0.006, 0.0145, ("m_tq" if r.random() < 0.9 else "m_tqd") if (i + j) % 2 else ("m_cr" if r.random() < 0.9 else "m_s2"), 0.0)
    if star:
        sx, sz, R = star
        B.plate(F, circ(sx, sz, R, 40), 0.006, 0.022, "m_rd", 0.0)
        for k in range(8):
            t, L = _pi * k / 4, R * (0.94 if k % 2 == 0 else 0.6)
            g = lambda a, b: (sx + a * _c(t) - b * _s(t), sz + a * _s(t) + b * _c(t))
            B.plate(F, [g(0.1, 0.0), g(L * 0.35, 0.06), g(L, 0.0), g(L * 0.35, -0.06)], 0.015, 0.0295, "m_ye", 0.0)
    B.done()


# ------------------------------------------------------------------------------ lamps
def saucer(x, y, z, state="on", rng=5.5, mk="m_tq", **kw):
    """The rooms' ceiling lamp: a spun flying-saucer shade with a milk glass belly."""
    K.revolve("LampCup", [(0.0, 0.0), (0.0, 0.06), (-0.03, 0.055), (-0.034, 0.0)], (x, y, z), "y", "m_br", 18)
    H.revolve("LampSaucer", [(-0.028, 0.0), (-0.028, 0.07), (-0.055, 0.15), (-0.078, 0.235), (-0.086, 0.24), (-0.09, 0.23), (-0.084, 0.16), (-0.084, 0.0)], (x, y, z), "y", mk, 32)
    H.revolve("LampBelly", [(-0.08, 0.0), (-0.08, 0.15), (-0.1, 0.148), (-0.13, 0.11), (-0.145, 0.05), (-0.147, 0.0)], (x, y, z), "y", "bulb_dead" if state == "dead" else "lit", 24)
    K.revolve("LampKnob", [(-0.143, 0.0), (-0.143, 0.018), (-0.16, 0.014), (-0.168, 0.0)], (x, y, z), "y", "m_br", 12)
    if state != "dead":
        fixture_light("bulb", (x, y - 0.11, z), state, rng=rng, **kw)


def sputnik(x, y, z):
    """The lobby's lamp: a brass ball with rods flung out every way, a bulb on each."""
    K.revolve("SputnikCup", [(0.0, 0.0), (0.0, 0.075), (-0.025, 0.07), (-0.04, 0.02), (-0.04, 0.0)], (x, y, z), "y", "m_br", 22)
    c = (x, y - 0.36, z)
    K.tb("SputnikStem", (x, y - 0.03, z), c, 0.011, "m_br", 10)
    K.ball3("SputnikBall", c, 0.075, "m_br", 20, rings=8)
    for k in range(12):
        ph, t = (0.55, -0.1, -0.6)[k % 3], 2 * _pi * k / 12 + 0.2
        d = Vector((_c(t) * _c(ph), _s(ph), _s(t) * _c(ph)))
        e = Vector(c) + d * (0.4 if k % 3 == 1 else 0.33)
        dead = k in (4, 9)
        K.tb("SputnikRod", c, tuple(e), 0.006, "m_br", 8)
        K.tb("SputnikSocket", tuple(e - d * 0.035), tuple(e + d * 0.012), 0.015, "m_bk", 10)
        K.ball3("SputnikDead" if dead else "SputnikBulb", tuple(e + d * 0.036), 0.032, "bulb_dead" if dead else "bulb", 14, rings=6)
    fixture_light("bulb", (x, y - 0.62, z), "on", rng=7.0, shadow=True)      # under the rods: they throw no shadows down the walls


def tube_fitting(x, y, z, length, axis, dead=False):
    """A bare twin-tube batten on the ceiling, its end sockets, one tube gone if dead."""
    P = (lambda u, v, w: (x + u, y - v, z + w)) if axis == "x" else (lambda u, v, w: (x + w, y - v, z + u))
    L = length / 2
    K.loft_rings("TubeBatten", [[P(u, v, w) for (w, v) in ((-0.06, 0.0), (-0.06, 0.03), (-0.03, 0.055), (0.03, 0.055), (0.06, 0.03), (0.06, 0.0))] for u in (-L, L)], "m_cr")
    for (i, w) in enumerate((-0.045, 0.045)):
        for s in (-1, 1):
            p, q = P(s * L - s * 0.008, 0.026, w - 0.016), P(s * L - s * 0.038, 0.1, w + 0.016)
            K.rb("TubeSocket", min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), min(p[2], q[2]), max(p[2], q[2]), 0.005, "m_sd")
        if not (dead and i):
            K.tb("TubeLamp", P(-L + 0.03, 0.08, w), P(L - 0.03, 0.08, w), 0.015, "bulb_dead" if dead else "tube", 12)


def sconce(W, a, y, mk="m_tq"):
    """A bedside wall lamp, long dead: a brass arm and a cone shade."""
    ax = "z" if W.axis == "x" else "x"
    K.revolve("SconcePlate", [(0.0, 0.0), (0.0, 0.05), (W.out * 0.024, 0.046), (W.out * 0.028, 0.0)], W.P(a, y, 0.004), ax, "m_br", 18)
    K.sweep_tube("SconceArm", K.smooth_path([Vector(W.P(a, y, 0.02)), Vector(W.P(a, y - 0.02, 0.1)), Vector(W.P(a, y + 0.1, 0.15))], 4), 0.007, "m_br", 8)
    c = W.P(a, 0.0, 0.15)
    K.hoop("SconceShade", [(y + 0.24, 0.045), (y + 0.08, 0.1), (y + 0.083, 0.094), (y + 0.236, 0.04)], c, "y", mk, 20)
    K.revolve("SconceCap", [(y + 0.222, 0.0), (y + 0.222, 0.047), (y + 0.2385, 0.0435), (y + 0.2385, 0.0)], c, "y", mk, 16)
    K.tb("SconceStem", (c[0], y + 0.09, c[2]), (c[0], y + 0.23, c[2]), 0.007, "m_br", 8)
    K.ball3("SconceBulb", (c[0], y + 0.12, c[2]), 0.026, "bulb_dead", 12)


# ------------------------------------------------------------------------------ built-in things
def scene(W, a, y, w, h, kind, tilt=0.0, d=0.0375):
    """A framed print: the desert at sundown, the moon over a pool, or a cowboy boot."""
    R_ = math.radians(tilt)
    P0 = back_of(W, a, y, d)
    P = lambda u, v, q: P0(u * _c(R_) - v * _s(R_), u * _s(R_) + v * _c(R_), q)
    K.plate("PictureFrame", K.rrect(-w / 2, w / 2, -h / 2, h / 2, 0.012, 2), [K.rrect(-w / 2 + 0.045, w / 2 - 0.045, -h / 2 + 0.045, h / 2 - 0.045, 0.004, 2)], P, -0.016, 0.034, "m_wdk" if kind != "pool" else "m_br")
    B = Batch("Picture")
    X, Y = w / 2 - 0.04, h / 2 - 0.04
    R = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    oval = lambda cu, cv, ru, rv, n=20: [(cu + ru * _c(2 * _pi * k / n), cv + rv * _s(2 * _pi * k / n)) for k in range(n)]
    B.plate(P, R(-X - 0.008, X + 0.008, -Y - 0.008, Y + 0.008), -0.012, 0.0, {"desert": "m_or", "pool": "m_nv", "boot": "m_mu"}[kind], 0.0)
    if kind == "desert":
        B.plate(P, R(-X, X, Y * 0.35, Y), -0.005, 0.0075, "m_rd", 0.0)
        B.plate(P, oval(0.08, 0.0, 0.1, 0.1), -0.005, 0.015, "m_ye", 0.0)
        B.plate(P, [(-X, -Y), (X, -Y), (X, -Y * 0.4), (-X, -Y * 0.25)], -0.005, 0.0225, "m_tc", 0.0)
        for (u0, u1, v0, v1) in ((-0.2, -0.15, -Y * 0.9, 0.14), (-0.28, -0.25, -0.02, 0.07), (-0.275, -0.195, -0.045, -0.015), (-0.1, -0.07, -0.05, 0.04), (-0.155, -0.075, -0.075, -0.045)):
            B.plate(P, R(u0, u1, v0, v1), 0.0, 0.03, "m_gn", 0.0)
    elif kind == "pool":
        B.plate(P, oval(-0.15, 0.1, 0.07, 0.07), -0.005, 0.0075, "m_pa", 0.0)
        B.plate(P, oval(0.0, -Y * 0.55, X * 0.9, Y * 0.38), -0.005, 0.0075, "m_tq2", 0.0)
        B.plate(P, oval(-0.02, -Y * 0.58, X * 0.6, Y * 0.22), -0.002, 0.015, "m_sk", 0.0)
        for (u, v) in ((0.05, 0.16), (0.2, 0.09), (0.14, 0.19), (-0.02, 0.06)):
            B.plate(P, [(u - 0.012, v), (u, v - 0.02), (u + 0.012, v), (u, v + 0.02)], -0.005, 0.0075, "m_ye", 0.0)
    else:
        for q in (R(-0.06, 0.05, -0.04, 0.16), [(-0.06, -0.13), (0.045, -0.13), (0.045, -0.04), (-0.06, -0.04)], [(0.045, -0.13), (0.17, -0.13), (0.16, -0.075), (0.045, -0.035)], R(-0.06, -0.015, -0.17, -0.13), R(0.03, 0.17, -0.15, -0.13)):
            B.plate(P, q, -0.005, 0.0075, "m_rd", 0.0)
        for t in (0.0, _pi / 4):
            B.plate(P, [(0.04 * _c(t + k * _pi / 2) - 0.005, 0.07 + 0.04 * _s(t + k * _pi / 2)) for k in range(4)], 0.0, 0.015, "m_ye", 0.0)
    B.done()


def tv(W, a, y, seed, state="dark"):
    """A portable set on a bracket shelf: rounded shell, bulged screen in a mask, knobs, rabbit
    ears. state "smashed" has teeth of glass left, "gone" leaves the shelf."""
    P = back_of(W, a, y, 0.004)
    B = Batch("TVShelf")
    B.plate(lambda u, v, w: P(u, w, v), [(-0.45, 0.0), (0.45, 0.0), (0.45, 0.39), (0.4, 0.43), (-0.4, 0.43), (-0.45, 0.39)], -0.032, 0.0, "m_wd", 0.005)
    B.done()
    for s in (-0.28, 0.28):
        for (p, q) in (((0.014, -0.26), (0.3, -0.045)), ((0.0, -0.044), (0.36, -0.044)), ((0.016, -0.28), (0.016, -0.034))):
            K.tb("TVBracket", P(s, p[1], p[0]), P(s, q[1], q[0]), 0.012, "m_sd", 8)
    if state == "gone":
        return
    S_ = lambda e: [(u, v + 0.268) for (u, v) in K.rrect(-0.33 + e, 0.33 - e, -0.235 + e, 0.235 - e, 0.05, 4)]
    K.loft_rings("TVShell", [[P(u, v, d) for (u, v) in S_(e)] for (d, e) in ((0.06, 0.1), (0.1, 0.03), (0.16, 0.0), (0.385, 0.0), (0.4, 0.012), (0.4, 0.03), (0.385, 0.036))], "m_rd" if seed % 2 else "m_tq")
    for s in (-0.24, 0.24):
        K.tb("TVFoot", P(s, -0.001, 0.3), P(s, 0.045, 0.3), 0.02, "m_bk", 10)
        K.tb("TVFoot", P(s, -0.001, 0.15), P(s, 0.06, 0.15), 0.02, "m_bk", 10)
    scr = lambda e: [(u - 0.07, v + 0.268) for (u, v) in K.rrect(-0.215 + e, 0.215 - e, -0.17 + e, 0.17 - e, 0.06, 6)]
    K.loft_rings("TVMask", [[P(u, v, d) for (u, v) in scr(e)] for (d, e) in ((0.38, -0.012), (0.408, -0.012), (0.41, 0.0), (0.392, 0.012))], "m_cr")
    if state == "smashed":
        K.loft_rings("TVHollow", [[P(u, v, d) for (u, v) in scr(e)] for (d, e) in ((0.393, 0.01), (0.4, 0.016))], "m_bk")
        r = rnd(seed)
        B = Batch("TVGlass")
        for k in range(9):
            t = 2 * _pi * k / 9 + r.uniform(-0.2, 0.2)
            u, v = 0.19 * _c(t), 0.145 * _s(t)
            B.plate(lambda p, q, w: P(p - 0.07, q + 0.268, w), [(u - 0.035 * _s(t), v + 0.035 * _c(t)), (u + 0.035 * _s(t), v - 0.035 * _c(t)), (u * r.uniform(0.45, 0.7), v * r.uniform(0.45, 0.7))], 0.399, 0.4085, "m_st", 0.0)
        B.done()
    else:
        K.loft_rings("TVScreen", [[P(u, v, d) for (u, v) in scr(e)] for (d, e) in ((0.39, 0.008), (0.4, 0.03), (0.41, 0.08), (0.414, 0.13))], "m_gm")
    g = W.out
    for (v, rr) in ((0.41, 0.032), (0.32, 0.032), (0.235, 0.014), (0.195, 0.014)):
        K.revolve("TVKnob", [(0.0, 0.0), (0.0, rr), (g * 0.018, rr * 0.9), (g * 0.022, rr * 0.5), (g * 0.022, 0.0)], P(0.235, v, 0.383), "z" if W.axis == "x" else "x", "m_br", 16)
    for s in (-1, 1):
        K.tb("TVEar", P(s * 0.02, 0.502, 0.25), P(s * 0.26, 0.76 - 0.05 * s, 0.2), 0.0045, "m_ch", 6)
    K.ball3("TVEarFoot", P(0.0, 0.502, 0.25), 0.032, "m_bk", 12)


def coin_box(W, a, y):
    """MAGIC MASSAGE, 25 cents: the box by the bed and its cable."""
    P = back_of(W, a, y, 0.006)
    K.loft_rings("CoinBox", [[P(u, v, d) for (u, v) in K.rrect(-0.06 + e, 0.06 - e, -0.085 + e, 0.085 - e, 0.015, 3)] for (d, e) in ((0.0, 0.0), (0.055, 0.0), (0.063, 0.008))], "m_ch")
    B = Batch("CoinSlot")
    B.plate(P, [(-0.045, 0.0), (0.045, 0.0), (0.045, 0.065), (-0.045, 0.065)], 0.05, 0.0705, "m_rd", 0.0)
    B.plate(P, [(-0.012, -0.05), (0.012, -0.05), (0.012, -0.015), (-0.012, -0.015)], 0.05, 0.0705, "m_bk", 0.0)
    B.done()
    K.text_mesh("CoinText", "25", 0.045, lambda u, v, w: P(u, 0.033 + v, 0.07 + w), 0.0085, "m_cr", bold=0.003)
    K.sweep_tube("CoinCable", [P(0.0, -0.08, 0.02), P(0.005, -0.3, 0.018), P(0.0, 0.03 - (y % 4.0), 0.026)], 0.006, "m_bk", 6)


def mirror(W, a, y, w=0.6, h=0.75):
    """A cracked mirror in a brass frame."""
    P = back_of(W, a, y, 0.022)
    K.plate("MirrorFrame", K.rrect(-w / 2, w / 2, -h / 2, h / 2, 0.1, 5), [K.rrect(-w / 2 + 0.035, w / 2 - 0.035, -h / 2 + 0.035, h / 2 - 0.035, 0.07, 5)], P, 0.0, 0.03, "m_br")
    B = Batch("MirrorGlass")
    B.plate(P, K.rrect(-w / 2 + 0.03, w / 2 - 0.03, -h / 2 + 0.03, h / 2 - 0.03, 0.07, 5), 0.0, 0.0155, "m_sk2", 0.0)
    for (u0, v0, u1, v1) in ((0.05, 0.02, -0.2, 0.28), (0.05, 0.02, 0.22, 0.2), (0.05, 0.02, 0.12, -0.31), (0.05, 0.02, -0.23, -0.12), (0.085, -0.09, -0.06, -0.06)):
        L = math.hypot(u1 - u0, v1 - v0)
        n = (-(v1 - v0) / L * 0.004, (u1 - u0) / L * 0.004)
        B.plate(P, [(u0 - n[0], v0 - n[1]), (u1 - n[0] * 0.4, v1 - n[1] * 0.4), (u1 + n[0] * 0.4, v1 + n[1] * 0.4), (u0 + n[0], v0 + n[1])], 0.01, 0.0225, "m_sd", 0.0)
    B.done()


def coat_rail(W, a, y):
    P = back_of(W, a, y, 0.008)
    B = Batch("CoatRail")
    B.plate(P, K.rrect(-0.35, 0.35, -0.045, 0.045, 0.02, 3), 0.0, 0.026, "m_wdk", 0.005)
    B.done()
    for k in range(4):
        u = -0.26 + k * 0.173
        K.sweep_tube("CoatHook", K.smooth_path([Vector(P(u, 0.01, 0.02)), Vector(P(u, 0.0, 0.07)), Vector(P(u, 0.045, 0.085))], 3), 0.006, "m_br", 8)
    K.sweep_tube("WireHanger", [P(-0.287, -0.13, 0.07), P(0.113, -0.13, 0.07), P(-0.087, 0.0, 0.07)], 0.004, "m_st", 6, closed=True)


def key_board(a, y):
    """The key board behind the desk: pigeonholes, hooks, star tags."""
    P = back_of(WF("z", X1 - T, -1), a, y, 0.02)
    B = Batch("KeyBoard")
    B.plate(P, K.rrect(-0.72, 0.72, -0.46, 0.46, 0.04, 3), 0.0, 0.04, "m_wd", 0.006)
    r = rnd(4701)
    for j in range(3):
        for i in range(6):
            u, v = -0.575 + i * 0.23, 0.22 - j * 0.25
            B.plate(P, [(u - 0.095, v - 0.105), (u + 0.095, v - 0.105), (u + 0.095, v + 0.095), (u - 0.095, v + 0.095)], 0.03, 0.0485, "m_wdk", 0.0)
            B.plate(P, [(u - 0.103, v - 0.115), (u + 0.103, v - 0.115), (u + 0.103, v - 0.09), (u - 0.103, v - 0.09)], 0.03, 0.076, "m_wd", 0.004)
            K.sweep_tube("KeyHook", [P(u, v + 0.07, 0.044), P(u, v + 0.068, 0.08), P(u, v + 0.084, 0.088)], 0.005, "m_br", 6)
            if r.random() < 0.45:
                c = r.choice(("m_rd", "m_tq", "m_ye"))
                K.tb("Key", P(u, v + 0.075, 0.08), P(u + 0.004, v + 0.0, 0.066), 0.005, "m_ch", 6)
                for t in (0.0, _pi / 4):
                    B.plate(P, [(u + 0.042 * _c(t + _pi / 2 * k), v - 0.03 + 0.042 * _s(t + _pi / 2 * k)) for k in range(4)], 0.056, 0.066 + (0.0065 if t else 0.0), c, 0.0)
            elif r.random() < 0.4:
                B.plate(P, [(u - 0.06, v - 0.092), (u + 0.07, v - 0.092), (u + 0.055, v + 0.045), (u - 0.075, v + 0.04)], 0.046, 0.0585, "m_pa", 0.0)
    B.done()
    K.text_mesh("KeyTitle", "KEYS", 0.085, lambda u, v, w: P(u, 0.385 + v, 0.039 + w), 0.0095, "m_cr", bold=0.004)


def sunburst_clock(W, a, y, R=0.36):
    """A brass sunburst round a small black dial, stopped at ten past nine."""
    P = back_of(W, a, y, 0.02)
    ax, g = ("z" if W.axis == "x" else "x"), W.out
    for k in range(24):
        t = 2 * _pi * k / 24
        L = R if k % 2 == 0 else R * 0.7
        K.tb("ClockRay", P(0.1 * _c(t), 0.1 * _s(t), 0.03), P(L * _c(t), L * _s(t), 0.03), 0.009, "m_br", 6, r1=0.003)
        if k % 2 == 0:
            K.ball3("ClockBead", P(L * _c(t), L * _s(t), 0.03), 0.014, "m_wd", 8)
    H.revolve("ClockCase", [(0.0, 0.0), (0.0, 0.125), (g * 0.04, 0.14), (g * 0.055, 0.135), (g * 0.055, 0.122), (g * 0.046, 0.118), (g * 0.046, 0.0)], P(0, 0, 0), ax, "m_br", 32)
    B = Batch("ClockFace")
    B.plate(P, circ(0, 0, 0.12, 32), 0.04, 0.0535, "m_bk", 0.0)
    for k in range(12):
        t = k * _pi / 6
        q = lambda f, s: (f * _s(t) + s * _c(t), f * _c(t) - s * _s(t))
        B.plate(P, [q(0.088, -0.004), q(0.088, 0.004), q(0.108, 0.004), q(0.108, -0.004)], 0.05, 0.0605, "m_cr", 0.0)
    for (ang, L, w, d) in ((275, 0.06, 0.007, 0.0675), (60, 0.095, 0.005, 0.0745)):
        t = math.radians(ang)
        q = lambda f, s: (f * _s(t) + s * _c(t), f * _c(t) - s * _s(t))
        B.plate(P, [q(-0.02, -w), q(-0.02, w), q(L * 0.8, w), q(L, 0.0), q(L * 0.8, -w)], d - 0.015, d, "m_cr", 0.0)
    B.done()


def rate_board(W, a, y):
    P = back_of(W, a, y, 0.012)
    B = Batch("RateBoard")
    B.plate(P, K.rrect(-0.46, 0.46, -0.36, 0.36, 0.03, 3), 0.0, 0.035, "m_br", 0.005)
    B.plate(P, K.rrect(-0.425, 0.425, -0.325, 0.325, 0.015, 3), 0.01, 0.0425, "m_bk", 0.0)
    B.done()
    for (t, v, s) in (("RATES", 0.24, 0.1), ("SINGLE  $ 8", 0.1, 0.075), ("DOUBLE  $ 12", -0.005, 0.075), ("COWBOY  $ 20", -0.11, 0.075), ("CASH ONLY", -0.24, 0.085)):
        K.text_mesh("RateText", t, s, lambda p, q, w, v=v: P(p, v + q, 0.042 + w), 0.0085, "m_cr" if v > -0.2 else "m_ye", bold=0.003)


def exit_box(W, a, y):
    P = back_of(W, a, y)
    K.loft_rings("ExitCase", [[P(u, v, d) for (u, v) in K.rrect(-0.3 + e, 0.3 - e, -0.11 + e, 0.11 - e, 0.02, 3)] for (d, e) in ((0.0, 0.0), (0.07, 0.0), (0.08, 0.008))], "m_s2")
    K.text_mesh("ExitLight", "EXIT", 0.17, lambda p, q, w: P(p, q, 0.079 + w), 0.01, "exit", bold=0.008)


def wagon_wheel(W, a, y, R=0.55):
    ax, g = ("z" if W.axis == "x" else "x"), W.out
    c = W.P(a, y, 0.04)
    H.hoop("WheelRim", [(0.0, R - 0.06), (0.0, R - 0.008), (g * 0.06, R - 0.008), (g * 0.06, R - 0.06)], c, ax, "m_wd", 40)
    H.hoop("WheelTire", [(g * 0.009, R - 0.01), (g * 0.009, R + 0.004), (g * 0.052, R + 0.004), (g * 0.052, R - 0.01)], c, ax, "m_sd", 40)
    for k in range(10):
        if k != 3:
            t = 2 * _pi * k / 10 + 0.15
            K.tb("WheelSpoke", W.P(a + 0.06 * _c(t), y + 0.06 * _s(t), 0.07), W.P(a + (R - 0.05) * _c(t), y + (R - 0.05) * _s(t), 0.07), 0.024, "m_ca", 10, r1=0.018)
    K.revolve("WheelHub", [(-g * 0.03, 0.0), (-g * 0.03, 0.09), (g * 0.05, 0.1), (g * 0.09, 0.075), (g * 0.1, 0.0)], c, ax, "m_wdk", 20)


def peg_board(W, a, y, w, h):
    """The handyman's board in the back office: few tools left on it."""
    P = back_of(W, a, y, 0.006)
    B = Batch("PegBoard")
    B.plate(P, K.rrect(-w / 2, w / 2, -h / 2, h / 2, 0.01, 2), 0.0, 0.022, "m_wlt", 0.003)
    for i in range(int(w / 0.1) - 1):
        for j in range(int(h / 0.1) - 1):
            u, v = -w / 2 + 0.1 * (i + 1), -h / 2 + 0.1 * (j + 1)
            B.face([P(u + 0.008 * s, v + 0.008 * t, 0.0285) for (s, t) in ((-1, 0), (0, -1), (1, 0), (0, 1))], "m_bk", tuple(Vector(P(0, 0, 1)) - Vector(P(0, 0, 0))))
    B.done()
    K.tb("PegHammer", P(0.18, -0.22, 0.035), P(0.18, 0.14, 0.035), 0.014, "m_ca", 10)
    K.tb("PegHammerHead", P(0.1, 0.15, 0.035), P(0.27, 0.15, 0.035), 0.02, "m_sd", 10)
    K.tb("PegPlunger", P(0.4, -0.05, 0.065), P(0.4, 0.22, 0.065), 0.012, "m_wlt", 8)
    K.revolve("PegPlungerCup", [(-0.14, 0.0), (-0.14, 0.054), (-0.13, 0.058), (-0.07, 0.045), (-0.045, 0.02), (-0.045, 0.0)], P(0.4, 0.0, 0.065), "y", "m_rd", 18)
    K.sweep_tube("PegCord", [P(-0.28 + 0.12 * _c(q), -0.02 + 0.16 * _s(q), 0.034 + 0.012 * (k % 3)) for k, q in enumerate([2 * _pi * k / 20 for k in range(40)])], 0.009, "m_or", 6)


# ------------------------------------------------------------------------------ stairs and roof
def flight(l0, l1, s0, s1, y0, y1, riser, tread, nose):
    """One flight along z over its smooth ramp: painted risers, worn treads, a metal nosing."""
    n = 20
    sg = 1 if s1 > s0 else -1
    B = Batch("StairTread")
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        top = y0 + (y1 - y0) * (i + 0.5) / n
        F = lambda u, v, w: (u, top + w, v)
        box("StairStep", l0, l1 - 0.001, y0, top - 0.03, min(a, b), max(a, b), riser, collide=False)
        p, q = sorted((a - 0.028 * sg, b - 0.008 * sg))
        B.plate(F, [(l0 + 0.012, p), (l1 - 0.012, p), (l1 - 0.012, q), (l0 + 0.012, q)], -0.032, 0.006, tread[0] if i % 4 else tread[1], 0.01)
        p, q = sorted((a - 0.016 * sg, a + 0.03 * sg))
        B.plate(F, [(l0 + 0.06, p), (l1 - 0.06, p), (l1 - 0.06, q), (l0 + 0.06, q)], 0.0, 0.0135, nose, 0.003)
    B.done()


def stair_guard(x, s0, s1, y0, newel, rod, rail_mk, ball, bead, seed):
    """The guardrail up the open side of a flight() that climbs 4 m along z from s0 (height y0) to s1:
    newels, two rods to a step, a rounded rail. x: its line, inside the lane. The blockout's
    stair_guard_col() is its collision."""
    r = rnd(seed)
    g = 1 if s1 > s0 else -1
    L = abs(s1 - s0)
    z = lambda d: s0 + g * d
    tread = lambda d: y0 + 4.0 * (min(19, int(d / L * 20)) + 0.5) / 20 + 0.004
    top = lambda d: y0 + 4.0 * d / L + 0.95
    posts = (0.12, L / 2 + 0.12, L - 0.1)
    for d in posts:
        K.rb("GuardNewel", x - 0.036, x + 0.036, tread(d), top(d) + 0.06, z(d) - 0.036, z(d) + 0.036, 0.008, newel)
        K.ball3("GuardBall", (x, top(d) + 0.092, z(d)), 0.044, ball, 16)
    for (p, q) in zip(posts, posts[1:]):
        K.loft_rings("GuardRail", [[(x + u, top(d) + v, z(d)) for (u, v) in K.rrect(-0.032, 0.032, -0.026, 0.026, 0.018, 3)] for d in (p + 0.03, q - 0.03)], rail_mk)
    n = 40
    gone = set(r.sample(range(4, n - 4), 2))      # knocked out
    for k in range(n):
        d = L * (k + 0.5) / n
        if k in gone or min(abs(d - p) for p in posts) < 0.07:
            continue
        K.tb("GuardRod", (x, tread(d) - 0.004, z(d)), (x, top(d) - 0.012, z(d)), 0.009, rod, 8)
        if bead and k % 4 == 1:
            K.ball3("GuardBead", (x, (tread(d) + top(d)) / 2, z(d)), 0.026, bead, 10)


def stair_rails():
    x, zm = 16.1, (S0 + S1) / 2
    for z in (S0 + 0.08, zm, S1 - 0.08):       # between the flights upstairs
        K.rb("Newel", x - 0.038, x + 0.038, 3.99, 5.02, z - 0.038, z + 0.038, 0.008, "m_tqd")
        K.ball3("NewelBall", (x, 5.05, z), 0.048, "m_br", 16)
    for h, (p, q) in enumerate(((S0 + 0.1, zm - 0.03), (zm + 0.03, S1 - 0.1))):
        K.loft_rings("LandingRail", [[(x + u, 4.97 + v, z) for (u, v) in K.rrect(-0.034, 0.034, -0.022, 0.022, 0.018, 3)] for z in (p, q)], "m_wdk")
        K.tb("RailRod", (x, 4.1, p), (x, 4.1, q), 0.012, "m_tqd", 8)
        for k in range(1, 10):
            if (h, k) not in ((0, 4), (1, 7)):
                z = p + (q - p) * k / 10
                K.tb("RailRod", (x, 4.1, z), (x, 4.955, z), 0.009, "m_tqd", 6)
                if k % 2:
                    K.ball3("RailBead", (x, 4.55, z), 0.026, "m_ye", 10)
    W = WF("z", X1 - T, -1)       # a handrail on brackets up the outer wall
    K.sweep_tube("StairHandrail", [W.P(S0 + 0.1, 0.98, 0.0), W.P(S0 + 0.1, 0.98, 0.07), W.P(S0 + 0.14, 1.0, 0.085), W.P(S1 - 0.2, 4.76, 0.085), W.P(S1 + 0.08, 4.95, 0.085), W.P(S1 + 0.14, 4.96, 0.07), W.P(S1 + 0.14, 4.96, 0.0)], 0.023, "m_wdk", 12)
    for k in range(4):
        z = S0 + 0.6 + 1.25 * k
        y = 0.888 + (z - S0) * 0.804
        K.sweep_tube("RailBracket", [W.P(z, y - 0.1, 0.0), W.P(z, y - 0.1, 0.06), W.P(z, y - 0.07, 0.085), W.P(z, y - 0.01, 0.085)], 0.008, "m_br", 8)
    (hx0, hx1, hz0, hz1) = HATCH       # round the hatch on the roof: a curb, pipes on posts
    for (x0, x1, z0, z1) in ((hx0 - 0.1, hx0, hz0, hz1 + 0.1), (hx1, hx1 + 0.1, hz0, hz1 + 0.1), (hx0, hx1, hz1, hz1 + 0.1)):
        K.rb("HatchCurb", x0, x1, 7.99, 8.16, z0, z1, 0.014, "m_cn")
    c0, c1, e, f = hx0 - 0.05, hx1 + 0.05, hz1 + 0.05, hz0 + 0.06
    loop = [Vector(p) for p in ((c0, 8.15, f), (c0, 8.975, f), (c0, 8.975, e), (c1, 8.975, e), (c1, 8.975, f), (c1, 8.15, f))]
    pts = [loop[0]]
    for a, b, c in zip(loop, loop[1:], loop[2:]):
        u, v = (a - b).normalized() * 0.1, (c - b).normalized() * 0.1
        pts += [b + u, b + u * 0.35 + v * 0.1, b + u * 0.1 + v * 0.35, b + v]
    K.sweep_tube("HatchRail", pts + [loop[-1]], 0.024, "m_ye", 12)
    K.sweep_tube("HatchRail", [(c0, 8.56, f), (c0, 8.56, e), (c1, 8.56, e), (c1, 8.56, f)], 0.015, "m_ye", 8)
    for (x, z) in ((c0, (f + e) / 2), (c0, e), ((c0 + c1) / 2, e), (c1, e), (c1, (f + e) / 2)):
        K.tb("HatchPost", (x, 8.15, z), (x, 8.965, z), 0.02, "m_ye", 10)


def roof_things():
    for (x, z) in ((2.0, 11.2), (9.4, 12.0), (11.6, 15.2), (16.6, 2.2), (14.0, 5.6)):
        h = 0.28
        K.revolve("VentPipe", [(0.0, 0.16), (0.012, 0.15), (0.05, 0.1), (0.06, 0.082), (h, 0.082), (h, 0.07), (h - 0.1, 0.07), (h - 0.1, 0.0)], (x, 8.0, z), "y", "m_st", 22)
        for q in range(3):
            t = 2 * _pi * q / 3
            K.tb("VentStay", (x + 0.076 * _c(t), 8.0 + h - 0.04, z + 0.076 * _s(t)), (x + 0.076 * _c(t), 8.0 + h + 0.035, z + 0.076 * _s(t)), 0.006, "m_st", 6)
        K.revolve("VentCap", [(h + 0.025, 0.0), (h + 0.025, 0.14), (h + 0.02, 0.15), (h + 0.03, 0.15), (h + 0.075, 0.02), (h + 0.08, 0.0)], (x, 8.0, z), "y", "m_st", 24)
    for (x, z) in ((0.8, 10.8), (12.3, 15.6), (17.2, 0.8), (17.2, 15.6)):
        K.revolve("RoofDrain", [(0.0, 0.17), (0.02, 0.16), (0.022, 0.12), (0.012, 0.1), (0.012, 0.0)], (x, 8.0, z), "y", "m_gm", 24)
        for q in range(6):
            t = _pi * q / 3
            K.sweep_tube("DrainCage", [(x + 0.1 * _c(t), 8.01, z + 0.1 * _s(t)), (x + 0.085 * _c(t), 8.07, z + 0.085 * _s(t)), (x, 8.1, z)], 0.006, "m_gm", 6)
    B = Batch("RoofSeam")       # laps of the felt
    laps = [(13.21, 17.69, z) for z in (1.4, 2.5, 3.6, 4.7, 5.8, 6.9, 8.0)] + [(0.31, 5.0, 11.45), (5.0, 14.36, 11.45), (3.35, 5.0, 12.3), (8.0, 14.36, 12.3), (8.0, 14.36, 13.05), (3.35, 5.0, 13.9), (8.0, 17.69, 13.9), (3.35, 17.69, 15.0)]
    for (x0, x1, z) in laps:
        B.plate(lambda u, v, w: (u, 8.0 + w, v), [(x0, z), (x1, z + 0.02), (x1, z + 0.12), (x0, z + 0.1)], 0.0, 0.009, "m_gm", 0.0)
    B.done()
    for x in (9.0, 10.5, 12.0):
        K.rb("Sleeper", x - 0.07, x + 0.07, 8.0, 8.08, 13.28, 13.72, 0.012, "m_wdk")
        K.sweep_tube("PipeStrap", [(x, 8.08, 13.42)] + [(x, 8.15 + 0.079 * _s(q), 13.5 - 0.079 * _c(q)) for q in [_pi * k / 6 for k in range(7)]] + [(x, 8.08, 13.58)], 0.007, "m_sd", 6)
    K.pipe("RoofPipe", [(12.75, 8.15, 13.5), (10.0, 8.15, 13.5), (8.4, 8.15, 13.5)], 0.07, "m_ru", t=0.008, sides=18)
    with K.sub((15.2, 8.0, 2.6), yaw=-26):       # the aerial, blown over
        K.sweep_tube("Aerial", [(-1.2, 0.03, 0.0), (1.2, 0.075, 0.0)], 0.018, "m_sl", 10)
        for k in range(7):
            x, L = -0.95 + k * 0.32, 0.55 - 0.05 * k
            K.tb("AerialRod", (x, 0.055 + 0.0055 * k, -L), (x, 0.055 + 0.0055 * k, L), 0.007, "m_sl", 6)


def trash():
    """Paper and cloth where people left in a hurry."""
    r = rnd(4931)
    away = ((6.6, 12.9, 1.5), (10.6, 15.2, 1.0), (15.1, 4.8, 0.9))
    for (x0, x1, z0, z1, y, n) in ((13.6, 17.2, 0.8, 8.4, 0.0145, 9), (0.7, 3.8, 10.8, 15.6, 0.015, 5), (4.9, 8.0, 10.8, 15.6, 0.015, 4), (9.2, 12.5, 10.8, 15.6, 0.015, 5), (9.2, 12.5, 10.8, 15.6, 4.008, 5), (13.6, 17.2, 0.8, 7.6, 4.015, 5), (0.8, 3.8, 10.8, 13.0, 4.008, 3)):
        laid = []
        for k in range(n * 4):
            x, z, yaw = r.uniform(x0, x1), r.uniform(z0, z1), r.uniform(0, 360)
            if len(laid) >= n or not clear_of(SPOTS, x, 0.0 if y < 1 else 4.0, z) or any(math.hypot(x - q[0], z - q[1]) < 0.5 for q in laid) or any(math.hypot(x - q[0], z - q[1]) < q[2] for q in away):
                continue
            laid.append((x, z))
            if k % 4 == 3:
                dropped(x, y, z, r.uniform(0.17, 0.26), r.uniform(0.12, 0.18), yaw, r.choice(("m_tq", "m_or", "m_cr", "m_rd")), k)
            else:
                sheet(x, y, z, yaw, 900 + k, r.choice(("m_pa", "m_pa", "m_mu")))
