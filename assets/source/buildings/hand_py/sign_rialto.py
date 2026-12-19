# The Rialto's sign: a tall enamel blade on bracket arms with RIALTO bent down it in red neon on a
# black glass panel, pink tubes at its head and foot, a column of lamps each side; beside it the
# NOW SHOWING board in a rolled chrome rim, lamps over and under it, a blue tube along its foot.
# Run by blockout_py/signs.py; same envelope, face and paint as the first one. The lights sit on
# live tubes and lamps; what is dead is dark.
COLORS.update(roles({"ri_ch": "steel_lt", "ri_gm": "gunmetal", "ri_bk": "black", "ri_br": "brass", "ri_cr": "wall_cream", "ri_dead": "stone_dk"}))


def _ri_bend(base, P_, r, mk, closed=False, n=8):
    """A round tube through points of one z plane: framed on that plane, so no bend twists it."""
    m, rings = len(P_), []
    for i in range(m + (1 if closed else 0)):
        p = P_[i % m]
        a, b = (P_[(i - 1) % m], P_[(i + 1) % m]) if closed else (P_[max(i - 1, 0)], P_[min(i + 1, m - 1)])
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        rings.append([(p[0] - d.y * r * math.cos(t), p[1] + d.x * r * math.cos(t), p[2] + r * math.sin(t)) for t in [2 * math.pi * k / n for k in range(n)]])
    return H.loft_rings(base, rings, mk, sharp=60)


def _ri_tube(base, pts, z, mk, back, r=0.02, k=4, closed=False, posts=()):
    """Bent neon: a round-cornered run whose blacked-out ends turn in to the metal."""
    P_ = [(x, y, z) for (x, y) in pts]
    P_ = H.smooth_path(P_, k) if k and not closed else P_
    _ri_bend(base, P_, r, mk, closed)
    if not closed:
        for (a, b) in ((P_[0], P_[1]), (P_[-1], P_[-2])):
            d = (Vector(a) - Vector(b)).normalized()
            e = Vector(a) + d * 0.016
            H.sweep_tube("NeonEnd", [tuple(Vector(a) - d * 0.008), tuple(Vector(a) + d * 0.01), tuple(e + Vector((0, 0, 0.02))), (e.x, e.y, back + 0.006)], r * 1.5, "ri_gm", 8)
    for (x, y) in posts:
        H.tb("NeonPost", (x, y, back + 0.004), (x, y, z + r * 0.7), 0.007, "ri_ch", 6)


def _ri_lamp(x, y, z, live):
    """A screw-in lamp in a spun cup, standing out of the face at depth z."""
    H.revolve("BulbCup", [(0.006, 0.052), (-0.008, 0.052), (-0.022, 0.036), (-0.01, 0.024), (-0.01, 0.0)], (x, y, z), "z", "ri_ch", 8)
    H.revolve("Bulb", [(-0.006, 0.018), (-0.018, 0.02), (-0.04, 0.038), (-0.062, 0.036), (-0.08, 0.02), (-0.086, 0.0)], (x, y, z), "z", "neon_amber" if live else "ri_dead", 8)


def _ri_chips(spots, w):
    B = Batch("Chip")
    for (x, y, rr) in spots:
        pts = [(x + rr * (1 + 0.28 * math.sin(3 * t + x) + 0.15 * math.sin(5 * t)) * math.cos(t), y + rr * 0.8 * (1 + 0.25 * math.sin(2 * t + y * 9)) * math.sin(t)) for t in [2 * math.pi * k / 18 for k in range(18)]]
        F = lambda u, v, q: (u, v, -q)
        B.plate(F, [(x + (u - x) * 1.35, y + (v - y) * 1.35) for (u, v) in pts], w - 0.002, w + 0.0065, "hstain", 0.0)
        B.plate(F, pts, w, w + 0.0125, "hrust", 0.0)
    B.done()


