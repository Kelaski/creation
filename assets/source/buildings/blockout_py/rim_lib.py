# Rim detail helpers (Task 7): the rim pieces are round (a 24- or 20-sided drum, a dome, the burger),
# so detail.py's axis-aligned wall faces (WF) do not fit them. CF is the same idea for one flat chord
# face of a polygonal drum; ringseg() builds mitred bands round it; surf() finds the real (faceted)
# surface of a shell along a ray, so dome and burger detail sits on the faces, never floating off
# them or sunk into them. Run after detail.py (rim.py execs it). Godot world coordinates.
from mathutils.bvhtree import BVHTree

COLORS.update({
    "patina": (0.36, 0.62, 0.52), "patina2": (0.46, 0.71, 0.58), "patina_dk": (0.26, 0.47, 0.40),
    "copper": (0.66, 0.40, 0.24), "navy": (0.10, 0.13, 0.27), "star": (0.98, 0.93, 0.70),
    "planet_red": (0.85, 0.36, 0.22), "planet_ring": (0.86, 0.74, 0.46), "planet_blue": (0.30, 0.52, 0.86),
    "tarp_blue": (0.18, 0.36, 0.70), "rope": (0.72, 0.64, 0.44), "door_navy": (0.15, 0.20, 0.38),
    "poster_sky": (0.16, 0.18, 0.40), "poster_sun": (0.98, 0.70, 0.22),
    "orange": (0.92, 0.46, 0.12), "orange_dk": (0.66, 0.30, 0.08), "steel_lt": (0.62, 0.64, 0.66),
    "galv": (0.54, 0.56, 0.58), "galv_dk": (0.42, 0.44, 0.46), "cone": (0.95, 0.42, 0.10),
    "sale_red": (0.86, 0.14, 0.12), "sale_yel": (0.98, 0.84, 0.22), "cardboard": (0.66, 0.50, 0.30),
    "soil": (0.30, 0.22, 0.15), "bag_green": (0.30, 0.50, 0.25), "pallet": (0.62, 0.48, 0.30),
    "diner_red": (0.78, 0.13, 0.12), "diner_red_dk": (0.52, 0.08, 0.08), "chrome": (0.80, 0.81, 0.82),
    "chrome_dk": (0.55, 0.56, 0.58), "checker_b": (0.08, 0.08, 0.09), "checker_w": (0.94, 0.93, 0.88),
    "booth": (0.70, 0.10, 0.12), "table_top": (0.88, 0.86, 0.78), "diner_dark": (0.16, 0.12, 0.11),
    "bun": (0.80, 0.46, 0.16), "bun_lt": (0.94, 0.72, 0.40), "bun_top": (0.62, 0.32, 0.10),
    "bun_base": (0.90, 0.64, 0.32), "seed": (0.98, 0.94, 0.80), "patty": (0.33, 0.19, 0.11),
    "char": (0.18, 0.10, 0.06), "cheese": (0.99, 0.76, 0.16), "lettuce": (0.38, 0.70, 0.22),
    "lettuce2": (0.52, 0.80, 0.28), "tomato": (0.86, 0.18, 0.12), "foam": (0.92, 0.88, 0.76),
    "menu": (0.12, 0.13, 0.12), "menu_line": (0.90, 0.88, 0.80), "grease": (0.22, 0.18, 0.12),
})
EMIT.update({
    "slit_glow": (0.55, 0.70, 1.0), "uplight": (1.0, 0.92, 0.70), "neon_red": (1.0, 0.20, 0.16),
})
# The diner's lit room and door porthole are flat warm paint, not emissives: at the emissives'
# strength (3) they burnt out white; the Round Bun's window lights give the glow.
COLORS.update({"diner_lit": (1.0, 0.80, 0.52), "porthole": (1.0, 0.84, 0.58)})


def pol(cx, cz, a, r, y):
    return (cx + r * math.cos(a), y, cz + r * math.sin(a))


