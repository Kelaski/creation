# Smooth-gun kit (keter, 2026-12-13: every weapon rebuilt to the photo statue's standard). Exec'd by
# weapons.py into its namespace. A rebuilt gun is made of few, continuous, rounded pieces (lofts,
# turned parts, plates with real openings, blended wood) instead of piled hulls, and finish_gun()
# turns them into the game meshes: rounded edges, even triangles, paint chips whose edges are cut
# along smooth curves, and painted light. Everything ends up as vertex colors on two materials:
# vcol_gun (wood, paint, rubber, cloth) and vcol_gun_metal (a soft sheen).
# Godot coordinates (x right, y up, the gun along -z), like weapons.py.
P = tuple   # meshkit.py's point hook (the bus leans; a gun does not)
exec(open(ROOT + "assets/source/street/bus_py/meshkit.py", encoding="utf-8").read())
from mathutils.bvhtree import BVHTree


# The gun others see (keter, 2026-12-13: view and world models split) comes from the same pieces with
# LITE on: fewer sides and rings, one-step bevels, coarser paint, and no pieces marked own=True (what
# only the holder is close enough to see). Parts, marks and outline stay the same.
LITE = False


# ---- pieces ---------------------------------------------------------------------------------------
def few(n, least=3, k=0.5):
    """A segment count: n, or about half of it on the gun others see."""
    return max(least, int(round(n * k))) if LITE else n


# Every gun names its parts, so an animator sees what can move (docs/art/weapon-parts.md):
# PART_INFO[gun][part] = (pivot or None, what it is or how it moves, kept on the gun others see too).
# A part named Fixed_* never moves on its own; every other name is a moving part with its origin at
# its pivot. The gun others see keeps only the far ones apart and melts the rest into "Body".
PART_INFO = {}


def section(name):
    """The part the pieces kept from here on belong to."""
    S["section"] = name


def part_of(name):
    """The node a piece of part `name` ends up in."""
    name = name or S.get("section") or "Body"
    info = PART_INFO.get(S.get("wid"), {})
    if info and name not in info:
        raise KeyError("%s: part %s is not in PART_INFO" % (S.get("wid"), name))
    return "Body" if LITE and info and not info[name][2] else name


def is_fixed(name):
    return name == "Body" or name.startswith("Fixed_")


def pivots_of(wid):
    return {n: i[0] for n, i in PART_INFO[wid].items() if i[0] is not None}


def keep(ob, p=None, bevel=0.0, seg=3, fine=0.005, deg=30.0, edge=1.0, own=False):
    """Files a finished piece: bevel (m, 0: none, it is rounded already) with seg segments on edges
    over deg degrees; fine: about the longest triangle edge the paint gets to work with (m); edge:
    how readily its corners wear (thin sheets read as all corner, so they take less)."""
    if LITE:
        if own:
            bpy.data.objects.remove(ob, do_unlink=True)
            return None
        seg, fine = 1, fine * 5.0
        if bevel < 0.0012:       # too fine to see from across a street
            bevel = 0.0
    ob["nonconvex"] = 1
    ob["bevel"], ob["seg"], ob["fine"], ob["deg"], ob["edge"] = bevel, seg, fine, deg, edge
    return part(part_of(p), ob)


def fillet(poly, r, n=5):
    """Rounds a 2D outline's corners by r (one radius, or one per point; 0 keeps a corner)."""
    out = []
    m = len(poly)
    n = few(n, 1, 0.4)
    for i in range(m):
        rr = r[i] if isinstance(r, (list, tuple)) else r
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % m])
        u, v = (a - b), (c - b)
        ang = u.angle(v)
        if rr <= 0 or ang > math.pi - 0.02:
            out.append(tuple(b))
            continue
        t = min(rr / math.tan(ang / 2), 0.48 * u.length, 0.48 * v.length)
        rr = t * math.tan(ang / 2)
        u.normalize()
        v.normalize()
        ctr = b + (u + v).normalized() * (rr / math.sin(ang / 2))
        s, e = b + u * t - ctr, b + v * t - ctr
        turn = s.angle_signed(e)   # clockwise positive
        for k in range(n + 1):
            w = -turn * k / n
            out.append((ctr.x + s.x * math.cos(w) - s.y * math.sin(w), ctr.y + s.x * math.sin(w) + s.y * math.cos(w)))
    return out


