# dumpster: a front-load trash dumpster with a slanted mouth, 2.0 x 1.25 x 1.5 m. One sheet-steel
# bin, really open, with pressed ribs, hollow fork sleeves, a rim bar, two molded plastic lids and
# casters. Three versions share the d_ tools below: this green one is overfull, its right lid
# flung back; dumpster_b is shut and padlocked, dumpster_c burnt out and off one wheel.
COLORS.update(roles({"d_paint": "green_deep", "d_fade": "trim_green", "d_in": "iron", "d_iron": "gunmetal", "d_lid": "gunmetal", "d_lidf": "trim_charcoal", "d_tire": "black", "d_hub": "steel_dk",
                     "d_bare": "steel", "d_bag": "black", "d_bag2": "trim_charcoal", "d_bagw": "concrete", "d_fill": "black", "d_card": "wood", "d_card2": "cardboard", "d_paper": "paper", "d_ink": "green_deep",
                     "d_warn": "amber", "d_tie": "red_dk", "d_tv": "wood_dk", "d_tv2": "trim_charcoal", "d_glass": "bronze", "d_alu": "steel_lt", "d_can": "red_dk", "d_wet": "black", "d_cheese": "caramel"}))
D_X, D_Z = 0.945, 0.545      # the walls' outside
D_H = Vector((0.0, 1.452, 0.592))    # the lids' hinge rod


def d_top(z):
    """The slanted mouth: exactly the collision block's top."""
    return 1.28 + 0.32 * z / 1.16


def d_band(base, y, loop, mk, hx=D_X, hz=D_Z, r=0.03, ku=14, kv=10):
    """A bar running round the bin: its section [(out, up)], y(z) its height."""
    rings = []
    for (o, up) in loop + loop[:1]:
        rings.append([(a, y(b) + up, b) for (a, b) in dense_rrect(-hx - o, hx + o, -hz - o, hz + o, max(r + o, 0.004), 4, ku, kv)])
    return weld(loft_rings(base, rings, mk, cap=False, sharp=35))


def d_body(paint, cuts=(), t=0.012, rim=None):
    """The sheet-steel bin: one skin round the four walls, the base band, the rim bar, the floor."""
    rings = []
    for k in range(13):
        f = k / 12
        rings.append([(a, 0.18 + f * (d_top(b) - 0.022 - 0.18), b) for (a, b) in dense_rrect(-D_X, D_X, -D_Z, D_Z, 0.03, 4, 20, 12)])
    bm = skin(rings)
    for (f, cand) in cuts:
        opening(bm, f, cand).free()
    out = [shell("Body", bm, paint, "d_in", t, rim)]
    out.append(d_band("Skirt", lambda z: 0.17, [(-0.005, 0.0), (0.012, 0.0), (0.018, 0.006), (0.018, 0.056), (0.004, 0.068), (-0.005, 0.068)], paint))
    out.append(d_band("Rim", d_top, [(-0.02, -0.04), (-0.014, -0.046), (0.029, -0.046), (0.035, -0.04), (0.035, -0.008), (0.027, 0.0), (-0.012, 0.0), (-0.02, -0.008)], paint))
    rb("Floor", -0.935, 0.935, 0.1865, 0.206, -0.535, 0.535, 0.004, "d_iron")
    for s in (-1, 1):
        rb("Skid", s * 0.78 - 0.045, s * 0.78 + 0.045, 0.135, 0.18, -0.5, 0.5, 0.008, "d_iron")
    return out


def d_rib(a, b, out, mk, w=0.05, h=0.027):
    """A pressed stiffener from a to b on a wall: a hat section that runs out flat at both ends."""
    a, b, n = Vector(a), Vector(b), Vector(out)
    d = (b - a).normalized()
    u = d.cross(n)
    ln = (b - a).length
    sec = [(-w, -0.004), (-w, 0.001), (-w * 0.72, 0.8), (-w * 0.6, 1.0), (w * 0.6, 1.0), (w * 0.72, 0.8), (w, 0.001), (w, -0.004)]
    rings = []
    for (s, k) in ((0.0, 0.06), (0.028, 0.92), (0.036, 1.0), (ln - 0.036, 1.0), (ln - 0.028, 0.92), (ln, 0.06)):
        rings.append([tuple(a + d * s + u * p * (0.9 + 0.1 * k) + n * (q if q < 0.01 else q * h * k)) for (p, q) in sec])
    return weld(loft_rings("Rib", rings, mk, sharp=35))


