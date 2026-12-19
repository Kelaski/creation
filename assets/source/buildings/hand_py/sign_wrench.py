# The gas station's sign: a fat enamel board with a rolled steel rim, a dished round badge with a
# wrench bent from amber neon inside a green ring, and a red neon arrow pointing at the open bay.
# Run by blockout_py/signs.py; same envelope, face and paint as the first one. The tubes are bent
# glass with painted-out ends, held off the metal on glass posts; the lights sit on the tubes.
COLORS.update(roles({"wr_rim": "steel", "wr_gm": "gunmetal", "wr_wh": "wall_cream", "wr_st": "steel_lt", "wr_dk": "trim_charcoal", "wr_dead": "stone_dk", "wr_nt": "green_deep"}))


def _wr_tube(base, pts, z, mk, back, r=0.02, k=5, closed=False, posts=()):
    """Bent neon: a round-cornered run, its two ends blacked out and turned in to the metal."""
    P_ = [(x, y, z) for (x, y) in pts]
    P_ = P_ if closed else H.smooth_path(P_, k)
    H.sweep_tube(base, P_, r, mk, 10, closed=closed)
    if not closed:
        for (a, b) in ((P_[0], P_[1]), (P_[-1], P_[-2])):
            d = (Vector(a) - Vector(b)).normalized()
            e = Vector(a) + d * 0.022
            H.sweep_tube("NeonEnd", [a, tuple(Vector(a) + d * 0.012), tuple(e + Vector((0, 0, 0.02))), (e.x, e.y, back - 0.004)], r * 0.96, "wr_gm", 10)
    for (x, y) in posts:
        H.tb("NeonPost", (x, y, back - 0.004), (x, y, z + r * 0.7), 0.006, "wr_st", 8)
        H.tb("NeonPostFoot", (x, y, back + 0.004), (x, y, back - 0.01), 0.014, "wr_st", 10)