def pchip(xs, ys, x):
    """Monotone smooth interpolation: no bulges past the given stations."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    i = next(k for k in range(n - 1) if x <= xs[k + 1])
    t = (x - xs[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def sect(st, z):
    """A station list [(z, half width, y0, y1, top radius, bottom radius)] read at z."""
    zs = [s[0] for s in st]
    return [pchip(zs, [s[k] for s in st], z) for k in range(1, 6)]


def section_at(st, z, grow=0.0, n=6):
    hw, y0, y1, rt, rb = sect(st, z)
    g = min(grow, 10)
    hw, y0, y1, rt, rb = hw + g, y0 - g, y1 + g, max(rt + g, 0.0004), max(rb + g, 0.0004)
    lim = min(hw, (y1 - y0) / 2) * 0.999
    return rrect(-hw, hw, y0, y1, min(rt, lim), n=n, rb=min(rb, lim))


def skin(st, mk, step=0.008, ends=0.004, grow=None, n=6, z0=None, z1=None, en=4, frame=None, base="Skin"):
    """One smooth piece through the stations, its ends rounded by `ends` (one or a pair); grow(z)
    swells (or, negative, grooves) the section; frame(x, y, z) -> point bends it."""
    a, b = (st[0][0] if z0 is None else z0), (st[-1][0] if z1 is None else z1)
    n, en, step = few(n, 2, 0.4), few(en, 1, 0.3), step * (4.0 if LITE else 1.0)
    e0, e1 = ends if isinstance(ends, (tuple, list)) else (ends, ends)
    zs = []
    for k in range(en):
        t = math.pi / 2 * k / en
        zs.append((a + e0 * (1 - math.cos(t)), -e0 * (1 - math.sin(t))))
    m = max(1, int(round((b - a - e0 - e1) / step)))
    zs += [(a + e0 + (b - a - e0 - e1) * k / m, 0.0) for k in range(m + 1)]
    for k in reversed(range(en)):
        t = math.pi / 2 * k / en
        zs.append((b - e1 * (1 - math.cos(t)), -e1 * (1 - math.sin(t))))
    rings = []
    for (z, d) in zs:
        g = d + (grow(z) if grow else 0.0)
        ring = [(x, y, z) for (x, y) in section_at(st, z, g, n)]
        rings.append([frame(*q) for q in ring] if frame else ring)
    return loft_rings(base, rings, mk, sharp=180)


def turned(prof, c, mk, axis="z", sides=32, mods=None, base="Turn"):
    """A turned part about an axis through c: [(position along it, radius), ...]."""
    sides = few(sides, 6, 0.45)
    o = {"x": (0.0, c[1], c[2]), "y": (c[0], 0.0, c[2]), "z": (c[0], c[1], 0.0)}[axis]
    return revolve(base, prof, o, axis, mk, sides=sides, sharp=180, mods=mods)


def ring(prof, c, mk, axis="z", sides=32, mods=None):
    """A turned part open right through (a collar, a tube): prof runs round its wall, ending where it
    starts. turned() closes both ends with a disc, which would plug whatever runs through it."""
    ob = turned(prof, c, mk, axis, sides=sides, mods=mods, base="Ring")
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES_ONLY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def lip(h0, h1, r, e, n=4):
    """A cylinder's profile from h0 to h1 with both rims rounded by e."""
    s = 1 if h1 > h0 else -1
    n = few(n, 1, 0.3)
    a = [(h0 + s * e * (1 - math.cos(math.pi / 2 * k / n)), r - e * (1 - math.sin(math.pi / 2 * k / n))) for k in range(n + 1)]
    b = [(h1 - s * e * (1 - math.cos(math.pi / 2 * k / n)), r - e * (1 - math.sin(math.pi / 2 * k / n))) for k in reversed(range(n + 1))]
    return a + b


