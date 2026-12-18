# car_wreck: the parking lot's wreck, a slim early 1960s four-door in faded teal with a cream roof,
# left with its hazard lamps on. Two tires are flat, so it leans to its left; the rear right wheel
# is gone and the drum sits on a cinder block. The hood is sprung, the rear bumper hangs by one
# iron, a door came off another car, the windshield is starred and a rear window is cardboard.
# Alive: one front and one rear amber lens ("hazard"; HazardFront / HazardRear in the scene sit
# right in front of them). Every other lamp is dead.
EMIT.update(roles({"hazard": "glow_amber"}))
COLORS.update(roles({"w_paint": "bronze", "w_fade": "patina", "w_fade2": "patina_lt", "w_roof": "stone", "w_door": "stone_dk", "w_inner": "trim_green",
                     "w_seat": "bronze", "w_rim": "bronze", "w_white": "stone", "w_block": "concrete_dk", "w_engine": "orange", "w_dark": "black",
                     "w_grass": "moss", "w_grass2": "leaf", "w_straw": "cardboard", "w_leaf": "wood", "w_leaf2": "caramel", "w_wire": "rubber",
                     "w_tape": "steel", "w_card": "cardboard", "w_crack": "steel_lt", "w_iron": "steel_dk"}))

W = Car(
    top=[(-2.1, 0.865), (-0.82, 0.94), (-0.3, 1.43), (0.0, 1.465), (0.62, 1.45), (1.02, 0.975), (2.1, 0.905)],
    belt=[(-2.1, 0.825), (-0.8, 0.89), (1.0, 0.905), (2.1, 0.865)],
    hw=[(-2.1, 0.87), (-1.5, 0.905), (1.5, 0.905), (2.1, 0.86)],
    sill=[(-2.1, 0.35), (-1.85, 0.29), (1.8, 0.29), (2.1, 0.37)],
    crown=0.035, tum=0.3, rc=0.05, rs=0.03, tuck=0.085, yw=0.735, flare=0.012, rnose=0.04, rtail=0.045,
    ripples=[(0.752, 0.016, 0.03)], front=(0.1, 0.1), rear=(0.08, -0.08))

W_FACE = rrect(-0.765, 0.765, 0.565, 0.765, 0.095, n=8)
W_WF = [(-0.50, 0.987), (-0.205, 1.335), (0.17, 1.345), (0.17, 0.987)]
W_WR = [(0.275, 0.987), (0.275, 1.345), (0.555, 1.335), (0.77, 0.987)]
W_DF = [(-0.72, 0.345), (-0.72, 0.86), (-0.245, 1.375), (0.222, 1.385), (0.222, 0.345)]
W_DOORS = [(-0.72, 0.345), (-0.72, 0.86), (-0.245, 1.375), (0.6, 1.375), (0.93, 0.92), (0.93, 0.66), (0.83, 0.345)]
W_HOOD = [(-0.735, -2.0), (0.735, -2.0), (0.735, -0.9), (-0.735, -0.9)]
W_TAILS = (0.69, 0.52, 0.35)   # red, amber, red


