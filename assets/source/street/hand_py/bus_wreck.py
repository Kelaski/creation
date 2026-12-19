# The school bus wreck (small map redo): a fifties bus with a round nose and fat fenders. It scraped
# past something that opened its left side like a can and tore two rub rails loose, its nose took
# a knock, and somebody has been robbing it for parts since: a front wheel and an engine side panel
# are off, the back door hangs on one hinge. Same size, origin and collision as the bus it replaces
# (bus_py/bus.py, whose inside layout, folding door and ivy live on here in new shapes).
# Godot frame: front towards -z, door on +x. Everything on the body goes through b_warp().
COLORS.update(roles({
    "b_yel": "amber", "b_deep": "orange", "b_fade": "brass", "b_chalk": "wood_lt", "b_run": "wood", "b_bare": "steel", "b_inner": "stone_dk", "b_rail": "iron",
    "b_sash": "steel_dk", "b_black": "black", "b_frame": "iron", "b_frame2": "gunmetal", "b_seat": "green_deep", "b_seat2": "trim_green", "b_tear": "soil",
    "b_wheel": "stone_dk", "b_chrome": "steel_lt", "b_white": "trim_white", "b_paper": "paper", "b_red": "red_dk", "b_ink": "iron", "b_spray": "denim",
    "b_moss": "moss", "b_floor": "steel_dk", "b_tread": "rubber", "b_ply": "wood", "b_ply2": "wood_dk", "b_curt": "maroon", "b_blue": "denim", "b_lens": "steel_lt",
    "b_engine": "patina", "b_wire": "red", "b_block": "concrete", "b_sand": "cardboard", "b_bag": "purple", "b_core": "gunmetal", "b_vine": "wood_dk"}))
BW, BYS, BYF, BY0, BY1, BYR = 1.22, 0.52, 0.98, 1.74, 2.26, 2.785
BZF, BZR, BZA, BZB = -2.35, 4.65, -3.45, 2.7
BAY, BWR, BAR = 0.47, 0.5, 0.6     # axle height (the tires are flat), wheel and arch radius
BZS = [-1.42 + 0.71 * k for k in range(9)]   # window posts
BRAIL = (0.72, 1.10, 1.36, 1.62)
# bumps and bruises: (center, radius, push)
BDENT = [((-0.62, 1.12, -4.4), 0.8, (0.05, -0.03, 0.2)), ((-1.22, 1.22, 0.25), 1.15, (0.085, 0.0, 0.0)), ((1.05, 2.68, 4.25), 0.56, (-0.1, -0.1, -0.03)),
         ((0.25, 2.8, 1.9), 0.75, (0.0, -0.04, 0.0)), ((1.22, 1.3, 3.75), 0.5, (-0.032, 0.0, 0.0)), ((-0.7, 2.75, -1.2), 0.4, (0.01, -0.03, 0.0)), ((1.22, 0.75, 0.9), 0.35, (-0.03, 0.0, 0.0))]


def b_warp(p):
    """Where a point of the undamaged bus ends up: the windshield leans back, the dents push in."""
    p = Vector(p)
    q = p.copy()
    if p.y > 1.7 and BZF - 0.4 < p.z < BZF + 0.3:
        q.z += 0.16 * min(p.y - 1.7, 0.62) * min(1.0, max(0.0, 1 - (p.z - BZF) / 0.3))
    for (c, r, d) in BDENT:
        f = (p - Vector(c)).length / r
        if f < 1:
            q += Vector(d) * (1 - f * f) ** 2
    return q


def b_hw(y):
    return BW - (0.05 * (y - 1.68) if y > 1.68 else 0.0) - 0.03 * max(0.0, (0.64 - y) / 0.12) ** 2


def b_side(s):
    """place(u along z, v height, w into the body) on the side wall."""
    return lambda u, v, w: tuple(b_warp((s * (b_hw(v) - w), v, u)))


def b_front(u, v, w):
    return tuple(b_warp((u, v, BZF + w)))


def b_rear(u, v, w):
    return tuple(b_warp((u, v, BZR - w)))


def b_gash(p):
    """The long tear in the left side (negative inside): a ragged slit climbing to the rear."""
    u, v = p.z - 0.2, p.y - 1.22 - 0.1 * (p.z - 0.2)
    rag = 0.045 * noise.noise(Vector((u * 6, v * 7, 2.1))) + 0.025 * noise.noise(Vector((u * 17, v * 15, 5.1)))
    return (math.hypot(u / 0.9, v / 0.2) - 1) * 0.17 + rag


