# car_b: the blue family wagon, a long-roofed 1970s people hauler that never got to the lake. Own
# face: round lamps stacked two by two in tall bezels, a wide barred grille split by a chrome prow.
# Faded wood-look panels in a bright frame down its sides and across the tailgate, tall tail lamps
# wrapped round the corners, turbine wheel covers. One cargo window is smashed (a teddy bear and a
# flat beach ball still wait behind it), a lamp hangs by its wires, the front bumper droops, one
# tire is down and the left rear is the yellow temporary spare; a split suitcase rides the rack.
COLORS.update(roles({"b_paint": "trim_navy", "b_fade": "denim", "b_fade2": "glass_paint", "b_inner": "navy", "b_seat": "trim_navy",
                     "b_wood": "wood_dk", "b_wood_lt": "wood", "b_wood_dk": "soil", "b_glue": "concrete_dk", "b_vinyl": "stone_dk",
                     "b_trim": "steel", "b_rim": "steel_dk", "b_rim_dk": "gunmetal", "b_white": "stone_dk", "b_spare": "brass",
                     "b_case": "maroon", "b_leather": "wood_dk", "b_brass": "brass", "b_roll": "green_deep", "b_roll_in": "wall_mustard",
                     "b_strap": "copper", "b_shirt": "trim_white", "b_shirt2": "orange", "b_shirt3": "teal",
                     "b_bear": "caramel", "b_bear_lt": "cardboard", "b_bear_dk": "black", "b_ribbon": "red", "b_cooler": "red_dk", "b_cooler_lid": "stone",
                     "b_ball1": "red", "b_ball2": "white", "b_ball3": "yellow", "b_blanket": "green_dk", "b_blanket2": "stone",
                     "b_leaf1": "caramel", "b_leaf2": "brick", "b_leaf3": "wood", "b_decal": "white", "b_stick": "yellow", "b_ink": "navy",
                     "b_wire": "red_dk", "b_amber": "amber"}))


def b_smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class BCar(Car):
    """The wagon: its tailgate stands straight up to the belt and leans in from there (glean), and
    the hood carries a raised panel down its middle."""
    glean = 0.4

    def warp(s, p):
        x, y, z = p
        if z < 0:
            return Car.warp(s, p)
        w = b_smooth(1.55, 2.05, z)
        a = max(0.0, y - 0.93)
        a = a * a / (a + 0.05) if a else 0.0   # the break at the belt, rounded
        return Vector((x, y, z - w * (s.rear[0] * (x / 0.9) ** 2 + s.glean * a * 1.1)))

    def unwarp(s, p):
        z = p[2]
        for _ in range(3):
            z += p[2] - s.warp((p[0], p[1], z)).z
        return Vector((p[0], p[1], z))

    def bulge(s, x, z):
        return 0.016 * b_smooth(0.385, 0.32, abs(x)) * b_smooth(-0.98, -1.16, z) * b_smooth(-1.94, -1.74, z)

    def topy(s, x, z):
        """Height of the roof or hood at x."""
        _, _, _, xc, yc, yt = s.deck(z)
        return yc + (yt - yc) * (1 - (x / xc) ** 2) + s.bulge(x, z)

    def slope(s, x, z):
        return math.degrees(math.atan2(s.topy(x, z + 0.02) - s.topy(x, z - 0.02), 0.04))

    def section(s, z):
        half = Car.section(s, z)[:33]
        b = half[32][0]
        for x in ((b + 0.46) / 2, 0.46, 0.39, 0.352, 0.315, 0.21, 0.105, 0.0):
            half.append((x, s.topy(x, z)))
        return half + [(-x, y) for (x, y) in reversed(half[:-1])]


B = BCar(
    top=[(-2.1, 0.93), (-0.95, 1.0), (-0.34, 1.44), (0.05, 1.468), (1.9, 1.456), (2.1, 1.442)],
    belt=[(-2.1, 0.9), (-0.9, 0.945), (1.2, 0.965), (2.1, 0.965)],
    hw=[(-2.1, 0.885), (-1.5, 0.905), (0.3, 0.895), (1.5, 0.908), (2.1, 0.885)],
    sill=[(-2.1, 0.34), (-1.85, 0.29), (1.8, 0.29), (2.1, 0.35)],
    crown=0.03, tum=0.24, rc=0.07, rs=0.05, tuck=0.05, yw=0.64, flare=0.018,
    ripples=[(0.832, 0.012, 0.05), (0.44, 0.009, 0.045)], front=(0.06, 0.04), rear=(0.07, 0.0), rnose=0.05, rtail=0.06)

B_WIN = {"WinF": [(-0.575, 1.042), (-0.2, 1.31), (0.143, 1.318), (0.143, 1.042)],
         "WinR": [(0.307, 1.042), (0.307, 1.318), (0.848, 1.318), (0.888, 1.042)],
         "Cargo": [(1.057, 1.042), (1.017, 1.318), (1.788, 1.308), (1.838, 1.042)]}
B_DOORS = [(-0.84, 0.345), (-0.84, 0.9), (-0.23, 1.385), (0.94, 1.385), (0.985, 0.95), (0.965, 0.62), (0.87, 0.345)]
B_WOOD = [(-1.79, 0.46), (-1.79, 0.815), (1.83, 0.845), (1.83, 0.46)]
B_HOOD = [(-0.695, -1.945), (0.695, -1.945), (0.735, -1.005), (-0.735, -1.005)]
B_GATE = [(-0.65, 0.625), (-0.65, 0.96), (-0.565, 1.31), (0.565, 1.31), (0.65, 0.96), (0.65, 0.625)]
B_GWOOD = [(-0.565, 0.67), (-0.565, 0.89), (0.565, 0.89), (0.565, 0.67)]
B_GRILLE = rrect(-0.565, 0.565, 0.585, 0.805, 0.03)
B_LAMPS = {s: rrect(min(s * 0.612, s * 0.79), max(s * 0.612, s * 0.79), 0.556, 0.834, 0.05) for s in (-1, 1)}
B_PEEL = ((0.262, 0.775), (0.66, 0.462))   # the fold of the peeling vinyl, (z, y), left rear door


def b_circ(x, y, r, n=24):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def b_wood_sd(p):
    """Signed distance to the side's wood panel (negative inside), in the car's own unwarped frame."""
    q = B.unwarp(p)
    if abs(q.x) < 0.5:
        return 1.0
    return max(sd_poly(q.z, q.y, B_WOOD, 0.012), 0.444 - min(math.hypot(q.z - a, q.y - AXY) for a in (-AXZ, AXZ)))


def b_gwood_sd(p):
    return sd_poly(p.x, p.y, B_GWOOD, 0.03) if p.z > 1.9 else 1.0


def b_peel_sd(p):
    (za, ya), (zb, yb) = B_PEEL
    n = Vector((yb - ya, -(zb - za))).normalized()   # towards the loose corner
    return max(-((p.z - za) * n.x + (p.y - ya) * n.y) + 0.004 * math.sin(p.y * 60), p.z - 0.8, 0.231 - p.z)


def b_outer(o, cand=lambda p: True):
    """A copy of the painted outer skin, to cut things out of that lie on it."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index or not cand(b2g(f.calc_center_median()))], context="FACES")
    return bm


def b_strip(base, src, f, g, mk, out=0.007, t=0.009, keep=lambda p: True, refine=0.0):
    """The band |f| < g of the skin src, lifted by out and t thick: a molding that follows every
    curve, arch and seam of what it sits on."""
    bm = src.copy()
    for _ in range(2 if refine else 0):
        near = [e for e in bm.edges if e.calc_length() > refine and min(abs(f(b2g(v.co))) for v in e.verts) < 0.8 * refine]
        bmesh.ops.subdivide_edges(bm, edges=near, cuts=1)
        bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    near = lambda x: min(abs(f(b2g(v.co))) for v in x.verts) < 0.12
    a = cut(bm, lambda p: f(p) - g, near)
    cut(bm, lambda p: f(p) + g, near, pins={v for v, q in a.items() if q == 0.0})

    def on(x):
        m = b2g(x.calc_center_median())
        return abs(f(m)) < g * 1.02 and all(abs(f(b2g(v.co))) < g * 1.3 for v in x.verts) and keep(m)
    bmesh.ops.delete(bm, geom=[x for x in bm.faces if not on(x)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_degenerate(bm, dist=4e-4, edges=bm.edges[:])
    if not bm.faces:
        raise RuntimeError("strip %s is empty" % base)
    bm.normal_update()
    nr = {v: v.normal.copy() for v in bm.verts}
    edge = [tuple(e.verts) for e in bm.edges if e.is_boundary]
    foot = {v: bm.verts.new(v.co - nr[v] * (t - out)) for v in {v for e in edge for v in e}}
    ctr = {e: next(x for x in bm.edges.get(e).link_faces).calc_center_median() for e in edge}
    for v, n in nr.items():
        v.co += n * out
    for e in edge:
        a, b = e
        w = bm.faces.new((a, b, foot[b], foot[a]))
        w.normal_update()
        if w.normal.dot(ctr[e] - w.calc_center_median()) > 0:
            w.normal_flip()
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2.6), use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    return obj_from(base, bm, [mk], sharp=45)


def b_slim(o, deg):
    """Merges what is flat within deg degrees: the detail stays where it shows."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(deg), use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(50.0))
    return o


