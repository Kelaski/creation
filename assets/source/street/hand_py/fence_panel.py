# fence_panel: the town's border wall, 3.8 m between piers. Old painted plaster over chunky brick (keter's pick,
# look A, 2026-12-18): cream over a sage dado with a red line, stained and fallen off in patches down to the
# brick, on a cracked concrete footing under a saddleback coping. Three dressings, one shown per panel by
# ArenaBorder, each with its own plaster so the damage differs: DressA ivy that has been at it for years,
# DressB a notice board of posters, DressC a sign with nothing good to say, over somebody's count of the days.
# Inner face towards -z; nothing nearer than z -0.118 (ArenaBorder keeps that at the ring).
COLORS.update(roles({"fp_mort": "stone_dk", "fp_br": "brick", "fp_br2": "wall_terracotta", "fp_br3": "brick_dk", "fp_con": "concrete_dk", "fp_con2": "stone", "fp_dk": "black", "fp_moss": "moss", "fp_back": "brick_dk", "fp_rust": "rust", "fp_rend": "stone",
                     "leaf_dk": "green_dk", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "fp_stem": "wood_dk", "fp_fl": "lilac",
                     "fp_pa": "paper", "fp_pa2": "wall_mustard", "fp_pa3": "wall_sky", "fp_ink": "black", "fp_red": "red_dk", "fp_tape": "steel_lt", "fp_tag": "purple", "fp_tag2": "teal", "fp_gum": "pink",
                     "fp_wh": "white", "fp_sign": "red_dk", "fp_bolt": "rust", "fp_chalk": "paper", "fp_eye": "black", "fp_cr": "stone", "fp_sg": "wall_sage", "fp_ln": "red_dk", "fp_old": "stone_dk", "fp_run": "concrete", "fp_cut": "mortar", "fp_skin": "wall_mustard"}))
FPW = 1.9


def fp_brick(mk, x0, x1, y0, y1, z, seed, zb, base="Brick"):
    """One old brick: a soft-edged block, its face a little skewed, one corner knocked off now and then
    (open at the back, where the mortar is)."""
    rnd = random.Random(seed)
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if rnd.random() < 0.2:
        c = rnd.randrange(4)
        a, q, b = Vector(P[c - 1]), Vector(P[c]), Vector(P[(c + 1) % 4])
        la, lb = min(rnd.uniform(0.03, 0.08), (q - a).length * 0.4), min(rnd.uniform(0.03, 0.07), (b - q).length * 0.4)
        P[c:c + 1] = [tuple(q + (a - q).normalized() * la), tuple(q + (b - q).normalized() * lb)]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tx, ty = rnd.uniform(-0.011, 0.011), rnd.uniform(-0.022, 0.022)
    bm = bmesh.new()
    B = [bm.verts.new(V3((x, y, zb))) for (x, y) in P]
    e = 0.011
    F = [bm.verts.new(V3((x + (e if x < cx else -e), y + (e if y < cy else -e), z + (x - cx) * tx + (y - cy) * ty))) for (x, y) in P]
    M = [bm.verts.new(V3((x, y, z + 0.009))) for (x, y) in P]
    n = len(P)
    for (a, b) in ((B, M), (M, F)):
        for i in range(n):
            bm.faces.new([a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]])
    f = bm.faces.new(F[::-1])
    bm.normal_update()
    if f.normal.dot(Vector(V3((0, 0, -1))) - Vector(V3((0, 0, 0)))) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    obj_from(base, bm, [mk], sharp=30)


