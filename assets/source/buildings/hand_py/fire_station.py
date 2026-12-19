# ENGINE CO. 9, the hand-shaped parts outside (run from blockout_py/fire_station_detail.py after
# bldkit.py, laundromat.py and motel.py, whose general tools it uses): a 1920s firehouse in red
# brick and cream limestone. Rusticated plinth, quoins that wrap the corners, a dentil cornice,
# keystoned window heads, a paneled red engine door, and a hose tower with arched louvers, a clock
# and a seamed copper roof gone green. Same collision as before. World coordinates, meters.
COLORS.update(roles({
    "f_li": "wall_cream", "f_li2": "stone", "f_li3": "wall_mustard", "f_pl": "stone_dk", "f_pl2": "concrete_dk", "f_bi": "brick", "f_bd": "brick_dk", "f_rd": "red", "f_rdk": "red_dk",
    "f_ma": "maroon", "f_cu": "patina", "f_cul": "patina_lt", "f_cud": "bronze", "f_br": "brass", "f_gm": "gunmetal", "f_st": "steel", "f_sd": "steel_dk", "f_sl": "steel_lt", "f_ch": "chrome",
    "f_bk": "black", "f_rb": "rubber", "f_wd": "wood", "f_wdk": "wood_dk", "f_wlt": "wood_lt", "f_ca": "caramel", "f_gn": "trim_green", "f_sg": "wall_sage", "f_nv": "trim_navy", "f_de": "denim",
    "f_sk": "wall_sky", "f_wh": "trim_white", "f_ye": "amber", "f_mu": "wall_mustard", "f_pa": "paper", "f_so": "soil", "f_ru": "rust", "f_cn": "concrete", "f_cd": "concrete_dk", "f_gl": "glass_paint", "f_or": "orange", "f_ho": "wall_cream"}))
stone_mk = lambda r: r.choices(("f_li", "f_li2", "f_li3"), (0.78, 0.14, 0.08))[0]


# ------------------------------------------------------------------------------ stonework
def quoins(x, z, sx, sz, y0, y1, seed, h=0.4, d=0.042):
    """Corner stones that wrap the corner x, z; sx, sz: which way the two walls run from it."""
    r = rnd(seed)
    n = round((y1 - y0) / h)
    h = (y1 - y0) / n
    for j in range(n):
        a, b = (0.34, 0.22) if j % 2 else (0.22, 0.34)
        e = d + (0.008 if j % 2 else 0.0)
        px, pz = sorted((x - sx * e, x + sx * a)), sorted((z - sz * e, z + sz * b))      # inside the wall's corner
        K.rb("Quoin", px[0], px[1], y0 + h * j + 0.004, y0 + h * (j + 1) - 0.004, pz[0], pz[1], 0.016, stone_mk(r))


def plinth(W, a0, a1, holes, seed, m=(1, 1)):
    """Two courses of rough gray blocks under a sloped cap stone."""
    e = 0.045 if W.axis == "x" else 0.0
    tiles("PlinthStone", W, a0 - (e if m[0] else 0), a1 + (e if m[1] else 0), 0.004, 0.56, 0.74, 0.278, holes, lambda a, y, r: "f_pl" if r.random() < 0.75 else "f_pl2", seed, w=0.058, b=0.02, g=0.01, bond=0.5, chip=0.05, full=True)
    for (x0, x1, v0, _v) in rect_minus(a0, a1, 0.55, 0.66, holes):
        if x1 - x0 > 0.08 and v0 < 0.56:
            run("PlinthCap", W, x0, x1, [(0.0, 0.562), (0.082, 0.562), (0.09, 0.572), (0.09, 0.602), (0.0, 0.66)], "f_li", m[0] if x0 < a0 + 0.001 else 0, m[1] if x1 > a1 - 0.001 else 0, joints=max(1, round((x1 - x0) / 1.6)))


def belt(W, a0, a1, y, holes, m=(1, 1), seed=0):
    """A limestone string course with a drip."""
    p = [(0.0, y - 0.14), (0.07, y - 0.14), (0.076, y - 0.07), (0.096, y - 0.052), (0.112, y - 0.02), (0.112, y + 0.012), (0.0, y + 0.05)]
    for (x0, x1, v0, v1) in rect_minus(a0, a1, y - 0.14, y + 0.05, holes):
        if x1 - x0 > 0.6 and v1 - v0 > 0.17:
            for i, o in enumerate(run("Belt", W, x0, x1, p, "f_li", m[0] if x0 < a0 + 0.001 else 0, m[1] if x1 > a1 - 0.001 else 0, joints=max(1, round((x1 - x0) / 1.9)))):
                if i % 3 == 1:
                    K.rust_on(o, "f_li", seed + i, 0.4, k=2.0, L=0.5, stain="f_li2", rust="f_pl")