# ---- the body --------------------------------------------------------------------------------------
def b_wallskin(rings, seed_caps):
    """A one-sided skin through open outlines [(points, z)] (skirt over the roof to skirt); the end
    walls named in seed_caps are filled with an even net, ready to cut."""
    bm = bmesh.new()
    R = [[bm.verts.new(V3((x, y, z))) for (x, y) in pr] for (pr, z) in rings]
    for a, b in zip(R, R[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    for (k, s) in seed_caps:
        pr, z = rings[k]
        n = len(pr)
        pts, es = [tuple(p) for p in pr], [(i, (i + 1) % n) for i in range(n)]
        y0, y1, x1 = min(p[1] for p in pr), max(p[1] for p in pr), max(p[0] for p in pr)
        for i in range(-int(x1 / 0.075) - 1, int(x1 / 0.075) + 2):
            for j in range(1, int((y1 - y0) / 0.07)):
                q = ((i + 0.5 * (j % 2)) * 0.075, y0 + 0.07 * j)
                if sd_poly(q[0], q[1], pr) < -0.025:
                    pts.append(q)
        co, _, tris, orig, _, _ = geometry.delaunay_2d_cdt([Vector(p) for p in pts], es, [], 0, 1e-6)
        vs = {}
        for t in tris:
            if not inside((sum(co[i][0] for i in t) / 3, sum(co[i][1] for i in t) / 3), pr):
                continue
            for i in t:
                if i not in vs:
                    src = next((q for q in orig[i] if q < n), -1)
                    vs[i] = R[k][src] if src >= 0 else bm.verts.new(V3((co[i][0], co[i][1], z)))
            f = bm.faces.new([vs[i] for i in t])
            f.normal_update()
            if b2g(f.normal).z * s < 0:
                f.normal_flip()
    bm.normal_update()
    probe = max((x for x in bm.faces if len(x.verts) == 4), key=lambda x: b2g(x.calc_center_median()).x)
    if b2g(probe.normal).x < 0:
        for x in bm.faces:
            if len(x.verts) == 4:
                x.normal_flip()
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    bm.normal_update()
    return bm


def b_section():
    r = [(b_hw(y), y) for y in (BYS, 0.55, 0.59, 0.64, 0.74, 0.86, 0.98, 1.1, 1.22, 1.34, 1.46, 1.58, 1.68, 1.8, 1.92, 2.04, 2.16, 2.25, 2.32)]
    cx = b_hw(2.32) - 0.44
    for a in range(9, 91, 9):
        t = math.radians(a)
        r.append((cx + 0.44 * math.cos(t), 2.32 + (BYR - 0.02 - 2.32) * math.sin(t)))
    r += [(x, BYR - 0.02 * (x / cx) ** 2) for x in (cx * 0.75, cx * 0.5, cx * 0.25, 0.0)]
    return r + [(-x, y) for (x, y) in reversed(r[:-1])]


def b_shrink(pr, f, rh, rv):
    out = []
    for i, (x, y) in enumerate(pr):
        a, b = Vector(pr[max(i - 1, 0)]), Vector(pr[min(i + 1, len(pr) - 1)])
        t = (b - a).normalized()
        nx, ny = (t.y, -t.x) if y > 2.3 else (math.copysign(1.0, x), 0.0)
        out.append((x - nx * rh * f, y - ny * rv * f))
    return out


def b_body():
    pr = b_section()
    rings = []
    for k in range(6):
        a = math.radians(90 - 18 * k)
        rings.append((b_shrink(pr, 1 - math.cos(a), 0.26, 0.17), BZF + 0.26 * (1 - math.sin(a))))
    # k = 0 is the fully shrunk front wall, k = 5 the full section
    zs = {BZF + 0.26 + 0.12 * k for k in range(60)}
    for z in BZS:
        zs = {q for q in zs if abs(q - z) > 0.07} | {z - 0.055, z - 0.034, z - 0.016, z, z + 0.016, z + 0.034, z + 0.055}
    rings += [(pr, z) for z in sorted(zs) if BZF + 0.27 <= z < BZR - 0.34] + [(pr, BZR - 0.3)]
    for k in range(1, 7):
        a = math.radians(15 * k)
        rings.append((b_shrink(pr, 1 - math.cos(a), 0.3, 0.2), BZR - 0.3 + 0.3 * math.sin(a)))
    bm = b_wallskin(rings, ((0, -1), (-1, 1)))
    # the roof bows: rolled ridges over the roof at every window post
    for v in bm.verts:
        p = b2g(v.co)
        up = max(0.0, min(1.0, (p.y - 2.34) / 0.07))
        d = max([0.0] + [0.015 * math.cos(abs(p.z - z) / 0.05 * math.pi / 2) ** 2 for z in BZS if abs(p.z - z) < 0.05])
        if d * up:
            v.co += v.normal * d * up
    cen = lambda f: b2g(f.calc_center_median())
    side = lambda s, a=-9.0, b=9.0: (lambda f: cen(f).x * s > 0.85 and a - 0.3 < cen(f).z < b + 0.3)
    front = lambda f: cen(f).z < BZF + 0.12 and abs(cen(f).x) < 1.05
    back = lambda f: cen(f).z > BZR - 0.02
    for s in (-1, 1):
        for k in range(8):
            a, b = BZS[k] + 0.05, BZS[k + 1] - 0.05
            opening(bm, lambda p: sd_rrect(p.z, p.y, a, b, BY0, BY1, 0.075), side(s, a, b)).free()
        if s < 0:
            opening(bm, lambda p: sd_rrect(p.z, p.y, -2.03, -1.47, BY0, BY1, 0.075), side(s, -2.1, -1.4)).free()
            opening(bm, b_gash, side(s, -0.8, 1.2)).free()
        else:
            opening(bm, lambda p: sd_rrect(p.z, p.y, -2.05, -1.47, 0.0, BY1 + 0.02, 0.06), side(s, -2.1, -1.4)).free()
        opening(bm, lambda p: math.hypot(p.y - 0.45, p.z - BZB) - BAR, side(s, 2.0, 3.4)).free()
        opening(bm, lambda p: sd_rrect(p.x * s, p.y, 0.04, 0.9, 1.8, 2.28, 0.11), front).free()
        opening(bm, lambda p: sd_rrect(p.x * s, p.y, 0.44, 0.87, BY0, BY1, 0.08), back).free()
    door = opening(bm, lambda p: sd_rrect(p.x, p.y, -0.34, 0.34, 0.96, 2.22, 0.07), back)
    for (a, b) in ((1.72, 2.12), (1.16, 1.52)):
        opening(door, lambda p: sd_rrect(p.x, p.y, -0.24, 0.24, a, b, 0.07), lambda f: True).free()
    # real seams: the tail cap, the battery door and the fuel flap
    seams = [gap(bm, lambda p: p.z - 4.36, lambda f: 4.2 < cen(f).z < 4.5),
             gap(bm, lambda p: sd_rrect(p.z, p.y, -1.2, -0.5, 0.8, 1.04, 0.03), side(-1, -1.3, -0.4)),
             gap(bm, lambda p: sd_rrect(p.z, p.y, 3.52, 3.8, 0.8, 1.04, 0.03), side(1, 3.4, 3.9))]
    # the tear's edges curl outwards, and the sheet buckles round it
    move(bm, lambda p, n: p + n * 0.13 * math.exp(-max(0.0, b_gash(p)) / 0.05) * (0.55 + 0.9 * noise.noise(p * 5)) if p.x < -1 and p.y < 1.7 and abs(p.z - 0.2) < 1.3 else p)
    move(bm, lambda p, n: b_warp(p))
    o = shell("Body", bm, "b_yel", "b_inner", 0.028, rim="stain")
    panel_backs(seams, b_warp)
    b_paint_body(o)
    return o, door


B_RUNS = []


def b_runs():
    """Where water runs out of the window corners: (kind, side, along, top, length, half width)."""
    rnd = random.Random(88)
    out = []
    for s in (-1, 1):
        for k in range(9):
            for dz in (-0.085, 0.085):
                if rnd.random() < 0.62:
                    ln = rnd.uniform(0.12, 0.34) if rnd.random() < 0.6 else rnd.uniform(0.45, 0.95)
                    out.append(("s", s, BZS[k] + dz, BY0 + 0.005, ln, rnd.uniform(0.016, 0.034)))
        for (x, ln) in ((0.5, 0.5), (0.82, 0.8), (0.66, 0.25)):
            out.append(("r", s, s * x, BY0, ln, 0.028))
        for k in range(9):   # and down the roof's shoulders at the bows
            if rnd.random() < 0.7:
                out.append(("s", s, BZS[k] + 0.045, 2.72, rnd.uniform(0.25, 0.46), rnd.uniform(0.02, 0.035)))
    return out


def b_run_f(p, widen):
    best = -1.0
    for (kind, s, c, top, ln, w) in B_RUNS:
        if p.x * s < 0 or p.y > top or p.y < top - ln or (p.z > BZR - 0.25) != (kind == "r"):
            continue
        a = p.z if kind == "s" else p.x
        best = max(best, w * widen * (1 - (top - p.y) / ln) ** 0.6 - abs(a - c - 0.005 * math.sin(p.y * 9 + c * 9)))
    return best


def b_paint_body(o):
    B_RUNS[:] = b_runs()
    densify(o, 0.125)
    # cuts along every water run, so that the narrow streaks keep their shape
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for (kind, s, c, top, ln, w) in B_RUNS:
        ax = Vector((0, 0, 1)) if kind == "s" else Vector((1, 0, 0))
        for d in (-1.5, 0.0, 1.5):
            fs = []
            for f in bm.faces:
                q = b2g(f.calc_center_median())
                a = q.z if kind == "s" else q.x
                if abs(a - c) < 0.16 and top - ln - 0.08 < q.y < top + 0.04 and (q.x * s > 0.9 if kind == "s" else q.z > BZR - 0.1):
                    fs.append(f)
            g = fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=g, dist=1e-4, plane_co=V3(tuple(ax * (c + d * w))), plane_no=V3(tuple(ax)))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    Y = ["b_yel"]

    def fade(p, n):
        return n.y - 0.42 + 0.22 * N3(p, 1.1, 7)

    def chalk(p, n):
        return (n.y - 0.86) * 2 + 0.3 * N3(p, 0.9, 17) + 0.12 * N3(p, 3.3, 5) + 0.02

    def scrape(p, n):   # what tore the side ran along it first: bare bright metal, forward of the tear
        if p.x > -1 or not -1.9 < p.z < 1.3:
            return -1.0
        yc = 1.22 + 0.1 * (p.z - 0.2)
        t = min(1.0, (p.z + 1.75) / 0.9, (0.1 - p.z) / 0.3)
        return 0.1 * t - 0.01 + 0.05 * N3(p, 2, 4) - abs(p.y - yc)

    def low(p, n, more):
        a = 0.585 + 0.13 * N3(p, 1.9, 1) + 0.045 * N3(p, 6, 3) + more - p.y if n.y < 0.55 else -1.0
        if abs(p.x) > 1.0:
            a = max(a, 0.06 + 0.07 * N3(p, 3.5, 5) + more - abs(math.hypot(p.y - 0.45, p.z - BZB) - BAR))
            if p.x < 0 and abs(p.z - 0.2) < 1.6:
                a = max(a, 0.012 + 0.05 * N3(p, 5, 8) + more * 0.6 - max(0.0, b_gash(p)) - 0.5 * max(0.0, abs(p.z - 0.2) - 0.95))
        return a

    def belt(p, n, more):   # rust creeps out from under the belt rail and the tail seam
        a = 0.012 + 0.05 * N3(p, 3.1, 14) + more * 0.5 - abs(p.y - 1.585) if n.y < 0.55 and p.z < 4.3 else -1.0
        return max(a, 0.06 * N3(p, 2.7, 24) + more * 0.4 - abs(p.z - 4.36))

    def roof(p, n, more):
        if n.y < 0.5:
            return -1.0
        bow = min(abs(p.z - z) for z in BZS)
        return max(N3(p, 1.7, 21) - 0.66 + more, 0.16 * N3(p, 1.3, 41) - 0.025 - bow + more * 0.6)

    def moss(p, n):
        if n.y < 0.6:
            return -1.0
        return N3(p, 1.6, 31) + 0.3 * N3(p, 5, 33) - 0.62 + 0.62 * max(0.0, min(1.0, (p.z - 1.2) / 3.0)) - 0.5 * max(0.0, p.x)
    pale = Y + ["b_fade", "b_chalk"]
    paint_rules(o, [("b_fade", fade, Y), ("b_chalk", chalk, ["b_fade"]),
                    ("b_run", lambda p, n: b_run_f(p, 1.5), pale), ("b_bare", scrape, pale + ["b_run"]),
                    ("b_moss", moss, pale + ["b_run"]),
                    ("stain", lambda p, n: max(low(p, n, 0.06), belt(p, n, 0.05), roof(p, n, 0.07), b_run_f(p, 0.75)), pale + ["b_run", "b_bare"]),
                    ("rust", lambda p, n: max(low(p, n, 0.0), belt(p, n, 0.0), roof(p, n, 0.0)), pale + ["b_run", "b_bare", "stain"])], inner="b_inner")


def b_wear(o, seed, low=None, low_h=0.12, patch=0.5, fade_at=0.6, L=0.07, streaks=(), inner=None):
    """The body's wear on a loose yellow part."""
    grime(o, ["b_yel"], seed, low=low, low_h=low_h, patch=patch, fade="b_fade", fade_at=fade_at, streaks=streaks, inner=inner, L=L)


# ---- rails, rivets, trim that follow the body -------------------------------------------------------
BSEC = [(-0.006, -0.036), (0.009, -0.036), (0.022, -0.026), (0.026, -0.012), (0.017, -0.004), (0.017, 0.004), (0.026, 0.012), (0.022, 0.026), (0.009, 0.036), (-0.006, 0.036), (-0.022, 0.0)]


def b_plan(s, z0, z1, rear_x=None):
    """[(x as a share of the half width, z, outward normal)] along the side, on round the back
    corner to x = rear_x."""
    n = max(2, int((z1 - z0) / 0.26))
    zs = {round(z0 + (z1 - z0) * k / n, 4) for k in range(n + 1)}
    if s > 0:   # closer stations through the dent behind the rear wheel
        zs = {z for z in zs if not 3.3 < z < 4.2} | {3.33 + 0.12 * k for k in range(8) if z0 < 3.33 + 0.12 * k < z1 - 0.05} | {round(z1, 4)}
    pts = [(s, z, (s, 0.0)) for z in sorted(zs)]
    if rear_x is not None:
        for k in range(1, 8):
            a = math.radians(90 * k / 7)
            pts.append((s * (1 - 0.3 * (1 - math.cos(a)) / BW), BZR - 0.3 + 0.3 * math.sin(a), (s * math.cos(a), math.sin(a))))
        pts.append((s * rear_x / BW, BZR, (0.0, 1.0)))
    return pts


def b_rail(base, s, y, z0, z1, mk="b_rail", sec=BSEC, rear_x=None, bend=None):
    rings = []
    for (k, z, n) in b_plan(s, z0, z1, rear_x):
        rings.append([tuple((bend or (lambda q: q))(b_warp((k * b_hw(y) + n[0] * o, y + v, z + n[1] * o)))) for (o, v) in sec])
    return loft_rings(base, rings, mk, sharp=35)


def b_rails():
    def loose(z0, out, drop):   # past z0 (towards the front) the rail is torn off the wall
        def f(q):
            t = max(0.0, z0 - q.z)
            return q + Vector((-out * t ** 1.4, -drop * t ** 1.8, 0.16 * t * t))
        return f

    def curl(z0, out):          # past z0 (towards the rear) it curls out
        def f(q):
            t = max(0.0, q.z - z0)
            return q + Vector((-out * t ** 1.7, 0.25 * t * t, -0.9 * t * t))
        return f
    for y in (1.62, 1.36, 1.10):
        o = b_rail("RubRail", 1, y, -1.38, BZR - 0.3, rear_x=0.42)
        rust_on(o, "b_rail", y * 9, 0.42, L=0.3)
    for s in (-1, 1):
        b_rail("RubRail", s, 0.72, -1.38 if s > 0 else -2.06, 2.12)
        b_rail("RubRail", s, 0.72, 3.28, BZR - 0.3, rear_x=0.42)
    b_rail("RubRail", -1, 1.62, -2.06, BZR - 0.3, rear_x=0.42)
    b_rail("RubRail", -1, 1.36, -2.06, -0.22, bend=curl(-0.75, 0.75))
    b_rail("RubRail", -1, 1.36, 1.46, BZR - 0.3, rear_x=0.42)
    b_rail("RubRail", -1, 1.10, -2.06, -0.72)
    o = b_rail("RubRail", -1, 1.10, -0.1, BZR - 0.3, rear_x=0.42, bend=loose(1.35, 0.3, 0.42))
    rust_on(o, "b_rail", 3, 0.36, L=0.15)
    drip = [(-0.012, -0.014), (0.016, -0.018), (0.022, -0.006), (0.012, 0.012), (-0.012, 0.018)]
    for s in (-1, 1):
        b_rail("DripRail", s, 2.335, -2.06, BZR - 0.3, "b_fade", drip, rear_x=0.95)
        pts = [tuple(b_warp((s * (b_hw(0.8) + 0.008), 0.45 + BAR * math.sin(math.radians(a)), BZB + BAR * math.cos(math.radians(a))))) for a in range(8, 173, 6)]
        sweep_tube("ArchLip", pts, 0.021, "b_rail", 8)
    # rivets along the belt, the eaves and the skirt, all in one piece
    bm = bmesh.new()

    def rivet(c, n, r=0.011):
        c, n = Vector(c), Vector(n).normalized()
        u = n.cross(Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))).normalized()
        v = n.cross(u)
        ring = [bm.verts.new(V3(tuple(c + (u * math.cos(math.pi * i / 2.5) + v * math.sin(math.pi * i / 2.5)) * r - n * 0.002))) for i in range(5)]
        top = bm.verts.new(V3(tuple(c + n * 0.009)))
        for i in range(5):
            bm.faces.new((ring[i], ring[(i + 1) % 5], top))
    for s in (-1, 1):
        for (y, st) in ((1.688, 0.118), (2.297, 0.118), (0.585, 0.237)):
            z = -2.03 if s < 0 or y > 2.29 else -1.36
            while z < 4.32:
                if y > 1 or abs(z - BZB) > BAR + 0.06:
                    rivet(b_side(s)(z, y, 0.0), (s, 0.0, 0.0))
                z += st
        for k in range(10):
            rivet(b_rear(s * 0.385, 0.62 + 0.18 * k, 0.0), (0, 0, 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj_from("Rivet", bm, ["b_deep"], sharp=60)


# ---- windows ----------------------------------------------------------------------------------------
def b_dirt(u0, u1, y, h, pl, seed, w=0.004):
    """Dust banked up in the bottom of a pane."""
    n = 10
    top = [(u1 + (u0 - u1) * k / n, y + h * (0.55 + 0.35 * math.cos(2 * math.pi * k / n) + 0.3 * noise.noise(Vector((k * 0.6, seed, 0))))) for k in range(n + 1)]
    slab("PaneDirt", [(u0, y), (u1, y)] + top, pl, w, w + 0.006, "dust")


def b_teeth(u0, u1, v0, v1, pl, seed, big=0.4):
    """What is left of a smashed pane: teeth of glass standing in the frame."""
    rnd = random.Random(seed)
    u = u0
    while u < u1 - 0.04:
        w = min(rnd.uniform(0.07, 0.16), u1 - u)
        h = (v1 - v0) * rnd.uniform(0.12, big)
        slab("Shard", [(u, v0), (u + w, v0), (u + w * rnd.uniform(0.2, 0.8), v0 + h)], pl, 0.015, 0.02, "city_glass")
        u += w * 0.92
    for (uu, sg) in ((u0, 1), (u1, -1)):
        a = v0 + (v1 - v0) * rnd.uniform(0.45, 0.7)
        q = [(uu, a), (uu + sg * rnd.uniform(0.07, 0.14), a + 0.1), (uu, min(v1, a + rnd.uniform(0.16, 0.26)))]
        slab("Shard", q if sg > 0 else q[::-1], pl, 0.015, 0.02, "city_glass")


def b_window(s, z0, z1, state, seed):
    pl = b_side(s)
    out = rrect(z0, z1, BY0, BY1, 0.075, 4)
    frame_ring("Sash", out, pl, -0.012, 0.05, 0.026, "b_sash", grip=0.014)
    a, b, ym = z0 + 0.018, z1 - 0.018, (BY0 + BY1) / 2 + 0.02
    bar = rrect(z0 + 0.02, z1 - 0.02, ym - 0.016, ym + 0.016, 0.01, 2)
    if state == "gone":
        return
    if state in ("whole", "curtain"):
        slab("Pane", offset2d(out, 0.018), pl, 0.013, 0.019, "city_glass")
        slab("SashBar", bar, pl, 0.004, 0.028, "b_sash")
        b_dirt(a + 0.02, b - 0.02, BY0 + 0.02, 0.1, pl, seed, 0.003)
    if state == "down":      # the upper sash dropped behind the lower one
        slab("Pane", [(u, min(v, ym)) for (u, v) in offset2d(out, 0.018)], pl, 0.013, 0.019, "city_glass")
        slab("SashBar", bar, pl, 0.004, 0.028, "b_sash")
        slab("SashBar", rrect(a + 0.01, b - 0.01, ym - 0.064, ym - 0.02, 0.01, 2), pl, 0.034, 0.052, "b_sash")
        slab("Pane", rrect(a + 0.01, b - 0.01, BY0 + 0.03, ym - 0.03, 0.03, 3), pl, 0.041, 0.046, "city_glass")
        b_dirt(a + 0.02, b - 0.02, BY0 + 0.02, 0.07, pl, seed, 0.003)
    if state == "smash":
        b_teeth(a, b, BY0 + 0.018, BY1 - 0.03, pl, seed)
    if state == "ply":       # boarded from outside, two crooked planks
        for (v, h, tilt, mk) in ((BY0 + 0.12, 0.1, 0.05, "b_ply"), (BY0 + 0.36, 0.11, -0.035, "b_ply2")):
            q = [(z0 - 0.07, v - h - tilt), (z1 + 0.06, v - h + tilt), (z1 + 0.075, v + h + tilt), (z0 - 0.05, v + h - tilt)]
            slab("Ply", q, pl, -0.034 - 0.01 * (h > 0.105), -0.0085 - 0.01 * (h > 0.105), mk)
            for (u, vv) in ((z0 - 0.03, v - tilt), (z1 + 0.035, v + tilt)):
                for dv in (-0.05, 0.05):
                    tb("Nail", pl(u, vv + dv, 0.002), pl(u, vv + dv, -0.041 - 0.01 * (h > 0.105)), 0.011, "b_frame2", 6)
    if state == "curtain":   # somebody sleeps in here: a sheet on a wire
        rows = []
        for k in range(21):
            u = z0 - 0.02 + (z1 - z0 + 0.04) * k / 20
            w = 0.075 + 0.018 * math.sin(k * 1.9)
            hem = BY0 - 0.06 + 0.05 * math.sin(k * 0.7)
            top = BY1 + 0.02 - 0.02 * math.sin(math.pi * k / 20)
            rows.append([pl(u, v, ww) for (v, ww) in ((top, w - 0.003), (hem, w - 0.004), (hem, w + 0.004), (top, w + 0.003))])
        loft_rings("Curtain", rows, "b_curt", sharp=60)


def b_windows():
    L = ("whole", "smash", "gone", "smash", "whole", "curtain", "down", "whole")
    R = ("down", "whole", "smash", "ply", "whole", "whole", "down", "smash")
    for (s, st) in ((-1, L), (1, R)):
        for k in range(8):
            b_window(s, BZS[k] + 0.05, BZS[k + 1] - 0.05, st[k], 10 * s + k)
    b_window(-1, -2.03, -1.47, "down", 33)
    # the windshield: the driver's half starred, the other half knocked in
    for s in (-1, 1):
        o = rrect(*sorted((s * 0.04, s * 0.9)), 1.8, 2.28, 0.11, 7)
        frame_ring("Gasket", o, b_front, -0.014, 0.058, 0.024, "gasket", grip=0.009)
        if s < 0:
            slab("Windshield", offset2d(o, 0.015), b_front, 0.008, 0.014, "city_glass")
            b_dirt(-0.84, -0.1, 1.82, 0.12, b_front, 3.0, -0.002)
        else:
            b_teeth(0.12, 0.82, 1.82, 2.26, b_front, 71, 0.5)
        o = rrect(*sorted((s * 0.44, s * 0.87)), BY0, BY1, 0.08, 6)
        frame_ring("Gasket", o, b_rear, -0.01, 0.037, 0.022, "gasket", grip=0.009)
        if s > 0:
            slab("RearPane", offset2d(o, 0.015), b_rear, 0.01, 0.016, "city_glass")
            b_dirt(0.47, 0.84, BY0 + 0.018, 0.14, b_rear, 8.0, 0.0)
        else:
            b_teeth(-0.85, -0.46, BY0 + 0.015, BY1 - 0.02, b_rear, 72, 0.5)
    c = (-0.5, 2.06)
    for k in range(11):
        a = 2 * math.pi * k / 11 + 0.2
        r1 = (0.2, 0.3, 0.24)[k % 3]
        q = [(c[0] + r * math.cos(a + 0.5 * (r - 0.1)), c[1] + r * math.sin(a + 0.4 * (r - 0.1)) * 0.75) for r in (0.02, r1 * 0.5, r1)]
        if all(-0.86 < u < -0.08 and 1.84 < v < 2.24 for (u, v) in q):
            sweep_tube("Crack", [b_front(u, v, 0.006) for (u, v) in q], 0.0035, "b_white", 4)
    for r in (0.07, 0.14):
        q = [(c[0] + (r + 0.012 * math.sin(a * 3)) * math.cos(a), c[1] + (r + 0.012 * math.sin(a * 3)) * math.sin(a) * 0.75) for a in [2 * math.pi * k / 14 for k in range(14)]]
        sweep_tube("Crack", [b_front(u, v, 0.006) for (u, v) in q], 0.003, "b_white", 4, closed=True)
    for (x, ax) in ((-0.62, 0.2), (0.3, 0.33)):
        tb("WiperPivot", b_front(x, 1.76, 0.02), b_front(x, 1.76, -0.035), 0.02, "b_frame2", 12)
        e = (x + ax, 1.98 if x < 0 else 1.86)
        tb("WiperArm", b_front(x, 1.76, -0.028), b_front(*e, -0.034), 0.009, "b_frame", 8)
        tb("WiperBlade", b_front(e[0] - 0.1, e[1] - 0.11, -0.02), b_front(e[0] + 0.1, e[1] + 0.11, -0.02), 0.01, "rubber", 8)


# ---- lamps, signs, lettering ------------------------------------------------------------------------
def b_lamp(x, y, z, sg, r, mk, brow=0.07, dead=False):
    """A round lamp facing sg * z in a black bezel under its own brow. None of them works."""
    revolve("LampBezel", [(-0.02 * sg, 0.0), (-0.02 * sg, r + 0.02), (0.014 * sg, r + 0.02), (0.02 * sg, r + 0.012), (0.012 * sg, r), (-0.004 * sg, r - 0.004), (-0.004 * sg, 0.0)], (x, y, z), "z", "b_frame", 16)
    if dead:
        revolve("LampBowl", [(0.003 * sg, 0.0), (0.003 * sg, r * 0.7), (0.0035 * sg, r - 0.006), (-0.01 * sg, r - 0.006), (-0.01 * sg, 0.0)], (x, y, z), "z", "b_bare", 20)
        tb("LampBulb", (x, y, z), (x, y, z + 0.02 * sg), 0.013, "b_lens", 10)
    else:
        revolve("LampLens", [(-0.002 * sg, 0.0), (-0.002 * sg, r - 0.005), (0.016 * sg, r - 0.01), (0.03 * sg, r * 0.6), (0.035 * sg, 0.0)], (x, y, z), "z", mk, 16)
    if brow:
        rows = []
        for k in range(15):
            a = math.radians(-8 + 196 * k / 14)
            d = brow * (0.25 + 0.75 * max(0.0, math.sin(a)))
            rows.append([(x + q * math.cos(a), y + q * math.sin(a), z + sg * e) for (q, e) in ((r + 0.008, -0.01), (r + 0.02, -0.01), (r + 0.02, d), (r + 0.008, d))])
        loft_rings("LampBrow", rows, "b_frame", sharp=40)


def b_paint_text(base, s, size, u0, v0, side, mk, bold, lean=0.0):
    """Big painted letters over the side wall and its rails: cut along each rail's edges and laid
    onto it, so the paint runs over them."""
    o = text_mesh(base, s, size, lambda u, v, w: (u, v, w), 0.007, mk, bold, res=5)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    edges = [(-0.044, 0.0), (-0.028, 0.026), (0.028, 0.026), (0.044, 0.0)]
    for y in [r - v0 + e for r in BRAIL for (e, h) in edges if abs(r - v0) < size / 2 + 0.05]:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=V3((0, y, 0)), plane_no=V3((0, 1, 0)))
    pl = b_side(side)
    for v in bm.verts:
        p = b2g(v.co)
        y = v0 + p.y
        lift = max([0.0] + [lin(edges, y - r) for r in BRAIL if abs(y - r) < 0.044])
        v.co = V3(pl(u0 - side * (p.x + lean * p.y), y, -lift - p.z))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    if b2g(max(bm.faces, key=lambda f: f.calc_area()).normal).x * side < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()


def b_signs():
    for (pl, z, sg) in ((b_front, BZF, -1), (b_rear, BZR, 1)):
        slab("SignBack", rrect(-0.5, 0.5, 2.355, 2.605, 0.07, 5), pl, -0.035, 0.2, "b_frame")
        slab("SignFace", rrect(-0.465, 0.465, 2.385, 2.575, 0.045, 5), pl, -0.043, -0.03, "b_yel")
        text_mesh("SignInk", "SCHOOL BUS", 0.1, lambda u, v, w: pl(sg * u, 2.48 + v, -0.043 - w), 0.007, "b_ink", bold=0.006, res=3)
        for s in (-1, 1):
            slab("LampPod", rrect(*sorted((s * 0.53, s * 0.9)), 2.37, 2.585, 0.08, 5), pl, -0.03, 0.24, "b_frame")
            for (x, mk, dead) in ((0.622, "lens_amber", False), (0.805, "lens_red", s > 0 and sg < 0)):
                q = pl(s * x, 2.475, -0.045)
                b_lamp(q[0], q[1], q[2], sg, 0.066, mk, 0.085, dead)
        for x in (-0.2, 0.0, 0.2):   # three clearance lamps on the brow of the roof
            c = Vector((x, 2.695, z - sg * 0.075))
            drum("ClearLampBase", tuple(c - Vector((0, 0.01, sg * 0.03))), tuple(c + Vector((0, 0.0, sg * 0.01))), 0.034, "b_frame", 14, 0.012)
            if not (x > 0.1 and sg < 0):
                drum("ClearLamp", tuple(c), tuple(c + Vector((0, 0, sg * 0.03))), 0.025, "lens_red" if sg > 0 else "lens_amber", 14, 0.014)
    for s in (-1, 1):
        for (x, y, r, mk, dead) in ((0.64, 1.49, 0.062, "lens_red", False), (0.81, 1.49, 0.062, "lens_amber", s < 0), (0.64, 1.23, 0.05, "b_lens", False), (0.85, 0.9, 0.04, "lens_red", s > 0)):
            b_lamp(s * x, y, BZR + 0.012, 1, r, mk, 0.0, dead)
        # the district's name and the bus's number, between the rails
        pl = b_side(s)
        text_mesh("Letter", "SOOTY SHORES SCHOOLS", 0.125, lambda u, v, w: pl((1.05 if s > 0 else 2.7) - s * u, 1.49 + v, -w), 0.007, "b_ink", bold=0.01, res=2)
        text_mesh("Letter", "07", 0.15, lambda u, v, w: pl((-1.12 if s > 0 else -1.5) - s * u, 1.235 + v, -w), 0.007, "b_ink", bold=0.012, res=4)
    text_mesh("Letter", "07", 0.15, lambda u, v, w: b_rear(0.61 + u, 0.9 + v, -w), 0.007, "b_ink", bold=0.012, res=4)
    # sprayed on the right side by somebody who was glad
    b_paint_text("Spray", "NO CLASS", 0.46, 0.5, 1.02, 1, "b_spray", 0.035, 0.12)


# ---- the doors, the stop arm, the mirrors ------------------------------------------------------------
def b_doors(rear):
    # the back door: cut from the body, its top hinge torn, so it hangs open and sags
    H = Vector((-0.34, 1.2, BZR))
    RD = _rot(-33, 0, -6)
    sw = lambda p: RD @ (Vector(p) - H) + H
    un = lambda p: RD.transposed() @ (Vector(p) - H) + H
    move(rear, lambda p, n: sw(p))
    o = shell("RearDoor", rear, "b_yel", "b_inner", 0.034, rim="b_rail")
    grime(o, ["b_yel"], 6, patch=0.4, L=0.06, inner="b_inner", streaks=[(sw((-0.2, 1.72, BZR)), 0.35, 0.03), (sw((0.22, 1.16, BZR)), 0.2, 0.03)],
          extra=[("rust", lambda p, n: 1.0 + 0.1 * N3(p, 4, 2) - un(p).y, ["b_yel"])])
    dp = lambda u, v, w: tuple(sw((u, v, BZR - w)))
    for (k, (a, b)) in enumerate(((1.72, 2.12), (1.16, 1.52))):
        o = rrect(-0.24, 0.24, a, b, 0.07, 6)
        frame_ring("Gasket", o, dp, -0.01, 0.044, 0.02, "gasket", grip=0.009)
        if k == 0:
            slab("RearDoorPane", offset2d(o, 0.014), dp, 0.012, 0.018, "city_glass")
            b_dirt(-0.21, 0.21, a + 0.018, 0.09, dp, 4.0, 0.0015)
        else:
            b_teeth(-0.22, 0.22, a + 0.014, b - 0.02, dp, 73)
    text_mesh("DoorInk", "EMERGENCY DOOR", 0.045, lambda u, v, w: dp(u, 2.165 + v, -w), 0.007, "b_ink", bold=0.004, res=2)
    tb("DoorLever", dp(0.27, 1.62, 0.01), dp(0.27, 1.62, -0.05), 0.022, "b_chrome", 12)
    sweep_tube("DoorLever", [dp(0.27, 1.62, -0.045), dp(0.2, 1.62, -0.055), dp(0.1, 1.6, -0.05)], 0.013, "b_chrome", 10)
    for y in (1.2, 2.02):
        tb("RearHinge", (-0.352, y - 0.055, BZR + 0.012), (-0.352, y + 0.055, BZR + 0.012), 0.019, "b_frame2", 12)
        slab("HingeLeaf", rrect(-0.425, -0.352, y - 0.045, y + 0.045, 0.02, 3), b_rear, -0.0095, 0.004, "b_frame2")
        slab("HingeLeaf", rrect(-0.348, -0.25, y - 0.045, y + 0.045, 0.02, 3), dp, -0.0095, 0.004, "b_frame2")
    frame_ring("RearFrame", rrect(-0.34, 0.34, 0.96, 2.22, 0.07, 5), b_rear, -0.0065, 0.04, 0.012, "gasket")
    # the folding door: the front leaf swung out, the back one off its top pivot
    for (z, sz) in ((-2.05, 1), (-1.47, -1)):
        slab("DoorPost", rrect(*sorted((z - 0.004 * sz, z + 0.034 * sz)), BYS + 0.005, BY1 + 0.01, 0.01, 2), b_side(1), -0.008, 0.06, "b_sash")
    slab("DoorHead", rrect(-2.04, -1.48, BY1 - 0.02, BY1 + 0.035, 0.012, 2), b_side(1), -0.0095, 0.05, "b_sash")
    for (zh, yw, rl, s) in ((-2.0, 64, 0, 1), (-1.52, -50, -5, -1)):
        at((b_hw(1.4) - 0.005, 0.56, zh), yaw=yw, roll=rl)
        pl = lambda u, v, w: (w, v, s * u)
        holes = [rrect(0.04, 0.23, 1.02, 1.6, 0.05, 4), rrect(0.04, 0.23, 0.16, 0.9, 0.05, 4)]
        o = plate("DoorLeaf", rrect(0.0, 0.27, 0.0, 1.66, 0.035, 4), holes, pl, -0.018, 0.018, "b_yel")
        rust_on(o, "b_yel", 60 + s, 0.22, low=0.6, L=0.12)
        for (k, h) in enumerate(holes):
            frame_ring("Gasket", h, pl, -0.025, 0.025, 0.012, "gasket", grip=0.009)
            if s > 0 or k:
                slab("DoorPane", offset2d(h, 0.008), pl, -0.003, 0.003, "city_glass")
            else:
                b_teeth(0.05, 0.22, 1.035, 1.58, lambda u, v, w: pl(u, v, w - 0.0175), 75, 0.35)
        slab("DoorSeal", rrect(0.262, 0.295, 0.02, 1.64, 0.012, 3), pl, -0.025, 0.025, "rubber")
        tb("DoorPivot", (0, -0.03, 0), (0, 0.06, 0), 0.027, "b_frame2", 12)
        at()
    # the stop arm, left swung out
    cy, cz, x0 = 1.49, -1.76, -b_hw(1.49)
    tb("StopArmBase", (x0 + 0.02, cy, cz), (x0 - 0.03, cy, cz), 0.075, "b_frame", 16)
    for dy in (-0.07, 0.07):
        sweep_tube("StopArmBar", [(x0 - 0.02, cy + dy * 0.6, cz), (x0 - 0.1, cy + dy, cz), (x0 - 0.36, cy + dy, cz)], 0.013, "b_frame", 8)
    oc = lambda r: [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    sp = lambda u, v, w: (u, v, w)
    at((x0 - 0.5, cy, cz), yaw=-6, roll=4)
    slab("StopSign", oc(0.245), sp, -0.01, 0.01, "b_white")
    for sg in (-1, 1):
        slab("StopFace", oc(0.222), lambda u, v, w: (u, v, sg * (0.0105 + w)), -0.005, 0.006, "b_red")
        text_mesh("StopInk", "STOP", 0.13, lambda u, v, w: (sg * u, v, sg * (0.0165 + w)), 0.007, "b_white", bold=0.012, res=3)
        for y in (0.165, -0.165):
            revolve("StopLamp", [(sg * 0.0145, 0.0), (sg * 0.0145, 0.036), (sg * 0.028, 0.034), (sg * 0.04, 0.02), (sg * 0.043, 0.0)], (0, y, 0), "z", "lens_red", 16)
    at()
    # mirrors: a long one each side on hoop arms (the right one has lost its glass), one round one on
    # its stalk over the right fender
    for s in (-1, 1):
        x = s * (BW + 0.3)
        for (y, y2) in ((2.28, 2.3), (1.8, 1.84)):
            p0 = b_side(s)(BZF + 0.3, y, 0.01)
            sweep_tube("MirrorArm", [p0, (s * (BW + 0.1), y2, BZF + 0.12), (x, y2, BZF - 0.06)], 0.014, "b_frame", 8)
            tb("MirrorFoot", p0, b_side(s)(BZF + 0.3, y, -0.02), 0.032, "b_frame", 12)
        sweep_tube("MirrorBar", [(x, 1.82, BZF - 0.06), (x, 2.32, BZF - 0.06)], 0.014, "b_frame", 8)
        at((x, 2.07, BZF - 0.075), yaw=s * 14, roll=0 if s < 0 else -9)
        slab("Mirror", rrect(-0.1, 0.1, -0.2, 0.2, 0.06, 6), sp, -0.035, 0.0, "b_frame")
        slab("MirrorGlass", rrect(-0.083, 0.083, -0.183, 0.183, 0.048, 6), sp, -0.004, 0.0075, "b_lens" if s < 0 else "b_ply2")
        at()
    hub = Vector((1.16, 1.7, -4.16))
    sweep_tube("MirrorArm", [(1.0, 1.09, -3.9), (1.08, 1.4, -4.06), tuple(hub)], 0.014, "b_frame", 8)
    sweep_tube("MirrorArm", [(1.0, 1.13, -3.5), (1.1, 1.45, -3.85), tuple(hub)], 0.014, "b_frame", 8)
    at(tuple(hub + Vector((0, 0.07, -0.02))), yaw=180, pitch=12)
    revolve("RoundMirror", [(0.03, 0.0), (0.028, 0.08), (0.0, 0.125), (-0.012, 0.13), (-0.02, 0.122), (-0.02, 0.0)], (0, 0, 0), "z", "b_frame", 28)
    revolve("RoundMirrorGlass", [(0.0, 0.0), (0.0, 0.112), (-0.026, 0.11), (-0.06, 0.07), (-0.07, 0.0)], (0, 0, 0), "z", "b_lens", 28)
    at()
    sweep_tube("MirrorStub", [(-1.0, 1.07, -3.85), (-1.06, 1.3, -3.94), (-1.2, 1.4, -3.9), (-1.28, 1.33, -3.86)], 0.014, "b_frame", 8)


# ---- the nose ----------------------------------------------------------------------------------------
BHW = [(-4.45, 0.66), (-4.1, 0.72), (-3.4, 0.8), (-2.33, 0.92)]
BHT = [(-4.45, 1.5), (-4.1, 1.58), (-3.4, 1.675), (-2.33, 1.745)]
BH0 = 0.82


def b_hood_sec(z, f=0.0):
    w, h = soft(BHW, z, 0.3), soft(BHT, z, 0.3)
    out = []
    for k in range(33):
        a = math.pi * k / 32
        c, s = math.cos(a), max(0.0, math.sin(a))
        x = w * math.copysign(abs(c) ** 0.6, c)
        y = BH0 + (h - BH0) * s ** 0.7 + 0.014 * max(0.0, 1 - abs(x) / 0.045)
        out.append((x * (1 - f * 0.17 / w), BH0 + (y - BH0) * (1 - f * 0.17 / (h - BH0))))
    return out


def b_hood_x(y, z):
    w, h = soft(BHW, z, 0.3), soft(BHT, z, 0.3)
    s = min(1.0, (y - BH0) / (h - BH0)) ** (1 / 0.7)
    return w * math.sqrt(max(0.0, 1 - s * s)) ** 0.6


def offset_round(poly, r, n):
    """A convex counter-clockwise polygon grown by r, its corners round."""
    out = []
    m = len(poly)
    for i in range(m):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % m])
        d0, d1 = (b - a).normalized(), (c - b).normalized()
        a0, a1 = math.atan2(-d0.x, d0.y), math.atan2(-d1.x, d1.y)
        while a1 < a0:
            a1 += 2 * math.pi
        for k in range(n + 1):
            t = a0 + (a1 - a0) * k / n
            out.append((b.x + r * math.cos(t), b.y + r * math.sin(t)))
    return out


