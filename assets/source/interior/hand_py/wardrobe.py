# wardrobe: the fire station's crew locker. A red steel cabinet with two doors of diamond mesh over a
# louvered kick panel, one ajar; turnout coats, helmets and boots hang ready behind the mesh, a rolled
# hose lies on top. 1.6 x 2.0 x 0.6 m, front to -z.
# drawn(), hull_case(), garment() and the wear outlines here also serve wardrobe_b and wardrobe_c.
exec(open(ROOT + "assets/source/interior/hand_py/bed.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"wa_red": "red_dk", "wa_in": "steel_dk", "wa_st": "steel", "wa_lt": "steel_lt", "wa_prim": "concrete_dk", "wa_rust": "rust", "wa_let": "wall_cream", "wa_black": "black", "wa_coat": "cardboard", "wa_coat2": "navy",
                     "wa_band": "yellow", "wa_refl": "steel_lt", "wa_col": "trim_brown", "wa_helm": "amber", "wa_helm2": "white", "wa_lea": "maroon", "wa_brass": "brass", "wa_paper": "paper", "wa_hose": "wall_cream", "wa_hose2": "red_dk",
                     "wa_tow": "navy", "wa_tow2": "wall_sky", "wa_card": "wood", "wa_blue": "denim"}))


# ---- tools ------------------------------------------------------------------------------------------
def drawn(base, poly, place, w0, w1, mk, holes=(), shapes=(), b=0.003, back=False, edge=None, sharp=30):
    """A flat panel with its wear and print drawn on: shapes [(key, outline)] are cut into its front exactly
    as given, later ones over earlier ones. Depth w0..w1, front edges eased by b. back: close it behind."""
    vs, es = [], []
    for q in [poly] + list(holes) + [s[1] for s in shapes]:
        k = len(vs)
        vs += [Vector(p) for p in q]
        es += [(k + i, k + (i + 1) % len(q)) for i in range(len(q))]
    co, _e, tri, *_ = mathutils.geometry.delaunay_2d_cdt(vs, es, [], 0, 1e-5)
    keys, T = [mk], []

    def slot(k):
        if k not in keys:
            keys.append(k)
        return keys.index(k)
    for t in tri:
        c = sum((co[i] for i in t), Vector((0, 0))) / 3
        if inside(c, poly) and not any(inside(c, h) for h in holes):
            k = mk
            for (a, o) in shapes:
                if inside(c, o):
                    k = a
            T.append((t, slot(k)))
    cnt = {}
    for (t, k) in T:
        for i in range(3):
            e = (t[i], t[(i + 1) % 3])
            cnt.setdefault(tuple(sorted(e)), []).append((e, t[(i + 2) % 3], k))
    rim, nrm = [], {}
    for L in cnt.values():
        if len(L) == 1:
            ((i, j), c, k) = L[0]
            d = (co[j] - co[i]).normalized()
            n = Vector((d.y, -d.x))
            if n.dot(co[c] - co[i]) > 0:
                n = -n
            rim.append((i, j, k))
            nrm.setdefault(i, []).append(n)
            nrm.setdefault(j, []).append(n)
    bm = bmesh.new()
    F, M, B = {}, {}, {}

    def v_(D, i, w, inn):
        if i not in D:
            p = co[i]
            if inn and i in nrm:
                N = nrm[i]
                p = p - sum(N, Vector((0, 0))) / (1 + max(-0.4, N[0].dot(N[-1]))) * (b if len(N) > 1 else 0)
            D[i] = bm.verts.new(V3(place(p.x, p.y, w)))
        return D[i]
    for (t, k) in T:
        bm.faces.new([v_(F, i, w1, True) for i in t]).material_index = k
        if back:
            bm.faces.new([v_(B, i, w0, False) for i in reversed(t)]).material_index = 0
    for (i, j, k) in rim:
        k = slot(edge) if edge else k
        bm.faces.new((F[j], F[i], v_(M, i, w1 - b, False), v_(M, j, w1 - b, False))).material_index = k
        bm.faces.new((M[j], M[i], v_(B, i, w0, False), v_(B, j, w0, False))).material_index = k
    bm.normal_update()
    want = Vector(V3(place(0, 0, 1))) - Vector(V3(place(0, 0, 0)))
    fs = set(F.values())
    if sum(f.normal.dot(want) * f.calc_area() for f in bm.faces if all(v in fs for v in f.verts)) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    return obj_from(base, bm, keys, sharp=sharp)


