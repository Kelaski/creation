# street_lamp: an old town post-top light. A cast, fluted foot with its service hatch hanging by one
# screw and the wires pulled out, a steel post dented and scraped by a car, and an enameled wave
# reflector on five ribs with a bare bulb under it (its glass bowl is smashed: shards stand in the
# ring). Only the bulb glows. LampLight in the scene sits at the bulb's center (0, 5.8, 0); the dish
# rim is 17 degrees above it, which is where the light's beam picture (the scene's projector) ends.
# Collision: the same eight-sided post as before, 0.15 m in radius and 6 m tall.
COLORS.update(roles({"l_green": "iron", "l_fade": "green_deep", "l_enam": "green_deep", "l_enf": "trim_green", "l_iron": "iron", "l_steel": "steel_dk", "l_wht": "white", "l_dark": "black",
                     "l_gls": "glass_paint", "l_por": "stone_dk", "l_red": "red_dk", "l_yel": "brass", "l_paper": "paper", "l_ink": "trim_charcoal",
                     "l_scrape": "maroon", "l_tape": "cardboard", "l_nut": "gunmetal"}))
L_BULB = 5.8
L_FOOT = [(0.0, 0.204), (0.034, 0.204), (0.046, 0.198), (0.052, 0.186), (0.054, 0.16), (0.072, 0.152), (0.1, 0.146), (0.14, 0.142), (0.25, 0.1375),
          (0.39, 0.136), (0.43, 0.139), (0.465, 0.148), (0.485, 0.157), (0.553, 0.157), (0.57, 0.147), (0.59, 0.125), (0.615, 0.107), (0.65, 0.096), (0.658, 0.08)]
L_POST = [(0.62, 0.087), (2.4, 0.074), (5.45, 0.056)]
L_NF = 12   # flutes


def l_r(y):
    return lin(L_POST, y)


def l_ring(y, r, n, f=None):
    out = []
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        rr = r - (f(t, y) if f else 0.0)
        out.append((rr * math.cos(t), y, rr * math.sin(t)))
    return out


def l_wrap(base, ac, w, y0, y1, off, mk, t=0.002, curl=0.0, nu=8, nv=6):
    """A sheet pasted round the post: ac the angle of its middle (degrees), w its width, off above the steel."""
    bm = bmesh.new()
    V = []
    for j in range(nv + 1):
        y = y0 + (y1 - y0) * j / nv
        row = []
        for i in range(nu + 1):
            r = l_r(y) + off
            u = -1 + 2 * i / nu
            lift = curl * max(0.0, u - 0.3) ** 2 * max(0.0, 1.2 - 2.6 * j / nv) ** 2   # the lower right corner comes loose
            a = math.radians(ac) + u * w / 2 / r
            row.append(bm.verts.new(V3(((r + lift) * math.cos(a), y, (r + lift) * math.sin(a)))))
        V.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]))
    bm.normal_update()
    f = bm.faces[:][0]
    c = f.calc_center_median()
    if f.normal.dot(Vector((c.x, c.y, 0.0))) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from(base, bm, [mk], sharp=50)
    thicken(o, t, inner=0, rim=0)
    return o


def l_on(ac, off):
    """place() for lettering on the post: u to the reader's right, v from the height given by yc."""
    def mkp(yc):
        def place(u, v, w):
            r = l_r(yc + v) + off + w
            a = math.radians(ac) - u / r
            return (r * math.cos(a), yc + v, r * math.sin(a))
        return place
    return mkp


