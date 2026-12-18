# fallen_overpass: the highway into town, as far as it goes. One span still stands on its hammerhead pier,
# the next one hangs off it with its far end on the ground, the third is rubble round a cracked pier that
# kept its piece of road and one traffic cone. A taxi stopped just past the joint. Somebody camps in the hole
# in the parapet and rents out the view. Seen from inside the map (its -z side), over the wall, so the signs,
# the broken edge and the camp are up on the deck and big. Rim landmark: same collision as the old model.
COLORS.update(roles({"fo_c": "concrete_dk", "fo_wet": "steel_dk", "fo_lt": "stone_dk", "fo_fr": "stone_dk", "fo_dk": "gunmetal", "fo_ink": "black",
                     "fo_asp": "gunmetal", "fo_asp2": "trim_charcoal", "fo_crk": "black", "fo_line": "amber", "fo_edge": "stone_dk", "fo_rb": "rust", "fo_rb2": "wood_dk",
                     "fo_st": "steel", "fo_std": "steel_dk", "fo_gm": "gunmetal", "fo_soil": "soil", "fo_dirt": "dirt", "fo_moss": "moss", "fo_gr": "green_deep", "fo_or": "orange",
                     "fo_wh": "paper", "fo_yel": "amber", "fo_red": "red_dk", "fo_pk": "pink", "fo_sky": "sky", "fo_bl": "denim", "fo_wd": "wood", "fo_wd2": "wood_dk",
                     "fo_tent": "caramel", "fo_tent2": "wood", "fo_lens": "glass_paint", "fo_rope": "wall_cream", "leaf_dk": "green_dk", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss",
                     "ft_p": "amber", "ft_p2": "brass", "ft_gl": "trim_charcoal", "ft_gl2": "glass_paint", "ft_in": "black", "ft_ch": "steel", "ft_rub": "rubber", "ft_wh": "paper"}))
FW = 4.2
FANG = math.degrees(math.asin((8.0 - 1.1) / 11.2))      # how steep the dropped span lies


def FN(a, b, s=0):
    return N3((a, b, s * 1.7), 1.0, s)


# ---- tools --------------------------------------------------------------------------------------------
def fo_walk(poly, du):
    """A closed outline with points at most du apart, corners kept."""
    out = []
    for i, p in enumerate(poly):
        a, b = Vector(p), Vector(poly[(i + 1) % len(poly)])
        n = max(1, math.ceil((b - a).length / du - 1e-6))
        out += [tuple(a.lerp(b, j / n)) for j in range(n)]
    ar = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
    return out if ar > 0 else out[::-1]


def fo_solid(base, poly, place, w0, w1, mk, seed=0, brk=(0, 0), amp=0.12, L=1.2, du=0.4, grid=0.2, frac="fo_fr", grooves=(), gin=0.022, sharp=38):
    """A cast piece: the outline poly (u, v) run from w0 to w1 (numbers, or functions of u, v). A broken
    end is a rough fractured face of its own paint; grooves are cast joints running round it."""
    P_ = fo_walk(poly, du)
    f = [w if callable(w) else (lambda u, v, w=w: w) for w in (w0, w1)]
    sg = (1, -1)

    def end(k, u, v, inner=0.0):
        w = f[k](u, v)
        if brk[k]:
            w += sg[k] * amp * (0.5 + 1.1 * FN(u * 2.3, v * 2.6, seed + k) + 0.7 * FN(u * 6.1, v * 6.7, seed + 3 + k)) + sg[k] * inner * amp * FN(u * 11, v * 9, seed + 7)
        return w
    mean = [sum(f[k](u, v) for (u, v) in P_) / len(P_) for k in (0, 1)]
    n = max(1, round((mean[1] - mean[0]) / L))
    st = [(k / n, 0.0) for k in range(n + 1)]
    for g in grooves:
        t, e = (g - mean[0]) / (mean[1] - mean[0]), 1.0 / (mean[1] - mean[0])
        st = [q for q in st if abs(q[0] - t) > 0.07 * e or q[0] in (0.0, 1.0)] + [(t - 0.032 * e, 0.0), (t - 0.018 * e, gin), (t + 0.018 * e, gin), (t + 0.032 * e, 0.0)]
    st.sort()
    In = offset2d(P_, gin)
    bm = bmesh.new()
    R = []
    for (t, i) in st:
        row = []
        for (a, b) in zip(P_, In):
            (u, v) = b if i else a
            row.append(bm.verts.new(V3(place(u, v, end(0, *a) * (1 - t) + end(1, *a) * t))))
        R.append(row)
    m = len(P_)
    for a, b in zip(R, R[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((a[i], a[j], b[j], b[i]))
    us, vs = [p[0] for p in P_], [p[1] for p in P_]
    for k, ring in ((0, R[0]), (1, R[-1])):
        pts = [Vector(p) for p in P_]
        if brk[k]:
            rnd = random.Random(seed + 91 * k)
            nu, nv = max(1, round((max(us) - min(us)) / grid)), max(1, round((max(vs) - min(vs)) / grid))
            for i in range(nu + 1):
                for j in range(nv + 1):
                    q = (min(us) + (max(us) - min(us)) * (i + rnd.uniform(0.2, 0.8)) / (nu + 1), min(vs) + (max(vs) - min(vs)) * (j + rnd.uniform(0.2, 0.8)) / (nv + 1))
                    if sd_poly(q[0], q[1], P_) < -0.035:
                        pts.append(Vector(q))
        co, _, tris, orig, _, _ = geometry.delaunay_2d_cdt(pts, [(i, (i + 1) % m) for i in range(m)], [], 0, 1e-6)
        vx = {}
        for tr in tris:
            c = (sum(co[i][0] for i in tr) / 3, sum(co[i][1] for i in tr) / 3)
            if not inside(c, P_):
                continue
            q = []
            for i in tr:
                if i not in vx:
                    s = next((o for o in orig[i] if o < m), -1)
                    vx[i] = ring[s] if s >= 0 else bm.verts.new(V3(place(co[i][0], co[i][1], end(k, co[i][0], co[i][1], 1.0))))
                q.append(vx[i])
            fc = bm.faces.new(q)
            fc.material_index = 1 if brk[k] else 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk, frac], sharp=sharp)


def fo_age(o, seed, mk="fo_c", wet=0.0, light=0.0, moss=None, L=0.42, joints=(), jx=lambda p: p.x, rust=()):
    """Old concrete: dark runs of water straight down it, paler scoured patches, moss low down, black in
    the cast joints, rust below steel. rust: [(point, length, half width)]."""
    densify(o, L)
    R = []
    if light is not None:
        R.append(("fo_lt", lambda p, n: FN(p.x * 0.55, p.z * 0.55 + p.y * 0.7, seed) + 0.35 * FN(p.x * 2.1, p.y * 2.3 + p.z * 2, seed + 2) - 0.5 + light, [mk]))
    R.append(("fo_wet", lambda p, n: FN(p.x * 3.6 + p.z * 3.1, p.y * 0.3, seed + 5) + 0.4 * FN(p.x * 8 + p.z * 7, p.y * 0.7, seed + 6) - 0.42 + wet - (1.0 if n.y > 0.5 else 0.0), [mk, "fo_lt"]))
    if moss is not None:
        R.append(("fo_moss", lambda p, n: moss + 0.5 * FN(p.x * 1.6, p.z * 1.6, seed + 8) + 0.2 * FN(p.x * 5, p.z * 5 + p.y * 4, seed + 9) - p.y, [mk, "fo_lt", "fo_wet"]))
    if rust:
        def run(p, n):
            v = -1.0
            for (c, ln, w) in rust:
                d = c[1] - p.y
                if -0.03 < d < ln:
                    v = max(v, w * (1 - max(0.0, d) / ln) ** 0.6 - math.hypot(p.x - c[0] - 0.02 * math.sin(p.y * 9 + c[0]), p.z - c[2]))
            return v
        fine(o, lambda p: run(p, None), 0.2, 0.05)
        R.append(("fo_rb", run, [mk, "fo_lt", "fo_wet"]))
    paint_rules(o, R)
    if joints:        # the groove bottoms
        me = o.data
        me.materials.append(mat("fo_dk"))
        for fc in me.polygons:
            if fc.material_index != 1:
                j = min(joints, key=lambda q: abs(q - jx(b2g(fc.center))))
                if max(abs(jx(b2g(me.vertices[i].co)) - j) for i in fc.vertices) < 0.0195:
                    fc.material_index = len(me.materials) - 1
    return o


def fo_bar(p, d, ln, seed, r=0.026, bend=0.5, mk=None, hook=False):
    """A length of rebar sticking out of p along d, bent by the fall."""
    rnd = random.Random(seed)
    p, d = Vector(p), Vector(d).normalized()
    q = Vector((rnd.uniform(-1, 1), rnd.uniform(-1.1, 0.5), rnd.uniform(-1, 1)))
    q = (q - d * q.dot(d)).normalized()
    P_ = [p - d * 0.12, p + d * ln * 0.3, p + d * ln * 0.68 + q * ln * bend * 0.25, p + d * ln * (1 - bend * 0.3) + q * ln * bend * 0.75]
    if hook:
        P_.append(P_[-1] + q * ln * 0.2 - d * ln * 0.22)
    return sweep_tube("Rebar", [tuple(x) for x in (P_ if len(P_) < 5 else smooth_path([tuple(x) for x in P_], 1))], r, mk or ("fo_rb" if seed % 3 else "fo_rb2"), 4)


def fo_wpoly(h=0.36, d=0.085, t=0.016):
    """The W of a highway guardrail, as a thin closed section (out, up)."""
    c = [(0.0, -h / 2), (0.15 * d, -h * 0.46), (d, -h * 0.33), (d, -h * 0.2), (0.1 * d, -h * 0.06), (0.1 * d, h * 0.06), (d, h * 0.2), (d, h * 0.33), (0.15 * d, h * 0.46), (0.0, h / 2)]
    return c + [(a - t, b * (0.985 if abs(b) > h * 0.4 else 1.0)) for (a, b) in reversed(c)]


def fo_rail(base, path, out, seed, k=4, level=0.2):
    """W-beam along path; out: which way its ribs face (a vector, or one for each point)."""
    Q = [Vector(p) for p in smooth_path(path, k)]
    m = len(Q)
    outs = out if isinstance(out, list) else [out, out]
    rings, v = [], Vector((0, 1, 0))
    for i, c in enumerate(Q):
        t = (Q[min(i + 1, m - 1)] - Q[max(i - 1, 0)]).normalized()
        q = i / (m - 1) * (len(outs) - 1)
        a = min(int(q), len(outs) - 2)
        o_ = Vector(outs[a]).lerp(Vector(outs[a + 1]), q - a)
        o_ = (o_ - t * o_.dot(t)).normalized()
        w = t.cross(o_)
        v = -w if w.dot(v) < 0 else w
        rings.append([tuple(c + o_ * a_ + v * b) for (a_, b) in fo_wpoly()])
    o = weld(loft_rings(base, rings, "fo_st", sharp=40))
    rust_on(o, "fo_st", seed, level, k=1.6, L=1.8)
    return o


def fo_post(x, z, y0, y1, yaw=0.0, lean=(0.0, 0.0)):
    with sub((x, y0, z), yaw=yaw, pitch=lean[0], roll=lean[1]):
        beam("RailPost", (0, 0.006, 0), (0, y1 - y0, 0), i_poly(0.12, 0.13, 0.02), (1, 0, 0), "fo_std", v=(0, 0, 1))
        rb("RailFoot", -0.11, 0.11, -0.012, 0.025, -0.095, 0.095, 0.0, "fo_gm")


def fo_chunk(base, c, r, t, seed, top="fo_lt", side="fo_fr", yaw=0.0, tip=0.0, lean=0.0, n=7, sq=1.0, bars=0, step=0.4):
    """A lump of broken deck or wall: a rough outline, t thick, crumbled edges, steel hanging out."""
    P_ = fo_walk(shatter(r, seed, n, sq), step * max(0.7, r) if step < 0.5 else r)
    rnd = random.Random(seed)
    with sub(c, yaw=yaw, pitch=lean, roll=tip):
        R = []
        for (f, y, j) in ((0.9, 0.0, 1.0), (1.0, t * 0.3, 1.0), (0.99, t * 0.74, 1.0), (0.965, t * 0.95, 0.5), (0.93, t, 0.0)):
            R.append([(u * f + 0.07 * r * j * FN(u * 5 + y * 9, v * 5, seed), y, v * f + 0.07 * r * j * FN(u * 5, v * 5 + y * 9, seed + 1)) for (u, v) in P_])
        o = loft_rings(base, R, side, sharp=32)
        _paint_top(o, top)
        for k in range(bars):
            a = 0.4 + k * 0.5 + seed
            d = Vector((math.cos(a), 0.1, math.sin(a) * sq))
            fo_bar(tuple(d * r * 0.6 + Vector((0, t * 0.5, 0))), tuple(d), r * rnd.uniform(0.7, 1.05), seed * 5 + k, 0.022, 0.8)
    return o


