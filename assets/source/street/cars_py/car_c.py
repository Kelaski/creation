# car_c: the yellow pickup, a handyman's square old work truck bleached by the sun. Own face: one
# stamped steel panel with rows of slots and two round lamps, one of them hanging out on its
# wires. A two-door cab with a steel sun visor and a small rear window, the right door from another
# truck with cardboard taped in its window. The bed is really open: double walls under a rolled
# rail, wheel housings, a ribbed floor, a tailgate that lost one chain, and a dead town's odd jobs.
COLORS.update(roles({
    "c_paint": "amber", "c_fade": "brass", "c_fade2": "wood_lt", "c_inner": "trim_brown", "c_bed": "trim_brown", "c_door": "green_deep",
    "c_stripe": "stone", "c_panel": "stone_dk", "c_wheel": "stone_dk", "c_steel": "steel", "c_lens": "steel_lt", "c_visor": "green_deep", "c_ink": "trim_brown",
    "c_box": "steel_dk", "c_box_dk": "steel_dk", "c_tarp": "navy", "c_tarp_dk": "gunmetal", "c_card": "cardboard", "c_tape": "steel_lt", "c_wood": "wood",
    "c_wood_lt": "wood_lt", "c_sink": "trim_white", "c_can": "red_dk", "c_cord": "orange", "c_rope": "cardboard", "c_block": "concrete",
    "c_drip": "teal", "c_amber": "amber", "c_duck": "yellow", "c_copper": "copper"}))


def c_ss(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


C_ROWS = (0.0, 0.1, 0.22, 0.34, 0.46, 0.58, 0.7, 0.82, 0.93)   # below the channel, as a share
C_CH = (0.798, 0.804, 0.81, 0.84, 0.87, 0.876, 0.882)   # the pressed channel along the side


class CTruck(Car):
    """Car with a square truck's section: a flat-bottomed channel pressed along the side, a hood
    with a raised middle."""

    def side(s, y, z):
        return Car.side(s, y, z) - 0.011 * c_ss(0.798, 0.81, y) * (1 - c_ss(0.87, 0.882, y))

    def section(s, z):
        sill = soft(s.sill, z, 0.05)
        xb, belt, xl, xc, yc, yt = s.deck(z)
        ys = [sill + (C_CH[0] - sill) * k for k in C_ROWS] + list(C_CH)
        ys += [C_CH[-1] + (belt - s.rs - C_CH[-1]) * k / 3 for k in (1, 2, 3)]
        out = [(s.side(y, z), y) for y in ys]
        for a in (22.5, 45, 67.5, 90):
            t = math.radians(a)
            out.append((xb - s.rs + s.rs * math.cos(t), belt - s.rs + s.rs * math.sin(t)))
        H = yc - belt
        rc = min(s.rc, H * 0.6)
        foot, cor = Vector((xl, belt)), Vector((xc, yc))
        u = (cor - foot).normalized()
        a, b = cor - u * rc, Vector((xc - rc, yc + (yt - yc) * (1 - ((xc - rc) / xc) ** 2)))
        out += [tuple(foot.lerp(a, k / 6)) for k in range(7)]
        for k in (1, 2, 3, 4):
            t = k / 5
            out.append(tuple(a * (1 - t) ** 2 + cor * 2 * t * (1 - t) + b * t * t))
        bulge = 0.02 * (1 - c_ss(-1.12, -0.98, z))
        for x in (b.x, 0.7, 0.62, 0.55, 0.5, 0.47, 0.44, 0.41, 0.31, 0.2, 0.1, 0.0):
            out.append((x, yc + (yt - yc) * (1 - (x / xc) ** 2) + bulge * (1 - c_ss(0.41, 0.5, x))))
        return out + [(-x, y) for (x, y) in reversed(out[:-1])]


C_DRIP = len(C_ROWS) + len(C_CH) + 3 + 4 + 7 + 1   # section()'s point on the roof's edge
C_Z1, C_B0, C_B1 = 0.425, 0.449, 2.1   # the cab's back, the bed's front and back
C_FLOOR = 0.66
C_SHAPE = dict(
    top=[(-2.1, 0.975), (-0.8, 1.03), (-0.48, 1.425), (-0.28, 1.45), (0.2, 1.45), (2.2, 1.45)],
    belt=[(-2.1, 0.945), (-0.8, 0.99), (2.2, 0.99)],
    hw=[(-2.1, 0.9), (-1.6, 0.918), (0.0, 0.922), (1.6, 0.918), (2.2, 0.905)],
    sill=[(-2.1, 0.4), (-1.9, 0.37), (2.2, 0.37)],
    crown=0.026, tum=0.15, rc=0.042, rs=0.032, tuck=0.042, yw=0.66, flare=0.016, arch=0.43,
    z0=-2.08, rnose=0.04, rtail=0.035, front=(0.03, 0.02), rear=(0.0, 0.0))
C = CTruck(z1=C_Z1, **C_SHAPE)
C_ALL = CTruck(z1=2.07, **C_SHAPE)   # the whole length, for the floor and the arches

C_WIN = [(-0.65, 1.045), (-0.415, 1.318), (0.235, 1.326), (0.235, 1.045)]
C_DOOR = [(-0.748, 0.405), (-0.748, 1.0), (-0.462, 1.335), (-0.28, 1.36), (0.3, 1.366), (0.3, 0.405)]
C_FACE = rrect(-0.79, 0.79, 0.575, 0.868, 0.035)
C_RWIN = rrect(-0.46, 0.46, 1.145, 1.345, 0.04)
C_TAIL = (0.754, 0.856, 0.68, 1.0)   # the tail lamp's hole (|x|, y)


C_SEED = 26   # where the rust breaks out (cab and bed the same, so it runs on over the seam)


def c_wear(o, seed, drips=(), **k):
    stripe = lambda p, n: min(0.029 - abs(p.y - 0.84), abs(n.x) - 0.5, abs(p.x) - 0.7)
    door = lambda p, n: min(-sd_poly(p.z, p.y, C_DOOR, 0.015), p.x - 0.5)
    ex = [("c_stripe", stripe, ["c_paint", "c_fade", "c_fade2"]), ("c_door", door, ["c_paint", "c_fade", "c_fade2", "c_stripe"])]
    wear(o, "c_paint", fade=("c_fade", "c_fade2"), seed=seed, sill=0.41, lips=[(-AXZ, 1.05), (AXZ, 0.85)], drips=drips, c=C_ALL, extra=ex, **k)


def car_c():
    c = C
    side = lambda q, n: abs(n.x) > 0.35
    ws = [(-0.728, 1.085), (0.728, 1.085), (0.69, 1.372), (-0.69, 1.372)]
    glass = {"Windshield": lambda p: sd_poly(p.x, p.y, ws, 0.03) if -0.86 < p.z < -0.42 and abs(p.x) < 0.8 else 1.0,
             "WinR": lambda p: sd_poly(p.z, p.y, C_WIN, 0.03) if p.x > 0.4 else 1.0,
             "WinL": lambda p: sd_poly(p.z, p.y, C_WIN, 0.03) if p.x < -0.4 else 1.0}
    hood = [(-0.745, -2.2), (0.745, -2.2), (0.748, -0.905), (-0.748, -0.905)]
    gaps = [(lambda p: sd_poly(p.z, p.y, C_DOOR, 0.015), side),
            (lambda p: sd_poly(p.x, p.z, hood, 0.02), lambda q, n: n.y > 0.45 and q.z < -0.75 and q.y < 1.08)]
    dents = [((0.93, 0.66, -1.95), 0.26, 0.035), ((-0.93, 0.56, 0.05), 0.24, 0.02), ((-0.35, 1.0, -1.7), 0.34, 0.016)]
    body, panes, backs = car_skin(c, front=[C_FACE], rear=[C_RWIN], glass=glass, gaps=gaps, dents=dents, paint="c_paint", inner="c_inner")
    panel_backs(backs, c.warp)
    densify(body, 0.05)
    c_wear(body, C_SEED, [("l", -0.52, 1.0, 0.26, 0.018), ("l", 0.12, 1.0, 0.42, 0.024), ("r", -0.5, 1.0, 0.25, 0.018), ("r", 0.16, 1.0, 0.36, 0.022),
                     ("f", -0.5, 0.57, 0.17, 0.02), ("f", 0.66, 0.57, 0.17, 0.026), ("l", -1.98, 0.9, 0.22, 0.02)], peel=0.52)
    c_hollow(body)
    c_lean(body, 2.5)
    c_glass(c, panes)
    c_face(c)
    c_cab(c)
    c_bed()
    c_tail()
    c_under()
    c_cargo()
    hull_contract(cab=((-0.7, 0.7), (-0.4, 0.37)))


def c_rb(base, x0, x1, y0, y1, z0, z1, r, mk):
    """rb() for the many small parts: one flat chamfer instead of a rounded edge."""
    pts = []
    for (x, sx) in ((x0, 1), (x1, -1)):
        for (y, sy) in ((y0, 1), (y1, -1)):
            for (z, sz) in ((z0, 1), (z1, -1)):
                a, b, c = sx * r, sy * r, sz * r
                pts += [(x, y + b, z + c), (x + a, y, z + c), (x + a, y + b, z)]
    return _hull(base, [P(p) for p in pts], mk, False)


def c_bumper_path(hx, z, back, r, n=6):
    """A bumper's plan for wrap_bar(), run so that its 'out' points away from the truck."""
    s = math.copysign(1.0, z)
    half = [(hx, z - s * (back + (r + 0.001 - back) * k / 4)) for k in range(5)]
    half += [(hx - r + r * math.cos(math.radians(90 * k / n)), z - s * (r - r * math.sin(math.radians(90 * k / n)))) for k in range(1, n + 1)]
    half += [((hx - r) * (1 - k / 12), z) for k in range(1, 12)]
    pts = half + [(0.0, z)] + [(-x, q) for (x, q) in reversed(half)]
    return pts[::-1] if s < 0 else pts


def c_front(o, out):
    """Drops the faces that look away from `out`: the back of a part nobody sees from behind."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if b2g(f.normal).dot(Vector(out)) < -0.7], context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def c_lean(o, deg=1.7):
    """Merges the nearly flat runs of one paint on a big sheet into larger faces."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(deg), use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()


def c_hollow(o):
    """Takes the inside of a shell away where nothing can look into it."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    k = next(i for i, m in enumerate(o.data.materials) if m.name == "bk_c_inner")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == k], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    c_lean(o)


def c_weather(o, L=0.05, **k):
    """wear() for a plain part: it wants a second slot for a shell's inside."""
    densify(o, L)
    o.data.materials.append(mat("c_inner"))
    wear(o, "c_paint", fade=("c_fade", "c_fade2"), **k)


def c_curve(pts, n):
    """A smooth line through pts, n steps between two."""
    P_ = [Vector(p) for p in pts]
    P_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]
    out = []
    for i in range(1, len(P_) - 2):
        a, b, c_, d = P_[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * (b * 2 + (c_ - a) * t + (a * 2 - b * 5 + c_ * 4 - d) * t * t + (b * 3 - a - c_ * 3 + d) * t ** 3))
    return [tuple(p) for p in out + [P_[-2]]]


