# Back sides for single-sided surfaces. The game draws only a face's front, so a surface whose back a
# player can see vanishes from there (keter, 2026-12-18). close_backs(objs) runs last, on the finished
# and painted meshes: it looks at the model from many open spots, and every face met from behind gets a
# copy facing the other way, with the same paint, UVs and shading edges. Faces nobody can see from
# behind stay single. Glass is drawn from both sides already and is left alone. settle_fronts then cuts
# away what lies a few millimeters under another surface, so nothing flickers.
import bmesh as _bm
import numpy as _np
import random as _random
from mathutils import Vector as _V
from mathutils.bvhtree import BVHTree as _BVH


def _glass(m):
    return m is not None and "glass" in m.name.lower() and m.name.startswith("city_")


def cut(poly, a, b, keep_left):
    """The part of a convex outline left (or right) of the line a to b."""
    out, g = [], 1.0 if keep_left else -1.0
    side = [g * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) for p in poly]
    for k, p in enumerate(poly):
        p2, d, d2 = poly[(k + 1) % len(poly)], side[k], side[(k + 1) % len(poly)]
        if d >= 0:
            out.append(p)
        if d * d2 < 0:
            t = d / (d - d2)
            out.append((p[0] + (p2[0] - p[0]) * t, p[1] + (p2[1] - p[1]) * t))
    return out if len(out) > 2 else None


def area(poly):
    return 0.5 * sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(poly, poly[1:] + poly[:1]))


def thin(poly):
    return area(poly) < 0.0015 * max(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a in poly for b in poly) / 2


def _drop_crumbs(o):
    """Deletes loose single faces under 6 mm (left over from cutting and decimating): nobody sees them,
    and they count as floating pieces."""
    me = o.data
    key = [tuple(round(c, 4) for c in v.co) for v in me.vertices]
    used = {}
    for p in me.polygons:
        for k in {key[i] for i in p.vertices}:
            used[k] = used.get(k, 0) + 1
    bad = [p.index for p in me.polygons if all(used[key[i]] == 1 for i in p.vertices)
           and max((me.vertices[a].co - me.vertices[b].co).length for a in p.vertices for b in p.vertices) < 0.006]
    if bad:
        bm = _bm.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        _bm.ops.delete(bm, geom=[bm.faces[i] for i in bad], context="FACES")
        bm.to_mesh(me)
        bm.free()