def fo_leaves(L, size=0.17, base="Ivy"):
    """Ivy: one folded leaf for each (point, outward normal, hang direction, scale, shade 0..2,
    and where its stalk grows from, if it has one)."""
    by = {}
    for (p, n, d, s, sh, *root) in L:
        bm = by.setdefault(("leaf_dk", "leaf", "leaf_lt")[sh], bmesh.new())
        p, n = Vector(p), Vector(n).normalized()
        d = (Vector(d) - n * Vector(d).dot(n)).normalized()
        d = (d + n * 0.35).normalized()
        u = (n - d * n.dot(d)).normalized()
        q = d.cross(u)
        l, w = size * s, size * s * 0.48
        V = [p, p + d * l * 0.38 + q * w - u * 0.18 * w, p + d * l * 0.42 + u * 0.3 * w, p + d * l * 0.38 - q * w - u * 0.18 * w, p + d * l]
        B = [bm.verts.new(V3(tuple(x))) for x in V]
        F = [bm.faces.new(x) for x in ((B[0], B[1], B[2]), (B[0], B[2], B[3]), (B[1], B[4], B[2]), (B[2], B[4], B[3]))]
        F[0].normal_update()
        if F[0].normal.dot(Vector(V3(tuple(p + u))) - Vector(V3(tuple(p)))) < 0:
            for x in F:
                x.normal_flip()
        if root:
            g = Vector(root[0])
            k = (p - g).cross(n).normalized() * 0.006
            st = by.setdefault("fo_wd2", bmesh.new())      # the stem's own brown
            for tri in ((g + k, g - k, p), (g - k, g + k, p)):
                st.faces.new([st.verts.new(V3(tuple(x))) for x in tri])
    for mk, bm in by.items():
        obj_from(base, bm, [mk], sharp=50)


def fo_vine(tops, n_out, drop, seed, dens=9.0, size=0.2, spread=0.11):
    """Ivy hanging down a face from each of tops, drop long."""
    rnd = random.Random(seed)
    L, N_ = [], Vector(n_out).normalized()
    side = N_.cross(Vector((0, 1, 0))).normalized()
    for i, p in enumerate(tops):
        p = Vector(p)
        ln = drop * rnd.uniform(0.45, 1.1)
        P_ = [p + side * 0.09 * math.sin(j * 1.3 + i) + N_ * 0.004 - Vector((0, ln * j / 5, 0)) for j in range(6)]
        sweep_tube("IvyStem", [tuple(q) for q in P_], 0.013, "fo_wd2", 3, r1=0.008)
        for j in range(int(ln * dens) + 2):
            t = j / (ln * dens + 1)
            g = P_[min(4, int(t * 5))].lerp(P_[min(4, int(t * 5)) + 1], min(1.0, t * 5 - min(4, int(t * 5))))
            q = g + side * rnd.uniform(-1, 1) * spread * (1.3 - 0.7 * t) + N_ * (0.02 + 0.016 * (j % 4) + rnd.uniform(0, 0.02))
            L.append((q, N_ + side * rnd.uniform(-0.6, 0.6) + Vector((0, rnd.uniform(-0.1, 0.5), 0)), Vector((0, -1, 0)) + side * rnd.uniform(-0.9, 0.9), rnd.uniform(0.7, 1.25) * (1 - 0.35 * t), rnd.choice((0, 0, 1, 1, 2)), g))
    fo_leaves(L, size)


def fo_grass(c, n, h, seed, r=0.12):
    """A coarse tuft: wide bent blades that still read from across the map."""
    rnd = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * (i + rnd.random() * 0.8) / n
        d = Vector((math.cos(a), 0, math.sin(a)))
        s = Vector((-d.z, 0, d.x))
        hh, w, out = h * rnd.uniform(0.6, 1.0), h * 0.042, h * rnd.uniform(0.2, 0.6)
        p0 = Vector(c) + d * r * rnd.uniform(0.1, 0.7) - Vector((0, 0.007 * i, 0))      # no two blades end in one plane
        R = []
        for (t, k) in ((-0.05, 0.8), (0.5, 0.95), (1.0, 0.08)):
            q = p0 + d * out * max(t, 0) ** 2 + Vector((0, hh * (t - 0.2 * max(t, 0) ** 3), 0))
            R.append([tuple(q + s * w * k), tuple(q - d * w * 0.45 * k), tuple(q - s * w * k)])
        loft_rings("Weeds", R, ("leaf", "leaf_lt", "moss")[i % 3], sharp=80)


