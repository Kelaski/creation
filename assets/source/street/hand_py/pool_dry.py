# pool_dry: the motel's drained pool, sunk in the ground (the arena cuts its hole: basin 6.4 x 3.0 m,
# 0.9 m shallow end at -x down to 1.6 m at +x). Real tiles, some fallen off; a shopping cart and a
# sinking flamingo in what is left of the water; somebody fishing in it from a webbing chair; a
# skateboard in the shallow end. Round it a hooped pool fence, one gate open, one off its hinges.
COLORS.update(roles({"pl_a": "wall_sky", "pl_b": "denim", "pl_c": "plaster_white", "pl_n": "navy", "pl_g": "concrete_dk", "pl_mo": "moss", "pl_cop": "stone", "pl_ap": "concrete", "pl_ap2": "concrete_dk", "pl_soil": "soil", "pl_f": "wall_cream", "pl_r": "rust",
                     "pl_ch": "steel", "pl_st": "steel_dk", "pl_sl": "green_deep", "pl_al": "moss", "pl_red": "red_dk", "pl_ink": "black", "pl_wh": "paper", "pl_rub": "rubber", "pl_pink": "pink", "pl_yel": "amber", "pl_bl": "denim",
                     "pl_wood": "wood", "pl_lens": "glass_paint", "pl_bd": "wall_sky", "pl_grip": "stone_dk", "pl_lf": "caramel", "pl_lf2": "wood_dk", "pl_tin": "steel_lt"}))


def pl_tiles(base, rects, place, pick, g=0.004, d=0.009, ch=0.0035):
    """Small set tiles: rects (u0, u1, v0, v1) on a surface place(u, v, w), w outwards; pick(u, v) is a
    tile's paint, or None where it has dropped off."""
    by = {}
    for (u0, u1, v0, v1) in rects:
        k = pick((u0 + u1) / 2, (v0 + v1) / 2)
        if k:
            by.setdefault(k, []).append((u0 + g, u1 - g, v0 + g, v1 - g))
    out = (Vector(V3(place(0, 0, 1))) - Vector(V3(place(0, 0, 0)))).normalized()
    for k, L in by.items():
        bm = bmesh.new()
        for (a, b, c, e) in L:
            lo = [bm.verts.new(V3(place(u, v, -d))) for (u, v) in ((a, c), (b, c), (b, e), (a, e))]
            md = [bm.verts.new(V3(place(u, v, -ch))) for (u, v) in ((a, c), (b, c), (b, e), (a, e))]
            hi = [bm.verts.new(V3(place(u, v, 0.0))) for (u, v) in ((a + ch, c + ch), (b - ch, c + ch), (b - ch, e - ch), (a + ch, e - ch))]
            F = [bm.faces.new(hi)]
            for i in range(4):
                j = (i + 1) % 4
                F += [bm.faces.new((lo[i], lo[j], md[j], md[i])), bm.faces.new((md[i], md[j], hi[j], hi[i]))]
            F[0].normal_update()
            if F[0].normal.dot(out) < 0:
                for f in F:
                    f.normal_flip()
        obj_from(base, bm, [k], sharp=30)


def pl_slab(base, pts, y0, y1, mk, seed, worn=True):
    """A flag of any outline (x, z), its top edge rounded, darker patches worn into it."""
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)

    def ring(y, q):
        R = []
        for (x, z) in pts:
            v = Vector((cx - x, 0, cz - z)).normalized() * q
            R.append((x + v.x, y, z + v.z))
        return R
    o = loft_rings(base, [ring(y0, 0.0), ring(y1 - 0.012, 0.0), ring(y1 - 0.003, 0.005), ring(y1, 0.014)], mk, sharp=50)
    if worn:
        densify(o, 0.13)
        paint_rules(o, [("pl_ap2", lambda p, *_n: N3(p, 2.1, seed) + 0.3 * N3(p, 8, seed) - 0.24, [mk])])
    return o


