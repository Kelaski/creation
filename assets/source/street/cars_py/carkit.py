# Tools for the hand-shaped cars (small map redo, keter 2026-12-18: every asset made on its own,
# equally high quality). One continuous skin per car from its own side profile, plan and cross
# section; windows, wheel arches, lamps and grille cut through it; doors, hood and trunk split off
# along real panel gaps; given thickness; painted in regions with curved edges. Only the tools are
# shared: each car's file (car_a.py ...) sets its own shape, nose, wheels, wear and junk.
# Exec'd after wrecks.py and bus_py/meshkit.py. Godot frame: front towards -z, origin at the base
# center. Every car keeps the collision contract: x +-0.95, y 0.25..1.25, z +-2.2, roof to 1.47.
AXZ, AXY, WRAD = 1.4, 0.34, 0.34   # axle z (front -, rear +), axle height, tire radius


def lin(pts, z):
    if z <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if z <= b:
            return va + (vb - va) * (z - a) / (b - a)
    return pts[-1][1]


def soft(pts, z, r=0.05):
    """A polyline with its corners rounded over +-r."""
    n = 8
    return sum(lin(pts, z - r + 2 * r * (k + 0.5) / n) for k in range(n)) / n


def sd_poly(u, v, poly, r=0.0):
    """Signed distance to a polygon (negative inside), its corners rounded outwards by r."""
    d = 1e9
    for i in range(len(poly)):
        (ax, ay), (bx_, by) = poly[i - 1], poly[i]
        ex, ey = bx_ - ax, by - ay
        t = max(0.0, min(1.0, ((u - ax) * ex + (v - ay) * ey) / (ex * ex + ey * ey)))
        d = min(d, math.hypot(u - ax - ex * t, v - ay - ey * t))
    return (-d if inside((u, v), poly) else d) - r


class Car:
    """The shape of one car, as curves along z. Attributes: belt, top, hw, sill (polylines),
    crown, tum (how far the cabin leans in per meter), rc (roof edge radius), rs (shoulder
    radius), tuck, yw (height of the widest point), flare, arch, z0, z1, rnose, rtail,
    front / rear = (bow, lean) and ripples [(y, height, half width)]."""

    def __init__(s, **k):
        s.sill = [(-2.1, 0.3), (2.1, 0.3)]
        s.crown, s.tum, s.rc, s.rs = 0.03, 0.22, 0.06, 0.04
        s.tuck, s.yw, s.flare, s.arch = 0.05, 0.62, 0.012, 0.41
        s.z0, s.z1, s.rnose, s.rtail = -2.08, 2.08, 0.05, 0.05
        s.front, s.rear, s.ripples, s.soft = (0.08, 0.0), (0.06, 0.0), [], 0.05
        s.gaps = []
        s.__dict__.update(k)

    def side(s, y, z):
        """Half width of the body's side at height y."""
        hw = soft(s.hw, z, 0.12)
        q = (y - s.yw) / (0.36 if y < s.yw else 0.42)
        x = hw - s.tuck * q * q * (1.3 if y < s.yw else 0.8)
        for (c, h, w) in s.ripples:
            d = abs(y - c) / w
            if d < 1:
                x += h * math.cos(d * math.pi / 2) ** 2
        for zc in (-AXZ, AXZ):
            d = math.hypot(y - AXY, z - zc) - s.arch
            x += s.flare * math.exp(-(d / 0.055) ** 2)
        return x

    def deck(s, z):
        """(shoulder x, belt y, cabin foot x, roof edge x, roof edge y, center y) at z."""
        belt, top = soft(s.belt, z, s.soft), soft(s.top, z, s.soft)
        xb = s.side(belt - s.rs, z)
        xl = xb - s.rs - 0.012
        H = max(0.012, top - s.crown - belt)
        return xb, belt, xl, xl - H * s.tum, belt + H, max(top, belt + H + 0.004)

    def cabin(s, y, z):
        """x of the side glass plane at height y."""
        _, belt, xl, _, _, _ = s.deck(z)
        return xl - (y - belt) * s.tum

    def section(s, z):
        sill = soft(s.sill, z, 0.05)
        xb, belt, xl, xc, yc, yt = s.deck(z)
        out = []
        for k in range(17):
            y = sill + (belt - s.rs - sill) * k / 16
            out.append((s.side(y, z), y))
        for a in (22.5, 45, 67.5, 90):
            t = math.radians(a)
            out.append((xb - s.rs + s.rs * math.cos(t), belt - s.rs + s.rs * math.sin(t)))
        H = yc - belt
        rc = min(s.rc, H * 0.6)
        foot, cor = Vector((xl, belt)), Vector((xc, yc))
        u = (cor - foot).normalized()
        a, b = cor - u * rc, Vector((xc - rc, yc + (yt - yc) * (1 - ((xc - rc) / xc) ** 2)))
        for k in range(7):
            out.append(tuple(foot.lerp(a, k / 6)))
        for k in (1, 2, 3, 4):
            t = k / 5
            out.append(tuple(a * (1 - t) ** 2 + cor * 2 * t * (1 - t) + b * t * t))
        for k in range(8):
            x = b.x * (1 - k / 7)
            out.append((x, yc + (yt - yc) * (1 - (x / xc) ** 2)))
        return out + [(-x, y) for (x, y) in reversed(out[:-1])]

    def warp(s, p):
        """The bow and lean of the nose and tail, in z."""
        x, y, z = p
        (bow, lean), w = (s.front, -z - 1.55) if z < 0 else (s.rear, z - 1.55)
        w = max(0.0, min(1.0, w / 0.5))
        w = w * w * (3 - 2 * w)
        dz = w * (bow * (x / 0.9) ** 2 + lean * (y - 0.6))
        return Vector((x, y, z + dz if z < 0 else z - dz))

    def stations(s):
        zs = {s.z0 + s.rnose + 0.07 * k for k in range(64)} | {z + d for (z, _) in s.top[1:-1] for d in (-0.05, -0.025, 0, 0.025, 0.05)}
        zs = sorted(z for z in zs if s.z0 + s.rnose <= z <= s.z1 - s.rtail)
        out = []
        for z in zs:
            if not out or z - out[-1] > 0.016:
                out.append(z)
        return out + [s.z1 - s.rtail]


