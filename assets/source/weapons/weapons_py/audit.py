# Weapon model audit (run in Blender after weapons.py is loaded):
#   g = {}; exec(open(".../weapons_py/audit.py").read(), g); g["audit_all"]()
# Builds each gun's pieces without joining them and reports, per gun:
# - z-fight pairs: two pieces of different colors whose faces face the same way, within ZF_GAP of the
#   same plane and overlapping by more than ZF_AREA where it shows (not buried in a third piece), so
#   the renderer can't tell which is in front; reload-only parts (hidden at rest) are left out;
# - gaps: a piece's face looking straight at another piece across a thin slit (GAP_MIN to GAP_MAX)
#   over more than GAP_AREA, with nothing filling it: parts that should sit flush but float apart
#   (keter, 2026-12-10: "leaving no gaps in models"); moving parts are left out (they need play);
# - floating: a piece (or a cluster of pieces) touching nothing that joins it to the gun;
# - pierces: a piece that passes right through another and out the far side (a trigger through its
#   guard), not one seated in it; PIERCE_OK keeps the ones meant to (a barrel through its collars);
# - moving-part clips: a vertex of a moving part (pump, bolt, charging handle, drum) inside a solid
#   Body piece by more than CLIP_TOL anywhere along its motion (the WeaponModel tracks' extremes).
# All maths in Godot coordinates (x right, y up, guns along -z). Nothing is exported or saved.
import math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/weapons/weapons_py/weapons.py")).read())

ZF_GAP = 0.0003
ZF_AREA = 2e-6
CLIP_TOL = 0.0015
GAP_MIN = 0.0003
GAP_MAX = 0.006
GAP_AREA = 4e-5   # 40 mm2: smaller slits sit between two details (a lever by a screw), not parts that should meet
# Pieces meant to pass through another, by gun: (material of the passing piece, material it passes).
PIERCE_OK = {
    "ar": {("bk_ak_optic", "bk_sg_tape")},   # the red dot's right horn through the tape wrapped round it
}
# Slits that are meant to be there: (gun, material A, material B) in either order.
GAP_OK = {
    ("ar", "bk_ak_blue", "bk_ak_steel"),   # the gas tube's air gap inside the vented hand guard
    ("bat", "bk_bt_wire", "bk_bt_wood"), ("bat", "bk_bt_wire", "bk_bt_wire"),   # the wire's twisted tail stands off the wood
}
# Each moving part's motion from rest, as (rotation about z in degrees, translation) keys about its
# pivot, sampled in between (WeaponModel CYCLE/RELOAD/FULL tracks and the drum swing).
MOTION = {
    "shotgun": {"Pump": [(0.0, (0.0, 0.0, 0.0)), (0.0, (0.0, 0.0, 0.09))]},
    "sniper": {"Bolt": [(0.0, (0.0, 0.0, 0.0)), (65.0, (0.0, 0.0, 0.0)), (65.0, (0.0, 0.0, 0.08))]},
    "ar": {"Charge": [(0.0, (0.0, 0.0, 0.0)), (0.0, (0.0, 0.0, 0.075))]},
    "gl": {"Drum": "swing", "Crane": "swing"},
    "bat": {"Blade": "spin"},
}


def _godot(v):
    """Blender world point -> Godot coords (g2b's inverse with the start origin at 0)."""
    return Vector((v.x, v.z, -v.y))


def _pieces(wid):
    start((0.0, 0.0, 0.0))
    S["parts"] = {}
    pivots = globals()[wid]()
    out = []
    for part, objs in S["parts"].items():
        for o in objs:
            me = o.data
            mw = o.matrix_world
            verts = [_godot(mw @ v.co) for v in me.vertices]
            faces = []
            bent = bool(o.get("nonconvex"))
            if bent:
                me.calc_loop_triangles()
            for poly in (me.loop_triangles if bent else me.polygons):
                pts = [verts[i] for i in poly.vertices]
                n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
                if n.length < 1e-12:
                    continue
                n.normalize()
                faces.append((n, n.dot(pts[0]), pts))
            mat = o.data.materials[0].name if len(o.data.materials) else "?"
            lo = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
            hi = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
            pc = {"part": "Body" if part.startswith("Fixed_") else part, "mat": mat, "verts": verts, "faces": faces, "lo": lo, "hi": hi, "obj": o}
            if bent:
                # A carved piece: a real inside test (it is not convex).
                pc["bvh"] = BVHTree.FromPolygons(verts, [tuple(t.vertices) for t in me.loop_triangles])
            out.append(pc)
    return out, pivots