def d_sleeve(s, y0, y1, mk, z=0.46, x1=1.028):
    """A fork sleeve on the side wall s: an open steel tunnel, flared at both mouths."""
    rings = []
    for (g, zs) in ((0.0, (-1, -0.8, 0.8, 1)), (0.009, (1, 0.8, -0.8, -1))):
        for f in zs:
            e = 0.016 if abs(f) == 1 else 0.0
            sec = [(D_X - 0.004 + g * 1.2, y0 - e + g), (x1 + e * 0.6 - 0.012 - g * 0.8, y0 - e + g), (x1 + e * 0.6 - g, y0 - e + 0.012 + g * 0.8),
                   (x1 + e * 0.6 - g, y1 + e - 0.012 - g * 0.8), (x1 + e * 0.6 - 0.012 - g * 0.8, y1 + e - g), (D_X - 0.004 + g * 1.2, y1 + e - g)]
            rings.append([(s * a, b, f * z) for (a, b) in sec])
    return weld(loft_rings("Sleeve", rings + rings[:1], mk, cap=False, sharp=35))


def d_caster(x, z, yaw, r=0.052, wheel=True, leg=0.036, mk="d_iron"):
    with sub((x, 0, z), yaw=yaw):
        rb("CasterPlate", -0.05, 0.05, 0.128, 0.139, -0.05, 0.05, 0.003, mk)
        tb("CasterSwivel", (0, 0.118, 0), (0, 0.13, 0), 0.036, mk, 20)
        rb("CasterYoke", -0.04, 0.04, 0.11, 0.12, -0.03, 0.034, 0.003, mk)
        for s in (-1, 1):
            slab("CasterFork", [(-0.03, 0.1125), (0.034, 0.1125), (0.036, leg + 0.012), (0.026, leg), (0.01, leg), (0.0, leg + 0.012)], lambda u, v, w, s=s: (s * (0.034 + w), v, u), 0.0, 0.006, mk)
        if wheel:
            revolve("CasterTire", [(-0.024, 0.0), (-0.024, r * 0.62), (-0.026, r * 0.9), (-0.018, r), (0.018, r), (0.026, r * 0.9), (0.024, r * 0.62), (0.024, 0.0)], (0, r, 0.018), "x", "d_tire", 28)
            for s in (-1, 1):
                tb("CasterHub", (s * 0.022, r, 0.018), (s * 0.0325, r, 0.018), r * 0.5, "d_hub", 20)
        tb("CasterAxle", (-0.047, r, 0.018), (0.047, r, 0.018), 0.009, "d_hub", 6)


def d_lid(base, x0, x1, place, mk, L=1.215, drop=(0.04, 0.008), front=0.04, cuts=(), inner=None, rows=14, t=0.008):
    """A molded plastic lid from x0 to x1: three raised pads, the edges turned down. Made flat as
    (x, height, -distance from the hinge), holes cut, then bent into place(x, v, h)."""
    w = x1 - x0
    pw = w / 3 - 0.055
    U = [(x0, -drop[0], 0), (x0 + 0.002, -0.008, 0), (x0 + 0.011, 0.0, 0)]
    for k in range(3):
        c = x0 + w * (k + 0.5) / 3
        U += [(c - pw / 2, 0.0, 0), (c - pw / 2 + 0.014, 0.0, 1), (c, 0.0, 1), (c + pw / 2 - 0.014, 0.0, 1), (c + pw / 2, 0.0, 0)]
    U += [(x1 - 0.011, 0.0, 0), (x1 - 0.002, -0.008, 0), (x1, -drop[1], 0)]
    V = [(0.0, 0.0, 0), (0.09, 0.0, 0), (0.106, 0.0, 1)] + [(0.106 + (L - 0.212) * k / rows, 0.0, 1) for k in range(1, rows + 1)] + [(L - 0.09, 0.0, 0), (L - 0.011, 0.0, 0), (L - 0.002, -0.008, 0), (L, -front, 0)]
    bm = skin([[(u, min(du, dv) + 0.02 * pu * pv, -v) for (u, du, pu) in U] for (v, dv, pv) in V], closed=False)
    bm.normal_update()
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    for f in cuts:
        opening(bm, lambda p, f=f: f(p.x, -p.z)).free()
    move(bm, lambda p, n: Vector(place(p.x, -p.z, p.y)))
    return shell(base, bm, mk, inner or mk, t, sharp=42)


