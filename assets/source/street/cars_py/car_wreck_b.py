# car_wreck_b: a stripped early 1950s humpback sedan with fat fenders and a split windshield, rusted
# through and through with a little dark green paint left where the weather did not reach. The hood
# is gone and ivy grows out of the engine bay and down over the fender; the driver's door is gone
# (torn bench with its springs out, big steering wheel, bare floor); both right wheels were taken
# and the drums sit on wood blocks and dirt. No lights. Uses car_wreck.py's tools (w_...).
COLORS.update(roles({"wb_rust": "rust", "wb_deep": "soil", "wb_mid": "trim_brown", "wb_green": "green_deep", "wb_edge": "trim_brown",
                     "wb_inner": "soil", "wb_dark": "black", "wb_metal": "steel_dk", "wb_chrome": "steel", "wb_seat": "maroon", "wb_tear": "cardboard",
                     "wb_engine": "steel_dk", "wb_block": "gunmetal", "wb_wood": "wood", "wb_wood2": "wood_dk", "wb_dirt": "dirt", "wb_lens": "stone_dk",
                     "wb_leaf": "leaf", "wb_leaf_dk": "green_dk", "wb_leaf_lt": "leaf_lt", "wb_stem": "wood_dk", "wb_glass": "gunmetal", "wb_glass2": "steel_dk"}))