def fo_text(s, size, w, place, depth, mk, bold=0.0):
    """text_mesh, squeezed sideways where it would be wider than w."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.offset = s, bold
    to = bpy.data.objects.new("t", cu)
    S["coll"].objects.link(to)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    X, Y = [v.co.x for v in m.vertices], [v.co.y for v in m.vertices]
    q = min(1.0, w / ((max(X) - min(X)) * size / (max(Y) - min(Y))))
    for d, o in ((bpy.data.objects, to), (bpy.data.curves, cu), (bpy.data.meshes, m)):
        d.remove(o)
    return text_mesh("SignText" if mk != "fo_pk" else "Graffiti", s, size, lambda u, v, t: place(u * q, v, t), depth, mk, bold=bold, res=3 if size > 0.4 else 2)


def fo_sign(w, h, mk, lines, ink="fo_wh", rim="fo_wh", seed=0, backs=(-0.3, 0.3), level=0.0):
    """A highway sign, the middle of its face at the frame's origin, facing -z: sheet, raised border,
    letters, stiffeners behind. lines: (text, height, y, x)."""
    f = lambda u, v, q: (-u, v, -q)
    slab("SignBack", rrect(-w / 2, w / 2, -h / 2, h / 2, 0.14, 5), f, -0.045, -0.005, "fo_st")
    o = slab("SignFace", rrect(-w / 2 + 0.012, w / 2 - 0.012, -h / 2 + 0.012, h / 2 - 0.012, 0.135, 5), f, -0.02, 0.016, mk)
    densify(o, 0.35)
    O_ = Vector(P((0, 0, 0)))
    N_, U_, V_ = (Vector(P(q)) - O_ for q in ((0, 0, -1), (1, 0, 0), (0, 1, 0)))

    def stain(p):
        u, v = (p - O_).dot(U_), (p - O_).dot(V_)
        edge = max(0.0, 1 - min(w / 2 - abs(u), h / 2 - abs(v)) / 0.22)
        return FN(u * 2.4, v * 0.5, seed) + 0.5 * FN(u * 5, v * 3, seed + 2) + 0.35 * edge - 0.52 + level
    paint_rules(o, [("fo_rb", lambda p, n: stain(p) if n.dot(N_) > 0.5 else -1.0, [mk])])
    frame_ring("SignRim", rrect(-w / 2 + 0.07, w / 2 - 0.07, -h / 2 + 0.07, h / 2 - 0.07, 0.1, 5), f, 0.01, 0.034, 0.05, rim, grip=0.0)
    for (s, size, y, x) in lines:
        fo_text(s, size, w - 0.42 - 2 * abs(x), lambda u, v, q: (-(u + x), y + v, -0.0155 - q), 0.022, ink, bold=0.018)
    for y in backs:
        beam("SignRib", (-w / 2 + 0.1, y * h, 0.044), (w / 2 - 0.1, y * h, 0.044), c_poly(0.07, 0.1, 0.014), (0, 0, 1), "fo_std", v=(0, 1, 0))


def fo_holes(L):
    """Bullet holes in a sign: a bright torn ring round a black middle."""
    for (x, y, r) in L:
        revolve("Hole", [(0.0, 0.0), (0.0, r * 1.9), (0.014, r * 1.7), (0.02, r), (0.02, 0.0)], (x, y, 0.0), "z", "fo_st", 12, deform=lambda p, *_a: (p[0], p[1], -0.014 - p[2]))
        tb("HoleDark", (x, y, -0.02), (x, y, -0.0425), r * 0.88, "fo_ink", 10)


# ---- what still stands ---------------------------------------------------------------------------------
def fo_ground():
    """The abutment, its wing walls and fill, the earth bank round them, concrete slope paving."""
    top = 7.72
    o = fo_solid("Fill", [(-4.25, 0.0), (4.25, 0.0), (4.25, 7.66), (-4.25, 7.66)], lambda u, v, w: (w, v, u), -18.42, -15.8, "fo_soil", 3, (1, 0), 0.3, L=3, du=0.9, grid=0.6, frac="fo_soil")
    densify(o, 0.75)
    paint_rules(o, [("fo_dirt", lambda p, n: math.sin(p.y * 2.3 + 0.8 * FN(p.z * 0.8, 1, 4)) - 0.35 + 0.5 * FN(p.z * 2, p.y * 2, 6), ["fo_soil"])])
    rnd = random.Random(31)
    for k in range(13):
        s = rnd.uniform(0.16, 0.38)
        fo_chunk("FillStone", (-18.2, rnd.uniform(0.4, 7.0), rnd.uniform(-3.7, 3.7)), s, s * 0.8, 300 + k, "fo_lt", "fo_c", yaw=rnd.uniform(0, 90), tip=70, n=5, step=0.5)
    for s in (-1, 1):       # wing walls: cast in lifts, broken off at the end
        o = fo_solid("WingWall", [(4.16, 0.0), (4.5, 0.0), (4.5, 2.58), (4.47, 2.6), (4.47, 2.64), (4.5, 2.66), (4.5, 5.18), (4.47, 5.2), (4.47, 5.24), (4.5, 5.26), (4.5, top), (4.16, top)], lambda u, v, w, s=s: (w, v, s * u),
                     lambda u, v: -18.58 + 0.09 * max(0.0, v - 2.0) + 0.35 * (v > 5.2), -15.3, "fo_c", 11 + s, (1, 0), 0.16, L=0.9, du=0.6, grid=0.25)
        fo_age(o, 12 + s, wet=0.08, L=0.9)
        for k in range(7):
            fo_bar((-17.75 + 0.07 * k, 1.0 + k * 0.95, s * 4.33), (-1, 0.1, 0), 0.68, 40 + k + s, 0.024, 0.7)
    # the bridge seat: face wall, back wall, cheeks
    prof = [(-15.95, 0.0), (-15.2, 0.0), (-15.2, 4.3), (-15.17, 4.33), (-15.17, 4.38), (-15.2, 4.41), (-15.2, 6.3), (-15.08, 6.42), (-15.08, 7.0), (-15.6, 7.0), (-15.6, 7.7), (-15.95, 7.7)]
    o = fo_solid("Abutment", prof, lambda u, v, w: (u, v, w), -4.56, 4.56, "fo_c", 5, L=1.0, du=0.8)
    fo_age(o, 21, wet=0.12, L=0.9)
    for s in (-1, 1):
        rb("Cheek", -15.75, -15.06, 6.98, 7.67, *sorted((s * 4.06, s * 4.58)), 0.0, "fo_c")
    for z in GZ:
        rb("Bearing", -15.5, -15.12, 6.98, 7.13, z - 0.24, z + 0.24, 0.02, "fo_gm")
    # the earth bank: worn gullies, falling away to the front and both sides
    NX, NZ = 15, 25

    def H(x, z):
        toe = -11.3 - 0.35 * FN(z * 0.5, 3.0, 5)
        h = min((toe - x) / 3.75 * 6.1, (6.66 - abs(z)) / 2.25 * (4.7 + 0.5 * FN(x * 0.6, z, 7)), 6.0)
        q = max(0.0, min(1.0, h / 0.8))
        return h + q * (0.3 * FN(x * 0.9, z * 1.1, 9) + 0.16 * FN(x * 2.7, z * 2.7, 10) - 0.2 * max(0.0, math.sin(z * 2.1 + x * 0.5)) ** 4)
    bm = bmesh.new()
    G, at_ = {}, {}
    for i in range(NX + 1):
        for j in range(NZ + 1):
            z = -6.68 + 13.36 * j / NZ
            x = -18.58 + 7.5 * i / NX + (0.35 * (0.5 + FN(z * 1.1, 1, 12)) if i == 0 else 0.0)
            at_[i, j] = (x, max(-0.03, H(x, z)), z)
            G[i, j] = bm.verts.new(V3(at_[i, j]))
    for i in range(NX):
        for j in range(NZ):
            f = bm.faces.new((G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]))
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
    foot = [bm.verts.new(V3((at_[0, j][0], -0.031, at_[0, j][2]))) for j in range(NZ + 1)]
    for j in range(NZ):
        if max(at_[0, j][1], at_[0, j + 1][1]) > 0:
            f = bm.faces.new((G[0, j], G[0, j + 1], foot[j + 1], foot[j]))
            f.normal_update()
            if f.normal.x > 0:
                f.normal_flip()
    bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if all(v.co.z < -0.025 for v in fc.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    o = obj_from("Bank", bm, ["fo_soil"], sharp=60)
    densify(o, 0.8)
    paint_rules(o, [("fo_dirt", lambda p, n: FN(p.x * 0.8, p.z * 0.8, 3) + 0.3 * FN(p.x * 3, p.z * 3, 4) - 0.12, ["fo_soil"]),
                    ("fo_moss", lambda p, n: FN(p.x * 0.6 + 4, p.z * 0.7, 8) + 0.4 * FN(p.x * 2.2, p.z * 2.2, 9) + 0.06 * (2.5 - p.y) - 0.08, ["fo_soil", "fo_dirt"])])
    # slope paving under the deck: big cast squares, some slipped, some gone
    a = math.atan2(6.1, 3.75)
    d, nn = Vector((math.cos(a), -math.sin(a), 0)), Vector((math.sin(a), math.cos(a), 0))
    o0, ln = Vector((-15.12, 6.2, 0)), 1.4
    for i in range(5):
        for j in range(6):
            if (i, j) in ((4, 1), (3, 5), (4, 5), (2, 0)):
                continue
            z0 = -3.9 + 1.3 * j
            slip = {(3, 1): 0.22, (4, 2): 0.3, (3, 4): 0.12}.get((i, j), 0.0)
            up = 0.2 + 0.03 * FN(i * 3.3, j * 2.1, 5) + slip * 0.35
            o = slab("Paving", rrect(i * ln + 0.03, (i + 1) * ln - 0.03, z0 + 0.03, z0 + 1.27, 0.03, 1), lambda u, v, w: tuple(o0 + d * (u + slip) + nn * (w + up) + Vector((0, 0, v))), -0.4, 0.0, "fo_c")
            if (i * 5 + j * 3) % 4 == 0:
                fo_age(o, 60 + i * 7 + j, wet=0.1, L=0.7)
    for k in range(17):      # riprap along the toe
        z = -5.9 + 0.75 * k
        s = rnd.uniform(0.26, 0.5)
        fo_chunk("Riprap", (-11.1 + 0.3 * math.sin(k * 2.2) - 0.35 * (abs(z) > 5.2), -0.01, z * 0.98), s, s * rnd.uniform(0.7, 1.0), 400 + k, "fo_lt", "fo_c" if k % 3 else "fo_fr", yaw=k * 40, n=6, step=0.5)


def fo_pier(x, lean, seed, broken=False):
    """A hammerhead pier: one skin from footing to head, cast in lifts; broken: cracked through and
    spalled to its cage."""
    with sub((x, 0.0, 0.0), roll=lean):
        o = fo_solid("PierFoot", rrect(-2.4, 2.4, -1.5, 1.5, 0.1, 2), lambda u, v, w: (v, w, u), 0.0, 0.6, "fo_c", seed, L=0.6, du=0.9)
        fo_age(o, seed + 1, moss=0.2, wet=0.1, L=0.7)
        sect = [(0.5, 0.75, 1.3), (1.1, 0.75, 1.3)]
        for y in (1.9, 3.5, 5.1):
            sect += [(y - 0.03, 0.75, 1.3), (y - 0.015, 0.728, 1.278), (y + 0.015, 0.728, 1.278), (y + 0.03, 0.75, 1.3)] + ([(y + 0.8, 0.75, 1.3)] if y < 5 else [])
        sect += [(5.3, 0.76, 1.45), (5.55, 0.8, 2.0), (5.9, 0.84, 3.0), (6.2, 0.85, 3.72), (6.32, 0.85, 3.88), (6.45, 0.85, 3.9), (6.94, 0.85, 3.9), (7.0, 0.8, 3.85)]
        bm = skin([[(u, y, v) for (u, v) in dense_rrect(-a, a, -b, b, 0.16, 2, 3, 6)] for (y, a, b) in sect], cap0=True, cap1=True)
        Ri, Or = _rot(0, 0, lean), Vector((x, 0, 0))
        back = lambda p: Ri.transposed() @ (p - Or)
        if broken:
            crk = lambda q: q.y - 3.0 - 0.85 * q.z - 0.22 * math.sin(q.z * 5 + q.x * 3) - 0.1 * math.sin(q.z * 13 + 1)
            spall = lambda q: 0.62 - Vector(((q.y - 4.3) / 1.9, (q.z + 1.15) / 1.0, (q.x - 0.5) / 1.1)).length + 0.2 * FN(q.y * 2.3, q.z * 3 + q.x * 2, 5)
            spall2 = lambda q: 0.5 - Vector(((q.y - 1.5) / 0.9, (q.z - 1.1) / 0.9, (q.x + 0.5) / 1.1)).length + 0.2 * FN(q.y * 2.3, q.z * 3 + q.x * 2, 8)
            for L in (0.45, 0.28):
                es = [e for e in bm.edges if e.calc_length() > L and any(max(spall(q), spall2(q), 0.12 - abs(crk(q))) > -0.14 and 0.6 < q.y < 5.6 for q in [back(b2g(v.co)) for v in e.verts])]
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
                bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])

            def hurt(p, n):
                q = back(p)
                if not 0.62 < q.y < 5.5:
                    return p
                dep = 0.2 * min(1.0, max(0.0, spall(q), spall2(q)) / 0.1) * (1 + 0.5 * FN(q.y * 5, q.z * 5 + q.x * 4, 3))
                return p - n * max(dep, 0.11 * max(0.0, 1 - abs(crk(q)) / 0.09))
            move(bm, hurt)
        o = obj_from("Pier", bm, ["fo_c"], sharp=42)
        rs = [(P((0.82, 6.9, z)), 1.3, 0.12) for z in (-2.2, 2.4)] + [(P((-0.82, 6.9, z)), 1.0, 0.1) for z in (-2.6, 1.2)]
        fo_age(o, seed + 2, wet=0.12, moss=1.1, rust=rs, L=0.65)
        if broken:
            every = ["fo_c", "fo_lt", "fo_wet", "fo_moss", "fo_rb"]
            on = lambda q: 0.62 < q.y < 5.5
            fine(o, lambda p: crk(back(p)) if 0.7 < back(p).y < 5.3 else 1.0, 0.16, 0.05)
            paint_rules(o, [("fo_fr", lambda p, n: max(spall(back(p)), spall2(back(p))) + 0.03 if on(back(p)) else -1.0, every),
                            ("fo_ink", lambda p, n: 0.045 - abs(crk(back(p))) if on(back(p)) else -1.0, every + ["fo_fr"])])
            for k in range(5):        # the cage: bent verticals, ties sprung open
                z = -1.22 + 0.2 * k
                sweep_tube("Rebar", smooth_path([(0.7, 3.1, z), (0.74, 3.8, z), (0.82 + 0.05 * (k % 2), 4.35, z - 0.02), (0.75, 4.9, z), (0.69, 5.45, z)], 3), 0.03, "fo_rb", 6)
            for k in range(3):
                u, z = 0.02 + 0.24 * k, -1.24
                sweep_tube("Rebar", smooth_path([(u, 3.2, z), (u, 3.9, z - 0.02), (u + 0.02, 4.4, z - 0.1 - 0.03 * k), (u, 4.9, z - 0.02), (u, 5.4, z + 0.06)], 3), 0.03, "fo_rb", 5)
            for k in range(4):
                y = 3.6 + 0.42 * k
                sweep_tube("RebarTie", smooth_path([(-0.1, y, -1.2), (0.3, y, -1.28), (0.68, y, -1.27), (0.79, y, -1.16), (0.8, y + 0.02, -0.7), (0.78 + 0.12 * (k % 2), y + 0.05, -0.3)], 3), 0.017, "fo_rb2", 6)
        for y in (1.2, 2.7, 4.3):      # tie holes of the formwork
            for s in (-1, 1):
                for u in (-0.42, 0.42):
                    if not broken or (s > 0 and y < 2):
                        tb("TieHole", (u, y, s * 1.25), (u, y, s * 1.315), 0.045, "fo_dk", 8)
        for z in GZ:
            rb("BearingPad", -0.62, 0.62, 6.97, 7.05, z - 0.3, z + 0.3, 0.0, "fo_lt")
            for u in (-0.36, 0.36):
                rb("Bearing", u - 0.17, u + 0.17, 7.03, 7.13, z - 0.21, z + 0.21, 0.0, "fo_gm")


GZ = (-3.3, -1.1, 1.1, 3.3)
F_GIRD = [(-0.28, -0.88), (0.28, -0.88), (0.28, -0.75), (0.11, -0.64), (0.11, -0.44), (0.24, -0.36), (0.24, -0.24), (-0.24, -0.24), (-0.24, -0.36), (-0.11, -0.44), (-0.11, -0.64), (-0.28, -0.75)]
F_SLAB = [(-4.08, -0.27), (4.08, -0.27), (4.08, 0.0), (-4.08, 0.0)]
F_ASP = [(-3.86, -0.08), (3.86, -0.08), (3.86, 0.045), (1.9, 0.06), (0.0, 0.07), (-1.9, 0.06), (-3.86, 0.045)]
F_PAR = [(-4.2, -0.36), (-4.0, -0.36), (-4.0, -0.02), (-3.76, -0.02), (-3.76, 0.1), (-3.85, 0.26), (-3.95, 0.71), (-3.98, 0.745), (-4.16, 0.745), (-4.2, 0.705), (-4.2, 0.02), (-4.17, 0.0), (-4.17, -0.04), (-4.2, -0.06)]


def fo_local():
    """World point -> the current frame."""
    R_, o_ = _XF[0] or (_rot(), Vector((0.0, 0.0, 0.0)))
    Rt = R_.transposed()
    return lambda p: Rt @ (p - o_)


def fo_parapet(s, a, b, seed, brk, joints, slant=(0.0, 0.0), rust=()):
    J = [j for j in joints if a + 0.4 < j < b - 0.4]
    o = fo_solid("Parapet", F_PAR, lambda u, v, w: (w, v, -s * u), lambda u, v: a + slant[0] * (v + 0.3), lambda u, v: b - slant[1] * (v + 0.3), "fo_c", seed, brk, 0.12, L=2.2, du=0.8, grid=0.2, grooves=J)
    loc = fo_local()
    fo_age(o, seed + 1, wet=0.06, light=0.03, joints=J, jx=lambda p: loc(p).x, rust=rust, L=0.7)


def fo_kerb(s, a, b, seed):
    """Where the parapet was knocked out: its torn root along the slab's edge, with its steel."""
    n = max(3, round((b - a) / 0.16))
    R = []
    for i in range(n + 1):
        x = a + (b - a) * i / n
        e = min(1.0, min(i, n - i) / 1.5 + 0.2)
        t = [0.04 + 0.11 * (0.5 + FN(x * 3.1, k * 1.9, seed)) * e + 0.05 * FN(x * 9, k, seed + 1) for k in range(3)]
        R.append([(x, y, -s * z) for (z, y) in ((-4.18, -0.34), (-4.02, -0.34), (-4.02, -0.04), (-3.78, -0.04), (-3.8, 0.06 + t[0] * 0.5), (-3.97, 0.03 + t[1]), (-4.13, 0.02 + t[2]), (-4.18 + 0.05 * abs(FN(x * 4, 2, seed)), 0.0), (-4.18, -0.1))])
    o = weld(loft_rings("KerbRoot", R, "fo_c", sharp=30))
    paint_rules(o, [("fo_fr", lambda p, n: n.y - 0.35, ["fo_c"])])
    for k in range(int((b - a) / 0.42)):
        fo_bar((a + 0.15 + 0.42 * k, 0.06, s * 3.98), (0.2 * math.sin(k * 3), 1, 0.35 * s * math.cos(k * 1.7)), 0.4 + 0.16 * math.sin(k * 2.1), seed + k, 0.02, 0.85)


def fo_span(a, b, seed, brk, e0, e1, gird=(0.0, 0.0), gbrk=(0, 0), skid=None, zs=GZ):
    """One deck: girders with their cross walls, the slab, the road on it with its lines."""
    X = lambda u, v, w: (w, v, u)
    L_ = fo_local()
    up = Vector(P((0, 1, 0))) - Vector(P((0, 0, 0)))
    top = lambda n: 0.0 if n.dot(up) > 0.9 else -9.0
    ga, gb = a + gird[0], b - gird[1]
    for k, z in enumerate(zs):
        g1 = gb - 0.35 * ((k * 2) % 3) * gbrk[1]
        o = fo_solid("Girder", [(z + u, v) for (u, v) in F_GIRD], X, ga, g1, "fo_c", seed + k, gbrk, 0.14, L=3, du=0.6, grid=0.22)
        fo_age(o, seed + 10 + k, wet=0.04, light=None, L=1.2)
        for q, on in enumerate(gbrk):
            for i, (u, v) in enumerate(((-0.16, -0.8), (0.16, -0.8), (0.05, -0.32)) if on else ()):
                fo_bar((g1 - 0.1 if q else ga + 0.2, v, z + u), (1 if q else -1, 0, 0), 0.5 + 0.12 * (i % 3), seed * 3 + k * 7 + i, 0.024, 0.7)
    n = max(1, round((b - a) / 4.6))
    for i in range(n + 1):
        x = ga + 0.45 + (gb - ga - 0.9 - 0.7 * gbrk[1]) * i / n
        for z0, z1 in zip(zs, zs[1:]):
            rb("CrossWall", x - 0.11, x + 0.11, -0.78, -0.25, z0 + 0.06, z1 - 0.06, 0.0, "fo_c")
    z0, z1 = min(zs) - 0.78, max(zs) + 0.78
    o = fo_solid("Slab", [(max(z0, min(z1, u)), v) for (u, v) in F_SLAB], X, e0, e1, "fo_c", seed + 5, brk, 0.16, L=2.4, du=0.6, grid=0.32)
    fo_age(o, seed + 6, light=None, wet=0.05, L=0.9)
    o = fo_solid("Road", [(max(z0 + 0.2, min(z1 - 0.2, u)), v) for (u, v) in F_ASP], X, lambda z, y: e0(z, y) + (0.16 + 0.1 * FN(z * 2, 1, seed) if brk[0] else 0.0), lambda z, y: e1(z, y) - (0.2 + 0.13 * FN(z * 1.7, 3, seed) if brk[1] else 0.0),
                 "fo_asp", seed + 7, brk, 0.1, L=1.6, du=0.45, grid=0.4, frac="fo_asp2")
    densify(o, 0.9)
    dash = lambda p: min(0.075 - abs(L_(p).z), 0.75 - abs((L_(p).x - 0.4) % 2.6 - 1.3))
    edge = lambda p: 0.06 - abs(abs(L_(p).z) - 3.35)
    worn = lambda p: 0.35 * FN(L_(p).x * 4, L_(p).z * 5, 8) - 0.14
    fine(o, dash, 0.3, 0.04)
    fine(o, edge, 0.4, 0.03)
    R = [("fo_asp2", lambda p, n: FN(L_(p).x * 0.5, L_(p).z * 0.9, seed) + 0.3 * FN(L_(p).x * 2, L_(p).z * 2, seed + 1) - 0.14 + top(n), ["fo_asp"]),
         ("fo_line", lambda p, n: min(dash(p), 0.1 - worn(p)) + top(n), ["fo_asp", "fo_asp2"]), ("fo_edge", lambda p, n: min(edge(p), 0.06 - worn(p)) + top(n), ["fo_asp", "fo_asp2"])]
    if skid:
        fine(o, lambda p: skid(L_(p)), 0.2, 0.05)
        R.append(("fo_crk", lambda p, n: skid(L_(p)) + top(n), ["fo_asp", "fo_asp2", "fo_line", "fo_edge"]))
    paint_rules(o, R)