def fp_bricks(base, seed, show, x0=-FPW, x1=FPW, y0=0.5, y1=5.62, zm=-0.05, zf=-0.064):
    """The bricks behind the plaster: courses of big ones over a mortar bed, only where show(x, y) says the
    plaster over them is gone; some sunk, a few missing."""
    rnd = random.Random(seed)
    bh, bl = 0.15, 0.37
    n = round((y1 - y0) / bh)
    h = (y1 - y0) / n
    for j in range(n):
        y = y0 + j * h
        x = x0 - (bl * 0.5 if j % 2 else 0.0)
        while x < x1 - 0.02:
            l = bl * rnd.uniform(0.9, 1.08)
            a, b = max(x, x0), min(x + l, x1)
            if x1 - b < 0.07:
                b = x1
            x = b
            cx, cy = (a + b) / 2, y + h / 2
            t = N3((cx * 0.8, cy * 0.6, seed), 1.0, 4) + rnd.uniform(-0.35, 0.35)
            z = zf + (0.006 if rnd.random() < 0.06 else 0.0) + rnd.uniform(-0.0015, 0.0015)
            if b - a < 0.05 or rnd.random() < 0.03 or not any(show(a + (b - a) * u, y + h * v) for u in (-0.1, 0.25, 0.5, 0.75, 1.1) for v in (-0.2, 0.5, 1.2)):
                continue
            mk = "fp_br3" if t > 0.3 else ("fp_br2" if t < -0.34 else "fp_br")
            fp_brick(mk, a + 0.006, b - 0.006, y + 0.006, y + h - 0.006, z, seed * 1000 + j * 40 + int((cx + 2) * 9), zm + 0.004, base)


def fp_plaster(base, x0, x1, y0, y1, z, hole, seed, back, dado=1.75, step=0.07):
    """A skin of old painted plaster in the plane z, gone where hole(x, y) > 0 down to the depth back: the
    edge of every patch is a smooth ragged line with the plaster's thickness showing, bare dark plaster
    round it, the paint faded and run."""
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
    bm = bmesh.new()
    V = [[bm.verts.new(V3((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z + (0.0018 * N3((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, seed), 2.0, 3) if 0 < i < nx else 0.0)))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new([V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]])
    bm.normal_update()
    if b2g(bm.faces[:][0].normal).z > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from(base, bm, ["fp_cr"], sharp=50)
    every = ["fp_cr", "fp_sg", "fp_ln", "fp_run"]
    paint_rules(o, [("fp_sg", lambda p, n: dado - p.y + 0.02 * N3(p, 9, 2), ["fp_cr"]),
                    ("fp_ln", lambda p, n: 0.042 + 0.012 * N3(p, 7, 5) - abs(p.y - dado - 0.09), ["fp_cr"]),
                    ("fp_run", lambda p, n: N3((p.x * 5, p.y * 0.5, seed), 1.0, 4) - 0.34 + 0.12 * (p.y - 3.6), ["fp_cr"]),
                    ("fp_old", lambda p, n: hole(p.x, p.y) + 0.07 + 0.05 * N3(p, 7, seed), every),
                    ("fp_moss", lambda p, n: 0.62 + 0.2 * N3((p.x * 2.5, 0, 0), 1.0, 9) + 0.09 * N3(p, 9, 2) - p.y, every + ["fp_old"]),
                    ("fp_cut", lambda p, n: hole(p.x, p.y), every + ["fp_old", "fp_moss"])])
    me = o.data
    cut, old = [m.name[3:] for m in me.materials].index("fp_cut"), [m.name[3:] for m in me.materials].index("fp_old")
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    rim = [e for e in bm.edges if len(e.link_faces) == 2 and (e.link_faces[0].material_index == cut) != (e.link_faces[1].material_index == cut)]
    ends = [(e.verts[0].co.copy(), e.verts[1].co.copy(), next(f for f in e.link_faces if f.material_index == cut).calc_center_median()) for e in rim]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == cut], context="FACES")
    made = {}

    def low(c):
        k = tuple(round(q, 5) for q in c)
        if k not in made:
            p = b2g(c)
            made[k] = (bm.verts.new(c), bm.verts.new(V3((p.x, p.y, back))))
        return made[k]
    for (a, b, mid) in ends:
        (a0, a1), (b0, b1) = low(a), low(b)
        if a0 is b0:
            continue
        f = bm.faces.new([a0, b0, b1, a1])
        f.normal_update()
        if f.normal.dot(mid - (a + b) / 2) < 0:
            f.normal_flip()
        f.material_index, f.smooth = old, True
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(50.0))
    return o