class WbCar(Car):
    """A narrow body with fat, separate fenders. fend: [(crown height along z, stand-out along z)]."""

    def core(s, y, z):
        q = (y - 0.6) / 0.45
        return soft(s.hw, z, 0.12) - 0.035 * q * q

    def crest(s, z):
        """Height of the crease where the fender meets the body at z."""
        return soft(s.fend[0 if z < 0.28 else 1][0], z, 0.12)

    def side(s, y, z):
        add = 0.0
        for (yt, wd) in s.fend:
            t, w = soft(yt, z, 0.12), soft(wd, z, 0.12)
            if w > 0:
                add = max(add, w * (max(0.0, 1 - (max(0.0, y - 0.42) / max(0.05, t - 0.42)) ** 2.6) ** 0.5 if y >= 0.42 else 1 - 0.25 * ((0.42 - y) / 0.2) ** 2))
        return s.core(y, z) + add

    def section(s, z):
        base = Car.section(s, z)
        sill = soft(s.sill, z, 0.05)
        top = s.deck(z)[1] - s.rs
        t = min(s.crest(z), top - 0.03)   # one row of points always runs along the crease
        ys = [sill + (t - sill) * math.sin(math.pi / 2 * k / 15) for k in range(16)] + [t + (top - t) * k / 5 for k in range(1, 6)]
        out = [(s.side(y, z), y) for y in ys] + base[17:len(base) // 2 + 1]
        return out + [(-x, y) for (x, y) in reversed(out[:-1])]

    def stations(s):
        a, b = s.z0 + s.rnose, s.z1 - s.rtail
        n = int((b - a) / 0.06)
        return [a + (b - a) * k / n for k in range(n + 1)]


WB = WbCar(
    top=[(-2.1, 0.99), (-1.7, 1.06), (-0.68, 1.12), (-0.42, 1.43), (-0.05, 1.495), (0.5, 1.475), (1.0, 1.33), (1.5, 1.09), (2.1, 0.74)],
    belt=[(-2.1, 0.88), (-0.7, 0.99), (0.8, 1.0), (1.5, 0.88), (2.1, 0.62)],
    hw=[(-2.1, 0.50), (-1.4, 0.63), (-0.6, 0.74), (0.2, 0.78), (0.9, 0.74), (1.5, 0.68), (2.1, 0.54)],
    sill=[(-2.1, 0.36), (-1.8, 0.3), (1.8, 0.3), (2.1, 0.38)], crown=0.1, tum=0.3, rc=0.17, rs=0.07, arch=0.39, flare=0.0, soft=0.14,
    fend=[([(-2.1, 0.82), (-1.75, 0.90), (-1.3, 0.90), (-0.7, 0.78), (0.1, 0.45), (0.4, 0.42)], [(-2.1, 0.28), (-1.4, 0.25), (-0.7, 0.16), (0.0, 0.04), (0.3, 0.0)]),
          ([(0.28, 0.46), (0.45, 0.5), (0.8, 0.78), (1.15, 0.90), (1.5, 0.88), (2.1, 0.68)], [(0.45, 0.0), (0.7, 0.08), (1.1, 0.21), (1.6, 0.23), (2.1, 0.27)])],
    z0=-2.06, z1=2.13, rnose=0.11, rtail=0.13, front=(0.2, -0.05), rear=(0.14, 0.3))

WB_MOUTH = rrect(-0.41, 0.41, 0.505, 0.715, 0.1, n=8)
WB_DOOR = [(-0.5, 0.415), (-0.5, 1.0), (-0.35, 1.345), (0.1, 1.385), (0.1, 0.415)]
WB_WF = [(-0.445, 1.08), (-0.335, 1.335), (0.075, 1.36), (0.075, 1.08)]
WB_WR = [(0.21, 1.08), (0.21, 1.362), (0.52, 1.345), (0.84, 1.215), (0.96, 1.095)]
WB_DR = [(0.145, 0.415), (0.145, 1.395), (0.55, 1.385), (0.88, 1.24), (1.02, 1.06), (0.99, 0.86), (0.78, 0.6), (0.7, 0.415)]
WB_HOOD = [(-0.36, -1.93), (0.36, -1.93), (0.55, -0.76), (-0.55, -0.76)]


def wb_place(p, n, up=(0, 1, 0)):
    """place(u, v, w) on a surface point: u across, v up the surface, w outwards."""
    u = Vector(up).cross(n).normalized()
    v = n.cross(u)
    return lambda a, b, w: tuple(p + u * a + v * b + n * w)


def car_wreck_b():
    c = WB
    body, panes = wb_body(c)
    tree = w_tree(body)
    wb_windows(c, panes)
    wb_face(c, tree)
    wb_tail(c, tree)
    wb_sides(c)
    wb_bay(c)
    wb_inside(c)
    for s in (-1, 1):
        for zc in (-AXZ, AXZ):
            arch_liner(c, zc, s)
    floor_pan(WbCar(**{**c.__dict__, "z0": -1.9, "z1": 1.9}))
    wb_ivy(c)
    w_settle(w_meshes(), (-0.885, 0.0, 0.0), roll=-1.7, shift=(0.0, -0.04, 0.0))
    # left: two bald, flat tires on rusted steel; right: the bare drums
    car_wheel(0.89, -AXZ, -1, style="bare", flat=0.045, yaw=-5)
    car_wheel(0.89, AXZ, -1, style="bare", flat=0.06)
    w_drum(0.84, 0.262, -AXZ, 1)
    w_drum(0.84, 0.252, AXZ, 1)
    for (y, dx, yaw, mk) in ((0.0, 0.0, 4, "wb_wood"), (0.062, 0.015, -7, "wb_wood2")):   # offcuts of a beam
        for dz in (-0.075, 0.075):
            bx("Beam", (0.76 + dx, y + 0.031, -AXZ + dz), (0.15, 0.031, 0.06), mk, yaw=yaw + dz * 40, r=0.006)
    wb_mound(0.74, AXZ, 0.3, 0.125, 3)
    wb_ground()
    hull_contract()


WB_KEPT = [(0.9, 0.72, 0.3, 0.42), (-0.85, 0.78, 0.62, 0.3), (-0.35, 0.8, -2.1, 0.34), (0.35, 0.95, 1.75, 0.24), (-0.75, 0.95, -0.75, 0.22)]   # where the paint held: (x, y, z, reach)


def wb_paint(o, seed, kept=WB_KEPT):
    """All rust: dark along the bottom, the arches, in patches and
    where water runs, with a few islands of green paint flaking at their edges."""
    every = ["wb_rust", "wb_mid", "wb_edge", "wb_green"]

    def green(p, n, more):
        a = max([(r - math.hypot(p.x - x, p.y - y, p.z - z)) / r for (x, y, z, r) in kept] or [-9.0])
        return a + 0.55 * N3(p, 3.0, 31 + seed) + 0.28 * N3(p, 9.0, 37 + seed) + more - 0.25

    def deep(p, n):
        low = 0.41 + 0.1 * N3(p, 2.3, 3 + seed) + 0.04 * N3(p, 8, 4) - p.y
        arch = -1.0
        if abs(p.x) > 0.6:
            arch = max(0.045 + 0.09 * N3(p, 3.5, 6 + seed) - abs(math.hypot(p.y - AXY, p.z - zc) - 0.39) for zc in (-AXZ, AXZ))
        run = -1.0   # dark runs under the windows and off the lid
        for (sx, z0, y0, L, w) in ((1, -0.4, 1.0, 0.3, 0.022), (1, 0.3, 1.0, 0.4, 0.026), (1, 0.9, 1.02, 0.3, 0.02), (-1, 0.26, 1.0, 0.34, 0.024), (-1, 0.82, 1.02, 0.26, 0.022), (-1, -1.05, 0.88, 0.2, 0.02)):
            if p.x * sx > 0.4 and y0 - L < p.y < y0 + 0.02:
                run = max(run, w * (1 - max(0.0, y0 - p.y) / L) ** 0.7 - abs(p.z - z0 - 0.007 * math.sin(p.y * 31 + z0 * 9)))
        return max(low, arch, run, N3(p, 2.1, 17 + seed) + 0.2 * N3(p, 8.0, 18) - 0.5 + 0.14 * max(0.0, n.y))
    rules = [("wb_mid", lambda p, n: deep(p, n) + 0.06 + 0.02 * N3(p, 6.0, 51), ["wb_rust"]),
             ("wb_edge", lambda p, n: green(p, n, 0.05), ["wb_rust", "wb_mid"]), ("wb_green", lambda p, n: green(p, n, 0.0), ["wb_edge"]),
             ("wb_deep", deep, every)]
    paint_rules(o, rules, inner="wb_inner" if len(o.data.materials) > 1 else None)


def wb_body(c):
    side = lambda q, n: abs(q.x) > 0.5 and q.y < 1.41
    wsl = lambda s: [(s * 0.028, -0.61), (s * 0.54, -0.61), (s * 0.45, -0.425), (s * 0.028, -0.425)]
    bll = lambda s: [(s * 0.03, 0.84), (s * 0.33, 0.84), (s * 0.39, 1.17), (s * 0.03, 1.17)]
    trunk = [(-0.42, 1.32), (0.42, 1.32), (0.37, 1.95), (-0.37, 1.95)]

    def rot(zc, yc, rz, ry, s, o):
        return lambda p: (math.hypot((p.z - zc) / rz, (p.y - yc) / ry) - 1 + 0.6 * N3(p, 9, o)) * min(rz, ry) if p.x * s > 0.5 else 1.0
    glass = {"Hood": lambda p: sd_poly(p.x, p.z, WB_HOOD, 0.04) if p.y > 0.8 else 1.0,
             "Door": lambda p: sd_poly(p.z, p.y, WB_DOOR, 0.035) if p.x < -0.4 else 1.0,
             "WinFR": lambda p: sd_poly(p.z, p.y, WB_WF, 0.035) if p.x > 0.4 else 1.0,
             "RotA": rot(0.86, 0.41, 0.09, 0.05, 1, 3), "RotB": rot(-0.84, 0.42, 0.11, 0.05, 1, 12), "RotC": rot(0.86, 0.42, 0.1, 0.045, -1, 7), "RotD": rot(1.86, 0.5, 0.06, 0.05, -1, 9)}
    for s in (-1, 1):
        glass["Screen" + "LR"[s > 0]] = lambda p, w=wsl(s): sd_poly(p.x, p.z, w, 0.02) if p.y > 0.8 else 1.0
        glass["Back" + "LR"[s > 0]] = lambda p, w=bll(s): sd_poly(p.x, p.z, w, 0.02) if p.y > 0.8 else 1.0
        glass["WinR" + "LR"[s > 0]] = lambda p, s=s: sd_poly(p.z, p.y, WB_WR, 0.035) if p.x * s > 0.4 else 1.0
    lid = lambda p: sd_poly(p.x, p.z, trunk, 0.04) if p.z > 1.2 and p.y > 0.6 else 1.0
    glass["Lid"] = lambda p: lid(p) + 0.005
    glass["LidRim"] = lambda p: lid(p) - 0.005
    gaps = [(lambda p: sd_poly(p.z, p.y, WB_DR, 0.015), side),
            (lambda p: sd_poly(p.z, p.y, WB_DOOR, 0.04), lambda q, n: q.x > 0.5 and q.y < 1.41)]
    dents = [((-0.93, 0.75, -1.75), 0.26, 0.035), ((0.9, 0.7, 1.75), 0.3, 0.045), ((0.2, 1.49, 0.3), 0.42, 0.028), ((0.82, 0.75, -0.2), 0.28, 0.03), ((-0.2, 0.95, 1.7), 0.3, 0.02)]
    body, panes, backs = car_skin(c, front=[WB_MOUTH], rear=[], glass=glass, gaps=gaps, dents=dents, paint="wb_rust", inner="wb_inner")
    panel_backs(backs, c.warp)
    c.bare = w_tree(body)   # the ivy lies on this: the painted shell is cut up a little differently every time
    for n in ("RotA", "RotB", "RotC", "RotD", "Hood"):
        panes.pop(n).free()
    rim = panes.pop("LidRim")
    rim.normal_update()
    for v in rim.verts:
        v.co -= v.normal * 0.013
    obj_from("LidSeal", rim, ["gasket"])
    o = obj_from("Lid", panes.pop("Lid"), ["wb_rust", "wb_inner", "gasket"], sharp=50)
    thicken(o, 0.012)
    wb_paint(o, 5)
    wb_paint(body, 5)
    w_lighten(body, "wb_inner", 5.0, 2.8)
    return body, panes


def wb_strip(base, loop, inner_of, mk, t=0.012):
    """A folded edge round an opening: from its rim to inner_of(p), t thick."""
    bm = bmesh.new()
    loop = w_smooth(loop, 3)
    loop = [p for i, p in enumerate(loop) if (p - loop[i - 1]).normalized().dot((loop[(i + 1) % len(loop)] - p).normalized()) < 0.9995 or i % 6 == 0]
    n = len(loop)
    ctr = sum(loop, Vector()) / n
    R = []
    for p in loop:
        q = inner_of(p)
        o_ = (p - ctr)
        o_.x = 0
        o_ = o_.normalized() * t
        R.append([bm.verts.new(V3(a)) for a in (p.lerp(q, 0.12) + o_ * 0.6, q + o_ * 0.6, q + o_ * 1.6, p.lerp(q, 0.12) + o_ * 1.6)])
    for i in range(n):
        a, b = R[i], R[(i + 1) % n]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp=35)