def fo_span_a():
    """The span still up."""
    J = [-17.2 + 2.2 * k for k in range(6)]
    end = lambda z, y: -4.36 - 1.25 * max(0.0, min(1.0, (-1.2 - z) / 2.6)) ** 0.8 - (0.14 * FN(z * 3.0, 1, 3) if z < -1.0 else 0.0)
    skid = lambda p: min(0.1 - min(abs(p.z - 1.95 - 0.02 * (p.x + 4.4) ** 2), abs(p.z - 0.45 - 0.02 * (p.x + 4.4) ** 2)), p.x + 9.6 + 0.6 * math.sin(p.z * 9))
    with sub((0, 8.0, 0)):
        fo_span(-18.6, -4.36, 100, (1, 1), lambda z, y: -18.4 + 0.2 * FN(z * 1.1, 2, 5), end, gird=(3.2, 0.1), skid=skid)
        fo_parapet(-1, -18.5, -10.0, 120, (1, 1), J, (0.0, 0.5), rust=[(P((x, 0.74, -4.2)), 0.7, 0.07) for x in (-11.0, -17.9)])
        fo_parapet(-1, -7.0, -5.5, 124, (1, 1), (), (0.35, 0.3), rust=[(P((-6.25, 0.74, -4.2)), 0.9, 0.09)])
        fo_parapet(1, -18.5, -4.45, 128, (1, 1), J, (0.0, 0.2), rust=[(P((x, 0.74, 4.2)), 0.8, 0.08) for x in (-11.6, -8.0, -15.2)])
        fo_kerb(-1, -10.15, -6.85, 130)
        # the guardrail on its posts; it was torn off with the parapet and curls out over the edge
        O = (0, 0, 1)
        fo_rail("Guardrail", [(-18.45, 1.04, -4.02), (-15.0, 1.04, -4.02), (-12.0, 1.04, -4.02), (-10.6, 1.04, -4.02), (-10.1, 1.06, -4.1), (-9.75, 1.0, -4.38), (-9.55, 0.72, -4.78), (-9.48, 0.25, -5.02), (-9.5, -0.2, -5.0), (-9.62, -0.55, -4.82)],
                [O, O, O, O, (0.3, 0, 1), (0.9, 0.1, 0.8), (1, 0.4, 0.5), (1, 0.2, 0.1), (1, 0, -0.1), (1, -0.2, -0.3)], 141, 2, 0.17)
        fo_rail("Guardrail", [(-6.9, 0.98, -4.03), (-6.2, 1.04, -4.02), (-5.6, 1.03, -4.02), (-5.1, 0.92, -4.12), (-4.7, 0.6, -4.3), (-4.5, 0.15, -4.4)], [O, O, O, O, (0.2, 0.3, 1), (0.3, 0.4, 1)], 142, 2, 0.1)
        fo_rail("Guardrail", [(-18.45, 1.04, 4.02), (-12, 1.04, 4.02), (-9, 1.03, 4.02), (-7, 1.04, 4.02), (-5.0, 1.04, 4.02), (-4.2, 0.98, 4.0), (-3.7, 0.7, 3.95), (-3.4, 0.2, 3.9)], (0, 0, -1), 143, 2, 0.2)
        for x in (-18.1, -16.2, -14.3, -12.4, -10.6, -6.65, -5.85):
            fo_post(x, -4.1, 0.742, 1.2)
        for k in range(8):
            fo_post(-18.1 + 1.85 * k, 4.1, 0.742, 1.2)
        for k in range(10):      # steel out of the torn edge, two layers of it
            z = -3.95 + 0.33 * k
            for y in (-0.07, -0.2):
                fo_bar((end(z, 0) - 0.05, y, z), (1, -0.15 if k % 2 else 0.1, -0.15), 0.75 + 0.3 * math.sin(k * 2.7 + y * 9), 150 + k + int(y * 100), 0.025, 0.75, hook=k % 4 == 1)
        # a lump of the edge still hangs by its steel
        fo_chunk("Hanger", (-4.95, -1.2, -4.62), 0.5, 0.3, 166, "fo_lt", "fo_fr", yaw=20, tip=62, lean=18, n=7)
        for (a_, b_) in (((-5.55, -0.12, -4.0), (-5.0, -0.9, -4.6)), ((-5.45, -0.15, -3.75), (-4.8, -0.95, -4.5)), ((-5.5, -0.2, -3.9), (-4.9, -1.0, -4.75))):
            a_, b_ = Vector(a_), Vector(b_)
            sweep_tube("Rebar", smooth_path([tuple(a_ - Vector((0.3, 0, 0))), tuple(a_), tuple(a_ + Vector((0.22, 0.02, -0.03))), tuple(a_.lerp(b_, 0.5) + Vector((0.2, 0, -0.06))), tuple(b_), tuple(b_ - Vector((0, 0.3, 0)))], 2), 0.024, "fo_rb", 5)
        # the expansion joint: a finger plate, half its teeth bent up
        for (z0, n, up) in ((-0.95, 8, 0.0), (1.45, 8, 1.0)):
            rb("JointPlate", -4.85, -4.42, 0.055, 0.092, z0, z0 + n * 0.29 - 0.02, 0.008, "fo_std")
            for k in range(n):
                z = z0 + 0.06 + 0.29 * k
                h = up * (0.05 + 0.1 * abs(math.sin(k * 1.9)))
                loft_rings("JointTooth", [[(x, y + h * t * t, z + q) for (y, q) in ((0.04, 0), (0.08, 0), (0.08, w), (0.04, w))] for (x, t, w) in ((-4.5, 0.0, 0.15), (-4.3, 0.4, 0.15), (-4.08, 1.0, 0.09))], "fo_st" if k % 3 else "fo_rb", sharp=25)
        for (i, P_) in enumerate(([(-17.5, -2.0), (-15.8, -1.2), (-14.6, -1.7), (-12.9, -0.7), (-11.8, -1.2)], [(-13.5, 3.6), (-13.0, 2.5), (-13.4, 1.5), (-12.6, 0.6)], [(-5.6, -3.0), (-6.6, -2.2), (-7.0, -1.0), (-8.1, -1.5), (-9.4, -1.3), (-11.0, -1.9)], [(-5.0, -1.2), (-5.9, -0.4), (-5.7, 0.6), (-6.7, 1.5)], [(-7.0, -1.1), (-6.3, -0.6), (-6.1, -0.1)], [(-10.5, 3.7), (-9.5, 2.9), (-8.2, 3.2), (-7.4, 2.7)])):
            crack3("RoadCrack", P_, 0.05, 170 + i, "fo_crk", y=0.062, h=0.02, step=0.45, taper=1)
        # drains: a pipe down from the gutter
        for (x, s, d) in ((-10.5, -1, 1.15), (-13.2, 1, 1.0), (-7.6, 1, 1.1)):
            pipe("Drain", smooth_path([(x, -0.2, s * 3.78), (x, -0.6, s * 3.8), (x, -d, s * 3.8)], 3), 0.085, "fo_rb" if x > -9 else "fo_gm", t=0.016, depth=0.1, sides=12)
            hoop("DrainBand", [(-0.04, 0.08), (-0.04, 0.1), (0.04, 0.1), (0.04, 0.08)], (x, -0.56, s * 3.8), "y", "fo_std", 12)
            rb("DrainStay", x - 0.03, x + 0.03, -0.6, -0.54, *sorted((s * 3.35, s * 3.72)), 0.0, "fo_std")


def fo_span_b():
    """The span that dropped: hooked on the pier by its slab, its far end in the rubble."""
    with sub((-4.2, 8.0, 0.0), roll=-FANG):
        end = lambda z, y: 10.75 + 0.55 * FN(z * 0.9, 4, 6) + 0.2 * FN(z * 3, 1, 7)
        fo_span(0.14, 10.8, 200, (1, 1), lambda z, y: 0.2 + 0.1 * FN(z * 2, 2, 9), end, gird=(0.66, 0.3), gbrk=(1, 1), skid=lambda p: min(0.1 - min(abs(p.z - 1.95), abs(p.z - 0.45)), 0.9 - p.x))
        J = [1.3 + 2.2 * k for k in range(5)]
        fo_parapet(-1, 4.5, 10.5, 220, (1, 1), J, (0.7, 0.25))
        fo_parapet(1, 0.25, 10.3, 224, (1, 1), J, (0.15, 0.4))
        fo_kerb(-1, 0.2, 4.75, 226)
        O = (0, 0, 1)
        fo_rail("Guardrail", [(3.6, 1.5, -4.5), (4.3, 1.25, -4.2), (5.0, 1.06, -4.03), (6.5, 1.04, -4.02), (9.0, 1.04, -4.02), (10.2, 1.04, -4.02), (10.9, 1.2, -4.1), (11.2, 1.6, -4.25)], [(0.3, 0, 1), (0.1, 0, 1), O, O, O, O, (0, 0.2, 1), (0, 0.5, 1)], 241, 2, 0.2)
        fo_rail("Guardrail", [(0.5, 1.02, 4.02), (3.0, 1.04, 4.02), (6.0, 1.04, 4.02), (9.0, 1.04, 4.02), (10.2, 1.0, 4.05), (10.8, 0.7, 4.2), (11.0, 0.3, 4.4)], (0, 0, -1), 242, 2, 0.2)
        for x in (5.5, 7.0, 8.6, 10.0):
            fo_post(x, -4.1, 0.742, 1.2)
        for x in (0.8, 2.4, 4.1, 5.8, 7.5, 9.2):
            fo_post(x, 4.1, 0.742, 1.2)
        for k in range(16):
            z = -3.9 + 0.52 * k
            for y in ((-0.07, -0.2) if k % 2 else (-0.13,)):
                fo_bar((end(z, 0) - 0.1, y, z), (1, 0.35 if k % 2 else 0.1, 0.0), 0.7 + 0.22 * math.sin(k * 2.3 + y * 9), 250 + k + int(y * 100), 0.025, 0.6)
        for k in range(8):
            fo_bar((0.25, -0.12, -3.6 + 0.4 * k), (-1, 0.5, 0), 0.5 + 0.1 * (k % 3), 290 + k, 0.024, 0.9)
        for (i, P_) in enumerate(([(0.4, -2.4), (1.6, -2.0), (2.4, -2.8), (3.6, -2.2), (4.6, -2.9)], [(10.3, 1.5), (9.2, 0.8), (8.0, 1.4), (6.9, 0.6), (6.0, 0.9)], [(5.2, 3.7), (5.5, 2.3), (4.9, 1.0), (5.4, -0.4), (5.0, -1.6), (5.4, -3.7)], [(9.2, 0.8), (8.9, -0.6), (9.4, -2.2), (9.1, -3.7)])):
            crack3("RoadCrack", P_, 0.06, 270 + i, "fo_crk", y=0.062, h=0.02, step=0.45, taper=1)
        text_mesh("Graffiti", "SEND RAMPS", 0.5, lambda u, v, w: (7.75 - u, 0.36 + v + 0.02 * math.sin(u * 3), -4.2 - w), 0.02, "fo_pk", bold=0.045)
        for k in range(16):      # crumbs that slid down the road
            r = random.Random(k + 5)
            s = r.uniform(0.09, 0.2)
            fo_chunk("Crumb", (r.uniform(4.9, 10.0), 0.045, r.uniform(-3.4, 3.4)), s, s * 0.7, 280 + k, "fo_lt", "fo_fr", yaw=k * 50, n=5, step=0.5)