def b_glass(o, seed, y0, off):
    """Painted glass: two slanted bands of sky with true edges, dust in the lower corners."""
    me = o.data
    for k in ("glass_lt", "dust"):
        me.materials.append(mat(k))
    bm = bmesh.new()
    bm.from_mesh(me)
    every = lambda x: True
    for (at_, w) in ((0.12, 0.045), (0.215, 0.016)):
        f = lambda p: (p.z if flank else p.x) + (p.y - y0) * 0.8 + off - at_
        flank = abs(b2g(max(bm.faces, key=lambda x: x.calc_area()).normal).x) > 0.5
        a = cut(bm, lambda p: f(p) - w, every)
        cut(bm, lambda p: f(p) + w, every, pins={v for v, q in a.items() if q == 0.0})
        for x in bm.faces:
            if abs(f(b2g(x.calc_center_median()))) < w and all(abs(f(b2g(v.co))) < w * 1.01 for v in x.verts):
                x.material_index = 1
    low = lambda x: min(b2g(v.co).y for v in x.verts) < y0 + 0.13
    for _ in range(3):
        es = {e for x in bm.faces if low(x) for e in x.edges if e.calc_length() > 0.04}
        if es:
            bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=1)
            bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    for x in isocut(bm, lambda p, n: y0 + 0.05 + 0.05 * N3(p, 5, seed) - p.y, low):
        x.material_index = 2
    bm.to_mesh(me)
    bm.free()
    return b_slim(o, 1.5 if o.name.startswith("Windshield") else 2.5)


def b_inset(bm, d):
    """Draws a pane's edge in by d under its bead, so it cannot overlap the skin round it."""
    bm.normal_update()
    to = {}
    for v in bm.verts:
        es = [e for e in v.link_edges if e.is_boundary]
        if len(es) == 2:
            t = (es[0].other_vert(v).co - es[1].other_vert(v).co).normalized()
            q = t.cross(v.normal)
            mid = sum((f.calc_center_median() for f in v.link_faces), Vector()) / len(v.link_faces) - v.co
            to[v] = q * (d if q.dot(mid) > 0 else -d)
    for v, q in to.items():
        v.co += q
    return bm


def b_bead(base, bm, r, mk):
    """A bead of trim round an opening: a half round turned by the skin's own normal (so it cannot
    twist at a corner), open where it is bedded, with points only where the outline turns."""
    bm.normal_update()
    nr = {tuple(b2g(v.co)): b2g(v.normal) for v in bm.verts}
    for lp in loops(bm):
        n = len(lp)
        bend = [(lp[i] - lp[i - 4]).angle(lp[(i + 4) % n] - lp[i], 3.0) for i in range(n)]
        i0 = bend.index(min(bend))   # start on a straight
        lp = lp[i0:] + lp[:i0]
        pts = [lp[0]]
        for i in range(1, n):
            d, e = lp[i] - pts[-1], lp[(i + 1) % n] - lp[i]
            if d.length > 0.008 and (d.length > 0.11 or (e.length > 1e-6 and d.angle(e) > math.radians(2.2))):
                pts.append(lp[i])
        if (pts[-1] - pts[0]).length < 0.012:
            pts.pop()
        mid = sum(pts, Vector()) / len(pts)
        b = bmesh.new()
        R = []
        for k, q in enumerate(pts):
            t = (q - pts[k - 1]).normalized() + (pts[(k + 1) % len(pts)] - q).normalized()
            u = nr[tuple(q)]
            v = t.cross(u).normalized()
            if v.dot(q - mid) < 0:
                v = -v
            R.append([b.verts.new(V3(tuple(q + (u * math.cos(a) + v * math.sin(a)) * r))) for a in (-1.9, -0.95, 0.0, 0.95, 1.9)])
        for k in range(len(R)):
            a, c_ = R[k], R[(k + 1) % len(R)]
            for m in range(4):
                f = b.faces.new((a[m], a[m + 1], c_[m + 1], c_[m]))
                f.normal_update()
                if b2g(f.normal).dot(b2g(f.calc_center_median()) - (pts[k] + pts[(k + 1) % len(pts)]) / 2) < 0:
                    f.normal_flip()
        obj_from(base, b, [mk], sharp=60)


def b_curve(pts, n=5):
    """A smooth run through the points."""
    P_ = [Vector(p) for p in pts]
    out = []
    for i in range(len(P_) - 1):
        a, b, c_, d = P_[max(i - 1, 0)], P_[i], P_[i + 1], P_[min(i + 2, len(P_) - 1)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3)))
    return out + [tuple(P_[-1])]


def b_bucket(base, bm, depth, mk):
    """The housing behind a lens: the lens's own shape, depth deep, open towards it."""
    bm.normal_update()
    nr = {v: v.normal.copy() for v in bm.verts}
    edge = [tuple(e.verts) for e in bm.edges if e.is_boundary]
    mid = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    rim = {v: bm.verts.new(v.co - nr[v] * 0.0155) for v in {v for e in edge for v in e}}
    for v, n in nr.items():
        v.co -= n * depth
    for a, b in edge:
        f = bm.faces.new((a, b, rim[b], rim[a]))
        f.normal_update()
        if f.normal.dot(mid - f.calc_center_median()) < 0:
            f.normal_flip()
    return b_slim(obj_from(base, bm, [mk], sharp=40), 1.5)


def b_xbar(base, c, x0, x1, sec, mk, end=-1, n=12, bend=lambda x: (0.0, 0.0)):
    """A bar across the nose (end -1) or tail (1), following its bow: sec [(d, y)], d = how far it
    stands out of the face."""
    rings = []
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        dy, dd = bend(x)
        rings.append([tuple(c.warp((x, y + dy, c.z0 - d - dd if end < 0 else c.z1 + d + dd))) for (d, y) in sec])
    return loft_rings(base, rings, mk, sharp=35)


def b_rsec(d0, d1, y0, y1, r):
    return rrect(d0, d1, y0, y1, r, n=2)


def b_blob(base, ctr, rad, mk, sides=16, rings=8, deform=None):
    """An ellipsoid (soft toys, clothes), in the current at() frame."""
    prof = [(-math.cos(math.pi * k / rings), math.sin(math.pi * k / rings)) for k in range(rings + 1)]

    def put(p, i, k):
        q = (p[0] * rad[0], p[1] * rad[1], p[2] * rad[2])
        q = deform(q) if deform else q
        return (ctr[0] + q[0], ctr[1] + q[1], ctr[2] + q[2])
    return revolve(base, prof, (0.0, 0.0, 0.0), "y", mk, sides, deform=put, sharp=80)


def b_prepaint(o, dents, drips, glass):
    """Lays the wood-look vinyl on the skin: sun-bleached patches and long wavering grain lines cut
    into it (kept apart from wear(), whose mesh is too coarse for lines this thin)."""
    me = o.data
    keys = [m.name[3:] for m in me.materials]
    for k in ("b_wood", "b_wood_lt", "b_wood_dk", "b_glue"):
        me.materials.append(mat(k))
        keys.append(k)
    ix = {k: keys.index(k) for k in keys}
    bm = bmesh.new()
    bm.from_mesh(me)
    # the inner skin goes where the smashed window does not show it, and behind the dents (wear()
    # flattens it into big faces, which would cut through a dent)
    def unseen(p):
        return p.z < -1.0 or p.y < 0.57 or any((p - Vector(q)).length < rr + 0.06 for (q, rr, dd) in dents if dd > 0.013)

    def bedded(p):   # the edge of a window's opening, under its glass and bead
        q = B.unwarp(p)
        return q.y > 0.97 and any(abs(f(q)) < 0.006 for k, f in glass.items() if k[:3] in ("Win", "Gat") or k == "CargoL")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1 and unseen(b2g(f.calc_center_median())) or f.material_index == 2 and bedded(b2g(f.calc_center_median()))], context="FACES")
    for _ in range(3):
        es = {e for f in bm.faces if f.material_index == 0 for e in f.edges if e.calc_length() > 0.05}
        if es:
            bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=1)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    def runs(p):   # under a drip: finer still
        return any(y0 - L - 0.03 < p.y < y0 + 0.03 and abs((p.x if ax in "fb" else p.z) - a_) < 0.065 and (p.z < -1.9 if ax == "f" else p.z > 1.85 if ax == "b" else p.x > 0.5 if ax == "r" else p.x < -0.5)
                   for (ax, a_, y0, L, w) in drips)
    for _ in range(3):
        es = {e for f in bm.faces if f.material_index == 0 for e in f.edges if e.calc_length() > 0.022 and runs(b2g((e.verts[0].co + e.verts[1].co) / 2))}
        if es:
            bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=1)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    mid = lambda x: b2g(x.calc_center_median())
    skin = lambda x: x.material_index == 0
    for f in isocut(bm, lambda p, n: -b_wood_sd(p) if abs(n.x) > 0.3 else -1.0, lambda x: skin(x) and abs(mid(x).x) > 0.6 and abs(mid(x).z) < 1.95):
        f.material_index = ix["b_wood"]
    for f in isocut(bm, lambda p, n: -b_gwood_sd(p), lambda x: skin(x) and mid(x).z > 1.9 and abs(mid(x).x) < 0.66):
        f.material_index = ix["b_wood"]
    along = lambda p: p.x if p.z > 1.97 and abs(p.x) < 0.7 else p.z
    for f in isocut(bm, lambda p, n: N3((along(p), p.y, p.x), 1.1, 31, 7.0) - 0.16, lambda x: x.material_index == ix["b_wood"]):
        f.material_index = ix["b_wood_lt"]
    wood = {ix["b_wood"], ix["b_wood_lt"]}
    for k in range(8):   # the grain
        y0 = 0.493 + 0.0455 * k
        line = lambda p: p.y - y0 - 0.016 * noise.noise(Vector((along(p) * 1.7, k * 3.7, p.x * 2))) - 0.004 * math.sin(along(p) * 9 + k)
        near = lambda x: x.material_index in wood and min(abs(line(b2g(v.co))) for v in x.verts) < 0.045
        g = 0.0026 + 0.0012 * (k % 3)
        a = cut(bm, lambda p: line(p) - g, near)
        cut(bm, lambda p: line(p) + g, near, pins={v for v, q in a.items() if q == 0.0})
        for f in bm.faces:
            if f.material_index in wood:
                m = mid(f)
                if abs(line(m)) < g and all(abs(line(b2g(v.co))) < g * 1.3 for v in f.verts) and noise.noise(Vector((along(m) * 1.3 + 5, k * 5.1, m.x * 3))) > -0.18:
                    f.material_index = ix["b_wood_dk"]
    wood.add(ix["b_wood_dk"])
    for f in isocut(bm, lambda p, n: -b_peel_sd(p), lambda x: x.material_index in wood and mid(x).x < -0.5):
        f.material_index = ix["b_glue"]
    bm.to_mesh(me)
    bm.free()