def fp_side(base, c, yaw, u0, u1, y0, y1, d, gone, seed):
    """One plastered side of a pier at c, u0..u1 wide and d in front of it, turned by yaw; gone(x, y, z) is
    one field round the whole pier, so a patch runs on round its corner. Returns hole(u, y)."""
    with sub(c, yaw=yaw):
        O, X, Z = (b2g(V3(q)) for q in ((0, 0, 0), (1, 0, 0), (0, 0, -1)))
    at_ = lambda u, w: O + (X - O) * u + (Z - O) * w

    def hole(u, y):
        q = at_(u, d)
        return gone(q.x, y, q.z)
    o = fp_plaster(base, u0, u1, y0, y1, -d, hole, seed, -d + 0.035, step=0.061)
    with sub(c, yaw=yaw):
        for v in o.data.vertices:
            v.co = V3(b2g(v.co))
    o.data.update()
    return hole


def fp_face(base, k, keep=()):
    """One dressing's plaster and what shows behind it. keep: (x0, x1, y0, y1) boxes that stay whole, for
    what is stuck or painted there."""
    def hole(x, y):
        v = N3((x * 0.75 + k * 9, y * 0.6, 3), 1.0, 7) + 0.2 * N3((x * 3, y * 3, k), 1.0, 2) - 0.3 + (0.26 * max(0.0, 1.0 - (y - 0.5) / 0.7))
        for (a, b, c, d) in keep:
            off = math.hypot(max(a - x, 0.0, x - b), max(c - y, 0.0, y - d))
            v = min(v, off * 2.2 - 0.12)
        return v
    fp_plaster(base, -FPW, FPW, 0.5, 5.65, -0.079, hole, k, -0.048)
    fp_bricks(base, 801 + k, lambda x, y: hole(x, y) > -0.06)
    S_ = [(0.0, 5.6), (0.14, 5.25), (0.06, 4.95), (0.3, 4.6), (0.27, 4.3)]
    if k != 3:      # DressC has its own, bigger cracks
        fp_stroke(base, [(x - 0.5 if k == 1 else x + 0.1, y) for (x, y) in S_], 0.011, -0.0795, "fp_old", h=0.005, taper=True)


def fp_ivy(base, x0, y0, h, seed, spread=0.35, leaves=90, flowers=0):
    """Ivy: a few woody stems wandering up the wall, leaves overlapping like tiles, all pressed flat to it."""
    rnd = random.Random(seed)
    tips = []
    for s in range(4):
        x, y, P = x0 + rnd.uniform(-0.1, 0.1), y0, []
        top = h * rnd.uniform(0.62, 1.0)
        k = 0
        while y < y0 + top:
            z = -0.082
            P.append((x, y, z))
            y += 0.16
            x += rnd.uniform(-0.1, 0.1) + (s - 1.5) * spread * 0.085
            x = max(-FPW + 0.1, min(FPW - 0.1, x))
            k += 1
        P = smooth_path(P, 3)
        sweep_tube(base, P, 0.0085 - 0.001 * s, "fp_stem", 5, r1=0.003)
        tips += [(p, i / len(P)) for i, p in enumerate(P)]
    for k in range(leaves):
        (p, t) = tips[rnd.randrange(len(tips))]
        w = 0.2 * (1.1 - 0.75 * t) + 0.05
        x, y = p[0] + rnd.gauss(0, w * 0.6), p[1] + rnd.uniform(-0.1, 0.08)
        x = max(-FPW + 0.07, min(FPW - 0.07, x))
        s = rnd.uniform(0.055, 0.1) * (1.15 - 0.4 * t)
        a = math.pi * 1.5 + rnd.uniform(-0.75, 0.75)
        z = -0.0905 - 0.0062 * (k % 4)
        R = []
        for (u, r) in ((0, 1.0), (28, 0.62), (62, 0.92), (100, 0.6), (140, 0.74), (180, 0.3), (220, 0.74), (260, 0.6), (298, 0.92), (332, 0.62)):       # five-pointed
            q = a + math.radians(u)
            R.append((x + s * r * math.cos(q), y + s * r * math.sin(q)))
        tl = rnd.uniform(-0.035, 0.035)
        bm = bmesh.new()
        c = bm.verts.new(V3((x, y, z - 0.008)))
        V = [bm.verts.new(V3((a_, b_, max(-0.1175, z + (a_ - x) * tl + 0.002)))) for (a_, b_) in R]
        for i in range(len(V)):
            bm.faces.new([c, V[(i + 1) % len(V)], V[i]])
        bm.normal_update()
        if b2g(bm.faces[:][0].normal).z > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        obj_from(base, bm, [("leaf_dk", "leaf", "leaf_lt", "leaf_dk")[k % 4]], sharp=10)
    return tips


