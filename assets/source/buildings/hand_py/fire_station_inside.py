# ENGINE CO. 9, inside (run from blockout_py/fire_station_detail.py after hand_py/fire_station.py):
# glazed tile and tin in the engine bays, painted block in the gear room, bead board and brass name
# plates in the bunk room, cross-pattern paper in the day room, walnut and maroon at the chief's,
# the stair, the brass pole and the cab-over pumper left where it stood.

class Floor:
    """A floor at height h as a face for tiles(): a = x, y = z, d up from it."""
    axis, out = "x", 0

    def __init__(self, h):
        self.h = h

    def P(self, a, y, d):
        return (a, self.h + d, y)


# ------------------------------------------------------------------------------ room finishes
def glazed(W, a0, a1, y, top, holes, seed, high=1.35, rag=(), keys=("f_ho", "f_li2"), line="f_rdk"):
    """Firehouse tile: cream courses with two red ones under a cap, painted plaster board above."""
    near = lost(W, seed, rag, level=0.6)
    n = round((high - 0.14) / 0.15)
    for (lo, hi, pick) in ((0, n - 3, lambda a, v, r: keys[0] if r.random() < 0.9 else keys[1]), (n - 3, n - 2, lambda a, v, r: line), (n - 2, n, lambda a, v, r: keys[0] if r.random() < 0.9 else keys[1])):
        tiles("GlazedTile", W, a0, a1, y + 0.14 + 0.15 * lo, y + 0.14 + 0.15 * hi, 0.3, 0.15, holes, pick, seed + lo, w=0.013, b=0.005, g=0.006, gone=near, bond=0.5, chip=0.012)
    tiles("GlazedFoot", W, a0, a1, y + 0.017, y + 0.14, 0.45, 0.123, holes, lambda a, v, r: line, seed + 1, w=0.02, b=0.008, g=0.005)
    h2 = list(holes) + [(u - 0.18, v + 0.18, p, q) for (u, v, p, q) in rag]
    rail(W, a0, a1, y + 0.172 + 0.15 * n, h2, line, "TileCap")
    tiles("UpperBoard", W, a0, a1, y + 0.2 + 0.15 * n, top, 1.2, top - y - 0.2 - 0.15 * n, holes, lambda a, v, r: "f_sk" if r.random() < 0.85 else "f_li2", seed + 2, w=0.011, b=0.004, g=0.006, chip=0.0, gone=lost(W, seed + 5, rag, level=0.66, k=0.6))


def cross_paper(W, a0, a1, y0, y1, holes, seed):
    """Sage paper printed with little fire-service crosses; strips torn off from the top."""
    r = rnd(seed)
    n = max(1, round((a1 - a0) / 0.55))
    w = (a1 - a0) / n
    want = _out(W)
    B, M = Batch("Wallpaper"), Batch("PaperPrint")
    free = lambda u, v, e: not any(h[0] - e < u < h[1] + e and h[2] - e < v < h[3] + e for h in holes)
    for i in range(n):
        x = a0 + w * i
        tops = [y1] * 4
        if r.random() < 0.22:
            m = y1 - r.uniform(0.25, 1.2)
            tops = [m + r.uniform(-0.16, 0.16) for _ in range(4)]
        for c in range(4):
            u0, u1 = x + w * c / 4 + (0.0015 if c == 0 else 0), x + w * (c + 1) / 4 - (0.0015 if c == 3 else 0)
            for (p, e, v0, v1) in rect_minus(u0, u1, y0, tops[c], holes):
                if e - p > 0.004 and v1 - v0 > 0.02:
                    B.face([W.P(p, v0, 0.0085), W.P(e, v0, 0.0085), W.P(e, v1, 0.0085), W.P(p, v1, 0.0085)], "f_sg", want)
        hh = 0.46
        for j in range(int((y1 - y0) / hh) + 1):
            u, v = x + w * (0.25 if j % 2 else 0.75), y0 + hh * (j + 0.5)
            if v > min(tops) - 0.14 or not free(u, v, 0.13) or r.random() < 0.03:
                continue
            mk = "f_ho" if (i + j) % 3 else "f_ma"
            for k in range(4):
                t = k * _pi / 2
                q = lambda f, s: W.P(u + f * _c(t) - s * _s(t), v + f * _s(t) + s * _c(t), 0.0155)
                M.face([q(0.012, 0.0), q(0.1, -0.052), q(0.088, 0.0), q(0.1, 0.052)], mk, want)
    B.done()
    M.done()


def walnut(W, a0, a1, y0, y1, holes, seed, pw=0.62):
    """Framed panels: a dark sheet, rails round each field, the field raised."""
    tiles("OfficeSheet", W, a0, a1, y0, y1, pw, y1 - y0, holes, lambda a, v, r: "f_wdk", seed, w=0.012, b=0.004, g=0.003, chip=0.0)
    B = Batch("OfficePanel")
    n = max(1, round((a1 - a0) / pw))
    p = (a1 - a0) / n
    for i in range(n):
        for (v0, v1) in ((y0 + 0.09, y0 + 0.75), (y0 + 0.85, y1 - 0.09)):
            u0, u1 = a0 + p * i + 0.08, a0 + p * (i + 1) - 0.08
            if v1 - v0 > 0.15 and not any(u0 < h[1] and u1 > h[0] and v0 < h[3] and v1 > h[2] for h in holes):
                lump(B, W.P, u0, u1, v0, v1, 0.027, 0.03, "f_wd" if (i * 7 + seed) % 5 else "f_ca", 0.012)
    B.done()


def tin(x0, x1, z0, z1, y, holes=(), mk="f_li", alt="f_li2"):
    """Pressed tin: each sheet a raised frame, a step and a boss; none over a hole."""
    nx, nz = round((x1 - x0) / 0.62), round((z1 - z0) / 0.62)
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    B = Batch("Tin")
    F = lambda u, v, w: (u, y - w, v)
    for i in range(nx):
        for j in range(nz):
            u, v = x0 + dx * (i + 0.5), z0 + dz * (j + 0.5)
            if any(u + dx / 2 > h[0] and u - dx / 2 < h[1] and v + dz / 2 > h[2] and v - dz / 2 < h[3] for h in holes):
                continue
            m = mk if (i * 7 + j * 3) % 11 else alt
            lump(B, F, u - dx / 2 + 0.002, u + dx / 2 - 0.002, v - dz / 2 + 0.002, v + dz / 2 - 0.002, 0.012, 0.03, m, 0.0, ())
            lump(B, F, u - 0.21, u + 0.21, v - 0.21, v + 0.21, 0.026, 0.04, m, 0.012)
            lump(B, F, u - 0.09, u + 0.09, v - 0.09, v + 0.09, 0.044, 0.027, m, 0.026)
    B.done()


def floor_tiles(x0, x1, z0, z1, y, h, keys, seed, holes=(), s=0.4):
    """Laid square tiles in two colors, some gone."""
    r0 = rnd(seed)
    gone = lambda a, v: H.N3((a, v, seed), 0.9, 3) > 0.68
    nx, nz = round((x1 - x0) / s), round((z1 - z0) / s)
    tiles("FloorTile", Floor(y), x0, x1, z0, z1, s, s, holes, lambda a, v, r: (keys[0] if (int((a - x0) / ((x1 - x0) / nx)) + int((v - z0) / ((z1 - z0) / nz))) % 2 else keys[1]) if r.random() < 0.93 else keys[2], seed, w=h, b=0.0015, g=0.004, chip=0.0, gone=gone)


def boards(x0, x1, z0, z1, y, keys, seed, holes=()):
    tiles("FloorBoard", Floor(y), x0, x1, z0, z1, 2.3, 0.17, holes, lambda a, v, r: r.choices(keys, (0.75, 0.25))[0], seed, w=0.0085, b=0.002, g=0.005, chip=0.0, bond=0.37)