# ---- cutting ----------------------------------------------------------------------------------------
def cut(bm, f, cand, normals=False, pins=()):
    """Cuts the faces cand(face) picks along f(p) = 0 (Godot point). A corner that nearly lies on
    the line is slid onto it, so the line stays true. Returns {vert: value}."""
    faces = [x for x in bm.faces if cand(x)]
    val = {v: f(b2g(v.co), b2g(v.normal)) if normals else f(b2g(v.co)) for v in {v for x in faces for v in x.verts}}
    def free(v):   # sliding v may not lay a whole triangle on the line
        return v not in pins and not any(sum(val.get(q, 1.0) == 0.0 for q in x.verts if q is not v) >= 2 for x in v.link_faces)

    def slide(v, to):   # paint may not round off a crease, pull in an open edge or fold a thin triangle over
        d = to - v.co
        if v.is_boundary or any(abs(x.normal.dot(d)) > 0.15 * d.length for x in v.link_faces):
            return False
        was, n = v.co.copy(), [x.normal.copy() for x in v.link_faces]
        v.co = to
        ok = True
        for x, q in zip(v.link_faces, n):
            x.normal_update()
            ok = ok and x.normal.dot(q) > 0.9 and x.calc_area() > 1e-9
        if not ok:
            v.co = was
            for x in v.link_faces:
                x.normal_update()
        return ok

    for e in list(bm.edges):
        a, c = e.verts
        if a not in val or c not in val or val[a] * val[c] >= 0:
            continue
        t = val[a] / (val[a] - val[c])
        if 0.2 <= t <= 0.8 or not free(a if t < 0.2 else c):
            continue
        v, to = (a, a.co.lerp(c.co, t)) if t < 0.2 else (c, a.co.lerp(c.co, t))
        if normals and not slide(v, to):
            continue
        v.co = to
        val[v] = 0.0
    todo = [(e, val[e.verts[0]] / (val[e.verts[0]] - val[e.verts[1]])) for e in bm.edges
            if e.verts[0] in val and e.verts[1] in val and val[e.verts[0]] * val[e.verts[1]] < 0]
    for e, t in todo:
        _, nv = bmesh.utils.edge_split(e, e.verts[0], t)
        val[nv] = 0.0
    for fc in list(bm.faces):
        if len(fc.verts) < 4:
            continue
        z = [v for v in fc.verts if val.get(v, 1.0) == 0.0]
        if len(z) == 2 and all(v in val for v in fc.verts) and not any(e.other_vert(z[0]) is z[1] for e in z[0].link_edges if e in fc.edges):
            try:
                bmesh.utils.face_split(fc, z[0], z[1])
            except ValueError:
                pass
    bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 3])
    return val