def b_peel(c):
    """The loose corner of vinyl, curling off the door."""
    a, b = Vector(B_PEEL[0]), Vector(B_PEEL[1])
    n = Vector((b.y - a.y, -(b.x - a.x))).normalized()
    bm = bmesh.new()
    rows = []
    for i in range(13):
        t = i / 12
        f = a.lerp(b, t)
        deep = 0.235 * min(t / 0.45, (1 - t) / 0.55) ** 0.8 + 0.004
        R, row = 0.03 + 0.012 * t, []
        for k in range(11):
            th = deep * k / 10 / R
            q = f + n * (R * math.sin(th) * (1 - 0.03 * th))
            out = 0.004 + R * (1 - math.cos(th)) * (1 - 0.04 * th)
            row.append(bm.verts.new(V3(tuple(c.warp((-(c.side(q.y, q.x) + out), q.y, q.x))))))
        rows.append(row)
    for r, s in zip(rows, rows[1:]):
        for k in range(10):
            bm.faces.new((r[k], r[k + 1], s[k + 1], s[k]))
    bm.normal_update()
    if b2g(rows[6][0].link_faces[0].normal).x > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from("VinylPeel", bm, ["b_wood", "b_vinyl"], sharp=60)
    thicken(o, 0.0035, inner=1, rim=1)


def car_b():
    c = B
    side = lambda q, n: abs(n.x) > 0.35 or (0.85 < q.y < 1.1 and abs(q.x) > 0.6)   # on over the belt's ledge too
    ws = [(-0.725, -0.865), (0.725, -0.865), (0.6, -0.4), (-0.6, -0.4)]
    gate = [(-0.555, 1.07), (0.555, 1.07), (0.502, 1.258), (-0.502, 1.258)]
    glass = {"Windshield": lambda p: sd_poly(p.x, p.z, ws, 0.04) if p.y > 0.6 and p.z < 0 else 1.0,
             "GateGlass": lambda p: sd_poly(p.x, p.y, gate, 0.046) if p.z > 2.0 else 1.0}
    for k, w in B_WIN.items():
        for s in (-1, 1):
            glass[k + "LR"[s > 0]] = lambda p, w=w, s=s: sd_poly(p.z, p.y, w, 0.042) if p.x * s > 0.4 else 1.0
    # never below 0: cuts nothing, only gives the tailgate's seam a finer skin to turn its corners in
    glass["_"] = lambda p: abs(sd_poly(p.x, p.y, B_GATE, 0.04)) + 0.001 if p.z > 2.0 else abs(sd_poly(p.x, p.z, B_HOOD, 0.06)) + 0.001 if p.z < -0.8 and p.y > 0.88 and abs(p.x) < 0.8 else abs(sd_poly(p.z, p.y, B_DOORS, 0.015)) + 0.001 if abs(p.x) > 0.6 else 1.0
    for s in (-1, 1):   # lamps wrapped round the corners: measured across the face and on down the side
        glass["Tail" + "LR"[s > 0]] = lambda p, s=s: sd_rrect(abs(p.x) + c.z1 - p.z, p.y, 0.725, 1.02, 0.6, 0.955, 0.042) if p.x * s > 0.4 and p.z > 1.6 else 1.0
        glass["Turn" + "LR"[s > 0]] = lambda p, s=s: sd_rrect(abs(p.x) + p.z - c.z0, p.y, 0.835, 1.015, 0.61, 0.785, 0.038) if p.x * s > 0.4 and p.z < -1.6 else 1.0
    gaps = [(lambda p: sd_poly(p.z, p.y, B_DOORS, 0.015), side),
            (lambda p: p.z - 0.225, lambda q, n: side(q, n) and 0.335 < q.y < 1.39 and 0.1 < q.z < 0.35),
            (lambda p: sd_poly(p.x, p.z, B_HOOD, 0.06), lambda q, n: n.y > 0.45 and q.z < -0.8 and q.y < 1.05),
            (lambda p: sd_poly(p.x, p.y, B_GATE, 0.04), lambda q, n: n.z > 0.6 and q.z > 2.0)]
    dents = [((0.92, 0.62, -0.55), 0.3, 0.03), ((-0.92, 0.66, -0.32), 0.26, 0.02), ((-0.4, 0.95, -1.6), 0.27, 0.018), ((0.37, 0.77, 2.08), 0.17, 0.012), ((0.2, 1.47, 1.2), 0.45, 0.012)]
    body, panes, backs = car_skin(c, front=[B_GRILLE, B_LAMPS[-1], B_LAMPS[1]], glass=glass, gaps=gaps, dents=dents, paint="b_paint", inner="b_inner")
    panes.pop("_").free()
    panel_backs(backs, c.warp)
    for o in list(S["coll"].objects):
        if o.name.startswith("SeamBack"):
            b_slim(o, 3.2)
    # the bright frame round the wood, cut from the skin itself (so every door seam breaks it too)
    skin = b_outer(body, lambda p: abs(p.x) > 0.5 and abs(p.z) < 1.98)
    # no spikes where the arch meets the front end; one length fell off the left rear door
    lost = lambda p: not (p.x < 0 and 0.225 < p.z < 0.98 and p.y < 0.53) and not (p.z < -1.6 and p.y < 0.575)
    b_strip("WoodTrim", skin, b_wood_sd, 0.0095, "b_trim", out=0.0095, t=0.0115, refine=0.028, keep=lost)
    skin.free()
    skin = b_outer(body, lambda p: p.z > 1.9 and abs(p.x) < 0.67)
    b_strip("GateTrim", skin, b_gwood_sd, 0.0085, "b_trim", out=0.0095, t=0.0115, refine=0.02)
    skin.free()
    b_peel(c)
    sp = side_place(c, -1)
    for z in (0.3, 0.45, 0.6, 0.75, 0.88):   # the clips it left behind
        slab("TrimClip", b_circ(z, 0.453, 0.008, 8), sp, 0.0065, -0.004, "rust")
    drips = [("r", -0.5, 0.99, 0.22, 0.02), ("r", 0.42, 0.99, 0.36, 0.024), ("r", 1.62, 0.99, 0.3, 0.026), ("l", 0.7, 0.99, 0.4, 0.026), ("l", -0.35, 0.99, 0.2, 0.018), ("l", 1.3, 0.99, 0.24, 0.02),
             ("b", 0.36, 1.02, 0.12, 0.018), ("b", 0.5, 0.66, 0.1, 0.02), ("f", -0.6, 0.56, 0.14, 0.02), ("f", 0.2, 0.58, 0.14, 0.016)]
    b_prepaint(body, dents, drips, glass)
    none = lambda p, n: -1.0

    def sun(p, n):   # chalky on the hood and roof; by place, as a seam's rim would fray it by slope
        q = c.unwarp(p)
        return q.y - c.deck(q.z)[4] + 0.022 - 0.03 * N3(p, 1.9, 23)
    wear(body, "b_paint", seed=17, sill=0.35, lips=[(-AXZ, 1.2), (AXZ, 0.9)], drips=drips, peel=0.52, c=c,
         extra=[("b_fade", sun, ["b_paint"]), ("b_fade2", lambda p, n: min(sun(p, n) - 0.02, 0.3 * (N3(p, 1.6, 47) - 0.27)), ["b_fade"])] + [(k, none, []) for k in ("b_wood", "b_wood_lt", "b_wood_dk", "b_glue")])
    b_slim(body, 3.6)
    b_lamps_corner(c, panes)
    shine = {"GateGlass": -0.2, "CargoL": -1.25, "WinRR": -0.35, "WinRL": -0.4, "WinFL": 0.3, "WinFR": 0.22}
    for k, (name, bm) in enumerate(panes.items()):
        if name[:4] in ("Tail", "Turn"):
            continue
        b_bead("GlassTrim", bm, 0.0085 if name in ("Windshield", "GateGlass") else 0.0075, "gasket" if name == "GateGlass" else "b_trim")
        if name == "CargoR":
            bm.free()
            continue
        o = pane_obj(name, b_inset(bm, 0.003), "glass", t=0.004 if name == "Windshield" else 0.001, drop=0.0058)
        b_glass(o, k + 2, 1.0, shine.get(name, 0.3))
    px = lambda z, y, w: tuple(c.warp((c.cabin(y, z) - w, y, z)))
    for sh in ([(1.02, 1.0), (1.17, 1.0), (1.11, 1.03), (1.07, 1.1), (1.02, 1.17)], [(1.36, 1.0), (1.48, 1.0), (1.44, 1.02), (1.4, 1.045)],
               [(1.5, 1.0), (1.86, 1.0), (1.84, 1.2), (1.79, 1.09), (1.7, 1.07), (1.63, 1.025)], [(1.58, 1.35), (1.5, 1.35), (1.555, 1.29)], [(0.98, 1.35), (0.985, 1.26), (1.03, 1.29), (1.1, 1.35)]):
        slab("Shard", sh, px, 0.006, 0.011, "glass")
    b_face(c)
    b_tail(c)
    b_sides(c)
    # wheels: turbine covers; the right front tire is down, the left rear is the temporary spare
    b_wheel(0.885, -AXZ, -1)
    b_wheel(0.885, -AXZ, 1, flat=0.055)
    b_wheel(0.885, AXZ, 1, bent=True)
    car_wheel(0.87, AXZ, -1, R=0.3, w=0.13, wall=0.085, style="steel", paint="b_spare", cap="b_spare")
    for o in list(S["coll"].objects):
        if o.name.startswith("Rim") and o.data.materials[0].name[3:] == "b_spare":
            rusty(o, "b_spare", 5, level=0.22, k=7)
            b_slim(o, 12.0)
    for k in range(5):   # its bare nuts
        a = math.radians(72 * k)
        p = Vector((-0.868, 0.3 + 0.085 * math.sin(a), AXZ + 0.085 * math.cos(a)))
        tb("SpareNut", tuple(p + Vector((0.03, 0, 0))), tuple(p - Vector((0.008, 0, 0))), 0.011, "chrome", 6)
    for s in (-1, 1):
        for zc in (-AXZ, AXZ):
            arch_liner(c, zc, s)
    floor_pan(c)
    b_under()
    b_inside(c)
    b_rack(c)
    b_leaves(c)
    hull_contract(cab=((-0.62, 0.62), (-0.3, 1.84)))