# ------------------------------------------------------------------------------ lamps
def schoolhouse(x, y, z, state="on", rng=6.5, R=0.17, drop=0.24, **kw):
    """A schoolhouse globe: brass cup, stem and fitter, a stepped milk glass bowl with red lines."""
    K.revolve("LampCup", [(0.0, 0.0), (0.0, 0.065), (-0.02, 0.06), (-0.035, 0.02), (-0.035, 0.0)], (x, y, z), "y", "f_br", 20)
    K.tb("LampStem", (x, y - 0.03, z), (x, y - drop, z), 0.01, "f_br", 10)
    b = -drop
    K.revolve("LampFitter", [(b + 0.02, 0.0), (b + 0.02, 0.03), (b, 0.075), (b - 0.05, 0.08), (b - 0.05, 0.0)], (x, y, z), "y", "f_br", 22)
    H.revolve("LampGlobe", [(b - 0.045, 0.0), (b - 0.045, 0.07), (b - 0.06, 0.074), (b - 0.08, R * 0.82), (b - 0.12, R), (b - 0.18, R * 0.97), (b - 0.22, R * 0.72), (b - 0.25, R * 0.62), (b - 0.275, R * 0.36), (b - 0.28, 0.0)], (x, y, z), "y", "bulb_dead" if state == "dead" else "lit", 32)
    H.hoop("LampLine", [(b - 0.126, R - 0.004), (b - 0.128, R + 0.004), (b - 0.14, R + 0.004), (b - 0.142, R - 0.004)], (x, y, z), "y", "f_rdk", 32)
    if state != "dead":
        fixture_light("bulb", (x, y - drop - 0.16, z), state, rng=rng, **kw)


def batten_light(x, y, z, axis, state, **kw):
    """A live twin tube with its light between the tubes."""
    tube_fitting(x, y - 0.008, z, 1.3, axis)
    light_over("tube", [(x, y, z)], state, drop=0.1, **kw)


# ------------------------------------------------------------------------------ the engine bays
def bay_floor():
    """Concrete in poured fields, yellow lines, oil."""
    B = Batch("BayFloor")
    F = lambda u, v, w: (u, w, v)
    for (x0, x1) in ((3.8, 8.69), (8.71, X1 - T)):
        for (z0, z1) in ((T, 3.14), (3.16, 6.0)):
            B.plate(F, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0.0, 0.015, "f_cn", 0.0)
    o = B.done()
    K.densify(o, 0.8)
    f = lambda p, n=None: H.N3((p[0], 0.0, p[2]), 0.9, 7) + 0.4 * H.N3((p[0], 0.0, p[2]), 3.0, 8) - 0.34
    K.fine(o, f, 0.25, 0.05)
    K.paint_rules(o, [("f_pl", f, ["f_cn"])])
    B = Batch("BayStripe")
    r = rnd(71)
    for x in (4.36, 8.48, 8.92, 12.56):
        z = 0.5
        while z < 5.75:
            L = min(r.uniform(0.5, 1.3), 5.8 - z)
            if r.random() > 0.12:
                B.plate(F, [(x - 0.06, z), (x + 0.06, z + r.uniform(-0.02, 0.02)), (x + 0.06, z + L - 0.02), (x - 0.06, z + L - 0.03)], 0.006, 0.0225, "f_ye", 0.0)
            z += L
    B.done()
    B = Batch("OilStain")
    for (x, z, a, b, sd) in ((6.2, 3.4, 0.75, 1.0, 1), (5.3, 1.7, 0.35, 0.3, 2), (7.6, 4.9, 0.3, 0.42, 3), (10.4, 5.5, 0.5, 0.2, 4)):
        B.plate(F, ragged(x, z, a, b, sd), 0.006, 0.0305, "f_gm", 0.0)
        B.plate(F, ragged(x + 0.05, z - 0.04, a * 0.55, b * 0.5, sd + 9), 0.02, 0.0375, "f_bk", 0.0)
    B.done()


def bay_door_back():
    """The shut engine door seen from inside: ledged boards, bars, the bent track over it."""
    W = WS.inner(T)
    a0, a1, _y, h = BAY_E
    B = Batch("BayBack")
    n = 14
    w = (a1 - a0) / n
    r = rnd(72)
    for i in range(n):
        B.plate(W.P, [(a0 + w * i + 0.004, 0.03), (a0 + w * (i + 1) - 0.004, 0.03), (a0 + w * (i + 1) - 0.004, h), (a0 + w * i + 0.004, h)], 0.0, 0.02 + r.choice((0.0, 0.004)), "f_rdk" if r.random() < 0.85 else "f_wlt", 0.004)
    for y in (0.35, 1.7, 3.05):
        B.plate(W.P, [(a0 + 0.02, y - 0.08), (a1 - 0.02, y - 0.08), (a1 - 0.02, y + 0.08), (a0 + 0.02, y + 0.08)], 0.01, 0.046, "f_rd", 0.008)
    for (u, v, p, q) in ((a0 - 0.12, a0 - 0.004, 0.02, h), (a1 + 0.004, a1 + 0.12, 0.02, h), (a0 - 0.16, a1 + 0.16, h + 0.004, h + 0.13)):
        B.plate(W.P, [(u, p), (v, p), (v, q), (u, q)], 0.0, 0.052, "f_wdk", 0.008)
    B.done()
    K.rb("BayBar", a0 + 0.3, a1 - 0.3, 1.02, 1.14, T + 0.05, T + 0.11, 0.012, "f_wd")
    for a in (a0 + 0.45, a1 - 0.45):
        K.sweep_tube("BayBarHook", [W.P(a, 0.98, 0.03), W.P(a, 0.98, 0.125), W.P(a, 1.1, 0.13)], 0.012, "f_gm", 8)


def hose_roll(P, u, v, R, mk="f_ho"):
    """A rolled canvas hose on its edge against the wall, its brass coupling hanging out."""
    o, g = P(u, v, 0.0), Vector(P(0, 0, 1)) - Vector(P(0, 0, 0))
    ax, s = ("x", g.x) if abs(g.x) > 0.5 else ("z", g.z)
    n = 5
    prof = [(s * 0.03, 0.0), (s * 0.03, 0.06)]
    for i in range(n):
        a, b = 0.06 + (R - 0.06) * i / n, 0.06 + (R - 0.06) * (i + 1) / n
        prof += [(s * 0.1, a + 0.005), (s * 0.112, (a + b) / 2), (s * 0.1, b - 0.005), (s * 0.088, b)]
    prof += [(s * 0.03, R), (s * 0.03, 0.0)]
    H.revolve("HoseRoll", prof, o, ax, mk, 28)
    K.tb("HoseTail", P(u + R - 0.02, v, 0.06), P(u + R - 0.02, v - R - 0.05, 0.065), 0.03, mk, 12)
    K.tb("HoseCoupling", P(u + R - 0.02, v - R - 0.04, 0.065), P(u + R - 0.02, v - R - 0.16, 0.065), 0.037, "f_br", 14)
    K.tb("HoseCoupling", P(u + R - 0.02, v - R - 0.08, 0.065), P(u + R - 0.02, v - R - 0.11, 0.065), 0.044, "f_br", 12)


def hose_rack():
    """The rack on the gear wall: a board with iron saddles, rolled hose on three of four."""
    W = WGb
    P = back_of(W, 8.0, 1.75, 0.014)
    B = Batch("HoseBoard")
    B.plate(P, K.rrect(-1.4, 1.4, 0.13, 0.31, 0.02, 3), 0.0, 0.03, "f_wdk", 0.006)
    B.done()
    for k, u in enumerate((-1.05, -0.35, 0.35, 1.05)):
        K.sweep_tube("HoseHook", [P(u, 0.2, 0.02), P(u, 0.2, 0.05), P(u, 0.05, 0.05), P(u, -0.03, 0.09), P(u, -0.03, 0.16), P(u, 0.03, 0.18)], 0.011, "f_gm", 8)
        if k != 2:
            hose_roll(P, u, -0.09, 0.27, "f_ho" if k else "f_rdk")
    say(W, "HOSE  2 1/2 IN", 8.0, 1.97, 0.1, 0.043, "f_ho", bold=0.003)