# ---- tools for the wrecks (car_wreck_b.py and car_wreck_c.py use them too) ----------------------------
def w_circle(u, v, r, n=24):
    return [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def w_meshes():
    return [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]


def w_deform(objs, f):
    """Moves every vertex: f(Godot point) -> Godot point."""
    for o in objs:
        for v in o.data.vertices:
            v.co = g2b(f(b2g(v.co)))
        o.data.update()


def w_settle(objs, pivot, roll=0.0, pitch=0.0, shift=(0.0, 0.0, 0.0)):
    """Leans the finished car over on its flat tires."""
    R, pv, sh = _rot(0.0, pitch, roll), Vector(pivot), Vector(shift)
    w_deform(objs, lambda p: R @ (p - pv) + pv + sh)


def w_tree(o):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


def w_ray(tree, p, d):
    """The Godot point and normal where the ray from p along d meets the tree's mesh (or None)."""
    loc, n, _, _ = tree.ray_cast(g2b(Vector(p)), g2b(Vector(d)).normalized())
    return (None, None) if loc is None else (b2g(loc), b2g(n).normalized())


def w_deck_y(c, x, z):
    _, _, _, xc, yc, yt = c.deck(z)
    return yc + (yt - yc) * max(0.0, 1 - (x / xc) ** 2)


def w_tub(base, outline, y0, ytop, mk, place=lambda p: p):
    """An open box seen from inside (an engine bay): walls along the outline [(x, z)], a floor."""
    bm = bmesh.new()
    A = [bm.verts.new(V3(place(Vector((x, ytop(x, z), z))))) for (x, z) in outline]
    B = [bm.verts.new(V3(place(Vector((x, y0, z))))) for (x, z) in outline]
    n = len(outline)
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(B)
    bm.normal_update()
    ctr = Vector((0.0, y0 + 0.2, sum(q[1] for q in outline) / n))
    for f in bm.faces:
        if b2g(f.normal).dot(ctr - b2g(f.calc_center_median())) < 0:
            f.normal_flip()
    return obj_from(base, bm, [mk], sharp=30)


def w_blades(spots, seed, mks=("w_grass", "w_grass2", "w_straw")):
    """Grass: bent, tapering blades. spots: [(x, y, z, height, blades)]."""
    rnd = random.Random(seed)
    bms = {k: bmesh.new() for k in mks}
    for (x, y, z, h, n) in spots:
        for k in range(n):
            a = 2 * math.pi * k / n + rnd.uniform(-0.3, 0.3)
            d, s = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            hh, lean, w = h * rnd.uniform(0.55, 1.1), rnd.uniform(0.12, 0.55), rnd.uniform(0.006, 0.011)
            b = Vector((x, y, z)) + d * rnd.uniform(0.0, 0.03)
            bm = bms[rnd.choice(mks)]
            rows = []
            for t in (0.0, 0.35, 0.7):
                q = b + Vector((0, hh * t * (1 - 0.25 * lean * t), 0)) + d * (hh * lean * t * t)
                ww = w * (1 - 0.55 * t)
                rows.append([bm.verts.new(V3(q + s * ww)), bm.verts.new(V3(q + d * ww * 0.6)), bm.verts.new(V3(q - s * ww))])
            tip = bm.verts.new(V3(b + Vector((0, hh * (1 - 0.25 * lean), 0)) + d * hh * lean))
            for p, q in zip(rows, rows[1:]):
                for i in range(3):
                    bm.faces.new((p[i], p[(i + 1) % 3], q[(i + 1) % 3], q[i]))
            for i in range(3):
                bm.faces.new((rows[-1][i], rows[-1][(i + 1) % 3], tip))
            bm.faces.new(rows[0][::-1])
    for k, bm in bms.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        obj_from("Weeds", bm, [k], sharp=50)


def w_litter(points, seed, mks=("w_leaf", "w_leaf2"), size=0.075):
    """Dead leaves lying on a surface: points [(point, normal)]."""
    rnd = random.Random(seed)
    bms = {k: bmesh.new() for k in mks}
    for (p, n) in points:
        t1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
        a = rnd.uniform(0, 2 * math.pi)
        u = t1 * math.cos(a) + n.cross(t1) * math.sin(a)
        v = n.cross(u)
        L = size * rnd.uniform(0.75, 1.3)
        bm = bms[rnd.choice(mks)]
        rim = [(-0.5, 0.0), (-0.2, 0.3), (0.15, 0.3), (0.5, 0.0), (0.15, -0.3), (-0.2, -0.3)]
        curl = [(0.5 * abs(q) + 0.25 * max(0.0, s)) * L for (s, q) in rim]
        lo = [bm.verts.new(V3(p + n * h + u * s * L + v * q * L)) for (s, q), h in zip(rim, curl)]
        hi = [bm.verts.new(V3(p + n * (h + 0.004) + u * s * L + v * q * L)) for (s, q), h in zip(rim, curl)]
        for i in range(6):
            bm.faces.new((lo[i], lo[(i + 1) % 6], hi[(i + 1) % 6], hi[i]))
        for (i, j, k, l) in ((0, 1, 2, 3), (0, 3, 4, 5)):
            bm.faces.new((hi[i], hi[j], hi[k], hi[l]))
            bm.faces.new((lo[l], lo[k], lo[j], lo[i]))
    for k, bm in bms.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        obj_from("Litter", bm, [k], sharp=20)


def w_star(tree, at_, d, seed, r=0.2, rays=9, mk="w_crack"):
    """A starred crack in a pane: rays and two broken rings lying on the glass. at_: a point in
    front of the glass, d: the direction looking at it."""
    rnd = random.Random(seed)
    c0, n = w_ray(tree, at_, d)
    u = n.cross(Vector((0, 1, 0))).normalized()
    v = u.cross(n)
    v = v if v.y > 0 else -v

    def on(a, q):
        h, _ = w_ray(tree, c0 + (u * math.cos(a) + v * math.sin(a)) * q + n * 0.08, -n)
        return None if h is None else h + n * 0.0005
    an = [2 * math.pi * k / rays + rnd.uniform(-0.22, 0.22) for k in range(rays)]
    for a in an:
        L, pts, q, b = r * rnd.uniform(0.55, 1.25), [], 0.012, a
        while q < L:
            p = on(b, q)
            if p is None:
                break
            pts.append(p)
            q += 0.035
            b += rnd.uniform(-0.09, 0.09)
        if len(pts) > 2:
            sweep_tube("Crack", pts, 0.0034, mk, 4, r1=0.0012)
    for q in (0.045, 0.1):
        for i in range(rays):
            if rnd.random() < 0.22:
                continue
            a, b = an[i], an[(i + 1) % rays] + (2 * math.pi if i == rays - 1 else 0)
            pts = [p for p in (on(a, q * rnd.uniform(0.9, 1.1)), on((a + b) / 2, q * 0.93), on(b, q)) if p is not None]
            if len(pts) == 3:
                sweep_tube("Crack", pts, 0.0024, mk, 4)


def w_curve(pts, n=4):
    """A smooth curve through the points (n steps between two of them): hoses, cables, stems."""
    q = [Vector(p) for p in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [q[-2]]


def w_bench(x0, x1, yf, z, mk, back=0.5, lean=12, seam="w_dark"):
    """A bench seat with sewn channels: cushion and leaning back, front edge at z."""
    rb("SeatCushion", x0, x1, yf + 0.06, yf + 0.24, z, z + 0.5, 0.05, mk)
    n = int((x1 - x0) / 0.15)
    xs = [x0 + (x1 - x0) * k / n for k in range(1, n)]
    for x in xs:
        rb("Seam", x - 0.005, x + 0.005, yf + 0.22, yf + 0.2465, z + 0.06, z + 0.44, 0.0, seam)
    at((0.0, yf + 0.2, z + 0.5), pitch=lean)
    rb("SeatBack", x0, x1, 0.0, back, -0.05, 0.07, 0.045, mk)
    for x in xs:
        rb("Seam", x - 0.005, x + 0.005, 0.05, back - 0.05, -0.0565, -0.03, 0.0, seam)
    at()


def w_lighten(o, inner, deg_in=15.0, deg_out=1.8, keep=None):
    """Merges gently curved runs of one paint, most of all on the inside of a shell. keep(point): where
    the inside stays as it is (under a deep dent a flat inner skin would poke out)."""
    ii = [m.name[3:] for m in o.data.materials].index(inner)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for (deg, ins) in ((deg_in, True), (deg_out, False)):
        fs = [f for f in bm.faces if (f.material_index == ii) == ins and not (ins and keep and keep(b2g(f.calc_center_median())))]
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(deg), use_dissolve_boundaries=False, verts=list(dict.fromkeys(v for f in fs for v in f.verts)),
                                 edges=list(dict.fromkeys(e for f in fs for e in f.edges)), delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(50.0))


def w_smooth(loop, n):
    """A closed loop of points with its little kinks ironed out."""
    for _ in range(n):
        loop = [(loop[i - 1] + p * 2 + loop[(i + 1) % len(loop)]) / 4 for i, p in enumerate(loop)]
    return loop


def w_loop_tube(base, path, nrm, r, mk, sides=5):
    """A closed tube with one flat side always turned out along the skin's normal nrm(point): it stands
    clear of the skin and the glass, and never pinches where the path runs upright."""
    m = len(path)
    bm = bmesh.new()
    R = []
    for k, p in enumerate(path):
        t = (path[(k + 1) % m] - path[k - 1]).normalized()
        n = -nrm(p)
        u = (n - t * n.dot(t)).normalized()
        v = t.cross(u)
        R.append([bm.verts.new(V3(p + (u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides)) * r)) for i in range(sides)])
    for a, b in zip(R, R[1:] + R[:1]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], 50)