def crown(W, a0, a1, m0, m1, seed):
    """The roof edge: a frieze, a row of dentils, a moulded cornice and the coping over the pent."""
    back, up = TOP - T * PENT_TAN, 0.0155 if W.axis == "x" else 0.008
    J = max(1, round((a1 - a0) / 2.2))
    run("Frieze", W, a0, a1, [(0.0, TOP - 0.66), (0.05, TOP - 0.66), (0.068, TOP - 0.64), (0.068, TOP - 0.6), (0.05, TOP - 0.58), (0.05, TOP - 0.36), (0.0, TOP - 0.34)], "f_li", m0, m1, joints=J)
    prof = [(0.0, TOP - 0.36), (0.118, TOP - 0.36), (0.126, TOP - 0.31), (0.15, TOP - 0.27), (0.176, TOP - 0.215), (0.19, TOP - 0.21), (0.19, TOP - 0.13), (0.172, TOP - 0.108), (0.004, TOP + up), (-T - 0.012, back + up + 0.002), (-T - 0.012, back - 0.07), (0.0, TOP - 0.09)]
    for i, o in enumerate(run("Crown", W, a0 + (0.0 if m0 else 0.009), a1 - (0.0 if m1 else 0.009), prof, "f_li", m0, m1, joints=J)):
        K.rust_on(o, "f_li", seed + i, 0.36, k=1.8, L=0.6, stain="f_li2", rust="f_pl")
    B = Batch("Dentil")
    r = rnd(seed)
    n = round((a1 - a0) / 0.23)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        if r.random() > 0.05:
            B.plate(W.P, [(a - 0.058, TOP - 0.5), (a + 0.058, TOP - 0.5), (a + 0.058, TOP - 0.355), (a - 0.058, TOP - 0.355)], 0.04, 0.108, "f_li", 0.006)
    B.done()


def sill_lintel(W, a0, a1, y0, y1, mk=None, sill=True, lintel=True):
    """The stones round a window (detail.py's window makers call this): toothed jambs, a head of
    five wedges with a tall keystone, a moulded sill on two corbels."""
    r = rnd(int(a0 * 37 + y0 * 11 + W.plane * 5 + (3 if W.axis == "x" else 0)))
    B = Batch("Jamb")
    n = 5
    for (u, v, s) in ((a0 - 0.143, a0 - 0.0705, 0), (a1 + 0.0705, a1 + 0.143, 1)):
        for j in range(n):
            p, q = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
            c = 0.018 if j % 2 else 0.0
            B.plate(W.P, [(u + c * (1 - s), p + 0.003), (v - c * s, p + 0.003), (v - c * s, q - 0.003), (u + c * (1 - s), q - 0.003)], 0.0, 0.042 + (0.0 if j % 2 else 0.008), stone_mk(r), 0.01)
    m = (a0 + a1) / 2
    if lintel:
        e0, e1 = a0 - 0.145, a1 + 0.145
        lo, hi = y1 + 0.001, y1 + 0.25
        cuts = [(e0, e0), (e0 + 0.32, e0 + 0.27), (m - 0.085, m - 0.115), (m + 0.085, m + 0.115), (e1 - 0.32, e1 - 0.27), (e1, e1)]
        for i in range(5):
            (p0, q0), (p1, q1) = cuts[i], cuts[i + 1]
            key = i == 2
            g = 0.003
            B.plate(W.P, [(p0 + g, lo - (0.02 if key else 0.0)), (p1 - g, lo - (0.02 if key else 0.0)), (q1 - g, hi + (0.05 if key else 0.0)), (q0 + g, hi + (0.05 if key else 0.0))], 0.0, 0.094 if key else 0.067, "f_li" if key else stone_mk(r), 0.012)
        run("Mortar", W, e0 + 0.01, e1 - 0.01, [(0.0, lo + 0.03), (0.04, lo + 0.004), (0.04, hi - 0.008), (0.0, hi - 0.008)], "f_pl")      # behind the joints
        W.proud("lintel", a0 - 0.14, a1 + 0.14, y1, y1 + 0.24, 0.06)
    if sill:
        run("SillStone", W, a0 - 0.146, a1 + 0.146, [(0.0, y0 - 0.12), (0.06, y0 - 0.12), (0.066, y0 - 0.092), (0.104, y0 - 0.08), (0.112, y0 - 0.068), (0.112, y0 - 0.03), (0.104, y0 - 0.022), (0.0, y0 - 0.002)], "f_li")
        for a in (a0 + 0.1, a1 - 0.1):
            B.plate(W.P, [(a - 0.05, y0 - 0.25), (a + 0.05, y0 - 0.25), (a + 0.06, y0 - 0.118), (a - 0.06, y0 - 0.118)], 0.0, 0.052, "f_li2", 0.014)
        W.proud("sill", a0 - 0.14, a1 + 0.14, y0 - 0.068, y0 - 0.03, 0.11)
    B.done()


