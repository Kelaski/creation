# utility_pole: an old creosoted pole behind the back lots, split by the sun, its crossarm off level,
# the transformer blown open and scorched, the lines down. Somebody's sneakers still hang from the
# phone arm and a kite never came back. 7.63 m; only the pole is solid (the old collision).
COLORS.update(roles({"up_wood": "wood_dk", "up_gray": "stone_dk", "up_tar": "black", "up_new": "cardboard", "up_iron": "iron", "up_zinc": "steel_dk", "up_can": "steel", "up_soot": "black", "up_glass": "patina",
                     "up_cer": "brick_dk", "up_cer_hi": "maroon", "up_cop": "copper", "up_wire": "rubber", "up_yel": "amber", "up_paper": "paper", "up_ink": "black", "up_red": "red_dk", "up_soil": "soil",
                     "up_blue": "navy", "up_sole": "white", "up_kite": "orange", "up_twig": "wood"}))
UP_H = 7.6


def up_r(y):
    """The pole's radius: butt flare, long taper."""
    return 0.148 - 0.048 * (y / UP_H) + 0.014 * math.exp(-y / 0.25)


def up_wire(base, pts, r, mk, sides=6, n=5):
    """A wire through points, as a smooth curve."""
    q = [Vector(p) for p in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * q[i]) + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3)))
    return sweep_tube(base, out + [tuple(q[-2])], r, mk, sides)


def up_timber(base, x0, x1, y0, y1, z0, z1, seed):
    """A squared timber along x, its edges worn, its ends split."""
    rings = []
    n = 12
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        e = min(i, n - i)
        c = 0.006 if e == 0 else 0.0
        ring = []
        for (j, (y, z)) in enumerate(rrect(y0 + c, y1 - c, z0 + c, z1 - c, 0.014, 3)):
            xx = x + (0.018 * math.sin(j * 2.3 + seed) * (1 if i else -1) if e == 0 else 0)
            ring.append((xx, y + 0.004 * N3((x, y * 4, z * 4), 5, seed), z + 0.004 * N3((x, y * 4, z * 4), 5, seed + 3)))
        rings.append(ring)
    o = loft_rings(base, rings, "up_wood", sharp=45)
    densify(o, 0.1)
    paint_rules(o, [("up_gray", lambda p, n: 0.5 * n.y + N3((p.x * 1.2, p.y * 12, p.z * 12), 1.0, seed) - 0.28, ["up_wood"])])
    return o


def up_insulator(x, y, z, broken=False):
    tb("Pin", (x, y - 0.02, z), (x, y + 0.075, z), 0.011, "rust", 10)
    prof = [(0.05, 0.0), (0.05, 0.032), (0.04, 0.052), (0.047, 0.056), (0.066, 0.052), (0.078, 0.04), (0.084, 0.036), (0.1, 0.04), (0.112, 0.038), (0.122, 0.027), (0.13, 0.026), (0.138, 0.033), (0.152, 0.031), (0.163, 0.018), (0.166, 0.0)]
    if broken:
        prof = prof[:7] + [(0.098, 0.026), (0.09, 0.012), (0.103, 0.0)]
    revolve("Insulator", [(a, b) for (a, b) in prof], (x, y, z), "y", "up_glass", 20, deform=(lambda p, i, k: (p[0], p[1] + (0.02 * math.sin(i * 1.9) if k > 6 and p[0] ** 2 else 0), p[2])) if broken else None)
    if not broken:
        hoop("Tie", [(0.122, 0.024), (0.122, 0.031), (0.131, 0.031), (0.131, 0.024)], (x, y, z), "y", "up_cop", 20)