def fo_far():
    """The far side: the cracked pier with its crumb of road, the third span in pieces."""
    fo_pier(9.5, -5.0, 31, True)
    with sub((9.5, 0.0, 0.0), roll=-5.0):
        with sub((0.0, 8.0, 0.0)):
            e0 = lambda z, y: -1.15 + 0.5 * FN(z * 0.9, 2, 3) + 0.25 * (z > -1.5)
            e1 = lambda z, y: 1.35 + 0.6 * FN(z * 0.8, 5, 4) - 0.35 * (z < -3)
            fo_span(-1.5, 1.6, 300, (1, 1), e0, e1, gird=(0.1, -0.1), gbrk=(1, 1), zs=(-3.3, -1.1, 1.1))
            fo_parapet(-1, -1.15, 1.0, 320, (1, 1), (), (0.08, 0.4))
            for k in range(11):
                z = -3.9 + 0.5 * k
                for y in (-0.07, -0.2):
                    fo_bar((e1(z, 0) - 0.12, y, z), (1, -0.1, 0.05), 0.8 + 0.3 * math.sin(k * 1.9 + y * 7), 330 + k + int(y * 100), 0.025, 0.8, hook=k % 3 == 0)
                    if k % 2 == 0:
                        fo_bar((e0(z, 0) + 0.12, y, z), (-1, -0.1, 0.05), 0.6 + 0.2 * math.sin(k * 1.3), 360 + k + int(y * 100), 0.025, 0.8)
            fo_post(-0.3, -4.1, 0.742, 1.15, lean=(8, 10))
            fo_cone((0.15, 0.06, -2.5), 12, 1.25)
        text_mesh("Graffiti", "TIMBER", 0.3, lambda u, v, w: (-u, 1.35 + v, -1.3 - w), 0.02, "fo_sky", bold=0.05)
    # the heap: low mounds of crushed concrete, then the pieces that kept their shape
    for (c, r, h, sd) in (((4.6, 0, 0.0), (2.0, 4.6), 0.62, 3), ((9.6, 0, 0.2), (3.0, 3.6), 0.5, 4), ((13.4, 0, 0.5), (2.6, 3.6), 0.35, 5)):
        bm = bmesh.new()
        rings, ns, nr = [], 30, 6
        for q in range(nr):
            f = 1 - q / nr
            row = []
            for t in [2 * math.pi * i / ns for i in range(ns)]:
                g = f * (1 + 0.16 * math.sin(3 * t + sd))
                row.append(bm.verts.new(V3((c[0] + r[0] * g * math.cos(t), h * (1 - f ** 1.7) + 0.2 * h * FN(math.cos(t) * f * 5, math.sin(t) * f * 5 + sd, sd) if q else -0.015, c[2] + r[1] * g * math.sin(t)))))
            rings.append(row)
        tip = bm.verts.new(V3((c[0], h * 1.05, c[2])))
        for i in range(ns):
            j = (i + 1) % ns
            for a, b in zip(rings, rings[1:]):
                bm.faces.new((a[i], a[j], b[j], b[i]))
            bm.faces.new((rings[-1][i], rings[-1][j], tip))
        bm.normal_update()
        for f in bm.faces:
            if f.normal.z < 0:
                f.normal_flip()
        o = obj_from("Heap", bm, ["fo_c"], sharp=30)
        densify(o, 1.1)
        paint_rules(o, [("fo_dirt", lambda p, n: FN(p.x * 1.1, p.z * 1.1, sd) + 0.4 * FN(p.x * 4, p.z * 4, sd) - 0.05, ["fo_c"]), ("fo_fr", lambda p, n: FN(p.x * 2.1, p.z * 2.1, sd + 4) - 0.2, ["fo_c", "fo_dirt"])])
    D = ((5.6, 0.25, -3.1, 1.0, 0.42, 25, 18, -8, 3), (6.1, 0.12, 2.6, 1.15, 0.4, 70, -14, 10, 2), (5.2, 0.5, 0.2, 0.9, 0.45, 10, 24, 5, 2), (7.2, 0.1, -0.6, 0.9, 0.4, 120, 9, -14, 0), (7.0, 0.05, -4.1, 0.8, 0.45, 40, -10, 12, 2), (7.4, 0.2, 4.2, 0.85, 0.4, 12, 13, 8, 0),
         (11.3, 0.05, -3.9, 0.95, 0.5, 80, -12, 6, 3), (12.0, 0.1, 4.3, 0.9, 0.42, 33, 15, -9, 2), (3.2, 0.0, -4.7, 0.6, 0.5, 60, 4, 3, 0), (3.0, 0.0, 4.9, 0.65, 0.45, 15, -4, 3, 1), (15.2, 0.0, -2.9, 0.7, 0.45, 50, 5, 3, 2), (3.9, 0.35, -2.1, 0.6, 0.4, 0, -22, 6, 0), (4.0, 0.35, 1.9, 0.65, 0.4, 90, 12, 16, 0))
    for k, (x, y, z, r, t, yw, tp, ln, b) in enumerate(D):
        fo_chunk("Chunk", (x, y, z), r, t, 420 + k, "fo_asp" if k % 4 == 1 else "fo_lt", "fo_fr" if k % 2 else "fo_c", yw, tp, ln, n=6 + k % 3, sq=0.75, bars=b)
    # a girder off the third span and a slab of its road, lying as they fell
    with sub((12.1, 0.98, -1.7), yaw=-24, roll=4):
        o = fo_solid("Girder", F_GIRD, lambda u, v, w: (w, v, u), -2.2, 2.6, "fo_c", 450, (1, 1), 0.16, L=1.2, du=0.4, grid=0.14)
        fo_age(o, 451, wet=0.1)
        for q in range(6):
            fo_bar((2.4, -0.8 + 0.1 * (q % 3), -0.2 + 0.08 * q), (1, 0.3, 0), 0.7, 455 + q, 0.024, 0.8)
    with sub((13.6, 0.52, 1.0), yaw=14, roll=9):
        s0, s1 = lambda z, y: -2.3 + 0.4 * FN(z * 1.2, 1, 4), lambda z, y: 2.2 + 0.4 * FN(z * 1.1, 3, 5)
        o = fo_solid("Slab", [(-2.9, -0.2), (2.9, -0.2), (2.9, 0.1), (-2.9, 0.1)], lambda u, v, w: (w, v, u), s0, s1, "fo_c", 460, (1, 1), 0.16, L=1.2, du=0.3, grid=0.2)
        fo_age(o, 461)
        fo_solid("Road", [(-2.7, 0.0), (2.7, 0.0), (2.7, 0.16), (-2.7, 0.16)], lambda u, v, w: (w, v, u), lambda z, y: s0(z, y) + 0.3, lambda z, y: s1(z, y) - 0.25, "fo_asp", 462, (1, 1), 0.12, L=0.9, du=0.35, grid=0.25, frac="fo_asp2")
        for k in range(2):
            slab("RoadLine", rrect(-1.3 + 1.9 * k, 1.9 * k, 0.3, 0.45, 0.02, 1), lambda u, v, w: (u, 0.16 + w, v), -0.02, 0.016, "fo_line")
        for k in range(10):
            z = -2.6 + 0.57 * k
            fo_bar((s1(z, 0) - 0.15, -0.02 - 0.1 * (k % 2), z), (1, 0.25, 0), 0.68, 470 + k, 0.025, 0.6)


# ---- what was left on it ---------------------------------------------------------------------------------
def fo_cone(c, yaw=0.0, k=1.0, pitch=0.0):
    with sub(c, yaw=yaw, pitch=pitch):
        rb("ConeFoot", -0.2 * k, 0.2 * k, -0.005, 0.04 * k, -0.2 * k, 0.2 * k, 0.012, "fo_ink")
        pr = [(0.03, 0.0), (0.03, 0.155), (0.26, 0.112), (0.261, 0.12), (0.42, 0.088), (0.421, 0.08), (0.66, 0.032), (0.68, 0.02), (0.68, 0.0)]
        o = revolve("Cone", [(h * k, r * k) for (h, r) in pr], (0, 0, 0), "y", "fo_or", 14)
        L_ = fo_local()
        paint_rules(o, [("fo_wh", lambda p, n: min(L_(p).y - 0.2605 * k, 0.4205 * k - L_(p).y) + 0.001, ["fo_or"])])


def fo_signs():
    # the exit sign, bolted to the outside of the parapet for the road that ran underneath
    with sub((-14.2, 8.46, -4.82), roll=-1.2):
        fo_sign(5.2, 2.6, "fo_gr", (("POOPVILLE", 0.72, 0.72, 0.0), ("1/4 MILE", 0.46, -0.02, 0.0), ("STRAIGHT DOWN", 0.42, -0.74, -0.3)), seed=5, backs=(-0.4, 0.0, 0.4))
        ar = [(-0.07, 0.3), (0.07, 0.3), (0.07, -0.02), (0.2, -0.02), (0.0, -0.3), (-0.2, -0.02), (-0.07, -0.02)]
        slab("SignText", fo_walk(ar, 9), lambda u, v, w: (-2.12 - u, -0.74 + v, -0.0155 - w), 0.0, 0.022, "fo_wh")
        fo_holes(((-1.9, 0.15, 0.04), (-1.65, -0.1, 0.035), (2.1, 0.15, 0.045)))
        with sub((1.45, 1.6, 0.0)):
            fo_sign(1.9, 0.56, "fo_gr", (("EXIT 2 FAST", 0.25, 0.0, 0.0),), seed=8, backs=())
            for x in (-0.6, 0.6):
                rb("TabStrap", x - 0.05, x + 0.05, -0.75, 0.1, 0.04, 0.062, 0.0, "fo_std")
    for x in (-16.2, -14.2, -12.2):      # its brackets, bolted to the parapet and braced off the fascia
        beam("SignArm", (x, 7.2, -4.62), (x, 9.6, -4.62), i_poly(0.14, 0.16, 0.025), (1, 0, 0), "fo_std", v=(0, 0, 1))
        for y in (7.8, 8.55):
            rb("SignStay", x - 0.05, x + 0.05, y - 0.06, y + 0.06, -4.6, -4.19, 0.0, "fo_std")
            rb("SignPlate", x - 0.14, x + 0.14, y - 0.12, y + 0.12, -4.235, -4.13, 0.0, "fo_gm")
        tb("SignBrace", (x, 7.24, -4.56), (x, 7.73, -4.2), 0.035, "fo_std", 8)
        beam("WalkArm", (x, 6.955, -5.62), (x, 6.955, -4.56), c_poly(0.07, 0.1, 0.018), (1, 0, 0), "fo_std", v=(0, 1, 0))
        rb("WalkHang", x - 0.06, x + 0.06, 6.9, 7.3, -4.66, -4.58, 0.0, "fo_std")
    # a walkway below it with its two dead lamps
    for z in (-5.62, -5.36, -5.1, -4.86):
        rb("WalkBar", -16.6, -11.77, 7.0, 7.045, z - 0.018, z + 0.018, 0.0, "fo_std")
    for k in range(17):
        rb("WalkRung", -16.55 + 0.295 * k, -16.52 + 0.295 * k, 7.012, 7.06, -5.645, -4.835, 0.0, "fo_st" if k % 5 else "fo_rb")
    for (x, r) in ((-15.3, 0), (-13.0, 14)):
        with sub((x, 7.06, -5.5), roll=r):
            rb("SignLamp", -0.32, 0.32, -0.01, 0.1, -0.1, 0.1, 0.03, "fo_gm")
            with sub((0, 0.14, 0), pitch=35):
                rb("SignLamp", -0.34, 0.34, -0.07, 0.07, -0.12, 0.1, 0.03, "fo_std")
                rb("SignLampLens", -0.29, 0.29, 0.05, 0.085, -0.085, 0.07, 0.012, "fo_lens")
    # the gantry: skewed across the deck, its truss kinked, one sign down to its last bolt
    A, B = Vector((-17.35, 0, -4.07)), Vector((-11.6, 0, 4.07))
    ln = (B - A).length
    yw = -math.degrees(math.atan2(B.z - A.z, B.x - A.x))
    for (q, y1) in ((A, 12.66), (B, 12.5)):
        o = revolve("GantryPost", [(8.72, 0.0), (8.72, 0.17), (10.6, 0.165), (y1, 0.16), (y1 + 0.04, 0.12), (y1 + 0.05, 0.0)], (q.x, 0, q.z), "y", "fo_st", 14)
        rust_on(o, "fo_st", 7 + q.x, 0.18, k=1.5, L=0.8)
        tb("GantryFoot", (q.x, 8.735, q.z), (q.x, 8.79, q.z), 0.27, "fo_std", 16)
        for k in range(6):
            t = math.radians(60 * k + 15)
            tb("GantryBolt", (q.x + 0.22 * math.cos(t), 8.78, q.z + 0.22 * math.sin(t)), (q.x + 0.22 * math.cos(t), 8.825, q.z + 0.22 * math.sin(t)), 0.028, "fo_rb", 6)
            if k % 2:
                with sub((q.x, 8.79, q.z), yaw=-60 * k + 20):
                    slab("GantryFin", [(0.13, -0.01), (0.25, -0.01), (0.15, 0.3), (0.13, 0.3)], lambda u, v, w: (u, v, w), -0.012, 0.012, "fo_std")
    with sub((A.x, 11.45, A.z), yaw=yw):
        kink = lambda u: -0.34 * max(0.0, 1 - abs(u - 6.2) / (6.2 if u < 6.2 else ln - 6.2))
        T = lambda u, v, w: (u, v + kink(u), w)
        D_, N_ = 0.34, 11
        for (v, w) in ((0, -D_), (0, D_), (0.8, -D_), (0.8, D_)):
            o = sweep_tube("Chord", [T(ln * i / N_, v, w) for i in range(N_ + 1)], 0.062, "fo_st", 8)
            rust_on(o, "fo_st", 12 + v + w, 0.2, k=1.5, L=0.7)
        for i in range(N_):
            u0, u1 = ln * i / N_, ln * (i + 1) / N_
            up = i % 2
            for w in (-D_, D_):
                tb("Lace", T(u0, 0.8 * up, w), T(u1, 0.8 * (1 - up), w), 0.034, "fo_std", 6)
                if i:
                    tb("Strut", T(u0, 0, w), T(u0, 0.8, w), 0.028, "fo_std", 6)
            for v in (0, 0.8):
                tb("Lace", T(u0, v, D_ * (1 if up else -1)), T(u1, v, D_ * (-1 if up else 1)), 0.026, "fo_std", 6)
        for u in (0.0, ln):      # collars round the posts
            for v in (0.0, 0.8):
                rb("Collar", u - 0.21, u + 0.21, v - 0.075, v + 0.075, -D_ - 0.09, D_ + 0.09, 0.02, "fo_std")
        with sub((2.75, 0.5 + kink(2.75), -D_ - 0.22), roll=2):
            fo_sign(3.5, 2.06, "fo_or", (("BRIDGE OUT", 0.5, 0.42, 0.0), ("(SORRY)", 0.5, -0.42, 0.0)), ink="fo_ink", rim="fo_ink", seed=21, backs=(-0.4, -0.22, 0.17, 0.4), level=-0.06)
            fo_holes(((1.35, -0.6, 0.045), (1.1, -0.72, 0.035)))
        for u in (1.6, 3.9):
            rb("SignHanger", u - 0.06, u + 0.06, -0.3 + kink(u), 1.36 + kink(u), -D_ - 0.13, -D_ - 0.055, 0.0, "fo_std")
        with sub((7.35, 0.22 + kink(7.35), -D_ - 0.22), roll=-11):
            fo_sign(4.1, 1.8, "fo_gr", (("SOOTY SHORES", 0.46, 0.42, 0.0), ("USE OTHER BRIDGE", 0.32, -0.16, 0.0)), seed=33, backs=(-0.4, 0.1, 0.4))
            fo_text("WHAT OTHER BRIDGE", 0.23, 3.4, lambda u, v, w: (-u * 0.98, -0.6 + v + u * 0.03, -0.0155 - w), 0.02, "fo_pk", bold=0.03)
        for u in (6.0, 8.7):
            rb("SignHanger", u - 0.06, u + 0.06, -0.12 + kink(u), 1.0 + kink(u), -D_ - 0.13, -D_ - 0.055, 0.0, "fo_std")
        sweep_tube("GantryCable", smooth_path([T(4.75, 0.02, D_ + 0.05), T(4.8, -0.9, D_ + 0.1), T(4.9, -1.5, D_ + 0.05), T(5.1, -1.75, D_), T(5.25, -1.5, D_)], 4), 0.022, "fo_ink", 6)
    # the speed limit, on the far rail
    with sub((-9.2, 8.742, 4.07), roll=5):
        beam("SpeedPost", (0, -0.01, 0), (0, 2.5, 0), c_poly(0.06, 0.09, 0.016), (0, 0, 1), "fo_std", v=(1, 0, 0))
        with sub((0.0, 1.85, -0.045)):
            fo_sign(0.95, 1.25, "fo_wh", (("SPEED", 0.19, 0.4, 0.0), ("LIMIT", 0.19, 0.14, 0.0), ("9.8", 0.44, -0.27, 0.0)), ink="fo_ink", rim="fo_ink", seed=41, backs=(), level=-0.1)