def side_plate(poly, x0, x1, mk, holes=(), base="Plate"):
    """A plate seen from the side: outline (z, y), from x0 to x1, with holes cut through."""
    return plate(base, poly, list(holes), lambda u, v, w: (w, v, u), x0, x1, mk)


def top_plate(poly, y0, y1, mk, base="Plate"):
    """A plate seen from above: outline (z, x), from y0 to y1."""
    return plate(base, poly, [], lambda u, v, w: (v, w, u), y0, y1, mk)


def end_plate(poly, z0, z1, mk, holes=(), base="Plate"):
    """A plate seen from the front: outline (x, y), from z0 to z1."""
    return plate(base, poly, list(holes), lambda u, v, w: (u, v, w), z0, z1, mk)


def circle(c, r, n=32, a0=0.0, a1=360.0):
    full = abs(a1 - a0) >= 360.0
    n = few(n, 6)
    m = n if full else n + 1
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(m)]


def round_hull(circles, n=40):
    """The tight rubber band round some circles [(x, y, r)]: a smooth closed outline."""
    out = []
    n = few(n, 12, 0.4)
    for k in range(n):
        t = 2 * math.pi * k / n
        d = Vector((math.cos(t), math.sin(t)))
        c = max(circles, key=lambda q: q[0] * d.x + q[1] * d.y + q[2])
        out.append((c[0] + d.x * c[2], c[1] + d.y * c[2]))
    return out


def arc_shell(c, r0, r1, a0, a1, z0, z1, mk, n=28, base="Shell"):
    """A bent sheet round the z axis through c: from angle a0 to a1 between radii r0 and r1."""
    return end_plate(circle(c, r1, n, a0, a1) + circle(c, r0, n, a0, a1)[::-1], z0, z1, mk, base=base)


def rod(path, size, mk, sides=14, closed=False, steps=4, base="Rod"):
    """A bent rod in the side plane or any other: path points (smoothed between), size a list of
    (half width along x, half width across) per point, or one pair for all. Its section never twists:
    x stays its reference. Open ends are domed."""
    sides, steps = few(sides, 5), few(steps, 1, 0.3)
    m = len(path)
    sz = size if isinstance(size, list) else [size] * m
    pts, hs = [], []
    if closed:
        pts, hs = [Vector(q) for q in path], sz
    else:
        ts = list(range(m))
        for k in range((m - 1) * steps + 1):
            t = k / steps
            pts.append(Vector([pchip(ts, [q[a] for q in path], t) for a in range(3)]))
            hs.append(tuple(pchip(ts, [q[a] for q in sz], t) for a in range(2)))
    n = len(pts)
    rings = []
    for k in range(n):
        a, b = (pts[k - 1], pts[(k + 1) % n]) if closed else (pts[max(k - 1, 0)], pts[min(k + 1, n - 1)])
        t = (b - a).normalized()
        ref = Vector((1, 0, 0)) if abs(t.x) < 0.95 or not closed else Vector((0, 0, 1))
        if closed:
            ref = Vector((0, 0, 1))          # rings lie across z
        u = (ref - t * ref.dot(t)).normalized()
        v = t.cross(u)
        rings.append([pts[k] + u * (math.cos(2 * math.pi * i / sides) * hs[k][0]) + v * (math.sin(2 * math.pi * i / sides) * hs[k][1]) for i in range(sides)])
        if not closed and k in (0, n - 1):
            s = -1 if k == 0 else 1
            dome = [[pts[k] + (q - pts[k]) * math.cos(w) + t * (s * hs[k][1] * math.sin(w)) for q in rings[-1]] for w in (0.5, 0.95, 1.35)]
            if k == 0:
                rings = dome[::-1] + rings
            else:
                rings += dome
    if closed:
        rings.append(rings[0])
    ob = loft_rings(base, rings, mk, cap=not closed, sharp=180)
    if closed:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(ob.data)
        bm.free()
    return ob


