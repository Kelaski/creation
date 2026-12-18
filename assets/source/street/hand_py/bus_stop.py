# bus_stop: Poopville Transit's stop 13, a rounded 1950s shelter nobody has come back for. Bowed
# posts under a shallow barrel roof with a rolled fascia, a sagging gutter full of leaf rot, three
# round-cornered panes in rubber (one starred, one gone), a slatted bench with a snapped slat, a
# route map, a timetable, a hanging stop flag, and a soda ad in a light box whose lower tubes died.
# Open side +Z. Same solid shapes as before. The lit half of the ad is the light (bus_stop.tscn).
COLORS.update(roles({
    "h_fr": "green_deep", "h_fr2": "bronze", "h_cream": "stone_dk", "h_roof": "stone_dk", "h_roof2": "stone", "h_band": "orange", "h_under": "concrete_dk",
    "h_alu": "steel", "h_alu2": "steel_dk", "h_iron": "iron", "h_wood": "wood", "h_wood2": "wood_lt", "h_rot": "soil", "h_split": "cardboard",
    "h_moss": "moss", "h_soil": "soil", "h_dead": "caramel", "h_dead2": "wood_dk", "h_blue": "navy", "h_yel": "amber", "h_paper": "stone",
    "h_ink": "trim_navy", "h_red": "red_dk", "h_teal": "bronze", "h_pink": "pink", "h_edge": "patina_lt", "h_crack": "steel_lt", "h_card": "cardboard",
    "h_bin": "denim", "h_can": "red_dk", "h_cup": "stone", "h_dark": "black", "h_maroon": "maroon", "h_sunoff": "wall_mustard", "h_dirt": "dirt",
    "h_off": "stone_dk", "h_tube": "concrete", "h_stem": "leaf", "h_plank": "wood_dk", "h_white": "stone", "h_hid": "steel_dk"}))
EMIT.update(roles({"neon_ad_sun": "glow_amber", "neon_ad_red": "neon_red", "neon_ad_dim": "tube_cool"}))
# ad_glow follows the soft display level (arena_time_of_day.gd); the inks and the fading edge let less through
EMIT_STRENGTH.update({"ad_glow": 0.9, "neon_ad_sun": 0.21, "neon_ad_red": 0.2, "neon_ad_dim": 0.1})

H_E = 2.483   # the roof's height at its front and back edge


def h_y(z):
    return 2.583 - 0.1 * (z / 0.8) ** 2


def h_face(d, o):
    """place(u, v, w) on a flat face: u to the reader's right, v up, w out of the face."""
    x, y, z = o
    return {"+z": lambda u, v, w: (x + u, y + v, z + w), "-z": lambda u, v, w: (x - u, y + v, z - w),
            "+x": lambda u, v, w: (x + w, y + v, z - u), "-x": lambda u, v, w: (x - w, y + v, z + u)}[d]


def h_turn(pl, deg, cu=0.0, cv=0.0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda u, v, w: pl(cu + u * c - v * s, cv + u * s + v * c, w)


def h_strip(o, pl, sides=False):
    """Drops the faces nobody sees of something laid on a surface: its back (and its sides)."""
    w = (Vector(V3(pl(0.0, 0.0, 1.0))) - Vector(V3(pl(0.0, 0.0, 0.0)))).normalized()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(w) < (0.5 if sides else -0.5)], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def h_text(s, size, pl, u, v, mk, depth=0.006, bold=0.0, res=2, deg=0.0):
    o = text_mesh("Ink", s, size, h_turn(pl, deg, u, v), depth, mk, bold, res)
    return h_strip(o, pl, True) if depth < 0.01 else o


def h_ring(base, outl, pl, w0, w1, inset, mk, grip=0.0):
    """frame_ring() without the faces bedded in the frame."""
    o = frame_ring(base, outl, pl, w0, w1, inset, mk, grip=grip)
    out = {tuple(round(c, 5) for c in V3(pl(u, v, w))) for (u, v) in offset2d(outl, -grip) for w in (w0, w1)}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(tuple(round(c, 5) for c in v.co) in out for v in f.verts)], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def h_print(base, poly, pl, h, mk):
    """A flat shape printed or stuck on a surface, h proud of it."""
    return h_strip(slab(base, poly, pl, -0.002, h, mk), pl)


def h_box(base, x0, x1, y0, y1, z0, z1, mk):
    """A plain small bracket."""
    return bx(base, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), mk)


def h_line(base, pl, pts, hw, h, mk):
    """A thin line in a pane: a sharp ridge on both faces, so it never lies flush with the glass."""
    pts = [Vector(q) for q in pts]
    rings = []
    for i, q in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        k = hw if i < len(pts) - 1 else hw * 0.6
        rings.append([pl(q.x - t.y * k, q.y + t.x * k, 0.0), pl(q.x, q.y, h), pl(q.x + t.y * k, q.y - t.x * k, 0.0), pl(q.x, q.y, -h)])
    return loft_rings(base, rings, mk, cap=False, sharp=80)


