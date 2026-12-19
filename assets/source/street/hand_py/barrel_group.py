# barrel_group: three oil drums. The blue one is a fire barrel, its side full of punched holes, cold
# ash and a grate on top; the red one is dented, open and full of rain with a paper boat on it; the
# third lies on its side, bung out, leaking. A jerry can and a funnel. The old collision and size.
COLORS.update(roles({"ba_bl": "navy", "ba_rd": "red_dk", "ba_gr": "green_deep", "ba_ru": "rust", "ba_soot": "black", "ba_in": "gunmetal", "ba_st": "steel_dk", "ba_wat": "denim", "ba_pap": "paper", "ba_oil": "black",
                     "ba_ylw": "amber", "ba_ash": "stone_dk", "ba_w": "wood_dk", "ba_w2": "wood", "ba_ink": "black", "ba_jc": "green_deep"}))
BA_R, BA_H = 0.285, 0.88


def ba_prof(open_top, lid=True):
    """The shell from the bottom center up: chime, body with its two rolling hoops, top chime."""
    R = BA_R
    P = [(0.016, 0.0), (0.016, R - 0.012), (0.0, R - 0.009), (0.0, R + 0.008), (0.014, R + 0.008), (0.02, R - 0.002)]
    for y in (0.07, 0.13, 0.19, 0.24):
        P.append((y, R - 0.002))
    for yc in (0.295, 0.585):
        P += [(yc - 0.028, R - 0.002), (yc - 0.016, R + 0.005), (yc - 0.006, R + 0.012), (yc + 0.006, R + 0.012), (yc + 0.016, R + 0.005), (yc + 0.028, R - 0.002)]
        P += [(yc + 0.08, R - 0.002), (yc + 0.14, R - 0.002), (yc + 0.2, R - 0.002)]
    P += [(BA_H - 0.02, R - 0.002), (BA_H - 0.014, R + 0.008), (BA_H, R + 0.008), (BA_H, R - 0.009)]
    if open_top:
        pass                  # the lining is its own part: ba_drum
    else:
        P += [(BA_H - 0.016, R - 0.012), (BA_H - 0.016, 0.0)]
    return P