def merge(objs, voxel=0.003, smooth=6, ratio=0.5, base="Blend"):
    """Melts overlapping solids into one, their joints smoothed into each other like carved wood."""
    mk = objs[0].data.materials[0]
    bm = bmesh.new()
    for o in objs:
        bm.from_mesh(o.data)
        bpy.data.objects.remove(o, do_unlink=True)
    ob = obj_from(base, bm, [mk.name[3:]], sharp=180)
    if LITE:
        ratio *= 0.12
    m = ob.modifiers.new("r", "REMESH")
    m.mode = "VOXEL"
    m.voxel_size = voxel
    s = ob.modifiers.new("s", "SMOOTH")
    s.iterations = smooth
    s.factor = 0.5
    d = ob.modifiers.new("d", "DECIMATE")
    d.ratio = ratio
    apply_mods(ob)
    return ob


# ---- paint ----------------------------------------------------------------------------------------
METAL = set()      # material keys that go on the metal material
HOLLOWS = []       # real bores: (x, y, radius, z of the mouth, z of the far end), darker the deeper
WEAR_BIAS = 0.0    # how worn every gun is: up for more chips and rust, down for fewer
WEAR = {}          # material key -> [(painted-over key, f(q))]: each covers the faces where f > 0


class Q:
    """What a wear rule can look at: the Godot point p and normal n, edge (0 flat .. 1 a sharp outer
    edge) and nook (0 open .. 1 a deep corner)."""
    __slots__ = ("p", "n", "edge", "nook")


def near(p, spots, rad):
    """1 on one of the spots, falling to 0 at rad: wear is placed (bolts, hands, joints), not strewn."""
    d = min((p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2 for c in spots)
    return max(0.0, 1.0 - math.sqrt(d) / rad)


def _down_bore(p):
    """Other shooters' way with an open barrel: the wall falls to near black the deeper it runs."""
    for (x, y, r, z0, z1) in HOLLOWS:
        if z0 <= p[2] <= z1 + 0.001 and (p[0] - x) ** 2 + (p[1] - y) ** 2 <= (r + 0.0004) ** 2:
            return max(0.04, math.exp(-(p[2] - z0) / 0.030))
    return 1.0


def grain(p, k, o=0.0, kz=None):
    """Smooth noise (-1..1) of scale 1/k meters, stretched along z by kz."""
    kz = k if kz is None else kz
    return (noise.noise(Vector((p[0] * k + o, p[1] * k - o, p[2] * kz + o * 0.7)))
            + 0.45 * noise.noise(Vector((p[0] * k * 2.3 - o, p[1] * k * 2.3 + o, p[2] * kz * 2.3 + o * 1.3))))


def _dirs(n):
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.399963
        r = math.sqrt(1 - z * z)
        out.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    return out


DIRS = _dirs(56)
NOOK_R, EDGE_R = 0.045, 0.009


def _reach(tree, p, n, rad):
    """Share of the half sphere about n blocked within rad, nearer counting more."""
    s = t = 0.0
    for d in DIRS:
        w = d.dot(n)
        if w <= 0.12:
            continue
        t += w
        hit = tree.ray_cast(p, d, rad)
        if hit[0] is not None:
            s += w * (1.0 - hit[3] / rad) ** 0.5
    return s / t


def _slice(bm, fine):
    """Cuts the big faces up on a grid (planes across x, y and z), so the paint has corners to work
    with everywhere without filling the small, curved faces with slivers; then triangles."""
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.15), use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit={"MATERIAL"})
    for ax in range(3):
        n = Vector((0.0, 0.0, 0.0))
        n[ax] = 1.0
        lo, hi = min(v.co[ax] for v in bm.verts), max(v.co[ax] for v in bm.verts)
        m = int((hi - lo) / fine)
        for k in range(1, m):
            at = lo + (hi - lo) * k / m
            hit = []
            for f in bm.faces:
                c = [v.co[ax] for v in f.verts]
                if min(c) < at - 0.15 * fine and max(c) > at + 0.15 * fine and max(c) - min(c) > 1.25 * fine:
                    hit.append(f)
            if hit:
                geom = list({v for f in hit for v in f.verts}) + list({e for f in hit for e in f.edges}) + hit
                bmesh.ops.bisect_plane(bm, geom=geom, dist=0.12 * fine, plane_co=n * at, plane_no=n)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="SHORT_EDGE", ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm, dist=8e-5, edges=bm.edges[:])


