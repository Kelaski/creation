# What bullets hit, where the simple collision is bigger than the model (docs/decisions/
# 2026-12-19-hitboxes.md): players keep the smooth shapes, shots test the surface they can see.
# shot_shapes(objs) runs on the finished visible meshes, before close_backs:
#   * a collision body that closes a gap the player can see through (a car's windows, the space
#     under a bench, the rods of a railing) gets _OPEN in its name: the import scripts put it on
#     Motor.L_OPEN, which stops bodies and lets shots by;
#     (a wall with boarded windows too: solid for players, open to shots between the boards);
#   * one mesh, Shot-colonly, takes its place for shots (Motor.L_SHOT): the visible faces in and
#     within NEAR of those bodies, thinned out to within about TOL of what is drawn.
# A body that fits its model keeps stopping both, so most walls and floors cost nothing more.
# Leaves, wires and litter outside every body still stop nothing.
import bmesh as _bm
import bpy as _bpy
import math as _math
import numpy as _np
import random as _random
import re as _re
from mathutils import Vector as _V
from mathutils.bvhtree import BVHTree as _BVH

NEAR = 0.1
TOL = 0.012
GAP_SHARE = 0.02      # this share of the rays through a body meeting nothing drawn makes it open
DEEP = 0.15
DEEP_SHARE = 0.12     # ...or this share meeting the model only DEEP past the body's surface


def _world(o):
    me, M = o.data, o.matrix_world
    me.calc_loop_triangles()
    return [M @ v.co for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles]


def _islands(V, F):
    key, up = {}, {}

    def find(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    ids = []
    for v in V:
        k = tuple(round(c, 3) for c in v)
        key.setdefault(k, len(key))
        ids.append(key[k])
    up.update({i: i for i in range(len(key))})
    for f in F:
        a = find(ids[f[0]])
        for q in f[1:]:
            up[find(ids[q])] = a
    out = {}
    for f in F:
        out.setdefault(find(ids[f[0]]), []).append(f)
    return list(out.values())


def _planes(pts):
    """The outward planes (n, d) of the convex hull of pts (slivers have no direction to trust)."""
    bm = _bm.new()
    for p in pts:
        bm.verts.new(p)
    _bm.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    _bm.ops.convex_hull(bm, input=bm.verts[:])
    _bm.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    if not bm.faces:
        bm.free()
        return _np.zeros((0, 4))
    _bm.ops.dissolve_limit(bm, angle_limit=0.004, verts=bm.verts[:], edges=bm.edges[:])
    V = [v.co.copy() for v in bm.verts]
    cen = sum(V, _V()) / len(V)
    out = []
    for f in bm.faces:
        f.normal_update()
        n = f.normal.copy()
        if f.calc_area() < 1e-5 or n.length < 0.5:
            continue
        n = -n if (cen - f.verts[0].co).dot(n) > 0 else n
        d = max(v.dot(n) for v in V)
        if d - f.verts[0].co.dot(n) < 0.01:
            out.append([n.x, n.y, n.z, d])
    bm.free()
    return _np.array(out)


def _opens(V, F, T, r, n=420):
    """(share of rays through the body that meet nothing drawn, share that meet it only deep inside)"""
    B = _BVH.FromPolygons(V, F, epsilon=0.0)
    w = [((V[b] - V[a]).cross(V[c] - V[a])).length for (a, b, c) in F]
    if sum(w) < 1e-6:
        return 0.0, 0.0
    cen = sum(V, _V()) / len(V)
    free = deep = total = 0
    for f in r.choices(F, w, k=n):
        a, b = r.random(), r.random()
        a, b = (a, b) if a + b < 1 else (1 - a, 1 - b)
        p = V[f[0]] * (1 - a - b) + V[f[1]] * a + V[f[2]] * b
        m = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]]).normalized()
        m = m if (cen - p).dot(m) <= 0 or len(F) > 60 else -m
        d = _V([r.gauss(0, 1) for _ in range(3)]).normalized()
        d = -d if d.dot(m) > 0 else d
        d = (d - m * 0.5).normalized()
        out = B.ray_cast(p + d * 1e-3, d, 60)
        if not out[0] or out[3] < 0.03:
            continue
        total += 1
        h = T.ray_cast(p - d * NEAR, d, out[3] + 2 * NEAR)
        free += h[0] is None
        deep += h[0] is not None and h[3] > NEAR + DEEP
    return (free / total, deep / total) if total > 40 else (0.0, 0.0)


