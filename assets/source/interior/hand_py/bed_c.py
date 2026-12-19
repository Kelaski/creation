# bed_c: the bed in the flats over the laundromat, the one somebody still sleeps in. Turned posts and
# spindles, a patchwork quilt turned back, two pillows that don't match, a book left open; one leg broke
# off and a brick and five books stand in for it. The cloth tools are bed.py's.
exec(open(ROOT + "assets/source/interior/hand_py/bed.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"bc_w": "wood", "bc_dk": "wood_dk", "bc_raw": "wood_lt", "bc_sh": "paper", "bc_sh2": "stone", "bc_sash": "wall_cream", "bc_back": "denim", "bc_q1": "red_dk", "bc_q2": "navy", "bc_q3": "amber", "bc_q4": "green_deep",
                     "bc_q5": "copper", "bc_q6": "sky", "bc_p1": "maroon", "bc_p2": "wall_mustard", "bc_p2s": "green_deep", "bc_brick": "brick_dk", "bc_b1": "green_deep", "bc_b2": "red_dk", "bc_b3": "navy", "bc_b4": "amber", "bc_b5": "purple", "bc_page": "cardboard", "bc_gold": "brass"}))


def bc_post(x, z, h, y0=0.0):
    P_ = [(0.0, 0.0), (0.0, 0.02), (0.03, 0.026), (0.1, 0.03), (0.17, 0.023), (0.185, 0.033), (0.2, 0.033), (0.215, 0.026), (0.25, 0.034), (0.44, 0.034), (0.46, 0.024), (0.475, 0.033), (0.49, 0.024),
          (0.6 * h + 0.13, 0.029), (h - 0.135, 0.021), (h - 0.12, 0.034), (h - 0.107, 0.034), (h - 0.093, 0.016), (h - 0.084, 0.021), (h - 0.07, 0.031), (h - 0.052, 0.036), (h - 0.034, 0.0355), (h - 0.017, 0.028), (h - 0.005, 0.015), (h, 0.0)]
    if y0:      # broken off: pale splinters below
        P_ = [(y0 + 0.02, 0.0), (y0 + 0.012, 0.018), (y0, 0.03), (y0 + 0.03, 0.034)] + [q for q in P_ if q[0] > y0 + 0.05]
    o = revolve("Post", P_, (x, 0, z), "y", "bc_w", 16, deform=(lambda p, i, k: (p[0], p[1] + (0.016 * math.sin(i * 2.4) if k in (1, 2) else 0.0), p[2])) if y0 else None, sharp=62)
    densify(o, 0.16)
    paint_rules(o, [("bc_dk", lambda p, n: 0.045 + 0.04 * N3((p.x * 12, p.y * 4, p.z * 12), 1.0, 5 + x * 9 + z) - p.y, ["bc_w"])] + ([("bc_raw", lambda p, n: y0 + 0.022 - p.y, ["bc_w", "bc_dk"])] if y0 else []))
    return o


def bc_spindle(x, z, y0, y1):
    h = y1 - y0
    revolve("Spindle", [(0.0, 0.0), (0.0, 0.009), (h * 0.2, 0.0085), (h * 0.42, 0.013), (h * 0.5, 0.017), (h * 0.58, 0.013), (h * 0.8, 0.0085), (h, 0.009), (h, 0.0)], (x, y0, z), "y", "bc_w", 10, sharp=75)


def bc_book(c, w, h, d, yaw, mk, roll=0.0):
    """A closed book lying flat at c: boards, a rounded spine, the page block set in."""
    with sub(c, yaw=yaw, roll=roll):
        t = 0.0066
        rb("BookBoard", -w, w, 0.0, t, -d, d, 0.0, mk)
        rb("BookBoard", -w, w, h - t, h, -d, d, 0.0, mk)
        noback(noback(rb("BookPages", -w + 0.004, w - 0.006, t - 0.001, h - t + 0.001, -d + 0.006, d - 0.006, 0.0, "bc_page"), (0, 1, 0)), (0, -1, 0))
        sec = [(-w + 0.006, 0.0), (-w - 0.004, h * 0.12), (-w - 0.0075, h * 0.5), (-w - 0.004, h * 0.88), (-w + 0.006, h)]
        zs = (-d, -d * 0.66, -d * 0.5, d * 0.5, d * 0.66, d)
        for k in range(5):       # gold bands between the cloth
            loft_rings("BookSpine", [[(x, y, z) for (x, y) in sec] for z in zs[k:k + 2]], "bc_gold" if k % 2 else mk, sharp=60)