def fp_sheet(base, cx, cy, w, h, rot, mk, z, seed, curl=(), torn=0.0):
    """A pasted poster: paper with a wandering edge, a corner or two folded off, curled corners (kept flat)."""
    rnd = random.Random(seed)
    with sub((cx, cy, 0), roll=rot):
        P = []
        C = [(-w, -h), (w, -h), (w, h), (-w, h)]
        for i in range(4):
            a, b = Vector(C[i]), Vector(C[(i + 1) % 4])
            for k in range(7):
                q = a.lerp(b, k / 7)
                if i == 0 and torn:
                    q.y += torn * h * (0.5 + 0.5 * math.sin(k * 2.3 + seed)) * (1 if k else 0.3)
                P.append((q.x + rnd.uniform(-0.004, 0.004), q.y + rnd.uniform(-0.004, 0.004)))
        noback(loft_rings(base, [[(x, y, z + 0.02) for (x, y) in P], [(x, y, z) for (x, y) in P]], mk, sharp=30))


def fp_text(base, s, size, cx, cy, z, mk, rot=0.0, d=0.0066, bold=0.03, res=2):
    with sub((cx, cy, 0), roll=rot):
        text_mesh(base, s, size, lambda u, v, w: (-u, v, z - w), d, mk, bold=bold, res=res)


def fp_stroke(base, P, r, z, mk, h=0.0066, taper=False):
    """A sprayed or chalked line along P [(x, y)], flat on the wall at depth z."""
    S_ = smooth_path([(x, y, 0.0) for (x, y) in P], 4) if len(P) > 2 else [(P[0][0], P[0][1], 0.0), (P[1][0], P[1][1], 0.0)]
    L, R = [], []
    for i, p in enumerate(S_):
        d = (Vector(S_[min(len(S_) - 1, i + 1)]) - Vector(S_[max(0, i - 1)])).normalized()
        n = Vector((-d.y, d.x, 0))
        q = r * (1 + 0.16 * math.sin(i * 2.7 + r * 900)) * (1 - 0.6 * i / len(S_) if taper else 1)
        L.append(Vector(p) + n * q)
        R.append(Vector(p) - n * q)
    loft_rings(base, [[(a.x, a.y, z + 0.012), (a.x, a.y, z - h), (b.x, b.y, z - h), (b.x, b.y, z + 0.012)] for (a, b) in zip(L, R)], mk, sharp=30)


