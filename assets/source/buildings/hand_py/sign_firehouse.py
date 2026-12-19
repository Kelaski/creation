# The fire station's sign: a round-ended red enamel name board in a rolled white rim, a red neon
# tube standing off all round it (one run dead), a shield crest with a crossed axe and pike pole
# over its middle, a brass bell on a scrolled bracket at its left end and two goosenecks. Run by
# blockout_py/signs.py; same envelope, face and paint as the first one.
COLORS.update(roles({"sf_wh": "trim_white", "sf_rd": "red", "sf_rdk": "red_dk", "sf_br": "brass", "sf_gm": "gunmetal", "sf_st": "steel", "sf_sl": "steel_lt", "sf_ch": "chrome", "sf_wd": "wood", "sf_dead": "stone_dk", "sf_bk": "black"}))


def _sf_stadium(W, H_, n=18):
    """A board W half-wide and H_ half-high with round ends."""
    return [(s * (W - H_) + H_ * math.cos(a), H_ * math.sin(a)) for (s, a0) in ((1, -math.pi / 2), (-1, math.pi / 2)) for a in [a0 + math.pi * k / n for k in range(n + 1)]]


def _sf_shield(s):
    """A heater shield: a dipped top, shoulders, sides that sweep in to the point."""
    half = [(0.0, 0.43), (0.12, 0.445), (0.25, 0.475), (0.37, 0.45), (0.385, 0.3), (0.38, 0.12), (0.35, -0.06), (0.29, -0.22), (0.2, -0.35), (0.1, -0.44), (0.0, -0.49)]
    cr = lambda P: [(q[0], q[1]) for q in H.smooth_path([Vector((u, v, 0.0)) for (u, v) in P], 4)]
    half = cr(half[:4])[:-1] + cr(half[3:])      # the shoulder stays a corner
    half[0], half[-1] = (0.0, 0.43), (0.0, -0.49)
    return ([(u * s, v * s) for (u, v) in half] + [(-u * s, v * s) for (u, v) in half[-2:0:-1]])[::-1]