def duty_board():
    """The slate with the last shift's names still chalked on it."""
    W = WGb
    P = back_of(W, 11.2, 1.75, 0.014)
    K.plate("DutyFrame", K.rrect(-1.2, 1.2, -0.62, 0.62, 0.01, 2), [K.rrect(-1.13, 1.13, -0.55, 0.55, 0.006, 2)], P, 0.0, 0.034, "f_wd")
    B = Batch("DutySlate")
    B.plate(P, [(-1.135, -0.555), (1.135, -0.555), (1.135, 0.555), (-1.135, 0.555)], 0.0, 0.0165, "f_gm", 0.0)
    for (u0, u1, v0, v1) in ((-1.1, 1.1, 0.29, 0.297), (-0.3, -0.293, -0.5, 0.28), (0.5, 0.507, -0.5, 0.28)):
        B.plate(P, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 0.01, 0.0235, "f_pa", 0.0)
    B.plate(P, [(-0.5, -0.64), (0.5, -0.64), (0.5, -0.61), (-0.5, -0.61)], 0.0, 0.085, "f_wd", 0.006)
    B.done()
    for (t, u, v, s) in (("DUTY", -0.7, 0.36, 0.14), ("ENGINE 9", 0.35, 0.36, 0.14), ("RUIZ", -0.72, 0.12, 0.11), ("OKADA", -0.72, -0.08, 0.11), ("BELL", -0.72, -0.28, 0.11), ("PUMP", 0.1, 0.12, 0.1), ("HOSE", 0.1, -0.08, 0.1), ("GONE", 0.1, -0.28, 0.1), ("ALL OUT", 0.82, -0.05, 0.1)):
        K.text_mesh("Chalk", t, s, lambda p, q, d, u=u, v=v: P(u + p, v + q, 0.016 + d), 0.0075, "f_pa", bold=-0.002 if s < 0.12 else 0.0)
    K.tb("ChalkStick", P(0.2, -0.602, 0.05), P(0.29, -0.602, 0.056), 0.008, "f_wh", 8)


def turnout(a, seed, mk="f_gm", hat="f_ye", boots=True):
    """A peg with a long turnout coat, its helmet over it and the boots under it."""
    P = back_of(WEi, a, 0.0, 0.014)
    K.sweep_tube("Peg", [P(0, 1.79, 0.02), P(0, 1.79, 0.1), P(0, 1.83, 0.125)], 0.011, "f_br", 8)
    sec = lambda y, w, d, lean=0.0: [P(u + lean, y, 0.078 + v) for (u, v) in K.rrect(-w, w, -d * 0.5, d * 0.5, min(d * 0.48, 0.05), 4)]
    sway = 0.012 * _s(seed * 2.1)
    o = K.loft_rings("Coat", [sec(1.775, 0.05, 0.05), sec(1.75, 0.1, 0.075), sec(1.69, 0.168, 0.095), sec(1.5, 0.18, 0.11), sec(1.25, 0.185, 0.115, sway), sec(0.98, 0.205, 0.125, sway * 2)], mk, sharp=60)
    for s in (-1, 1):
        K.sweep_tube("CoatSleeve", K.smooth_path([Vector(P(s * 0.14, 1.7, 0.08)), Vector(P(s * 0.195, 1.58, 0.09)), Vector(P(s * 0.212, 1.35, 0.1)), Vector(P(s * 0.2 + sway, 1.16, 0.11))], 3), 0.048, mk, 12, r1=0.04)
        K.tb("CoatCuff", P(s * 0.2 + sway, 1.22, 0.107), P(s * 0.2 + sway, 1.18, 0.109), 0.0475, "f_ye", 12)
    for (y, w, d, ln) in ((1.06, 0.2015, 0.1222, sway * 1.7), (1.46, 0.181, 0.1108, sway * 0.2)):
        K.loft_rings("CoatStripe", [[P(u + ln, y + q, 0.078 + v) for (u, v) in K.rrect(-w - e, w + e, -d * 0.5 - e, d * 0.5 + e, 0.055, 4)] for (q, e) in ((0.0, 0.002), (0.003, 0.0085), (0.052, 0.0085), (0.055, 0.002))], "f_ye", sharp=60)
    for k in range(4):
        K.rb("CoatClasp", *_span(P(-0.035, 1.16 + k * 0.13, 0.13), P(0.035, 1.178 + k * 0.13, 0.1475)), 0.003, "f_sl")
    # the helmet on the same peg: a ribbed dome, a brim long at the back, a leather shield
    with K.sub(P(0, 1.96, 0.16), yaw=90.0, pitch=-8 + seed):
        H.revolve("Helmet", [(-0.005, 0.0), (-0.005, 0.118), (0.0, 0.126), (0.05, 0.12), (0.095, 0.092), (0.125, 0.05), (0.135, 0.0)], (0, 0, 0), "y", hat, 28)
        brim = lambda e, y: [((0.15 + e + (0.07 if _c(t) < 0 else 0.0) * _c(t) ** 2) * _s(t), y - 0.03 * _c(t) ** 2 * (1 if _c(t) < 0 else 0.3), -(0.16 + e + (0.07 if _c(t) < 0 else 0.0) * _c(t) ** 2) * _c(t)) for t in [2 * _pi * k / 32 for k in range(32)]]
        K.loft_rings("HelmetBrim", [brim(-0.06, 0.0), brim(0.0, -0.008), brim(0.004, -0.002), brim(0.0, 0.004), brim(-0.06, 0.012)], hat, cap=False)
        for k in range(4):
            t = _pi * k / 4
            K.sweep_tube("HelmetRib", [(q * _c(t), h, q * _s(t)) for (q, h) in ((-0.12, 0.05), (-0.092, 0.095), (-0.05, 0.126), (0.0, 0.137), (0.05, 0.126), (0.092, 0.095), (0.12, 0.05))], 0.006, hat, 6)
        K.slab("HelmetShield", [(-0.042, 0.0), (0.042, 0.0), (0.05, 0.09), (0.0, 0.115), (-0.05, 0.09)], lambda u, v, w: (u, 0.01 + v, -0.14 - w + v * 0.25), -0.004, 0.006, "f_rdk")
    if boots:
        for s in (-1, 1):
            c = lambda y, w, d, f: [P(s * 0.085 + u, y, 0.1 + f + v) for (u, v) in K.rrect(-w, w, -d, d, w * 0.9, 4)]
            K.loft_rings("Boot", [c(0.016, 0.052, 0.13, 0.045), c(0.04, 0.052, 0.13, 0.045), c(0.085, 0.048, 0.115, 0.035), c(0.13, 0.046, 0.07, 0.0), c(0.36, 0.055, 0.062, 0.0), c(0.375, 0.057, 0.064, 0.0), c(0.375, 0.047, 0.054, 0.0), c(0.2, 0.04, 0.046, 0.0)], "f_bk", sharp=50)
            K.loft_rings("BootBand", [c(0.315, 0.054, 0.061, 0.0), c(0.318, 0.06, 0.067, 0.0), c(0.342, 0.062, 0.069, 0.0), c(0.345, 0.055, 0.062, 0.0)], "f_ye", sharp=50)


