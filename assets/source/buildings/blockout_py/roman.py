# Parts shared by the Roman buildings (bank, library_roman): run by their *_detail.py in the building's
# namespace, after detail.py. Visual only: none of it collides. The helpers read H (the wall tops) and
# SPOTS (furniture_spots) from that namespace when they run.


def _g(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def disc(W, a, y, r, d0, d1, mk, base="Disc", n=20):
    return W.pts(base, [(a + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), d)
                        for i in range(n) for d in (d0, d1)], mk)


def lathe(base, cx, cz, prof, mk, n=16):
    """A stack of cones: one hull per step of the profile [(y, r), ...]."""
    for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
        _hull(base, [(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n))
                     for (y, r) in ((y0, r0), (y1, r1)) for i in range(n)], mk, False)


def fluted(cx, cz, rings, flutes=16, depth=0.1):
    """A fluted shaft (one open mesh: its ends sit in the base and the capital). rings [(y, r)]."""
    bm = bmesh.new()
    m = flutes * 2
    vs = [[bm.verts.new(g2b((cx + r * (1.0 if i % 2 == 0 else 1.0 - depth) * math.cos(2 * math.pi * i / m), y,
                             cz + r * (1.0 if i % 2 == 0 else 1.0 - depth) * math.sin(2 * math.pi * i / m)))) for i in range(m)]
          for (y, r) in rings]
    for k in range(len(rings) - 1):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((vs[k][i], vs[k + 1][i], vs[k + 1][j], vs[k][j]))
    bm.normal_update()
    f = next(iter(bm.faces))
    ctr = g2b((cx, 0.0, cz))
    v = f.calc_center_median() - ctr
    if f.normal.x * v.x + f.normal.y * v.y < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    nm = _name("Shaft")
    me = bpy.data.meshes.new(nm)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat("city_marble"))
    ob_ = bpy.data.objects.new(nm, me)
    S["coll"].objects.link(ob_)
    return ob_


def ionic_column(cx, cz, r, top, axis, through=()):
    """A fluted Ionic column over a collision column of radius r, 0..top: plinth, Attic base, shaft,
    scrolled capital (its scrolls run along `axis`), abacus. through: ceiling / floor heights it
    passes, each with a collar [(underside, floor top)]."""
    k, u = r / 0.45, top - 7.4
    box("Plinth", cx - 0.55 * k, cx + 0.55 * k, 0.0, 0.16, cz - 0.55 * k, cz + 0.55 * k, "city_marble", collide=False)
    lathe("Torus", cx, cz, [(0.16, 0.5 * k), (0.2, 0.54 * k), (0.28, 0.54 * k), (0.32, 0.5 * k)], "city_marble", 20)
    lathe("Torus", cx, cz, [(0.32, 0.465 * k), (0.4, 0.465 * k)], "city_marble", 20)
    lathe("Torus", cx, cz, [(0.4, 0.48 * k), (0.43, 0.5 * k), (0.48, 0.5 * k), (0.51, 0.47 * k)], "city_marble", 20)
    fluted(cx, cz, [(0.5, 0.455 * k), (2.6, 0.452 * k), (4.8, 0.432 * k), (6.72 + u, 0.395 * k)])
    for (y0, y1) in through:
        lathe("Collar", cx, cz, [(y0 - 0.1, 0.48 * k), (y0, 0.54 * k)], "city_marble", 20)
        lathe("Collar", cx, cz, [(y1, 0.54 * k), (y1 + 0.1, 0.48 * k)], "city_marble", 20)
    lathe("Necking", cx, cz, [(6.68 + u, 0.43 * k), (6.76 + u, 0.43 * k)], "city_marble", 20)
    lathe("Necking", cx, cz, [(6.76 + u, 0.39 * k), (6.92 + u, 0.39 * k)], "city_marble", 20)
    lathe("Echinus", cx, cz, [(6.92 + u, 0.4 * k), (7.0 + u, 0.5 * k), (7.08 + u, 0.54 * k), (7.2 + u, 0.54 * k)], "city_marble", 20)
    Q = (lambda a, b: (cx + a, 7.03 + u, cz + b)) if axis == "x" else (lambda a, b: (cx + b, 7.03 + u, cz + a))
    for s in (-1, 1):  # the scrolls, front to back
        b = s * 0.46 * k
        tube("Volute", Q(-0.5 * k, b), Q(0.5 * k, b), 0.175 * k, "city_marble", 16)
        for e in (-1, 1):
            tube("VoluteRim", Q(e * 0.5 * k, b), Q(e * (0.5 * k + 0.03), b), 0.125 * k, "city_stone", 14)
            tube("VoluteEye", Q(e * (0.5 * k + 0.03), b), Q(e * (0.5 * k + 0.06), b), 0.055 * k, "gold", 10)
    for (h, y0, y1) in ((0.6 * k, 7.2 + u, 7.31 + u), (0.65 * k, 7.31 + u, top)):
        box("Abacus", cx - h, cx + h, y0, y1, cz - h, cz + h, "city_marble", collide=False)