def isocut(bm, f, cand, raw=False):
    """meshkit.py's isocut on cut(): painted edges come out true instead of stepped."""
    bm.normal_update()
    val = cut(bm, f, cand, True)
    return [x for x in bm.faces if cand(x) and all(v in val for v in x.verts) and sum(val[v] for v in x.verts) > 0]


def opening(bm, f, cand=lambda x: True):
    """Cuts out f < 0 and returns the cut-out piece as its own bmesh (the pane)."""
    for L in (0.045, 0.022):   # finer mesh along the outline, so its corners come out round
        near = {e for e in bm.edges if e.calc_length() > L and min(abs(f(b2g(v.co))) for v in e.verts) < 0.8 * L and cand(e.link_faces[0])}
        if near:
            bmesh.ops.subdivide_edges(bm, edges=list(near), cuts=1)
            bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    val = cut(bm, f, cand)
    gone = [x for x in bm.faces if all(v in val for v in x.verts) and sum(val[v] for v in x.verts) < 0 and cand(x)]
    bm.normal_update()
    out = bmesh.new()
    m = {}
    for x in gone:
        for v in x.verts:
            if v not in m:
                m[v] = out.verts.new(v.co)
        out.faces.new([m[v] for v in x.verts])
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    out.normal_update()
    return out


def panel_gap(bm, f, cand, g=0.005, depth=0.02):
    """Cuts a strip 2g wide out of the skin along f = 0: a real panel gap. Returns the rubber strip
    that closes it from behind (wider, depth behind the skin; see panel_backs)."""
    a = cut(bm, lambda p: f(p) - g, cand)
    cut(bm, lambda p: f(p) + g, cand, pins={v for v, q in a.items() if q == 0.0})
    bm.normal_update()
    gone = [x for x in bm.faces if cand(x) and all(abs(f(b2g(v.co))) < g * 1.25 for v in x.verts) and abs(f(b2g(x.calc_center_median()))) < g]
    if not gone:
        raise RuntimeError("panel gap found no line")
    h = 1e-3
    back, m = bmesh.new(), {}
    for x in gone:
        for v in x.verts:
            if v in m:
                continue
            p, n = b2g(v.co), b2g(v.normal)
            q = Vector([(f(p + d) - f(p - d)) / (2 * h) for d in (Vector((h, 0, 0)), Vector((0, h, 0)), Vector((0, 0, h)))])
            q -= n * q.dot(n)
            if q.length > 1e-6:
                q.normalize()
            m[v] = back.verts.new(g2b(p - n * depth + q * (0.016 if f(p) > 0 else -0.016)))
        back.faces.new([m[v] for v in x.verts])
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    return back


def panel_backs(backs, w, mk="gasket"):
    for b in backs:
        for v in b.verts:
            v.co = g2b(w(b2g(v.co)))
        obj_from("SeamBack", b, [mk])


def loops(bm):
    """The boundary loops of a bmesh, each an ordered list of Godot points."""
    nxt = {}
    for e in bm.edges:
        if e.is_boundary:
            for a, b in (tuple(e.verts), tuple(e.verts)[::-1]):
                nxt.setdefault(a, []).append(b)
    out, seen = [], set()
    for v0 in nxt:
        if v0 in seen:
            continue
        loop, prev, v = [], None, v0
        while v is not None and v not in seen:
            seen.add(v)
            loop.append(b2g(v.co))
            prev, v = v, next((q for q in nxt[v] if q not in seen), None)
        if len(loop) > 2:
            out.append(loop)
    return out


