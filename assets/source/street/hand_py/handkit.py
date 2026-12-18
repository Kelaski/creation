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