def w_trim(base, bm, r, mk, sides=5, iron=0):
    """A bead round an opening: trim_loop, but straight runs keep only a few points."""
    from mathutils.kdtree import KDTree
    bm.normal_update()
    vs = list(bm.verts)
    kd = KDTree(len(vs))
    for i, v in enumerate(vs):
        kd.insert(v.co, i)
    kd.balance()
    nrm = lambda p: b2g(vs[kd.find(g2b(p))[1]].normal)
    for lp in loops(bm):
        pts = []
        for p in lp:
            if not pts or (p - pts[-1]).length > 0.018:
                pts.append(p)
        pts = w_smooth(pts, iron)
        keep, n = [], len(pts)
        for i, p in enumerate(pts):
            t = (p - pts[i - 1]).normalized().dot((pts[(i + 1) % n] - p).normalized())
            if t < 0.9985 or not keep or (p - keep[-1]).length > 0.15:
                keep.append(p)
        w_loop_tube(base, keep, nrm, r, mk, sides)


def w_cinder(x, z, yaw, y=0.0, mk="w_block"):
    """A cinder block on its side, the two cells showing at its ends: 40 x 20 x 20 cm."""
    at((x, y, z), yaw=yaw)
    holes = [rrect(a, a + 0.145, 0.03, 0.165, 0.02, n=3) for a in (-0.165, 0.02)]
    plate("Cinder", rrect(-0.2, 0.2, 0.0, 0.195, 0.008, n=2), holes, lambda u, v, w: (u, v, w), -0.1, 0.1, mk)
    at()


def w_drum(x, y, z, sx, r=0.135, mk="rust", studs=5):
    """A brake drum with its studs, where a wheel is gone; its face at x * sx."""
    prof = ((-0.11, r - 0.03), (-0.11, r), (-0.085, r + 0.006), (-0.075, r - 0.002), (-0.02, r - 0.002), (-0.012, r - 0.01), (0.0, r - 0.022),
            (0.002, 0.06), (0.02, 0.052), (0.024, 0.03), (0.03, 0.026), (0.032, 0.0))
    revolve("BrakeDrum", [(sx * h, q) for (h, q) in prof], (sx * x, y, z), "x", mk, 26)
    for k in range(studs):
        a = 2 * math.pi * k / studs + 0.3
        p = Vector((sx * (x - 0.006), y + 0.083 * math.sin(a), z + 0.083 * math.cos(a)))
        tb("Stud", tuple(p), tuple(p + Vector((sx * 0.034, 0, 0))), 0.0065, "frame_hi", 8)


def w_round_lamp(ctr, r, s=-1, lens="lens_clear", ring="chrome", state="whole", rib=None):
    """A round lamp facing s * z: a rolled bezel and the lens (whole), or an empty reflector with
    its bulb and a few teeth of glass (smashed)."""
    x, y, z = ctr
    B = lambda h, q: (-s * h, q)   # h > 0: into the car
    hoop("LampBezel", [B(0.03, r + 0.014), B(-0.004, r + 0.014), B(-0.012, r + 0.008), B(-0.013, r + 0.001), B(-0.006, r - 0.004), B(0.03, r - 0.006)], ctr, "z", ring, 26)
    if state == "whole":
        prof = [B(0.028, r - 0.003), B(0.004, r - 0.003), B(-0.006, r * 0.8), B(-0.013, r * 0.5), B(-0.016, r * 0.2), B(-0.0165, 0.0)]
        revolve("RoundLens", prof, ctr, "z", lens, 22)
        if rib:
            dome = lambda q: -0.0165 + 0.0205 * (q / r) ** 2
            for k in range(-3, 4):
                u = k * r * 0.24
                H = math.sqrt(max(0.0, (r * 0.86) ** 2 - u * u))
                pts = [(x + u, y + H * t, z - s * (dome(math.hypot(u, H * t)) - 0.0005)) for t in (-1, -0.5, 0, 0.5, 1)]
                sweep_tube("LensRib", pts, 0.0032, rib, 4)
        return
    hoop("LampBowl", [B(0.026, r - 0.004), B(0.012, r - 0.008), B(0.026, r * 0.78), B(0.04, r * 0.5), B(0.046, r * 0.2), B(0.056, r * 0.2), B(0.05, r * 0.6), B(0.036, r * 0.86)], ctr, "z", "steel", 28)
    revolve("LampBack", [B(0.043, r * 0.24), B(0.06, r * 0.24), B(0.062, 0.0)], ctr, "z", "liner", 16)
    revolve("Bulb", [B(0.05, 0.0), B(0.05, 0.007), B(0.026, 0.008), B(0.018, 0.011), B(0.008, 0.009), B(0.004, 0.0)], ctr, "z", "w_crack", 12)
    for (a0, a1, d) in ((200, 248, 0.5), (262, 300, 0.68), (20, 52, 0.62)):
        rim = [(x + (r - 0.004) * math.cos(math.radians(a0 + (a1 - a0) * k / 4)), y + (r - 0.004) * math.sin(math.radians(a0 + (a1 - a0) * k / 4))) for k in range(5)]
        am = math.radians((a0 + a1) / 2 + 6)
        slab("LampShard", rim + [(x + r * d * math.cos(am), y + r * d * math.sin(am))], lambda u, v, w: (u, v, z - s * w), 0.002, 0.008, lens)