def bc_quilt(i, j):
    """The quilt's paint by cell: blocks of 4 x 4 between sashes one cell wide."""
    a, b = i % 5, j % 5
    if a == 0 or b == 0:
        return "bc_q1" if a == 0 and b == 0 else "bc_sash"
    bi, bj = i // 5, j // 5
    rnd = random.Random(bi * 31 + bj * 17 + 5)
    A, B = rnd.sample(["bc_q1", "bc_q2", "bc_q3", "bc_q4", "bc_q5", "bc_q6"], 2)
    kind = (bi + 2 * bj) % 3
    p, q = a - 1, b - 1
    if (bi, bj) == (2, 3):
        return "bc_p1"                                    # a worn block replaced by one plain patch
    if kind == 0:                                          # pinwheel
        qp, qq, r, s = p // 2, q // 2, p % 2, q % 2
        if (qp + qq) % 2 == 0:
            k1, k2 = (A, "bc_sash") if qp == 0 else ("bc_sash", A)
            return (k1, k2, False) if r == s else (k1 if r > s else k2)
        k1, k2 = ("bc_sash", A) if qp == 1 else (A, "bc_sash")
        return (k1, k2, True) if r + s == 1 else (k1 if r + s == 0 else k2)
    if kind == 1:                                          # four patch
        return A if (p // 2 + q // 2) % 2 else B
    return A if 0 < p < 3 and 0 < q < 3 else ("bc_sash" if (p in (0, 3)) and (q in (0, 3)) else B)


def bed_c():
    at()
    PX, PZ = 0.487, 0.972
    hit = [bc_post(-PX, PZ, 0.985), bc_post(PX, PZ, 0.985), bc_post(PX, -PZ, 0.72), bc_post(-PX, -PZ, 0.72, 0.262)]
    for (z, ys) in ((PZ, (0.44, 0.815)), (-PZ, (0.36, 0.6))):
        for y in ys:
            rod("Rail", [(-PX, y, z), (-0.2, y, z), (0.2, y, z), (PX, y, z)], 0.0165, "bc_w", 12)
        for i in range(6):
            x = -0.36 + 0.144 * i
            if z < 0 and i == 4:      # one is gone: only its stub
                tb("Spindle", (x, ys[0], z), (x + 0.004, ys[0] + 0.045, z), 0.009, "bc_raw", 8, r1=0.005)
                continue
            bc_spindle(x, z, ys[0] + 0.006, ys[1] - 0.006)
    N_ = 16       # the crest over the head: a low arch with ears
    top = lambda u: 0.872 + 0.062 * math.cos(u * math.pi / 2) ** 0.8 + 0.012 * math.cos(u * math.pi * 3) * (1 - abs(u))
    P_ = [(-0.47 + 0.94 * i / N_, 0.816) for i in range(N_ + 1)] + [(0.47 - 0.94 * i / N_, top(1 - 2 * i / N_)) for i in range(N_ + 1)]
    for (k0, k1, z0, z1) in ((1.0, 1.0, PZ - 0.011, PZ + 0.011),):
        o = slab("Crest", P_, lambda u, v, w: (u, v, w), z0, z1, "bc_w")
    densify(o, 0.08)
    paint_rules(o, [("bc_dk", lambda p, n: N3((p.x * 2.5, p.y * 30, 0), 1.0, 8) - 0.3, ["bc_w"])])
    sides = []
    for s in (-1, 1):
        sides.append(board("SideRail", (s * 0.462, 0.3, -PZ + 0.01), (s * 0.462, 0.3, PZ - 0.01), 0.115, 0.026, (s, 0, 0), "bc_w", "bc_dk", seed=3 + s, level=-0.1, L=0.22))
    for z in (-0.75, -0.3, 0.2, 0.7):
        rb("Slat", -0.45, 0.45, 0.268, 0.286, z - 0.04, z + 0.04, 0.0, "bc_raw")
    # --- the mattress in its sheet

    def put(p):
        w = max(0.0, min(1.0, (p.y - 0.33) / 0.1))
        body = 0.04 * math.exp(-((p.x + 0.06) / 0.2) ** 2 - ((p.z + 0.0) / 0.6) ** 2)
        wr = 0.007 * math.sin(p.x * 26 + 5 * N3((p.x * 3, 0, p.z * 3), 1.0, 2) + p.z * 9) * max(0.0, min(1.0, (p.z - 0.15) * 4))
        return Vector((p.x, p.y - w * (body - wr) + 0.008 * N3((p.x * 4, 1, p.z * 4), 1.0, 5) * w, p.z))
    ma = mattress("Mattress", 0.441, 0.288, 0.49, -0.935, 0.935, 0.05, [-0.39 + 0.065 * i for i in range(1, 12)], 22, put, "bc_sh", cord="bc_sh2", bottom=False)
    ty = lambda x, z: put(Vector((x, 0.49, z))).y
    p1 = pillow("Pillow", (0.04, 0.62), 0.3, 0.165, 0.125, 5, ty, "bc_p2", 3, stripe=lambda i: i % 4 == 1, dent=(-0.15, 0.0, 0.55), soil=("bc_p2s", 0.0, "bc_p2s"))
    with sub((-0.13, ty(-0.13, 0.82) + 0.005, 0.79), pitch=-66, yaw=-4):      # the other one propped up on the spindles
        p2 = pillow("PillowUp", (0.0, 0.0), 0.27, 0.16, 0.15, 0, lambda x, z: 0.0, "bc_p1", 7, dent=(0.1, -0.1, 0.4))
    # --- the quilt, its head end turned back
    nu, nv = 31, 36
    W, L = 0.0425 * nu, 0.0425 * nv
    R = _rot(-4)

    def lay_(u, v):
        v, n = gathered(v, 5.0, 0.014, 0.3, u)
        v, y = fold_back(v, 0.46, 0.034)
        q = R @ Vector((u, 0, v))
        return over_edge(q.x - 0.03, 0.535 + y, q.z - 0.2, 0.46, 0.514, n + 0.35 * y)      # the turned part hangs outside the rest
    S_ = drape(W, L, lay_, [ma, p1] + sides + hit, bend=30.0, mass=0.6, gap=0.011, selfd=0.012, step=0.0425, block=[(s * 0.462 - 0.013, s * 0.462 + 0.016, 0.24, 0.36, -0.96, 0.96) for s in (-1, 1)], zwall=(-0.965, 1.0))
    seam = (0, 1, 3)
    puff = lambda i, j: 0.0035 * ((i % 5 not in seam) + (j % 5 not in seam)) * (1 if 0 < i < nu and 0 < j < 26 else 0)       # not in the part turned over
    qu = sheet("Quilt", S_, W, L, nu, nv, "bc_sash", t=0.011, back="bc_back", color=bc_quilt, puff=puff, hide=[ma], near=0.036, edge="bc_q1")
    # --- a book face down where the reader left it
    surf = mathutils.bvhtree.BVHTree.FromObject(qu, bpy.context.evaluated_depsgraph_get())
    c = (0.22, -0.3)
    hy = max(b2g(surf.ray_cast(g2b((c[0] + a, 1.5, c[1] + b)), g2b((0, -1, 0)))[0]).y for a in (-0.09, 0, 0.09) for b in (-0.07, 0, 0.07))
    with sub((c[0], hy, c[1]), yaw=24):
        for s in (-1, 1):
            with sub((0, 0.038, 0), roll=-s * 22):
                rb("OpenCover", min(0, s * 0.098), max(0, s * 0.098), 0.0, 0.0066, -0.073, 0.073, 0.0, "bc_b2")
                rb("OpenPages", min(s * 0.013, s * 0.092), max(s * 0.013, s * 0.092), -0.011, 0.0005, -0.068, 0.068, 0.0, "bc_page")
        tb("OpenSpine", (0, 0.037, -0.073), (0, 0.037, 0.073), 0.008, "bc_b2", 10)
    # --- what holds up the fourth corner
    X, Z = -0.478, -0.955
    rb("Brick", X - 0.052, X + 0.085, 0.0, 0.064, Z - 0.05, Z + 0.055, 0.005, "bc_brick")
    y = 0.064
    for (h, w, d, yaw, mk) in ((0.048, 0.07, 0.056, 8, "bc_b3"), (0.034, 0.066, 0.054, -10, "bc_b2"), (0.044, 0.064, 0.05, 172, "bc_b4"), (0.03, 0.06, 0.052, 5, "bc_b1"), (0.04, 0.056, 0.046, -6, "bc_b5")):
        bc_book((X + 0.004, y, Z + 0.002), w, h, d, yaw, mk)
        y += h + 0.0002
    with sub((-0.3, 0.033, -0.62), yaw=34):       # the leg that broke off
        revolve("BrokenLeg", [(-0.11, 0.0), (-0.11, 0.02), (-0.08, 0.026), (-0.02, 0.031), (0.045, 0.023), (0.06, 0.033), (0.085, 0.033), (0.1, 0.028), (0.135, 0.02), (0.12, 0.0)], (0, 0, 0), "z", "bc_w", 14,
                deform=lambda p, i, k: (p[0], p[1], p[2] + (0.02 * math.sin(i * 2.4) if k == 8 else 0.0)))
    colbox(0, -0.52, 0.52, 0.0, 0.57, -1.0, 1.0)
    colbox(1, -0.52, 0.52, 0.57, 0.95, 0.95, 1.01)