def _prepare(ob):
    """Bevels the piece and gives it even triangles, keeping the shading normals of the rounded
    shape (a corner layer, carried through every later cut). Returns a bmesh in scene coordinates."""
    if "sharp_edge" in ob.data.attributes:
        ob.data.attributes.remove(ob.data.attributes["sharp_edge"])
    if ob["bevel"] > 0:
        b = ob.modifiers.new("b", "BEVEL")
        b.width = ob["bevel"]
        b.segments = int(ob["seg"])
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(ob["deg"])
        b.miter_outer = "MITER_ARC"
        b.use_clamp_overlap = True
        apply_mods(ob)
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(42.0))   # only what the bevel could not round stays crisp
    w = ob.modifiers.new("w", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    w.weight = 70
    apply_mods(ob)
    me = ob.data
    nr = [c.vector.copy() for c in me.corner_normals]
    bm = bmesh.new()
    bm.from_mesh(me)
    L = bm.loops.layers.float_vector.new("nrm")
    i = 0
    for f in bm.faces:
        for lp in f.loops:
            lp[L] = nr[i]
            i += 1
    bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts[:])
    _slice(bm, ob["fine"])
    return bm


def _relax(bm, rounds=4):
    """Rounds the borders between paints: on flat ground their points drift towards their neighbors
    on the line, so a chip's edge curves instead of turning at every triangle."""
    def flat(v):
        n = v.link_faces[0].normal
        return all(f.normal.dot(n) > 0.9995 for f in v.link_faces)
    bm.normal_update()
    line = {}
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index:
            for v in e.verts:
                line.setdefault(v, []).append(e.other_vert(v))
    free = {v: n for (v, n) in line.items() if len(n) == 2 and flat(v)}
    for _ in range(rounds):
        to = {v: v.co * 0.5 + (a.co + b.co) * 0.25 for (v, (a, b)) in free.items()}
        for v, co in to.items():
            old, want = v.co.copy(), [f.normal.copy() for f in v.link_faces]
            v.co = co
            for f, n in zip(v.link_faces, want):
                f.normal_update()
                if f.normal.dot(n) < 0.99 or f.calc_area() < 1e-9:      # would fold a triangle: stay
                    v.co = old
                    break
            for f in v.link_faces:
                f.normal_update()


def _tree(bms):
    vs, fs = [], []
    for bm in bms:
        k = len(vs)
        bm.verts.index_update()
        vs += [v.co.copy() for v in bm.verts]
        fs += [[k + v.index for v in f.verts] for f in bm.faces]
    return BVHTree.FromPolygons(vs, fs)


