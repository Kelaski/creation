# More tools for the hand-shaped props, after meshkit.py and carkit.py: skins from any rings,
# hollow pipes, lettering that follows a curved surface, dents, stains on the ground, grime.


def dense_rrect(u0, u1, v0, v1, r, n=5, ku=8, kv=8):
    """rrect with ku / kv steps along its straight sides (the same count for every size, so rings
    of it can be lofted and cut)."""
    p = rrect(u0, u1, v0, v1, r, n)
    out = []
    for c in range(4):
        arc = p[c * (n + 1):(c + 1) * (n + 1)]
        nxt = p[((c + 1) * (n + 1)) % len(p)]
        k = kv if c % 2 == 0 else ku
        out += arc + [(arc[-1][0] + (nxt[0] - arc[-1][0]) * i / k, arc[-1][1] + (nxt[1] - arc[-1][1]) * i / k) for i in range(1, k)]
    return out


def skin(rings, closed=True, cap0=False, cap1=False):
    """A one-sided skin through rings of Godot points (equal counts), as a triangulated bmesh with
    its normals outwards: cut it with opening() / panel_gap(), then shell()."""
    bm = bmesh.new()
    R = [[bm.verts.new(V3(p)) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(R, R[1:]):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for (on, r, rv) in ((cap0, rings[0], R[0]), (cap1, rings[-1], R[-1])):
        if on:
            c = bm.verts.new(V3(tuple(sum(p[k] for p in r) / len(r) for k in range(3))))
            for i in range(n):
                bm.faces.new((rv[i], rv[(i + 1) % n], c))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mid = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    if sum((f.calc_center_median() - mid).dot(f.normal) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update()
    return bm


def shell(base, bm, mk, inner="inner", t=0.014, rim=None, sharp=50.0):
    """skin() given thickness inwards: outside mk, inside inner, the cut edges rim."""
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    o = obj_from(base, bm, [mk, inner, rim or mk], sharp=sharp)
    thicken(o, t)
    return o


def move(bm, f):
    """Moves every vertex of a bmesh: f(p, n) -> p, in Godot space."""
    bm.normal_update()
    new = {v: f(b2g(v.co), b2g(v.normal)) for v in bm.verts}
    for v, p in new.items():
        v.co = g2b(p)
    bm.normal_update()


def dent(bm, dents):
    """Presses dents [(center, radius, depth)] in along the normals (negative depth: a bulge)."""
    def f(p, n):
        d = 0.0
        for (c, r, dep) in dents:
            q = (p - Vector(c)).length / r
            if q < 1:
                d += dep * (1 - q * q) ** 2
        return p - n * d
    move(bm, f)


def pipe(base, path, r, mk, t=0.012, depth=0.18, sides=16, start=False, inner="oil"):
    """A tube along a path, really hollow at its far end (and at its start): open depth deep."""
    path = [Vector(p) for p in path]
    m = len(path)
    d0 = (path[1] - path[0]).normalized()
    u = d0.cross(Vector((0, 1, 0)) if abs(d0.y) < 0.9 else Vector((1, 0, 0))).normalized()
    fr = []
    for k in range(m):   # the frame is carried along, so a bend never twists
        d = (path[min(k + 1, m - 1)] - path[max(k - 1, 0)]).normalized()
        u = (u - d * u.dot(d)).normalized()
        fr.append((path[k], u.copy(), d.cross(u), d))

    def ring(f, rr, off=0.0):
        c, u_, v_, d_ = f
        return [tuple(c + d_ * off + (u_ * math.cos(2 * math.pi * i / sides) + v_ * math.sin(2 * math.pi * i / sides)) * rr) for i in range(sides)]
    out = [ring(f, r) for f in fr]
    ends = [(fr[-1], -1)]
    if start:
        out = [ring(fr[0], r - t, depth), ring(fr[0], r - t)] + out
        ends.append((fr[0], 1))
    out += [ring(fr[-1], r - t), ring(fr[-1], r - t, -depth)]
    for (f, s) in ends:   # dark at the bottom of the bore
        sweep_tube(base + "Bore", [tuple(f[0] + f[3] * s * (depth - 0.012)), tuple(f[0] + f[3] * s * (depth + 0.004))], r - t * 0.75, inner, sides)
    return loft_rings(base, out, mk)


def text_on(base, s, size, place, depth, mk, bold=0.0, L=0.06):
    """Lettering that follows a curved surface: split fine first, then laid on by place(u, v, w)."""
    keep = _XF[0]
    _XF[0] = None
    o = text_mesh(base, s, size, lambda u, v, w: (u, v, w), depth, mk, bold, res=6)
    _XF[0] = keep
    densify(o, L)
    for v in o.data.vertices:
        q = b2g(v.co)
        v.co = V3(place(q.x, q.y, q.z))
    want = (Vector(V3(place(0, 0, 1))) - Vector(V3(place(0, 0, 0)))).normalized()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    if sum(f.normal.dot(want) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    return o


def blot(base, c, rx, rz, seed, mk, h=0.03, rough=0.25, sides=72, yaw=0.0):
    """Something spilled or piled flat on the ground: a low dome with a wandering edge (3 cm
    high, or it flickers with the road)."""
    R = _rot(yaw)
    out = []
    for (f, up) in ((1.0, 0.0), (0.985, 0.6), (0.95, 0.85), (0.7, 1.0), (0.35, 1.0)):
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            q = Vector((math.cos(a), math.sin(a), 0.0))
            w = 1 + rough * (noise.noise(q * 1.3 + Vector((seed, 0, 0))) + 0.5 * noise.noise(q * 3.1 + Vector((0, seed, 0))))
            ring.append(tuple(R @ Vector((q.x * rx * w * f, 0.0, q.y * rz * w * f)) + Vector((c[0], c[1] + up * h, c[2]))))
        out.append(ring)
    return loft_rings(base, out, mk, sharp=60)


def grime(o, keys, seed=0, low=None, low_h=0.14, patch=0.5, fade=None, fade_at=0.72, streaks=(), dust=None, stain="stain", rust="rust", k=3.0, extra=(), inner=None, L=0.06):
    """Wear on painted metal: keys are the slots it may cover. low: the height rust climbs from,
    low_h high; patch: how rare the bare patches are; fade: the sun-bleached tone on faces looking
    up; streaks: [(point, length, half width)] runs straight down; dust: (key, height) settled low."""
    densify(o, L)

    def base(p, n, more):
        v = N3(p, k, 11 + seed) + 0.3 * N3(p, k * 3, 4 + seed) - patch + more
        if low is not None:
            v = max(v, low + low_h * (0.75 + 1.1 * N3(p, k * 0.8, 1 + seed) + 0.35 * N3(p, k * 2.8, 3 + seed)) + more * 0.6 - p.y)
        for (c, ln, w) in streaks:
            dy = c[1] - p.y
            if -0.02 < dy < ln:
                d = math.hypot(p.x - c[0], p.z - c[2]) + 0.01 * math.sin(p.y * 23 + c[0] * 7)
                v = max(v, w * (1 - max(0.0, dy) / ln) ** 0.7 * (1 + more * 8) - d)
        return v
    rules = list(extra)
    every = list(keys) + [e[0] for e in extra]
    if fade:
        rules.append((fade, lambda p, n: n.y - fade_at + 0.3 * N3(p, 1.5, 7 + seed), list(every)))
        every.append(fade)
    if dust:
        rules.append((dust[0], lambda p, n: dust[1] * (1 + 0.8 * N3(p, 2.2, 20 + seed)) - p.y, list(every)))
        every.append(dust[0])
    rules.append((stain, lambda p, n: base(p, n, 0.07), list(every)))
    rules.append((rust, lambda p, n: base(p, n, 0.0), every + [stain]))
    paint_rules(o, rules, inner=inner)


def gap(bm, f, cand, g=0.005, depth=0.02):
    """panel_gap() on a skin of any coarseness: split finer along the line first."""
    for L in (0.08, 0.045):
        near = [e for e in bm.edges if e.calc_length() > L and min(abs(f(b2g(v.co))) for v in e.verts) < e.calc_length() and cand(e.link_faces[0])]
        if near:
            bmesh.ops.subdivide_edges(bm, edges=near, cuts=1)
            bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    return panel_gap(bm, f, cand, g, depth)


class sub:
    """with sub(origin, yaw, pitch, roll): a frame inside the current at() frame (at() itself
    always starts from the world, and carkit's bench() ends with it: wrap that in sub() too)."""

    def __init__(s, origin=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        s.o, s.r = Vector(origin), _rot(yaw, pitch, roll)

    def __enter__(s):
        s.keep = _XF[0]
        R, o = s.keep or (_rot(), Vector((0.0, 0.0, 0.0)))
        _XF[0] = (R @ s.r, R @ s.o + o)

    def __exit__(s, *a):
        _XF[0] = s.keep


class world:
    """with world(): pieces made from finished skins (trim_loop round an opening) are already in
    world space and must not be turned again."""

    def __enter__(s):
        s.keep = _XF[0]
        _XF[0] = None

    def __exit__(s, *a):
        _XF[0] = s.keep


def rust_on(o, base, seed, level=0.3, low=None, k=4.0, L=0.085, stain="stain", rust="rust"):
    """carkit's rusty() with its mesh density set by L: coarser for big plain parts."""
    densify(o, L)

    def f(p, more):
        a = N3(p, k, seed) + 0.35 * N3(p, k * 3, seed + 5) - level + more
        return a if low is None else a + 0.35 * max(0.0, 1 - (p.y - low) / 0.06)
    paint_rules(o, [(stain, lambda p, n: f(p, 0.1), [base]), (rust, lambda p, n: f(p, 0.0), [base, stain])])


def resharp(o, angle=45.0, thin=0.0012):
    """Hard edges by angle, but never at a sliver left by a paint cut: its own tilt means nothing."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0002)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        sliver = any(2 * f.calc_area() / max(1e-9, max(x.calc_length() for x in f.edges)) < thin for f in e.link_faces)
        e.smooth = len(e.link_faces) == 2 and (sliver or e.calc_face_angle(0.0) < math.radians(angle))
    bm.to_mesh(o.data)
    bm.free()


def fine(o, f, L=0.02, reach=0.06):
    """Splits the mesh finer where |f(p)| < reach, so a thin painted line there comes out true."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    for _ in range(7):
        val = {v: f(b2g(v.co)) for v in bm.verts}
        es = [e for e in bm.edges if e.calc_length() > L and (min(abs(val[v]) for v in e.verts) < reach or val[e.verts[0]] * val[e.verts[1]] < 0)]
        if not es:
            break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()


def lay(o, f, L=0.03):
    """Bends a finished flat piece, built in (u, v, w) with at() off (with world():), onto a curved
    surface: split fine, then every point through f(u, v, w). Nothing flat is left to cut into it."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(7):
        es = [e for e in bm.edges if e.calc_length() > L]
        if not es:
            break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    J = [Vector(V3(f(*p))) - Vector(V3(f(0, 0, 0))) for p in ((1e-3, 0, 0), (0, 1e-3, 0), (0, 0, 1e-3))]
    for v in bm.verts:
        q = b2g(v.co)
        v.co = V3(f(q.x, q.y, q.z))
    K = [Vector(V3(p)) for p in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    if J[0].cross(J[1]).dot(J[2]) * K[0].cross(K[1]).dot(K[2]) < 0:   # f mirrors: turn the faces back out
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    return o


def weeds(c, n, h, seed, r=0.05, mks=("leaf", "leaf_lt", "moss"), base="Weeds"):
    """A tuft of thin bent grass blades (closed, pointed, three-sided), leaning out from c."""
    rnd = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * (i + rnd.random() * 0.8) / n
        d = Vector((math.cos(a), 0, math.sin(a)))
        s = Vector((-d.z, 0, d.x))
        hh, rr, w = h * rnd.uniform(0.55, 1.0), r * rnd.uniform(0.15, 0.7), rnd.uniform(0.005, 0.008)
        out = h * rnd.uniform(0.15, 0.55)
        p0 = Vector(c) + d * rr
        rings = []
        for (t, k) in ((-0.06, 0.9), (0.35, 1.0), (0.7, 0.75), (1.0, 0.12)):
            q = p0 + d * out * max(t, 0) ** 2 + Vector((0, hh * (t - 0.18 * max(t, 0) ** 3), 0))
            rings.append([tuple(q + s * w * k), tuple(q - d * w * 0.5 * k), tuple(q - s * w * k), tuple(q + d * w * 0.35 * k)])
        loft_rings(base, rings, mks[i % len(mks)], sharp=80)


# --- rolled steel: one profile swept straight from a to b ---------------------------------------------
def i_poly(w, h, t=0.012):
    """An I-beam's section: flanges w wide (along u), h deep (along v)."""
    a, b, c = w / 2, h / 2, t / 2
    return [(-a, -b), (a, -b), (a, -b + t), (c, -b + t), (c, b - t), (a, b - t), (a, b), (-a, b), (-a, b - t), (-c, b - t), (-c, -b + t), (-a, -b + t)]


def c_poly(w, h, t=0.01):
    """A channel: its web h tall on v at u 0, the flanges reaching w along u."""
    b = h / 2
    return [(0, -b), (w, -b), (w, -b + t), (t, -b + t), (t, b - t), (w, b - t), (w, b), (0, b)]


def l_poly(w, h, t=0.008):
    """An angle: legs w along u and h along v from the corner at 0."""
    return [(0, 0), (w, 0), (w, t), (t, t), (t, h), (0, h)]


def beam(base, a, b, poly, u, mk, v=None, rust_=None, L=0.12):
    """poly swept from a to b; u (and v, or its cross) turn the section. rust_ = (seed, level)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = Vector(u)
    u = (u - d * u.dot(d)).normalized()
    w = Vector(v).normalized() if v else d.cross(u)
    o = loft_rings(base, [[tuple(p + u * s + w * t) for (s, t) in poly] for p in (a, b)], mk, sharp=25)
    weld(o)      # whichever way round the section was given
    if rust_:
        rust_on(o, mk, rust_[0], rust_[1], k=5, L=L)
    return o


def hexbolt(base, c, d, r, mk, h=None):
    """A hex head on a washer, seated at c, standing out along d."""
    d, c = Vector(d).normalized(), Vector(c)
    h, t = h or r * 1.1, max(r * 0.35, 0.0065)
    tb(base, tuple(c - d * 0.0018), tuple(c + d * t), r * 1.5, mk, 14)
    tb(base, tuple(c), tuple(c + d * (t + h)), r, mk, 6)


def flood_shade(base, c, aim, mk, white, glow, dead=False, r=0.17):
    """A spun reflector lamp: an enameled bell (really hollow) aimed along aim from its bulb at c,
    its neck and socket behind. The bulb glows unless dead."""
    d = Vector(aim).normalized()
    u = d.cross(Vector((0, 1, 0))).normalized()
    w = d.cross(u)

    def put(p, i=0, k=0):
        return tuple(Vector(c) + u * p[0] + w * p[2] + d * p[1])
    out = [(-0.135, 0.0), (-0.135, 0.032), (-0.07, 0.036), (-0.062, 0.052), (-0.045, 0.085), (0.0, 0.125), (0.05, r * 0.92), (0.085, r), (0.094, r + 0.008), (0.1, r + 0.004)]
    inn = [(0.094, r - 0.006), (0.052, r * 0.92 - 0.014), (0.002, 0.111), (-0.04, 0.074), (-0.052, 0.04), (-0.054, 0.0)]
    a = revolve(base, out + inn, (0, 0, 0), "y", mk, 32, deform=put)

    def inner_(p, n):      # the white enamel: faces that look back at the axis
        q = p - Vector(at_w)
        t = q.dot(d_w)
        rad = q - d_w * t
        return 1.0 if t > -0.056 and (n.dot(rad.normalized() if rad.length > 1e-5 else d_w) < -0.15 or (rad.length < 0.05 and t > -0.06 and n.dot(d_w) > 0.5)) else -1.0
    R_, o_ = _XF[0] or (_rot(), Vector((0.0, 0.0, 0.0)))
    at_w, d_w = R_ @ Vector(c) + o_, R_ @ d
    paint_rules(a, [(white, inner_, [mk])])
    b = a
    if not dead:
        bulb = [(-0.054, 0.0), (-0.054, 0.016), (-0.036, 0.018), (-0.02, 0.03), (0.0, 0.038), (0.02, 0.034), (0.034, 0.02), (0.039, 0.0)]
        revolve(base + "Bulb", bulb, (0, 0, 0), "y", glow, 18, deform=put)
    else:
        revolve(base + "Socket", [(-0.056, 0.0), (-0.056, 0.02), (-0.03, 0.02), (-0.03, 0.013), (-0.045, 0.012), (-0.045, 0.0)], (0, 0, 0), "y", "brass", 16, deform=put)
    return a, b


def weld(o, d=1e-4):
    """Joins doubled vertices, so a loop of rings closes on itself."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    return o


def board_frame(BX, BY0, BY1, paint, sheet, wood, seed=2, level=0.0):
    """An advertising board: the Board itself (BoardKit paints it and stands its letters 3 cm in
    front; face at z -0.30), a pressed molding mitred round it, its timber core, and a rusting
    corrugated sheet for a back (to z -0.06). The frame is 0.15 wider and taller each way."""
    FY0, FY1, HW = BY0 - 0.13, BY1 + 0.13, BX + 0.13
    ob("Board", (0.0, (BY0 + BY1) / 2, -0.275), (BX, (BY1 - BY0) / 2, 0.025), "board_white")
    mold = [(0.0, -0.2), (0.0, -0.302), (0.012, -0.316), (0.03, -0.318), (0.05, -0.306), (0.085, -0.306), (0.1, -0.318), (0.13, -0.318), (0.146, -0.305), (0.15, -0.285), (0.15, -0.07), (0.14, -0.06), (0.05, -0.06)]
    rings = [[(sx * (BX + e), (BY1 if sy > 0 else BY0) + sy * e, z) for (e, z) in mold] for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    o = weld(loft_rings("Molding", rings, paint, cap=False, sharp=35))
    densify(o, 0.13)
    rim = lambda p, k: 0.95 * N3(p, 3.5, seed) + 0.4 * N3(p, 11, 5) - 0.42 + level + k + 0.25 * max(0.0, 1 - (p.y - FY0) / 0.5)
    paint_rules(o, [("stain", lambda p, n: rim(p, 0.08), [paint]), ("rust", lambda p, n: rim(p, -0.04), [paint, "stain"])])
    n = int(HW * 61)
    pts = [(-HW + 0.06 + (2 * HW - 0.12) * i / n, -0.085 + 0.013 * math.sin(i * math.pi / 2 + 0.4)) for i in range(n + 1)]
    bm = skin([[(x, y, z) for (x, z) in pts] for y in (FY0 + 0.05, FY0 + 1.2, (FY0 + FY1) / 2, FY1 - 1.2, FY1 - 0.05)], closed=False)
    if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:     # an open sheet: this one faces back (+z)
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from("BackSheet", bm, [sheet], sharp=60)
    thicken(o, 0.006)
    densify(o, 0.45)
    run = lambda p: N3((p.x * 3.4, p.y * 0.7, 0), 1.0, 2 + seed) + 0.3 * N3(p, 7, 5) + 0.036 * ((BY0 + BY1) / 2 - p.y) + level
    paint_rules(o, [("stain", lambda p, n: run(p) - 0.2, [sheet]), ("rust", lambda p, n: run(p) - 0.36, [sheet, "stain"])])
    rb("Core", -BX - 0.02, BX + 0.02, BY0 - 0.02, BY1 + 0.02, -0.252, -0.1, 0.0, wood)


def paper_flap(x, y, sx, sy, a, b, seed, z=-0.3, old="wall_mustard", lift=0.1, paper="paper"):
    """A torn corner at (x, y): the older sheet under it, and the top sheet's flap curling off.
    sx, sy: which way the board lies from the corner; a, b: how far the tear runs along x and y."""
    n = 22
    edge = []
    for i in range(n + 1):
        t = i / n
        j = 0.16 * N3((t * 2.2, seed, 0), 1.0, seed) + 0.03 * math.sin(t * 17 + seed)
        m = math.sin(math.pi * t) ** 0.5
        edge.append((a * (1 - t) * (1 + 0.35 * m * t) * (1 + j * m), b * t * (1 + 0.35 * m * (1 - t)) * (1 + j * m)))
    e = 0.008       # tucked under the molding
    P_ = [(x + sx * p, y + sy * q) for (p, q) in [(-e, -e), (edge[0][0], -e)] + edge + [(-e, edge[-1][1])]]
    ar = sum(P_[i][0] * P_[(i + 1) % len(P_)][1] - P_[(i + 1) % len(P_)][0] * P_[i][1] for i in range(len(P_)))
    P_ = P_ if ar > 0 else P_[::-1]
    slab("OldSheet", P_, lambda u, v, w: (u, v, z - w), -0.003, 0.0068, old)
    # the flap: the torn paper rolled back on itself along the tear, widest in the middle
    d = Vector((b, a)).normalized()
    rows = []
    for k in range(13):
        ang = 4.2 * k / 12
        row = []
        for i, (p, r) in enumerate(edge):
            rad = 0.006 + lift * 0.34 * math.sin(math.pi * i / n) ** 0.7 * (1 + 0.25 * math.sin(i * 0.9 + seed)) * (1 - 0.25 * k / 12)
            off = rad * math.sin(ang)
            row.append((x + sx * (p + d.x * (0.002 + off)), y + sy * (r + d.y * (0.002 + off)), z - 0.0045 - rad * (1 - math.cos(ang))))
        rows.append(row)
    bm = skin(rows, closed=False)
    thicken(obj_from("Flap", bm, [paper], sharp=80), 0.004)


def pigeon(c, yaw, mk="stone_dk", beak="amber", leg="red_dk"):
    with sub(c, yaw=yaw):
        prof = [(-0.15, 0.06, 0.018, 0.006), (-0.1, 0.07, 0.03, 0.014), (-0.05, 0.078, 0.046, 0.034), (0.0, 0.085, 0.056, 0.05), (0.05, 0.1, 0.052, 0.054), (0.085, 0.125, 0.036, 0.046), (0.105, 0.155, 0.026, 0.034), (0.12, 0.18, 0.027, 0.03), (0.14, 0.19, 0.022, 0.022), (0.155, 0.188, 0.008, 0.009)]
        loft_rings("Bird", [[(w * math.cos(q * math.pi / 7), y + h * math.sin(q * math.pi / 7), -z) for q in range(14)] for (z, y, w, h) in prof], mk, sharp=70)
        tb("BirdBeak", (0, 0.186, -0.15), (0, 0.178, -0.185), 0.009, beak, 8, r1=0.002)
        for s in (-1, 1):
            tb("BirdLeg", (s * 0.02, 0.05, 0.0), (s * 0.022, -0.004, -0.005), 0.005, leg, 6)
            rb("BirdFoot", s * 0.022 - 0.012, s * 0.022 + 0.012, -0.004, 0.005, -0.03, 0.01, 0.002, leg)
            tb("BirdEye", (s * 0.02, 0.196, -0.128), (s * 0.028, 0.197, -0.129), 0.006, beak, 8)


def smooth_path(P, k=5):
    """A round-cornered run through P (Catmull-Rom), for pipes and goosenecks."""
    P = [Vector(p) for p in P]
    Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        m0, m1 = (c - a) / 2, (d - b) / 2
        L = (c - b).length
        for m, q in ((m0, 0), (m1, 1)):      # no overshoot next to a long run
            if m.length > 1.2 * L:
                m *= 1.2 * L / m.length
        for j in range(k):
            t = j / k
            h = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
            out.append(tuple(b * h[0] + m0 * h[1] + c * h[2] + m1 * h[3]))
    return out + [tuple(P[-1])]


def noback(o, d=(0, 0, 1)):
    """Drops the faces that look along d: the hidden back of something painted on a surface."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    d = Vector(d)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if b2g(f.normal).dot(d) > 0.9], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def paint_film(base, f, x0, x1, y0, y1, z, mk, L=0.05):
    """A film of paint on a wall facing -z: wherever f(x, y) > 0, on an even grid, so its torn
    edges come out crisp and without slivers."""
    nx, ny = max(1, round((x1 - x0) / L)), max(1, round((y1 - y0) / L))
    bm = bmesh.new()
    V = [[bm.verts.new(V3((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            q = [V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]]
            for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
                bm.faces.new([q[k] for k in t])
    bm.normal_update()
    if b2g(bm.faces[:][0].normal).z > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    g = lambda p, *_n: f(p.x, p.y)
    cut(bm, g, lambda *a: True)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if g(b2g(q.calc_center_median())) <= 0], context="FACES")
    flat = [q for q in bm.faces if b2g(q.normal).dot(Vector((0, 0, -1))) > 0.99]
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
    return obj_from(base, bm, [mk], sharp=60)


def field_stones(base, x0, x1, y0, y1, place, size, seed, mks, gap=0.012, proud=0.03, skip=None):
    """Fieldstone facing on the rectangle x0..x1, y0..y1: irregular domed stones that fill it, with
    mortar joints between. place(u, v, w): w 0 is the face, stones stand up to `proud` out of it."""
    nx, ny = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / (size * 0.72)))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    P = {}
    for j in range(-1, ny + 1):
        for i in range(-1, nx + 1):
            k = (i + 2) * 7.3 + (j + 2) * 3.1 + seed
            P[(i, j)] = (x0 + dx * (i + 0.5 + (0.5 if j % 2 else 0.0) * (1 if nx > 2 else 0.4) - 0.25 + 0.62 * N3((k, 1.3, 0), 1.0, seed)), y0 + dy * (j + 0.5 + 0.6 * N3((k, 7.7, 0), 1.0, seed)))
    n = 0
    for (i, j), c in P.items():
        cell = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for (a, b), q in P.items():
            if (a, b) == (i, j) or abs(a - i) > 2 or abs(b - j) > 2:
                continue
            nrm = (q[0] - c[0], q[1] - c[1])
            L = math.hypot(*nrm)
            if L < 1e-6:
                continue
            m = ((q[0] + c[0]) / 2 * nrm[0] + (q[1] + c[1]) / 2 * nrm[1]) / L - gap / 2
            out = []
            for t in range(len(cell)):
                p, r = cell[t], cell[(t + 1) % len(cell)]
                dp, dr = (p[0] * nrm[0] + p[1] * nrm[1]) / L - m, (r[0] * nrm[0] + r[1] * nrm[1]) / L - m
                if dp <= 0:
                    out.append(p)
                if dp * dr < 0:
                    f = dp / (dp - dr)
                    out.append((p[0] + (r[0] - p[0]) * f, p[1] + (r[1] - p[1]) * f))
            cell = out
            if len(cell) < 3:
                break
        if len(cell) < 3:
            continue
        ar = sum(cell[t][0] * cell[(t + 1) % len(cell)][1] - cell[(t + 1) % len(cell)][0] * cell[t][1] for t in range(len(cell))) / 2
        cx, cy = sum(p[0] for p in cell) / len(cell), sum(p[1] for p in cell) / len(cell)
        if abs(ar) < size * size * 0.05 or (skip and skip(cx, cy)):
            continue
        pts = []
        for t in range(len(cell)):       # knock the corners off
            p, r = cell[t], cell[(t + 1) % len(cell)]
            pts += [(p[0] * 0.8 + r[0] * 0.2, p[1] * 0.8 + r[1] * 0.2), (p[0] * 0.2 + r[0] * 0.8, p[1] * 0.2 + r[1] * 0.8)]
        h = proud * (0.72 + 0.5 * abs(N3((cx * 3, cy * 3, seed), 1.0, 2)))
        rings = [[place(cx + (p[0] - cx) * s_, cy + (p[1] - cy) * s_, w) for p in pts] for (s_, w) in ((0.985, -0.03), (1.0, h * 0.3), (0.86, h * 0.86), (0.5, h))]
        o = weld(loft_rings(base, rings, mks[(i * 5 + j * 3 + int(seed)) % len(mks)], sharp=44))
        n += 1
    return n




def sack(base, c, r, h, seed, mk, tie="amber", sides=44, squash=(1.0, 1.0), lean=(0.0, 0.0), neck=True):
    """A tied garbage bag slumped at c: a lumpy belly, folds gathering up into the neck, the tuft
    above its tie. lean: how far the neck hangs over."""
    P = [(0.0, 0.0), (0.0, 0.72), (0.03, 0.88), (0.1, 0.97), (0.22, 1.0), (0.36, 0.985), (0.5, 0.93), (0.63, 0.82), (0.74, 0.66), (0.83, 0.48), (0.9, 0.3), (0.95, 0.18), (0.985, 0.12), (1.0, 0.105)]
    if neck:
        P += [(1.02, 0.1), (1.05, 0.13), (1.09, 0.2), (1.14, 0.25), (1.17, 0.22), (1.12, 0.12), (1.08, 0.0)]
    else:
        P += [(1.0, 0.0)]

    def put(p, i=0, k=0):
        t = p[1]
        a = math.atan2(p[2], p[0])
        q = math.hypot(p[0], p[2])
        u = (math.cos(a), math.sin(a))
        lump = 0.2 * N3((u[0] * 1.3 + seed, t * 2.0, u[1] * 1.3), 1.0, seed) + 0.1 * N3((u[0] * 3, t * 3.5, u[1] * 3 + seed), 1.0, 3)
        fold = 0.055 * math.sin(a * 9 + 2.4 * N3((u[0] * 2, t * 2, u[1] * 2), 1.0, seed + 1) * 3) * max(0.0, min(1.0, (t - 0.25) / 0.45))
        if t > 1.03:
            fold = 0.16 * math.sin(a * 5 + seed) * (t - 1.0) * 5
        g = q * (1 + (lump if q > 0.02 else 0) + fold * (1.2 if t < 1.0 else 1.6))
        m = max(0.0, t - 0.35) ** 1.5
        y = t * (1 + 0.1 * N3((u[0] * 1.5, seed, u[1] * 1.5), 1.0, 5) * (1 if 0.1 < t < 0.95 else 0))
        return (c[0] + r * squash[0] * g * u[0] + lean[0] * m, c[1] + h * y, c[2] + r * squash[1] * g * u[1] + lean[1] * m)
    o = revolve(base, P, (0, 0, 0), "y", mk, sides, deform=put, sharp=62)
    if neck and tie:
        n0, n1 = Vector(put((0.0, 1.0, 0.0))), Vector(put((0.0, 1.05, 0.0)))
        d = (n1 - n0).normalized()
        e = d.cross(Vector((0.3, 0, 1))).normalized()
        f = d.cross(e)
        R = r * 0.125 * max(squash)
        sweep_tube(base + "Tie", [tuple(n0 + (n1 - n0) * 0.35 + e * R * math.cos(t) + f * R * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]], 0.0065, tie, 8, closed=True)
        for s_ in (-1, 1):
            b = n0 + (n1 - n0) * 0.35 + e * R
            sweep_tube(base + "Tie", [tuple(b), tuple(b + e * 0.02 + f * 0.02 * s_), tuple(b + e * 0.03 + f * 0.035 * s_ - Vector((0, 0.025, 0)))], 0.005, tie, 6)
    return o


def board(base, a, b, w, t, up, mk, worn, seed=0, level=0.0, L=0.12, r=0.004, nails=()):
    """A sawn board from a to b, w wide and t thick, up = its wide face's normal; gray streaks
    run with the grain. nails: distances from a (two heads each)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    up = Vector(up)
    up = (up - d * up.dot(d)).normalized()
    s = d.cross(up)
    sec = rrect(-w / 2, w / 2, -t / 2, t / 2, min(r, t * 0.45), 1)
    n = max(1, round((b - a).length / L))
    o = weld(loft_rings(base, [[tuple(a.lerp(b, i / n) + s * u + up * v) for (u, v) in sec] for i in range(n + 1)], mk, sharp=35))
    if worn:
        def grain(p, n_):
            q = p - a_w
            return N3((q.dot(d_w) * 1.6 + seed, q.dot(s_w) * 26, seed * 1.7), 1.0, 3) + 0.35 * N3((q.dot(d_w) * 5, q.dot(s_w) * 50, seed), 1.0, 8) - 0.16 + level
        R_, o_ = _XF[0] or (_rot(), Vector((0.0, 0.0, 0.0)))
        a_w, d_w, s_w = R_ @ a + o_, R_ @ d, R_ @ s
        paint_rules(o, [(worn, grain, [mk])])
    for q in nails:
        for e in (-0.28, 0.28):
            c = a + d * q + s * (w * e) + up * (t / 2)
            tb(base + "Nail", tuple(c - up * 0.003), tuple(c + up * 0.0065), 0.0065, "rust", 8)
    return o


def leaf3(base, c, yaw, pitch, L, W, mk, droop=0.4, fold=0.25, n=5, t=0.003, tip=0.75, wave=0.0):
    """One leaf growing from c: out along yaw, up by pitch (degrees), drooping toward its tip,
    folded along its rib. tip: where it is widest is 1 - tip/2 of the way down."""
    R = []
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    x, y, a = 0.0, 0.0, math.radians(pitch)
    for i in range(n + 1):
        q = i / n
        w = W / 2 * (math.sin(math.pi * min(1.0, 0.06 + 0.94 * q ** tip)) ** 0.8 if i < n else 0.05)
        up = (-math.sin(a), math.cos(a))
        row = []
        for s in (-1, 0, 1):
            h = fold * w * abs(s) + (wave * W * math.sin(i * 2.4 + s * 1.7) if s else 0.0)
            px, py = x + up[0] * h, y + up[1] * h
            row.append((c[0] + px * cy + s * w * sy, c[1] + py, c[2] + px * sy - s * w * cy))
        R.append(row)
        x += L / n * math.cos(a)
        y += L / n * math.sin(a)
        a -= droop / n * 2
    bm = skin(R, closed=False)
    o = obj_from(base, bm, [mk], sharp=75)
    thicken(o, t)
    return weld(o)


def ball3(base, c, r, mk, sides=18, squash=1.0, ribs=0, rib=0.1, rings=8):
    """A ball, ribbed like a pumpkin if asked."""
    def put(p, i=0, k=0):
        if not ribs:
            return p
        a = math.atan2(p[2], p[0])
        f = 1 - rib * (1 - abs(math.sin(a * ribs / 2)) ** 0.6)
        d = 0.16 * r * max(0.0, 1 - math.hypot(p[0], p[2]) / (0.45 * r))
        return (p[0] * f, p[1] * (0.96 + 0.04 * f) - math.copysign(d, p[1]), p[2] * f)
    return revolve(base, [(-r * squash * math.cos(math.pi * i / rings), r * math.sin(math.pi * i / rings) if 0 < i < rings else 0.0) for i in range(rings + 1)], c, "y", mk, sides, deform=put, sharp=70)


def cloth(base, left, right, top, h, z, mk, seed, nx=12, ny=12, amp=0.03, t=0.005, hem=0.0):
    """Cloth hanging from a line: left(v), right(v) its edges at v of the way down (0..1), top(x) the
    height it hangs from; folds open up toward the hem."""
    R = []
    for j in range(ny + 1):
        v = j / ny
        a, b = left(v), right(v)
        row = []
        for i in range(nx + 1):
            u = i / nx
            x = a + (b - a) * u
            f = amp * (0.15 + 0.85 * v) * (math.sin(x * 21 + seed * 2.1 + v * 0.8) + 0.5 * math.sin(x * 43 + seed + v))
            row.append((x, top(x) - h * v - hem * v * math.sin(u * math.pi * 2 + seed) , z + f + 0.05 * v * v * math.sin(seed * 1.7)))
        R.append(row)
    bm = skin(R, closed=False)
    o = obj_from(base, bm, [mk], sharp=80)
    thicken(o, t)
    return weld(o)


def log3(base, c, yaw, L, r, seed, bark="wood_dk", cut="cardboard", ring="wood_lt", pitch=0.0, sides=18):
    """A sawn log lying at c (its middle) along local z, with bark ridges and ringed pale ends."""
    with sub(c, yaw=yaw, pitch=pitch):
        def put(p, i=0, k=0):
            a = math.atan2(p[1], p[0])
            f = 1 + 0.05 * math.sin(a * 3 + seed) + 0.06 * N3((math.cos(a) * 2.5 + seed, math.sin(a) * 2.5, p[2] * 3), 1.0, seed)
            return (p[0] * f, p[1] * f, p[2])
        n = 4
        revolve(base, [(-L / 2, 0.0)] + [(-L / 2 + L * i / n, r) for i in range(n + 1)] + [(L / 2, 0.0)], (0, 0, 0), "z", bark, sides, deform=put, sharp=45)
        for s in (-1, 1):
            e = s * L / 2
            q = [(e - s * 0.004, 0.0), (e - s * 0.004, r * 0.86), (e + s * 0.0065, r * 0.86), (e + s * 0.0065, 0.0)]
            o = revolve(base + "End", q if s > 0 else q[::-1], (0, 0, 0), "z", cut, sides, deform=put, sharp=45)
            hoop(base + "Ring", [(e + s * 0.006, r * 0.42), (e + s * 0.006, r * 0.52), (e + s * 0.0128, r * 0.52), (e + s * 0.0128, r * 0.42)], (0, 0, 0), "z", ring, sides)


def tin_sheet(base, x0, x1, p0, p1, mk, off=0.0, wave=0.12, amp=0.014, seed=0, level=0.0, rows=6, t=0.005):
    """A corrugated sheet from the line p0 = (y, z) up to p1, ridges running up the slope."""
    d = Vector((0, p1[0] - p0[0], p1[1] - p0[1]))
    n = Vector((0, d.z, -d.y)).normalized()
    if n.y < 0:
        n = -n
    k = max(6, round((x1 - x0) / wave * 6))
    R = []
    for j in range(rows + 1):
        q = Vector((0, p0[0], p0[1])) + d * (j / rows)
        R.append([tuple(q + Vector((x0 + (x1 - x0) * i / k, 0, 0)) + n * (off + amp * math.sin(2 * math.pi * (x0 + (x1 - x0) * i / k) / wave) + 0.006 * N3((i * 0.12, j * 0.6, seed), 1.0, 4))) for i in range(k + 1)])
    o = obj_from(base, skin(R, closed=False), [mk], sharp=70)
    thicken(o, t)
    weld(o)
    rust_on(o, mk, seed, level, k=3.4, L=0.16)
    return o


import mathutils.bvhtree


# ---- trees and bushes ---------------------------------------------------------------------------
def limb3(base, path, r0, r1, seed, mk="bark", sides=14, ridge=0.1, k=5.0, flare=(), flare_h=0.28, cap=0.0, step=0.12, pw=0.8, moss=None, moss_at=0.3):
    """A trunk or a branch along a smooth path, its bark running in ridges; flare: (angle in degrees,
    reach) of each root it spreads into at the foot; cap: how far its end is rounded over."""
    P = [Vector(p) for p in smooth_path(path, 8)]
    Q, acc = [P[0]], 0.0
    for a, b in zip(P, P[1:]):
        acc += (b - a).length
        if acc >= step or b is P[-1]:
            Q.append(b)
            acc = 0.0
    T = [(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized() for i in range(len(Q))]
    u = T[0].cross(Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))).normalized()
    rings, s = [], 0.0
    for i, c in enumerate(Q):
        u = (u - T[i] * u.dot(T[i])).normalized()
        v = T[i].cross(u)
        q = i / (len(Q) - 1)
        if i:
            s += (c - Q[i - 1]).length
        r = r0 + (r1 - r0) * q ** pw
        R = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            n = N3((math.cos(a) * k * 0.5 + seed, s * 0.9, math.sin(a) * k * 0.5), 1.0, seed) + 0.5 * N3((math.cos(a) * k, s * 1.6, math.sin(a) * k + seed), 1.0, seed + 3)
            w = r * (1 + ridge * 2 * n)
            d = u * math.cos(a) + v * math.sin(a)
            for (fa, fl) in flare:
                e = Vector((math.cos(math.radians(fa)), 0, math.sin(math.radians(fa))))
                w += fl * max(0.0, d.dot(e)) ** 7 * math.exp(-s / flare_h)
            R.append(tuple(c + d * w))
        rings.append(R)
    if cap:
        c, R = Q[-1], rings[-1]
        for (f, h) in ((0.75, 0.6), (0.35, 0.95)):
            rings.append([tuple(c + (Vector(p) - c) * f + T[-1] * cap * h) for p in R])
    o = weld(loft_rings(base, rings, mk, sharp=75))
    if moss:
        paint_rules(o, [(moss, lambda p, *_n: N3(p, 2.3, seed) + 0.35 * N3(p, 7.0, seed) - 0.04 - moss_at * p.y, [mk])])
    return o


def foliage(base, clumps, seed, L=0.22, W=0.14, dens=88.0, mks=("leaf_dk", "leaf", "leaf_lt"), core="leaf_dk", hang=0.45, out=0.38, fold=0.22, droop=0.12, bare=0.0, light=0.0):
    """A crown built leaf by leaf: every clump (centre, (rx, ry, rz)) is a dark heart under shingled
    leaves, darkest underneath, lightest on top. dens: leaves to the square meter; bare: share missing."""
    rnd = random.Random(seed)
    C = [(Vector(c), Vector(r if isinstance(r, tuple) else (r, r * 0.82, r))) for (c, r) in clumps]
    by = {m: bmesh.new() for m in mks}
    cells, gs = {}, max(L, W) * 0.7       # leaves already there: no two may share a plane (they would flicker)

    def clash(V, heart):
        ts = []
        for (a, b, c) in ((0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)):
            n = (V[b] - V[a]).cross(V[c] - V[a]).normalized()
            m = (V[a] + V[b] + V[c]) / 3
            ts.append((n, m))
            for q in (m, (V[a] + m) / 2, (V[b] + m) / 2, (V[c] + m) / 2):
                hit = heart.find_nearest(V3(tuple(q)))
                if hit[0] is not None and hit[3] < L * 0.25 and abs(b2g(hit[1]).dot(n)) > 0.985:
                    return None
        g = tuple(int(math.floor(x / gs)) for x in V[2])
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for (n2, m2) in cells.get((g[0] + dx, g[1] + dy, g[2] + dz), ()):
                        for (n, m) in ts:
                            if abs(n.dot(n2)) > 0.9985 and abs((m - m2).dot(n)) < 0.011 and (m - m2).length < gs:
                                return None
        return g, ts
    lo, hi = min(c.y - r.y for c, r in C), max(c.y + r.y for c, r in C)
    for q, (c, r) in enumerate(C):
        def put(p, i=0, k=0, c=c, q=q):
            d = Vector(p) - c
            return tuple(c + d * (1 + 0.16 * N3((d.x * 3 + q, d.y * 3, d.z * 3), 1.0, seed + q)))
        m = 7
        ho = revolve(base + "Heart", [(-r.y * 0.86 * math.cos(math.pi * i / m), r.x * 0.86 * math.sin(math.pi * i / m) if 0 < i < m else 0.0) for i in range(m + 1)], tuple(c), "y", core, 14, deform=put, sharp=80)
        hb = bmesh.new()
        hb.from_mesh(ho.data)
        heart = mathutils.bvhtree.BVHTree.FromBMesh(hb)
        hb.free()
        area = 4 * math.pi * ((r.x * r.y) ** 1.6 / 3 + (r.x * r.z) ** 1.6 / 3 + (r.y * r.z) ** 1.6 / 3) ** (1 / 1.6)
        N = int(area * dens)
        for i in range(N):
            y = 1 - 2 * (i + 0.5) / N
            a = i * 2.399963 + rnd.uniform(-0.25, 0.25)
            h = math.sqrt(max(0.0, 1 - y * y))
            s = Vector((h * math.cos(a), y, h * math.sin(a)))
            p = c + Vector((s.x * r.x, s.y * r.y, s.z * r.z)) * 0.84
            if any(j != q and (Vector(((p.x - d.x) / e.x, (p.y - d.y) / e.y, (p.z - d.z) / e.z))).length < 0.78 for j, (d, e) in enumerate(C)) or rnd.random() < bare:
                continue
            n = Vector((s.x / r.x, s.y / r.y, s.z / r.z)).normalized()
            for _try in range(5):
              t = n.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))) .normalized() + Vector((0, -hang, 0))
              t = (t - n * n.dot(t)).normalized()
              d = (t + n * out * rnd.uniform(0.5, 1.4)).normalized()
              up = (n - d * n.dot(d)).normalized()
              sd = d.cross(up)
              f = rnd.uniform(0.78, 1.22)
              l, w = L * f, W * f / 2
              V = [p, p + d * l * 0.42 + sd * w - up * fold * w, p + d * l * 0.46 + up * fold * w * 0.6, p + d * l * 0.42 - sd * w - up * fold * w, p + d * l - up * droop * l]
              ok = clash(V, heart)
              if ok:
                  break
            if not ok:
                continue
            cells.setdefault(ok[0], []).extend(ok[1])
            b = (0.55 * n.y + 0.6 * ((p.y - lo) / max(0.01, hi - lo) - 0.45) + rnd.uniform(-0.28, 0.28) + light)
            bm = by[mks[0] if b < -0.22 else (mks[2] if b > 0.42 else mks[1])]
            B = [bm.verts.new(V3(tuple(x))) for x in V]
            F = [bm.faces.new(x) for x in ((B[0], B[1], B[2]), (B[0], B[2], B[3]), (B[1], B[4], B[2]), (B[2], B[4], B[3]))]
            F[0].normal_update()
            if F[0].normal.dot(Vector(V3(tuple(p + up))) - Vector(V3(tuple(p)))) < 0:
                for x in F:
                    x.normal_flip()
    for m, bm in by.items():
        if bm.verts:
            obj_from(base, bm, [m], sharp=50)
        else:
            bm.free()


def recenter(y0, y1, keep=()):
    """Leans everything above y0 (fully from y1 up) so the model's box is centred on its origin."""
    obs = [o for o in S["coll"].objects if o.type == "MESH" and not o.name.endswith("only") and "-col" not in o.name]
    P = [b2g(v.co) for o in obs for v in o.data.vertices]
    dx = -(min(p.x for p in P) + max(p.x for p in P)) / 2
    dz = -(min(p.z for p in P) + max(p.z for p in P)) / 2
    for o in obs:
        for v in o.data.vertices:
            p = b2g(v.co)
            t = min(1.0, max(0.0, (p.y - y0) / (y1 - y0)))
            t = t * t * (3 - 2 * t)
            v.co = g2b((p.x + dx * t, p.y, p.z + dz * t))


def toadstools(L, seed, stem="cream", cap="beige"):
    rnd = random.Random(seed)
    for (x, z, h) in L:
        a, b = rnd.uniform(-0.012, 0.012), rnd.uniform(-0.012, 0.012)
        sweep_tube("Toadstool", [(x, -0.01, z), (x + a * 0.4, h * 0.5, z + b * 0.4), (x + a, h, z + b)], h * 0.15, stem, 10, r1=h * 0.1)
        revolve("ToadCap", [(-h * 0.1, 0.0), (-h * 0.12, h * 0.4), (-h * 0.02, h * 0.46), (h * 0.14, h * 0.36), (h * 0.26, h * 0.18), (h * 0.3, 0.0)], (x + a, h, z + b), "y", cap, 16, sharp=70)


def floret(bms, c, n, r, mk, petals=4, w=0.75, lift=0.25, seed=0):
    """A small flat blossom facing n: petals of two triangles each, collected in bms[mk]."""
    n = Vector(n).normalized()
    u = n.cross(Vector((0.3, 0.9, 0.31))).normalized()
    v = n.cross(u)
    bm = bms.setdefault(mk, bmesh.new())
    c = Vector(c)
    for k in range(petals):
        a = 2 * math.pi * (k + seed * 0.37) / petals
        d, t = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        q = math.pi / petals * w
        P = [c, c + (d * math.cos(q) - t * math.sin(q)) * r * 0.72 + n * r * lift * 0.5, c + d * r + n * r * lift, c + (d * math.cos(q) + t * math.sin(q)) * r * 0.72 + n * r * lift * 0.5]
        B = [bm.verts.new(V3(tuple(p))) for p in P]
        F = [bm.faces.new((B[0], B[1], B[2])), bm.faces.new((B[0], B[2], B[3]))]
        F[0].normal_update()
        if F[0].normal.dot(Vector(V3(tuple(c + n))) - Vector(V3(tuple(c)))) < 0:
            for f in F:
                f.normal_flip()


def bloom_out(base, bms):
    for mk, bm in bms.items():
        obj_from(base, bm, [mk], sharp=40)


def on_ball(n, seed, y0=-0.2):
    """n points spread over a unit ball, above y0."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        y = 1 - (1 - y0) * (i + 0.5) / n
        a = i * 2.399963 + rnd.uniform(-0.15, 0.15)
        h = math.sqrt(max(0.0, 1 - y * y))
        out.append(Vector((h * math.cos(a), y, h * math.sin(a))))
    return out


# --- broken ground: cracks, broken slabs --------------------------------------------------------------
def crack3(base, path, w, seed, mk, y=0.0, h=0.0075, step=0.055, rough=0.75, taper=True):
    """A crack along path [(x, z)]: one wandering ribbon with ragged edges, pinching out at its ends
    (taper: True both ends, 1 only the far one), a hair proud of the ground so it never flickers."""
    rnd = random.Random(seed)
    P = smooth_path([(x, 0.0, z) for (x, z) in path], 6)
    Q = [Vector(P[0])]
    for a, b in zip(P, P[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, round((b - a).length / step))
        Q += [a.lerp(b, (i + 1) / n) for i in range(n)]
    L = len(Q) - 1
    rings = []
    for i, p in enumerate(Q):
        d = (Q[min(L, i + 1)] - Q[max(0, i - 1)]).normalized()
        s = Vector((-d.z, 0, d.x))
        t = i / L
        k = min(1.0, (1 - t) * 4.5) * (min(1.0, t * 4.5) if taper is True else 1.0)
        ww = w * (0.12 + 0.88 * k)
        j = s * ww * 1.6 * N3((p.x * 6 + seed, 0, p.z * 6), 1.0, seed)      # the whole run jitters
        a, b = ww * (1 + rough * rnd.uniform(-0.6, 0.6)), ww * (1 + rough * rnd.uniform(-0.6, 0.6))
        c = p + j + Vector((0, y, 0))
        rings.append([tuple(c - s * a + Vector((0, -0.01, 0))), tuple(c - s * a * 0.8 + Vector((0, h, 0))), tuple(c + s * b * 0.8 + Vector((0, h, 0))), tuple(c + s * b + Vector((0, -0.01, 0)))])
    return loft_rings(base, rings, mk, sharp=40)


def broken_slab(base, pts, t, top, side, seed, c=(0, 0, 0), yaw=0.0, tip=0.0, lean=0.0, edge=0.012):
    """A broken-off piece of paving: the polygon pts [(x, z)], t thick, its edges crumbled and paler
    than its worn top. tip raises the +x side, lean the +z side."""
    n = len(pts)
    m = Vector((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n))
    R = []
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
        q = max(1, int((b - a).length / 0.075))
        for j in range(q):
            p = a.lerp(b, j / q)
            R.append(p + (p - m).normalized() * (0.018 * N3((p.x * 11 + seed, p.y * 11, 0), 1.0, seed) if j else -0.006))
    with sub(c, yaw=yaw, pitch=lean, roll=tip):
        def ring(f, y, k):
            return [(m.x + (p.x - m.x) * f + 0.014 * k * N3((p.x * 16, y * 40, p.y * 16), 1.0, seed), y, m.y + (p.y - m.y) * f + 0.014 * k * N3((p.x * 16, y * 40 + 9, p.y * 16), 1.0, seed + 1)) for p in R]
        r = max(0.04, sum((p - m).length for p in R) / len(R))
        o = loft_rings(base, [ring(0.9, 0.0, 1), ring(0.99, t * 0.3, 1), ring(1.0, t * 0.72, 1), ring(1 - edge * 0.5 / r, t * 0.94, 0.3), ring(1 - edge * 1.4 / r, t, 0)], side, sharp=38)
    _paint_top(o, top)
    return o


def _paint_top(o, top):
    """Paints the piece's flat top (its largest face and whatever faces the same way)."""
    f0 = max(o.data.polygons, key=lambda f: f.area * (f.normal.z > 0))
    n = f0.normal.copy()
    tops = [f.index for f in o.data.polygons if f.normal.dot(n) > 0.985]
    o.data.materials.append(mat(top))
    k = len(o.data.materials) - 1
    for i in tops:
        o.data.polygons[i].material_index = k


def shatter(poly_r, seed, n=7, sq=1.0):
    """An n-sided broken outline about poly_r wide."""
    rnd = random.Random(seed)
    return [(poly_r * rnd.uniform(0.68, 1.12) * math.cos(a), poly_r * sq * rnd.uniform(0.68, 1.12) * math.sin(a)) for a in [2 * math.pi * (i + rnd.uniform(-0.28, 0.28)) / n for i in range(n)]]


def grit3(base, c, r0, r1, n, seed, mks, s0=0.012, s1=0.04, sq=1.0):
    """Loose crumbs of paving scattered between two radii."""
    rnd = random.Random(seed)
    for k in range(n):
        a, q = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.uniform(r0 * r0, r1 * r1))
        s = rnd.uniform(s0, s1)
        with sub((c[0] + q * math.cos(a), c[1] - s * 0.15, c[2] + q * math.sin(a) * sq), yaw=rnd.uniform(0, 360), roll=rnd.uniform(-14, 14)):
            R = [(s * rnd.uniform(0.7, 1.1) * math.cos(t), s * rnd.uniform(0.6, 1.0) * math.sin(t)) for t in [2 * math.pi * i / 6 for i in range(6)]]
            loft_rings(base, [[(x * f, y, z * f) for (x, z) in R] for (f, y) in ((0.85, 0.0), (1.0, s * 0.4), (0.55, s * 0.95))], mks[k % len(mks)], sharp=25)