def b_lamps_corner(c, panes):
    jag = [(0.76, 0.83), (0.8, 0.93), (0.86, 0.9), (0.9, 0.935), (0.955, 0.86), (0.93, 0.812), (0.82, 0.818)]
    for s in (-1, 1):
        n = "LR"[s > 0]
        # the tall tail lamp: red over amber over the backup lamp, ribbed
        bm = panes["Tail" + n]
        src = bm.copy()
        b_bucket("TailBucket", bm.copy(), 0.05, "steel")
        b_bead("TailTrim", bm, 0.0095, "b_trim")
        for y in (0.72, 0.8):
            b_strip("TailBar", src, lambda p, y=y: p.y - y, 0.0055, "b_trim", out=0.006, t=0.011)
        hole = lambda p: sd_poly(abs(p.x) + c.z1 - c.unwarp(p).z, p.y, jag) if s > 0 else 1.0
        for k in range(10):
            y = 0.622 + 0.034 * k
            if min(abs(y - 0.72), abs(y - 0.8)) < 0.014:
                continue
            b_strip("TailRib", src, lambda p, y=y: p.y - y, 0.0032, "lens_clear" if y < 0.72 else "orange" if y < 0.8 else "red", out=0.004, t=0.008, keep=lambda p: hole(p) > 0.012)
        src.free()
        if s > 0:   # smashed: the bulb shows in its bowl
            opening(bm, hole).free()
            revolve("TailBulb", [(0.0, 0.012), (0.014, 0.016), (0.03, 0.012), (0.036, 0.0)], tuple(c.warp((s * 0.775, 0.87, c.z1 - 0.055))), "z", "lens_clear", 12)
        o = pane_obj("TailLens", b_inset(bm, 0.003) if s < 0 else bm, "lens_red", t=0.0015, drop=0.0062)
        densify(o, 0.03)
        paint_rules(o, [("lens_amber", lambda p, n: 0.8 - p.y, ["lens_red"]), ("lens_clear", lambda p, n: 0.72 - p.y, ["lens_amber"])])
        b_slim(o, 2.5)
        # the amber turn lamp round the front corner
        bm = panes["Turn" + n]
        src = bm.copy()
        b_bucket("TurnBucket", bm.copy(), 0.03, "steel")
        b_bead("TurnTrim", bm, 0.0085, "b_trim")
        for k in range(5):
            b_strip("TurnRib", src, lambda p, y=0.64 + 0.029 * k: p.y - y, 0.0032, "b_amber", out=0.004, t=0.008)
        src.free()
        b_slim(pane_obj("TurnLens", bm, "lens_amber", t=0.0015, drop=0.0062), 1.5)


def b_face(c):
    W_ = lambda x, y, d: tuple(c.warp((x, y, c.z0 + d)))   # d: depth behind the nose's face
    b_xbar("GrilleBox", c, -0.553, 0.553, b_rsec(-0.1, -0.062, 0.597, 0.793, 0.004), "liner", n=4)
    frame_ring("GrilleFrame", B_GRILLE, W_, -0.014, 0.066, 0.014, "b_trim", grip=0.007)
    for k in range(1, 30):   # thin upright fins behind the bars
        x = -0.555 + 1.11 * k / 30
        if abs(x) > 0.04:
            z = W_(x, 0.69, 0.0)[2]
            bx("Fin", (x, 0.695, z + 0.048), (0.003, 0.1, 0.018), "steel")
    for k in range(4):
        y = 0.6205 + 0.0445 * k
        sec = rrect(-0.034, 0.006, y, y + 0.016, 0.005, n=1)
        for s in (-1, 1):
            x0, x1, bend = s * 0.03, s * 0.556, lambda x: (0.0, 0.0)
            if s > 0 and k == 2:   # one bar snapped off its end and sprung out
                x1, bend = 0.45, lambda x: (-0.085 * max(0.0, (x - 0.12) / 0.33) ** 2, 0.05 * max(0.0, (x - 0.12) / 0.33) ** 1.5)
            b_xbar("GrilleBar", c, min(x0, x1), max(x0, x1), sec, "b_trim", bend=bend, n=9 if bend(0.4)[0] else 4)
    # the prow: a chrome keel splitting the grille, up over the hood's lip to its ornament
    prow = []
    for (y, d, w) in ((0.565, 0.0, 0.016), (0.575, 0.022, 0.024), (0.62, 0.034, 0.027), (0.76, 0.04, 0.029), (0.83, 0.032, 0.029), (0.87, 0.01, 0.026), (0.885, -0.02, 0.018)):
        prow.append([tuple(c.warp((x * w, y, c.z0 - d * f + (1 - f) * 0.03))) for (x, f) in ((-1, 0.0), (-1, 0.6), (-0.6, 0.92), (0.0, 1.0), (0.6, 0.92), (1, 0.6), (1, 0.0))])
    loft_rings("Prow", prow, "b_trim", sharp=50)
    slab("ProwBadge", [(0.0, 0.735), (0.0165, 0.765), (0.0165, 0.79), (-0.0165, 0.79), (-0.0165, 0.765)], W_, -0.0475, -0.03, "b_ribbon")
    z = -1.9
    y = c.topy(0.0, z)
    revolve("OrnamentFoot", [(-0.012, 0.026), (0.006, 0.024), (0.012, 0.012), (0.03, 0.007), (0.04, 0.0)], tuple(c.warp((0.0, y, z))), "y", "chrome", 16)
    hoop("Ornament", [(-0.004, 0.034), (0.004, 0.034), (0.0055, 0.029), (0.004, 0.024), (-0.004, 0.024), (-0.0055, 0.029)], tuple(c.warp((0.0, y + 0.058, z))), "z", "chrome", 24)
    sweep_tube("OrnamentBlade", [tuple(c.warp((0.0, y + 0.03 + 0.056 * k, z))) for k in (0, 0.5, 1)], 0.004, "chrome", 6)
    # stacked round lamps in their tall bezels
    for s in (-1, 1):
        x = s * 0.701
        hole = B_LAMPS[s]
        ys = (0.627, 0.763)
        frame_ring("LampBezel", hole, W_, -0.016, 0.05, 0.011, "chrome", grip=0.008)
        plate("LampPlate", offset2d(hole, 0.002), [b_circ(x, y, 0.056, 20)[::-1] for y in ys], W_, 0.006, 0.03, "b_trim")
        slab("LampBack", offset2d(hole, -0.01), W_, 0.085, 0.1, "liner")
        for k, y in enumerate(ys):
            o_ = W_(x, y, 0.0)
            out = s < 0 and k == 0
            hoop("LampRing", [(0.02, 0.06), (-0.008, 0.06), (-0.013, 0.056), (-0.008, 0.051), (0.02, 0.05)], o_, "z", "chrome", 28)
            if out or s > 0 and k == 1:   # the others are shut behind their glass
                hoop("LampBowl", [(0.016, 0.0535), (0.045, 0.045), (0.066, 0.024), (0.07, 0.006), (0.078, 0.006), (0.074, 0.03), (0.05, 0.051), (0.018, 0.057)], o_, "z", "oil" if out else "reflector", 20)
            if out:
                continue
            if s > 0 and k == 1:   # smashed: bulb and a rim of glass
                revolve("Bulb", [(0.074, 0.009), (0.05, 0.01), (0.04, 0.013), (0.028, 0.01), (0.024, 0.0)], o_, "z", "lens_clear", 12)
                for (a0, a1, r) in ((200, 285, 0.026), (300, 340, 0.034), (20, 75, 0.036)):
                    arc = [math.radians(a0 + (a1 - a0) * i / 5) for i in range(6)]
                    slab("LampShard", [(x + 0.0525 * math.cos(a), y + 0.0525 * math.sin(a)) for a in arc] + [(x + r * math.cos(arc[3]), y + r * math.sin(arc[3]))], W_, 0.004, 0.01, "lens_clear")
                continue
            revolve("Lens", [(0.016, 0.052), (0.002, 0.052), (-0.006, 0.046), (-0.013, 0.03), (-0.016, 0.0)], o_, "z", "lens_clear", 28)
            for j in range(-3, 4):   # flutes in the glass
                h = math.sqrt(0.044 ** 2 - (j * 0.012) ** 2)
                pts = [(x + j * 0.012, y + h * q / 3, o_[2] - 0.0165 * (1 - 0.72 * ((j * 0.012) ** 2 + (h * q / 3) ** 2) / 0.052 ** 2)) for q in range(-3, 4)]
                sweep_tube("LensRib", pts, 0.0028, "reflector", 4)
    # the one that fell out, hanging on its wires over the bumper
    e = Vector(W_(-0.701, 0.627, 0.06))
    h = Vector((-0.68, 0.585, -2.15))
    for k, dx in enumerate((-0.012, 0.012)):
        p = [e + Vector((dx * 0.4, 0, 0)), e + Vector((dx, -0.012, -0.04)), Vector((h.x + dx, 0.645 - 0.004 * k, e.z - 0.085)), Vector((h.x + dx, 0.64, h.z + 0.01)), h + Vector((dx * 0.6, 0.022, 0.016))]
        sweep_tube("LampWire", b_curve(p, 4), 0.0042, ("b_wire", "oil")[k], 6)
    at(tuple(h), yaw=18, pitch=-52, roll=8)
    revolve("LampLoose", [(0.045, 0.0), (0.043, 0.012), (0.026, 0.034), (0.004, 0.049), (-0.004, 0.051), (-0.009, 0.047), (-0.015, 0.03), (-0.018, 0.0)], (0, 0, 0), "z", "reflector", 28)
    revolve("LooseLens", [(0.0, 0.048), (-0.012, 0.047), (-0.02, 0.03), (-0.024, 0.0)], (0, 0, 0), "z", "lens_clear", 28)
    at()
    b_bumper(c, -1)