def diamonds(W, spots, seed):
    """Dark header bricks laid in a diamond on the plain stretches of wall."""
    B = Batch("DiaperBrick")
    r = rnd(seed)
    for (a, y, R) in spots:
        for j in range(-R, R + 1):
            for s in ((-1, 1) if abs(j) < R else (1,)):
                if r.random() < 0.06:
                    continue
                u, v = a + s * (R - abs(j)) * 0.115, y + j * 0.078
                B.plate(W.P, [(u - 0.054, v - 0.034), (u + 0.054, v - 0.034), (u + 0.054, v + 0.034), (u - 0.054, v + 0.034)], 0.0, 0.018, "f_bd", 0.005)
    B.done()


def soldier(W, a0, a1, y, holes, seed):
    """A course of bricks stood on end over the belt."""
    B = Batch("SoldierBrick")
    r = rnd(seed)
    for i in range(int((a1 - a0) / 0.088)):
        a = a0 + 0.088 * (i + 0.5)
        if r.random() > 0.03 and not any(h[0] - 0.05 < a < h[1] + 0.05 and h[2] < y + 0.2 and h[3] > y for h in holes):
            B.plate(W.P, [(a - 0.038, y), (a + 0.038, y), (a + 0.038, y + 0.2), (a - 0.038, y + 0.2)], 0.0, r.uniform(0.014, 0.024), "f_bi" if r.random() < 0.7 else "f_bd", 0.0)
    B.done()


def copper_pipe(W, a, ytop, d=0.12):
    """A copper downspout gone green, out of a fluted hopper, held by brass straps."""
    q = W.P
    K.loft_rings("Hopper", [[q(a + u, y, d + v) for (u, v) in K.rrect(-s * 1.3, s * 1.3, -s * 0.9, s * 0.9, 0.02, 3)] for (y, s) in ((ytop - 0.46, 0.05), (ytop - 0.34, 0.088), (ytop - 0.14, 0.092), (ytop - 0.12, 0.104), (ytop - 0.08, 0.104))], "f_cu")
    ys = [ytop - 0.44, 8.2, 4.2, 0.24]
    for i in range(3):
        top = ys[i] - (0.055 if i else 0.0)      # the joints sit inside the sockets
        pts = [q(a, top, d), q(a, ys[i + 1] - 0.045, d)] if i < 2 else K.smooth_path([q(a, top, d), q(a, 0.5, d), q(a, 0.26, d + 0.03), q(a, 0.1, d + 0.16)], 4)
        K.rust_on(K.sweep_tube("Pipe", pts, 0.05, "f_cu", 14), "f_cu", int(a * 3) + i, 0.42, k=2.2, L=0.8, stain="f_cul", rust="f_cud")
        K.tb("PipeSocket", q(a, ys[i] - 0.02, d), q(a, ys[i] - 0.12, d), 0.062, "f_cud", 12)
    for y in (1.3, 3.0, 5.6, 7.2, 9.6, 11.2):
        if y < ytop - 0.6:
            W.box("PipeStrap", a - 0.085, a + 0.085, y - 0.016, y + 0.016, 0.0, d + 0.058, "f_sd")