def b_nose():
    rings = []
    for k in range(6):
        a = math.radians(90 - 18 * k)
        z = -4.45 + 0.22 * (1 - math.sin(a))
        rings.append((b_hood_sec(z, 1 - math.cos(a)), z))
    rings += [(b_hood_sec(-4.23 + 0.1 * k), -4.23 + 0.1 * k) for k in range(1, 20)]
    bm = b_wallskin(rings, ((0, -1),))
    cen = lambda f: b2g(f.calc_center_median())
    grille = [(-0.43, 0.96), (0.43, 0.96), (0.34, 1.2), (-0.34, 1.2)]
    opening(bm, lambda p: sd_poly(p.x, p.y, grille, 0.07), lambda f: cen(f).z < -4.36).free()
    seam = lambda z: 1.4 + 0.07 * (z + 4.4) / 2.0
    panel = opening(bm, lambda p: sd_rrect(p.z, p.y, -3.98, -2.72, 1.02, seam(p.z) - 0.02, 0.06), lambda f: cen(f).x > 0.4)
    seams = [gap(bm, lambda p: p.y - seam(p.z), lambda f: cen(f).x * s > 0.3 and cen(f).z > -4.22 and abs(cen(f).y - 1.43) < 0.2) for s in (-1, 1)]
    move(bm, lambda p, n: b_warp(p))
    o = shell("Hood", bm, "b_yel", "b_black", 0.02, rim="b_rail")
    panel_backs(seams, b_warp)
    b_wear(o, 21, low=BH0, low_h=0.13, patch=0.42, fade_at=0.5, L=0.055, inner="b_black")
    # the side panel somebody took off, lying by the bus
    c = Vector((b_hood_x(1.2, -3.35), 1.2, -3.35))
    lay = _rot(28) @ _rot(0, 0, 90)
    move(panel, lambda p, n: lay @ (p - c) + Vector((1.68, 0.0, -2.02)))
    low = min(b2g(v.co).y for v in panel.verts)
    move(panel, lambda p, n: p + Vector((0, 0.014 - low, 0)))
    o = shell("LoosePanel", panel, "b_yel", "b_black", 0.018, rim="b_rail")
    b_wear(o, 5, patch=0.3, fade_at=0.8, L=0.07)
    # louvers on the left side panel
    for k in range(10):
        z = -3.82 + 0.115 * k
        rows = []
        for (y, q) in ((1.09, 0.0), (1.11, 0.8), (1.15, 1.0), (1.28, 1.0), (1.32, 0.8), (1.34, 0.0)):
            rows.append([tuple(b_warp((-(b_hood_x(y, z) + e), y, z + dz))) for (e, dz) in ((-0.012, -0.032), (0.002 + 0.02 * q, 0.02), (0.002 + 0.02 * q, 0.028), (-0.012, 0.028))])
        loft_rings("Louver", rows, "b_yel", sharp=30)
        tb("LouverSlot", tuple(b_warp((-(b_hood_x(1.12, z) + 0.006), 1.12, z + 0.0285))), tuple(b_warp((-(b_hood_x(1.31, z) + 0.006), 1.31, z + 0.0285))), 0.008, "b_black", 6)
    for s in (-1, 1):
        for z in (-3.95, -2.75):
            y = seam(z)
            at(tuple(b_warp((s * b_hood_x(y, z), y, z))), roll=s * 24)
            rb("HoodLatch", -0.02, 0.02, -0.06, 0.055, -0.02, 0.02, 0.008, "b_chrome")
            at()
    # the grille: a chrome mouth, some of its teeth out
    G = lambda u, v, w: tuple(b_warp((u, v, -4.45 - w)))
    ol = offset_round(grille, 0.07, 8)
    frame_ring("GrilleRing", ol, G, -0.03, 0.026, 0.028, "b_chrome", grip=0.02)
    for k in range(5):
        y = 0.935 + 0.058 * k
        hw = 0.49 - 0.36 * max(0.0, y - 0.96)
        u0, u1 = -hw, hw
        if k == 2:
            u1 = 0.1
        if k == 3:
            u0 = -0.12
        droop = {2: -0.05, 3: 0.03}.get(k, 0.0)
        pts = []
        for j in range(13):
            u = u0 + (u1 - u0) * j / 12
            e = max(0.0, (u + 0.1) / 0.2) if k == 2 else max(0.0, (0.15 - u) / 0.27) if k == 3 else 0.0
            pts.append(G(u, y + droop * e * e, 0.0 + 0.045 * (1 - (u / 0.5) ** 2) + 0.05 * e * e))
        sweep_tube("GrilleBar", pts, 0.015, "b_chrome", 8)
    tb("GrillePost", G(0.0, 0.9, 0.022), G(0.0, 1.26, 0.022), 0.016, "b_chrome", 10)
    slab("Badge", [(0.19 * math.cos(math.pi * k / 14), 1.332 + 0.03 * math.sin(math.pi * k / 14)) for k in range(28)], G, -0.03, 0.014, "b_chrome")
    text_mesh("BadgeInk", "PLODDER", 0.03, lambda u, v, w: G(-u, 1.332 + v, 0.014 + w), 0.006, "b_red", bold=0.004, res=2)
    # the chrome strip down the hood, and the apron that closes the nose down to the bumper irons
    top = []
    for z in [-4.2 + 0.085 * k for k in range(16)]:
        ys = []
        for h in [h for h in bpy.data.objects if h.type == "MESH" and h.name.split("_")[0].split(".")[0] == "Hood"]:
            mi = h.matrix_world.inverted()
            ok, hit, nn, idx = h.ray_cast(mi @ V3((0.0, 2.6, z)), mi.to_3x3() @ V3((0, -1, 0)))
            if ok:
                ys.append(b2g(h.matrix_world @ hit).y)
        if ys:
            top.append((0.0, max(ys) + 0.003, z))
    sweep_tube("HoodStrip", top, 0.014, "b_chrome", 8)
    rows = []
    for k in range(17):
        x = -0.7 + 1.4 * k / 16
        back = 0.24 * abs(x / 0.7) ** 2.5
        rows.append([tuple(b_warp((x, y, z + back))) for (y, z) in ((0.87, -4.41), (0.8, -4.44), (0.68, -4.4), (0.588, -4.3), (0.588, -4.28), (0.68, -4.375), (0.8, -4.415), (0.87, -4.39))])
    b_wear(loft_rings("Apron", rows, "b_yel", sharp=40), 77, low=0.59, low_h=0.1, patch=0.4, L=0.1)
    sweep_tube("HoodSeal", [(x * 1.004, y + 0.004, -2.37) for (x, y) in b_hood_sec(-2.37) if y > 0.95], 0.014, "gasket", 8)