def d_shut(lift=lambda u: 0.0):
    """place() of a lid lying on the mouth, lifted at the front by lift(x) degrees."""
    def f(u, v, h):
        a = math.atan2(0.32, 1.16) - math.radians(lift(u))
        return (u, D_H.y - v * math.sin(a) + (h + 0.006) * math.cos(a), D_H.z - v * math.cos(a) - (h + 0.006) * math.sin(a))
    return f


def d_lidwear(lids):
    """Plastic gone chalky at its front edge and scuffed on the raised pads."""
    for k, o in enumerate(lids):
        densify(o, 0.07)
        paint_rules(o, [("d_lidf", lambda p, n: max(0.2 * N3(p, 3, 5 + k) + 0.08 * N3(p, 11, k) - 0.02 - (p.z + 0.56) * 0.5 if p.z < 0.5 else -1.0, 0.8 * N3((p.x * 1.5, p.y, p.z * 0.7), 3.2, 8 + k) - 0.4), ["d_lid"])])


def d_hung(u, v, h):
    """place() of a lid flung over, hanging down the back: its top to the bin."""
    return (u, D_H.y - v, D_H.z + 0.016 - h)


def d_hinge(knuckles, mk="d_iron", kmk="d_lid"):
    tb("HingeRod", (-0.93, D_H.y, D_H.z), (0.93, D_H.y, D_H.z), 0.011, mk, 14)
    for x in (-0.9, 0.0, 0.9):
        slab("HingeLug", [(0.55, 1.395), (0.583, 1.395), (0.608, 1.44), (0.609, 1.46), (0.6, 1.469), (0.585, 1.469), (0.55, 1.438)], lambda u, v, w, x=x: (x + w, v, u), -0.011, 0.011, mk)
    for x in knuckles:
        tb("HingeKnuckle", (x - 0.06, D_H.y, D_H.z), (x + 0.06, D_H.y, D_H.z), 0.019, kmk, 18)


def d_fill(y, mk="d_fill", x0=-0.925, x1=0.925, n=26, seed=0, deep=0.25, low=None):
    """The settled trash: a lumpy surface y(x, z) from wall to wall."""
    rings = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        e = 0.545 if abs(x) < 0.92 else 0.53
        e -= 0.02
        b = [low if low is not None else y(x, z) - deep for z in (e, -e)]
        rings.append([(x, b[0], e), (x, b[1], -e)] + [(x, y(x, z) + 0.05 * N3((x, 0, z), 7, seed) + 0.03 * N3((x, 0, z), 17, seed + 3), z) for z in [-e + 2 * e * k / 14 for k in range(15)]])
    return loft_rings("Fill", rings, mk, sharp=50)


def d_bag(c, r, h, mk, seed, yaw=0.0, pitch=0.0, roll=0.0, tie="d_tie", sides=32):
    """A full trash bag: a slumped sack, its creases running up into the tied neck."""
    prof = [(0.0, 0.0), (0.0, 0.5), (0.05, 0.8), (0.16, 0.97), (0.3, 1.02), (0.45, 0.98), (0.58, 0.86), (0.69, 0.68), (0.78, 0.46), (0.85, 0.27), (0.9, 0.15), (0.94, 0.105), (0.99, 0.15), (1.05, 0.23), (1.07, 0.25), (1.05, 0.12), (1.0, 0.0)]
    ph = seed * 1.7

    def f(p, i, k):
        q = Vector(p)
        t = prof[k][0]
        a = math.atan2(q.z, q.x)
        up = max(0.0, min(1.0, (t - 0.25) / 0.5))
        lump = 1 + 0.2 * N3((math.cos(a), t * 1.6, math.sin(a)), 1.5, seed) + 0.07 * N3((math.cos(a), t * 1.6, math.sin(a)), 4.2, seed + 5)
        fold = 1 + (0.03 + 0.15 * up) * math.sin(a * 8 + ph + 2.4 * math.sin(a * 2 + ph)) * (1.0 if t < 1.0 else 1.4)
        return (q.x * lump * fold + 0.10 * r * t * math.cos(ph), q.y * (1 + 0.10 * N3((math.cos(a), 0, math.sin(a)), 1.2, seed + 9)), q.z * lump * fold + 0.10 * r * t * math.sin(ph))
    with sub(c, yaw, pitch, roll):
        o = revolve("Bag", [(a * h, b * r) for (a, b) in prof], (0, 0, 0), "y", mk, sides, deform=f, sharp=75)
        if tie:
            o2 = 0.10 * r * 0.94
            hoop("BagTie", [(0.922 * h, 0.07 * r), (0.922 * h, 0.15 * r), (0.955 * h, 0.15 * r), (0.955 * h, 0.07 * r)], (o2 * math.cos(ph), 0, o2 * math.sin(ph)), "y", tie, 14)
    return o


