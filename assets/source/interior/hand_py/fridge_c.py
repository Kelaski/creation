# fridge_c: the firehouse kitchen's 1970s top-freezer, harvest gold with wood-look handles. The crew
# chained it shut: two turns of chain through the handle, a padlock, the chore list and a warning
# about the chief's chili. Both doors are shut, so no light. 0.8 x 1.8 x 0.7 m, front to -z.
COLORS.update(roles({"fc_paint": "brass", "fc_fade": "wall_mustard", "fc_gask": "rubber", "fc_dk": "gunmetal", "fc_ch": "steel_lt", "fc_st": "steel", "fc_wood": "wood_dk", "fc_wood2": "wood",
                     "fc_paper": "paper", "fc_ink": "black", "fc_red": "red_dk", "fc_navy": "navy", "fc_brass": "brass", "fc_tape": "steel_lt", "fc_grn": "green_deep", "fc_tin": "steel_dk", "fc_or": "orange"}))


def fridge_c():
    at()
    W, TOP = 0.385, 1.785
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a flat front: u to the reader's right
    zc = -0.262                                               # the cabinet's front edge
    zd = zc - 0.012                                           # the doors' backs, on their rubber

    def wear_(o, seed, low=None, level=0.64):
        densify(o, 0.09)
        ok = ["fc_paint", "fc_fade"]
        g = lambda p: 1.05 * N3(p, 5.5, seed) + 0.4 * N3(p, 16, seed + 4) - level + (0 if low is None else 0.8 * max(0.0, 1 - (p.y - low) / 0.16))
        paint_rules(o, [("fc_fade", lambda p, n: 0.7 * N3(p, 2.6, seed + 9) - 0.2, ["fc_paint"]),
                        ("stain", lambda p, n: g(p) + 0.09, ok), ("rust", lambda p, n: g(p), ok + ["stain"])])
        return o
    # --- the cabinet ---------------------------------------------------------------------------------------------
    ring = lambda ins, z: [(x, y, z) for (x, y) in rrect(-W + ins, W - ins, 0.075 + ins, TOP - ins, 0.022, 5)]
    bm = skin([ring(0.05, zc + 0.002), ring(0.012, zc), ring(0.003, zc + 0.003), ring(0.0, zc + 0.012), ring(0.0, 0.05), ring(0.0, 0.325), ring(0.004, 0.335), ring(0.014, 0.34)], closed=True, cap0=True, cap1=True)
    wear_(obj_from("Cabinet", bm, ["fc_paint"], sharp=44), 5, 0.08)
    rb("Toe", -0.35, 0.35, 0.0145, 0.085, -0.225, 0.3, 0.004, "fc_dk")
    for k in range(6):                                        # the kick grille, one slat hanging
        with sub((0.0, 0.028 + k * 0.008, -0.2285), roll=0.0 if k != 4 else -1.2):
            rb("Slat", -0.335, 0.335, -0.0026, 0.0026, -0.009, 0.0095, 0.001, "fc_tin")
    for (x, z) in ((-0.3, -0.18), (0.3, -0.18), (-0.3, 0.26), (0.3, 0.26)):
        tb("Roller", (x - 0.016, 0.019, z), (x + 0.016, 0.019, z), 0.019, "fc_dk", 20)
        rb("RollerFork", x - 0.023, x + 0.023, 0.021, 0.05, z - 0.012, z + 0.012, 0.002, "fc_st")
    # the works at the back: a grid of tubing and the compressor
    pts = []
    for k in range(9):                                        # back and forth, turned in round bends
        y, s = 0.5 + k * 0.125, 1 if k % 2 == 0 else -1
        pts += [(-s * 0.24, y, 0.352), (s * 0.24, y, 0.352)]
        if k < 8:
            pts += [(s * (0.24 + 0.0625 * math.sin(q * math.pi / 8)), y + 0.0625 - 0.0625 * math.cos(q * math.pi / 8), 0.352) for q in range(1, 8)]
    sweep_tube("Coil", pts, 0.0062, "fc_dk", 8)
    for x in (-0.24, 0.0, 0.24):
        rb("CoilStrap", x - 0.008, x + 0.008, 0.47, 1.53, 0.337, 0.3475, 0.001, "fc_dk")

    # --- the doors: pillowed pressings with a rolled edge ---------------------------------------------------------
    def dent(x, y):
        return 0.02 * math.exp(-(((x + 0.16) / 0.07) ** 2 + ((y - 0.43) / 0.09) ** 2)) + 0.009 * math.exp(-(((x - 0.22) / 0.05) ** 2 + ((y - 1.53) / 0.06) ** 2))

    def dface(x, y, v0, v1, dented=True):
        a, b = abs(x) / 0.387, abs(y - (v0 + v1) / 2) / ((v1 - v0) / 2)
        return zd - 0.062 - 0.011 * (1 - a ** 3) * (1 - b ** 4) + (dent(x, y) if dented else 0.0)

    def door(v0, v1, seed, low):
        hw = 0.387
        o_ = lambda ins: rrect(-hw + ins, hw - ins, v0 + ins, v1 - ins, max(0.012, 0.026 - ins * 0.5), 5)
        frame_ring("Gasket", o_(0.022), lambda u, v, w: (u, v, zd + 0.0145 - w), 0.0, 0.0155, 0.024, "fc_gask", grip=0.0)
        rr = [[(x, y, zd - w) for (x, y) in o_(i)] for (w, i) in ((0.0, 0.03), (0.0, 0.006), (0.004, 0.0), (0.044, 0.0), (0.056, 0.004), (0.062, 0.015))]
        for i in (0.05, 0.09, 0.13, 0.17, 0.205):
            q = o_(i)
            rr.append([(x, y, dface(x, y, v0, v1, False)) for (x, y) in q])
        o = loft_rings("Door", rr, "fc_paint", sharp=42)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for (cx, cy, hx_, hy_) in ((-0.16, 0.43, 0.17, 0.2), (0.22, 1.53, 0.12, 0.14)):      # a fine net where it took a knock
            for k in range(-4, 5):
                for (co, no) in (((cx + hx_ * k / 4, 0, 0), (1, 0, 0)), ((0, cy + hy_ * k / 4, 0), (0, 1, 0))):
                    fs = [f for f in bm.faces if f.calc_center_median() and b2g(f.calc_center_median()).z < zd - 0.06]
                    bmesh.ops.bisect_plane(bm, geom=fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}), plane_co=V3(co), plane_no=V3(no), dist=1e-5)
        for v in bm.verts:
            q = b2g(v.co)
            if q.z < zd - 0.06:
                v.co += V3((0, 0, dface(q.x, q.y, v0, v1) - dface(q.x, q.y, v0, v1, False)))
        bm.to_mesh(o.data)
        bm.free()
        return wear_(o, seed, low, 0.68)
    vf0, vf1, vm0, vm1 = 1.262, 1.782, 0.095, 1.25
    door(vf0, vf1, 11, None)
    door(vm0, vm1, 21, 0.1)
    FZ = lambda x, y: dface(x, y, vf0, vf1) if y > 1.256 else dface(x, y, vm0, vm1)
    # --- handles: cast brackets and a wood-look grip, screwed at both ends -------------------------------------------
    hx = 0.335 * -1
    for (a, b) in ((1.3, 1.52), (0.9, 1.215)):
        zb = zd - 0.06
        for y in (a, b):
            loft_rings("HandleFoot", [[(hx + x * k, y + yy * k, z) for (x, yy) in rrect(-0.0175, 0.0175, -0.023, 0.023, 0.009, 5)] for (z, k) in ((zb + 0.012, 1.0), (zb - 0.03, 0.96), (zb - 0.042, 0.86), (zb - 0.045, 0.7))], "fc_ch", sharp=46)
        o = loft_rings("HandleGrip", [[(hx + x * k, y, zb - 0.0335 - zz * k) for (x, zz) in rrect(-0.0145, 0.0145, -0.0125, 0.0125, 0.006, 4)] for (y, k) in ((a - 0.006, 1.0), (a + 0.03, 1.02), ((a + b) / 2, 1.08), (b - 0.03, 1.02), (b + 0.006, 1.0))], "fc_wood", sharp=46)
        densify(o, 0.02)
        paint_rules(o, [("fc_wood2", lambda p, n: math.sin(p.x * 900 + 5 * N3(p, 9, 2)) * 0.5 + N3((p.x * 60, p.y * 3, 0), 1.0, 4) - 0.35, ["fc_wood"])])
    for (y, h) in ((1.746, 0.03), (1.256, 0.0), (0.112, 0.0)):       # hinges on the right: a cap on top, a plate between, a foot
        rb("Hinge", 0.31, 0.383, y + h - 0.0035, y + h + 0.0035 if not h else y + h + 0.0155, zd - 0.05, zc + 0.02, 0.0015, "fc_ch")
    # --- the chain: round the fridge at the handle, its ends meeting in a padlock -----------------------------------
    zf_ = lambda x, y: FZ(x, y) - 0.0125

    def links(P, pitch=0.034):
        P = smooth_path(P, 5)
        L = [0.0]
        for i in range(1, len(P)):
            L.append(L[-1] + (Vector(P[i]) - Vector(P[i - 1])).length)
        n = max(2, round(L[-1] / pitch))

        def at_(s):
            for i in range(1, len(P)):
                if s <= L[i] or i == len(P) - 1:
                    t = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
                    return Vector(P[i - 1]).lerp(Vector(P[i]), t)
        for k in range(n):
            s = (k + 0.5) * L[-1] / n
            c, d = at_(s), (at_(min(L[-1], s + 0.01)) - at_(max(0.0, s - 0.01))).normalized()
            up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
            sd = d.cross(up).normalized()
            up = sd.cross(d).normalized()
            e = (up + sd).normalized() if k % 2 else (up - sd).normalized()
            hl, r = pitch * 0.5 + 0.0068, 0.0105
            ringp = [tuple(c + d * (math.copysign(hl - r, math.cos(q)) + r * math.cos(q)) + e * (r * math.sin(q))) for q in [2 * math.pi * (j + 0.5) / 10 for j in range(10)]]
            sweep_tube("Chain", ringp, 0.0041, "fc_st" if k % 5 else "rust", 6, closed=True)
    g = 0.0125
    side = W + g
    links([(-0.02, 1.0, zf_(0, 1.0) - 0.002), (-0.15, 1.018, zf_(-0.15, 1.02)), (-0.27, 1.03, zf_(-0.27, 1.03) - 0.004), (hx, 1.032, zd - 0.062 - 0.004), (-0.376, 1.033, zd - 0.056 - g), (-side - 0.002, 1.035, zd - 0.03), (-side, 1.04, -0.15), (-side, 1.05, 0.1), (-side, 1.055, 0.3)])
    links([(0.02, 1.0, zf_(0, 1.0) - 0.002), (0.15, 1.014, zf_(0.15, 1.02)), (0.3, 1.028, zf_(0.3, 1.03)), (0.372, 1.033, zd - 0.057 - g), (side + 0.002, 1.036, zd - 0.03), (side, 1.04, -0.15), (side, 1.05, 0.1), (side, 1.055, 0.3)])
    for s in (-1, 1):                                        # each end is screwed to the side
        tb("ChainBolt", (s * (W - 0.004), 1.055, 0.306), (s * (W + 0.024), 1.055, 0.306), 0.0062, "fc_dk", 12)
        hexbolt("ChainNut", (s * (W + 0.018), 1.055, 0.306), (s, 0, 0), 0.0125, "fc_st")
    # the padlock
    zl = zf_(0, 0.95) - 0.012
    sweep_tube("Shackle", [(-0.02, 0.962, zl), (-0.02, 0.99, zl)] + [(-0.02 * math.cos(q), 0.99 + 0.02 * math.sin(q), zl) for q in [math.pi * j / 10 for j in range(1, 10)]] + [(0.02, 0.99, zl), (0.02, 0.962, zl)], 0.0048, "fc_ch", 12)
    loft_rings("Lock", [[(x * k, 0.935 + (y - 0.935) * k, zl + z) for (x, y) in rrect(-0.032, 0.032, 0.9, 0.967, 0.009, 5)] for (z, k) in ((0.0125, 0.93), (0.01, 1.0), (-0.01, 1.0), (-0.0135, 0.93))], "fc_brass", sharp=44)
    tb("Keyhole", (0, 0.934, zl - 0.0125), (0, 0.934, zl - 0.0205), 0.0075, "fc_ink", 16)
    slab("KeySlot", [(-0.0026, 0.915), (0.0026, 0.915), (0.0026, 0.932), (-0.0026, 0.932)], F(zl), 0.0125, 0.0203, "fc_ink")

    # --- what is stuck on it -------------------------------------------------------------------------------------
    def sheet(nm, cx, cy, hw, hh, rot, mk):
        c, s = math.cos(rot), math.sin(rot)

        def place(u, v, w):
            x, y = cx - (u * c - v * s), cy + (u * s + v * c)
            return (x, y, FZ(x, y) - w)
        noback(lay(slab(nm, rrect(-hw, hw, -hh, hh, 0.002, 1), lambda u, v, w: (u, v, w), -0.002, 0.0068, mk), place, 0.03))
        return place
    tx = lambda pl, s, size, dv, mk, bold=0.02, du=0.0: text_on("SheetText", s, size, lambda u, v, w: pl(u + du, v + dv, w + 0.0064), 0.003, mk, bold=bold, L=0.04)
    p1 = sheet("Warning", 0.06, 1.5, 0.155, 0.1, 0.05, "fc_paper")
    tx(p1, "CHIEF'S CHILI", 0.037, 0.052, "fc_red", 0.03)
    tx(p1, "DO NOT OPEN.", 0.028, 0.0, "fc_ink")
    tx(p1, "IT KNOWS YOUR NAME.", 0.02, -0.048, "fc_ink")
    p2 = sheet("Chores", 0.15, 0.71, 0.1, 0.135, -0.04, "fc_paper")
    tx(p2, "CHORES", 0.034, 0.1, "fc_navy", 0.03)
    for k, (a_, done) in enumerate((("HOSES", 1), ("POLE", 1), ("DISHES", 0), ("FIRE", 0))):
        v = 0.052 - k * 0.044
        text_on("SheetText", a_, 0.022, lambda u, v_, w, v=v: p2(u + 0.016, v_ + v, w + 0.0064), 0.003, "fc_ink", bold=0.01, L=0.04)
        lay(frame_ring("Tick", rrect(-0.078, -0.06, v - 0.009, v + 0.009, 0.002, 2), lambda u, v_, w: (u, v_, w), 0.005, 0.0128, 0.003, "fc_ink", grip=0.0), p2, 0.05)
        if done:
            for (q0, q1) in (((-0.0745, v + 0.001), (-0.069, v - 0.006)), ((-0.069, v - 0.006), (-0.054, v + 0.014))):
                tb("TickMark", p2(q0[0], q0[1], 0.0105), p2(q1[0], q1[1], 0.0105), 0.0024, "fc_red", 8)
    for (x, y, mk, r) in ((0.06, 1.588, "fc_grn", 0.017), (0.155, 0.83, "fc_red", 0.017), (-0.11, 1.64, "fc_navy", 0.015), (-0.2, 0.74, "fc_or", 0.016)):
        revolve("Magnet", [(0.006, 0), (0.006, r * 0.95), (-0.006, r), (-0.014, r * 0.85), (-0.018, r * 0.4), (-0.0185, 0)], (x, y, FZ(x, y) - 0.002), "z", mk, 20)
    # a little fire engine magnet, and the maker's badge
    e = lambda u, v, w: (0.24 - u, 1.67 + v, FZ(0.24 - u, 1.67 + v) - w)
    lay(slab("Engine", [(-0.052, -0.012), (0.05, -0.012), (0.05, 0.01), (0.043, 0.027), (0.022, 0.027), (0.018, 0.013), (-0.052, 0.013)], lambda u, v, w: (u, v, w), -0.003, 0.011, "fc_red"), e, 0.03)
    slab("EngineWindow", [(0.025, 0.011), (0.044, 0.011), (0.0395, 0.022), (0.025, 0.022)], e, 0.009, 0.0175, "fc_paper")
    tb("EngineLadder", e(-0.05, 0.0185, 0.008), e(0.014, 0.0185, 0.008), 0.004, "fc_ch", 8)
    for u in (-0.032, 0.03):
        tb("EngineWheel", e(u, -0.0125, -0.001), e(u, -0.0125, 0.0165), 0.0105, "fc_ink", 18)
    rb("Badge", -0.255, -0.12, 1.705, 1.735, FZ(-0.19, 1.72) - 0.0075, FZ(-0.19, 1.72) + 0.012, 0.002, "fc_ch")
    text_on("BadgeText", "POLARITY", 0.021, lambda u, v, w: (-0.1875 - u, 1.72 + v, FZ(-0.19, 1.72) - 0.0072 - w), 0.003, "fc_red", bold=0.03, L=0.1)
    # duct tape over the dent
    for (cx, cy, rot, hl) in ((-0.16, 0.44, 0.35, 0.12), (-0.155, 0.425, -0.5, 0.1)):
        c, s = math.cos(rot), math.sin(rot)
        lay(slab("Tape", [(-hl, -0.024), (hl, -0.024), (hl - 0.006, -0.008), (hl + 0.002, 0.006), (hl - 0.004, 0.024), (-hl, 0.024), (-hl + 0.006, 0.01), (-hl - 0.002, -0.006)], lambda u, v, w: (u, v, w), -0.003, 0.0068 if rot > 0 else 0.0136, "fc_tape"),
            lambda u, v, w, cx=cx, cy=cy, c=c, s=s: (cx - (u * c - v * s), cy + (u * s + v * c), FZ(cx - (u * c - v * s), cy + (u * s + v * c)) - w), 0.02)
    colbox(0, -0.4, 0.4, 0.0, 1.8, -0.35, 0.35)