def h_disk(r, n, u=0.0, v=0.0):
    return [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def h_wear(o, seed, low=None, streaks=(), patch=0.66, L=0.22):
    grime(o, ["h_fr"], seed, low=low, low_h=0.1, patch=patch, fade="h_fr2", fade_at=0.8, streaks=streaks, L=L)


# ---- the frame -------------------------------------------------------------------------------------
def h_posts():
    for sx in (-1, 1):
        for back in (True, False):
            z = -0.68 if back else 0.62
            path = [(sx * 1.65, y, z) for y in (0.03, 0.2, 0.5, 1.0, 1.6, 2.0, 2.2)]
            path += [(sx * 1.65, 2.44, z)] if back else [(sx * 1.65, 2.2 + 0.288 * t, 0.62 + 0.06 * t * t) for t in (0.25, 0.5, 0.75, 1.0)]   # leans out into the roof
            o = sweep_tube("Post", path, 0.052, "h_fr", 12)
            h_wear(o, 3 + sx + 5 * back, low=0.06, streaks=[((sx * 1.65 + 0.03, 2.2, z + 0.045), 0.5, 0.014)])
            revolve("Foot", [(-0.003, 0.0), (-0.003, 0.1), (0.016, 0.1), (0.028, 0.072), (0.11, 0.056), (0.115, 0.0)], (sx * 1.65, 0.0, z), "y", "h_iron", 14)
            for k in range(4):
                a = math.radians(45 + 90 * k)
                c = (sx * 1.65 + 0.083 * math.cos(a), 0.0, z + 0.083 * math.sin(a))
                if (sx, back, k) != (1, False, 1):   # one bolt gone
                    revolve("Bolt", [(0.013, 0.0), (0.013, 0.012), (0.035, 0.009), (0.035, 0.0)], c, "y", "rust", 6)
            revolve("Collar", [(-0.02, 0.0), (-0.02, 0.063), (0.02, 0.063), (0.02, 0.0)], (sx * 1.65, 2.17, z), "y", "h_cream", 14)


H_PANES = [(-1.57, -0.575), (-0.49, 0.49), (0.575, 1.57)]


def h_seal(outl, pl):
    """A pane's edge: a pressed steel lip on both faces of the frame and the rubber bead in it."""
    frame_ring("Lip", outl, pl, -0.029, 0.029, 0.012, "h_cream", grip=0.022)
    h_ring("Bead", offset2d(outl, 0.01), pl, -0.017, 0.017, 0.02, "gasket", grip=0.0)


def h_star(pl, cu, cv, seed, r, rays, lim):
    """A stone's star in a pane, seen on both faces (the glass is clear)."""
    rnd = random.Random(seed)
    an = [2 * math.pi * k / rays + rnd.uniform(-0.2, 0.2) for k in range(rays)]
    ok = lambda p: lim[0] < p[0] < lim[1] and lim[2] < p[1] < lim[3]
    for a in an:
        L, q, b, p = r * rnd.uniform(0.45, 1.3), 0.0, a, (cu, cv)
        pts = [p]
        while q < L and ok(p):
            q += 0.11
            b += rnd.uniform(-0.25, 0.25)
            p = (p[0] + 0.11 * math.cos(b), p[1] + 0.11 * math.sin(b))
            pts.append(p)
        pts = [x for x in pts if ok(x)]
        if len(pts) > 1:
            h_line("Crack", pl, pts, 0.0045, 0.0105, "h_crack")
    for q in (0.055, 0.14):
        for i in range(rays):
            if rnd.random() < 0.3 + q:
                continue
            a, b = an[i], an[(i + 1) % rays] + (2 * math.pi if i == rays - 1 else 0)
            h_line("Crack", pl, [(cu + q * k * math.cos(t), cv + q * k * math.sin(t)) for (t, k) in ((a, 1.0), (b, 1.0))], 0.0035, 0.0095, "h_crack")
    slab("Crack", h_disk(0.015, 7, cu, cv), pl, -0.012, 0.012, "h_dark")


def h_film(outl, pl, seed, h, corner=0.1):
    """Dirt washed down a pane and left along its bottom edge and corners, with a curved top edge."""
    us, vs = [p[0] for p in outl], [p[1] for p in outl]
    u0, u1, v0 = min(us) + 0.028, max(us) - 0.028, min(vs) + 0.028
    n, top = 22, []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        e = min(u - u0, u1 - u)
        top.append((u, v0 + 0.02 + h * (0.45 + 0.8 * max(0.0, noise.noise(Vector((u * 3.1, seed, 0)))) + 0.25 * noise.noise(Vector((u * 11, seed, 3)))) + corner * math.exp(-e / 0.06)))
    poly = [(u0 + 0.02, v0 + 0.015), (u0 + 0.06, v0), (u1 - 0.06, v0), (u1 - 0.02, v0 + 0.015)] + top[::-1]
    slab("Grime", poly, pl, -0.0105, 0.0105, "h_dirt")


def h_back():
    pl = h_face("+z", (0.0, 0.0, -0.68))
    holes = [rrect(a, b, 0.36, 2.25, 0.1, 5) for (a, b) in H_PANES]
    o = plate("Back", [(-1.63, 0.05), (1.63, 0.05), (1.63, 2.478), (-1.63, 2.478)], holes, pl, -0.02, 0.02, "h_fr")
    runs = ((-1.2, 2.45, 0.2, 0.03), (-0.53, 2.45, 0.9, 0.022), (0.9, 2.45, 0.18, 0.04), (0.54, 0.34, 0.3, 0.03), (-0.9, 0.34, 0.3, 0.04), (1.35, 0.34, 0.28, 0.03))
    h_wear(o, 21, low=0.05, streaks=[((x, y, z), ln, w) for (x, y, ln, w) in runs for z in (-0.7, -0.66)], L=0.28)
    for h in holes:
        h_seal(h, pl)
    for s in (-1, 1):   # pressed ribs along the kick plate, both faces
        for y in (0.13, 0.2, 0.27):
            h_box("Rib", -1.52, 1.52, y - 0.014, y + 0.014, -0.68 + s * 0.02 - 0.012, -0.68 + s * 0.02 + 0.012, "h_fr")
    # left: starred; middle: whole, behind the map; right: gone but for what the rubber still holds
    slab("Glass", offset2d(holes[0], 0.02), pl, -0.004, 0.004, "city_glass")
    slab("Glass", offset2d(holes[1], 0.02), pl, -0.004, 0.004, "city_glass")
    h_star(pl, -1.0, 1.52, 5, 0.46, 11, (-1.55, -0.6, 0.39, 2.22))
    h_film(holes[0], pl, 2.0, 0.07)
    h_film(holes[1], pl, 9.0, 0.06)
    h_shards(offset2d(holes[2], 0.02), pl)
    # someone's plank across it, with a notice
    with sub((1.07, 1.34, -0.725), roll=5):
        o = slab("Plank", [(-0.6, -0.075), (0.59, -0.075), (0.60, -0.02), (0.575, 0.01), (0.6, 0.05), (0.585, 0.075), (-0.585, 0.075), (-0.6, 0.03), (-0.58, 0.0)], lambda u, v, w: (u, v, w), -0.016, 0.018, "h_plank")
        densify(o, 0.06)
        paint_rules(o, [("h_wood", lambda p, n: N3((p.x * 0.25, p.y * 4, 0), 5, 3) - 0.1, ["h_plank"])])
        for (u, v) in ((-0.545, 0.04), (-0.54, -0.04), (0.53, 0.04), (0.535, -0.04)):
            tb("Screw", (u, v, -0.022), (u, v, -0.012), 0.011, "h_alu", 8)
    with sub((1.12, 1.3, -0.702), roll=-4):
        slab("Card", [(-0.25, -0.16), (-0.05, -0.165), (0.0, -0.158), (0.25, -0.162), (0.255, 0.12), (0.215, 0.165), (-0.245, 0.16)], lambda u, v, w: (u, v, w), -0.012, 0.008, "h_card")
        f = lambda u, v, w: (u, v, 0.008 + w)
        h_text("NEW GLASS", 0.06, f, 0.0, 0.08, "h_ink", bold=0.015, deg=2)
        h_text("IS ALSO", 0.05, f, -0.01, -0.005, "h_ink", bold=0.015, deg=-1)
        h_text("LATE", 0.07, f, 0.01, -0.092, "h_red", bold=0.03, deg=3)
    # the leaning rail across the back, on its brackets
    sweep_tube("Rail", [(x, 0.93, -0.757) for x in (-1.52, -0.5, 0.5, 1.52)], 0.02, "h_alu", 14)
    for x in (-1.525, -0.5325, 0.5325, 1.525):
        h_box("RailArm", x - 0.018, x + 0.018, 0.92, 0.94, -0.765, -0.69, "h_alu2")


def h_shards(out, pl):
    """What is left of a smashed pane: teeth standing in the rubber, long ones in three places."""
    rnd = random.Random(14)
    per = [Vector(p) for p in out]
    n = len(per)
    mid = sum(per, Vector((0.0, 0.0))) / n
    walk = []
    for i in range(n):
        a, b = per[i], per[(i + 1) % n]
        L, q = (b - a).length, 0.0
        while q < L - 0.02:
            c = a.lerp(b, q / L)
            if not walk or (c - walk[-1]).length > 0.045:   # no needles round the corners
                walk.append(c)
            q += rnd.uniform(0.05, 0.13)
    hole, m = [], len(walk)
    near = lambda p, c, r: max(0.0, 1 - (p - Vector(c)).length / r)
    for i, p in enumerate(walk):
        big = near(p, (0.62, 0.42), 0.75) + 0.8 * near(p, (1.55, 2.2), 0.6) + 0.5 * near(p, (1.5, 0.42), 0.35)
        d = 0.001 if big < 0.12 else (0.03 + big * rnd.uniform(0.2, 0.42) if i % 2 == 0 else 0.015 + 0.16 * big * rnd.random())
        if i % 13 == 5 and big < 0.12:   # a lone tooth
            d = 0.07
        hole.append(p + (mid - p).normalized() * d)   # all towards the middle: no two teeth can cross
    plate("Glass", out, [[tuple(p) for p in hole]], pl, -0.004, 0.004, "city_glass")
    us, vs = [p.x for p in per], [p.y for p in per]
    deep = lambda p: min(p.x - min(us), max(us) - p.x, p.y - min(vs), max(vs) - p.y)
    for i in range(m):   # the broken edges catch the light
        a, b = hole[i], hole[(i + 1) % m]
        if max(deep(a), deep(b)) > 0.03:
            h_line("Edge", pl, [a, b + (b - a).normalized() * 0.002], 0.004, 0.0105, "h_edge")


def h_side():
    """The right side: a pane in its own frame, tagged and stickered; the timetable inside it."""
    pl = h_face("+x", (1.65, 0.0, 0.0))
    hole = rrect(-0.485, 0.555, 0.36, 2.2, 0.1, 5)
    o = plate("Side", [(-0.585, 0.16), (0.645, 0.16), (0.645, 2.32), (-0.585, 2.32)], [hole], pl, -0.02, 0.02, "h_fr")
    h_wear(o, 44, low=0.16, streaks=[((x, 0.34, z), 0.2, 0.03) for x in (1.63, 1.67) for z in (-0.3, 0.2)] + [((x, 2.3, 0.52), 0.8, 0.02) for x in (1.63, 1.67)], L=0.28)
    h_seal(hole, pl)
    slab("Glass", offset2d(hole, 0.02), pl, -0.004, 0.004, "city_glass")
    h_film(hole, pl, 5.0, 0.09, 0.14)
    h_star(pl, 0.1, 0.8, 11, 0.24, 8, (-0.46, 0.53, 0.39, 2.17))
    # the tag: fat spray strokes with runs, read from the street
    strokes = [[(-0.36, 1.1), (-0.35, 1.38), (-0.22, 1.12), (-0.2, 1.42)],
               [(-0.06 + 0.075 * math.sin(a), 1.27 + 0.14 * math.cos(a)) for a in [2 * math.pi * k / 14 for k in range(15)]],
               [(0.09, 1.1), (0.1, 1.42), (0.2, 1.4), (0.235, 1.33), (0.19, 1.26), (0.1, 1.25)],
               [(0.46, 1.42), (0.31, 1.4), (0.3, 1.27), (0.42, 1.28), (0.3, 1.26), (0.3, 1.12), (0.46, 1.1)],
               [(-0.4, 1.0), (0.0, 1.035), (0.5, 1.0)]]
    for k, s in enumerate(strokes):
        r = 0.019 if k < 4 else 0.013
        rings = []
        for i, p in enumerate(s):
            t = (Vector(s[min(i + 1, len(s) - 1)]) - Vector(s[max(i - 1, 0)])).normalized()
            q = Vector((-t.y, t.x)) * r
            rings.append([pl(p[0] + q.x * c, p[1] + q.y * c, w) for (c, w) in ((1, 0.0), (0.8, 0.0115), (-0.8, 0.0115), (-1, 0.0), (-0.8, -0.0115), (0.8, -0.0115))])
        loft_rings("Tag", rings, "h_pink", sharp=60)
    for (u, v, L) in ((-0.35, 1.1, 0.12), (-0.06, 1.13, 0.2), (0.1, 1.1, 0.09), (0.35, 1.1, 0.16)):
        tb("Tag", pl(u, v, 0.0), pl(u, v - L, 0.0), 0.012, "h_pink", 6, r1=0.0075)
    # timetable: a shallow steel case clamped to the frame's back stile
    q = h_face("-x", (1.585, 1.55, -0.335))
    ol = rrect(-0.235, 0.235, -0.34, 0.34, 0.035, 4)
    slab("Case", ol, q, -0.014, 0.008, "h_alu2")
    h_ring("CaseRim", ol, q, 0.0, 0.026, 0.022, "h_alu", grip=0.008)
    h_print("Paper", rrect(-0.215, 0.215, -0.32, 0.32, 0.01, 2), q, 0.0145, "h_paper")
    h_print("PaperHead", [(-0.205, 0.185), (0.205, 0.185), (0.205, 0.31), (-0.205, 0.31)], q, 0.021, "h_blue")
    h_text("NEXT BUS", 0.052, lambda u, v, w: q(u, v, 0.021 + w), 0.0, 0.243, "h_yel", bold=0.02)
    f = lambda u, v, w: q(u, v, 0.0145 + w)
    for i, (a, b) in enumerate((("7", "LATE"), ("13", "LATER"), ("22", "MAYBE"), ("31", "NOPE"), ("40", "ASK DAN"))):
        y = 0.13 - 0.088 * i
        h_text(a, 0.04, f, -0.15, y, "h_red", bold=0.03)
        h_text(b, 0.036, f, 0.055, y, "h_ink", bold=0.02)
        h_print("Rule", [(-0.19, y - 0.046), (0.19, y - 0.046), (0.19, y - 0.042), (-0.19, y - 0.042)], f, 0.006, "h_ink")
    for y in (1.35, 1.75):   # clamps back to the stile
        h_box("Clamp", 1.594, 1.634, y - 0.02, y + 0.02, -0.625, -0.5, "h_alu2")
    for (z, y, dg, mk, s) in ((0.3, 1.93, 9, "h_yel", "YAWN"), (0.12, 2.04, -12, "h_red", "GONE")):   # stickers high on the pane
        g = h_turn(h_face("-x", (1.65, y, z)), dg)
        slab("Sticker", rrect(-0.085, 0.085, -0.04, 0.04, 0.02, 4), g, -0.0105, 0.0105, mk)
        h_text(s, 0.042, lambda u, v, w, g=g: g(u, v, 0.0105 + w), 0.0, 0.0, "h_ink" if mk == "h_yel" else "h_white", bold=0.02)


def h_header():
    """Beams under the roof: side plates cut to its curve, the front beam, bowed rafters."""
    for sx in (-1, 1):
        zs = [-0.68 + 1.4 * k / 14 for k in range(15)]
        poly = [(z, h_y(z) - 0.02) for z in zs[::-1]] + [(-0.68, 2.3), (0.6, 2.3), (0.66, 2.33), (0.72, 2.385)]
        o = slab("Gable", poly, lambda u, v, w, sx=sx: (sx * 1.65 + w, v, u), -0.027, 0.027, "h_fr")
        h_wear(o, 50 + sx, L=0.14)
    o = rb("Beam", -1.64, 1.64, 2.398, 2.47, 0.675, 0.755, 0.015, "h_fr")
    h_wear(o, 55, L=0.3)
    for x in (-0.825, 0.0, 0.825):
        zs = [-0.67 + 1.36 * k / 8 for k in range(9)]
        poly = [(z, h_y(z) - 0.03) for z in zs[::-1]] + [(z, h_y(z) - 0.085) for z in zs]
        slab("Rafter", poly, lambda u, v, w, x=x: (x + w, v, u), -0.018, 0.018, "h_fr")


# ---- the roof --------------------------------------------------------------------------------------
H_SEAMS = (-1.17, -0.585, 0.0, 0.585, 1.17)


def h_roof():
    zs = [-0.8 + 1.6 * k / 12 for k in range(12)] + [0.71, 0.765, 0.8]
    poly = [(z, h_y(z)) for z in zs[::-1]] + [(z, h_y(z) - 0.034) for z in zs]
    o = slab("Roof", poly, lambda u, v, w: (w, v, u), -1.752, 1.752, "h_roof")
    for q in o.data.vertices:   # front corners rounded with the fascia, so none comes out through it
        z = -q.co.y
        if z > 0.711:
            q.co.x = math.copysign(min(abs(q.co.x), 1.664 + math.sqrt(max(0.0, 0.088 ** 2 - (z - 0.71) ** 2))), q.co.x)
    densify(o, 0.2)

    def wash(p, n):   # dirt washed down to the front and back edges and left in runs
        return min(n.y - 0.5, abs(p.z) - 0.5 + 0.18 * N3((p.x, 0, p.z * 0.25), 5, 8) + 0.1 * N3(p, 3, 2))

    def moss(p, n):
        return min(n.y - 0.5, abs(p.z) - 0.68 + 0.26 * N3(p, 2.6, 31) + 0.08 * N3(p, 9, 5))

    def rust(p, n, m):   # out of the seams
        e = min(abs(p.x - x) for x in H_SEAMS)
        return min(n.y - 0.5, N3(p, 2.3, 71) + 0.25 * N3(p, 8, 9) - 0.42 + m + 0.25 * max(0.0, 1 - e / 0.06))
    paint_rules(o, [("h_under", lambda p, n: -n.y - 0.5, ["h_roof"]), ("h_roof2", lambda p, n: min(n.y - 0.5, 0.28 - abs(p.z) + 0.2 * N3(p, 1.8, 4)), ["h_roof"]),
                    ("h_dirt", wash, ["h_roof", "h_roof2"]), ("stain", lambda p, n: rust(p, n, 0.09), ["h_roof", "h_roof2", "h_dirt"]),
                    ("rust", lambda p, n: rust(p, n, 0.0), ["stain"]), ("h_moss", moss, ["h_roof", "h_roof2", "h_dirt", "stain", "rust"])])
    for x in H_SEAMS:   # standing seams
        z2 = [-0.79 + 1.57 * k / 11 for k in range(12)]
        h_strip(slab("Seam", [(z, h_y(z) + 0.013) for z in z2[::-1]] + [(z, h_y(z) - 0.01) for z in z2], lambda u, v, w, x=x: (x + w, v, u), -0.011, 0.011, "h_roof2"), lambda u, v, w: (u, w, v))
    # the rolled fascia: round three sides, following the roof's bow along the ends
    X, Z, r = 1.762, 0.80, 0.09
    edge = lambda z: h_y(min(0.8, abs(z)))
    path = [(X, -0.807 + (Z - r + 0.807) * k / 10) for k in range(10)]
    path += [(X - r + r * math.cos(a), Z - r + r * math.sin(a)) for a in [math.pi / 2 * k / 6 for k in range(7)]]
    path += [(x, Z) for x in (1.3, 0.8, 0.3)]
    path = path + [(-x, z) for (x, z) in path[::-1]]
    sec = [(-0.03, 0.004), (-0.006, 0.013), (0.008, 0.011), (0.02, -0.006), (0.02, -0.084), (0.006, -0.102), (-0.03, -0.098)]
    o = wrap_bar("Fascia", path, sec, "h_cream", place=lambda p: (p[0], edge(p[2]) + p[1], p[2]), sharp=50)
    grime(o, ["h_cream"], 61, patch=0.6, streaks=[((x, 2.5, 0.82), ln, 0.016) for (x, ln) in ((-1.4, 0.12), (-0.2, 0.09), (0.9, 0.13), (1.5, 0.1))], L=0.2)
    wrap_bar("Band", path, [(0.016, -0.086), (0.0265, -0.084), (0.0265, -0.071), (0.016, -0.069)], "h_band", place=lambda p: (p[0], edge(p[2]) + p[1], p[2]), sharp=50)
    f = h_face("+z", (0.0, 2.4505, 0.82))
    h_text("POOPVILLE  TRANS", 0.054, f, -0.07, 0.0, "h_ink", depth=0.011, bold=0.012, res=2)
    h_text("T", 0.054, f, 0.405, 0.0, "h_ink", depth=0.011, bold=0.012, res=2)
    h_text("I", 0.054, f, 0.348, -0.02, "h_ink", depth=0.011, bold=0.012, res=2, deg=-58)   # hangs by its last pin


H_GY, H_GZ = 2.452, -0.828   # the gutter's middle


def h_sag(x):
    return -0.055 * max(0.0, (-x - 0.4) / 1.38) ** 1.6


def h_gutter():
    cy, cz, R, sag = H_GY, H_GZ, 0.046, h_sag
    xs = [-1.762 + 3.524 * k / 12 for k in range(13)]
    arc = [math.radians(180 + 180 * k / 8) for k in range(9)]
    loop = [(cz + R * math.cos(a), cy + R * math.sin(a)) for a in arc] + [(cz + (R - 0.007) * math.cos(a), cy + (R - 0.007) * math.sin(a)) for a in arc[::-1]]
    bm = bmesh.new()
    Rn = [[bm.verts.new(V3((x, y + sag(x), z))) for (z, y) in loop] for x in xs]
    n = len(loop)
    for a, b in zip(Rn, Rn[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for q in (Rn[0], Rn[-1]):
        for i in range(8):
            bm.faces.new((q[i], q[i + 1], q[n - 2 - i], q[n - 1 - i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = obj_from("Gutter", bm, ["h_alu"], 40)
    rust_on(o, "h_alu", 12, level=0.2, L=0.45, k=1.8)
    for x in (-1.759, 1.759):
        slab("GutterEnd", [(cz + (R - 0.002) * math.cos(a), cy + (R - 0.002) * math.sin(a)) for a in arc], lambda u, v, w, x=x: (x + w, v + sag(x), u), -0.006, 0.006, "h_alu2")
    for x in (-1.45, -0.72, 0.0, 0.72, 1.4):
        sweep_tube("Strap", [(x, 2.474, -0.765), (x, cy + sag(x) - 0.01, cz + 0.051)] + [(x, cy + sag(x) + 0.05 * math.sin(a), cz + 0.05 * math.cos(a)) for a in [-math.pi * k / 5 for k in range(1, 6)]], 0.006, "h_alu2", 5)
    # leaf rot: a lumpy strip filling it, over the brim where it sags
    rings = []
    for k in range(26):
        x = -1.75 + 3.5 * k / 25
        h = -0.012 + 0.03 * noise.noise(Vector((x * 4, 3, 0))) + 0.014 * noise.noise(Vector((x * 13, 7, 0))) + (0.02 if x < -0.6 else 0.0)
        y = cy + sag(x)
        rings.append([(x, y - 0.029, cz), (x, y - 0.011, cz + 0.031), (x, y + h, cz + 0.031), (x, y + h + 0.014, cz + 0.01), (x, y + h + 0.012, cz - 0.014), (x, y + h - 0.003, cz - 0.031), (x, y - 0.011, cz - 0.031)])
    o = h_strip(loft_rings("Rot", rings, "h_soil", sharp=70), lambda u, v, w: (u, w, v))   # the trough hides its underside
    paint_rules(o, [("h_moss", lambda p, q: N3(p, 4, 6) - 0.02, ["h_soil"]), ("h_dead", lambda p, q: N3(p, 9, 16) - 0.3, ["h_soil"])])
    rnd = random.Random(4)
    for x in (-1.5, -1.38, -1.1, 0.35, 1.06):   # seedlings
        y, h, lean = cy + sag(x), rnd.uniform(0.05, 0.085), rnd.uniform(-0.03, 0.03)
        tb("Sprout", (x, y, cz), (x + lean, y + h, cz - 0.01), 0.0035, "h_stem", 5, r1=0.002)
        for s in (-1, 1):
            h_leaf((x + lean + s * 0.016, y + h, cz - 0.01), 0.026, rnd.uniform(0, 40) + (0 if s > 0 else 180), 20, "leaf_lt", "Sprout")
    # the downpipe: hollow, its foot broken off and kicked sideways
    X = 1.66
    o = pipe("Downpipe", [(X, 2.418, cz), (X, 2.35, cz), (X, 2.29, cz + 0.01), (X, 2.22, -0.79), (X, 2.16, -0.775), (X, 1.6, -0.772), (X, 1.0, -0.772), (X, 0.56, -0.772)], 0.03, "h_alu", t=0.009, depth=0.12, sides=10)
    rust_on(o, "h_alu", 15, level=0.25, low=0.6, L=0.4, k=2.0)
    for y in (1.95, 1.1):
        revolve("PipeClip", [(-0.014, 0.0), (-0.014, 0.038), (0.014, 0.038), (0.014, 0.0)], (X, y, -0.772), "y", "h_alu2", 12)
        h_box("PipeClip", X - 0.012, X + 0.012, y - 0.012, y + 0.012, -0.76, -0.72, "h_alu2")
    o = pipe("Downpipe", [(1.45, 0.031, -0.82), (1.18, 0.031, -0.79), (1.1, 0.033, -0.775), (1.05, 0.05, -0.75), (1.03, 0.09, -0.735)], 0.031, "h_alu", t=0.009, depth=0.06, sides=10, start=True)
    rust_on(o, "h_alu", 16, level=0.05, L=0.1)


def h_leaf(c, s, yaw, tilt, mk, base="Litter"):
    """One small leaf: a pointed, folded blade a few millimeters thick."""
    R = _rot(yaw, tilt, 0)
    pts = [(-1.0, 0.0, 0.0), (-0.3, 0.12, 0.5), (0.5, 0.1, 0.4), (1.1, 0.15, 0.0), (0.5, 0.1, -0.4), (-0.3, 0.12, -0.5), (0.1, -0.06, 0.0)]
    return _hull(base, [P(tuple(R @ (Vector(p) * s) + Vector(c))) for p in pts], mk, False)


def h_rot():
    """Leaf rot behind the fascia's lip on the roof, and blown into the corners on the ground."""
    n, m = 34, 4
    bm = bmesh.new()
    G = []
    for i in range(n + 1):
        x = -1.735 + 3.47 * i / n
        w = 0.05 + 0.17 * max(0.0, noise.noise(Vector((x * 1.7, 5.5, 0))) + 0.25) + 0.035 * noise.noise(Vector((x * 8, 2, 0))) + 0.16 * max(0.0, 1 - (1.735 - x) / 0.5)
        row = []
        for j in range(m + 1):
            t = j / m
            z = 0.79 - w * t
            y = h_y(z) - 0.008 + (0.03 * math.sin(math.pi * min(1.0, 0.45 + 0.55 * t)) + 0.008 * noise.noise(Vector((x * 14, z * 14, 1)))) * (1 if j < m else 0) - (0.012 if j == m else 0.0)
            row.append(bm.verts.new(V3((x, min(y, 2.59), z))))
        G.append(row)
    for i in range(n):
        for j in range(m):
            bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from("Rot", bm, ["h_soil"], 70)
    paint_rules(o, [("h_dead2", lambda p, q: N3(p, 6, 2) - 0.05, ["h_soil"]), ("h_moss", lambda p, q: N3(p, 3.2, 40) - 0.12, ["h_soil", "h_dead2"]), ("h_dead", lambda p, q: N3(p, 13, 11) - 0.33, ["h_soil", "h_dead2"])])
    rnd = random.Random(77)
    for k in range(20):   # whole leaves on the roof
        x, z = rnd.uniform(-1.7, 1.7), 0.78 - abs(rnd.gauss(0, 0.22))
        h_leaf((x, min(h_y(z) + 0.004, 2.585), z), rnd.uniform(0.02, 0.03), rnd.uniform(0, 360), rnd.uniform(-8, 8), rnd.choice(("h_dead", "h_dead2", "h_dead")))
    blot("Rot", (-1.28, 0.0, -0.5), 0.36, 0.17, 3.0, "h_dead2", h=0.035, rough=0.5, sides=22)
    blot("Rot", (1.2, 0.0, -0.56), 0.3, 0.1, 8.0, "h_dead2", h=0.03, rough=0.5, sides=20)
    for k in range(28):
        if k < 18:
            x, z, y = -1.28 + rnd.gauss(0, 0.2), -0.5 + rnd.gauss(0, 0.09), 0.038
        elif k < 26:
            x, z, y = 1.2 + rnd.gauss(0, 0.17), -0.55 + rnd.gauss(0, 0.05), 0.028
        else:
            x, z, y = rnd.uniform(-1.5, 1.5), rnd.uniform(-0.45, 0.75), 0.004
        if z < -0.63 or abs(x) > 1.58:
            continue
        h_leaf((x, y, z), rnd.uniform(0.024, 0.038), rnd.uniform(0, 360), rnd.choice((-1, 1)) * rnd.uniform(6, 15) if y > 0.01 else 4, rnd.choice(("h_dead", "h_dead", "h_soil", "h_yel")))
    for (x, z, h, s) in ((-1.76, 0.62, 0.2, 15), (1.76, -0.62, 0.24, 16), (-1.52, -0.78, 0.26, 17), (0.7, -0.77, 0.2, 19), (-1.6, -0.56, 0.18, 21)):
        tuft("Weeds", (x, 0.0, z), h, s)


# ---- things in it ----------------------------------------------------------------------------------
def h_slat(x0, x1, z0, seed, jag0=False, jag1=False):
    """A bench slat with eased edges; a jagged end is where it snapped."""
    rnd = random.Random(seed)
    z1, e = z0 + 0.097, 0.012

    def end(x, s, jag):
        if not jag:
            return [(x - s * e, z0), (x - s * 0.003, z0 + 0.004), (x, z0 + e), (x, z1 - e), (x - s * 0.003, z1 - 0.004), (x - s * e, z1)]
        return [(x + s * rnd.uniform(-0.05, 0.06) * (0.3 if k in (0, 7) else 1), z0 + 0.097 * k / 7) for k in range(8)]
    poly = end(x1, 1, jag1) + end(x0, -1, jag0)[::-1]
    bm = bmesh.new()
    V = [[bm.verts.new(V3((u, w, v))) for (u, v) in offset2d(poly, d)] for (w, d) in ((-0.0175, 0.004), (-0.0135, 0.0), (0.0135, 0.0), (0.0175, 0.004))]
    k = len(poly)
    for a, b in zip(V, V[1:]):
        for i in range(k):
            bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
    bm.faces.new(V[0][::-1])
    bm.faces.new(V[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = obj_from("Slat", bm, ["h_wood"], 30)
    densify(o, 0.4)
    R, org = _XF[0]
    lx = lambda p: (R.transposed() @ (p - org)).x
    ends = [x for (x, j) in ((x0, jag0), (x1, jag1)) if j]
    paint_rules(o, [("h_wood2", lambda p, n: N3((p.x * 0.3, 0, p.z * 3), 4, seed) - 0.16, ["h_wood"]), ("h_rot", lambda p, n: N3((p.x * 0.6, 0, p.z), 5, seed + 9) - 0.36, ["h_wood", "h_wood2"]),
                    ("h_split", lambda p, n: max([0.05 + 0.03 * N3(p, 20, 2) - abs(lx(p) - x) for x in ends] + [-1.0]), ["h_wood", "h_wood2", "h_rot"])])


def h_bench():
    Y = 0.4725
    with sub((0.0, Y, 0.0)):
        for i in range(4):
            h_slat(-1.1, -0.07 if i == 2 else 0.75, -0.623 + 0.1155 * i, 5 + i, jag1=i == 2)
    with sub((0.6, Y, -0.392), roll=15):   # the snapped end tips down on its last bolt
        h_slat(-0.36, 0.13, 0.0, 12, jag0=True)
    with sub((0.16, 0.018, -0.02), yaw=28):   # and the bit that fell out
        h_slat(-0.11, 0.1, -0.05, 13, jag0=True, jag1=True)
    for x in (-0.92, -0.2, 0.6):
        revolve("LegFoot", [(-0.003, 0.0), (-0.003, 0.075), (0.014, 0.073), (0.028, 0.045), (0.06, 0.034), (0.06, 0.0)], (x, 0.0, -0.4), "y", "h_iron", 14)
        sweep_tube("Leg", [(x, 0.03, -0.4), (x, 0.2, -0.4), (x, 0.43, -0.4)], 0.03, "h_fr", 12)
        h_box("Arm", x - 0.024, x + 0.024, 0.418, 0.4565, -0.622, -0.182, "h_fr")
        for s in (-1, 1):   # cast gussets
            slab("Gusset", [(0.0, 0.25), (0.02, 0.33), (0.075, 0.395), (0.16, 0.425), (0.0, 0.425)], lambda u, v, w, s=s, x=x: (x + w, v, -0.4 + s * u), -0.01, 0.01, "h_fr")
        for i in range(4):
            if not (i == 2 and x > 0.5):
                revolve("SlatBolt", [(0.0, 0.0), (0.0, 0.013), (0.0065, 0.007), (0.0065, 0.0)], (x, 0.4885, -0.5745 + 0.1155 * i), "y", "h_alu2", 6)


def h_bend(pts, r=0.045):
    """A polyline with rounded corners, as (point, direction)."""
    out = [Vector(pts[0])]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t for t in (0.0, 0.33, 0.67, 1.0)]
    out.append(Vector(pts[-1]))
    return [(p, (out[min(i + 1, len(out) - 1)] - out[max(i - 1, 0)]).normalized()) for i, p in enumerate(out)]


def h_map():
    pl = h_face("+z", (0.0, 1.62, -0.648))
    ol = rrect(-0.56, 0.56, -0.36, 0.36, 0.05, 5)
    slab("Case", ol, pl, -0.016, 0.012, "h_alu2")
    h_ring("CaseRim", ol, pl, 0.0, 0.034, 0.026, "h_alu", grip=0.008)
    h_print("Paper", rrect(-0.537, 0.537, -0.337, 0.337, 0.025, 3), pl, 0.02, "h_paper")
    h_print("PaperHead", [(-0.515, 0.215), (0.515, 0.215), (0.515, 0.315), (-0.515, 0.315)], pl, 0.0265, "h_blue")
    h_text("WHERE THE BUS WENT", 0.05, lambda u, v, w: pl(u, v, 0.0265 + w), 0.0, 0.265, "h_white", bold=0.015)
    f = lambda u, v, w: pl(u, v, 0.02 + w)
    for mk, pts, r in (("h_band", [(-0.46, 0.06), (-0.3, 0.06), (-0.12, -0.12), (0.2, -0.12), (0.34, 0.02), (0.47, 0.02)], 0.0125),
                       ("h_teal", [(-0.46, -0.2), (-0.26, -0.2), (0.02, 0.08), (0.24, 0.08), (0.24, -0.22), (0.47, -0.22)], 0.011),
                       ("h_red", [(-0.2, 0.17), (-0.2, -0.21), (-0.13, -0.28), (-0.05, -0.28)], 0.0095)):
        h_strip(loft_rings("Line", [[f(p.x - d * t.y, p.y + d * t.x, h) for (d, h) in ((r, -0.002), (0, r * 0.75), (-r, -0.002))] for (p, t) in h_bend(pts)], mk, sharp=80), f)
    for (u, v, r) in ((-0.46, 0.06, 0.02), (-0.2, 0.17, 0.02), (-0.2, -0.04, 0.016), (0.06, -0.12, 0.016), (0.47, 0.02, 0.02), (-0.46, -0.2, 0.02), (0.16, 0.08, 0.016), (0.47, -0.22, 0.02), (-0.05, -0.28, 0.02), (0.24, -0.08, 0.016)):
        h_print("Stop", h_disk(r, 12, u, v), f, 0.0135, "h_dark")
        h_strip(h_print("Stop", h_disk(r * 0.62, 10, u, v), f, 0.0195, "h_white"), f, True)
    for (s, u, v) in (("DEAD END", -0.4, 0.108), ("DETOUR", -0.1, 0.17), ("SWAMP", -0.385, -0.155), ("THE OTHER STOP", 0.13, 0.12),
                      ("SINKHOLE", 0.06, -0.185), ("NOWHERE", 0.43, 0.065), ("STILL NOWHERE", 0.37, -0.275), ("OOPS", 0.03, -0.285)):
        h_text(s, 0.027, f, u, v, "h_ink", bold=0.012)
    sweep_tube("Pen", [f(0.06 + 0.047 * math.cos(a), -0.12 + 0.039 * math.sin(a), 0.002) for a in [2 * math.pi * k / 16 for k in range(17)]], 0.005, "h_maroon", 4)
    h_text("YOU, STILL", 0.032, f, -0.005, -0.055, "h_maroon", bold=0.02, deg=4)
    h_text("WRONG SIDE", 0.11, h_face("-z", (0.0, 1.62, -0.664)), 0.0, 0.0, "h_white", bold=0.02, deg=-3)   # read from behind, through the glass
    for s in (-1, 1):   # straps that hold the case to the mullions, seen from behind
        h_box("CaseStrap", s * 0.5325 - 0.02, s * 0.5325 + 0.02, 1.36, 1.88, -0.716, -0.69, "h_alu2")


def h_flag():
    """The stop flag, hung from the front beam on two rods and strapped to the post."""
    ol = rrect(-0.35, 0.35, -0.225, 0.225, 0.05, 6)
    slab("Flag", ol, h_face("+z", (1.3, 2.0, 0.72)), -0.012, 0.012, "h_blue")
    frame_ring("FlagRim", ol, h_face("+z", (1.3, 2.0, 0.72)), -0.019, 0.019, 0.014, "h_white", grip=0.008)
    for d in ("+z", "-z"):
        pl = h_face(d, (1.3, 2.0, 0.732 if d == "+z" else 0.708))
        h_print("FlagDisk", h_disk(0.118, 28, -0.195, 0.035), pl, 0.006, "h_yel")
        h_text("13", 0.125, lambda u, v, w: pl(u, v, 0.006 + w), -0.195, 0.035, "h_ink", bold=0.03, res=2)
        h_print("Picto", rrect(-0.04, 0.29, -0.045, 0.135, 0.035, 4), pl, 0.0065, "h_white")
        for k in range(3):
            h_print("PictoWin", rrect(-0.018 + 0.076 * k, 0.046 + 0.076 * k, 0.035, 0.105, 0.008, 1), pl, 0.0125, "h_blue")
        h_print("PictoWin", rrect(0.212, 0.272, 0.0, 0.105, 0.008, 1), pl, 0.0125, "h_blue")
        for u in (0.035, 0.215):
            h_print("PictoTire", h_disk(0.033, 16, u, -0.045), pl, 0.0125, "h_dark")
        h_text("IT COMES WHEN IT COMES" if d == "+z" else "IT LEFT", 0.034, pl, 0.0, -0.15, "h_white", bold=0.02)
    for x in (1.02, 1.58):
        tb("FlagRod", (x, 2.236, 0.72), (x, 2.41, 0.72), 0.011, "h_alu", 10)
        revolve("RodNut", [(-0.012, 0.0), (-0.012, 0.024), (0.004, 0.024), (0.004, 0.0)], (x, 2.4, 0.72), "y", "h_alu2", 8)
        h_box("RodShoe", x - 0.022, x + 0.022, 2.19, 2.245, 0.694, 0.746, "h_alu2")
    for y in (1.87, 2.1):
        revolve("FlagStrap", [(-0.014, 0.0), (-0.014, 0.058), (0.014, 0.058), (0.014, 0.0)], (1.65, y, 0.62), "y", "h_alu2", 14)
        h_box("FlagStrap", 1.585, 1.63, y - 0.014, y + 0.014, 0.66, 0.712, "h_alu2")


# ---- the light box ---------------------------------------------------------------------------------
H_AD = (0.03, 1.31)   # its middle in (u, y): u runs towards the back
H_LIT = 1.37          # the tubes above this still burn


def h_adbox():
    uc, yc = H_AD
    pl = h_face("+x", (-1.65, yc, -uc))
    ol = rrect(-0.545, 0.545, -0.95, 0.95, 0.12, 8)
    inn = rrect(-0.475, 0.475, -0.88, 0.88, 0.075, 8)
    o = plate("AdBox", ol, [inn], pl, -0.065, 0.052, "h_cream")
    grime(o, ["h_cream"], 81, low=0.37, low_h=0.08, patch=0.5, streaks=[((x, 0.5, z), 0.16, 0.02) for x in (-1.715, -1.598) for z in (-0.3, 0.25)], L=0.35)
    slab("AdBack", offset2d(inn, -0.01), pl, -0.056, -0.04, "h_alu2")
    h_ring("AdRim", inn, pl, 0.029, 0.066, 0.022, "h_alu", grip=0.026)
    h_ring("AdBead", offset2d(inn, 0.02), pl, 0.036, 0.06, 0.01, "gasket", grip=0.004)
    for s in (-1, 1):   # the box hangs between the posts on two bars
        rb("AdBar", -1.672, -1.628, yc + s * 0.97 - 0.03, yc + s * 0.97 + 0.03, -0.66, 0.6, 0.012, "h_fr")
    # the plastic face: broken out low in the dead half
    brk = [(-0.4, -0.62), (-0.36, -0.79), (-0.2, -0.825), (-0.06, -0.77), (0.1, -0.8), (0.04, -0.7), (0.12, -0.6), (-0.02, -0.57), (-0.09, -0.54), (-0.17, -0.6), (-0.3, -0.5), (-0.3, -0.58)]
    o = plate("AdFace", offset2d(inn, 0.024), [brk], pl, 0.044, 0.05, "h_off")
    densify(o, 0.12)
    lit = lambda p, d: p.y - (H_LIT - d) - 0.03 * math.cos(p.z * 2.6)
    paint_rules(o, [("h_hid", lambda p, n: -n.x - 0.5, ["h_off"]), ("neon_ad_dim", lambda p, n: lit(p, 0.1), ["h_off"]), ("ad_glow", lambda p, n: lit(p, 0.0), ["neon_ad_dim"]),
                    ("h_dirt", lambda p, n: 0.58 + 0.1 * N3(p, 4, 7) - p.y, ["h_off"])])
    f = lambda u, v, w: pl(u, v, 0.05 + w)

    def ink(o, on, off, L=0.12):   # printed ink glows only where the panel behind it does
        densify(o, L)
        paint_rules(o, [(on, lambda p, n: min(lit(p, 0.05), n.x - 0.3), [off])])
    star = []
    for k in range(28):
        a, r = math.pi * k / 14 + 0.1, 0.43 if k % 2 == 0 else 0.29
        star.append((r * math.cos(a), 0.1 + r * math.sin(a)))
    ink(h_print("AdSun", star, f, 0.006, "h_sunoff"), "neon_ad_sun", "h_sunoff")
    g = h_turn(f, -13, 0.0, 0.06)   # the bottle, shaken
    half = [(0.1, -0.36), (0.118, -0.345), (0.122, -0.3), (0.112, -0.2), (0.108, -0.1), (0.122, 0.0), (0.12, 0.06), (0.09, 0.13), (0.055, 0.19), (0.044, 0.25), (0.044, 0.3)]
    h_print("AdBottle", half + [(-u, v) for (u, v) in half[::-1]], g, 0.0125, "h_maroon")
    h_print("AdCap", rrect(-0.056, 0.056, 0.285, 0.33, 0.01, 3), g, 0.019, "h_dark")
    h_print("AdLabel", [(-0.117, -0.17), (0.117, -0.17), (0.114, -0.02), (-0.114, -0.02)], g, 0.019, "h_white")
    h_text("POP!", 0.075, lambda u, v, w: g(u, v, 0.019 + w), 0.0, -0.095, "h_red", bold=0.03, res=3)
    h_print("AdShine", [(-0.085, 0.0), (-0.068, 0.0), (-0.06, 0.1), (-0.075, 0.1)], g, 0.019, "h_white")
    rnd = random.Random(6)
    for k in range(8):   # fizz off the cap
        a, q, r = math.radians(rnd.uniform(35, 115)), rnd.uniform(0.08, 0.24), rnd.uniform(0.011, 0.022)
        h_print("AdFizz", h_disk(r, 10, 0.09 + q * math.cos(a), 0.37 + q * 0.55 * math.sin(a)), f, 0.0125 if k % 2 else 0.0187, "h_maroon")
    ink(h_text("KABLOOIE", 0.135, f, 0.0, 0.7, "h_red", depth=0.0065, bold=0.03, res=4), "neon_ad_red", "h_red", 0.2)
    h_text("NOW WITH LESS", 0.055, f, 0.1, -0.385, "h_maroon", bold=0.02, res=2)
    h_text("SHRAPNEL", 0.072, f, 0.15, -0.495, "h_maroon", bold=0.025, res=2)
    # inside, through the hole: the dead tubes in their holders, black at the ends
    for y in (0.665, 0.92):
        for (a, b, r, mk) in ((-0.43, 0.43, 0.019, "h_tube"), (-0.415, -0.35, 0.0265, "h_dark"), (0.35, 0.415, 0.0265, "h_dark")):
            tb("Tube", pl(a, y - yc, 0.005), pl(b, y - yc, 0.005), r, mk, 14)
        for s in (-1, 1):
            c = pl(s * 0.44, y - yc, 0.0)
            h_box("TubeHolder", c[0] - 0.045, c[0] + 0.028, y - 0.032, y + 0.032, c[2] - 0.014, c[2] + 0.014, "h_white")
    for v in (-0.45, 0.45):   # hinges
        c = pl(0.545, v, 0.045)
        tb("Hinge", (c[0], c[1] - 0.05, c[2]), (c[0], c[1] + 0.05, c[2]), 0.013, "h_alu2", 10)
    # the street side: louvers, a lock, a notice
    q = h_face("-x", (-1.706, yc, -uc))
    for k in range(5):
        bx("Louver", q(0.0, 0.76 - 0.045 * k, 0.0), (0.014, 0.004, 0.3), "h_alu", roll=-35)
    revolve("Lock", [(0.004, 0.0), (0.004, 0.028), (-0.008, 0.026), (-0.01, 0.0)], q(0.4, 0.0, 0.0), "x", "brass", 18)
    h_poster(h_turn(h_face("-x", (-1.706, yc - 0.03, -uc)), 3))


def h_poster(q):
    """LOST, ONE BUS: a home-made notice with tear-off tabs, two of them taken."""
    poly = [(0.25, -0.3), (0.255, 0.3), (0.2, 0.4), (0.04, 0.405), (-0.25, 0.4), (-0.25, -0.3)]
    for k in range(6):
        a = -0.25 + k * 0.0833
        if k in (2, 5):
            poly += [(a + 0.006, -0.303), (a + 0.04, -0.312), (a + 0.077, -0.302)]
        else:
            d = -0.42 - 0.006 * (k % 2)
            poly += [(a + 0.006, -0.301), (a + 0.006, d), (a + 0.077, d - 0.003), (a + 0.077, -0.301)]
    h_print("Notice", poly, q, 0.007, "h_paper")
    f = lambda u, v, w: q(u, v, 0.007 + w)
    h_text("LOST", 0.13, f, 0.0, 0.3, "h_red", bold=0.04, res=4)
    h_print("Picto", rrect(-0.17, 0.17, 0.0, 0.18, 0.035, 4), f, 0.006, "h_yel")
    for k in range(4):
        h_print("PictoWin", rrect(-0.15 + 0.077 * k, -0.085 + 0.077 * k, 0.085, 0.15, 0.008, 1), f, 0.0125, "h_ink")
    for u in (-0.1, 0.1):
        h_print("PictoTire", h_disk(0.034, 16, u, 0.0), f, 0.0125, "h_dark")
    h_text("ONE BUS", 0.07, f, 0.0, -0.1, "h_ink", bold=0.03)
    h_text("ANSWERS TO 13", 0.042, f, 0.0, -0.185, "h_ink", bold=0.02)
    h_text("REWARD: A RIDE", 0.04, f, 0.0, -0.255, "h_ink", bold=0.02)
    for (u, v, d) in ((-0.23, 0.385, 40), (0.235, -0.27, 35)):
        bx("Tape", f(u, v, 0.0), (0.0145, 0.016, 0.055), "h_card", pitch=d)


# ---- litter ----------------------------------------------------------------------------------------
def h_can(c, yaw, mk, crush=0.0, up=False):
    with sub(c, yaw=yaw, pitch=0 if up else 90):
        revolve("Can", [(0.0, 0.0), (0.0, 0.022), (0.008, 0.033), (0.06, 0.033), (0.11, 0.032), (0.12, 0.025), (0.115, 0.021), (0.115, 0.0)], (0, 0, 0), "y", mk, 12,
                deform=lambda p, i, k: (p[0] * (1 - crush * math.sin(math.pi * min(1, max(0, p[1] / 0.12)))), p[1], p[2]))


def h_crumple(c, r, mk, seed):
    """A balled-up bag or paper: a rumpled, faceted lump."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        v.co = V3(tuple(Vector(c) + b2g(n) * r * (1 + 0.5 * noise.noise(n * 2.3 + Vector((seed * 3.7, 0, 0))) + 0.22 * noise.noise(n * 5 + Vector((0, seed, 0))))))
    return obj_from("Crumple", bm, [mk], 22)


def h_news(c, yaw, seed):
    """A blown newspaper page, one end lifting: a headline and a picture."""
    R, c = _rot(yaw), Vector(c)
    us = (-1.0, -0.86, -0.08, 0.08, 0.5, 0.86, 1.0)
    vs = (-1.0, -0.84, -0.6, -0.42, -0.28, -0.14, 0.0, 0.14, 0.28, 0.42, 0.56, 0.72, 1.0)
    bm = bmesh.new()
    G = [[bm.verts.new(V3(tuple(R @ Vector((0.2 * u, 0.008 + 0.05 * max(0.0, u - 0.45) * (1 + v) + 0.02 * abs(noise.noise(Vector((u * 2, v * 2, seed)))) + 0.016 * max(0.0, -v - 0.5), 0.15 * v)) + c))) for v in vs] for u in us]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            q = bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
            if j == 1 and 0 < i < 5:
                q.material_index = 2   # the headline
            elif (i in (3, 4) and 2 < j < 8) or (i == 1 and 2 < j < 11 and j % 2) or (i in (3, 4) and j == 9):
                q.material_index = 1   # a picture, a column of print
    bm.normal_update()
    if sum(x.normal.z for x in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    obj_from("News", bm, ["h_paper", "h_alu", "h_dark"], 60)


def h_litter():
    # the bin, hung off the front right post and knocked askew
    with sub((1.42, 0.52, 0.44), roll=5, pitch=3):
        o = revolve("Bin", [(0.0, 0.0), (0.0, 0.145), (0.015, 0.155), (0.05, 0.162), (0.38, 0.184), (0.4, 0.194), (0.425, 0.19), (0.42, 0.176), (0.1, 0.15), (0.1, 0.0)], (0, 0, 0), "y", "h_bin", 20,
                    mods=lambda i, k: -0.007 if k in (3, 4) and i % 2 == 0 else 0.0)
        grime(o, ["h_bin"], 91, patch=0.3, L=0.16, k=3.0)
        for (x, y, z, r, mk, s) in ((0.03, 0.36, 0.05, 0.085, "h_paper", 1), (-0.07, 0.37, -0.05, 0.075, "h_card", 2), (0.06, 0.39, -0.07, 0.07, "h_dark", 3)):
            h_crumple((x, y, z), r, mk, s)
        h_can((-0.02, 0.41, 0.02), 40, "h_can", 0.1)
        h_box("BinHook", 0.12, 0.2, 0.26, 0.33, 0.06, 0.12, "h_alu2")
    revolve("BinStrap", [(-0.02, 0.0), (-0.02, 0.058), (0.02, 0.058), (0.02, 0.0)], (1.65, 0.83, 0.62), "y", "h_alu2", 16)
    tb("BinArm", (1.62, 0.83, 0.585), (1.55, 0.83, 0.52), 0.016, "h_alu2", 10)
    h_can((-0.45, 0.033, 0.35), 25, "h_can")
    h_can((0.86, 0.033, 0.12), -50, "h_teal", 0.35)
    h_can((-0.72, 0.4885, -0.35), 0, "h_can", up=True)   # still on the bench
    with sub((-1.32, 0.04, 0.2), yaw=65, pitch=90):   # a paper cup, on its side
        o = revolve("Cup", [(0.0, 0.0), (0.0, 0.03), (0.004, 0.032), (0.035, 0.036), (0.07, 0.04), (0.1, 0.043), (0.103, 0.045), (0.106, 0.043), (0.1, 0.039), (0.01, 0.029), (0.01, 0.0)], (0, 0, 0), "y", "h_cup", 14)
        R, org = _XF[0]
        loc = lambda p: R.transposed() @ (p - org)
        paint_rules(o, [("h_band", lambda p, n: min(0.0175 - abs(loc(p).y - 0.0525), math.hypot(loc(p).x, loc(p).z) - 0.0345), ["h_cup"])])
    h_crumple((0.35, 0.046, 0.42), 0.045, "h_paper", 9)
    h_news((-0.75, 0.0, 0.1), 20, 1)
    h_news((0.95, 0.0, -0.28), -35, 2)
    # what is left of the right pane, on the paving and along the sill
    rnd = random.Random(31)
    for k in range(10):
        x, z = rnd.uniform(0.6, 1.5), (-0.6 + abs(rnd.gauss(0, 0.16))) if k % 5 else -0.8 - rnd.uniform(0, 0.05)
        r, a0, tl = rnd.uniform(0.02, 0.07), rnd.uniform(0, 6.28), rnd.uniform(-7, 7)
        pts = [(r * rnd.uniform(0.5, 1.2) * math.cos(a0 + 2.09 * i), r * rnd.uniform(0.5, 1.2) * math.sin(a0 + 2.09 * i)) for i in range(3)]
        with sub((x, 0.008 + abs(math.sin(math.radians(tl))) * r, z), pitch=tl):
            lay = lambda u, v, w: (u, w, v)
            slab("Glass", pts, lay, -0.004, 0.004, "city_glass")
            h_line("Edge", lay, pts + [pts[0]], 0.0035, 0.009, "h_edge")
    for (x, z) in ((-0.5, 0.0), (-0.1, 0.62)):
        revolve("Gum", [(0.0, 0.0), (0.0, 0.016), (0.006, 0.011), (0.0075, 0.0)], (x, 0.0, z), "y", "h_pink", 9)


def bus_stop():
    keep_collision("bus_stop")   # carried over from the old .blend, untouched
    h_posts()
    h_back()
    h_side()
    h_header()
    h_roof()
    h_gutter()
    h_bench()
    h_map()
    h_flag()
    h_adbox()
    h_rot()
    h_litter()