def b_fender(s):
    rows = []
    for k in range(33):
        t = k / 32
        a = math.radians(-14 + 190 * t)
        z1 = 1.2 if math.cos(a) > 0 else 1.1
        rr = 0.585
        tip = 1.0 if t > 0.1 else 0.75 + 2.5 * t
        pr = [(0.6, 0.0), (0.7, 0.06), (0.82, 0.095), (0.94, 0.105), (1.04, 0.095), (1.12, 0.065), (1.17, 0.02), (1.19, -0.035), (1.185, -0.07)]
        loop = pr + [(x - (0.02 if i > 3 else 0.0), d - 0.02) for i, (x, d) in reversed(list(enumerate(pr)))]
        rows.append([tuple(b_warp((s * x, BAY + (rr + d * tip) * math.sin(a), BZA + (rr + d * tip) * math.cos(a) * z1))) for (x, d) in loop])
    o = loft_rings("Fender", rows, "b_yel", sharp=48)
    b_wear(o, 30 + s, low=0.33, low_h=0.2, patch=0.36, fade_at=0.62, L=0.095)
    lip = [tuple(b_warp((s * 1.178, BAY + 0.512 * math.sin(math.radians(a)), BZA + 0.512 * math.cos(math.radians(a)) * (1.2 if math.cos(math.radians(a)) > 0 else 1.1)))) for a in range(-12, 175, 6)]
    sweep_tube("FenderLip", lip, 0.015, "b_rail", 8)
    # the step between fender and cab, on its bracket
    rb("FenderStep", *sorted((s * 0.8, s * 1.17)), 0.44, 0.475, -2.82, BZF + 0.03, 0.012, "b_floor")
    for k in range(4):
        bb("StepRidge", *sorted((s * 0.84, s * 1.13)), 0.47, 0.483, -2.66 + 0.08 * k, -2.63 + 0.08 * k, 0.003, "b_bare")
    bb("StepBracket", *sorted((s * 0.42, s * 0.84)), 0.45, 0.63, -2.64, -2.56, 0.008, "b_frame")
    rb("InnerWing", *sorted((s * 0.5, s * 0.78)), 0.62, 1.0, -3.98, -2.4, 0.03, "b_black")