def extinguisher(a):
    """The glass-front box, smashed, the copper soda-acid extinguisher still in it."""
    P = back_of(WEi, a, 1.25, 0.014)
    K.loft_rings("ExtBox", [[P(u, v, d) for (u, v) in K.rrect(-0.17 + e, 0.17 - e, -0.38 + e, 0.38 - e, 0.012, 2)] for (d, e) in ((0.0, 0.0), (0.165, 0.0), (0.172, 0.006), (0.172, 0.028), (0.02, 0.03))], "f_rd")
    K.revolve("ExtBody", [(-0.3, 0.0), (-0.3, 0.085), (-0.29, 0.092), (0.12, 0.092), (0.16, 0.08), (0.2, 0.04), (0.215, 0.04), (0.215, 0.05), (0.25, 0.05), (0.255, 0.0)], P(0, 0, 0.1), "y", "f_cud", 24)
    K.sweep_tube("ExtHose", K.smooth_path([Vector(P(0.03, 0.2, 0.1)), Vector(P(0.115, 0.17, 0.12)), Vector(P(0.12, -0.05, 0.13)), Vector(P(0.1, -0.2, 0.15))], 4), 0.01, "f_bk", 8)
    B = Batch("ExtGlass")
    for (u, v, s, t) in ((-0.14, -0.35, 1, 1), (0.14, 0.35, -1, -1), (-0.14, 0.35, 1, -1), (0.14, -0.35, -1, 1)):
        B.plate(P, [(u, v), (u + s * 0.09, v), (u, v + t * 0.16)], 0.16, 0.166, "f_gl", 0.0)
    B.done()


# ------------------------------------------------------------------------------ the pumper
EX0, EX1, EZ0, EZ1 = 9.25, 11.55, 0.7, 5.1      # 0.9 m clear behind it: the strip by the end wall walks out
ECX = (EX0 + EX1) / 2
ENGINE_BOX = (EX0 - 0.05, EX1 + 0.05, 0.42, 2.3, EZ0, EZ1 - 0.1)      # its solid body, as it always was


