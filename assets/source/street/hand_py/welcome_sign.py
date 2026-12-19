# welcome_sign: the town's welcome, put up by its clubs in better years. A fieldstone base and two
# fieldstone pillars under cast caps; the board between them in a white molded frame with a carved
# crest (a gilt plunger, crossed with nothing). Boards hung on chains under it count the people
# left. One pillar lost its ball finial and wears a traffic cone; ivy has the other. Two spun
# uplights on the cap: the left one still burns, the right one was knocked flat.
# Built 6.7 m wide (its width on the small map; BoardKit scales x), the board's face at z -0.30, the
# old collision. The light sits in the live bulb.
COLORS.update(roles({"ws_a": "stone", "ws_b": "stone_dk", "ws_c": "concrete_dk", "ws_d": "cardboard", "ws_mort": "concrete", "ws_cap": "concrete", "ws_white": "trim_white", "ws_wood": "wood", "ws_wood2": "wood_dk",
                     "ws_gold": "brass", "ws_grn": "green_deep", "ws_navy": "navy", "ws_red": "red_dk", "ws_iron": "iron", "ws_zinc": "steel_dk", "ws_ink": "black", "ws_paper": "paper", "ws_enam": "iron", "ws_refl": "white",
                     "ws_cone": "orange", "ws_lime": "white", "ws_vine": "wood_dk", "ws_rub": "rubber", "ws_sheet": "steel", "ws_bare": "caramel"}))
WX = 0.67       # the old sign was built 10 m wide


