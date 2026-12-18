# trash_bags: a heap nobody collected. Seven tied sacks slumped into each other, one gnawed open by
# the raccoon who now lives in it (two eyes and a tail), what it has sorted out laid in front, a soda
# crate with the empties, a pizza box with one slice left. The old collision and size.
COLORS.update(roles({"tr_bag": "black", "tr_bag2": "gunmetal", "tr_wht": "stone", "tr_in": "soil", "tr_red": "red_dk", "tr_wood": "wood", "tr_wood2": "wood_dk", "tr_glass": "green_deep", "tr_glass2": "wood_dk", "tr_card": "caramel", "tr_card2": "cardboard",
                     "tr_fur": "stone_dk", "tr_fur2": "gunmetal", "tr_eye": "white", "tr_ink": "black", "tr_crust": "wood_lt", "tr_cheese": "amber", "tr_tin": "steel", "tr_pap": "paper", "tr_bl": "navy", "tr_bone": "wall_cream", "tr_grease": "wood"}))


def tr_can(c, yaw, mk, crush=0.0):
    with sub(c, yaw=yaw, roll=90):
        def put(p, i=0, k=0):
            t = max(0.0, 1 - abs(p[1] - 0.06) / 0.05) * crush
            return (p[0] * (1 - 0.55 * t), p[1], p[2] * (1 + 0.12 * t) + 0.012 * t)
        revolve("Can", [(0.0, 0.0), (0.004, 0.024), (0.0, 0.027), (0.008, 0.033), (0.04, 0.033), (0.06, 0.033), (0.08, 0.033), (0.112, 0.033), (0.12, 0.028), (0.124, 0.028), (0.12, 0.024), (0.118, 0.0)], (0, -0.06, 0), "y", mk, 22, deform=put)


def tr_bottle(c, mk, yaw=0, roll=0):
    with sub(c, yaw=yaw, roll=roll):
        revolve("Bottle", [(0.0, 0.0), (0.0, 0.028), (0.006, 0.031), (0.13, 0.031), (0.15, 0.029), (0.175, 0.017), (0.19, 0.0125), (0.225, 0.0115), (0.228, 0.014), (0.238, 0.014), (0.24, 0.011), (0.232, 0.008), (0.18, 0.0)], (0, 0, 0), "y", mk, 20)
        hoop("BottleLabel", [(0.05, 0.0305), (0.05, 0.0372), (0.11, 0.0372), (0.11, 0.0305)], (0, 0, 0), "y", "tr_pap", 20)