def b_lampsfront():
    for s in (-1, 1):
        at(tuple(b_warp((s * 0.8, 1.2, -4.12))), yaw=-s * 2)
        o = revolve("LampPodF", [(-0.02, 0.0), (-0.02, 0.146), (0.04, 0.15), (0.12, 0.138), (0.22, 0.1), (0.3, 0.045), (0.33, 0.0)], (0, 0, 0), "z", "b_yel", 32)
        b_wear(o, 44 + s, patch=0.3, fade_at=0.7, L=0.05)
        tb("LampFoot", (0.0, -0.22, 0.1), (0.0, -0.1, 0.06), 0.05, "b_yel", 16)
        hoop("HeadRing", [(-0.018, 0.118), (-0.034, 0.126), (-0.034, 0.148), (-0.012, 0.16), (0.012, 0.154), (0.012, 0.118)], (0, 0, 0), "z", "b_chrome", 32)
        if s > 0:
            revolve("HeadLens", [(-0.01, 0.0), (-0.01, 0.122), (-0.03, 0.12), (-0.056, 0.08), (-0.066, 0.0)], (0, 0, 0), "z", "b_lens", 32)
            for k in (-2, -1, 0, 1, 2):
                h = 0.1 * math.sqrt(1 - (k / 3.1) ** 2)
                d = lambda q: -0.028 - 0.038 * (1 - (q / 0.122) ** 2)
                sweep_tube("LensRib", [(0.036 * k, y, d(math.hypot(0.036 * k, y))) for y in [h * j / 4 for j in range(-4, 5)]], 0.005, "b_bare", 5)
        else:   # the left one knocked out: it hangs on its wires
            tb("HeadDark", (0, 0, -0.015), (0, 0, -0.0265), 0.121, "b_black", 32)
            sweep_tube("LampWire", [(0.0, 0.0, -0.01), (0.0, -0.02, -0.05), (0.03, -0.08, -0.09), (0.02, -0.2, -0.1), (0.03, -0.3, -0.09), (0.03, -0.36, -0.08)], 0.007, "b_wire", 6)
            sweep_tube("LampWire", [(0.03, 0.02, -0.01), (0.04, -0.01, -0.06), (-0.03, -0.1, -0.12), (0.05, -0.22, -0.13), (0.05, -0.31, -0.11), (0.05, -0.36, -0.09)], 0.006, "b_black", 6)
            with sub((0.03, -0.4, -0.1), yaw=25, pitch=38):
                revolve("HeadLens", [(0.07, 0.0), (0.06, 0.05), (0.01, 0.112), (-0.01, 0.12), (-0.03, 0.116), (-0.052, 0.07), (-0.058, 0.0)], (0, 0, 0), "z", "b_lens", 28)
                hoop("HeadLensRim", [(-0.016, 0.11), (-0.016, 0.127), (0.004, 0.127), (0.004, 0.11)], (0, 0, 0), "z", "b_bare", 28)
        at()
        p = b_warp((s * 1.04, 1.165, -3.5))
        drum("TurnLamp", tuple(p + Vector((0, -0.03, 0.05))), tuple(p + Vector((0, -0.02, 0.0))), 0.044, "b_chrome", 18, 0.02)
        drum("TurnLens", tuple(p + Vector((0, -0.02, 0.0))), tuple(p + Vector((0, -0.019, -0.02))), 0.034, "lens_amber", 18, 0.014)
    # the bumper: one end knocked down and back
    hang = _rot(3.5, 0, 6)
    piv = Vector((0.5, 0.56, -4.6))
    bend = lambda p: hang @ (Vector(p) - piv) + piv + Vector((0, 0, 0.1 * max(0.0, -p[0] - 0.35) ** 1.6))
    sec = [(-0.02, 0.45), (0.005, 0.44), (0.03, 0.46), (0.036, 0.52), (0.026, 0.545), (0.026, 0.575), (0.036, 0.6), (0.03, 0.66), (0.005, 0.68), (-0.02, 0.67)]
    o = wrap_bar("Bumper", bar_path(1.14, -4.64, 0.42, 0.2, 8), sec, "b_chrome", place=bend)
    rust_on(o, "b_chrome", 51, 0.3, low=0.47, L=0.07)
    BP = lambda u, v, w: tuple(bend((u - 0.14, 0.56 + v, -4.676 - w)))
    slab("PlateBack", rrect(-0.17, 0.17, -0.08, 0.08, 0.02, 3), BP, -0.02, 0.009, "b_white")
    text_mesh("PlateInk", "SNO DAY", 0.052, lambda u, v, w: BP(-u, v, 0.009 + w), 0.006, "b_blue", bold=0.008, res=2)
    for s in (-1, 1):
        lo = 0.47 if s < 0 else 0.53
        rb("BumperIron", s * 0.5 - 0.035, s * 0.5 + 0.035, lo, lo + 0.12, -4.63, -4.25, 0.012, "b_frame")
        hoop("TowEye", [(-0.014, 0.03), (0.014, 0.03), (0.014, 0.056), (-0.014, 0.056)], (s * 0.5, lo - 0.035, -4.6), "x", "b_frame2", 18)


