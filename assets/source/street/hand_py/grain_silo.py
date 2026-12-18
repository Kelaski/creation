# grain_silo: the Gorp Grain Co-Op, one of the three landmarks outside the town wall. Three slip-formed
# concrete bins poured into one another, a tin head house along the top with its back starting to
# sag, the leg tower (the bucket elevator) up one end. The east bin blew open and the rats moved in.
# From inside the map the wall hides about the lowest 7 m and the model is seen from its -z side, 20 to 60 m off:
# the story sits above that line and everything is chunky. Same outline and collision as the model it replaces.
COLORS.update(roles({"gs_conc": "stone_dk", "gs_conc2": "concrete", "gs_soot": "concrete_dk", "gs_break": "mortar", "gs_in": "concrete_dk", "gs_band": "brick_dk", "gs_cream": "wall_cream",
                     "gs_tin": "steel", "gs_tin2": "steel_dk", "gs_tin3": "brick", "gs_red": "red_dk", "gs_red2": "maroon", "gs_back": "trim_charcoal", "gs_roof": "maroon", "gs_roof2": "brick_dk", "gs_frame": "gunmetal",
                     "gs_steel": "steel_dk", "gs_hoop": "trim_brown", "gs_wood": "wood", "gs_wood2": "wood_dk", "gs_grain": "caramel", "gs_grain2": "brass", "gs_rebar": "rust", "gs_ink": "maroon", "gs_rat": "trim_brown", "gs_rat2": "roof",
                     "gs_belly": "cardboard", "gs_pink": "wall_terracotta", "gs_black": "black", "gs_wht": "trim_white", "gs_stripe": "red", "gs_vane": "patina", "gs_gold": "brass", "gs_glass": "glass_paint", "gs_moss": "moss", "gs_belt": "rubber"}))
GR = 3.1                      # a bin's radius
GX = (-5.6, 0.0, 5.6)         # the bins; the +x one is the split one (on the left, seen from the map)
GA = math.radians(-72)        # which way the split faces
GS = 8.6                      # its middle height


def gs_at(cx, deg, r, y):
    a = math.radians(deg)
    return (cx + r * math.cos(a), y, r * math.sin(a))


def gs_trim(bm, f, cand=lambda x: True):
    """Cuts away what lies where f(p) < 0, without refining the mesh first."""
    val = cut(bm, f, cand)
    gone = [x for x in bm.faces if cand(x) and all(v in val for v in x.verts) and sum(val[v] for v in x.verts) < 0]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def gs_fine(o, L, skip):
    """densify(), but the hidden lining (slot skip) stays as coarse as it is."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for _ in range(3):
        es = [e for e in bm.edges if e.calc_length() > L and any(x.material_index != skip for x in e.link_faces)]
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3], ngon_method="EAR_CLIP")
    bm.to_mesh(o.data)
    bm.free()


def gs_bisect(o, x, keep):
    """Cuts an object off at the plane x, keeping the side keep (+1 or -1)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(-keep, 0, 0), clear_outer=True)
    bm.to_mesh(o.data)
    bm.free()


def gs_notch(o):
    """The leg tower stands in a notch of the west bin: what would be inside it goes."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    gs_trim(bm, lambda p: max(p.x + 7.25, abs(p.z) - 0.97), lambda x: x.calc_center_median().x < -6.5)
    bm.to_mesh(o.data)
    bm.free()


# ---- corrugated tin ------------------------------------------------------------------------------------
def clad(base, u0, w_, n, waves, V, place, tone, seed, curl=None, holes=(), trims=(), amp=0.03, lap=0.036, inner="gs_back", level=0.0, rows=2):
    """A wall or roof of corrugated sheets: n sheets w_ wide from u0, in courses between the heights V,
    every course lapped over the one below. place(u, v, w) puts it in space (w outwards); tone(i, j)
    names a sheet's paint, None is a sheet that has gone: a real hole. curl {(i, j): (side, depth)}
    peels a sheet's low corner outwards. holes: (u0, u1, y0, y1), square cut; trims: f(p) < 0 goes."""
    keys, bm, vs = [], bmesh.new(), {}
    k, curl = waves * 2, curl or {}
    du = w_ / k
    up = (Vector(V3(place(u0, V[0], 1.0))) - Vector(V3(place(u0, V[0], 0.0)))).normalized()
    for j in range(len(V) - 1):
        a, b = V[j] - (0.07 if j else 0.0), V[j + 1]
        for i in range(n):
            mk = tone(i, j)
            if mk is None:
                continue
            if mk not in keys:
                keys.append(mk)
            own = (i, j) if (i, j) in curl else j
            rs = range(rows + 1) if own != j else (0, rows)      # only a bent sheet needs the rows between

            def vert(q, r):
                if (own, q, r) not in vs:
                    t = r / rows
                    u, v = u0 + du * q, a + (b - a) * t
                    w = lap * (1 - t) + (amp if q % 2 else -amp)
                    if own != j:
                        side, dep = curl[(i, j)]
                        s = (q - i * k) / k
                        e = max(0.0, (s if side > 0 else 1 - s) * 0.75 + (1 - t) * 0.75 - 0.35)
                        w += dep * e * e
                        v += 0.25 * dep * e * e
                    vs[(own, q, r)] = bm.verts.new(V3(place(u, v, w)))
                return vs[(own, q, r)]
            for q in range(i * k, (i + 1) * k):
                for (r, r2) in zip(rs, rs[1:]):
                    f = bm.faces.new((vert(q, r), vert(q + 1, r), vert(q + 1, r2), vert(q, r2)))
                    f.material_index = keys.index(mk)
                    f.normal_update()
                    if f.normal.dot(up) < 0:
                        f.normal_flip()
    O = Vector(place(u0, 0, 0))
    D, X = (Vector(place(u0, 1, 0)) - O).normalized(), (Vector(place(u0 + 1, 0, 0)) - O).normalized()
    for (a, b, c, e) in holes:
        def inside(x):
            q = b2g(x.calc_center_median())
            return a < (q - O).dot(X) + u0 < b and c < q.y < e
        for (co, no) in ((O + X * (a - u0), X), (O + X * (b - u0), X), (Vector((O.x, c, O.z)), Vector((0, 1, 0))), (Vector((O.x, e, O.z)), Vector((0, 1, 0)))):
            fs = [x for x in bm.faces if any(a - 0.01 < (q - O).dot(X) + u0 < b + 0.01 for q in [b2g(v.co) for v in x.verts]) and min(b2g(v.co).y for v in x.verts) < e and max(b2g(v.co).y for v in x.verts) > c]
            bmesh.ops.bisect_plane(bm, geom=fs + list({y for x in fs for y in x.edges}) + list({v for x in fs for v in x.verts}), plane_co=g2b(co), plane_no=g2b(no), dist=1e-4)
        bmesh.ops.delete(bm, geom=[x for x in bm.faces if inside(x)], context="FACES")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in trims:
        gs_trim(bm, f)
    bm.normal_update()
    o = obj_from(base, bm, keys + [inner], sharp=60)
    thicken(o, 0.012, inner=len(keys), rim=0)
    gs_fine(o, 0.7, len(keys))

    def wet(p, more):       # rust starts at the laps and works up from them
        v, u = (p - O).dot(D), (p - O).dot(X)
        d = min([v - q for q in V[:-1] if v - q > -0.1] or [9.0])
        return N3((u * 1.5 + seed, v * 0.55, seed), 1.0, seed) + 0.25 * N3((u * 3.2, v * 1.0, seed), 1.0, 3) + 0.32 * math.exp(-max(0.0, d) / 0.22) - 0.42 + level + more
    paint_rules(o, [("stain", lambda p, n_: wet(p, 0.1), keys)], inner=inner)
    return o


def strip(base, path, sec, mk, up=(0, 1, 0), sharp=30):
    """A flat bar along a path: sec = [(side, up)] corners."""
    P_, U, R = [Vector(p) for p in path], Vector(up), []
    for i, p in enumerate(P_):
        d = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized()
        s = d.cross(U).normalized()
        u = s.cross(d)
        R.append([tuple(p + s * a + u * b) for (a, b) in sec])
    return weld(loft_rings(base, R, mk, sharp=sharp))


def gs_tube(base, path, r, mk, sides=10, r1=None):
    """sweep_tube(), with the rings carried along the bend, so an elbow into the vertical does not twist."""
    P_, R, u = [Vector(p) for p in path], [], None
    for i, p in enumerate(P_):
        d = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized()
        if u is None:
            u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0)))
        u = (u - d * u.dot(d)).normalized()
        v = d.cross(u)
        rr = r if r1 is None else r + (r1 - r) * i / (len(P_) - 1)
        R.append([tuple(p + (u * math.cos(2 * math.pi * q / sides) + v * math.sin(2 * math.pi * q / sides)) * rr) for q in range(sides)])
    return loft_rings(base, R, mk)


def gs_box(a, b):
    return [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]


# ---- the bins --------------------------------------------------------------------------------------------
def gs_uv(p):
    """A point near the split: (meters round the wall from its middle, height)."""
    return (GR * (math.atan2(p.z, p.x - GX[2]) - GA), p.y)


GS_CRACKS = [([(0.0, 6.3), (0.18, 5.4), (-0.12, 4.6), (0.15, 3.7), (0.0, 2.9), (0.2, 2.1)], 0.085), ([(0.15, 4.0), (0.6, 3.5), (0.7, 2.9)], 0.05), ([(0.9, 9.0), (1.5, 9.35), (1.75, 9.9), (2.3, 10.1)], 0.07),
             ([(-0.8, 7.6), (-1.35, 7.3), (-1.6, 6.6), (-2.1, 6.4)], 0.07), ([(0.1, 10.9), (0.35, 11.35), (0.2, 11.75)], 0.06)]
GS_HOOPS = [(2.5, 0), (4.9, 1), (7.3, 0), (9.7, 1)]


def gs_split(p):
    u, y = gs_uv(p)
    jag = 0.3 * N3((u * 1.0, y * 1.0, 4.0), 1.0, 2) + 0.16 * N3((u * 2.6, y * 2.6, 1.0), 1.0, 7)
    return (math.hypot((u - 0.16 * math.sin(y * 1.3)) / 1.2, (y - GS) / 2.55) - 1) * 0.9 + jag


