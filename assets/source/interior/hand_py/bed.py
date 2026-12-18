# bed: a bunk of the fire station. A white enamel iron cot, chipped and rusting, its wire spring showing
# at the foot where the thin ticking mattress has slid up; the gray wool blanket thrown off as if the
# bell rang, hanging to the floor; a flat pillow; rubber boots under it.
# The cloth is really dropped on the bed (Blender's cloth solver) and then rebuilt as a clean sheet with
# its own print, thickness and hem: drape() and sheet() here also serve bed_b and bed_c.
COLORS.update(roles({"bd_en": "white", "bd_ir": "iron", "bd_wire": "steel_dk", "bd_tick": "wall_cream", "bd_stripe": "navy", "bd_wool": "concrete_dk", "bd_red": "red_dk", "bd_case": "paper", "bd_dirt": "stone_dk",
                     "bd_rub": "rubber", "bd_sole": "soil", "bd_band": "amber", "bd_in": "black", "bd_soil": "cardboard", "bd_soil2": "wall_mustard", "bd_ink": "wall_cream"}))


# ---- cloth ------------------------------------------------------------------------------------------
def drape(W, L, init, hit, step=0.027, frames=50, bend=15.0, mass=0.35, wall=0.57, zwall=None, gap=0.007, friction=25.0, selfd=0.005, tens=15.0, squeeze=None, block=(), calm=None):
    """Drops a W x L sheet, laid out by init(u, v) -> Godot point (u, v from 0 at its middle), on the
    finished pieces in hit (and on block: plain boxes standing in for thin
    rails). It stays within wall of the middle line and above the floor. calm: (passes, cells) that
    smooth its hem. Returns the
    settled sheet as S(u, v) -> point, smooth between the solver's points."""
    import numpy as np
    nu, nv = max(4, round(W / step)), max(4, round(L / step))
    me = bpy.data.meshes.new("simcloth")
    me.from_pydata([V3(init(W * (i / nu - 0.5), L * (j / nv - 0.5))) for j in range(nv + 1) for i in range(nu + 1)], [],
                   [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)])
    ob_ = bpy.data.objects.new("simcloth", me)
    sc = bpy.context.scene
    sc.collection.objects.link(ob_)
    bounds = []
    zw = zwall or (-3.0, 3.0)
    for (x0, x1, y0, y1, z0, z1) in ((-3, 3, -0.3, 0.0, -3, 3), (-3, -wall, -0.1, 2, -3, 3), (wall, 3, -0.1, 2, -3, 3), (-3, 3, -0.1, 2, -3.2, zw[0]), (-3, 3, -0.1, 2, zw[1], 3.2)) + tuple(block):
        bm = bmesh.new()
        for p in [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]:
            bm.verts.new(g2b(p))
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        m = bpy.data.meshes.new("simwall")
        bm.to_mesh(m)
        bm.free()
        b = bpy.data.objects.new("simwall", m)
        sc.collection.objects.link(b)
        bounds.append(b)
    for h in list(hit) + bounds:
        h.modifiers.new("hit", "COLLISION")
        h.collision.thickness_outer = 0.004
        h.collision.thickness_inner = 0.05
        h.collision.cloth_friction = friction
        h.collision.damping = 0.6
    m = ob_.modifiers.new("cloth", "CLOTH")
    s, c = m.settings, m.collision_settings
    s.quality, s.mass, s.air_damping = 10, mass, 2.0
    s.tension_stiffness = s.compression_stiffness = tens
    s.shear_stiffness, s.bending_stiffness = tens * 0.4, bend
    s.tension_damping = s.compression_damping = 8.0
    s.bending_damping = 1.0
    c.collision_quality, c.distance_min = 5, gap
    c.use_self_collision, c.self_distance_min, c.self_friction = True, selfd, 8.0
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    ev = ob_.evaluated_get(bpy.context.evaluated_depsgraph_get())
    G = np.array([tuple(b2g(v.co)) for v in ev.data.vertices]).reshape(nv + 1, nu + 1, 3)
    for h in hit:
        h.modifiers.remove(h.modifiers["hit"])
    for b in bounds + [ob_]:
        bpy.data.objects.remove(b)
    sc.frame_set(1)
    if squeeze:       # nothing leaves the bed's old size: what flares out is pressed flat against it
        (x0, x1), (z0, z1) = squeeze
        for (k, a, b) in ((0, x0, x1), (2, z0, z1)):
            o = np.abs(G[..., k]) - a
            G[..., k] = np.where(o > 0, np.sign(G[..., k]) * (a + (b - a) * np.tanh(o / (b - a))), G[..., k])
    if calm:          # a hem lies in easy waves: the crumples within a few cells of it are smoothed out
        n_, c_ = calm
        J, I = np.mgrid[0:nv + 1, 0:nu + 1]
        ei, ej = np.minimum(I, nu - I), np.minimum(J, nv - J)
        wt = np.clip(1 - np.minimum(ei, ej) / c_, 0, 1)[..., None]
        for _ in range(n_):
            q = np.pad(G, ((1, 1), (1, 1), (0, 0)), mode="edge")
            al, ac = (q[2:, 1:-1] + q[:-2, 1:-1]) / 2, (q[1:-1, 2:] + q[1:-1, :-2]) / 2       # along v, along u
            on_u, on_v = (ej == 0)[..., None], (ei == 0)[..., None]
            m_ = np.where(on_u & on_v, G, np.where(on_v, al, np.where(on_u, ac, (al + ac) / 2)))
            G = G + 0.5 * wt * (m_ - G)
        G[..., 1] = np.maximum(G[..., 1], 0.012)
    G = np.pad(G, ((1, 1), (1, 1), (0, 0)), mode="reflect", reflect_type="odd")

    def w_(t):
        return np.array((-0.5 * t ** 3 + t * t - 0.5 * t, 1.5 * t ** 3 - 2.5 * t * t + 1, -1.5 * t ** 3 + 2 * t * t + 0.5 * t, 0.5 * t ** 3 - 0.5 * t * t))

    def S_(u, v):
        a, b = min(max((u / W + 0.5) * nu, 0), nu), min(max((v / L + 0.5) * nv, 0), nv)
        i, j = min(int(a), nu - 1), min(int(b), nv - 1)
        return Vector(np.einsum("i,j,ijk->k", w_(b - j), w_(a - i), G[j:j + 4, i:i + 4]))
    return S_