# ---- the car ----------------------------------------------------------------------------------------
def car_wreck():
    c = W
    panes = w_body(c)
    w_hood(c, panes.pop("Hood"))
    w_windows(c, panes)
    w_face(c)
    w_tail(c)
    w_sides(c)
    w_bay(c)
    w_inside(c)
    for s in (-1, 1):
        for zc in (-AXZ, AXZ):
            arch_liner(c, zc, s)
    floor_pan(c)
    sweep_tube("Exhaust", [(-0.45, 0.25, 0.9), (-0.45, 0.25, 1.7), (-0.46, 0.2, 2.1)], 0.026, "rust", 12)   # sagging
    w_settle(w_meshes(), (0.885, 0.0, 0.0), roll=2.1, shift=(0.018, 0.0, 0.0))
    # wheels: both left tires flat, the right front still up, the right rear gone
    car_wheel(0.885, -AXZ, -1, style="bare", flat=0.065, white="w_white", yaw=7)
    car_wheel(0.885, AXZ, -1, style="steel", paint="w_rim", flat=0.065, white="w_white")
    car_wheel(0.885, -AXZ, 1, style="disc", white="w_white", yaw=7)
    w_drum(0.8, 0.342, AXZ, 1)
    w_cinder(0.72, AXZ + 0.01, 96)
    bx("Shim", (0.73, 0.2025, AXZ), (0.1, 0.0125, 0.06), "pallet", yaw=12, r=0.004)
    w_ground()
    hull_contract()


def w_body(c):
    ws = [(-0.69, -0.745), (0.69, -0.745), (0.57, -0.34), (-0.57, -0.34)]
    bl = [(-0.585, 0.69), (0.585, 0.69), (0.7, 0.965), (-0.7, 0.965)]
    side = lambda q, n: abs(n.x) > 0.35
    trunk = [(-0.73, 1.1), (0.73, 1.1), (0.72, 2.3), (-0.72, 2.3)]

    def rot(zc, yc, rz, ry, s, o):   # rust eaten right through
        return lambda p: (math.hypot((p.z - zc) / rz, (p.y - yc) / ry) - 1 + 0.55 * N3(p, 9, o)) * min(rz, ry) if p.x * s > 0.5 else 1.0
    glass = {
        "Windshield": lambda p: sd_poly(p.x, p.z, ws, 0.04) if p.y > 0.6 else 1.0,
        "Backlight": lambda p: sd_poly(p.x, p.z, bl, 0.04) if p.y > 0.6 else 1.0,
        "Hood": lambda p: sd_poly(p.x, p.z, W_HOOD, 0.03) if p.y > 0.7 else 1.0,
        "RotA": rot(-0.86, 0.4, 0.1, 0.045, 1, 3), "RotB": rot(0.86, 0.395, 0.075, 0.05, -1, 8), "RotC": rot(-0.35, 0.36, 0.13, 0.03, -1, 5),
    }
    for (n, w) in (("WinF", W_WF), ("WinR", W_WR)):
        for s in (-1, 1):
            glass[n + "LR"[s > 0]] = lambda p, w=w, s=s: sd_poly(p.z, p.y, w, 0.035) if p.x * s > 0.4 else 1.0
    gaps = [(lambda p: sd_poly(p.z, p.y, W_DOORS, 0.015), side),
            (lambda p: p.z - 0.222, lambda q, n: abs(n.x) > 0.35 and 0.335 < q.y < 1.385 and 0.08 < q.z < 0.36),
            (lambda p: sd_poly(p.x, p.z, trunk, 0.02), lambda q, n: n.y > 0.45 and q.z > 1.0 and q.y < 1.03)]
    dents = [((0.92, 0.52, -1.9), 0.17, 0.03), ((-0.92, 0.58, 0.5), 0.34, 0.03), ((0.3, 0.93, 1.6), 0.4, 0.022), ((-0.2, 1.46, 0.22), 0.36, 0.02), ((0.92, 0.6, -0.2), 0.25, 0.022)]
    rear = [w_circle(s * x, 0.7, 0.072) for s in (-1, 1) for x in W_TAILS]
    body, panes, backs = car_skin(c, front=[W_FACE], rear=rear, glass=glass, gaps=gaps, dents=dents, paint="w_paint", inner="w_inner")
    panel_backs(backs, c.warp)
    for n in ("RotA", "RotB", "RotC"):
        panes.pop(n).free()
    every = ["w_paint", "w_fade", "w_fade2"]
    extra = [("w_roof", lambda p, n: min(p.y - 0.975 - 0.012 * max(0.0, p.z), 0.5), every),
             ("w_door", lambda p, n: -sd_poly(p.z, p.y, W_DF, 0.008) if p.x > 0.4 else -1.0, every + ["w_roof"])]
    drips = [("r", -0.42, 0.945, 0.36, 0.024), ("r", 0.55, 0.945, 0.3, 0.02), ("l", 0.4, 0.945, 0.4, 0.028), ("l", -0.5, 0.945, 0.22, 0.018), ("l", -1.75, 0.72, 0.28, 0.022),
             ("b", 0.2, 0.86, 0.3, 0.02), ("b", -0.62, 0.62, 0.2, 0.02), ("f", -0.2, 0.56, 0.16, 0.02), ("f", 0.55, 0.56, 0.18, 0.026), ("l", 0.62, 1.4, 0.3, 0.018), ("r", 0.25, 1.4, 0.18, 0.016)]
    wear(body, "w_paint", fade=("w_fade", "w_fade2"), seed=21, sill=0.385, lips=[(-AXZ, 1.5), (AXZ, 1.3)], drips=drips, peel=0.4, c=c, extra=extra)
    w_lighten(body, "w_inner", 5.0, 1.0, keep=lambda p: True)
    return panes


def w_hood(c, bm):
    """The sprung hood: up a hand's width at the nose and a little askew, its pressed frame under it."""
    hz = -0.9
    hy = w_deck_y(c, 0.0, hz)
    o = obj_from("Hood", bm, ["w_paint", "w_inner", "w_inner"], sharp=50)
    thicken(o, 0.014)
    densify(o, 0.04)
    wear(o, "w_paint", fade=("w_fade", "w_fade2"), seed=33, sill=-1.0, peel=0.36, top=0.2, c=c)
    under = lambda u, v, w: tuple(c.warp((u, w_deck_y(c, u, v) - 0.012 - w, v)))
    holes = [rrect(a, b, u, v, 0.05) for (a, b) in ((-0.64, -0.06), (0.06, 0.64)) for (u, v) in ((-1.88, -1.49), (-1.41, -1.02))]
    y = w_deck_y(c, 0, -1.93)
    parts = [o, plate("HoodFrame", rrect(-0.69, 0.69, -1.94, -0.96, 0.05), holes, under, 0.0, 0.026, "w_inner"),
             tb("HoodCatch", (0.0, y - 0.03, -1.9), (0.0, y - 0.1, -1.895), 0.012, "w_iron", 8)]
    R = _rot(0.0, 8.0, -1.6)
    pv = Vector((0.0, hy, hz + 0.01))
    w_deform(parts, lambda p: R @ (p - pv) + pv + Vector((0.0, 0.004, 0.0)))