def l_foot():
    def flute(t, y):
        if not 0.075 < y < 0.45:
            return 0.0
        e = min(1.0, (y - 0.075) / 0.05, (0.45 - y) / 0.03)
        near = abs(math.remainder(t + math.pi / 2, 2 * math.pi)) * 0.138   # none on the hatch (towards -z)
        e *= max(0.0, min(1.0, (near - 0.066) / 0.02))
        return 0.016 * e * max(0.0, math.cos(L_NF * (t + math.pi / 2))) ** 0.8
    bm = skin([l_ring(y, r, 48, flute) for (y, r) in L_FOOT])
    hatch = opening(bm, lambda p: sd_rrect(p.x, p.y, -0.05, 0.05, 0.155, 0.41, 0.022), lambda x: b2g(x.calc_center_median()).z < -0.08)
    rim = [lp for lp in loops(bm) if 0.1 < sum(p[1] for p in lp) / len(lp) < 0.5]
    for lp in rim:   # a raised lip round the hole
        pts = [lp[0]]
        for p in lp[1:]:
            if (Vector(p) - Vector(pts[-1])).length > 0.019:
                pts.append(p)
        sweep_tube("HatchLip", [tuple(p) for p in pts], 0.006, "l_green", 5, closed=True)
    o = obj_from("Foot", bm, ["l_green"], sharp=50)
    grime(o, ["l_green"], seed=3, low=0.0, low_h=0.085, patch=0.6, fade="l_fade", fade_at=0.6, k=7.0, L=0.12,
          streaks=[((0.03, 0.15, -0.15), 0.09, 0.014), ((-0.1, 0.478, -0.11), 0.2, 0.013), ((0.12, 0.478, 0.08), 0.26, 0.016), ((-0.05, 0.478, 0.14), 0.16, 0.012)])
    # the hatch cover: swung down round its top right screw, resting on the foot
    piv, A = Vector((0.036, 0.39, 0.0)), math.radians(-34)
    for v in hatch.verts:
        p = b2g(v.co)
        q = p - piv
        r0 = math.hypot(p.x, p.z)
        x, y = piv.x + q.x * math.cos(A) - q.y * math.sin(A), piv.y + q.x * math.sin(A) + q.y * math.cos(A)
        rr = lin(L_FOOT, max(0.06, y)) + 0.012 + (r0 - 0.137) * 0.3
        v.co = g2b((rr * math.sin(x / 0.14), y, -rr * math.cos(x / 0.14)))   # laid on the foot's own curve
    hatch.normal_update()
    d = obj_from("Hatch", hatch, ["l_enam"], sharp=50)
    thicken(d, 0.006, inner=0, rim=0)
    grime(d, ["l_enam"], seed=8, patch=0.42, k=13.0, L=0.05)

    def scr(x, y, r, mk, h=0.01):
        rr = lin(L_FOOT, y)
        n = Vector((math.sin(x / 0.14), 0, -math.cos(x / 0.14)))
        tb("Screw", tuple(n * (rr - 0.006) + Vector((0, y, 0))), tuple(n * (rr + h) + Vector((0, y, 0))), r, mk, 8)
    scr(piv.x, piv.y, 0.0085, "l_nut", 0.019)
    # inside: a back board with fuses, and three wires pulled out over the sill
    for (c, h) in (((0, 0.2825, -0.066), (0.056, 0.134, 0.004)), ((0.0545, 0.2825, -0.095), (0.003, 0.134, 0.03)), ((-0.0545, 0.2825, -0.095), (0.003, 0.134, 0.03)),
                   ((0, 0.1495, -0.097), (0.051, 0.003, 0.029)), ((0, 0.4155, -0.097), (0.051, 0.003, 0.029))):
        bx("Niche", c, h, "l_dark")
    bx("FuseBoard", (0, 0.28, -0.077), (0.036, 0.08, 0.009), "l_por")
    for (x, y) in ((-0.019, 0.315), (0.019, 0.315)):
        tb("Fuse", (x, y - 0.026, -0.094), (x, y + 0.026, -0.094), 0.01, "l_yel", 10)
    for (mk, x, dx, ly, s) in (("l_red", -0.028, -0.018, 0.135, 0), ("l_yel", -0.012, 0.004, 0.1, 1), ("l_dark", 0.004, 0.02, 0.15, 2)):
        path = [(x, 0.25, -0.083), (x, 0.222, -0.1), (x * 0.9, 0.19, -0.128), (x + dx * 0.2, 0.172, -0.149), (x + dx * 0.6, 0.157, -0.1615), (x + dx, ly + 0.006, -0.163), (x + dx * 1.5, ly - 0.012, -0.172)]
        sweep_tube("Wire", smooth_path(path, 2), 0.0046, mk, 6)
        sweep_tube("WireEnd", [path[-1], tuple(Vector(path[-1]) + (Vector(path[-1]) - Vector(path[-2])).normalized() * 0.012)], 0.0024, "copper", 5)
    # cast lettering on the band, anchor nuts on the flange (one gone, its stud rusting)
    text_mesh("Cast", "POOPVILLE", 0.034, lambda u, v, w: ((0.157 + w) * math.sin(-u / 0.157), 0.519 + v, -(0.157 + w) * math.cos(-u / 0.157)), 0.0045, "l_yel", bold=0.012, res=2)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = 0.178 * math.cos(a), 0.178 * math.sin(a)
        tb("Stud", (c, 0.04, s), (c, 0.082, s), 0.0085, "rust" if i == 2 else "l_nut", 10)
        if i != 2:
            tb("Nut", (c, 0.046, s), (c, 0.067, s), 0.0165, "l_nut", 6)