def close_backs(objs, eyes=None, looks=320, seed=7):
    """objs: the visible meshes about to be exported. Returns how many triangles it added."""
    objs = [o for o in objs if o.type == "MESH" and len(o.data.polygons)]
    for o in objs:
        _drop_crumbs(o)
    V, F, own, nverts = [], [], [], []
    for k, o in enumerate(objs):
        me, M, b = o.data, o.matrix_world, len(V)
        V += [M @ v.co for v in me.vertices]
        nverts.append(len(me.vertices))
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            if not (len(me.materials) and _glass(me.materials[t.material_index])):
                F.append([b + i for i in t.vertices])
                own.append((k, t.polygon_index))
    if not F:
        return 0
    T = _BVH.FromPolygons(V, F, epsilon=0.0)
    lo, hi = _V([min(v[i] for v in V) for i in range(3)]), _V([max(v[i] for v in V) for i in range(3)])
    size = max(hi - lo)
    eyes = eyes or (2600 if size > 7 else 900)
    r = _random.Random(seed)
    cen = [(V[f[0]] + V[f[1]] + V[f[2]]) / 3 for f in F]
    seen = set()
    spots = []

    def look(O, n):
        """The faces met from behind from O, or None when O is inside something solid."""
        hits, back = 0, []
        for _j in range(n):
            d = cen[r.randrange(len(cen))] - O if r.random() < 0.5 else _V([r.uniform(lo[i], hi[i]) for i in range(3)]) - O
            if d.length < 0.02:
                continue
            h = T.ray_cast(O, d.normalized(), 80)
            if h[0]:
                hits += 1
                if h[1].dot(d) > 0.01 * d.length:
                    back.append(h[2])
        return back if hits and len(back) < 0.25 * hits else None

    for _k in range(eyes):
        e = r.choice((0.3, 1.0, 2.5))
        O = _V([r.uniform(lo[i] - e, hi[i] + e) for i in range(3)])
        O.z = max(0.3 if lo.z > -0.3 else lo.z + 0.3, O.z)
        b = look(O, looks)
        if b is not None:
            spots.append(O)
            seen.update(b)
    # The faces round each find, tested one by one: their back is in view of a spot too.
    poly = {}
    for i, q in enumerate(own):
        poly.setdefault(q, []).append(i)
    at = {}
    for i, f in enumerate(F):
        for a in f:
            at.setdefault(tuple(round(c, 4) for c in V[a]), []).append(i)
    marked = {own[i] for i in seen}
    todo, tested = list(seen), set(seen)
    while todo:
        i = todo.pop()
        for a in F[i]:
            for j in at[tuple(round(c, 4) for c in V[a])]:
                if j in tested:
                    continue
                tested.add(j)
                A, B, C = (V[q] for q in F[j])
                n = (B - A).cross(C - A)
                if n.length < 1e-12:
                    continue
                n.normalize()
                p = cen[j] - n * 0.0008
                for O in r.sample(spots, min(len(spots), 60)):
                    d = O - p
                    if d.dot(n) < -0.02 * d.length and T.ray_cast(p, d.normalized(), d.length)[0] is None:
                        marked.add(own[j])
                        todo.append(j)
                        break
    # A back side never lands on another surface that already looks the same way (they would flicker):
    # where one lies within 7 mm, that one is what you see, and of two new ones the outer stays. The
    # covered part is cut out of the copy exactly, triangle by triangle.
    of = {}
    for i, q in enumerate(own):
        of.setdefault(q, []).append(i)
    P3 = _np.array([[V[a][:] for a in f] for f in F], dtype=float)
    N3 = _np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0])
    A2 = _np.linalg.norm(N3, axis=1)
    N3 /= _np.maximum(A2, 1e-12)[:, None]
    L3, H3 = P3.min(1) - 0.0075, P3.max(1) + 0.0075
    mk = _np.array([q in marked for q in own])
    fine = A2 > 8e-7      # slivers would count as loose pieces

    def open_parts(i):
        """(whole, pieces): the outlines of triangle i that no other surface covers."""
        q, n = own[i], N3[i]
        c = _np.flatnonzero((L3 <= H3[i] - 0.0075).all(1) & (H3 >= L3[i] + 0.0075).all(1) & fine)
        dot = N3[c] @ n
        c = c[(dot < -0.9985) | ((dot > 0.9985) & mk[c])]
        u = P3[i, 1] - P3[i, 0]
        u = u / _np.linalg.norm(u)
        w = _np.cross(n, u)
        flat = lambda t: [(float((p - P3[i, 0]) @ u), float((p - P3[i, 0]) @ w)) for p in P3[t]]
        pieces, whole = [flat(i)], True
        for t in c:
            if own[t] == q:
                continue
            same = N3[t] @ n > 0
            C = flat(t)
            C = C if area(C) > 0 else C[::-1]
            nxt = []
            for poly in pieces:
                inside, rest = poly, []
                for k in range(3):
                    o = cut(inside, C[k], C[(k + 1) % 3], False)
                    inside = cut(inside, C[k], C[(k + 1) % 3], True)
                    if o:
                        rest.append(o)
                    if not inside:
                        break
                if not inside or area(inside) < 1e-7:
                    nxt.append(poly)
                    continue
                m = [sum(p[e] for p in inside) / len(inside) for e in (0, 1)]
                far = float((P3[i, 0] + u * m[0] + w * m[1] - P3[t, 0]) @ N3[t]) * (1.0 if same else -1.0)      # over 0: t lies beyond
                if abs(far) > 0.0075 or same and (far < -1e-5 or abs(far) <= 1e-5 and own[t] > q):
                    nxt.append(poly)
                    continue
                whole = False
                nxt += [x for x in rest if not thin(x)]
            pieces = nxt
        return whole, [[_V(P3[i, 0] + u * p[0] + w * p[1]) for p in x] for x in pieces]

    state, cutup = {}, {}
    for q in marked:
        got = [(i, _V(N3[i])) + open_parts(i) for i in of[q] if fine[i]]
        state[q] = 2 if not any(x[3] for x in got) else 0 if all(x[2] for x in got) else 1
        if state[q] == 1:
            cutup[q] = got
    added = 0
    base = 0
    for k, o in enumerate(objs):
        Mi = o.matrix_world.inverted()
        free, some = [sorted(p for (q, p) in marked if q == k and state[(q, p)] == w) for w in (0, 1)]
        if free or some:
            cn = [n.vector.copy() for n in o.data.corner_normals]
            bm = _bm.new()
            bm.from_mesh(o.data)
            keep = bm.loops.layers.float_vector.new("keep_n")      # a copy shades as its front does
            bm.faces.ensure_lookup_table()
            for l, n in zip((l for f in bm.faces for l in f.loops), cn):
                l[keep] = n
            fs = [bm.faces[i] for i in free]
            nf = [g for g in _bm.ops.duplicate(bm, geom=fs)["geom"] if isinstance(g, _bm.types.BMFace)] if fs else []
            if nf:
                _bm.ops.reverse_faces(bm, faces=nf)
                for f in nf:
                    for l in f.loops:
                        l[keep] = -l[keep]
            added += sum(len(f.verts) - 2 for f in nf)
            lays = [lay for c in (bm.loops.layers.color, bm.loops.layers.float_color, bm.loops.layers.uv) for lay in c.values()] + [keep]
            made = {}

            def vert(p):
                key = tuple(round(c, 5) for c in p)
                if key not in made:
                    made[key] = bm.verts.new(Mi @ p)
                return made[key]

            for at_ in some:
                bm.faces.ensure_lookup_table()
                f = bm.faces[at_]
                lp = {l.vert.index: l for l in f.loops}
                for (i, n, _whole, parts) in cutup[(k, at_)]:
                    P = [V[j] for j in F[i]]
                    ls = [lp[j - base] for j in F[i]]
                    full = (P[1] - P[0]).cross(P[2] - P[0]).dot(n)
                    for C in [(x[0], x[e], x[e + 1]) for x in parts for e in range(1, len(x) - 1)]:
                        if (C[1] - C[0]).cross(C[2] - C[0]).length < 1e-5 or max((C[e] - C[e - 1]).length for e in range(3)) < 0.004:
                            continue
                        if (C[1] - C[0]).cross(C[2] - C[0]).dot(n) > 0:
                            C = (C[0], C[2], C[1])      # facing the other way
                        vs = [vert(c) for c in C]
                        if len(set(vs)) < 3 or bm.faces.get(vs):
                            continue
                        g = bm.faces.new(vs)
                        g.material_index, g.smooth = f.material_index, f.smooth
                        added += 1
                        for l, c in zip(g.loops, C):
                            b = [(P[a - 2] - c).cross(P[a - 1] - c).dot(n) / full for a in range(3)]
                            for lay in lays:
                                vals = [x[lay].uv if hasattr(x[lay], "uv") else x[lay] for x in ls]
                                mix = [sum(b[a] * vals[a][e] for a in range(3)) for e in range(len(vals[0]))]
                                if hasattr(l[lay], "uv"):
                                    l[lay].uv = mix
                                elif lay.name == "keep_n":
                                    l[lay] = -_V(mix)
                                else:
                                    l[lay] = [min(max(v[e] for v in vals), max(min(v[e] for v in vals), x)) for e, x in enumerate(mix)]      # no darker or lighter than the corners
            bm.to_mesh(o.data)
            bm.free()
            o.data["own_n"] = len(some)
        base += nverts[k]
        o.data.update()
    print("BACKS %d tris added on %d" % (added, len(F)))
    settle_fronts(objs)
    return added