def fence_panel():
    at()
    W = FPW
    # --- the wall ---------------------------------------------------------------------------------------------------
    rb("Bed", -W + 0.02, W - 0.02, 0.45, 5.66, -0.05, 0.08, 0.0, "fp_mort")
    o = rb("Footing", -W, W, 0.0, 0.5, -0.1, 0.1, 0.0, "fp_con")
    densify(o, 0.11)
    for v in o.data.vertices:            # a soft, chipped top edge
        p = b2g(v.co)
        if p.z < -0.09 and p.y > 0.45:
            c = 0.012 + 0.03 * max(0.0, N3((p.x * 4, 0, 1), 1.0, 5))
            v.co = V3((p.x, p.y - c, p.z + c * 0.9))
        elif p.z < -0.09:
            v.co = V3((p.x, p.y, p.z + 0.004 * N3(p, 6, 2)))
    paint_rules(o, [("fp_con2", lambda p, n: N3(p, 2.5, 5) - 0.1 + 0.5 * (p.y - 0.36), ["fp_con"]), ("fp_moss", lambda p, n: 0.1 + 0.16 * N3((p.x * 2.5, 0, 0), 1.0, 9) + 0.07 * N3(p, 9, 2) - p.y, ["fp_con", "fp_con2"])])
    prof = [(0.1, 5.638), (-0.085, 5.638), (-0.1, 5.653), (-0.1, 5.735), (-0.092, 5.755), (-0.02, 5.885), (0.0, 5.9), (0.02, 5.885), (0.1, 5.75)]
    for (x0, x1, sd) in ((-W, -0.637, 1), (-0.623, 0.635, 2), (0.649, W, 3)):      # coping stones
        n = 13
        o = loft_rings("Coping", [[(x0 + (x1 - x0) * i / n, y - (0.05 * max(0.0, N3((i * 0.7 + sd * 5, y, 0), 1.0, 8) - 0.15) if y > 5.7 else 0), z) for (z, y) in prof] for i in range(n + 1)], "fp_con", sharp=35)
        paint_rules(o, [("fp_con2", lambda p, n_: N3(p, 3, 6 + sd) - 0.12, ["fp_con"]), ("fp_moss", lambda p, n_: N3(p, 2.2, 12) + 0.25 * N3(p, 8, 2) - 0.2 + 0.4 * max(0.0, n_.y), ["fp_con", "fp_con2"])])
    for x in (-0.63, 0.642):
        rb("CopingJoint", x - 0.017, x + 0.017, 5.67, 5.845, -0.04, 0.04, 0.0, "fp_mort")
    for k in range(4):                   # weep holes, real ones, with a lip and a long stain
        x = -1.4 + k * 0.93
        rb("WeepHole", x - 0.032, x + 0.032, 0.3, 0.352, -0.108, -0.09, 0.002, "fp_dk")
        fp_stroke("WeepStain", [(x, 0.297), (x + 0.006, 0.2), (x - 0.004, 0.11 - 0.02 * (k % 2))], 0.024, -0.1005, "fp_rust", taper=True)
    _only = _os.environ.get("DRESS", "ABC")      # one at a time, to check it alone
    if "A" in _only:
        fp_dress_a()
    if "B" in _only:
        fp_dress_b()
    if "C" in _only:
        fp_dress_c()


def fp_dress_a():
    # --- DressA: ivy -------------------------------------------------------------------------------------------------
    fp_face("DressA", 1, ((-0.12, 0.12, 1.34, 1.74),))
    fp_ivy("DressA", -1.15, 0.42, 4.5, 11, leaves=170)
    fp_ivy("DressA", 1.0, 0.42, 2.9, 12, spread=0.5, leaves=110)
    with sub((0.0, 1.5, 0)):             # a garden gnome's face drawn on the wall peers out between
        fp_stroke("DressA", [(-0.06, 0.06), (0.0, 0.2), (0.06, 0.06), (-0.06, 0.06)], 0.0075, -0.0845, "fp_red")
        for s in (-1, 1):
            fp_stroke("DressA", [(s * 0.03, 0.03), (s * 0.03, 0.012)], 0.0085, -0.0845, "fp_chalk")
        fp_stroke("DressA", [(-0.055, 0.0), (-0.04, -0.07), (0.0, -0.11), (0.04, -0.07), (0.055, 0.0)], 0.0075, -0.0845, "fp_chalk")