def b_engine():
    """Seen through the side panel that is off: an old straight six, part of it already gone."""
    o = rb("EngineBlock", -0.2, 0.2, 0.62, 1.16, -3.95, -2.75, 0.04, "b_engine")
    rust_on(o, "b_engine", 70, 0.12, L=0.2)
    o = rb("EngineHead", -0.17, 0.17, 1.15, 1.27, -3.92, -2.78, 0.025, "b_engine")
    rust_on(o, "b_engine", 71, 0.2, L=0.2)
    rb("ValveCover", -0.11, 0.11, 1.26, 1.36, -3.86, -2.84, 0.045, "b_bare")
    tb("OilCap", (0.0, 1.35, -3.0), (0.0, 1.395, -3.0), 0.04, "b_black", 16)
    for k in range(6):
        z = -3.82 + 0.19 * k
        tb("Plug", (0.15, 1.2, z), (0.225, 1.23, z), 0.016, "b_white", 8)
        if k not in (2, 5):
            sweep_tube("PlugWire", [(0.22, 1.228, z), (0.28, 1.25, z), (0.27, 1.16, z + 0.02), (0.25, 1.02, -3.3 + 0.03 * k), (0.23, 0.98, -3.28 + 0.01 * k)], 0.008, "b_black", 6)
    drum("Distributor", (0.18, 0.91, -3.25), (0.26, 1.0, -3.25), 0.06, "b_sand", 16, 0.02)
    drum("OilFilter", (0.3, 0.78, -3.7), (0.3, 0.98, -3.7), 0.07, "b_red", 18, 0.02)
    bb("FilterArm", 0.18, 0.26, 0.84, 0.9, -3.73, -3.67, 0.01, "b_frame")
    revolve("AirCleaner", [(1.34, 0.0), (1.34, 0.1), (1.4, 0.15), (1.48, 0.15), (1.495, 0.13), (1.5, 0.04), (1.515, 0.03), (1.515, 0.0)], (-0.02, 0.0, -3.45), "y", "b_black", 28)
    revolve("Fan", [(-0.02, 0.0), (-0.02, 0.06), (0.14, 0.06), (0.14, 0.0)], (0, 1.02, -4.06), "z", "b_frame2", 18)
    for k in range(4):
        at((0, 1.02, -4.05), roll=90 * k + 20)
        bx("FanBlade", (0.13, 0, 0), (0.1, 0.035, 0.004), "b_bare", pitch=25)
        at()
    rb("Radiator", -0.5, 0.5, 0.84, 1.28, -4.26, -4.18, 0.02, "b_core")
    for k in range(11):
        x = -0.45 + 0.09 * k
        bb("CoreFin", x - 0.012, x + 0.012, 0.87, 1.25, -4.275, -4.25, 0.004, "b_bare")
    sweep_tube("RadHose", [(0.1, 1.22, -4.2), (0.1, 1.28, -4.12), (0.08, 1.28, -3.98), (0.06, 1.24, -3.88)], 0.034, "rubber", 12)
    bb("Firewall", -0.82, 0.82, 0.62, 1.5, -2.44, BZF + 0.01, 0.02, "b_black")
    sweep_tube("LooseHose", [(0.3, 1.15, -2.43), (0.36, 1.15, -2.6), (0.5, 1.05, -2.72), (0.6, 1.12, -2.8), (0.63, 1.16, -2.84)], 0.018, "rubber", 10)


# ---- wheels ------------------------------------------------------------------------------------------
def b_wheel(x, z, s, w=0.27, face=True, flat=True, y=BAY, rim="b_wheel", seed=0):
    """A truck wheel, outer face at x * s: ribbed and lugged tire, sagging flat on the ground, a deep
    steel wheel with hand holes, hub and nuts."""
    ctr = Vector((s * x, y, z))

    def pose(p, i=0, k=0):
        q = Vector(p)
        if flat and q.y < 0.2:
            f = (0.2 - q.y) / 0.23
            mid = ctr.x - s * w / 2
            q.x += 0.055 * f * (1 if q.x > mid else -1) * min(1.0, abs(q.x - mid) / 0.09)
            q.y = max(0.0, 0.2 - (0.2 - q.y) * 0.87)
        return tuple(q)
    R, rr = BWR, 0.295
    half = [(w / 2 - 0.01, rr - 0.004), (0.006, rr), (-0.004, 0.36), (-0.006, 0.42), (0.008, 0.465), (0.024, 0.492), (0.042, R), (0.086, R), (0.089, R - 0.014), (0.098, R - 0.014), (0.101, R)]
    prof = half + [(w - h, r) for (h, r) in reversed(half)]
    lug = lambda p, i, k: pose(ctr + (Vector(p) - ctr) * (1.014 if i % 2 and (4 < k < 8 or 13 < k < 17) else 1.0))
    if not face:
        prof = [prof[k] for k in (0, 1, 3, 5, 6, 7, 14, 15, 16, 18, 20, 21)]
    hoop("Tire", [(-s * h, r) for (h, r) in prof], tuple(ctr), "x", "rubber", 30 if face else 14, deform=lug if face else pose)
    if not face:
        tb("RimBack", (ctr.x - s * 0.05, y, z), (ctr.x - s * (w - 0.03), y, z), rr - 0.004, "b_frame", 28)
        return
    d = -0.1
    rp = [(-w + 0.03, 0.0), (-w + 0.03, rr - 0.02), (-0.03, rr - 0.004), (0.01, rr + 0.006), (0.016, rr - 0.004), (0.008, rr - 0.018), (-0.02, rr - 0.03), (d, rr - 0.045), (d + 0.004, rr - 0.075), (d + 0.02, 0.18), (d + 0.035, 0.145), (d + 0.035, 0.0)]
    o = revolve("Rim", [(s * h, r) for (h, r) in rp], tuple(ctr), "x", rim, 30)
    rust_on(o, rim, 90 + seed, 0.1, L=0.14)
    revolve("Hub", [(s * h, r) for (h, r) in ((d + 0.02, 0.0), (d + 0.02, 0.09), (d + 0.09, 0.085), (d + 0.1, 0.07), (d + 0.14, 0.062), (d + 0.15, 0.04), (d + 0.152, 0.0))], tuple(ctr), "x", "b_frame2", 22)
    for k in range(8):
        a = math.radians(45 * k + 10)
        c = ctr + Vector((0, 0.205 * math.sin(a), 0.205 * math.cos(a)))
        tb("HandHole", tuple(c + Vector((s * (d - 0.02), 0, 0))), tuple(c + Vector((s * (d + 0.021), 0, 0))), 0.026, "b_black", 6)
        a += math.radians(22.5)
        c = ctr + Vector((0, 0.118 * math.sin(a), 0.118 * math.cos(a)))
        tb("Lug", tuple(c + Vector((s * (d + 0.02), 0, 0))), tuple(c + Vector((s * (d + 0.062), 0, 0))), 0.014, "b_chrome", 6)


def b_wheels():
    b_wheel(1.1, BZA, -1, seed=1)
    for s in (-1, 1):
        b_wheel(1.17, BZB, s, seed=3 + s)
        b_wheel(0.84, BZB, s, face=False)
        revolve("BrakeBack", [(s * 0.56, 0.0), (s * 0.56, 0.2), (s * 0.6, 0.21), (s * 0.6, 0.0)], (0, BAY, BZB), "x", "b_frame", 24)
    # the right front wheel is off: a brake drum over cinder blocks and a scrap of wood
    o = revolve("Drum", [(0.8, 0.0), (0.8, 0.2), (0.81, 0.215), (0.96, 0.215), (0.975, 0.2), (0.98, 0.12), (0.98, 0.0)], (0, BAY, BZA), "x", "b_bare", 32)
    rust_on(o, "b_bare", 81, -0.1)
    revolve("HubBare", [(0.97, 0.0), (0.97, 0.08), (1.04, 0.075), (1.06, 0.05), (1.065, 0.0)], (0, BAY, BZA), "x", "b_frame2", 20)
    for k in range(8):
        a = math.radians(45 * k)
        q = (BAY + 0.118 * math.sin(a), BZA + 0.118 * math.cos(a))
        tb("Stud", (0.97, *q), (1.03, *q), 0.011, "b_chrome", 6)
    for (c, yw) in (((0.52, 0.0, BZA - 0.11), 6), ((0.5, 0.0, BZA + 0.12), -5), ((0.52, 0.184, BZA), 88)):
        at(c, yaw=yw)
        holes = [rrect(u - 0.075, u + 0.075, -0.055, 0.055, 0.02, 3) for u in (-0.1, 0.1)]
        plate("Cinder", rrect(-0.2, 0.2, -0.1, 0.1, 0.008, 1), holes, lambda u, v, w: (u, w, v), 0.0, 0.185, "b_block")
        at()
    bx("ShimWood", (0.52, 0.39, BZA), (0.11, 0.024, 0.16), "b_ply", yaw=12)
    # and lies there, its tire still good
    at((1.82, 0.0, -3.3), yaw=20, roll=90)
    b_wheel(0.276, 0.0, 1, flat=False, y=0.0, seed=8)
    at()


# ---- inside -------------------------------------------------------------------------------------------
def b_pad(base, u0, u1, v0, v1, r, place, d, mk):
    """A cushion: a rounded outline with soft edges, d thick."""
    rings = [[place(u, v, w) for (u, v) in rrect(u0 + i, u1 - i, v0 + i, v1 - i, max(0.01, r - i), 3)] for (w, i) in ((0.0, 0.03), (0.02, 0.0), (d - 0.02, 0.0), (d, 0.03))]
    return loft_rings(base, rings, mk, sharp=60)


def b_torn(o, mk, seed, hard=0.2):
    densify(o, 0.13)
    f = lambda p, m: N3(p, 3.4, seed) + 0.3 * N3(p, 11, seed + 3) - hard + m
    paint_rules(o, [("b_tear", lambda p, n: f(p, 0.05), [mk]), ("foam", lambda p, n: f(p, 0.0), [mk, "b_tear"])])


def b_seats():
    for k in range(8):
        for s in (-1, 1):
            if (k, s) in ((0, 1), (2, -1)):   # the door's place, and one ripped out
                continue
            z = BZS[k] + 0.36
            x0, x1 = sorted((s * 0.24, s * 1.06))
            mk = "b_seat2" if (k, s) in ((4, 1), (1, -1)) else "b_seat"
            tear = {(3, -1): 0.05, (1, 1): 0.12, (5, 1): 0.02, (6, -1): 0.12, (4, 1): 0.2, (7, 1): 0.1}.get((k, s))
            lean = {(3, -1): -14, (5, 1): 24, (7, -1): 14}.get((k, s), 8)
            a = b_pad("SeatCushion", x0, x1, z - 0.4, z + 0.04, 0.06, lambda u, v, w: (u, BYF + 0.34 + w, v), 0.14, mk)
            at(((x0 + x1) / 2, BYF + 0.36, z + 0.05), pitch=lean)
            h = (x1 - x0) / 2
            b = b_pad("SeatBack", -h, h, 0.02, 0.72, 0.1, lambda u, v, w: (u, v, w - 0.05), 0.11, mk)
            bb("SeatBackPan", -h + 0.04, h - 0.04, 0.0, 0.5, 0.05, 0.0675, 0.004, "b_frame2")
            at()
            if tear is not None:
                b_torn(b, mk, 3 * k + s, tear)
                if tear < 0.11:
                    b_torn(a, mk, 5 * k + s, tear)
            for x in (x0 + 0.08, x1 - 0.06):
                sweep_tube("SeatLeg", [(x, BYF - 0.01, z - 0.3), (x, BYF + 0.362, z - 0.26), (x, BYF + 0.362, z + 0.0), (x, BYF - 0.01, z + 0.03)], 0.016, "b_frame", 5)
    # the ripped out one: its cushion lies in the aisle by the tear
    at((-0.45, BYF + 0.028, BZS[2] + 0.4), yaw=38)
    o = b_pad("SeatCushion", -0.4, 0.4, -0.22, 0.22, 0.06, lambda u, v, w: (u, w, v), 0.13, "b_seat")
    b_torn(o, "b_seat", 55, 0.0)
    at()
    for x in (-0.95, -0.5):
        tb("SeatStub", (x, BYF - 0.01, BZS[2] + 0.1), (x - 0.04, BYF + 0.16, BZS[2] + 0.12), 0.016, "b_frame", 8)
    # what the last class left behind: a bag and a lunch box
    at((0.62, BYF + 0.47, BZS[4] + 0.2), yaw=20, pitch=8)
    b_pad("SchoolBag", -0.15, 0.15, 0.0, 0.36, 0.09, lambda u, v, w: (u, v, w - 0.08), 0.16, "b_bag")
    b_pad("BagPocket", -0.11, 0.11, 0.03, 0.18, 0.04, lambda u, v, w: (u, v, -0.13 + w), 0.07, "b_blue")
    at()
    at((-0.6, BYF + 0.475, BZS[4] + 0.15), yaw=-16)
    rb("LunchBox", -0.13, 0.13, 0.0, 0.17, -0.05, 0.05, 0.02, "b_red")
    sweep_tube("LunchHandle", [(-0.05, 0.16, 0), (-0.045, 0.205, 0), (0.045, 0.205, 0), (0.05, 0.16, 0)], 0.009, "b_chrome", 8)
    at()