def d_carton(c, size, mk, yaw=0.0, pitch=0.0, roll=0.0, flaps=(35, -20, 60, 15)):
    """A cardboard box, open and empty, its four flaps folded out by the given angles."""
    w, h, d = size[0] / 2, size[1], size[2] / 2
    t = 0.004
    with sub(c, yaw, pitch, roll):
        hoopy = [[(a, b, q) for (a, q) in rrect(-w + g, w - g, -d + g, d - g, 0.008, 2)] for (g, b) in ((0.0, 0.0), (0.0, h), (t * 1.6, h), (t * 1.6, 0.018))]
        loft_rings("Carton", hoopy, mk, sharp=30)
        for k, a in enumerate(flaps):
            if a is None:
                continue
            span, off, dep = ((w, d, d * 0.95) if k < 2 else (d, w, d * 0.8))
            with sub((0, 0, 0), yaw=(0, 180, 90, -90)[k]):
                with sub((0, h - 0.002, off - t), pitch=90 - a if False else 0):
                    r_ = math.radians(a)
                    slab("CartonFlap", [(-span + 0.006, 0.0), (span - 0.006, 0.0), (span - 0.02, dep), (-span + 0.02, dep)],
                         lambda u, v, q: (u, v * math.sin(r_) + q * math.cos(r_), v * math.cos(r_) - q * math.sin(r_)), -t * 0.8, t * 0.8, mk)


def d_press(f, skip=("Bag", "Carton"), L=0.07):
    """Bends everything built so far with one map (L: split this fine first), so what is bolted
    together stays together."""
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith(skip) and not o.name.endswith("colonly"):
            if L and o.name.startswith(("Body", "Skirt", "Rim", "Rib", "Band", "Sleeve")):
                densify(o, L)
            for v in o.data.vertices:
                v.co = V3(tuple(f(b2g(v.co))))


def d_dents(dents):
    """[(center, radius, push)]: each pushes what is near it, all the way through the sheet."""
    def f(p):
        q = p.copy()
        for (c, r, push) in dents:
            k = (p - Vector(c)).length / r
            if k < 1:
                q += Vector(push) * (1 - k * k) ** 2
        return q
    return f


def d_paint(objs, paint, fade, seed, streaks=(), patch=0.52, scrapes=()):
    """The bin's wear: sun-faded high up, rust climbing from the base and running from the seams,
    bare scrapes where the truck's forks and the lids hit."""
    def faded(p, n):
        return p.y - d_top(p.z) + 0.1 + 0.12 * N3(p, 1.6, seed + 2) + 0.04 * N3(p, 6, seed) if n.y > -0.5 else -1.0

    def scraped(p, n):
        v = -1.0
        for (c, hx, hy, hz) in scrapes:
            q = max(abs(p.x - c[0]) / hx, abs(p.y - c[1] + 0.25 * (p.z - c[2] + p.x - c[0])) / hy, abs(p.z - c[2]) / hz)
            v = max(v, 1 - q + 0.7 * N3((p.x * 0.5, p.y * 1.4, p.z * 0.5), 9, seed + 4))
        return v - 0.35
    for o in objs:
        grime(o, [paint], seed=seed, low=0.17, low_h=0.085, patch=patch, streaks=streaks, extra=[(fade, faded, [paint]), ("d_bare", scraped, [paint, fade])], inner="d_in" if o.name.startswith("Body") else None, L=0.06)


