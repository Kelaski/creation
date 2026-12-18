# Smooth-mesh helpers for the hand-shaped street props (the bus wreck first): one continuous skin
# swept along a profile instead of piled convex hulls, openings cut along smooth outlines, given
# thickness, and paint laid in regions whose edges follow curves (isocut, as on the selfie statue).
# Exec'd into wrecks.py's namespace (it uses lib.py's g2b / _name / mat / S and wrecks.py's P).
# Coordinates are Godot's (x right, y up, front towards -z), like every street generator.
import bmesh
from mathutils import Vector, noise, geometry


def V3(p):
    return g2b(P(p))


def b2g(v):
    return Vector((v[0], v[2], -v[1]))


def obj_from(base, bm, mkeys, sharp=40.0):
    """bm (Blender coords) -> a linked mesh object with one slot per key, shaded smooth."""
    name = _name(base)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for k in mkeys:
        me.materials.append(mat(k))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(sharp))
    o = bpy.data.objects.new(name, me)
    S["coll"].objects.link(o)
    return o


def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    o.modifiers.clear()
    old = o.data
    o.data = m
    m.name = old.name
    bpy.data.meshes.remove(old)


def thicken(o, t, bevel=0.0, bevel_deg=40.0, inner=1, rim=2):
    """Solidify inwards (t), the new inner shell on slot 0+inner, the rims on 0+rim; then round
    every edge sharper than bevel_deg."""
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness = t
    m.offset = -1.0
    m.use_rim = True
    m.use_even_offset = False
    m.use_quality_normals = True
    m.material_offset = inner
    m.material_offset_rim = rim
    if bevel > 0:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = 2
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(bevel_deg)
        b.miter_outer = "MITER_ARC"
    apply_mods(o)
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(50.0))