def engine():
    """A cab-over pumper, cab toward the street: a round-shouldered cab with a split windshield,
    chrome grille and bumper, roll-up lockers, a pump panel, hose bed, ladder, bell and beacon."""
    FZ, CY0, CY1, CB = 0.97, 1.42, 2.2, 2.6      # cab front, window sill, window head, cab back
    lean = lambda y: max(0.0, min(1.0, (y - CY0) / (CY1 - CY0)))
    plan = lambda y, e, k=0.0: [(x, y, z) for (x, z) in K.rrect(EX0 + 0.05 * lean(y) + e, EX1 - 0.05 * lean(y) - e, FZ + 0.3 * lean(y) + e * 1.2, CB - e * 0.2, 0.24, 8)]
    K.loft_rings("EngineCab", [plan(y, e) for (y, e) in ((0.6, 0.03), (0.63, 0.0), (1.0, 0.0), (CY0, 0.0), (CY1, 0.0), (2.25, 0.02), (2.285, 0.06), (2.3, 0.13))], "f_rd", sharp=50)
    body = lambda y, e: [(x, y, z) for (x, z) in K.rrect(EX0 + e, EX1 - e, 2.66 + e, 5.0 - e, 0.07, 5)]
    o = K.loft_rings("EngineBody", [body(y, e) for (y, e) in ((0.6, 0.02), (0.63, 0.0), (2.0, 0.0), (2.035, 0.012), (2.05, 0.04), (2.05, 0.1), (1.94, 0.11))], "f_rd", sharp=50)
    K.rb("EngineNeck", EX0 + 0.12, EX1 - 0.12, 0.7, 1.95, CB - 0.05, 2.72, 0.01, "f_bk")
    for q in ("EngineCab", "EngineBody"):
        for ob in [x for x in bpy.data.objects if x.name.split(".")[0].rstrip("0123456789_") == q]:
            K.rust_on(ob, "f_rd", 5, 0.42, low=0.6, k=3.0, L=0.16, stain="f_rdk", rust="hstain")
    K.rb("EngineChassis", EX0 + 0.28, EX1 - 0.28, 0.38, 0.64, 1.0, 5.02, 0.02, "f_bk")
    # a place on the cab's or body's side: u = z, v = y, w out
    side = lambda s: (lambda u, v, w: ((EX1 if s > 0 else EX0) + s * (w - (0.05 * lean(v) if u < CB else 0.0)), v, u))
    n = Vector((0.0, 0.3, -(CY1 - CY0))).normalized()
    front = lambda u, v, w: (ECX + u, CY0 + (CY1 - CY0) * v + n.y * w, FZ + 0.3 * v + n.z * w)      # on the sloped windshield
    R = lambda u0, u1, v0, v1, r=0.03, k=4: K.rrect(u0, u1, v0, v1, r, k)
    for s in (-1, 1):      # the split windshield, wipers
        u0, u1 = sorted((s * 0.035, s * 0.9))
        q = [(u, v / (CY1 - CY0)) for (u, v) in R(u0, u1, 0.07, 0.7, 0.07, 5)]
        q2 = [(u, v / (CY1 - CY0)) for (u, v) in R(u0 - 0.022, u1 + 0.022, 0.048, 0.722, 0.085, 5)]
        K.loft_rings("EngineSeal", [[front(u, v, w) for (u, v) in P_] for (P_, w) in ((q2, -0.01), (q2, 0.014), (q, 0.018), (q, 0.004))], "f_bk", cap=False)
        K.slab("EngineGlass", q, front, -0.01, 0.0075, "f_gl")
        K.tb("EngineWiper", front(s * 0.3, 0.02, 0.03), front(s * 0.62, 0.5, 0.026), 0.007, "f_sd", 6)
    B = Batch("EngineCrack")
    c = (0.5, 0.55)
    for k in range(7):
        t = 2 * _pi * k / 7 + 0.3
        L = (0.2, 0.3, 0.16)[k % 3]
        p = (c[0] + L * _c(t), c[1] + L * 1.2 * _s(t))
        p = (min(0.86, p[0]), max(0.12, min(0.86, p[1])))
        d = Vector((p[0] - c[0], p[1] - c[1])).normalized() * 0.006
        B.plate(front, [(c[0] - d.y, c[1] + d.x), (c[0] + d.y, c[1] - d.x), p], 0.0, 0.0145, "f_sl", 0.0)
    B.done()
    for s in (-1, 1):
        F = side(s)
        W = WF("z", EX1 if s > 0 else EX0, s)
        # door, window, handle, step, gold lettering
        K.frame_ring("EngineDoorSeam", R(1.36, 2.42, 0.72, 2.2, 0.07, 5), F, -0.014, 0.0075, 0.014, "f_bk")
        q, q2 = R(1.5, 2.3, 1.52, 2.1, 0.07, 5), R(1.478, 2.322, 1.498, 2.122, 0.085, 5)
        K.loft_rings("EngineSeal", [[F(u, v, w) for (u, v) in P_] for (P_, w) in ((q2, -0.01), (q2, 0.014), (q, 0.018), (q, 0.004))], "f_bk", cap=False)
        K.slab("EngineGlass", q, F, -0.01, 0.0085, "f_gl")
        K.sweep_tube("EngineHandle", [F(2.2, 1.36, 0.0), F(2.2, 1.36, 0.035), F(2.36, 1.36, 0.035), F(2.36, 1.36, 0.0)], 0.011, "f_ch", 8)
        K.sweep_tube("EngineGrab", [F(2.5, 0.98, -0.01), F(2.5, 1.0, 0.045), F(2.5, 1.88, 0.045 + 0.028), F(2.5, 1.9, -0.01 + 0.028)], 0.013, "f_ch", 10)
        for y in (0.95, 2.0):
            K.rb("EngineHinge", *_span(F(1.35, y - 0.035, 0.0), F(1.39, y + 0.035, 0.02)), 0.004, "f_ch")
        P = back_of(W, 1.9, 1.2)
        K.text_mesh("EngineGold", "9", 0.26, lambda u, v, w: P(u, v + 0.03, 0.001 + w), 0.0085, "f_br", bold=0.012)
        # the white band, down cab and body
        B = Batch("EngineBand")
        for (u0, u1) in ((1.4, 1.74), (2.06, 2.38), (3.64 if s < 0 else 2.74, 4.93)):
            B.plate(F, [(u0, 1.3), (u1, 1.3), (u1, 1.4), (u0, 1.4)], 0.0, 0.0085, "f_ho", 0.0)
            B.plate(F, [(u0, 1.265), (u1, 1.265), (u1, 1.28), (u0, 1.28)], 0.0, 0.0085, "f_br", 0.0)
        B.done()
        # wheels in their arches: a dark well, a rolled fender, tire, steel disc, nuts
        g = s
        x0 = EX1 if s > 0 else EX0
        for z in (1.75, 4.45):
            flat = s < 0 and z < 2
            B = Batch("EngineWell")
            B.plate(F, [(z + 0.585 * _c(t), 0.5 + 0.585 * _s(t)) for t in [_pi * (0.07 + 0.86 * k / 22) for k in range(23)]], 0.0, 0.0085, "f_bk", 0.0)
            B.done()
            K.sweep_tube("EngineFender", [F(z + 0.6 * _c(t), 0.5 + 0.6 * _s(t), 0.012) for t in [_pi * (0.06 + 0.88 * k / 24) for k in range(25)]], 0.045, "f_rdk", 12)
            yc = 0.5 if not flat else 0.462
            tire = [(-0.26, 0.28), (-0.27, 0.4), (-0.25, 0.47), (-0.2, 0.497), (0.0, 0.497), (0.045, 0.47), (0.062, 0.4), (0.05, 0.3), (0.03, 0.28), (-0.26, 0.28)]
            H.revolve("EngineTire", [(g * d, q) for (d, q) in tire], (x0, yc, z), "x", "f_rb", 40)
            if flat:
                K.loft_rings("EngineTireFlat", [[(x0 + g * (d + 0.0), 0.004 + y, z + w) for (w, d) in K.rrect(-q, q, -0.29, 0.09, 0.08, 4)] for (y, q) in ((0.0, 0.2), (0.03, 0.23), (0.07, 0.2))], "f_rb")
            H.revolve("EngineWheel", [(g * 0.02, 0.0), (g * 0.02, 0.285), (g * 0.056, 0.29), (g * 0.06, 0.275), (g * 0.025, 0.255), (g * 0.018, 0.2), (g * 0.05, 0.15), (g * 0.055, 0.1), (g * 0.055, 0.0)], (x0, yc, z), "x", "f_rdk", 36)
            H.revolve("EngineHub", [(g * 0.05, 0.0), (g * 0.05, 0.075), (g * 0.08, 0.07), (g * 0.1, 0.045), (g * 0.104, 0.0)], (x0, yc, z), "x", "f_ch", 24)
            for k in range(8):
                t = 2 * _pi * k / 8
                c = (x0, yc + 0.125 * _s(t), z + 0.125 * _c(t))
                K.tb("EngineLug", (c[0] + g * 0.045, c[1], c[2]), (c[0] + g * 0.072, c[1], c[2]), 0.015, "f_sl", 6)
            for k in range(6):
                t = 2 * _pi * (k + 0.5) / 6
                K.revolve("EngineWheelHole", [(g * 0.01, 0.0), (g * 0.01, 0.022), (g * 0.0335, 0.022), (g * 0.0335, 0.0)], (x0, yc + 0.215 * _s(t), z + 0.215 * _c(t)), "x", "f_bk", 12)
        # roll-up lockers over the rear wheel, and low doors
        spans = ((3.68, 4.92),) if s < 0 else ((2.78, 3.8), (3.88, 4.92))
        for i, (z0, z1) in enumerate(spans):
            K.frame_ring("EngineLockerFrame", R(z0, z1, 1.46, 1.97, 0.015, 2), F, -0.014, 0.022, 0.028, "f_ch")
            half = s > 0 and i == 1      # one shutter run up, the hole behind it black
            B = Batch("EngineShutter")
            for k in range(8):
                y0 = 1.485 + k * 0.058
                if half and k < 5:
                    continue
                B.plate(F, [(z0 + 0.026, y0 + 0.003), (z1 - 0.026, y0 + 0.003), (z1 - 0.026, y0 + 0.055), (z0 + 0.026, y0 + 0.055)], 0.0, 0.0165, "f_sl", 0.007)
            if half:
                B.plate(F, [(z0 + 0.026, 1.485), (z1 - 0.026, 1.485), (z1 - 0.026, 1.775), (z0 + 0.026, 1.775)], 0.0, 0.0075, "f_bk", 0.0)
            B.done()
            yy = 1.79 if half else 1.5
            K.sweep_tube("EngineLockerPull", [F(z0 + 0.3, yy, 0.0), F(z0 + 0.3, yy, 0.04), F(z1 - 0.3, yy, 0.04), F(z1 - 0.3, yy, 0.0)], 0.009, "f_ch", 8)
        if s > 0:
            K.frame_ring("EngineDoorSeam", R(2.8, 3.74, 0.72, 1.22, 0.04, 4), F, -0.014, 0.0075, 0.012, "f_bk")
            K.sweep_tube("EngineHandle", [F(3.6, 0.9, 0.0), F(3.6, 0.9, 0.03), F(3.6, 1.04, 0.03), F(3.6, 1.04, 0.0)], 0.01, "f_ch", 8)
        # mirror on its arms
        c = (x0 + g * 0.2, 1.9, 1.13)
        for y in (2.06, 1.74):
            K.tb("EngineMirrorArm", (x0 - g * 0.06, y - 0.06, 1.36), (c[0], y, c[2] + 0.015), 0.009, "f_ch", 8)
        K.loft_rings("EngineMirror", [[(c[0] + u, c[1] + v, c[2] + d) for (u, v) in K.rrect(-0.075 + e, 0.075 - e, -0.2 + e, 0.2 - e, 0.05, 4)] for (d, e) in ((-0.015, 0.02), (-0.008, 0.0), (0.02, 0.0), (0.024, 0.01))], "f_ch")
        # tail lamps, rear grab rails
        K.revolve("EngineTailRim", [(4.99, 0.0), (4.99, 0.075), (5.03, 0.072), (5.036, 0.06), (5.026, 0.05), (5.026, 0.0)], (ECX + s * 0.92, 1.1, 0.0), "z", "f_ch", 24)
        K.revolve("EngineTailLens", [(5.02, 0.0), (5.02, 0.055), (5.045, 0.04), (5.052, 0.0)], (ECX + s * 0.92, 1.1, 0.0), "z", "f_rd", 22)
        K.sweep_tube("EngineGrab", [(ECX + s * 1.04, 1.3, 4.98), (ECX + s * 1.04, 1.32, 5.05), (ECX + s * 1.04, 1.92, 5.05), (ECX + s * 1.04, 1.94, 4.98)], 0.014, "f_ch", 10)
    # the pump panel on the bay side
    F = side(-1)
    K.loft_rings("EnginePanel", [[F(u, v, w) for (u, v) in R(2.74 + e, 3.58 - e, 0.72 + e, 1.98 - e, 0.03, 4)] for (w, e) in ((-0.01, 0.0), (0.014, 0.0), (0.02, 0.006))], "f_sl")
    for (z, y, q) in ((2.95, 1.78, 0.085), (3.17, 1.78, 0.085), (3.39, 1.78, 0.085), (3.04, 1.57, 0.06), (3.3, 1.57, 0.06)):
        c = (EX0, y, z)
        K.revolve("EngineGaugeRim", [(-0.014, 0.0), (-0.014, q), (-0.04, q), (-0.048, q - 0.008), (-0.04, q - 0.015), (-0.036, q - 0.015), (-0.036, 0.0)], c, "x", "f_br", 26)
        K.revolve("EngineGauge", [(-0.03, 0.0), (-0.03, q - 0.013), (-0.0425, q - 0.016), (-0.0425, 0.0)], c, "x", "f_pa", 24)
        t = z * 9 + y
        d = Vector((0, _c(t), _s(t)))
        K.tb("EngineNeedle", (EX0 - 0.0475, y - d.y * 0.015, z - d.z * 0.015), (EX0 - 0.0475, y + d.y * q * 0.7, z + d.z * q * 0.7), 0.004, "f_rd", 5)
    for (z, cap) in ((2.95, True), (3.38, False)):
        c = (EX0, 0.98, z)
        K.revolve("EngineOutlet", [(-0.014, 0.0), (-0.014, 0.1), (-0.03, 0.1), (-0.035, 0.07), (-0.12, 0.066), (-0.12, 0.076), (-0.14, 0.076), (-0.14, 0.055), (-0.06, 0.05), (-0.06, 0.0)], c, "x", "f_br", 26)
        if cap:
            K.revolve("EngineOutletCap", [(-0.126, 0.0), (-0.126, 0.087), (-0.165, 0.087), (-0.175, 0.07), (-0.175, 0.0)], c, "x", "f_ch", 24)
            for k in range(3):
                t = 2 * _pi * k / 3 + 0.5
                K.tb("EngineOutletLug", (EX0 - 0.15, 0.98 + 0.075 * _s(t), z + 0.075 * _c(t)), (EX0 - 0.15, 0.98 + 0.108 * _s(t), z + 0.108 * _c(t)), 0.012, "f_ch", 8)
    K.tb("EngineValve", F(3.165, 1.28, 0.0), F(3.165, 1.28, 0.1), 0.014, "f_gm", 10)
    K.hoop("EngineValveWheel", [(-0.088, 0.092), (-0.098, 0.104), (-0.11, 0.104), (-0.12, 0.092), (-0.11, 0.08), (-0.098, 0.08)], (EX0, 1.28, 3.165), "x", "f_rd", 28)
    for k in range(3):
        t = _pi * k / 3
        K.tb("EngineValveSpoke", (EX0 - 0.104, 1.28 - 0.09 * _s(t), 3.165 - 0.09 * _c(t)), (EX0 - 0.104, 1.28 + 0.09 * _s(t), 3.165 + 0.09 * _c(t)), 0.009, "f_rd", 8)
    for k in range(4):
        K.tb("EngineLever", F(2.82 + k * 0.07, 1.36, 0.0), F(2.82 + k * 0.07, 1.44, 0.07), 0.007, "f_sd", 8)
        K.ball3("EngineLeverKnob", F(2.82 + k * 0.07, 1.447, 0.076), 0.016, ("f_rd", "f_ye", "f_nv", "f_gn")[k], 10)
    # front end: bumper, grille, lamps, plate, bell
    bump = [(0.43, 0.0), (0.46, -0.028), (0.52, -0.04), (0.58, -0.04), (0.64, -0.028), (0.67, 0.0), (0.665, 0.03), (0.44, 0.03)]
    xs = [(EX0 - 0.045, 0.34), (EX0 - 0.03, 0.16), (EX0 + 0.06, 0.07), (EX0 + 0.22, 0.045), (EX1 - 0.22, 0.045), (EX1 - 0.06, 0.07), (EX1 + 0.03, 0.16), (EX1 + 0.045, 0.34)]
    K.loft_rings("EngineBumper", [[(x + (d * 0.9 if i < 2 else -d * 0.9 if i > 5 else 0.0), y, EZ0 + z + (d if 1 < i < 6 else 0.0)) for (y, d) in bump] for i, (x, z) in enumerate(xs)], "f_ch", sharp=50)
    for x in (ECX - 0.6, ECX + 0.6):
        K.rb("EngineBumperIron", x - 0.04, x + 0.04, 0.5, 0.6, EZ0 + 0.06, 1.05, 0.008, "f_bk")
    G = lambda u, v, w: (ECX + u, 1.02 + v, FZ - w)
    K.frame_ring("EngineGrilleFrame", R(-0.56, 0.56, -0.28, 0.28, 0.1, 6), G, -0.01, 0.034, 0.04, "f_ch")
    K.slab("EngineGrilleDark", R(-0.54, 0.54, -0.26, 0.26, 0.085, 5), G, -0.03, 0.0145, "f_bk")
    for k in range(6):
        y = -0.2 + k * 0.08
        K.tb("EngineGrilleBar", G(-0.53, y, 0.022), G(0.53, y, 0.022), 0.015, "f_ch", 10)
    K.slab("EngineBadge", [(0.12 * _c(t), 0.12 * _s(t)) for t in [2 * _pi * k / 24 for k in range(24)]], G, 0.02, 0.048, "f_rdk")
    K.text_mesh("EngineBadgeText", "9", 0.15, lambda u, v, w: (ECX - u if SIDE[("x", -1)] < 0 else ECX + u, 1.02 + v, FZ - 0.047 - w), 0.0085, "f_br", bold=0.008)
    for (x, lit) in ((EX0 + 0.3, True), (EX1 - 0.3, False)):      # fire_station.tscn lights the live one
        K.revolve("EngineLampPod", [(FZ + 0.02, 0.0), (FZ + 0.02, 0.17), (FZ - 0.03, 0.165), (FZ - 0.055, 0.15), (FZ - 0.062, 0.135), (FZ - 0.05, 0.122), (FZ - 0.03, 0.12), (FZ - 0.03, 0.0)], (x, 1.05, 0.0), "z", "f_ch", 36)
        K.revolve("EngineHeadlamp", [(FZ - 0.025, 0.0), (FZ - 0.025, 0.124), (FZ - 0.045, 0.118), (FZ - 0.062, 0.07), (FZ - 0.067, 0.0)], (x, 1.05, 0.0), "z", "sec_light" if lit else "bulb_dead", 32)
        K.revolve("EngineMarker", [(FZ + 0.01, 0.0), (FZ + 0.01, 0.045), (FZ - 0.02, 0.04), (FZ - 0.035, 0.02), (FZ - 0.037, 0.0)], (x, 1.3, 0.0), "z", "f_ye", 18)
    K.rb("EnginePlate", ECX - 0.2, ECX + 0.2, 0.475, 0.62, EZ0 - 0.014, EZ0 + 0.02, 0.004, "f_ho")
    K.text_mesh("EnginePlateText", "CO 9", 0.11, lambda u, v, w: (ECX + SIDE[("x", -1)] * u, 0.548 + v, EZ0 - 0.013 - w), 0.0085, "f_rdk", bold=0.004)
    bx, bz = EX1 - 0.28, EZ0 + 0.16
    for s in (-1, 1):
        K.sweep_tube("EngineBellArm", [(bx + s * 0.15, 0.64, bz), (bx + s * 0.15, 0.94, bz), (bx + s * 0.13, 0.965, bz), (bx, 0.97, bz)], 0.012, "f_ch", 10)
    K.revolve("EngineBell", [(0.97, 0.0), (0.97, 0.03), (0.95, 0.055), (0.9, 0.068), (0.83, 0.082), (0.78, 0.108), (0.765, 0.118), (0.755, 0.116), (0.79, 0.092), (0.85, 0.068), (0.93, 0.05), (0.935, 0.0)], (bx, 0.0, bz), "y", "f_br", 32)
    K.tb("EngineClapper", (bx, 0.94, bz), (bx, 0.77, bz), 0.007, "f_gm", 8)
    K.ball3("EngineClapper", (bx, 0.765, bz), 0.022, "f_gm", 12)
    # roof: beacon, sirens, hose bed, ladder
    K.rb("EngineLightbar", ECX - 0.72, ECX + 0.72, 2.285, 2.345, 1.6, 1.84, 0.02, "f_ch")
    for (dx, mk, q) in ((-0.55, "f_rd", 0.085), (0.0, "f_rd", 0.11), (0.55, "f_rd", 0.085)):
        c = (ECX + dx, 2.34, 1.72)
        K.revolve("EngineBeaconRim", [(0.0, 0.0), (0.0, q + 0.02), (0.02, q + 0.018), (0.026, q), (0.026, 0.0)], c, "y", "f_ch", 28)
        H.revolve("EngineBeacon", [(0.02, 0.0), (0.02, q), (0.08, q * 0.97), (0.13, q * 0.75), (0.155, q * 0.35), (0.16, 0.0)], c, "y", mk, 28)
    for s in (-1, 1):
        K.revolve("EngineHorn", [(1.86, 0.0), (1.86, 0.02), (1.72, 0.022), (1.6, 0.03), (1.53, 0.05), (1.5, 0.07), (1.495, 0.066), (1.53, 0.04), (1.6, 0.02), (1.6, 0.0)], (ECX + s * 0.28, 2.385, 0.0), "z", "f_br", 22)
    K.rb("EngineDeck", EX0 + 0.1, EX1 - 0.1, 1.9, 1.99, 2.76, 4.9, 0.01, "f_gm")
    for k in range(4):      # hose laid in flat folds
        x0 = EX0 + 0.16 + k * 0.29
        m = 5 - k % 2
        pts = []
        for j in range(m):
            za, zb = (2.92, 4.78 - 0.1 * (k % 3)) if j % 2 == 0 else (4.78 - 0.1 * (k % 3), 2.92)
            y = 2.03 + 0.052 * j
            pts += [(za, y), (zb, y)]
        for p, q in zip(pts[::2], pts[1::2]):
            K.rb("EngineHose", x0, x0 + 0.26, p[1] - 0.024, p[1] + 0.024, min(p[0], q[0]), max(p[0], q[0]), 0.018, "f_ho" if k != 1 else "f_rdk")
        for j in range(m - 1):
            z = pts[j * 2 + 1][0]
            K.tb("EngineHose", (x0 + 0.002, 2.056 + 0.052 * j, z), (x0 + 0.258, 2.056 + 0.052 * j, z), 0.05, "f_ho" if k != 1 else "f_rdk", 12)
    LB_ = lambda u, t: (ECX + 0.5 + u, 2.47 - 0.07 * t, 1.35 + 3.75 * t)
    for u in (0.0, 0.42):
        K.loft_rings("LadderRail", [[(LB_(u, t)[0] + a, LB_(u, t)[1] + b, LB_(u, t)[2]) for (a, b) in K.rrect(-0.016, 0.016, -0.036, 0.036, 0.008, 2)] for t in (0.0, 1.0)], "f_wd")
        K.rb("LadderShoe", LB_(u, 1)[0] - 0.022, LB_(u, 1)[0] + 0.022, 2.35, 2.45, 5.04, 5.12, 0.008, "f_gm")
    for k in range(11):
        t = 0.05 + 0.09 * k
        K.tb("LadderRung", LB_(0.0, t), LB_(0.42, t), 0.014, "f_wlt", 8)
    for z in (1.95, 4.75):
        K.rb("LadderRest", ECX + 0.46, ECX + 0.96, 2.28 if z < 3 else 2.03, 2.425 if z < 3 else 2.38, z - 0.03, z + 0.03, 0.01, "f_ch")
    K.rb("EngineStep", EX0 + 0.1, EX1 - 0.1, 0.5, 0.56, 4.93, 5.2, 0.012, "f_sl")
    for k in range(7):
        K.rb("EngineStepRib", EX0 + 0.2, EX1 - 0.2, 0.555, 0.567, 4.965 + k * 0.033, 4.978 + k * 0.033, 0.003, "f_sd")