def ba_uncap(o, inv, o_):
    """revolve() closes an open end: takes that lid off again."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    lid = []
    for f in bm.faces:
        q = inv @ (b2g(f.calc_center_median()) - o_)
        if q.y > BA_H - 0.0015 and math.hypot(q.x, q.z) < BA_R - 0.04:
            lid.append(f)
    bmesh.ops.delete(bm, geom=lid, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def ba_drum(mk, seed, open_top=False, dents=(), level=0.0, band=None, soot=False):
    def put(p, i=0, k=0):
        v = Vector(p)
        for (c, r, d) in dents:
            q = (v - Vector(c)).length / r
            if q < 1:
                n = Vector((c[0], 0, c[2])).normalized()
                v -= n * d * (1 - q * q) ** 1.5 * (1 + 0.4 * N3((v.x * 12, v.y * 12, v.z * 12), 1.0, seed))
        return tuple(v)
    o = revolve("Drum", ba_prof(open_top), (0, 0, 0), "y", mk, 52, deform=put, sharp=40)
    R_, o_ = _XF[0] or (_rot(), Vector((0.0, 0.0, 0.0)))
    inv = R_.transposed()
    loc = lambda p: inv @ (p - o_)

    def rust(p, *_n):
        q = loc(p)
        return 0.5 * N3((q.x * 4 + seed, q.y * 5, q.z * 4), 1.0, 4) + 0.28 * N3((q.x * 13, q.y * 10, q.z * 13), 1.0, 7) - 0.3 + level + 0.5 * max(0.0, 1 - q.y / 0.1) + 0.35 * max(0.0, 1 - (BA_H - q.y) / 0.05)
    rules = []
    if open_top:
        ba_uncap(o, inv, o_)
        li = revolve("DrumLining", [(BA_H, BA_R - 0.009), (BA_H - 0.02, BA_R - 0.012)] + [(y, BA_R - 0.012) for y in (0.8, 0.72, 0.64, 0.56, 0.48, 0.4, 0.3, 0.2, 0.1, 0.04)] + [(0.04, 0.0)], (0, 0, 0), "y", "ba_in", 52, deform=put, sharp=40)
        ba_uncap(li, inv, o_)
        bm = bmesh.new()      # seen from inside: every face turned that way
        bm.from_mesh(li.data)
        bm.normal_update()
        wall = [f for f in bm.faces if abs((inv @ b2g(f.normal)).y) < 0.3]
        if sum((inv @ b2g(f.normal)).dot(inv @ (b2g(f.calc_center_median()) - o_)) > 0 for f in wall) > len(wall) / 2:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(li.data)
        bm.free()
    if soot:
        rules.append(("ba_soot", lambda p, *_n: loc(p).y - 0.66 + 0.16 * N3((math.atan2(loc(p).z, loc(p).x) * 2.2, 0, seed), 1.0, 3), [mk]))
    if band:
        rules.append((band, lambda p, *_n: 0.1 - abs(loc(p).y - 0.44), [mk]))
    densify(o, 0.045)
    paint_rules(o, rules + [("ba_ru", rust, [mk] + ([band] if band else []))])
    return o


def ba_label(a, y, f):
    """Runs f(place) for something wrapped on the drum at angle a, height y."""
    def place(u, v, w):
        t = a + u / BA_R
        r = BA_R + w
        return (r * math.cos(t), y + v, r * math.sin(t))
    f(place)


def barrel_group():
    at()
    # --- the fire barrel
    with sub((-0.35, 0, -0.2), yaw=0):
        ba_drum("ba_bl", 2, True, level=0.06, soot=True)
        for row, y in enumerate((0.14, 0.205)):        # punched air holes: dark, with a torn lip
            for k in range(12):
                a = 2 * math.pi * (k + 0.5 * row) / 12
                d = Vector((math.cos(a), 0, math.sin(a)))
                c = Vector((0, y, 0)) + d * (BA_R - 0.002)
                tb("AirHole", tuple(c - d * 0.004), tuple(c + d * 0.0062), 0.0155, "ba_soot", 12)
                hoopd = [tuple(c + d * 0.005 + Vector((-d.z, 0, d.x)) * 0.0165 * math.cos(t) + Vector((0, 1, 0)) * 0.0165 * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]]
                sweep_tube("HoleLip", hoopd, 0.0035, "ba_ru", 6, closed=True)
        revolve("Ash", [(0.6, 0.0), (0.6, BA_R - 0.0125), (0.71, BA_R - 0.0125), (0.735, 0.17), (0.755, 0.06), (0.75, 0.0)], (0, 0, 0), "y", "ba_ash", 30, deform=lambda p, i=0, k=0: (p[0], p[1] + (0.02 * N3((p[0] * 14, 1, p[2] * 14), 1.0, 3) if p[1] > 0.72 else 0), p[2]), sharp=70)
        for (a, b, r) in (((-0.17, 0.75, -0.1), (0.14, 0.83, 0.08), 0.028), ((0.1, 0.75, -0.16), (-0.08, 0.845, 0.12), 0.024), ((0.17, 0.745, 0.04), (-0.06, 0.8, -0.12), 0.026)):
            tb("Log", a, b, r, "ba_soot", 12, r1=r * 0.85)
        for k in range(9):                             # the grate, pushed half across
            x = -0.02 + k * 0.032
            h = math.sqrt(max(0.0, 0.29 ** 2 - x * x))
            tb("Grate", (x, BA_H + 0.004, -h), (x, BA_H + 0.004, h), 0.0045, "ba_st", 8)
        for z in (-0.12, 0.12):
            tb("Grate", (-0.035, BA_H + 0.011, z), (0.262, BA_H + 0.011, z), 0.0045, "ba_st", 8)
        sweep_tube("Sausage", smooth_path([(0.06, BA_H + 0.028, -0.05), (0.12, BA_H + 0.028, -0.03), (0.18, BA_H + 0.028, -0.055)], 5), 0.014, "ba_soot", 14)
    # --- the red one: open, dented, rainwater to the brim, a paper boat
    with sub((0.3, 0, -0.3), yaw=0):
        ba_drum("ba_rd", 5, True, dents=(((0.1, 0.46, -0.28), 0.22, 0.06), ((0.27, 0.16, -0.12), 0.14, 0.03)), band="ba_pap")
        ba_label(math.radians(-125), 0.44, lambda pl: text_mesh("DrumText", "SOUP", 0.12, lambda u, v, w: pl(-u, v, w), 0.0065, "ba_ink", bold=0.03, res=3))
        ba_label(math.radians(102), 0.44, lambda pl: text_mesh("DrumText", "NOT SOUP", 0.085, lambda u, v, w: pl(-u, v, w), 0.0065, "ba_rd", bold=0.03, res=3))
        revolve("Rain", [(0.7, 0.0), (0.7, BA_R - 0.0125), (0.82, BA_R - 0.0125), (0.82, 0.0)], (0, 0, 0), "y", "ba_wat", 44)
        with sub((0.05, 0.818, 0.02), yaw=35):         # the boat: hull and the peak in the middle
            for s in (-1, 1):
                weld(loft_rings("Boat", [[(s * x0, 0.0, z0), (s * (x0 + 0.004), 0.0, z0), (s * (x1 + 0.004), y1, z1), (s * x1, y1, z1)] for (x0, z0, x1, y1, z1) in ((0.0, -0.06, 0.0, 0.056, -0.1), (0.012, -0.03, 0.03, 0.04, -0.045), (0.018, 0.0, 0.04, 0.034, 0.0), (0.012, 0.03, 0.03, 0.04, 0.045), (0.0, 0.06, 0.0, 0.056, 0.1))], "ba_pap", sharp=30))
            weld(slab("Sail", [(-0.05, 0.004), (0.05, 0.004), (0.0, 0.095)], lambda u, v, w: (w, v, u), -0.003, 0.003, "ba_pap"))
        leaf_pts = [(0.0, -0.035), (0.016, -0.01), (0.012, 0.02), (0.0, 0.035), (-0.012, 0.02), (-0.016, -0.01)]
        for (x, z, yw) in ((-0.14, -0.08, 20), (-0.05, 0.17, 110), (0.16, -0.14, 70)):
            with sub((x, 0.82, z), yaw=yw):
                weld(slab("FloatLeaf", leaf_pts, lambda u, v, w: (u, w, v), -0.001, 0.0065, "ba_ylw"))
    # its lid, leaned on it
    with sub((0.655, 0.0, -0.36), yaw=8, roll=17):
        revolve("Lid", [(-0.006, 0.0), (-0.006, 0.272), (-0.016, 0.276), (-0.016, 0.296), (0.008, 0.296), (0.008, 0.276), (0.006, 0.27), (0.006, 0.0)], (0.0, 0.296, 0), "x", "ba_rd", 48)
        tb("LidBung", (0.004, 0.44, 0.05), (0.018, 0.44, 0.05), 0.03, "ba_st", 18)
    # --- the one on its side
    with sub((0.63, 0.297, 0.52), yaw=8, roll=90):
        ba_drum("ba_gr", 9, False, dents=(((0.2, 0.2, -0.2), 0.18, 0.04),), level=0.04, band="ba_ylw")
        ba_label(math.radians(42), 0.44, lambda pl: text_mesh("DrumText", "OOPS", 0.075, lambda u, v, w: pl(-v, -u, w), 0.0065, "ba_ink", bold=0.03, res=3))
        tb("Bung", (0.14, BA_H - 0.018, 0.1), (0.14, BA_H + 0.004, 0.1), 0.03, "ba_st", 18)
        tb("BungHole", (-0.19, BA_H - 0.018, 0.0), (-0.19, BA_H - 0.008, 0.0), 0.026, "ba_oil", 18)
        hp = [(-0.19 + 0.029 * math.cos(t), BA_H - 0.012, 0.029 * math.sin(t)) for t in [2 * math.pi * i / 18 for i in range(18)]]
        sweep_tube("BungLip", hp, 0.006, "ba_st", 8, closed=True)
    # chocks so it stays put
    for (x, z, yw) in ((0.02, 0.82, 0), (0.1, 0.22, 180)):
        with sub((x, 0, z), yaw=yw + 8):
            weld(slab("Chock", [(-0.07, 0.0), (0.06, 0.0), (-0.07, 0.085)], lambda u, v, w: (w, v, -u), -0.045, 0.045, "ba_w2"))
    # --- the jerry can: pressed X on both sides, three handles, a cap on its chain
    with sub((-0.775, 0.0, 0.36), yaw=-6):
        loft_rings("JerryCan", [[(x, y, z) for (x, z) in rrect(-w, w, -d, d, 0.035, 5)] for (y, w, d) in ((0.0, 0.16, 0.066), (0.012, 0.172, 0.078), (0.36, 0.172, 0.078), (0.395, 0.162, 0.074), (0.41, 0.14, 0.06))], "ba_jc", sharp=60)
        for s in (-1, 1):
            for (a, b) in (((-0.11, 0.07), (0.11, 0.32)), ((-0.11, 0.32), (0.11, 0.07))):
                tb("JerryRib", (a[0], a[1], s * 0.076), (b[0], b[1], s * 0.076), 0.011, "ba_jc", 12)
            text_mesh("JerryText", "WATER?", 0.05, lambda u, v, w, s=s: (s * u, 0.355 + v, s * (0.078 + w)), 0.0065, "ba_pap", bold=0.03, res=3) if s < 0 else None
        for z in (-0.034, 0.0, 0.034):
            sweep_tube("JerryHandle", [(-0.125, 0.398, z), (-0.11, 0.452, z), (0.03, 0.452, z), (0.045, 0.405, z)], 0.0085, "ba_jc", 10)
        tb("JerrySpout", (0.105, 0.395, 0.0), (0.135, 0.45, 0.0), 0.026, "ba_jc", 18)
        tb("JerryCap", (0.133, 0.447, 0.0), (0.147, 0.472, 0.0), 0.032, "ba_st", 18)
    # the funnel, upside down on the ground, and the leak
    revolve("Funnel", [(0.0, 0.1), (0.0, 0.104), (0.008, 0.104), (0.075, 0.026), (0.085, 0.018), (0.16, 0.013), (0.16, 0.009), (0.085, 0.012), (0.07, 0.02), (0.006, 0.098)], (-0.42, 0, 0.48), "y", "ba_st", 30)
    blot("Leak", (-0.36, 0.0, 0.66), 0.22, 0.15, 5, "ba_oil", 0.012, 0.3, 48)
    for (x, z, h, k) in ((-0.78, -0.4, 0.3, 1), (0.72, -0.6, 0.26, 2), (-0.1, 0.84, 0.22, 3), (0.0, 0.05, 0.3, 4)):
        weeds((x, 0.0, z), 6, h, 7510 + k)
    col_parts([cyl_pts(-0.35, -0.2, 0.3, 0.0, 0.92, 8), cyl_pts(0.3, -0.3, 0.3, 0.0, 0.92, 8),
               box_pts(-0.3, 0.65, 0.0, 0.6, 0.25, 0.85), box_pts(-0.95, -0.6, 0.0, 0.46, 0.28, 0.44)])