def trash_bags():
    at()
    sack("Bag", (-0.42, 0, 0.02), 0.36, 0.42, 1, "tr_bag", "tr_red", lean=(-0.05, -0.06))
    sack("Bag", (0.56, 0, 0.3), 0.3, 0.36, 4, "tr_wht", "tr_red", lean=(0.07, 0.03))
    sack("Bag", (-0.08, 0, 0.44), 0.31, 0.32, 5, "tr_bag2", "tr_wht", lean=(0.0, 0.1))
    sack("Bag", (-0.74, 0, 0.42), 0.23, 0.27, 7, "tr_wht", "tr_red", lean=(-0.08, 0.02))
    sack("Bag", (-0.1, 0.28, 0.06), 0.28, 0.34, 8, "tr_bag", "tr_wht", lean=(0.03, -0.05))
    sack("Bag", (0.35, 0.26, 0.16), 0.235, 0.3, 11, "tr_wht", "tr_bl", lean=(-0.02, 0.05))
    # the split one: its side torn open, dark inside
    o = sack("Bag", (0.2, 0, -0.16), 0.345, 0.36, 3, "tr_bag", "tr_red", lean=(0.06, 0.02), sides=64)
    densify(o, 0.035)
    T = Vector((0.16, 0.145, -0.5))
    tear = lambda p, *_n: 1 - math.hypot((p.x - T.x) / 0.17, (p.y - T.y) / 0.115) + 0.45 * N3((p.x, p.y, 0), 11, 3)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    cut(bm, tear, lambda f: b2g(f.calc_center_median()).z < -0.3)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if b2g(f.calc_center_median()).z < -0.3 and tear(b2g(f.calc_center_median())) > 0], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    thicken(o, 0.007)
    revolve("BagDark", [(0.01, 0.0), (0.01, 0.23), (0.15, 0.27), (0.26, 0.17), (0.28, 0.0)], (0.2, 0, -0.13), "y", "tr_in", 24)
    # --- the tenant: a raccoon's face in the hole, its tail out of the other side
    with sub((0.165, 0.135, -0.43), yaw=8, pitch=-4):
        hd = [(0.07, 0.03, 0.03, 0.0), (0.04, 0.085, 0.07, 0.008), (0.0, 0.098, 0.078, 0.008), (-0.04, 0.085, 0.066, 0.0), (-0.07, 0.056, 0.044, -0.012), (-0.1, 0.034, 0.028, -0.022), (-0.125, 0.023, 0.02, -0.026), (-0.135, 0.012, 0.011, -0.026)]
        o = loft_rings("Raccoon", [[(w * math.cos(t), y + h * math.sin(t), z) for t in [2 * math.pi * i / 26 for i in range(26)]] for (z, w, h, y) in hd], "tr_fur", sharp=70)
        fine(o, lambda *_a: 1.0, 0.012)
        R_, o_ = _XF[0]
        loc = lambda p: R_.inverted() @ (p - o_) if hasattr(R_, "inverted") else R_.transposed() @ (p - o_)
        mask = lambda p, *_n: 0.026 - abs(loc(p).y - 0.012 + 0.22 * abs(loc(p).x)) if loc(p).z < -0.02 and 0.012 < abs(loc(p).x) else -0.01
        snout = lambda p, *_n: -0.072 - loc(p).z
        paint_rules(o, [("tr_pap", snout, ["tr_fur"]), ("tr_fur2", mask, ["tr_fur", "tr_pap"])])
        revolve("Nose", [(-0.011, 0.0), (-0.004, 0.011), (0.006, 0.01), (0.012, 0.0)], (0, -0.02, -0.135), "y", "tr_ink", 14)
        for s in (-1, 1):
            e = Vector((s * 0.037, 0.017, -0.073))
            revolve("Eye", [(-0.012, 0.0), (-0.008, 0.0165), (0.0, 0.0195), (0.008, 0.016), (0.0135, 0.0)], tuple(e), "z", "tr_eye", 18)
            revolve("Pupil", [(-0.007, 0.0), (-0.004, 0.0085), (0.003, 0.009), (0.008, 0.0)], tuple(e + Vector((-s * 0.003, 0.001, -0.014))), "z", "tr_ink", 14)
            with sub((s * 0.062, 0.062, 0.005), roll=-s * 24):
                loft_rings("Ear", [[(w * math.cos(t), y, d * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]] for (y, w, d) in ((-0.02, 0.032, 0.014), (0.02, 0.03, 0.013), (0.04, 0.018, 0.009), (0.048, 0.005, 0.004))], "tr_fur2", sharp=70)
            # paws hooked over the torn edge
            for k in range(3):
                sweep_tube("Paw", [(s * 0.115 + 0.017 * (k - 1), -0.045, -0.05), (s * 0.115 + 0.018 * (k - 1), -0.045, -0.088), (s * 0.115 + 0.019 * (k - 1), -0.062, -0.1)], 0.0095, "tr_fur2", 10)
            revolve("Paw", [(-0.03, 0.0), (-0.02, 0.022), (0.01, 0.028), (0.03, 0.0)], (s * 0.113, -0.045, -0.045), "z", "tr_fur2", 14)
    tail = smooth_path([(0.02, 0.07, -0.22), (-0.06, 0.06, -0.42), (-0.2, 0.055, -0.51), (-0.36, 0.07, -0.47), (-0.43, 0.12, -0.43)], 6)
    n = len(tail)
    rings = []
    for i, p in enumerate(tail):
        a, b = Vector(tail[max(0, i - 1)]), Vector(tail[min(n - 1, i + 1)])
        d = (b - a).normalized()
        u = d.cross(Vector((0, 1, 0))).normalized()
        w = d.cross(u)
        r = (0.034 + 0.018 * math.sin(math.pi * min(1, i / n * 1.1))) * (1 if i < n - 2 else (0.75 if i == n - 2 else 0.2))
        rings.append([tuple(Vector(p) + u * r * math.cos(t) + w * r * math.sin(t)) for t in [2 * math.pi * q / 16 for q in range(16)]])
    for k in range(0, n - 1, 3):
        loft_rings("Tail", rings[k:min(n, k + 4)], "tr_fur2" if (k // 3) % 2 else "tr_fur", cap=(k == 0 or k + 4 >= n), sharp=70)
    # --- what it has sorted out: a row, biggest first
    tr_can((-0.02, 0.033, -0.62), 12, "tr_red")
    tr_can((-0.2, 0.033, -0.655), 70, "tr_tin", 0.8)
    tr_can((0.36, 0.033, -0.64), -30, "tr_bl", 0.5)
    with sub((0.2, 0.006, -0.655), yaw=25):         # a fish, eaten
        sweep_tube("FishBone", [(-0.075, 0.006, 0), (0.0, 0.009, 0), (0.07, 0.006, 0)], 0.004, "tr_bone", 8)
        for k in range(6):
            x = -0.045 + k * 0.018
            for s in (-1, 1):
                tb("FishBone", (x, 0.008, 0), (x - 0.012, 0.004, s * (0.03 - 0.003 * k)), 0.0025, "tr_bone", 6)
        slab("FishHead", [(0.07, -0.024), (0.118, -0.004), (0.118, 0.004), (0.07, 0.024), (0.06, 0.0)], lambda u, v, w: (u, w, -v), 0.0, 0.014, "tr_bone")
        slab("FishTail", [(-0.07, 0.0), (-0.108, -0.028), (-0.098, 0.0), (-0.108, 0.028)], lambda u, v, w: (u, w, -v), 0.0, 0.008, "tr_bone")
    with sub((0.86, 0.0, 0.5), yaw=-35):      # a doll's shoe box spilled: banana skin
        for k in range(4):
            a = k * 1.57 + 0.4
            o = weld(loft_rings("Banana", [[(math.cos(a) * d + math.sin(a) * w * s, y + t, math.sin(a) * d - math.cos(a) * w * s) for (s, t) in ((-1, 0.0), (-0.5, 0.004), (0.5, 0.004), (1, 0.0), (0.5, -0.003), (-0.5, -0.003))] for (d, y, w) in ((0.0, 0.05, 0.01), (0.02, 0.048, 0.016), (0.05, 0.022, 0.018), (0.085, 0.009, 0.014), (0.115, 0.008, 0.004))], "tr_cheese", sharp=60))
        tb("BananaStalk", (0, 0.04, 0), (0.006, 0.085, 0.004), 0.008, "tr_wood2", 10)
    # --- the soda crate: slats, a divider, four empties
    X0, X1, Z0, Z1 = 0.555, 0.945, -0.495, -0.155
    for y in (0.045, 0.125, 0.205):
        for z in (Z0, Z1):
            board("CrateSlat", (X0, y, z), (X1, y, z), 0.06, 0.014, (0, 0, -1 if z < -0.3 else 1), "tr_red", "tr_wood", 3 + y * 40 + z, 0.1, L=0.08)
        for x in (X0 + 0.007, X1 - 0.007):
            board("CrateSlat", (x, y, Z0 + 0.007), (x, y, Z1 - 0.007), 0.06, 0.013, (1 if x > 0.7 else -1, 0, 0), "tr_red", "tr_wood", 9 + y * 40 + x, 0.1, L=0.08)
    for x in (X0 + 0.02, X1 - 0.02):
        for z in (Z0 + 0.014, Z1 - 0.014):
            rb("CratePost", x - 0.012, x + 0.012, 0.005, 0.245, z - 0.0135, z + 0.0135, 0.002, "tr_wood2")
    rb("CrateFloor", X0 + 0.008, X1 - 0.008, 0.022, 0.036, Z0 + 0.008, Z1 - 0.008, 0.002, "tr_wood2")
    text_mesh("CrateText", "FIZZ", 0.04, lambda u, v, w: (0.75 - u, 0.125 + v, Z0 - 0.007 - w), 0.0065, "tr_pap", bold=0.03, res=3)
    for (x, z, mk, rl) in ((0.64, -0.41, "tr_glass", 3), (0.75, -0.4, "tr_glass2", -4), (0.86, -0.25, "tr_glass", 6), (0.65, -0.26, "tr_glass2", 0)):
        tr_bottle((x, 0.036, z), mk, x * 300, rl)
    tr_bottle((0.92, 0.0375, -0.6), "tr_glass", 8, 90)
    # --- the pizza box, lid up against the bags
    with sub((-0.67, 0.0, -0.49), yaw=-82):
        rb("PizzaBox", -0.19, 0.19, 0.0, 0.009, -0.19, 0.19, 0.002, "tr_card")
        for (x0, x1, z0, z1) in ((-0.19, 0.19, -0.19, -0.184), (-0.19, 0.19, 0.184, 0.19), (-0.19, -0.184, -0.184, 0.184), (0.184, 0.19, -0.184, 0.184)):
            rb("PizzaSide", x0, x1, 0.003, 0.042, z0, z1, 0.001, "tr_card")
        blot("PizzaGrease", (0.03, 0.009, 0.02), 0.12, 0.1, 4, "tr_grease", 0.0065, 0.3, 26)
        sl = [(0.0, -0.1), (0.075, 0.07), (0.04, 0.088), (-0.02, 0.09), (-0.06, 0.075)]
        noback(slab("Slice", [(u, -v) for (u, v) in sl][::-1], lambda u, v, w: (u + 0.02, 0.0155 + w, -v), -0.001, 0.009, "tr_cheese"), (0, -1, 0))
        sweep_tube("Crust", smooth_path([(0.095, 0.021, 0.07), (0.06, 0.022, 0.09), (0.0, 0.022, 0.093), (-0.042, 0.021, 0.076)], 3), 0.0105, "tr_crust", 10)
        for (u, v) in ((0.02, 0.05), (0.045, 0.02), (0.015, 0.0)):
            tb("Pepperoni", (u + 0.0, 0.022, v), (u, 0.0305, v), 0.015, "tr_red", 16)
        with sub((0, 0.04, 0.187), pitch=-63):
            rb("PizzaLid", -0.19, 0.19, -0.003, 0.003, 0.0, 0.378, 0.001, "tr_card")
            text_mesh("PizzaText", "MAYBE PIZZA", 0.05, lambda u, v, w: (-u, 0.003 + w, 0.19 + v), 0.0065, "tr_red", bold=0.03, res=3)
            for (x0, x1) in ((-0.19, -0.184), (0.184, 0.19)):
                rb("PizzaLidSide", x0, x1, -0.034, 0.0, 0.0, 0.378, 0.001, "tr_card")
            rb("PizzaLidSide", -0.184, 0.184, -0.034, 0.0, 0.372, 0.378, 0.001, "tr_card")
    # --- flat litter, a banana left for later, weeds behind
    for (x, z, yw, w, d, mk) in ((0.62, 0.66, 20, 0.09, 0.06, "tr_pap"), (0.95, 0.2, -50, 0.07, 0.05, "tr_red"), (-0.35, -0.6, 10, 0.06, 0.045, "tr_pap"), (-0.95, 0.12, 70, 0.08, 0.05, "tr_card2")):
        with sub((x, 0, z), yaw=yw):
            bm = skin([[(-w + 2 * w * i / 5, 0.009 + 0.008 * abs(N3((i, j, x), 1.31, 3)) * 2, -d + 2 * d * j / 4) for i in range(6)] for j in range(5)], closed=False)
            if sum(b2g(f.normal).y for f in bm.faces) < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            thicken(obj_from("Litter", bm, [mk], sharp=70), 0.003)
    for (x, z, h, k) in ((-0.97, 0.3, 0.26, 1), (0.3, 0.72, 0.3, 2), (0.98, 0.0, 0.2, 3), (-0.45, 0.66, 0.22, 4)):
        weeds((x, 0.0, z), 6, h, 720 + k)
    col_parts([box_pts(-0.8, 0.85, 0.0, 0.36, -0.45, 0.7), box_pts(-0.4, 0.55, 0.36, 0.6, -0.25, 0.35), box_pts(0.55, 0.95, 0.0, 0.3, -0.5, -0.15)])