def fp_dress_b():
    # --- DressB: posters -----------------------------------------------------------------------------------------------
    fp_face("DressB", 2, ((-1.36, 0.46, 1.08, 2.36), (0.02, 1.88, 3.62, 4.36)))
    Z = -0.0885
    fp_sheet("DressB", -1.0, 1.75, 0.3, 0.432, -3, "fp_pa", Z, 1)                        # a missing person, partly
    fp_text("DressB", "MISSING", 0.108, -0.99, 2.04, Z, "fp_red", -3)
    with sub((-1.0, 1.75, 0), roll=-3):      # the leg
        noback(loft_rings("DressB", [[(x, y, z) for (x, y) in [(-0.05, 0.17), (0.055, 0.17), (0.04, 0.02), (0.035, -0.1), (0.04, -0.135), (-0.1, -0.15), (-0.13, -0.12), (-0.11, -0.09), (-0.045, -0.07), (-0.03, 0.02)]] for z in (Z + 0.01, Z - 0.0066)], "fp_skin", sharp=30))
        noback(loft_rings("DressB", [[(x, y, z) for (x, y) in [(0.043, -0.06), (0.046, -0.142), (-0.104, -0.158), (-0.138, -0.12), (-0.115, -0.084), (-0.05, -0.06)]] for z in (Z + 0.018, Z - 0.0135)], "fp_ink", sharp=30))
    fp_text("DressB", "ONE LEG, LEFT", 0.062, -1.02, 1.505, Z, "fp_ink", -3)
    fp_text("DressB", "ANSWERS TO KEVIN", 0.043, -1.025, 1.415, Z, "fp_ink", -3)
    fp_sheet("DressB", -0.2, 2.02, 0.33, 0.3, 4, "fp_pa2", Z - 0.0062, 2)                # overlapping a blue one
    fp_sheet("DressB", 0.12, 1.5, 0.31, 0.36, 1, "fp_pa3", Z, 3, torn=0.35)
    fp_text("DressB", "YARD SALE", 0.094, -0.2, 2.182, Z - 0.0062, "fp_ink", 4)
    fp_text("DressB", "EVERYTHING MUST", 0.054, -0.195, 2.05, Z - 0.0062, "fp_ink", 4)
    fp_text("DressB", "GO AWAY", 0.095, -0.19, 1.91, Z - 0.0062, "fp_red", 4)
    fp_text("DressB", "WE ARE", 0.085, 0.12, 1.62, Z, "fp_ink", 1)
    fp_text("DressB", "PROBABLY FINE", 0.056, 0.12, 1.52, Z, "fp_red", 1)
    fp_text("DressB", "- THE MAYOR", 0.048, 0.06, 1.43, Z, "fp_ink", 1)
    for (x, y, r) in ((-1.28, 2.14, 40), (-0.72, 2.17, -50), (0.4, 1.83, -40), (-0.53, 2.3, 48)):        # tape
        with sub((x, y, 0), roll=r):
            rb("DressB", -0.055, 0.055, -0.018, 0.018, -0.1045, -0.088, 0.0, "fp_tape")
    for (t_, sz, x, y, mk) in (("BRICKS", 0.36, 0.95, 4.05, "fp_tag"), ("ARE JUST SHY ROCKS", 0.15, 0.95, 3.72, "fp_tag2")):
        with sub((x, y, 0), roll=3):
            text_mesh("DressB", t_, sz, lambda u, v, w: (-u, v, -0.076 - w), 0.0135, mk, bold=0.045, res=4)
    for (x, y, l) in ((1.4, 3.92, 0.1), (0.62, 3.88, 0.07), (0.98, 3.9, 0.085)):      # runs
        fp_stroke("DressB", [(x, y), (x + 0.003, y - l)], 0.009, -0.0815, "fp_tag")


