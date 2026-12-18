# billboard: a roadside board on a painted block wall. Sixty years of advertising on the wall: the
# last mural (a grinning pie) has mostly flaked back to the block, a car went into one end and left
# a crater and a bumper. Red-lead I-beams carry the board; a plank catwalk under it, half its planks
# gone; three enameled floods on goosenecks over the top: the middle one is dead and hangs its head.
# Built 8 m wide (its width on the small map; BoardKit scales x): the old base 8 x 2.2 x 0.8 and cap,
# the board's face at z -0.30, the collision of the old one. Lights sit in the two live bulbs.
COLORS.update(roles({"rb_paint": "red_dk", "rb_iron": "iron", "rb_zinc": "steel_dk", "rb_sheet": "steel", "rb_white": "white", "rb_paper": "paper", "rb_enam": "green_deep", "rb_block": "concrete", "rb_joint": "concrete_dk",
                     "rb_mural": "blue", "rb_pie": "wood_lt", "rb_pie2": "wood_dk", "rb_cream": "wall_cream", "rb_ink": "black", "rb_rub": "rubber", "rb_wood": "wood", "rb_wood2": "wood_dk", "rb_yel": "amber",
                     "rb_cap": "stone", "rb_hole": "soil", "rb_chrome": "steel_lt", "rb_red": "red", "rb_pink": "pink", "rb_old": "wall_sky", "rb_old2": "wall_terracotta"}))
RB_HIT = (2.75, 0.62)        # where the car went in (front face)


def rb_hit(x, y):
    """Over 0 inside the crater."""
    return 1 - math.hypot((x - RB_HIT[0]) / 0.62, (y - RB_HIT[1]) / 0.42) + 0.5 * N3((x, y, 0), 3.2, 4) + 0.2 * N3((x, y, 0), 9, 8)


def rb_wall():
    """The base: a block wall in stretcher bond, its joints sunk 6 mm; a crater on the front."""
    W, H, D = 4.0, 2.02, 0.4
    nx, ny = 160, 41
    bh, bw = H / 10, 0.4

    def joint(x, y):
        r = min(9, int(y / bh))
        dy = min(y - r * bh, (r + 1) * bh - y)
        q = (x + W + (bw / 2 if r % 2 else 0)) / bw
        dx = abs(q - round(q)) * bw
        return min(dy if 0.02 < y < H - 0.02 else 1.0, dx)
    # a block is its own rounded slab: cheap, crisp and really proud of the mortar behind it
    e = W - 0.016
    rb("Base", -e, e, 0.0, H, -0.24, D - 0.0085, 0.0, "rb_joint")
    hole = []
    for i in range(40):      # the crater goes 15 cm in, to a dirty, broken back
        t = 2 * math.pi * i / 40
        r = 1.0
        while rb_hit(RB_HIT[0] + 0.62 * r * math.cos(t), RB_HIT[1] + 0.42 * r * math.sin(t)) > 0.1 and r < 1.5:
            r += 0.03
        while rb_hit(RB_HIT[0] + 0.62 * r * math.cos(t), RB_HIT[1] + 0.42 * r * math.sin(t)) < 0.1 and r > 0.4:
            r -= 0.03
        hole.append((RB_HIT[0] + 0.62 * r * math.cos(t), max(0.05, RB_HIT[1] + 0.42 * r * math.sin(t))))
    plate("Base", [(-e, 0.0), (e, 0.0), (e, H), (-e, H)], [hole], lambda u, v, t: (u, v, -D + 0.0085 + t), 0.0, 0.16, "rb_joint")
    slab("Crater", [(RB_HIT[0] + 0.98 * math.cos(q * 0.2618), RB_HIT[1] + 0.03 + 0.58 * math.sin(q * 0.2618)) for q in range(24)], lambda u, v, t: (u, v, -0.24 - t), -0.003, 0.0065, "rb_hole")
    for side in (-1, 1):
        for r in range(10):
            y0, y1 = r * bh + (0.006 if r else 0.0), (r + 1) * bh - 0.006
            x = -W
            first = True
            while x < W - 1e-6:
                w = bw / 2 if (first and r % 2) else bw
                first = False
                x1 = min(W, x + w)
                cx, cy = (x + x1) / 2, (y0 + y1) / 2
                a, b = x + (0.006 if x > -W else 0.0085), x1 - (0.006 if x1 < W else 0.0085)
                if side < 0 and rb_hit(cx, cy) > 0.12:      # knocked out
                    x = x1
                    continue
                poly = rrect(a, b, y0, y1, 0.008, 1)
                z = side * D
                if side < 0:
                    slab("Base", poly, lambda u, v, t: (u, v, -D + t), 0.0, 0.13 if rb_hit(cx, cy) > -0.7 else 0.03, "rb_block")
                else:
                    slab("Base", [(-u, v) for (u, v) in poly][::-1], lambda u, v, t: (-u, v, D - t), 0.0, 0.03, "rb_block")
                x = x1
    for s in (-1, 1):       # the ends show half blocks
        for r in range(10):
            y0, y1 = r * bh + (0.006 if r else 0.0), (r + 1) * bh - 0.006
            for (z0, z1) in (((-0.3885, 0.0), (0.0, 0.3885)) if r % 2 else ((-0.3885, -0.2), (-0.2, 0.2), (0.2, 0.3885))):
                bx("Base", (s * (W - 0.02), (y0 + y1) / 2, (z0 + z1) / 2), (0.02, (y1 - y0) / 2, (z1 - z0) / 2 - 0.003), "rb_block")