# ---- the shell --------------------------------------------------------------------------------------
def car_skin(c, front=(), rear=(), glass=None, gaps=(), dents=(), paint="paint", inner="inner", t=0.014):
    """The finished body shell. front / rear: outlines (x, y) cut through the nose and tail;
    glass: {name: f(p) < 0 inside}; gaps: [(f, cand(center, normal))]. Returns (shell, {name: pane
    bmesh}, the seam backs' bmeshes)."""
    rings = []
    for k in range(5):
        a = math.radians(90 - 18 * k)
        rings.append((c.z0 + c.rnose * (1 - math.sin(a)), c.rnose * (1 - math.cos(a)), c.z0 + c.rnose))
    rings += [(z, 0.0, z) for z in c.stations()]
    for k in range(1, 6):
        a = math.radians(18 * k)
        rings.append((c.z1 - c.rtail + c.rtail * math.sin(a), c.rtail * (1 - math.cos(a)), c.z1 - c.rtail))
    bm = bmesh.new()
    R, outl = [], []
    for (z, ins, zs) in rings:
        pr = c.section(zs)
        if ins:   # the rounded ends shrink towards the middle, so no crease can fold over
            yb, ym = pr[0][1], max(q[1] for q in pr)
            yc = (yb + ym) / 2
            kx, ky = 1 - ins / max(q[0] for q in pr), 1 - ins / (ym - yc)
            pr = [(x * kx, yc + (y - yc) * ky) for (x, y) in pr]
        outl.append(pr)
        R.append([bm.verts.new(V3((x, y, z))) for (x, y) in pr])
    for a, b in zip(R, R[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    for (ring, o2, z, holes, s) in ((R[0], outl[0], rings[0][0], front, -1), (R[-1], outl[-1], rings[-1][0], rear, 1)):
        n = len(o2)
        pts = [tuple(p) for p in o2]
        es = [(i, (i + 1) % n) for i in range(n)]
        for h in holes:
            k = len(pts)
            pts += [tuple(p) for p in h]
            es += [(k + i, k + (i + 1) % len(h)) for i in range(len(h))]
        y0, y1 = min(p[1] for p in o2), max(p[1] for p in o2)
        for i in range(-20, 21):
            for j in range(1, 16):
                q = ((i + 0.5 * (j % 2)) * 0.046, y0 + (y1 - y0) * j / 16)
                if sd_poly(q[0], q[1], o2) < -0.02 and all(abs(sd_poly(q[0], q[1], h)) > 0.015 for h in holes):
                    pts.append(q)
        co, _, tris, orig, _, _ = geometry.delaunay_2d_cdt([Vector(p) for p in pts], es, [], 0, 1e-6)
        vs = {}
        for tr in tris:
            m = (sum(co[i][0] for i in tr) / 3, sum(co[i][1] for i in tr) / 3)
            if not inside(m, o2) or any(inside(m, h) for h in holes):
                continue
            vv = []
            for i in tr:
                if i not in vs:
                    src = next((q for q in orig[i] if q < n), -1)
                    vs[i] = ring[src] if src >= 0 else bm.verts.new(V3((co[i][0], co[i][1], z)))
                vv.append(vs[i])
            fc = bm.faces.new(vv)
            fc.normal_update()
            if b2g(fc.normal).z * s < 0:
                fc.normal_flip()
    bm.normal_update()
    probe = max((x for x in bm.faces if len(x.verts) == 4), key=lambda x: b2g(x.calc_center_median()).x)
    if b2g(probe.normal).x < 0:
        for x in bm.faces:
            if len(x.verts) == 4:
                x.normal_flip()
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    side_at = lambda p: abs(p.x) > 0.5
    for zc in (-AXZ, AXZ):
        opening(bm, lambda p, zc=zc: math.hypot(p.y - AXY, p.z - zc) - c.arch if side_at(p) else 1.0).free()
    panes = {}
    for name, f in (glass or {}).items():
        panes[name] = opening(bm, f)
    backs = []
    for (f, cand) in gaps:
        bm.normal_update()
        ok = lambda x: cand(b2g(x.calc_center_median()), b2g(x.normal))
        backs.append(panel_gap(bm, f, ok))
    bm.normal_update()
    for v in bm.verts:   # dents, pressed in along the normals
        p, d = b2g(v.co), 0.0
        for (ctr, r, dep) in dents:
            q = (p - Vector(ctr)).length / r
            if q < 1:
                d += dep * (1 - q * q) ** 2
        if d:
            v.co -= v.normal * d
    for b in [bm] + list(panes.values()):
        for v in b.verts:
            v.co = g2b(c.warp(b2g(v.co)))
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    o = obj_from("Body", bm, [paint, inner, "gasket"], sharp=50)
    thicken(o, t)
    return o, panes, backs


def pane_obj(base, bm, mk, t=0.002, drop=0.0062):
    """A window from the piece its opening was cut from: sunk by drop, t thick."""
    bm.normal_update()
    nr = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts:
        v.co -= nr[v] * drop
    o = obj_from(base, bm, [mk], sharp=50)
    thicken(o, t, inner=0, rim=0)
    return o


def trim_loop(base, bm, r, mk, lift=0.0, sides=6):
    """A bead of trim round an opening."""
    bm.normal_update()
    for lp in loops(bm):
        pts = [lp[0]]
        for p in lp[1:]:
            if (p - pts[-1]).length > 0.016:
                pts.append(p)
        sweep_tube(base, [tuple(p) for p in pts], r, mk, sides, closed=True)


# ---- parts every car has, shaped by the numbers it passes ---------------------------------------------
def arch_liner(c, zc, sx, depth=0.36, mk="oil"):
    """The wheel well: a half barrel from the arch lip inwards, shut at its inner end."""
    r = c.arch + 0.0075
    a0 = math.asin(max(-1.0, (soft(c.sill, zc, 0.05) + 0.004 - AXY) / r))
    an = [a0 + (math.pi - 2 * a0) * k / 20 for k in range(21)]
    bm = bmesh.new()
    A, B = [], []
    for a in an:
        y, z = AXY + r * math.sin(a), zc + r * math.cos(a)
        x = c.side(y, z) - 0.0075
        A.append(bm.verts.new(V3((sx * x, y, z))))
        B.append(bm.verts.new(V3((sx * (0.9 - depth), y, z))))
    ctr = bm.verts.new(V3((sx * (0.9 - depth), AXY + r * math.sin(a0), zc)))
    for i in range(20):
        bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        bm.faces.new((B[i], B[i + 1], ctr))
    bm.normal_update()
    for f in bm.faces:   # faces the wheel
        if b2g(f.normal).dot(Vector((sx * 0.8, AXY, zc)) - b2g(f.calc_center_median())) < 0:
            f.normal_flip()
    return obj_from("ArchLiner", bm, [mk], sharp=40)


def hoop(base, loop, origin, axis, mk, sides=36, deform=None, sharp=40.0):
    """A ring: the closed cross-section loop [(h, r)] turned about the axis (a hole in its middle)."""
    ox, oy, oz = origin
    bm = bmesh.new()
    R = []
    for i in range(sides):
        t = 2 * math.pi * (i + 0.5) / sides
        row = []
        for k, (h, r) in enumerate(loop):
            c, s = r * math.cos(t), r * math.sin(t)
            p = {"x": (ox + h, oy + s, oz + c), "y": (ox + c, oy + h, oz + s), "z": (ox + c, oy + s, oz + h)}[axis]
            row.append(bm.verts.new(V3(deform(p, i, k) if deform else p)))
        R.append(row)
    for i in range(sides):
        a, b = R[i], R[(i + 1) % sides]
        for k in range(len(loop)):
            l = (k + 1) % len(loop)
            bm.faces.new((a[k], a[l], b[l], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp)


def densify(o, L=0.05):
    """Splits long edges so painted regions get smooth borders; paint_rules merges what it left flat."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for _ in range(4):
        es = [e for e in bm.edges if e.calc_length() > L]
        if not es:
            break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], ngon_method="EAR_CLIP")
    bm.to_mesh(o.data)
    bm.free()


def tire_prof(R, w, wall):
    """(h, r) across a tire w wide, outer radius R, rim radius R - wall; h from 0 to w."""
    a = [(w / 2 - 0.004, R - wall - 0.004), (0.004, R - wall), (-0.004, R - wall * 0.62), (0.004, R - wall * 0.3), (0.016, R - 0.018), (0.034, R - 0.002), (0.05, R)]
    g = [(0.062, R), (0.066, R - 0.009), (0.074, R - 0.009), (0.078, R)]
    half = a + g
    return half + [(w - h, r) for (h, r) in reversed(half)]


def car_wheel(x, z, sx, R=WRAD, w=0.2, wall=0.115, flat=0.0, style="steel", paint="rim", cap="chrome", yaw=0.0, white=None, y=None):
    """A tire on its wheel, outer face at x * sx. flat: how many cm of the bottom are squashed
    (the car sits that much lower on it, so the axle drops too). style: steel (slotted steel
    wheel with a small cap), wire (wire-look cover), disc (smooth full cover), bare (rusted
    steel, no cap)."""
    cy = (R - flat) if y is None else y
    ctr = Vector((sx * x, cy, z))
    rot = _rot(yaw, 0, 0)

    def pose(p, i=0, k=0):
        q = Vector(p)
        if flat and q.y < flat + 0.05:
            f = min(1.0, (flat + 0.05 - q.y) / (flat + 0.05))
            q.x += (0.032 * f) * (1 if q.x > (ctr.x - sx * w / 2) else -1)
        q = rot @ (q - ctr) + ctr
        return (q.x, max(0.0, q.y) if y is None else q.y, q.z)
    sg = -sx
    revolve("Tire", [(sg * h, r) for (h, r) in tire_prof(R, w, wall)], tuple(ctr), "x", "rubber", 36, deform=pose,
            mods=lambda i, k: 0.006 if (i + (k > 9)) % 2 and k in (6, 7, 10, 11) else 0.0)
    if white:
        hoop("Whitewall", [(sx * h, r) for (h, r) in ((-0.004, R - wall * 0.9), (0.0065, R - wall * 0.86), (0.0075, R - wall * 0.62), (-0.002, R - wall * 0.55))],
                tuple(ctr), "x", white, 36, deform=pose)
    rr = R - wall + 0.004
    rim = [(-0.16, 0.0), (-0.16, rr - 0.03), (-0.02, rr - 0.012), (0.004, rr), (0.008, rr - 0.008), (0.0, rr - 0.018), (-0.022, rr - 0.03)]
    mk = "rust" if style == "bare" else paint
    if style in ("steel", "bare"):
        rim += [(-0.034, rr - 0.045), (-0.022, rr - 0.075), (-0.02, rr - 0.1), (-0.04, rr - 0.125), (-0.04, 0.0)]
        revolve("Rim", [(sx * h, r) for (h, r) in rim], tuple(ctr), "x", mk, 36, deform=pose)
        for k in range(8):   # the wheel's vent slots
            a = math.radians(45 * k + 22.5)
            q = ctr + Vector((sx * -0.0245, (rr - 0.052) * math.sin(a), (rr - 0.052) * math.cos(a)))
            t = Vector((0, math.cos(a), -math.sin(a)))
            tb("Slot", pose(q - t * 0.016), pose(q + t * 0.016), 0.0105, "oil", 8)
    else:
        rim += [(-0.022, 0.0)]
        revolve("Rim", [(sx * h, r) for (h, r) in rim], tuple(ctr), "x", mk, 36, deform=pose)
    if style == "steel":
        revolve("HubCap", [(sx * h, r) for (h, r) in ((-0.045, 0.07), (0.0, 0.068), (0.016, 0.055), (0.024, 0.03), (0.026, 0.0))], tuple(ctr), "x", cap, 24, deform=pose)
    elif style == "bare":
        revolve("Hub", [(sx * h, r) for (h, r) in ((-0.045, 0.038), (0.012, 0.036), (0.022, 0.026), (0.024, 0.0))], tuple(ctr), "x", "frame_hi", 16, deform=pose)
        for k in range(5):
            a = math.radians(72 * k + 10)
            q = ctr + Vector((sx * -0.042, 0.062 * math.sin(a), 0.062 * math.cos(a)))
            tb("Lug", pose(q), pose(q + Vector((sx * 0.02, 0, 0))), 0.0095, "frame_hi", 6)
    elif style == "disc":
        revolve("Cover", [(sx * h, r) for (h, r) in ((-0.03, rr - 0.022), (0.002, rr - 0.024), (0.006, rr - 0.05), (-0.006, rr - 0.07), (0.004, rr - 0.1), (0.022, 0.05), (0.028, 0.0))], tuple(ctr), "x", cap, 36, deform=pose)
    elif style == "wire":
        revolve("Cover", [(sx * h, r) for (h, r) in ((-0.03, rr - 0.022), (0.004, rr - 0.024), (0.006, rr - 0.036), (-0.012, rr - 0.042), (-0.012, 0.0))], tuple(ctr), "x", cap, 36, deform=pose)
        for k in range(24):
            a, b = math.radians(15 * k), math.radians(15 * k + (14 if k % 2 else -14))
            p = ctr + Vector((sx * 0.002, (rr - 0.034) * math.sin(a), (rr - 0.034) * math.cos(a)))
            q = ctr + Vector((sx * 0.012, 0.05 * math.sin(b), 0.05 * math.cos(b)))
            tb("Spoke", pose(p), pose(q), 0.0045, cap, 5)
        revolve("CoverHub", [(sx * h, r) for (h, r) in ((-0.014, 0.058), (0.018, 0.054), (0.028, 0.04), (0.032, 0.0))], tuple(ctr), "x", cap, 20, deform=pose)


def wrap_bar(base, path, sec, mk, place=lambda p: p, cap=True, sharp=40):
    """A bar with cross-section sec [(out, y)] (a closed loop) run along the plan path [(x, z)];
    'out' is to the left of the path's direction."""
    rings = []
    m = len(path)
    for k in range(m):
        a, b = Vector(path[max(k - 1, 0)]), Vector(path[min(k + 1, m - 1)])
        t = (b - a).normalized()
        n = Vector((t.y, -t.x))
        rings.append([tuple(place(Vector((path[k][0] + n.x * o_, y, path[k][1] + n.y * o_)))) for (o_, y) in sec])
    return loft_rings(base, rings, mk, cap=cap, sharp=sharp)


def bar_path(hx, z, back, r, n=6):
    """A bumper's plan: along the side from z + back, round the corner, across, and back."""
    s = math.copysign(1.0, back)
    half = [(hx, z + back + (s * (r + 0.001) - back) * k / 4) for k in range(5)]
    half += [(hx - r + r * math.cos(math.radians(90 * k / n)), z + s * (r - r * math.sin(math.radians(90 * k / n)))) for k in range(1, n + 1)]
    half += [((hx - r) * f, z) for f in (0.92, 0.84, 0.76, 0.68, 0.6, 0.52, 0.44, 0.36, 0.28, 0.2, 0.12, 0.06)]
    pts = half + [(0.0, z)] + [(-x, q) for (x, q) in reversed(half)]
    return pts if s > 0 else pts[::-1]


def floor_pan(c, y=0.3, mk="oil"):
    """The closed underside: pan, side pans between the arches, rails, axles, exhaust."""
    a = c.arch + 0.006
    X = 0.54
    rb("Pan", -X, X, y - 0.03, y + 0.05, c.z0 + 0.06, c.z1 - 0.06, 0.012, mk)
    for sx in (-1, 1):
        for (z0, z1) in ((c.z0 + 0.06, -AXZ - a), (-AXZ + a, AXZ - a), (AXZ + a, c.z1 - 0.06)):
            n = 8
            edge = [(c.side(y + 0.02, z0 + (z1 - z0) * k / n) - 0.01, z0 + (z1 - z0) * k / n) for k in range(n + 1)]
            poly = [(X - 0.02, z0)] + edge + [(X - 0.02, z1)]
            plate("SidePan", poly, [], lambda u, v, w, sx=sx: c.warp((sx * u, w, v)), y - 0.012, y + 0.036, mk)
        tb("Rail", (sx * 0.42, y - 0.045, -1.85), (sx * 0.42, y - 0.045, 1.85), 0.032, "frame", 8)
    tb("AxleF", (-0.62, AXY - 0.02, -AXZ), (0.62, AXY - 0.02, -AXZ), 0.035, "frame", 10)
    tb("AxleR", (-0.62, AXY - 0.02, AXZ), (0.62, AXY - 0.02, AXZ), 0.045, "frame", 10)
    drum("Diff", (0.0, AXY - 0.02, AXZ - 0.11), (0.0, AXY - 0.02, AXZ + 0.11), 0.1, "frame_hi", n=14, dome=0.3)


def bench(x0, x1, yf, z, mk="seat", back=0.5, lean=12, torn=False):
    """A bench seat: cushion, leaning back with pleats, front edge at z."""
    rb("SeatCushion", x0, x1, yf + 0.06, yf + 0.24, z, z + 0.5, 0.05, mk)
    at((0.0, yf + 0.2, z + 0.5), pitch=lean)
    rb("SeatBack", x0, x1, 0.0, back, -0.05, 0.07, 0.045, mk)
    n = int((x1 - x0) / 0.13)
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        rb("Pleat", x - 0.006, x + 0.006, 0.05, back - 0.05, -0.056, -0.03, 0.005, "trim")
    at()
    if torn:
        bx("SeatFoam", ((x0 + x1) / 2 - 0.2, yf + 0.243, z + 0.24), (0.11, 0.008, 0.07), "foam", yaw=25, r=0.006)


def steering(x, y, z, r=0.17, tilt=62, mk="trim"):
    c = Vector((x, y, z))
    t = math.radians(tilt)
    u, v = Vector((1, 0, 0)), Vector((0, math.sin(t), -math.cos(t)))
    n = u.cross(v)
    if n.z > 0:
        n = -n
    sweep_tube("SteerRim", [tuple(c + u * r * math.cos(math.radians(a)) + v * r * math.sin(math.radians(a))) for a in range(0, 360, 15)], 0.013, mk, 8, closed=True)
    for a in (0, 180, 270):
        tb("SteerSpoke", tuple(c), tuple(c + (u * math.cos(math.radians(a)) + v * math.sin(math.radians(a))) * r), 0.012, mk, 6)
    tb("SteerColumn", tuple(c + n * 0.32), tuple(c - n * 0.015), 0.03, mk, 10)


def side_place(c, s):
    """place(u, v, w) for flat parts on the body's side: u along z, v height, w outwards."""
    return lambda u, v, w: tuple(c.warp((s * (c.side(v, u) + w), v, u)))


def wrap_side(base, c, s, zs, y, sec, mk):
    """A strip along the body's side: cross-section sec [(out, dy)] following the skin."""
    rings = [[tuple(c.warp((s * (c.side(y + dy, z) + o_), y + dy, z))) for (o_, dy) in sec] for z in zs]
    return loft_rings(base, rings, mk, sharp=35)


def rusty(o, base, seed, level=0.3, low=None, k=4.0, stain="stain", rust="rust"):
    """Rust breaking through plated or plain metal: spots, and more of them along a low edge."""
    densify(o, 0.035)

    def f(p, n, more):
        a = N3(p, k, seed) + 0.35 * N3(p, k * 3, seed + 5) - level + more
        return a if low is None else a + 0.35 * max(0.0, 1 - (p.y - low) / 0.06)
    paint_rules(o, [(stain, lambda p, n: f(p, n, 0.1), [base]), (rust, lambda p, n: f(p, n, 0.0), [base, stain])])


# ---- wear -------------------------------------------------------------------------------------------
def glass_paint(o, seed=0, base="glass", shine="glass_lt", dirt_mk="dust", y0=0.95, y1=1.4, slope=0.9, off=0.0):
    """Painted glass: slanted bands of sky in it, dust gathered in the lower corners."""
    densify(o, 0.03)

    def band(p, n, c, w):
        return w - abs((p.z if abs(n.x) > 0.5 else p.x) + (p.y - y0) * slope + off - c)

    def dust(p, n):
        return y0 + 0.05 + 0.05 * N3(p, 5, seed) - p.y
    paint_rules(o, [(shine, lambda p, n: band(p, n, 0.12, 0.045), [base]), (shine, lambda p, n: band(p, n, 0.21, 0.018), [base]), (dirt_mk, dust, [base, shine])])


def wear(o, paint, fade=(), stain="stain", rust="rust", primer=None, seed=0, sill=0.36, lips=None, drips=(), peel=0.5, top=0.55, c=None, grime=0.06, extra=()):
    """A car's paint: chalky where the sun hits it, rust creeping up from the sills, out of the
    arch lips and down from where water sits, each with a stain round it."""
    body = [paint]

    def bleach(p, n):
        return n.y - 0.72 + 0.3 * N3(p, 1.5, 7 + seed)

    def low(p, n, more):
        a = sill + 0.13 * N3(p, 2.1, 1 + seed) + 0.05 * N3(p, 7, 3 + seed) + more - p.y
        arch = -1.0
        if abs(p.x) > 0.6 and lips:
            for (zc, k) in lips:
                arch = max(arch, k * (0.035 + 0.11 * N3(p, 3.6, 5 + seed) + 0.03 * N3(p, 11, 8 + seed)) + more - abs(math.hypot(p.y - AXY, p.z - zc) - c.arch))
        return max(a, arch)

    def patches(p, n, more):
        return N3(p, 3.2, 11 + seed) - peel - (0.0 if n.y > top else 0.1) + more * 1.3

    def drip(p, n, wide):
        best = -1.0
        for (ax, at_, y0, L, w) in drips:
            if p.y > y0 + 0.012 or p.y < y0 - L or (ax == "r" and p.x < 0.4) or (ax == "l" and p.x > -0.4) or (ax == "f" and n.z > -0.5) or (ax == "b" and n.z < 0.5):
                continue
            q = p.x if ax in "fb" else p.z
            best = max(best, w * wide * (1 - max(0.0, y0 - p.y) / L) ** 0.7 - abs(q - at_ - 0.006 * math.sin(p.y * 33 + at_ * 9)))
        return best
    rules = []
    for i, k in enumerate(fade):   # each step of the fade smaller than the last
        rules.append((k, lambda p, n, i=i: bleach(p, n) - 0.36 * i, body + list(fade[:i])))
    if primer:
        rules.append((primer, lambda p, n: N3(p, 1.7, 60 + seed) - 0.42, body + list(fade)))
    every = body + list(fade) + ([primer] if primer else [])
    rules += list(extra)
    every += [k for (k, _, _) in extra]
    rules.append((stain, lambda p, n: max(low(p, n, grime), patches(p, n, grime), drip(p, n, 2.0)), every))
    rules.append((rust, lambda p, n: max(low(p, n, 0.0), patches(p, n, 0.0), drip(p, n, 1.0)), every + [stain]))
    paint_rules(o, rules, inner=o.data.materials[1].name[3:])


def hull_contract(top=1.47, cab=((-0.62, 0.62), (-0.25, 0.85))):
    """The car's collision: one convex body, the old box with the roof on it (no wider, longer or
    higher, so shots, jumps and cover stay what they were)."""
    pts = [(x, y, z) for x in (-0.95, 0.95) for y in (0.25, 1.25) for z in (-2.2, 2.2)]
    pts += [(x, top, z) for x in cab[0] for z in cab[1]]
    o = _hull("Hull", pts, "trim", False)
    o.name = o.data.name = "Hull-convcolonly"
    o.data.materials.clear()
    return o