def fo_lamp():
    """The street lamp on the last piece of parapet, folded out over the drop. Dead for years."""
    x, z = -6.25, -4.07
    tb("LampFoot", (x, 8.735, z), (x, 8.79, z), 0.19, "fo_std", 16)
    for k in range(4):
        t = math.radians(90 * k + 45)
        hexbolt("LampBolt", (x + 0.14 * math.cos(t), 8.79, z + 0.14 * math.sin(t)), (0, 1, 0), 0.022, "fo_rb")
    P_ = smooth_path([(x, 8.755, z), (x + 0.02, 9.7, z), (x + 0.06, 10.75, z), (x + 0.16, 11.35, z - 0.02), (x + 0.5, 11.72, z - 0.06), (x + 1.05, 11.74, z - 0.12), (x + 1.55, 11.42, z - 0.18), (x + 1.85, 10.95, z - 0.22)], 5)
    o = sweep_tube("LampPole", P_, 0.1, "fo_st", 14, r1=0.052)
    rust_on(o, "fo_st", 51, 0.18, k=1.6, L=0.4)
    rb("LampDoor", x - 0.045, x + 0.045, 9.02, 9.34, z - 0.112, z - 0.07, 0.01, "fo_gm")
    e, d = Vector(P_[-1]), (Vector(P_[-1]) - Vector(P_[-3])).normalized()
    ring = lambda cx, a, b, y: [(cx + a * math.cos(t), y, b * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]]
    with sub(tuple(e - d * 0.08), roll=math.degrees(math.atan2(d.y, math.hypot(d.x, d.z)))):
        R = []      # the cobra head, its glass swung open on the hinge
        for (u, w, h) in ((0.0, 0.065, 0.06), (0.14, 0.085, 0.08), (0.3, 0.16, 0.12), (0.55, 0.21, 0.145), (0.82, 0.19, 0.12), (0.98, 0.12, 0.07), (1.03, 0.04, 0.025)):
            R.append([(u, h * math.sin(t) if math.sin(t) > 0 else 0.45 * h * math.sin(t), w * math.cos(t)) for t in [2 * math.pi * i / 16 for i in range(16)]])
        loft_rings("LampHead", R, "fo_st", sharp=50)
        weld(loft_rings("LampWell", [ring(0.6, 0.27, 0.145, -0.03), ring(0.6, 0.27, 0.145, -0.09), ring(0.6, 0.23, 0.12, -0.09), ring(0.6, 0.21, 0.11, -0.07)], "fo_gm", sharp=40))
        with sub((0.34, -0.08, 0.0), roll=-62):
            loft_rings("LampGlass", [ring(0.28, 0.28, 0.15, 0.02), ring(0.28, 0.28, 0.15, 0.0), ring(0.28, 0.22, 0.12, -0.07), ring(0.28, 0.1, 0.05, -0.1)], "fo_lens", sharp=50)
        sweep_tube("LampWire", smooth_path([(0.6, -0.05, 0.02), (0.64, -0.2, 0.05), (0.75, -0.3, 0.02), (0.95, -0.28, 0.0)], 4), 0.014, "fo_ink", 6)