def smooth_path(p, n=3):
    """Catmull-Rom through the points p, n steps between each two."""
    P_ = [Vector(q) for q in p]
    P_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]
    out = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(P_[-2])]


def l_post():
    ys = [0.62, 0.72, 0.79, 0.85, 0.9, 0.95, 1.0, 1.05, 1.11, 1.18, 1.8, 2.6, 3.4, 4.4, 5.46]

    bm = skin([l_ring(y, l_r(y), 26) for y in ys], cap0=True, cap1=True)
    hit = Vector((-0.085, 0.93, -0.03))
    dent(bm, [(tuple(hit), 0.18, 0.042), ((-0.05, 1.16, -0.07), 0.1, 0.012)])
    o = obj_from("Shaft", bm, ["l_green"], sharp=35)

    def scrape(p, n):   # the car's paint: level smears across the dent
        if p.x > 0:
            return -1.0
        return max(1 - math.hypot((p.y - y0 - 0.12 * (p.z - z0)) / h, (p.z - z0) / w) + 0.2 * N3(p, 30, 5, 80) for (y0, z0, h, w) in ((0.972, -0.02, 0.011, 0.08), (0.918, -0.035, 0.018, 0.06)))
    fine(o, lambda p: max(abs(p.y - 0.925) - 0.05, p.x + 0.02), L=0.035, reach=0.03)
    grime(o, ["l_green"], seed=5, patch=0.62, k=3.4, L=0.19,
          extra=[("l_fade", lambda p, n: 0.9 * N3(p, 1.1, 31, 0.5) + 0.35 * n.x - 0.16, ["l_green"]), ("l_scrape", scrape, ["l_green", "l_fade"])],
          streaks=[((0.05, 2.36, 0.06), 0.55, 0.02), ((-0.07, 2.36, -0.02), 0.34, 0.018), ((0.03, 5.0, -0.05), 0.8, 0.018), ((-0.05, 5.0, 0.03), 0.5, 0.016), ((-0.05, 5.4, -0.02), 0.25, 0.014)])
    for (y, w) in ((2.4, 0.026), (5.04, 0.022)):   # cast collars: a bead between two fillets
        r = l_r(y)
        revolve("Collar", [(-0.05, r - 0.004), (-0.048, r + 0.0075), (-0.03, r + 0.0095), (-0.022, r + w * 0.76), (-0.009, r + w), (0.009, r + w),
                               (0.022, r + w * 0.76), (0.03, r + 0.0095), (0.048, r + 0.0075), (0.05, r - 0.004)], (0, y, 0), "y", "l_green", 20)
    # the ladder bar, one end bent down by somebody's ladder
    y = 5.17
    path = [(-0.185, y - 0.045, 0.0), (-0.172, y - 0.022, 0.0), (-0.15, y - 0.006, 0.0), (-0.12, y, 0.0), (0.0, y, 0.0), (0.185, y, 0.0)]
    sweep_tube("RestBar", path, 0.013, "l_nut", 10)
    tb("RestHub", (-0.074, y, 0.0), (0.074, y, 0.0), 0.024, "l_green", 16)
    for (c, d) in ((path[0], (-0.45, -0.9, 0)), (path[-1], (1, 0, 0))):
        d = Vector(d).normalized()
        n = [(h, math.sqrt(max(0.0, 0.021 ** 2 - h * h))) for h in (-0.021, -0.018, -0.0105, 0.0, 0.0105, 0.018, 0.021)]
        revolve("RestKnob", n, c, "x", "l_nut", 10)
    # a steel strap left from a banner, its buckle on the +x side
    for y in (3.32,):
        r = l_r(y)
        hoop("Strap", [(y - 0.011, r - 0.002), (y - 0.011, r + 0.008), (y + 0.011, r + 0.008), (y + 0.011, r - 0.002)], (0, 0, 0), "y", "l_steel", 20)
        rb("Buckle", r - 0.01, r + 0.017, y - 0.016, y + 0.016, -0.014, 0.014, 0.004, "l_nut")
    # a lost-pet flyer: its photo painted on, a loose corner, tape, and half an older sheet under it
    ac, yc = -62.0, 1.56
    f = l_wrap("Flyer", ac, 0.135, yc - 0.1, yc + 0.1, 0.0065, "l_paper", t=0.002, curl=0.05)
    densify(f, 0.014)
    a0 = math.radians(ac)

    def uv(p):
        a = math.remainder(math.atan2(p.z, p.x) - a0, 2 * math.pi)
        return (-a * l_r(yc), p.y - yc)

    def photo(p, n):
        u, v = uv(p)
        return -sd_rrect(u, v, -0.045, 0.045, -0.045, 0.035, 0.004)

    def cat(p, n):   # a cat's face, big enough to read
        u, v = uv(p)
        head = 0.028 - math.hypot(u * 0.92, v + 0.014)
        ears = min(v - 0.0, (0.027 - v) * 0.5 - abs(abs(u) - 0.0185), 0.03 - abs(u))
        return min(max(head, ears), photo(p, n))

    def tape(p, n):
        u, v = uv(p)
        return max(min(0.024 - abs(u), v - 0.086), min(u - 0.04, 0.02 - abs(v + 0.083)))
    paint_rules(f, [("l_tape", photo, ["l_paper"]), ("l_ink", cat, ["l_tape"]),
                    ("l_ink", lambda p, n: min(0.0035 - abs(uv(p)[1] + 0.062), 0.046 - abs(uv(p)[0])), ["l_paper"]),
                    ("l_ink", lambda p, n: min(0.0035 - abs(uv(p)[1] + 0.078), 0.034 - abs(uv(p)[0])), ["l_paper"]), ("l_gls", tape, ["l_paper", "l_ink"])])
    text_mesh("FlyerInk", "LOST", 0.028, l_on(ac, 0.0067)(yc + 0.062), 0.0022, "l_red", bold=0.02, res=1)
    l_wrap("OldSheet", ac + 34, 0.1, yc - 0.2, yc - 0.108, 0.0085, "l_tape", t=0.009, nu=5, nv=2)
    tb("Staple", P_on(ac + 34, 1.43, 0.0), P_on(ac + 34, 1.43, 0.012), 0.006, "l_nut", 6)