def wb_windows(c, panes):
    for name, bm in panes.items():
        if name == "Door":   # the empty doorway: its folded edge, the latch plate, the hinges
            bm.normal_update()
            lp = max(loops(bm), key=len)
            wb_strip("Jamb", lp, lambda p: Vector((-(c.core(p.y, p.z) if p.y < 0.98 else c.cabin(p.y, p.z)) + 0.065, p.y, p.z)), "wb_deep")
            w_trim("DoorSeal", bm, 0.0095, "gasket", iron=3)
            for y in (0.56, 0.9):
                x = c.side(y, -0.5)
                rb("Hinge", -x - 0.014, -x + 0.05, y - 0.04, y + 0.04, -0.562, -0.49, 0.006, "wb_metal")
                tb("HingePin", (-x - 0.01, y - 0.05, -0.51), (-x - 0.01, y + 0.05, -0.51), 0.01, "wb_chrome", 10)
            x = c.side(0.8, 0.12)
            rb("Latch", -x + 0.012, -x + 0.05, 0.77, 0.86, 0.108, 0.155, 0.004, "wb_chrome")
            bm.free()
            continue
        w_trim("GlassTrim", bm, 0.0105 if name.startswith(("Screen", "Back")) else 0.009, "wb_chrome" if name.startswith(("Screen", "Back")) else "gasket")
        if name in ("ScreenL", "WinRL"):   # broken out: teeth left in the frame
            wb_teeth(bm, 11 if name == "ScreenL" else 6, 0.5 if name == "ScreenL" else 0.35)
            bm.free()
            continue
        o = pane_obj(name, bm, "wb_glass")
        glass_paint(o, seed=len(name) * 3 + 1, base="wb_glass", shine="wb_glass2", dirt_mk="dust", y0=1.08 if name != "BackL" else 1.0, slope=0.8, off=0.1 if name != "ScreenR" else -0.3)
        if name == "ScreenR":
            w_star(w_tree(o), (0.24, 1.5, -1.1), (0.0, -0.3, 0.6), 8, r=0.26, rays=12)


def wb_teeth(bm, seed, amount):
    """Jagged glass left standing round the rim of a broken window."""
    rnd = random.Random(seed)
    bm.normal_update()
    lp = max(loops(bm), key=len)
    ctr = sum(lp, Vector()) / len(lp)
    nrm = sum((b2g(f.normal) * f.calc_area() for f in bm.faces), Vector()).normalized()
    total = [0.0]
    for a, b in zip(lp, lp[1:] + lp[:1]):
        total.append(total[-1] + (b - a).length)

    def at_len(d):
        d %= total[-1]
        for i in range(len(lp)):
            if total[i + 1] >= d:
                return lp[i].lerp(lp[(i + 1) % len(lp)], (d - total[i]) / max(1e-6, total[i + 1] - total[i]))
        return lp[0]
    d = 0.0
    while d < total[-1] - 0.05:
        w = rnd.uniform(0.06, 0.15)
        if rnd.random() < 0.82:
            pts = [at_len(d + w * k / 3) for k in range(4)]
            m = at_len(d + w * rnd.uniform(0.25, 0.75))
            tip = m.lerp(ctr, amount * rnd.uniform(0.25, 0.8))
            b2 = bmesh.new()
            lo = [b2.verts.new(V3(p - nrm * 0.0135)) for p in pts + [tip]]
            hi = [b2.verts.new(V3(p - nrm * 0.0085)) for p in pts + [tip]]
            n = len(lo)
            b2.faces.new(lo)
            b2.faces.new(hi[::-1])
            for i in range(n):
                b2.faces.new((lo[i], hi[i], hi[(i + 1) % n], lo[(i + 1) % n]))
            bmesh.ops.recalc_face_normals(b2, faces=b2.faces[:])
            obj_from("Shard", b2, ["glass_lt"], sharp=20)
        d += w + rnd.uniform(0.0, 0.03)