B_BUMP = [(-0.045, 0.402), (0.03, 0.396), (0.052, 0.406), (0.06, 0.426), (0.056, 0.446), (0.044, 0.457), (0.044, 0.475), (0.056, 0.486), (0.06, 0.506), (0.052, 0.53), (0.03, 0.54), (-0.045, 0.536)]


def b_bumper(c, s):
    """A double-rolled chrome bumper with a dark groove; the front one has let go on the left and
    been kicked in, the rear one carries a ribbed step."""
    up = 0.0 if s < 0 else 0.018
    z = s * 2.135

    def sag(p):
        x, y, q = p
        q -= s * 0.05 * (x / 0.9) ** 2
        if s < 0:
            d = max(0.0, 0.3 - x)
            y -= 0.075 * d + 0.012 * d * d
            q += 0.035 * math.exp(-((x + 0.42) / 0.16) ** 2) * (1 if q < -1.95 else 0)
        return Vector((x, y, q))
    path = bar_path(0.883, z, -s * 0.28, 0.1)[::-1]   # turned round, so that "out" is out
    o = wrap_bar("Bumper", path, [(a, y + up) for (a, y) in B_BUMP], "chrome", place=sag)
    rusty(o, "chrome", 41 + s, level=0.42, low=0.37, k=2.7)
    b_slim(o, 3.0)
    g = wrap_bar("BumperGroove", path[1:-1], [(0.035, 0.459 + up), (0.0505, 0.461 + up), (0.0505, 0.471 + up), (0.035, 0.473 + up)], "b_rim_dk", place=sag)
    b_slim(g, 1.0)
    for x in (-0.36, 0.36):
        z0, z1 = sorted((z - s * 0.28, z + s * 0.005))
        if s < 0 and x < 0:   # the iron it tore off, bent down
            at((x, 0.48, -1.86), pitch=-9)
            rb("BumperIron", -0.028, 0.028, -0.035, 0.035, -0.235, 0.04, 0.01, "rust")
            at()
        else:
            rb("BumperIron", x - 0.03, x + 0.03, 0.435 + up, 0.505 + up, z0, z1, 0.01, "frame")
    for x in (-0.62, 0.62):   # the bolts
        p = sag((x, 0.506 + up, z + s * 0.057))
        revolve("BumperBolt", [(s * h, r) for (h, r) in ((-0.01, 0.015), (0.006, 0.014), (0.011, 0.007), (0.012, 0.0))], tuple(p), "z", "steel", 12)
    if s > 0:
        for k in range(4):
            d = -0.026 + 0.0165 * k
            rings = []
            for j in range(7):
                x = -0.5 + j / 6
                rings.append([tuple(sag((x, 0.5525 + 0.018 * v, z + d + w))) for (w, v) in ((-0.005, -1.2), (0.005, -1.2), (0.005, 0.35), (0.0025, 0.6), (-0.0025, 0.6), (-0.005, 0.35))])
            loft_rings("StepRib", rings, "rubber", sharp=35)


def b_tail(c):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z1 - w)))
    # plate in its chrome surround on the wood, the handle over it
    pl = rrect(-0.175, 0.175, 0.685, 0.865, 0.02)
    plate("PlateRecess", offset2d(pl, 0.003), [], W_, 0.006, -0.0105, "b_rim_dk")
    frame_ring("PlateFrame", pl, W_, -0.0205, -0.002, 0.011, "b_trim", grip=0.004)
    P_ = lambda u, v, w: W_(u * 0.998 + v * 0.05, 0.772 + v - u * 0.05, w)   # hangs a little askew
    plate("Plate", rrect(-0.15, 0.15, -0.07, 0.07, 0.015), [], P_, -0.009, -0.019, "tag")
    text_mesh("PlateInk", "4 KIDS", 0.06, lambda u, v, w: P_(u, v - 0.006, -0.019 - w), 0.0065, "tag_ink", bold=0.01)
    for (u, v) in ((-0.125, 0.055), (0.125, 0.055)):
        revolve("PlateScrew", [(0.0, 0.007), (0.007, 0.006), (0.009, 0.0)], P_(u, v, -0.018), "z", "steel", 8)
    b_xbar("GateHandle", c, -0.11, 0.11, b_rsec(-0.004, 0.026, 0.934, 0.958, 0.009), "chrome", end=1, n=6)
    b_xbar("GateHandleCup", c, -0.13, 0.13, b_rsec(-0.004, 0.0075, 0.925, 0.967, 0.003), "b_rim_dk", end=1, n=6)
    revolve("GateLock", [(-0.004, 0.015), (0.008, 0.014), (0.0105, 0.009), (0.0105, 0.0)], W_(0.19, 0.946, 0.0), "z", "chrome", 14)
    text_mesh("Badge", "Picnicker", 0.046, lambda u, v, w: W_(-0.42 + u, 0.966 + v, -w), 0.0065, "chrome", bold=0.006)
    for s in (-1, 1):   # the glass's hinges
        x = s * 0.33
        rb("GateHinge", x - 0.035, x + 0.035, 1.318, 1.342, *sorted((W_(x, 1.33, 0.004)[2], W_(x, 1.33, -0.022)[2])), 0.006, "b_trim")
    # the family on the glass, and the sticker on the bumper
    G_ = lambda u, v, w: tuple(Vector(W_(u, v, 0.0)) + Vector((0, 0.35, 1)).normalized() * (w - 0.0062))
    for (x, h, kind) in ((-0.5, 0.135, 0), (-0.43, 0.12, 1), (-0.365, 0.085, 0), (-0.31, 0.07, 1), (-0.235, 0.05, 2)):
        y0 = 1.047
        if kind == 2:   # the dog
            slab("DecalDog", [(x - 0.03, y0 + 0.02), (x + 0.02, y0 + 0.02), (x + 0.024, y0 + 0.034), (x + 0.04, y0 + 0.036), (x + 0.038, y0 + 0.05), (x + 0.02, y0 + 0.056), (x + 0.012, y0 + 0.04),
                              (x - 0.028, y0 + 0.038), (x - 0.04, y0 + 0.052), (x - 0.036, y0 + 0.034)], G_, -0.0095, 0.0075, "b_decal")
            for q in (-0.024, 0.014):
                slab("DecalLeg", rrect(x + q - 0.004, x + q + 0.004, y0, y0 + 0.024, 0.002, n=1), G_, -0.0095, 0.0075, "b_decal")
            continue
        slab("DecalHead", b_circ(x, y0 + h * 0.86, h * 0.15, 14), G_, -0.0095, 0.0075, "b_decal")
        w = h * 0.17
        skirt = [(x - w * 1.5, y0 + h * 0.28), (x + w * 1.5, y0 + h * 0.28), (x + w * 0.6, y0 + h * 0.68), (x - w * 0.6, y0 + h * 0.68)]
        slab("DecalBody", skirt if kind else rrect(x - w, x + w, y0 + h * 0.28, y0 + h * 0.68, w * 0.6, n=3), G_, -0.0095, 0.0075, "b_decal")
        for q in (-1, 1):
            slab("DecalLeg", rrect(x + q * w * 0.5 - w * 0.28, x + q * w * 0.5 + w * 0.28, y0, y0 + h * 0.3, 0.001, n=1), G_, -0.0095, 0.0075, "b_decal")
    b_bumper(c, 1)
    bz = lambda x: 2.135 + 0.06 - 0.05 * (x / 0.9) ** 2
    S_ = lambda u, v, w: (0.45 + u, 0.475 + v + 0.05 * u, bz(0.45 + u) + w)
    slab("Sticker", rrect(-0.15, 0.15, -0.032, 0.034, 0.006, n=2), S_, -0.012, 0.0065, "b_stick")
    text_mesh("StickerInk", "ARE WE THERE YET", 0.022, lambda u, v, w: S_(u, v, 0.0065 + w), 0.006, "b_ink", bold=0.012)