def c_rust(o, base, seed, level=0.3, low=None, k=4.0, L=0.06):
    """rusty() with the fineness of its mesh to choose, for big plain sheets."""
    densify(o, L)

    def f(p, n, more):
        a = N3(p, k, seed) + 0.35 * N3(p, k * 3, seed + 5) - level + more
        return a if low is None else a + 0.35 * max(0.0, 1 - (p.y - low) / 0.06)
    paint_rules(o, [("stain", lambda p, n: f(p, n, 0.1), [base]), ("rust", lambda p, n: f(p, n, 0.0), [base, "stain"])])


def c_text(base, s, size, place, depth, mk, bold=0.0, res=5, squeeze=1.0):
    """text_mesh() with round letters (res steps a curve) for the big lettering."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.resolution_u, cu.align_x, cu.align_y, cu.offset = s, res, "CENTER", "CENTER", bold
    to = bpy.data.objects.new("t", cu)
    S["coll"].objects.link(to)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(to)
    bpy.data.curves.remove(cu)
    ys = [v.co.y for v in m.vertices]
    k, yc = size / (max(ys) - min(ys)), (max(ys) + min(ys)) / 2
    bm = bmesh.new()
    bm.from_mesh(m)
    bpy.data.meshes.remove(m)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:], use_keep_orig=True)
    top = {v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)}
    for v in bm.verts:
        v.co = V3(place(v.co.x * k * squeeze, (v.co.y - yc) * k, depth if v in top else -0.0005))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(v in top for v in f.verts)], context="FACES_ONLY")
    bm.normal_update()
    want = Vector(V3(place(0.0, 0.0, 1.0))) - Vector(V3(place(0.0, 0.0, 0.0)))
    caps = {f for f in bm.faces if all(v in top for v in f.verts)}
    for f in list(caps):
        if f.normal.dot(want) < 0:
            f.normal_flip()
    for f in bm.faces:   # the sides look away from the letter's face they hang on
        if f not in caps:
            t = next((g for e in f.edges for g in e.link_faces if g in caps), None) or next(g for e in f.edges for q in e.link_faces for e2 in q.edges for g in e2.link_faces if g in caps)
            if f.normal.dot(f.calc_center_median() - t.calc_center_median()) < 0:
                f.normal_flip()
    o = obj_from(base, bm, [mk], sharp=44)
    o["crisp"] = True
    return o


def c_refine(bm, f, L=0.013, w=0.024):
    """A finer mesh along f = 0, so a small panel's gap comes out whole."""
    for _ in range(4):
        es = [e for e in bm.edges if e.calc_length() > L and min(abs(f(b2g(q))) for q in (e.verts[0].co, e.verts[1].co, (e.verts[0].co + e.verts[1].co) / 2)) < w]
        if es:
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
            bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])


def c_cracks(o, hx, hy):
    """A stone hit the windshield: cracks running out from a star, laid on the glass."""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(o.data)
    tree = BVHTree.FromBMesh(bm)

    def on(x, y):
        h = tree.ray_cast(g2b((x, y, -1.5)), g2b((0, 0, 1)) - g2b((0, 0, 0)))[0]
        return None if h is None else tuple(b2g(h) + Vector((0, 0.0005, -0.0012)))
    rnd = random.Random(12)
    for k, (t, L) in enumerate(((10, 0.2), (62, 0.13), (118, 0.14), (163, 0.46), (218, 0.15), (268, 0.09), (322, 0.22))):
        a, x, y, pts = math.radians(t), hx, hy, []
        for j in range(7):
            p = on(x, y)
            if p is None:
                break
            pts.append(p)
            a = math.radians(t) + rnd.uniform(-0.35, 0.35)
            x, y = x + L / 6 * math.cos(a), y + L / 6 * math.sin(a)
        if len(pts) > 2:
            sweep_tube("Crack", pts, 0.0045, "c_stripe", 4, r1=0.0012)
    for (r, a0, a1) in ((0.05, 0, 200), (0.05, 230, 330), (0.095, 60, 170)):
        pts = [on(hx + r * math.cos(math.radians(a0 + (a1 - a0) * j / 8)), hy + r * math.sin(math.radians(a0 + (a1 - a0) * j / 8))) for j in range(9)]
        if None not in pts:
            sweep_tube("Crack", pts, 0.0022, "c_stripe", 4)
    bm.free()


def c_trim(bm, r, mk):
    """trim_loop with longer steps on the straights."""
    bm.normal_update()
    for lp in loops(bm):
        n, pts = len(lp), [lp[0]]
        for i in range(1, n):
            a, p, b = pts[-1], lp[i], lp[(i + 2) % n]
            d = (p - a).length
            if d > 0.15 or (d > 0.011 and (p - a).normalized().dot((b - p).normalized()) < 0.997):
                pts.append(p)
        sweep_tube("GlassTrim", [tuple(p) for p in pts], r, mk, 6, closed=True)


def c_glass(c, panes):
    for name, bm in panes.items():
        c_trim(bm, 0.0105, "gasket")
        o = pane_obj(name, bm, "glass", drop=0.0085)
        b2 = bmesh.new()   # only its outside shows
        b2.from_mesh(o.data)
        out = {"Windshield": (0, 0.2, -1), "WinR": (1, 0, 0), "WinL": (-1, 0, 0)}[name]
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if b2g(f.normal).dot(Vector(out)) < 0.3], context="FACES")
        b2.to_mesh(o.data)
        b2.free()
        densify(o, 0.02)
        glass_paint(o, seed=len(name) + ord(name[-1]), y0=1.05, slope=0.8, off=0.2 if name == "WinL" else -0.15)
        c_lean(o, 1.2)
        if name == "Windshield":
            c_cracks(o, 0.33, 1.215)
    # the small rear window, flat in the cab's back wall
    back = lambda u, v, w: (u, v, c.z1 - w)
    frame_ring("RearGasket", C_RWIN, back, -0.007, 0.02, 0.014, "gasket", grip=0.008)
    o = slab("RearGlass", offset2d(C_RWIN, 0.004), back, 0.004, 0.01, "glass")
    glass_paint(o, seed=4, y0=1.15, slope=0.8)
    c_rb("RearSlide", -0.006, 0.006, 1.15, 1.34, c.z1 - 0.02, c.z1 + 0.003, 0.003, "gasket")