def _poly2d(pts, n):
    u = (pts[1] - pts[0]).normalized()
    w = n.cross(u)
    return [(p.dot(u), p.dot(w)) for p in pts], u, w


def _clip(subject, clip):
    """Sutherland-Hodgman: convex polygon `subject` clipped by convex polygon `clip` (2D)."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12
    def inter(p, q, a, b):
        x1, y1, x2, y2 = p[0], p[1], q[0], q[1]
        x3, y3, x4, y4 = a[0], a[1], b[0], b[1]
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-18:
            return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    if _area(clip) < 0:
        clip = clip[::-1]
    out = subject
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            if inside(q, a, b):
                if not inside(p, a, b):
                    out.append(inter(p, q, a, b))
                out.append(q)
            elif inside(p, a, b):
                out.append(inter(p, q, a, b))
    return out


def _area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


HIDDEN_AT_REST = ("Shell", "Round")


def zfights(pieces):
    found = []
    pieces = [p for p in pieces if p["part"] not in HIDDEN_AT_REST]
    for i in range(len(pieces)):
        A = pieces[i]
        for j in range(i + 1, len(pieces)):
            B = pieces[j]
            if A["mat"] == B["mat"]:
                continue  # one color: nothing to flicker between
            if any(A["lo"][k] > B["hi"][k] + 0.001 or B["lo"][k] > A["hi"][k] + 0.001 for k in range(3)):
                continue
            for na, da, pa in A["faces"]:
                for nb, db, pb in B["faces"]:
                    # (offsets from the origin don't compare when the normals differ a little: measure there)
                    if na.dot(nb) < 0.999 or abs(nb.dot(pa[0]) - db) > 0.002:
                        continue
                    a2, u, w = _poly2d(pa, na)
                    b2 = [(p.dot(u), p.dot(w)) for p in pb]
                    if _area(a2) < 0:
                        a2 = a2[::-1]
                    if _area(b2) < 0:
                        b2 = b2[::-1]
                    inter = _clip(a2, b2)
                    ar = abs(_area(inter)) if len(inter) >= 3 else 0.0
                    if ar > ZF_AREA:
                        cx = sum(q[0] for q in inter) / len(inter)
                        cy = sum(q[1] for q in inter) / len(inter)
                        c = u * cx + w * cy + na * da
                        if abs(nb.dot(c) - db) > ZF_GAP:
                            continue
                        probe = c + na * 0.0006
                        if any(_inside(probe, P, 0.0) for P in pieces if P is not A and P is not B):
                            continue  # buried under a third piece: never seen
                        found.append((A["mat"], B["mat"], A["part"], B["part"], ar, tuple(round(x, 3) for x in c)))
    return found


def _inside(p, piece, tol):
    if "bvh" in piece:
        hit = piece["bvh"].find_nearest(p)
        if hit[0] is None:
            return False
        return (p - hit[0]).dot(hit[1]) < 0.0 and hit[3] > tol
    for n, d, _ in piece["faces"]:
        if n.dot(p) - d > -tol:
            return False
    return True


def clips(wid, pieces, pivots):
    found = []
    body = [p for p in pieces if p["part"] == "Body"]
    for part, motion in MOTION.get(wid, {}).items():
        moving = [p for p in pieces if p["part"] == part]
        pv = Vector(pivots[part])
        poses = []
        if motion == "swing":
            hinge = None
            bpy.context.view_layer.update()      # or the empty still reads (0, 0, 0)
            for o in bpy.context.scene.objects:
                if o.name.startswith("DrumHinge"):
                    hinge = _godot(o.matrix_world.translation)
            for k in range(0, 13):
                a = math.radians(60.0 * k / 12.0)
                poses.append(("swing %d deg" % round(60.0 * k / 12.0), Matrix.Translation(hinge) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-hinge)))
        elif motion == "spin":       # a wheel about the x axis: a full turn
            for k in range(0, 24):
                poses.append(("spin %d deg" % (15 * k + k % 4 * 4), Matrix.Translation(pv) @ Matrix.Rotation(math.radians(15 * k + k % 4 * 4), 4, "X") @ Matrix.Translation(-pv)))
        else:
            for (r0, t0), (r1, t1) in zip(motion, motion[1:]):
                for k in range(0, 11):
                    f = k / 10.0
                    r = math.radians(r0 + (r1 - r0) * f)
                    t = Vector(t0).lerp(Vector(t1), f)
                    m = Matrix.Translation(pv + t) @ Matrix.Rotation(r, 4, "Z") @ Matrix.Translation(-pv)
                    poses.append(("rot %.0f move %.3f" % (math.degrees(r), t.z), m))
        for label, m in poses:
            hits = 0
            what = set()
            for mp in moving:
                for v in mp["verts"]:
                    p = m @ v
                    for b in body:
                        if all(b["lo"][k] - CLIP_TOL <= p[k] <= b["hi"][k] + CLIP_TOL for k in range(3)) and _inside(p, b, CLIP_TOL):
                            hits += 1
                            what.add("%s in %s at %s" % (mp["mat"], b["mat"], tuple(round(x, 3) for x in p)))
                            break
            if hits:
                found.append((part, label, hits, sorted(what)[:3]))
    return found


def _bvh(piece):
    if "bvh" not in piece:
        tris = []
        for _, _, pts in piece["faces"]:
            tris.append(pts)
        verts = [v for t in tris for v in t]
        idx, k = [], 0
        for t in tris:
            idx.append(tuple(range(k, k + len(t))))
            k += len(t)
        piece["bvh_g"] = BVHTree.FromPolygons(verts, idx)
        return piece["bvh_g"]
    return piece["bvh"]


def gaps(wid, pieces):
    """Facing slits between still pieces: [(matA, matB, area m2, where)]."""
    still = [p for p in pieces if p["part"] == "Body"]
    trees = [_bvh(p) for p in still]
    found = {}
    for i, A in enumerate(still):
        for n, d, pts in A["faces"]:
            c = sum(pts, Vector()) / len(pts)
            area = 0.0
            for k in range(1, len(pts) - 1):
                area += 0.5 * (pts[k] - pts[0]).cross(pts[k + 1] - pts[0]).length
            if area < 1e-7:
                continue
            for s in [c] + [c.lerp(q, 0.7) for q in pts]:
                start = s + n * 0.00005
                if any(_inside(start + n * 0.0001, P, 0.0) for P in still if P is not A):
                    continue  # this bit of the face is buried in another piece
                best = None
                for j, B in enumerate(still):
                    if j == i:
                        continue
                    hit = trees[j].ray_cast(start, n, GAP_MAX)
                    if hit[0] is not None and (best is None or hit[3] < best[1]):
                        best = (j, hit[3], hit[1])
                if best is None or best[1] < GAP_MIN or best[2].dot(n) > -0.7:
                    continue
                j = best[0]
                B = still[j]
                if any(_inside(start + n * (best[1] * f), P, 0.0) for f in (0.25, 0.5, 0.75) for P in still if P is not A and P is not B):
                    continue  # a third piece fills the slit

                key = tuple(sorted((A["mat"], B["mat"])))
                if (wid,) + key in GAP_OK:
                    continue
                f = found.setdefault((i, j) if i < j else (j, i), [key, 0.0, s, best[1]])
                f[1] += area / (len(pts) + 1)
    return [(v[0][0], v[0][1], v[1], tuple(round(x, 3) for x in v[2]), v[3]) for v in found.values() if v[1] > GAP_AREA]


def _touch(A, B, tol=0.0003):
    if any(A["lo"][k] > B["hi"][k] + tol or B["lo"][k] > A["hi"][k] + tol for k in range(3)):
        return False
    if _bvh(A).overlap(_bvh(B)):
        return True
    return any(_inside(v, B, -tol) for v in A["verts"][:64]) or any(_inside(v, A, -tol) for v in B["verts"][:64])


def floating(pieces):
    """Clusters of pieces joined to nothing else: [(materials, where)]. Each moving part must touch
    the Body at rest too (it is held by the gun)."""
    pieces = [p for p in pieces if p["part"] not in HIDDEN_AT_REST]
    n = len(pieces)
    link = [set() for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if _touch(pieces[i], pieces[j]):
                link[i].add(j)
                link[j].add(i)
    seen, groups = set(), []
    for i in range(n):
        if i in seen:
            continue
        g, todo = [], [i]
        seen.add(i)
        while todo:
            k = todo.pop()
            g.append(k)
            for m in link[k] - seen:
                seen.add(m)
                todo.append(m)
        groups.append(g)
    groups.sort(key=len, reverse=True)
    out = []
    for g in groups[1:]:
        c = sum((sum(pieces[k]["verts"], Vector()) / len(pieces[k]["verts"]) for k in g), Vector()) / len(g)
        out.append((sorted({pieces[k]["mat"] + "/" + pieces[k]["part"] for k in g}), tuple(round(x, 3) for x in c)))
    return out


def pierces(wid, pieces):
    """A still piece that goes into another and out its far side along one axis: [(matA, matB, where)]."""
    still = [p for p in pieces if p["part"] == "Body"]
    ok = PIERCE_OK.get(wid, set())
    out = []
    for A in still:
        for B in still:
            if A is B or "bvh" in B or (A["mat"], B["mat"]) in ok:
                continue
            if any(A["lo"][k] > B["hi"][k] or B["lo"][k] > A["hi"][k] for k in range(3)):
                continue
            inside = [v for v in A["verts"] if _inside(v, B, 0.0003)]
            if not inside:
                continue
            for k in range(3):
                # A comes out of both of B's faces across axis k, in line with B (inside its extent on
                # the other two axes): it runs through B, not just sits down into its top.
                o = [m for m in range(3) if m != k]
                line = [v for v in A["verts"] if all(B["lo"][m] + 0.0005 < v[m] < B["hi"][m] - 0.0005 for m in o)]
                if any(v[k] < B["lo"][k] - 0.0005 for v in line) and any(v[k] > B["hi"][k] + 0.0005 for v in line) and                         B["hi"][k] - B["lo"][k] < 0.5 * (A["hi"][k] - A["lo"][k]):
                    c = sum(inside, Vector()) / len(inside)
                    out.append((A["mat"], B["mat"], "xyz"[k], tuple(round(x, 3) for x in c)))
                    break
    return out


def audit(wid):
    pieces, pivots = _pieces(wid)
    zf = zfights(pieces)
    cl = clips(wid, pieces, pivots)
    gp = gaps(wid, pieces)
    fl = floating(pieces)
    pc = pierces(wid, pieces)
    for o in [p["obj"] for p in pieces]:
        bpy.data.objects.remove(o, do_unlink=True)
    print("%s: %d z-fight pairs, %d clipping part poses, %d gaps, %d floating, %d pierces" % (wid, len(zf), len(cl), len(gp), len(fl), len(pc)))
    for f in fl:
        print("  floating %s at %s" % f)
    for q in pc:
        print("  pierce %s through %s along %s at %s" % q)
    for g in gp:
        print("  gap %s/%s %.1f mm2 at %s, %.1f mm wide" % (g[0], g[1], g[2] * 1e6, g[3], g[4] * 1000))
    for z in zf:
        print("  zfight %s/%s (%s/%s) %.1f mm2 at %s" % (z[0], z[1], z[2], z[3], z[4] * 1e6, z[5]))
    for c in cl:
        print("  clip %s at %s: %d vertices inside the body %s" % c)
    return len(zf), len(cl), len(gp), len(fl), len(pc)


def audit_all():
    return {w: audit(w) for w in WEAPONS}