def w_windows(c, panes):
    trees = {}
    for name, bm in panes.items():
        w_trim("GlassTrim", bm, 0.0085, "chrome" if name in ("Windshield", "Backlight") else "gasket")
        if name == "WinFL":   # wound half down
            bm.free()
            pts = [(-0.58, 0.95), (0.2, 0.95), (0.2, 1.115), (-0.425, 1.125)]
            slab("WinHalf", pts, lambda u, v, w: (-(c.cabin(v, u) - 0.0215 - w), v, u), 0.0, 0.005, "glass")
            continue
        card = name == "WinRR"
        o = pane_obj(name, bm, "w_card" if card else "glass", drop=0.0062)
        if card:
            densify(o, 0.05)
            paint_rules(o, [("stain", lambda p, n: 1.02 + 0.07 * N3(p, 4, 2) - p.y, ["w_card"])])
        else:
            glass_paint(o, seed=len(name) + 3, y0=0.94, slope=0.8, off={"Windshield": -0.35, "Backlight": 0.25}.get(name, 0.1))
        trees[name] = w_tree(o)
    w_star(trees["Windshield"], (0.3, 1.5, -1.2), (0.0, -0.42, 0.62), 5, r=0.24, rays=11)
    for (a, b) in (((0.262, 1.2), (0.40, 1.362)), ((0.43, 1.362), (0.66, 1.2)), ((0.262, 1.09), (0.36, 0.968)), ((0.59, 0.97), (0.725, 1.09))):   # tape over the corners
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        m = Vector((-d.y, d.x)) * 0.024
        slab("Tape", [tuple(p) for p in (a - m, b - m, b + m, a + m)], lambda u, v, w: (c.cabin(v, u) + w, v, u), -0.02, 0.0135, "w_tape")


def w_face(c):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z0 + w)))
    slab("FaceBox", offset2d(W_FACE, -0.012), W_, 0.075, 0.1, "liner")
    frame_ring("FaceFrame", W_FACE, W_, -0.012, 0.055, 0.012, "chrome", grip=0.007)
    for k in range(6):   # the grille: thin bars between the lamps, two of them bent down
        y = 0.588 + 0.0308 * k
        bend = {2: -0.02, 3: -0.034}.get(k, 0.0)
        xs = [-0.28 + 0.56 * i / 16 for i in range(17)]
        sag = lambda x: bend * math.exp(-((x + 0.1) / 0.06) ** 2)
        rings = [[W_(x, y + sag(x) + dy, 0.02 + dz + 0.35 * abs(sag(x))) for (dz, dy) in ((0.0, -0.004), (0.0, 0.004), (0.03, 0.004), (0.03, -0.004))] for x in xs]
        loft_rings("GrilleBar", rings, "chrome", sharp=35)
    for x in (-0.283, -0.14, 0.14, 0.283):
        a, b = W_(x, 0.57, 0.036)[2], W_(x, 0.76, 0.06)[2]
        rb("GrillePost", x - 0.006, x + 0.006, 0.568, 0.762, min(a, b) - 0.006, max(a, b), 0.0, "w_iron")
    for s in (-1, 1):   # the lamps stand in a pressed plate
        holes = [w_circle(s * x, 0.665, r, 14) for (x, r) in ((0.668, 0.077), (0.49, 0.077), (0.345, 0.043))]
        plate("LampPlate", rrect(*sorted((s * 0.29, s * 0.765)), 0.565, 0.765, 0.095, n=8), holes, W_, 0.034, 0.046, "w_dark")
        for (x, r) in ((0.668, 0.075), (0.49, 0.075)):
            p = W_(s * x, 0.665, 0.018)
            if s > 0 and x > 0.6:
                hoop("LampRim", [(0.01, r + 0.01), (0.01, r - 0.004), (0.05, r - 0.012), (0.052, r + 0.004)], p, "z", "rust", 28)
                w_hung_lamp(p)
                continue
            w_round_lamp(p, r, state="smashed" if s > 0 else "whole", rib="reflector")
        w_round_lamp(W_(s * 0.345, 0.665, 0.02), 0.042, lens="hazard" if s < 0 else "lens_amber")
    star = lambda a, b: [((a if k % 2 else b) * math.sin(math.pi * k / 5), 0.797 - (a if k % 2 else b) * math.cos(math.pi * k / 5)) for k in range(10)]
    revolve("NoseBadge", [(0.012, 0.034), (-0.005, 0.034), (-0.009, 0.03), (-0.009, 0.0)], W_(0.0, 0.797, 0.0), "z", "w_paint", 24)
    hoop("NoseRing", [(0.01, 0.041), (-0.009, 0.041), (-0.013, 0.037), (-0.009, 0.033), (0.01, 0.033)], W_(0.0, 0.797, 0.0), "z", "chrome", 24)
    slab("NoseStar", star(0.028, 0.012)[::-1], W_, -0.004, -0.016, "chrome")
    for k, ch in enumerate("STARLING"):
        if k != 5:   # one letter fell off; seen from the front, +x is on the left
            x = 0.31 - 0.62 * k / 7
            text_mesh("NoseLetter", ch, 0.03, lambda u, v, w: W_(x - u, 0.528 + v, -w), 0.007, "chrome")
    w_bumper(c, -1)