def wb_face(c, tree):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z0 + w)))
    slab("MouthBack", offset2d(WB_MOUTH, -0.014), W_, 0.1, 0.12, "wb_dark")
    frame_ring("MouthFrame", WB_MOUTH, W_, -0.016, 0.06, 0.016, "wb_chrome", grip=0.008)
    for k in range(9):   # heavy upright teeth, one gone and one knocked over
        x = -0.32 + 0.08 * k
        if k == 6:
            continue
        top, bot = (0.7, 0.52) if k != 3 else (0.69, 0.525)
        dx = 0.035 if k == 3 else 0.0
        rings = []
        for t in (0.0, 0.12, 0.35, 0.65, 0.88, 1.0):
            y, r = bot + (top - bot) * t, (0.013, 0.02, 0.022, 0.022, 0.02, 0.013)[(0.0, 0.12, 0.35, 0.65, 0.88, 1.0).index(t)]
            q = Vector(W_(x + dx * t, y, 0.018 - 0.018 * math.sin(math.pi * t)))
            rings.append([tuple(q + Vector((r * math.cos(a), 0, 1.25 * r * math.sin(a)))) for a in [2 * math.pi * i / 10 for i in range(10)]])
        o = loft_rings("Tooth", rings, "wb_deep" if k in (3, 4) else "wb_chrome")
        if k in (0, 8):
            rusty(o, "wb_chrome", 60 + k, level=0.1, k=7.0, stain="wb_rust", rust="wb_deep")
    for s in (-1, 1):   # round lamps in pods on the fender fronts; the right one is empty
        p = Vector(c.warp((s * 0.665, 0.675, c.z0)))
        pod = revolve("LampPod", [(0.05, 0.0), (0.05, 0.1), (-0.028, 0.1), (-0.032, 0.116), (-0.015, 0.126), (0.03, 0.13), (0.1, 0.128), (0.2, 0.115), (0.3, 0.09), (0.34, 0.0)], tuple(p), "z", "wb_rust", 28)
        densify(pod, 0.09)
        wb_paint(pod, 5)
        q = (p.x, p.y, p.z - 0.034)
        if s < 0:
            w_round_lamp(q, 0.094, lens="wb_lens", ring="wb_chrome", rib="wb_chrome")
        else:
            w_round_lamp(q, 0.094, ring="wb_rust", state="smashed")
    # the front bumper: a rounded blade, its right end bent down and back
    path = bar_path(0.86, -2.14, 0.3, 0.22, n=8)
    lay = lambda p: Vector((p[0], p[1] - (0.10 * max(0.0, p[0] - 0.2) ** 1.3 if p[0] > 0.2 else 0.0), p[2] + 0.08 * (p[0] / 0.9) ** 2 + 0.06 * max(0.0, p[0] - 0.3)))
    o = wrap_bar("Bumper", path, [(-q_, y) for (q_, y) in W_BSEC], "wb_chrome", place=lay)
    rusty(o, "wb_chrome", 77, level=-0.02, low=0.4, k=2.6, stain="wb_rust", rust="wb_deep")
    for x in (-0.3, 0.3):
        q = lay((x, 0.0, -2.14))
        rb("BumperIron", x - 0.03, x + 0.03, q[1] + 0.415, q[1] + 0.465, q[2] + 0.015, -1.75, 0.008, "wb_deep")
        rb("Overrider", x - 0.028, x + 0.028, q[1] + 0.355, q[1] + 0.565, q[2] - 0.076, q[2] - 0.02, 0.026, "wb_chrome" if x < 0 else "wb_rust")


def wb_rollpan(c, tree, s):
    """The panel that closes the body under its end, curling in below the bumper."""
    y0 = 0.53 if s > 0 else 0.5
    rings = []
    X = 0.74 if s > 0 else 0.46
    for k in range(21):
        x = -X + X * k / 10
        p, _ = w_ray(tree, (x, y0, s * 3.0), (0, 0, -s))
        if p is None:
            continue
        sec = [(0.0, -0.013), (-0.035, -0.012), (-0.08, -0.035), (-0.125, -0.085), (-0.15, -0.17)]
        rings.append([(x, y0 + dy, p.z + s * dz) for (dy, dz) in sec] + [(x, y0 + dy + 0.012, p.z + s * (dz - 0.012)) for (dy, dz) in reversed(sec)])
    o = loft_rings("RollPan", rings, "wb_rust")
    paint_rules(o, [("wb_deep", lambda p, n: 0.44 + 0.08 * N3(p, 4, 2) - p.y, ["wb_rust"])])


def wb_tail(c, tree):
    wb_rollpan(c, tree, 1)
    wb_rollpan(c, tree, -1)
    for s in (-1, 1):   # small round tail lamps high on the fenders: a dull lens and an empty socket
        p, n = w_ray(tree, (s * 0.655, 0.64, 3.0), (0, 0, -1))
        p = p + Vector((0, 0, 0.026))
        ctr = (p.x, p.y, p.z + 0.012)
        revolve("TailPod", [(-0.12, 0.0), (-0.12, 0.045), (-0.03, 0.062), (0.0, 0.06), (0.006, 0.052)], ctr, "z", "wb_chrome" if s < 0 else "wb_rust", 24)
        if s < 0:
            w_round_lamp((p.x, p.y, p.z + 0.02), 0.044, s=1, lens="red_dk", ring="wb_chrome")
        else:
            hoop("SocketRing", [(0.0, 0.056), (0.016, 0.056), (0.02, 0.05), (0.014, 0.043), (0.0, 0.043)], ctr, "z", "wb_rust", 24)
            revolve("Socket", [(0.007, 0.02), (0.016, 0.018), (0.016, 0.012), (0.01, 0.0)], ctr, "z", "wb_dark", 14)
    p, n = w_ray(tree, (0.0, 0.62, 3.0), (0, 0, -1))   # an old plate, the handle, the name
    L = wb_place(p, n)
    o = plate("Plate", rrect(-0.16, 0.16, -0.065, 0.065, 0.012), [], L, 0.0, 0.018, "w_door")
    rusty(o, "w_door", 12, level=0.25, k=6.0, stain="wb_rust", rust="wb_deep")
    text_mesh("PlateInk", "R53 118", 0.05, lambda u, v, w: L(u, v, 0.018 + w), 0.0065, "tag_ink")
    p, n = w_ray(tree, (0.0, 0.8, 3.0), (0, 0, -1))
    L = wb_place(p, n)
    for u in (-0.07, 0.07):
        tb("LidHandleFoot", L(u, 0, -0.03), L(u, 0, 0.028), 0.01, "wb_chrome", 8)
    sweep_tube("LidHandle", [L(-0.1, 0, 0.026), L(-0.05, 0, 0.036), L(0.05, 0, 0.036), L(0.1, 0, 0.026)], 0.011, "wb_chrome", 8)
    for x in (-0.42, 0.42):   # the rear bumper is long gone: its two irons, one bent
        e = 2.2
        path = [(x, 0.45, 1.75), (x, 0.45, 2.05), (x, 0.445, 2.12), (x + 0.01, 0.43 if x < 0 else 0.38, e - (0.0 if x < 0 else 0.01))]
        sweep_tube("RearIron", w_curve(path, 3), 0.021, "wb_deep", 8)
        if x < 0:
            rb("IronPlate", x - 0.035, x + 0.055, 0.395, 0.465, e - 0.012, e, 0.004, "wb_rust")


