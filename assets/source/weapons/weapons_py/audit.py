# Weapon model audit (run in Blender after weapons.py is loaded):
#   g = {}; exec(open(".../weapons_py/audit.py").read(), g); g["audit_all"]()
# Builds each gun's pieces without joining them and reports, per gun:
# - z-fight pairs: two pieces of different colors whose faces face the same way, within ZF_GAP of the
#   same plane and overlapping by more than ZF_AREA where it shows (not buried in a third piece), so
#   the renderer can't tell which is in front; reload-only parts (hidden at rest) are left out;
# - gaps: a piece's face looking straight at another piece across a thin slit (GAP_MIN to GAP_MAX)
#   over more than GAP_AREA, with nothing filling it: parts that should sit flush but float apart
#   (keter, 2026-12-10: "leaving no gaps in models"); moving parts are left out (they need play);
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
# Slits that are meant to be there: (gun, material A, material B) in either order.
GAP_OK = set()
# Each moving part's motion from rest, as (rotation about z in degrees, translation) keys about its
# pivot, sampled in between (WeaponModel CYCLE/RELOAD/FULL tracks and the drum swing).
MOTION = {
    "shotgun": {"Pump": [(0.0, (0.0, 0.0, 0.0)), (0.0, (0.0, 0.0, 0.09))]},
    "sniper": {"Bolt": [(0.0, (0.0, 0.0, 0.0)), (65.0, (0.0, 0.0, 0.0)), (65.0, (0.0, 0.0, 0.08))]},
    "ar": {"Charge": [(0.0, (0.0, 0.0, 0.0)), (0.0, (0.0, 0.0, 0.075))]},
    "gl": {"Drum": "swing"},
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
            pc = {"part": part, "mat": mat, "verts": verts, "faces": faces, "lo": lo, "hi": hi, "obj": o}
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
                    if na.dot(nb) < 0.999 or abs(da - db) > ZF_GAP:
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
            for o in bpy.context.scene.objects:
                if o.name.startswith("DrumHinge"):
                    hinge = _godot(o.matrix_world.translation)
            for k in range(0, 13):
                a = math.radians(60.0 * k / 12.0)
                poses.append(("swing %d deg" % round(60.0 * k / 12.0), Matrix.Translation(hinge) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-hinge)))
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


def audit(wid):
    pieces, pivots = _pieces(wid)
    zf = zfights(pieces)
    cl = clips(wid, pieces, pivots)
    gp = gaps(wid, pieces)
    for o in [p["obj"] for p in pieces]:
        bpy.data.objects.remove(o, do_unlink=True)
    print("%s: %d z-fight pairs, %d clipping part poses, %d gaps" % (wid, len(zf), len(cl), len(gp)))
    for g in gp:
        print("  gap %s/%s %.1f mm2 at %s, %.1f mm wide" % (g[0], g[1], g[2] * 1e6, g[3], g[4] * 1000))
    for z in zf:
        print("  zfight %s/%s (%s/%s) %.1f mm2 at %s" % (z[0], z[1], z[2], z[3], z[4] * 1e6, z[5]))
    for c in cl:
        print("  clip %s at %s: %d vertices inside the body %s" % c)
    return len(zf), len(cl), len(gp)


def audit_all():
    return {w: audit(w) for w in WEAPONS}
