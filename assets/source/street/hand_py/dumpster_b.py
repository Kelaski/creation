# dumpster_b: the blue one, shut. Stiffened by bands running round it, a sliding door in its left
# side left ajar, the right lid chained down, the left one riding up on one bag too many, broken
# down cartons stood behind it. Stenciled CARDBOARD ONLY, which nobody ever read.
exec(open(ROOT + "assets/source/street/hand_py/dumpster.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"d_blue": "navy", "d_bluef": "trim_navy", "d_spray": "pink", "d_cloth": "maroon", "d_steel": "steel_dk", "d_lock": "brass", "d_sten": "stone", "d_tape": "caramel"}))


def d_links(path, mk, r=0.017, t=0.0042):
    """A chain laid along a path: oval links, every other one turned on edge."""
    pts = [Vector(p) for p in path]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a).normalized()
        n = Vector((0, 0, -1))
        n = (n - d * n.dot(d)).normalized()
        u = d.cross(n) if k % 2 else n
        half = (b - a).length / 2 + t
        c = (a + b) / 2
        loop = []
        for i in range(14):
            g = 2 * math.pi * i / 14
            e = 1 if math.cos(g) >= 0 else -1
            loop.append(tuple(c + d * (math.cos(g) * r * 0.62 + e * (half - r * 0.62)) + u * math.sin(g) * r * 0.62))
        rings = []
        for i in range(14):
            p, q = Vector(loop[i]), Vector(loop[(i + 1) % 14]) - Vector(loop[i - 1])
            q.normalize()
            w = d.cross(u)
            v = q.cross(w).normalized()
            rings.append([tuple(p + (w * math.cos(2 * math.pi * j / 6) + v * math.sin(2 * math.pi * j / 6)) * t) for j in range(6)])
        weld(loft_rings("ChainLink", rings + rings[:1], mk, cap=False, sharp=80))


def dumpster_b():
    at()
    hole = lambda p: sd_rrect(p.z, p.y, -0.3, 0.3, 0.565, 0.925, 0.03)
    body = d_body("d_blue", cuts=[(hole, lambda f: b2g(f.calc_center_median()).x < -0.9)])
    sec = [(-0.004, -0.036), (0.0, -0.036), (0.023, -0.022), (0.027, -0.016), (0.027, 0.016), (0.023, 0.022), (0.0, 0.036), (-0.004, 0.036)]
    for y in (0.5, 1.0):
        body.append(d_band("Band", lambda z, y=y: y, sec, "d_blue"))
    for s in (-1, 1):
        body.append(d_sleeve(s, 0.27, 0.442, "d_blue"))
        for z in (-0.42, 0.42):
            d_caster(s * 0.78, z, {(-1, -0.42): -70, (1, -0.42): 15, (-1, 0.42): 40, (1, 0.42): -120}[(s, z)])
    # the load stands behind the open door
    d_fill(lambda x, z: d_top(z) - 0.17 + (0.1 * math.exp(-((x + 0.5) / 0.3) ** 2 - ((z + 0.25) / 0.2) ** 2)), seed=8, x0=-0.86, x1=0.9, low=0.22)
    d_press(d_dents([((0.95, 0.75, -0.1), 0.24, (-0.035, 0, 0)), ((-0.86, 1.12, -0.58), 0.24, (0.01, -0.015, 0.02)), ((-0.96, 0.2, 0.5), 0.2, (0.03, 0.0, -0.02)), ((0.45, 1.1, 0.58), 0.3, (0, 0, -0.03))]), skip=("Bag", "Fill"))
    d_paint(body, "d_blue", "d_bluef", 21, patch=0.6, streaks=[((-0.9, 0.98, -D_Z), 0.3, 0.03), ((0.86, 0.48, -D_Z), 0.26, 0.03), ((0.1, 0.48, -D_Z), 0.2, 0.025), ((D_X, 0.98, 0.3), 0.4, 0.035), ((-0.5, 0.98, D_Z), 0.45, 0.04), ((0.6, 0.98, D_Z), 0.3, 0.03), ((-D_X, 0.55, 0.36), 0.35, 0.03)],
            scrapes=[((s * 1.0, 0.36, -0.36), 0.12, 0.11, 0.16) for s in (-1, 1)] + [((0.0, 1.0, -0.575), 0.5, 0.03, 0.02), ((-0.3, 0.5, -0.575), 0.4, 0.028, 0.02)])
    # the tag, sprayed on: a crown, a word nobody can read, its drips
    crown = [(0.0, 0.0), (0.02, 0.15), (0.07, 0.06), (0.11, 0.19), (0.15, 0.06), (0.2, 0.15), (0.22, 0.0), (0.0, 0.0)]
    word = [(0.28, 0.19), (0.4, 0.2), (0.29, 0.02), (0.43, 0.03), (0.5, 0.19), (0.56, 0.03), (0.6, 0.12), (0.5, 0.1)]
    lines = [[(-0.225 - x, 0.61 + y) for (x, y) in l] for l in (crown, word, [(0.05, -0.01), (0.05, -0.06)], [(0.18, -0.01), (0.18, -0.09)], [(0.35, 0.02), (0.35, -0.05)])]

    def tag(p):
        best = 1.0
        for k, l in enumerate(lines):
            for a, b in zip(l, l[1:]):
                a, b, q = Vector(a), Vector(b), Vector((p.x, p.y))
                t = max(0.0, min(1.0, (q - a).dot(b - a) / (b - a).length_squared))
                best = min(best, (q - a - (b - a) * t).length + (0.007 if k > 1 else 0.0))
        return 0.0125 - best if p.z < -0.5 else -1.0
    densify(body[0], 0.045)
    fine(body[0], tag, 0.011, 0.035)
    paint_rules(body[0], [("d_spray", lambda p, n: tag(p), ["d_blue", "d_bluef", "stain", "rust", "d_bare"])], inner="d_in")
    for (s, y, size) in (("CARDBOARD", 0.82, 0.106), ("ONLY", 0.67, 0.15)):
        text_mesh("Stencil", s, size, lambda u, v, w, y=y: (0.24 - u, y + v, -D_Z - w), 0.0068, "d_sten", 0.004, res=4)
    d_plate(0.0, 0.37, 0.4, 0.15, [("VALLEY HAULING", 0.026, 0.034, 0.0015), ("YOUR MESS, OUR PLEASURE", -0.035, 0.022, 0.0005)], ink="d_blue")
    # --- the side door, slid half open -----------------------------------------------------------------------
    for (y, v) in ((0.545, 1), (0.945, -1)):
        loft_rings("DoorRail", [[(-D_X - a, y + v * b, z) for (a, b) in ((-0.004, -0.007), (0.03, -0.007), (0.03, 0.014), (0.0245, 0.014), (0.0245, -0.001), (-0.004, -0.001))] for z in (-0.42, 0.532)], "d_steel", sharp=25)
    dz0, dz1 = -0.12, 0.5
    o = slab("Door", rrect(dz0, dz1, 0.5475, 0.9425, 0.01, 3), lambda u, v, w: (-D_X - w, v, u), 0.007, 0.019, "d_blue")
    rust_on(o, "d_blue", 14, 0.42, low=0.55, L=0.06)
    for k in range(2):
        with sub((-D_X - 0.0185, 0.62, 0.1 + 0.23 * k)):
            q = d_rib((0, 0, 0), (0, 0.25, 0), (-1, 0, 0), "d_blue", 0.07, 0.011)
            rust_on(q, "d_blue", 14, 0.42, L=0.06)
    sweep_tube("DoorGrip", [(-D_X - 0.016, 0.68, -0.07), (-D_X - 0.05, 0.69, -0.07), (-D_X - 0.055, 0.7, -0.07), (-D_X - 0.055, 0.79, -0.07), (-D_X - 0.05, 0.8, -0.07), (-D_X - 0.016, 0.81, -0.07)], 0.008, "d_steel", 12)
    d_bag((-0.755, 0.56, -0.17), 0.16, 0.28, "d_bagw", 31, yaw=20, roll=14)
    d_bag((-0.75, 0.53, 0.13), 0.15, 0.3, "d_bag", 32, yaw=80)
    d_sticker((D_X, 0.74, 0.16), 1, 0.26, 0.15, "d_warn", "d_fill", [("CAUTION", 0.028, 0.042, 0.002), ("DO NOT CLIMB", -0.032, 0.026, 0.0005)])
    # --- lids: the right one flat and chained, the left one held up by the bags ------------------------------
    up = d_shut(lambda u: 8.2 + 2.6 * (u + 0.5))
    warp = lambda u, v, h: tuple(Vector(up(u, v, h)) + Vector((0, 0.018 * math.sin(math.pi * (u + 0.99) / 0.98) * (v / 1.2) ** 2 - 0.02 * (v / 1.2) ** 4 * max(0, -u - 0.6) / 0.39, 0)))
    flat = d_shut()
    lids = [d_lid("Lid", -0.99, -0.012, warp, "d_lid"), d_lid("LidShut", 0.012, 0.99, flat, "d_lid", drop=(0.008, 0.04))]
    d_lidwear(lids)
    d_hinge((-0.78, -0.22, 0.22, 0.78))
    d_bag((-0.72, 1.045, -0.385), 0.17, 0.22, "d_bagw", 33, yaw=10, roll=10)
    d_bag((-0.4, 1.06, -0.4), 0.18, 0.23, "d_bag", 34, yaw=70, pitch=-8, tie="d_warn")
    d_bag((-0.14, 1.04, -0.36), 0.13, 0.2, "d_bag2", 35, roll=-10)
    # a curtain caught under the lid, hanging out over the front
    run = [(-0.36, 1.185), (-0.46, 1.17), (-0.54, 1.15), (-0.585, 1.135), (-0.604, 1.11), (-0.609, 1.06), (-0.608, 1.0), (-0.606, 0.93), (-0.604, 0.86), (-0.606, 0.8)]
    rows = []
    for k, (z, y) in enumerate(run):
        f = k / (len(run) - 1)
        rows.append([(-0.71 + 0.2 * (i / 22 - 0.5) * (1 + 0.35 * f), y + (0.05 * (i / 22) if k == len(run) - 1 else 0.0), z + 0.012 * (0.3 + f) * math.sin(i * 1.15 + 0.8 * f) - 0.004 * f) for i in range(23)])
    o = shell("Curtain", skin(rows, closed=False), "d_cloth", "d_cloth", 0.005, sharp=80)
    # hasp, chain, padlock
    with sub(flat(0.79, 1.125, 0.02), pitch=-math.degrees(math.atan2(0.32, 1.16))):
        rb("Hasp", -0.03, 0.03, -0.0005, 0.009, -0.123, 0.07, 0.003, "d_steel")
        for z in (0.03, 0.055):
            tb("HaspBolt", (0, 0.006, z), (0, 0.014, z), 0.008, "rust", 6)
    rb("HaspDrop", 0.76, 0.82, 1.03, 1.152, -0.623, -0.613, 0.003, "d_steel")
    for x in (0.69, 0.89):
        rb("Staple", x - 0.022, x + 0.022, 0.985, 1.015, -0.581, -0.57, 0.003, "d_steel")
        with sub((x, 1.0, -0.59)):
            hoop("StapleRing", [(-0.005, 0.014), (0.0, 0.011), (0.005, 0.014), (0.0, 0.019)], (0, 0, 0), "x", "d_steel", 16)
    for s in (-1, 1):      # from each staple up to the strap's end, the padlock through both
        d_links([(0.79 + s * 0.1 * (1 - k / 4), 0.99 + 0.062 * k / 4 - 0.02 * math.sin(math.pi * k / 4), -0.604 - 0.033 * k / 4) for k in range(5)], "d_steel")
    tb("HaspPin", (0.79, 1.052, -0.614), (0.79, 1.052, -0.64), 0.006, "d_alu", 12)
    sweep_tube("LockBow", [(0.768, 0.985, -0.638), (0.768, 1.03, -0.638), (0.774, 1.047, -0.638), (0.79, 1.055, -0.638), (0.806, 1.047, -0.638), (0.812, 1.03, -0.638), (0.812, 0.985, -0.638)], 0.0065, "d_alu", 12)
    rb("Padlock", 0.75, 0.83, 0.915, 0.995, -0.655, -0.621, 0.008, "d_lock")
    tb("LockKey", (0.79, 0.95, -0.65), (0.79, 0.95, -0.6615), 0.012, "d_steel", 16)
    # --- behind: flattened cartons leaned on the back, where the other bins carry a lid ------------------------
    for (x0, x1, h, z0, mk, sd) in ((0.05, 0.93, 1.37, 0.64, "d_card", 1), (0.12, 0.8, 0.98, 0.656, "d_card2", 2)):
        place = lambda u, v, w, z0=z0: (u, v, z0 - 0.035 * v / 1.37 + w)
        out = [(x0, 0.0), (x1, 0.0), (x1 - 0.004, h * 0.72), (x1 - 0.05, h * 0.74), (x1 - 0.06, h - 0.02), (x0 + 0.46, h), (x0 + 0.45, h * 0.75), (x0 + 0.435, h * 0.75), (x0 + 0.42, h - 0.01), (x0 + 0.03, h - 0.03), (x0 + 0.01, h * 0.74)]
        o = plate("Flat", out, [], place, -0.005, 0.005, mk)
        densify(o, 0.06)
        paint_rules(o, [("stain", lambda p, n, sd=sd: 0.12 + 0.12 * N3(p, 3, sd) + 0.04 * N3(p, 11, sd) - p.y, [mk])])
        slab("FlatTape", rrect(x0 + 0.405, x0 + 0.48, 0.02, h * 0.74, 0.003, 2), place, 0.002, 0.0118, "d_tape")
    # --- on the ground ------------------------------------------------------------------------------------------
    d_carton((-0.5, 0.0, -0.86), (0.34, 0.2, 0.26), "d_card", 24, flaps=(-50, 20, 75, -35))
    d_can((-0.12, 0.0, -0.74), 70, "d_alu", 0.4)
    for (x, z, k, h, sd) in ((-0.98, -0.44, 8, 0.17, 21), (1.0, 0.1, 8, 0.15, 22), (0.5, -0.5, 6, 0.12, 23), (-0.4, 0.6, 8, 0.2, 24)):
        weeds((x, 0.0, z), k, h, 4400 + sd)
    d_col()