def blob(u, v, ru, rv, seed, n=11, rough=0.35):
    """A worn patch's outline."""
    rnd = random.Random(seed)
    return [(u + ru * k * math.cos(a), v + rv * k * math.sin(a)) for (a, k) in [(2 * math.pi * i / n, 1 + rough * rnd.uniform(-1, 1)) for i in range(n)]]


def rust_blob(u, v, ru, rv, seed, n=11, out="stain", mid="wa_prim", core=None):
    """Paint chipped off: a darker border round bare metal (and rust in the middle of it)."""
    a = blob(u, v, ru, rv, seed, n)
    L = [(out, a), (mid, [(u + (x - u) * 0.72, v + (y - v) * 0.72) for (x, y) in a])]
    return L + ([(core, [(u + (x - u) * 0.4, v + (y - v) * 0.4) for (x, y) in a])] if core else [])


def grain(u0, u1, v0, v1, n, seed, mk, wid=0.006, lo=0.2, hi=0.6, skip=None, flat=False):
    """Long thin streaks of wood grain (flat: running along u) that wander a little and end in points."""
    rnd, L = random.Random(seed), []
    for i in range(n):
        a = u0 + (u1 - u0) * (i + rnd.uniform(0.25, 0.75)) / n
        ln = (v1 - v0) * rnd.uniform(lo, hi)
        c = rnd.uniform(v0 + ln / 2, v1 - ln / 2)
        w, ph = wid * rnd.uniform(0.5, 1.0), rnd.uniform(0, 6)
        ts = [-1, -0.6, -0.2, 0.2, 0.6, 1]
        mid = [a + wid * 0.9 * math.sin(t * 2.6 + ph) for t in ts]
        q = [(mid[k] + w * (1 - t * t) ** 0.5, c + t * ln / 2) for k, t in enumerate(ts)] + [(mid[k] - w * (1 - ts[k] ** 2) ** 0.5, c + ts[k] * ln / 2) for k in (4, 3, 2, 1)]
        if skip is None or not any(skip(x, y) for (x, y) in q):
            L.append((mk, [(y, x) for (x, y) in q] if flat else q))
    return L


def bands(base, rings, keys, cap=(True, True), sharp=70):
    """loft_rings with a key for every step between two rings (capped ends take the nearest one)."""
    bm = bmesh.new()
    R = [[bm.verts.new(V3(p)) for p in r] for r in rings]
    ks, n = sorted(set(keys)), len(rings[0])
    for a, b, k in zip(R, R[1:], keys):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i])).material_index = ks.index(k)
    for (on, r, k) in ((cap[0], R[0], keys[0]), (cap[1], R[-1], keys[-1])):
        if on:
            c = bm.verts.new(sum((v.co for v in r), Vector()) / n)
            for i in range(n):
                bm.faces.new((r[i], r[(i + 1) % n], c)).material_index = ks.index(k)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    return obj_from(base, bm, ks, sharp=sharp)


def hull_case(W, y0, y1, zf, zb, t, mk, inn, r=0.012, lip=None, base="Case"):
    """An open-fronted cabinet in one piece: outside, its front edge t wide, the inside."""
    ring = lambda i, z, rr: [(x, y, z) for (x, y) in rrect(-W + i, W - i, y0 + i, y1 - i, rr, 3)]
    return bands(base, [ring(0.004, zb, r), ring(0, zb - 0.004, r), ring(0, zf + 0.004, r), ring(0.004, zf, r), ring(t - 0.003, zf, 0.004), ring(t, zf + 0.004, 0.004), ring(t, zb - 0.014, 0.004)],
                 [mk, mk, mk, lip or mk, lip or mk, inn], sharp=35)


def facing(o, d, mk, k=0.9):
    """Paints the faces that look along d (in the frame the piece was built in)."""
    d = (Vector(V3(d)) - Vector(V3((0, 0, 0)))).normalized()
    o.data.materials.append(mat(mk))
    for f in o.data.polygons:
        if f.normal.dot(d) > k:
            f.material_index = len(o.data.materials) - 1
    return o