def b_sides(c):
    for s in (-1, 1):
        for z in (0.085, 0.82):   # pull handles between the wood and the glass
            rings = []
            for k in range(9):
                t = k / 8
                q = z - 0.07 + 0.14 * t
                o_ = 0.02 * min(1.0, 4 * t, 4 * (1 - t)) + 0.004
                rings.append([tuple(c.warp((s * (c.side(0.884, q) + o_ + a), 0.884 + b, q))) for (a, b) in ((-0.008, -0.008), (0.004, -0.009), (0.008, -0.004), (0.008, 0.004), (0.004, 0.009), (-0.008, 0.008))])
            loft_rings("Handle", rings, "chrome", sharp=50)
            revolve("DoorLock", [(-0.006 * s, 0.011), (0.0075 * s, 0.01), (0.009 * s, 0.0)], (s * c.side(0.884, z - 0.1), 0.884, z - 0.1), "x", "chrome", 12)
        # flag mirrors on a stem: the left one's glass is starred, the right one knocked askew
        x = c.cabin(1.0, -0.66)
        z = -0.655
        rb("MirrorFoot", *sorted((s * (x - 0.012), s * (x + 0.014))), 0.985, 1.028, z - 0.04, z + 0.04, 0.01, "chrome")
        sweep_tube("MirrorArm", [(s * (x - 0.004), 1.007, z), (s * (x + 0.03), 1.013, z), (s * (x + 0.06), 1.03, z + 0.005), (s * (x + 0.078), 1.06, z + 0.012)], 0.009, "chrome", 10)
        at((s * (x + 0.082), 1.085, z + 0.012), yaw=-s * 10 + (28 if s > 0 else 0), roll=-14 if s > 0 else 0)
        loft_rings("Mirror", [[(u * k, v * k, w) for (u, v) in rrect(-0.066, 0.066, -0.048, 0.052, 0.022)] for (w, k) in ((-0.034, 0.55), (-0.03, 0.8), (-0.016, 0.97), (0.012, 1.0), (0.018, 0.97))], "chrome", sharp=50)
        slab("MirrorGlass", rrect(-0.056, 0.056, -0.04, 0.043, 0.016), lambda u, v, w: (u, v, w), 0.01, 0.0245, "glass_lt")
        if s < 0:
            for a in (20, 75, 140, 200, 265, 320):
                t = math.radians(a)
                sweep_tube("MirrorCrack", [(0.012 + 0.006 * math.cos(t), 0.004 + 0.006 * math.sin(t), 0.0245), (0.012 + 0.02 * math.cos(t + 0.2), 0.004 + 0.02 * math.sin(t + 0.2), 0.0245), (0.012 + 0.034 * math.cos(t), 0.004 + 0.032 * math.sin(t), 0.0245)], 0.0016, "gasket", 4)
        at()
    for x0 in (-0.56, 0.08):   # wipers
        pts = [(x0 + 0.47 * k / 6, c.topy(x0 + 0.47 * k / 6, -0.885 + 0.04 * k / 6) + 0.012, -0.885 + 0.04 * k / 6) for k in range(7)]
        sweep_tube("WiperArm", pts, 0.006, "frame", 6)
        revolve("WiperPivot", [(-0.02, 0.017), (0.012, 0.016), (0.02, 0.0)], (x0, c.topy(x0, -0.9), -0.9), "y", "frame", 12)
    for k in range(9):   # the cowl's air slots
        x = -0.56 + 0.14 * k
        at((x, c.topy(x, -0.917), -0.917), pitch=-c.slope(x, -0.917))
        bx("CowlSlot", (0, 0.0045, 0), (0.05, 0.0105, 0.008), "b_rim_dk")
        at()
    a = Vector((0.71, c.topy(0.71, -1.2), -1.2))
    sweep_tube("Antenna", b_curve([a, a + Vector((0.005, 0.16, 0.02)), a + Vector((0.02, 0.3, 0.07)), a + Vector((-0.02, 0.4, 0.16)), a + Vector((-0.1, 0.44, 0.24))], 4), 0.0042, "steel", 6, r1=0.0025)
    revolve("AntennaBase", [(-0.02, 0.017), (0.008, 0.015), (0.022, 0.007), (0.024, 0.0)], tuple(a), "y", "chrome", 12)
    for s in (-1, 1):   # mud flaps behind the rear wheels, one torn short
        at((s * 0.785, 0.335, 1.806), pitch=6)
        bx("MudFlap", (0, -0.125 if s > 0 else -0.07, 0), (0.095, 0.125 if s > 0 else 0.07, 0.005), "rubber")
        at()


def b_wheel(x, z, sx, flat=0.0, bent=False):
    """A whitewall tire on a turbine cover: a deep dark dish, eighteen raked vanes, a domed center."""
    R, wall = WRAD, 0.112
    car_wheel(x, z, sx, flat=flat, style="plain", paint="b_rim", white="b_white", wall=wall)
    cy = R - flat
    o_ = (sx * x, cy, z)
    rr = R - wall + 0.004
    # its own rim, shut behind the cover (car_wheel also bends a low tire's rim along with its rubber)
    bpy.data.objects.remove([o for o in S["coll"].objects if o.name.startswith("Rim")][-1])
    revolve("Rim", [(sx * h, r) for (h, r) in ((-0.16, 0.0), (-0.16, rr - 0.03), (0.004, rr), (0.008, rr - 0.008), (-0.022, rr - 0.03), (-0.022, 0.0))], o_, "x", "b_rim", 36)
    X = lambda prof: [(sx * h, r) for (h, r) in prof]
    hoop("CoverRim", X([(-0.03, rr - 0.021), (0.006, rr - 0.023), (0.0115, rr - 0.032), (0.008, rr - 0.043), (-0.014, rr - 0.049), (-0.03, rr - 0.049)]), o_, "x", "chrome", 36)
    revolve("CoverDish", X([(-0.028, rr - 0.0465), (-0.0135, rr - 0.0465), (-0.0135, 0.0)]), o_, "x", "b_rim_dk", 36)
    for k in range(18):
        if bent and k in (3, 4, 5, 11):   # broken out
            continue
        a = 2 * math.pi * k / 18
        q = []
        for (r, da, w) in ((0.058, 0.0, 0.15), (0.115, 0.07, 0.115), (rr - 0.044, 0.16, 0.1)):
            t = a + sx * da
            q.append([(o_[0] + sx * h, cy + r * math.sin(t + sx * dt), z + r * math.cos(t + sx * dt)) for (h, dt) in ((-0.016, -w), (0.0015, -w * 0.9), (0.0085, w * 0.45), (-0.016, w))])
        loft_rings("Vane", q, "b_trim", sharp=25)
    revolve("CoverHub", X([(-0.0085, 0.066), (0.006, 0.064), (0.012, 0.058), (0.01, 0.047), (0.017, 0.042), (0.027, 0.026), (0.031, 0.0)]), o_, "x", "chrome", 24)
    revolve("CoverBadge", X([(0.02, 0.022), (0.0355, 0.019), (0.038, 0.0)]), o_, "x", "b_paint", 16)


def b_under():
    """Muffler and a tail pipe that has come off its hanger and drags."""
    drum("Muffler", (-0.3, 0.24, 0.45), (-0.3, 0.24, 0.85), 0.075, "rust", n=16, dome=0.2)
    sweep_tube("ExhaustFront", [(-0.2, 0.25, -0.9), (-0.22, 0.24, -0.2), (-0.3, 0.24, 0.42)], 0.024, "stain", 10)
    sweep_tube("TailPipe", b_curve([(-0.3, 0.24, 0.84), (-0.31, 0.225, 1.02), (-0.36, 0.17, 1.3), (-0.46, 0.1, 1.65), (-0.5, 0.055, 1.9), (-0.52, 0.034, 2.08)], 3), 0.027, "rust", 14)
    hoop("TailPipeLip", [(0.0, 0.03), (0.05, 0.03), (0.05, 0.021), (0.0, 0.021)], (-0.5215, 0.034, 2.07), "z", "stain", 14)
    tb("PipeHanger", (-0.5, 0.3, 1.82), (-0.485, 0.2, 1.81), 0.008, "frame", 6)