def ashlar(W, a0, a1, c0, c1, g, pilasters, holes=()):
    """A Roman building's plain wall: a rusticated base, string courses, a dentilled cornice (only
    c0..c1) and pilasters [(a, top)]. g = 1: this wall owns its corners (its courses wrap them)."""
    for k in range(4):  # the rusticated base
        d = 0.05 + (0.025 if k % 2 else 0.0)
        band(W, a0 - g * d, a1 + g * d, 0.25 * k + (0.02 if k else 0.0), 0.25 * k + 0.25, d, "city_stone", holes)
    band(W, a0 - g * 0.09, a1 + g * 0.09, 1.0, 1.09, 0.09, "city_stone", holes)
    band(W, a0 - g * 0.05, a1 + g * 0.05, 3.98, 4.16, 0.05, "city_stone", holes)
    for (y0, y1, d) in ((H - 0.55, H - 0.42, 0.05), (H - 0.42, H - 0.22, 0.11), (H - 0.22, H - 0.07, 0.17)):
        W.box("Cornice", c0 - g * d, c1 + g * d, y0, y1, 0.0, d, "city_stone")
    a = c0 + 0.1
    while a + 0.14 < c1:
        W.box("Dentil", a, a + 0.14, H - 0.64, H - 0.55, 0.0, 0.09, "city_stone")
        a += 0.32
    for (a, top) in pilasters:
        W.box("Pilaster", a, a + 0.6, 1.09, top - 0.3, 0.0, 0.075, "city_stone")
        W.box("PilasterBase", a - 0.05, a + 0.65, 1.09, 1.32, 0.0, 0.115, "city_stone")
        W.box("PilasterCap", a - 0.04, a + 0.64, top - 0.3, top - 0.2, 0.0, 0.1, "city_stone")
        W.box("PilasterCap", a - 0.08, a + 0.68, top - 0.2, top, 0.0, 0.135, "city_stone")


def open_book(W, a, y, r, d):
    """A carved open book, 2r wide, on a face (d: how far out its ground stands)."""
    for s in (-1, 1):
        W.pts("BookCarved", [(a + s * p, y + q, d + e) for (p, q) in ((0.0, -0.5 * r), (0.0, 0.42 * r), (r, 0.5 * r), (r, -0.42 * r)) for e in (0.0, 0.05 if p else 0.025)], "city_stone")
        for k in range(4):
            q = y + (0.3 - 0.2 * k) * r
            W.pts("BookLine", [(a + s * p, q + t + 0.06 * p, d + e) for p in (0.15 * r, 0.85 * r) for t in (0.0, 0.05 * r) for e in (0.02, 0.066)], "gold")
    W.box("BookSpine", a - 0.03, a + 0.03, y - 0.54 * r, y + 0.46 * r, d, d + 0.075, "gold")


