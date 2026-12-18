# vending_machine: the MUNCH-O-MATIC snack machine: a navy case with a 70s stripe that runs round it and
# up its sides, a deep window lit by one tube down its left edge, spirals of our own snacks, a bag
# caught half way down, a coin panel that ate somebody's dollar, boot prints where they argued with it.
# 1.0 x 1.92 x 0.8 m, front to -z. vending_machine_b.py borrows the vm_ helpers.
COLORS.update(roles({"vm_nv": "trim_navy", "vm_or": "orange", "vm_am": "amber", "vm_rd": "red_dk", "vm_st": "steel", "vm_lt": "steel_lt", "vm_dk": "steel_dk", "vm_bk": "black", "vm_in": "stone_dk", "vm_wh": "white",
                     "vm_pa": "paper", "vm_gr": "green_dk", "vm_pu": "purple", "vm_br": "wood_dk", "vm_bill": "wall_sage", "vm_gask": "rubber", "vm_scr": "gunmetal", "vm_mud": "soil", "vm_bl": "navy", "vm_tin": "steel_lt"}))
EMIT.update(roles({"vm_tube": "tube_cool"}))          # its own name: it follows the room's light (arena_time_of_day.gd)
EMIT_STRENGTH.update({"vm_tube": 1.0})


def vm_crisp(o, deg=4.0):
    """Rounded edges stay round, flat faces stay flat: the line where a round meets a flat is sharp,
    so no gradient crawls over a big panel."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    flat = {f: max(abs(c) for c in f.normal) > 0.99985 for f in bm.faces}
    for e in bm.edges:
        if len(e.link_faces) == 2 and flat[e.link_faces[0]] != flat[e.link_faces[1]] and e.calc_face_angle(0.0) > math.radians(deg):
            e.smooth = False
    for _ in range(2):          # the painted light sits in the corners: no endless triangles
        es = [e for e in bm.edges if e.calc_length() > 0.42]
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    return o


def vm_sheet(base, u0, u1, v0, v1, place, w0, w1, mk, f=None, L=0.02, r=0.004):
    """A pressed steel sheet standing w1 proud, its rim turned back to w0; f(u, v) is how deep it is
    knocked in at a point."""
    def axis(a, b):
        n = max(2, round((b - a - 2 * r) / L))
        return [a, a, a + r * 0.3, a + r] + [a + r + (b - a - 2 * r) * i / n for i in range(1, n)] + [b - r, b - r * 0.3, b, b]
    U, V_ = axis(u0, u1), axis(v0, v1)
    drop = lambda i, n: (w1 - w0, r, r * 0.3, 0.0)[min(i, n - 1 - i, 3)]
    bm = bmesh.new()
    G = [[bm.verts.new(V3(place(u, v, w1 - max(drop(i, len(U)), drop(j, len(V_))) - (f(u, v) if f else 0.0)))) for i, u in enumerate(U)] for j, v in enumerate(V_)]
    for j in range(len(V_) - 1):
        for i in range(len(U) - 1):
            bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bm.normal_update()
    want = Vector(V3(place(0, 0, 1))) - Vector(V3(place(0, 0, 0)))
    if sum(q.normal.dot(want) * q.calc_area() for q in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], sharp=50)


def vm_bump(u, v, *dents):
    """Sum of soft knocks (u, v, ru, rv, depth)."""
    return sum(d * math.exp(-(((u - a) / ru) ** 2 + ((v - b) / rv) ** 2)) for (a, b, ru, rv, d) in dents)


def vm_label(base, lines, size, surf, mk, gap=1.35, bold=0.02, depth=0.0062, res=1):
    """Short lines of lettering; surf(u, v) -> depth of the surface, in the current frame (front -z)."""
    for k, s in enumerate(lines):
        dv = ((len(lines) - 1) / 2 - k) * size * gap
        text_mesh(base, s, size, lambda u, v, w: (-u, v + dv, -surf(u, v + dv) - w), depth, mk, bold=bold, res=res)


def vm_bag(mk, band, name, ink, seed, w=0.056, h=0.152, d=0.021, size=0.0192, label=True):
    """A pillow of chips: crimped flat at top and bottom, puffed between. Stands on y 0."""
    T = (0.0, 0.07, 0.085, 0.16, 0.27, 0.43, 0.62, 0.78, 0.915, 0.93, 1.0)
    puff = lambda t: 0.0016 if t < 0.08 or t > 0.92 else 0.003 + d * max(0.0, math.sin(math.pi * (t - 0.075) / 0.85)) ** 0.6
    n = 14
    rr = []
    for t in T:
        q = 1 - 0.07 * math.sin(math.pi * t)
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x, z = math.cos(a), math.sin(a)
            ring.append((w * q * math.copysign(abs(x) ** 0.75, x), h * t, puff(t) * z * (1 + 0.1 * N3((x * 2, t * 5, z + seed), 1.0, seed))))
        rr.append(ring)
    o = loft_rings("SnackBag", rr, mk, sharp=60)
    o.data.materials.append(mat(band))
    for f in o.data.polygons:       # the printed band round its middle: ring strips 4 to 6
        if n * 4 <= f.index < n * 7:
            f.material_index = 1
    if label:
        with sub((0, h * 0.525, 0)):
            vm_label("SnackName", name, size, lambda u, v: puff(0.525 + v / h) * math.sqrt(max(0.0, 1 - min(1.0, abs(u) / (w * 0.95)) ** 2.6)) * 1.04 + 0.0005, ink)


def vm_box(mk, band, name, ink, w=0.054, h=0.135, d=0.017, size=0.02, label=True):
    rb("SnackBox", -w, w, 0.0, h, -d, d, 0.002, mk)
    rb("SnackBoxBand", -w + 0.006, w - 0.006, h * 0.26, h * 0.8, -d - 0.0065, -d + 0.002, 0.0, band)
    if label:
        with sub((0, h * 0.53, 0)):
            vm_label("SnackName", name, size, lambda u, v: d + 0.0063, ink)


def vm_bar(mk, band, name, ink, label=True, w=0.024, h=0.14, d=0.0095):
    """A candy bar on end, its wrapper pinched at both ends; the name reads up the bar."""
    rr = []
    for (t, a, b) in ((0.0, 1.06, 0.14), (0.1, 0.94, 0.16), (0.14, 0.9, 0.85), (0.18, 0.96, 1.0), (0.82, 0.96, 1.0), (0.86, 0.9, 0.85), (0.9, 0.94, 0.16), (1.0, 1.06, 0.14)):
        rr.append([(x * a, h * t, z * b) for (x, z) in rrect(-w, w, -d, d, 0.006, 1)])
    loft_rings("SnackBar", rr, mk, sharp=45)
    rb("SnackBarBand", -w * 0.66, w * 0.66, h * 0.2, h * 0.8, -d - 0.0062, -d + 0.003, 0.0, band)
    if label:
        text_mesh("SnackName", name, 0.0148 if len(name) < 8 else 0.0135, lambda u, v, t: (v, h * 0.5 + u, -d - 0.006 - t), 0.0062, ink, bold=0.02, res=1)


def vm_can(mk, band, name, ink, r=0.032, h=0.118, label=True):
    P_ = [(0.0, 0.0), (0.0, 0.024), (0.004, 0.0255), (0.011, r), (h * 0.3, r), (h * 0.78, r), (h - 0.013, r), (h - 0.003, 0.0265), (h, 0.0265), (h, 0.0238), (h - 0.0035, 0.0225), (h - 0.0035, 0.0)]
    o = revolve("SnackCan", P_, (0, 0, 0), "y", mk, 20, sharp=50)
    o.data.materials.append(mat("vm_tin"))
    o.data.materials.append(mat(band))
    y0 = P((0, 0, 0))[1]
    for f in o.data.polygons:
        y = b2g(f.center).y - y0
        f.material_index = 1 if y < 0.011 or y > h - 0.012 else (2 if h * 0.3 < y < h * 0.78 else 0)
    if not label:
        return
    with sub((0, h * 0.54, 0)):
        vm_label("SnackName", name, 0.0148, lambda u, v: math.sqrt(max(0.0, r * r - u * u)) + 0.0006, ink, depth=0.0084)


def vm_coil(x, y, r, z0, z1, turns, mk="vm_lt", wire=0.0027, tail=None):
    """The spiral a row of snacks rides on."""
    n = int(turns * 11)
    pts = [(x + r * math.sin(2 * math.pi * turns * i / n), y - r * math.cos(2 * math.pi * turns * i / n), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    sweep_tube("Coil", (tail or []) + pts, wire, mk, 3)


def vm_sole(u, v, c, ang, s=1.0):
    """A boot print: > 0 on the rubber's lugs. c the arch, ang the way the toe points (degrees)."""
    a = math.radians(ang)
    x, y = u - c[0], v - c[1]
    p, q = (x * math.cos(a) + y * math.sin(a)) / s, (-x * math.sin(a) + y * math.cos(a)) / s      # along, across
    toe = 1 - math.hypot((p - 0.045) / 0.062, q / 0.038)
    heel = 1 - math.hypot((p + 0.06) / 0.032, q / 0.029)
    lug = 0.55 + math.sin(p * 2 * math.pi / 0.027 + 0.6)
    return min((max(toe, heel) - 0.05) * 0.03, lug * 0.0035)