def b_inside(c):
    rb("Floor", -0.82, 0.82, 0.33, 0.36, -0.8, 1.0, 0.01, "trim")
    rb("SeatFront", -0.74, 0.74, 0.35, 1.02, 0.02, 0.14, 0.045, "b_seat")
    rb("SeatRear", -0.74, 0.74, 0.39, 0.57, 0.4, 0.9, 0.05, "b_seat")
    at((0.0, 0.53, 0.9), pitch=12)
    rb("SeatBack", -0.74, 0.74, 0.0, 0.52, -0.05, 0.07, 0.045, "b_seat")
    at()
    rb("Dash", -0.84, 0.84, 0.68, 0.92, -0.86, -0.64, 0.05, "trim")
    bx("Firewall", (0, 0.62, -0.83), (0.8, 0.3, 0.02), "trim")
    for s in (-1, 1):   # the doors' inner cards: they shut what the skin leaves open behind the dents
        bx("DoorCard", (s * 0.815, 0.615, 0.04), (0.012, 0.275, 0.87), "b_seat")
    # the cargo deck, notched round the wheel houses
    edge = []
    for k in range(23):
        z = 0.95 + k * 0.05
        edge.append((0.53 if abs(z - AXZ) < 0.36 else c.side(0.62, z) - (0.011 if z < 1.83 else 0.075), z))
    poly = [(-x, z) for (x, z) in edge] + [(x, z) for (x, z) in reversed(edge)]
    plate("CargoDeck", poly, [], lambda u, v, w: tuple(c.warp((u, w, v))), 0.6, 0.62, "trim")
    wh = lambda z: AXY + 0.435 * math.sqrt(max(0.0, 1 - ((z - AXZ) / 0.435) ** 2))   # top of a wheel house
    for s in (-1, 1):   # the wheel houses, from inside
        bm = bmesh.new()
        A_, B_ = [], []
        for k in range(17):
            a = math.radians(20 + 140 * k / 16)
            y, z = AXY + 0.435 * math.sin(a), AXZ + 0.435 * math.cos(a)
            A_.append(bm.verts.new(V3((s * (c.side(y, z) - 0.011), y, z))))
            B_.append(bm.verts.new(V3((s * 0.52, y, z))))
        ctr = bm.verts.new(V3((s * 0.52, 0.49, AXZ)))
        for k in range(16):
            bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k]))
            bm.faces.new((B_[k], B_[k + 1], ctr))
        bm.normal_update()
        for f in bm.faces:
            if b2g(f.normal).dot(b2g(f.calc_center_median()) - Vector((s * 0.75, AXY, AXZ))) < 0:
                f.normal_flip()
        obj_from("WheelHouse", bm, ["b_inner"], sharp=40)
    # what the kids left: a blanket over the wheel house, the bear at the window, a flat beach ball, the cooler
    rings = []
    for k in range(13):
        z = 1.1 + 0.62 * k / 12
        h = max(wh(z), 0.69) + 0.012 + 0.008 * math.sin(k * 2.1)
        rings.append([(0.84, h - 0.02, z), (0.84, h, z), (0.7, h + 0.006, z), (0.56, h + 0.004, z), (0.5, h - 0.03, z), (0.485 + 0.012 * math.sin(k * 1.7), 0.635, z), (0.475, 0.63, z), (0.49, h - 0.025, z), (0.56, h - 0.02, z)])
    loft_rings("Blanket", rings, "b_blanket", sharp=50)
    for z in (1.16, 1.655):
        tb("BlanketStripe", (0.56, wh(z) + 0.013, z), (0.83, wh(z) + 0.013, z), 0.012, "b_blanket2", 6)
    at((0.655, 0.8, 1.3), yaw=-78, roll=9)   # the bear faces out of the window
    fur = "b_bear"
    b_blob("Bear", (0, 0.105, 0), (0.085, 0.115, 0.075), fur, 18, 10)
    b_blob("BearBelly", (0, 0.1, -0.03), (0.058, 0.08, 0.054), "b_bear_lt", 16, 8)
    b_blob("BearHead", (0, 0.275, -0.005), (0.083, 0.075, 0.074), fur, 20, 10)
    b_blob("BearMuzzle", (0, 0.258, -0.065), (0.036, 0.029, 0.032), "b_bear_lt", 14, 8)
    b_blob("BearNose", (0, 0.27, -0.095), (0.012, 0.009, 0.008), "b_bear_dk", 10, 6)
    for s in (-1, 1):
        b_blob("BearEar", (s * 0.066, 0.34, 0.0), (0.03, 0.03, 0.016), fur, 14, 6)
        b_blob("BearEarIn", (s * 0.066, 0.34, -0.012), (0.018, 0.018, 0.01), "b_bear_lt", 10, 6)
        b_blob("BearArm", (s * 0.095, 0.15, -0.022), (0.03, 0.07, 0.034), fur, 12, 6)
        b_blob("BearLeg", (s * 0.06, 0.032, -0.085), (0.037, 0.037, 0.075), fur, 12, 6)
        b_blob("BearPaw", (s * 0.06, 0.035, -0.152), (0.025, 0.026, 0.013), "b_bear_lt", 12, 6)
        b_blob("BearBow", (s * 0.028, 0.2, -0.075), (0.027, 0.017, 0.011), "b_ribbon", 10, 6)
    b_blob("BearKnot", (0, 0.2, -0.083), (0.011, 0.011, 0.01), "b_ribbon", 10, 6)
    b_blob("BearEye", (0.03, 0.293, -0.072), (0.0095, 0.0095, 0.007), "b_bear_dk", 10, 6)
    for a in (45, -45):   # the other eye is a stitched cross
        bx("BearStitch", (-0.03, 0.293, -0.0735), (0.013, 0.003, 0.004), "b_bear_dk", roll=a)
    at()

    def flop(p):   # the air went out: the top fell in, the rest settled
        y = p[1] if p[1] > 0 else p[1] * 0.75
        if p[1] > 0:
            y -= 0.1 * math.exp(-((p[0] - 0.02) ** 2 + (p[2] + 0.02) ** 2) / 0.0065) + 0.02
        k = 1 + 0.1 * b_smooth(0.09, 0.0, p[1]) + 0.03 * math.sin(math.atan2(p[2], p[0]) * 5)
        return (p[0] * k, y, p[2] * k)
    bo = Vector((0.15, 1.063, 1.65))
    at(tuple(bo), yaw=15, roll=12)
    o = b_blob("Ball", (0, 0, 0), (0.13, 0.13, 0.13), "b_ball1", 30, 14, deform=flop)
    at()
    for k in ("b_ball2", "b_ball3"):
        o.data.materials.append(mat(k))
    inv = _rot(15, 0, 12).inverted()
    for p in o.data.polygons:
        q = inv @ (b2g(p.center) - bo)
        p.material_index = (0, 1, 2, 1, 0, 1)[int((math.atan2(q.z, q.x) + math.pi) / (2 * math.pi) * 6 - 1e-6) % 6]
    rb("Cooler", -0.12, 0.36, 0.62, 0.86, 1.12, 1.42, 0.025, "b_cooler")
    rb("CoolerLid", -0.13, 0.37, 0.86, 0.91, 1.11, 1.43, 0.02, "b_cooler_lid")
    sweep_tube("CoolerGrip", [(-0.135, 0.8, 1.27), (-0.14, 0.94, 1.24), (-0.1, 0.955, 1.235), (0.34, 0.955, 1.235), (0.38, 0.94, 1.24), (0.375, 0.8, 1.27)], 0.009, "steel", 8)
    at((0.15, 0.62, 1.66), yaw=12)
    rb("Box", -0.2, 0.2, 0.0, 0.36, -0.17, 0.17, 0.008, "b_wood_lt")
    at()