def garment(c, yaw, mk, h=0.85, w=0.21, d=0.085, strips=(), seed=1, sleeve=0.55, flare=1.12, collar=None, cuff=None, flap=None, clasps=0, n=20, hook=True, pockets=None, folds=0.014):
    """A coat hanging by its neck at c, its front to -z before yaw. strips: [(drop, half height, key)]
    sewn round body (and sleeves, where they reach)."""
    with sub(c, yaw=yaw):
        S_ = [2 * math.pi * i / n for i in range(n)]
        sg = lambda q, e: math.copysign(abs(q) ** e, q)

        def ring(y, wx, dz, slope=0.0, f=0.0):
            out = []
            for a in S_:
                k = 1 + f * math.sin(a * 5 + seed + y * 4) + 0.5 * f * math.sin(a * 8 + seed * 2)
                x = wx * sg(math.cos(a), 0.8) * k
                out.append((x, y - slope * max(0.0, abs(x) - 0.04), dz * sg(math.sin(a), 0.85) * (1 + f * 3 * math.sin(a * 5 + seed + y * 4)) - 0.012 * min(1.0, -y * 2)))
            return out
        lv = {-0.2: 0, -0.34: 0, -0.5: 0, -0.68: 0, -h: 0}
        for (y, q, _k) in strips:
            lv[-y + q] = lv[-y - q] = 1
        ys = sorted((y for y in lv if y >= -h), reverse=True)
        ys = [y for y in ys if lv[y] or all(abs(y - z) > 0.05 for z in ys if lv[z])]
        prof = lambda y: (w * (0.97 + (flare - 0.97) * ((-y - 0.2) / max(0.01, h - 0.2))), d * (1 + 0.22 * ((-y - 0.2) / max(0.01, h - 0.2))), folds * 5 * max(0.0, min(1.0, (-y - 0.15) / 0.5)))
        key = lambda y: next((k for (a, q, k) in strips if abs(y + a) < q), mk)
        R = [ring(0.0, 0.055, 0.05), ring(-0.004, 0.1, 0.058, 0.36), ring(-0.008, w * 0.8, 0.07, 0.36), ring(-0.03, w, d * 0.86, 0.36)] + [ring(y, prof(y)[0], prof(y)[1], 0.0, prof(y)[2]) for y in ys]
        K = [mk] * 4 + [key((a + b) / 2) for a, b in zip(ys, ys[1:])]
        bands("Coat", R, K)
        for s in (-1, 1):
            x0 = s * (w - 0.035)
            sy = [v for v in (-0.05, -0.12, -0.24, -0.34, -0.44) if v > -sleeve + 0.06] + [-sleeve + 0.035, -sleeve]
            for (y, q, _k) in strips:
                if y < sleeve - 0.05:
                    sy = [v for v in sy if abs(v + y) > q + 0.02] + [-y + q, -y - q]
            sy = sorted(sy, reverse=True)
            RR = []
            for y in sy:
                t = (-y - 0.05) / (sleeve - 0.05)
                cx = x0 + s * (0.05 * math.sin(min(1.0, t * 1.5) * 1.5) + 0.012 * t)
                cz = -0.035 * t * t
                rr = 0.056 - 0.008 * t + 0.0035 * math.sin(t * 17 + seed)
                RR.append([(cx + rr * math.cos(a) * 0.92, y + 0.25 * rr * s * math.cos(a) * -1 * (1 - t), cz + rr * 1.12 * math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(10)]])
            KK = [(cuff if cuff and b <= -sleeve + 1e-6 else key((a + b) / 2)) for a, b in zip(sy, sy[1:])]
            RR.append([((p[0] - cx) * 0.8 + cx, p[1] + 0.006, (p[2] - cz) * 0.8 + cz) for p in RR[-1]])
            bands("CoatSleeve", RR, KK + ["wa_black"])
        if collar:
            cr = lambda y, a, b: [(a * math.cos(q), y + 0.022 * math.sin(q), b * math.sin(q) - 0.004) for q in [2 * math.pi * i / 14 for i in range(14)]]
            bands("CoatCollar", [cr(-0.018, 0.074, 0.062), cr(0.03, 0.084, 0.071), cr(0.036, 0.079, 0.066), cr(0.03, 0.066, 0.056), cr(0.004, 0.056, 0.046)], [collar] * 3 + ["wa_black"])
        front = lambda x, y: -prof(min(y, -0.2))[1] * (0.86 if y > -0.1 else 1.0) * 0.99 - 0.012 * min(1.0, -y * 2)
        if flap:
            yy = [-0.03, -0.12, -0.2, -0.34, -0.5, -0.68, -h + 0.004]
            yy = [y for y in yy if y >= -h + 0.003]
            loft_rings("CoatFlap", [[(x, y, front(x, y) * (0.82 if y > -0.06 else 1.0) - q) for (x, q) in ((-0.03, -0.03), (-0.03, 0.011), (-0.025, 0.015), (0.025, 0.015), (0.03, 0.011), (0.03, -0.03))] for y in yy], flap, sharp=50)
            for i in range(clasps):
                y = -0.14 - i * (h - 0.28) / max(1, clasps - 1)
                z = front(0, y) - 0.015
                rb("CoatClasp", -0.036, 0.036, y - 0.009, y + 0.009, z - 0.007, z + 0.004, 0.0, "wa_lt")
        if pockets:
            for s in (-1, 1):
                z = front(0, -h + 0.17)
                with sub((s * w * 0.56, -h + 0.165, z + 0.012), yaw=s * -14):
                    rb("CoatPocket", -0.062, 0.062, -0.075, 0.062, -0.024, 0.03, 0.0, pockets)
                    rb("CoatPocket", -0.066, 0.066, 0.03, 0.07, -0.031, 0.02, 0.0, pockets)
        if hook:       # the hanger loop
            sweep_tube("CoatLoop", [(0, -0.01, 0.02), (0, 0.045, 0.02), (0, 0.06, 0.028), (0, 0.045, 0.036), (0, -0.01, 0.036)], 0.0045, "wa_black", 4)