def w_hung_lamp(p):
    """One headlamp out of its hole, down on the bumper at the end of its wires."""
    r = 0.07
    at((p[0] + 0.03, 0.583, p[2] - 0.062), yaw=-14, pitch=-38, roll=20)
    revolve("HungLens", [(0.006, r), (-0.004, r - 0.002), (-0.013, r * 0.8), (-0.02, r * 0.45), (-0.023, 0.0)], (0, 0, 0), "z", "lens_clear", 28)
    revolve("HungBowl", [(0.0, r - 0.003), (0.006, r + 0.004), (0.014, r + 0.004), (0.03, r * 0.8), (0.052, r * 0.4), (0.066, r * 0.3), (0.07, 0.0)], (0, 0, 0), "z", "steel", 28)
    for k in range(-2, 3):
        u = k * r * 0.32
        H = math.sqrt((r * 0.8) ** 2 - u * u)
        sweep_tube("LensRib", [(u, H * t, -0.0225 + 0.019 * (u * u + H * H * t * t) / (r * r)) for t in (-1, -0.5, 0, 0.5, 1)], 0.0032, "reflector", 4)
    back = [Vector(P((dx, 0.01, 0.066))) for dx in (-0.012, 0.012)]
    at()
    for (b, dx) in zip(back, (-0.012, 0.014)):
        e = Vector((p[0] + dx, p[1] + 0.02, p[2] + 0.07))
        m1, m2 = b + Vector((dx * 1.5, 0.03, 0.02)), e + Vector((dx, 0.0, -0.06))
        sweep_tube("LampWire", [tuple(b * (1 - t) ** 3 + m1 * 3 * t * (1 - t) ** 2 + m2 * 3 * t * t * (1 - t) + e * t ** 3) for t in [k / 8 for k in range(9)]], 0.0045, "w_wire" if dx < 0 else "red_dk", 6)


W_BSEC = [(-0.028, 0.385), (0.012, 0.383), (0.034, 0.392), (0.05, 0.412), (0.056, 0.44), (0.05, 0.47), (0.034, 0.492), (0.012, 0.503), (-0.028, 0.505),
          (-0.028, 0.49), (0.008, 0.485), (0.024, 0.47), (0.034, 0.44), (0.024, 0.412), (0.008, 0.4), (-0.028, 0.4)]   # a hollow pressed blade


def w_bumper(c, s):
    """A slim pressed blade with two bumperettes. The rear one hangs: its left end is on the ground."""
    path = bar_path(0.885, s * 2.14, -s * 0.33, 0.13, n=9)
    pv = Vector((0.6, 0.47, 2.12)) if s > 0 else Vector((0.0, 0.0, 0.0))
    lay = lambda p: Vector((p[0], p[1] + (0.0 if s < 0 else 0.03), p[2] - s * 0.055 * (p[0] / 0.9) ** 2)) - pv
    if s > 0:
        at(tuple(pv), yaw=-1.2, roll=13.2)
    o = wrap_bar("Bumper", path, [(-o_, y) for (o_, y) in W_BSEC], "chrome", place=lay)   # wrap_bar's "out" points inwards on bar_path
    rusty(o, "chrome", 40 + s, level=0.3 if s < 0 else 0.12, low=0.4 if s < 0 else None, k=3.0)
    for x in (-0.3, 0.3):
        q = lay((x, 0.0, s * 2.14))
        rb("Bumperette", q[0] - 0.026, q[0] + 0.026, q[1] + 0.365, q[1] + 0.545, *sorted((q[2] + s * 0.02, q[2] + s * 0.078)), 0.024, "chrome")
    at()
    if s < 0:
        for x in (-0.42, 0.42):
            rb("BumperIron", x - 0.028, x + 0.028, 0.415, 0.465, -2.12, -1.8, 0.008, "w_iron")
    else:
        rb("BumperIron", 0.44, 0.5, 0.44, 0.49, 1.8, 2.1, 0.008, "w_iron")
        sweep_tube("BumperIronBent", [(-0.45, 0.46, 1.82), (-0.45, 0.455, 1.98), (-0.452, 0.43, 2.06), (-0.458, 0.385, 2.1)], 0.02, "rust", 8)


def w_tail(c):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z1 - w)))
    for s in (-1, 1):
        for k, x in enumerate(W_TAILS):
            p = W_(s * x, 0.7, 0.0)
            dead, live = s < 0 and k == 0, s > 0 and k == 1
            w_round_lamp(p, 0.064, s=1, lens="hazard" if live else "lens_amber" if k == 1 else "lens_red", state="smashed" if dead else "whole")
            if not dead and not live:   # the little chrome boss in the lens
                revolve("LensBoss", [(0.008, 0.014), (0.02, 0.013), (0.024, 0.008), (0.025, 0.0)], p, "z", "chrome", 14)
            revolve("TailBack", [(-0.033, 0.084), (-0.06, 0.084), (-0.075, 0.05), (-0.075, 0.0)], p, "z", "liner", 16)
    xs = [-0.245 + 0.049 * k for k in range(11)]   # a ribbed panel between the lamps
    loft_rings("TailPanel", [[W_(x, y, w) for (w, y) in ((0.008, 0.6), (-0.004, 0.6), (-0.0085, 0.604), (-0.0085, 0.796), (-0.004, 0.8), (0.008, 0.8))] for x in xs], "w_iron", sharp=30)
    for k in range(9):
        y = 0.618 + 0.0205 * k
        rings = [[W_(x, y + dy, w) for (w, dy) in ((-0.005, -0.006), (-0.0165, 0.0), (-0.005, 0.006))] for x in (-0.232, -0.1, 0.0, 0.1, 0.232)]
        loft_rings("TailRib", rings, "chrome", sharp=20)
    ca, sa = math.cos(math.radians(-9)), math.sin(math.radians(-9))   # the plate hangs from one screw
    PL = lambda u, v, w: W_(0.13 + (u - 0.13) * ca - (v - 0.06) * sa, 0.755 + (u - 0.13) * sa + (v - 0.06) * ca, w)
    plate("Plate", rrect(-0.15, 0.15, -0.07, 0.07, 0.015), [], PL, -0.0185, -0.026, "tag")
    text_mesh("PlateInk", "LOT 061", 0.048, lambda u, v, w: PL(u, v, -0.026 - w), 0.0065, "tag_ink")
    tb("PlateScrew", PL(0.13, 0.055, -0.01), PL(0.13, 0.055, -0.0325), 0.007, "chrome", 8)
    text_mesh("Badge", "Starling", 0.05, lambda u, v, w: W_(0.5 + u, 0.822 + v, -w), 0.007, "chrome")
    w_bumper(c, 1)