def ws_pillar(s):
    x, hx, hz = s * 4.6 * WX, 0.4 * WX, 0.4
    M = ("ws_a", "ws_b", "ws_a", "ws_c", "ws_a", "ws_d", "ws_b")
    rb("Pillar", x - hx + 0.065, x + hx - 0.065, 2.55, 7.46, -hz + 0.05, hz - 0.05, 0.0, "ws_mort")
    y0, y1 = 2.62, 7.4
    field_stones("PillarStone", x - hx + 0.035, x + hx - 0.035, y0, y1, lambda u, v, w: (u, v, -hz + 0.03 - w), 0.36, 11 + s, M)
    field_stones("PillarStone", -x - hx + 0.03, -x + hx - 0.03, y0, y1, lambda u, v, w: (-u, v, hz - 0.03 + w), 0.36, 21 + s, M)
    for q in (-1, 1):
        field_stones("PillarStone", -hz + 0.02, hz - 0.02, y0, y1, lambda u, v, w: (x + q * (hx - 0.03 + w), v, -q * u), 0.36, 39 + s + q * 3, M,
                     skip=(lambda u, v: 3.0 < v < 7.0 and abs(u) < 0.26) if q != s else None)
    # the cap: a cast slab with a cavetto under it and a low pyramid on top
    c = 0.55
    cx = c * WX
    rings = [[(x + a * (cx + e), y, b * (c + e)) for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for (y, e) in ((7.36, -0.13), (7.4, -0.125), (7.45, -0.1), (7.48, -0.05), (7.485, -0.012), (7.5, 0.0), (7.64, 0.0), (7.66, -0.015), (7.74, -0.2), (7.79, -0.24))]
    o = loft_rings("PillarCap", rings, "ws_cap", sharp=30)
    densify(o, 0.11)
    for v in o.data.vertices:
        p = b2g(v.co)
        if p.y > 7.47 and (abs(p.x - x) > cx - 0.04 or abs(p.z) > c - 0.04) and N3(p, 6, 5 + s) > 0.3:
            v.co = V3(Vector((x + (p.x - x) * 0.93, p.y - 0.012, p.z * 0.955)))
    paint_rules(o, [("dust", lambda p, n: N3(p, 3, 7) + 0.4 * N3(p, 8, 1) - 0.2 - 0.12 * (7.6 - p.y), ["ws_cap"]), ("moss", lambda p, n: N3(p, 3.2, 11) + 0.3 * N3(p, 9, 2) - 0.34 + 0.16 * n.y, ["ws_cap", "dust"])])


def ws_hang(x, y, w, h, tx, size, mk, ink, roll, seed, sub_=None, z=-0.64):
    """A hung board: planed, chipped, its letters painted on."""
    with sub((x, y, z), roll=roll):
        out = rrect(-w / 2, w / 2, -h / 2, h / 2, 0.03, 4)
        o = slab("HangBoard", out, lambda u, v, t: (-u, v, -t), -0.016, 0.016, mk)
        densify(o, 0.05)
        paint_rules(o, [("ws_bare", lambda p, n: 0.5 * N3(p, 5, seed) + 0.5 * N3((p.x * 2, p.y * 14, 0), 1.0, seed + 3) - 0.3 + 0.35 * max(0.0, 1 - (h / 2 - abs(p.y - y)) / 0.05), [mk])])
        text_mesh("HangText", tx, size, lambda u, v, t: (-u, v + (0.06 if sub_ else 0.0), -0.016 - t), 0.0065, ink, bold=0.02, res=4)
        if sub_:
            text_mesh("HangText", sub_, size * 0.5, lambda u, v, t: (-u, v - h * 0.27, -0.016 - t), 0.0065, ink, bold=0.01, res=3)


def ws_chain(a, b, mk="ws_zinc", L=0.05):
    a, b = Vector(a), Vector(b)
    n = max(2, round((b - a).length / (L * 0.76)))
    d = (b - a).normalized()
    u = d.cross(Vector((0, 0, 1)))
    u = (u if u.length > 0.1 else d.cross(Vector((1, 0, 0)))).normalized()
    w = d.cross(u)
    for i in range(n):
        c = a.lerp(b, (i + 0.5) / n)
        e = u if i % 2 else w
        sweep_tube("Chain", [tuple(c + d * (0.5 * L * math.sin(t) * (1.0)) + e * (0.3 * L * math.cos(t))) for t in [2 * math.pi * q / 10 for q in range(10)]], 0.0055, mk, 6, closed=True)


def welcome_sign():
    at()
    BX, BY0, BY1 = 4.1 * WX, 3.3, 6.7
    W, D = 5.0 * WX, 0.5
    FX = 4.2 * WX            # where the pillars' inner faces are
    FY0, FY1 = BY0 - 0.25, BY1 + 0.25
    ob("Board", (0.0, (BY0 + BY1) / 2, -0.275), (BX, (BY1 - BY0) / 2, 0.025), "board_white")
    # --- the base: mortar behind, fieldstones all round; the cap is cast in five lengths -----------------------------
    M = ("ws_a", "ws_b", "ws_a", "ws_c", "ws_b", "ws_a", "ws_d")
    rb("Base", -W + 0.03, W - 0.03, 0.0, 2.41, -D + 0.03, D - 0.03, 0.0, "ws_mort")
    field_stones("Base", -W + 0.036, W - 0.036, 0.0, 2.4, lambda u, v, w: (u, v, -D + 0.03 - w), 0.44, 3, M)
    field_stones("Base", -W + 0.036, W - 0.036, 0.0, 2.4, lambda u, v, w: (-u, v, D - 0.03 + w), 0.44, 5, M)
    for s in (-1, 1):
        field_stones("Base", -D + 0.02, D - 0.02, 0.0, 2.4, lambda u, v, w: (s * (W - 0.03 + w), v, -s * u), 0.42, 7 + s, M)
    n = 6
    CW = 5.1 * WX
    for k in range(n):
        x0, x1 = -CW + k * 2 * CW / n + 0.004, -CW + (k + 1) * 2 * CW / n - 0.004
        prof = [(-0.6, 2.42), (-0.585, 2.4), (0.585, 2.4), (0.6, 2.42), (0.6, 2.56), (0.575, 2.585), (0.3, 2.6), (-0.3, 2.6), (-0.575, 2.585), (-0.6, 2.56)]
        o = loft_rings("BaseCap", [[(x, y, z) for (z, y) in prof] for x in (x0, x1)], "ws_cap", sharp=30)
        densify(o, 0.11)
        for v in o.data.vertices:
            p = b2g(v.co)
            if abs(p.z) > 0.5 and p.y > 2.5 and N3(p, 5, 3) + (0.45 if k == 1 else 0) * max(0, 1 - min(p.x - x0, x1 - p.x) / 0.15) > 0.33:
                v.co = V3(Vector((p.x, p.y - 0.018, p.z * 0.95)))
        paint_rules(o, [("dust", lambda p, n_: N3(p, 2.6, 7) + 0.4 * N3(p, 8, 1) - 0.25, ["ws_cap"]), ("moss", lambda p, n_: N3(p, 2.2, 11) + 0.3 * N3(p, 9, 2) - 0.46 + 0.06 * n_.y, ["ws_cap", "dust"])])
    for s in (-1, 1):
        ws_pillar(s)
    # --- the frame: a stack of white moldings mitred round the board, peeling to the wood -------------------------------
    mold = [(0.0, -0.2), (0.0, -0.303), (0.012, -0.32), (0.035, -0.335), (0.06, -0.335), (0.072, -0.32), (0.1, -0.318), (0.12, -0.345), (0.155, -0.358), (0.19, -0.35), (0.208, -0.33), (0.215, -0.31), (0.235, -0.306), (0.25, -0.295), (0.25, 0.1), (0.04, 0.1)]
    rings = [[(sx * (BX + e), (BY1 if sy > 0 else BY0) + sy * e, z) for (e, z) in mold] for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    for r in rings:          # the sides run into the pillars
        for i, p in enumerate(r):
            r[i] = (max(-FX - 0.052, min(FX + 0.052, p[0])), p[1], p[2])
    o = weld(loft_rings("Frame", rings, "ws_white", cap=False, sharp=35))
    densify(o, 0.09)
    paint_rules(o, [("ws_bare", lambda p, n: 0.7 * N3(p, 3.2, 12) + 0.45 * N3((p.x * 3, p.y * 3, p.z * 12), 1.0, 5) - 0.25 + 0.35 * max(0.0, 1 - (p.y - FY0) / 0.35), ["ws_white"])])
    rb("Core", -BX - 0.06, BX + 0.06, BY0 - 0.06, BY1 + 0.06, -0.252, 0.0, 0.0, "ws_wood2")
    # --- the back: tongue and groove boards (two gone), studs, rails, braces to the cap ------------------------------------
    nb = 18
    for k in range(nb):
        y0 = BY0 - 0.04 + k * (BY1 - BY0 + 0.08) / nb
        if k in (5, 12):
            continue
        o = rb("BackBoard", -BX - 0.03, BX + 0.03, y0 + 0.003, y0 + (BY1 - BY0 + 0.08) / nb - 0.003, -0.01, 0.03 + 0.003 * (k % 2), 0.005, "ws_wood")
        densify(o, 0.34)
        paint_rules(o, [("ws_wood2", lambda p, n: N3((p.x * 0.8, p.y * 9, k), 1.0, 3) + 0.3 * N3(p, 6, 2) - 0.14, ["ws_wood"])])
    for x in (-2.3, -0.78, 0.78, 2.3):
        o = rb("Stud", x - 0.05, x + 0.05, FY0 + 0.2, FY1 - 0.02, 0.026, 0.15, 0.008, "ws_wood2")
    for y in (BY0 + 0.4, BY1 - 0.5):
        rb("Rail", -FX - 0.02, FX + 0.02, y - 0.06, y + 0.06, 0.142, 0.21, 0.008, "ws_wood2")
        for x in (-2.3, -0.78, 0.78, 2.3):
            if not (y > 5 and abs(x) > 2):
                hexbolt("RailBolt", (x, y, 0.21), (0, 0, 1), 0.016, "rust")
    for x in (-2.3, 2.3):
        tb("Brace", (x, BY1 - 0.5, 0.24), (x, 2.66, 0.5), 0.032, "ws_zinc", 18)
        rb("BraceFoot", x - 0.1, x + 0.1, 2.592, 2.625, 0.4, 0.58, 0.005, "ws_iron")
        rb("BraceHead", x - 0.06, x + 0.06, BY1 - 0.585, BY1 - 0.415, 0.205, 0.26, 0.006, "ws_iron")
        for dx in (-0.07, 0.07):
            hexbolt("FootBolt", (x + dx, 2.625, 0.49), (0, 1, 0), 0.012, "rust")
    # --- the crest: a carved shield on two scrolls, a gilt plunger on it, the year of founding -----------------------------------
    sh = []
    for i in range(45):
        t = i / 44
        a = t * 2 - 1
        sh.append((0.42 * a, FY1 + 0.6 + 0.075 * math.cos(a * math.pi * 1.0) * (1 - 0.3 * abs(a))))
    lo = [(0.42 * math.cos(u) ** 0.7, FY1 + 0.36 - 0.42 * math.sin(u)) for u in [math.pi / 2 * q / 14 for q in range(14)]]
    shape = sh[::-1] + [(-x, y) for (x, y) in lo] + [(0.0, FY1 - 0.06)] + lo[::-1]
    S_ = lambda k, c=(0.0, FY1 + 0.32): [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for (x, y) in shape]
    loft_rings("Crest", [[(x, y, z) for (x, y) in S_(k)] for (k, z) in ((0.98, -0.1), (1.0, -0.115), (1.0, -0.2), (0.97, -0.225), (0.9, -0.23), (0.875, -0.215), (0.85, -0.212))], "ws_gold", sharp=40)
    loft_rings("CrestField", [[(x, y, z) for (x, y) in S_(k)] for (k, z) in ((0.84, -0.19), (0.84, -0.2205))], "ws_navy", sharp=40)
    P = lambda prof, mk: revolve("CrestPlunger", prof, (0, FY1 + 0.22, -0.222), "y", mk, 26)
    P([(0.0, 0.0), (0.0, 0.1), (0.015, 0.112), (0.04, 0.11), (0.085, 0.085), (0.11, 0.05), (0.125, 0.03), (0.15, 0.028), (0.155, 0.0)], "ws_red")
    P([(0.14, 0.0), (0.14, 0.0165), (0.41, 0.0165), (0.425, 0.01), (0.43, 0.0)], "ws_gold")
    for s in (-1, 1):
        text_mesh("CrestText", ("87" if s < 0 else "18"), 0.1, lambda u, v, w: (s * 0.22 - u, FY1 + 0.36 + v, -0.2205 - w), 0.0065, "ws_gold", bold=0.03, res=4)
        pts = [(s * (0.4 + 0.0), FY1 + 0.16)] + [(s * (0.62 + r * math.cos(a)), FY1 + 0.125 + r * math.sin(a)) for (r, a) in [(0.14 - 0.0052 * q, math.radians(150 - 24 * q)) for q in range(22)]]
        sweep_tube("CrestScroll", smooth_path([(x, y, -0.16) for (x, y) in pts], 3), 0.03, "ws_white", 14, r1=0.016)
    # --- what is left of the population: boards hung one under the other ---------------------------------------------------------------
    for x in (-0.86, 0.86):       # iron arms over the cap's front edge to hang them from
        sweep_tube("HangArm", smooth_path([(x, 2.66, -0.3), (x, 2.665, -0.45), (x, 2.66, -0.59), (x, 2.635, -0.645), (x, 2.585, -0.648), (x, 2.565, -0.625), (x, 2.575, -0.612)], 4), 0.0115, "ws_iron", 12)
        rb("HangFoot", x - 0.03, x + 0.03, 2.594, 2.625, -0.36, -0.2, 0.004, "ws_iron")
        tb("HangPost", (x, 2.62, -0.3), (x, 2.668, -0.3), 0.014, "ws_iron", 14)
        hexbolt("HangBolt", (x, 2.625, -0.235), (0, 1, 0), 0.011, "rust")
    ws_hang(0.0, 2.1, 2.0, 0.44, "POPULATION", 0.24, "ws_white", "ws_grn", 0.0, 3)
    ws_hang(0.0, 1.62, 1.6, 0.34, "4,012", 0.22, "ws_white", "ws_ink", 0.0, 5)
    ws_hang(0.02, 1.2, 1.2, 0.32, "611", 0.21, "ws_white", "ws_ink", 1.5, 7)
    ws_hang(-0.06, 0.78, 0.9, 0.34, "ME", 0.22, "ws_wood", "ws_red", -9, 9)
    for (x, y, l, r) in ((0.0, 1.62, 0.66, 4), (0.02, 1.2, 0.4, -5)):       # struck out
        with sub((x, y, -0.657), roll=r):
            o = slab("Strike", [(-l, -0.02), (-l * 0.2, -0.027), (l, -0.014), (l * 1.02, 0.012), (0.1, 0.024), (-l, 0.016)], lambda u, v, w: (-u, v, -w), -0.002, 0.0135, "ws_red")
    for (a, b) in (((-0.86, 2.57, -0.632), (-0.86, 2.3, -0.64)), ((0.86, 2.57, -0.632), (0.86, 2.3, -0.64)), ((-0.7, 1.9, -0.64), (-0.7, 1.77, -0.64)), ((0.7, 1.9, -0.64), (0.7, 1.77, -0.64)),
                   ((-0.5, 1.47, -0.64), (-0.5, 1.34, -0.64)), ((0.5, 1.47, -0.64), (0.5, 1.365, -0.64)), ((-0.4, 1.06, -0.64), (-0.38, 0.88, -0.64))):
        ws_chain(a, b)
    ws_chain((0.4, 1.05, -0.64), (0.41, 0.86, -0.64))
    # --- the clubs that put it up: enamel roundels bolted to the base ----------------------------------------------------------------------
    for (x, y, m, t1, t2, ro) in ((-2.35, 1.5, "ws_navy", "LODGE", "OF MILD", 4), (-1.75, 0.95, "ws_red", "BINGO", "VETERANS", -7), (2.3, 1.45, "ws_grn", "SOCK", "SOCIETY", -5)):
        with sub((x, y, -0.5), roll=ro):
            revolve("Club", [(-0.03, 0.0), (-0.03, 0.215), (0.022, 0.215), (0.028, 0.21), (0.028, 0.0)], (0, 0, 0), "z", "ws_zinc", 44, deform=lambda p, i=0, k=0: (p[0], p[1], -p[2]))
            revolve("ClubFace", [(0.02, 0.0), (0.02, 0.203), (0.0345, 0.203), (0.0345, 0.0)], (0, 0, 0), "z", m, 44, deform=lambda p, i=0, k=0: (p[0], p[1], -p[2]))
            hoop("ClubRing", [(0.034, 0.165), (0.041, 0.165), (0.041, 0.178), (0.034, 0.178)], (0, 0, 0), "z", "ws_gold", 44, deform=lambda p, i=0, k=0: (p[0], p[1], -p[2]))
            text_mesh("ClubText", t1, 0.075, lambda u, v, w: (-u, v + 0.035, -0.0345 - w), 0.0065, "ws_paper", bold=0.03, res=3)
            text_mesh("ClubText", t2, 0.036, lambda u, v, w: (-u, v - 0.055, -0.0345 - w), 0.0065, "ws_gold", bold=0.02, res=3)
            for q in (-1, 1):
                tb("ClubBolt", (q * 0.19, 0, -0.03), (q * 0.19, 0, -0.045), 0.009, "rust", 10)
    with sub((1.72, 0.9, -0.5), roll=20):            # one club left, its bolt holes stayed
        revolve("ClubGhost", [(-0.028, 0.0), (-0.028, 0.2), (0.008, 0.2), (0.012, 0.19), (0.012, 0.0)], (0, 0, 0), "z", "ws_mort", 40, deform=lambda p, i=0, k=0: (p[0], p[1], -p[2]))
        for q in (-1, 1):
            tb("ClubBolt", (q * 0.15, 0, -0.005), (q * 0.15, 0, -0.026), 0.009, "rust", 10)
    # --- finials: a ball on one pillar; the other lost his and somebody gave it a cone ----------------------------------------------------------
    X = 4.6 * WX
    revolve("Finial", [(7.76, 0.0), (7.76, 0.1), (7.81, 0.1), (7.82, 0.075), (7.84, 0.07), (7.855, 0.085), (7.87, 0.115), (7.9, 0.142), (7.94, 0.152), (7.98, 0.142), (8.02, 0.112), (8.045, 0.07), (8.055, 0.0)], (-X, 0, 0), "y", "ws_cap", 30)
    rb("ConeFoot", X - 0.17, X + 0.17, 7.788, 7.815, -0.17, 0.17, 0.01, "ws_cone")
    with sub((X, 7.81, 0), pitch=4, roll=3):
        hoop("Cone", [(-0.006, 0.135), (0.02, 0.128), (0.105, 0.0995), (0.265, 0.045), (0.272, 0.04), (0.272, 0.032), (0.26, 0.03), (0.0, 0.115)], (0, 0, 0), "y", "ws_cone", 32)
        hoop("ConeBand", [(0.1, 0.095), (0.1, 0.1075), (0.185, 0.0785), (0.185, 0.066)], (0, 0, 0), "y", "ws_lime", 32)
    # --- the uplights: one lit, aimed at the middle of the board; one knocked over, cord pulled out -----------------------------------------------
    c, aim = Vector((1.45, 2.78, -0.5)), None
    aim = Vector((-0.12, 0.95, 0.12)).normalized()
    flood_shade("Uplight", tuple(c), tuple(aim), "ws_enam", "ws_refl", "flood", r=0.11)
    tb("UplightFoot", (1.45, 2.59, -0.5), (1.45, 2.618, -0.5), 0.07, "ws_iron", 24)
    tb("UplightStem", (1.45, 2.61, -0.5), tuple(c - aim * 0.12), 0.018, "ws_iron", 14)
    sweep_tube("Cord", smooth_path([tuple(c - aim * 0.13 + Vector((0.0, 0, 0.01))), (1.48, 2.63, -0.44), (1.56, 2.609, -0.36), (1.9, 2.609, -0.28), (2.2, 2.609, -0.05), (2.3, 2.609, 0.2), (2.45, 2.609, 0.36), (2.6, 2.609, 0.4)], 4), 0.008, "ws_rub", 8)
    c2, aim2 = Vector((-1.7, 2.715, -0.44)), Vector((-0.85, -0.12, -0.4)).normalized()
    o, _ = flood_shade("Uplight", tuple(c2), tuple(aim2), "ws_enam", "ws_refl", "flood", dead=True, r=0.11)
    rust_on(o, "ws_enam", 5, 0.2, k=9, L=0.03)
    tb("UplightFoot", (-1.45, 2.59, -0.5), (-1.45, 2.618, -0.5), 0.07, "ws_iron", 24)
    tb("UplightStem", (-1.45, 2.61, -0.5), (-1.452, 2.665, -0.497), 0.018, "rust", 14)
    sweep_tube("Cord", smooth_path([tuple(c2 - aim2 * 0.12), tuple(c2 - aim2 * 0.2 + Vector((0, -0.03, 0.02))), (-1.35, 2.612, -0.3), (-1.2, 2.609, -0.15), (-1.0, 2.609, -0.2), (-0.98, 2.609, -0.3)], 4), 0.008, "ws_rub", 8)
    rb("JunctionBox", 2.56, 2.84, 2.59, 2.86, 0.3, 0.46, 0.012, "ws_zinc")
    rb("JunctionLid", 2.58, 2.82, 2.61, 2.84, 0.456, 0.4685, 0.005, "ws_iron")
    # --- ivy up the left pillar from the ground, its stems on the stones ------------------------------------------------------------------------------
    for (k, (x0, sw, top, ph)) in enumerate(((-3.0, 0.1, 6.9, 0.0), (-3.15, 0.07, 5.3, 1.6), (-2.88, 0.12, 4.4, 3.0))):
        path = []
        for q in range(int(top / 0.22)):
            y = q * 0.22
            z = -0.515 if y < 2.38 else (-0.612 if y < 2.6 else -0.408)
            path.append((x0 + sw * math.sin(y * 1.7 + ph) + 0.03 * N3((y * 2, k, 0), 1.0, 3), y, z))
        sweep_tube("Vine", smooth_path(path, 2), 0.017, "ws_vine", 8, r1=0.005)
        for q, p in enumerate(path):
            if q < 2:
                continue
            for j in range(3):
                a = N3((q, j, k), 1.31, 4) * 5
                g = 0.07 + 0.045 * abs(N3((q, j, k), 1.7, 8)) * 2
                cc = Vector(p) + Vector((0.17 * math.sin(a * 2.3 + j * 2.1), 0.1 * math.cos(a * 3.1 + j), -0.01 - 0.0085 * j - 0.0065 * (q % 2) - 0.002 * k))
                cc.x = max(-3.32, min(-2.86 if p[1] > 2.6 else 9, cc.x))
                th = a * 1.7
                lf = [(0.0, -0.9), (0.45, -0.75), (0.95, -0.25), (0.5, 0.05), (0.55, 0.5), (0.0, 1.05), (-0.55, 0.5), (-0.5, 0.05), (-0.95, -0.25), (-0.45, -0.75)]
                R_ = lambda u, v: (u * math.cos(th) - v * math.sin(th), u * math.sin(th) + v * math.cos(th))
                ring = [tuple(cc + Vector((g * R_(u, v)[0], g * R_(u, v)[1], 0.018 * (abs(u) * 1.2 + max(0, v)) ))) for (u, v) in lf]
                bm = bmesh.new()
                vs = [bm.verts.new(V3(p_)) for p_ in ring]
                m = bm.verts.new(V3(tuple(cc + Vector((0, 0, -0.012)))))
                for e in range(len(vs)):
                    bm.faces.new((vs[e], vs[(e + 1) % len(vs)], m))
                bm.normal_update()
                if b2g(bm.faces[:][0].normal).z > 0:
                    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
                thicken(obj_from("Ivy", bm, [("leaf", "leaf", "leaf_lt", "moss")[(q + j) % 4]], sharp=70), 0.004)
    # --- a bed gone wild along the foot ------------------------------------------------------------------------------------------------------------
    for k in range(13):
        x = -2.4 + 0.46 * k + 0.12 * math.sin(k * 2.2)
        weeds((x, 0.0, -0.56), 8, 0.2 + 0.14 * abs(N3((k, 3, 0), 1.7, 5)) * 2, 80 + k)
        if k % 3 != 2:
            h = 0.3 + 0.05 * (k % 4)
            xx = x + 0.12
            sweep_tube("Stem", [(xx, 0.0, -0.57), (xx + 0.015, h * 0.6, -0.575), (xx + 0.02, h, -0.57)], 0.006, "moss", 6)
            mk = ("ws_red", "amber", "white", "orange")[k % 4]
            for q in range(7):
                a = 2 * math.pi * q / 7
                with sub((xx + 0.02 + 0.033 * math.cos(a), h + 0.004, -0.57 + 0.033 * math.sin(a)), yaw=-math.degrees(a), roll=18):
                    revolve("Petal", [(-0.006, 0.0), (0.0, 0.8), (0.006, 0.0)], (0, 0, 0), "y", mk, 8, deform=lambda p, i=0, j=0: (p[0] * 0.033, p[1], p[2] * 0.02))
            revolve("FlowerEye", [(-0.008, 0.0), (-0.004, 0.017), (0.01, 0.014), (0.015, 0.0)], (xx + 0.02, h + 0.006, -0.57), "y", "ws_gold", 12)
    for k, x in enumerate((-3.0, -2.0, -0.9, 0.4, 1.5, 2.7)):
        weeds((x, 0.0, 0.54), 8, 0.24 + 0.05 * (k % 3), 120 + k)
    pigeon((0.9, FY1 + 0.002, -0.15), 30)
    blot("Lime", (0.82, FY1 + 0.0, -0.2), 0.03, 0.025, 5, "ws_lime", 0.0075, 0.5, 18)
    parts = [box_pts(-W, W, 0.0, 2.4, -0.5, 0.5), box_pts(-CW, CW, 2.4, 2.6, -0.6, 0.6), box_pts(-4.6 * WX, 4.6 * WX, 3.0, 7.0, -0.25, 0.25)]
    for s in (-1, 1):
        a, b = sorted((s * 4.2 * WX, s * 5.0 * WX))
        parts.append(box_pts(a, b, 0.0, 7.4, -0.4, 0.4))
        a, b = sorted((s * 4.05 * WX, s * 5.15 * WX))
        parts.append(box_pts(a, b, 7.4, 7.7, -0.55, 0.55))
    col_parts(parts)