def wb_sides(c):
    for s in (-1, 1):   # door handles where there still is a door
        for z in (-0.02, 0.27):
            if s < 0 and z < 0:
                continue
            y = 0.94
            x = c.side(y, z)
            for dz in (-0.045, 0.045):
                tb("HandleFoot", (s * (x - 0.012), y, z + dz), (s * (x + 0.026), y, z + dz), 0.009, "wb_chrome", 8)
            sweep_tube("Handle", [(s * (x + 0.02), y, z - 0.066), (s * (x + 0.03), y, z - 0.045), (s * (x + 0.032), y, z + 0.045), (s * (x + 0.02), y, z + 0.066)], 0.01, "wb_chrome", 8)
        zs = [0.2 + 0.62 * k / 12 for k in range(13)] if s < 0 else [-0.42 + 1.24 * k / 22 for k in range(23)]
        y = 1.018   # a bright strip under the windows
        rings = [[(s * (c.cabin(y + dy, z) + o_), y + dy, z) for (o_, dy) in ((-0.006, -0.009), (0.007, -0.009), (0.011, 0.0), (0.007, 0.009), (-0.006, 0.009))] for z in zs]
        o = loft_rings("BeltStrip", rings, "wb_chrome", sharp=35)
        rusty(o, "wb_chrome", 30 + s, level=0.1, k=5.0, stain="wb_rust", rust="wb_deep")
    for x in (-0.2, 0.2):   # wiper pivots without wipers, the hood's empty hinges
        y = w_deck_y(c, x, -0.665)
        revolve("WiperPivot", [(-0.02, 0.018), (0.012, 0.016), (0.022, 0.009), (0.024, 0.0)], (x, y, -0.668), "y", "wb_chrome", 12)
    for x in (-0.34, 0.34):
        y = w_deck_y(c, x, -0.8)
        sweep_tube("HoodHinge", w_curve([(x, y - 0.1, -0.8), (x, y - 0.02, -0.82), (x, y + 0.05, -0.88), (x, y + 0.075, -0.97), (x * 1.02, y + 0.05, -1.04)], 3), 0.011, "wb_deep", 8)


def wb_bay(c):
    """The open engine bay: firewall, radiator, a straight six with half its parts taken."""
    o = [(x * 1.05, z + (0.02 if z > -1 else -0.02)) for (x, z) in offset2d(WB_HOOD, -0.012)]
    pts = []
    for (a, b) in zip(o, o[1:] + o[:1]):
        pts += [tuple(Vector(a).lerp(Vector(b), k / 6)) for k in range(6)]
    w_tub("Bay", pts, 0.36, lambda x, z: w_deck_y(c, x, z) - 0.028, "wb_dark", place=c.warp)
    rb("Firewall", -0.54, 0.54, 0.38, 0.99, -0.775, -0.75, 0.01, "wb_deep")
    for (x, y, w, h) in ((-0.3, 0.8, 0.09, 0.07), (0.22, 0.78, 0.13, 0.09)):
        rb("FirewallBox", x - w, x + w, y - h, y + h, -0.84, -0.77, 0.02, "wb_rust" if x < 0 else "wb_metal")
    rb("CrossBeam", -0.42, 0.42, 0.36, 0.46, -1.9, -1.8, 0.02, "wb_deep")
    # radiator
    rb("RadCore", -0.25, 0.25, 0.44, 0.83, -1.8, -1.74, 0.008, "wb_metal")
    for k in range(17):
        x = -0.235 + 0.47 * k / 16
        for z in (-1.8, -1.74):
            rb("RadFin", x - 0.0045, x + 0.0045, 0.46, 0.81, z - 0.008, z + 0.008, 0.0, "wb_block")
    rb("RadTank", -0.265, 0.265, 0.82, 0.9, -1.815, -1.725, 0.03, "copper")
    revolve("RadNeck", [(-0.02, 0.03), (0.02, 0.03), (0.024, 0.036), (0.032, 0.036), (0.034, 0.0)], (0.0, 0.9, -1.77), "y", "brass", 18)
    for s in (-1, 1):
        rb("RadPost", *sorted((s * 0.262, s * 0.3)), 0.4, 0.9, -1.81, -1.73, 0.006, "wb_deep")
    # the six
    rb("Block", -0.13, 0.13, 0.4, 0.74, -1.6, -0.9, 0.025, "wb_engine")
    rb("Head", -0.12, 0.12, 0.735, 0.82, -1.59, -0.91, 0.015, "wb_rust")
    o = rb("RockerCover", -0.07, 0.07, 0.815, 0.9, -1.55, -0.95, 0.032, "wb_metal")
    densify(o, 0.09)
    paint_rules(o, [("wb_rust", lambda p, n: N3(p, 6, 8) + 0.02, ["wb_metal"]), ("wb_deep", lambda p, n: N3(p, 6, 8) - 0.12, ["wb_rust"])])
    revolve("OilCap", [(-0.01, 0.028), (0.018, 0.028), (0.026, 0.02), (0.028, 0.0)], (0.0, 0.9, -1.45), "y", "wb_chrome", 16)
    for k in range(7):
        z = -1.555 + 0.101 * k
        for x in (-0.096, 0.096):
            tb("HeadBolt", (x, 0.815, z), (x, 0.836, z), 0.011, "wb_chrome", 6)
    for k in range(6):   # spark plugs (two wires still on), exhaust ports into the manifold
        z = -1.5 + 0.1 * k
        tb("SparkPlug", (-0.115, 0.79, z), (-0.165, 0.815, z), 0.009, "w_tape", 8)
        sweep_tube("ExPort", w_curve([(0.11, 0.7, z), (0.17, 0.7, z), (0.205, 0.66, z + 0.005)], 2), 0.024, "wb_deep", 8)
    sweep_tube("Manifold", w_curve([(0.21, 0.655, -1.54), (0.215, 0.645, -1.3), (0.215, 0.63, -1.1), (0.21, 0.5, -0.97), (0.2, 0.38, -0.93)], 4), 0.038, "wb_rust", 12)
    for (z, e) in ((-1.5, -1.33), (-1.2, -1.24)):
        sweep_tube("PlugWire", w_curve([(-0.165, 0.815, z), (-0.215, 0.85, z + 0.02), (-0.2, 0.89, (z + e) / 2), (-0.2, 0.79, e)], 4), 0.0075, "w_wire", 6)
    revolve("Distributor", [(-0.12, 0.03), (0.0, 0.032), (0.0, 0.048), (0.04, 0.046), (0.052, 0.03), (0.054, 0.0)], (-0.2, 0.74, -1.28), "y", "wb_dark", 18)
    for k in range(6):
        a = 2 * math.pi * k / 6
        tb("DistPost", (-0.2 + 0.03 * math.cos(a), 0.78, -1.28 + 0.03 * math.sin(a)), (-0.2 + 0.03 * math.cos(a), 0.803, -1.28 + 0.03 * math.sin(a)), 0.008, "wb_dark", 6)
    revolve("CarbThroat", [(0.0, 0.045), (0.05, 0.045), (0.06, 0.06), (0.075, 0.06), (0.075, 0.048), (0.03, 0.04), (0.03, 0.0)], (0.2, 0.75, -1.2), "y", "wb_chrome", 20)
    rb("CarbBody", 0.14, 0.26, 0.69, 0.76, -1.26, -1.14, 0.015, "wb_chrome")
    revolve("Pulley", [(-0.05, 0.03), (-0.04, 0.085), (-0.028, 0.085), (-0.02, 0.07), (-0.012, 0.085), (0.0, 0.085), (0.005, 0.03)], (0.0, 0.64, -1.6), "z", "wb_rust", 24)
    for k in range(4):
        a = math.radians(90 * k + 25)
        bx("FanBlade", (0.1 * math.cos(a), 0.64 + 0.1 * math.sin(a), -1.66), (0.082, 0.036, 0.004), "wb_deep" if k % 2 else "wb_rust", roll=90 * k + 25, yaw=8, r=0.004)
    tb("FanHub", (0.0, 0.64, -1.69), (0.0, 0.64, -1.615), 0.026, "wb_metal", 14)
    sweep_tube("RadHose", w_curve([(0.08, 0.86, -1.74), (0.08, 0.88, -1.69), (0.07, 0.85, -1.63), (0.05, 0.8, -1.58)], 3), 0.027, "w_wire", 12)
    sweep_tube("HoseEnd", w_curve([(-0.2, 0.5, -1.74), (-0.22, 0.49, -1.66), (-0.27, 0.45, -1.58)], 3), 0.024, "w_wire", 10)   # cut through
    rb("BatteryTray", -0.5, -0.27, 0.62, 0.645, -1.12, -0.88, 0.008, "wb_rust")
    for (x, z) in ((-0.5, -0.9), (-0.28, -1.1)):
        tb("TrayRod", (x + 0.01, 0.63, z), (x + 0.01, 0.8, z), 0.006, "wb_chrome", 6)
    sweep_tube("LooseCable", w_curve([(-0.22, 0.72, -0.78), (-0.24, 0.76, -0.88), (-0.3, 0.68, -0.95), (-0.36, 0.66, -0.98)], 4), 0.009, "red_dk", 6)