def relief(W, a0, a1, y0, y1, emblem=""):
    """A framed stone panel; emblem "coin" (a carved penny) or "book" (an open book) in it."""
    for (p0, p1, q0, q1) in ((a0, a1, y0, y0 + 0.09), (a0, a1, y1 - 0.09, y1), (a0, a0 + 0.09, y0 + 0.09, y1 - 0.09), (a1 - 0.09, a1, y0 + 0.09, y1 - 0.09)):
        W.box("PanelMould", p0, p1, q0, q1, 0.0, 0.045, "city_marble")
    W.box("PanelField", a0 + 0.09, a1 - 0.09, y0 + 0.09, y1 - 0.09, 0.0, 0.015, "city_marble")
    a, y = (a0 + a1) / 2, (y0 + y1) / 2
    if emblem == "book":
        open_book(W, a, y, 0.62, 0.015)
    if emblem == "coin":
        disc(W, a, y, 0.52, 0.015, 0.05, "city_stone", "Coin", 24)
        disc(W, a, y, 0.43, 0.05, 0.065, "city_marble", "CoinField", 24)
        W.box("CoinP", a - 0.14, a - 0.05, y - 0.26, y + 0.26, 0.065, 0.09, "city_stone")
        for (p0, p1, q0, q1) in ((-0.05, 0.16, 0.17, 0.26), (-0.05, 0.16, -0.04, 0.05), (0.09, 0.17, 0.05, 0.17)):
            W.box("CoinP", a + p0, a + p1, y + q0, y + q1, 0.065, 0.09, "city_stone")


def aedicule(W, mc, tymp):
    """A 2 x 2.8 m doorway's surround, middle mc: marble pilasters, a pediment (tympanum `tymp`), a
    bronze wall lamp either side (only the low-a one lives: its light is the caller's, at
    W.P(mc - 2.0, 2.32, 0.36))."""
    for s in (-1, 1):
        a = mc + s * 1.36
        W.box("DoorPilaster", a - 0.17, a + 0.17, 0.3, 3.02, 0.0, 0.1, "city_marble")
        W.box("DoorPilBase", a - 0.21, a + 0.21, 0.03, 0.3, 0.0, 0.14, "city_marble")
        W.box("DoorPilCap", a - 0.21, a + 0.21, 3.02, 3.14, 0.0, 0.14, "city_marble")
        b = mc + s * 2.0
        W.box("SconcePlate", b - 0.07, b + 0.07, 2.05, 2.45, 0.0, 0.03, "brass")
        W.box("SconceArm", b - 0.02, b + 0.02, 2.16, 2.2, 0.03, 0.2, "brass")
        ball("SconceGlobe", W.P(b, 2.32, 0.2), 0.12, "lit" if s < 0 else "bulb_dead", 6, 12)
    W.box("DoorEntab", mc - 1.62, mc + 1.62, 3.14, 3.42, 0.0, 0.12, "city_marble")
    W.box("DoorGeison", mc - 1.74, mc + 1.74, 3.42, 3.52, 0.0, 0.2, "city_marble")
    W.pts("DoorTympanum", [(a, y, d) for (a, y) in ((mc - 1.6, 3.52), (mc + 1.6, 3.52), (mc, 4.14)) for d in (0.0, 0.1)], tymp)
    for s in (-1, 1):
        W.pts("DoorRaking", [(a, y, d) for (a, y) in ((mc + s * 1.76, 3.52), (mc + s * 1.76, 3.63), (mc, 4.18), (mc, 4.32)) for d in (0.0, 0.18)], "city_marble")


