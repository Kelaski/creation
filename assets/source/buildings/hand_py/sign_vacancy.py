# The motel's sign: a round-cornered enamel name board, a sheet-steel arrow swooping down past it
# to the office door with sockets of bulbs round its edge, a comet-tailed atomic star on the
# corner, and NO VACANCY in red neon in a tin box below. Run by blockout_py/signs.py; same
# envelope, face and paint as the first one. The lights sit on the bulbs and the tubes.
COLORS.update(roles({"sv_rim": "trim_white", "sv_gm": "gunmetal", "sv_st": "steel", "sv_sl": "steel_lt", "sv_ye": "amber", "sv_rd": "red_dk", "sv_bk": "black", "sv_dead": "stone_dk", "sv_nv": "trim_navy", "sv_or": "orange", "sv_br": "brass"}))


def _sv_plate(base, P, w0, w1, mk, bevel=0.0):
    F = lambda u, v, w: (u, v, -w)
    rings = [(P, w0), (P, w1 - bevel)] + ([(H.offset2d(P, bevel * 0.35), w1 - bevel * 0.35), (H.offset2d(P, bevel), w1)] if bevel else [(P, w1)][:0])
    return H.loft_rings(base, [[F(u, v, w) for (u, v) in q] for (q, w) in rings], mk)