def sign_wrench():
    D = 0.1
    F = lambda u, v, w: (u, v, -w)
    for x in (-2.6, -0.9, 0.8, 2.6):
        o = H.rb("BackPost", x - 0.04, x + 0.04, -0.16 if x < -1 else -0.45, 0.5, -0.0435, 0.0, 0.006, "wr_gm")
        H.noback(o, (0, 0, 1))
    # the board: an enamel pan, its edge rolled over, in a steel channel
    BX0, BX1, BY0, BY1 = -3.25, 1.75, -0.2, 0.55
    P_ = H.rrect(BX0, BX1, BY0, BY1, 0.3, 12)
    Q = [(P_, 0.04), (P_, 0.085), (H.offset2d(P_, 0.004), 0.094), (H.offset2d(P_, 0.014), D)]
    H.loft_rings("PaintBoard", [[F(u, v, w) for (u, v) in q] for (q, w) in Q], "paint")
    H.frame_ring("Rim", H.offset2d(P_, 0.03), F, D - 0.006, D + 0.014, 0.035, "wr_wh")
    ring = H.offset2d(P_, -0.006)
    H.sweep_tube("RimRoll", [F(u, v, D - 0.02) for (u, v) in ring], 0.02, "wr_rim", 10, closed=True)
    for k in range(9):
        for y in (BY0 + 0.115, BY1 - 0.115):
            x = BX0 + 0.42 + k * (BX1 - BX0 - 0.84) / 8
            H.revolve("Rivet", [(0.0, 0.016), (-0.006, 0.014), (-0.01, 0.007), (-0.011, 0.0)], (x, y, -D + 0.001), "z", "wr_gm", 12)
    for (x, y, rr) in ((-3.02, 0.4, 0.05), (1.5, -0.02, 0.055), (-0.6, 0.45, 0.035), (0.35, -0.09, 0.04), (-2.2, -0.1, 0.03)):
        pts = [(x + rr * (1 + 0.28 * math.sin(3 * t + x) + 0.15 * math.sin(5 * t)) * math.cos(t), y + rr * 0.8 * (1 + 0.25 * math.sin(2 * t + y * 9)) * math.sin(t)) for t in [2 * math.pi * k / 22 for k in range(22)]]
        B = Batch("Chip")
        B.plate(F, [(x + (u - x) * 1.35, y + (v - y) * 1.35) for (u, v) in pts], D - 0.002, D + 0.0065, "hstain", 0.0)
        B.plate(F, pts, D, D + 0.0125, "hrust", 0.0)
        B.done()
    # the badge: a spun steel dish on a short drum, cream inside
    EX, EY, ER = 2.6, 0.0, 0.58
    H.revolve("Badge", [(-0.03, 0.0), (-0.03, ER - 0.03), (-0.05, ER - 0.01), (-D - 0.03, ER - 0.01), (-D - 0.045, ER), (-D - 0.06, ER - 0.012), (-D - 0.06, ER - 0.028), (-D - 0.02, ER - 0.045), (-D - 0.012, ER - 0.06), (-D - 0.012, 0.0)], (EX, EY, 0.0), "z", "wr_rim", 64)
    H.revolve("BadgeFace", [(-D - 0.008, 0.0), (-D - 0.008, ER - 0.07), (-D - 0.02, ER - 0.075), (-D - 0.02, 0.0)], (EX, EY, 0.0), "z", "wr_nt", 64)
    zf, ZN = -D - 0.02, -D - 0.075
    circ = lambda rr, a0, a1, n: [(EX + rr * math.cos(a0 + (a1 - a0) * k / n), EY + rr * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    _wr_tube("NeonRing", circ(ER - 0.105, -1.45, 4.55, 48), ZN, "neon_green", zf, posts=[circ(ER - 0.105, a, a + 1, 1)[0] for a in (0.2, 1.6, 3.0, 4.2)])
    ca, sa = math.cos(math.radians(40)), math.sin(math.radians(40))
    Pt = lambda u, v: (EX + u * ca - v * sa, EY + u * sa + v * ca)
    # the wrench's painted shape behind its neon: an open jaw at the top, a ring at the foot
    out = [(-0.17, -0.04), (0.15, -0.04), (0.2, -0.1), (0.29, -0.125), (0.375, -0.1), (0.36, -0.05), (0.28, -0.05), (0.25, 0.0), (0.28, 0.05), (0.36, 0.05), (0.375, 0.1), (0.29, 0.125), (0.2, 0.1), (0.15, 0.04), (-0.17, 0.04)]
    out += [(-0.28 + 0.105 * math.cos(t), 0.105 * math.sin(t)) for t in [0.5 + (2 * math.pi - 1.0) * k / 18 for k in range(19)]]
    hole = [(-0.28 + 0.045 * math.cos(t), 0.045 * math.sin(t)) for t in [2 * math.pi * k / 16 for k in range(16)]]
    H.plate("WrenchShape", out, [hole], lambda u, v, w: (Pt(u, v)[0], Pt(u, v)[1], zf - w), -0.003, 0.009, "wr_rim")
    inn = [(0.0, -0.022), (0.16, -0.022), (0.21, -0.078), (0.29, -0.1), (0.345, -0.085), (0.335, -0.066), (0.27, -0.062), (0.228, 0.0), (0.27, 0.062), (0.335, 0.066), (0.345, 0.085), (0.29, 0.1), (0.21, 0.078), (0.16, 0.022),
           (-0.17, 0.022), (-0.22, 0.062), (-0.28, 0.078), (-0.34, 0.055), (-0.36, 0.0), (-0.34, -0.055), (-0.28, -0.078), (-0.22, -0.062), (-0.17, -0.022), (-0.05, -0.022)]
    _wr_tube("NeonWrench", [Pt(u, v) for (u, v) in inn], ZN, "neon_amber", zf - 0.009, r=0.0165, k=4, posts=[Pt(0.12, 0.022), Pt(-0.36, 0.0), Pt(0.27, 0.062)])
    sign_lamp((EX + 0.15, EY + 0.13, ZN), (EX, EY, -D), "amber", 1.5)
    sign_lamp((EX, EY + ER - 0.105, ZN), (EX, EY, -D), "green", 1.4)
    # the arrow, in a tray under the board; its tail went out years ago
    AY = -0.36
    T_ = H.rrect(-1.45, 1.72, AY - 0.14, AY + 0.14, 0.07, 6)
    Ti = H.offset2d(T_, 0.018)
    H.loft_rings("ArrowTray", [[F(u, v, w) for (u, v) in q] for (q, w) in ((T_, 0.045), (T_, 0.1), (Ti, 0.1), (Ti, 0.07))], "wr_dk")
    AB = -0.07
    _wr_tube("NeonDead", [(-1.28, AY), (-0.6, AY), (0.06, AY)], ZN, "wr_dead", AB, posts=[(-0.9, AY), (-0.25, AY)])
    _wr_tube("NeonArrow", [(0.16, AY), (0.8, AY), (1.36, AY)], ZN, "neon_red", AB, posts=[(0.5, AY), (1.05, AY)])
    _wr_tube("NeonArrow", [(1.28, AY + 0.1), (1.4, AY + 0.052), (1.53, AY), (1.4, AY - 0.052), (1.28, AY - 0.1)], ZN, "neon_red", AB, k=3)
    sign_lamp((0.95, AY, ZN), (0.95, AY, -D), "red", 1.6, flicker=True)
    # the transformer behind the badge's foot and its conduit to the tubes
    H.sweep_tube("Conduit", H.smooth_path([(1.72, AY, -0.06), (1.9, AY, -0.06), (2.0, AY + 0.04, -0.06), (2.12, -0.2, -0.06)], 5), 0.014, "wr_gm", 10)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.8, BY1 - BY0 - 0.24)
    sign_join()
