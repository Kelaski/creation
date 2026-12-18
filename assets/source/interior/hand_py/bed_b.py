# bed_b: a motel room's single. A buttoned teal vinyl headboard (its split taped over), a box spring on a
# steel frame, the mattress sunken in the middle and slashed open with its springs out, the flowered
# bedspread dragged off one way and the sheet the other. The cloth tools are bed.py's.
exec(open(ROOT + "assets/source/interior/hand_py/bed.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"bb_vin": "bronze", "bb_btn": "brass", "bb_foam": "wall_mustard", "bb_tape": "steel_lt", "bb_wood": "wood_dk", "bb_box": "denim", "bb_steel": "steel_dk", "bb_cup": "iron", "bb_mat": "wall_cream", "bb_side": "sky",
                     "bb_cord": "denim", "bb_spot": "cardboard", "bb_spot2": "wall_mustard", "bb_pit": "soil", "bb_hole": "black", "bb_coil": "steel_dk", "bb_sheet": "white", "bb_grime": "stone_dk", "bb_bg": "trim_brown", "bb_pet": "orange", "bb_pet2": "amber",
                     "bb_eye": "maroon", "bb_back": "wood", "bb_hem": "amber", "bb_case": "paper"}))


def bb_headboard():
    """Diamond-buttoned vinyl over a board: creases run from button to button."""
    DX, DY, Y0, Y1, XM, RC = 0.18, 0.125, 0.36, 0.985, 0.54, 0.13
    nx, ny = 36, 15

    def rnd_(x, y):       # the square top corners drawn in to a round
        a, b = (abs(x) - XM + RC) / RC, (y - Y1 + RC) / RC
        if a <= 0 or b <= 0:
            return x, y
        return math.copysign(XM - RC + RC * a * math.sqrt(1 - b * b / 2), x), Y1 - RC + RC * b * math.sqrt(1 - a * a / 2)

    def ab(x, y):
        return x / DX + (y - 0.485) / (2 * DY), x / DX - (y - 0.485) / (2 * DY)
    bm = bmesh.new()
    F, Z = [], {}
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = -XM + 2 * XM * i / nx, Y0 + (Y1 - Y0) * j / ny
            A, B = ab(x, y)
            puff = (abs(math.sin(math.pi * A)) * abs(math.sin(math.pi * B))) ** 0.42
            e = min(XM - abs(x), Y1 - y, (y - Y0) + 0.02)
            z = 0.962 - 0.012 * min(1.0, e / 0.03) - 0.046 * puff * min(1.0, e / 0.05)
            Z[(i, j)] = z
            row.append(bm.verts.new(V3(rnd_(x, y) + (z,))))
        F.append(row)
    for j in range(ny):
        for i in range(nx):
            q = (F[j][i], F[j][i + 1], F[j + 1][i + 1], F[j + 1][i])
            lo_ = Z[(i, j)] + Z[(i + 1, j + 1)] > Z[(i + 1, j)] + Z[(i, j + 1)]      # the deeper diagonal is the crease
            for t in (((0, 2, 1), (0, 3, 2)) if lo_ else ((0, 3, 1), (1, 3, 2))):
                bm.faces.new([q[k] for k in t])
    rim = F[0][:] + [F[j][nx] for j in range(1, ny + 1)] + F[ny][::-1][1:] + [F[j][0] for j in range(ny - 1, 0, -1)]
    bk = [bm.verts.new((v.co.x, g2b((0, 0, 1.0))[1], v.co.z)) for v in rim]
    for k in range(len(rim)):
        l = (k + 1) % len(rim)
        bm.faces.new((rim[k], rim[l], bk[l], bk[k]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.faces.new(bk)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    P_ = [tuple(b2g(v.co) - Vector((0, 0, 0.002))) for v in rim]
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    o = obj_from("Headboard", bm, ["bb_vin"], sharp=70)
    tear = lambda p, *_n: 1 - math.hypot((p.x - 0.27 + (p.y - 0.74) * 0.5) / 0.035, (p.y - 0.74) / 0.11) + 0.5 * N3(p, 16, 3) if p.z < 0.965 else -1.0
    densify(o, 0.075)
    paint_rules(o, [("bb_foam", tear, ["bb_vin"]), ("bb_bg", lambda p, *_n: 0.045 * (1 + N3(p, 9, 2)) - (p.y - Y0), ["bb_vin"])])
    sweep_tube("HeadWelt", [p for k, p in enumerate(P_) if k % 3 == 0 or (p[1] > 0.83 and abs(p[0]) > 0.38)], 0.0085, "bb_vin", 5, closed=True)
    for j in range(-1, 5):
        for i in range(-3, 4):
            x, y = (i + (0.5 if j % 2 else 0)) * DX, 0.485 + j * DY
            if abs(x) < XM - 0.04 and 0.5 < y < Y1 - 0.04 and (i, j) != (1, 2):
                revolve("HeadButton", [(-0.004, 0.0), (-0.004, 0.0125), (0.003, 0.0125), (0.008, 0.007), (0.009, 0.0)], rnd_(x, y) + (0.948,), "z", "bb_btn", 6, deform=lambda p, i_, k_: (p[0], p[1], 2 * 0.948 - p[2]))
    surf = mathutils.bvhtree.BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    for (cx, cy, a, ln) in ((0.272, 0.775, 12, 0.085), (0.277, 0.7, -20, 0.08)):       # tape over the split
        R, ca, sa = [], math.cos(math.radians(a)), math.sin(math.radians(a))
        for k in range(9):
            row = []
            for w in (-0.023, 0.0, 0.023):
                x, y = cx + ca * ln * (k / 4 - 1) - sa * w, cy + sa * ln * (k / 4 - 1) + ca * w
                hit = surf.ray_cast(g2b((x, y, 0.8)), g2b((0, 0, 1)))[0]
                row.append((x, y, (b2g(hit).z if hit else 0.95) - 0.0065))
            R.append(row)
        for q in (0, 1):      # pulled taut across the creases
            for k in range(1, 8):
                for w in range(3):
                    zz = min(R[k][w][2], (R[k - 1][w][2] + R[k + 1][w][2]) / 2)
                    R[k][w] = (R[k][w][0], R[k][w][1], zz)
        bm = skin(R, closed=False)
        if sum(b2g(f.normal).z for f in bm.faces) > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        thicken(obj_from("HeadTape", bm, ["bb_tape"], sharp=80), 0.003)
    rb("HeadBack", -0.47, 0.47, 0.4, 0.935, 0.994, 1.012, 0.004, "bb_wood")
    for s in (-1, 1):
        rb("HeadLeg", s * 0.36 - 0.035, s * 0.36 + 0.035, 0.0, 0.6, 0.982, 1.018, 0.006, "bb_wood")


def bb_flowers(W, L):
    """The print: big six-petalled blooms in staggered rows, each petal a round lobe. Returns the outlines
    to cut into the cloth and the key at any point of it."""
    P_, C = 0.42, []
    for j in range(-3, 4):
        for i in range(-3, 4):
            x, y = (i + (0.5 if j % 2 else 0.0)) * P_, j * P_ * 0.82
            if abs(x) < W / 2 + 0.12 and abs(y) < L / 2 + 0.12:
                C.append((x, y, i * 0.9 + j * 1.7))

    def lobes(q, d, a):       # the outer edge of six circles of radius a, d out from the middle
        q = (q + math.pi / 6) % (math.pi / 3) - math.pi / 6
        return d * math.cos(q) + math.sqrt(max(0.0, a * a - (d * math.sin(q)) ** 2))
    rings = (("bb_eye", lambda q: 0.041, 14), ("bb_pet2", lambda q: lobes(q, 0.056, 0.037), 30), ("bb_pet", lambda q: lobes(q, 0.096, 0.058), 48))
    H = 0.028
    a, b, n = W / 2 - H, L / 2 - H, 18
    lines = [[(-a + 2 * a * i / n, -b) for i in range(n)] + [(a, -b + 2 * b * i / n) for i in range(n)] + [(a - 2 * a * i / n, b) for i in range(n)] + [(-a, b - 2 * b * i / n) for i in range(n)]]
    for (x, y, t) in C:
        for (_k, f, n) in rings:
            # starts on a joint between two petals, so the notches stay sharp
            lines.append([(x + f(q) * math.cos(q + t), y + f(q) * math.sin(q + t)) for q in [math.pi / 6 + 2 * math.pi * i / n for i in range(n)]])

    def key(u, v):
        if min(W / 2 - abs(u), L / 2 - abs(v)) < H:
            return "bb_hem"
        for (x, y, t) in C:
            r, q = math.hypot(u - x, v - y), math.atan2(v - y, u - x) - t
            for (k, f, _n) in rings:
                if r < f(q) - 2e-4:
                    return k
        return "bb_bg"
    return lines, key


def bed_b():
    at()
    bb_headboard()
    # --- the steel frame and the box spring
    for s in (-1, 1):
        beam("FrameRail", (s * 0.478, 0.149, -0.95), (s * 0.478, 0.149, 0.965), l_poly(0.03, 0.043, 0.007), (-s, 0, 0), "bb_steel", v=(0, 1, 0), rust_=(3 + s, 0.05), L=0.5)
        for z in (-0.82, 0.05, 0.85):
            tb("FrameLeg", (s * 0.43, 0.02, z), (s * 0.43, 0.16, z), 0.014, "bb_steel", 8)
            revolve("Glide", [(0.0, 0.0), (0.0, 0.028), (0.01, 0.03), (0.03, 0.019), (0.034, 0.0)], (s * 0.43, 0, z), "y", "bb_cup", 8)
    for z in (-0.82, 0.05, 0.85):
        rb("FrameBar", -0.47, 0.47, 0.137, 0.1495, z - 0.018, z + 0.018, 0.0, "bb_steel")
    flat = lambda p: Vector((p.x + 0.003 * N3(p, 4, 2), p.y, p.z + 0.004 * N3(p, 4, 6)))
    bx_ = mattress("BoxSpring", 0.468, 0.16, 0.322, -0.965, 0.935, 0.022, [-0.3, 0.0, 0.3], 10, flat, "bb_box", cord="bb_mat", cr=0.0088, bottom=False)
    densify(bx_, 0.12)
    paint_rules(bx_, [("bb_grime", lambda p, n: 0.2 + 0.05 * N3(p, 6, 3) - p.y, ["bb_box"]), ("bb_spot", lambda p, n: p.y - 0.322 + 0.14 * math.exp(-((p.z + 0.5 + 0.5 * max(0.0, p.x)) / 0.22) ** 2) * (1 + 0.8 * N3(p, 9, 4)), ["bb_box"])])
    # --- the mattress
    SC = (0.1, 0.02)

    def cutf(x, z):       # the slash: an almond with a ragged edge
        a = (z - SC[1]) / 0.25
        return (1 - a * a) * 0.052 * (1 + 0.5 * N3((x * 12, 0, z * 12), 1.0, 5)) - abs(x - SC[0] - 0.12 * (z - SC[1]) - 0.012 * math.sin(z * 19))

    def put(p):
        hol = 0.105 * math.exp(-((p.x + 0.02) / 0.3) ** 2 - ((p.z - 0.06) / 0.42) ** 2)
        w = max(0.0, min(1.0, (p.y - 0.36) / 0.12))
        tuft = sum(math.exp(-((p.x - a) ** 2 + (p.z - b) ** 2) / 0.0018) for a in (-0.3, -0.1, 0.1, 0.3) for b in (-0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75))
        bulge = 0.012 * math.exp(-((p.z - 0.06) / 0.4) ** 2) * math.copysign(1, p.x) * (1 if abs(p.x) > 0.4 else 0)
        return Vector((p.x + bulge, p.y - w * (hol + 0.013 * tuft - 0.01 * N3((p.x * 5, 1, p.z * 5), 1.0, 7)), p.z + 0.01 * N3((p.x * 3, 1, 4), 1.0, 2)))
    cols = [-0.425 + 0.05 * i for i in range(1, 17)]
    ma = mattress("Mattress", 0.47, 0.327, 0.53, -0.955, 0.925, 0.045, cols, 20, put, "bb_mat", cord="bb_cord", bottom=False, side="bb_side")
    paint_rules(ma, [("bb_spot", stain((-0.12, 0.12), 0.27, 0.36, 4, 0.5, 5), ["bb_mat"]), ("bb_spot2", stain((-0.12, 0.12), 0.225, 0.31, 4, 0.5, 5), ["bb_spot"]),
                     ("bb_spot", stain((0.3, 0.52), 0.1, 0.08, 9), ["bb_mat"])])
    fine(ma, lambda p: cutf(p.x, p.z) - 0.004 if p.y > 0.36 else 1.0, 0.028, 0.008)
    depth = lambda x, z: 0.085 * min(1.0, max(0.0, cutf(x, z) / 0.014)) ** 0.7
    for v in ma.data.vertices:
        p = b2g(v.co)
        if p.y > 0.36:
            v.co = g2b((p.x, max(0.34, p.y - depth(p.x, p.z) + 0.012 * max(0.0, 1 - abs(cutf(p.x, p.z) + 0.012) / 0.02)), p.z))
    top_ = lambda k: (lambda p, *_n: cutf(p.x, p.z) - k if p.y > 0.33 else -1.0)
    keep = ["bb_mat", "bb_spot", "bb_spot2"]
    paint_rules(ma, [("bb_foam", top_(0.001), keep), ("bb_pit", top_(0.012), ["bb_foam"]), ("bb_hole", top_(0.02), ["bb_pit"])])
    ma.data.set_sharp_from_angle(angle=math.radians(62))
    ty = lambda x, z: put(Vector((x, 0.53, z))).y
    L_ = []       # the torn ticking rolled back along the cut
    for k in range(30):
        a = 2 * math.pi * k / 30
        z = SC[1] + 0.245 * math.sin(a)
        xm_ = SC[0] + 0.12 * (z - SC[1]) + 0.012 * math.sin(z * 19)
        x = xm_
        while cutf(x, z) > -0.002 and abs(x - xm_) < 0.12:
            x += math.copysign(0.002, math.cos(a))
        L_.append((x, ty(x, z) + 0.011 + 0.004 * math.sin(k * 2.3), z))
    sweep_tube("SlashLip", L_, 0.0075, "bb_mat", 4, closed=True)
    for (x, z, h, r, lx, lz, n) in ((0.1, 0.06, 0.235, 0.033, 0.07, -0.03, 5), (0.083, -0.07, 0.12, 0.03, -0.02, -0.03, 3.5), (0.12, 0.17, 0.15, 0.031, -0.03, 0.05, 4)):
        coil3("MattressCoil", (x, 0.36, z), (x + lx, 0.36 + h, z + lz), r, n, 0.0042, "bb_coil", 3, 8, r1=r * 0.82)
    rnd = random.Random(4)
    for k in range(5):      # stuffing
        z = SC[1] + rnd.uniform(-0.2, 0.2)
        x = SC[0] + 0.12 * (z - SC[1]) + rnd.choice((-1, 1)) * rnd.uniform(0.03, 0.06)
        r = rnd.uniform(0.014, 0.026)
        ball3("Stuffing", (x, ty(x, z) + 0.006, z), r, "bb_foam", 7, 0.75, rings=4)
    pl = pillow("Pillow", (-0.13, 0.68), 0.3, 0.17, 0.12, -13, ty, "bb_case", 9, dent=(0.1, -0.1, 0.55), soil=("bb_spot2", 0.75))
    rails = [(s * 0.478 - 0.03, s * 0.478 + 0.004, 0.14, 0.2, -0.955, 0.97) for s in (-1, 1)]
    # --- the sheet, trailing off to the left
    W, L = 0.86, 0.92
    R = _rot(-8)

    def lay_(u, v):
        v, n = gathered(v, 1.0, 0.03, 0.2, u)
        q = R @ Vector((u, 0, v * 0.92))
        return over_edge(q.x - 0.56, 0.575, q.z + 0.16, 0.475, 0.53, n)
    S_ = drape(W, L, lay_, [ma, bx_, pl], bend=6.0, mass=0.2, gap=0.009, block=rails)
    sh = sheet("Sheet", S_, W, L, 16, 19, "bb_sheet", t=0.006, hide=[ma], near=0.025,
               rules=[("bb_grime", lambda u, v: -0.3 - u + 0.07 * N3((u, 0, v), 6, 2), ["bb_sheet"])])
    # --- the bedspread, dragged off the foot to the right
    W2, L2 = 1.2, 1.12
    R2 = _rot(-14)

    def lay2(u, v):
        v, n = gathered(v, 3.0, 0.02, 0.22, u)
        q = R2 @ Vector((u, 0, v))
        return (q.x + 0.17, 0.6 + n, q.z - 0.73)
    S2 = drape(W2, L2, lay2, [ma, bx_, sh], frames=70, bend=12.0, friction=60.0, gap=0.012, block=rails, wall=3.0, squeeze=((0.49, 0.565), (0.98, 1.05)))
    lines, key = bb_flowers(W2, L2)
    sheet("Bedspread", S2, W2, L2, 19, 18, "bb_bg", t=0.009, back="bb_back", hide=[ma], near=0.032, lines=lines, key_at=key)
    colbox(0, -0.52, 0.52, 0.0, 0.57, -1.0, 1.0)
    colbox(1, -0.52, 0.52, 0.57, 0.95, 0.95, 1.01)