# ---- 2D outlines ----------------------------------------------------------------------------------
def rrect(u0, u1, v0, v1, r, n=5, rb=None):
    """A rounded rectangle, counter-clockwise from the bottom right; r top corners, rb bottom
    (default r). Always 4 * (n + 1) points."""
    rb = r if rb is None else rb
    out = []
    for (cu, cv, rr, a0) in ((u1 - rb, v0 + rb, rb, -90), (u1 - r, v1 - r, r, 0), (u0 + r, v1 - r, r, 90), (u0 + rb, v0 + rb, rb, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            out.append((cu + rr * math.cos(a), cv + rr * math.sin(a)))
    return out


def sd_rrect(u, v, u0, u1, v0, v1, r):
    """Signed distance to a rounded rectangle (negative inside)."""
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    hu, hv = (u1 - u0) / 2 - r, (v1 - v0) / 2 - r
    qu, qv = abs(u - cu) - hu, abs(v - cv) - hv
    return math.hypot(max(qu, 0.0), max(qv, 0.0)) + min(max(qu, qv), 0.0) - r


def inside(pt, poly):
    x, y = pt
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def offset2d(poly, d):
    """Moves each point of a counter-clockwise outline d inwards (negative: outwards)."""
    out = []
    n = len(poly)
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        t = (c - a)
        t = t.normalized() if t.length > 1e-9 else Vector((1, 0))
        nin = Vector((-t.y, t.x))
        out.append(tuple(b + nin * d))
    return out


# ---- solids from outlines -------------------------------------------------------------------------
def slab(base, poly, place, w0, w1, mk):
    """A flat prism: the outline poly (u, v) from depth w0 to w1; place(u, v, w) -> Godot point."""
    bm = bmesh.new()
    A = [bm.verts.new(V3(place(u, v, w0))) for (u, v) in poly]
    B = [bm.verts.new(V3(place(u, v, w1))) for (u, v) in poly]
    bm.faces.new(A)
    bm.faces.new(B[::-1])
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], B[i], B[j], A[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp=30)


def frame_ring(base, poly, place, w0, w1, inset, mk, grip=0.004):
    """A frame running round the inside of an opening: from grip outside the outline (bedded in
    the wall) to inset inside it, depth w0..w1."""
    outer = offset2d(poly, -grip)
    inner = offset2d(poly, inset)
    bm = bmesh.new()
    R = [[bm.verts.new(V3(place(q[0], q[1], w))) for (q, w) in ((outer[i], w0), (inner[i], w0), (inner[i], w1), (outer[i], w1))] for i in range(len(poly))]
    n = len(poly)
    for i in range(n):
        a, b = R[i], R[(i + 1) % n]
        for k in range(4):
            l = (k + 1) % 4
            bm.faces.new((a[k], b[k], b[l], a[l]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp=35)


def loft_rings(base, rings, mk, cap=True, sharp=40.0):
    """Closed loops (Godot points, equal counts) joined in order; both ends fanned shut."""
    bm = bmesh.new()
    R = [[bm.verts.new(V3(p)) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap:
        for (r, rv) in ((rings[0], R[0]), (rings[-1], R[-1])):
            c = Vector(V3(tuple(sum(p[k] for p in r) / len(r) for k in range(3))))
            N = [(rv[i].co - c).cross(rv[(i + 1) % n].co - c) for i in range(n)]
            m = sum(N, Vector())
            if any(q.dot(m) < -1e-12 for q in N):     # a hollowed outline (an I-beam, a boot): a fan would fold
                f = bm.faces.new(rv)
                f.normal_update()
                bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP")
                continue
            c = bm.verts.new(c)
            for i in range(n):
                bm.faces.new((rv[i], rv[(i + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp)


def revolve(base, prof, origin, axis, mk, sides=24, deform=None, sharp=40.0, mods=None):
    """A solid of revolution: prof is [(h, r), ...] along the axis ('x', 'y' or 'z'); a radius of
    0 closes that end. deform(p, i, k) -> p reshapes a point (Godot coords) before it is made."""
    ox, oy, oz = origin
    bm = bmesh.new()
    rings = []
    for k, (h, r) in enumerate(prof):
        ring = []
        for i in range(sides):
            t = 2 * math.pi * (i + 0.5) / sides
            if mods:
                r = prof[k][1] + mods(i, k)
            c, s = r * math.cos(t), r * math.sin(t)
            p = {"x": (ox + h, oy + s, oz + c), "y": (ox + c, oy + h, oz + s), "z": (ox + c, oy + s, oz + h)}[axis]
            if deform:
                p = deform(p, i, k)
            ring.append(bm.verts.new(V3(p)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp)


def sweep_tube(base, path, r, mk, sides=10, closed=False, r1=None):
    """A round tube along a Godot polyline (ends fanned shut unless closed)."""
    path = [Vector(p) for p in path]
    rings = []
    up = Vector((0, 1, 0))
    m = len(path)
    for k, c in enumerate(path):
        t = (path[min(k + 1, m - 1)] - path[max(k - 1, 0)]).normalized()
        u = t.cross(up if abs(t.dot(up)) < 0.9 else Vector((1, 0, 0))).normalized()
        v = t.cross(u)
        rr = r if r1 is None else r + (r1 - r) * k / (m - 1)
        rings.append([tuple(c + (u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides)) * rr) for i in range(sides)])
    if closed:
        rings.append(rings[0])
    return loft_rings(base, rings, mk, cap=not closed)


# ---- paint in curved regions ----------------------------------------------------------------------
def isocut(bm, f, cand, raw=False):
    """Cuts the faces cand(face) picks along f(p, n) = 0 (Godot point and normal; the vertex itself
    if raw), so a painted region's edge is a smooth line and not a stair of triangles; returns the
    faces inside (f > 0)."""
    bm.normal_update()
    faces = [x for x in bm.faces if cand(x)]
    val = {}
    for x in faces:
        for v in x.verts:
            if v not in val:
                val[v] = f(v) if raw else f(b2g(v.co), b2g(v.normal))
    for e in list(bm.edges):
        a, c = e.verts
        if a not in val or c not in val:
            continue
        x, y = val[a], val[c]
        if x * y < 0:
            t = x / (x - y)
            if t < 0.12:
                val[a] = 0.0
            elif t > 0.88:
                val[c] = 0.0
    cut = [(e, val[e.verts[0]] / (val[e.verts[0]] - val[e.verts[1]])) for e in bm.edges
           if e.verts[0] in val and e.verts[1] in val and val[e.verts[0]] * val[e.verts[1]] < 0]
    for e, t in cut:
        ne, nv = bmesh.utils.edge_split(e, e.verts[0], t)
        val[nv] = 0.0
    for fc in list(bm.faces):
        if not cand(fc):
            continue
        z = [v for v in fc.verts if val.get(v, 1.0) == 0.0]
        if len(z) == 2 and not any(e.other_vert(z[0]) is z[1] for e in z[0].link_edges if e in fc.edges):
            try:
                bmesh.utils.face_split(fc, z[0], z[1])
            except ValueError:
                pass
    bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 3], ngon_method="EAR_CLIP")
    out = []
    for fc in bm.faces:
        if cand(fc) and all(v in val for v in fc.verts) and sum(val[v] for v in fc.verts) > 0:
            out.append(fc)
    return out


def tri_flat(bm):
    """Triangulates the many-sided faces so no triangle lies over another (Blender's own ways fold a few
    over where a long winding outline nearly touches itself: two paints in one plane, which flickers)."""
    from mathutils.geometry import delaunay_2d_cdt
    bm.normal_update()
    for fc in [x for x in bm.faces if len(x.verts) > 4]:
        V = list(fc.verts)
        n = fc.normal.copy()
        u = n.orthogonal().normalized()
        w = n.cross(u)
        P = [Vector((v.co.dot(u), v.co.dot(w))) for v in V]
        Q, _, F, oV, _, _ = delaunay_2d_cdt(P, [], [list(range(len(V)))], 1, 1e-7)
        area = sum(abs((Q[f[1]] - Q[f[0]]).cross(Q[f[2]] - Q[f[0]])) / 2 for f in F)
        if abs(area - fc.calc_area()) > 0.02 * area + 1e-7:
            continue
        h = V[0].co.dot(n)
        at_ = [V[q[0]] if q else bm.verts.new(u * Q[i].x + w * Q[i].y + n * h) for i, q in enumerate(oV)]     # new: where the outline crosses itself
        mi, sm = fc.material_index, fc.smooth
        new = []
        for f in F:
            T = [at_[i] for i in f]
            if len(set(T)) == 3 and bm.faces.get(T) is None:
                x = bm.faces.new(T)
                x.material_index, x.smooth = mi, sm
                new.append(x)
        bm.faces.remove(fc)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3], ngon_method="EAR_CLIP")


def paint_rules(o, rules, inner=None):
    """rules: [(mkey, f, allowed slot keys)]: each paints the faces of the allowed slots where
    f > 0, cut along f = 0."""
    me = o.data
    keys = [m.name[3:] for m in me.materials]
    bm = bmesh.new()
    bm.from_mesh(me)
    for (mk, f, allow) in rules:
        if mk not in keys:
            me.materials.append(mat(mk))
            keys.append(mk)
        idx = keys.index(mk)
        ok = {keys.index(a) for a in allow if a in keys}
        for fc in isocut(bm, f, lambda x: x.material_index in ok):
            fc.material_index = idx
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    # flat runs of one paint merge back into big faces: the detail stays where it shows
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.6), use_dissolve_boundaries=False,
                             verts=bm.verts[:], edges=bm.edges[:], delimit={"MATERIAL"})
    if inner is not None:   # the inside of a shell: seen only through the openings, gently curved runs merge too
        ii = keys.index(inner)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3.0), use_dissolve_boundaries=False,
                                 verts=list({v for fc in bm.faces if fc.material_index == ii for v in fc.verts}),
                                 edges=list({e for fc in bm.faces if fc.material_index == ii for e in fc.edges}), delimit={"MATERIAL"})
    tri_flat(bm)
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])   # a sliver has no direction: it shades as a crease
    tri_flat(bm)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(50.0))