def _thin(V, F):
    """The faces as one light mesh: bolts dropped, flat parts merged, then collapsed while it stays
    within TOL of the drawn surface."""
    keep = []
    for isl in _islands(V, F):
        P = [V[i] for f in isl for i in f]
        if max(max(p[k] for p in P) - min(p[k] for p in P) for k in range(3)) > 0.05:
            keep += isl
    if not keep:
        return None
    bm = _bm.new()
    made = {}
    for f in keep:
        vs = []
        for i in f:
            k = tuple(round(c, 3) for c in V[i])
            if k not in made:
                made[k] = bm.verts.new(V[i])
            vs.append(made[k])
        if len(set(vs)) == 3 and not bm.faces.get(vs):
            bm.faces.new(vs)
    _bm.ops.dissolve_limit(bm, angle_limit=0.09, verts=bm.verts[:], edges=bm.edges[:])
    _bm.ops.triangulate(bm, faces=bm.faces[:])
    me = _bpy.data.meshes.new("Shot")
    bm.to_mesh(me)
    bm.free()
    o = _bpy.data.objects.new("Shot", me)
    _bpy.context.scene.collection.objects.link(o)
    r = _random.Random(3)
    probe = []
    for f in r.choices(keep, [((V[b] - V[a]).cross(V[c] - V[a])).length + 1e-9 for (a, b, c) in keep], k=2500):
        a, b = r.random(), r.random()
        a, b = (a, b) if a + b < 1 else (1 - a, 1 - b)
        probe.append(V[f[0]] * (1 - a - b) + V[f[1]] * a + V[f[2]] * b)
    full = _BVH.FromPolygons(V, keep, epsilon=0.0)
    best = None
    for ratio in (0.6, 0.4, 0.27, 0.18, 0.12, 0.08, 0.05, 0.03):
        m = o.modifiers.new("D", "DECIMATE")
        m.ratio = ratio
        ev = o.evaluated_get(_bpy.context.evaluated_depsgraph_get())
        t = _bpy.data.meshes.new_from_object(ev)
        o.modifiers.remove(m)
        v2, f2 = [v.co.copy() for v in t.vertices], [tuple(p.vertices) for p in t.polygons]
        ok = len(f2) > 3
        if ok:
            B = _BVH.FromPolygons(v2, f2, epsilon=0.0)
            e = sorted(B.find_nearest(p)[3] for p in probe)
            e2 = sorted(full.find_nearest((v2[f[0]] + v2[f[1]] + v2[f[2]]) / 3)[3] for f in f2)
            ok = e[int(len(e) * 0.98)] < TOL and e2[int(len(e2) * 0.98)] < TOL
        if not ok:
            _bpy.data.meshes.remove(t)
            break
        if best:
            _bpy.data.meshes.remove(best)
        best = t
    if best:
        o.data = best
    o.data.materials.clear()
    for a in [a.name for a in o.data.attributes if not a.is_required and not a.is_internal]:
        o.data.attributes.remove(o.data.attributes[a])
    return o


def _corners(pts):
    """Only the points on the hull of pts (each cut adds far more than it needs)."""
    bm = _bm.new()
    for p in pts:
        bm.verts.new(p)
    _bm.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    if len(bm.verts) > 3:
        _bm.ops.convex_hull(bm, input=bm.verts[:])
    out = [v.co.copy() for v in bm.verts if v.link_faces or len(bm.verts) < 4]
    bm.free()
    return out


def _clip(pts, lo, hi):
    """The convex piece with corners pts, minus the box lo..hi: the convex pieces left (corner lists)."""
    out = []
    for k in range(3):
        for (n, at) in ((1.0, hi[k]), (-1.0, -lo[k])):       # outside: n * p[k] > at
            side = [n * p[k] - at for p in pts]
            if max(side) < 1e-4:
                continue
            mix = [p + (q - p) * (s / (s - t)) for p, s in zip(pts, side) for q, t in zip(pts, side) if s > 1e-6 and t < -1e-6]
            out.append(_corners([p for p, s in zip(pts, side) if s >= -1e-6] + mix))
            pts = _corners([p for p, s in zip(pts, side) if s <= 1e-6] + mix)
            if len(pts) < 4:
                return out
    return out