def P_on(ac, y, off):
    r = l_r(y) + off
    return (r * math.cos(math.radians(ac)), y, r * math.sin(math.radians(ac)))


L_RIB = [(0.045, 5.575), (0.085, 5.592), (0.125, 5.628), (0.155, 5.68), (0.172, 5.74), (0.179, 5.81), (0.168, 5.897)]


def l_head():
    cup = revolve("Cup", [(5.40, 0.05), (5.405, 0.065), (5.425, 0.071), (5.445, 0.066), (5.485, 0.059), (5.53, 0.064), (5.565, 0.079), (5.583, 0.081), (5.596, 0.075), (5.611, 0.04), (5.616, 0.0)],
                  (0, 0, 0), "y", "l_green", 20)
    cup.data.materials.append(mat("l_dark"))   # its top is burnt black by the lamp
    for p in cup.data.polygons:
        if b2g(p.normal).y > 0.6 and b2g(p.center).y > 5.57:
            p.material_index = 1
    # five ribs; the one at 36 degrees has come off the dish and bent out of line
    for j in range(5):
        a = math.radians(72 * j + 36)
        pr = [(r, y) for (r, y) in L_RIB]
        if j == 0:
            pr = L_RIB[:4] + [(0.177, 5.725), (0.196, 5.762), (0.204, 5.79)]
        path = smooth_path([(r * math.cos(a), y, r * math.sin(a)) for (r, y) in pr], 2)
        sec = []
        R_, T_ = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        rings = []
        for k, q in enumerate(path):
            t = (Vector(path[min(k + 1, len(path) - 1)]) - Vector(path[max(k - 1, 0)])).normalized()
            n = t.cross(T_).normalized()
            rings.append([tuple(Vector(q) + T_ * (0.0085 * math.cos(b)) + n * (0.0052 * math.sin(b))) for b in [2 * math.pi * (i + 0.5) / 6 for i in range(6)]])
        loft_rings("Rib", rings, "l_iron")
        if j:
            e = Vector(path[-1])
            tb("RibBolt", tuple(e + Vector((0, -0.012, 0))), tuple(e + Vector((0, 0.019, 0))), 0.007, "l_nut", 8)
    # the ring that held the glass bowl, and what is left of the glass, all on the ribs' inside
    hoop("GlassRing", [(5.641, 0.127), (5.64, 0.142), (5.649, 0.146), (5.657, 0.14), (5.651, 0.127)], (0, 0, 0), "y", "l_iron", 30)
    rnd = random.Random(4)
    for (ad, wd, h) in ((95, 46, 0.085), (150, 26, 0.045), (212, 58, 0.11), (318, 34, 0.06), (285, 16, 0.03)):
        bm = bmesh.new()
        n = max(5, wd // 8)
        lo, hi = [], []
        for i in range(n + 1):
            a = math.radians(ad - wd / 2 + wd * i / n)
            u = i / n
            top = h * max(0.0, 1 - abs(u - 0.62) / (0.62 if u < 0.62 else 0.38)) ** 0.75 * (1 if i % 2 else 0.8) + 0.004
            for (L_, yy) in ((lo, 5.645), (hi, 5.65 + top)):
                r = 0.1315 + 0.03 * math.sin(min(1.0, (yy - 5.645) / 0.16) * math.pi / 2)
                L_.append(bm.verts.new(V3((r * math.cos(a), yy, r * math.sin(a)))))
        mid = [bm.verts.new(lo[i].co.lerp(hi[i].co, 0.5)) for i in range(n + 1)]
        for v in mid:
            p = b2g(v.co)
            k = (0.1315 + 0.03 * math.sin(min(1.0, (p.y - 5.645) / 0.16) * math.pi / 2)) / math.hypot(p.x, p.z)
            v.co = g2b((p.x * k, p.y, p.z * k))
        for A_, B_ in ((lo, mid), (mid, hi)):
            for i in range(n):
                bm.faces.new((A_[i], B_[i], B_[i + 1], A_[i + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        o = obj_from("Shard", bm, ["l_gls"], sharp=50)
        thicken(o, 0.003, inner=0, rim=0)
    # the reflector: a wave-edged enameled steel dish, green above and white below, one edge knocked down
    def wave(p, i, k):
        r = math.hypot(p[0], p[2])
        a = math.atan2(p[2], p[0])
        f = max(0.0, (r - 0.075) / 0.14) ** 1.3
        knock = max(0.0, math.cos(a - math.radians(36))) ** 14 * max(0.0, (r - 0.12) / 0.1)
        s = 1 - 0.05 * knock
        return (p[0] * s, p[1] + 0.0062 * f * math.cos(14 * a) - 0.026 * knock, p[2] * s)
    prof = [(5.96, 0.045), (5.943, 0.105), (5.913, 0.158), (5.878, 0.207), (5.871, 0.2175), (5.862, 0.213), (5.867, 0.2065), (5.904, 0.156), (5.934, 0.103), (5.95, 0.045)]
    d = hoop("Dish", prof, (0, 0, 0), "y", "l_enam", 56, deform=wave)
    d.data.materials.append(mat("l_wht"))
    m = len(prof)
    for p in d.data.polygons:
        c = b2g(p.center)
        r = math.hypot(c.x, c.z)
        if b2g(p.normal).y < -0.2 and r < 0.2145:
            p.material_index = 1

    def chip(lv):   # enamel chips off the rim and round the bolts, and lies down as rust
        def f(p, n):
            r = math.hypot(p.x, p.z)
            v = 0.75 * N3(p, 17, 9) + 0.35 * N3(p, 41, 2) - 0.5 + lv + 0.55 * max(0.0, (r - 0.17) / 0.047) ** 1.6
            return v + 0.6 * max(0.0, math.cos(math.atan2(p.z, p.x) - math.radians(36))) ** 20 * max(0.0, (r - 0.11) / 0.1)
        return f
    densify(d, 0.048)
    paint_rules(d, [("l_enf", lambda p, n: n.y - 0.97 + 0.6 * N3(p, 8, 44), ["l_enam"]), ("stain", chip(0.1), ["l_enam", "l_enf", "l_wht"]), ("rust", chip(0.0), ["stain"])])
    # on top: the wiring cap and its photocell; below: the porcelain socket and the bulb
    revolve("Cap", [(5.948, 0.05), (5.953, 0.066), (5.965, 0.065), (5.977, 0.048), (5.98, 0.0)], (0, 0, 0), "y", "l_green", 22)
    revolve("PhotoCell", [(5.975, 0.021), (5.994, 0.0235), (6.001, 0.018), (6.004, 0.0)], (0, 0, 0), "y", "l_steel", 18)
    revolve("Socket", [(5.868, 0.0), (5.868, 0.03), (5.875, 0.036), (5.9, 0.037), (5.906, 0.043), (5.918, 0.043), (5.955, 0.047)], (0, 0, 0), "y", "l_por", 16)
    revolve("BulbScrew", [(5.852, 0.0), (5.852, 0.026), (5.872, 0.026)], (0, 0, 0), "y", "l_yel", 20)
    R = 0.058   # the bulb, centered on the light
    b = [(L_BULB - R, 0.0)] + [(L_BULB - R * math.cos(math.radians(q)), R * math.sin(math.radians(q))) for q in (13, 26, 39, 52, 65, 78, 91, 104, 117)]
    b += [(5.834, 0.0455), (5.843, 0.036), (5.85, 0.0285), (5.857, 0.0235)]
    revolve("Bulb", b, (0, 0, 0), "y", "lamp_glow", 20)


def street_lamp():
    l_foot()
    l_post()
    l_head()
    bm = bmesh.new()
    for i in range(8):
        for y in (0.0, 6.0):
            bm.verts.new(g2b((0.15 * math.cos(math.pi * i / 4), y, 0.15 * math.sin(math.pi * i / 4))))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    me = bpy.data.meshes.new("Pole-convcolonly")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Pole-convcolonly", me)
    S["coll"].objects.link(o)
    o.display_type = "WIRE"