def d_plate(x, y, w, h, lines, mk="d_paper", ink="d_ink", seed=1, z=-D_Z, t=0.007):
    """A riveted sheet sign on the front, lettered: lines = [(text, height, size, bold)]."""
    pl = lambda u, v, q: (x - u, y + v, z - q)
    o = slab("Plate", rrect(-w / 2, w / 2, -h / 2, h / 2, 0.016, 5), pl, -0.002, t, mk)
    densify(o, 0.04)
    paint_rules(o, [("stain", lambda p, n: N3(p, 9, seed) + 0.4 * N3(p, 25, seed + 3) - 0.3 + 0.2 * max(0.0, 1 - min(math.hypot(abs(p.x - x) - w / 2 + 0.02, abs(p.y - y) - h / 2 + 0.02), 0.05) / 0.05), [mk])])
    for (s, v, size, bold) in lines:
        text_mesh("PlateText", s, size, lambda u, b, q, v=v: pl(u, b + v, q + t - 0.001), 0.0075, ink, bold, res=4 if size > 0.05 else 2)
    for a in (-1, 1):
        for b in (-1, 1):
            tb("PlateRivet", pl(a * (w / 2 - 0.02), b * (h / 2 - 0.02), 0.001), pl(a * (w / 2 - 0.02), b * (h / 2 - 0.02), t + 0.005), 0.0075, "rust", 12, r1=0.005)


def d_sticker(c, n, w, h, mk, ink, marks):
    """A decal on a side wall facing n (+-x): black strokes on it."""
    pl = lambda u, v, q: (c[0] + n * q, c[1] + v, c[2] + n * u * -1)
    slab("Sticker", rrect(-w / 2, w / 2, -h / 2, h / 2, 0.01, 4), pl, -0.001, 0.0062, mk)
    for (s, v, size, bold) in marks:
        text_mesh("StickerText", s, size, lambda u, b, q, v=v: pl(u, b + v, q + 0.0052), 0.0075, ink, bold)


def d_col():
    """Exactly the old collision: one solid block with the slanted top, and the hanging lid."""
    at()
    col_parts([box_pts(-0.98, 0.98, 0.0, 1.12, -0.58, 0.58) + [(-0.98, 1.44, 0.58), (0.98, 1.44, 0.58)], box_pts(0.03, 0.93, 0.25, 1.44, 0.58, 0.64)])


def d_tv(c, yaw, pitch, roll):
    """A little tube television, its screen kicked in."""
    with sub(c, yaw, pitch, roll):
        sec = lambda g, z: [(a, b, z) for (a, b) in rrect(-0.21 + g, 0.21 - g, 0.0 + g * 0.6, 0.34 - g, 0.03, 5)]
        loft_rings("TvCase", [sec(0.035, -0.1), sec(0.03, -0.135), sec(0.012, -0.145), sec(0.0, -0.138), sec(0.0, 0.06), sec(0.012, 0.075), sec(0.055, 0.12), sec(0.075, 0.17), sec(0.085, 0.175)], "d_tv", sharp=35)
        scr = rrect(-0.175, 0.075, 0.06, 0.3, 0.045, 7)
        pl = lambda u, v, w: (u, v, -w)
        frame_ring("TvBezel", scr, pl, 0.09, 0.158, 0.014, "d_tv2", grip=0.012)
        slab("TvTube", offset2d(scr, 0.004), pl, 0.082, 0.112, "d_fill")
        for (a, b, c_) in (((-0.172, 0.1), (-0.165, 0.29), (-0.09, 0.2)), ((-0.15, 0.296), (-0.01, 0.296), (-0.07, 0.22)), ((0.07, 0.28), (0.07, 0.12), (0.0, 0.17)), ((-0.14, 0.064), (0.05, 0.064), (-0.02, 0.13))):
            slab("TvShard", [a, b, c_], pl, 0.118, 0.126, "d_glass")
        for (y, r) in ((0.255, 0.026), (0.185, 0.026), (0.12, 0.013)):
            tb("TvKnob", (0.135, y, -0.135), (0.135, y, -0.165), r, "d_alu", 22, r1=r * 0.85)
        for k in range(4):
            rb("TvGrille", 0.105, 0.168, 0.04 + 0.014 * k, 0.046 + 0.014 * k, -0.152, -0.14, 0.002, "d_tv2")