def _hull(pts):
    bm = _bm.new()
    for p in pts:
        bm.verts.new(p)
    _bm.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    _bm.ops.convex_hull(bm, input=bm.verts[:])
    _bm.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    tri = [[v.co.copy() for v in f.verts] for f in bm.faces if f.calc_area() > 1e-8]
    bm.free()
    return tri


# ---------------------------------------------------------------- what stops players
# A hull drawn round a whole car or sofa also fills the air over the hood or the seat, where a player
# fits. fit_bodies tightens the convex parts of every body that is clearly bigger than its model onto
# what is drawn, and cuts a part in two where that frees room for a player. A part only ever shrinks,
# so nothing new gets blocked and no top rises.
MOST = 7              # slants on one part
BIG = 15.0            # m3: the decks, tanks and bins may take more cuts
WELD = 0.01           # m: corners of a finished part closer than this become one
SPARE = 0.02          # m2: what may stick out of a part (a mirror, a bent rod)
SLANTS = [(_math.cos(a), _math.sin(a)) for a in (_math.radians(d) for d in (15, 30, 45, 60, 75, 105, 120, 135, 150, 165, 195, 210, 225, 240, 255, 285, 300, 315, 330, 345))]
BEVELS = _np.array([(c, 0.0, s) for (c, s) in SLANTS] + [(0.0, c, s) for (c, s) in SLANTS] + [(c, s, 0.0) for (c, s) in SLANTS if abs(abs(c) - abs(s)) < 0.01]
                   + [(c * 0.7071, t * 0.7071, s) for (c, s) in ((_math.cos(_math.radians(e)), _math.sin(_math.radians(e))) for e in (20, 35, 50, 65, -35, -50)) for (c, t) in ((c, c), (c, -c), (-c, c), (-c, -c))])
LOOK = _np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float)
STAND = [(0.0, 0.0, 0.28), (0.28, 0.0, 0.0), (-0.28, 0.0, 0.0), (0.0, 0.28, 0.0), (0.0, -0.28, 0.0), (0.0, 0.0, -0.63)]


def _volume(pts):
    c = sum(pts, _V()) / len(pts)
    return sum(abs((a - c).dot((b - c).cross(d - c))) for (a, b, d) in _hull(pts)) / 6.0


def _cut_off(pts, n, d):
    """The convex piece with corners pts, without what lies past the plane n.p = d."""
    side = [p.dot(n) - d for p in pts]
    if max(side) < 1e-5:
        return pts
    mix = [p + (q - p) * (s / (s - t)) for p, s in zip(pts, side) for q, t in zip(pts, side) if s > 1e-6 and t < -1e-6]
    keep = [p for p, s in zip(pts, side) if s <= 1e-6] + mix
    return _corners(keep) if len(keep) > 3 else []


def _within(pts, Q):
    ok = _np.ones(len(Q), bool)
    for pl in _planes(pts):
        ok &= Q @ _np.array(pl[:3]) <= pl[3] + 1e-4
    return Q[ok]


def _fitted(pts, Q, per, bevel=True):
    """pts tightened onto the drawn points Q inside it; per: the area one point stands for."""
    Q = _within(pts, Q)
    spare = int(SPARE / per) + 1
    if len(Q) < spare * 4:
        return pts, Q

    def reach(n):
        return float(_np.partition(Q @ n, len(Q) - spare)[len(Q) - spare]) + 0.004
    own = []
    for pl in _planes(pts):
        n = _np.array(pl[:3])
        if all(n @ m < 0.9999 for m in own):
            own.append(n)
    for n in own:
        far = reach(n)
        if max(p.dot(_V(n)) for p in pts) - far > (0.3 if n[2] < -0.9 else 0.01):
            cut = _cut_off(pts, _V(n), far)
            if len(cut) < 4:
                return pts, Q
            pts = cut
    if bevel:      # then the few slants that take off the most
        fars = [reach(n) for n in BEVELS]
        for _ in range(MOST if _volume(pts) < BIG else 2 * MOST):
            gain, k = max((max(p.dot(_V(n)) for p in pts) - f, k) for k, (n, f) in enumerate(zip(BEVELS, fars)))
            if gain < 0.06:
                break
            cut = _cut_off(pts, _V(BEVELS[k]), fars[k])
            if len(cut) < 4:
                break
            pts = cut
    return pts, Q