def fo_camp():
    """Somebody moved into the hole in the parapet."""
    Y = 8.055
    b = Vector((-7.55, Y, -2.75))       # the beach umbrella in its bucket of concrete
    revolve("Bucket", [(-0.01, 0.0), (-0.01, 0.17), (0.34, 0.22), (0.35, 0.235), (0.37, 0.235), (0.37, 0.2), (0.3, 0.19), (0.31, 0.0)], tuple(b), "y", "fo_bl", 18)
    ax = Vector((0.1, 1.0, -0.16)).normalized()
    tb("UmbrellaPole", tuple(b + Vector((0, 0.2, 0))), tuple(b + ax * 2.62), 0.028, "fo_wh", 10)
    u = ax.cross(Vector((0, 0, 1))).normalized()
    w = ax.cross(u)
    top, N_ = b + ax * 2.6, 8
    put = lambda r, h, t: tuple(top + ax * h + (u * math.cos(t) + w * math.sin(t)) * r)
    upw = Vector(V3(tuple(ax))) - Vector(V3((0, 0, 0)))
    for k in range(N_):       # eight panels, each bowed between its ribs; one torn
        t0, t1 = 2 * math.pi * k / N_, 2 * math.pi * (k + 1) / N_
        rows = []
        for (r, h) in ((0.03, 0.03), (0.45, -0.07), (0.95, -0.27), (1.38, -0.56)):
            rows.append([put(r * (1 - 0.07 * math.sin(math.pi * j / 4) * (r > 1)), h - 0.06 * r * math.sin(math.pi * j / 4), t0 + (t1 - t0) * j / 4) for j in range(5)])
        bm = skin(rows[:3] if k == 2 else rows, closed=False)
        if sum(f.normal.dot(upw) * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        thicken(obj_from("Umbrella", bm, ["fo_red" if k % 2 else "fo_wh"], sharp=60), 0.012, inner=0, rim=0)
        sweep_tube("UmbrellaRib", [put(r, h - 0.034, t0) for (r, h) in ((0.03, 0.0), (0.45, -0.07), (0.95, -0.27), (1.4, -0.57))], 0.011, "fo_std", 6)
    tb("UmbrellaTip", tuple(top), tuple(top + ax * 0.13), 0.024, "fo_red", 8, r1=0.012)
    # the lawn chair, aimed at town
    with sub((-8.75, Y, -3.0), yaw=8):
        for s in (-1, 1):
            q = s * 0.36
            sweep_tube("ChairFrame", smooth_path([(q, 0.01, -0.36), (q, 0.02, 0.36), (q, 0.06, 0.4), (q, 0.62, -0.32), (q, 0.68, -0.34), (q, 0.7, -0.26), (q, 0.68, 0.36)], 3), 0.021, "fo_st", 7)
            sweep_tube("ChairFrame", [(q * 0.93, 0.4, -0.36), (q * 0.93, 0.4, 0.24), (q * 0.93, 1.16, 0.52)], 0.02, "fo_st", 7)
            rb("ChairArm", q - 0.04, q + 0.04, 0.69, 0.725, -0.34, 0.34, 0.012, "fo_wd")
        tb("ChairFrame", (-0.36, 0.015, -0.34), (0.36, 0.015, -0.34), 0.018, "fo_st", 7)
        tb("ChairFrame", (-0.35, 0.4, -0.36), (0.35, 0.4, -0.36), 0.02, "fo_st", 7)
        tb("ChairFrame", (-0.35, 1.16, 0.52), (0.35, 1.16, 0.52), 0.02, "fo_st", 7)
        tb("ChairFrame", (-0.36, 0.4, 0.0), (0.36, 0.4, 0.0), 0.016, "fo_st", 7)
        for k in range(5):
            x0 = -0.3 + 0.125 * k
            R = []
            for (y, z, a, c) in ((0.42, -0.375, 1, 0), (0.385, -0.1, 1, 0), (0.42, 0.2, 0.8, -0.6), (0.75, 0.355, 0.3, -0.95), (1.175, 0.505, 0.3, -0.95)):
                R.append([(x0 + dx, y + t * a, z + t * c) for (dx, t) in ((0, 0.0), (0.1, 0.0), (0.1, 0.016), (0, 0.016))])
            loft_rings("Webbing", R, "fo_bl" if k % 2 else "fo_wh", sharp=40)
        for k in range(3):
            y, z = 0.6 + 0.2 * k, 0.285 + 0.075 * k
            rb("Webbing", -0.335, 0.335, y - 0.045, y + 0.045, z - 0.045, z - 0.018, 0.0, "fo_bl")
    # cooler with a radio on it, cans, a grill, the flamingo
    with sub((-9.72, Y, -2.9), yaw=-14):
        rb("Cooler", -0.36, 0.36, -0.005, 0.4, -0.23, 0.23, 0.04, "fo_red")
        rb("CoolerLid", -0.38, 0.38, 0.39, 0.5, -0.25, 0.25, 0.04, "fo_wh")
        sweep_tube("CoolerHandle", [(-0.35, 0.33, 0), (-0.42, 0.34, 0), (-0.42, 0.55, 0.28), (0.42, 0.55, 0.28), (0.42, 0.34, 0), (0.35, 0.33, 0)], 0.016, "fo_std", 6)
        rb("Radio", -0.26, 0.22, 0.495, 0.78, -0.1, 0.08, 0.025, "fo_gm")
        for x in (-0.15, 0.11):
            tb("RadioCone", (x, 0.63, -0.08), (x, 0.63, -0.118), 0.085, "fo_std", 14)
        tb("RadioAerial", (0.18, 0.77, 0.03), (0.42, 1.3, 0.06), 0.009, "fo_st", 6)
    for (x, z) in ((-8.15, -3.45), (-8.02, -3.3), (-7.85, -3.52)):
        tb("Can", (x, Y - 0.01, z), (x, Y + 0.14, z), 0.042, "fo_yel", 10)
    with sub((-6.75, Y, -1.5)):
        for k in range(3):
            t = 2 * math.pi * k / 3 + 0.5
            tb("GrillLeg", (0.32 * math.cos(t), -0.005, 0.32 * math.sin(t)), (0.17 * math.cos(t), 0.6, 0.17 * math.sin(t)), 0.018, "fo_st", 7)
        revolve("Grill", [(0.5, 0.0), (0.52, 0.14), (0.6, 0.25), (0.72, 0.31), (0.75, 0.31), (0.75, 0.0)], (0, 0, 0), "y", "fo_ink", 20)
        revolve("GrillLid", [(0.742, 0.0), (0.742, 0.325), (0.8, 0.315), (0.92, 0.24), (1.0, 0.11), (1.015, 0.0)], (0, 0, 0), "y", "fo_red", 20)
        tb("GrillKnob", (0, 1.0, 0), (0, 1.07, 0), 0.04, "fo_wd", 8)
    with sub((-9.45, Y, -3.58), yaw=96):
        for s in (-1, 1):
            tb("FlamingoLeg", (s * 0.04, -0.01, 0), (s * 0.03, 0.58, 0.0), 0.011, "fo_ink", 6)
        R = [(-0.36, 0.72, 0.015, 0.02), (-0.26, 0.7, 0.07, 0.07), (-0.1, 0.66, 0.125, 0.13), (0.08, 0.65, 0.13, 0.14), (0.2, 0.69, 0.08, 0.1), (0.27, 0.75, 0.045, 0.05)]
        loft_rings("Flamingo", [[(w_ * math.cos(t), y + h * math.sin(t), -z) for t in [2 * math.pi * i / 12 for i in range(12)]] for (z, y, w_, h) in R], "fo_pk", sharp=70)
        sweep_tube("Flamingo", smooth_path([(0, 0.73, -0.22), (0, 0.9, -0.34), (0, 1.08, -0.28), (0, 1.22, -0.24), (0, 1.3, -0.32), (0, 1.27, -0.42)], 4), 0.045, "fo_pk", 9, r1=0.04)
        tb("FlamingoBeak", (0, 1.275, -0.41), (0, 1.15, -0.5), 0.034, "fo_ink", 8, r1=0.01)
    # a pup tent behind
    with sub((-9.0, Y, 0.4), yaw=-6):
        R = []
        for j in range(8):
            z = -1.05 + 0.3 * j
            sag = 0.07 * math.sin(math.pi * j / 7)
            hw = 0.95 + 0.05 * math.sin(j * 2.2)
            R.append([(-hw, -0.005, z), (-hw * 0.52, 0.6 - sag * 1.5, z), (-0.02, 1.25 - sag, z), (0.02, 1.25 - sag, z), (hw * 0.52, 0.6 - sag * 1.5, z), (hw, -0.005, z)])
        bm = skin(R, closed=False)
        if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        o = obj_from("Tent", bm, ["fo_tent"], sharp=60)
        thicken(o, 0.02, inner=0, rim=0)
        densify(o, 0.2)
        paint_rules(o, [("fo_tent2", lambda p, n: FN(p.x * 1.6, p.z * 1.6 + p.y, 6) - 0.14, ["fo_tent"])])
        slab("TentBack", [(-0.9, 0.0), (0.9, 0.0), (0.46, 0.6), (0.0, 1.2), (-0.46, 0.6)], lambda u_, v, w_: (u_, v, 1.0 + w_), 0.0, 0.02, "fo_tent2")
        slab("TentDark", [(-0.88, 0.0), (0.88, 0.0), (0.45, 0.55), (0.0, 1.14), (-0.45, 0.55)], lambda u_, v, w_: (u_, v, -0.55 + w_), 0.0, 0.02, "fo_ink")
        for s in (-1, 1):      # its flaps tied back
            loft_rings("TentFlap", [[(s * a, y, -1.04), (s * c, y, -1.045 - 0.03 * (y < 1)), (s * c, y, -1.085 - 0.03 * (y < 1)), (s * a, y, -1.08)] for (y, a, c) in ((0.0, 0.93, 0.6), (0.35, 0.7, 0.5), (0.62, 0.5, 0.36), (1.2, 0.03, 0.005))], "fo_tent2", sharp=40)
            tb("TentPole", (0, -0.005, s * 1.08), (0, 1.3, s * 1.08), 0.022, "fo_wd", 8)
            for q in (-1, 1):
                tb("TentRope", (0, 1.22, s * 1.08), (q * 0.7, 0.0, s * 1.75), 0.011, "fo_rope", 5)
        rb("Bedroll", -0.45, 0.45, -0.005, 0.14, -0.95, -0.5, 0.06, "fo_bl")
    # the washing, between the umbrella and the lamp
    a, e = b + ax * 1.72, Vector((-6.21, 9.72, -4.07))
    line = lambda t: a.lerp(e, t) - Vector((0, 0.13 * math.sin(math.pi * t), 0))
    sweep_tube("WashLine", [tuple(line(i / 10)) for i in range(11)], 0.012, "fo_rope", 6)
    d = Vector((e.x - a.x, 0, e.z - a.z)).normalized()
    n_ = Vector((d.z, 0, -d.x))
    for (t, poly, mk) in ((0.3, [(-0.2, -0.55), (0.2, -0.55), (0.2, -0.2), (0.34, -0.3), (0.42, -0.14), (0.2, 0.02), (-0.2, 0.02), (-0.42, -0.14), (-0.34, -0.3), (-0.2, -0.2)], "fo_wh"),
                          (0.62, [(-0.2, -0.22), (-0.03, -0.18), (0.03, -0.18), (0.2, -0.22), (0.19, 0.02), (-0.19, 0.02)], "fo_pk"), (0.84, [(-0.07, -0.36), (0.1, -0.4), (0.11, -0.3), (0.05, -0.26), (0.05, 0.02), (-0.07, 0.02)], "fo_yel")):
        c = line(t)
        slab("Washing", poly, lambda u_, v, w_: tuple(c + d * u_ + Vector((0, v, 0)) + n_ * (w_ - 0.05 * v * math.sin(v * 7 + t * 9))), -0.012, 0.012, mk)
    # the board hung out over the edge
    with sub((-8.15, 7.28, -4.42), roll=-4):
        rb("RentBoard", -0.98, 0.98, -0.38, 0.38, -0.02, 0.03, 0.01, "fo_wh")
        for y in (-0.28, 0.28):
            rb("RentBatten", -0.9, 0.9, y - 0.05, y + 0.05, 0.022, 0.06, 0.0, "fo_wd")
        fo_text("ROOM TO RENT", 0.22, 1.74, lambda u_, v, w_: (-u_, 0.16 + v, -0.0195 - w_), 0.02, "fo_red", bold=0.03)
        fo_text("NICE VIEW", 0.24, 1.5, lambda u_, v, w_: (-u_, -0.16 + v, -0.0195 - w_), 0.02, "fo_ink", bold=0.03)
        for x in (-0.8, 0.8):
            sweep_tube("RentRope", [(x, 0.3, 0.005), (x, 0.36, 0.005), (x, 0.75 + 0.07 * x, 0.06), (x, 0.93 + 0.07 * x, 0.25), (x, 0.83 + 0.07 * x, 0.75)], 0.016, "fo_rope", 6)
    # the barrier that did not stop the taxi
    with sub((-5.75, Y, 3.0), yaw=62, pitch=6):
        for s in (-1, 1):
            rb("BarrierLeg", s * 0.6 - 0.04, s * 0.6 + 0.04, 0.0, 1.35, 0.0, 0.07, 0.0, "fo_wd")
            rb("BarrierLeg", s * 0.6 - 0.05, s * 0.6 + 0.05, -0.0, 0.07, -0.3, 0.35, 0.0, "fo_wd")
        for y in (0.5, 0.86, 1.22):
            with sub((0, y, -0.02), roll=9 if y < 0.6 else 0):
                o = rb("BarrierBoard", -0.8, 0.8, -0.12, 0.12, -0.02, 0.025, 0.0, "fo_wh")
                densify(o, 0.6)
                L_ = fo_local()
                paint_rules(o, [("fo_or", lambda p, n: 0.13 - abs((L_(p).x + L_(p).y) % 0.52 - 0.26), ["fo_wh"])])
    fo_cone((-5.2, Y, 0.1), 20, 1.25)
    fo_cone((-11.2, Y, -2.9), 50, 1.25)
    fo_cone((-7.0, Y + 0.17, 2.9), 40, 1.25, 80)


# ---- the taxi ----------------------------------------------------------------------------------------------
FT = Car(top=[(-2.1, 0.86), (-0.95, 0.965), (-0.34, 1.43), (0.0, 1.475), (0.78, 1.465), (1.22, 1.02), (2.1, 0.965)], belt=[(-2.1, 0.82), (-0.85, 0.905), (1.2, 0.94), (2.1, 0.92)],
         hw=[(-2.1, 0.87), (-1.5, 0.92), (0.0, 0.93), (1.5, 0.92), (2.1, 0.88)], sill=[(-2.1, 0.33), (-1.85, 0.28), (1.8, 0.28), (2.1, 0.36)],
         crown=0.04, tum=0.28, rc=0.08, tuck=0.05, yw=0.62, flare=0.02, ripples=[(0.74, 0.01, 0.04)], front=(0.08, 0.05), rear=(0.06, -0.05))


def fo_taxi():
    """An old cab, nose down on the dropped span with its tail wheels up on the lip of the one it left."""
    had = set(bpy.data.objects)
    keep, _XF[0] = _XF[0], None
    c = FT
    o, panes, backs = car_skin(c, dents=[((0.35, 0.75, -2.05), 0.75, 0.22), ((-0.5, 0.92, -1.75), 0.5, 0.12), ((0.1, 0.95, -1.35), 0.45, -0.07), ((-0.92, 0.6, 0.35), 0.4, 0.05), ((-0.25, 1.47, 0.3), 0.4, 0.04)], paint="ft_p", inner="ft_in")
    bm = bmesh.new()      # painted glass: nobody sees the inside
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = 0.2
    apply_mods(o)
    sideways = lambda n: abs(n.x) > 0.35
    W1, W2 = [(-0.66, 0.99), (-0.28, 1.34), (0.17, 1.365), (0.17, 0.99)], [(0.27, 0.99), (0.27, 1.365), (0.72, 1.355), (0.95, 0.99)]
    ws, bl = [(-0.74, -0.86), (0.74, -0.86), (0.6, -0.38), (-0.6, -0.38)], [(-0.61, 0.84), (0.61, 0.84), (0.73, 1.17), (-0.73, 1.17)]

    def glass(p, n, e):
        low = p.y - 0.95 + e * 0.6
        if sideways(n):
            return min(low, e - min(sd_poly(p.z, p.y, W1, 0.04), sd_poly(p.z, p.y, W2, 0.04)))
        return min(low, e - min(sd_poly(p.x, p.z, ws, 0.04), sd_poly(p.x, p.z, bl, 0.04)))
    shut = [(-0.82, 0.36), (-0.82, 0.93), (-0.36, 1.41), (0.8, 1.41), (1.07, 0.95), (1.0, 0.62), (0.9, 0.36)]
    door = lambda p: min(abs(sd_poly(p.z, p.y, shut, 0.02)), abs(p.z - 0.22) if 0.36 < p.y < 1.4 else 1.0) if abs(p.x) > 0.45 else 1.0
    densify(o, 0.3)
    fine(o, door, 0.12, 0.025)
    fine(o, lambda p: 1.0 if p.y < 0.93 else min(sd_poly(p.z, p.y, W1, 0.04), sd_poly(p.z, p.y, W2, 0.04)) if abs(p.x) > 0.63 else min(sd_poly(p.x, p.z, ws, 0.04), sd_poly(p.x, p.z, bl, 0.04)), 0.14, 0.04)
    shine = lambda p, n, at_, w: w - abs((p.z if sideways(n) else p.x) + p.y * 0.9 - at_)
    paint_rules(o, [("ft_p2", lambda p, n: n.y - 0.7 + 0.35 * N3(p, 1.5, 7), ["ft_p"]),
                    ("rust", lambda p, n: max(0.4 + 0.16 * N3(p, 2.1, 1) + 0.06 * N3(p, 7, 3) - p.y, N3(p, 2.9, 14) - 0.5), ["ft_p", "ft_p2"]),
                    ("ft_rub", lambda p, n: glass(p, n, 0.028), ["ft_p", "ft_p2", "rust"]),
                    ("ft_gl", lambda p, n: glass(p, n, 0.0), ["ft_rub"]),
                    ("ft_gl2", lambda p, n: shine(p, n, 1.28, 0.07), ["ft_gl"]),
                    ("ft_gl2", lambda p, n: shine(p, n, 1.08, 0.03), ["ft_gl"]),
                    ("ft_in", lambda p, n: 0.011 - door(p), ["ft_p", "ft_p2", "rust"])])
    for s in (-1, 1):
        sp = side_place(c, s)
        for (z0, n) in ((-0.78, 14), (0.26, 10)):      # the checker band, laid on as its own squares
            for k in range(n):
                y = 0.7 if k % 2 else 0.757
                slab("Checker", [(z0 + 0.067 * k + a, y + b) for (a, b) in ((0, 0), (0.067, 0), (0.067, 0.055), (0, 0.055))], sp, -0.004, 0.014, "ft_in")
        for z in (0.1, 0.78):
            x = c.side(0.86, z)
            rb("Handle", *sorted((s * (x - 0.01), s * (x + 0.03))), 0.845, 0.875, z - 0.08, z + 0.08, 0.01, "ft_ch")
        text_mesh("DoorText", "POOP CAB", 0.14, lambda u, v, w: sp(0.1 - s * u, 0.55 + v, w), 0.016, "ft_in", bold=0.03)
        x = c.cabin(1.0, -0.7)
        rb("Mirror", *sorted((s * (x - 0.02), s * (x + 0.2))), 1.0, 1.12, -0.75, -0.66, 0.03, "ft_in")
        for zc in (-AXZ, AXZ):
            arch_liner(c, zc, s, mk="ft_in")
            with sub((s * 0.895, WRAD, zc), yaw=14 if zc < 0 else 0):
                revolve("Tire", [(-s * h, r) for (h, r) in ((0.2, 0.0), (0.2, 0.2), (0.205, 0.28), (0.18, 0.328), (0.16, WRAD), (0.04, WRAD), (0.02, 0.328), (-0.005, 0.28), (0.0, 0.205), (0.06, 0.19), (0.06, 0.0))], (0, 0, 0), "x", "ft_rub", 20)
                revolve("Rim", [(s * h, r) for (h, r) in ((-0.1, 0.0), (-0.1, 0.2), (0.003, 0.215), (0.01, 0.2), (-0.03, 0.17), (-0.02, 0.1), (0.015, 0.075), (0.025, 0.0))], (0, 0, 0), "x", "ft_ch", 16)
    floor_pan(c, mk="ft_in")
    bumper = [(-0.05, 0.4), (0.05, 0.4), (0.065, 0.43), (0.065, 0.53), (0.05, 0.555), (-0.05, 0.555)]
    for s in (-1, 1):
        W_ = lambda u, v, w, s=s: tuple(c.warp((u, v, (c.z0 - w) if s < 0 else (c.z1 + w))))
        path = [p for i, p in enumerate(bar_path(0.9, s * 2.13, -s * 0.3, 0.1, 3)[::-1]) if i % 2 == 0 or abs(p[0]) > 0.75]
        wrap_bar("Bumper", path, bumper, "ft_ch", place=lambda p: Vector((p[0], p[1] - (0.1 * (p[0] + 0.5) if s < 0 else 0), p[2] - s * 0.05 * (p[0] / 0.9) ** 2)))
        for q in (-1, 1):
            rb("BumperIron", q * 0.4 - 0.04, q * 0.4 + 0.04, 0.42, 0.52, *sorted((s * 1.8, s * 2.12)), 0.0, "ft_in")
            u0, u1 = sorted((q * 0.46, q * 0.8))
            slab("LampFrame", rrect(u0, u1, 0.6, 0.79, 0.03, 3), W_, -0.2, 0.02, "ft_ch")
            slab("Lamp", rrect(u0 + 0.03, u1 - 0.03, 0.63, 0.76, 0.02, 3), W_, -0.02, 0.035, "lens_red" if s > 0 else ("ft_wh" if q < 0 else "ft_in"))
    for k in range(5):
        y = 0.6 + 0.04 * k
        slab("Grille", rrect(-0.42, 0.42, y, y + 0.022, 0.004, 1), lambda u, v, w: tuple(c.warp((u, v, c.z0 - w))), -0.25, 0.02, "ft_ch")
    slab("PlateBoard", rrect(-0.17, 0.17, 0.64, 0.79, 0.015, 2), lambda u, v, w: tuple(c.warp((u, v, c.z1 + w))), -0.02, 0.018, "ft_wh")
    text_mesh("PlateInk", "OOPS", 0.09, lambda u, v, w: tuple(c.warp((u, 0.715 + v, c.z1 + 0.0175 + w))), 0.012, "fo_red", bold=0.02)
    # the sign on its roof
    rb("RoofSign", -0.36, 0.36, 1.44, 1.5, 0.12, 0.42, 0.01, "ft_in")
    loft_rings("RoofSign", [[(x * f, y, 0.27 + z * f) for (x, z) in rrect(-0.33, 0.33, -0.12, 0.12, 0.05, 3)] for (y, f) in ((1.49, 1.0), (1.66, 0.94), (1.7, 0.85))], "ft_wh")
    for s in (-1, 1):
        text_mesh("RoofText", "TAXI", 0.12, lambda u, v, w: (u * s, 1.58 + v, 0.27 + s * (0.1165 - 0.042 * v + w)), 0.018, "ft_in", bold=0.03)
    _XF[0] = keep
    # onto the slope: front wheels on the dropped road, tail lifted on the lip
    a, sl, yw = math.radians(FANG + 4.5), math.radians(FANG), math.radians(5)
    d, up = Vector((math.cos(a), -math.sin(a), 0)), Vector((math.sin(a), math.cos(a), 0))
    dd, un, side = Vector((math.cos(sl), -math.sin(sl), 0)), Vector((math.sin(sl), math.cos(sl), 0)), Vector((0, 0, 1))
    touch = Vector((-4.2, 8.0, 1.2)) + dd * 3.3 + un * 0.052
    d2, s2 = d * math.cos(yw) - side * math.sin(yw), side * math.cos(yw) + d * math.sin(yw)
    for q in set(bpy.data.objects) - had:
        if q.type == "MESH":
            for v in q.data.vertices:
                p = b2g(v.co)
                v.co = g2b(touch + s2 * p.x + up * p.y - d2 * (p.z + AXZ))


def fo_green():
    """Ivy over the edge, bushes at the foot, weeds in every crack."""
    rnd = random.Random(77)
    fo_vine([(-11.35 + 0.16 * k, 8.76, -4.21) for k in range(8)], (0, 0, -1), 1.7, 501, size=0.22)
    L = []
    for k in range(60):       # the mat it hangs from, over the parapet's top
        L.append(((rnd.uniform(-11.5, -10.15), 8.742 - 0.003 * (k % 5), rnd.uniform(-4.14, -4.0)), (rnd.uniform(-0.4, 0.4), 1, rnd.uniform(-0.6, 0.1)), (rnd.uniform(-1, 1), 0, rnd.uniform(-1, 0.4)), rnd.uniform(0.8, 1.3), rnd.choice((0, 1, 1, 2))))
    fo_leaves(L, 0.22)
    fo_vine([(-17.6 + 0.24 * k, 7.6, 4.51) for k in range(9)], (0, 0, 1), 3.0, 503, size=0.26, dens=6)
    fo_vine([(-17.4 + 0.24 * k, 7.5 - 0.25 * (k % 3), -4.51) for k in range(9)], (0, 0, -1), 2.6, 504, size=0.26, dens=6)
    with sub((9.5, 0, 0), roll=-5):
        fo_vine([(-0.6 + 0.2 * k, 6.9, -3.91) for k in range(6)], (0, 0, -1), 0.6, 505, size=0.24, dens=12)
    fo_vine([(-5.7 + 0.2 * k, 6.95, 3.91) for k in range(7)], (0, 0, 1), 0.6, 506, size=0.24, dens=12)
    for k, C in enumerate(([((-13.3, 1.9, -5.35), (0.95, 0.75, 0.75)), ((-12.4, 1.1, -5.5), (0.7, 0.6, 0.6)), ((-14.1, 2.7, -5.0), (0.6, 0.5, 0.5))], [((-12.8, 1.4, 5.5), (0.9, 0.75, 0.7)), ((-13.7, 2.3, 5.1), (0.65, 0.6, 0.6))], [((7.3, 0.75, -5.1), (0.9, 0.7, 0.7)), ((8.2, 0.5, -5.2), (0.6, 0.5, 0.55))], [((2.3, 0.5, 5.3), (0.8, 0.6, 0.65))])):
        foliage("Bush", C, 520 + k, L=0.34, W=0.2, dens=19)
    for k, p in enumerate(((-9.8, -0.02, -3.0), (-6.4, -0.02, -2.9), (-3.4, -0.02, 2.7), (0.4, -0.02, -4.6), (2.2, -0.02, -5.2), (10.2, -0.02, -4.9), (14.2, -0.02, -4.2), (16.3, -0.02, 2.4), (12.6, -0.02, 5.4), (6.6, -0.02, 5.4), (-1.2, -0.02, 4.7), (-8.8, -0.02, 4.2), (-10.3, -0.02, -5.6),
                           (-12.9, 8.04, -3.66), (-15.6, 8.04, -3.66), (-17.2, 8.05, 3.56), (-9.4, 8.04, 3.62), (-11.6, 8.04, 3.62), (-5.6, 8.04, -2.0), (-7.2, 8.04, -3.72), (-8.6, 8.04, -3.72), (-14.5, 8.04, 3.62))):
        fo_grass(p, 7, rnd.uniform(0.45, 0.75), 540 + k)


def fo_cables():
    # what ran inside the deck hangs out of it, across the break and down
    for k, P_ in enumerate(([(-4.9, 7.6, -2.4), (-4.1, 7.5, -2.5), (-3.75, 6.9, -2.6), (-3.65, 5.9, -2.62), (-3.8, 4.9, -2.55), (-3.6, 4.2, -2.5)], [(-4.9, 7.6, -2.0), (-4.15, 7.5, -2.0), (-3.85, 7.0, -1.95), (-3.8, 6.2, -1.9), (-3.5, 5.6, -1.8)], [(-6.0, 7.8, -3.8), (-5.1, 7.6, -4.2), (-4.5, 6.8, -4.45), (-4.4, 5.8, -4.4), (-4.5, 4.6, -4.35), (-4.2, 3.7, -4.3)],
                            [(9.75, 7.87, -2.2), (8.5, 7.8, -2.3), (8.0, 7.4, -2.3), (7.7, 6.5, -2.3), (7.75, 5.5, -2.2), (7.5, 4.9, -2.1)])):
        sweep_tube("Cable", smooth_path(P_, 3), 0.035 - 0.004 * k, "fo_ink" if k % 2 == 0 else "fo_red", 6)
    # the restrainers that still hold the two spans together
    for z in (-1.1, 3.3):
        for s in (-1, 1):
            zz = z + s * 0.2
            sweep_tube("Restrainer", smooth_path([(-5.9, 7.45, zz), (-5.0, 7.42, zz), (-4.3, 7.25, zz), (-3.75, 6.85, zz), (-3.1, 6.63, zz)], 2), 0.03, "fo_std", 6)
            rb("RestrainerLug", -6.0, -5.82, 7.33, 7.57, *sorted((z + s * 0.09, z + s * 0.28)), 0.0, "fo_gm")


def fo_collision():
    """The old model's hulls, number for number."""
    W = FW

    def deck(x0, x1, y, roll=0.0, pivot=(0.0, 0.0, 0.0)):
        at(pivot, roll=roll)
        pts = hull_col(box_pts(x0 - pivot[0], x1 - pivot[0], y - pivot[1] - 0.9, y - pivot[1] + 0.75, -W, W))
        at()
        return pts

    def pier(x, lean=0.0):
        at((x, 0.0, 0.0), roll=lean)
        pts = [hull_col(box_pts(-0.85, 0.85, 0.0, 7.1, -1.3, 1.3)), hull_col(box_pts(-0.85, 0.85, 6.3, 7.1, -3.9, 3.9))]
        at()
        return pts
    cols = pier(-5.0)
    cols.append(deck(-18.6, -4.3, 8.0))
    cols.append(deck(-4.2, 7.0, 8.0, roll=-FANG, pivot=(-4.2, 8.0, 0.0)))
    cols += pier(9.5, lean=-5.0)
    at((-2.4, 6.75, 1.6), roll=-58.0, yaw=8)
    cols.append(hull_col(box_pts(-2.0, 2.0, 0.0, 1.3, -0.85, 0.85)))
    at()
    cols.append(box_pts(-18.6, -15.2, 0.0, 7.9, -W - 0.3, W + 0.3))
    cols.append([(-17.0, 0.0, -W - 2.5), (-17.0, 0.0, W + 2.5), (-11.5, 0.0, -W - 1.0), (-11.5, 0.0, W + 1.0), (-15.2, 6.2, -W), (-15.2, 6.2, W), (-17.0, 7.0, -W), (-17.0, 7.0, W)])
    cols.append(box_pts(11.0, 16.2, 0.0, 1.2, -2.9, 4.1))
    col_parts(cols)


def fallen_overpass():
    at()
    only = _os.environ.get("FO", "")       # FO=camp,taxi builds just those parts (for looking)
    for (n, f) in (("ground", fo_ground), ("pier", lambda: fo_pier(-5.0, 0.0, 30)), ("a", fo_span_a), ("b", fo_span_b), ("far", fo_far), ("signs", fo_signs), ("lamp", fo_lamp),
                   ("camp", fo_camp), ("taxi", fo_taxi), ("green", fo_green), ("cables", fo_cables)):
        if not only or n in only.split(","):
            f()
    fo_collision()