def d_can(c, yaw, mk, crush=0.0, pitch=0.0):
    with sub(c, yaw, pitch):
        revolve("Can", [(-0.056, 0.0), (-0.056, 0.02), (-0.058, 0.024), (-0.05, 0.031), (0.046, 0.031), (0.056, 0.025), (0.058, 0.025), (0.055, 0.022), (0.053, 0.0)], (0, 0.031, 0), "x", mk, 24,
                deform=lambda p, i, k: (p[0], 0.031 + (p[1] - 0.031) * (1 - crush * math.exp(-(p[0] / 0.025) ** 2)) if p[1] > 0.031 else p[1], p[2]))


def d_pizza(c, yaw, pitch, roll, gape=24):
    """A pizza box, half open, one slice left."""
    with sub(c, yaw, pitch, roll):
        w = 0.17
        tray = [[(a, b, q) for (a, q) in rrect(-w + g, w - g, -w + g, w - g, 0.006, 2)] for (g, b) in ((0.004, 0.0), (0.0, 0.035), (0.006, 0.035), (0.009, 0.007))]
        loft_rings("PizzaTray", tray, "d_card2", sharp=30)
        with sub((0, 0.037, w - 0.002), pitch=gape):
            rb("PizzaLid", -w, w, 0.0, 0.007, -2 * w, 0.0, 0.002, "d_card2")
            slab("PizzaLogo", [(0.11 * math.cos(2 * math.pi * k / 36), -w + 0.11 * math.sin(2 * math.pi * k / 36)) for k in range(36)], lambda u, v, q: (u, q, v), 0.0065, 0.0138, "d_tie")
            text_mesh("PizzaText", "SAL'S", 0.06, lambda u, v, q: (-u, 0.0125 + q, -w + v * -1 * -1), 0.0075, "d_paper", 0.004)
        slab("PizzaSlice", [(-0.07, -0.09), (0.0, -0.11), (0.07, -0.09), (0.0, 0.11)], lambda u, v, q: (u, 0.004 + q, v), 0.0028, 0.018, "d_cheese")


