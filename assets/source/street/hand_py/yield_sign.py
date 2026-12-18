# yield_sign: the yield triangle at a roundabout entry over the round keep-right plate, on a
# galvanized post in a broken footing. A truck bent the triangle's low corner, someone used both
# plates for target practice, stickers and a flyer found the post. 2.6 m, faces -z; the collision
# is the old sign's.
COLORS.update(roles({"ys_red": "red_dk", "ys_fade": "maroon", "ys_white": "paper", "ys_zinc": "steel_dk", "ys_back": "steel", "ys_blue": "navy", "ys_conc": "concrete_dk", "ys_ink": "black", "ys_yel": "amber",
                     "ys_hole": "black", "ys_soil": "soil", "ys_pink": "pink", "ys_green": "green_deep"}))


def ys_shot(p, c, r):
    """A bullet dimple: the sheet pushed back round each hole."""
    return sum(0.012 * (q[2] / 0.011) * math.exp(-(math.hypot(p[0] - q[0], p[1] - q[1]) / (r * 1.6)) ** 2) for q in c)


def ys_hole(q, n=10):
    return [(q[0] + q[2] * (1 + 0.18 * math.sin(i * 2.6 + q[0] * 90)) * math.cos(2 * math.pi * i / n), q[1] + q[2] * (1 + 0.18 * math.sin(i * 2.6 + q[0] * 90)) * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ys_sheet(base, outline, shots, bend, paint, size=0.05):
    """One enameled sheet: holes shot through it, its edge rolled, bent as a whole; paint(o) colors
    the flat face first. (u to the reader's right, v up, w towards the reader.)"""
    with world():
        o = plate(base, outline, [ys_hole(q)[::-1] for q in shots], lambda u, v, w: (u, v, w), -0.002, 0.006, "ys_back", sharp=40)
        densify(o, size)
        near_ = lambda p: min((math.hypot(p.x - q[0], p.y - q[1]) - q[2] * 1.2 for q in shots), default=1.0)
        fine(o, near_, 0.012, 0.012)
        paint(o)
        lay(o, lambda u, v, w: bend(u, v, w - ys_shot((u, v), shots, 0.011)), size)
    return o


def yield_sign():
    at()
    # --- footing: a round concrete collar, one side broken away to the soil -----------------------------
    def brk(p, i, k):
        a = math.atan2(p[2], p[0])
        f = 1 + 0.05 * N3((math.cos(a) * 2, p[1] * 9, math.sin(a) * 2), 1.6, 3)
        gone = max(0.0, 1 - abs(a - 0.7) / 0.55)
        return (p[0] * f * (1 - 0.28 * min(1, gone * 1.6) * (k < 6)), p[1] * (1 - 0.45 * min(1.0, gone * 1.8)) + 0.006 * N3(p, 18, 5) * (1 < k), p[2] * f * (1 - 0.28 * min(1, gone * 1.6) * (k < 6)))
    o = revolve("Footing", [(0.0, 0.0), (0.0, 0.168), (0.03, 0.166), (0.05, 0.158), (0.062, 0.14), (0.07, 0.11), (0.078, 0.07), (0.08, 0.045), (0.08, 0.0)], (0, 0, 0), "y", "ys_conc", 48, deform=brk, sharp=38)
    densify(o, 0.04)
    paint_rules(o, [("stain", lambda p, n: 0.085 + 0.045 * N3(p, 14, 7) - math.hypot(p.x, p.z), ["ys_conc"]), ("ys_soil", lambda p, n: 0.022 + 0.03 * N3(p, 12, 2) - p.y, ["ys_conc", "stain"])])
    for (x, z, s_, y_) in ((0.16, 0.1, 0.022, 20), (0.11, 0.155, 0.015, 60), (0.175, 0.06, 0.012, 5)):
        rb_ = bx("Chunk", (x, s_ * 0.62, z), (s_, s_ * 0.65, s_ * 0.8), "ys_conc", yaw=y_, roll=9, r=s_ * 0.25)
    # --- the post: a round galvanized tube, kicked once at bumper height, open at the top under its cap ---
    kick = lambda y: 0.02 * math.exp(-((y - 0.52) / 0.16) ** 2)

    def postp(p, i, k):
        return (p[0] + kick(p[1]), p[1], p[2] * (1 - 0.22 * math.exp(-((p[1] - 0.52) / 0.07) ** 2)))
    ys = [0.05, 0.2, 0.3, 0.38, 0.44, 0.48, 0.52, 0.56, 0.6, 0.66, 0.75, 0.9, 1.2, 1.7, 2.2, 2.597]
    o = revolve("Post", [(0.05, 0.0)] + [(y, 0.0355) for y in ys] + [(2.597, 0.0)], (0, 0, 0), "y", "ys_zinc", 28, deform=postp)
    densify(o, 0.12)
    paint_rules(o, [("stain", lambda p, n: 0.27 + 0.35 * N3(p, 9, 4) - p.y, ["ys_zinc"]), ("rust", lambda p, n: 0.17 + 0.3 * N3(p, 9, 4) - p.y, ["ys_zinc", "stain"]),
                    ("ys_back", lambda p, n: N3((p.x, p.y * 0.6, p.z), 9, 14) - 0.2 if p.y > 0.5 else -1, ["ys_zinc"])])
    revolve("PostCap", [(2.575, 0.0), (2.575, 0.0415), (2.604, 0.0415), (2.612, 0.037), (2.619, 0.022), (2.62, 0.0)], (0, 0, 0), "y", "ys_zinc", 28)
    for y in (0.72, 0.86, 1.1):    # punched holes up the front, and the rivet of the post's tag
        tb("PostHole", (kick(y), y, -0.034), (kick(y), y, -0.0372), 0.0075, "ys_hole", 14)
    # --- two bands per plate, a channel between post and sheet, carriage bolts right through ---------------
    def mount(y, half):
        hoop("Band", [(y - 0.016, 0.0345), (y - 0.016, 0.0415), (y + 0.016, 0.0415), (y + 0.016, 0.0345)], (0, 0, 0), "y", "ys_back", 28)
        rb("Channel", -half, half, y - 0.02, y + 0.02, -0.0522, -0.037, 0.003, "ys_zinc")
        rb("BandEar", -0.016, 0.016, y - 0.013, y + 0.013, 0.036, 0.06, 0.003, "ys_back")
        tb("EarBolt", (-0.024, y, 0.05), (0.024, y, 0.05), 0.006, "rust", 10)
        for s in (-1, 1):
            tb("EarNut", (s * 0.015, y, 0.05), (s * 0.0235, y, 0.05), 0.0115, "ys_zinc", 6)
    # --- the triangle ---------------------------------------------------------------------------------------
    cy = 2.16
    tri = []       # rounded corners, counter-clockwise from the right one
    for a0 in (30, 150, 270):
        c = Vector((math.cos(math.radians(a0)), math.sin(math.radians(a0)))) * (0.8 / math.sqrt(3) - 0.07)
        tri += [(c.x + 0.035 * math.cos(math.radians(a0 + d)), c.y + 0.035 * math.sin(math.radians(a0 + d))) for d in (-60, -40, -20, 0, 20, 40, 60)]
    shots = [(0.07, 0.1, 0.011), (-0.16, 0.13, 0.009), (0.015, -0.12, 0.011)]
    h3 = 0.4 / math.sqrt(3)
    edge = lambda u, v: min(h3 - v, (v + 2 * h3) * 0.5 - abs(u) * math.sqrt(3) / 2)     # distance in from the rim
    wn = lambda p, k: 1.1 * N3(p, 7, 21) + 0.5 * N3(p, 19, 4) - 0.5 + k

    def enamel(o):
        fine(o, lambda p: min(abs(edge(p.x, p.y) - 0.006), abs(edge(p.x, p.y) - 0.083)), 0.02, 0.03)
        face = lambda p, n: n.z > 0.5
        bare = lambda p: max(0.012 * 1.6 - math.hypot(p.x - q[0], p.y - q[1]) + 0.004 * N3(p, 70, 2) for q in shots)
        paint_rules(o, [("ys_white", lambda p, n: edge(p.x, p.y) + 1 if face(p, n) else -1, ["ys_back"]),
                        ("ys_red", lambda p, n: min(edge(p.x, p.y) - 0.0065, 0.083 - edge(p.x, p.y)) if face(p, n) else -1, ["ys_white"]),
                        ("ys_fade", lambda p, n: N3(p, 4, 8) + 0.4 * N3(p, 11, 2) - 0.12 if face(p, n) else -1, ["ys_red"]),
                        ("stain", lambda p, n: max(0.2 * wn(p, 0.06), bare(p) + 0.006) if face(p, n) else -1, ["ys_white", "ys_red", "ys_fade"]),
                        ("rust", lambda p, n: max(0.2 * wn(p, -0.1), bare(p)) if face(p, n) else -1, ["ys_white", "ys_red", "ys_fade", "stain"])])
    curl = lambda u, v: 0.05 * max(0.0, (0.5 * u + 0.1 * v - 0.085) / 0.12) ** 2 + 0.02 * max(0.0, (-v - 0.3) / 0.16) ** 2

    def bendt(u, v, w):
        c = curl(-u, v)
        return (-u + (0.25 * c if u < 0 else 0), cy + v - 0.2 * c, -0.0528 - w + c)
    ys_sheet("Yield", tri, shots, bendt, enamel)
    text_on("YieldText", "YIELD", 0.062, lambda u, v, w: bendt(u, v + 0.052, w + 0.0055), 0.0075, "ys_ink", bold=0.025, L=0.04)
    mount(2.3, 0.15)
    mount(2.02, 0.07)
    for y in (2.3, 2.02):
        revolve("PlateBolt", [(0.0, 0.0), (0.0, 0.015), (-0.003, 0.014), (-0.007, 0.008), (-0.008, 0.0)], (0, y, -0.0583), "z", "ys_zinc", 18)
    # --- the round plate: arrows chasing each other round the island -----------------------------------------
    cr, Rr = 1.45, 0.25
    shots2 = [(-0.17, -0.08, 0.011), (0.04, 0.045, 0.011), (-0.02, -0.19, 0.009), (0.19, 0.06, 0.009)]
    disc = [(Rr * math.cos(2 * math.pi * i / 64), Rr * math.sin(2 * math.pi * i / 64)) for i in range(64)]

    def arrows(u, v):
        r, a = math.hypot(u, v), math.degrees(math.atan2(v, u))
        best = -1
        for k in range(3):      # counter-clockwise, the way the traffic goes round
            d = (a - 90 - 120 * k) % 360
            body = min(0.019 - abs(r - 0.14), (d - 4) / 57 * r, (74 - d) / 57 * r) if d < 180 else -1
            hd = (d - 72) / 57 * r
            head = min(hd, 0.045 * (1 - hd / 0.062) - abs(r - 0.14)) if 0 <= hd < 0.07 else -1
            best = max(best, body, head)
        return best

    def enamel2(o):
        r = lambda p: math.hypot(p.x, p.y)
        fine(o, lambda p: min(abs(r(p) - 0.222), abs(arrows(p.x, p.y)) if arrows(p.x, p.y) > -0.9 else 1), 0.0135, 0.008)
        face = lambda p, n: n.z > 0.5
        bare = lambda p: max(0.019 - math.hypot(p.x - q[0], p.y - q[1]) + 0.004 * N3(p, 70, 2) for q in shots2)
        paint_rules(o, [("ys_white", lambda p, n: 1 if face(p, n) else -1, ["ys_back"]), ("ys_blue", lambda p, n: 0.222 - r(p) if face(p, n) else -1, ["ys_white"]),
                        ("ys_white", lambda p, n: arrows(p.x, p.y) if face(p, n) else -1, ["ys_blue"]),
                        ("stain", lambda p, n: max(0.2 * wn(p + Vector((3, 0, 0)), 0.02), bare(p) + 0.006) if face(p, n) else -1, ["ys_white", "ys_blue"]),
                        ("rust", lambda p, n: max(0.2 * wn(p + Vector((3, 0, 0)), -0.12), bare(p)) if face(p, n) else -1, ["ys_white", "ys_blue", "stain"])])

    def bendr(u, v, w):
        c = 0.045 * max(0.0, (u * 0.75 + v * -0.66 - 0.13) / 0.12) ** 2
        return (-u, cr + v, -0.0528 - w + c)
    ys_sheet("Round", disc, shots2, bendr, enamel2, 0.045)
    mount(1.56, 0.1)
    mount(1.34, 0.1)
    for y in (1.56, 1.34):
        revolve("PlateBolt", [(0.0, 0.0), (0.0, 0.015), (-0.003, 0.014), (-0.007, 0.008), (-0.008, 0.0)], (0, y, -0.0583), "z", "ys_zinc", 18)
    # --- on the post: a flyer wrapped round it and taped, two stickers ----------------------------------------
    wrap = lambda y0, a0, R=0.0355: (lambda u, v, w: (kick(y0 + v) - (R + w) * math.sin(u / R + a0), y0 + v, -(R + w) * math.cos(u / R + a0)))
    f = wrap(0.97, 0.0)
    with world():
        lay(slab("Flyer", [(-0.07, -0.09), (0.05, -0.09), (0.07, -0.066), (0.07, 0.09), (-0.07, 0.09)], lambda u, v, w: (u, v, w), -0.0005, 0.0062, "ys_white"), f, 0.012)
        for y in (0.078, -0.07):
            lay(slab("FlyerTape", rrect(-0.085, 0.085 if y > 0 else 0.03, y - 0.008, y + 0.008, 0.001, 1), lambda u, v, w: (u, v, w), -0.0005, 0.0125, "ys_yel"), f, 0.012)
    for (t, y, sz, mk) in (("BAND", 0.045, 0.0215, "ys_red"), ("NEEDS", 0.016, 0.0125, "ys_ink"), ("DRUMMER", -0.006, 0.0102, "ys_ink"), ("(AND A BAND)", -0.028, 0.0058, "ys_ink")):
        text_on("FlyerText", t, sz, lambda u, v, w, y=y: f(u, y + v, w + 0.0059), 0.0025, mk, bold=0.01, L=0.012)
    g = wrap(1.19, -0.5)
    with world():
        lay(slab("Sticker", [(0.028 * math.cos(2 * math.pi * i / 24), 0.028 * math.sin(2 * math.pi * i / 24)) for i in range(24)], lambda u, v, w: (u, v, w), -0.0005, 0.006, "ys_pink"), g, 0.01)
    text_on("StickerText", ":)", 0.026, lambda u, v, w: g(v * 1.0, -u * 1.0, w + 0.0057), 0.0025, "ys_ink", bold=0.03, L=0.01)
    weeds((0.1, 0.05, -0.12), 8, 0.2, 61, r=0.03)
    weeds((-0.14, 0.02, 0.05), 8, 0.15, 62, r=0.03)
    weeds((0.15, 0.015, 0.1), 7, 0.12, 63, r=0.02)
    col_parts([cyl_pts(0.0, 0.0, 0.05, 0.0, 2.62, 6),
               [(x, y, z) for (x, y) in _tri_pts(2.16, 0.4, 0.035) for z in (-0.066, -0.03)],
               [(0.255 * math.cos(math.pi * k / 6), 1.45 + 0.255 * math.sin(math.pi * k / 6), z) for k in range(12) for z in (-0.07, -0.03)]])