def rb_shape(base, poly, d, mk, z=-0.4, keep=None, L=0.05, back=0.004):
    """Paint on the block wall: a flat shape proud of it, flaked away where keep(x, y) is under 0."""
    poly = poly if sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))) > 0 else poly[::-1]
    return noback(slab(base, poly, lambda u, v, w: (u, v, z - w), -back, d, mk))


def rb_flake(o, keep, L=0.05):
    """Cuts away what keep(p) < 0: the paint has fallen off there."""
    densify(o, L)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    f = lambda p, *_n: keep(p)
    isocut(bm, f, lambda *a: True)
    kill = [q for q in bm.faces if f(b2g(q.calc_center_median())) < 0]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def billboard():
    at()
    BX, BY0, BY1 = 3.7, 3.25, 6.75
    FY0, FY1, HW = BY0 - 0.15, BY1 + 0.15, BX + 0.15
    XS = (-3.2, 0.0, 3.2)
    board_frame(BX, BY0, BY1, "rb_paint", "rb_sheet", "rb_wood2", seed=8)
    rb_wall()
    # --- the cap: cast coping stones, each a little off, drip grooves under, one broken ------------------------------
    n = 8
    for k in range(n):
        x0, x1 = -4.08 + k * 8.16 / n + 0.004, -4.08 + (k + 1) * 8.16 / n - 0.004
        prof = [(-0.5, 2.015), (-0.42, 2.015), (0.42, 2.015), (0.5, 2.015), (0.5, 2.13), (0.485, 2.15), (0.2, 2.2), (-0.2, 2.2), (-0.485, 2.15), (-0.5, 2.13)]
        o = loft_rings("Coping", [[(x, y, z) for (z, y) in prof] for x in (x0, x1)], "rb_cap", sharp=30)
        densify(o, 0.09)
        for v in o.data.vertices:
            p = b2g(v.co)
            e = min(p.x - x0, x1 - p.x)
            if abs(p.z) > 0.4 and p.y > 2.08 and N3(p, 5, 3) + (0.5 if k == 6 else 0) * max(0, 1 - e / 0.2) > 0.33:
                v.co = V3(Vector((p.x, p.y - 0.02, p.z * 0.94)))
        paint_rules(o, [("dust", lambda p, n_: N3(p, 2.6, 7) + 0.4 * N3(p, 8, 1) - 0.27, ["rb_cap"]), ("moss", lambda p, n_: N3(p, 2.2, 11) + 0.3 * N3(p, 9, 2) - 0.5 + 0.06 * n_.y, ["rb_cap", "dust"])])
    # --- the old mural ---------------------------------------------------------------------------------------------------
    keep = lambda x, y, k: 0.2 + k + 0.62 * N3((x, y, 0), 1.7, 6) + 0.35 * N3((x, y, 0), 5.5, 2) - 0.45 * max(0.0, 1 - y / 0.55) - 1.5 * max(0.0, rb_hit(x, y) + 0.22)
    K = lambda k: (lambda p: keep(p.x, p.y, k))
    C = (-2.7, 1.08)
    paint_film("Mural", lambda x, y: min(keep(x, y, 0.0), 0.6), -3.97, 3.97, 0.03, 1.99, -0.4062, "rb_mural", 0.055)
    circ = lambda cx, cy, rx, ry, m=48, a0=0, a1=360: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / m)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / m))) for i in range(m + (0 if a1 - a0 == 360 else 1))]
    pie = lambda r, k, wob: (lambda x, y: min(keep(x, y, k), 2 * (r + wob * math.cos(14 * math.atan2(y - C[1], x - C[0])) - math.hypot(x - C[0], y - C[1]))))
    paint_film("MuralPie", pie(0.74, 0.2, 0.035), C[0] - 0.8, C[0] + 0.8, C[1] - 0.8, C[1] + 0.8, -0.4125, "rb_pie2", 0.04)
    paint_film("MuralPie", pie(0.6, 0.2, 0.0), C[0] - 0.65, C[0] + 0.65, C[1] - 0.65, C[1] + 0.65, -0.419, "rb_pie", 0.04)
    for s in (-1, 1):
        rb_shape("MuralEye", circ(C[0] + s * 0.19, C[1] + 0.16, 0.115, 0.15, 28), 0.0255, "rb_white")
        rb_shape("MuralEye", circ(C[0] + s * 0.19 + 0.03, C[1] + 0.14, 0.05, 0.075, 22), 0.032, "rb_ink")
    rb_shape("MuralMouth", circ(C[0], C[1] - 0.06, 0.34, 0.36, 28, 180, 360), 0.0255, "rb_ink")
    rb_shape("MuralTongue", [(C[0] + u, C[1] - 0.06 + v) for (u, v) in [(0.2 * math.cos(t), -0.24 + 0.09 * math.sin(t)) for t in [2 * math.pi * i / 26 for i in range(26)]]], 0.032, "rb_pink")
    for (k, dx) in enumerate((-0.17, 0.0, 0.17)):
        if k != 1:
            rb_shape("MuralTooth", rrect(C[0] + dx - 0.07, C[0] + dx + 0.07, C[1] - 0.175, C[1] - 0.067, 0.015, 3), 0.032, "rb_white")
    T = lambda tx, size, cx, cy, mk, k, d=0.0062: rb_flake(noback(text_mesh("MuralText", tx, size, lambda u, v, w: (cx - u, cy + v, -0.4062 - w), d, mk, bold=0.03, res=5)), K(k), 0.06)
    T("AUNT GERT'S PIES", 0.5, 0.75, 1.2, "rb_cream", 0.26)
    T("NOBODY KNOWS WHAT'S IN THEM", 0.235, 0.6, 0.66, "rb_yel", 0.3)
    # --- the crater: rubble, rebar, and what's left of the car -----------------------------------------------------------------
    for k in range(5):
        x = RB_HIT[0] - 0.42 + 0.2 * k
        sweep_tube("Rebar", [(x, 0.06, -0.385), (x + 0.01, 0.5, -0.4 - 0.02 * (k % 3)), (x + 0.02, 0.92, -0.385)], 0.009, "rust", 8)
    for k in range(16):
        a = N3((k, 1, 0), 1.7, 3), N3((k, 5, 0), 1.7, 9), N3((k, 9, 0), 1.7, 5)
        r = 0.035 + 0.05 * abs(a[2]) * 2
        c = (RB_HIT[0] + 1.5 * a[0], r * 0.52 + 0.004 * (k % 5), -0.47 - 0.11 * abs(a[1]))
        with sub(c, yaw=k * 47, pitch=8 * a[1], roll=9 * a[0]):
            o = rb("Rubble", -r * 1.3, r * 1.3, -r * 0.6, r * 0.6, -r, r, r * 0.16, "rb_block" if k % 3 else "rb_joint")
    path = [(RB_HIT[0] - 0.78, 0.2, -0.52), (RB_HIT[0] - 0.4, 0.27, -0.56), (RB_HIT[0] + 0.0, 0.31, -0.46), (RB_HIT[0] + 0.3, 0.36, -0.53), (RB_HIT[0] + 0.72, 0.33, -0.58)]
    pts = []
    for i in range(len(path) - 1):
        a, b = Vector(path[i]), Vector(path[i + 1])
        pts += [a.lerp(b, (1 - math.cos(math.pi * q / 8)) / 2) for q in range(8)]
    pts.append(Vector(path[-1]))
    sec = [(0.0, -0.07), (0.018, -0.06), (0.03, -0.03), (0.032, 0.0), (0.03, 0.03), (0.018, 0.06), (0.0, 0.07), (-0.008, 0.066), (0.008, 0.055), (0.02, 0.028), (0.022, 0.0), (0.02, -0.028), (0.008, -0.055), (-0.008, -0.066)]
    o = weld(loft_rings("Bumper", [[(p.x, p.y + v, p.z - w) for (w, v) in sec] for p in pts], "rb_chrome", sharp=50))
    rust_on(o, "rb_chrome", 12, 0.12, k=6, L=0.05)
    tb("BumperFoot", (path[0][0] + 0.06, 0.0, -0.5), (path[0][0] + 0.06, 0.19, -0.515), 0.03, "rb_joint", 10)
    tb("BumperFoot", (path[-1][0] - 0.1, 0.0, -0.545), (path[-1][0] - 0.1, 0.3, -0.555), 0.035, "rb_joint", 10)
    # --- posts: I-beams on plates, the frame clipped to them -------------------------------------------------------------------------
    for x in XS:
        beam("Post", (x, 2.211, 0.075), (x, 6.86, 0.075), i_poly(0.18, 0.23, 0.016), (1, 0, 0), "rb_paint", v=(0, 0, 1), rust_=(20 + x, 0.2), L=0.2)
        rb("PostPlate", x - 0.2, x + 0.2, 2.194, 2.222, -0.14, 0.29, 0.005, "rb_iron")
        rb("PostCap", x - 0.11, x + 0.11, 6.84, 6.88, -0.06, 0.21, 0.004, "rb_iron")
        for (dx, dz) in ((-0.15, -0.09), (0.15, -0.09), (-0.15, 0.24), (0.15, 0.24)):
            hexbolt("PlateBolt", (x + dx, 2.222, dz), (0, 1, 0), 0.018, "rust")
        for sg in (-1, 1):
            tri = [(0.0, 2.215), (0.17, 2.215), (0.17, 2.24), (0.02, 2.5), (0.0, 2.5)]
            slab("PostGusset", tri if sg > 0 else [(-u, v) for (u, v) in tri][::-1], lambda u, v, w: (x + u, v, 0.075 + w), -0.008, 0.008, "rb_paint")
    for y in (BY0 + 0.25, (BY0 + BY1) / 2, BY1 - 0.25):
        beam("Girt", (-HW + 0.106, y, -0.074), (HW - 0.106, y, -0.074), c_poly(0.061, 0.16, 0.009), (0, 0, 1), "rb_paint", v=(0, 1, 0), rust_=(31 + y, 0.16), L=0.16)
        for x in XS:
            for sg in (-1, 1):
                beam("GirtClip", (x + sg * 0.09, y - 0.055, -0.026), (x + sg * 0.09, y + 0.055, -0.026), l_poly(0.075, 0.075, 0.009), (sg, 0, 0), "rb_zinc", v=(0, 0, 1))
                hexbolt("GirtBolt", (x + sg * 0.135, y, -0.017), (0, 0, 1), 0.012, "rust")
    for (xa, xb) in ((XS[0], XS[1]), (XS[1], XS[2])):     # crossed angles in each bay, bolted where they cross
        for k in (0, 1):
            a, b = (xa + 0.02, 3.1 if k else 6.7, 0.1535 + 0.0145 * k), (xb - 0.02, 6.7 if k else 3.1, 0.1535 + 0.0145 * k)
            beam("Brace", a, b, [(-0.032, 0.0), (0.032, 0.0), (0.032, 0.0115), (-0.032, 0.0115)], (0, 1, 0), "rb_paint", v=(0, 0, 1), rust_=(50 + xa + k, 0.22), L=0.14)
        hexbolt("BraceBolt", ((xa + xb) / 2, 4.9, 0.1795), (0, 0, 1), 0.016, "rust")
    # --- the rear ladder up the middle post, its cage long gone for scrap ----------------------------------------------------------------
    for sx in (-1, 1):
        sweep_tube("Ladder", [(sx * 0.2, 2.2, 0.5), (sx * 0.2, 7.06, 0.5), (sx * 0.2, 7.14, 0.47), (sx * 0.2, 7.17, 0.4), (sx * 0.2, 7.14, 0.33), (sx * 0.2, 7.06, 0.3), (sx * 0.2, 6.72, 0.3)], 0.019, "rb_paint", 14)
        tb("LadderFoot", (sx * 0.2, 2.15, 0.5), (sx * 0.2, 2.212, 0.5), 0.04, "rb_iron", 18)
        for y in (3.3, 4.7, 6.1):
            tb("LadderStay", (sx * 0.07, y, 0.18), (sx * 0.2, y, 0.5), 0.013, "rb_zinc", 12)
        tb("LadderStay", (sx * 0.2, 6.74, 0.3), (sx * 0.07, 6.74, 0.18), 0.013, "rb_zinc", 12)
    for k in range(15):
        y = 2.45 + 0.3 * k
        if k == 4:
            sweep_tube("Rung", [(-0.2, y, 0.5), (-0.1, y - 0.03, 0.51), (-0.02, y - 0.12, 0.53), (0.0, y - 0.2, 0.535)], 0.0125, "rust", 12)     # broken
        else:
            tb("Rung", (-0.2, y, 0.5), (0.2, y, 0.5), 0.0125, "rust" if k in (3, 9) else "rb_zinc", 12)
    # --- the catwalk: brackets, planks (some gone, one tipped), a cable rail -----------------------------------------------------------------
    for x in (-3.85, -2.4, -0.8, 0.8, 2.4, 3.85):
        beam("WalkArm", (x, 2.93, -0.603), (x, 2.93, -0.07), c_poly(0.05, 0.07, 0.008), (1, 0, 0), "rb_paint", v=(0, 1, 0), rust_=(60 + x, 0.18))
        tb("WalkKnee", (x + 0.028, 2.21, -0.3), (x + 0.028, 2.91, -0.53), 0.018, "rb_paint", 14)
        tb("KneeFoot", (x + 0.028, 2.175, -0.3), (x + 0.028, 2.222, -0.3), 0.04, "rb_iron", 16)
        tb("WalkHanger", (x + 0.028, 2.95, -0.12), (x + 0.028, 3.2, -0.12), 0.014, "rb_zinc", 12)
        tb("RailPost", (x + 0.028, 2.925, -0.575), (x + 0.028, 3.26, -0.575), 0.014, "rb_paint", 14)
        revolve("RailEye", [(3.25, 0.0), (3.25, 0.02), (3.275, 0.024), (3.295, 0.015), (3.3, 0.0)], (x + 0.028, 0, -0.575), "y", "rb_iron", 14)
    for (x0, x1, z, r_) in ((-3.95, -1.2, -0.49, 0), (-1.18, 1.5, -0.49, 0), (2.2, 3.95, -0.49, 0), (-3.95, -2.0, -0.345, 0), (-1.0, 1.6, -0.345, 0), (1.62, 3.95, -0.345, 0)):
        o = rb("Plank", x0, x1, 2.966, 3.003, z - 0.068, z + 0.068, 0.006, "rb_wood")
        densify(o, 0.1)
        paint_rules(o, [("rb_wood2", lambda p, n_: N3((p.x * 0.9, p.z * 9, 0), 1.0, 3) + 0.3 * N3(p, 6, 2) - 0.12, ["rb_wood"])])
    rb("WalkBatten", 0.11, 0.2, 2.894, 2.968, -0.55, -0.285, 0.005, "rb_wood2")      # ties the two middle planks together
    with sub((1.9, 2.99, -0.42), yaw=24, roll=0):
        rb("Plank", -0.5, 0.5, 0.0135, 0.046, -0.05, 0.05, 0.006, "rb_wood2")
    path = []
    XR = (-3.822, -2.372, -0.772, 0.828, 2.428, 3.878)
    for i in range(5):
        d = 0.16 if i == 3 else 0.03
        path += [(XR[i] + (XR[i + 1] - XR[i]) * q / 8, 3.277 - d * math.sin(math.pi * q / 8), -0.575) for q in range(0 if i == 0 else 1, 9)]
    sweep_tube("RailCable", path, 0.0065, "rb_zinc", 8)
    # --- the floods: goosenecks over the top; the bulbs at (+-2.9, 7.05, -0.6), aimed down the face -------------------------------------------
    for (x, dead) in ((-2.9, False), (0.0, True), (2.9, False)):
        c = Vector((x, 7.0, -0.5))
        aim = Vector((0, -math.cos(math.radians(14)), math.sin(math.radians(14)))) if not dead else Vector((0.45, -0.88, -0.08)).normalized()
        o, _ = flood_shade("Flood", tuple(c), tuple(aim), "rb_enam", "rb_white", "flood", dead=dead, r=0.142)
        rust_on(o, "rb_enam", 70 + x, 0.14 if not dead else 0.3, k=9, L=0.04)
        t = c - aim * 0.125
        u = -aim
        G = [(x, 6.89, -0.16), (x, 7.0, -0.16), (x, 7.13, -0.17), (x, 7.22, -0.215), (x, 7.265, -0.29), (x, 7.27, -0.37), tuple(t + u * 0.12 + Vector((0, 0, 0.045))), tuple(t + u * 0.06), tuple(t)]
        sweep_tube("LampArm", smooth_path(G), 0.0165, "rb_enam", 14)
        tb("ArmFlange", (x, 6.893, -0.16), (x, 6.915, -0.16), 0.05, "rb_iron", 20)
        for q in range(3):
            hexbolt("FlangeBolt", (x + 0.036 * math.cos(q * 2.094), 6.915, -0.16 + 0.036 * math.sin(q * 2.094)), (0, 1, 0), 0.0065, "rust")
    tb("TopConduit", (-2.9, 6.914, -0.235), (2.9, 6.914, -0.235), 0.011, "rb_zinc", 12)
    for x in (-2.9, -1.45, 0.0, 1.45, 2.9):
        rb("ConduitSaddle", x - 0.014, x + 0.014, 6.893, 6.931, -0.252, -0.218, 0.004, "rb_iron")
    # --- the meter at the back, its conduit up the middle post -------------------------------------------------------------------------------
    rb("MeterBox", -0.62, -0.32, 1.0, 1.5, 0.39, 0.49, 0.014, "rb_zinc")
    revolve("MeterGlass", [(0.478, 0.0), (0.478, 0.098), (0.505, 0.1), (0.52, 0.085), (0.545, 0.078), (0.557, 0.06), (0.559, 0.0)], (-0.47, 1.32, 0), "z", "glass_paint", 30)
    revolve("MeterRing", [(0.486, 0.094), (0.486, 0.112), (0.51, 0.112), (0.512, 0.094)], (-0.47, 1.32, 0), "z", "rb_iron", 30)
    sweep_tube("Conduit", smooth_path([(-0.47, 1.49, 0.44), (-0.47, 1.95, 0.44), (-0.47, 2.04, 0.53), (-0.47, 2.2, 0.535), (-0.46, 2.3, 0.5), (-0.4, 2.4, 0.3), (-0.12, 2.48, 0.215), (-0.04, 2.6, 0.206), (-0.04, 3.2, 0.206), (-0.04, 6.6, 0.206)]), 0.013, "rb_zinc", 12)
    for y in (3.0, 4.2, 5.4, 6.5):
        rb("ConduitClip", -0.062, -0.018, y - 0.012, y + 0.012, 0.188, 0.2255, 0.004, "rb_iron")
    noback(text_mesh("BackText", "YOU'RE BEHIND THE SIGN", 0.2, lambda u, v, w: (1.888 + u, 1.2 + v, 0.4012 + w), 0.0215, "rb_red", bold=0.02))
    # --- the paper comes off the face at its corners ----------------------------------------------------------------------------------------
    paper_flap(BX, BY1, -1, -1, 0.7, 0.42, 5, old="rb_old2", lift=0.16)
    paper_flap(-BX, BY0, 1, 1, 0.5, 0.42, 9, old="rb_old", lift=0.16)
    paper_flap(-BX, BY1, 1, -1, 0.2, 0.22, 15, old="rb_old", lift=0.1)
    pigeon((1.2, 6.916, -0.19), 12)
    pigeon((1.52, 6.916, -0.17), 160)
    for (x, r_) in ((1.36, 0.035), (-1.9, 0.026)):
        blot("Lime", (x, 6.9, -0.2), r_, r_ * 0.8, 3 + x, "rb_white", 0.0075, 0.5, 18)
    # --- weeds along the foot, where nobody has walked ------------------------------------------------------------------------------------------
    for k, (x, z, h) in enumerate(((-3.8, -0.44, 0.34), (-3.5, -0.43, 0.22), (-1.4, -0.44, 0.26), (0.7, -0.43, 0.2), (1.5, -0.45, 0.3), (3.85, -0.45, 0.36), (-2.6, 0.415, 0.3), (-0.9, 0.415, 0.24), (0.6, 0.415, 0.3), (2.2, 0.415, 0.26), (3.6, 0.415, 0.28))):
        weeds((x, 0.0, z), 8, h, 40 + k)
    for (x, h) in ((2.0, 0.13), (-1.7, 0.1)):
        weeds((x, 2.195, 0.28), 5, h, 60 + int(x))
    parts = [box_pts(-4.0, 4.0, 0.0, 2.0, -0.4, 0.4), box_pts(-4.08, 4.08, 2.0, 2.2, -0.5, 0.5), box_pts(-4.0, 4.0, 3.0, 7.0, -0.25, 0.25)]
    parts += [box_pts(x - 0.2, x + 0.2, 2.0, 7.0, -0.2, 0.2) for x in (-3.44, 0.0, 3.44)]
    col_parts(parts)