def gs_crack(p):
    """Distance to the nearest crack running out from the burst (negative inside it)."""
    u, y = gs_uv(p)
    f = 9.0
    for (L, w) in GS_CRACKS:
        n = len(L) - 1
        for i, ((ax, ay), (bx_, by)) in enumerate(zip(L, L[1:])):
            ex, ey = bx_ - ax, by - ay
            t = max(0.0, min(1.0, ((u - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey)))
            f = min(f, math.hypot(u - ax - ex * t, y - ay - ey * t) - w * (1 - 0.55 * (i + t) / n))
    return f


def gs_grooves(o):
    """The cracks, sunk 9 cm into the finished wall."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    o.data.materials.append(mat("gs_back"))
    out = lambda x: x.material_index == 0 and b2g(x.calc_center_median()).z < -0.6
    near = lambda v: abs(gs_crack(b2g(v.co)))
    for L in (0.2, 0.11):
        es = [e for e in bm.edges if e.calc_length() > L and all(out(x) for x in e.link_faces) and min(near(v) for v in e.verts) < 0.9 * L]
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    val = cut(bm, gs_crack, out)
    sunk = [x for x in bm.faces if out(x) and all(v in val for v in x.verts) and sum(val[v] for v in x.verts) < 0]
    new = [g for g in bmesh.ops.extrude_face_region(bm, geom=sunk)["geom"]]
    bmesh.ops.delete(bm, geom=sunk, context="FACES_ONLY")
    for v in [g for g in new if isinstance(g, bmesh.types.BMVert)]:
        p = b2g(v.co)
        q = Vector((p.x - GX[2], 0, p.z)).normalized()
        v.co = g2b(p - q * 0.09)
    for x in [g for g in new if isinstance(g, bmesh.types.BMFace)]:
        x.material_index = 3
    bm.to_mesh(o.data)
    bm.free()


def gs_bins():
    for (k, cx) in enumerate(GX):
        rnd = random.Random(40 + k)
        Y, r0 = [], GR
        for j in range(12):           # one lift a day, 1.17 m, never quite on top of the last: it narrows upwards and the next one stands out over it
            y, r1 = j * 14.0 / 12, GR + rnd.uniform(-0.014, 0.014)
            Y += ([(y, min(r0, r1) - 0.035), (y + 0.03, r1)] if j else [(0.0, r1)])
            r0 = r1
        Y.append((14.0, r0))
        N = 72
        bm = skin([[(cx + r * math.cos(2 * math.pi * (i + 0.5) / N), y, r * math.sin(2 * math.pi * (i + 0.5) / N)) for i in range(N)] for (y, r) in Y])
        if k == 2:
            front = lambda x: b2g(x.calc_center_median()).z < -0.6
            for L in (0.22, 0.15):
                es = [e for e in bm.edges if e.calc_length() > L and front(e.link_faces[0]) and min(abs(gs_split(b2g(v.co))) for v in e.verts) < 0.9 * L]
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
                bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
            gs_trim(bm, gs_split, front)
            move(bm, lambda p, n: p + n * 0.16 * math.exp(-max(0.0, gs_split(p)) / 0.3) * max(0.0, 1 - abs(p.y - GS) / 3.2) if p.z < -0.6 else p)    # the wall bulged before it went
            o = shell("Bin", bm, "gs_conc", "gs_in", 0.24, rim="gs_break")
            n = len(o.data.vertices) // 2       # the inner face is one true cylinder, whatever the lifts did outside
            for v in o.data.vertices[n:]:
                p = b2g(o.data.vertices[v.index - n].co)
                q = Vector((p.x - cx, 0, p.z)).normalized() * 2.86
                v.co = g2b((cx + q.x, p.y, q.z))
            b2 = bmesh.new()
            b2.from_mesh(o.data)
            bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.material_index == 0 and all(v.co.x < 2.8 for v in f.verts)], context="FACES")
            b2.to_mesh(o.data)
            b2.free()
            gs_grooves(o)
        else:
            o = obj_from("Bin", bm, ["gs_conc"], sharp=40)
            gs_bisect(o, cx + 2.8, -1)
            if k == 1:
                gs_bisect(o, cx - 2.8, 1)
            else:
                gs_notch(o)
        gs_wear(o, cx, k)
    for s in (-1, 1):       # the bins are poured together: the thick web in the groove between two
        rb("Web", s * 2.8 - 0.4, s * 2.8 + 0.4, 0.0, 13.95, -1.74, 1.74, 0.0, "gs_conc2")
    rb("Web", -7.37, -7.16, 0.0, 14.9, -1.05, 1.05, 0.0, "gs_conc2")      # the notch's back wall


def gs_wear(o, cx, k):
    tone = [random.Random(7 * j + 91 * k).uniform(-0.2, 0.2) for j in range(13)]
    ang = lambda p: math.atan2(p.z, p.x - cx) * GR

    # every pour dried its own gray, a form panel (three facets) at a time
    o.data.materials.append(mat("gs_conc2"))
    two = len(o.data.materials) - 1
    for f in o.data.polygons:
        p = b2g(f.center)
        j, i = int(p.y / (14.0 / 12)), math.floor((math.atan2(p.z, p.x - cx) / (2 * math.pi) * 72 - 0.5) / 3)
        if f.material_index == 0 and tone[max(0, min(11, j))] + 0.5 * N3((i * 0.37 + 5 * k, j * 3.7, 0.5), 1.0, 5) > 0.06:
            f.material_index = two

    def soot(p, n):       # rain brings it down off the roof in long streaks
        a = ang(p)
        return 0.95 * N3((a * 0.95 + k * 9, p.y * 0.07, 3.0), 1.0, 2) + 0.4 * N3((a * 2.6, p.y * 0.12, 8.0), 1.0, 6) + 0.035 * (p.y - 14.0) - 0.04 + 0.2 * max(0.0, 1 - (14.0 - p.y) / 0.9)

    def band(p, n):
        a = ang(p)
        worn = 0.46 - 0.9 * abs(N3((a * 0.8 + 4 * k, p.y * 0.8, 1.0), 1.0, 9)) - 0.5 * N3((a * 2.4, p.y * 1.2, 5.0), 1.0, 4)
        return min(p.y - 11.3 + 0.03 * math.sin(a * 2.0), 13.3 - p.y, worn)

    def rust(p, more):       # runs down from under the hoops
        a, v = ang(p), -1.0
        for (i, (hy, _)) in enumerate(GS_HOOPS):
            for q in range(9):
                c = ((q + 0.5 * (i % 2) + 0.35 * math.sin(q * 5.3 + i * 2.1 + k)) / 9 - 0.5) * 2 * math.pi * GR
                ln = 0.7 + 1.5 * abs(math.sin(q * 2.7 + i * 1.9 + k * 1.3))
                dy = hy - p.y
                if -0.05 < dy < ln:
                    v = max(v, (0.12 + 0.07 * math.sin(q * 3.1)) * (1 - max(0.0, dy) / ln) ** 0.7 + more - abs(a - c - 0.06 * math.sin(p.y * 4 + q)))
        return v
    moss = lambda p, n: 0.35 + 0.9 * N3(p, 0.9, 3) + 0.3 * N3(p, 2.5, 8) - p.y * 0.5
    all_ = ["gs_conc", "gs_conc2", "gs_soot", "gs_band"]
    flow = lambda p: rust(p, 0.03)
    paint_rules(o, [("gs_soot", soot, ["gs_conc", "gs_conc2"]),
                    ("gs_band", band, all_), ("stain", lambda p, n: flow(p), all_), ("gs_moss", moss, all_ + ["stain"])], inner="gs_in" if k == 2 else None)


def gs_hoops():
    def arc(cx, y, d0, d1, flare=(0, 0)):
        n = max(3, round((d1 - d0) / 7.2))
        path = []
        for i in range(n + 1):
            d = d0 + (d1 - d0) * i / n
            r = GR + 0.045
            for (on, e) in ((flare[0], (d - d0)), (flare[1], (d1 - d))):       # a burst end springs away from the wall
                if on and e < 17:
                    r += on * (1 - e / 17) ** 2
            path.append(gs_at(cx, d, r, y - 0.5 * (r - GR - 0.045)))
        strip("Hoop", path, gs_box(0.07, 0.15), "gs_hoop")
    for (y, t) in GS_HOOPS:
        for (k, cx) in enumerate(GX):
            for (a, b) in ([(32, 159), (201, 328)] if k == 0 else [(32, 148), (212, 328)] if k == 1 else [(-148, 148)]):
                if k == 2 and y > 6:
                    arc(cx, y, a, -96 if y < 9 else -99, (0, 0.5))
                    arc(cx, y, -44 if y < 9 else -45, b, (0.7 if y < 9 else 0.35, 0))
                else:
                    arc(cx, y, a, b)
            for d in ([-118 + 9 * t, 62 + 9 * t] if k != 2 else [(-128 if y > 6 else -110) + 5 * t, 30 + 20 * t]):       # the turnbuckle that draws it tight
                c = [Vector(gs_at(cx, d + e, GR + 0.16, y)) for e in (-5.5, 5.5)]
                m, w = (c[0] + c[1]) / 2, (c[1] - c[0]).normalized()
                for q in c:
                    with sub(tuple(q), yaw=-d):
                        rb("Lug", -0.17, 0.1, -0.11, 0.11, -0.05, 0.05, 0.0, "gs_frame")
                tb("TurnRod", tuple(c[0] - w * 0.12), tuple(c[1] + w * 0.12), 0.034, "gs_steel", 6)
                for e in (-0.055, 0.055):
                    tb("Turnbuckle", tuple(m - w * 0.15 + Vector((0, e, 0))), tuple(m + w * 0.15 + Vector((0, e, 0))), 0.024, "gs_steel", 5)
                for e in (-0.15, 0.15):
                    tb("Turnbuckle", tuple(m + w * (e - 0.03)), tuple(m + w * (e + 0.03)), 0.085, "gs_steel", 6)


def gs_letters():
    for (cx, s) in ((GX[2], "GORP"), (GX[1], "GRAIN"), (GX[0], "CO-OP")):
        o = text_on("Letters", s, 1.42, lambda u, v, w: (cx - (GR + w) * math.sin(u / GR), 12.3 + v, -(GR + w) * math.cos(u / GR)), 0.042, "gs_cream", bold=0.045, L=0.5)
        paint_rules(o, [("gs_band", lambda p, n: 0.8 * N3((p.x * 1.1, p.y * 0.9, 2.0), 1.0, 31) + 0.6 * N3((p.x * 3.2, p.y * 1.6, 1.0), 1.0, 12) - 0.56, ["gs_cream"])])


def gs_caps():
    for (k, cx) in enumerate(GX):
        prof = [(13.93, 0.0), (13.93, 3.03), (13.86, 3.06), (13.86, 3.2), (14.12, 3.2), (14.2, 3.13), (15.22, 0.62), (15.3, 0.5), (15.3, 0.0)]
        o = revolve("Cap", prof if k == 2 else prof[2:], (cx, 0, 0), "y", "gs_tin2", 72, sharp=24)
        if k < 2:
            gs_bisect(o, cx + 2.8, -1)
        if k > 0:
            gs_bisect(o, cx - 2.8, 1)
        if k == 0:
            gs_notch(o)
        densify(o, 1.2)
        old = lambda p: N3(p, 1.1, 15 + k) + 0.2 * N3(p, 2.4, 2) + 0.3 * (14.25 - p.y) - 0.08
        paint_rules(o, [("stain", lambda p, n: old(p) - 0.14, ["gs_tin2"])])
        yr = lambda r: 14.2 + (3.13 - r) * (1.02 / 2.51)
        for i in range(24):        # standing seams
            a = math.radians(15 * i + 7.5)
            c, r1 = math.cos(a), 3.16
            if abs(c) * r1 > 2.8 and not (k == 0 and c < 0) and not (k == 2 and c > 0):
                r1 = 2.79 / abs(c)
            tb("Seam", (cx + 0.66 * c, yr(0.66), 0.66 * math.sin(a)), (cx + r1 * c, yr(r1), r1 * math.sin(a)), 0.034, "gs_tin2", 5)


def gs_spill():
    """What came out of the split, and what is still in it."""
    cx, d = GX[2], math.degrees(GA)
    o0 = Vector(gs_at(cx, d, GR, 0))
    dirt = lambda p, n: 0.8 * N3(p, 1.6, 4) + 0.4 * N3(p, 4, 2) - 0.1

    def top(x, z):
        q = math.hypot(x - o0.x, z - o0.z)
        return 6.72 + 0.36 * q - 0.02 * q * q + 0.14 * N3((x * 1.5, z * 1.5, 0), 1.0, 3)
    rings = []
    for (f, y) in ((1.0, 5.6), (1.0, None), (0.82, None), (0.62, None), (0.4, None), (0.2, None)):
        ring = []
        for i in range(44):
            a = 2 * math.pi * (i + 0.5) / 44
            x, z = cx + 2.93 * f * math.cos(a), 2.93 * f * math.sin(a)
            ring.append((x, top(x, z) if y is None else y, z))
        rings.append(ring)
    o = loft_rings("GrainIn", rings, "gs_grain", sharp=80)
    paint_rules(o, [("gs_grain2", dirt, ["gs_grain"])])

    # the slide: over the lip, down the wall and into the heap, in one
    R = []
    for (i, (y, r, w, t)) in enumerate(((6.95, 2.5, 0.62, 0.2), (6.82, 2.85, 0.8, 0.3), (6.5, 3.16, 0.82, 0.34), (6.0, 3.28, 0.78, 0.31), (5.3, 3.28, 0.7, 0.28), (4.4, 3.27, 0.6, 0.25), (3.4, 3.28, 0.56, 0.25), (2.4, 3.36, 0.66, 0.32), (1.5, 3.55, 1.0, 0.55), (0.8, 3.6, 1.2, 0.7))):
        ring = []
        for q in range(34):
            a = 2 * math.pi * q / 34
            rag = 1 + 0.2 * N3((math.cos(a) * 1.1, math.sin(a) * 1.1 + 3, y * 0.75), 1.0, 6)
            fur = 1 + (0.75 * N3((math.cos(a) * 3.4, 2.0, y * 0.22), 1.0, 9) if math.sin(a) > 0.2 else 0.0)      # it runs in furrows
            ring.append(gs_at(cx, d + math.degrees(w * math.cos(a) * rag / GR), r + t * math.sin(a) * rag * fur - 0.06, y - (0.25 * abs(math.cos(a)) if i < 4 else 0.0)))
        R.append(ring)
    o = loft_rings("GrainSlide", R, "gs_grain", sharp=80)
    densify(o, 0.4)
    paint_rules(o, [("gs_grain2", lambda p, n: 0.9 * N3((gs_uv(p)[0] * 2.6, p.y * 0.22, 1.0), 1.0, 12) + 0.5 * N3((gs_uv(p)[0] * 7, p.y * 0.6, 1.0), 1.0, 4) - 0.14, ["gs_grain"])])
    hc = Vector((6.75, 0, -2.9))

    def heap(p, i=0, k=0):
        q = Vector(p)
        a = math.atan2(q.z, q.x)
        w = 1 + 0.13 * N3((math.cos(a) * 1.4, math.sin(a) * 1.4, q.y), 1.0, 8) + 0.05 * N3((q.x * 2.2, q.y, q.z * 2.2), 1.0, 5)
        return (hc.x + q.x * 1.12 * w, q.y, hc.z + q.z * 0.9 * w)
    o = revolve("GrainHeap", [(0.0, 0.0), (0.0, 2.04), (0.05, 2.0), (0.3, 1.66), (0.7, 1.22), (1.2, 0.78), (1.65, 0.42), (1.92, 0.18), (2.0, 0.0)], (0, 0, 0), "y", "gs_grain", 48, deform=heap, sharp=80)
    paint_rules(o, [("gs_grain2", dirt, ["gs_grain"])])
    for (i, (x, y, z, r, yw, tp)) in enumerate(((5.35, 0.12, -4.15, 0.42, 20, 24), (8.0, 0.42, -3.7, 0.36, 70, -30), (8.75, 0.02, -2.6, 0.4, 130, 12), (6.3, 0.75, -3.95, 0.3, 200, 35))):
        broken_slab("Chunk", shatter(r, 50 + i, 7), 0.24, "gs_conc", "gs_break", 60 + i, c=(x, y, z), yaw=yw, tip=tp, lean=10 - 6 * i)
    # rebar: level bars round the wall, snapped and pulled outwards; uprights between
    rnd = random.Random(6)
    for j in range(8):
        y = 6.95 + 0.52 * j
        for s in (-1, 1):
            e = next((q for q in range(0, 60) if gs_split(Vector(gs_at(cx, d + s * q, GR, y))) > 0), 0)
            L, out = rnd.uniform(5, 13), rnd.uniform(0.1, 0.75)
            if e < 5:
                continue
            gs_tube("Rebar", [gs_at(cx, d + s * (e + 4 - t * (4 + L)), 2.98 + out * max(0.0, t - 0.25) ** 1.6, y - (0.35 * out) * max(0.0, t - 0.3) ** 2) for t in (0, 0.25, 0.45, 0.65, 0.85, 1.0)], 0.032, "gs_rebar", 6)
    for (q, y, h, out) in ((-12, 9.6, 1.3, 0.35), (4, 10.0, 1.0, 0.6), (13, 9.6, 1.2, 0.2)):
        y0 = next((y + 0.1 * i for i in range(25) if gs_split(Vector(gs_at(cx, d + q, GR, y + 0.1 * i))) > 0), y) + 0.2
        gs_tube("Rebar", [gs_at(cx, d + q + 3 * t, 2.98 + out * t * t, y0 - h * t) for t in (0, 0.25, 0.5, 0.75, 1.0)], 0.032, "gs_rebar", 6)


# ---- the tenants ------------------------------------------------------------------------------------------
class scaled:
    """with scaled(origin, yaw, k): a frame k times as large."""

    def __init__(s, origin, yaw=0.0, k=1.0):
        s.o, s.r = Vector(origin), _rot(yaw) * k

    def __enter__(s):
        s.keep = _XF[0]
        R, o = s.keep or (_rot(), Vector((0, 0, 0)))
        _XF[0] = (R @ s.r, R @ s.o + o)

    def __exit__(s, *a):
        _XF[0] = s.keep


def gs_rat(fur="gs_rat", shades=True, tail=1):
    """A very well fed rat, sitting up, 1.1 m tall in its own frame, looking at -z."""
    face = (Vector(P((0, 0, -1))) - Vector(P((0, 0, 0)))).normalized()
    o = revolve("Rat", [(0.0, 0.0), (0.0, 0.24), (0.06, 0.36), (0.2, 0.43), (0.36, 0.41), (0.52, 0.31), (0.66, 0.21), (0.78, 0.15), (0.84, 0.0)], (0, 0, 0), "y", fur, 22, deform=lambda p, i, k: (p[0], p[1], p[2] * 0.95 - 0.06 * math.sin(p[1] * 3)), sharp=80)
    densify(o, 0.14)
    paint_rules(o, [("gs_belly", lambda p, n: n.dot(face) - 0.62 + 0.25 * N3(p, 3, 2), [fur])])
    loft_rings("RatHead", [[(1.12 * r * math.cos(t), y + r * math.sin(t), z) for t in [2 * math.pi * i / 18 for i in range(18)]] for (z, y, r) in ((0.2, 0.86, 0.03), (0.14, 0.88, 0.13), (0.02, 0.89, 0.19), (-0.12, 0.87, 0.175), (-0.24, 0.83, 0.12), (-0.36, 0.79, 0.08), (-0.43, 0.785, 0.05), (-0.45, 0.785, 0.02))], fur, sharp=80)
    ball3("RatNose", (0, 0.81, -0.45), 0.048, "gs_pink", 12, rings=6)
    for s in (-1, 1):
        revolve("RatEar", [(-0.02, 0.0), (-0.02, 0.12), (0.0, 0.15), (0.025, 0.13), (0.025, 0.0)], (s * 0.2, 1.06, 0.03), "z", fur, 18, sharp=50)
        revolve("RatEarIn", [(-0.034, 0.0), (-0.034, 0.1), (-0.015, 0.11), (-0.015, 0.0)], (s * 0.2, 1.06, 0.03), "z", "gs_pink", 18, sharp=50)
        gs_tube("RatArm", smooth_path([(s * 0.2, 0.6, -0.1), (s * 0.4, 0.46, -0.2), (s * 0.34, 0.45, -0.42), (s * 0.13, 0.52, -0.5)], 3), 0.075, fur, 10, r1=0.05)
        ball3("RatHand", (s * 0.11, 0.525, -0.51), 0.062, "gs_pink", 10, rings=6)
        revolve("RatFoot", [(-0.2, 0.0), (-0.17, 0.06), (-0.08, 0.095), (0.06, 0.08), (0.15, 0.0)], (s * 0.22, 0.06, -0.4), "z", "gs_pink", 12, deform=lambda p, i, k: (p[0], 0.06 + (p[1] - 0.06) * 0.7, p[2]), sharp=80)
        if shades:
            slab("RatShades", rrect(-0.075, 0.075, -0.055, 0.05, 0.03, 3), lambda u, v, w: (s * 0.088 + u, 0.955 + v, -0.2 - w), -0.04, 0.03, "gs_black")
            tb("RatShadesArm", (s * 0.165, 0.975, -0.2), (s * 0.215, 0.98, 0.04), 0.016, "gs_black", 6)
        else:
            ball3("RatEye", (s * 0.1, 0.97, -0.15), 0.042, "gs_black", 10, rings=6)
        rb("RatTooth", s * 0.024 - 0.02, s * 0.024 + 0.02, 0.67, 0.75, -0.4, -0.37, 0.006, "gs_wht")
    if shades:
        tb("RatShadesArm", (-0.05, 0.965, -0.215), (0.05, 0.965, -0.215), 0.016, "gs_black", 6)
    revolve("Cob", [(-0.2, 0.0), (-0.2, 0.04), (-0.08, 0.075), (0.1, 0.07), (0.19, 0.035), (0.2, 0.0)], (0, 0.57, -0.56), "x", "gs_gold", 12, sharp=60)
    gs_tube("RatTail", smooth_path([(0, 0.1, 0.32), (tail * 0.22, 0.06, 0.52), (tail * 0.58, 0.07, 0.44), (tail * 0.72, 0.1, 0.12), (tail * 0.95, 0.24, 0.0)], 4), 0.052, "gs_pink", 9, r1=0.016)


def gs_board(base, x0, x1, y0, y1, seed, k):
    """One bleached plank of a painted sign, its paint gone along the grain."""
    o = rb(base, x0, x1, y0, y1, -0.045, 0.045, 0.0, "gs_cream")
    densify(o, 0.5)
    paint_rules(o, [("gs_wood", lambda p, n: 0.8 * N3((p.x * 0.8, p.y * 6.5, k), 1.0, seed) + 0.4 * N3((p.x * 2, p.y * 3, k), 1.0, 2) - 0.27, ["gs_cream"])])


def gs_resort():
    """Beach day in the split bin."""
    cx, d = GX[2], math.degrees(GA)
    with scaled(gs_at(cx, d - 3, 2.72, 6.9), yaw=-d - 90, k=1.25):
        for s in (-1, 1):       # the deck chair: two rails, two props, striped canvas
            strip("ChairRail", [(s * 0.46, -0.1, -0.62), (s * 0.46, 1.25, 0.72)], gs_box(0.05, 0.07), "gs_wood")
            strip("ChairRail", [(s * 0.52, -0.1, 0.62), (s * 0.52, 0.44, -0.46)], gs_box(0.05, 0.07), "gs_wood")
        for (y, z, w) in ((1.22, 0.69, 0.5), (0.42, -0.44, 0.56)):
            tb("ChairBar", (-w, y, z), (w, y, z), 0.032, "gs_wood", 10)
        run = smooth_path([(0, 0.43, -0.46), (0, 0.25, -0.24), (0, 0.16, 0.12), (0, 0.48, 0.46), (0, 1.24, 0.7)], 3)
        for i in range(5):
            x0 = -0.425 + 0.17 * i
            bm = skin([[(x0 + 0.17 * q, p[1], p[2]) for q in (0, 1)] for p in run], closed=False)
            thicken(obj_from("ChairCanvas", bm, ["gs_stripe" if i % 2 == 0 else "gs_wht"], sharp=80), 0.02)
        with sub((0, 0.2, 0.1), pitch=-14):
            gs_rat()
    # the parasol, planted in the grain and leaning out over the edge
    foot, tip = Vector(gs_at(cx, d + 13, 2.6, 6.6)), Vector(gs_at(cx, d + 4, 3.95, 10.0))
    ax = (tip - foot).normalized()
    u = ax.cross(Vector((0, 0, 1))).normalized()
    w = ax.cross(u)
    ray = lambda a: u * math.cos(a) + w * math.sin(a)
    tb("ParasolPole", tuple(foot), tuple(tip + ax * 0.06), 0.04, "gs_wht", 12)
    ball3("ParasolBall", tuple(tip + ax * 0.1), 0.075, "gs_stripe", 12, rings=6)
    for i in range(8):
        R = []
        for (h, r) in ((0.0, 0.03), (-0.06, 0.3), (-0.17, 0.62), (-0.36, 0.98), (-0.56, 1.06)):
            R.append([tuple(tip + ax * (h + (0.05 * math.sin(math.pi * q / 3) if h < -0.5 else 0.0)) + ray(2 * math.pi * (i + q / 3) / 8) * r) for q in range(4)])
        bm = skin(R, closed=False)
        if sum(b2g(f.normal).dot(ax) for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        thicken(obj_from("Parasol", bm, ["gs_stripe" if i % 2 else "gs_wht"], sharp=80), 0.014)
        tb("ParasolRib", tuple(tip - ax * 0.62), tuple(tip - ax * 0.27 + ray(2 * math.pi * i / 8) * 0.76), 0.014, "gs_steel", 6)
    # the co-op's promise, and the inspector on top of it
    with sub((0.0, 9.35, -3.36), roll=-3.5):
        for (i, (a, b)) in enumerate(((-0.78, -0.27), (-0.255, 0.255), (0.27, 0.78))):
            gs_board("RatSign", -1.5 + 0.04 * i, 1.46 + 0.05 * (i % 2), a, b, 5, i)
        for x in (-1.05, 1.05):
            rb("SignBatten", x - 0.07, x + 0.07, -0.86, 0.72, 0.03, 0.14, 0.0, "gs_wood2")
            for y in (-0.5, 0.48):
                rb("SignStay", x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.1, 0.75, 0.0, "gs_frame")
        text_mesh("SignText", "RAT FREE", 0.52, lambda u, v, w: (-u, 0.24 + v, -0.045 - w), 0.026, "gs_ink", bold=0.04, res=2)
        text_mesh("SignText", "SINCE TUESDAY", 0.27, lambda u, v, w: (-u, -0.5 + v, -0.045 - w), 0.026, "gs_ink", bold=0.03, res=2)
        with scaled((-0.72, 0.77, 0.02), yaw=24, k=0.78):
            gs_rat("gs_rat2", shades=False, tail=-1)


# ---- the head house ------------------------------------------------------------------------------------------
HY, HE, HRY = 15.5, 17.96, 18.87        # floor, eaves, ridge


def gs_sag(x):
    return 0.3 * math.exp(-((x + 1.7) / 2.3) ** 2)


def gs_roofp(s, u, v, w):
    """The head house roof: v meters up the slope from the eave, w off it."""
    L = math.hypot(HRY - HE, 1.64)
    a, b = (HRY - HE) / L, 1.64 / L
    return (u, HE - gs_sag(u) + a * v + b * w, s * (1.64 - b * v + a * w))


def gs_window(x0, x1, y0, y1, place, broken=0, frame="gs_wood2"):
    """A window let into tin: deep frame, sill, muntins, a pane or two left."""
    frame_ring("WinFrame", [(x1, y0), (x1, y1), (x0, y1), (x0, y0)], place, -0.1, 0.085, 0.075, frame, grip=0.06)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    box = lambda a, b, c, e: [(a, c), (b, c), (b, e), (a, e)]
    slab("WinSill", box(x0 - 0.12, x1 + 0.12, y0 - 0.07, y0 + 0.045), place, -0.04, 0.16, frame)
    slab("WinBar", box(xm - 0.025, xm + 0.025, y0 + 0.02, y1 - 0.03), place, -0.03, 0.03, frame)
    slab("WinBar", box(x0 + 0.03, x1 - 0.03, ym - 0.025, ym + 0.025), place, -0.022, 0.022, frame)
    for k, (a, b, c, e) in enumerate(((x0, xm, y0, ym), (xm, x1, y0, ym), (x0, xm, ym, y1), (xm, x1, ym, y1))):
        if k == broken:     # what a stone leaves
            slab("WinPane", [(a + 0.01, c + 0.01), (b - 0.01, c + 0.01), (b - 0.01, c + (e - c) * 0.45), (a + (b - a) * 0.6, c + (e - c) * 0.25), (a + (b - a) * 0.4, c + (e - c) * 0.6), (a + 0.01, c + (e - c) * 0.4)], place, -0.008, 0.008, "gs_glass")
        elif k > broken:
            slab("WinPane", box(a + 0.01, b - 0.01, c + 0.01, e - 0.01), place, -0.008, 0.008, "gs_glass")


def gs_headhouse():
    # what carries it: beams along the bins on short legs, knee braces
    for z in (-1.15, 1.15):
        beam("DeckBeam", (-7.35, 15.2, z), (7.35, 15.2, z), i_poly(0.2, 0.26, 0.035), (0, 0, 1), "gs_red2")
        for cx in GX:
            for dx in (-1.75, 1.75):
                x = cx + dx
                rb("DeckLeg", x - 0.08, x + 0.08, 14.5, 15.13, z - 0.08, z + 0.08, 0.0, "gs_red2")
                rb("LegShoe", x - 0.17, x + 0.17, 14.43, 14.75, z - 0.17, z + 0.17, 0.0, "gs_frame")
                tb("DeckKnee", (x, 14.72, z), (x - math.copysign(0.62, dx), 15.12, z), 0.04, "gs_red2", 8)
    for i in range(15):
        x = -7.1 + i * 14.2 / 14
        rb("Joist", x - 0.06, x + 0.06, 15.31, 15.43, -1.46, 1.46, 0.0, "gs_wood2")
    rb("Deck", -7.4, 7.4, 15.42, HY, -1.5, 1.5, 0.015, "gs_wood")
    # the frame: bents, girts, purlins; they show wherever a sheet is gone
    for x in (-6.75, -4.8, -3.36, -1.9, -0.48, 2.0, 4.6, 7.08):
        e = gs_sag(x)
        for s in (-1, 1):
            rb("Post", x - 0.06, x + 0.06, HY - 0.02, HE - e + 0.02, s * 1.19 - 0.065, s * 1.19 + 0.065, 0.0, "gs_wood")
            strip("Rafter", [gs_roofp(s, x, 0.12, -0.16), gs_roofp(s, x, 1.84, -0.16)], gs_box(0.1, 0.13), "gs_wood")
            strip("Brace", [(x, 17.1 - e, s * 1.16), (x, 17.8 - e, s * 0.55)], gs_box(0.08, 0.08), "gs_wood2")
        rb("Tie", x - 0.05, x + 0.05, 17.72 - e, 17.86 - e, -1.2, 1.2, 0.0, "gs_wood")
    XS = [-6.75 + 14.1 * i / 14 for i in range(15)]
    for s in (-1, 1):
        for y in (15.62, 16.75, 17.75):
            strip("Girt", [(x, y - gs_sag(x) * (y - HY) / (HE - HY), s * 1.222) for x in XS], gs_box(0.084, 0.09), "gs_wood2")
        for v in (0.2, 0.95, 1.72):
            strip("Purlin", [gs_roofp(s, x, v, -0.068) for x in XS], gs_box(0.09, 0.056), "gs_wood2")
    # the belt that fed the bins, still loaded
    rb("Trough", -6.6, 6.7, 15.85, 15.98, -0.42, 0.42, 0.0, "gs_steel")
    for s in (-1, 1):
        rb("TroughSide", -6.6, 6.7, 15.95, 16.22, s * 0.42 - 0.02, s * 0.42 + 0.02, 0.0, "gs_steel")
    for i in range(8):
        x = -6.3 + 1.8 * i
        rb("TroughLeg", x - 0.05, x + 0.05, HY - 0.01, 15.87, -0.38, 0.38, 0.0, "gs_frame")
    loft_rings("BeltGrain", [[(x, 15.97 + h * math.sin(math.pi * q / 8), -0.36 * math.cos(math.pi * q / 8)) for q in range(9)] for (x, h) in [(-5.8 + 0.8 * i, 0.16 + 0.1 * math.sin(i * 1.9)) for i in range(15)]], "gs_grain", sharp=80)
    H = HE - HY
    T = ("gs_tin", "gs_tin", "gs_tin2", "gs_tin", "gs_tin3", "gs_tin", "gs_tin2")
    wall = lambda s: (lambda u, v, w: (u, HY + v * (1 - gs_sag(u) / H), s * (1.3 + w)))
    win = lambda x0, x1, y0, y1: (x0 - 0.02, x1 + 0.02, y0 - 0.04, y1 + 0.035)
    # front (towards the map): a bay stripped by the falling spout, a sheet hanging on by one corner
    gone = {(4, 1), (5, 1), (6, 1), (4, 0), (5, 0)}
    W1 = [(-5.9, -5.1), (0.02, 0.78)]
    clad("Tin", -7.2, 0.96, 15, 3, [0.0, 1.22, H], wall(-1), lambda i, j: None if (i, j) in gone else T[(i * 5 + j * 3) % 7], 3, curl={(6, 0): (-1, 0.75), (3, 1): (1, 0.5), (14, 0): (1, 0.35)}, holes=[win(a, b, 16.35, 17.3) for (a, b) in W1])
    for k, (a, b) in enumerate(W1):
        gs_window(a, b, 16.35, 17.3, lambda u, v, w: (u, v, -1.3 - w), 1 + k)
    gone2 = {(9, 1), (10, 1), (10, 0)}
    W2 = [(-5.4, -4.6), (-3.0, -2.2), (0.2, 1.0), (5.2, 6.0)]
    clad("Tin", -7.2, 0.96, 15, 3, [0.0, 1.22, H], wall(1), lambda i, j: None if (i, j) in gone2 else T[(i * 4 + j * 5 + 2) % 7], 8, curl={(11, 1): (-1, 0.5), (3, 0): (1, 0.4)}, holes=[win(a, b, 16.35, 17.2) for (a, b) in W2])
    for k, (a, b) in enumerate(W2):
        gs_window(a, b, 16.35, 17.2, lambda u, v, w: (u, v, 1.3 + w), k % 3)
    # the east gable: the hoist door, its beam and hook; the west one dies into the tower
    under = lambda p: (HRY - 0.06 - abs(p.z) * (HRY - HE) / 1.64) - p.y
    clad("Tin", -1.3, 0.8667, 3, 3, [0.0, 1.25, H + 0.03, H + 0.95], lambda u, v, w: (7.2 + w, HY + v, u), lambda i, j: T[(i * 3 + j * 4 + 4) % 7], 12, trims=[under], holes=[(-0.5, 0.5, HY - 0.5, 17.37)])
    for z in (-0.54, 0.54):
        rb("HoistJamb", 7.1, 7.3, HY - 0.01, 17.43, z - 0.06, z + 0.06, 0.0, "gs_wood2")
    rb("HoistHead", 7.1, 7.32, 17.33, 17.47, -0.68, 0.68, 0.0, "gs_wood2")
    beam("HoistBeam", (6.0, 17.6, 0.0), (8.5, 17.6, 0.0), i_poly(0.14, 0.2, 0.03), (0, 0, 1), "gs_red2")
    gs_tube("HoistRope", [(8.3, 17.5, 0), (8.31, 16.6, 0.0), (8.28, 15.7, 0.02), (8.3, 15.0, 0)], 0.03, "gs_belly", 8)
    revolve("HoistSheave", [(-0.06, 0.0), (-0.06, 0.16), (-0.03, 0.16), (-0.015, 0.12), (0.015, 0.12), (0.03, 0.16), (0.06, 0.16), (0.06, 0.0)], (8.3, 17.38, 0), "z", "gs_frame", 18)
    gs_tube("HoistHook", smooth_path([(8.3, 15.04, 0), (8.3, 14.88, 0), (8.2, 14.76, 0), (8.28, 14.62, 0), (8.43, 14.66, 0), (8.46, 14.78, 0)], 3), 0.04, "gs_frame", 10, r1=0.022)
    slab("WestWall", [(-1.28, HY), (1.28, HY), (1.28, HE + 0.16), (0, HRY - 0.04), (-1.28, HE + 0.16)], lambda u, v, w: (-7.1 + w, v, u), -0.03, 0.03, "gs_tin2")
    # the roof, and where it let go
    RT = ("gs_roof", "gs_roof2", "gs_roof", "gs_roof", "gs_tin2", "gs_roof", "gs_roof2", "gs_roof")
    L = math.hypot(HRY - HE, 1.64)
    for s in (-1, 1):
        gone = {(4, 1), (5, 1), (5, 0), (11, 0)} if s < 0 else {(6, 1), (7, 1), (12, 1)}
        clad("RoofTin", -6.86, 0.96, 15, 3, [0.0, 0.95, L], lambda u, v, w: gs_roofp(s, u, v, w), lambda i, j: None if (i, j) in gone else RT[(i * 3 + j * 5 + (s > 0)) % 8], 20 + s, curl={(6, 1): (-1, 0.55), (12, 0): (-1, 0.5), (4, 0): (1, 0.4)} if s < 0 else {(5, 1): (1, 0.4)}, level=0.02)
        strip("EaveBoard", [gs_roofp(s, x, 0.07, -0.11) for x in XS + [7.5]], gs_box(0.05, 0.13), "gs_wood2")
        strip("Barge", [gs_roofp(s, 7.53, -0.05, -0.02), gs_roofp(s, 7.53, L - 0.02, -0.02)], gs_box(0.06, 0.2), "gs_wood2")
    ridge = [[(x, HRY - gs_sag(x) + y, z) for (z, y) in ((-0.24, -0.075), (-0.22, -0.03), (0.0, 0.085), (0.22, -0.03), (0.24, -0.075), (0.0, 0.05))] for x in [-6.81 + 0.8 * i for i in range(19)]]
    for (a, b) in ((0, 5), (8, 18)):     # the ridge cap is gone where the sheets are
        loft_rings("Ridge", ridge[a:b + 1], "gs_roof2", sharp=30)
    with sub((4.0, 16.86, -1.52), roll=2.6):       # the sign, one bolt short
        for i in range(3):
            gs_board("Sign", -2.85 + 0.05 * (i == 1), 2.85 - 0.07 * (i == 2), -0.55 + 0.37 * i, -0.19 + 0.37 * i, 15, i)
        for x in (-2.3, 0.0, 2.3):
            rb("SignBatten", x - 0.07, x + 0.07, -0.6, 0.6, 0.03, 0.3, 0.0, "gs_wood2")
        text_mesh("SignText", "MOSTLY GRAIN", 0.58, lambda u, v, w: (-u, v, -0.045 - w), 0.026, "gs_ink", bold=0.04, res=2)


def gs_catwalk():
    """Along the front at deck level; the spout came down through it."""
    for i in range(9):
        x = -4.7 + 1.5 * i
        rb("WalkArm", x - 0.05, x + 0.05, 15.21, 15.345, -2.36, -1.2, 0.0, "gs_red2")
        tb("WalkKnee", (x, 14.75, -1.21), (x, 15.24, -2.2), 0.04, "gs_red2", 8)
        tb("WalkFoot", (x, 14.4, -1.23), (x, 15.28, -1.23), 0.06, "gs_red2", 8)
    rnd = random.Random(3)
    cuts = ((-4.85, -2.4, 0.05, 2.5, 4.95, 7.4), (-2.9, -0.4, 2.35, None, 3.25, 5.4, 7.4), (-1.6, 0.4, 2.35, None, 3.25, 4.9, 7.4))     # the hatch for the ladder; the ends the spout snapped
    for j, (z, X) in enumerate(zip((-1.66, -1.93, -2.2), cuts)):
        for i, (a, b) in enumerate(zip(X, X[1:])):
            if a is not None and b is not None:
                rb("WalkPlank", a + 0.012, b - 0.012, 15.332, 15.41 + rnd.uniform(0, 0.012), z - 0.125, z + 0.125, 0.0, "gs_wood" if (i + j) % 3 else "gs_wood2")
    with sub((-3.6, 14.95, -2.26), yaw=8, roll=-64):      # a plank dangling by one nail
        rb("WalkPlank", -0.9, 0.62, -0.035, 0.035, -0.12, 0.12, 0.0, "gs_wood2")
    zr = -2.33
    for x in (-4.75, -1.75, -0.25, 1.25, 2.35, 3.25, 4.4, 5.85, 7.32):
        lean = 0.35 if x == -1.75 else 0.0
        tb("RailPost", (x, 15.24, zr), (x + lean, 16.42 - lean * 0.2, zr - lean * 0.6), 0.04, "gs_steel", 10)
    for h in (0.62, 1.06):
        for run in ((-0.25, 1.25, 2.35), (3.25, 4.4, 5.85, 7.32)):
            gs_tube("Rail", [(x, 15.35 + h - 0.012 * math.sin(i * 2.1), zr) for i, x in enumerate(run)], 0.036, "gs_steel", 10)
        # the stretch the spout took with it
        gs_tube("Rail", smooth_path([(-0.25, 15.35 + h, zr), (-1.1, 15.34 + h, zr - 0.06), (-1.66, 15.3 + h * 0.94, zr - 0.16), (-2.15, 14.95 + h * 0.8, zr - 0.5), (-2.4, 14.25 + h * 0.75, zr - 0.62)], 3), 0.036, "gs_steel", 10)
        gs_tube("Rail", smooth_path([(-4.75, 15.35 + h, zr), (-4.35, 15.36 + h, zr - 0.05), (-4.0, 15.2 + h, zr - 0.2)], 3), 0.036, "gs_steel", 10)
    tb("Rail", (7.32, 16.41, zr), (7.32, 16.41, -1.3), 0.036, "gs_steel", 10)


def gs_ladder():
    """Up the groove between the middle bin and the split one, in its cage."""
    x, z, w = 2.8, -2.12, 0.25
    for s in (-1, 1):
        gs_tube("LadderRail", smooth_path([(x + s * w, 0.0, z), (x + s * w, 8.0, z), (x + s * w, 16.3, z), (x + s * w, 16.62, z + 0.12), (x + s * w, 16.55, z + 0.4), (x + s * w, 15.4, z + 0.45)], 3), 0.036, "gs_steel", 8)
    for i in range(38):
        if i not in (21, 22, 30):
            tb("Rung", (x - w, 0.5 + 0.4 * i, z), (x + w, 0.5 + 0.4 * i, z), 0.024, "gs_steel", 6)
    for y in (1.2, 3.6, 6.0, 8.4, 10.8, 13.2):
        for s in (-1, 1):
            rb("LadderTie", x + s * w - 0.03, x + s * w + 0.03, y - 0.04, y + 0.04, z, -1.72, 0.0, "gs_frame")
    arc = lambda r, a: (x + r * math.cos(math.radians(a)), z - 0.1 + 1.45 * r * math.sin(math.radians(a)))
    for i in range(10):
        y = 3.0 + 1.22 * i
        strip("CageHoop", [(x - w, y, z)] + [(q[0], y, q[1]) for q in [arc(0.43, a) for a in range(180, 361, 20)]] + [(x + w, y, z)], gs_box(0.022, 0.09), "gs_steel")
    for a in (200, 235, 270, 305, 340):
        q = arc(0.412, a)
        strip("CageBar", [(q[0], 2.95, q[1]), (q[0], 14.0 if a != 305 else 9.2, q[1])], gs_box(0.06, 0.024), "gs_steel", up=(math.cos(math.radians(a)), 0, math.sin(math.radians(a))))


# ---- the leg tower --------------------------------------------------------------------------------------------
def gs_tower():
    X0, X1, XC = -8.9, -7.2, -8.05
    V = [16.6 * j / 8 for j in range(9)]
    T = ("gs_tin", "gs_tin2", "gs_tin", "gs_tin", "gs_tin3", "gs_tin", "gs_tin2", "gs_tin", "gs_tin")
    gone = {"f": {(0, 5), (1, 5), (1, 6), (0, 3)}, "b": {(1, 4), (0, 6)}, "l": {(1, 5), (0, 2)}, "r": set()}
    curl = {"f": {(0, 6): (1, 0.45), (1, 4): (-1, 0.6)}, "b": {(0, 4): (1, 0.5)}, "l": {(0, 5): (1, 0.5)}, "r": {}}
    W = {"f": (X0, 0.85, lambda u, v, w: (u, v, -1.0 - w)), "b": (X0, 0.85, lambda u, v, w: (u, v, 1.0 + w)), "l": (-0.965, 0.965, lambda u, v, w: (X0 - w, v, u)), "r": (-0.965, 0.965, lambda u, v, w: (X1 + w, v, u))}
    door = (-8.55, -7.6, -0.4, 2.14)
    for (q, (key, (u0, sw, pl))) in enumerate(W.items()):
        VV = V if key != "r" else [v for v in V if v > 12]      # below that it stands against the bin
        clad("LegTin", u0, sw, 2, 3, VV, pl, lambda i, j: None if (i, j) in gone[key] else T[(i * 5 + j * 4 + q * 2) % 9], 30 + q, curl=curl[key], holes=[door] if key == "f" else (), level=0.03)
    for x in (X0, X1):
        for z in (-1.0, 1.0):
            sx, sz = (-1 if x == X0 else 1), math.copysign(1, z)
            rb("LegCorner", min(x - sx * 0.09, x + sx * 0.06), max(x - sx * 0.09, x + sx * 0.06), 0.0, 16.55, min(z - sz * 0.09, z + sz * 0.06), max(z - sz * 0.09, z + sz * 0.06), 0.0, "gs_red2")
    # inside: the frame, its rods, the two trunks of the leg and the cups on their belt
    for v in V[1:-1]:
        for z in (-0.92, 0.92):
            rb("LegGirt", X0 + 0.05, X1 - 0.05, v - 0.06, v + 0.06, z - 0.045, z + 0.045, 0.0, "gs_frame")
        for x in (X0 + 0.08, X1 - 0.08):
            rb("LegGirt", x - 0.045, x + 0.045, v - 0.055, v + 0.055, -0.9, 0.9, 0.0, "gs_frame")
    for j in (2, 3, 4, 5, 6):
        a, b = V[j] + 0.1, V[j + 1] - 0.1
        for z in (-0.9, 0.9):
            for (p, q, e) in ((X0 + 0.12, X1 - 0.12, 0.0), (X1 - 0.12, X0 + 0.12, 0.045)):
                tb("LegRod", (p, a, z - math.copysign(e, z)), (q, b, z - math.copysign(e, z)), 0.026, "gs_rebar", 6)
        for (p, q, e) in ((-0.88, 0.88, 0.0), (0.88, -0.88, 0.045)):
            tb("LegRod", (X0 + 0.1 + e, a, p), (X0 + 0.1 + e, b, q), 0.026, "gs_rebar", 6)
    for (x, spans) in ((-8.4, [(0.0, 16.5)]), (-7.72, [(0.0, 10.12), (12.97, 16.5)])):
        for (a, b) in spans:
            rb("Trunk", x - 0.22, x + 0.22, a, b, -0.3, 0.3, 0.012, "gs_tin3")
        for y in (4.3, 6.4, 8.5, 10.1, 13.0, 15.0):
            rb("TrunkFlange", x - 0.27, x + 0.27, y - 0.05, y + 0.05, -0.35, 0.35, 0.0, "gs_frame")
    rb("Belt", -7.74, -7.7, 10.0, 13.1, -0.2, 0.2, 0.0, "gs_belt")
    for i in range(6):
        y = 10.35 + 0.48 * i
        loft_rings("Cup", [[(-7.73 - a, y + b, z) for (a, b) in ((-0.01, 0.0), (0.12, 0.02), (0.24, 0.2), (-0.01, 0.2))] for z in (-0.22, 0.22)], "gs_gold" if i != 2 else "gs_rebar", sharp=30)
    # the door at the foot
    rb("LegDoor", -8.54, -7.62, 0.02, 2.1, -1.02, -0.97, 0.0, "gs_red")
    for (a, b, c, e) in ((-8.66, -8.52, 0.0, 2.12), (-7.64, -7.5, 0.0, 2.12), (-8.66, -7.5, 2.08, 2.24)):
        rb("DoorFrame", a, b, c, e, -1.1, -0.95, 0.0, "gs_frame")
    for y in (0.4, 1.1, 1.75):
        rb("DoorRail", -8.5, -7.66, y - 0.05, y + 0.05, -1.05, -1.0, 0.0, "gs_red2")
    rb("Padlock", -7.84, -7.7, 0.98, 1.14, -1.1, -1.04, 0.0, "gs_gold")
    # the head: wider than the leg, red once, on a bracketed floor
    Z, A0, A1, Y0 = 1.42, -9.25, -6.85, 16.62
    rb("HeadFloor", A0 - 0.1, A1 + 0.04, 16.48, Y0, -Z - 0.1, Z + 0.1, 0.02, "gs_wood2")
    for x in (X0 + 0.05, X1 - 0.05):
        for s in (-1, 1):
            strip("HeadKnee", [(x, 15.85, s * 1.02), (x, 16.5, s * 1.4)], gs_box(0.09, 0.09), "gs_red2", up=(1, 0, 0))
    for s in (-0.9, 0.9):
        strip("HeadKnee", [(X0 - 0.03, 15.95, s), (A0 + 0.04, 16.5, s)], gs_box(0.09, 0.09), "gs_red2", up=(0, 0, 1))
    PK, EV, RX = 20.1, 19.06, 1.5         # ridge, eave, half span of its roof
    RT = ("gs_red", "gs_red2", "gs_red", "gs_red", "gs_tin2", "gs_red2")
    under = lambda p: PK - 0.07 - abs(p.x - XC) * (PK - EV) / RX - p.y
    win = (-8.62, -7.48, 17.31, 18.685)
    for (q, s) in enumerate((-1, 1)):
        clad("HeadTin", A0, 0.8, 3, 3, [0.0, 1.3, 2.6, 3.5], lambda u, v, w: (u, Y0 + v, s * (Z + w)), lambda i, j: RT[(i * 4 + j * 3 + q) % 6], 50 + q, trims=[under], holes=[win], curl={(2, 0): (-1, 0.4)} if s < 0 else {(0, 1): (1, 0.4)}, level=-0.03)
        gs_window(-8.6, -7.5, 17.35, 18.65, lambda u, v, w: (u, v, s * (Z + w)), 2 if s < 0 else 1, frame="gs_cream")
    clad("HeadTin", 0.04 - Z, 2 * (Z - 0.04) / 3, 3, 3, [0.0, 1.3, 2.6], lambda u, v, w: (A0 - w, Y0 + v, u), lambda i, j: None if (i, j) == (2, 1) else RT[(i * 5 + j) % 6], 55, curl={(2, 0): (-1, 0.35)}, level=-0.03)
    clad("HeadTin", 0.04 - Z, 2 * (Z - 0.04) / 3, 3, 3, [0.0, 1.3, 2.6], lambda u, v, w: (A1 + w, Y0 + v, u), lambda i, j: RT[(i * 3 + j * 2 + 1) % 6], 57, level=-0.03)
    for (x, sx) in ((A0, -1), (A1, 1)):
        for s in (-1, 1):
            rb("HeadCorner", min(x - sx * 0.1, x + sx * 0.06), max(x - sx * 0.1, x + sx * 0.06), Y0 - 0.01, EV - 0.03, min(s * (Z - 0.1), s * (Z + 0.06)), max(s * (Z - 0.1), s * (Z + 0.06)), 0.0, "gs_cream")
    for y in (17.2, 17.6, 18.1):    # its studs and girts, behind the hole on the west side
        for x in (A0 + 0.1, A1 - 0.1):
            rb("HeadGirt", x - 0.05, x + 0.05, y, y + 0.1, -Z + 0.08, Z - 0.08, 0.0, "gs_wood2")
    for z in (0.5, 0.95):
        rb("HeadGirt", A0 + 0.06, A0 + 0.17, Y0, EV, z - 0.05, z + 0.05, 0.0, "gs_wood")
    revolve("HeadPulley", [(-0.3, 0.0), (-0.3, 0.6), (0.3, 0.6), (0.3, 0.0)], (XC, 17.75, 0.0), "z", "gs_rebar", 28)       # the drive wheel, seen through the windows
    for z in (-1.1, 1.1):            # the shaft turns in two blocks on a bearer across the girts
        rb("HeadBearer", A0 + 0.1, A1 - 0.1, 17.59, 17.695, z - 0.06, z + 0.06, 0.0, "gs_wood")
        rb("HeadBlock", XC - 0.14, XC + 0.14, 17.68, 17.84, z - 0.07, z + 0.07, 0.02, "gs_red2")
    tb("HeadShaft", (XC, 17.75, -1.25), (XC, 17.75, 1.25), 0.06, "gs_steel", 10)
    L = math.hypot(RX, PK - EV)
    for s in (-1, 1):
        e, nr = Vector((-s * RX / L, (PK - EV) / L, 0)), Vector((s * (PK - EV) / L, RX / L, 0))
        rp = lambda u, v, w: tuple(Vector((XC + s * RX, EV, u)) + e * v + nr * w)
        clad("HeadRoof", -1.72, 0.86, 4, 3, [0.0, L * 0.52, L], rp, lambda i, j: ("gs_roof", "gs_roof2", "gs_tin2", "gs_roof", "gs_roof")[(i * 3 + j * 2 + (s > 0)) % 5], 60 + s, curl={(0, 0): (-1, 0.35)} if s > 0 else None)
        for z in (-1.6, 0.0, 1.6):
            strip("HeadRafter", [rp(z, 0.05, -0.1), rp(z, L - 0.02, -0.1)], gs_box(0.12, 0.1), "gs_wood2")
        for z in (-1.75, 1.75):
            strip("Barge", [rp(z, -0.05, -0.02), rp(z, L - 0.02, -0.02)], gs_box(0.07, 0.2), "gs_cream")
    loft_rings("Ridge", [[(XC + x, PK + y, z) for (x, y) in ((-0.24, -0.1), (-0.22, -0.05), (0.0, 0.085), (0.22, -0.05), (0.24, -0.1), (0.0, 0.05))] for z in (-1.82, 0.0, 1.82)], "gs_roof2", sharp=30)


def gs_vane():
    """The rooster: copper gone green, its comb still red; it points where the wind was."""
    x, y = -8.05, 20.14
    tb("VanePost", (x, y - 0.1, 0), (x, 20.74, 0), 0.034, "gs_frame", 10)
    ball3("VaneBall", (x, y + 0.2, 0), 0.1, "gs_gold", 14, rings=7)
    flat = lambda u, v, w: (u, v, w)
    with sub((x, 0, 0), yaw=38):
        for a in range(4):
            with sub((0, 0, 0), yaw=90 * a):
                tb("VaneArm", (0, 20.43, 0), (0, 20.43, -0.5), 0.02, "gs_frame", 8)
                ball3("VaneKnob", (0, 20.43, -0.5), 0.04, "gs_frame", 8, rings=4)
        for (s, px, pz, r) in (("N", 0, -0.5, 0), ("E", 0.5, 0, 90), ("S", 0, 0.5, 0), ("W", -0.5, 0, 90)):
            with sub((px, 20.56, pz), yaw=r):
                text_mesh("VaneLetter", s, 0.22, lambda u, v, w: (-u, v, 0.035 - w), 0.07, "gs_gold", bold=0.03)
    body = [(-0.1, 0.02), (0.1, 0.02), (0.22, 0.1), (0.3, 0.2), (0.33, 0.33), (0.36, 0.4), (0.33, 0.47), (0.24, 0.5), (0.17, 0.46), (0.13, 0.36), (0.02, 0.3), (-0.12, 0.3), (-0.2, 0.36), (-0.26, 0.48), (-0.36, 0.55), (-0.47, 0.52), (-0.54, 0.42),
            (-0.47, 0.42), (-0.55, 0.3), (-0.46, 0.31), (-0.5, 0.18), (-0.38, 0.22), (-0.28, 0.1)]
    with sub((x, 20.66, 0), yaw=12):
        tb("VaneArrow", (-0.68, 0.0, 0), (0.62, 0.0, 0), 0.026, "gs_frame", 8)
        slab("VaneArrow", [(0.58, -0.12), (0.84, 0.0), (0.58, 0.12)], flat, -0.022, 0.022, "gs_frame")
        slab("VaneArrow", [(-0.82, -0.11), (-0.6, -0.02), (-0.6, 0.02), (-0.82, 0.11), (-0.74, 0.0)], flat, -0.022, 0.022, "gs_frame")
        for (f, t) in ((1.0, 0.035), (0.86, 0.06)):
            slab("Rooster", [(-0.08 + (u + 0.08) * f, 0.28 + (v - 0.28) * f) for (u, v) in body], flat, -t, t, "gs_vane")
        slab("RoosterComb", [(0.16, 0.45), (0.33, 0.45), (0.38, 0.55), (0.31, 0.53), (0.29, 0.6), (0.23, 0.55), (0.19, 0.59), (0.16, 0.52)], flat, -0.028, 0.028, "gs_red")
        slab("RoosterBeak", [(0.33, 0.36), (0.46, 0.38), (0.34, 0.45)], flat, -0.026, 0.026, "gs_gold")
        slab("RoosterWattle", [(0.28, 0.24), (0.34, 0.25), (0.35, 0.37), (0.28, 0.36)], flat, -0.05, 0.05, "gs_red")
        for s in (-1, 1):
            tb("RoosterEye", (0.27, 0.42, s * 0.03), (0.27, 0.42, s * 0.072), 0.026, "gs_black", 10)


# ---- spouts and dust -------------------------------------------------------------------------------------------
def gs_flange(p, d, r):
    p, d = Vector(p), Vector(d).normalized()
    tb("SpoutFlange", tuple(p - d * 0.045), tuple(p + d * 0.045), r, "gs_frame", 18)


def gs_spouts():
    rb("Splitter", -7.72, -6.9, 16.7, 17.2, -1.9, -1.4, 0.04, "gs_tin2")
    a = smooth_path([(-7.2, 16.85, -1.72), (-7.05, 16.45, -1.8), (-6.2, 15.2, -1.95), (-5.9, 14.5, -1.95)], 4)
    rust_on(gs_tube("Spout", a, 0.21, "gs_tin", 14), "gs_tin", 5, 0.1, k=1.8, L=1.0)
    for q in (7, 10):
        gs_flange(a[q - 1], Vector(a[q]) - Vector(a[q - 1]), 0.27)
    # the long one snapped: a stub still bolted on, the rest hanging over the edge of the catwalk
    tin = dict(t=0.025, sides=16, inner="gs_back")
    o = pipe("Spout", smooth_path([(-7.1, 17.02, -1.75), (-6.3, 16.86, -1.82), (-5.35, 16.62, -1.88), (-4.75, 16.3, -1.95)], 3), 0.2, "gs_tin", depth=0.7, **tin)
    rust_on(o, "gs_tin", 7, 0.1, k=1.8, L=1.0)
    gs_flange((-5.9, 16.76, -1.85), (-0.95, 0.22, 0.05), 0.27)
    A, B = Vector((-4.2, 16.75, -2.12)), Vector((-2.75, 13.7, -2.95))
    d = (B - A).normalized()
    o = pipe("Spout", [tuple(A), tuple(A + d * 1.2), tuple(A + d * 2.3), tuple(B)], 0.2, "gs_tin", depth=0.6, start=True, **tin)
    rust_on(o, "gs_tin", 9, 0.02, k=1.8, L=1.0)
    for q in (0.1, 2.4):
        gs_flange(A + d * q, d, 0.27)
    gs_tube("SpoutCable", [(-4.62, 17.84, -1.62), (-4.45, 17.5, -1.9), tuple(A + d * 0.5 + Vector((0.0, 0.19, -0.02)))], 0.022, "gs_frame", 8)
    for (cx, sx, z) in ((GX[0], -0.3, -1.95), (GX[2], -0.4, 1.95), (GX[1], -1.0, 2.0)):       # inlet hoods on the caps
        rb("Inlet", cx + sx - 0.36, cx + sx + 0.36, 14.35, 14.86, z - 0.34, z + 0.34, 0.03, "gs_tin2")
    # behind the house two more are still whole
    for (k, (x1, y0, x0)) in enumerate(((GX[2] - 0.4, 18.35, -7.3), (GX[1] - 1.0, 17.5, -7.3))):
        z = 2.1
        q = [(x0, y0, 1.6), (x0 + 0.4, y0 - 0.12, z), (x0 + (x1 - x0) * 0.5, y0 + (15.6 - y0) * 0.5, z), (x1 - 0.5, 15.5, z), (x1, 14.6, z - 0.12)]
        rust_on(gs_tube("Spout", smooth_path(q, 4), 0.2, "gs_tin", 14), "gs_tin", 11 + k, 0.1, k=1.8, L=1.0)
        gs_flange(Vector(q[2]), Vector(q[2]) - Vector(q[1]), 0.26)
        rb("SpoutBox", x0 - 0.35, x0 + 0.35, y0 - 0.35, y0 + 0.35, 1.4, 1.86, 0.03, "gs_tin2")
        gs_tube("SpoutHanger", [(q[2][0], q[2][1] + 0.1, 1.28), (q[2][0], q[2][1] + 0.1, z)], 0.035, "gs_frame", 8)
    # the truck spout on the west bin: telescoped cones on a cable, hanging crooked
    cx = GX[0]
    hoop("SpoutCollar", [(-3.28, 0.26), (-3.28, 0.46), (-3.0, 0.46), (-3.0, 0.26)], (cx, 9.5, 0), "z", "gs_frame", 24)
    gs_tube("TruckSpout", [(cx, 9.5, -2.95)] + [(cx, 9.05 + 0.45 * math.cos(math.pi * i / 12), -3.47 - 0.45 * math.sin(math.pi * i / 12)) for i in range(7)] + [(cx, 8.8, -3.92)], 0.265, "gs_tin", 18)
    p, v = Vector((cx - 0.03, 8.95, -3.92)), Vector((-0.02, -1, -0.02)).normalized()
    for i in range(6):
        t = v.cross(Vector((0, 0, 1))).normalized()
        s = v.cross(t)
        ring = lambda r, h: [tuple(p + v * h + (t * math.cos(2 * math.pi * k / 16) + s * math.sin(2 * math.pi * k / 16)) * r) for k in range(16)]
        mk = "gs_tin2" if i % 2 else "gs_tin"
        weld(loft_rings("SpoutCone", [ring(*q) for q in ((0.36, 0.0), (0.37, 0.05), (0.3, 0.6), (0.28, 0.6), (0.285, 0.17), (0.34, 0.06), (0.33, 0.0), (0.36, 0.0))], mk, cap=False))
        p = p + v * 0.43
        v = (v + Vector((0.07, 0.0, -0.03 + 0.02 * i))).normalized()
    gs_tube("SpoutCable", [(cx - 0.42, 10.05, -3.0), (cx - 0.46, 9.2, -3.9), (cx - 0.42, 7.6, -3.97), tuple(p + Vector((-0.2, 0.0, 0)))], 0.02, "gs_frame", 8)
    # the dust cyclone on the tower's outer wall
    x, z = -9.97, 0.25
    o = revolve("Cyclone", [(5.1, 0.0), (5.1, 0.17), (5.5, 0.17), (7.4, 0.72), (7.46, 0.76), (7.54, 0.76), (7.56, 0.73), (8.9, 0.73), (8.92, 0.78), (9.0, 0.78), (9.12, 0.6), (9.2, 0.32), (9.2, 0.0)], (x, 0, z), "y", "gs_tin", 28, sharp=35)
    rust_on(o, "gs_tin", 19, 0.04, k=1.7, L=1.0)
    o = gs_tube("DustPipe", [(-8.75, 12.9, z)] + [(x + 0.5 - 0.5 * math.sin(math.pi * i / 12), 12.4 + 0.5 * math.cos(math.pi * i / 12), z) for i in range(7)] + [(x, 11.0, z), (x, 9.1, z)], 0.28, "gs_tin2", 18)
    rust_on(o, "gs_tin2", 23, 0.14, k=1.7, L=1.0)
    for y in (9.6, 11.4):
        tb("DustFlange", (x, y - 0.05, z), (x, y + 0.05, z), 0.35, "gs_frame", 20)
    hoop("DustCollar", [(-9.06, 0.2), (-9.06, 0.4), (-8.9, 0.4), (-8.9, 0.2)], (0, 12.9, z), "x", "gs_frame", 20)
    pipe("DustDrop", [(x, 5.2, z), (x, 3.4, z), (x + 0.05, 2.2, z), (x + 0.2, 1.3, z - 0.1)], 0.13, "gs_belly", t=0.02, depth=0.3, sides=14, inner="gs_back")
    for y in (7.5, 8.6):
        for s in (-1, 1):
            strip("CycloneArm", [(x + 0.35, y, z + s * 0.62), (-8.85, y, z + s * 0.62)], gs_box(0.08, 0.1), "gs_red2")
        tb("CycloneBrace", (x + 0.6, y, z + 0.6), (-8.88, y - 0.75, z + 0.6), 0.035, "gs_red2", 8)
    blot("DustPile", (x + 0.2, 0.0, z - 0.15), 0.46, 0.46, 4, "gs_grain2", 0.3, 0.25, 24)


def gs_foot():
    """Doors, the downspout, what grows."""
    for cx in (GX[0], GX[1]):
        rb("BinDoor", cx - 0.6, cx + 0.6, 0.0, 2.0, -3.2, -2.9, 0.02, "gs_red2")
        for (a, b, c, e) in ((-0.78, -0.58, 0.0, 2.02), (0.58, 0.78, 0.0, 2.02), (-0.78, 0.78, 1.98, 2.2)):
            rb("BinDoorFrame", cx + a, cx + b, c, e, -3.26, -2.85, 0.0, "gs_frame")
        for y in (0.35, 1.0, 1.65):
            rb("BinDoorBar", cx - 0.56, cx + 0.56, y - 0.05, y + 0.05, -3.235, -3.18, 0.0, "gs_hoop")
        tb("BinDoorWheel", (cx + 0.2, 1.0, -3.2), (cx + 0.2, 1.0, -3.3), 0.03, "gs_frame", 8)
        hoop("BinDoorWheel", [(-3.31, 0.15), (-3.31, 0.19), (-3.27, 0.19), (-3.27, 0.15)], (cx + 0.2, 1.0, 0), "z", "gs_frame", 18)
        bx("BinDoorWheel", (cx + 0.2, 1.0, -3.29), (0.17, 0.018, 0.012), "gs_frame")
    x, z = -2.8, -1.98       # the downspout, in the other groove: a length is missing, the rest hangs on
    tin = dict(t=0.02, depth=0.3, sides=12, inner="gs_back")
    for (q, path) in enumerate((smooth_path([(x, 14.3, -1.5), (x, 14.0, z + 0.1), (x, 13.5, z), (x, 11.0, z), (x, 8.9, z)], 3), [(x, 0.5, z), (x, 4.0, z), (x - 0.02, 6.3, z - 0.02), (x - 0.1, 7.4, z - 0.14)])):
        rust_on(pipe("Downspout", path, 0.14, "gs_tin2", **tin), "gs_tin2", 3 + q, 0.06, k=1.5, L=1.0)
    for y in (1.2, 3.4, 5.6, 9.4, 11.4, 13.2):
        rb("SpoutStrap", x - 0.19, x + 0.19, y - 0.06, y + 0.06, z - 0.165, -1.7, 0.0, "gs_frame")
    for (wx, wz, h, sd, n) in ((-3.1, -3.0, 0.75, 1, 6), (3.1, -2.9, 0.8, 2, 6), (9.0, -1.6, 0.7, 3, 6), (-9.4, -1.1, 0.7, 4, 6), (4.7, -3.6, 0.6, 5, 6), (-6.9, -2.75, 0.6, 6, 6), (2.8, 2.5, 0.8, 7, 6), (-2.9, 2.6, 0.7, 8, 6), (7.4, 2.75, 0.7, 9, 6)):
        rnd = random.Random(sd)
        for i in range(n):
            a = 2 * math.pi * (i + rnd.random() * 0.7) / n
            dd, hh = Vector((math.cos(a), 0, math.sin(a))), h * rnd.uniform(0.6, 1.0)
            s, p0 = Vector((-dd.z, 0, dd.x)), Vector((wx, 0, wz)) + dd * rnd.uniform(0.03, 0.16)
            loft_rings("Weeds", [[tuple(p0 + dd * hh * 0.5 * t * t + Vector((0, hh * t, 0)) + q) for q in (s * 0.028 * k, dd * -0.014 * k, s * -0.028 * k)] for (t, k) in ((0.0, 0.9), (0.5, 1.0), (1.0, 0.1))], ("leaf", "gs_moss", "leaf")[i % 3], sharp=80)
    # a birch seeded itself in the gutter between two roofs
    limb3("Sapling", [(2.95, 13.9, -2.1), (3.0, 14.3, -2.75), (3.25, 14.7, -2.95), (3.5, 15.1, -2.98)], 0.06, 0.025, 5, mk="gs_wood2", sides=8, step=0.25)
    foliage("SaplingLeaf", [((3.55, 15.15, -3.0), (0.42, 0.4, 0.38)), ((3.2, 14.75, -3.1), (0.3, 0.26, 0.28))], 9, L=0.26, W=0.18, dens=34, mks=("moss", "leaf", "leaf"), core="moss")


def grain_silo():
    at()
    for part in (gs_bins, gs_hoops, gs_letters, gs_caps, gs_spill, gs_resort, gs_headhouse, gs_catwalk, gs_ladder, gs_tower, gs_vane, gs_spouts, gs_foot):
        part()
    at()
    col_parts([cyl_pts(x, 0.0, 3.2, 0.0, 15.5, 10) for x in GX] + [box_pts(-7.4, 7.4, 15.3, 18.0, -1.5, 1.5) + [(-7.4, 18.95, 0.0), (7.4, 18.95, 0.0)],
               box_pts(-8.9, -7.2, 0.0, 20.6, -1.0, 1.0) + [(-8.05, 21.3, 0.0)], box_pts(-3.3, 3.3, 0.0, 14.0, -1.6, 1.6)])