# ------------------------------------------------------------------------------ the pole, the stairs
def fire_pole():
    PX_, PZ_ = (POLE[0] + POLE[1]) / 2, (POLE[2] + POLE[3]) / 2
    c = (PX_, 0.0, PZ_)
    H.revolve("PoleMat", [(0.01, 0.0), (0.01, 0.52), (0.05, 0.5), (0.062, 0.47), (0.062, 0.0)], c, "y", "f_rb", 44)
    for q in (0.2, 0.3, 0.4):
        H.hoop("PoleMatRing", [(0.056, q - 0.016), (0.0685, q - 0.01), (0.0685, q + 0.01), (0.056, q + 0.016)], c, "y", "f_rdk", 44)
    K.revolve("PoleFoot", [(0.055, 0.0), (0.055, 0.14), (0.085, 0.138), (0.095, 0.12), (0.1, 0.065), (0.14, 0.05), (0.14, 0.0)], c, "y", "f_br", 32)
    H.tb("FirePole", (PX_, 0.1, PZ_), (PX_, 7.66, PZ_), 0.04, "f_br", 24)
    K.revolve("PoleHead", [(7.7, 0.0), (7.7, 0.15), (7.672, 0.148), (7.66, 0.12), (7.655, 0.06), (7.6, 0.05), (7.6, 0.0)], c, "y", "f_br", 32)
    for k in range(6):
        t = _pi * k / 3 + 0.3
        for (y0, y1) in ((0.08, 0.1), (7.68, 7.655)):
            K.tb("PoleBolt", (PX_ + 0.12 * _c(t), y0, PZ_ + 0.12 * _s(t)), (PX_ + 0.12 * _c(t), y1, PZ_ + 0.12 * _s(t)), 0.012, "f_sd", 6)
    h0, h1, h2, h3 = POLE
    for (a, b, p, q) in ((h0 - 0.1, h1 + 0.1, h2 - 0.1, h2), (h0 - 0.1, h1 + 0.1, h3, h3 + 0.1), (h0 - 0.1, h0, h2, h3), (h1, h1 + 0.1, h2, h3)):
        K.rb("PoleCurb", a, b, 3.99, 4.075, p, q, 0.012, "f_wdk")
        K.rb("PoleCurbCap", a + 0.012, b - 0.012, 4.07, 4.088, p + 0.012 if q - p < 0.2 else p, q - 0.012 if q - p < 0.2 else q, 0.003, "f_br")
        K.rb("PoleLiner", a + 0.02, b - 0.02 if b - a < 0.2 else b - 0.02, 3.655, 3.705, p + 0.02 if q - p < 0.2 else p, q - 0.02 if q - p < 0.2 else q, 0.006, "f_sd")
    gp = ((h0 - 0.05, h2 - 0.05), (h1 + 0.05, h2 - 0.05), (h1 + 0.05, h3 + 0.05))
    for (x, z) in gp:
        K.revolve("PoleRailPost", [(4.08, 0.0), (4.08, 0.048), (4.1, 0.045), (4.12, 0.026), (4.55, 0.022), (4.98, 0.024), (5.03, 0.03), (5.06, 0.028), (5.06, 0.0)], (x, 0.0, z), "y", "f_br", 20)
        K.ball3("PoleRailCap", (x, 5.09, z), 0.042, "f_br", 18)
    for (a, b) in zip(gp, gp[1:]):
        for (y, q) in ((4.55, 0.014), (5.0, 0.02)):
            K.tb("PoleRail", (a[0], y, a[1]), (b[0], y, b[1]), q, "f_br", 12)
        for k in range(1, 6):
            t = k / 6
            K.tb("PoleRailRod", (a[0] + (b[0] - a[0]) * t, 4.55, a[1] + (b[1] - a[1]) * t), (a[0] + (b[0] - a[0]) * t, 5.0, a[1] + (b[1] - a[1]) * t), 0.007, "f_br", 8)