# ------------------------------------------------------------------------------ the street front
def engine_door():
    """The east bay: a stone portal round a shut red paneled door, dented, two panes knocked out."""
    a0, a1, _y, h = BAY_E
    r = rnd(9001)
    W = WS
    B = Batch("BayStone")
    for (u, v) in ((a0 - 0.32, a0 - 0.012), (a1 + 0.012, a1 + 0.32)):
        for j in range(8):
            p, q = h * j / 8, h * (j + 1) / 8
            B.plate(W.P, [(u, p + 0.005), (v, p + 0.005), (v, q - 0.005), (u, q - 0.005)], 0.0, 0.104 + (0.012 if j % 2 else 0.0) + (0.02 if j == 0 else 0.0), "f_pl" if j == 0 else stone_mk(r), 0.016)
    m = (a0 + a1) / 2
    N = 9

    def joint(j):      # a joint's x at the foot and the head: leaning outward, tucked under the keystone
        u, t = m + (a1 - a0 + 0.64) * (j / N - 0.5), 0.0 if j in (0, N) else 0.024 * (j - N / 2)
        return (m - 0.13, m - 0.18) if j == N // 2 else (m + 0.13, m + 0.18) if j == N // 2 + 1 else (u - t, u + t)

    for i in range(N):
        if i == N // 2:
            continue      # the keystone's place
        B.plate(W.P, [(joint(i)[0] + 0.003, h + 0.006), (joint(i + 1)[0] - 0.003, h + 0.006), (joint(i + 1)[1] - 0.003, h + 0.38), (joint(i)[1] + 0.003, h + 0.38)], 0.0, 0.112 + (0.01 if i % 2 else 0.0), stone_mk(r), 0.016)
    B.plate(W.P, [(m - 0.15, h - 0.05), (m + 0.15, h - 0.05), (m + 0.22, h + 0.46), (m - 0.22, h + 0.46)], 0.0, 0.176, "f_li", 0.02)
    B.done()
    say(W, "9", m, h + 0.2, 0.26, 0.175, "f_rdk", bold=0.012)
    # the door: four leaves of boards and rails, a row of panes, a wicket in the third
    B = Batch("BayDoor")
    w = (a1 - a0 - 0.05) / 4
    dent = lambda a, y: -0.02 * math.exp(-((a - 10.4) ** 2 + (y - 1.2) ** 2) / 0.35)
    P = lambda a, y, d: W.P(a, y, d + (dent(a, y) if d > 0.01 else 0.0))
    for c in range(4):
        u, v = a0 + 0.025 + w * c + 0.004, a0 + 0.025 + w * (c + 1) - 0.004
        B.plate(P, [(u + 0.012, 0.072), (v - 0.012, 0.072), (v - 0.012, h - 0.024), (u + 0.012, h - 0.024)], 0.0, 0.03, "f_rdk", 0.0)
        for (p, q) in ((u, u + 0.1), (v - 0.1, v)):
            B.plate(P, [(p, 0.06), (q, 0.06), (q, h - 0.012), (p, h - 0.012)], 0.02, 0.062, "f_rd", 0.008)
        for (p, q) in ((0.06, 0.3), (1.02, 1.14), (1.88, 2.02), (h - 0.14, h - 0.012)):
            B.plate(P, [(u + 0.1, p), (v - 0.1, p), (v - 0.1, q), (u + 0.1, q)], 0.02, 0.056, "f_rd", 0.008)
        for (p, q) in ((0.3, 1.02), (1.14, 1.88)):       # raised panels
            B.plate(P, [(u + 0.15, p + 0.05), (v - 0.15, p + 0.05), (v - 0.15, q - 0.05), (u + 0.15, q - 0.05)], 0.02, 0.046, "f_rd", 0.014)
        for i in range(2):
            for j in range(2):
                p0, p1 = u + 0.1 + (v - u - 0.2) * i / 2 + 0.008, u + 0.1 + (v - u - 0.2) * (i + 1) / 2 - 0.008
                q0, q1 = 2.02 + 1.24 * j / 2 + 0.008, 2.02 + 1.24 * (j + 1) / 2 - 0.008
                gone = (c, i, j) in ((1, 0, 0), (2, 1, 1))
                B.plate(P, [(p0, q0), (p1, q0), (p1, q1), (p0, q1)], 0.02, 0.0385, "f_bk" if gone else "f_gl", 0.0)
        B.plate(P, [(u + 0.1, 2.61), (v - 0.1, 2.61), (v - 0.1, 2.67), (u + 0.1, 2.67)], 0.02, 0.05, "f_rd", 0.006)
        B.plate(P, [((u + v) / 2 - 0.03, 2.02), ((u + v) / 2 + 0.03, 2.02), ((u + v) / 2 + 0.03, h - 0.14), ((u + v) / 2 - 0.03, h - 0.14)], 0.02, 0.0485, "f_rd", 0.006)
    o = B.done()
    peel(o, ["f_rd"], 91, 0.34, under="f_wlt", k=(1.2, 1.6), L=0.22)
    for c in range(4):      # strap hinges and a pull ring
        u = a0 + 0.025 + w * c + (0.02 if c % 2 == 0 else w - 0.42)
        for y in (0.42, 1.58, 3.12):
            B = Batch("BayHinge")
            s = 1 if c % 2 == 0 else -1
            p = u if s > 0 else u + 0.4
            B.plate(W.P, [(p, y - 0.035), (p + s * 0.28, y - 0.024), (p + s * 0.36, y), (p + s * 0.28, y + 0.024), (p, y + 0.035)][::s], 0.05, 0.0715, "f_gm", 0.003)
            B.done()
    for a in (a0 + 0.025 + w - 0.07, a0 + 0.025 + w + 0.07, a1 - 0.025 - w - 0.07, a1 - 0.025 - w + 0.07):
        K.hoop("BayRing", [(-0.07, 0.055), (-0.075, 0.063), (-0.083, 0.063), (-0.088, 0.055), (-0.083, 0.047), (-0.075, 0.047)], (a, 1.35, 0.0), "z", "f_br", 18)
    K.rb("BayKick", a0 + 0.02, a1 - 0.02, 0.0, 0.052, -0.075, 0.0, 0.01, "f_gm")