def b_inside():
    # the floor follows the dented walls and leaves the step well open
    wall = lambda s: [(b_warp((s * (BW - 0.012), 0.94, BZF + 0.28 + 0.1 * k)).x, BZF + 0.28 + 0.1 * k) for k in range(65)]
    right = [p for p in wall(1) if p[1] > -1.44]
    edge = [(-0.93, BZF + 0.03), (0.93, BZF + 0.03), (BW - 0.007, -2.06), (0.34, -2.04), (0.34, -1.48), (BW - 0.007, -1.46)] + right + [(0.9, BZR - 0.03), (-0.9, BZR - 0.03)] + wall(-1)[::-1]
    plate("FloorPan", edge, [], lambda u, v, w: (u, w, v), BYF - 0.07, BYF, "b_floor")
    rb("AisleMat", -0.19, 0.19, BYF - 0.006, BYF + 0.012, -1.3, BZR - 0.15, 0.004, "b_tread")
    for k in range(5):
        bb("MatRib", -0.16 + 0.075 * k, -0.14 + 0.075 * k, BYF + 0.01, BYF + 0.02, -1.28, BZR - 0.17, 0.003, "b_frame2")
    arc = lambda r, n=20: [(BZB + r * math.cos(math.pi * k / n), max(BYS + 0.01, 0.45 + r * math.sin(math.pi * k / n))) for k in range(n + 1)]
    for s in (-1, 1):   # the wheel houses
        x0, x1 = sorted((s * 0.545, s * (BW - 0.045)))
        plate("WheelHouse", arc(BAR + 0.035) + arc(BAR + 0.003)[::-1], [], lambda u, v, w: (w, v, u), x0, x1, "b_black")
        plate("WheelHouseEnd", arc(BAR + 0.05), [], lambda u, v, w: (w, v, u), *sorted((s * 0.515, s * 0.55)), "b_black")
        # posts up the wall, seen through the tear and the windows, and the ledge the benches sit on
        for k, z in enumerate(BZS):
            if s > 0 and k == 0:
                continue
            loft_rings("WallPost", [[b_side(s)(z + dz, y, w) for (dz, w) in ((-0.032, 0.036), (-0.026, 0.075), (0.026, 0.075), (0.032, 0.036))] for y in (0.96, 1.1, 1.22, 1.34, 1.5, 1.66, 1.8, 2.0, 2.2, 2.3)], "b_inner", sharp=30)
        loft_rings("SeatLedge", [[b_side(s)(z, y, w) for (y, w) in ((1.28, 0.012), (1.31, 0.012), (1.31, 0.1), (1.28, 0.1))] for z in [-1.4 + 0.3 * k for k in range(20)]], "b_frame", sharp=30)
    b_seats()
    # the driver's place: seat, cowl with its dials, wheel, stick, pedals, the door's long lever
    x = -0.6
    rb("DriverBase", x - 0.2, x + 0.2, BYF - 0.01, BYF + 0.3, -1.62, -1.26, 0.03, "b_frame")
    o = b_pad("DriverCushion", x - 0.25, x + 0.25, -1.72, -1.2, 0.08, lambda u, v, w: (u, BYF + 0.29 + w, v), 0.14, "b_seat")
    b_torn(o, "b_seat", 91, 0.08)
    at((x, BYF + 0.36, -1.2), pitch=10)
    o = b_pad("DriverBack", -0.24, 0.24, 0.0, 0.74, 0.13, lambda u, v, w: (u, v, w - 0.05), 0.11, "b_seat")
    b_torn(o, "b_seat", 92, 0.15)
    at()
    dash = [(BZF + 0.02, 1.36), (BZF + 0.42, 1.36), (BZF + 0.46, 1.42), (BZF + 0.4, 1.62), (BZF + 0.3, 1.69), (BZF + 0.02, 1.7)]
    o = slab("Dash", dash, lambda u, v, w: (w, v, u), -0.92, 0.3, "b_fade")
    rust_on(o, "b_fade", 33, 0.3, L=0.1)
    with sub((x, 1.535, BZF + 0.425), pitch=-16):
        rb("Cluster", -0.21, 0.21, -0.09, 0.1, -0.03, 0.022, 0.02, "b_black")
        for (u, v, r) in ((0.0, 0.01, 0.07), (-0.135, 0.035, 0.04), (0.135, 0.035, 0.04), (-0.135, -0.05, 0.03), (0.135, -0.05, 0.03)):
            revolve("Dial", [(0.015, 0.0), (0.015, r), (0.032, r), (0.034, r - 0.008), (0.0285, r - 0.01), (0.0285, 0.0)], (u, v, 0), "z", "b_white", 20)
            tb("Needle", (u, v, 0.031), (u - r * 0.6, v + r * 0.3, 0.031), 0.0045, "b_red", 4)
    for k in range(5):
        tb("Switch", (-0.28 + 0.07 * k, 1.5, BZF + 0.42), (-0.28 + 0.07 * k, 1.505, BZF + 0.465), 0.013, "b_white" if k % 2 else "b_red", 10)
    steering(x, 1.62, -1.68, 0.24, 38, "b_black")
    sweep_tube("GearStick", [(-0.18, BYF - 0.005, -1.9), (-0.17, BYF + 0.3, -1.86), (-0.22, BYF + 0.55, -1.74)], 0.013, "b_chrome", 10)
    revolve("GearKnob", [(0.0, 0.0), (0.004, 0.02), (0.03, 0.034), (0.056, 0.022), (0.064, 0.0)], (-0.22, BYF + 0.54, -1.74), "y", "b_black", 16)
    for k in range(3):
        bx("Pedal", (x - 0.15 + 0.13 * k, BYF + 0.1, -2.1), (0.035, 0.055, 0.008), "b_frame2", pitch=-35, r=0.006)
        tb("PedalArm", (x - 0.15 + 0.13 * k, BYF + 0.1, -2.1), (x - 0.15 + 0.13 * k, BYF - 0.01, -2.2), 0.01, "b_frame", 8)
    tb("DoorCrankPost", (0.2, BYF - 0.01, -1.86), (0.2, BYF + 0.5, -1.86), 0.022, "b_chrome", 12)
    sweep_tube("DoorCrank", [(0.2, BYF + 0.48, -1.86), (0.12, BYF + 0.5, -1.8), (-0.02, BYF + 0.5, -1.7)], 0.014, "b_chrome", 10)
    sweep_tube("DoorCrank", [(0.2, BYF + 0.48, -1.86), (0.6, BYF + 0.46, -1.95), (1.12, BYF + 0.44, -2.02)], 0.012, "b_chrome", 10)
    drum("Extinguisher", (0.2, BYF + 0.02, -2.12), (0.2, BYF + 0.32, -2.12), 0.065, "b_red", 18, 0.03)
    tb("ExtNeck", (0.2, BYF + 0.32, -2.12), (0.2, BYF + 0.39, -2.12), 0.02, "b_black", 12)
    tb("Stanchion", (0.3, BYF - 0.01, -1.4), (0.3, 2.76, -1.4), 0.018, "b_chrome", 12)
    sweep_tube("GrabRail", [(0.3, BYF + 0.8, -1.4), (0.7, BYF + 0.8, -1.4), (1.1, BYF + 0.8, -1.4), (1.2, BYF + 0.8, -1.38)], 0.016, "b_chrome", 10)
    slab("Modesty", rrect(0.31, 1.12, BYF + 0.16, BYF + 0.79, 0.05, 4), lambda u, v, w: (u, v, -1.4 + w), -0.006, 0.006, "b_fade")
    at((0.0, 2.5, -2.0), pitch=18)
    slab("InsideMirror", rrect(-0.2, 0.2, -0.06, 0.06, 0.03, 4), lambda u, v, w: (u, v, w), -0.012, 0.012, "b_lens")
    tb("InsideMirrorStay", (0, 0.045, 0.0), (0, 0.27, 0.0), 0.022, "b_frame", 8)
    at()
    # the step well under the door
    bb("WellWall", 0.3, 0.34, BYS + 0.02, BYF - 0.03, -2.05, -1.47, 0.006, "b_floor")
    for z in (-2.055, -1.465):
        bb("WellSide", 0.32, BW - 0.045, BYS + 0.02, BYF - 0.03, z - 0.012, z + 0.012, 0.004, "b_floor")
    for k in range(2):
        rb("Step", 0.33, BW - 0.04 - 0.34 * k, BYS + 0.022, BYS + 0.06 + 0.19 * k, -2.045, -1.475, 0.015, "b_floor")
        bb("StepTread", 0.72 - 0.35 * k, BW - 0.06 - 0.34 * k, BYS + 0.055 + 0.19 * k, BYS + 0.069 + 0.19 * k, -2.01, -1.51, 0.005, "b_tread")


def b_under():
    for s in (-1, 1):
        x = s * 0.45
        rb("FrameRail", x - 0.045, x + 0.045, 0.6, 0.8, -4.3, BZR - 0.05, 0.015, "b_frame")
        for (zc, ln) in ((BZA, 0.55), (BZB, 0.62)):
            for j in range(4):
                f = 1 - 0.2 * j
                rows = []
                for k in range(9):
                    t = -1 + 0.25 * k
                    y = BAY + 0.1 + 0.07 * (t * f) ** 2 - 0.016 * j
                    rows.append([(x + dx, y + dy, zc + ln * f * t) for (dx, dy) in ((-0.034, -0.008), (0.034, -0.008), (0.034, 0.008), (-0.034, 0.008))])
                loft_rings("Spring", rows, "b_frame2", sharp=30)
            for dz in (-ln, ln):
                bb("SpringHanger", x - 0.044, x + 0.044, BAY + 0.13, 0.66, zc + dz - 0.03, zc + dz + 0.03, 0.008, "b_frame")
            bb("SpringPad", x - 0.05, x + 0.05, BAY - 0.02, BAY + 0.068, zc - 0.08, zc + 0.08, 0.01, "b_frame")
    for z in (-4.1, -0.8, 1.0, 3.9):
        bb("CrossMember", -0.46, 0.46, 0.64, 0.75, z - 0.04, z + 0.04, 0.012, "b_frame2")
    for z in (-1.2, 0.3, 1.7, 3.6):
        bb("FloorJoist", -1.1, 1.1, 0.79, 0.925, z - 0.03, z + 0.03, 0.01, "b_frame")
    tb("AxleFront", (-0.9, BAY, BZA), (0.84, BAY, BZA), 0.055, "b_frame", 14)
    tb("AxleRear", (-0.9, BAY, BZB), (0.9, BAY, BZB), 0.072, "b_frame", 16)
    revolve("Diff", [(-0.26, 0.0), (-0.26, 0.1), (-0.05, 0.19), (0.12, 0.2), (0.22, 0.14), (0.24, 0.0)], (0.0, BAY, BZB), "z", "b_frame2", 22)
    tb("DriveShaft", (0.0, 0.62, -2.2), (0.0, BAY + 0.02, BZB - 0.24), 0.038, "b_frame2", 12)
    rb("Gearbox", -0.18, 0.18, 0.5, 0.86, -2.78, -2.1, 0.07, "b_frame2")
    rb("OilPan", -0.19, 0.19, 0.42, 0.68, -3.8, -2.9, 0.07, "b_frame")
    o = drum("FuelTank", (0.84, 0.63, 0.2), (0.84, 0.63, 1.45), 0.19, "b_bare", 28, 0.1)
    rust_on(o, "b_bare", 66, 0.1, L=0.3)
    for z in (0.45, 1.2):
        hoop("TankStrap", [(-0.025, 0.185), (-0.025, 0.197), (0.025, 0.197), (0.025, 0.185)], (0.84, 0.63, z), "z", "b_frame", 28)
        bb("TankHanger", 0.8, 0.88, 0.78, 0.93, z - 0.025, z + 0.025, 0.006, "b_frame")
    rb("BatteryBox", -1.12, -0.66, 0.6, 0.92, -1.16, -0.54, 0.02, "b_black")
    sweep_tube("ExhaustPipe", [(-0.18, 0.74, -3.0), (-0.26, 0.56, -2.75), (-0.26, 0.54, -2.0), (-0.26, 0.54, 0.2)], 0.04, "stain", 14)
    drum("Muffler", (-0.26, 0.54, 0.2), (-0.26, 0.54, 1.15), 0.1, "rust", 20, 0.08)
    pipe("Tailpipe", [(-0.26, 0.54, 1.15), (-0.27, 0.54, 1.6), (-0.3, 0.66, 2.2), (-0.3, 0.72, 2.7), (-0.32, 0.64, 3.2), (-0.4, 0.5, 3.8), (-0.7, 0.45, 4.3), (-0.78, 0.44, 4.6), (-0.79, 0.43, 4.8)], 0.042, "stain", t=0.008, depth=0.12, sides=16)
    # tail: the bumper wrapped round the corners, the plate, the flaps
    sec = [(-0.02, 0.5), (0.005, 0.49), (0.035, 0.51), (0.042, 0.56), (0.03, 0.585), (0.03, 0.625), (0.042, 0.65), (0.035, 0.7), (0.005, 0.72), (-0.02, 0.71)]
    o = wrap_bar("RearBumper", bar_path(1.232, BZR + 0.13, -0.5, 0.26, 8), sec, "b_rail")
    rust_on(o, "b_rail", 52, 0.25, low=0.52, L=0.08)
    for s in (-1, 1):
        rb("BumperIron", s * 0.6 - 0.04, s * 0.6 + 0.04, 0.55, 0.66, BZR - 0.3, BZR + 0.12, 0.01, "b_frame2")
        rb("BumperIron", *sorted((s * 0.39, s * 0.66)), 0.612, 0.69, BZR - 0.28, BZR - 0.2, 0.01, "b_frame2")
        slab("Mudflap", rrect(-0.27, 0.27, 0.1, 0.62, 0.04, 4), lambda u, v, w: (s * 0.9 + u, v, 3.36 + w + 0.06 * ((0.62 - v) / 0.5) ** 2), -0.008, 0.008, "rubber")
        bb("FlapBar", *sorted((s * 0.42, s * 1.15)), 0.59, 0.65, 3.33, 3.385, 0.01, "b_frame2")
    slab("PlateBack", rrect(-0.74, -0.45, 0.84, 0.98, 0.02, 3), b_rear, -0.0125, 0.004, "b_white")
    text_mesh("PlateInk", "SNO DAY", 0.045, lambda u, v, w: b_rear(-0.595 + u, 0.91 + v, -0.0125 - w), 0.006, "b_blue", bold=0.007, res=2)
    # on the roof: two hatches, one standing open on its stay
    for (z, op) in ((-0.36, True), (2.48, False)):
        ring = rrect(-0.34, 0.34, z - 0.34, z + 0.34, 0.09, 6)
        ytop = b_warp((0, BYR, z)).y
        flat_ = lambda u, v, w: (u, w, v)
        frame_ring("HatchCurb", ring, flat_, ytop - 0.016, ytop + 0.055, 0.05, "b_frame2", grip=0.0)
        slab("HatchDark", offset2d(ring, 0.045), flat_, ytop + 0.012, ytop + 0.03, "b_black")
        at((0.0, ytop + 0.075, z + 0.36), pitch=26 if op else 0)
        rings = [[(u, h, v) for (u, v) in rrect(-0.37 + i, 0.37 - i, -0.73 + i, 0.01 - i, 0.1 - i * 0.6, 6)] for (i, h) in ((0.012, -0.03), (0.0, -0.02), (0.0, 0.012), (0.02, 0.034), (0.07, 0.044))]
        o = loft_rings("HatchLid", rings, "b_white", sharp=50)
        rust_on(o, "b_white", 12 + z, 0.28, L=0.13)
        at()
        if op:
            t = math.radians(26)
            tb("HatchStay", (0.31, ytop + 0.04, z - 0.1), (0.31, ytop + 0.065 + 0.5 * math.sin(t), z + 0.36 - 0.5 * math.cos(t)), 0.011, "b_frame", 8)
            for hx in (-0.2, 0.2):
                tb("HatchHinge", (hx - 0.05, ytop + 0.062, z + 0.35), (hx + 0.05, ytop + 0.062, z + 0.35), 0.018, "b_frame", 10)