def c_face(c):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z0 + w)))   # w: depth behind the nose's face
    circ = lambda x, y, r, n=32: [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    LX, LY = 0.655, 0.758
    holes = [circ(s * LX, LY, 0.1) for s in (-1, 1)] + [rrect(s * LX - 0.08, s * LX + 0.08, 0.598, 0.636, 0.012) for s in (-1, 1)]
    ys = [0.622 + 0.05 * k for k in range(5)]
    for y in ys:
        for s in (-1, 1):
            a, b = sorted((s * 0.035, s * 0.5))
            holes.append(rrect(a, b, y - 0.0155, y + 0.0155, 0.0145, n=3))
    o = plate("FacePanel", offset2d(C_FACE, 0.004), holes, W_, 0.014, 0.03, "c_panel")
    c_rust(o, "c_panel", 31, level=0.5, low=0.585, k=3.6, L=0.07)
    c_front(o, (0, 0, -1))
    c_lean(o, 1.0)
    slab("FaceBox", offset2d(C_FACE, -0.01), W_, 0.085, 0.12, "liner")
    frame_ring("FaceFrame", C_FACE, W_, -0.008, 0.04, 0.012, "chrome", grip=0.006)
    slab("FaceMid", rrect(-0.022, 0.022, 0.6, 0.845, 0.01), W_, -0.002, 0.02, "chrome")
    for y in ys:   # a pressed lip under every slot
        for s in (-1, 1):
            a, b = sorted((s * 0.04, s * 0.495))
            slab("SlotLip", rrect(a, b, y - 0.0225, y - 0.0092, 0.0025, n=2), W_, 0.004, 0.022, "c_panel")
    for s in (-1, 1):
        x, (cx, cy, cz) = s * LX, W_(s * LX, LY, 0.0)
        hoop("LampRing", [(0.03, 0.104), (-0.004, 0.106), (-0.012, 0.1), (-0.012, 0.09), (0.0, 0.084), (0.03, 0.084)], (cx, cy, cz), "z", "chrome", 32)
        slab("TurnLens", rrect(x - 0.077, x + 0.077, 0.601, 0.633, 0.01), W_, 0.004, 0.04, "c_amber")
        for k in range(1, 6):
            u = x - 0.077 + 0.154 * k / 6
            slab("TurnRib", rrect(u - 0.002, u + 0.002, 0.605, 0.629, 0.001, n=1), W_, -0.0015, 0.01, "lens_amber")
        if s < 0:
            c_lamp((cx, cy, cz + 0.006), 0, 0)
        else:   # the other lamp hangs out of its bowl on its wires
            revolve("LampBowl", [(0.075, 0.0), (0.072, 0.03), (0.055, 0.065), (0.02, 0.092), (0.03, 0.1), (0.09, 0.07), (0.09, 0.0)], (cx, cy, cz), "z", "trim", 32)
            for k, (dx, mk) in enumerate(((-0.02, "red"), (0.02, "rubber"))):
                pts = [(cx + dx, cy + 0.01, cz + 0.072), (cx + dx * 1.2, cy + 0.0, cz + 0.02), (cx + dx * 1.4, cy - 0.03, cz - 0.03),
                       (cx + dx, cy - 0.065, cz - 0.034), (cx + dx * 0.4, cy - 0.1, cz - 0.012)]
                sweep_tube("LampWire", c_curve(pts, 5), 0.0045, mk, 5)
            c_lamp((cx - 0.005, cy - 0.118, cz - 0.045), -24, 12)
    text_mesh("HoodName", "D R A Y M A N", 0.036, lambda u, v, w: W_(-u, 0.906 + v, -w), 0.008, "c_ink", bold=0.02)
    # the front bumper: a pressed steel bar, its right end driven back and down
    path = c_bumper_path(0.895, -2.142, 0.26, 0.06)

    def bent(p):
        k = c_ss(0.35, 0.95, p[0])
        return Vector((p[0] - 0.02 * k, p[1] - 0.05 * k * k, p[2] + 0.035 * k))
    sec = [(-0.03, 0.425), (0.035, 0.42), (0.052, 0.432), (0.054, 0.468), (0.04, 0.482), (0.04, 0.508), (0.054, 0.522), (0.052, 0.555), (0.035, 0.567), (-0.03, 0.562)]
    o = wrap_bar("Bumper", path, sec, "c_panel", place=bent)
    c_rust(o, "c_panel", 40, level=0.36, low=0.43, k=3.0)
    c_lean(o)
    for x in (-0.46, 0.46):
        c_rb("BumperIron", x - 0.035, x + 0.035, 0.44, 0.52, -2.13, -1.9, 0.01, "frame")
        revolve("BumperBolt", [(0.0, 0.016), (-0.008, 0.015), (-0.012, 0.009), (-0.013, 0.0)], tuple(bent((x, 0.54, -2.193))), "z", "chrome", 12)
        rb("TowLug", x - 0.014, x + 0.014, 0.372, 0.43, -2.13, -2.07, 0.01, "frame")   # a tow ring
        hoop("TowRing", [(0.011 * math.cos(math.radians(60 * k)), 0.034 + 0.011 * math.sin(math.radians(60 * k))) for k in range(6)], (x, 0.352, -2.1), "x", "rust", 18)
    pl = lambda u, v, w: (-u, v, -2.1965 - w)
    plate("Plate", rrect(-0.15, 0.15, 0.425, 0.555, 0.014), [], pl, -0.02, 0.006, "tag")
    text_mesh("PlateInk", "FIX 114", 0.05, lambda u, v, w: pl(u, 0.49 + v, 0.006 + w), 0.006, "tag_ink")


def c_lamp(o, pitch, yaw):
    """A round sealed lamp facing -z: steel shell, bright rim, ribbed domed lens."""
    at(o, pitch=pitch, yaw=yaw)
    revolve("LampShell", [(-0.004, 0.084), (0.012, 0.084), (0.03, 0.062), (0.05, 0.03), (0.056, 0.0)], (0, 0, 0), "z", "c_steel", 32)
    hoop("LampRim", [(0.008, 0.09), (-0.008, 0.09), (-0.012, 0.085), (-0.01, 0.077), (0.006, 0.076)], (0, 0, 0), "z", "chrome", 36)
    revolve("Lens", [(0.004, 0.08), (-0.008, 0.079), (-0.018, 0.06), (-0.024, 0.03), (-0.0255, 0.0)], (0, 0, 0), "z", "c_lens", 32)
    for k in range(-3, 4):
        x = 0.0185 * k
        L = math.sqrt(0.068 ** 2 - x * x)
        pts = [(x, L * t, -0.026 + 0.0165 * (x * x + (L * t) ** 2) / 0.079 ** 2) for t in (-1, -0.5, 0, 0.5, 1)]
        sweep_tube("LensRib", pts, 0.0028, "reflector", 4)
    at()


def c_cab(c):
    px = lambda s, z, y, w: (s * (c.cabin(y, z) + w), y, z)
    for s in (-1, 1):
        # vent window post, drip rail, handle, lock, tall work mirror on two arms
        slab("VentPost", [(-0.424, 1.02), (-0.402, 1.02), (-0.402, 1.33), (-0.424, 1.33)], lambda u, v, w: px(s, u, v, w), -0.018, 0.005, "gasket")
        rail = []
        for k in range(10):
            z = -0.43 + 0.8 * k / 9
            x, y = c.section(z)[C_DRIP]
            rail.append((s * (x + 0.001), y - (0.012 if k in (0, 9) else 0.0), z))
        sweep_tube("DripRail", c_curve(rail, 2), 0.0075, "c_paint", 6)
        z = 0.2
        x = c.side(0.925, z)
        c_rb("HandlePlate", *sorted((s * (x - 0.012), s * (x + 0.006))), 0.9, 0.945, z - 0.085, z + 0.07, 0.012, "chrome")
        sweep_tube("Handle", c_curve([(s * (x - 0.002), 0.925, z + 0.05), (s * (x + 0.03), 0.925, z + 0.042), (s * (x + 0.034), 0.925, z - 0.02), (s * (x + 0.02), 0.925, z - 0.075)], 4), 0.0095, "chrome", 8)
        revolve("DoorLock", [(s * h, r) for (h, r) in ((-0.022, 0.014), (0.007, 0.013), (0.0095, 0.0))], (s * c.side(0.76, z + 0.04), 0.76, z + 0.04), "x", "chrome", 14)
        xm, zm = 0.918, -0.6
        for (y, yb) in ((1.02, 1.06), (1.2, 1.2)):
            zf = -0.66 if y < 1.1 else -0.535
            xf = c.cabin(y, zf)
            sweep_tube("MirrorArm", [(s * (xf - 0.012), y, zf), (s * (xf + 0.03), (y + yb) / 2, zf - 0.005), (s * xm, yb, zm - 0.012)], 0.0085, "frame", 8)
        at((s * xm, 1.13, zm), yaw=-s * 7, roll=0 if s < 0 else 9)
        rb("Mirror", -0.048, 0.048, -0.105, 0.105, -0.028, 0.016, 0.016, "c_steel")
        if s < 0:
            c_rb("MirrorGlass", -0.038, 0.038, -0.095, 0.095, 0.006, 0.0225, 0.004, "glass")
        else:   # cracked out: the backing and one shard
            c_rb("MirrorBack", -0.038, 0.038, -0.095, 0.095, 0.006, 0.0225, 0.004, "c_card")
            slab("MirrorShard", [(-0.036, -0.09), (0.03, -0.09), (0.01, -0.02), (-0.036, 0.03)], lambda u, v, w: (u, v, w), 0.018, 0.03, "glass")
        at()
    # the steel sun visor over the windshield
    rings = []
    for k in range(25):
        x = -0.7 + 1.4 * k / 24
        d = 0.026 * (x / 0.8) ** 2
        top = [(1.4465, -0.36), (1.4435, -0.47), (1.43, -0.56), (1.402, -0.635), (1.379, -0.672)]
        e = [0.0, 0.0, 0.0, 0.006, 0.014]   # the ends are turned down
        top = [(y - q * c_ss(0.6, 0.7, abs(x)) * 1.6, z) for (y, z), q in zip(top, e)]
        rings.append([(x, y - d, z) for (y, z) in top] + [(x, y - d - 0.012, z + 0.004) for (y, z) in reversed(top)])
    o = loft_rings("Visor", rings, "c_visor", sharp=45)
    rusty(o, "c_visor", 50, level=0.52, k=3.0)
    for x in (-0.6, 0.0, 0.6):   # its stays, from the windshield's frame
        d = 0.026 * (x / 0.8) ** 2
        tb("VisorStay", (x, 1.36 - d, -0.53), (x, 1.386 - d, -0.625), 0.007, "c_visor", 8)
    # cowl: a row of vent slits, wipers, a coat hanger for an antenna
    yz = lambda z: soft(c.top, z, 0.05)
    for k in range(13):
        x = -0.48 + 0.08 * k
        y = yz(-0.855) - 0.026 * (x / 0.85) ** 2
        bx("CowlSlit", (x, y - 0.0055, -0.856), (0.028, 0.0125, 0.008), "oil")
    for x0 in (-0.6, 0.06):
        y0 = yz(-0.8)
        pts = [(x0 + 0.46 * k / 6, 1.066 + 0.022 * k / 6, -0.796 + 0.012 * k / 6) for k in range(7)]
        sweep_tube("Wiper", pts, 0.0075, "frame", 6)
        revolve("WiperPivot", [(-0.03, 0.016), (0.02, 0.016), (0.027, 0.0)], (x0, y0, -0.8), "y", "frame", 12)
    y = yz(-1.0) - 0.02
    revolve("AntennaBase", [(-0.02, 0.016), (0.012, 0.014), (0.02, 0.006), (0.022, 0.0)], (-0.72, y, -0.97), "y", "chrome", 12)
    h = [(-0.72, y, -0.97), (-0.722, y + 0.1, -0.965), (-0.715, y + 0.125, -0.96), (-0.66, y + 0.15, -0.94), (-0.7, y + 0.2, -0.95), (-0.77, y + 0.165, -0.975), (-0.724, y + 0.13, -0.962)]
    sweep_tube("Hanger", c_curve(h, 3), 0.004, "frame_hi", 6)
    # the door's sign, and the cardboard taped in the other door's window
    sp = side_place(c, -1)
    for (t, size, y, b) in (("PETE'S", 0.062, 0.745, 0.015), ("ODD JOBS", 0.085, 0.645, 0.025), ("no job too dead", 0.036, 0.56, 0.006)):
        c_text("DoorSign", t, size, lambda u, v, w, y=y: sp(-0.22 + u, y + v, w), 0.0062, "c_ink", bold=b, res=3 if size > 0.05 else 1)
    pr = lambda u, v, w: px(1, u, v, w)
    card = [(-0.39, 1.035), (0.232, 1.035), (0.236, 1.2), (0.228, 1.322), (-0.1, 1.328), (-0.385, 1.318)]
    slab("Cardboard", card, pr, 0.001, 0.0075, "c_card")
    slab("CardFold", [(-0.1, 1.07), (-0.094, 1.07), (-0.084, 1.295), (-0.09, 1.295)], pr, 0.0065, 0.0135, "c_wood")
    c_text("CardInk", "BACK", 0.08, lambda u, v, w: pr(0.07 - u, 1.22 + v, 0.0075 + w), 0.0062, "tag_ink", bold=0.01, res=3)
    c_text("CardInk", "never", 0.06, lambda u, v, w: pr(0.07 - u, 1.115 + v + u * 0.1, 0.0075 + w), 0.0062, "tag_ink", bold=0.01, res=3)
    for (z0, y0, z1, y1, w) in ((-0.4, 1.305, 0.25, 1.33, 0.022), (-0.37, 1.04, -0.14, 1.03, 0.022), (0.04, 1.025, 0.22, 1.045, 0.022), (0.262, 1.17, 0.252, 1.29, 0.02), (-0.385, 1.25, -0.4, 1.11, 0.02)):
        d = Vector((z1 - z0, y1 - y0)).normalized()
        nn = Vector((-d.y, d.x)) * w
        a, b = Vector((z0, y0)), Vector((z1, y1))
        slab("Tape", [tuple(a - nn), tuple(b - nn + d * 0.012), tuple(b + nn), tuple(a + nn - d * 0.01)], pr, 0.0074, 0.0137 if abs(d.x) > 0.8 else 0.0198, "c_tape")


# ---- the bed ------------------------------------------------------------------------------------
def c_bed_skin(s, dents, gaps, drips, seed):
    """One side of the bed as one skin: folded in at the front, along the side, round the corner,
    across the tail pillar and into the tailgate's jamb."""
    rows = [0.37 + (C_CH[0] - 0.37) * k for k in C_ROWS] + list(C_CH) + [0.94, 1.0, 1.05, 1.09]
    r0, r1, n = 0.018, 0.04, 34
    zs = [C_B0 + r0 + (C_B1 - r1 - C_B0 - r0) * k / n for k in range(n + 1)]

    def row(y):
        hx = C_ALL.side(y, zs[0])
        out = [(hx - r0 - 0.06, C_B0)] + [(hx - r0 + r0 * math.sin(t), C_B0 + r0 - r0 * math.cos(t)) for t in (0.0, math.pi / 6, math.pi / 3)]
        out += [(C_ALL.side(y, z), z) for z in zs]
        hx = C_ALL.side(y, zs[-1])
        out += [(hx - r1 + r1 * math.cos(t), C_B1 - r1 + r1 * math.sin(t)) for t in [math.pi / 2 * k / 5 for k in range(1, 6)]]
        xe = hx - r1
        out += [(xe + (0.738 - xe) * k / 4, C_B1) for k in (1, 2, 3, 4)] + [(0.735, C_B1 - 0.006), (0.735, C_B1 - 0.07)]
        return out
    bm = bmesh.new()
    G = [[bm.verts.new(V3((s * x, y, z))) for (x, z) in row(y)] for y in rows]
    for a, b in zip(G, G[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bm.normal_update()
    probe = min(bm.faces, key=lambda f: (b2g(f.calc_center_median()) - Vector((s * 0.92, 0.6, 0.7))).length)
    if b2g(probe.normal).x * s < 0:
        for f in bm.faces:
            f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    opening(bm, lambda p: math.hypot(p.y - AXY, p.z - AXZ) - C.arch).free()
    a, b, y0, y1 = C_TAIL
    opening(bm, lambda p: sd_rrect(abs(p.x), p.y, a, b, y0, y1, 0.018) if p.z > C_B1 - 0.004 else 1.0).free()
    for f in gaps:
        c_refine(bm, f)
    backs = [panel_gap(bm, f, lambda x: abs(b2g(x.normal).x) > 0.5) for f in gaps]
    bm.normal_update()
    for v in bm.verts:
        p, d = b2g(v.co), 0.0
        for (ctr, r, dep) in dents:
            q = (p - Vector(ctr)).length / r
            if q < 1:
                d += dep * (1 - q * q) ** 2
        v.co -= v.normal * d
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    o = obj_from("BedSide", bm, ["c_paint", "c_inner", "gasket"], sharp=50)
    thicken(o, 0.012)
    panel_backs(backs, lambda p: p)
    densify(o, 0.05)
    c_wear(o, seed, drips, peel=0.5)
    c_hollow(o)


def c_bed():
    fuel = lambda p: sd_rrect(p.z, p.y, 0.66, 0.82, 0.585, 0.735, 0.025)
    c_bed_skin(-1, [((-0.93, 0.95, 1.2), 0.22, 0.016)], [fuel], [("l", 0.62, 1.08, 0.4, 0.026), ("l", 1.5, 1.08, 0.22, 0.02), ("l", 0.74, 0.58, 0.16, 0.03), ("b", -0.8, 0.68, 0.22, 0.024)], C_SEED)
    c_bed_skin(1, [((0.95, 0.62, 0.8), 0.3, 0.045), ((0.95, 1.0, 1.75), 0.2, 0.02)], [], [("r", 0.95, 1.08, 0.34, 0.026), ("r", 1.95, 1.08, 0.5, 0.03), ("b", 0.8, 0.68, 0.2, 0.02)], C_SEED)
    # the rail: one rolled bar round three sides and over both pillars (outer and inner outline)
    r, t = 0.04, 0.095
    X = lambda z: C_ALL.side(1.08, z)
    xa, xb = X(C_B0 + r), X(C_B1 - r)
    arc = lambda cx, cz, a0, a1, rr: [(cx + rr * math.cos(math.radians(a0 + (a1 - a0) * k / 6)), cz + rr * math.sin(math.radians(a0 + (a1 - a0) * k / 6))) for k in range(7)]
    zs = [C_B0 + 0.1 + (C_B1 - 0.23 - C_B0) * k / 24 for k in range(25)]
    out = [(0.1 * k, C_B0) for k in range(8)] + arc(xa - r, C_B0 + r, -90, 0, r) + [(X(z), z) for z in zs] + arc(xb - r, C_B1 - r, 0, 90, r) + [(0.735, C_B1)]
    q1 = C_B1 - 0.075
    inn = [(0.1 * k, C_B0 + 0.045) for k in range(8)] + arc(xa - t - 0.014, C_B0 + 0.059, -90, 0, 0.014) + [(X(z) - t, z) for z in zs] + [(xb - t - 0.02 + 0.02 * math.cos(math.radians(15 * k)), q1 - 0.02 + 0.02 * math.sin(math.radians(15 * k))) for k in range(7)] + [(0.735, q1)]
    sec = [(0.06, 1.066), (-0.05, 1.072), (-0.1, 1.09), (-0.085, 1.112), (-0.02, 1.126), (0.1, 1.131), (0.85, 1.131), (0.97, 1.126), (1.02, 1.112), (1.0, 1.072), (0.8, 1.066)]
    both = list(zip(out, inn))
    rings = []
    for (a, b) in [((-p[0], p[1]), (-q[0], q[1])) for p, q in reversed(both[1:])] + both:
        rings.append([(a[0] + (b[0] - a[0]) * f, y, a[1] + (b[1] - a[1]) * f) for (f, y) in sec])
    o = loft_rings("BedRail", rings, "c_paint", sharp=45)
    c_weather(o, 0.08, seed=9, sill=0.1, peel=0.42, top=0.5)
    c_lean(o)
    # inside: walls with pressed ribs, the front wall, the housings, the ribbed floor
    ar = [(AXZ + 0.444 * math.cos(math.radians(a)), AXY + 0.444 * math.sin(math.radians(a))) for a in range(44, 137, 4)]
    wall = [(C_B0 + 0.01, 1.08), (C_B0 + 0.01, 0.635)] + [(z, y) for (z, y) in reversed(ar) if y > 0.635] + [(C_B1 - 0.042, 0.635), (C_B1 - 0.042, 1.08)]
    for s in (-1, 1):
        wx = lambda u, v, w: (s * (X(u) - 0.078 - w), v, u)
        plate("BedWall", wall, [], wx, -0.008, 0.004, "c_bed")
        for y in (0.9, 1.0):
            sweep_tube("WallRib", [wx(C_B0 + 0.06 + 1.5 * k / 4, y, 0.002) for k in range(5)], 0.009, "c_bed", 6)
        arcs = [[(AXZ + q * math.cos(math.radians(a)), AXY + q * math.sin(math.radians(a))) for a in range(36, 145, 6)] for q in (0.452, 0.4445)]
        hp = lambda u, v, w: (s * w, v, u)
        plate("Housing", arcs[0] + arcs[1][::-1], [], hp, 0.5085, X(AXZ) - 0.046, "c_bed")
        slab("HousingEnd", arcs[0], hp, 0.5025, 0.5095, "c_bed")
    fx = lambda u, v, w: (u, v, C_B0 + w)
    plate("BedFront", [(-0.847, 0.4), (0.847, 0.4), (0.847, 1.08), (-0.847, 1.08)], [], fx, 0.012, 0.03, "c_bed")
    nt = 0.334
    fl = [(0.525, AXZ - nt), (0.525, AXZ + nt), (0.838, AXZ + nt), (0.838, C_B1 - 0.03), (-0.838, C_B1 - 0.03), (-0.838, AXZ + nt), (-0.525, AXZ + nt), (-0.525, AXZ - nt), (-0.838, AXZ - nt), (-0.838, C_B0 + 0.021), (0.838, C_B0 + 0.021), (0.838, AXZ - nt)]
    plate("BedFloor", fl[::-1], [], lambda u, v, w: (u, w, v), C_FLOOR - 0.03, C_FLOOR, "c_bed")
    for k in range(-4, 5):
        c_rb("FloorRib", 0.115 * k - 0.018, 0.115 * k + 0.018, C_FLOOR - 0.01, C_FLOOR + 0.011, C_B0 + 0.03, C_B1 - 0.04, 0.009, "c_bed")
    c_rb("SeamFill", -0.845, 0.845, 0.43, 1.06, C_Z1 + 0.006, C_B0 - 0.006, 0.002, "gasket")   # dark in the seam between cab and bed
    for s in (-1, 1):   # stake pockets in the rail
        for z in (0.62, 1.17, 1.9):
            x = X(z) - 0.047
            hole = rrect(x - 0.02, x + 0.02, z - 0.034, z + 0.034, 0.006, n=2)
            frame_ring("StakeFrame", hole, lambda u, v, w: (s * u, 1.131 + w, v), -0.004, 0.0125, 0.0, "c_fade", grip=0.008)
            slab("StakeHole", offset2d(hole, -0.001), lambda u, v, w: (s * u, 1.131 + w, v), -0.02, 0.0062, "oil")
    sp = side_place(C_ALL, -1)
    revolve("FuelKnob", [(0.022, 0.012), (-0.009, 0.011), (-0.012, 0.0)], tuple(sp(0.8, 0.66, 0.0)), "x", "chrome", 12)


C_GATE = ((0.0, 0.612, 2.052), 13.0)   # its hinge line, how far it leans out


def c_tail():
    # lamps in the pillars: a tall red lens over a clear one; the right one is mended with tape
    a, b, y0, y1 = C_TAIL
    for s in (-1, 1):
        W_ = lambda u, v, w: (s * u, v, C_B1 - w)
        hole = rrect(a, b, y0, y1, 0.018)
        frame_ring("TailBezel", hole, W_, -0.0115, 0.044, 0.009, "chrome", grip=0.006)
        slab("TailBucket", offset2d(hole, -0.01), W_, 0.05, 0.063, "liner")
        slab("TailLens", rrect(a + 0.007, b - 0.007, y0 + 0.085, y1 - 0.007, 0.012), W_, -0.005, 0.056, "lens_red")
        slab("TailClear", rrect(a + 0.007, b - 0.007, y0 + 0.007, y0 + 0.078, 0.012), W_, -0.004, 0.056, "lens_clear")
        for k in range(1, 8):
            v = y0 + 0.085 + 0.228 * k / 8
            slab("TailRib", rrect(a + 0.014, b - 0.014, v - 0.0025, v + 0.0025, 0.001, n=1), W_, -0.012, 0.0, "red")
        if s > 0:
            for (u0, v0, u1, v1, w) in ((a - 0.012, 0.8, b + 0.02, 0.93, 0.0), (a - 0.016, 0.93, b + 0.012, 0.83, 0.007)):
                slab("LampTape", [(u0, v0), (u1, v1), (u1 - 0.004, v1 + 0.036), (u0 + 0.004, v0 + 0.036)], W_, -0.019 - w, -0.008, "c_tape")
    c_rb("TailSill", -0.765, 0.765, 0.4, 0.6, 2.018, 2.078, 0.012, "c_paint")
    for s in (-1, 1):
        tb("GateHinge", (s * 0.7, 0.6, 2.06), (s * 0.765, 0.6, 2.06), 0.016, "frame_hi", 12)
    # the tailgate, leaning out on its one good chain: pressed frame, sunken panel, our letters
    o0, lean = C_GATE
    at(o0, pitch=lean)
    L = lambda u, v, w: (u, v, w)
    pan = rrect(-0.64, 0.64, 0.085, 0.37, 0.04)
    g1 = plate("Gate", rrect(-0.725, 0.725, 0.0, 0.475, 0.02), [pan], L, 0.0, 0.036, "c_paint")
    g2 = plate("GatePanel", offset2d(pan, -0.012), [], L, 0.0085, 0.022, "c_paint")
    bm = bmesh.new()   # the sloped press line round the panel
    A = [bm.verts.new(V3(L(p[0], p[1], 0.0362))) for p in offset2d(pan, -0.001)]
    B = [bm.verts.new(V3(L(p[0], p[1], 0.021))) for p in offset2d(pan, 0.016)]
    n = len(pan)
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    obj_from("GatePress", bm, ["c_paint"])
    g4 = sweep_tube("GateRoll", [(-0.725 + 1.45 * k / 12, 0.472, 0.014) for k in range(13)], 0.024, "c_paint", 10)
    for g in (g1, g2, g4):
        c_weather(g, seed=21, sill=0.62, peel=0.48, top=0.5)
        c_lean(g)
    c_text("GateName", "DRAYMAN", 0.155, lambda u, v, w: L(u, 0.228 + v, 0.022 + w), 0.016, "c_stripe", bold=0.03, squeeze=1.12)
    c_rb("GateInner", -0.7, 0.7, 0.02, 0.45, -0.012, 0.002, 0.005, "c_bed")
    c_rb("GateLatchPlate", -0.07, 0.07, 0.392, 0.44, 0.03, 0.043, 0.01, "frame_hi")
    c_rb("GateLatch", -0.045, 0.045, 0.405, 0.424, 0.04, 0.056, 0.006, "chrome")
    e = P((-0.7, 0.43, -0.008))
    at()
    c_rb("ChainEye", -0.741, -0.715, 0.985, 1.015, 2.0, 2.03, 0.005, "frame_hi")
    chain("GateChain", (-0.718, 1.0, 2.015), tuple(e), 0.012, 7, "c_steel", 0.005)
    c_rb("ChainEye", 0.715, 0.741, 0.985, 1.015, 2.06, 2.085, 0.005, "frame_hi")
    chain("LostChain", (0.722, 1.0, 2.075), (0.726, 0.8, 2.085), 0.0, 8, "c_steel", 0.005)
    # the step bumper: a folded steel plate with a tread, a hitch ball, the plate on its face
    path = c_bumper_path(0.905, 2.15, 0.22, 0.06)
    sec = [(-0.035, 0.4), (0.04, 0.4), (0.056, 0.41), (0.06, 0.43), (0.06, 0.535), (0.052, 0.552), (0.036, 0.558), (-0.035, 0.558)]
    o = wrap_bar("StepBumper", path, sec, "c_steel")
    c_rust(o, "c_steel", 71, level=0.3, low=0.41, k=3.4)
    c_lean(o)
    c_rb("StepDeck", -0.72, 0.72, 0.5, 0.545, 2.04, 2.14, 0.006, "frame_hi")
    for k in range(-9, 10):
        if abs(k) > 1:
            bx("StepTread", (0.075 * k, 0.558, 2.155), (0.02, 0.0075, 0.02), "rubber")
    for x in (-0.46, 0.46):
        c_rb("BumperIron", x - 0.035, x + 0.035, 0.42, 0.5, 1.9, 2.13, 0.01, "frame")
    revolve("HitchBall", [(-0.02, 0.026), (0.006, 0.026), (0.008, 0.014), (0.02, 0.014), (0.026, 0.022), (0.04, 0.027), (0.054, 0.022), (0.061, 0.01), (0.062, 0.0)], (0.0, 0.556, 2.16), "y", "chrome", 18)
    pl = lambda u, v, w: (u, v, 2.21 + w)
    plate("Plate", rrect(-0.15, 0.15, 0.412, 0.538, 0.012), [], pl, -0.02, 0.0065, "tag")
    text_mesh("PlateInk", "FIX 114", 0.05, lambda u, v, w: pl(u, 0.475 + v, 0.0065 + w), 0.006, "tag_ink")


# ---- wheels and what is under it ----------------------------------------------------------------
def c_wheel(x, z, sx, R=0.36, w=0.215, flat=0.0, paint="c_wheel", cap="chrome", lay=None):
    """A mud tire with staggered lugs on a steel wheel with eight windows, outer face at x * sx.
    lay: the point its outer face's middle lies at, face up (the spare)."""
    ctr = Vector((sx * x, R - flat, z))
    Rc, wall = R - 0.016, 0.135
    rr = Rc - wall + 0.004

    def put(h, r, a):   # h: outwards from the tire's outer face
        p = Vector((sx * h, r * math.sin(a), r * math.cos(a)))
        if lay:
            return (lay[0] + p.y, lay[1] + h, lay[2] + p.z)
        q = p + ctr
        if flat and q.y < flat + 0.05:
            f = min(1.0, (flat + 0.05 - q.y) / (flat + 0.05))
            q.x += 0.034 * f * (1 if q.x > (ctr.x - sx * w / 2) else -1)
        return (q.x, max(0.0, q.y), q.z)

    def spin(base, prof, mk, n=36, closed=False, sharp=40.0):
        bm = bmesh.new()
        G = [[bm.verts.new(V3(put(h, r, 2 * math.pi * (i + 0.5) / n))) for i in range(n)] for (h, r) in prof]
        for a, b in list(zip(G, G[1:])) + ([(G[-1], G[0])] if closed else []):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if not closed:
            bm.faces.new(G[0][::-1])
            bm.faces.new(G[-1])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return obj_from(base, bm, [mk], sharp)
    half = tire_prof(Rc, w, wall)[:7]
    half[3:3] = [(-0.0045, Rc - 0.076), (0.005, Rc - 0.071), (0.005, Rc - 0.063), (-0.0035, Rc - 0.058)]   # a bead round the wall
    half = [(-h, r) for (h, r) in half]
    spin("Tire", half + [(-w - h, r) for k, (h, r) in reversed(list(enumerate(half))) if k in (0, 2, 7, 9, 10)], "rubber", 34)
    n = 18
    st = 2 * math.pi / n
    for i in range(n):
        for k in (0,) if lay else (0, 1):   # shoulder lugs, left and right half a step apart, leaning like a chevron
            a = st * (i + 0.5 * k)
            m = (lambda h: -h) if k == 0 else (lambda h: h - w)
            pts = []
            for (h, r, a0, a1) in ((0.0, R - 0.05, -0.24, 0.16), (0.004, R - 0.02, -0.24, 0.16), (0.02, R, -0.24, 0.16), (0.1, R, 0.1, 0.42), (0.1, R - 0.03, 0.06, 0.46), (0.02, R - 0.04, -0.28, 0.2)):
                pts += [put(m(h), r, a + st * a0), put(m(h), r, a + st * a1)]
            lug = _hull("Lug", [P(p) for p in pts], "rubber", False)
            mid = Vector(put(-w / 2, 0.0, 0.0))
            bm = bmesh.new()
            bm.from_mesh(lug.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if b2g(f.normal).dot((b2g(f.calc_center_median()) - mid).normalized()) < -0.35], context="FACES")   # its foot, in the tire
            bm.to_mesh(lug.data)
            bm.free()
    spin("Rim", [(-0.02, rr - 0.01), (0.004, rr + 0.002), (0.0095, rr - 0.004), (0.0065, rr - 0.012), (-0.012, rr - 0.018), (-0.026, rr - 0.03)], paint, 34, closed=True)
    spin("Drum", [(-0.085, 0.0), (-0.085, rr - 0.02), (-0.14, rr - 0.02), (-0.14, 0.0)], "oil", 16)
    holes = []
    for k in range(8):
        a0 = math.radians(45 * k + 22.5)
        h = [(0.098, 0.12), (0.101, 0.2), (0.108, 0.245), (0.15, 0.27), (0.158, 0.25), (0.163, 0.18)]
        h = h + [(r, -da) for (r, da) in reversed(h)]
        holes.append([(r * math.cos(a0 + da), r * math.sin(a0 + da)) for (r, da) in h])
    ring = [((rr - 0.02) * math.cos(2 * math.pi * k / 36), (rr - 0.02) * math.sin(2 * math.pi * k / 36)) for k in range(36)]
    o = plate("WheelDisc", ring, holes, lambda u, v, w_: put(w_, math.hypot(u, v), math.atan2(v, u)), -0.032, -0.02, paint)
    if paint == "c_wheel":
        c_rust(o, paint, 80 + int(z * 3) + sx, level=0.33, k=7.0, L=0.04)
        c_lean(o, 1.0)
    c_front(o, (0, 1, 0) if lay else (sx, 0, 0))
    spin("WheelBoss", [(-0.045, 0.094), (-0.016, 0.092), (-0.006, 0.08), (-0.006, 0.0)], paint, 26)
    if cap:
        spin("HubCap", [(-0.01, 0.052), (0.014, 0.05), (0.028, 0.04), (0.034, 0.022), (0.035, 0.0)], cap, 24)
    else:
        spin("Hub", [(-0.01, 0.034), (0.006, 0.032), (0.012, 0.024), (0.012, 0.0)], "frame_hi", 16)
    for k in range(6):
        a = math.radians(60 * k + 10)
        spt = [put(h, 0.067 + dr, a + da) for h in (-0.01, 0.006) for (dr, da) in ((0.009, 0.0), (0.0045, 0.12), (-0.0045, 0.12), (-0.009, 0.0), (-0.0045, -0.12), (0.0045, -0.12))]
        _hull("Nut", [P(p) for p in spt], "frame_hi", False)


def c_under():
    c_wheel(0.885, -AXZ, -1)
    c_wheel(0.885, -AXZ, 1)
    c_wheel(0.885, AXZ, -1, paint="rust", cap=None)   # off the scrap heap
    c_wheel(0.885, AXZ, 1, flat=0.045)
    for s in (-1, 1):
        for zc in (-AXZ, AXZ):
            arch_liner(C_ALL, zc, s)
        # flaps behind the back wheels, on their irons
        c_rb("FlapIron", *sorted((s * 0.6, s * 0.9)), 0.36, 0.3835, 1.862, 1.885, 0.004, "frame")
        bx("MudFlap", (s * 0.775, 0.27, 1.878), (0.115, 0.14, 0.006), "rubber", pitch=-5)
        for zc in (-AXZ, AXZ):   # leaf springs
            for k, L in enumerate((0.34, 0.25, 0.16)):
                pts = [(s * 0.5, 0.335 - 0.022 * k + 0.05 * (j / 4) ** 2 * (L / 0.34) ** 2, zc + L * j / 4) for j in (-4, -2, 0, 2, 4)]
                wrap = [[(x + dx, y + dy, z) for (dx, dy) in ((-0.026, -0.009), (0.026, -0.009), (0.026, 0.009), (-0.026, 0.009))] for (x, y, z) in pts]
                loft_rings("SpringLeaf", wrap, "frame_hi" if k % 2 else "frame", sharp=30)
    floor_pan(C_ALL, y=0.395)
    sweep_tube("PropShaft", [(0.0, 0.34, -0.4), (0.0, 0.33, 1.32)], 0.03, "frame_hi", 12)
    tb("Muffler", (-0.28, 0.3, 0.1), (-0.28, 0.3, 0.6), 0.07, "rust", 16)
    sweep_tube("Exhaust", c_curve([(-0.28, 0.3, -0.5), (-0.28, 0.3, 0.1), (-0.28, 0.3, 0.65), (-0.3, 0.27, 1.2), (-0.3, 0.27, 1.5), (-0.34, 0.31, 1.95), (-0.36, 0.3, 2.14)], 3), 0.024, "rust", 10)


# ---- what Pete left in the bed ------------------------------------------------------------------
def c_paint_can(x, y, z, drip="c_drip"):
    revolve("PaintCan", [(0.0, 0.0), (0.0, 0.07), (0.006, 0.073), (0.01, 0.07), (0.1, 0.07), (0.104, 0.073), (0.11, 0.072), (0.11, 0.064), (0.106, 0.06), (0.106, 0.0)], (x, y, z), "y", "c_steel", 24)
    hoop("CanLabel", [(0.022, 0.0765), (0.088, 0.0765), (0.088, 0.064), (0.022, 0.064)], (x, y, z), "y", "c_stripe", 24)
    hoop("CanDrip", [(0.07, 0.083), (0.105, 0.083), (0.1165, 0.076), (0.1165, 0.058), (0.1, 0.058), (0.07, 0.068)], (x, y, z), "y", drip, 24,
         deform=lambda p, i, k: (p[0], p[1] - (0.035 * max(0.0, math.sin(i * 1.7)) if k in (0, 5) else 0.0), p[2]))


def c_cargo():
    F = C_FLOOR + 0.011   # the top of the floor's ribs
    # the steel toolbox across the bed behind the cab, its lid pressed with diamonds
    c_rb("ToolBox", -0.785, 0.785, F, 1.04, 0.5, 0.79, 0.012, "c_box")
    o = c_rb("ToolLid", -0.8, 0.8, 1.03, 1.08, 0.488, 0.808, 0.014, "c_box")
    for i in range(20):
        for j in range(3):
            bx("Diamond", (-0.76 + 0.08 * i + 0.04 * (j % 2), 1.082, 0.55 + 0.097 * j), (0.02, 0.0055, 0.0045), "c_steel", yaw=45 if (i + j) % 2 else -45)
    for x in (-0.45, 0.45):
        c_rb("BoxHasp", x - 0.03, x + 0.03, 0.97, 1.055, 0.785, 0.816, 0.005, "frame_hi")
        c_rb("BoxLock", x - 0.02, x + 0.02, 0.945, 0.985, 0.8, 0.8275, 0.006, "c_amber")
    # a heap under a tarp, roped down
    x0, x1, z0, z1 = -0.818, -0.11, 0.825, 1.285

    def tarp(u, v):   # u, v in -1..1
        q = (abs(u) ** 5 + abs(v) ** 5) ** 0.2
        h = 1 - c_ss(0.62, 1.0, q)
        fold = 0.014 * math.sin(9 * math.atan2(v, u) + 2 * q) * c_ss(0.5, 0.9, q)
        x, z = x0 + (x1 - x0) * (u + 1) / 2, z0 + (z1 - z0) * (v + 1) / 2
        lump = 0.05 * N3((x, 0.0, z), 4.5, 3.0) + 0.02 * N3((x, 0.0, z), 11, 8.0)
        y = F + 0.008 + (0.385 + lump) * h
        if x < -0.48:   # it lies over the wheel housing
            y = max(y, AXY + math.sqrt(max(0.0, 0.47 ** 2 - (z - AXZ) ** 2)))
        return Vector((x + fold * 0.5 * u, y, z + fold * 0.5 * v))
    bm = bmesh.new()
    n = 25
    G = [[bm.verts.new(V3(tarp(-1 + 2 * i / n, -1 + 2 * j / n))) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
    bm.normal_update()
    if sum(b2g(f.normal).y for f in bm.faces) < 0:
        for f in bm.faces:
            f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    o = obj_from("Tarp", bm, ["c_tarp"], sharp=70)
    paint_rules(o, [("c_tarp_dk", lambda p, m: 0.05 - abs(N3(p, 3.0, 12.0)) - 0.3 * max(0.0, m.y - 0.75), ["c_tarp"])])
    for v in (-0.38, 0.4):
        pts = [tuple(tarp(-1 + 2 * k / 20, v + 0.1 * math.sin(k * 0.4)) + Vector((0, 0.006, 0))) for k in range(21)]
        sweep_tube("TarpRope", pts, 0.0085, "c_rope", 6)
    # a cable drum with an orange cord on it, a paint can on top
    sx_, sz_ = 0.3, 1.075
    for y in (F, 1.0):
        revolve("SpoolFlange", [(0.0, 0.0), (0.0, 0.232), (0.004, 0.238), (0.024, 0.238), (0.028, 0.232), (0.028, 0.0)], (sx_, y, sz_), "y", "c_wood", 32)
    cord = [(0.02, 0.0)]
    for k in range(8):
        cord += [(0.028 + 0.037 * k, 0.188), (0.0465 + 0.037 * k, 0.205)]
    revolve("SpoolCord", cord + [(0.33, 0.19), (0.33, 0.0)], (sx_, F, sz_), "y", "c_cord", 24)
    revolve("SpoolHub", [(0.01, 0.05), (0.034, 0.048), (0.036, 0.0)], (sx_, 1.0, sz_), "y", "frame_hi", 16)
    for k in range(5):
        a = math.radians(72 * k + 20)
        revolve("SpoolBolt", [(0.01, 0.013), (0.034, 0.012), (0.037, 0.0)], (sx_ + 0.13 * math.cos(a), 1.0, sz_ + 0.13 * math.sin(a)), "y", "frame_hi", 8)
    c_paint_can(-0.01, F, 1.35)
    # the jerry can on the right wheel housing, boards and pipe lying behind it
    gx, gz, gy = 0.67, 1.14, 0.786
    rb("JerryCan", gx - 0.075, gx + 0.075, gy, gy + 0.245, gz - 0.135, gz + 0.135, 0.03, "c_can")
    for s in (-1, 1):
        for (a, b) in (((-0.085, 0.045), (0.085, 0.2)), ((0.085, 0.045), (-0.085, 0.2))):
            tb("CanPress", (gx + s * 0.073, gy + a[1], gz + a[0]), (gx + s * 0.073, gy + b[1], gz + b[0]), 0.007, "c_can", 6)
    for dx in (-0.045, 0.0, 0.045):
        sweep_tube("CanGrip", c_curve([(gx + dx, gy + 0.235, gz - 0.07), (gx + dx, gy + 0.275, gz - 0.05), (gx + dx, gy + 0.275, gz + 0.05), (gx + dx, gy + 0.235, gz + 0.07)], 3), 0.009, "c_can", 6)
    tb("CanSpout", (gx, gy + 0.22, gz + 0.1), (gx, gy + 0.268, gz + 0.12), 0.024, "frame_hi", 12)
    for (x, y, zz0, zz1, mk) in ((0.6, 0.8055, 1.3, 2.0, "c_wood_lt"), (0.7, 0.8055, 1.34, 1.96, "c_wood"), (0.655, 0.8445, 1.32, 2.03, "c_wood"), (0.752, 0.845, 1.31, 1.9, "c_wood_lt")):
        c_rb("Plank", x - 0.045, x + 0.045, y - 0.0195, y + 0.0195, zz0, zz1, 0.004, mk)
    for (x, y, zz0, zz1) in ((0.6, 0.882, 1.36, 2.02), (0.645, 0.882, 1.31, 1.97), (0.622, 0.915, 1.33, 2.0)):
        hoop("Pipe", [(0.0, 0.0195), (zz1 - zz0, 0.0195), (zz1 - zz0, 0.015), (0.0, 0.015)], (x, y, zz0), "z", "c_copper", 14)
    # a crate with the kitchen sink on it, and who lives in the sink
    cx0, cx1, cz0, cz1 = -0.035, 0.465, 1.46, 1.98
    for (x, z) in ((cx0 + 0.02, cz0 + 0.02), (cx1 - 0.02, cz0 + 0.02), (cx0 + 0.02, cz1 - 0.02), (cx1 - 0.02, cz1 - 0.02)):
        c_rb("CratePost", x - 0.02, x + 0.02, F, 0.915, z - 0.02, z + 0.02, 0.004, "c_wood")
    for k in range(3):
        y = F + 0.006 + 0.082 * k
        for z in (cz0 - 0.005, cz1 + 0.005):
            c_rb("CrateSlat", cx0 - 0.012, cx1 + 0.012, y, y + 0.066, z - 0.009, z + 0.009, 0.003, "c_wood_lt")
        for x in (cx0 - 0.005, cx1 + 0.005):
            c_rb("CrateSlat", x - 0.0075, x + 0.0075, y + 0.002, y + 0.064, cz0 + 0.006, cz1 - 0.006, 0.003, "c_wood_lt")
    c_rb("CrateTop", cx0, cx1, 0.9, 0.921, cz0, cz1, 0.004, "c_wood")
    at((0.225, 0.921, 1.71), yaw=8)
    R_ = lambda a, b, r, y: [(u, y, v) for (u, v) in rrect(-a, a, -b, b, r, n=4)]
    o = loft_rings("Sink", [R_(0.13, 0.1, 0.04, 0.0), R_(0.17, 0.145, 0.06, 0.01), R_(0.2, 0.175, 0.06, 0.05), R_(0.215, 0.19, 0.055, 0.12), R_(0.235, 0.212, 0.045, 0.124), R_(0.242, 0.218, 0.04, 0.135),
                             R_(0.236, 0.212, 0.04, 0.146), R_(0.2, 0.176, 0.05, 0.146), R_(0.188, 0.164, 0.05, 0.138), R_(0.178, 0.154, 0.055, 0.07), R_(0.15, 0.125, 0.05, 0.035), R_(0.05, 0.05, 0.04, 0.028)], "c_sink", sharp=60)
    c_rust(o, "c_sink", 90, level=0.5, k=5.0)
    revolve("SinkDrain", [(0.02, 0.03), (0.032, 0.03), (0.034, 0.022), (0.03, 0.018), (0.03, 0.0)], (0.0, 0.0, 0.0), "y", "chrome", 18)
    for x in (-0.06, 0.06):
        revolve("Tap", [(0.14, 0.016), (0.16, 0.014), (0.163, 0.022), (0.176, 0.022), (0.18, 0.014), (0.181, 0.0)], (x, 0.0, -0.194), "y", "chrome", 12)
    sweep_tube("Spout", c_curve([(0.0, 0.14, -0.194), (0.0, 0.175, -0.185), (0.0, 0.185, -0.13), (0.0, 0.165, -0.085)], 4), 0.0125, "chrome", 10)
    at()
    c_duck((0.262, 0.951, 1.74), 205)
    # the spare, lying on two cinder blocks, a coil of rope and a crowbar on it
    c_wheel(0, 0, 1, paint="rust", cap=None, lay=(-0.435, 1.062, 1.675))
    for (x, z) in ((-0.36, 1.86), (-0.28, 1.46)):
        blk = [(x - 0.17, z - 0.075), (x + 0.17, z - 0.075), (x + 0.17, z + 0.075), (x - 0.17, z + 0.075)]
        holes = [rrect(x + s * 0.078 - 0.055, x + s * 0.078 + 0.055, z - 0.045, z + 0.045, 0.015) for s in (-1, 1)]
        plate("CinderBlock", blk, holes, lambda u, v, w: (u, w, v), F, 0.8475, "c_block")
    for k, (r, y, dx) in enumerate(((0.15, 1.076, 0.0), (0.145, 1.0965, 0.008), (0.128, 1.09, -0.006), (0.12, 1.11, 0.004))):
        pts = [(-0.47 + dx + r * math.cos(t), y + 0.003 * math.sin(3 * t + k), 1.6 + r * math.sin(t)) for t in [2 * math.pi * j / 24 for j in range(24)]]
        sweep_tube("RopeCoil", pts, 0.0125, "c_rope", 6, closed=True)
    bar = [(-0.2, 1.074, 1.42), (-0.22, 1.073, 1.6), (-0.245, 1.074, 1.86), (-0.25, 1.08, 1.9), (-0.253, 1.105, 1.925), (-0.254, 1.12, 1.905)]
    sweep_tube("Crowbar", c_curve(bar, 4), 0.0115, "c_can", 8)
    # the ladder, along the right rail on top of it all
    lx0, lx1, ly = 0.545, 0.772, 1.102
    for x in (lx0, lx1):
        c_rb("LadderRail", x - 0.0125, x + 0.0125, ly - 0.022, ly + 0.022, 0.53, 1.95, 0.005, "c_steel")
        c_rb("LadderFoot", x - 0.0195, x + 0.0195, ly - 0.0285, ly + 0.0285, 1.93, 1.98, 0.006, "rubber")
    for k in range(6):
        z = 0.62 + 0.245 * k
        tb("Rung", (lx0, ly, z), (lx1, ly, z), 0.0145, "c_steel", 10)


def c_duck(p, yaw):
    at(p, yaw=yaw)
    for (c_, r, sq) in (((0, 0.035, 0), 0.052, (1.0, 0.75, 1.25)), ((0, 0.09, -0.035), 0.035, (1, 1, 1))):
        prof = [(-r * math.cos(math.pi * k / 10), r * math.sin(math.pi * k / 10)) for k in range(11)]
        revolve("Duck", prof, (0, 0, 0), "y", "c_duck", 14,
                deform=lambda q, i, k: (c_[0] + q[0] * sq[0], c_[1] + q[1] * sq[1], c_[2] + q[2] * sq[2]), sharp=60)
    tb("DuckTail", (0, 0.045, 0.045), (0, 0.075, 0.078), 0.022, "c_duck", 10, r1=0.005)
    bx("DuckBill", (0, 0.084, -0.072), (0.016, 0.006, 0.014), "c_cord", r=0.004)
    for s in (-1, 1):
        bx("DuckEye", (s * 0.021, 0.1, -0.061), (0.0045, 0.0055, 0.0045), "oil")
    at()