def w_sides(c):
    sec = [(-0.006, -0.011), (0.006, -0.011), (0.011, -0.004), (0.011, 0.004), (0.006, 0.011), (-0.006, 0.011)]
    for s in (-1, 1):
        for (z0, z1) in ((-1.98, -1.02), (-0.71, 0.212), (0.232, 0.92), (0.955, 1.98)):   # the bright spear along the crease
            if s > 0 and z0 == -0.71:
                continue   # the borrowed door never had one
            n = max(6, int((z1 - z0) / 0.06))
            wrap_side("Spear", c, s, [z0 + (z1 - z0) * k / n for k in range(n + 1)], 0.752, sec, "chrome")
        for z in (0.1, 0.8):
            if s < 0 and z > 0.5:   # gone: two screw holes
                for dz in (-0.05, 0.05):
                    x = c.side(0.825, z + dz)
                    tb("ScrewHole", (s * (x - 0.01), 0.825, z + dz), (s * (x + 0.0035), 0.825, z + dz), 0.007, "w_dark", 8)
                continue
            x = c.side(0.825, z)
            for dz in (-0.052, 0.052):
                rb("HandleFoot", *sorted((s * (x - 0.008), s * (x + 0.022))), 0.815, 0.837, z + dz - 0.012, z + dz + 0.012, 0.0, "chrome")
            sweep_tube("Handle", [(s * (x + 0.012), 0.826, z - 0.062), (s * (x + 0.026), 0.827, z - 0.05), (s * (x + 0.029), 0.827, z), (s * (x + 0.026), 0.827, z + 0.05), (s * (x + 0.012), 0.826, z + 0.066)], 0.009, "chrome", 8)
            revolve("KeyHole", [(-0.004 * s, 0.011), (0.005 * s, 0.011), (0.008 * s, 0.0)], (s * c.side(0.79, z + 0.06), 0.79, z + 0.06), "x", "chrome", 12)
        zs = [-0.58 + 1.44 * k / 18 for k in range(19)]   # the bright strip at the foot of the windows
        rings = [[(s * (c.cabin(0.93 + dy, z) + o_), 0.93 + dy, z) for (o_, dy) in ((-0.006, -0.007), (0.007, -0.007), (0.009, 0.0), (0.007, 0.007), (-0.006, 0.007))] for z in zs]
        loft_rings("BeltStrip", rings, "chrome", sharp=35)
        zs = [-0.2 + 0.76 * k / 12 for k in range(13)]   # the rain gutter over the doors
        rings = [[(s * (c.cabin(1.382, z) + o_), 1.382 + dy, z) for (o_, dy) in ((-0.008, -0.004), (0.012, -0.004), (0.014, 0.006), (0.008, 0.006), (0.006, 0.0), (-0.008, 0.002))] for z in zs]
        loft_rings("Gutter", rings, "chrome", sharp=35)
    x, z = c.side(0.86, -0.6) - 0.045, -0.6   # a round mirror on the driver's door only
    revolve("MirrorFoot", [(-0.012, 0.024), (0.006, 0.022), (0.012, 0.01), (0.013, 0.0)], (-x, 0.885, z), "y", "chrome", 14)
    sweep_tube("MirrorArm", [(-x, 0.886, z), (-x - 0.008, 0.93, z), (-x - 0.03, 0.965, z + 0.005), (-x - 0.05, 0.985, z + 0.01)], 0.0085, "chrome", 8)
    at((-x - 0.052, 1.0, z + 0.015), yaw=10, pitch=14)
    revolve("Mirror", [(-0.045, 0.0), (-0.042, 0.02), (-0.026, 0.042), (0.0, 0.054), (0.012, 0.056), (0.016, 0.052)], (0, 0, 0), "z", "chrome", 24)
    revolve("MirrorGlass", [(0.0, 0.048), (0.0225, 0.048), (0.023, 0.0)], (0, 0, 0), "z", "glass", 24)
    at()
    y = w_deck_y(c, 0.76, -1.0)   # a bent antenna
    tb("AntennaBase", (0.76, y - 0.01, -1.0), (0.76, y + 0.02, -1.0), 0.013, "chrome", 12, r1=0.008)
    sweep_tube("Antenna", [(0.76, y + 0.01, -1.0), (0.762, y + 0.2, -0.97), (0.765, y + 0.3, -0.955), (0.79, y + 0.34, -0.99), (0.83, y + 0.35, -1.06)], 0.004, "steel", 6)
    for (x0, up) in ((-0.48, False), (0.1, True)):   # wipers: one at rest, one sticking up
        a = Vector((x0, 0.955, -0.775))
        b = Vector((x0 + 0.24, 1.235, -0.5)) if up else Vector((x0 + 0.42, 0.975, -0.742))
        pts = [a.lerp(b, k / 6) + Vector((0, 0.012, -0.012)) for k in range(7)]
        sweep_tube("WiperArm", pts, 0.006, "steel", 6)
        sweep_tube("WiperBlade", [pts[2] + Vector((0, 0.008, -0.01)), pts[4] + Vector((0, 0.009, -0.011)), pts[6] + Vector((0, 0.006, -0.008)) + (b - a) * 0.12], 0.006, "w_wire", 6)
        revolve("WiperPivot", [(-0.03, 0.017), (0.016, 0.017), (0.024, 0.01), (0.026, 0.0)], tuple(a), "y", "chrome", 12)