def utility_pole():
    at()
    # --- the pole: one trunk with its grain twisting up it, deep checks cut into it, tar at the butt ------------
    N = 36
    CHK = [(0.55, 0.4, 2.1, 0.03), (2.4, 2.4, 4.6, 0.026), (3.9, 1.1, 3.0, 0.022), (5.2, 4.3, 6.7, 0.024), (1.3, 5.2, 7.2, 0.02), (4.5, 0.0, 0.9, 0.025)]   # angle, from, to, depth
    ys = sorted(set([0.0, 0.05, 0.12, 0.22] + [0.35 + 0.145 * i for i in range(51)] + [7.6]))
    rings = []
    for y in ys:
        ring = []
        for i in range(N):
            a = 2 * math.pi * i / N
            g = 0.0025 * math.sin(a * 13 + y * 0.9) + 0.006 * N3((math.cos(a) * 1.5, y * 0.5, math.sin(a) * 1.5), 1.0, 4)
            for (ca, y0, y1, d) in CHK:
                if y0 < y < y1:
                    da = abs((a - ca - 0.1 * (y - y0) + math.pi) % (2 * math.pi) - math.pi)
                    if da < 0.11:
                        g -= d * (1 - da / 0.11) * math.sin(math.pi * (y - y0) / (y1 - y0)) ** 0.5
            r = min(0.1495, up_r(y) + g)
            ring.append((r * math.cos(a), y, r * math.sin(a)))
        rings.append(ring)
    # the top is cut to a low roof so water runs off, and has rotted hollow on one side
    rings.append([(p[0] * 0.86, 7.612 + 0.005 * math.sin(i * 1.7), p[2] * 0.86) for i, p in enumerate(rings[-1])])
    rings.append([(p[0] * 0.3, 7.628, p[2] * 0.3) for i, p in enumerate(rings[-2])])
    o = loft_rings("Pole", rings, "up_wood", sharp=38)
    deep = lambda p: max([1 - abs((math.atan2(p.z, p.x) - ca - 0.1 * (p.y - y0) + math.pi) % (2 * math.pi) - math.pi) / 0.075 if y0 + 0.1 < p.y < y1 - 0.1 else -1 for (ca, y0, y1, d) in CHK])
    paint_rules(o, [("up_gray", lambda p, n: N3((p.x * 11, p.y * 0.5, p.z * 11), 1.0, 2) - 0.2 + 0.04 * (p.y - 3), ["up_wood"]),
                    ("up_tar", lambda p, n: max(0.62 + 0.5 * N3((p.x * 6, p.y * 1.2, p.z * 6), 1.0, 9) - p.y, 0.0 + deep(p)), ["up_wood", "up_gray"])])
    mound = lambda p, i, k: (p[0] * (1 + 0.2 * N3(p, 3.5, 3)), p[1] * (1 + 0.5 * N3(p, 6, 4)), p[2] * (1 + 0.2 * N3(p, 3.5, 3)))
    revolve("Mound", [(0.0, 0.0), (0.0, 0.5), (0.025, 0.44), (0.07, 0.32), (0.115, 0.2), (0.13, 0.1), (0.13, 0.0)], (0, 0, 0), "y", "up_soil", 32, deform=mound)
    # --- a dented tin collar against climbers, its sheet lapped and nailed ---------------------------------------
    hoop("TinCollar", [(2.5, up_r(2.5) - 0.01)] + [(2.5 + 0.075 * k, up_r(2.5) + 0.009 + (0.004 if k in (0, 8) else 0)) for k in range(9)] + [(3.1, up_r(3.1) - 0.01)], (0, 0, 0), "y", "up_zinc", 36,
         deform=lambda p, i, k: (p[0] * (1 - 0.025 * max(0, N3(p, 7, 5))), p[1], p[2] * (1 - 0.025 * max(0, N3(p, 7, 5)))))
    for k in range(7):
        a = k * 0.9 + 0.2
        for y in (2.53, 3.07):
            r = up_r(y) + 0.007
            tb("CollarNail", (r * math.cos(a), y, r * math.sin(a)), ((r + 0.009) * math.cos(a), y, (r + 0.009) * math.sin(a)), 0.008, "rust", 8)
    # --- the crossarm, off level where a bolt pulled, on its flat braces -----------------------------------------
    with sub((0.0, 6.9, 0.0), roll=4.0):
        up_timber("Crossarm", -1.15, 1.15, -0.062, 0.062, -0.2, -0.092, 3)
        for sx in (-1, 1):
            a, b = Vector((sx * 0.68, -0.02, -0.209)), Vector((sx * 0.012, -0.58, -0.125 - (0.008 if sx > 0 else 0)))
            d = (b - a).normalized()
            e = d.cross(Vector((0, 0, 1))).normalized()
            loft_rings("ArmBrace", [[tuple(p + e * u + Vector((0, 0, w))) for (u, w) in rrect(-0.017, 0.017, -0.004, 0.004, 0.003, 2)] for p in [a - d * 0.03, a + d * 0.05, a.lerp(b, 0.5) + Vector((0, 0, 0.012)), b, b + d * 0.03]], "up_zinc")
            tb("BraceBolt", tuple(a + Vector((0, 0, -0.018))), tuple(a + Vector((0, 0, 0.13))), 0.012, "rust", 6)
            tb("BraceNut", tuple(a + Vector((0, 0, -0.013))), tuple(a + Vector((0, 0, 0.0))), 0.02, "rust", 6)
        tb("BraceLag", (0.0, -0.58, -0.152), (0.0, -0.58, -0.06), 0.014, "rust", 6)
        for (x, brk) in ((-1.0, False), (-0.45, True), (0.45, False), (1.0, False)):
            up_insulator(x, 0.06, -0.146, brk)
        tb("ArmBolt", (0.0, 0.0, -0.225), (0.0, 0.0, 0.14), 0.014, "rust", 12)
        for (z, s) in ((-0.206, 1), (0.104, -1)):
            rb("ArmWasher", -0.035, 0.035, -0.035, 0.035, z - 0.003, z + 0.006, 0.002, "up_zinc")
            tb("ArmNut", (0, 0, z - 0.016 * s + 0.003), (0, 0, z + (0.0 if s > 0 else 0.0032)), 0.022, "rust", 6)
    # --- the phone arm, its wooden pegs and little glass caps, two gone -------------------------------------------
    up_timber("PhoneArm", -0.6, 0.6, 5.86, 5.945, -0.195, -0.11, 8)
    tb("ArmBolt", (0.0, 5.9, -0.212), (0.0, 5.9, 0.13), 0.011, "rust", 12)
    tb("ArmNut", (0.0, 5.9, -0.21), (0.0, 5.9, -0.192), 0.02, "rust", 6)
    for k in range(6):
        x = -0.5 + k * 0.2
        tb("Peg", (x, 5.93, -0.152), (x, 6.0, -0.152), 0.013, "up_new", 10)
        if k not in (1, 4):
            revolve("Knob", [(0.0, 0.0), (0.0, 0.028), (0.012, 0.03), (0.02, 0.023), (0.028, 0.023), (0.036, 0.027), (0.052, 0.022), (0.06, 0.0)], (x, 5.985, -0.152), "y", "up_glass", 16)
    # --- the transformer: a can on two brackets, blown out at the front seam, its lid lifted, soot up the pole -----
    cx, R = 0.43, 0.235
    for y in (4.82, 5.3):
        hoop("CanBand", [(y - 0.022, up_r(y) - 0.006), (y - 0.022, up_r(y) + 0.009), (y + 0.022, up_r(y) + 0.009), (y + 0.022, up_r(y) - 0.006)], (0, 0, 0), "y", "up_iron", 28)
        rb("CanBracket", 0.1, cx - R + 0.02, y - 0.04, y + 0.04, -0.05, 0.05, 0.008, "up_iron")
    BL = (-1.9, 5.12)     # where it burst: angle, height

    def bulge(p, i, k):
        x, y, z = p[0] - cx, p[1], p[2]
        a = math.atan2(z, x)
        da = (a - BL[0] + math.pi) % (2 * math.pi) - math.pi
        q = math.exp(-(da / 0.5) ** 2 - ((y - BL[1]) / 0.2) ** 2)
        f = 1 + 0.13 * q + 0.01 * N3((x, y, z), 6, 2)
        return (cx + x * f, y, z * f)
    rows = [4.57, 4.6] + [4.64 + 0.07 * i for i in range(13)] + [5.5]
    S_ = 48
    ring = lambda y, r: [bulge((cx + r * math.cos(2 * math.pi * i / S_), y, r * math.sin(2 * math.pi * i / S_)), i, 0) for i in range(S_)]
    bm = skin([ring(4.57, R - 0.05), ring(4.58, R - 0.02)] + [ring(y, R) for y in rows[1:]], cap0=True)

    def tear(p, n=None):      # a ragged star-shaped mouth
        a = (math.atan2(p.z, p.x - cx) - BL[0] + math.pi) % (2 * math.pi) - math.pi
        u, v = a * R, p.y - BL[1]
        t = math.atan2(v, u)
        return 0.075 * (1 + 0.45 * math.sin(t * 5 + 0.6) + 0.25 * math.sin(t * 9)) + 0.07 * abs(math.sin(t)) - math.hypot(u, v)
    opening(bm, lambda p: -tear(p), lambda f: abs(f.normal.z) < 0.5)
    o = shell("TransformerCan", bm, "up_can", inner="up_soot", t=0.012, rim="rust")
    densify(o, 0.07)
    paint_rules(o, [("stain", lambda p, n: N3(p, 5, 3) + 0.4 * N3(p, 13, 3) - 0.24 + 0.3 * max(0, 4.75 - p.y), ["up_can"]), ("rust", lambda p, n: N3(p, 5, 3) + 0.4 * N3(p, 13, 3) - 0.36 + 0.5 * max(0, 4.75 - p.y), ["up_can", "stain"]),
                    ("up_soot", lambda p, n: tear(p) + 0.1 + 0.16 * max(0.0, min(1.0, (p.y - BL[1]) * 3)) + 0.07 * N3(p, 8, 1), ["up_can", "stain", "rust"])])
    tb("CanCore", (cx, 4.577, 0), (cx, 5.3, 0), 0.12, "up_iron", 20)     # the windings inside
    for k in range(7):
        hoop("Winding", [(4.75 + 0.07 * k, 0.117), (4.75 + 0.07 * k, 0.142), (4.8 + 0.07 * k, 0.142), (4.8 + 0.07 * k, 0.117)], (cx, 0, 0), "y", "up_cop", 24)
    rim_ = [(0.0, 0.0), (0.0, R - 0.02), (-0.012, R - 0.004), (-0.026, R + 0.012), (0.006, R + 0.017), (0.018, R + 0.005), (0.04, R - 0.06), (0.058, R - 0.14), (0.062, 0.0)]
    with sub((cx - R * 0.95, 5.502, 0.0), roll=9.0):     # the lid, popped off its clamps and leaning back
        o = revolve("CanLid", rim_, (R * 0.95, 0.0, 0.0), "y", "up_can", 40)
        rust_on(o, "up_can", 9, 0.22, k=7, L=0.07)
        for (sz, hgt) in ((-1, 0.2), (1, 0.2)):
            p = [(0.04, 0.0), (0.04, 0.045), (0.06, 0.045)]
            for j in range(3):
                p += [(0.075 + 0.04 * j, 0.03), (0.085 + 0.04 * j, 0.05 - 0.004 * j), (0.094 + 0.04 * j, 0.049 - 0.004 * j), (0.1 + 0.04 * j, 0.028)]
            p += [(0.2, 0.024), (0.215, 0.018), (0.218, 0.0)]
            revolve("Bushing", p, (R * 0.95, 0.0, sz * 0.1), "y", "up_cer", 20)
            tb("Terminal", (R * 0.95, 0.21, sz * 0.1), (R * 0.95, 0.24, sz * 0.1), 0.009, "up_cop", 10)
    for k in range(6):      # cooling ribs down the far side, away from the burst
        a = math.radians(-28 + k * 22)
        c_, s_ = math.cos(a), math.sin(a)
        slab("CanFin", rrect(R - 0.006, R + 0.035, 4.74, 5.36, 0.016, 4), lambda u, v, w: (cx + c_ * u - s_ * w, v, s_ * u + c_ * w), -0.004, 0.004, "up_can")
    pl = lambda u, v, w: (cx + (R + 0.001 + w) * math.sin(u / R - 0.02), 4.75 + v, -(R + 0.001 + w) * math.cos(u / R - 0.02))
    with world():
        lay(slab("CanPlate", rrect(-0.085, 0.085, -0.055, 0.055, 0.008, 3), lambda u, v, w: (u, v, w), -0.004, 0.008, "up_yel"), lambda u, v, w: pl(-u, v, w), 0.03)
    text_on("CanText", "7200 V", 0.04, lambda u, v, w: pl(-u, v + 0.014, w + 0.0077), 0.004, "up_ink", bold=0.02, L=0.03)
    text_on("CanText", "OUCH", 0.034, lambda u, v, w: pl(-u, v - 0.029, w + 0.0077), 0.004, "up_red", bold=0.02, L=0.03)
    up_wire("CanLead", [(0.46, 5.73, 0.1), (0.5, 5.86, 0.1), (0.36, 6.2, 0.06), (0.12, 6.55, 0.02), (0.1, 6.8, 0.02), (0.07, 6.83, -0.02)], 0.007, "up_wire")
    up_wire("CanLead", [(0.46, 5.73, -0.1), (0.52, 5.85, -0.12), (0.62, 5.66, -0.2), (0.66, 5.2, -0.27), (0.6, 4.66, -0.3), (0.63, 4.42, -0.27)], 0.007, "up_wire")
    # --- down the pole: the ground wire under its wood strip, steps, plate, notices, a fuse box ---------------------
    up_wire("GroundWire", [(0.0, 0.08, up_r(0.1) + 0.004)] + [(0.004 * math.sin(y * 3), y, up_r(y) + 0.003) for y in (0.8, 1.6, 2.4)], 0.006, "up_cop")
    up_wire("GroundWire", [(0.004 * math.sin(y * 3), y, up_r(y) + 0.003) for y in (3.12, 3.8, 4.6, 5.4, 6.2, 6.8)], 0.006, "up_cop")
    for k in range(13):
        y = 0.4 + k * 0.48
        if not 2.4 < y < 3.2:
            rb("Staple", -0.013, 0.013, y - 0.004, y + 0.004, up_r(y) - 0.004, up_r(y) + 0.012, 0.002, "rust")
    for k in range(8):
        s = -1 if k % 2 else 1
        y = 3.3 + k * 0.4
        r = up_r(y)
        if k == 3:
            tb("StepStub", (s * (r - 0.02), y, 0.03), (s * (r + 0.02), y, 0.03), 0.009, "rust", 10)
            continue
        sweep_tube("Step", [(s * (r - 0.03), y, 0.03), (s * (r + 0.105), y + 0.004, 0.034), (s * (r + 0.124), y + 0.01, 0.036), (s * (r + 0.13), y + 0.04, 0.036)], 0.0085, "up_zinc" if k % 3 else "rust", 10)
    wr = lambda y0, a0: (lambda u, v, w: ((up_r(y0 + v) + w) * -math.sin(u / 0.13 + a0), y0 + v, -(up_r(y0 + v) + w) * math.cos(u / 0.13 + a0)))
    f = wr(2.0, 0.0)
    with world():
        lay(slab("PolePlate", rrect(-0.055, 0.055, -0.1, 0.1, 0.01, 4), lambda u, v, w: (u, v, w), -0.006, 0.0105, "up_yel"), f, 0.02)
    for (t, v) in (("P", 0.066), ("2", 0.026), ("0", -0.017), ("9", -0.06)):
        text_on("PlateText", t, 0.042, lambda a, b, w, v=v: f(a, b + v, w + 0.0102), 0.004, "up_ink", bold=0.03, L=0.02)
    f2 = wr(1.5, 0.12)
    with world():
        lay(slab("Notice", [(-0.12, -0.15), (0.05, -0.15), (0.075, -0.1), (0.12, -0.085), (0.12, 0.15), (-0.12, 0.15)], lambda u, v, w: (u, v, w), -0.004, 0.0095, "up_paper"), f2, 0.02)
        for (u, v) in ((-0.1, 0.13), (0.1, 0.13), (-0.1, -0.13)):
            lay(slab("Tack", [(u + 0.008 * math.cos(q * math.pi / 5), v + 0.008 * math.sin(q * math.pi / 5)) for q in range(10)], lambda a, b, w: (a, b, w), 0.0, 0.0135, "up_red"), f2, 0.02)
    for (t, v, sz, mk) in (("YARD SALE", 0.085, 0.03, "up_red"), ("EVERYTHING", 0.035, 0.026, "up_ink"), ("MUST GO", -0.002, 0.026, "up_ink"), ("(SO MUST WE)", -0.045, 0.019, "up_ink")):
        text_on("NoticeText", t, sz, lambda a, b, w, v=v: f2(a, b + v, w + 0.0092), 0.004, mk, bold=0.015, L=0.02)
    f3 = wr(1.27, -1.2)
    with world():      # what the older notices left: corners under staples
        for (u, v, s) in ((0.0, 0.0, 1), (0.09, 0.02, -1), (0.03, 0.32, 1)):
            tri = [(u, v), (u + 0.05, v + 0.008), (u + 0.012, v + 0.045)]
            lay(slab("Scrap", tri, lambda a, b, w: (a, b, w), -0.004, 0.009, "up_paper" if s > 0 else "up_yel"), f3, 0.02)
    # --- the lines: snapped. Curls hang from the insulators, one runs to the ground and lies there in a loop -----------
    arm = lambda x: (x * 0.9976 + 0.0, 6.9 + 0.06 + 0.127 + x * 0.0698, -0.146 - 0.03)
    up_wire("Line", [arm(-1.0), (-1.08, 6.8, -0.26), (-1.14, 6.4, -0.22), (-1.06, 6.12, -0.13), (-0.99, 6.2, -0.1), (-1.04, 6.3, -0.15)], 0.009, "up_wire")
    up_wire("Line", [arm(0.45), (0.52, 6.75, -0.28), (0.5, 6.35, -0.33), (0.58, 6.18, -0.38), (0.63, 6.26, -0.4)], 0.009, "up_wire")
    up_wire("Line", [arm(1.0), (1.12, 6.6, -0.3), (1.17, 5.2, -0.38), (1.2, 3.4, -0.44), (1.22, 1.6, -0.5), (1.26, 0.4, -0.56), (1.36, 0.05, -0.64), (1.6, 0.012, -0.72), (1.84, 0.012, -0.6), (1.84, 0.012, -0.36), (1.6, 0.014, -0.3), (1.46, 0.03, -0.46), (1.6, 0.034, -0.64), (1.78, 0.014, -0.86), (1.7, 0.012, -1.05)], 0.009, "up_wire")
    for k in range(4):
        tb("Strand", (1.7, 0.013, -1.045), (1.7 - 0.02 + 0.012 * k, 0.012 + 0.008 * k, -1.085 - 0.004 * k), 0.0025, "up_cop", 5)
    # --- the guy wire in its yellow guard ------------------------------------------------------------------------------
    g0, g1 = Vector((0.0, 6.3, 0.135)), Vector((0.0, 0.16, 2.33))
    sweep_tube("GuyWire", [tuple(g0), tuple(g1)], 0.007, "up_zinc", 8)
    hoop("GuyBand", [(6.28, up_r(6.3) - 0.005), (6.28, up_r(6.3) + 0.008), (6.33, up_r(6.3) + 0.008), (6.33, up_r(6.3) - 0.005)], (0, 0, 0), "y", "up_iron", 24)
    rb("GuyEye", -0.012, 0.012, 6.28, 6.33, up_r(6.3), up_r(6.3) + 0.055, 0.004, "up_iron")
    p_ = lambda t: tuple(g0.lerp(g1, t))
    pipe("GuyGuard", [p_(0.66), p_(0.8), tuple(Vector(p_(0.87)) + Vector((0.02, 0, 0))), p_(0.965)], 0.032, "up_yel", t=0.006, depth=0.05, sides=16, start=True, inner="up_ink")
    tb("GuyClamp", p_(0.972), p_(0.985), 0.017, "rust", 8)
    tb("Anchor", (0.0, 0.2, 2.32), (0.0, -0.02, 2.4), 0.013, "rust", 10)
    sweep_tube("AnchorEye", [(0.0, 0.19 + 0.028 * math.cos(q * math.pi / 5), 2.324 + 0.028 * math.sin(q * math.pi / 5)) for q in range(10)], 0.008, "rust", 8, closed=True)
    # --- sneakers over the phone arm, tied by their laces ---------------------------------------------------------------
    for (s, drop, yw) in ((-1, 0.36, 25), (1, 0.5, -35)):
        zz = -0.15 + s * 0.062
        top = (-0.33, 5.93 - drop, zz + s * 0.035)
        up_wire("Lace", [(-0.33, 5.951, -0.152), (-0.33, 5.945, zz + s * -0.012), (-0.33, 5.9, zz + s * 0.0), top], 0.0045, "up_sole", 5, 3)
        with sub(top, yaw=yw, pitch=-72):
            sec = [(-0.15, 0.034, 0.02), (-0.135, 0.046, 0.045), (-0.08, 0.05, 0.062), (-0.02, 0.045, 0.085), (0.03, 0.042, 0.115), (0.08, 0.043, 0.125), (0.11, 0.038, 0.118), (0.122, 0.026, 0.1)]
            loft_rings("Sneaker", [[(u, -0.1 + v, z) for (u, v) in rrect(-w, w, 0.0, h, min(w, h) * 0.45, 4)] for (z, w, h) in sec], "up_red" if s < 0 else "up_red")
            loft_rings("Sole", [[(u, -0.1 + v, z) for (u, v) in rrect(-w - 0.005, w + 0.005, -0.016, 0.016, 0.006, 2)] for (z, w, h) in [(-0.158, 0.03, 0)] + sec + [(0.129, 0.026, 0)]], "up_sole")
            tb("SneakerMouth", (0, 0.0, 0.066), (0, 0.027, 0.07), 0.03, "up_ink", 16)
            for j in range(4):
                z, h = (-0.066 + 0.026 * j), 0.068 + 0.0095 * j
                tb("LaceBar", (-0.026, -0.1 + h + 0.0035, z), (0.026, -0.1 + h + 0.0035, z), 0.0045, "up_sole", 6)
    # --- a kite on the crossarm, its tail still flying ---------------------------------------------------------------------
    with sub((-0.74, 6.72, -0.235), yaw=10, pitch=-6, roll=22):
        K = [(0.0, -0.36), (0.22, 0.06), (0.0, 0.27), (-0.22, 0.06)]
        for (tri, mk) in ((K[:2] + [(0.0, 0.06)], "up_kite"), ([(0.0, 0.06)] + K[1:3], "up_red"), ([(0.0, 0.06)] + K[2:], "up_kite"), ([K[0], (0.0, 0.06), K[3]], "up_red")):
            slab("Kite", tri, lambda u, v, w: (u, v, w), 0.0, 0.0075, mk)
        slab("KiteRib", rrect(-0.006, 0.006, -0.35, 0.265, 0.003, 2), lambda u, v, w: (u, v, w), -0.013, 0.001, "up_new")
        slab("KiteRib", rrect(-0.215, 0.215, 0.053, 0.066, 0.003, 2), lambda u, v, w: (u, v, w), -0.0075, 0.001, "up_new")
        tail = [(0.0, -0.35, 0.002), (0.03, -0.5, 0.01), (-0.03, -0.68, 0.0), (0.04, -0.86, -0.02), (0.0, -1.02, -0.01)]
        up_wire("KiteTail", tail, 0.004, "up_sole", 5, 4)
        for (x, y, z) in tail[1:]:
            for s in (-1, 1):
                slab("KiteBow", [(0.0, -0.006), (0.055, -0.03), (0.055, 0.03), (0.0, 0.006)] if s > 0 else [(0.0, 0.006), (-0.055, 0.03), (-0.055, -0.03), (0.0, -0.006)], lambda u, v, w, x=x, y=y, z=z: (x + u, y + v, z + w), -0.003, 0.003, "up_blue")
    weeds((0.24, 0.08, 0.16), 9, 0.34, 71, r=0.05)
    weeds((-0.28, 0.05, -0.12), 9, 0.28, 72, r=0.05)
    weeds((0.1, 0.08, -0.26), 7, 0.22, 73, r=0.04)
    weeds((0.04, 0.0, 2.44), 9, 0.3, 74, r=0.06)
    col_parts([box_pts(-0.15, 0.15, 0.0, 7.2, -0.15, 0.15) + [(0.0, 7.63, 0.0)]])