def wire_hanger(c, yaw=0.0, roll=0.0, w=0.2, mk="wa_lt", r=0.0028, drop=0.1, sides=4):
    """A wire coat hanger with its hook over a rail at c."""
    with sub(c, yaw=yaw, roll=roll):
        k = [(0.017 * math.cos(a), 0.017 * math.sin(a) - 0.002, 0) for a in [math.radians(q) for q in (200, 150, 100, 50, 0, -45, -80)]]
        sweep_tube("Hanger", k + [(0.0, -0.035, 0), (0, -0.06, 0), (w * 0.5, -0.06 - drop * 0.55, 0), (w - 0.01, -0.06 - drop * 0.97, 0), (w, -0.06 - drop * 1.1, 0), (w - 0.012, -0.06 - drop * 1.2, 0), (-w + 0.012, -0.06 - drop * 1.2, 0), (-w, -0.06 - drop * 1.1, 0), (-w + 0.01, -0.06 - drop * 0.97, 0), (-w * 0.5, -0.06 - drop * 0.55, 0), (-0.004, -0.058, 0)], r, mk, sides)


def fire_helmet(c, yaw, mk, pitch=0.0):
    """A leather-pattern helmet: ribbed dome, a brim long at the back, its front shield standing up."""
    with sub(c, yaw=yaw, pitch=pitch):
        n = 24
        A = [2 * math.pi * i / n for i in range(n)]

        def ring(y, k, out=0.0):
            L = []
            for a in A:
                bk = max(0.0, math.sin(a))
                rib = 1 + (0.035 * abs(math.cos(a * 4)) ** 6 if out == 0 else 0.0)
                o = out * (0.04 + 0.075 * bk ** 2 + 0.012 * max(0.0, -math.sin(a)))
                L.append(((0.1 * k * rib + o) * math.cos(a), y - (0.035 * bk ** 2 * out + 0.012 * abs(math.cos(a)) * out), (0.126 * k * rib + o) * math.sin(a)))
            return L
        bands("Helmet", [ring(0.028, 0.94, 0.0), ring(0.022, 1.0, 0.1), ring(0.016, 1.0, 0.95), ring(0.02, 1.0, 1.0), ring(0.026, 1.0, 0.95), ring(0.036, 1.0, 0.06), ring(0.05, 1.0), ring(0.085, 0.93), ring(0.115, 0.76), ring(0.135, 0.48), ring(0.142, 0.2)],
              ["wa_black", mk, "wa_black", "wa_black", mk, mk, mk, mk, mk, mk], sharp=60)
        P_ = [(0, 0.052, -0.13), (0, 0.095, -0.118), (0, 0.13, -0.075), (0, 0.148, 0.0), (0, 0.13, 0.075), (0, 0.095, 0.112)]
        sweep_tube("HelmetComb", P_, 0.0085, mk, 6)
        pl = lambda u, v, w_: (-u, 0.052 + v * 0.97, -0.137 - w_ + v * 0.12)
        sh = [(0.0, -0.012), (0.03, 0.004), (0.043, 0.03), (0.043, 0.062), (0.05, 0.085), (0.03, 0.084), (0.018, 0.098), (0.0, 0.092), (-0.018, 0.098), (-0.03, 0.084), (-0.05, 0.085), (-0.043, 0.062), (-0.043, 0.03), (-0.03, 0.004)]
        drawn("HelmetShield", sh, pl, -0.003, 0.005, "wa_lea", shapes=[("wa_let", [(-0.03, 0.026), (0.03, 0.026), (0.03, 0.058), (-0.03, 0.058)])], b=0.0015, back=True)
        text_mesh("ShieldText", "4", 0.026, lambda u, v, w_: pl(u, v + 0.042, 0.005 + w_), 0.0065, "wa_black", bold=0.02, res=1)


