# The laundromat's sign: a round-ended enamel board in a steel roll, soap bubbles of bent neon
# rising off its corner, each in its own spun dish, and a neon water line under it. Run by
# blockout_py/signs.py; same envelope, face and paint as the first one. The tubes have painted-out
# ends and stand on glass posts; the lights sit on the tubes.
COLORS.update(roles({"sb_rim": "steel", "sb_gm": "gunmetal", "sb_wh": "trim_white", "sb_st": "steel_lt", "sb_nv": "trim_navy", "sb_dead": "stone_dk", "sb_pl": "denim"}))


def _sb_tube(base, P_, mk, back, r, posts=(), closed=False):
    """Bent neon through the points P_, held off the metal at z = back; an open run ends in
    blacked-out stubs turned in to it."""
    H.sweep_tube(base, P_, r, mk, 10, closed=closed)
    if not closed:
        for (a, b) in ((P_[0], P_[1]), (P_[-1], P_[-2])):
            d = (Vector(a) - Vector(b)).normalized()
            e = Vector(a) + d * 0.022
            H.sweep_tube("NeonEnd", [a, tuple(Vector(a) + d * 0.012), tuple(e + Vector((0, 0, 0.02))), (e.x, e.y, back - 0.004)], r * 0.96, "sb_gm", 10)
    for (x, y, z) in posts:
        H.tb("NeonPost", (x, y, back - 0.004), (x, y, z + r * 0.7), 0.006, "sb_st", 8)
        H.tb("NeonPostFoot", (x, y, back + 0.004), (x, y, back - 0.01), 0.014, "sb_st", 10)


def sign_bubbles():
    D = 0.1
    ZN = -D - 0.07
    F = lambda u, v, w: (u, v, -w)
    for x in (-2.6, -0.915, 0.8, 2.6):
        H.rb("BackPost", x - 0.04, x + 0.04, -0.56, 0.6 if x < 2 else 0.5, -0.0495, 0.0, 0.006, "sb_gm")
    H.rb("BackRail", -2.68, 2.95, -0.395, -0.345, -0.0685, -0.006, 0.006, "sb_gm")       # carries the water line and the bubbles
    BX0, BX1, BY0, BY1 = -3.25, 1.7, -0.25, 0.55
    P_ = H.rrect(BX0, BX1, BY0, BY1, 0.3, 12)
    H.loft_rings("PaintBoard", [[F(u, v, w) for (u, v) in q] for (q, w) in ((P_, 0.04), (P_, 0.085), (H.offset2d(P_, 0.004), 0.094), (H.offset2d(P_, 0.014), D))], "paint")
    H.frame_ring("Rim", H.offset2d(P_, 0.03), F, D - 0.006, D + 0.014, 0.035, "sb_wh")
    H.sweep_tube("RimRoll", [F(u, v, D - 0.02) for (u, v) in H.offset2d(P_, -0.006)], 0.02, "sb_rim", 10, closed=True)
    for k in range(9):
        for y in (BY0 + 0.115, BY1 - 0.115):
            H.revolve("Rivet", [(0.0, 0.016), (-0.006, 0.014), (-0.01, 0.007), (-0.011, 0.0)], (BX0 + 0.42 + k * (BX1 - BX0 - 0.84) / 8, y, -D + 0.001), "z", "sb_gm", 12)
    for (x, y, rr) in ((-3.0, 0.38, 0.05), (1.46, -0.07, 0.05), (-0.6, 0.41, 0.033), (0.45, -0.11, 0.036)):
        pts = [(x + rr * (1 + 0.28 * math.sin(3 * t + x) + 0.15 * math.sin(5 * t)) * math.cos(t), y + rr * 0.8 * (1 + 0.25 * math.sin(2 * t + y * 9)) * math.sin(t)) for t in [2 * math.pi * k / 22 for k in range(22)]]
        B = Batch("Chip")
        B.plate(F, [(x + (u - x) * 1.35, y + (v - y) * 1.35) for (u, v) in pts], D - 0.002, D + 0.0065, "hstain", 0.0)
        B.plate(F, pts, D, D + 0.0125, "hrust", 0.0)
        B.done()
    for k, (cx, cy, rad, mk) in enumerate(((2.45, -0.35, 0.36, "neon_blue"), (3.0, 0.2, 0.24, "neon_pink"), (2.3, 0.4, 0.17, "neon_blue"), (2.85, 0.7, 0.11, "sb_dead"), (2.05, 0.75, 0.08, "neon_pink"))):
        e, b, n = rad + 0.07, -D - 0.008 - 0.018 * (k % 2), 56 if rad > 0.2 else 36
        f = b + 0.016        # the dish: a rolled lip round a dark blue well
        H.revolve("BubbleDish", [(-0.02, 0.0), (-0.02, e - 0.02), (-0.035, e - 0.006), (b, e), (b - 0.014, e - 0.006), (b - 0.014, e - 0.018), (f, e - 0.028), (f, 0.0)], (cx, cy, 0.0), "z", "sb_rim", n)
        H.revolve("BubbleFace", [(f + 0.004, 0.0), (f + 0.004, e - 0.032), (f - 0.008, e - 0.036), (f - 0.008, 0.0)], (cx, cy, 0.0), "z", "sb_nv", n)
        g = f - 0.008
        ring = lambda q, a0, a1, m: [(cx + q * math.cos(a0 + (a1 - a0) * i / m), cy + q * math.sin(a0 + (a1 - a0) * i / m), ZN) for i in range(m + 1)]
        r = 0.02 if rad > 0.15 else 0.015
        dead = mk == "sb_dead"
        _sb_tube("NeonDead" if dead else "NeonBubble", ring(rad, -1.4, 4.6, 44 if rad > 0.2 else 28), mk, g, r, posts=[ring(rad, a, a + 1, 1)[0] for a in ((0.3, 2.2, 3.6) if rad > 0.15 else (1.2,))])
        if rad > 0.15:
            _sb_tube("NeonBubble", ring(rad * 0.6, 1.95, 2.85, 8), mk, g, 0.012)
    for (x, y) in ((2.2, 0.7), (2.85, 0.5), (2.6, 0.3)):      # straps behind that tie the little ones on
        H.rb("BubbleStrap", x - 0.17, x + 0.17, y - 0.02, y + 0.02, -0.0585, -0.026, 0.004, "sb_gm")
    sign_lamp((2.45, -0.35 - 0.2, ZN), (2.45, -0.35, -D), "cyan", 1.8)
    sign_lamp((3.0, 0.2, ZN), (3.0, 0.2, -D), "pink", 1.5, flicker=True)
    # the water line: one long swell, dead for its last stretch
    wave = lambda x0, x1, m: [(x0 + (x1 - x0) * i / m, -0.37 + 0.045 * math.sin((x0 + (x1 - x0) * i / m) * 2 * math.pi / 0.8), ZN) for i in range(m + 1)]
    _sb_tube("NeonWave", wave(-3.0, 0.5, 84), "neon_blue", -0.067, 0.018, posts=[wave(x, x + 1, 1)[0] for x in (-2.6, -1.8, -1.0, -0.2)])
    _sb_tube("NeonDead", wave(0.6, 1.6, 26), "sb_dead", -0.067, 0.018, posts=[wave(x, x + 1, 1)[0] for x in (0.8, 1.4)])
    sign_lamp((-1.0, -0.37, ZN), (-1.0, -0.38, -D), "cyan", 2.2)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.8, BY1 - BY0 - 0.24)
    sign_join()