def wb_inside(c):
    o = rb("Floor", -0.67, 0.67, 0.315, 0.364, -0.72, 0.93, 0.008, "wb_rust")   # bare, ribbed, rusted
    densify(o, 0.26)
    paint_rules(o, [("wb_deep", lambda p, n: N3(p, 3.0, 5) - 0.02, ["wb_rust"]), ("wb_dark", lambda p, n: N3(p, 3.6, 25) - 0.4, ["wb_rust", "wb_deep"])])
    for k in range(5):
        for (a, b) in ((-0.63, -0.14), (0.14, 0.63)):
            rb("FloorRib", a, b, 0.35, 0.377, -0.62 + 0.1 * k, -0.585 + 0.1 * k, 0.0, "wb_deep")
    rb("Tunnel", -0.1, 0.1, 0.34, 0.45, -0.75, 0.95, 0.04, "wb_rust")
    sweep_tube("ShiftLever", w_curve([(0.02, 0.44, -0.5), (0.03, 0.6, -0.47), (0.0, 0.76, -0.4)], 4), 0.011, "wb_chrome", 8)
    revolve("ShiftKnob", [(-0.02, 0.0), (-0.014, 0.018), (0.0, 0.025), (0.014, 0.018), (0.02, 0.0)], (0.0, 0.775, -0.395), "y", "wb_dark", 14)
    for s in (-1, 1):   # inner skins behind every door that is left
        for (z0, z1) in ((-0.95, 0.125), (0.125, 0.95)):
            if s < 0 and z0 < 0:
                z0, z1 = -0.95, -0.52
            rings = [[(s * (c.core(y, z) - d), y, z) for (d, y) in ((0.03, 0.34), (0.03, 0.62), (0.04, 0.97), (0.07, 0.97), (0.065, 0.62), (0.06, 0.34))] for z in [z0 + (z1 - z0) * k / 8 for k in range(9)]]
            loft_rings("DoorTrim", rings, "wb_inner")
        rb("Pillar", *sorted((s * 0.6, s * 0.66)), 0.34, 0.985, 0.115, 0.185, 0.015, "wb_deep")
    # the front bench: the cushion split open, its springs through the cover
    for (a, b, mk) in ((-0.68, -0.04, "wb_seat"), (0.02, 0.68, "wb_seat")):
        rb("Cushion", a, b, 0.4, 0.585, -0.34, 0.14, 0.055, mk)
    rb("BenchFrame", -0.68, 0.68, 0.35, 0.42, -0.31, 0.12, 0.01, "wb_deep")
    at((0.0, 0.55, 0.13), pitch=13)
    rb("SeatBack", -0.68, 0.68, 0.0, 0.5, -0.045, 0.07, 0.045, "wb_seat")
    for x in (-0.6, -0.12, 0.12, 0.36, 0.6):
        rb("Welt", x - 0.006, x + 0.006, 0.06, 0.45, -0.053, -0.03, 0.0, "wb_dark")
    wb_tear((-0.36, 0.25, -0.046), 0.13, 0.16, 7, lambda u, v, w: (-0.36 + u, 0.25 + v, -0.045 - w))
    at()
    wb_tear(None, 0.17, 0.14, 3, lambda u, v, w: (-0.36 + u, 0.585 + w, -0.1 + v))
    for (x, z, h) in ((-0.43, -0.13, 0.11), (-0.34, -0.06, 0.15), (-0.3, -0.16, 0.085)):
        coil = [(x + 0.026 * math.cos(t) * (1 - 0.1 * k / 30) + 0.02 * (k / 30) ** 2, 0.575 + h * k / 30, z + 0.026 * math.sin(t)) for k in range(31) for t in [2 * math.pi * 4 * k / 30]]
        sweep_tube("Spring", coil, 0.0042, "wb_chrome", 4)
    w_bench(-0.56, 0.56, 0.32, 0.36, "wb_seat", back=0.5, seam="wb_dark")
    rb("Shelf", -0.62, 0.62, 0.85, 0.875, 0.93, 1.35, 0.008, "wb_inner")
    # dash: painted steel with empty gauge holes, the big thin wheel, pedals
    o = rb("Dash", -0.7, 0.7, 0.78, 1.0, -0.72, -0.56, 0.06, "wb_green")
    densify(o, 0.2)
    paint_rules(o, [("wb_rust", lambda p, n: N3(p, 4, 14) + 0.3 * N3(p, 11, 3) - 0.08, ["wb_green"]), ("wb_deep", lambda p, n: N3(p, 4, 14) + 0.3 * N3(p, 11, 3) - 0.2, ["wb_rust"])])
    for (x, r) in ((-0.42, 0.052), (-0.29, 0.034), (-0.2, 0.034)):
        hoop("GaugeRim", [(-0.01, r + 0.009), (0.008, r + 0.009), (0.016, r + 0.003), (0.011, r - 0.003), (-0.01, r - 0.003)], (x, 0.89, -0.562), "z", "wb_chrome", 18)
        revolve("GaugeHole", [(-0.008, r), (0.0098, r), (0.01, 0.0)], (x, 0.89, -0.562), "z", "wb_dark", 20)
    sweep_tube("GaugeWire", w_curve([(-0.29, 0.89, -0.56), (-0.28, 0.84, -0.5), (-0.3, 0.74, -0.51), (-0.27, 0.66, -0.53)], 4), 0.005, "red_dk", 5)
    steering(-0.4, 0.97, -0.4, r=0.2, tilt=58, mk="w_roof")
    for x in (-0.52, -0.42):
        rb("Pedal", x - 0.03, x + 0.03, 0.42, 0.5, -0.6, -0.585, 0.006, "wb_dark")
        tb("PedalArm", (x, 0.46, -0.6), (x, 0.5, -0.74), 0.01, "wb_deep", 6)


