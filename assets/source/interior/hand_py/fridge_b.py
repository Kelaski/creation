# fridge_b: the diner kitchen's steel reach-in. Two half doors: the upper one's glass is cracked over a
# lit shelf of old pies (one tube still burns over them), the lower one solid, dented, tied shut with
# a belt. The compressor sits on top behind a louvered hood. 0.8 x 1.8 x 0.7 m, front to -z.
COLORS.update(roles({"fb_st": "steel", "fb_lt": "steel_lt", "fb_dk": "steel_dk", "fb_in": "gunmetal", "fb_black": "black", "fb_gask": "rubber", "fb_white": "white", "fb_red": "red_dk",
                     "fb_yel": "amber", "fb_crust": "caramel", "fb_cherry": "maroon", "fb_moss": "moss", "fb_belt": "wood_dk", "fb_brass": "brass", "fb_paper": "paper", "fb_wire": "steel",
                     "fb_glass": "glass_paint", "fb_grease": "soil", "fb_grn": "green_deep", "fb_blue": "navy"}))


def fridge_b():
    at()
    W = 0.395
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a flat front: u to the reader's right

    def steel(o, seed, level=0.62, low=None, mk="fb_st", L=0.12):
        """Kitchen steel: brushed paler where hands wiped it, grease and rust low down."""
        densify(o, L)
        wipe = lambda p: 0.6 * N3(p, 3.2, seed + 3) - 0.26 + 0.1 * math.sin(p.y * 9 + seed)
        g = lambda p: 1.0 * N3(p, 5, seed) + 0.3 * N3(p, 15, seed + 7) - level + (0 if low is None else 0.75 * max(0.0, 1 - (p.y - low) / 0.14))
        paint_rules(o, [("fb_lt", lambda p, n: wipe(p), [mk]), ("stain", lambda p, n: g(p) + 0.07, [mk, "fb_lt"]), ("rust", lambda p, n: g(p) - 0.04, [mk, "fb_lt", "stain"])])
        return o
    # --- four adjustable legs, the base pan ---------------------------------------------------------------------
    for (x, z) in ((-0.33, -0.25), (0.33, -0.25), (-0.33, 0.28), (0.33, 0.28)):
        revolve("Leg", [(0.0, 0.0), (0.0, 0.024), (0.008, 0.026), (0.016, 0.018), (0.05, 0.0165), (0.052, 0.023), (0.128, 0.026), (0.128, 0.0)], (x, 0, z), "y", "fb_lt", 20)
    # --- the cabinet: a folded steel skin round two openings; each has a liner of its own -------------------------
    z0, z1 = -0.3, 0.345
    y0, ym0, ym1, y1 = 0.125, 0.79, 0.845, 1.5
    ring = lambda ins, z: [(x, y, z) for (x, y) in rrect(-W + ins, W - ins, y0 + ins, y1 - ins, 0.012, 3)]
    bm = skin([ring(0.0, z0 + 0.0), ring(0.0, 0.0), ring(0.0, z1 - 0.008), ring(0.008, z1)], closed=True, cap1=True)
    o = obj_from("Cabinet", bm, ["fb_st"], sharp=40)
    k = 0.03 * 1.0
    for v in o.data.vertices:       # the side took a knock from a trolley
        p = b2g(v.co)
        if p.x > W - 0.01:
            v.co += V3((-0.02 * math.exp(-(((p.y - 0.55) / 0.12) ** 2 + ((p.z - 0.05) / 0.1) ** 2)), 0, 0))
    steel(o, 3, low=0.14)
    up, lowr = rrect(-0.325, 0.325, 0.885, 1.445, 0.02, 4), rrect(-0.325, 0.325, 0.185, 0.745, 0.02, 4)
    o = noback(plate("Face", rrect(-W + 0.008, W - 0.008, y0 + 0.008, y1 - 0.008, 0.008, 3), [up[::-1], lowr[::-1]], F(z0), -0.006, 0.0065, "fb_st", sharp=40))
    steel(o, 5, low=0.14)

    def liner(poly, mk):
        rr = [[(x * k_, (y - c) * k_ + c, z) for (x, y) in poly] for (k_, z, c) in ((1.0, z0 + 0.006, 1.165 if poly is up else 0.465), (1.0, 0.2, 1.165 if poly is up else 0.465), (0.97, 0.225, 1.165 if poly is up else 0.465))]
        bm = skin(rr, closed=True, cap1=True)
        mid = V3((0, rr[0][0][1] * 0 + (1.165 if poly is up else 0.465), 0.0))
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(mid - f.calc_center_median()) < 0])
        return obj_from("Liner", bm, [mk], sharp=40)
    liner(up, "fb_white")
    # --- inside the upper box: a tube in its holder under the top, two wire shelves, the pies -------------------
    rb("TubeTray", -0.29, 0.29, 1.415, 1.4455, -0.215, -0.155, 0.004, "fb_dk")
    for s in (-1, 1):
        rb("TubeHolder", s * 0.27 - 0.012, s * 0.27 + 0.012, 1.381, 1.418, -0.2, -0.17, 0.004, "fb_white")
    tb("Tube", (-0.262, 1.395, -0.185), (0.262, 1.395, -0.185), 0.0115, "lamp_glow", 20)
    for s in (-1, 1):
        tb("TubeCap", (s * 0.24, 1.395, -0.185), (s * 0.26, 1.395, -0.185), 0.0135, "fb_dk", 20)
    for (y, tilt) in ((1.22, 0.0), (1.02, 3.0)):
        with sub((0, y, -0.03), roll=tilt):
            sweep_tube("ShelfRim", [(x, 0, z) for (x, z) in rrect(-0.308, 0.308, -0.2, 0.2, 0.015, 3)], 0.005, "fb_wire", 8, closed=True)
            for q in range(13):
                tb("ShelfWire", (-0.308 + (q + 1) * 0.044, 0.0, -0.2), (-0.308 + (q + 1) * 0.044, 0.0, 0.2), 0.0026, "fb_wire", 6)
    for (y, s) in ((1.213, -1), (1.213, 1), (0.998, -1), (1.029, 1)):
        for z in (-0.17, 0.11):
            tb("Peg", (s * 0.327, y - 0.004, z), (s * 0.296, y - 0.004, z), 0.008, "fb_dk", 12)

    def pie(x, y, z, r, fill, seed, cut=None, mold=False):
        """A pie in its tin: crimped crust, a lattice, a wedge gone."""
        revolve("PieTin", [(0.0, 0.0), (0.0, r * 0.72), (0.028, r * 0.98), (0.03, r * 1.02), (0.0265, r * 1.02), (0.012, r * 0.83), (0.012, 0.0)], (x, y, z), "y", "fb_lt", 32)
        a0 = 0.0 if cut is None else cut
        a1 = 2 * math.pi if cut is None else cut + 2 * math.pi - 0.95
        n = 34
        rr = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            c = 1 + 0.045 * math.cos(a * 22)
            rr.append([(x + q * math.cos(a), y + h, z + q * math.sin(a)) for (q, h) in ((0.001, 0.018), (r * 0.82, 0.018), (r * 0.94 * c, 0.033), (r * 0.94 * c, 0.043), (r * 0.82 * c, 0.047), (r * 0.76, 0.04), (r * 0.5, 0.044), (0.001, 0.046))])
        loft_rings("Pie", rr, fill, cap=cut is not None, sharp=50)
        for q in range(3):
            for ax in (0, 1):
                d = (q - 1) * r * 0.42
                h = math.sqrt(max(0.0, (r * 0.78) ** 2 - d * d))
                if cut is None:
                    A, B = ((x + d, y + 0.0445 + 0.004 * ax, z - h), (x + d, y + 0.0445 + 0.004 * ax, z + h)) if ax else ((x - h, y + 0.0445, z + d), (x + h, y + 0.0445, z + d))
                    tb("PieLattice", A, B, 0.0085, "fb_crust", 10)
        o = revolve("PieCrust", [(0.034, r * 0.8), (0.05, r * 0.84), (0.053, r * 0.92), (0.046, r * 1.0), (0.034, r * 0.99)], (x, y, z), "y", "fb_crust", 60, deform=lambda p, i, k: (x + (p[0] - x) * (1 + 0.03 * math.cos(24 * math.atan2(p[2] - z, p[0] - x))), p[1] + 0.003 * math.cos(24 * math.atan2(p[2] - z, p[0] - x)), z + (p[2] - z) * (1 + 0.03 * math.cos(24 * math.atan2(p[2] - z, p[0] - x))))) if cut is None else None
        if mold:
            for (dx, dz, q) in ((0.03, 0.02, 0.035), (-0.035, -0.02, 0.028)):
                revolve("Mold", [(0.04, q), (0.052, q * 0.85), (0.066, q * 0.45), (0.07, 0)], (x + dx, y, z + dz), "y", "fb_moss", 16, deform=lambda p, i, k: (p[0] + 0.008 * N3(p, 60, 1), p[1] + 0.01 * N3(p, 50, 2), p[2]), sharp=70)
    pie(-0.15, 1.2255, -0.09, 0.115, "fb_cherry", 1)
    pie(0.15, 1.2255, -0.07, 0.115, "fb_yel", 2, cut=-2.1)
    with sub((0, 1.02, -0.03), roll=3.0):
        pie(-0.13, 0.0055, -0.05, 0.12, "fb_grn", 3, mold=True)
        for (q, mk) in ((0, "fb_red"), (1, "fb_yel"), (2, "fb_red")):
            revolve("Bottle", [(0, 0), (0, 0.024), (0.004, 0.027), (0.085, 0.027), (0.105, 0.018), (0.125, 0.0085), (0.14, 0.0085), (0.14, 0)], (0.08 + q * 0.075, 0.0055, -0.1 + 0.02 * (q % 2)), "y", mk, 20)
    rb("LinerFloor", -0.315, 0.315, 0.87, 0.8935, -0.285, 0.21, 0.0, "fb_dk")
    blot("Spill", (0.1, 0.8935, -0.06), 0.13, 0.09, 4, "fb_cherry", h=0.007)
    # --- the upper door: a steel frame with cracked glass, its latch, the rubber ----------------------------------
    zd = z0 - 0.0065

    def door(v0, v1, win):
        o_ = rrect(-0.372, 0.372, v0, v1, 0.02, 5)
        frame_ring("Gasket", rrect(-0.362, 0.362, v0 + 0.011, v1 - 0.011, 0.018, 5), F(zd), -0.002, 0.014, 0.022, "fb_gask", grip=0.0)
        if win:
            h_ = rrect(-0.27, 0.235, v0 + 0.085, v1 - 0.085, 0.03, 6)
            o = plate("Door", o_, [h_[::-1]], F(zd), 0.012, 0.05, "fb_st", sharp=40)
            frame_ring("GlassRubber", h_, F(zd), 0.018, 0.0565, 0.014, "fb_gask", grip=0.008)
        else:
            o = loft_rings("Door", [[F(zd)(x * k_, (y - (v0 + v1) / 2) * k2 + (v0 + v1) / 2, w) for (x, y) in o_] for (w, k_, k2) in ((0.012, 0.99, 0.99), (0.016, 1, 1), (0.044, 1, 1), (0.05, 0.985, 0.985), (0.0505, 0.9, 0.88), (0.045, 0.87, 0.85), (0.045, 0.5, 0.5))], "fb_st", sharp=38)
        return o
    o = door(0.858, 1.484, True)
    steel(o, 8, level=0.7)
    # the pane: a star of cracks (thin dark lines), one corner missing with its shards in the rubber
    pane = [(-0.268, 0.946), (-0.268, 1.397), (0.232, 1.397), (0.232, 1.05), (0.175, 1.02), (0.13, 0.986), (0.12, 0.946)]
    slab("Pane", pane[::-1] if sum(pane[i][0] * pane[(i + 1) % len(pane)][1] - pane[(i + 1) % len(pane)][0] * pane[i][1] for i in range(len(pane))) < 0 else pane, F(zd), 0.026, 0.0295, "city_glass")
    for (a, b) in (((-0.05, 1.2), (-0.262, 1.33)), ((-0.05, 1.2), (-0.262, 1.11)), ((-0.05, 1.2), (0.02, 1.392)), ((-0.05, 1.2), (0.13, 0.99)), ((-0.05, 1.2), (0.227, 1.24)), ((-0.05, 1.2), (-0.1, 0.951))):
        pts = []
        for i in range(6):
            t = i / 5
            j = 0.012 * N3((a[0] + t * 3 + b[0] * 7, b[1] * 5, 1.0), 2.1, 3) * math.sin(t * math.pi)
            pts.append(F(zd)(a[0] + (b[0] - a[0]) * t + j, a[1] + (b[1] - a[1]) * t + j, 0.0305))
        sweep_tube("Crack", pts, 0.0016, "fb_white", 5)
    for rr_ in (0.035, 0.075):
        sweep_tube("Crack", [F(zd)(-0.05 + rr_ * math.cos(t * math.pi / 5 + 0.3) * (1 + 0.2 * math.sin(t * 2.7)), 1.2 + rr_ * math.sin(t * math.pi / 5 + 0.3), 0.0305) for t in range(10)], 0.0014, "fb_white", 5, closed=True)
    for sh in ([(0.232, 0.946), (0.232, 1.0), (0.205, 0.97), (0.19, 0.946)], [(0.232, 1.02), (0.232, 1.06), (0.2, 1.035)]):
        a = sum(sh[i][0] * sh[(i + 1) % len(sh)][1] - sh[(i + 1) % len(sh)][0] * sh[i][1] for i in range(len(sh)))
        slab("Shard", sh if a > 0 else sh[::-1], F(zd), 0.026, 0.0295, "city_glass")
    # --- the lower door: solid, kicked in, held with a belt -------------------------------------------------------
    o = door(0.158, 0.784, False)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    for _ in range(5):
        es = [e for e in bm.edges if e.calc_length() > 0.07]
        if not es:
            break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    for v in o.data.vertices:
        p = b2g(v.co)
        if p.z < zd - 0.04:
            v.co += V3((0, 0, 0.024 * math.exp(-(((p.x - 0.1) / 0.1) ** 2 + ((p.y - 0.36) / 0.085) ** 2)) + 0.012 * math.exp(-(((p.x + 0.18) / 0.06) ** 2 + ((p.y - 0.6) / 0.05) ** 2))))
    steel(o, 12, level=0.6, low=0.16)
    # latches, strike plates, hinges
    for (yc, name) in ((1.18, "a"), (0.47, "b")):
        f = F(zd)
        rb("LatchPlate", -0.352, -0.262, yc - 0.075, yc + 0.075, zd - 0.0615, zd - 0.04, 0.006, "fb_lt")
        for s in (-1, 1):
            tb("LatchBolt", (-0.307, yc + s * 0.06, zd - 0.06), (-0.307, yc + s * 0.06, zd - 0.067), 0.008, "fb_dk", 14)
        sweep_tube("LatchBar", [(-0.307, yc + 0.035, zd - 0.056), (-0.307, yc + 0.035, zd - 0.082), (-0.307, yc + 0.02, zd - 0.093), (-0.307, yc - 0.1, zd - 0.093), (-0.307, yc - 0.125, zd - 0.087)], 0.011, "fb_lt", 14)
        rb("Strike", -0.4012, -0.366, yc - 0.03, yc + 0.03, zd - 0.034, zd + 0.014, 0.004, "fb_dk")
        rb("StrikeArm", -0.372, -0.345, yc - 0.012, yc + 0.012, zd - 0.0665, zd - 0.056, 0.003, "fb_dk")
        for s in (-1, 1):
            y = yc + s * 0.235
            tb("HingePin", (0.386, y - 0.03, zd - 0.028), (0.386, y + 0.03, zd - 0.028), 0.0105, "fb_dk", 16)
            rb("HingeLeaf", 0.318, 0.383, y - 0.026, y + 0.026, zd - 0.0565, zd - 0.045, 0.003, "fb_dk")
            rb("HingeFoot", 0.378, 0.4012, y - 0.022, y + 0.022, zd - 0.026, zd + 0.014, 0.002, "fb_dk")
    # the belt through the lower handle, round to the side
    belt = [(0.404, 0.555, -0.17), (0.404, 0.553, -0.29), (0.401, 0.55, -0.335), (0.383, 0.545, -0.364), (0.34, 0.54, -0.3695), (0.1, 0.525, -0.3625), (-0.15, 0.515, -0.3625), (-0.262, 0.508, -0.376), (-0.307, 0.505, -0.412), (-0.352, 0.505, -0.376), (-0.396, 0.508, -0.345), (-0.4035, 0.51, -0.31), (-0.4035, 0.515, -0.17)]
    path = smooth_path(belt, 4)
    sec = []
    for i, p in enumerate(path):
        a, b = Vector(path[max(0, i - 1)]), Vector(path[min(len(path) - 1, i + 1)])
        d = (b - a).normalized()
        out = Vector((0, 1, 0)).cross(d).normalized()
        if out.dot(Vector(p) - Vector((0, p[1], 0))) < 0:
            out = -out
        q = Vector(p)
        sec.append([tuple(q + Vector((0, u, 0)) + out * w) for (u, w) in ((-0.019, -0.002), (-0.019, 0.0045), (0.019, 0.0045), (0.019, -0.002))])
    loft_rings("Belt", sec, "fb_belt", sharp=40)
    with sub((0.0, 0.5195, -0.3668), roll=2.4):
        frame_ring("Buckle", rrect(-0.032, 0.032, -0.03, 0.03, 0.008, 4), lambda u, v, w: (-u, v, -w), -0.002, 0.009, 0.009, "fb_brass", grip=0.0)
        tb("BuckleTongue", (0.03, 0, -0.008), (-0.027, 0, -0.0085), 0.0035, "fb_brass", 10)
    for s in (-1, 1):
        tb("BeltRivet", (s * 0.4, 0.554 if s > 0 else 0.514, -0.185), (s * 0.411, 0.554 if s > 0 else 0.514, -0.185), 0.01, "fb_dk", 14)
    # the sign the cook wrote
    sg = lambda u, v, w: F(zd)(u * math.cos(0.06) - v * math.sin(0.06) + 0.02, u * math.sin(0.06) + v * math.cos(0.06) + 0.672, w + 0.05)
    _s = slab("Sign", rrect(-0.15, 0.15, -0.05, 0.05, 0.003, 1), sg, -0.004, 0.0065, "fb_paper")
    noback(_s)
    text_on("SignText", "NOT THE SOUP.", 0.03, lambda u, v, w: sg(u, v + 0.018, w + 0.0062), 0.003, "fb_black", bold=0.02, L=0.1)
    text_on("SignText", "NEVER THE SOUP.", 0.024, lambda u, v, w: sg(u, v - 0.022, w + 0.0062), 0.003, "fb_red", bold=0.01, L=0.1)
    for s in (-1, 1):
        with sub(sg(s * 0.14, 0.045, 0.0), roll=-s * 38):
            rb("Tape", -0.028, 0.028, -0.011, 0.011, -0.0135, -0.0005, 0.0005, "fb_yel")
    # --- on top: the compressor hood with louvers, its name plate and the dial ------------------------------------
    hood = [[(x, y, z) for (x, z) in rrect(-W + 0.008 + i, W - 0.008 - i, z0 + 0.02 + i * 1.0, z1 - i, 0.02, 4)] for (y, i) in ((y1 - 0.004, 0.0), (1.775, 0.0), (1.785, 0.004), (1.79, 0.014))]
    o = loft_rings("Hood", hood, "fb_st", sharp=40)
    steel(o, 17, level=0.55)
    zh = z0 + 0.02
    slab("LouverBack", rrect(-0.33, 0.14, 1.545, 1.745, 0.012, 4), F(zh), -0.01, 0.0065, "fb_black")
    for q in range(7):
        y = 1.558 + q * 0.0265
        with sub((0.095, y + 0.008, zh - 0.011), pitch=-32 if q != 4 else -8, roll=0 if q != 4 else 3.5):
            rb("Louver", -0.232, 0.232, -0.003, 0.003, -0.013, 0.013, 0.0015, "fb_lt")
    frame_ring("LouverFrame", rrect(-0.345, 0.155, 1.53, 1.76, 0.018, 5), F(zh), -0.004, 0.02, 0.018, "fb_dk", grip=0.0)
    slab("NamePlate", rrect(0.175, 0.365, 1.66, 1.745, 0.01, 4), F(zh), -0.004, 0.008, "fb_red")
    text_on("NameText", "COLDFIELD", 0.0285, lambda u, v, w: F(zh)(u + 0.27, 1.715 + v, w + 0.0077), 0.005, "fb_paper", bold=0.02, L=0.1)
    text_on("NameText", "KEEPS IT DOWN", 0.016, lambda u, v, w: F(zh)(u + 0.27, 1.683 + v, w + 0.0077), 0.005, "fb_paper", L=0.1)
    revolve("DialRim", [(0.0, 0.0368), (0.0, 0.048), (-0.026, 0.048), (-0.029, 0.044), (-0.0285, 0.038), (-0.016, 0.037), (0.0, 0.0368)], (-0.27, 1.59, zh + 0.012), "z", "fb_lt", 32)
    revolve("DialFace", [(0.0, 0.0), (0.0, 0.0365), (-0.0135, 0.0365), (-0.0135, 0.0)], (-0.27, 1.59, zh - 0.002), "z", "fb_white", 32)
    for q in range(9):
        a = math.radians(-30 + q * 30)
        tb("DialTick", (-0.27 - 0.026 * math.cos(a), 1.59 + 0.026 * math.sin(a), zh - 0.0155), (-0.27 - 0.033 * math.cos(a), 1.59 + 0.033 * math.sin(a), zh - 0.0155), 0.0022, "fb_black" if q < 6 else "fb_red", 6)
    tb("DialNeedle", (-0.27, 1.59, zh - 0.0185), (-0.27 - 0.026 * math.cos(0.1), 1.59 - 0.026 * math.sin(0.1) * -1, zh - 0.0185), 0.0025, "fb_red", 8)
    colbox(0, -0.4, 0.4, 0.0, 1.8, -0.35, 0.35)