def b_rack(c):
    """The roof rack and the suitcase that burst on it (kept inside the old model's 0.55 x 0.55
    load, under 1.75)."""
    zs = [0.08 + 1.5 * k / 12 for k in range(13)]
    for s in (-1, 1):
        x = s * 0.535
        pts = [(x, c.topy(x, zs[0] - 0.06) + 0.004, zs[0] - 0.06)] + [(x, c.topy(x, z) + 0.05, z) for z in zs] + [tuple(c.warp((x, c.topy(x, 1.66) + 0.004, 1.66)))]
        sweep_tube("RoofRail", pts, 0.0125, "b_trim", 10)
        for z in (0.12, 0.58, 1.05, 1.5):
            y = c.topy(x, z)
            slab("RailFoot", rrect(z - 0.036, z + 0.036, y - 0.012, y + 0.053, 0.014, n=1, rb=0.002), lambda u, v, w: (w, v, u), x - 0.019, x + 0.019, "b_rim_dk")
    for k, z in enumerate((0.2, 0.42, 0.72, 1.02, 1.36)):
        y = c.topy(0.535, z) + 0.05
        pts = []
        for j in range(11) if k == 4 else (0, 10):
            x = -0.535 + 1.07 * j / 10
            b = math.exp(-((x - 0.2) / 0.21) ** 2) if k == 4 else 0.0   # the last one is bent
            pts.append((x, y + 0.007 - 0.014 * b, z + 0.05 * b))
        sweep_tube("RoofBar", pts, 0.0095, "b_trim", 8)
    y0 = c.topy(0.535, 0.6) + 0.05 + 0.0165 - 0.002   # on top of the bars
    for j in range(5):   # slats along the roof under the load
        x = -0.4 + 0.2 * j
        ys = c.topy(x, 0.8)
        bx("RoofSlat", (x, ys + 0.002, 0.8), (0.016, 0.0085, 0.66), "b_trim")
    # the suitcase: a hard shell sprung open, lid up on the clothes
    X0, X1, Z0, Z1 = -0.295, 0.245, 0.455, 0.845
    H = y0 + 0.085
    foot = rrect(X0, X1, Z0, Z1, 0.045)
    ring = lambda y, d, dz=0.0: [(x, y, z - dz) for (x, z) in offset2d(foot, d)]
    loft_rings("CaseTray", [ring(*q) for q in ((y0, 0.014), (y0 + 0.008, 0.004), (y0 + 0.02, 0.0), (H, 0.0), (H, 0.01), (H - 0.03, 0.011))], "b_case", sharp=45)
    loft_rings("CaseRim", [ring(*q) for q in ((H - 0.012, -0.0065), (H - 0.0095, -0.0075), (H + 0.004, -0.0075), (H + 0.007, -0.0065), (H + 0.007, 0.004), (H - 0.012, 0.004), (H - 0.012, -0.0065))], "b_trim", cap=False, sharp=45)
    for (x, y, z, rx, ry, rz, mk) in ((-0.16, 0.085, 0.6, 0.12, 0.045, 0.115, "b_shirt"), (0.05, 0.08, 0.63, 0.14, 0.04, 0.15, "b_shirt3"), (0.16, 0.085, 0.56, 0.07, 0.04, 0.085, "b_shirt2"),
                                      (-0.1, 0.08, 0.75, 0.15, 0.035, 0.07, "b_shirt2"), (0.14, 0.08, 0.76, 0.08, 0.035, 0.06, "b_shirt")):
        b_blob("Clothes", (x, y0 + y, z), (rx, ry, rz), mk, 16, 6, deform=lambda p, x=x: (p[0], p[1] * (1 + 0.25 * math.sin(p[0] * 55 + p[2] * 34 + x * 20)), p[2]))
    at((0.0, H + 0.008, Z1 - 0.004), pitch=8, roll=1.5)   # the lid, hinged at the back
    L = Z1 - Z0
    loft_rings("CaseLid", [ring(y, d, Z1) for (y, d) in ((0.0075, 0.012), (0.0075, 0.0), (0.048, 0.0), (0.06, 0.005), (0.066, 0.016))], "b_case", sharp=45)
    loft_rings("CaseLidRim", [ring(y, d, Z1) for (y, d) in ((0.0, 0.006), (0.0, -0.0065), (0.009, -0.0065), (0.012, 0.002), (0.0, 0.006))], "b_trim", cap=False, sharp=45)
    for sx in (X0 + 0.05, X1 - 0.05):   # leather corners
        for q in (-L + 0.05, -0.05):
            rb("CaseCorner", sx - 0.057, sx + 0.057, 0.03, 0.0725, q - 0.057, q + 0.057, 0.03, "b_leather")
    slab("CaseLabel", b_circ(0.1, -0.2, 0.05, 20), lambda u, v, w: (u, w, v), 0.05, 0.0725, "b_shirt2")
    slab("CaseLabel", rrect(-0.2, -0.08, -0.29, -0.22, 0.008), lambda u, v, w: (u, w, v), 0.05, 0.0725, "b_shirt")
    at()
    for x in (-0.17, 0.12):   # latches, open
        rb("Latch", x - 0.022, x + 0.022, H - 0.045, H - 0.012, Z0 - 0.0145, Z0 + 0.004, 0.005, "b_brass")
    sweep_tube("CaseHandle", [(-0.085, H - 0.03, Z0 + 0.004), (-0.08, H - 0.034, Z0 - 0.022), (-0.06, H - 0.04, Z0 - 0.03), (0.01, H - 0.04, Z0 - 0.03), (0.03, H - 0.034, Z0 - 0.022), (0.035, H - 0.03, Z0 + 0.004)], 0.0085, "b_leather", 8)
    # a sleeve hanging out over the side, down on the roof
    path = [(0.17, H + 0.012, 0.66), (0.235, H + 0.012, 0.665), (0.262, H - 0.004, 0.668), (0.272, H - 0.05, 0.672), (0.274, y0 - 0.005, 0.676), (0.28, y0 - 0.045, 0.68),
            (0.31, c.topy(0.31, 0.68) + 0.016, 0.684), (0.37, c.topy(0.37, 0.69) + 0.014, 0.69), (0.42, c.topy(0.42, 0.7) + 0.013, 0.7)]
    rings = []
    for k, p in enumerate(path):
        t = (Vector(path[min(k + 1, len(path) - 1)]) - Vector(path[max(k - 1, 0)])).normalized()
        nrm = Vector((-t.y, t.x, 0)).normalized()
        w = 0.045 + 0.006 * math.sin(k * 1.9) - (0.008 if k > 6 else 0)
        rings.append([tuple(Vector(p) + Vector((0, 0, w * math.cos(q))) + nrm * 0.0105 * math.sin(q) * (1 + 0.3 * math.sin(3 * q + k))) for q in [2 * math.pi * i / 12 for i in range(12)]])
    loft_rings("Sleeve", rings, "b_shirt", sharp=60)
    # the bed roll in front of it, tied on
    r, zr = 0.062, 0.37
    yr = y0 + r - 0.003
    revolve("BedRoll", [(-0.295, 0.02), (-0.295, r - 0.008), (-0.285, r), (-0.17, r), (-0.15, r - 0.007), (-0.13, r), (0.08, r), (0.1, r - 0.007), (0.12, r), (0.235, r), (0.245, r - 0.008), (0.245, 0.02)], (0, yr, zr), "x", "b_roll", 24)
    for (x, s) in ((-0.295, -1), (0.245, 1)):   # its wound ends
        pts = []
        for k in range(40):
            q = 0.006 + (r - 0.016) * k / 39
            pts.append((x + s * 0.001, yr + q * math.sin(k * 0.42), zr + q * math.cos(k * 0.42)))
        sweep_tube("RollSpiral", pts, 0.004, "b_roll_in", 3)
    for x in (-0.15, 0.1):
        hoop("RollStrap", [(-0.012, r - 0.011), (0.012, r - 0.011), (0.012, r + 0.0015), (-0.012, r + 0.0015)], (x, yr, zr), "x", "b_strap", 24)
    # the strap that held the case has let go: one end still on the bar, its tail over the roof
    end = []
    for k in range(15):
        t = k / 14
        x, z = -0.36 - 0.05 * math.sin(t * 5), 0.72 + 0.48 * t
        y = c.topy(x, z) + 0.013 + (0.06 * (1 - t / 0.12) if t < 0.12 else 0.0)
        end.append([(x + dx, y + dy, z) for (dx, dy) in ((-0.014, -0.003), (0.014, -0.003), (0.014, 0.004), (-0.014, 0.004))])
    loft_rings("LooseStrap", end, "b_strap", sharp=40)
    hoop("StrapLoop", [(-0.014, 0.016), (0.014, 0.016), (0.014, 0.01), (-0.014, 0.01)], (-0.365, c.topy(0.535, 0.72) + 0.057, 0.72), "x", "b_strap", 14)


def b_leaves(c):
    """Dead leaves where the wind leaves them: along the cowl, behind the rack, on the hood."""
    rnd = random.Random(52)
    spots = [(rnd.uniform(-0.68, 0.68), -0.9 - abs(rnd.gauss(0, 0.035))) for _ in range(14)]
    spots += [(rnd.uniform(0.3, 0.5), rnd.uniform(0.8, 1.3)) for _ in range(4)] + [(0.52, -1.5), (-0.2, -1.3), (-0.55, -1.15), (0.6, -1.05)]
    out = [(0, -1.2), (0.45, -0.6), (0.6, 0.0), (0.4, 0.6), (0.0, 1.3), (-0.4, 0.6), (-0.6, 0.0), (-0.45, -0.6)]
    for i, (x, z) in enumerate(spots):
        s = rnd.uniform(0.018, 0.03)
        at((x, c.topy(x, z) + 0.005, z), yaw=rnd.uniform(0, 360), pitch=rnd.uniform(-14, 14), roll=rnd.uniform(-14, 14))
        bm = bmesh.new()
        lo, hi = (bm.verts.new(V3((0, q, 0))) for q in (-0.002, 0.004))
        A_ = [bm.verts.new(V3((u * s, 0.004 + 0.3 * abs(u) * s, v * s))) for (u, v) in out]   # cupped along the vein
        B_ = [bm.verts.new(V3((u * s, 0.3 * abs(u) * s, v * s))) for (u, v) in out]
        for k in range(8):
            j = (k + 1) % 8
            bm.faces.new((A_[k], A_[j], hi))
            bm.faces.new((B_[j], B_[k], lo))
            bm.faces.new((A_[k], B_[k], B_[j], A_[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        obj_from("Leaf", bm, ["b_leaf%d" % (1 + i % 3)], sharp=30)
        at()