def sign_firehouse():
    W, HH, D = 2.7, 0.42, 0.08
    F = lambda u, v, w: (u, v, -w)
    for y in (0.22, -0.22):
        H.rb("BackRail", -W + 0.45, W - 0.45, y - 0.035, y + 0.035, -0.036, 0.0, 0.006, "sf_gm")
    for x in (-1.9, -0.65, 0.65, 1.9):
        H.rb("BackPost", x - 0.03, x + 0.03, -0.31, 0.31, -0.029, 0.0, 0.005, "sf_gm")
    # the board and its rolled rim
    P = _sf_stadium(W, HH)
    H.loft_rings("PaintBoard", [[F(u, v, w) for (u, v) in q] for (q, w) in ((P, 0.03), (P, 0.066), (H.offset2d(P, 0.004), 0.075), (H.offset2d(P, 0.014), D))], "paint")
    H.frame_ring("Rim", H.offset2d(P, 0.042), F, D - 0.006, D + 0.013, 0.03, "sf_wh")
    H.sweep_tube("RimRoll", [F(u, v, D - 0.02) for (u, v) in H.offset2d(P, -0.006)], 0.018, "sf_sl", 10, closed=True)
    for s in (-1, 1):
        for y in (0.22, -0.22):
            H.revolve("Rivet", [(0.0, 0.026), (-0.006, 0.024), (-0.014, 0.014), (-0.016, 0.0)], (s * (W - 0.5), y, -D + 0.001), "z", "sf_gm", 14)
    for (x, y, rr) in ((-1.5, -0.27, 0.055), (1.95, 0.25, 0.048), (0.9, -0.29, 0.038), (-2.36, 0.06, 0.042)):
        pts = [(x + rr * (1 + 0.28 * math.sin(3 * t + x) + 0.15 * math.sin(5 * t)) * math.cos(t), y + rr * 0.8 * (1 + 0.25 * math.sin(2 * t + y * 9)) * math.sin(t)) for t in [2 * math.pi * k / 20 for k in range(20)]]
        B = Batch("Chip")
        B.plate(F, [(x + (u - x) * 1.35, y + (v - y) * 1.35) for (u, v) in pts], D - 0.002, D + 0.0065, "hstain", 0.0)
        B.plate(F, pts, D, D + 0.0125, "hrust", 0.0)
        B.done()
    # the neon: five glass runs end to end round the board, each bent back into a socket
    ZN, r = -D - 0.13, 0.02
    ring = _sf_stadium(W + 0.1, HH + 0.1, 24)
    n = len(ring)
    L = [0.0]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def at_(s):
        s %= L[-1]
        i = max(j for j in range(n) if L[j] <= s)
        a, b = ring[i], ring[(i + 1) % n]
        t = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    RUNS, dead = 6, 3
    for k in range(RUNS):
        s0, s1 = L[-1] * k / RUNS + 0.043, L[-1] * (k + 1) / RUNS - 0.043
        m = 40
        pts = [at_(s0 + (s1 - s0) * i / m) for i in range(m + 1)]
        path = [(*pts[0], ZN + 0.07), (*pts[0], ZN + 0.02)] + [(u, v, ZN) for (u, v) in pts[1:-1]] + [(*pts[-1], ZN + 0.02), (*pts[-1], ZN + 0.07)]
        H.sweep_tube("NeonDead" if k == dead else "Neon", path, r, "sf_dead" if k == dead else "neon_red", 10)
        for p in (pts[0], pts[-1]):
            H.tb("NeonSocket", (*p, ZN + 0.055), (*p, -0.02), 0.026, "sf_gm", 12)
            q = (p[0] * 0.955, p[1] * 0.78)
            H.tb("NeonArm", (*p, -0.03), (*q, -0.03), 0.011, "sf_gm", 8)
        for f in (0.33, 0.67):
            p = at_(s0 + (s1 - s0) * f)
            q = (p[0] * 0.955, p[1] * 0.78)
            H.sweep_tube("NeonPost", [(*q, -0.03), (*p, -0.03), (*p, ZN + 0.008)], 0.007, "sf_sl", 8)
    for want in ((2.2, 0.5), (-1.9, 0.5), (1.0, -0.5)):      # the lights sit on the glass
        s = min((L[-1] * i / 200 for i in range(200) if int(i * RUNS / 200) != dead), key=lambda q: math.hypot(at_(q)[0] - want[0], at_(q)[1] - want[1]))
        p = at_(s)
        sign_lamp((p[0], p[1], ZN), (p[0] * 0.8, 0.0, -D), "red", 2.4)
    H.rb("NeonBox", W - 0.5, W - 0.1, -HH - 0.36, -HH - 0.14, -0.14, 0.0, 0.012, "sf_gm")      # the transformer
    for k in range(4):
        H.rb("NeonBoxFin", W - 0.46 + k * 0.085, W - 0.42 + k * 0.085, -HH - 0.33, -HH - 0.17, -0.152, -0.135, 0.003, "sf_st")
    H.sweep_tube("NeonLead", H.smooth_path([Vector(q) for q in ((W - 0.3, -HH - 0.15, -0.07), (W - 0.31, -HH - 0.06, -0.07), (W - 0.42, -HH + 0.07, -0.05), (W - 0.5, -HH + 0.14, -0.02))], 4), 0.011, "sf_bk", 8)
    # the crest
    CY = HH + 0.54
    S_ = lambda s, e=0.0: [(u, CY + v) for (u, v) in (_sf_shield(s) if not e else H.offset2d(_sf_shield(s), e))]
    H.rb("ShieldPost", -0.05, 0.05, HH - 0.1, CY + 0.3, -0.04, 0.0, 0.008, "sf_gm")
    H.loft_rings("ShieldEdge", [[F(u, v, w) for (u, v) in q] for (q, w) in ((S_(1.0), 0.03), (S_(1.0), D + 0.018), (S_(1.0, 0.01), D + 0.028), (S_(1.0, 0.036), D + 0.028), (S_(1.0, 0.044), D + 0.016))], "sf_wh")
    H.plate("ShieldField", S_(1.0, 0.04), [], F, D, D + 0.0225, "sf_rdk")
    H.frame_ring("ShieldLine", S_(0.84), F, D + 0.018, D + 0.031, 0.012, "sf_br")
    c45 = math.radians(40)
    for (s, w0) in ((-1, D + 0.044), (1, D + 0.07)):
        a, b = (-s * 0.3 * math.sin(c45), CY - 0.36 * math.cos(c45) + 0.03, -w0), (s * 0.37 * math.sin(c45), CY + 0.37 * math.cos(c45), -w0)
        H.tb("ShieldTool", a, b, 0.017, "sf_wd", 12, r1=0.015)
        H.tb("ShieldFerrule", tuple(Vector(a) - (Vector(b) - Vector(a)) * 0.012), tuple(Vector(a) + (Vector(b) - Vector(a)) * 0.07), 0.0245, "sf_br", 12)
        tx, ty = b[0], b[1]
        G = lambda u, v, w, s=s, tx=tx, ty=ty, w0=w0: (tx + s * (u * math.cos(c45) + v * math.sin(c45)), ty - u * math.sin(c45) + v * math.cos(c45), -(w0 + w))
        if s < 0:
            B = Batch("AxeHead")
            B.plate(G, [(0.0, 0.02), (0.07, 0.034), (0.118, 0.058), (0.134, 0.01), (0.134, -0.035), (0.118, -0.083), (0.07, -0.06), (0.0, -0.045)], -0.012, 0.0235, "sf_ch", 0.006)
            B.plate(G, [(0.0, 0.016), (-0.07, 0.006), (-0.13, -0.022), (-0.07, -0.03), (0.0, -0.042)], -0.012, 0.0235, "sf_ch", 0.006)
            B.done()
        else:
            H.tb("PikeSocket", G(0, -0.08, 0), G(0, 0.02, 0), 0.021, "sf_ch", 12)
            H.tb("PikePoint", G(0, 0.018, 0), G(0, 0.12, 0), 0.017, "sf_ch", 10, r1=0.002)
            H.sweep_tube("PikeHook", H.smooth_path([Vector(G(*q)) for q in ((0.0, -0.01, 0), (0.05, 0.02, 0), (0.085, 0.0, 0), (0.09, -0.05, 0))], 4), 0.012, "sf_ch", 10, r1=0.003)
    zb = -D - 0.02
    H.revolve("ShieldBoss", [(zb, 0.0), (zb, 0.125), (zb - 0.05, 0.135), (zb - 0.07, 0.13), (zb - 0.078, 0.115), (zb - 0.07, 0.1), (zb - 0.07, 0.0)], (0.0, CY, 0.0), "z", "sf_br", 36)
    H.revolve("ShieldEnamel", [(zb - 0.05, 0.0), (zb - 0.05, 0.1015), (zb - 0.0785, 0.098), (zb - 0.085, 0.0)], (0.0, CY, 0.0), "z", "sf_rd", 36)
    H.text_mesh("ShieldNumber", "9", 0.14, lambda u, v, w: (-u, CY + v, zb - 0.084 - w), 0.0085, "sf_wh", bold=0.008)
    for (x, y) in ((-0.29, 0.37), (0.29, 0.37), (0.0, -0.35)):
        H.revolve("ShieldRivet", [(-D - 0.02, 0.0), (-D - 0.02, 0.016), (-D - 0.032, 0.012), (-D - 0.036, 0.0)], (x, CY + y, 0.0), "z", "sf_ch", 12)
    # the bell: a plate, a scrolled arm, a yoke, the bell with its clapper and pull chain
    BX, BZ = -W - 0.42, -0.42
    with H.sub((0.0, -0.43, 0.0)):      # under the window sill beside it
        H.rb("BellPlate", BX - 0.08, BX + 0.08, 0.04, 0.62, -0.03, 0.0, 0.012, "sf_gm")
        for y in (0.1, 0.56):
            H.revolve("BellBolt", [(-0.026, 0.0), (-0.026, 0.02), (-0.04, 0.016), (-0.044, 0.0)], (BX, y, 0.0), "z", "sf_st", 12)
        H.sweep_tube("BellArm", H.smooth_path([Vector((BX, q[0], q[1])) for q in ((0.5, -0.02), (0.6, -0.14), (0.63, -0.3), (0.6, -0.44), (0.52, -0.5), (0.47, -0.46), (0.49, -0.42))], 5), 0.018, "sf_gm", 12)
        H.sweep_tube("BellBrace", H.smooth_path([Vector((BX, q[0], q[1])) for q in ((0.14, -0.02), (0.2, -0.13), (0.36, -0.15), (0.5, -0.13), (0.612, -0.2))], 5), 0.012, "sf_gm", 10)
        H.tb("BellYoke", (BX, 0.6, BZ), (BX, 0.43, BZ), 0.016, "sf_br", 12)
        H.revolve("Bell", [(0.485, 0.0), (0.485, 0.03), (0.465, 0.07), (0.44, 0.095), (0.38, 0.108), (0.3, 0.122), (0.235, 0.145), (0.18, 0.178), (0.15, 0.192), (0.132, 0.19), (0.134, 0.176), (0.17, 0.162), (0.235, 0.128), (0.32, 0.105), (0.43, 0.08), (0.45, 0.0)], (BX, 0.0, BZ), "y", "sf_br", 40)
        for (y, q) in ((0.4, 0.107), (0.2, 0.168)):
            H.hoop("BellBand", [(y - 0.008, q - 0.006), (y - 0.004, q + 0.007), (y + 0.004, q + 0.006), (y + 0.008, q - 0.008)], (BX, 0.0, BZ), "y", "sf_br", 40)
        H.tb("BellClapperRod", (BX, 0.44, BZ), (BX + 0.02, 0.1, BZ), 0.007, "sf_gm", 8)
        H.ball3("BellClapper", (BX + 0.022, 0.085, BZ), 0.034, "sf_gm", 14)
        H.sweep_tube("BellChain", [(BX + 0.022, 0.06, BZ), (BX + 0.03, -0.08, BZ + 0.01), (BX + 0.045, -0.23, BZ + 0.02)], 0.006, "sf_ch", 6)
        H.revolve("BellPull", [(0.03, 0.0), (0.028, 0.01), (0.0, 0.026), (-0.04, 0.022), (-0.052, 0.012), (-0.054, 0.0)], (BX + 0.045, -0.25, BZ + 0.02), "y", "sf_rd", 14)
    # the goosenecks: both burn
    for x in (-1.55, 1.55):
        top = HH + 0.02
        H.rb("LampFoot", x - 0.07, x + 0.07, HH - 0.14, HH + 0.1, -0.034, 0.0, 0.01, "sf_gm")
        H.sweep_tube("LampArm", H.smooth_path([Vector((x, q[0], q[1])) for q in ((top, -0.02), (top + 0.14, -0.12), (top + 0.33, -0.42), (top + 0.4, -0.78), (top + 0.36, -1.04), (top + 0.28, -1.15))], 6), 0.018, "sf_gm", 12)
        with H.sub((x, HH + 0.24, -1.18), pitch=38):      # the shade, tipped back at the board
            H.revolve("LampShade", [(0.085, 0.0), (0.085, 0.03), (0.06, 0.042), (0.04, 0.05), (0.01, 0.09), (-0.05, 0.155), (-0.062, 0.162), (-0.066, 0.156), (-0.05, 0.145), (0.0, 0.08), (0.03, 0.036), (0.03, 0.0)], (0, 0, 0), "y", "sf_rdk", 32)
            H.ball3("LampGlass", (0, -0.018, 0), 0.04, "bulb", 18)
        sign_lamp((x, HH + 0.215, -1.16), (x, 0.0, -D), "warm")
    for s in (-1, 1):      # rust down the wall side from the rails
        H.rb("RustRun", s * 2.1 - 0.014, s * 2.1 + 0.014, -HH - 0.2, -HH + 0.1, -0.0085, 0.0, 0.002, "hstain")
    face((0.0, 0.0, -D - 0.002), *FRONT, 2 * W - 1.4, 2 * HH - 0.28)
    sign_join()