def _bury(bm, others):
    """Drops the triangles that lie wholly inside other pieces: never seen, only paid for."""
    if not others:
        return 0
    D = (Vector((0.31, 0.52, 0.79)), Vector((-0.63, 0.21, -0.74)), Vector((0.17, -0.93, 0.31)))

    def within(p):
        for t in others:
            votes = 0
            for d in D:
                n, q = 0, p.copy()
                while n < 40:
                    h = t.ray_cast(q, d)
                    if h[0] is None:
                        break
                    n += 1
                    q = h[0] + d * 1e-5
                votes += n % 2
            if votes >= 2:
                near = t.find_nearest(p)
                if near[3] is not None and near[3] > 0.0006:
                    return True
        return False
    ins = {v: within(v.co) for v in bm.verts}

    def along(e):          # every 4 mm of the edge, not just its ends
        a, b = e.verts[0].co, e.verts[1].co
        m = int((b - a).length / 0.004)
        return all(within(a.lerp(b, k / (m + 1))) for k in range(1, m + 1))
    # (its edges and middle too: a face can run in the open from one piece it dips into to the next)
    run = {}
    dead = []
    for f in bm.faces:
        if all(ins[v] for v in f.verts) and within(f.calc_center_median()):
            for e in f.edges:
                if e not in run:
                    run[e] = along(e)
            if all(run[e] for e in f.edges):
                dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    # crumbs left on their own by that: a triangle or two with nothing round them
    seen, crumbs = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        isle, todo = [], [f]
        seen.add(f)
        while todo:
            x = todo.pop()
            isle.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen:
                        seen.add(y)
                        todo.append(y)
        if len(isle) < 4:
            crumbs += isle
    bmesh.ops.delete(bm, geom=crumbs, context="FACES")
    return len(dead) + len(crumbs)