def vending_machine():
    at()
    ZF = -0.365                                                  # the door's face
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))             # u to the reader's right
    D = F(ZF)

    def stripe(p):
        """Distance across the stripe's path: level round the front, then a bend up each side."""
        if p.y < 0.79 and p.z > 0.03:
            return 0.25 - math.hypot(p.z - 0.03, p.y - 0.79)
        return p.y - 0.54 if p.z <= 0.03 else 0.28 - p.z

    def coat(o, seed, low=0.06, L=0.085):
        """Navy enamel, the stripe, rust that climbs from the floor."""
        densify(o, L)
        fine(o, lambda p: min((stripe(p) + 0.06, 0.02 - stripe(p), stripe(p) + 0.02, 0.06 - stripe(p)), key=abs), L=0.024, reach=0.016)
        w = lambda p: 0.5 * N3(p, 4.5, seed) + 0.12 * N3(p, 12, seed + 3) - 0.62 + 0.95 * max(0.0, 1 - (p.y - low) / 0.22)
        fine(o, w, L=0.03, reach=0.09)
        paint_rules(o, [("vm_rd", lambda p, n: 0.06 - abs(stripe(p)), ["vm_nv"]), ("vm_or", lambda p, n: stripe(p) + 0.02, ["vm_rd"]), ("vm_am", lambda p, n: stripe(p) - 0.02, ["vm_or"]),
                        ("stain", lambda p, n: w(p) + 0.07, ["vm_nv", "vm_rd", "vm_or", "vm_am"]), ("rust", lambda p, n: w(p) - 0.05, ["stain"])])
        return vm_crisp(o)
    # --- plinth, feet, the case -------------------------------------------------------------------------------
    rb("Plinth", -0.455, 0.455, 0.028, 0.075, -0.315, 0.35, 0.004, "vm_bk")
    for (x, z) in ((-0.39, -0.27), (0.39, -0.27), (-0.39, 0.31), (0.39, 0.31)):
        revolve("Foot", [(0.0, 0.0), (0.0, 0.03), (0.008, 0.032), (0.016, 0.02), (0.04, 0.018), (0.04, 0.0)], (x, 0, z), "y", "vm_dk", 18)
    ring = lambda i, z: [(x, y, z) for (x, y) in rrect(-0.495 + i, 0.495 - i, 0.06 + i, 1.905 - i, 0.018, 5)]
    o = obj_from("Case", skin([ring(0.0, -0.326), ring(0.0, 0.0), ring(0.0, 0.372), ring(0.003, 0.38)], closed=True), ["vm_nv"], sharp=40)
    densify(o, 0.085)
    for v in o.data.vertices:       # something heavy leaned on each side
        p = b2g(v.co)
        if abs(p.x) > 0.494 and -0.3 < p.z < 0.36:
            k = vm_bump(p.z, p.y, (0.06, 0.4, 0.09, 0.12, 0.016)) if p.x > 0 else vm_bump(p.z, p.y, (-0.12, 1.02, 0.08, 0.1, 0.014), (0.2, 0.26, 0.07, 0.06, 0.01))
            v.co.x -= math.copysign(k, p.x)
    coat(o, 5)
    loft_rings("CaseBack", [ring(0.0035, 0.374), ring(0.003, 0.38), ring(0.011, 0.385)], "vm_nv", sharp=50)
    frame_ring("Gasket", rrect(-0.479, 0.479, 0.076, 1.889, 0.012, 5), F(0.0), 0.3, 0.335, 0.02, "vm_gask", grip=0.004)
    slab("BackPlate", rrect(-0.4, 0.4, 0.2, 1.7, 0.02, 3), lambda u, v, w: (u, v, 0.3845 + w), -0.004, 0.007, "vm_dk")
    for s in (-1, 1):               # its slogan up both sides, inside the stripe's bend
        for (k, t) in enumerate(("EAT", "MORE", "MUNCH")):
            text_mesh("SideName", t, 0.1, lambda u, v, w: (s * (0.495 + w), 1.63 - 0.15 * k + v, -0.06 - s * u), 0.0062, "vm_am", bold=0.03, res=2)
    # --- the door: one plate, its window and its hatch cut through --------------------------------------------------
    WU0, WU1, WV0, WV1 = -0.44, 0.2, 0.66, 1.7
    win, hat = rrect(WU0, WU1, WV0, WV1, 0.03, 6), rrect(-0.42, 0.1, 0.245, 0.445, 0.02, 5)
    o = plate("Door", rrect(-0.492, 0.492, 0.063, 1.902, 0.018, 5), [win[::-1], hat[::-1]], D, -0.034, 0.0, "vm_nv", sharp=40)
    noback(o)
    bm = bmesh.new()                # only the rim is rounded: the two holes are framed
    bm.from_mesh(o.data)
    rim = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 1.0 and all(abs(p.x) > 0.47 or p.y < 0.085 or p.y > 1.88 for p in (b2g(v.co) for v in e.verts))]
    bmesh.ops.bevel(bm, geom=rim, offset=0.004, segments=2, profile=0.5, affect="EDGES")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    coat(o, 9)
    frame_ring("WindowChrome", offset2d(win, -0.02), D, -0.002, 0.0135, 0.0265, "vm_lt", grip=0.0)
    noback(frame_ring("WindowRubber", win, D, -0.025, 0.0065, 0.014, "vm_gask", grip=0.005))
    slab("WindowGlass", rrect(WU0 + 0.004, WU1 - 0.004, WV0 + 0.004, WV1 - 0.004, 0.028, 5), D, -0.022, -0.018, "city_glass")
    # --- inside: a pale liner, the tube down the window's left edge, five trays ------------------------------------------
    for (n_, u0, u1, v0, v1, z0, z1) in (("LinerBack", -0.46, 0.22, 0.64, 1.72, 0.15, 0.162), ("LinerSide", -0.46, -0.448, 0.64, 1.72, -0.326, 0.155), ("LinerSide", 0.208, 0.22, 0.64, 1.72, -0.326, 0.155),
                                        ("LinerTop", -0.455, 0.215, 1.708, 1.72, -0.326, 0.155), ("LinerFloor", -0.455, 0.215, 0.64, 0.652, -0.326, 0.155)):
        rb(n_, -u1, -u0, v0, v1, z0, z1, 0.0, "vm_in")
    TU, TZ = -0.421, -0.315
    rb("TubeTray", 0.432, 0.45, 0.67, 1.69, TZ - 0.012, TZ + 0.022, 0.002, "vm_wh")
    for v in (0.672, 1.668):
        rb("TubeHolder", -TU - 0.016, -TU + 0.02, v - 0.012, v + 0.012, TZ - 0.014, TZ + 0.016, 0.003, "vm_wh")
        s = 1 if v < 1 else -1
        tb("TubeCap", (-TU, v + s * 0.01, TZ), (-TU, v + s * 0.032, TZ), 0.0168, "vm_dk", 20)
    tb("LampTube", (-TU, 0.69, TZ), (-TU, 1.65, TZ), 0.0105, "vm_tube", 20)
    ROW = [0.682 + 0.204 * j for j in range(5)]
    Z0 = -0.262                                                  # the trays' front lip
    U0, U1 = -0.398, 0.203
    for y in ROW:
        rb("Tray", -U1, -U0, y - 0.007, y, Z0, 0.148, 0.001, "vm_lt")
        rb("TrayLip", -U1, -U0, y - 0.012, y + 0.021, Z0 - 0.005, Z0 + 0.002, 0.0015, "vm_lt")
    B_ = {"nut": ("vm_or", "vm_pa", ["NUT", "BUDGET"], "vm_rd"), "goo": ("vm_gr", "vm_pa", ["GOO", "GOBS"], "vm_gr"), "sour": ("vm_pu", "vm_am", ["SOUR", "FACE"], "vm_pu"), "choc": ("vm_bl", "vm_am", ["CHOC", "ROCKS"], "vm_bl"),
          "puff": ("vm_rd", "vm_am", ["STALE", "PUFFS"], "vm_rd"), "pop": ("vm_rd", "vm_pa", ["POOP", "POP"], "vm_rd"), "drain": ("vm_gr", "vm_am", ["BOG", "COLA"], "vm_gr")}
    rows = [("can", ("pop", "drain", None, None, None)), ("bar", ("log", "choc", "log", None, "choc", "log")), ("box", ("choc", None, "sour", "goo")), ("bag", ("puff", "nut", None, "sour")), ("bag", ("goo", "sour", "nut", "puff"))]
    for j, (kind, what) in enumerate(rows):
        y, n = ROW[j], len(what)
        cw = (U1 - U0) / n
        for i, k in enumerate(what):
            u = U0 + cw * (i + 0.5)
            r = min(cw / 2 - 0.008, 0.054)
            stuck = (j, i) == (3, 2)
            vm_coil(-u, y + r + 0.0025, r, Z0 + 0.012, 0.052, 2.5, tail=[(-u - 0.02, y + 0.028, Z0 - 0.02), (-u - 0.01, y + 0.026, Z0 - 0.004)] if stuck else None)
            noback(slab("PriceTag", rrect(u - 0.02, u + 0.02, y - 0.0095, y + 0.0165, 0.002, 1), F(Z0 - 0.005), -0.002, 0.0068, "vm_am" if i % 2 else "vm_pa"))
            text_mesh("PriceText", "ABCDE"[4 - j] + str(i + 1), 0.0135, lambda a, b, w: (-u - a, y + 0.0035 + b, Z0 - 0.0116 - w), 0.0064, "vm_bk", bold=0.02, res=1)
            if i:
                rb("Divider", -U0 - cw * i - 0.0015, -U0 - cw * i + 0.0015, y - 0.002, y + 0.03, Z0 + 0.004, 0.14, 0.0, "vm_lt")
            if not k:
                if not stuck and kind != "can":                  # nearly sold out: one left right at the back
                    with sub((-u, y + 0.0008, 0.085), yaw=6):
                        vm_box(*B_["choc"]) if kind == "box" else vm_bar("vm_br", "vm_am", "LOG BAR", "vm_rd", label=False)
                continue
            for q in range(2):
                if q and (i + j) % 2 == 0:
                    continue
                with sub((-u + 0.004 * q, y + 0.0008, Z0 + 0.052 + q * 0.1), yaw=(5, -4, 3, -6, 4, -3)[i] * (1 - q), pitch=-3 if kind != "can" else 0):
                    if kind == "bag":
                        vm_bag(*B_[k], seed=i * 3 + j + q, label=not q)
                    elif kind == "box":
                        vm_box(*B_[k], label=not q)
                    elif kind == "can":
                        vm_can(*B_[k], label=not q)
                    elif k == "log":
                        vm_bar("vm_br", "vm_am", "LOG BAR", "vm_rd", label=not q)
                    else:
                        vm_bar("vm_bl", "vm_or", "CHOC ROX", "vm_bl", label=not q)
    # the bag that never fell: caught by a corner on the spiral's end, wedged against the glass
    with sub((0.028, ROW[3] - 0.118, -0.302), roll=-24, pitch=7):
        vm_bag(*B_["nut"], seed=8)
    # --- the note ------------------------------------------------------------------------------------------------------
    nt = lambda u, v, w: D(0.047 + u * math.cos(0.07) - v * math.sin(0.07), 0.748 + u * math.sin(0.07) + v * math.cos(0.07), w - 0.018)
    noback(slab("Note", rrect(-0.126, 0.126, -0.058, 0.058, 0.002, 1), nt, -0.001, 0.0068, "vm_pa"))
    for (s, sz, v_, mk) in (("OUT OF ORDER", 0.0245, 0.027, "vm_rd"), ("KICKING IT", 0.021, -0.008, "vm_bk"), ("DOES NOT HELP", 0.021, -0.036, "vm_bk")):
        text_mesh("NoteText", s, sz, lambda u, v, w: nt(u, v + v_, w + 0.0067), 0.0063, mk, bold=0.015, res=2)
    for s in (-1, 1):
        with sub(nt(s * 0.112, 0.054, 0.0), roll=-s * 40):
            noback(rb("Tape", -0.026, 0.026, -0.0095, 0.0095, -0.0138, -0.0005, 0.0005, "vm_am"))
    # --- header: the name on a painted panel -----------------------------------------------------------------------------
    o = vm_sheet("Header", -0.46, 0.46, 1.745, 1.882, D, -0.004, 0.0085, "vm_am", lambda u, v: vm_bump(u, v, (0.39, 1.765, 0.05, 0.03, 0.0022)), L=0.045)
    paint_rules(o, [("vm_rd", lambda p, n: 0.0035 - abs(sd_rrect(p.x, p.y, -0.446, 0.446, 1.759, 1.868, 0.012)), ["vm_am"])])
    text_mesh("HeaderText", "MUNCH-O-MATIC", 0.066, lambda u, v, w: D(u, 1.8135 + v, w + 0.0083), 0.0065, "vm_rd", bold=0.04, res=4)
    # --- coin panel ------------------------------------------------------------------------------------------------------
    CU, PW = 0.352, 0.0085
    vm_sheet("CoinPanel", 0.245, 0.458, 0.66, 1.7, D, -0.004, PW, "vm_lt", L=0.05)
    K = F(ZF - PW)
    for (u, v) in ((0.262, 0.678), (0.441, 0.678), (0.262, 1.683), (0.441, 1.683)):
        tb("PanelScrew", K(u, v, -0.002), K(u, v, 0.0065), 0.0085, "vm_dk", 14)
    # a dead readout
    frame_ring("ReadoutFrame", rrect(CU - 0.078, CU + 0.078, 1.598, 1.662, 0.01, 4), K, -0.002, 0.014, 0.012, "vm_bk", grip=0.0)
    noback(slab("Readout", rrect(CU - 0.07, CU + 0.07, 1.606, 1.654, 0.006, 3), K, -0.002, 0.0065, "vm_scr"))
    text_mesh("ReadoutText", "NOPE", 0.022, lambda u, v, w: K(CU + u, 1.63 + v, w + 0.0063), 0.0063, "vm_mud", bold=0.02, res=2)
    # the bill mouth, with the corner of somebody's dollar
    rr = [[K(CU + x * kx, 1.517 + y * ky, w) for (x, y) in rrect(-0.066, 0.066, -0.042, 0.042, 0.016, 5)] for (w, kx, ky) in ((-0.002, 1, 1), (0.012, 1, 1), (0.021, 0.95, 0.9), (0.0245, 0.86, 0.74), (0.0245, 0.8, 0.2), (0.012, 0.79, 0.17))]
    loft_rings("BillMouth", rr, "vm_bk", sharp=35)
    rows_ = []
    for (a, b) in ((0.004, 0.0), (0.024, -0.0005), (0.036, -0.003), (0.045, -0.012), (0.049, -0.026), (0.0495, -0.04)):
        rows_.append([K(CU - 0.036 + 0.072 * i / 8, 1.517 + b + 0.0022 * math.sin(i * 1.5 + a * 90) - (0.009 * max(0, i - 5) if b < -0.02 else 0), a) for i in range(9)])
    o = obj_from("Dollar", skin(rows_, closed=False), ["vm_bill"], sharp=80)
    thicken(o, 0.0015)
    # keypad, one key pried off
    slab("KeyBed", rrect(CU - 0.068, CU + 0.068, 1.232, 1.442, 0.01, 4), K, -0.002, 0.0065, "vm_bk")
    for r_ in range(5):
        for c_ in range(3):
            t = ("ABC", "DE1", "234", "567", "890")[r_][c_]
            ku, kv = CU - 0.042 + 0.042 * c_, 1.419 - 0.041 * r_
            if t == "7":
                tb("KeyStub", K(ku, kv, 0.004), K(ku, kv, 0.0132), 0.006, "vm_or", 10)
                continue
            q = K(ku, kv, 0)
            noback(rb("Key", q[0] - 0.0165, q[0] + 0.0165, kv - 0.0155, kv + 0.0155, ZF - PW - 0.0155, ZF - PW - 0.004, 0.003, "vm_wh" if t.isdigit() else "vm_or"))
            text_mesh("KeyText", t, 0.0165, lambda u, v, w: K(ku + u, kv + v, w + 0.0153), 0.0063, "vm_bk", bold=0.02, res=1)
    # coin slot, return button, the round lock
    revolve("CoinRose", [(0.0, 0.0), (0.0, 0.034), (-0.008, 0.034), (-0.014, 0.029), (-0.0145, 0.0)], K(CU - 0.03, 1.155, 0.001), "z", "vm_st", 28)
    q = K(CU - 0.03, 1.155, 0)
    rb("CoinSlit", q[0] - 0.0035, q[0] + 0.0035, 1.137, 1.173, q[2] - 0.0225, q[2] - 0.012, 0.0015, "vm_bk")
    revolve("ReturnButton", [(0.0, 0.0), (0.0, 0.021), (-0.008, 0.021), (-0.0085, 0.015), (-0.018, 0.0145), (-0.021, 0.011), (-0.0215, 0.0)], K(CU + 0.05, 1.155, 0.001), "z", "vm_rd", 22)
    revolve("LockBarrel", [(0.0, 0.0), (0.0, 0.03), (-0.01, 0.03), (-0.013, 0.026), (-0.0135, 0.021), (-0.009, 0.02), (-0.009, 0.0)], K(CU, 1.055, 0.001), "z", "vm_dk", 26)
    with sub(K(CU, 1.055, 0.0), roll=20):
        noback(rb("LockHandle", -0.0165, 0.0165, -0.0055, 0.0055, -0.0195, -0.001, 0.002, "vm_lt"))
    slab("Refunds", rrect(CU - 0.08, CU + 0.08, 0.905, 0.985, 0.006, 3), K, -0.002, 0.0065, "vm_rd")
    for (s, v_) in (("NO REFUNDS", 0.962), ("NO REGRETS", 0.929)):
        text_mesh("RefundText", s, 0.0165, lambda u, v, w: K(CU + u, v_ + v, w + 0.0063), 0.0063, "vm_pa", bold=0.015, res=1)
    # coin cup: a framed dark pocket with its flap hung in it
    cup = rrect(CU - 0.058, CU + 0.058, 0.712, 0.8, 0.014, 5)
    noback(slab("CupDark", rrect(CU - 0.051, CU + 0.051, 0.719, 0.793, 0.01, 4), K, -0.002, 0.0065, "vm_bk"))
    frame_ring("CupFrame", cup, K, -0.002, 0.018, 0.011, "vm_st", grip=0.0)
    with sub(K(CU, 0.787, 0.0155), pitch=4):
        rb("CupFlap", -0.044, 0.044, -0.05, 0.0, -0.002, 0.002, 0.0015, "vm_lt")
    # --- the hatch: a dark bin, its flap hung half in --------------------------------------------------------------------------
    for (n_, u0, u1, v0, v1, z0, z1) in (("BinBack", -0.435, 0.115, 0.23, 0.46, -0.14, -0.128), ("BinSide", -0.435, -0.424, 0.23, 0.46, -0.331, -0.13), ("BinSide", 0.104, 0.115, 0.23, 0.46, -0.331, -0.13),
                                        ("BinTop", -0.43, 0.11, 0.449, 0.46, -0.331, -0.13), ("BinFloor", -0.43, 0.11, 0.23, 0.241, -0.331, -0.13)):
        rb(n_, -u1, -u0, v0, v1, z0, z1, 0.0, "vm_scr")
    frame_ring("HatchFrame", offset2d(hat, -0.018), D, -0.002, 0.014, 0.0245, "vm_st", grip=0.0)
    knock = lambda u, v: vm_bump(u, v, (0.13, -0.12, 0.05, 0.05, 0.012), (0.24, -0.17, 0.05, 0.05, -0.012))
    with sub(D(-0.16, 0.434, -0.016), pitch=17):
        G = lambda u, v, w: (-u, v, -w)
        tb("HatchPin", (-0.262, 0.0, 0.01), (0.262, 0.0, 0.01), 0.006, "vm_dk", 12)
        vm_sheet("HatchFlap", -0.246, 0.246, -0.17, 0.005, G, -0.004, 0.003, "vm_lt", knock, L=0.028)
        vm_sheet("HatchFlapBack", -0.246, 0.246, -0.17, 0.005, G, 0.002, -0.004, "vm_dk", knock, L=0.056)
        text_mesh("HatchText", "PUSH. HARDER.", 0.036, lambda u, v, w: G(u - 0.03, v - 0.055, w + 0.0028 - knock(u - 0.03, v - 0.055)), 0.0062, "vm_rd", bold=0.02, res=2)
    # --- the patch somebody screwed on, kicked in as well; the kick plate below --------------------------------------------------------
    kick = ((0.235, 0.36, 0.045, 0.04, 0.0105), (0.385, 0.31, 0.045, 0.045, 0.0095))
    o = vm_sheet("KickPatch", 0.152, 0.458, 0.235, 0.455, D, -0.004, 0.0175, "vm_st", lambda u, v: vm_bump(u, v, *kick), L=0.022)
    soles = lambda p: max(vm_sole(-p.x, p.y, (0.232, 0.338), 68, 0.95), vm_sole(-p.x, p.y, (0.378, 0.35), 104, 0.95))
    fine(o, soles, L=0.0065, reach=0.0055)
    paint_rules(o, [("vm_mud", lambda p, n: soles(p), ["vm_st"])])
    for (u, v) in ((0.166, 0.249), (0.444, 0.249), (0.166, 0.441), (0.444, 0.441)):
        tb("PatchScrew", D(u, v, 0.012), D(u, v, 0.0238), 0.0075, "vm_dk", 12)
    o = vm_sheet("KickPlate", -0.46, 0.46, 0.085, 0.205, D, -0.004, 0.0165, "vm_lt", lambda u, v: vm_bump(u, v, (-0.3, 0.12, 0.07, 0.04, 0.0095), (0.12, 0.17, 0.05, 0.03, 0.008), (0.33, 0.1, 0.06, 0.03, 0.007)), L=0.03)
    w = lambda p: 0.35 * N3(p, 6, 31) + 0.08 * N3(p, 15, 8) - 0.4 + 0.6 * max(0.0, 1 - (p.y - 0.085) / 0.05)
    sc = lambda p: vm_sole(-p.x, p.y, (-0.13, 0.135), 24, 0.92)
    fine(o, sc, L=0.0065, reach=0.0055)
    paint_rules(o, [("vm_mud", lambda p, n: sc(p), ["vm_lt"]), ("stain", lambda p, n: w(p) + 0.07, ["vm_lt", "vm_mud"]), ("rust", lambda p, n: w(p) - 0.05, ["stain"])])
    colbox(0, -0.5, 0.5, 0.0, 1.92, -0.4, 0.39)