def wb_tear(_, ru, rv, seed, place):
    """A torn patch in a seat: stuffing with a ragged outline, a lip of cover curling round it."""
    rnd = random.Random(seed)
    n = 18
    rag = [(1 + rnd.uniform(-0.24, 0.2)) for _ in range(n)]
    pol = [(ru * rag[k] * math.cos(2 * math.pi * k / n), rv * rag[k] * math.sin(2 * math.pi * k / n)) for k in range(n)]
    slab("Stuffing", pol, place, -0.012, 0.0075, "wb_tear")
    lip = [place(u * 1.02, v * 1.02, 0.006 + 0.008 * rnd.random()) for (u, v) in pol]
    sweep_tube("TornLip", lip, 0.008, "wb_seat", 5, closed=True)


def wb_leafage(stems, seed, n_of, hidden, size=0.08, step=0.056):
    """Ivy: thin stems with lobed leaves either side. stems: [[points]]; n_of(p): which way the
    leaves face at a point; hidden(p): inside the body, where no leaf goes. A leaf that would lie
    flush with another one is lifted off it."""
    laid = []
    rnd = random.Random(seed)
    bms = {k: bmesh.new() for k in ("wb_leaf_dk", "wb_leaf", "wb_leaf_lt")}
    out = [(0.0, 0.0), (0.16, 0.36), (0.4, 0.3), (0.55, 0.52), (0.72, 0.24), (1.0, 0.0)]
    rim = out + [(s, -q) for (s, q) in reversed(out[1:-1])]
    for st in stems:
        sweep_tube("IvyStem", st, 0.0075, "wb_stem", 3, r1=0.0035)
        run, side = 0.0, 1
        for a, b in zip(st, st[1:]):
            run += (b - a).length
            if run < step or (abs(b.x) < 0.2 and b.y < 0.99 and -1.67 < b.z < -0.83):   # bare stems where they pass the engine
                continue
            run, side = 0.0, -side
            n = (n_of(b) + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.35), rnd.uniform(-0.3, 0.3)))).normalized()
            t = (b - a).normalized()
            d = (n.cross(t) * side + t * rnd.uniform(0.0, 0.7) - Vector((0, 0.25, 0)))
            d = (d - n * d.dot(n)).normalized()
            v = n.cross(d)
            L = size * rnd.uniform(0.75, 1.35)
            bm = bms[rnd.choice(("wb_leaf_dk", "wb_leaf", "wb_leaf", "wb_leaf_lt"))]
            f = lambda s, q, h: b2 + d * s * L + v * q * L + n * (h + 0.0155 + L * (0.22 * math.sin(math.pi * min(1.0, s * 0.8)) - 0.16 * abs(q) - 0.12 * s * s))
            b2 = b
            if hidden(f(0.6, 0.0, 0.0)):
                continue
            m, k = len(rim), len(out)
            tris = [(0, i, i + 1) for i in range(1, k - 3 + 1)] + [(0, m - i - 1, m - i) for i in range(1, k - 2)] + [(0, k - 2, k - 1), (0, k - 1, k)]
            up = 0.0
            for _ in range(8):
                mine = []
                for t3 in tris:
                    A, B, C = (f(rim[i][0], rim[i][1], up) for i in t3)
                    mine.append(((A + B + C) / 3, (B - A).cross(C - A).normalized()))
                if not any((p - q).length < 0.1 and u.dot(v_) > 0.997 and abs((p - q).dot(v_)) < 0.0085 for (p, u) in mine for (q, v_) in laid):
                    break
                up += 0.005
            laid += mine
            hi = [bm.verts.new(V3(f(s, q, up))) for (s, q) in rim]
            lo = [bm.verts.new(V3(f(s, q, up - 0.004))) for (s, q) in rim]
            for i in range(1, k - 1):   # two halves folded along the midrib
                for (q, w) in ((hi, 1), (lo, -1)):
                    if i < k - 2:
                        bm.faces.new((q[0], q[i], q[i + 1])[::w])
                        bm.faces.new((q[0], q[m - i - 1], q[m - i])[::w])
            for (q, w) in ((hi, 1), (lo, -1)):
                bm.faces.new((q[0], q[k - 2], q[k - 1])[::w])
                bm.faces.new((q[0], q[k - 1], q[k])[::w])
    for k, bm in bms.items():
        obj_from("IvyLeaf", bm, [k], sharp=35)