def _pairs(P, N, lim):
    """Pairs (lower, upper) of triangles looking the same way whose planes are at most lim apart and
    whose boxes meet, found cell by cell."""
    L, H = P.min(1) - lim, P.max(1) + lim
    cell = 0.35
    a, b = _np.floor(L / cell).astype(int), _np.floor(H / cell).astype(int)
    grid = {}
    for i in range(len(P)):
        for x in range(a[i, 0], b[i, 0] + 1):
            for y in range(a[i, 1], b[i, 1] + 1):
                for z in range(a[i, 2], b[i, 2] + 1):
                    grid.setdefault((x, y, z), []).append(i)
    C = P.mean(1)
    out = set()
    for m in grid.values():
        m = _np.array(m)
        for at in range(0, len(m), 400):
            g = m[at:at + 400]
            ok = N[g] @ N[m].T > 0.9985
            ok &= (L[g][:, None] <= H[m][None]).all(2) & (H[g][:, None] >= L[m][None]).all(2)
            x, y = _np.nonzero(ok)
            x, y = g[x], m[y]
            k = x != y
            x, y = x[k], y[k]
            # how far x's corners lie from y's plane, and the other way: some part of both is close
            near = _np.abs(((P[x] - C[y][:, None]) * N[y][:, None]).sum(2)).min(1) < lim * 2
            out.update(zip(x[near].tolist(), y[near].tolist()))
    return out