def dumpster():
    at()
    body = d_body("d_paint")
    for s in (-1, 1):
        for x in (-0.82, -0.42, 0.42, 0.82):
            zz = s * D_Z
            body.append(d_rib((x, 0.232, zz), (x, d_top(zz) - 0.05, zz), (0, 0, s), "d_paint"))
        body.append(d_sleeve(s, 0.62, 0.84, "d_paint"))
        for z in (-0.3, 0.3):
            body.append(d_rib((s * D_X, 0.232, z), (s * D_X, 0.63, z), (s, 0, 0), "d_paint"))
            body.append(d_rib((s * D_X, 0.83, z), (s * D_X, d_top(z) - 0.05, z), (s, 0, 0), "d_paint"))
        for z in (-0.42, 0.42):
            d_caster(s * 0.78, z, {(-1, -0.42): 25, (1, -0.42): -40, (-1, 0.42): 100, (1, 0.42): 10}[(s, z)])
        revolve("Trunnion", [(-0.004, 0.0), (-0.004, 0.055), (0.006, 0.055), (0.012, 0.05), (0.012, 0.028), (0.07, 0.028), (0.078, 0.022), (0.078, 0.0)] if s > 0 else
                [(0.004, 0.0), (0.004, 0.055), (-0.006, 0.055), (-0.012, 0.05), (-0.012, 0.028), (-0.07, 0.028), (-0.078, 0.022), (-0.078, 0.0)], (s * D_X, 1.02, 0.0), "x", "d_iron", 24)
    d_fill(lambda x, z: d_top(z) - 0.2 + 0.07 * math.exp(-((x - 0.5) / 0.35) ** 2 - (z / 0.35) ** 2), seed=4)
    d_press(d_dents([((0.6, 0.42, -0.56), 0.34, (0, 0, 0.05)), ((-0.95, 1.0, -0.5), 0.22, (0.03, -0.01, 0.02)), ((0.3, 1.12, -0.58), 0.22, (0, -0.02, 0.022)), ((0.98, 0.5, 0.3), 0.3, (-0.04, 0, 0))]))
    d_paint(body, "d_paint", "d_fade", 3, streaks=[((-0.6, 0.62, -D_Z), 0.42, 0.028), ((0.6, 0.7, -D_Z), 0.4, 0.034), ((-D_X, 0.7, -0.1), 0.45, 0.04), ((D_X, 0.64, 0.12), 0.4, 0.035), ((0.1, 0.8, D_Z), 0.5, 0.04), ((-0.62, 0.7, D_Z), 0.5, 0.03)],
            scrapes=[((s * 1.0, 0.73, -0.36), 0.12, 0.13, 0.16) for s in (-1, 1)] + [((0.45, 0.4, -0.57), 0.3, 0.07, 0.05), ((-0.3, 1.1, -0.57), 0.35, 0.05, 0.05)])
    # the sign and the decals
    d_plate(0.0, 0.8, 0.62, 0.33, [("VALLEY", 0.088, 0.098, 0.006), ("HAULING", -0.017, 0.092, 0.005), ("YOUR MESS, OUR PLEASURE", -0.112, 0.034, 0.001)])
    d_sticker((-D_X, 0.4, 0.0), -1, 0.26, 0.15, "d_warn", "d_fill", [("CAUTION", 0.028, 0.042, 0.002), ("DO NOT CLIMB", -0.032, 0.0225, 0.0005)])
    d_sticker((D_X, 0.4, 0.0), 1, 0.24, 0.14, "d_paper", "d_ink", [("6 YD", 0.0, 0.075, 0.003)])
    tb("DrainPlug", (0.62, 0.275, -D_Z + 0.004), (0.62, 0.275, -D_Z - 0.02), 0.032, "d_iron", 6)
    tb("DrainCollar", (0.62, 0.275, -D_Z + 0.004), (0.62, 0.275, -D_Z - 0.009), 0.044, "d_iron", 24)
    # lids: the left one shut and sagging, the right one over the back
    sag = d_shut(lambda u: 0.0)
    bow = lambda u, v, h: tuple(Vector(sag(u, v, h)) - Vector((0, 0.012 * math.sin(math.pi * min(1, v / 1.2)) * math.sin(math.pi * max(0, min(1, (u + 0.98) / 0.97))), 0)))
    lids = [d_lid("Lid", -0.99, -0.012, bow, "d_lid"), d_lid("LidHung", 0.03, 0.93, d_hung, "d_lid", L=1.19, front=0.03, drop=(0.03, 0.03))]
    d_lidwear(lids)
    d_hinge((-0.78, -0.22, 0.22, 0.78))
    with sub(sag(-0.5, 1.16, 0.0), pitch=-math.degrees(math.atan2(0.32, 1.16))):
        sweep_tube("LidGrip", [(-0.09, -0.004, 0.0), (-0.085, 0.022, 0.0), (-0.07, 0.032, 0.0), (0.07, 0.032, 0.0), (0.085, 0.022, 0.0), (0.09, -0.004, 0.0)], 0.009, "d_lid", 12)
    # --- the load: settled trash wall to wall, and what was thrown on top of it ---------------------------
    d_bag((0.13, 0.86, -0.28), 0.2, 0.3, "d_bag", 1, pitch=-16, roll=8)
    d_bag((0.72, 0.87, -0.32), 0.2, 0.33, "d_bagw", 2, yaw=50, roll=-14)
    d_bag((0.76, 1.0, 0.02), 0.185, 0.3, "d_bag2", 3, yaw=140, roll=-12, tie="d_warn")
    d_bag((0.7, 1.08, 0.33), 0.2, 0.32, "d_bag", 4, yaw=20, pitch=14)
    d_bag((0.17, 1.06, 0.34), 0.19, 0.31, "d_bag2", 5, pitch=18, roll=12)
    d_tv((0.4, 1.17, 0.06), 24, 12, 9)
    d_pizza((0.42, 1.09, -0.37), 12, -13, 4, 13)
    d_carton((0.3, 0.98, 0.16), (0.3, 0.22, 0.24), "d_card", 12, 4, -10)
    d_bag((1.22, 0.0, -0.3), 0.2, 0.34, "d_bag", 6, yaw=30)
    d_can((0.78, 0.0, -0.82), 35, "d_can", 0.5)
    d_can((0.98, 0.0, -0.72), -50, "d_alu")
    blot("Leak", (0.52, 0.0, -0.74), 0.42, 0.3, 7.7, "d_wet", 0.03, 0.35)
    for (x, z, n, h, sd) in ((-0.99, 0.42, 9, 0.2, 11), (-0.9, -0.5, 7, 0.14, 12), (0.95, 0.55, 8, 0.18, 13)):
        weeds((x, 0.0, z), n, h, 4400 + sd)
    d_col()