def fp_dress_c():
    # --- DressC: the sign and the count ----------------------------------------------------------------------------------
    fp_face("DressC", 3, ((-1.72, 0.9, 1.5, 2.54), (0.2, 1.06, 3.74, 4.46), (-1.55, -0.45, 3.4, 5.6)))
    loft_rings("DressC", [[(x, y, z) for (x, y) in rrect(0.0, 0.86, 1.88, 2.5, 0.05, 5)] for z in (-0.07, -0.0895)], "fp_wh", sharp=30)
    loft_rings("DressC", [[(x, y, z) for (x, y) in rrect(0.032, 0.828, 2.27, 2.468, 0.03, 4)] for z in (-0.085, -0.0965)], "fp_sign", sharp=30)
    fp_text("DressC", "NO EXIT", 0.15, 0.43, 2.37, -0.0965, "fp_wh", d=0.0064, bold=0.04, res=3)
    fp_text("DressC", "NO ENTRY EITHER", 0.073, 0.43, 2.17, -0.0895, "fp_ink", d=0.0064, res=3)
    fp_text("DressC", "FRANKLY, WE ARE AS", 0.05, 0.43, 2.06, -0.0895, "fp_ink", d=0.0064)
    fp_text("DressC", "STUCK AS YOU ARE", 0.05, 0.43, 1.98, -0.0895, "fp_ink", d=0.0064)
    for (x, y) in ((0.05, 1.93), (0.81, 1.93)):
        tb("DressC", (x, y, -0.085), (x, y, -0.0985), 0.0135, "fp_bolt", 10)
        fp_stroke("DressC", [(x, y - 0.06), (x + 0.005, y - 0.25), (x - 0.003, y - 0.42 - x * 0.1)], 0.015, -0.082, "fp_rust", taper=True)
    rnd = random.Random(5)
    for j in range(3):                   # the days, in fives
        for i in range(6 - j):
            x, y = -0.35 - i * 0.215, 2.42 - j * 0.25
            for q in range(4 if (i, j) != (3, 2) else 2):
                fp_stroke("DressC", [(x - q * 0.034, y + rnd.uniform(-0.01, 0.01)), (x - q * 0.034 + rnd.uniform(-0.01, 0.01), y - 0.16)], 0.0065, -0.0825, "fp_chalk")
            if (i, j) != (3, 2):
                fp_stroke("DressC", [(x + 0.03, y - 0.14), (x - 0.135, y - 0.03)], 0.0065, -0.0885, "fp_chalk", h=0.0075)
    fp_text("DressC", "OK I LOST COUNT", 0.105, -1.0, 1.62, -0.0825, "fp_chalk", 2, bold=0.0)
    S_ = [(-1.5, 5.5), (-1.32, 5.2), (-1.36, 4.9), (-1.1, 4.6), (-1.12, 4.3), (-0.85, 4.0), (-0.88, 3.7), (-0.7, 3.45)]
    fp_stroke("DressC", S_, 0.02, -0.0815, "fp_dk", taper=True)
    fp_stroke("DressC", [(-1.1, 4.6), (-0.86, 4.55), (-0.7, 4.4), (-0.5, 4.42)], 0.013, -0.0815, "fp_dk", taper=True)
    P = [(0.62 + 0.36 * (1 + 0.14 * N3((math.cos(a) * 2, math.sin(a) * 2, 0), 1.0, 3)) * math.cos(a), 4.1 + 0.3 * (1 + 0.2 * N3((math.cos(a) * 2, math.sin(a) * 2, 4), 1.0, 3)) * math.sin(a)) for a in [2 * math.pi * i / 40 for i in range(40)]]
    loft_rings("DressC", [[(0.62 + (x - 0.62) * f, 4.1 + (y - 4.1) * f, z) for (x, y) in P] for (f, z) in ((1.0, -0.07), (0.985, -0.09), (0.94, -0.0945))], "fp_rend", sharp=60)
    for (P_, r) in (([(0.48, 4.18), (0.48, 4.14)], 0.02), ([(0.75, 4.18), (0.75, 4.14)], 0.02), ([(0.43, 4.03), (0.52, 3.95), (0.62, 3.93), (0.72, 3.95), (0.81, 4.03)], 0.012)):        # somebody cheered it up
        fp_stroke("DressC", P_, r, -0.0945, "fp_ink")