def pool_dry():
    at()
    BX, BZ, TW = 3.2, 1.5, 0.15
    SH, DP, X0 = -0.9, -1.6, 0.3
    BOT = -1.78
    fy = lambda x: SH if x <= X0 else SH + (DP - SH) * (x - X0) / (BX - X0)
    SLOPE = math.degrees(math.atan2(SH - DP, BX - X0))
    WET = -1.4                          # the water line now
    rnd = random.Random(4640)
    e = 0.0085                          # the grout lies this far behind the tiles
    # --- shell
    for (x0, x1, z0, z1) in ((-BX - TW, BX + TW, -BZ - TW, -BZ - e), (-BX - TW, BX + TW, BZ + e, BZ + TW), (-BX - TW, -BX - e, -BZ - 0.02, BZ + 0.02), (BX + e, BX + TW, -BZ - 0.02, BZ + 0.02)):
        rb("PoolShell", x0, x1, BOT, -0.03, z0, z1, 0.004, "pl_g")
    prof = [(-BX - 0.02, SH - e), (X0, SH - e), (BX + 0.02, fy(BX) - e - 0.005), (BX + 0.02, BOT + 0.003), (-BX - 0.02, BOT + 0.003)]
    loft_rings("PoolBed", [[(x, y, z) for (x, y) in prof] for z in (-BZ - 0.02, BZ + 0.02)], "pl_g", sharp=20)
    # --- tiles: two blues, a navy water line, grime where the water stood longest
    T = 0.1939

    def wall_pick(s0):
        def f(u, v):
            if -0.28 < v < -0.1:
                return "pl_n" if N3((u * 2.0, v, s0), 1.0, 3) < 0.4 else None
            if N3((u * 1.1, v * 1.4, s0), 1.0, 5) > 0.36:
                return None
            if v < WET + 0.16 + 0.08 * math.sin(u * 5):
                return "pl_mo"
            q = rnd.random()
            return "pl_b" if q < 0.22 else ("pl_c" if q < 0.3 else "pl_a")
        return f

    def courses(u0, u1, low):
        n = round((u1 - u0) / T)
        w = (u1 - u0) / n
        L = [(u0 + i * w / 2, u0 + (i + 1) * w / 2, -0.098 - 0.09 * (j + 1), -0.098 - 0.09 * j) for j in range(2) for i in range(2 * n)]
        y = -0.28
        while y - 0.16 > DP - 0.02:
            for i in range(n):
                a, b = u0 + i * w, u0 + (i + 1) * w
                if y > low((a + b) / 2) + 0.03:
                    L.append((a, b, y - T, y))
            y -= T
        return L
    for s in (-1, 1):
        pl_tiles("WallTile", courses(-BX, BX, fy), lambda u, v, w, s=s: (u, v, s * (BZ - w)), wall_pick(s * 3.1))
        pl_tiles("WallTile", courses(-BZ, BZ, lambda u, s=s: fy(s * BX)), lambda u, v, w, s=s: (s * (BX - w), v, u), wall_pick(s * 7.7))
        rb("WallTop", -BX, BX, -0.1, -0.02, *sorted((s * (BZ - 0.001), s * (BZ + 0.05))), 0.004, "pl_c")
        rb("WallTop", *sorted((s * (BX - 0.001), s * (BX + 0.05))), -0.1, -0.02, -BZ, BZ, 0.004, "pl_c")

    def floor_pick(x, z):
        if (x < -BX + 0.84 and z < -0.1) or fy(x) < WET - 0.03 or N3((x * 0.9, z * 1.2, 4.0), 1.0, 9) > 0.37:
            return None
        if abs(abs(z) - 0.4) < 0.05 and x > -BX + 1.0:
            return "pl_n"
        if fy(x) < WET + 0.12 + 0.07 * math.sin(z * 6):
            return "pl_mo"
        q = rnd.random()
        return "pl_g" if q < 0.06 else ("pl_a" if q < 0.2 else "pl_c")
    nz = round(2 * BZ / 0.2)
    zs = [(-BZ + 2 * BZ * j / nz, -BZ + 2 * BZ * (j + 1) / nz) for j in range(nz)]
    n1 = round((X0 + BX) / 0.2)
    pl_tiles("FloorTile", [(-BX + (X0 + BX) * i / n1, -BX + (X0 + BX) * (i + 1) / n1, a, b) for i in range(n1) for (a, b) in zs], lambda u, v, w: (u, SH + w, v), floor_pick)
    pl_tiles("FloorTile", [(X0 + (BX - X0) * i / 14, X0 + (BX - X0) * (i + 1) / 14, a, b) for i in range(13) for (a, b) in zs], lambda u, v, w: (u, fy(u) + w, v), floor_pick)
    for k in range(26):                 # the tiles that dropped, lying at the walls' feet
        x, s = rnd.uniform(-2.1, 1.7), rnd.choice((-1, 1))
        with sub((x, fy(x) + 0.012 + (k % 4) * 0.004, s * rnd.uniform(1.18, 1.4)), yaw=rnd.uniform(0, 90), pitch=rnd.uniform(-6, 6), roll=(-SLOPE if x > X0 else 0) + rnd.uniform(-5, 5)):
            q = rnd.uniform(0.04, 0.085)
            rb("TileFallen", -q, q, -0.006, 0.006, -0.07, 0.085, 0.002, rnd.choice(("pl_a", "pl_a", "pl_b", "pl_n")))
    for (x, s, d) in ((-2.2, -1, "3 FT"), (2.2, -1, "5 FT"), (-1.4, 1, "3 FT"), (1.2, 1, "5 FT")):
        rb("DepthPlate", x - 0.21, x + 0.21, -0.275, -0.1, *sorted((s * (BZ - 0.0125), s * (BZ + 0.004))), 0.003, "pl_wh")
        text_mesh("DepthText", d, 0.115, lambda u, v, w, x=x, s=s: (x - s * u, -0.188 + v, s * (BZ - 0.0125 - w)), 0.0065, "pl_red", bold=0.04, res=3)
    for (x, s) in ((-1.2, -1), (1.6, -1), (0.2, 1)):      # dead lamps behind chrome rings, one hanging by its cable
        y, q = fy(x) + 0.42, -s
        ring = [(0.0, 0.1), (0.0, 0.142), (0.014, 0.142), (0.026, 0.13), (0.026, 0.108), (0.016, 0.1)]
        lens = [(0.0, 0.0), (0.0, 0.104), (0.018, 0.104), (0.034, 0.06), (0.038, 0.0)]
        if x == 0.2:
            tb("LampHole", (x, y, s * (BZ + 0.004)), (x, y, s * (BZ - 0.0065)), 0.125, "pl_ink", 28)
            sweep_tube("LampCable", smooth_path([(x, y, s * (BZ - 0.004)), (x + 0.02, y - 0.02, s * (BZ - 0.09)), (x + 0.04, y - 0.2, s * (BZ - 0.12)), (x + 0.03, fy(x) + 0.03, s * (BZ - 0.17))], 5), 0.009, "pl_ink", 10)
            c = (x + 0.03, fy(x) + 0.001, s * (BZ - 0.29))
            hoop("LampRing", ring, c, "y", "pl_ch", 32)
            revolve("LampLens", lens, c, "y", "pl_lens", 32)
        else:
            c = (x, y, s * (BZ + 0.002))
            hoop("LampRing", [(h * q, r) for (h, r) in ring], c, "z", "pl_ch", 32)
            revolve("LampLens", [(h * q, r) for (h, r) in lens], c, "z", "pl_lens", 32)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                tb("LampScrew", (x + 0.122 * math.cos(a), y + 0.122 * math.sin(a), c[2] + 0.02 * q), (x + 0.122 * math.cos(a), y + 0.122 * math.sin(a), c[2] + 0.0325 * q), 0.008, "pl_st", 10)
    with sub((1.75, fy(1.75), 0.0), roll=-SLOPE):          # the drain, in the slope above the water
        rb("Drain", -0.13, 0.13, -0.006, 0.0125, -0.13, 0.13, 0.004, "pl_st")
        for k in range(5):
            rb("DrainBar", -0.1, 0.1, 0.004, 0.0195, -0.095 + k * 0.0475 - 0.011, -0.095 + k * 0.0475 + 0.011, 0.003, "pl_ch")
    # --- steps in the shallow corner, with a rail
    for k in range(2):
        y1, x1 = SH + 0.3 * (k + 1), -BX + 0.42 * (2 - k)
        rb("PoolStep", -BX - 0.012 - 0.006 * k, x1, SH - 0.02 + 0.28 * k, y1, -BZ - 0.012 - 0.006 * k, -0.1 - 0.008 * k, 0.018, "pl_c")
        rb("StepNose", x1 - 0.07, x1 + 0.008, y1 - 0.045, y1 + 0.0075, -BZ + 0.004, -0.108 - 0.008 * k, 0.006, "pl_n")
    sweep_tube("StepRail", smooth_path([(-BX - 0.34, 0.03, -0.25), (-BX - 0.34, 0.62, -0.25), (-BX - 0.28, 0.79, -0.25), (-BX - 0.1, 0.8, -0.25), (-BX + 0.62, 0.02, -0.25), (-BX + 0.72, -0.2, -0.25), (-BX + 0.72, SH + 0.29, -0.25)], 6), 0.021, "pl_ch", 14)
    for (x, y) in ((-BX - 0.34, 0.034), (-BX + 0.72, SH + 0.3)):
        revolve("RailFoot", [(0.0, 0.0), (0.0, 0.058), (0.012, 0.056), (0.026, 0.03), (0.026, 0.0)], (x, y, -0.25), "y", "pl_ch", 24)
    # --- coping: bullnosed stones, one gone, one in the pool
    k = 0
    for (ax, lo, hi, fixed, sgn) in (("x", -BX - 0.3, BX + 0.3, -BZ, -1), ("x", -BX - 0.3, BX + 0.3, BZ, 1), ("z", -BZ, BZ, -BX, -1), ("z", -BZ, BZ, BX, 1)):
        n = max(1, round((hi - lo) / 0.62))
        for i in range(n):
            a, b = lo + (hi - lo) * i / n + 0.006, lo + (hi - lo) * (i + 1) / n - 0.006
            k += 1
            i0, i1 = (fixed - 0.05, fixed + 0.3) if sgn > 0 else (fixed - 0.3, fixed + 0.05)
            dy = rnd.uniform(-0.007, 0.007)
            bed = k == 7
            y1, mk = (0.0085, "pl_g") if bed else (0.082 + dy, "pl_cop")
            g = 0.065 if bed else 0.0
            q = (a, b, -0.03, y1, i0 + g, i1 - g) if ax == "x" else (i0 + g, i1 - g, -0.03, y1, a, b)
            o = rb("CopingBed" if bed else "Coping", *q, 0.006 if bed else 0.032, mk)
            if not bed:
                densify(o, 0.1)
                paint_rules(o, [("pl_ap2", lambda p, *_n, k=k: N3(p, 3.0, k) + 0.4 * N3(p, 9, k) - 0.22, [mk]), ("pl_mo", lambda p, *_n, k=k: N3(p, 4.0, k + 50) - 0.36, [mk, "pl_ap2"])])
    with sub((0.28, SH + 0.1, -BZ + 0.42), yaw=24, roll=-8, pitch=6):
        rb("CopingFallen", -0.3, 0.3, -0.055, 0.055, -0.17, 0.17, 0.03, "pl_cop")
    # --- the apron: flags over soil, some cracked through
    AX, AZ = BX + 0.3, BZ + 0.3
    for (x0, x1, z0, z1) in ((-AX - 0.88, AX + 0.88, -AZ - 0.88, -AZ + 0.02), (-AX - 0.88, AX + 0.88, AZ - 0.02, AZ + 0.88), (-AX - 0.88, -AX + 0.02, -AZ, AZ), (AX - 0.02, AX + 0.88, -AZ, AZ)):
        rb("ApronBed", x0, x1, -0.05, -0.008, z0, z1, 0.004, "pl_soil")
    slabs, nx = [], 9
    W = (2 * AX + 1.8) / nx
    for i in range(nx):
        slabs += [(-AX - 0.9 + W * i, -AX - 0.9 + W * (i + 1), -AZ - 0.9, -AZ), (-AX - 0.9 + W * i, -AX - 0.9 + W * (i + 1), AZ, AZ + 0.9)]
    for i in range(4):
        z0, z1 = -AZ + 2 * AZ * i / 4, -AZ + 2 * AZ * (i + 1) / 4
        slabs += [(-AX - 0.9, -AX, z0, z1), (AX, AX + 0.9, z0, z1)]
    for (j, (x0, x1, z0, z1)) in enumerate(slabs):
        x0, x1, z0, z1 = x0 + 0.009, x1 - 0.009, z0 + 0.009, z1 - 0.009
        y = 0.035 + rnd.uniform(-0.007, 0.007)
        if j % 4 == 1:                  # broken across: two pieces, one sunk
            n = 7
            cut = [(x0 + (x1 - x0) * (0.3 + 0.4 * i / n + (rnd.uniform(-0.035, 0.035) if 0 < i < n else 0)), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
            pl_slab("ApronSlab", [(x0, z1), (x0, z0)] + [(x - 0.007, z) for (x, z) in cut], -0.04, y, "pl_ap", j)
            pl_slab("ApronSlab", [(x1, z0), (x1, z1)] + [(x + 0.007, z) for (x, z) in cut[::-1]], -0.04, y - 0.011, "pl_ap", j + 40)
            weeds((cut[3][0], 0.01, cut[3][1]), 5, 0.2, 4600 + j, r=0.02)
        else:
            pl_slab("ApronSlab", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], -0.04, y, "pl_ap", j)
        if j % 3 == 0 and abs(x1) < AX:
            weeds((x1 + 0.009, 0.005, (z0 + z1) / 2 + 0.2), 6, 0.24, 4650 + j, r=0.02)
    # --- what is left of the water, scum round its edge
    bm = skin([[(1.9 + (BX - 1.9) * i / 16, WET, -BZ + 2 * BZ * j / 12) for i in range(17)] for j in range(13)], closed=False)
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    obj_from("Sludge", bm, ["pl_sl"], sharp=60)
    for (x, z, a, b, sd) in ((2.95, -1.2, 0.2, 0.17, 1), (2.66, -0.95, 0.12, 0.1, 2), (2.95, 1.15, 0.2, 0.22, 3), (2.62, 1.22, 0.1, 0.12, 4), (2.72, 0.1, 0.11, 0.09, 5), (3.02, -0.35, 0.12, 0.16, 6)):
        blot("Algae", (x, WET - 0.004, z), a, b, sd, "pl_al", 0.016, 0.3, 28)
    # --- the cart, on its side in the deep end
    with sub((2.42, WET + 0.215, 0.45), yaw=25, roll=82):
        def rim(y, g):
            return [(sx * (0.25 + g), y, z) for (sx, z) in ((-1, -0.42 - g * 2), (1, -0.42 - g * 2), (1, 0.4 + g), (-1, 0.4 + g))]
        for (y, g, r) in ((0.0, -0.03, 0.0085), (0.15, -0.01, 0.0055), (0.3, 0.01, 0.0055), (0.45, 0.03, 0.0115)):
            P = rim(y, g)
            for i in range(4):
                tb("CartRail", P[i], P[(i + 1) % 4], r, "pl_ch", 8)
                ball3("CartKnuckle", P[i], r * 1.15, "pl_ch", 8, rings=4)
        A, B = rim(0.0, -0.03), rim(0.45, 0.03)
        for i in range(4):
            n = 5 if i % 2 == 0 else 9
            for k in range(n + 1):
                tb("CartWire", tuple(Vector(A[i]).lerp(Vector(A[(i + 1) % 4]), k / n)), tuple(Vector(B[i]).lerp(Vector(B[(i + 1) % 4]), k / n)), 0.0045, "pl_ch", 6)
        for k in range(1, 5):
            x = -0.22 + 0.44 * k / 5
            tb("CartWire", (x, 0.0, A[0][2]), (x, 0.0, A[2][2]), 0.0045, "pl_ch", 6)
        for sx in (-0.22, 0.22):
            sweep_tube("CartLeg", smooth_path([(sx, 0.0, 0.32), (sx, -0.16, 0.36), (sx, -0.36, 0.4), (sx, -0.385, 0.3), (sx, -0.385, -0.4), (sx, -0.3, -0.42)], 3), 0.0125, "pl_ch", 10)
            for zz in (0.38, -0.36):
                rb("CartFork", sx - 0.02, sx + 0.02, -0.425, -0.38, zz - 0.02, zz + 0.02, 0.005, "pl_st")
                tb("CartWheel", (sx - 0.014, -0.44, zz), (sx + 0.014, -0.44, zz), 0.05, "pl_rub", 18)
                tb("CartHub", (sx - 0.021, -0.44, zz), (sx + 0.021, -0.44, zz), 0.018, "pl_tin", 12)
        tb("CartHandle", (-0.29, 0.53, 0.5), (0.29, 0.53, 0.5), 0.0185, "pl_red", 14)
        for sx in (-0.27, 0.27):
            sweep_tube("CartArm", [(sx, 0.45, 0.42), (sx, 0.5, 0.47), (sx, 0.53, 0.5)], 0.0115, "pl_ch", 10)
        rb("CartSign", -0.11, 0.11, 0.17, 0.28, 0.385, 0.425, 0.004, "pl_red")
    # --- the flamingo, going down with its ring
    with sub((2.84, WET - 0.015, -0.62), yaw=200, roll=9, pitch=-7):
        def sag(p, i=0, k=0):
            return (p[0] * 0.9, p[1] * (0.75 + 0.25 * math.sin(math.atan2(p[2], p[0]) * 2 + 1)), p[2])
        hoop("Flamingo", [(0.075 * math.sin(t), 0.2 + 0.075 * math.cos(t)) for t in [2 * math.pi * i / 14 for i in range(14)]], (0, 0.02, 0), "y", "pl_pink", 36, deform=sag, sharp=80)
        sweep_tube("FlamingoNeck", smooth_path([(0.16, 0.05, 0), (0.25, 0.2, 0), (0.22, 0.34, 0.01), (0.27, 0.44, 0.02), (0.35, 0.41, 0.02)], 5), 0.052, "pl_pink", 16, r1=0.034)
        ball3("FlamingoHead", (0.365, 0.4, 0.02), 0.054, "pl_pink", 18)
        tb("FlamingoBeak", (0.395, 0.39, 0.02), (0.45, 0.335, 0.02), 0.028, "pl_wh", 14, r1=0.017)
        tb("FlamingoTip", (0.447, 0.338, 0.02), (0.463, 0.3, 0.02), 0.0185, "pl_ink", 14, r1=0.006)
        for s in (-1, 1):                # crosses for eyes
            for q in (-1, 1):
                tb("FlamingoEye", (0.359, 0.415 - q * 0.013, 0.02 + s * 0.05), (0.385, 0.415 + q * 0.013, 0.02 + s * 0.05), 0.0045, "pl_ink", 8)
        ball3("FlamingoPatch", (-0.165, 0.072, -0.03), 0.04, "pl_wh", 16, 0.75)
    # --- ladder
    for dx in (-0.25, 0.25):
        x = 2.2 + dx
        sweep_tube("LadderRail", smooth_path([(x, DP + 0.33, BZ - 0.08), (x, 0.0, BZ - 0.08), (x, 0.62, BZ - 0.08), (x, 0.78, BZ + 0.02), (x, 0.8, BZ + 0.2), (x, 0.74, BZ + 0.42), (x, 0.55, BZ + 0.5), (x, 0.03, BZ + 0.5)], 5), 0.0215, "pl_ch", 14)
        revolve("LadderFoot", [(0.0, 0.0), (0.0, 0.058), (0.012, 0.056), (0.026, 0.03), (0.026, 0.0)], (x, 0.034, BZ + 0.5), "y", "pl_ch", 24)
        tb("LadderStay", (x, -0.45, BZ - 0.08), (x, -0.45, BZ + 0.006), 0.013, "pl_ch", 12)
    for k in range(4):
        with sub((2.2, -1.03 + k * 0.27, BZ - 0.1), roll=-9 if k == 1 else 0):
            rb("LadderStep", -0.245, 0.245, -0.013, 0.013, -0.045, 0.045, 0.006, "pl_ch")
            rb("LadderGrip", -0.21, 0.21, 0.004, 0.0195, -0.03, 0.03, 0.003, "pl_rub")
    # --- the diving board, snapped
    rb("BoardBase", BX + 0.42, BX + 1.02, 0.004, 0.1, -0.34, 0.34, 0.02, "pl_ap2")
    for (x, h) in ((BX + 0.55, 0.5), (BX + 0.9, 0.475)):
        tb("BoardAxle", (x, h, -0.275), (x, h, 0.275), 0.0285, "pl_ch", 16)
        for sz in (-0.24, 0.24):
            tb("BoardLeg", (x, 0.108, sz), (x, h, sz), 0.026, "pl_ch", 16)
            revolve("BoardFoot", [(0.0, 0.0), (0.0, 0.055), (0.012, 0.055), (0.02, 0.034), (0.02, 0.0)], (x, 0.097, sz), "y", "pl_st", 20)
    for sz in (-0.24, 0.24):
        tb("BoardBrace", (BX + 0.55, 0.15, sz), (BX + 0.9, 0.42, sz), 0.0125, "pl_ch", 10)

    def plank(x0, x1, seed):
        n = 9
        rag = [0.05 * math.sin(i * 2.3 + seed) + 0.03 * math.sin(i * 5.1) for i in range(n + 1)]
        pl_slab("Board", [(x1, -0.215), (x1, 0.215)] + [(x0 + rag[i], 0.215 - 0.43 * i / n) for i in range(n + 1)], -0.024, 0.024, "pl_bd", seed, worn=False)
        pl_slab("BoardGrip", [(x1 - 0.04, -0.17), (x1 - 0.04, 0.17)] + [(x0 + 0.075 + rag[i], 0.17 - 0.34 * i / n) for i in range(n + 1)], 0.01, 0.0315, "pl_grip", seed, worn=False)
        for i in range(n):               # splinters
            z = 0.2 - 0.4 * i / n
            tb("Splinter", (x0 + rag[i] + 0.02, -0.012 + 0.024 * (i % 2), z), (x0 + rag[i] - 0.05 - 0.04 * (i % 3), -0.014 + 0.03 * (i % 2), z - 0.012), 0.009, "pl_wood", 6, r1=0.001)
    with sub((BX + 0.36, 0.5385, 0.0), roll=-3.5):
        plank(-0.66, 0.68, 1)
    with sub((1.98, fy(1.98) + 0.19, -1.0), yaw=152, roll=-24, pitch=4):
        plank(-0.36, 0.4, 2)
    # --- the fisherman's spot: webbing chair, rod on a forked stick, bucket with the catch
    strap = ((-0.026, 0), (0.026, 0), (0.026, 0.0065), (-0.026, 0.0065))
    with sub((1.3, 0.034, -BZ - 0.72), yaw=164):
        for s in (-1, 1):
            sweep_tube("ChairFrame", smooth_path([(s * 0.25, 0.012, -0.25), (s * 0.25, 0.3, -0.2), (s * 0.25, 0.555, -0.19), (s * 0.25, 0.585, -0.1), (s * 0.25, 0.585, 0.2)], 4), 0.0125, "pl_tin", 12)
            sweep_tube("ChairFrame", smooth_path([(s * 0.25, 0.012, 0.27), (s * 0.25, 0.2, 0.2), (s * 0.25, 0.345, -0.18)], 3), 0.0125, "pl_tin", 12)
            tb("ChairFrame", (s * 0.22, 0.345, -0.21), (s * 0.22, 0.315, 0.2), 0.0125, "pl_tin", 12)
            sweep_tube("ChairFrame", [(s * 0.22, 0.315, 0.2), (s * 0.22, 0.6, 0.275), (s * 0.22, 0.87, 0.35)], 0.0125, "pl_tin", 12)
            rb("ChairArm", s * 0.25 - 0.026, s * 0.25 + 0.026, 0.588, 0.612, -0.14, 0.2, 0.009, "pl_wood")
            tb("ChairRivet", (s * 0.212, 0.332, -0.03), (s * 0.268, 0.332, -0.03), 0.0095, "pl_st", 10)
        for z in (-0.25, 0.27):
            tb("ChairFrame", (-0.25, 0.014, z), (0.25, 0.014, z), 0.0125, "pl_tin", 12)
        for (y, z) in ((0.345, -0.21), (0.315, 0.2), (0.87, 0.35)):
            tb("ChairFrame", (-0.225, y, z), (0.225, y, z), 0.0125, "pl_tin", 12)
        Q = [i / 8 for i in range(9)]
        for k in range(5):               # woven straps: green and white, one gone from the back
            x, c = -0.16 + k * 0.08, "pl_al" if k % 2 else "pl_wh"
            loft_rings("Webbing", [[(x + a, 0.362 - 0.03 * q - 0.03 * math.sin(math.pi * q) + b, -0.224 + 0.436 * q) for (a, b) in strap] for q in Q], c)
            if k != 3:
                loft_rings("Webbing", [[(x + a, 0.318 + 0.57 * q, 0.188 + 0.15 * q + 0.02 * math.sin(math.pi * q) + b) for (a, b) in strap] for q in Q], c)
        for k in range(4):
            z = -0.15 + k * 0.095
            loft_rings("Webbing", [[(-0.235 + 0.47 * q, 0.371 - 0.07 * (z + 0.224) - 0.03 * math.sin(math.pi * (z + 0.224) / 0.436) + b + 0.005 * math.sin(q * math.pi * 5 + k * math.pi), z + a) for (a, b) in ((-0.026, 0.007), (0.026, 0.007), (0.026, 0.0135), (-0.026, 0.0135))] for q in [i / 12 for i in range(13)]], "pl_bl")
    rod = smooth_path([(1.02, 0.045, -BZ - 0.62), (1.28, 0.33, -BZ - 0.2), (1.62, 0.66, -BZ + 0.3), (1.98, 0.83, -BZ + 0.75)], 5)
    sweep_tube("Rod", rod, 0.0105, "pl_wood", 10, r1=0.004)
    tb("RodGrip", tuple(rod[0]), tuple(Vector(rod[0]).lerp(Vector(rod[3]), 0.9)), 0.0165, "pl_lf", 12)
    tb("Reel", (1.13, 0.13, -BZ - 0.46), (1.18, 0.12, -BZ - 0.44), 0.034, "pl_st", 20)
    tb("RodFork", (1.275, 0.09, -BZ - 0.205), (1.275, 0.27, -BZ - 0.205), 0.0095, "pl_wood", 8)
    for s in (-1, 1):
        tb("RodFork", (1.275, 0.262, -BZ - 0.205), (1.275 + s * 0.03, 0.335, -BZ - 0.205 - s * 0.02), 0.0075, "pl_wood", 8)
    revolve("ForkTin", [(0.0, 0.0), (0.0, 0.05), (0.1, 0.05), (0.1, 0.043), (0.08, 0.042), (0.08, 0.0)], (1.275, 0.07, -BZ - 0.205), "y", "pl_red", 24)
    sweep_tube("Line", [tuple(rod[-1]), (2.16, -0.4, -BZ + 0.86), (2.4, WET + 0.02, -BZ + 0.93)], 0.0028, "pl_wh", 6)
    ball3("Bobber", (2.4, WET + 0.012, -BZ + 0.93), 0.03, "pl_red", 16)
    tb("BobberTop", (2.4, WET + 0.03, -BZ + 0.93), (2.4, WET + 0.066, -BZ + 0.93), 0.0085, "pl_wh", 10)
    with sub((0.68, 0.032, -BZ - 0.6), yaw=30):
        revolve("Bucket", [(0.012, 0.0), (0.0, 0.088), (0.005, 0.096), (0.19, 0.122), (0.196, 0.13), (0.204, 0.13), (0.204, 0.118), (0.1, 0.105), (0.1, 0.0)], (0, 0, 0), "y", "pl_bl", 32)
        sweep_tube("BucketBail", [(0.128 * math.cos(t), 0.19 - 0.02 * math.sin(t), 0.142 * math.sin(t)) for t in [math.pi * i / 12 for i in range(13)]], 0.0042, "pl_ch", 8)
        with sub((0.02, 0.2, -0.02), yaw=20, roll=188):      # the catch: a boot
            loft_rings("Boot", [[(x * k, y, z * k) for (x, z) in rrect(-0.042, 0.042, -0.045, 0.045, 0.035, 5)] for (y, k) in ((-0.06, 1.0), (0.06, 1.0), (0.12, 1.1), (0.14, 1.14))], "pl_lf2", sharp=60)
            loft_rings("Boot", [[(x * k, y - 0.1, z) for (x, z) in rrect(-0.044, 0.044, -0.16 * (0.55 + 0.45 * k), 0.048, 0.036, 5)] for (y, k) in ((-0.01, 1.05), (0.0, 1.05), (0.045, 0.95), (0.07, 0.6))], "pl_lf2", sharp=60)
            loft_rings("BootSole", [[(x, y, z) for (x, z) in rrect(-0.05, 0.05, -0.168, 0.055, 0.042, 5)] for y in (-0.134, -0.1155)], "pl_rub", sharp=40)
    # --- the skateboard, in the shallow end
    with sub((-1.25, SH + 0.081, 0.55), yaw=-28):
        D = []
        for i in range(33):
            x = -0.39 * math.cos(math.pi * i / 32)
            w = 0.098 * min(1.0, math.sqrt(max(0.0, 1 - (max(0.0, abs(x) - 0.3) / 0.0915) ** 2)) + 0.02)
            y = 0.045 * max(0.0, (abs(x) - 0.25) / 0.14) ** 1.6
            D.append([(x, y + b, a) for (a, b) in ((-w, 0.003), (w, 0.003), (w, 0.0135), (-w, 0.0135))])
        loft_rings("SkateDeck", D, "pl_red", sharp=40)
        loft_rings("SkateGrip", [[(p[0] * 0.985, p[1] + (0.009 if k < 2 else 0.0075), p[2] * 0.95) for k, p in enumerate(r)] for r in D], "pl_ink", sharp=40)
        for x in (-0.22, 0.22):
            rb("SkateTruck", x - 0.028, x + 0.028, -0.026, 0.005, -0.03, 0.03, 0.006, "pl_ch")
            rb("SkateTruck", x - 0.012, x + 0.012, -0.05, -0.02, -0.06, 0.06, 0.006, "pl_ch")
            tb("SkateAxle", (x, -0.045, -0.104), (x, -0.045, 0.104), 0.0105, "pl_ch", 12)
            for s in (-1, 1):
                tb("SkateWheel", (x, -0.045, s * 0.066), (x, -0.045, s * 0.098), 0.0355, "pl_yel", 20)
    # --- rules, the swim ring, the pump hatch
    RX, RZ = -AX - 0.6, AZ + 0.6
    tb("RulesPost", (RX, 0.042, RZ), (RX, 1.74, RZ), 0.0285, "pl_ch", 18)
    ball3("RulesCap", (RX, 1.745, RZ), 0.034, "pl_ch", 16)
    revolve("RulesFoot", [(0.0, 0.0), (0.0, 0.09), (0.014, 0.088), (0.03, 0.042), (0.03, 0.0)], (RX, 0.03, RZ), "y", "pl_st", 24)
    with sub((RX, 1.36, RZ - 0.042), roll=-4):
        rb("RulesBoard", -0.25, 0.25, -0.34, 0.34, -0.012, 0.016, 0.008, "pl_wh")
        rb("RulesHead", -0.235, 0.235, 0.215, 0.325, -0.0205, 0.0, 0.004, "pl_n")
        text_mesh("RulesText", "POOL RULES", 0.062, lambda u, v, w: (-u, 0.27 + v, -0.0205 - w), 0.0065, "pl_wh", bold=0.04, res=3)
        for (i, (s, c)) in enumerate((("NO RUNNING", "pl_ink"), ("NO DIVING", "pl_red"), ("NO LIFEGUARD", "pl_ink"), ("NO WATER", "pl_ink"), ("NO REFUNDS", "pl_ink"))):
            text_mesh("RulesText", s, 0.05, lambda u, v, w, i=i: (-u, 0.145 - 0.092 * i + v, -0.012 - w), 0.0065, c, bold=0.04, res=2)
        for y in (-0.28, 0.17):
            rb("RulesClamp", -0.045, 0.045, y - 0.016, y + 0.016, 0.006, 0.0345, 0.003, "pl_st")
            for s in (-1, 1):
                tb("RulesBolt", (s * 0.228, y, -0.01), (s * 0.228, y, -0.0195), 0.0095, "pl_r", 10)
    with sub((-2.4, 0.034, BZ + 0.7), yaw=10):
        for j in range(8):               # striped, gone soft
            rings = [[((0.255 + 0.078 * math.cos(t)) * math.cos(a), 0.046 + 0.046 * math.sin(t) * (0.82 + 0.18 * math.sin(a * 3)), (0.255 + 0.078 * math.cos(t)) * math.sin(a)) for t in [2 * math.pi * i / 16 for i in range(16)]] for a in [(math.pi / 4) * (j + i / 5) for i in range(6)]]
            loft_rings("SwimRing", rings, "pl_red" if j % 2 else "pl_wh", cap=False, sharp=80)
        tb("SwimValve", (0.255, 0.085, 0.0), (0.262, 0.108, 0.0), 0.01, "pl_wh", 10)
    rb("PumpFrame", AX + 0.1, AX + 0.8, 0.02, 0.052, -AZ - 0.8, -AZ - 0.1, 0.006, "pl_st")
    o = rb("PumpHatch", AX + 0.13, AX + 0.77, 0.03, 0.066, -AZ - 0.77, -AZ - 0.13, 0.008, "pl_al")
    rust_on(o, "pl_al", 5, 0.2, k=5.0)
    for i in range(6):                   # tread bars
        for j in range(6):
            if not (i in (2, 3) and j in (2, 3)):
                with sub((AX + 0.2 + i * 0.1, 0.066, -AZ - 0.7 + j * 0.1), yaw=45 if (i + j) % 2 else -45):
                    rb("PumpTread", -0.026, 0.026, -0.004, 0.0065, -0.006, 0.006, 0.002, "pl_st")
    sweep_tube("PumpHandle", smooth_path([(AX + 0.38, 0.062, -AZ - 0.45), (AX + 0.38, 0.098, -AZ - 0.45), (AX + 0.52, 0.098, -AZ - 0.45), (AX + 0.52, 0.062, -AZ - 0.45)], 3), 0.0095, "pl_ch", 10)
    # --- leaves blown into the corners
    for k in range(34):
        x, z = (rnd.uniform(-2.0, 1.7), rnd.choice((-1, 1)) * (1.42 - abs(rnd.gauss(0, 0.28)))) if k < 24 else (rnd.uniform(-0.6, 1.5), rnd.uniform(-1.0, 1.0))
        leaf3("DryLeaf", (x, fy(x) + 0.018, z), rnd.uniform(0, 360), rnd.uniform(-4, 14), rnd.uniform(0.07, 0.12), 0.055, rnd.choice(("pl_lf", "pl_lf", "pl_lf2", "pl_r")), 0.5, 0.35, n=4)
    for (x, z, h, k) in ((-2.75, 1.3, 0.34, 1), (-0.5, -1.38, 0.28, 2), (0.95, 1.38, 0.3, 3)):
        weeds((x, fy(x) - 0.005, z), 8, h, 4624 + k, r=0.04)
    # --- the fence: hooped pickets between round posts
    FX, FZ, FH = AX + 0.84, AZ + 0.84, 1.0
    f_col = []

    def bay(p0, p1, flat=None):
        def pt(t, h):
            x, z = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            return (x, 0.035 + h, z) if flat is None else (x + flat[0] * h, 0.056 + h * 0.078, z + flat[1] * h)
        tb("FenceRail", pt(0.0, 0.8), pt(1.0, 0.8), 0.0185, "pl_f", 12)
        tb("FenceRail", pt(0.0, 0.11), pt(1.0, 0.11), 0.0185, "pl_f", 12)
        n = 8
        Lb = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        for q in range(0, n, 2):
            if flat is None and rnd.random() < 0.07:
                continue                 # a hoop gone
            a, b = (q + 0.5) / n, (q + 1.5) / n
            r = (b - a) / 2
            P = [pt(a, 0.17), pt(a, 0.8)] + [pt((a + b) / 2 - r * math.cos(math.pi * i / 8), 0.87 + r * Lb * math.sin(math.pi * i / 8)) for i in range(9)] + [pt(b, 0.8), pt(b, 0.17)]
            sweep_tube("FenceHoop", P, 0.0085, "pl_f", 8)
            for t in (a, b):
                tb("FenceFoot", pt(t, 0.1), pt(t, 0.18 + 0.05 * rnd.random()), 0.0088, "pl_r", 8)

    def post(x, z, lean=0.0):
        revolve("FenceFlange", [(0.0, 0.0), (0.0, 0.062), (0.01, 0.06), (0.02, 0.036), (0.02, 0.0)], (x, 0.033, z), "y", "pl_st", 18)
        o = tb("FencePost", (x, 0.04, z), (x + lean, FH, z), 0.0275, "pl_f", 16)
        densify(o, 0.06)
        paint_rules(o, [("pl_r", lambda p, *_n: N3(p, 9.0, x + z) * 0.7 + 0.16 - (p.y - 0.04) * 1.15, ["pl_f"])])
        ball3("FenceCap", (x + lean, FH + 0.008, z), 0.0375, "pl_ch", 16, rings=7)
    sides = [([(-FX + 2 * FX * q / 8, sz * FZ) for q in range(9)], (0.0, sz)) for sz in (-1, 1)]
    sides += [([(sx * FX, -FZ + 2 * FZ * q / 5) for q in range(6)], (sx, 0.0)) for sx in (-1, 1)]
    for (si, (posts, out)) in enumerate(sides):
        for (q, (x, z)) in enumerate(posts if si < 2 else posts[1:-1]):
            post(x, z, 0.05 if (si, q) == (1, 6) else 0.0)
        for q in range(len(posts) - 1):
            p0, p1 = posts[q], posts[q + 1]
            if (si, q) == (0, 3):        # north gate, swung out
                g1 = (p0[0] + 0.2, p0[1] + out[1] * (p1[0] - p0[0]) * 0.97)
                bay(p0, g1)
                tb("GateStile", (g1[0], 0.1, g1[1]), (g1[0], FH - 0.05, g1[1]), 0.0225, "pl_f", 14)
                ball3("GateCap", (g1[0], FH - 0.05, g1[1]), 0.027, "pl_f", 14, rings=6)
                tb("GateLatch", (g1[0], 0.62, g1[1]), (g1[0] + 0.1, 0.62, g1[1]), 0.0115, "pl_ch", 12)
                for y in (0.145, 0.835):
                    tb("GateHinge", (p0[0] + 0.004, y - 0.035, p0[1] - 0.03), (p0[0] + 0.004, y + 0.035, p0[1] - 0.03), 0.0285, "pl_ch", 14)
            elif (si, q) == (1, 5):      # south gate, off its hinges
                bay((p0[0] + 0.25, p0[1] - 0.25), (p1[0] + 0.05, p1[1] - 0.4), flat=(0.12, -0.99))
            elif (si, q) == (2, 1):      # kicked flat over the coping
                bay((p0[0] + 0.06, p0[1]), (p1[0] + 0.06, p1[1]), flat=(1.0, 0.0))
            else:
                bay(p0, p1)
                f_col.append(box_pts(min(p0[0], p1[0]) - 0.025, max(p0[0], p1[0]) + 0.025, 0.0, FH, min(p0[1], p1[1]) - 0.025, max(p0[1], p1[1]) + 0.025))
    col_parts(f_col + [box_pts(-BX - TW, BX + TW, BOT, 0.0, -BZ - TW, -BZ), box_pts(-BX - TW, BX + TW, BOT, 0.0, BZ, BZ + TW),
               box_pts(-BX - TW, -BX, BOT, 0.0, -BZ, BZ), box_pts(BX, BX + TW, BOT, 0.0, -BZ, BZ),
               [(x, y, z) for z in (-BZ, BZ) for (x, y) in ((-BX, SH), (X0, SH), (BX, DP), (BX, BOT), (-BX, BOT))],
               box_pts(-BX, -BX + 0.84, SH, SH + 0.3, -BZ, -0.1), box_pts(-BX, -BX + 0.42, SH, SH + 0.6, -BZ, -0.1),
               box_pts(BX - 0.35, BX + 1.02, 0.0, 0.58, -0.3, 0.3), box_pts(2.3, 2.6, DP, DP + 0.8, 0.0, 0.9)])