def hand_rail(W, rising, y0):
    """A wooden rail on brass brackets up the wall of a flight; rising: it climbs as z grows."""
    za, zb = (S0, S1) if rising else (S1, S0)
    g = 1 if rising else -1
    K.sweep_tube("StairHandrail", [W.P(za + g * 0.1, y0 + 0.98, 0.0), W.P(za + g * 0.1, y0 + 0.98, 0.07), W.P(za + g * 0.14, y0 + 1.0, 0.085), W.P(zb - g * 0.2, y0 + 4.76, 0.085), W.P(zb + g * 0.08, y0 + 4.95, 0.085), W.P(zb + g * 0.14, y0 + 4.96, 0.07), W.P(zb + g * 0.14, y0 + 4.96, 0.0)], 0.024, "f_wdk", 12)
    for k in range(4):
        d = 0.6 + 1.25 * k
        z, y = za + g * d, y0 + 0.888 + d * 0.804
        K.sweep_tube("RailBracket", [W.P(z, y - 0.1, 0.0), W.P(z, y - 0.1, 0.06), W.P(z, y - 0.07, 0.085), W.P(z, y - 0.01, 0.085)], 0.008, "f_br", 8)


def half_wall(y, steps_lo, steps_hi):
    """The low wall beside the stair hole: bead board, a rounded cap, newel posts with brass balls."""
    for (W, holes, sd) in ((WF("z", 1.85, -1), steps_lo, 1), (WF("z", 1.95, 1), steps_hi, 2)):
        tiles("RailBoard", W, S0 + 0.1, S1 - 0.1, y + 0.012, y + 0.985, 0.12, 0.973, holes, lambda a, v, r: "f_rdk" if r.random() < 0.9 else "f_ma", int(y) + sd, w=0.011, b=0.005, g=0.003, chip=0.0)
    K.loft_rings("Handrail", [[(1.9 + u, y + 1.015 + v, z) for (u, v) in K.rrect(-0.085, 0.085, -0.025, 0.035, 0.026, 4)] for z in (S0 + 0.05, S1 - 0.05)], "f_wdk")
    for z in (S0 + 0.05, S1 - 0.05):
        K.rb("Newel", 1.81, 1.99, y - 0.01, y + 1.1, z - 0.09, z + 0.09, 0.016, "f_wdk")
        K.ball3("NewelBall", (1.9, y + 1.14, z), 0.055, "f_br", 18)