def N3(p, k, o=0.0, kv=None):
    kv = k if kv is None else kv
    return noise.noise(Vector((p[0] * k + o, p[1] * kv - o, p[2] * k + o * 0.7)))


def text_mesh(base, s, size, place, depth, mk, bold=0.0, res=2):
    """Lettering: s as a flat mesh, `size` tall, centered at u = v = 0; place(u, v, w) -> Godot
    point, w from 0 (bedded) to depth (proud)."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = s
    cu.resolution_u = res
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.offset = bold
    to = bpy.data.objects.new("t", cu)
    S["coll"].objects.link(to)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(to)
    bpy.data.curves.remove(cu)
    ys = [v.co.y for v in m.vertices]
    k = size / max(1e-6, max(ys) - min(ys))
    yc = (max(ys) + min(ys)) / 2
    bm = bmesh.new()
    bm.from_mesh(m)
    bpy.data.meshes.remove(m)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    top = {v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)}
    for v in bm.verts:
        u, vv = v.co.x * k, (v.co.y - yc) * k
        v.co = V3(place(u, vv, depth if v in top else -0.0005))
    want = Vector(V3(place(0.0, 0.0, 1.0))) - Vector(V3(place(0.0, 0.0, 0.0)))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(v in top for v in f.verts)], context="FACES_ONLY")   # the bedded backs
    bm.normal_update()
    caps = [f for f in bm.faces if all(v in top for v in f.verts)]
    for f in caps:
        if f.normal.dot(want) < 0:
            f.normal_flip()
    for f in bm.faces:
        if f in caps:
            continue
        t = next((g for e in f.edges for g in e.link_faces if g in caps), None)
        if t is not None and f.normal.dot(f.calc_center_median() - t.calc_center_median()) < 0:
            f.normal_flip()
    return obj_from(base, bm, [mk], sharp=44)


def cdt(outline, holes=()):
    """Triangles filling outline minus holes (2D): (coords, tris, src) where src[i] is the
    outline index a coordinate came from (or -1)."""
    vs, es = [], []
    polys = [outline] + list(holes)
    for poly in polys:
        k = len(vs)
        vs += [tuple(p) for p in poly]
        es += [(k + i, k + (i + 1) % len(poly)) for i in range(len(poly))]
    co, _, tris, orig, _, _ = geometry.delaunay_2d_cdt(vs, es, [], 0, 1e-6)
    n0 = len(outline)
    src = [next((i for i in o if i < n0), -1) for o in orig]
    keep = []
    for t in tris:
        c = (sum(co[i][0] for i in t) / 3, sum(co[i][1] for i in t) / 3)
        if inside(c, outline) and not any(inside(c, h) for h in holes):
            keep.append(t)
    return [tuple(c) for c in co], keep, src


def plate(base, outline, holes, place, w0, w1, mk, sharp=30.0):
    """A flat plate (outline with holes cut through), depth w0..w1; place(u, v, w) -> Godot."""
    co, tris, _ = cdt(outline, holes)
    bm = bmesh.new()
    A = [bm.verts.new(V3(place(c[0], c[1], w0))) for c in co]
    B = [bm.verts.new(V3(place(c[0], c[1], w1))) for c in co]
    for t in tris:
        bm.faces.new([A[i] for i in t])
        bm.faces.new([B[i] for i in t[::-1]])
    for e in [e for e in bm.edges if e.is_boundary]:
        a, b = e.verts
        if a in A and b in A:
            ia, ib = A.index(a), A.index(b)
            bm.faces.new((a, b, B[ib], B[ia]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp)