def hose_roll(c, yaw):
    with sub(c, yaw=yaw):
        P_, T_ = [], 4.6
        m = int(T_ * 14)
        for i in range(m + 1):
            a = 2 * math.pi * T_ * i / m
            r = 0.045 + 0.0315 * a / (2 * math.pi)
            P_.append((r * math.cos(a), r * math.sin(a), a))
        rings = []
        for (x, z, a) in P_:
            u = (math.cos(a), math.sin(a))
            rings.append([(x + u[0] * q, y, z + u[1] * q) for (q, y) in ((-0.008, 0.0), (0.008, 0.0), (0.0155, 0.018), (0.0155, 0.05), (0.008, 0.068), (-0.008, 0.068), (-0.0155, 0.05), (-0.0155, 0.018))])
        bands("Hose", rings, ["wa_hose" if (i // 3) % 17 != 5 else "wa_hose2" for i in range(len(rings) - 1)], sharp=80)
        (x, z, a) = P_[-1]
        d = Vector((-math.sin(a), 0, math.cos(a)))
        p = Vector((x, 0.034, z))
        q = lambda k: tuple(p + d * k)
        tb("HoseCoupling", q(-0.015), q(0.03), 0.029, "wa_brass", 14)
        tb("HoseCoupling", q(0.028), q(0.06), 0.033, "wa_brass", 8)
        tb("HoseCoupling", q(0.05), q(0.067), 0.025, "wa_black", 14)


# ---- the locker -------------------------------------------------------------------------------------
def wardrobe():
    at()
    W, Y0, Y1, ZF, ZB = 0.785, 0.075, 1.985, -0.272, 0.29
    o = hull_case(W, Y0, Y1, ZF, ZB, 0.022, "wa_red", "wa_in", r=0.02)
    spot = [((s * W, 0.08, z), r) for (s, z, r) in ((1, -0.25, 0.07), (1, 0.1, 0.05), (-1, -0.27, 0.06), (-1, 0.2, 0.08))] + [((W, 1.985, -0.27), 0.05), ((-W, 1.7, -0.27), 0.035), ((W, 1.1, -0.272), 0.035)]
    for (mk, g, keys) in (("stain", 0.0, ["wa_red"]), ("wa_prim", 0.01, ["stain"])):
        f = lambda p, *_n: max(r * (1 + 0.5 * N3(p, 14, 3)) - (p - Vector(c)).length for (c, r) in spot) - g
        if g == 0.0:
            densify(o, 0.4)
            fine(o, f, 0.034, 0.02)
        paint_rules(o, [(mk, f, keys)])
    for x in (-0.72, 0.72):
        for z in (-0.215, 0.235):
            rb("Foot", x - 0.03, x + 0.03, 0.0, 0.08, z - 0.03, z + 0.03, 0.0, "wa_in")
    for s in (-1, 1):       # ribs pressed into the sides, so they don't rattle
        for z in (-0.12, 0.13):
            loft_rings("SideRib", [[(s * (W + q), yy, zz) for (zz, yy) in rrect(z - 0.022 + i, z + 0.022 - i, 0.24 + i, 1.82 - i, 0.02 - i * 0.7, 2)] for (q, i) in ((-0.002, 0.0), (0.004, 0.004), (0.0075, 0.011))], "wa_red", sharp=60)
    rb("Divider", -0.007, 0.007, 0.09, 1.97, -0.25, 0.28, 0.0, "wa_in")
    for s in (-1, 1):
        rb("Shelf", min(s * 0.005, s * 0.766), max(s * 0.005, s * 0.766), 1.5, 1.512, -0.22, 0.279, 0.0, "wa_st")
        rb("ShelfLip", min(s * 0.005, s * 0.766), max(s * 0.005, s * 0.766), 1.486, 1.512, -0.232, -0.2195, 0.003, "wa_st")
        for x in (s * 0.385,):
            sweep_tube("CoatHook", [(x, 1.445, 0.278), (x, 1.435, 0.24), (x, 1.42, 0.205), (x, 1.43, 0.185), (x, 1.455, 0.18)], 0.006, "wa_lt", 6)
    # --- what they hold
    garment((0.385, 1.4, 0.16), 4, "wa_coat", h=0.86, w=0.215, strips=((0.31, 0.028, "wa_band"), (0.76, 0.03, "wa_band")), seed=2, collar="wa_col", cuff="wa_black", flap="wa_coat", clasps=4, pockets="wa_coat")
    garment((-0.375, 1.4, 0.16), -7, "wa_coat2", h=0.82, w=0.21, strips=((0.31, 0.028, "wa_band"), (0.72, 0.03, "wa_band")), seed=5, collar="wa_lea", cuff="wa_band", flap="wa_coat2", clasps=4, pockets="wa_coat2")
    fire_helmet((0.47, 1.499, 0.02), 12, "wa_helm")
    fire_helmet((-0.36, 1.499, 0.03), -14, "wa_helm2")
    for (k, mk) in enumerate(("wa_tow", "wa_tow2", "wa_tow")):       # folded station shirts
        loft_rings("Shirt", [[(0.17 + x * q, y - 0.1, 0.03 + z * q) for (x, z) in rrect(-0.095, 0.095, -0.13, 0.13, 0.02, 1)] for (y, q) in ((1.611 + k * 0.034, 0.93), (1.619 + k * 0.034, 1.0), (1.64 + k * 0.034, 1.0), (1.648 + k * 0.034, 0.92))], mk, sharp=70)
    rubber_boot((0.2, 0.097, -0.05), -8)
    rubber_boot((-0.22, 0.097, -0.05), 14)
    # --- the doors
    HX, ZD, DW = 0.772, -0.2745, 0.764
    V0, V1 = 0.1, 1.96
    win = rrect(0.095, 0.668, 0.66, 1.715, 0.03, 4)

    def door(s, yaw, seed):
        with sub((s * HX, 0.0, ZD), yaw=yaw):
            pl = lambda u, v, w: (-s * u, v, -w)
            rnd = random.Random(seed)
            sh = []
            for k in range(5):
                sh += rust_blob(rnd.uniform(0.1, 0.7), V0 + rnd.uniform(0.0, 0.02), rnd.uniform(0.03, 0.08), rnd.uniform(0.012, 0.03), seed + k, core="wa_rust" if k % 2 else None)
            sh += rust_blob(DW - 0.005, 1.06, 0.022, 0.07, seed + 9) + rust_blob(DW - 0.01, 1.9, 0.03, 0.04, seed + 10) + rust_blob(0.005, rnd.uniform(0.6, 0.9), 0.018, 0.06, seed + 11) + rust_blob(0.38, 0.655, 0.07, 0.014, seed + 12)
            drawn("Door", rrect(0.0, DW, V0, V1, 0.012, 3), pl, -0.001, 0.022, "wa_red", holes=[win], shapes=sh, b=0.004, back=True)
            frame_ring("DoorBead", win, pl, 0.0, 0.0285, 0.011, "wa_red", grip=0.012)
            # expanded-metal mesh, its two sets of wires one over the other
            (a0, a1, b0, b1), th = (0.1, 0.663, 0.665, 1.71), math.radians(58)
            for q in (-1, 1):
                t = math.tan(th) * q
                c = b0 - max(t * a0, t * a1) + 0.03
                while c < b1 - min(t * a0, t * a1):
                    P2 = []
                    for u in (a0, a1):
                        v = t * u + c
                        v_ = min(max(v, b0), b1)
                        P2.append(((v_ - c) / t, v_))
                    if abs(P2[0][1] - P2[1][1]) > 0.03:
                        tb("MeshWire", pl(P2[0][0], P2[0][1], 0.0095 + q * 0.0021), pl(P2[1][0], P2[1][1], 0.0095 + q * 0.0021), 0.0031, "wa_lt", 3)
                    c += 0.078
            for i in range(7):       # hooded louvers, dark underneath
                v = 0.2 + i * 0.046
                o = loft_rings("Louver", [[pl(u, v + y * k, w if w < 0.022 else 0.022 + (w - 0.022) * k) for (y, w) in ((0.0, 0.02), (0.0, 0.037), (0.006, 0.0375), (0.033, 0.02))] for (u, k) in ((0.17, 0.35), (0.185, 1.0), (DW - 0.185, 1.0), (DW - 0.17, 0.35))], "wa_red", sharp=35)
                facing(o, (0, -1, 0), "wa_black")
            for v in (0.3, 1.02, 1.76):
                tb("DoorHinge", pl(-0.004, v - 0.04, 0.017), pl(-0.004, v + 0.04, 0.017), 0.0105, "wa_in", 8)
            # the handle
            hu = DW - 0.046
            rb("HandlePlate", min(-s * (hu - 0.02), -s * (hu + 0.02)), max(-s * (hu - 0.02), -s * (hu + 0.02)), 1.06, 1.24, -0.029, -0.02, 0.0, "wa_lt")
            sweep_tube("Handle", smooth_path([pl(hu, 1.09, 0.024), pl(hu, 1.1, 0.044), pl(hu, 1.15, 0.05), pl(hu, 1.2, 0.044), pl(hu, 1.21, 0.024)], 3), 0.0085, "wa_lt", 5)
            # lettering, the card in its holder
            rd = 1 if s > 0 else -1
            mid = DW / 2
            tx = lambda du, dv: (lambda u, v, w: pl(mid + rd * (u + du), v + dv, 0.0215 + w))
            text_mesh("DoorText", "ENGINE 4" if s > 0 else "LADDER 2", 0.105, tx(0, 1.832), 0.0066, "wa_let", bold=0.015, res=2)
            frame_ring("CardFrame", rrect(mid - 0.1, mid + 0.1, 0.555, 0.625, 0.004, 1), pl, 0.011, 0.037, 0.007, "wa_lt", grip=0.004)
            slab("Card", rrect(mid - 0.098, mid + 0.098, 0.557, 0.623, 0.003, 1), pl, 0.018, 0.0295, "wa_paper")
            text_mesh("CardText", "HOLLIS" if s > 0 else "RUIZ", 0.036, lambda u, v, w: pl(mid + rd * u, 0.589 + v, 0.029 + w), 0.0066, "wa_black", bold=0.015, res=1)
    door(1, 0, 3)
    door(-1, 10.5, 7)
    # --- on top
    hose_roll((0.36, 1.9845, 0.02), 130)
    with sub((-0.4, 1.9845, 0.03), yaw=9):       # a box of lost gloves, its flaps open
        for (a, b, c, d) in ((-0.2, -0.194, -0.14, 0.14), (0.194, 0.2, -0.14, 0.14), (-0.194, 0.194, -0.14, -0.134), (-0.194, 0.194, 0.134, 0.14)):
            rb("CardBox", a, b, 0.0, 0.17, c, d, 0.0, "wa_card")
        rb("CardBoxFill", -0.191, 0.191, 0.007, 0.1, -0.131, 0.131, 0.0, "wa_col")
        for (c, yaw, hw, ln, tip) in (((0.0, 0.168, -0.137), 0, 0.196, 0.12, -38), ((0.0, 0.168, 0.137), 180, 0.196, 0.12, 30), ((0.197, 0.168, 0.0), -90, 0.136, 0.11, 62), ((-0.197, 0.168, 0.0), 90, 0.136, 0.11, 20)):
            with sub(c, yaw=yaw):
                with sub((0, 0, 0), pitch=-tip):
                    rb("CardFlap", -hw, hw, -0.003, 0.003, -ln, 0.004, 0.0, "wa_card")
        for (x, z, r, mk) in ((-0.08, 0.02, 0.06, "wa_lea"), (0.05, -0.04, 0.065, "wa_coat"), (0.12, 0.05, 0.05, "wa_tow"), (-0.02, 0.07, 0.05, "wa_helm")):
            ball3("Glove", (x, 0.1 + r * 0.5, z), r, mk, 9, 0.9, rings=5)
        text_mesh("BoxText", "LOST GLOVES", 0.042, lambda u, v, w: (-u, 0.075 + v, -0.14 - w), 0.0066, "wa_black", bold=0.015, res=1)
    colbox(0, -0.8, 0.8, 0.0, 2.0, -0.3, 0.3)