# ---- what grew, what fell --------------------------------------------------------------------------------
def b_ivy(body):
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    rnd = random.Random(41)
    bms = {k: bmesh.new() for k in ("leaf_dk", "leaf", "leaf_lt")}
    bad = {i for i, m in enumerate(body.data.materials) if m.name in ("bk_b_inner", "bk_b_rail")}

    def snap(p):
        loc, nrm, i, d = tree.find_nearest(g2b(p))
        if loc is None or d > 0.2 or body.data.polygons[i].material_index in bad:
            return None, None
        return b2g(loc), b2g(nrm).normalized()

    def leaf(p, n, size):
        """A five-pointed ivy leaf, folded a little along its rib."""
        t1 = n.cross(Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))).normalized()
        a = rnd.uniform(0, 2 * math.pi)
        u = t1 * math.cos(a) + n.cross(t1) * math.sin(a)
        v = n.cross(u)
        lift = math.radians(rnd.uniform(14, 38))
        f = u * math.cos(lift) + n * math.sin(lift)
        bm = bms[rnd.choice(("leaf_dk", "leaf", "leaf", "leaf_lt"))]
        o = p + n * rnd.uniform(0.006, 0.032)
        edge = [(0.0, 0.0), (0.02, 0.34), (0.3, 0.27), (0.5, 0.5), (0.62, 0.22), (1.0, 0.0)]
        for sg in (-1, 1):
            q = [o + f * x * size + v * sg * y * size + n * (0.22 * y * size) for (x, y) in edge]
            q = [Vector((w.x, max(w.y, 0.004), w.z)) for w in q]
            top = [bm.verts.new(g2b(w + n * 0.003)) for w in q]
            bot = [bm.verts.new(g2b(w - n * 0.001)) for w in q]
            bm.faces.new(top if sg > 0 else top[::-1])
            bm.faces.new(bot[::-1] if sg > 0 else bot)
    starts = [(4.2, (0.0, 1.0, -0.12), 25), (3.75, (0.0, 1.0, 0.16), 22), (3.4, (0.0, 1.0, -0.22), 17), (4.0, (0.0, 1.0, 0.3), 12)]
    for (z0, d, n_) in starts:
        h0, n0 = snap(Vector((-BW, BYS + 0.1, z0)))
        if h0 is None:
            continue
        p = h0 + n0 * 0.014
        d = Vector(d).normalized()
        path = [Vector((p.x - 0.16, 0.0, p.z + 0.05)), Vector((p.x - 0.07, 0.12, p.z + 0.03)), Vector((p.x - 0.005, 0.34, p.z)), p.copy()]
        for q in path[1:3]:
            for _ in range(5):
                leaf(q + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.02, 0.02))), n0, rnd.uniform(0.09, 0.14))
        for k in range(n_):
            wig = Vector((0, 0, 0.5 * noise.noise(Vector((k * 0.35, z0 * 3, 0)))))
            hit, nrm = snap(p + (d + wig).normalized() * 0.085)
            if hit is None or hit.y > 1.68:
                break
            p = hit + nrm * 0.02
            path.append(p.copy())
            for _ in range(2 + k % 2):
                h2, n2 = snap(p + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.07, 0.07), rnd.uniform(-0.1, 0.1))))
                if h2 is not None:
                    leaf(h2, n2, rnd.uniform(0.08, 0.15) * (1 - 0.35 * k / n_))
        sweep_tube("IvyVine", path, 0.013, "b_vine", 6, r1=0.005)
    for k, bm in bms.items():
        obj_from("LeafIvy", bm, [k], sharp=60)


def b_ground():
    blot("OilSpill", (0.35, 0.0, -3.5), 0.62, 0.8, 3.3, "b_black", 0.03, 0.5)
    for (x, z, sd) in ((-1.42, 2.5, 1), (1.4, 3.35, 2), (-1.38, -3.3, 3), (0.55, -4.72, 4), (1.42, -0.5, 5), (-1.4, -0.6, 6), (0.8, 4.95, 7), (1.35, 2.3, 8), (-1.35, 1.2, 9)):
        tuft("Weeds", (x, 0.0, z), 0.34, 4120 + sd)
    rnd = random.Random(410)
    for (s, z, dz, n) in ((1, -0.9, 0.5, 6), (1, 0.35, 1.0, 8), (1, 4.0, 0.4, 5), (-1, -0.3, 0.5, 7), (-1, 1.1, 0.5, 6)):   # glass under the broken windows
        for _ in range(n):
            r = rnd.uniform(0.025, 0.05)
            bx("GlassBit", (s * rnd.uniform(1.32, 1.7), 0.012, z + rnd.uniform(-dz, dz)), (r, 0.012, r * 0.6), "b_lens", yaw=rnd.uniform(0, 180))
    for (x, z, yw) in ((0.3, 4.95, 20), (-0.95, 4.94, -35), (1.4, 4.35, 70)):   # schoolwork blown out of the back door
        bx("Homework", (x, 0.015, z), (0.1, 0.015, 0.065), "b_paper", yaw=yw, r=0.002)
    revolve("HubCap", [(0.0, 0.0), (0.0, 0.16), (0.012, 0.165), (0.02, 0.15), (0.035, 0.12), (0.06, 0.07), (0.07, 0.0)], (1.5, 0.0, -2.7), "y", "b_chrome", 28)


def bb(base, x0, x1, y0, y1, z0, z1, r, mk):
    """rb() without the rounding: for parts nobody sees up close."""
    return bx(base, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), mk)


def b_folds(bm):
    """Corner points of faces that lie flat on another face of the same piece (a merge folded them over)."""
    from mathutils.bvhtree import BVHTree
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    out = []
    for f in bm.faces:
        if f.calc_area() < 2e-6:
            continue
        c = f.calc_center_median()
        for q in [c] + [c.lerp(v.co, 0.6) for v in f.verts]:
            for (loc, nrm, i, d) in tree.find_nearest_range(q, 0.005):
                if i == f.index or nrm.dot(f.normal) < 0.9994:   # as zfight_check counts them
                    continue
                e = loc - q
                if (e - f.normal * e.dot(f.normal)).length < 2e-5:   # right above or below, not beside
                    out += [v.co.copy() for v in f.verts] + [v.co.copy() for v in bm.faces[i].verts]
    return out


def b_slim():
    """The fine mesh the paint needed, merged back where it is smooth enough."""
    worn = ("Body", "Fender", "FuelTank", "HatchLid", "Bumper", "RearBumper", "Apron", "LampPodF")

    def seam(p):   # the body's seams stay: their gaps are narrower than the merge
        return abs(p.z - 4.36) < 0.05 or (0.74 < p.y < 1.1 and (p.x < -1 and -1.27 < p.z < -0.43 or p.x > 1 and 3.45 < p.z < 3.87))
    for o in bpy.data.objects:
        if o.type != "MESH" or len(o.data.polygons) < 120 or o.name.startswith(("Leaf", "Rivet", "Letter", "Spray", "SignInk")):
            continue
        ii = [k for k, m in enumerate(o.data.materials) if m.name in ("bk_b_inner", "bk_b_black")]
        is_worn = o.name.split("_")[0] in worn
        b0 = bmesh.new()
        b0.from_mesh(o.data)
        raw = b_folds(b0)   # slivers that were there before: too small to count
        b0.free()
        keep = []   # where an earlier try folded the skin
        for turn in range(8):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            held = {v for v in bm.verts if any((v.co - c).length < 0.05 for c in keep)}
            if is_worn:
                # the paint borders cut slivers: pull their shortest edges together
                es = [e for e in bm.edges if not any(v in held or (o.name == "Body" and seam(b2g(v.co))) for v in e.verts)]
                bmesh.ops.dissolve_degenerate(bm, dist=0.012 if o.name == "Body" else 0.006, edges=es)
                bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
            for (deg, pick) in ((3.0, lambda f: True), (9.0, lambda f: f.material_index in ii)):
                fs = [f for f in bm.faces if pick(f) and not any(v in held for v in f.verts)]
                bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(deg), use_dissolve_boundaries=False, verts=list({v for f in fs for v in f.verts}),
                                         edges=list({e for f in fs for e in f.edges}), delimit={"MATERIAL"})
                held = {v for v in held if v.is_valid}
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
            bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
            bad = [c for c in b_folds(bm) if not any((c - q).length < 0.03 for q in raw)]
            if not bad or turn == 7:
                break
            keep += bad
            bm.free()
        if turn:
            print("FLOAT-FOLD", o.name, "tries", turn + 1, "left", len(bad))
        bm.to_mesh(o.data)
        bm.free()
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(48.0))


def bus_wreck():
    body, rear = b_body()
    b_rails()
    b_windows()
    b_signs()
    b_doors(rear)
    b_nose()
    for s in (-1, 1):
        b_fender(s)
    b_lampsfront()
    b_engine()
    b_wheels()
    b_inside()
    b_under()
    b_ivy(body)
    b_ground()
    b_slim()
    # collision: the old one, part for part
    W, YR, ZF, ZR, ZA, ZB = 1.22, 2.80, -2.35, 4.65, -3.45, 2.7
    col_parts([box_pts(-W, W, 0.3, YR, ZF, ZR + 0.1), box_pts(-1.0, 1.0, 0.3, 1.72, -4.5, ZF),
               box_pts(-1.15, 1.15, 0.0, 0.5, ZB - 0.5, ZB + 0.5), box_pts(-1.15, 1.15, 0.0, 0.5, ZA - 0.5, ZA + 0.5)])