def sheet(base, S_, W, L, nu, nv, mk, t=0.008, back=None, rules=(), color=None, puff=None, hide=(), near=0.03, edge=None, lines=None, key_at=None):
    """A sheet of cloth t thick on the settled surface S_: nu x nv cells, painted while still flat:
    color(i, j, tri) -> key per cell (quilts), rules [(key, f(u, v), over keys)] cut along f = 0. puff(i, j)
    stuffs it outwards. Its underside is left out where it lies on one of the pieces in hide. edge: key of
    the hem. lines: closed outlines [(u, v)] printed on it, cut in exactly as drawn; key_at(u, v) -> key
    then paints the pieces. Returns the object."""
    keys = [mk]

    def slot(k):
        if k not in keys:
            keys.append(k)
        return keys.index(k)
    bm = bmesh.new()
    if lines:
        hw, hl = W / 2, L / 2
        rim_ = [(W * (i / nu - 0.5), -hl) for i in range(nu)] + [(hw, L * (j / nv - 0.5)) for j in range(nv)] + [(W * (0.5 - i / nu), hl) for i in range(nu)] + [(-hw, L * (0.5 - j / nv)) for j in range(nv)]
        pts, eds = [], []
        for ln in [rim_] + list(lines):
            k0 = len(pts)
            pts += ln
            eds += [(k0 + i, k0 + (i + 1) % len(ln)) for i in range(len(ln))]
        drawn = pts[:]
        for j in range(1, nv):
            for i in range(1, nu):
                g = (W * (i / nu - 0.5), L * (j / nv - 0.5))
                if min(math.hypot(g[0] - a, g[1] - b) for (a, b) in drawn) > 0.36 * W / nu:
                    pts.append(g)
        co, _e, tri, *_ = mathutils.geometry.delaunay_2d_cdt([Vector(p) for p in pts], eds, [], 0, 1e-5)
        bv = [bm.verts.new((c.x, -c.y, 0.0)) for c in co]
        for f in tri:
            c = sum((co[k] for k in f), Vector((0, 0))) / len(f)
            if abs(c.x) < hw and abs(c.y) < hl:
                bm.faces.new([bv[k] for k in f]).material_index = slot(key_at(c.x, c.y))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.normal_update()
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.z < 0])
        nu = nv = 0
    V = [] if lines else [[bm.verts.new((W * (i / nu - 0.5), -L * (j / nv - 0.5), puff(i, j) if puff else 0.0)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            q = (V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])
            c = color(i, j) if color else mk       # one key, or (key, key, diagonal) for two triangles
            k1, k2, dg = c if isinstance(c, tuple) else (c, c, (i + j) % 2)
            T = ((0, 3, 1), (1, 3, 2)) if dg else ((0, 2, 1), (0, 3, 2))
            for (a, k) in zip(T, (k1, k2)):
                bm.faces.new([q[x] for x in a]).material_index = slot(k)
    bm.normal_update()
    if bm.faces[:][0].normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    for (k, f, over) in rules:
        ok, n = {keys.index(a) for a in over if a in keys}, slot(k)
        for fc in isocut(bm, lambda p, *_n: f(p.x, p.z), lambda x: x.material_index in ok):
            fc.material_index = n
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    e = 0.004
    top, bot = {}, {}
    for v in bm.verts:
        u, w, h = v.co.x, -v.co.y, v.co.z
        n = (S_(u, w + e) - S_(u, w - e)).cross(S_(u + e, w) - S_(u - e, w)).normalized()
        c = S_(u, w)
        top[v], bot[v] = c + n * (t / 2 + h), c - n * (t / 2)
    trees = []
    for o in hide:
        q = bmesh.new()
        q.from_mesh(o.data)
        trees.append(mathutils.bvhtree.BVHTree.FromBMesh(q))
        q.free()

    def lies(v):
        return any(h[0] is not None and h[3] < near for h in (tr.find_nearest(g2b(bot[v])) for tr in trees))
    hid = {v: lies(v) for v in bm.verts}
    F, rim = bm.faces[:], [(x.link_loops[0].vert, x.link_loops[0].link_loop_next.vert, x.link_faces[0].material_index) for x in bm.edges if x.is_boundary]
    bs = slot(back) if back else None
    low = {}

    def lo(v):
        if v not in low:
            low[v] = bm.verts.new(g2b(bot[v]))
        return low[v]
    for fc in F:
        if not all(hid[v] for v in fc.verts):
            g = bm.faces.new([lo(v) for v in reversed(fc.verts[:])])
            g.material_index = fc.material_index if bs is None else bs
    for (a, b, k) in rim:
        bm.faces.new((b, a, lo(a), lo(b))).material_index = slot(edge) if edge else k
    for v in top:
        v.co = g2b(top[v])
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    bm.normal_update()
    return obj_from(base, bm, keys, sharp=75)


def hem_line(base, S_, pts, r, mk, off=0.006, sides=6):
    """A cord or a stitched edge along pts [(u, v)] of a settled sheet."""
    return sweep_tube(base, [tuple(S_(u, v) + Vector((0, off, 0))) for (u, v) in pts], r, mk, sides)


# ---- stuffed things ---------------------------------------------------------------------------------
def mattress(base, x, y0, y1, z0, z1, r, cols, rows, put, mk, stripe=None, cord=None, cr=0.0065, cs=4, bottom=True, side=None):
    """A stuffed box between -x and x: cols [x of each seam] across its top, rows along it, rounded by r;
    put(p) -> p bends it. stripe(i) -> key of column i. cord: key of the piping along both edges."""
    n = 4
    arc = [(r - r * math.cos(math.pi / 2 * k / n), r - r * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]     # (in from the side, down from the top)
    T = [(-x + a, y1 - b) for (a, b) in arc] + [(c, y1) for c in cols if -x + r + 1e-4 < c < x - r - 1e-4] + [(x - a, y1 - b) for (a, b) in arc[::-1]]
    K = [side or mk] * n + [None] * (len(T) - 2 * n - 1) + [side or mk] * n
    k0 = n
    for i in range(k0, len(T) - 1 - n):
        K[i] = stripe(i - k0) if stripe else mk
    ym = (y0 + y1) / 2
    zs = [(z0 + a, b) for (a, b) in arc] + [(z0 + r + (z1 - z0 - 2 * r) * j / rows, 0.0) for j in range(1, rows)] + [(z1 - a, b) for (a, b) in arc[::-1]]
    bm = bmesh.new()
    keys = [mk]

    def slot(k):
        if k not in keys:
            keys.append(k)
        return keys.index(k)
    R = []
    for (z, e) in zs:        # e: how far this ring is drawn in at the ends
        f = lambda p: ((math.copysign(x - r + (abs(p[0]) - x + r) * (1 - e / r), p[0]) if abs(p[0]) > x - r else p[0]), min(p[1], y1 - e) if p[1] > ym else max(p[1], y0 + e))
        up = [f(p) for p in T]
        dn = [(p[0], 2 * ym - p[1]) for p in up]
        R.append(([bm.verts.new(V3(put(Vector((p[0], p[1], z))))) for p in up], [bm.verts.new(V3(put(Vector((p[0], p[1], z))))) for p in dn]))
    m = len(T)
    side_k = slot(side or mk)
    end = (lambda i: side_k) if side else (lambda i: slot(K[i]))
    for q_, (a, b) in enumerate(zip(R, R[1:])):
        for s in (0, 1):
            if s == 1 and not bottom and n <= q_ < len(R) - 1 - n:
                rng = [i for i in range(m - 1) if i < n or i >= m - 1 - n]
            else:
                rng = range(m - 1)
            for i in rng:
                bm.faces.new((a[s][i], a[s][i + 1], b[s][i + 1], b[s][i])).material_index = slot(K[i])
        for i in (0, m - 1):
            bm.faces.new((a[0][i], b[0][i], b[1][i], a[1][i])).material_index = side_k
    for e in (R[0], R[-1]):
        for i in range(m - 1):
            bm.faces.new((e[0][i], e[0][i + 1], e[1][i + 1], e[1][i])).material_index = end(i)
    if not bottom:      # a plain underside, coarser than the top
        U = [[bm.verts.new(V3(put(Vector(((x - r) * (i / 3 - 1), y0, z0 + r + (z1 - z0 - 2 * r) * j / 6))))) for i in range(7)] for j in range(7)]
        for j in range(6):
            for i in range(6):
                bm.faces.new((U[j][i], U[j][i + 1], U[j + 1][i + 1], U[j + 1][i])).material_index = side_k
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if not bottom:
        for j in range(6):
            for i in range(6):
                f = next(f for f in U[j][i].link_faces if U[j + 1][i + 1] in f.verts)
                if f.normal.z > 0:
                    f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    if sum(f.normal.z * f.calc_area() for f in bm.faces if f.calc_center_median().z > g2b((0, ym, 0))[2]) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from(base, bm, keys, sharp=70)
    if cord:
        q = r * 0.29
        for (y, s) in ((y1 - q, 1), (y0 + q, -1)):
            P_ = dense_rrect(-x + q, x - q, z0 + q, z1 - q, r * 0.75, 2, 4, 8)
            sweep_tube(base + "Cord", [tuple(put(Vector((a, y, b)))) for (a, b) in P_], cr, cord, cs, closed=True)
    return o


def pillow(base, c, w, d, h, yaw, ground, mk, seed, stripe=None, dent=(0.0, 0.0, 0.5), nu=16, nv=10, flat=0.02, soil=None):
    """A pillow lying on ground(x, z): pointed corners, a seam round it, creases running in from it, a
    head's hollow at dent (u, v, depth 0..1)."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pl(u, v):
        x = w * u * (1 - 0.07 * (1 - v * v) ** 2)
        z = d * v * (1 - 0.1 * (1 - u * u) ** 2)
        return c[0] + x * ca + z * sa, c[1] - x * sa + z * ca
    f = lambda i, n: math.sin(math.pi / 2 * (2 * i / n - 1)) * 0.6 + (2 * i / n - 1) * 0.4
    bm = bmesh.new()
    A, B = [], []
    for j in range(nv + 1):
        ra, rb_ = [], []
        for i in range(nu + 1):
            u, v = f(i, nu), f(j, nv)
            x, z = pl(u, v)
            g = ground(x, z)
            e = (max(0.0, 1 - abs(u) ** 2.6) * max(0.0, 1 - abs(v) ** 2.4)) ** 0.5
            cr_ = 0.10 * math.sin(math.atan2(v, u) * 13 + seed) * (1 - e) * e * 2 + 0.16 * N3((x * 7, seed, z * 7), 1.0, seed)
            q = math.exp(-((u - dent[0]) / 0.42) ** 2 - ((v - dent[1]) / 0.5) ** 2) * dent[2]
            top = flat + (h - flat) * e * (1 + cr_) * (1 - q)
            on = i in (0, nu) or j in (0, nv)
            a = bm.verts.new(V3((x, g + (flat if on else top), z)))
            ra.append(a)
            rb_.append(a if on else bm.verts.new(V3((x, g + flat * (1 - min(1.0, e * 2.2)) - 0.004, z))))
        A.append(ra)
        B.append(rb_)
    for j in range(nv):
        for i in range(nu):
            k = 1 if stripe and stripe(i) else 0
            bm.faces.new((A[j][i], A[j + 1][i], A[j + 1][i + 1], A[j][i + 1])).material_index = k
            bm.faces.new((B[j][i], B[j][i + 1], B[j + 1][i + 1], B[j + 1][i])).material_index = k
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    if sum(x.normal.z for x in bm.faces if x.calc_center_median().z > g2b((0, ground(*c) + flat, 0))[2]) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from(base, bm, [mk] + ([soil[2]] if stripe else []), sharp=80)
    edge = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    P_ = []
    for (i, j) in edge[::2]:
        x, z = pl(f(i, nu), f(j, nv))
        P_.append((x, ground(x, z) + flat, z))
    sweep_tube(base + "Seam", P_, 0.0076, mk, 4, closed=True)
    if soil:
        paint_rules(o, [(soil[0], lambda p, *_n: soil[1] - math.hypot((p.x - c[0] - 0.03) / 0.17, (p.z - c[1]) / 0.1) + 0.5 * N3(p, 9, seed), [mk])])
    return o


def rod(base, path, r, mk, sides=12):
    """A round bar along any path, its section carried along so it never flips over."""
    P_ = [Vector(p) for p in path]
    m, R = len(P_), []
    d = (P_[1] - P_[0]).normalized()
    u = d.cross(Vector((0.31, 0.22, 0.92)) if abs(d.z) < 0.8 else Vector((0, 1, 0))).normalized()
    for k in range(m):
        d = (P_[min(k + 1, m - 1)] - P_[max(k - 1, 0)]).normalized()
        u = (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        R.append([tuple(P_[k] + (u * math.cos(2 * math.pi * i / sides) + w * math.sin(2 * math.pi * i / sides)) * r) for i in range(sides)])
    return loft_rings(base, R, mk)


def over_edge(x, y, z, hw, out, n=0.0, r=0.05):
    """A point of a sheet laid flat at height y, its part beyond hw either side turned down at out;
    n: how far it stands off there (a wave)."""
    a = abs(x)
    if a <= hw:
        return (x, y + n, z)
    d = a - hw
    q = min(1.0, d / (r * 1.57)) * math.pi / 2
    return (math.copysign(hw + (out - hw) * math.sin(q) + n * math.sin(q), x), y - (r * (1 - math.cos(q)) + max(0.0, d - r * 1.57)) + n * math.cos(q), z)


def gathered(v, seed, amp, lam, u=0.0):
    """Cloth pushed together along v: (v, height) of a wave as long as the cloth it uses up."""
    k = 2 * math.pi / lam
    c = 1 / (1 + (amp * k) ** 2 / 4 * 0.94)
    return v * c, amp * math.sin(k * v * c + 1.6 * math.sin(u * 4.2 + seed) + 0.9 * math.sin(v * 5.3 + seed * 2))


def fold_back(v, v0, r):
    """Cloth past v0 turned back over itself round a bend r: (v, height) of it."""
    d = v - v0
    if d <= 0:
        return v, 0.0
    if d < math.pi * r:
        return v0 + r * math.sin(d / r), r * (1 - math.cos(d / r))
    return v0 - (d - math.pi * r), 2 * r


def coil3(base, a, b, r, turns, wire, mk, sides=4, per=8, r1=None):
    """A wire spring from a to b."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0.21, 0.3, 0.93))).normalized()
    v = d.cross(u)
    n = int(turns * per)
    r1 = r if r1 is None else r1
    return sweep_tube(base, [tuple(a.lerp(b, i / n) + (u * math.cos(2 * math.pi * i / per) + v * math.sin(2 * math.pi * i / per)) * (r + (r1 - r) * i / n)) for i in range(n + 1)], wire, mk, sides)


def stain(c, rx, rz, seed, rough=0.45, k=7.0):
    """f(p) > 0 inside a wandering blot round c (x, z)."""
    return lambda p, *_n: 1 - math.hypot((p.x - c[0]) / rx, (p.z - c[1]) / rz) + rough * N3((p.x, 0.0, p.z), k, seed)


def rubber_boot(c, yaw, roll=0.0, pitch=0.0):
    with sub(c, yaw=yaw, roll=roll, pitch=pitch):
        prof = [(0.016, -0.142, 0.098, 0.046), (0.03, -0.15, 0.104, 0.051), (0.055, -0.15, 0.102, 0.052), (0.08, -0.136, 0.1, 0.049), (0.1, -0.1, 0.099, 0.047), (0.122, -0.062, 0.098, 0.046), (0.16, -0.036, 0.099, 0.047),
                (0.24, -0.034, 0.106, 0.053), (0.315, -0.04, 0.11, 0.058)]

        def ring(y, f, b, w, n=14):
            m, q = (f + b) / 2, (b - f) / 2
            return [(w * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), y, m + q * math.copysign(abs(math.sin(a)) ** 0.9, math.sin(a))) for a in [2 * math.pi * (i + 0.5) / n for i in range(n)]]
        o = loft_rings("Boot", [ring(*p) for p in prof] + [ring(0.322, -0.036, 0.106, 0.054), ring(0.318, -0.03, 0.1, 0.048), ring(0.2, -0.024, 0.096, 0.044)], "bd_rub", sharp=65)
        R_, o_ = _XF[0]
        inv = R_.transposed()
        paint_rules(o, [("bd_in", lambda p, n: 0.5 if (inv @ (p - o_)).y < 0.21 and (inv @ (p - o_)).y > 0.19 and (inv @ n).y > 0.7 else -0.5, ["bd_rub"])])
        loft_rings("BootSole", [ring(0.0, -0.146, 0.1, 0.049), ring(0.006, -0.156, 0.11, 0.056), ring(0.022, -0.156, 0.11, 0.056), ring(0.026, -0.15, 0.104, 0.05)], "bd_sole", sharp=40)
        loft_rings("BootBand", [ring(y, f - q, b + q, w + q) for (y, f, b, w, q) in ((0.268, -0.0362, 0.1075, 0.0548, -0.002), (0.274, -0.037, 0.108, 0.0557, 0.0062), (0.296, -0.039, 0.1095, 0.057, 0.0062), (0.302, -0.039, 0.1095, 0.057, -0.002))], "bd_band", cap=False, sharp=50)
        for s in (-1, 1):       # the pull-on loops
            sweep_tube("BootLoop", [(s * 0.056, 0.3, 0.02), (s * 0.062, 0.335, 0.022), (s * 0.058, 0.35, 0.036), (s * 0.062, 0.335, 0.05), (s * 0.056, 0.3, 0.052)], 0.0055, "bd_rub", 4)


# ---- the cot -----------------------------------------------------------------------------------------
def bed():
    at()
    HW = 0.465
    sag = lambda x, z: -0.052 * max(0.0, 1 - (x / 0.46) ** 2) * max(0.0, 1 - z * z)
    frame = []
    for (z, h) in ((0.99, 0.95), (-0.99, 0.7)):
        r, s = 0.15, 1 if z > 0 else -1
        arc = [math.pi / 2 * i / 7 for i in range(8)]
        P_ = [(-HW, 0.03, z), (-HW, 0.36, z), (-HW, h - r, z)] + [(-HW + r - r * math.cos(a), h - r + r * math.sin(a), z) for a in arc[1:]] + [(HW - r + r * math.sin(a), h - r + r * math.cos(a), z) for a in arc] + [(HW, 0.36, z), (HW, 0.03, z)]
        o = rod("Hoop", P_, 0.0165, "bd_en", 11)
        rust_on(o, "bd_en", 3 + s, 0.34, k=6, L=0.3)
        frame.append(o)
        o = tb("Rail", (-HW, 0.37, z), (HW, 0.37, z), 0.0125, "bd_en", 10)
        rust_on(o, "bd_en", 9 + s, 0.3, k=7, L=0.3)
        frame.append(o)
        for i in range(5):
            x = -0.32 + 0.16 * i
            bent = 0.035 if (s < 0 and i == 3) else 0.0
            rod("Bar", smooth_path([(x, 0.37, z), (x + bent * 0.6, 0.37 + (h - 0.37) * 0.3, z - bent * 0.5), (x + bent, 0.37 + (h - 0.37) * 0.55, z - bent * 0.9), (x, h, z)], 4) if bent else [(x, 0.37, z), (x, h, z)], 0.0085, "bd_en", 7)
            for y in ((0.37, h) if s < 0 else (h,)):     # cast knuckles where the bars were poured in
                ball3("Knuckle", (x, y, z), 0.0215, "bd_en", 8, rings=4)
        for x in (-HW, HW):
            ball3("Knuckle", (x, 0.37, z), 0.0265, "bd_en", 10, rings=5)
            revolve("FootCup", [(0.0, 0.0), (0.0, 0.026), (0.012, 0.029), (0.03, 0.024), (0.045, 0.02), (0.045, 0.0)], (x, 0, z), "y", "bd_ir", 10)
            rb("Lock", x - 0.015, x + 0.015, 0.29, 0.35, z - s * 0.045 - 0.022, z - s * 0.045 + 0.032, 0.005, "bd_ir")
    for s in (-1, 1):
        o = beam("SideRail", (s * HW, 0.302, -0.955), (s * HW, 0.302, 0.955), l_poly(0.034, 0.042, 0.006), (-s, 0, 0), "bd_en", v=(0, 1, 0), rust_=(5 + s, 0.24), L=0.25)
        frame.append(o)
        o = beam("EndRail", (-HW + 0.012, 0.309, s * 0.94), (HW - 0.012, 0.309, s * 0.94), l_poly(0.03, 0.034, 0.006), (0, 0, -s), "bd_en", v=(0, 1, 0), rust_=(7 + s, 0.2), L=0.3)
    # --- the wire spring: long wires pulled tight by a coil each, tied across by short links
    wire = lambda x, z: 0.3 + sag(x, z)
    for i in range(7):
        x = -0.405 + 0.135 * i
        sweep_tube("Wire", [(x, wire(x, z), z) for z in (-0.865, -0.6, -0.2, 0.3, 0.7, 0.925)], 0.0032, "bd_wire", 4)
        coil3("WireCoil", (x, 0.306, -0.925), (x, wire(x, -0.865), -0.862), 0.0125, 3.5, 0.0032, "bd_wire", 3, 6)
    for j in range(9):
        z = -0.84 + 0.2 * j if j > 2 else -0.84 + 0.085 * j
        sweep_tube("Link", [(x, wire(x, z) + 0.004, z) for x in (-0.45, -0.2, 0.2, 0.45)], 0.003, "bd_wire", 4)
    # --- the mattress: ticking, slid up against the head, one foot corner curling
    M = 0.425

    def put(p):
        c = max(0.0, min(1.0, ((p.x / M) * 0.6 + (-0.7 - p.z) / 0.42 * 0.6 + 0.35)))
        tuft = sum(math.exp(-((p.x - a) ** 2 + (p.z - b) ** 2) / 0.0016) for a in (-0.24, 0.0, 0.24) for b in (-0.5, -0.16, 0.18, 0.52))
        w = 1.0 if p.y > 0.37 else 0.0
        y = p.y + sag(p.x, p.z) + 0.085 * c * c + w * (0.008 * N3((p.x * 5, 1, p.z * 5), 1.0, 3) - 0.014 * tuft)
        return Vector((p.x + 0.018 * p.z + 0.006 * N3((p.x, p.y, p.z * 3), 2.0, 4), y, p.z + 0.012 * N3((p.x * 3, 0, 5), 1.0, 5)))
    X, x = [], -0.385
    while x < 0.385:       # a broad cream stripe, then a narrow blue one
        X += [x + 0.012, x + 0.0573]
        x += 0.0573
    X = [-0.385] + [q for q in X if q < 0.385 - 1e-6]
    ma = mattress("Mattress", M, 0.309, 0.42, -0.735, 0.918, 0.04, X, 13, put, "bd_tick", lambda i: "bd_stripe" if i % 2 == 0 else "bd_tick", cord="bd_stripe", cr=0.009, cs=5, bottom=False)
    paint_rules(ma, [("bd_soil", stain((0.1, 0.4), 0.2, 0.15, 4), ["bd_tick"]), ("bd_soil2", stain((0.1, 0.4), 0.165, 0.12, 4), ["bd_soil"]), ("bd_soil", stain((-0.22, 0.02), 0.09, 0.12, 8), ["bd_tick"])])
    topy = lambda x, z: put(Vector((x, 0.42, z))).y
    for a in (-0.24, 0.0, 0.24):
        for b in (0.18, 0.52):
            q = put(Vector((a, 0.42, b)))
            revolve("Tuft", [(-0.004, 0.0), (-0.004, 0.011), (0.004, 0.011), (0.0075, 0.006), (0.0075, 0.0)], tuple(q), "y", "bd_red", 6)
    pl = pillow("Pillow", (0.05, 0.72), 0.31, 0.175, 0.095, 7, topy, "bd_case", 4, dent=(-0.1, 0.0, 0.5), soil=("bd_soil2", 0.5))
    # --- the blanket, thrown off to the left
    W, L = 1.1, 1.5
    R = _rot(13)

    def lay_(u, v):
        v, n = gathered(v, 2.0, 0.024, 0.24, u)
        v, y = fold_back(v, 0.33, 0.026)        # its head end thrown back over itself
        n *= 0.5 if y > 0.03 else 1.0
        u += 0.25 * y / 0.052 * (0.33 - v)
        q = R @ Vector((u, 0, v))
        return over_edge(q.x - 0.27, 0.55 + y, q.z - 0.06, 0.455, 0.52, n + 0.4 * y)      # the turned part hangs outside the rest
    S_ = drape(W, L, lay_, [ma, pl] + frame, step=0.038, selfd=0.01, calm=(14, 5), zwall=(-0.965, 1.0), gap=0.014, block=[(s * 0.468 - 0.032, s * 0.468 + 0.006, 0.27, 0.352, -0.97, 0.97) for s in (-1, 1)])
    bands = [(s * (L / 2 - a), s * (L / 2 - b)) for s in (-1, 1) for (a, b) in ((0.1, 0.16), (0.19, 0.208))]
    X = [(W / 2 + 0.01) * (i / 10 - 1) for i in range(21)]
    sheet("Blanket", S_, W, L, 21, 28, "bd_wool", t=0.009, hide=[ma], edge="bd_red", lines=[[(x, a) for x in X] + [(x, b) for x in X[::-1]] for (a, b) in bands],
          key_at=lambda u, v: "bd_red" if any(min(a, b) < v < max(a, b) for (a, b) in bands) else "bd_wool")
    # --- boots, ready to jump into
    rubber_boot((0.36, 0.0, -0.1), -82)
    rubber_boot((0.33, 0.058, 0.2), -60, roll=88)
    colbox(0, -0.52, 0.52, 0.0, 0.57, -1.0, 1.0)
    colbox(1, -0.52, 0.52, 0.57, 0.95, 0.95, 1.01)