class CF(WF):
    """One flat chord face of a drum of n sides, radius R (its vertices), centred on (cx, cz): side i
    runs from angle 2 pi i / n to 2 pi (i + 1) / n (counter-clockwise seen from above, Godot x/z).
    Local frame as WF: a along the chord (-h .. h, towards the higher angle), y up, d out of the face.
    Frames record their fronts as chord records for building_contract_check's frame check."""

    def __init__(self, cx, cz, R, n, i):
        self.cx, self.cz, self.R, self.n, self.i = cx, cz, R, n, i
        self.ang = 2 * math.pi * (i + 0.5) / n
        self.nx, self.nz = math.cos(self.ang), math.sin(self.ang)
        self.tx, self.tz = -math.sin(self.ang), math.cos(self.ang)
        self.plane = R * math.cos(math.pi / n)
        self.h = R * math.sin(math.pi / n)
        self.axis, self.out = "c", 1

    def P(self, a, y, d):
        r = self.plane + d
        return (self.cx + self.nx * r + self.tx * a, y, self.cz + self.nz * r + self.tz * a)

    def inner(self, t):
        raise ValueError("CF has no inner face (the rim drums are solid)")

    def proud(self, kind, a0, a1, y0, y1, d):
        S.setdefault("proud", []).append([kind, "c", self.plane, self.ang, a0, a1, y0, y1, d, self.cx, self.cz])

    def box(self, base, a0, a1, y0, y1, d0, d1, mk):
        if a1 - a0 < 1e-4 or y1 - y0 < 1e-4 or d1 - d0 < 1e-4:
            return None
        o = _hull(base, [self.P(a, y, d) for a in (a0, a1) for y in (y0, y1) for d in (d0, d1)], mk, False)
        if abs(d0) < 1e-6 and base not in ("Step", "Landing"):
            self.drop_back(o)
        return o

    def drop_back(self, o):
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        dead = []
        for f in bm.faces:
            n = gn(f.normal)
            c = b2g(f.calc_center_median())
            if n.x * self.nx + n.z * self.nz < -0.99 and abs((c.x - self.cx) * self.nx + (c.z - self.cz) * self.nz - self.plane) < 1e-3:
                dead.append(f)
        if dead:
            bmesh.ops.delete(bm, geom=dead, context="FACES_ONLY")
            bm.to_mesh(me)
        bm.free()

    def _loc(self, a, y, d, la, ly, ld, tilt, lean):
        # In-plane tilt: the local a axis turns to (cos t, -sin t) in (a, y) (WF's z-wall convention,
        # which window_boarded's nail layout follows); lean tips the top out of the face.
        t, l = math.radians(tilt), math.radians(lean)
        a2 = la * math.cos(t) + ly * math.sin(t)
        y2 = -la * math.sin(t) + ly * math.cos(t)
        y3 = y2 * math.cos(l) - ld * math.sin(l)
        d3 = y2 * math.sin(l) + ld * math.cos(l)
        return self.P(a + a2, y + y3, d + d3)

    def obox(self, base, a, y, d, ha, hy, hd, mk, tilt=0.0, lean=0.0):
        pts = [self._loc(a, y, d, sa * ha, sy * hy, sd * hd, tilt, lean) for sa in (-1, 1) for sy in (-1, 1) for sd in (-1, 1)]
        return _hull(base, pts, mk, False)

    def tube(self, base, a, b, r, mk, sides=8):
        return tube(base, self.P(*a), self.P(*b), r, mk, sides)

    def pts(self, base, pts, mk):
        return _hull(base, [self.P(*p) for p in pts], mk, False)


def ringseg(base, cx, cz, R, n, i, d0, d1, y0, y1, mk, top_in=None):
    """A mitred band segment on side i of the drum: from d0 to d1 out of the face (d measured along
    the chord's normal), y0..y1. top_in: (d, y) moves the top edge's inner line (a sloped coping).
    Its face against the drum (d0 == 0) is dropped."""
    k = 1.0 / math.cos(math.pi / n)
    plane = R * math.cos(math.pi / n)
    pts = []
    for a in (2 * math.pi * i / n, 2 * math.pi * (i + 1) / n):
        for d in (d0, d1):
            for y in (y0, y1):
                r = (plane + d) * k
                pts.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    o = _hull(base, pts, mk, False)
    if abs(d0) < 1e-6:
        CF(cx, cz, R, n, i).drop_back(o)
    return o


def ringseg_pent(base, cx, cz, R, n, i, d0, d1, yt0, yt1, th, mk):
    """A pent (shed) hood segment on side i: its top falls from yt0 at d0 to yt1 at d1, th thick
    (Q3: a door hood steeper than 45 degrees is solid yet no perch). Its face against the drum
    (d0 == 0) is dropped."""
    k = 1.0 / math.cos(math.pi / n)
    plane = R * math.cos(math.pi / n)
    pts = []
    for a in (2 * math.pi * i / n, 2 * math.pi * (i + 1) / n):
        for (d, yt) in ((d0, yt0), (d1, yt1)):
            for y in (yt, yt - th):
                r = (plane + d) * k
                pts.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    o = _hull(base, pts, mk, False)
    if abs(d0) < 1e-6:
        CF(cx, cz, R, n, i).drop_back(o)
    return o