def west_bay():
    """What is left of the west door: one leaf twisted off its track, two flat in the street."""
    def leaf(w, h, seed, pane):
        B = Batch("DoorLeaf")
        F = lambda u, v, d: (u, v, d)
        B.plate(F, [(-w + 0.012, -h + 0.012), (w - 0.012, -h + 0.012), (w - 0.012, h - 0.012), (-w + 0.012, h - 0.012)], -0.014, 0.014, "f_rdk", 0.0)
        for s in (-1, 1):
            G = lambda u, v, d, s=s: (u, v, s * d)
            for (p, q, e, g) in ((-w, -w + 0.1, -h, h), (w - 0.1, w, -h, h), (-w + 0.1, w - 0.1, -h, -h + 0.1), (-w + 0.1, w - 0.1, h - 0.1, h), (-0.04, 0.04, -h + 0.1, h - 0.1)):
                B.plate(G, [(p, e), (q, e), (q, g), (p, g)], 0.01, 0.027 if q - p < 0.11 and g - e > 0.3 else 0.0345, "f_rd", 0.005)
            if pane:
                B.plate(G, [(-w + 0.14, -h + 0.14), (-0.08, -h + 0.14), (-0.08, h - 0.14), (-w + 0.14, h - 0.14)], 0.01, 0.0205, "f_gl", 0.0)
        peel(B.done(), ["f_rd"], seed, 0.3, under="f_wlt", k=(1.4, 1.4), L=0.25)
    with K.sub((5.2, 3.05, 0.25), yaw=0, pitch=35, roll=-14):
        leaf(0.75, 0.38, 92, True)
    with K.sub((6.6, 0.07, -1.9), yaw=24, pitch=90):
        leaf(0.8, 0.4, 93, True)
    with K.sub((8.25, 0.07, -1.15), yaw=-48, pitch=90):
        leaf(0.8, 0.4, 94, False)
    K.sweep_tube("DoorTrack", K.smooth_path([Vector(WS.P(*q)) for q in ((4.45, 3.7, -0.2), (5.4, 3.64, -0.24), (6.3, 3.55, -0.5), (6.9, 3.3, -0.8), (7.2, 2.9, -1.1))], 4), 0.022, "f_sd", 10)


def street_door():
    """The watch-room door: fluted side stones, a hooded lintel with the company's name, lanterns."""
    W = WS
    a0, a1 = DOOR_S[0], DOOR_S[1]
    m = (a0 + a1) / 2
    r = rnd(95)
    B = Batch("PortalStone")
    for (u, v) in ((a0 - 0.2, a0 - 0.008), (a1 + 0.008, a1 + 0.2)):
        B.plate(W.P, [(u - 0.02, 0.004), (v, 0.004), (v, 0.34), (u - 0.02, 0.34)] if u < m else [(u, 0.004), (v + 0.02, 0.004), (v + 0.02, 0.34), (u, 0.34)], 0.0, 0.106, "f_pl", 0.016)
        B.plate(W.P, [(u, 0.344), (v, 0.344), (v, 2.36), (u, 2.36)], 0.0, 0.07, "f_li", 0.01)
        for k in range(3):
            c = u + (v - u) * (k + 0.5) / 3
            B.plate(W.P, [(c - 0.02, 0.44), (c + 0.02, 0.44), (c + 0.02, 2.24), (c - 0.02, 2.24)], 0.06, 0.084, "f_li", 0.007)
    B.plate(W.P, [(a0 - 0.24, 2.415), (a1 + 0.24, 2.415), (a1 + 0.24, 2.56), (a0 - 0.24, 2.56)], 0.0, 0.1, "f_li", 0.014)
    B.plate(W.P, [(a0 - 0.2, 2.56), (a1 + 0.2, 2.56), (a1 + 0.2, 2.98), (a0 - 0.2, 2.98)], 0.0, 0.066, "f_li", 0.012)
    B.plate(W.P, [(a0 - 0.1, 2.625), (a1 + 0.1, 2.625), (a1 + 0.1, 2.915), (a0 - 0.1, 2.915)], 0.04, 0.0745, "f_rdk", 0.0)
    B.done()
    say(W, "WATCH ROOM", m, 2.77, 0.118, 0.074, "f_br", bold=0.006)
    run("PortalHood", W, a0 - 0.26, a1 + 0.26, [(0.0, 2.985), (0.08, 2.985), (0.09, 3.02), (0.14, 3.05), (0.17, 3.09), (0.17, 3.13), (0.0, 3.24)], "f_li")
    for (a, live) in ((0.35, True), (2.25, False)):     # fire_station.tscn lights the live one
        c = W.P(a, 0.0, 0.3)
        K.sweep_tube("LanternArm", K.smooth_path([Vector(W.P(a, 2.05, 0.0)), Vector(W.P(a, 2.2, 0.06)), Vector(W.P(a, 2.42, 0.17)), Vector(W.P(a, 2.4, 0.3)), Vector(W.P(a, 2.27, 0.3))], 4), 0.014, "f_gm", 10)
        K.revolve("LanternPlate", [(0.0, 0.0), (0.0, 0.06), (-0.02, 0.055), (-0.026, 0.0)], W.P(a, 2.05, 0.0), "z", "f_gm", 18)
        six = lambda y, q: [(c[0] + q * _c(_pi * k / 3 + 0.5236), y, c[2] + q * _s(_pi * k / 3 + 0.5236)) for k in range(6)]
        K.loft_rings("LanternCap", [six(2.16, 0.13), six(2.175, 0.134), six(2.225, 0.07), six(2.24, 0.06), six(2.275, 0.02)], "f_rdk")
        K.loft_rings("LanternGlass", [six(1.915, 0.07), six(2.16, 0.096)], "sec_light" if live else "bulb_dead")
        for k in range(6):
            K.tb("LanternRib", six(1.91, 0.074)[k], six(2.165, 0.1)[k], 0.008, "f_gm", 6)
        K.loft_rings("LanternFoot", [six(1.92, 0.084), six(1.9, 0.084), six(1.87, 0.04), six(1.85, 0.012)], "f_gm")