def sign_rialto():
    D = 0.1
    F = lambda u, v, w: (u, v, -w)
    for x in (-0.56, 1.06, 2.22):
        H.noback(H.rb("BackPost", x - 0.04, x + 0.04, -0.6, 0.44, -0.0435, -0.031, 0.004, "ri_gm"), (0, 0, 1))
    # the blade stands 24 cm off the wall on three pairs of arms, clear of the cornice's lip
    LX0, LX1, LY0, LY1 = -2.75, -1.55, -1.32, 1.56
    BB, BF = -0.24, -0.36
    CXL = (LX0 + LX1) / 2
    for y in (-1.0, -0.1, 0.6):
        H.rb("BladePlate", CXL - 0.3, CXL + 0.3, y - 0.09, y + 0.09, -0.0625, -0.031, 0.005, "ri_gm")
        for x in (CXL - 0.22, CXL + 0.22):
            H.rb("BladeArm", x - 0.025, x + 0.025, y - 0.025, y + 0.025, BB - 0.02, -0.04, 0.005, "ri_gm")
            H.tb("BladeBrace", (x, y - 0.3, BB - 0.01), (x, y - 0.03, -0.05), 0.014, "ri_gm", 8)
            H.hexbolt("BladeBolt", (x, y + 0.062, -0.0625), (0, 0, -1), 0.013, "ri_ch")
    hull("PaintBlade", [(x, y, z) for (x, y) in _round_rect(LX0, LX1, LY0, LY1, 0.25, 5) for z in (BF, BB)], "paint", collide=True)
    P_ = H.rrect(LX0, LX1, LY0, LY1, 0.25, 8)
    H.loft_rings("BladeBack", [[F(u, v, w) for (u, v) in H.offset2d(P_, i)] for (i, w) in ((-0.04, -BB + 0.01), (-0.04, -BB - 0.008), (-0.06, -BB - 0.02))], "ri_gm")
    for w in (-BB + 0.022, -BF - 0.022):      # chrome rolls round both edges of the pan
        H.sweep_tube("BladeRoll", [F(u, v, w) for (u, v) in H.offset2d(P_, 0.004 - 0.008)], 0.02, "ri_ch", 8, closed=True)
    H.frame_ring("BladeRim", H.offset2d(P_, -0.035), F, -BF - 0.006, -BF + 0.014, 0.03, "ri_cr")
    Gp = H.rrect(LX0 + 0.28, LX1 - 0.28, LY0 + 0.2, LY1 - 0.2, 0.1, 5)
    B = Batch("BladeGlass")
    B.plate(F, H.rrect(LX0 + 0.29, LX1 - 0.29, LY0 + 0.21, LY1 - 0.21, 0.09, 5), -BF - 0.002, -BF + 0.012, "ri_bk", 0.004)
    B.done()
    H.frame_ring("BladeGlassRim", H.offset2d(Gp, 0.004), F, -BF - 0.002, -BF + 0.022, 0.022, "ri_br")
    ZN, zg = BF - 0.07, BF - 0.012
    arc = lambda cx, cy, rx, ry, a0, a1, n: [(cx + rx * math.cos(a0 + (a1 - a0) * k / n), cy + ry * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    pi = math.pi
    STK = {"R": [[(0.05, 0.0), (0.05, 0.5), (0.05, 0.97)] + arc(0.55, 0.74, 0.4, 0.23, pi / 2, -pi / 2, 6) + [(0.2, 0.51)], [(0.45, 0.42), (0.95, 0.0)]],
           "I": [[(0.5, 0.0), (0.5, 0.5), (0.5, 1.0)]], "A": [[(0.02, 0.0), (0.47, 0.98)], [(0.53, 0.98), (0.98, 0.0)], [(0.34, 0.33), (0.66, 0.33)]],
           "L": [[(0.12, 1.0), (0.12, 0.5), (0.13, 0.03), (0.55, 0.0), (0.95, 0.0)]], "T": [[(0.02, 1.0), (0.98, 1.0)], [(0.5, 0.8), (0.5, 0.0)]]}
    for i, ch in enumerate("RIALTO"):
        y0, dead = 1.0 - 0.418 * i, i == 3
        at_ = lambda u, v: (CXL + 0.17 - 0.34 * u, y0 + 0.32 * v)
        mk, nm = ("ri_dead", "NeonDead") if dead else ("neon_red", "NeonWord%d" % i)
        if ch == "O":
            _ri_tube(nm, [at_(u, v) for (u, v) in arc(0.5, 0.5, 0.48, 0.5, 0, 2 * pi, 22)[:-1]], ZN, mk, zg, r=0.026, closed=True, posts=[at_(0.5, 0.0), at_(0.5, 1.0)])
            continue
        for ln in STK[ch]:
            _ri_tube(nm, [at_(u, v) for (u, v) in ln], ZN, mk, zg, r=0.026, k=3 if len(ln) > 2 else 0, posts=[at_(*(ln[len(ln) // 2] if len(ln) > 2 else ((ln[0][0] + ln[1][0]) / 2, (ln[0][1] + ln[1][1]) / 2)))])
    for (nm, y) in (("NeonCap", LY1 - 0.11), ("NeonFoot", LY0 + 0.11)):
        _ri_tube(nm, [(LX0 + 0.34, y), (LX1 - 0.34, y)], ZN, "neon_pink", BF, r=0.016, k=0, posts=[(CXL, y)])
    for k in range(12):
        for x in (LX0 + 0.16, LX1 - 0.16):
            _ri_lamp(x, LY0 + 0.3 + 0.21 * k, BF, (k * 7 + (3 if x < CXL else 0)) % 5 != 0)
    H.sweep_tube("BladeConduit", H.smooth_path([(CXL + 0.4, -1.1, -0.06), (CXL + 0.4, -1.1, -0.15), (CXL + 0.4, -1.1, BB + 0.01)], 3), 0.018, "ri_gm", 8)
    H.rb("BladeBox", CXL + 0.3, CXL + 0.5, -1.3, -1.04, -0.08, -0.031, 0.012, "ri_gm")
    _ri_chips([(LX0 + 0.16, LY0 + 0.15, 0.04), (LX1 - 0.2, LY1 - 0.1, 0.035), (LX0 + 0.14, 0.72, 0.03)], -BF)
    sign_lamp((CXL, 0.74, ZN - 0.1), (CXL, 0.74, BF), "red", 2.0)
    sign_lamp((CXL, -0.51, ZN - 0.1), (CXL, -0.51, BF), "red", 2.0, flicker=True)
    # the board
    BX0, BX1, BY0, BY1 = -1.35, 2.75, -0.42, 0.48
    Q = H.rrect(BX0, BX1, BY0, BY1, 0.3, 10)
    H.loft_rings("PaintBoard", [[F(u, v, w) for (u, v) in q] for (q, w) in ((Q, 0.04), (Q, 0.088), (H.offset2d(Q, 0.004), 0.096), (H.offset2d(Q, 0.012), D))], "paint")
    H.frame_ring("Rim", H.offset2d(Q, 0.04), F, D - 0.006, D + 0.014, 0.035, "ri_cr")
    H.sweep_tube("RimRoll", [F(u, v, D - 0.022) for (u, v) in H.offset2d(Q, -0.006)], 0.022, "ri_ch", 8, closed=True)
    for (y, off) in ((BY1 + 0.1, 0), (BY0 - 0.1, 2)):      # lamps on a channel over and under it
        H.rb("LampRail", BX0 + 0.3, BX1 - 0.3, y - 0.035, y + 0.035, -0.07, -0.031, 0.006, "ri_gm")
        for k in range(13):
            _ri_lamp(BX0 + 0.4 + 0.275 * k, y, -0.07, (k + off) % 4 != 0)
    sign_lamp((0.7, BY1 + 0.1, -0.32), (0.7, 0.0, -D), "warm", 2.4)
    yn = BY0 - 0.27
    H.rb("NeonRail", BX0 + 0.28, BX1 - 0.28, yn - 0.02, yn + 0.02, -0.05, -0.031, 0.005, "ri_gm")
    _ri_tube("NeonUnder", [(BX0 + 0.34, yn), (BX1 - 0.34, yn)], -0.11, "neon_blue", -0.05, r=0.018, k=0, posts=[(BX0 + 0.6, yn), (0.7, yn), (BX1 - 0.6, yn)])
    sign_lamp((0.7, yn, -0.32), (0.7, yn, -0.04), "cyan", 2.0)
    for x in (BX0 + 0.2, BX1 - 0.2):
        for y in (BY0 + 0.2, BY1 - 0.2):
            H.revolve("Rivet", [(0.0, 0.016), (-0.006, 0.014), (-0.01, 0.007), (-0.011, 0.0)], (x, y, -D + 0.001), "z", "ri_gm", 12)
    _ri_chips([(-0.98, 0.33, 0.045), (2.35, -0.27, 0.04), (0.3, 0.375, 0.025)], D)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.8, BY1 - BY0 - 0.24)
    if __import__("os").environ.get("SIGN_FLUSH"):
        hand_flush()
    sign_join()