def ring(base, cx, cz, R, n, d0, d1, y0, y1, mk, skip=()):
    for i in range(n):
        if i not in skip:
            ringseg(base, cx, cz, R, n, i, d0, d1, y0, y1, mk)


def shell_bvh(base):
    """A BVH of the visible shell V_<base> (after settle_shells), in Blender world space."""
    o = next(x for x in shells() if x["base"] == base)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def surf(bvh, c, d):
    """Where the ray from Godot point c along Godot direction d leaves the shell, seen from outside:
    cast inward from far out. Returns (point, normal) in Godot coordinates, or (None, None)."""
    c, d = Vector(c), Vector(d).normalized()
    far = c + d * 30.0
    loc, nrm, _i, _dist = bvh.ray_cast(g2b(tuple(far)), Vector((-d.x, d.z, -d.y)))
    if loc is None:
        return None, None
    return b2g(loc), gn(nrm).normalized()


def tangent_frame(n):
    n = Vector(n).normalized()
    up = Vector((0, 1, 0)) if abs(n.y) < 0.95 else Vector((1, 0, 0))
    u = up.cross(n).normalized()
    v = n.cross(u)
    return u, v, n


def skin(base, p, n, hu, hv, t0, t1, mk, spin=0.0, jag=0.0, seed=0):
    """A small slab lying on a surface at p (normal n): hu x hv half sizes in its tangent plane, from
    t0 to t1 off the surface; spin turns it about n; jag jitters its outline (a torn patch)."""
    u, v, n = tangent_frame(n)
    s = math.radians(spin)
    u, v = u * math.cos(s) + v * math.sin(s), -u * math.sin(s) + v * math.cos(s)
    r = rnd(seed)
    outline = []
    for k in range(8 if jag else 4):
        if jag:
            ang = 2 * math.pi * k / 8 + r.uniform(-0.2, 0.2)
            q = (math.cos(ang) * hu * r.uniform(1 - jag, 1.0), math.sin(ang) * hv * r.uniform(1 - jag, 1.0))
        else:
            q = ((-1, -1), (1, -1), (1, 1), (-1, 1))[k]
            q = (q[0] * hu, q[1] * hv)
        outline.append(q)
    pts = [tuple(Vector(p) + u * qa + v * qb + n * t) for (qa, qb) in outline for t in (t0, t1)]
    return _hull(base, pts, mk, False)


def polyline(base, pts, r, mk, sides=5):
    for a, b in zip(pts, pts[1:]):
        tube(base, a, b, r, mk, sides)


def surf_path(bvh, centre, dirs, off):
    """Points on the shell along a list of directions from centre, each `off` out along the normal."""
    out = []
    for d in dirs:
        p, n = surf(bvh, centre, d)
        if p is not None:
            out.append(tuple(p + n * off))
    return out


def ground_litter(c, rad, seed, n=6, kinds=("paper", "cardboard", "glass")):
    """Flat litter on the ground (8 mm up and more: the zf plane off the floor): flyers, flattened
    card, glass grit. Each piece under 2 cm thick: nothing to step on."""
    r = rnd(seed)
    for k in range(n):
        ang, dist = r.uniform(0, 2 * math.pi), rad * math.sqrt(r.random())
        p = (c[0] + dist * math.cos(ang), c[1], c[2] + dist * math.sin(ang))
        kind = r.choice(kinds)
        y = 0.008 + 0.004 * k  # (n <= 6 on bare ground: the top piece's bottom 2.8 cm up, inside the 3 cm contact)
        if kind == "glass":
            for g in range(4):
                obox("Grit", (p[0] + r.uniform(-0.2, 0.2), y + 0.002, p[2] + r.uniform(-0.2, 0.2)), (0.03, 0.002, 0.02),
                     "city_glass", yaw=r.uniform(0, 180))
        else:
            obox("Litter", (p[0], y + 0.002, p[2]), (r.uniform(0.08, 0.2), 0.002, r.uniform(0.1, 0.25)), kind,
                 yaw=r.uniform(0, 180), roll=r.uniform(-3, 3))