def wb_ivy(c):
    """Out of the engine bay, over the right fender and down its side to the ground; a tongue over the
    nose; and up from below over the left rear fender."""
    tree = c.bare
    rnd = random.Random(12)

    def lie(pts, n=3, reach=0.3):
        out = []
        for p in w_curve(pts, n):
            loc, nr, _, d = tree.find_nearest(g2b(p))
            q, m = b2g(loc), b2g(nr)
            out.append(q + m * 0.011 if d < reach else p)
        return out

    def face(p):
        _, nr, _, d = tree.find_nearest(g2b(p))
        n = b2g(nr)
        return n if d < 0.06 else Vector((0, 1, 0.1))
    stems = []
    j = lambda q: rnd.uniform(-q, q)
    for k in range(8):   # over the right fender and down its side
        z = -1.78 + 0.135 * k
        rise = [Vector((0.3 + j(0.05), 0.5, z)), Vector((0.4, 0.84, z)), Vector((0.5, 1.0, z))]
        stems.append(w_curve(rise, 3)[:-1] + lie([(0.52, 0.98, z), (0.62, 0.93, z + j(0.05)), (0.74, 0.9, z + j(0.07)), (0.86, 0.85, z + j(0.09)), (0.93, 0.74, z + j(0.1))] + ([(0.94, 0.62, z + j(0.1))] if k % 3 else [])))
    for k in range(5):   # over the nose, down to the teeth
        x = 0.3 - 0.13 * k
        stems.append(w_curve([(x, 0.6, -1.72), (x, 0.9, -1.83), (x + 0.01, 1.0, -1.93)], 3)[:-1] + lie([(x + 0.01, 1.0, -1.95), (x + 0.02, 0.96, -2.04), (x + 0.03, 0.88, -2.12), (x + 0.03 * (k - 2), 0.79 - 0.03 * (k % 3), -2.15)]))
    for k in range(9):   # standing up out of the bay
        x, z = rnd.uniform(-0.36, 0.4), rnd.uniform(-1.68, -0.95)
        h = rnd.uniform(0.95, 1.14)
        stems.append(w_curve([(x, 0.6, z), (x + j(0.06), 0.8, z), (x + j(0.12), h, z + j(0.1)), (x + j(0.2), h - 0.04, z + j(0.16))], 4))
    for k in range(6):   # behind the left rear wheel, up over the fender to the window
        z = 1.93 - 0.012 * k
        foot = w_curve([(-0.83 - 0.02 * k, 0.045, 1.96 - 0.04 * k), (-0.84 - 0.012 * k, 0.16, 1.95 - 0.02 * k), (-0.865, 0.3, z), (-0.885, 0.4, z)], 4)[:-2] if k in (0, 3) else []
        stems.append(foot + lie([(-0.89, 0.42, z - 0.01 * k), (-0.92, 0.62, z - 0.05 * k), (-0.88, 0.82, z - 0.09 * k), (-0.72, 0.93, z - 0.14 * k)] +
                     ([(-0.64, 1.02, z - 0.17 * k), (-0.56, 1.2, z - 0.2 * k), (-0.4, 1.36, z - 0.24 * k)][:k - 1] if k > 1 else [])))

    def hidden(p):
        loc, nr, _, _ = tree.find_nearest(g2b(p))
        return abs(p.x) > 0.5 and (p - b2g(loc)).dot(b2g(nr)) < -0.004
    wb_leafage(stems, 44, face, hidden)
    w_deform([o for o in w_meshes() if o.name.startswith("Ivy")], lambda p: Vector((math.copysign(min(abs(p.x), 0.93 + 0.25 * max(0.0, abs(p.x) - 0.93)), p.x), max(0.0, p.y), p.z)))


def wb_mound(x, z, r, h, seed):
    """Dirt heaped under a hub."""
    bm = bmesh.new()
    n = 20
    R = []
    for (f, hh) in ((1.0, 0.0), (0.82, 0.3), (0.6, 0.72), (0.36, 0.95), (0.12, 1.0)):
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            rr = r * f * (1 + 0.16 * N3((math.cos(a), 0, math.sin(a)), 1.7, seed) + 0.05 * math.sin(5 * a))
            q = Vector((x + rr * 0.72 * math.cos(a), h * hh * (1 + (0.25 * N3((math.cos(a) * f, f, math.sin(a) * f), 2.5, seed + 4) if hh else 0.0)), z + rr * math.sin(a)))
            ring.append(bm.verts.new(V3(q)))
        R.append(ring)
    for a, b in zip(R, R[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    o = obj_from("Mound", bm, ["wb_dirt"], sharp=60)
    densify(o, 0.06)
    paint_rules(o, [("wb_deep", lambda p, n_: N3(p, 7, 3) - 0.12, ["wb_dirt"])])


def wb_ground():
    w_blades([(0.72, 0.1, 1.66, 0.22, 9), (0.83, 0, 1.12, 0.3, 11), (0.78, 0, -1.12, 0.26, 10), (0.8, 0, -1.72, 0.3, 11), (-0.86, 0, -0.86, 0.22, 9),
              (-0.83, 0, 0.1, 0.16, 8), (-0.82, 0, 0.66, 0.28, 10), (0.84, 0, 0.1, 0.2, 9), (0.83, 0, 0.5, 0.3, 9), (-0.3, 0, -1.98, 0.26, 10), (0.15, 0, 1.96, 0.28, 10), (-0.5, 0, 1.98, 0.2, 9)], 15)
    rnd = random.Random(19)
    up = Vector((0, 1, 0))
    pts = [(Vector((rnd.uniform(-0.85, 0.85), 0.002, rnd.choice((-1, 1)) * rnd.uniform(1.8, 2.08))), up) for _ in range(10)]
    pts += [(Vector((s * rnd.uniform(0.82, 0.92), 0.002, rnd.uniform(-0.8, 0.9))), up) for s in (-1, 1) for _ in range(5)]
    w_litter([q for i, q in enumerate(pts) if all((q[0] - o_[0]).length > 0.12 for o_ in pts[:i])], 20)