def _room(pts, parts, T, r, n=160):
    """The volume of pts outside parts that a crouched player could take up."""
    lo, hi = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
    Q = _np.array([[r.uniform(lo[k], hi[k]) for k in range(3)] for _ in range(n * 3)])
    Q = _within(pts, Q)
    box = (hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2])
    got = 0
    for q in Q:
        if any(len(_within(x, q[None])) for x in parts):
            continue
        for o in STAND:
            c = _V(q) + _V(o)
            if c.z > 0.33 and all(T.find_nearest(c + _V((0, 0, u)), 0.325)[0] is None for u in (0.0, 0.17, 0.34)):
                # the inside of a closed silo or deck is nobody's room: some way out has to be open
                got += sum(T.ray_cast(c, _V(m).normalized(), 60)[0] is None for m in LOOK if m[2] >= 0) > 1
                break
    return box * got / (n * 3)


def _split(pts, Q, per, T, r, deep=0, tilt=()):
    if not deep and _volume(pts) > BIG:      # a tilted deck is cut along its own sides too
        tilt = [_V(pl[:3]) for pl in _planes(pts)]
    pts, Q = _fitted(pts, Q, per)
    v0, best = _volume(pts), None
    if deep > (4 if v0 > BIG else 2) or len(Q) < 200:
        return [pts]
    axes = [_V((1, 0, 0)), _V((0, 1, 0)), _V((0, 0, 1))]
    for n in tilt:
        if all(abs(n.dot(a)) < 0.995 for a in axes) and len(axes) < 6:
            axes.append(n)
    light = Q if len(Q) < 6000 else Q[:: len(Q) // 6000 + 1]
    lper = per * len(Q) / len(light)
    spare = int(SPARE / lper) + 1
    for n in axes:
        a, b = min(p.dot(n) for p in pts), max(p.dot(n) for p in pts)
        if b - a < 0.3:
            continue
        N = 12
        # each slab's size, quickly: the hull of its outermost drawn points
        slot = _np.clip(((light @ _np.array(n) - a) / (b - a) * N).astype(int), 0, N - 1)
        far = []
        for i in range(N):
            q = light[slot == i]
            skip = min(len(q) - 1, spare)
            far.append([] if len(q) < 2 * spare else [_V(q[k]) for k in {int(_np.argpartition(q @ m, len(q) - 1 - skip)[len(q) - 1 - skip]) for m in LOOK}])
        slab = {}
        for i in range(N):
            for j in range(i + 1, N + 1):
                got = [x for y in far[i:j] for x in y]
                slab[(i, j)] = _volume(got) if len(got) > 5 else 0.0
        for i in range(1, N):      # in two, or in three (a booth: backrest, table, backrest)
            for cuts in [(0, i, N)] + [(0, i, j, N) for j in range(i + 1, N)]:
                v = sum(slab[c] for c in zip(cuts, cuts[1:])) - slab[(0, N)] + 0.02 * v0 * (len(cuts) - 3)
                if best is None or v < best[0]:
                    best = (v, n, [a + (b - a) * c / N for c in cuts[1:-1]])
    if best is None:
        return [pts]
    (_, n, ats) = best
    best, rest = [], pts
    for at in ats:
        best.append(_cut_off(rest, n, at))
        rest = _cut_off(rest, -n, -at) if len(rest) > 3 else []
    best = [_fitted(x, light, lper)[0] for x in best + [rest] if len(x) > 3]
    if v0 - sum(_volume(x) for x in best) < max(0.05, min(0.4, 0.03 * v0)) or _room(pts, best, T, r) < 0.03:
        return [pts]
    return [y for x in best for y in _split(x, Q, per, T, r, deep + 1, tilt)]


def _solids(v, isl):
    """One island of a collision mesh as convex corner lists, or None when it can't be told apart. Boxes
    that share corners (a pool's walls and floor) make one island: their hull would fill the hollow."""
    def solid(faces):
        pts = _corners([v[i] for g in faces for i in g])
        own = abs(sum(v[g[0]].dot(v[g[1]].cross(v[g[k]])) for g in faces for k in range(2, len(g)))) / 6
        return pts if len(pts) > 3 and _volume(pts) <= own * 1.03 + 1e-6 else None
    whole = solid(isl)
    if whole:
        return [whole]
    up = {i: i for g in isl for i in g}

    def find(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    for g in isl:
        for q in g[1:]:
            up[find(q)] = find(g[0])
    pieces = {}
    for g in isl:
        pieces.setdefault(find(g[0]), []).append(g)
    out = [solid(g) for g in pieces.values()]
    return out if all(out) else None


def fit_bodies(objs, only=None):
    """objs: the visible meshes. Runs on every collision body much bigger than its model (only: just
    those whose name starts so). Returns how many it changed."""
    cols = [o for o in _bpy.data.objects if o.type == "MESH" and o.name.endswith("colonly") and len(o.data.polygons) and not o.get("fitted") and (only is None or o.name.startswith(only))]
    V, F = [], []
    for o in objs:
        if o.type == "MESH" and len(o.data.polygons):
            v, f = _world(o)
            F += [tuple(len(V) + i for i in t) for t in f]
            V += v
    if not F or not cols:
        return 0
    T = _BVH.FromPolygons(V, F, epsilon=0.0)
    r, rng = _random.Random(5), _np.random.default_rng(5)
    tri = _np.array([p[:] for p in V])[_np.array(F)]
    size = _np.linalg.norm(_np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    said = []
    for o in cols:
        v, f = _world(o)
        free, deep = _opens(v, f, T, r)
        if free <= GAP_SHARE and deep <= DEEP_SHARE:
            continue
        parts, seen, hollow = [], set(), []      # hollow: faces kept as they are
        for isl in _islands(v, f):
            solids = _solids(v, isl)
            if solids is None and o.name.endswith("convcolonly"):
                solids = [_corners([v[i] for g in isl for i in g])]      # the engine takes its hull anyway
            if solids is None:
                hollow += [[v[g[0]], v[g[k - 1]], v[g[k]]] for g in isl for k in range(2, len(g))]
            for pts in solids or ():
                key = tuple(sorted(tuple(round(c, 3) for c in p) for p in pts))
                if len(pts) > 3 and key not in seen:
                    seen.add(key)
                    parts.append(pts)
        out = []
        for pts in parts:
            lo, hi = _np.array([min(p[k] for p in pts) for k in range(3)]), _np.array([max(p[k] for p in pts) for k in range(3)])
            near = _np.flatnonzero((tri.min(1) <= hi).all(1) & (tri.max(1) >= lo).all(1) & (size > 1e-9))
            if not len(near):
                out.append(pts)
                continue
            A = size[near].sum()
            n = int(min(90000, max(4000, A / 0.0006)))
            pick = near[rng.choice(len(near), n, p=size[near] / A)]
            a, b = rng.random(n), rng.random(n)
            a, b = _np.where(a + b > 1, 1 - a, a), _np.where(a + b > 1, 1 - b, b)
            Q = tri[pick, 0] + (tri[pick, 1] - tri[pick, 0]) * a[:, None] + (tri[pick, 2] - tri[pick, 0]) * b[:, None]
            out += _split(pts, Q, A / n, T, r)
        was, now = sum(_volume(p) for p in parts), sum(_volume(p) for p in out)
        if was - now < 0.01 * was and len(out) == len(parts):
            continue
        said.append("%s %.2f to %.2f m3 in %d%s" % (o.name.split("-")[0], was, now, len(out), ", %d faces kept hollow" % len(hollow) if hollow else ""))
        Mi = o.matrix_world.inverted()
        sets = [[p] for p in out] if o.name.endswith("convcolonly") else [out]
        base, tail = o.name.rsplit("-", 1)
        for k, group in enumerate(sets):
            bm = _bm.new()
            for pts in group:
                for t in _hull(pts):
                    q = [Mi @ p for p in t]
                    bm.faces.new([bm.verts.new(p) for p in q])
            for t in hollow if k == 0 else ():
                bm.faces.new([bm.verts.new(Mi @ p) for p in t])
            if tail == "convcolonly":
                # cuts through a round post leave corners millimeters apart, and Jolt gives up on such a hull
                _bm.ops.remove_doubles(bm, verts=bm.verts[:], dist=WELD)
                _bm.ops.recalc_face_normals(bm, faces=bm.faces[:])
            me = _bpy.data.meshes.new(o.data.name)
            bm.to_mesh(me)
            bm.free()
            if k == 0:
                o.data, c = me, o
            else:
                c = o.copy()
                c.data = me
                for home in o.users_collection:
                    home.objects.link(c)
                c.name = "%s_part%d-%s" % (base, k + 1, tail)      # the import scripts make one body of them again
            c["fitted"] = 1      # keep_collision reads it back from the last .blend: never shrink twice
    print("FITTED " + (", ".join(said) if said else "nothing"))
    return len(said)


def shot_shapes(objs, holes=()):
    """objs: the visible meshes. holes: boxes (low corner, high corner) that stay solid for players and
    open to shots, the walls round them kept whole. Renames the open bodies and adds Shot-colonly. Returns its triangles."""
    cols = [o for o in _bpy.data.objects if o.type == "MESH" and o.name.endswith("colonly") and len(o.data.polygons)]
    V, F = [], []
    for o in objs:
        if o.type == "MESH" and len(o.data.polygons):
            v, f = _world(o)
            F += [tuple(len(V) + i for i in t) for t in f]
            V += v
    if not F or not cols:
        return 0
    T = _BVH.FromPolygons(V, F, epsilon=0.0)
    r = _random.Random(11)
    opened, parts, whole = [], [], []
    seen = {}
    for o in cols:
        v, f = _world(o)
        mine = [(lo, hi) for (lo, hi) in holes if all(min(p[k] for p in v) < (lo[k] + hi[k]) / 2 < max(p[k] for p in v) for k in range(3))]
        if mine and len(_islands(v, f)) == 1:
            left = [v]
            for (lo, hi) in mine:
                left = [x for pts in left for x in _clip(pts, lo, hi)]
                a, b = [c - 0.03 for c in lo], [c + 0.03 for c in hi]
                parts.append(_np.array([[float(s * (k == e)) for e in range(3)] + [b[k] if s > 0 else -a[k]] for k in range(3) for s in (1, -1)]))
            whole += [t for pts in left if len(pts) > 3 for t in _hull(pts)]
            opened.append("%s %d windows" % (o.name.split("-")[0], len(mine)))
            base, tail = o.name.rsplit("-", 1)
            o.name = "%s_OPEN-%s" % (base, tail)
            continue
        seen.setdefault(_re.sub(r"_part\d+-", "-", o.name), []).append((o, v, f) + _opens(v, f, T, r))
    for name, group in seen.items():      # the parts of one body open together
        (free, deep) = (max(g[k] for g in group) for k in (3, 4))
        if free > GAP_SHARE or deep > DEEP_SHARE:
            opened.append("%s %d/%d" % (name.split("-")[0], 100 * free, 100 * deep))
            for (o, v, f, _, _) in group:
                base, tail = o.name.rsplit("-", 1)
                o.name = "%s_OPEN-%s" % (base, tail)
                parts += [_planes([v[i] for g in isl for i in g]) for isl in _islands(v, f)]
    if not opened:
        print("SHOTS none open of %d" % len(cols))
        return 0
    P = _np.array([p[:] for p in V])
    tri = P[_np.array(F)]
    near = _np.zeros(len(F), bool)
    for pl in parts:
        if not len(pl):
            continue
        idx = _np.flatnonzero(~near)
        for n in pl:
            if not len(idx):
                break
            idx = idx[((tri[idx] @ n[:3]) - n[3]).min(1) < NEAR]
        near[idx] = True
    s = _thin(V, [F[i] for i in _np.flatnonzero(near)])
    if s is None:
        print("SHOTS nothing drawn near " + ", ".join(opened))
        return 0
    if whole:
        bm = _bm.new()
        bm.from_mesh(s.data)
        for t in whole:
            bm.faces.new([bm.verts.new(p) for p in t])
        bm.to_mesh(s.data)
        bm.free()
    s.name = s.data.name = "Shot-colonly"
    n = len(s.data.polygons)
    print("SHOTS %d tris of %d near %d of %d bodies: %s" % (n, int(near.sum()), len(opened), len(cols), ", ".join(opened)))
    return n