def w_bay(c):
    """The engine bay under the sprung hood."""
    w_tub("Bay", rrect(-0.765, 0.765, -2.0, -0.87, 0.05), 0.4, lambda x, z: w_deck_y(c, x, z) - 0.022, "oil", place=c.warp)
    rb("Firewall", -0.7, 0.7, 0.42, 0.84, -0.9, -0.87, 0.01, "w_inner")
    rb("Radiator", -0.3, 0.3, 0.42, 0.72, -1.9, -1.84, 0.01, "w_dark")   # radiator, tank, hose, fan
    for k in range(14):
        x = -0.28 + 0.56 * k / 13
        rb("RadFin", x - 0.004, x + 0.004, 0.44, 0.7, -1.842, -1.826, 0.0, "w_iron")
    rb("RadTank", -0.31, 0.31, 0.71, 0.775, -1.905, -1.83, 0.02, "copper")
    revolve("RadCap", [(-0.01, 0.03), (0.016, 0.03), (0.024, 0.022), (0.026, 0.0)], (0.12, 0.775, -1.868), "y", "chrome", 16)
    revolve("FanHub", [(-0.06, 0.05), (0.0, 0.05), (0.02, 0.03), (0.02, 0.0)], (0.0, 0.6, -1.74), "z", "steel", 16)
    for k in range(5):
        a = math.radians(72 * k + 8)
        bx("FanBlade", (0.11 * math.cos(a), 0.6 + 0.11 * math.sin(a), -1.755), (0.075, 0.034, 0.004), "stain", roll=72 * k + 8, r=0.004)
    rb("EngineBlock", -0.2, 0.2, 0.4, 0.64, -1.7, -1.08, 0.03, "w_engine")   # orange once
    for s in (-1, 1):
        at((s * 0.19, 0.69, -1.39), roll=-s * 38)
        rb("Head", -0.075, 0.075, -0.08, 0.02, -0.27, 0.27, 0.015, "w_engine")
        rb("ValveCover", -0.06, 0.06, 0.012, 0.072, -0.255, 0.255, 0.025, "chrome")
        for k in range(4):
            rb("CoverRib", -0.04, 0.04, 0.066, 0.08, -0.2 + 0.125 * k, -0.18 + 0.125 * k, 0.0, "steel")
        at()
        for k in range(4):
            z = -1.6 + 0.14 * k
            sweep_tube("Plug", w_curve([(s * 0.3, 0.66, z), (s * 0.34, 0.69, z), (s * 0.31, 0.76, z + 0.01), (s * 0.16, 0.785, z + 0.02), (s * 0.06, 0.74, -1.12)], 3), 0.007, "w_wire", 5)
    rb("Intake", -0.1, 0.1, 0.63, 0.73, -1.62, -1.1, 0.02, "steel")
    revolve("Carb", [(0.0, 0.06), (0.06, 0.06)], (0.0, 0.715, -1.42), "y", "steel", 16)
    revolve("AirCleaner", [(0.0, 0.1), (0.004, 0.16), (0.02, 0.168), (0.05, 0.168), (0.062, 0.16), (0.066, 0.1), (0.062, 0.03), (0.074, 0.016), (0.074, 0.0)], (0.0, 0.765, -1.42), "y", "stain", 32)
    sweep_tube("Hose", w_curve([(0.1, 0.74, -1.84), (0.1, 0.745, -1.76), (0.07, 0.735, -1.66), (0.05, 0.7, -1.6)], 3), 0.026, "w_wire", 12)
    rb("Battery", 0.42, 0.62, 0.6, 0.775, -1.8, -1.6, 0.012, "w_dark")
    rb("BatteryTray", 0.38, 0.78, 0.56, 0.602, -1.84, -1.56, 0.008, "rust")
    for (x, mk) in ((0.465, "red_dk"), (0.575, "steel")):
        tb("BatteryPost", (x, 0.77, -1.75), (x, 0.8, -1.75), 0.014, mk, 10)
        sweep_tube("BatteryCable", w_curve([(x, 0.792, -1.75), (x - 0.05, 0.8, -1.72), (x - 0.12, 0.74, -1.62), (x - 0.28, 0.62, -1.52)], 3), 0.009, "red_dk" if mk == "red_dk" else "w_wire", 6)
    rb("WasherTank", -0.78, -0.58, 0.5, 0.77, -1.82, -1.66, 0.03, "stone_dk")
    drum("Booster", (-0.42, 0.74, -0.98), (-0.42, 0.74, -0.9), 0.09, "stain", n=20, dome=0.2)
    rb("MasterCyl", -0.45, -0.39, 0.715, 0.79, -1.13, -1.0, 0.015, "steel")


def w_inside(c):
    rb("Floor", -0.8, 0.8, 0.33, 0.36, -0.72, 0.95, 0.01, "w_dark")
    for s in (-1, 1):   # door trims: also what shows through the rusted sills
        rings = [[(s * (c.side(y, z) - d), y, z) for (d, y) in ((0.03, 0.34), (0.03, 0.62), (0.045, 0.89), (0.075, 0.89), (0.06, 0.62), (0.06, 0.34))] for z in [-0.93 + 1.86 * k / 12 for k in range(13)]]
        o = loft_rings("DoorTrim", rings, "w_inner")
        paint_rules(o, [("w_dark", lambda p, n: n.x * p.x, ["w_inner"])])
        x = c.side(0.66, -0.25) - 0.06
        rb("ArmRest", *sorted((s * x, s * (x - 0.06))), 0.64, 0.69, -0.35, 0.05, 0.02, "w_seat")
        tb("Winder", (s * (x + 0.01), 0.75, -0.3), (s * (x - 0.02), 0.75, -0.3), 0.012, "chrome", 8)
        tb("WinderArm", (s * (x - 0.018), 0.75, -0.3), (s * (x - 0.024), 0.79, -0.36), 0.007, "chrome", 6)
    w_bench(-0.74, 0.74, 0.33, -0.4, "w_seat")
    w_bench(-0.72, 0.72, 0.33, 0.3, "w_seat", back=0.48)
    rb("Shelf", -0.78, 0.78, 0.84, 0.865, 0.84, 1.0, 0.008, "w_inner")
    rb("Dash", -0.8, 0.8, 0.7, 0.9, -0.82, -0.6, 0.06, "w_inner")
    rb("DashPanel", -0.56, -0.2, 0.75, 0.85, -0.605, -0.588, 0.008, "chrome")
    for x in (-0.46, -0.3):
        revolve("Dial", [(0.0075, 0.038), (0.022, 0.038), (0.026, 0.0)], (x, 0.8, -0.6), "z", "w_dark", 20)
    steering(-0.38, 0.9, -0.5, r=0.17, mk="w_roof")


def w_ground():
    w_blades([(-0.62, 0, -1.02, 0.2, 9), (0.5, 0, 1.16, 0.24, 10), (0.82, 0, 1.12, 0.3, 11), (0.84, 0, 1.68, 0.2, 9), (-0.88, 0, 0.2, 0.17, 8), (-0.83, 0, 0.5, 0.25, 9), (0.86, 0, -0.5, 0.16, 8),
              (-0.45, 0, -2.0, 0.2, 9), (0.3, 0, 2.02, 0.22, 9), (0.8, 0, -0.95, 0.22, 8)], 6)
    rnd = random.Random(9)
    up = Vector((0, 1, 0))
    pts = [(Vector((rnd.uniform(-0.9, 0.9), 0.002, rnd.choice((-1, 1)) * rnd.uniform(1.85, 2.1))), up) for _ in range(12)]
    pts += [(Vector((s * rnd.uniform(0.84, 0.93), 0.002, rnd.uniform(-0.9, 1.0))), up) for s in (-1, 1) for _ in range(5)]
    w_litter(pts, 10)