def sign_vacancy():
    D = 0.1
    F = lambda u, v, w: (u, v, -w)
    BX0, BX1, BY0, BY1 = -1.3, 2.4, 0.12, 1.1
    for x in (-1.95, -0.6, 0.7, 1.9):
        H.rb("BackPost", x - 0.035, x + 0.035, -0.72 if x > -1 else -0.15, 1.05, -0.0525, 0.0, 0.006, "sv_gm")
    for y in (0.93, 0.24, -0.35):
        H.rb("BackRail", -2.05 if y > 0 else -0.66, 1.95, y - 0.025, y + 0.025, -0.06, -0.006, 0.006, "sv_gm")
    # the name board
    P = H.rrect(BX0, BX1, BY0, BY1, 0.16, 12)
    H.loft_rings("PaintBoard", [[F(u, v, w) for (u, v) in q] for (q, w) in ((P, 0.051), (P, 0.085), (H.offset2d(P, 0.004), 0.094), (H.offset2d(P, 0.014), D))], "paint")
    H.frame_ring("Rim", H.offset2d(P, 0.035), F, D - 0.006, D + 0.014, 0.032, "sv_rim")
    H.sweep_tube("RimRoll", [F(u, v, D - 0.02) for (u, v) in H.offset2d(P, -0.006)], 0.019, "sv_sl", 10, closed=True)
    for x in (BX0 + 0.14, (BX0 + BX1) / 2, BX1 - 0.14):
        for y in (BY0 + 0.1, BY1 - 0.1):
            H.revolve("Rivet", [(0.0, 0.016), (-0.006, 0.014), (-0.01, 0.007), (-0.011, 0.0)], (x, y, -D + 0.001), "z", "sv_gm", 12)
    for (x, y, rr) in ((-1.02, 0.28, 0.05), (2.1, 0.3, 0.045), (0.1, 0.205, 0.035), (-1.1, 0.95, 0.032)):
        pts = [(x + rr * (1 + 0.28 * math.sin(3 * t + x) + 0.15 * math.sin(5 * t)) * math.cos(t), y + rr * 0.8 * (1 + 0.25 * math.sin(2 * t + y * 9)) * math.sin(t)) for t in [2 * math.pi * k / 20 for k in range(20)]]
        B = Batch("Chip")
        B.plate(F, [(x + (u - x) * 1.35, y + (v - y) * 1.35) for (u, v) in pts], D - 0.002, D + 0.0065, "hstain", 0.0)
        B.plate(F, pts, D, D + 0.0125, "hrust", 0.0)
        B.done()
    # the arrow: a shaft that bows out, a broad head over the door; a steel tray, a yellow face, a red core
    cx = -1.95
    n = 10
    def arrow(e):      # the outline drawn in by e, corners kept clean
        half = lambda y: (y + 1.05 - e * 2.075) * 0.55        # the head's sloping sides
        ys = [1.5 - e - 1.7 * k / n for k in range(n + 1)]
        side = [(0.17 + 0.07 * math.sin(math.pi * k / n) - e, y) for k, y in enumerate(ys)]
        b = -0.2 - e
        return [(cx - u, v) for (u, v) in side] + [(cx - half(b - 0.01), b), (cx - half(b - 0.04), b - 0.04), (cx, -1.05 + e * 2.075), (cx + half(b - 0.04), b - 0.04), (cx + half(b - 0.01), b)] + [(cx + u, v) for (u, v) in side[::-1]]
    A = arrow(0)
    H.plate("ArrowTray", arrow(0.012), [], F, 0.014, D - 0.03, "sv_st")
    H.plate("ArrowLip", A, [arrow(0.03)], F, D - 0.038, D + 0.03, "sv_sl")
    H.plate("ArrowFace", arrow(0.026), [], F, D - 0.05, D, "sv_ye")
    H.plate("ArrowCore", arrow(0.115), [], F, D - 0.01, D + 0.0085, "sv_rd")
    ring = arrow(0.07)
    length = [0.0]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        length.append(length[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    N = round(length[-1] / 0.19)
    bulbs = []
    for k in range(N):
        s = length[-1] * k / N
        i = max(j for j in range(len(ring)) if length[j] <= s)
        a, b = ring[i], ring[(i + 1) % len(ring)]
        t = (s - length[i]) / max(1e-6, length[i + 1] - length[i])
        bulbs.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    dead = {2, 9, 10, 17, 23}
    for k, (x, y) in enumerate(bulbs):
        H.revolve("BulbCup", [(0.004, 0.0), (0.004, 0.026), (-0.014, 0.03), (-0.018, 0.027), (-0.018, 0.02), (-0.006, 0.018), (-0.006, 0.0)], (x, y, -D), "z", "sv_sl", 12)
        if k == 10:
            continue        # an empty socket
        d = k in dead
        H.revolve("BulbDead" if d else "Bulb", [(-0.004, 0.0), (-0.004, 0.013), (-0.02, 0.016), (-0.036, 0.0255), (-0.05, 0.025), (-0.062, 0.016), (-0.067, 0.0)], (x, y, -D), "z", "sv_dead" if d else "bulb", 12)
    lit = [b for k, b in enumerate(bulbs) if k not in dead]
    for want in ((cx + 0.15, 1.1), (cx - 0.2, 0.3), (cx, -0.85)):
        b = min(lit, key=lambda q: math.hypot(q[0] - want[0], q[1] - want[1]))
        sign_lamp((b[0], b[1], -D - 0.045), (b[0], b[1], -D), "amber", 1.8)
    # the star on the board's corner: folded tin points, three comet rods back over the board's edge
    SX, SY = BX1 - 0.25, BY1 + 0.12
    H.sweep_tube("StarStem", [(SX, SY - 0.2, -0.05), (SX, SY, -0.05), (SX, SY, -D - 0.03)], 0.02, "sv_gm", 10)
    for k in range(3):
        a = math.radians(168 + 12 * k)
        H.tb("StarTail", (SX + 0.1 * math.cos(a), SY + 0.1 * math.sin(a), -D - 0.045), (SX + (0.85 - 0.12 * k) * math.cos(a), SY + (0.85 - 0.12 * k) * math.sin(a) * 0.45, -D - 0.045), 0.011, "sv_br", 8, r1=0.004)
    B = Batch("StarPoint", 20)
    for k in range(16):
        t = math.pi * k / 8
        L = 0.42 if k % 4 == 0 else 0.3 if k % 2 == 0 else 0.18
        pt = lambda l, s, h: (SX + l * math.cos(t) - s * math.sin(t), SY + l * math.sin(t) + s * math.cos(t), -D - 0.04 - h)
        tip, rd = pt(L, 0, 0.012), pt(0.11, 0, 0.034)
        for s in (-1, 1):
            e = pt(0.1, s * 0.03, 0.006)
            B.face([pt(0.04, 0, 0.03), e, rd], "sv_ye", (0, 0, -1))
            B.face([e, tip, rd], "sv_ye", (0, 0, -1))
            B.face([pt(0.04, 0, 0.0), e, tip], "sv_or", (0, 0, 1))
    B.done()
    H.revolve("StarHub", [(-D - 0.02, 0.0), (-D - 0.02, 0.06), (-D - 0.05, 0.085), (-D - 0.08, 0.08), (-D - 0.085, 0.05), (-D - 0.085, 0.0)], (SX, SY, 0.0), "z", "sv_br", 24)
    H.revolve("StarBulb", [(-D - 0.08, 0.0), (-D - 0.08, 0.03), (-D - 0.1, 0.048), (-D - 0.125, 0.046), (-D - 0.143, 0.028), (-D - 0.15, 0.0)], (SX, SY, 0.0), "z", "bulb", 18)
    sign_lamp((SX, SY, -D - 0.11), (SX, SY, -D), "warm", 1.6)
    # NO VACANCY
    VX0, VX1, VY0, VY1 = -1.3, 2.4, -0.62, -0.02
    V = H.rrect(VX0, VX1, VY0, VY1, 0.08, 6)
    H.loft_rings("VacancyBox", [[F(u, v, w) for (u, v) in q] for (q, w) in ((V, 0.051), (V, D + 0.022), (H.offset2d(V, 0.006), D + 0.03), (H.offset2d(V, 0.022), D + 0.03), (H.offset2d(V, 0.028), D + 0.022), (H.offset2d(V, 0.03), D - 0.012))], "sv_gm")
    ZN = -D - 0.07
    back = -D + 0.012
    word = "NO VACANCY"
    dead = (0, 1, 6)
    mids = []
    for i, ch in enumerate(word):
        xr = VX1 - 0.22 - i * 0.345
        mids.append((xr - 0.11, VY0 + 0.14 + 0.16))
        for line in () if ch == " " else STROKES[ch]:
            pts = [(xr - u * 0.22, VY0 + 0.14 + v * 0.32, ZN) for (u, v) in line]
            shut = len(pts) > 3 and (Vector(pts[0]) - Vector(pts[-1])).length < 1e-4
            src = pts[:-1] if shut else pts
            out = []
            for k, p in enumerate(src):       # bend the corners as glass does
                a, b = src[k - 1], src[(k + 1) % len(src)]
                if not shut and k in (0, len(src) - 1):
                    out.append(Vector(p))
                    continue
                p, a, b = Vector(p), Vector(a), Vector(b)
                e = min(0.05, (a - p).length * 0.4, (b - p).length * 0.4)
                u, v = (a - p).normalized() * e, (b - p).normalized() * e
                out += [p + u * (1 - t) ** 2 + v * t ** 2 for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
            o_ = i in dead
            mk = "sv_dead" if o_ else "neon_red"
            H.sweep_tube("NeonDead" if o_ else "NeonWord", [tuple(p) for p in out], 0.019, mk, 10, closed=shut)
            for p in ([out[0]] if shut else [out[0], out[-1]]):
                H.tb("NeonStub", (p.x, p.y, back + 0.004), (p.x, p.y, ZN), 0.0165, "sv_gm", 10)
            m = out[len(out) // 2]
            H.tb("NeonPost", (m.x, m.y, back + 0.004), (m.x, m.y, ZN + 0.006), 0.006, "sv_sl", 8)
    sign_lamp((mids[4][0], mids[4][1], ZN), (mids[4][0], mids[4][1], -D), "red", 2.0, flicker=True)
    sign_lamp((mids[8][0], mids[8][1], ZN), (mids[8][0], mids[8][1], -D), "red", 2.0, flicker=True)
    # two goosenecks over the board (long dead)
    for x in (-0.6, 0.9):
        H.sweep_tube("GooseNeck", H.smooth_path([Vector(p) for p in ((x, BY1 - 0.05, -0.02), (x, BY1 + 0.16, -0.06), (x, BY1 + 0.24, -0.2), (x, BY1 + 0.19, -0.34))], 5), 0.012, "sv_gm", 10)
        H.revolve("GooseShade", [(0.04, 0.0), (0.04, 0.022), (0.0, 0.035), (-0.06, 0.1), (-0.066, 0.1), (-0.004, 0.028), (-0.004, 0.0)], (x, BY1 + 0.165, -0.35), "y", "sv_nv", 24)
        H.ball3("GooseBulb", (x, BY1 + 0.125, -0.35), 0.026, "sv_dead", 12)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.5, BY1 - BY0 - 0.3)
    sign_join()