def flag():
    """The pole on the pier by the tower and what the weather left of the company's flag."""
    W = WS
    K.rb("FlagBracket", 3.85, 4.01, 5.08, 5.38, -0.05, 0.0, 0.014, "f_gm")
    K.tb("FlagSocket", W.P(3.93, 5.16, 0.02), W.P(3.93, 5.42, 0.275), 0.044, "f_gm", 12)
    K.tb("Flagpole", W.P(3.93, 5.25, 0.11), W.P(3.93, 6.6, 1.4), 0.026, "f_st", 12, r1=0.018)
    K.ball3("FlagBall", W.P(3.93, 6.63, 1.43), 0.05, "f_br", 14)
    a, b = Vector(W.P(3.93, 6.5, 1.3)), Vector(W.P(3.93, 5.72, 0.56))
    rows = []
    n, m = 12, 8
    r = rnd(96)
    rag = [r.uniform(0.62, 1.0) for _ in range(n + 1)]
    for j in range(m + 1):
        row = []
        for i in range(n + 1):
            p = a + (b - a) * (i / n)
            v = j / m * rag[i]
            row.append(tuple(p + Vector((0.05 * _s(i * 1.1 + v * 4.0) * v, -0.95 * v, 0.05 * v * _c(i * 0.9)))))
        rows.append(row)
    o = K.obj_from("FlagCloth", K.skin(rows, closed=False), ["f_rdk"], 80)
    K.thicken(o, 0.006)
    K.paint_rules(o, [("f_ho", lambda p, n=None: 0.1 - abs(p[2] + 0.93), ["f_rdk"])])