def settle_fronts(objs, lim=0.0062):
    """Where one surface lies within lim under another that looks the same way, the two flicker far
    off. What the upper one covers is cut out of the lower one; shading, paint and UVs stay. Runs
    last: it fixes every corner's normal. Returns how many triangles it cut."""
    objs = [o for o in objs if o.type == "MESH" and len(o.data.polygons)]
    P, own, loops, nrm = [], [], [], []
    for k, o in enumerate(objs):
        me, M = o.data, o.matrix_world
        Q = M.to_3x3().inverted().transposed()
        keep = me.attributes.get("keep_n")
        cn = [(Q @ n.vector).normalized() for n in (keep.data if keep else me.corner_normals)]
        if keep:
            me.attributes.remove(keep)
        nrm.append(cn)
        W = [M @ v.co for v in me.vertices]
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            if not (len(me.materials) and _glass(me.materials[t.material_index])):
                P.append([W[i][:] for i in t.vertices])
                own.append((k, t.polygon_index))
                loops.append(tuple(t.loops))
    if not P:
        return 0
    cut_before = [bool(o.data.pop("own_n", 0)) for o in objs]
    P = _np.array(P, dtype=float)
    N = _np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    A = _np.linalg.norm(N, axis=1)
    N /= _np.maximum(A, 1e-12)[:, None]
    fine = A > 2e-6
    dress = [o.name.startswith("Dress") for o in objs]      # dressings never show together: they don't cut each other
    over = {}
    for (i, t) in _pairs(P, N, lim):
        if fine[i] and fine[t] and own[i] != own[t] and not (dress[own[i][0]] and dress[own[t][0]] and own[i][0] != own[t][0]):
            over.setdefault(i, []).append(t)
    gone = {}      # triangle: the outlines left of it
    for i, ts in over.items():
        n = N[i]
        u = P[i, 1] - P[i, 0]
        u = u / _np.linalg.norm(u)
        w = _np.cross(n, u)
        flat = lambda t: [(float((p - P[i, 0]) @ u), float((p - P[i, 0]) @ w)) for p in P[t]]
        pieces, hit = [flat(i)], False
        for t in sorted(ts):
            C = flat(t)
            nxt = []
            for poly in pieces:
                inside, rest = poly, []
                for k in range(3):
                    o = cut(inside, C[k], C[(k + 1) % 3], False)
                    inside = cut(inside, C[k], C[(k + 1) % 3], True)
                    if o:
                        rest.append(o)
                    if not inside:
                        break
                if not inside or area(inside) < 2e-6:
                    nxt.append(poly)
                    continue
                m = [sum(p[e] for p in inside) / len(inside) for e in (0, 1)]
                far = float((P[t, 0] - (P[i, 0] + u * m[0] + w * m[1])) @ N[t])      # over 0: t lies in front
                if far > lim or far < -1e-5 or abs(far) <= 1e-5 and t > i:
                    nxt.append(poly)
                    continue
                hit = True
                nxt += [x for x in rest if not thin(x)]
            pieces = nxt
        if hit:
            gone[i] = pieces
    for k, o in enumerate(objs):
        faces = {}
        for i, pieces in gone.items():
            if own[i][0] == k:
                faces.setdefault(own[i][1], {})[i] = pieces
        if not faces and not cut_before[k]:
            continue
        for i, q in enumerate(own):
            if q[0] == k and q[1] in faces:
                faces[q[1]].setdefault(i, None)      # the face's other triangles stay whole
        Mi = o.matrix_world.inverted()
        bm = _bm.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        lay_n = bm.loops.layers.float_vector.new("keep_n")
        bm.faces.ensure_lookup_table()
        j = 0
        for f in bm.faces:
            for l in f.loops:
                l[lay_n] = nrm[k][j]
                j += 1
        lays = [lay for c in (bm.loops.layers.color, bm.loops.layers.float_color, bm.loops.layers.uv, bm.loops.layers.float_vector) for lay in c.values()]
        made, dead = {}, []

        def vert(p):
            key = tuple(round(c, 5) for c in p)
            if key not in made:
                made[key] = bm.verts.new(Mi @ _V(p))
            return made[key]

        first = [0]
        for p in o.data.polygons:
            first.append(first[-1] + p.loop_total)
        todo = sorted(faces)
        bm.faces.ensure_lookup_table()
        old = {q: bm.faces[q] for q in todo}
        for q in todo:
            f = old[q]
            dead.append(f)
            fl = list(f.loops)
            for i, pieces in faces[q].items():
                ls = [fl[a - first[q]] for a in loops[i]]
                T3, n = [_V(p) for p in P[i]], _V(N[i])
                full = (T3[1] - T3[0]).cross(T3[2] - T3[0]).dot(n)
                if abs(full) < 1e-12:
                    continue
                if pieces is None:
                    parts = [T3]
                else:
                    u = (T3[1] - T3[0]).normalized()
                    w = n.cross(u)
                    parts = [[T3[0] + u * a + w * b for (a, b) in x] for x in pieces]
                for C in [(x[0], x[e], x[e + 1]) for x in parts for e in range(1, len(x) - 1)]:
                    if (C[1] - C[0]).cross(C[2] - C[0]).length < 4e-7 or max((C[e] - C[e - 1]).length for e in range(3)) < 0.004:
                        continue
                    vs = [vert(c) for c in C]
                    if len(set(vs)) < 3 or bm.faces.get(vs):
                        continue
                    g = bm.faces.new(vs)
                    g.material_index, g.smooth = f.material_index, f.smooth
                    for l, c in zip(g.loops, C):
                        b = [(T3[a - 2] - c).cross(T3[a - 1] - c).dot(n) / full for a in range(3)]
                        for lay in lays:
                            vals = [x[lay].uv if hasattr(x[lay], "uv") else x[lay] for x in ls]
                            mix = [sum(b[a] * vals[a][e] for a in range(3)) for e in range(len(vals[0]))]
                            if hasattr(l[lay], "uv"):
                                l[lay].uv = mix
                            elif lay.name == "keep_n":
                                l[lay] = _V(mix)
                            else:
                                l[lay] = [min(max(v[e] for v in vals), max(min(v[e] for v in vals), x)) for e, x in enumerate(mix)]      # no darker or lighter than the corners
        _bm.ops.delete(bm, geom=dead, context="FACES_ONLY")
        _bm.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        at = o.data.attributes["keep_n"]
        R = o.matrix_world.to_3x3().transposed()
        want = [(R @ d.vector).normalized() for d in at.data]
        o.data.attributes.remove(at)
        o.data.normals_split_custom_set(want)
        o.data.update()
    print("SETTLED %d triangles cut under another surface" % len(gone))
    return len(gone)