# ------------------------------------------------------------------------------ things on the walls upstairs
def name_plate(W, a, y, text):
    B = Batch("NamePlate")
    P = back_of(W, a, y, 0.008)
    B.plate(P, K.rrect(-0.26, 0.26, -0.07, 0.07, 0.02, 3), 0.0, 0.018, "f_br", 0.004)
    B.done()
    K.text_mesh("NameText", text, 0.09, lambda u, v, w: P(u, v, 0.0175 + w), 0.0085, "f_wdk", bold=0.003)
    for s in (-1, 1):
        K.ball3("NamePin", P(s * 0.235, 0.0, 0.018), 0.008, "f_sd", 8)


def district_map():
    """The company's district: blocks, the river, pins where the calls came from."""
    P = back_of(WEi, 7.9, 6.15, 0.0165)
    K.plate("MapFrame", K.rrect(-0.6, 0.6, -0.52, 0.52, 0.012, 2), [K.rrect(-0.55, 0.55, -0.47, 0.47, 0.005, 2)], P, 0.0, 0.036, "f_wd")
    B = Batch("DistrictMap")
    B.plate(P, [(-0.555, -0.475), (0.555, -0.475), (0.555, 0.475), (-0.555, 0.475)], 0.0, 0.0085, "f_pa", 0.0)
    r = rnd(81)
    for i in range(6):
        for j in range(5):
            u, v = -0.5 + i * 0.17, -0.42 + j * 0.175
            if abs(u + 0.06 - (v * 0.5 - 0.05)) < 0.11 or r.random() < 0.06:
                continue
            B.plate(P, [(u, v), (u + 0.14 * r.uniform(0.75, 1.0), v), (u + 0.14, v + 0.14), (u, v + 0.14 * r.uniform(0.8, 1.0))], 0.0, 0.0155, r.choice(("f_mu", "f_mu", "f_sg", "f_li2")), 0.0)
    B.plate(P, [(-0.308, -0.462), (-0.168, -0.462), (0.118, 0.462), (-0.022, 0.462)], 0.0, 0.0225, "f_de", 0.0)
    B.done()
    for k in range(9):
        u, v = r.uniform(-0.45, 0.45), r.uniform(-0.38, 0.38)
        K.ball3("MapPin", P(u, v, 0.03), 0.013, r.choice(("f_rd", "f_rd", "f_ye")), 10)


def crew_photo(a, y, n, tilt, seed):
    """An old framed photograph: a row of firefighters in front of an engine."""
    R_ = math.radians(tilt)
    P0 = back_of(WF("z", 3.8, 1), a, y, 0.03)
    P = lambda u, v, w: P0(u * _c(R_) - v * _s(R_), u * _s(R_) + v * _c(R_), w)
    K.plate("PhotoFrame", K.rrect(-0.32, 0.32, -0.24, 0.24, 0.01, 2), [K.rrect(-0.28, 0.28, -0.2, 0.2, 0.004, 2)], P, 0.0, 0.03, "f_br" if seed % 2 else "f_bk")
    B = Batch("Photo")
    q = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    B.plate(P, q(-0.285, 0.285, -0.205, 0.205), 0.0, 0.0075, "f_pa", 0.0)
    B.plate(P, q(-0.23, 0.23, -0.15, 0.15), 0.0, 0.0145, "f_wlt", 0.0)
    B.plate(P, q(-0.2, 0.2, -0.08, 0.07), 0.0, 0.0215, "f_wdk", 0.0)
    for k in range(n):
        u = -0.17 + 0.34 * k / max(1, n - 1)
        B.plate(P, [(u - 0.028, -0.142), (u + 0.028, -0.142), (u + 0.022, -0.02), (u - 0.022, -0.02)], 0.01, 0.0285, "f_bk", 0.0)
        B.plate(P, [(u + 0.018 * _c(t), 0.0 + 0.02 * _s(t)) for t in [_pi * j / 4 for j in range(8)]], 0.01, 0.0285, "f_li", 0.0)
    B.done()


def big_number(W, a, y, text):
    """The floor's number in a painted roundel."""
    P = back_of(W, a, y, 0.011)
    B = Batch("FloorNumber")
    B.plate(P, circ(0, 0, 0.36, 36), 0.0, 0.0085, "f_rdk", 0.0)
    B.plate(P, circ(0, 0, 0.31, 36), 0.0, 0.0155, "f_ho", 0.0)
    B.done()
    K.text_mesh("FloorNumberText", text, 0.4, lambda u, v, w: P(u, v, 0.015 + w), 0.0085, "f_rdk", bold=0.02)


def alarm_bell(W, a, y):
    """The house gong on its box by the stairs."""
    P = back_of(W, a, y, 0.011)
    K.loft_rings("GongBox", [[P(u, v, d) for (u, v) in K.rrect(-0.1 + e, 0.1 - e, -0.3 + e, 0.02 - e, 0.015, 3)] for (d, e) in ((0.0, 0.0), (0.06, 0.0), (0.068, 0.008))], "f_wdk")
    g = W.out
    ax = "z" if W.axis == "x" else "x"
    H.revolve("Gong", [(g * 0.035, 0.0), (g * 0.035, 0.19), (g * 0.042, 0.2), (g * 0.07, 0.185), (g * 0.1, 0.12), (g * 0.112, 0.05), (g * 0.125, 0.025), (g * 0.13, 0.0)], P(0.0, 0.12, 0.0), ax, "f_br", 40)
    K.tb("GongHammer", P(0.02, -0.15, 0.075), P(0.13, -0.05, 0.085), 0.007, "f_sd", 8)
    K.ball3("GongHammerHead", P(0.14, -0.04, 0.086), 0.022, "f_sd", 12)


def litter():
    """Paper where people left in a hurry."""
    r = rnd(9500)
    laid = []
    for (f, y, x0, x1, z0, z1, n) in ((0, 0.015, 4.6, 8.2, 2.4, 5.6, 5), (0, 0.0145, 4.2, 12.7, 6.7, 9.3, 5), (1, 4.0085, 4.2, 8.1, 0.8, 9.2, 8), (1, 4.0085, 9.2, 12.8, 5.9, 9.3, 5), (2, 8.0085, 4.2, 8.1, 0.8, 9.2, 10), (2, 8.0085, 9.2, 9.9, 5.6, 9.2, 3)):
        k = 0
        for _ in range(n * 5):
            x, z, yaw = r.uniform(x0, x1), r.uniform(z0, z1), r.uniform(0, 360)
            if k >= n or not clear_of(SPOTS, x, 4.0 * f, z) or any(q[2] == f and math.hypot(x - q[0], z - q[1]) < 0.5 for q in laid) or (f < 2 and math.hypot(x - 7.0, z - 8.0) < 1.15) or (f == 0 and z > 8.0 and x > 8.6) or (f == 0 and z < 6 and math.hypot(x - 6.2, z - 3.4) < 1.3):
                continue
            laid.append((x, z, f))
            k += 1
            sheet(x, y, z, yaw, 300 + len(laid))