# ------------------------------------------------------------------------------ the hose tower
def tower():
    """The brick shaft over the roof: belt, quoins, three arched louvers a side, a clock, a
    bracketed copper gutter and the seamed copper cap."""
    C0, C1 = TOWER_TOP - 0.48, TOWER_TOP - 0.02
    faces = [(WF("x", 0.0, -1), 1, 1), (WF("x", TW, 1), 1, 1), (WF("z", 0.0, -1), 1, 1), (WF("z", TW, 1), 1, 1)]
    for (x, z, sx, sz) in ((0, 0, 1, 1), (TW, 0, -1, 1), (0, TW, 1, -1), (TW, TW, -1, -1)):
        quoins(x, z, sx, sz, 12.3, C0 - 0.02, 400 + int(x * 3 + z))
    for f, (W, m0, m1) in enumerate(faces):
        run("TowerBelt", W, 0.0, TW, [(-0.012, 12.004), (0.1, 12.004), (0.1, 12.16), (0.118, 12.19), (0.118, 12.23), (-0.012, 12.3)], "f_li", m0, m1, joints=2)
        run("TowerCrown", W, 0.0, TW, [(0.0, C0), (0.06, C0), (0.07, C0 + 0.05), (0.1, C0 + 0.07), (0.1, C0 + 0.24), (0.13, C0 + 0.28), (0.16, C0 + 0.36), (0.16, C1), (0.0, C1)], "f_li", m0, m1, joints=2)
        B = Batch("TowerBracket")
        for k in range(7):
            a = 0.26 + k * (TW - 0.52) / 6
            B.plate(W.P, [(a - 0.06, C0 + 0.09), (a + 0.06, C0 + 0.09), (a + 0.06, C0 + 0.265), (a - 0.06, C0 + 0.265)], 0.09, 0.148, "f_li", 0.012)
        for a in (0.86, 1.9, 2.94):
            hw, y0, y1 = 0.36, 13.22, 14.62
            arc = [(a + hw * _c(_pi * k / 12), y1 + hw * _s(_pi * k / 12)) for k in range(13)]
            B.plate(W.P, [(a + hw, y0), *arc, (a - hw, y0)], 0.0, 0.0095, "f_bk", 0.0)
        B.done()
        B = Batch("TowerArch")
        r = rnd(420 + f)
        for a in (0.86, 1.9, 2.94):
            hw, y0, y1, o = 0.36, 13.22, 14.62, 0.125
            for s in (-1, 1):
                for j in range(4):
                    p, q = y0 + (y1 - y0) * j / 4, y0 + (y1 - y0) * (j + 1) / 4
                    u = sorted((a + s * hw, a + s * (hw + o + (0.02 if j % 2 else 0.0))))
                    B.plate(W.P, [(u[0], p + 0.003), (u[1], p + 0.003), (u[1], q - 0.003), (u[0], q - 0.003)], 0.0, 0.06, stone_mk(r), 0.01)
            for k in range(7):
                t0, t1 = _pi * k / 7 + 0.006, _pi * (k + 1) / 7 - 0.006
                R = hw + o + (0.05 if k == 3 else 0.0)
                tm = (t0 + t1) / 2
                B.plate(W.P, [(a + R * _c(t0), y1 + R * _s(t0)), (a + R * _c(tm), y1 + R * _s(tm)), (a + R * _c(t1), y1 + R * _s(t1)), (a + hw * _c(t1), y1 + hw * _s(t1)), (a + hw * _c(tm), y1 + hw * _s(tm)), (a + hw * _c(t0), y1 + hw * _s(t0))], 0.0, 0.084 if k == 3 else 0.064, stone_mk(r), 0.01)
            B.plate(W.P, [(a - hw - 0.16, y0 - 0.1), (a + hw + 0.16, y0 - 0.1), (a + hw + 0.16, y0 - 0.002), (a - hw - 0.16, y0 - 0.002)], 0.0, 0.104, "f_li", 0.014)
        B.done()
        B = Batch("Louver")
        for a in (0.86, 1.9, 2.94):
            for k in range(11):
                y = 13.3 + 0.15 * k
                if r.random() < 0.06:
                    continue
                w = 0.352 if y < 14.6 else math.sqrt(max(0.0, 0.352 ** 2 - (y + 0.04 - 14.62) ** 2))
                if w > 0.08:
                    sag = r.uniform(-0.03, 0.03) if r.random() < 0.12 else 0.0
                    B.plate(lambda u, v, q, y=y, sag=sag: W.P(a + u, y + v * 0.8 + q * 0.6 + sag * u, 0.056 - v * 0.55 + q * 0.8 - 0.028), [(-w, -0.045), (w, -0.045), (w, 0.045), (-w, 0.045)], 0.0, 0.014, "f_gn" if r.random() < 0.85 else "f_wlt", 0.0)
        B.done()
    # the clock on the street side, its hands stopped
    W = faces[0][0]
    c = W.P(1.9, 12.76, 0.0)
    H.revolve("TowerClock", [(0.0, 0.0), (0.0, 0.39), (-0.08, 0.4), (-0.126, 0.385), (-0.134, 0.36), (-0.134, 0.335), (-0.112, 0.325), (-0.112, 0.0)], c, "z", "f_br", 40)
    P = back_of(W, 1.9, 12.76)
    B = Batch("TowerClockFace")
    B.plate(P, circ(0, 0, 0.322, 40), 0.1, 0.1195, "f_li", 0.0)
    for k in range(12):
        t, w = k * _pi / 6, 0.016 if k % 3 == 0 else 0.009
        q = lambda f_, s: (f_ * _s(t) + s * _c(t), f_ * _c(t) - s * _s(t))
        B.plate(P, [q(0.23, -w), q(0.23, w), q(0.3, w), q(0.3, -w)], 0.11, 0.1275, "f_bk", 0.0)
    for (ang, L, w, d) in ((128, 0.16, 0.018, 0.1355), (284, 0.25, 0.012, 0.1435)):
        t = math.radians(ang)
        q = lambda f_, s: (f_ * _s(t) + s * _c(t), f_ * _c(t) - s * _s(t))
        B.plate(P, [q(-0.05, -w), q(-0.05, w), q(L * 0.75, w), q(L, 0.0), q(L * 0.75, -w)], d - 0.02, d, "f_rdk", 0.0)
    B.done()
    # the cap: gutter, standing seams, hip rolls, a finial and the lightning rod
    e, ap, yt = 0.15, (TW / 2, TOWER_TOP + 3.2, TW / 2), TOWER_TOP
    for f, (W, _a, _b) in enumerate(faces):
        run("TowerGutter", W, 0.0, TW, [(0.1, yt - 0.018), (0.2, yt - 0.018), (0.225, yt + 0.0), (0.232, yt + 0.05), (0.218, yt + 0.056), (0.13, yt + 0.056)], "f_cud", 1, 1)
        half = TW / 2 + e
        for k in range(-3, 4):
            u = k * 0.52
            t1 = 1 - abs(u) / half
            lo = Vector(W.P(TW / 2 + u, yt + 0.02, e - 0.012))
            hi = lo + (Vector(ap) - Vector(W.P(TW / 2, yt, e))) * (t1 * 0.985)
            K.tb("CapSeam", tuple(lo), tuple(hi), 0.022, "f_cul" if k % 2 else "f_cu", 6)
    for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.tb("CapHip", (TW / 2 + sx * (TW / 2 + e), yt + 0.01, TW / 2 + sz * (TW / 2 + e)), (ap[0], ap[1] - 0.02, ap[2]), 0.05, "f_cud", 10)
    K.revolve("Finial", [(-0.3, 0.0), (-0.3, 0.17), (-0.1, 0.1), (0.0, 0.06), (0.03, 0.1), (0.06, 0.12), (0.1, 0.15), (0.17, 0.17), (0.24, 0.14), (0.3, 0.07), (0.36, 0.035), (0.46, 0.02), (0.46, 0.0)], ap, "y", "f_br", 24)
    K.tb("TowerRod", (ap[0], ap[1] + 0.4, ap[2]), (ap[0], TOWER_TOP + 4.1, ap[2]), 0.014, "f_gm", 8, r1=0.006)
    # the siren on the roof side: a red horn and its motor on a bracket
    W = faces[3][0]
    y = 12.82
    W.box("SirenBracket", 1.72, 2.08, y - 0.3, y - 0.26, 0.0, 0.5, "f_gm")
    for a in (1.76, 2.04):
        K.tb("SirenStay", W.P(a, y - 0.55, 0.02), W.P(a, y - 0.29, 0.42), 0.014, "f_gm", 8)
    K.tb("SirenMotor", W.P(1.9, y - 0.26, 0.2), W.P(1.9, y + 0.1, 0.2), 0.12, "f_st", 18)
    K.revolve("SirenHorn", [(0.18, 0.0), (0.18, 0.06), (0.3, 0.063), (0.42, 0.09), (0.515, 0.15), (0.545, 0.18), (0.555, 0.182), (0.555, 0.173), (0.522, 0.138), (0.42, 0.077), (0.345, 0.05), (0.345, 0.0)], W.P(1.9, y, 0.0), "x", "f_rd", 28)