def low_rubble(c, rad, seed, n, bricks, mk="city_stone"):
    """Walk-through rubble: chunks small and low enough to need no collision (under 0.4 m across)."""
    q = rnd(seed)
    for _k in range(n):
        t, d = q.uniform(0, 2 * math.pi), rad * math.sqrt(q.random())
        x, z = c[0] + d * math.cos(t), c[2] + d * math.sin(t)
        if clear_of(SPOTS, x, c[1], z):
            blob("Rubble", (x, c[1], z), q.uniform(0.06, 0.16), q.choice((mk, mk, "concrete")), q.randint(0, 99999), squash=0.8)
    for _k in range(bricks):
        t, d = q.uniform(0, 2 * math.pi), rad * 1.2 * math.sqrt(q.random())
        x, z = c[0] + d * math.cos(t), c[2] + d * math.sin(t)
        if clear_of(SPOTS, x, c[1], z):
            obox("Brick", (x, c[1] + 0.04, z), (0.11, 0.035, 0.055), q.choice(("brick", "brick_dk")), yaw=q.uniform(0, 180), roll=q.uniform(-12, 12))


def portrait(W, a, y, w, h, mk):
    W.box("PortraitFrame", a - w / 2, a + w / 2, y - h / 2, y + h / 2, 0.0, 0.045, "gold")
    W.box("Portrait", a - w / 2 + 0.08, a + w / 2 - 0.08, y - h / 2 + 0.08, y + h / 2 - 0.08, 0.045, 0.055, mk)
    W.box("PortraitCoat", a - 0.19, a + 0.19, y - h / 2 + 0.08, y - 0.08, 0.055, 0.064, "black")
    disc(W, a, y + 0.08, 0.13, 0.055, 0.067, "beige", "PortraitFace", 14)
    W.box("PortraitHat", a - 0.15, a + 0.15, y + 0.17, y + 0.2, 0.067, 0.076, "black")


def exit_sign(W, a, y, right):
    """A lit EXIT box on an inner face; right: +1 / -1, which way along the wall the reader's right is."""
    W.box("ExitSign", a - 0.34, a + 0.34, y - 0.14, y + 0.14, 0.0, 0.07, "black")
    W.box("ExitSignLit", a - 0.3, a + 0.3, y - 0.11, y + 0.11, 0.07, 0.08, "exit")
    for (k, rows) in enumerate(("111 100 110 100 111", "101 101 010 101 101", "111 010 010 010 111", "111 010 010 010 010")):
        for (j, row) in enumerate(rows.split()):
            for run in {"111": [(0, 3)], "110": [(0, 2)], "100": [(0, 1)], "010": [(1, 2)], "101": [(0, 1), (2, 3)]}[row]:
                e0, e1 = sorted(a + right * (-0.245 + 0.13 * k + 0.033 * e) for e in run)
                W.box("ExitLetter", e0, e1, y + 0.055 - 0.033 * j, y + 0.088 - 0.033 * j, 0.08, 0.086, "black")


def caved_roof(x0, x1, z0, z1, seed, top=8.0):
    """The edges of a hole in a roof (its top face at `top`): broken joists and torn felt hanging in."""
    r = rnd(seed)
    n = max(2, int(round((z1 - z0) / 0.5)))
    for k in range(n):
        z = z0 + 0.28 + k * 0.48
        for (e, s) in ((x0, 1), (x1, -1)):
            L = r.uniform(0.18, 0.65)
            p0, p1 = sorted((e - s * 0.02, e + s * L))
            box("Joist", p0, p1, top - 0.26, top - 0.08, z - 0.05, z + 0.05, "city_wood_dark", collide=False)
    for (ax, e, u0, u1, s) in (("x", z0, x0, x1, -1), ("x", z1, x0, x1, 1), ("z", x0, z0, z1, -1), ("z", x1, z0, z1, 1)):
        u = u0
        while u < u1 - 0.15:
            Lf = min(r.uniform(0.3, 0.6), u1 - u)
            tip = r.uniform(14, 34)
            c = (u + Lf / 2, top - 0.05, e - s * 0.1) if ax == "x" else (e - s * 0.1, top - 0.05, u + Lf / 2)
            h = (Lf / 2, 0.012, 0.12) if ax == "x" else (0.12, 0.012, Lf / 2)
            obox("Flap", c, h, "roof", pitch=(tip * s if ax == "x" else 0), roll=(-tip * s if ax == "z" else 0),
                 pivot=((u + Lf / 2, top - 0.03, e) if ax == "x" else (e, top - 0.03, u + Lf / 2)))
            u += Lf + r.uniform(0.02, 0.2)