def finish_gun(wid, pivots):
    """Turns S['parts'] into the game meshes: one object per part, vertex-colored."""
    for k in ("vcol_gun", "vcol_gun_metal"):
        m = bpy.data.materials.new(k)
        m.use_nodes = True
        nt = m.node_tree
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        nt.links.new(vc.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.44 if k.endswith("metal") else 0.82
        bs.inputs["Metallic"].default_value = 0.12 if k.endswith("metal") else 0.0
        S["mats"][k] = m
    tris = {}
    ready = {}
    for name, objs in S["parts"].items():
        ready[name] = [(o.name, [m.name[3:] for m in o.data.materials], _prepare(o), o["edge"]) for o in objs]
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
    if globals().get("GUN_STATS"):
        for name, items in ready.items():
            for (pname, keys, bm, _) in items:
                print("  %-10s %-12s %-14s %6d" % (name, pname, keys[0], len(bm.faces)))
    # A fixed part hides and shades against every other fixed part, a moving one only against itself.
    trees = {name: [_tree([bm]) for (_, _, bm, _) in items] for name, items in ready.items()}
    solid = [t for name, ts in trees.items() if is_fixed(name) for t in ts]
    for name, items in ready.items():
        near_by = solid if is_fixed(name) else trees[name]
        for i, (_, _, bm, _) in enumerate(items):
            _bury(bm, [t for t in near_by if t is not trees[name][i]])
    solid_whole = _tree([bm for name, items in ready.items() if is_fixed(name) for (_, _, bm, _) in items])
    for name, items in ready.items():
        single = trees[name]
        whole = solid_whole if is_fixed(name) else _tree([bm for (_, _, bm, _) in items])
        co, fc, col, nrm, mi = [], [], [], [], []
        for i, (pname, keys, bm, wear) in enumerate(items):
            keys = list(keys)
            E, A = bm.verts.layers.float.new("edge"), bm.verts.layers.float.new("nook")
            bm.normal_update()
            for v in bm.verts:
                v[E] = min(1.0, 1.9 * wear * _reach(single[i], v.co - v.normal * 0.0003, -v.normal, EDGE_R))
                v[A] = _reach(whole, v.co + v.normal * 0.0004, v.normal, NOOK_R)

            def look(v):
                q = Q()
                q.p, q.n, q.edge, q.nook = b2g(v.co), b2g(v.normal), v[E], v[A]
                return q
            for base_i, base_k in enumerate([] if LITE else list(keys)):      # (LITE: blended in below)
                for (over, f) in WEAR.get(base_k, ()):
                    if over not in keys:
                        keys.append(over)
                    oi = keys.index(over)
                    allow = {base_i} | {keys.index(o) for (o, _) in WEAR[base_k] if o in keys}
                    for x in isocut(bm, lambda v: f(look(v)) + WEAR_BIAS, lambda x: x.material_index in allow, raw=True):
                        x.material_index = oi
            _relax(bm)
            bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=bm.edges[:])
            bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
            bm.verts.index_update()
            bm.normal_update()
            L = bm.loops.layers.float_vector["nrm"]
            k0 = len(co)
            soft = {}                # normals that nearly agree at a point become one: no hairline facets
            for v in bm.verts:
                groups = []
                for lp in v.link_loops:
                    n = lp[L].normalized() if lp[L].length > 1e-6 else lp.face.normal.copy()
                    g = next((g for g in groups if g[0].normalized().dot(n) > 0.82), None)
                    if g is None:
                        groups.append([n.copy(), [lp]])
                    else:
                        g[0] += n
                        g[1].append(lp)
                for (n, lps) in groups:
                    for lp in lps:
                        soft[lp] = n.normalized()
            co += [v.co.copy() for v in bm.verts]
            seen = set()
            for x in bm.faces:
                who = tuple(sorted(v.index for v in x.verts))
                if who in seen:      # a cut left the same triangle twice
                    continue
                seen.add(who)
                key = keys[x.material_index]
                c = COLORS[key]
                worn = [(COLORS[o], f) for (o, f) in WEAR.get(key, ())] if LITE else ()
                fc.append([k0 + v.index for v in x.verts])
                mi.append(1 if key in METAL else 0)
                for lp in x.loops:
                    v = lp.vert
                    p = b2g(v.co)
                    if worn:                 # no cut edges from afar: the wear fades in from point to point
                        c, q = COLORS[key], look(v)
                        for (cw, f) in worn:
                            w = max(0.0, min(1.0, 0.5 + 4.0 * (f(q) + WEAR_BIAS)))
                            c = tuple(a + (b - a) * w for a, b in zip(c, cw))
                    g = 1.0 - 0.62 * min(1.0, v[A] * 1.15)                          # painted corner shadow
                    g *= 1.0 + 0.16 * v[E]                                          # and edge light
                    g *= 1.0 - 0.16 * max(0.0, -v.normal.z) + 0.05 * max(0.0, v.normal.z)
                    g *= 1.0 + 0.09 * grain(p, 38.0, 4.0)                           # hand-mixed, not flat
                    g = max(0.2, min(1.25, g)) * _down_bore(p)
                    col.append((min(1.0, c[0] * g), min(1.0, c[1] * g), min(1.0, c[2] * g), 1.0))
                    nrm.append(soft[lp])
            bm.free()
        org = g2b(pivots[name]) if pivots.get(name) is not None else Vector((0.0, 0.0, 0.0))
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(c - org) for c in co], [], fc)
        if me.validate(verbose=True):
            print("WARN", name, "had bad faces", len(fc), "->", len(me.polygons))
        me.materials.append(S["mats"]["vcol_gun"])
        me.materials.append(S["mats"]["vcol_gun_metal"])
        me.polygons.foreach_set("material_index", mi)
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        ca.data.foreach_set("color", [x for c in col for x in c])
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        me.shade_smooth()
        me.normals_split_custom_set([tuple(n) for n in nrm])
        me.update()
        ob = bpy.data.objects.new(name, me)
        ob.location = org
        fixed = is_fixed(name)
        ob["category"] = "fixed" if fixed else "moving"
        ob["moves"] = PART_INFO.get(wid, {}).get(name, (None, "every fixed part in one"))[1]
        S["coll"].objects.link(ob)
        tris[name] = len(fc)
    print("finish", wid, tris, sum(tris.values()))
    return tris