# ------------------------------------------------------------------------------ the roof
def roof_stuff():
    for (x, z) in ((5.5, 2.0), (9.0, 7.5), (12.0, 2.5), (6.5, 8.6)):
        K.revolve("VentPipe", [(0.0, 0.15), (0.012, 0.14), (0.05, 0.098), (0.06, 0.082), (0.28, 0.082), (0.28, 0.07), (0.18, 0.07), (0.18, 0.0)], (x, 12.0, z), "y", "f_st", 22)
        for q in range(3):
            t = 2 * _pi * q / 3
            K.tb("VentStay", (x + 0.076 * _c(t), 12.24, z + 0.076 * _s(t)), (x + 0.076 * _c(t), 12.32, z + 0.076 * _s(t)), 0.006, "f_st", 6)
        K.revolve("VentCap", [(0.305, 0.0), (0.305, 0.14), (0.3, 0.15), (0.31, 0.15), (0.355, 0.02), (0.36, 0.0)], (x, 12.0, z), "y", "f_st", 24)
    for (x, z) in ((12.7, 0.8), (4.3, 9.3), (0.8, 9.3)):
        K.revolve("RoofDrain", [(0.0, 0.17), (0.02, 0.16), (0.022, 0.12), (0.012, 0.1), (0.012, 0.0)], (x, 12.0, z), "y", "f_gm", 24)
        for q in range(6):
            t = _pi * q / 3
            K.sweep_tube("DrainCage", [(x + 0.1 * _c(t), 12.01, z + 0.1 * _s(t)), (x + 0.085 * _c(t), 12.07, z + 0.085 * _s(t)), (x, 12.1, z)], 0.006, "f_gm", 6)
    B = Batch("RoofSeam")
    for (x0, x1, z) in [(3.9, 13.09, z) for z in (1.1, 2.0, 2.9, 3.8)] + [(1.96, 13.09, 6.0), (1.96, 10.1, 7.1), (0.31, 10.1, 8.1), (0.31, 10.1, 9.0)]:
        B.plate(lambda u, v, w: (u, 12.0 + w, v), [(x0, z), (x1, z + 0.02), (x1, z + 0.12), (x0, z + 0.1)], 0.0, 0.009, "f_gm", 0.0)
    B.done()
    for x in (5.0, 7.0, 9.0, 11.0):
        K.rb("Sleeper", x - 0.08, x + 0.08, 12.0, 12.08, 4.98, 5.42, 0.012, "f_wdk")
        K.sweep_tube("PipeStrap", [(x, 12.08, 5.12)] + [(x, 12.15 + 0.079 * _s(q), 5.2 - 0.079 * _c(q)) for q in [_pi * k / 6 for k in range(7)]] + [(x, 12.08, 5.28)], 0.007, "f_sd", 6)
    K.pipe("RoofPipe", [(12.0, 12.15, 5.2), (8.0, 12.15, 5.2), (4.4, 12.15, 5.2)], 0.07, "f_ru", t=0.008, sides=18)
    # the hatch: a curb across its end, the wall beside it capped
    K.rb("HatchCurb", LA[0], 1.81, 11.99, 12.14, S1, S1 + 0.14, 0.014, "f_cn")
    run("RailCap", WF("z", 1.95, 1), TW + 0.01, S1 + 0.03, [(0.035, 12.97), (0.035, 13.03), (0.02, 13.05), (-0.12, 13.05), (-0.135, 13.03), (-0.135, 12.97)], "f_li")