def chandelier(c, top, dead=(), energy=1.9, rng=8.0):
    """An eight-armed brass chandelier, hub at c, hung from `top`; dead: the arms with dead bulbs."""
    tube("ChandRod", (c[0], top, c[2]), c, 0.018, "brass", 8)
    lathe("ChandRose", c[0], c[2], [(top - 0.1, 0.1), (top, 0.24)], "brass", 14)
    lathe("ChandHub", c[0], c[2], [(c[1] - 0.18, 0.05), (c[1] - 0.06, 0.15), (c[1] + 0.1, 0.12), (c[1] + 0.22, 0.04)], "brass", 14)
    for k in range(8):
        t = 2 * math.pi * k / 8 + 0.2
        ex, ez = c[0] + 0.72 * math.cos(t), c[2] + 0.72 * math.sin(t)
        mx, mz = c[0] + 0.4 * math.cos(t), c[2] + 0.4 * math.sin(t)
        tube("ChandArm", c, (mx, c[1] - 0.14, mz), 0.018, "brass", 6)
        tube("ChandArm", (mx, c[1] - 0.14, mz), (ex, c[1] + 0.02, ez), 0.018, "brass", 6)
        lathe("ChandCup", ex, ez, [(c[1] + 0.0, 0.03), (c[1] + 0.06, 0.08)], "brass", 10)
        ball("ChandBulb", (ex, c[1] + 0.15, ez), 0.095, "bulb_dead" if k in dead else "bulb", 5, 10)
    ball("ChandBulb", (c[0], c[1] - 0.27, c[2]), 0.11, "bulb", 5, 12)
    fixture_light("bulb", (c[0], c[1] - 0.42, c[2]), energy=energy, rng=rng)


def pendant(x, z, top, drop, live=True, state="on", energy=1.2, rng=5.5):
    """A green-shaded pendant on a brass rod, `drop` long, with its light."""
    y = top - drop
    tube("PendantRod", (x, top, z), (x, y, z), 0.012, "brass", 6)
    lathe("PendantShade", x, z, [(y - 0.25, 0.3), (y - 0.05, 0.12), (y + 0.03, 0.06)], "green_paint", 14)
    ball("PendantBulb", (x, y - 0.26, z), 0.09, "bulb" if live else "bulb_dead", 5, 10)
    if live:
        fixture_light("bulb", (x, y - 0.41, z), state, energy=energy, rng=rng)


def lantern(x, z, top, y):
    """The portico's lantern, its foot at y, chained to `top`."""
    tube("LanternChain", (x, top, z), (x, y + 0.76, z), 0.014, "steel_dk", 6)
    lathe("LanternCap", x, z, [(y + 0.54, 0.26), (y + 0.76, 0.05)], "brass", 8)
    lathe("LanternGlobe", x, z, [(y + 0.12, 0.14), (y + 0.24, 0.19), (y + 0.54, 0.19)], "lit", 12)
    lathe("LanternFoot", x, z, [(y, 0.05), (y + 0.12, 0.18)], "brass", 8)
    for k in range(6):
        t = 2 * math.pi * k / 6
        px, pz = x + 0.205 * math.cos(t), z + 0.205 * math.sin(t)
        tube("LanternBar", (px, y + 0.11, pz), (px, y + 0.56, pz), 0.012, "brass", 6)
    fixture_light("bulb", (x, y - 0.1, z), energy=1.5, rng=6.5)
