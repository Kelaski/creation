# cardboard_pile: boxes nobody flattened right. A tied stack of flat ones, a cat asleep in the open
# box, a caved-in one, a "robot" head somebody made for a child (or for himself). The old collision.
COLORS.update(roles({"cb": "caramel", "cb2": "cardboard", "cb_dk": "wood", "cb_in": "wood_dk", "cb_tape": "wall_mustard", "cb_tw": "wall_cream", "cb_ink": "black", "cb_red": "red_dk", "cb_bl": "navy",
                     "cb_cat": "orange", "cb_cat2": "copper", "cb_nose": "pink", "cb_foil": "steel", "cb_rag": "denim", "cb_damp": "wood"}))


def cb_sheet(base, x0, x1, z0, z1, y, t, mk, seed, warp=0.008, damp=None, n=12):
    """A cardboard sheet with a little warp; its cut edge shows the corrugation's dark core."""
    f = lambda x, z: y + warp * N3((x * 4 + seed, 0, z * 4), 1.0, seed)
    R = [[(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * j / n), z0 + (z1 - z0) * j / n) for i in range(n + 1)] for j in range(n + 1)]
    bm = skin(R, closed=False)
    if sum(b2g(g.normal).y for g in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from(base, bm, [mk], sharp=60)
    thicken(o, t)
    if damp:
        rust_on(o, mk, seed, 0.12, k=3.0, stain=damp, rust=damp)
    return o


def cb_box(w, d, h, mk, seed, flaps, t=0.007):
    """An open box: four walls, a floor, and flaps {side: (length, angle down from upright)}."""
    for q in range(4):
        e, f = (w, d) if q % 2 == 0 else (d, w)
        with sub((0, 0, 0), yaw=90 * q):
            k = e if q % 2 == 0 else e - t
            rb("BoxWall", -k, k, 0.004, h, -f, -f + t, 0.0015, mk)
            if q in flaps:
                l, a = flaps[q]
                with sub((0, h - 0.002, -f + t / 2), pitch=-a):
                    weld(slab("BoxFlap", [(-k + 0.004, 0), (k - 0.004, 0), (k - 0.016, l), (-k + 0.016, l)], lambda u, v, w_: (u, v, w_), -t / 2, t / 2, mk))
    rb("BoxFloor", -w + t, w - t, 0.004, 0.012, -d + t, d - t, 0.001, "cb_in")


def cardboard_pile():
    at()
    # --- the tied stack
    yws = (-6, 3, -2, 6, 0, -4)
    for k in range(6):
        with sub((-0.35 + 0.015 * (k % 2), 0.0, 0.01 * (k % 3)), yaw=yws[k]):
            a, b = 0.5 - 0.014 * k, 0.355 - 0.01 * k
            for j in range(2):     # each folded box is two layers
                rb("Flat", -a + 0.012 * j, a, 0.002 + k * 0.034 + j * 0.0165, 0.0175 + k * 0.034 + j * 0.0165, -b, b - 0.01 * j, 0.004, "cb" if k % 2 else "cb2")
    top = 0.2055
    for (p, q) in (((-0.54, 1), (0, 0)), ((0.08, 1), (0, 0))):
        x = p[0] - 0.12
        sweep_tube("Twine", [(x, 0.004, -0.374), (x, 0.1, -0.374), (x, top - 0.02, -0.364), (x, top + 0.003, -0.33), (x, top + 0.003, 0.0), (x, top + 0.003, 0.33), (x, top - 0.02, 0.366), (x, 0.1, 0.378), (x, 0.004, 0.378)], 0.0045, "cb_tw", 8)
    sweep_tube("Twine", [(-0.866, 0.004, 0.02), (-0.866, 0.1, 0.02), (-0.846, top - 0.02, 0.02), (-0.8, top + 0.011, 0.02), (-0.35, top + 0.011, 0.02), (0.06, top + 0.011, 0.02), (0.125, top - 0.02, 0.02), (0.17, 0.1, 0.02), (0.17, 0.004, 0.02)], 0.0045, "cb_tw", 8)
    for s in (-1, 1):              # the bow
        sweep_tube("Twine", smooth_path([(-0.66, top + 0.012, 0.02), (-0.66 + s * 0.04, top + 0.03, 0.05), (-0.66 + s * 0.075, top + 0.02, 0.02), (-0.66 + s * 0.04, top + 0.014, -0.01), (-0.66, top + 0.012, 0.02)], 4), 0.0045, "cb_tw", 8)
    text_mesh("FlatText", "SORRY WE", 0.065, lambda u, v, w: (-0.35 - u, top + w, -0.16 + v), 0.0065, "cb_red", bold=0.03, res=3)
    text_mesh("FlatText", "MISSED YOU", 0.065, lambda u, v, w: (-0.35 - u, top + w, -0.27 + v), 0.0065, "cb_red", bold=0.03, res=3)
    # --- the cat's box
    with sub((0.55, 0.0, -0.05), yaw=0):
        cb_box(0.25, 0.25, 0.3, "cb", 3, {0: (0.1, 112), 1: (0.13, 105), 2: (0.16, 48), 3: (0.13, 118)})
        text_mesh("BoxText", "HEAVY", 0.08, lambda u, v, w: (-u, 0.1 + v, -0.25 - w), 0.0065, "cb_ink", bold=0.03, res=3)
        for s in (-1, 1):
            text_mesh("BoxText", "CAT", 0.1, lambda u, v, w, s=s: (s * (0.25 + w), 0.11 + v, s * -u), 0.0065, "cb_bl", bold=0.03, res=3)
        revolve("Blanket", [(0.022, 0.0), (0.022, 0.3), (0.14, 0.31), (0.175, 0.24), (0.17, 0.1), (0.165, 0.0)], (0, 0, 0), "y", "cb_rag", 32, deform=lambda p, i=0, k=0: (max(-0.238, min(0.238, p[0])), p[1] + (0.018 * N3((p[0] * 10, 2, p[2] * 10), 1.0, 2) if p[1] > 0.145 else 0), max(-0.238, min(0.238, p[2]))), sharp=70)
        path = smooth_path([(0.05, 0.215, -0.085), (-0.05, 0.22, -0.1), (-0.125, 0.22, -0.03), (-0.11, 0.222, 0.065), (-0.01, 0.222, 0.11), (0.09, 0.218, 0.075)], 5)     # curled up: the body is a fat bent loaf
        n = len(path)
        rings = []
        for i, p in enumerate(path):
            a, b = Vector(path[max(0, i - 1)]), Vector(path[min(n - 1, i + 1)])
            d = (b - a).normalized()
            u = d.cross(Vector((0, 1, 0))).normalized()
            v = u.cross(d)
            r = 0.066 * math.sin(math.pi * (0.16 + 0.72 * i / (n - 1))) ** 0.6
            if i in (0, n - 1):
                r *= 0.4
            rings.append([tuple(Vector(p) + u * r * math.cos(t) + v * r * 0.95 * math.sin(t)) for t in [2 * math.pi * q / 22 for q in range(22)]])
        o = loft_rings("Cat", rings, "cb_cat", sharp=80)
        fine(o, lambda *_a: 1.0, 0.012)
        R_, o_ = _XF[0]
        loc = lambda p: R_.transposed() @ (p - o_)
        paint_rules(o, [("cb_cat2", lambda p, *_n: math.sin(math.atan2(loc(p).z, loc(p).x) * 13) - 0.35 + 0.3 * N3((p.x * 30, p.y * 30, p.z * 30), 1.0, 2) if loc(p).y > 0.225 else -1.0, ["cb_cat"])])
        with sub((0.085, 0.24, -0.04), yaw=28, pitch=14):      # the head, resting on its own tail
            o = loft_rings("CatHead", [[(w * math.cos(t), y + h * math.sin(t), z) for t in [2 * math.pi * i / 26 for i in range(26)]] for (z, w, h, y) in ((0.05, 0.02, 0.018, 0.0), (0.035, 0.045, 0.04, 0.0), (0.005, 0.057, 0.048, 0.0), (-0.025, 0.052, 0.042, -0.004), (-0.044, 0.034, 0.026, -0.012), (-0.056, 0.02, 0.014, -0.015), (-0.06, 0.008, 0.006, -0.014))], "cb_cat", sharp=80)
            fine(o, lambda *_a: 1.0, 0.01)
            R2, o2 = _XF[0]
            l2 = lambda p: R2.transposed() @ (p - o2)
            paint_rules(o, [("cb_tw", lambda p, *_n: 0.021 - math.hypot(l2(p).x * 0.8, l2(p).y + 0.016) if l2(p).z < -0.03 else -1.0, ["cb_cat"]), ("cb_cat2", lambda p, *_n: 0.0045 - abs(abs(l2(p).x) - 0.016 * (abs(l2(p).x) > 0.008)) if l2(p).y > 0.02 else -1.0, ["cb_cat"])])
            revolve("CatNose", [(-0.004, 0.0), (0.0, 0.0055), (0.004, 0.004), (0.006, 0.0)], (0, -0.008, -0.061), "y", "cb_nose", 12)
            for s in (-1, 1):
                sweep_tube("CatEye", smooth_path([(s * 0.013, 0.004, -0.0455), (s * 0.022, -0.001, -0.045), (s * 0.031, 0.003, -0.0405)], 3), 0.0028, "cb_ink", 8)     # shut, happy
                with sub((s * 0.034, 0.038, 0.0), roll=-s * 16):
                    loft_rings("CatEar", [[(w * math.cos(t), y, d * math.sin(t)) for t in [2 * math.pi * i / 14 for i in range(14)]] for (y, w, d) in ((-0.012, 0.022, 0.012), (0.012, 0.016, 0.008), (0.034, 0.004, 0.003), (0.037, 0.0015, 0.0015))], "cb_cat", sharp=70)
        tail = smooth_path([(0.1, 0.205, 0.07), (0.17, 0.2, 0.02), (0.16, 0.198, -0.07), (0.09, 0.2, -0.13), (0.0, 0.205, -0.155)], 5)
        sweep_tube("CatTail", tail, 0.019, "cb_cat", 14)
        revolve("CatTail", [(-0.03, 0.0), (-0.024, 0.012), (-0.01, 0.02), (0.012, 0.02), (0.02, 0.0)], (-0.01, 0.205, -0.155), "x", "cb_tw", 14)
    # --- the caved-in one
    with sub((0.55, 0.0, 0.62), yaw=30):
        W, D, H = 0.22, 0.18, 0.26
        def cave(x, y, z):
            q = max(0.0, 1 - math.hypot((x - 0.04) / 0.2, (z + 0.02) / 0.17)) ** 0.8
            return Vector((x * (1 + 0.1 * math.sin(math.pi * y / H)), y - 0.11 * q * (y / H), z * (1 + 0.14 * math.sin(math.pi * y / H))))
        R = [[cave(*p) for p in [(x, y, z) for (x, z) in dense_rrect(-W, W, -D, D, 0.006, 1, 12, 10)]] for y in (0.004, 0.06, 0.13, 0.2, 0.255)]
        R += [[cave(x * k, H, z * k) for (x, z) in dense_rrect(-W, W, -D, D, 0.006, 1, 12, 10)] for k in (0.985, 0.8, 0.6, 0.4, 0.2, 0.05)]
        o = obj_from("Caved", skin(R, cap0=True, cap1=True), ["cb2"], sharp=32)
        weld(o)
        rust_on(o, "cb2", 6, 0.05, k=4.0, stain="cb_damp", rust="cb_damp")
        with sub((0.0, 0.0, 0.0)):
            text_mesh("CavedText", "THIS SIDE DOWN", 0.035, lambda u, v, w: tuple(cave(-u, 0.12 + v, -D) + Vector((0, 0, -w))), 0.007, "cb_ink", bold=0.03, res=3)
    # --- the robot: a box with a face, foil knobs and an antenna
    with sub((-0.36, 0.0, 0.6), yaw=-158, pitch=0):
        cb_box(0.16, 0.14, 0.27, "cb2", 5, {})
        rb("RobotTop", -0.16, 0.16, 0.262, 0.277, -0.14, 0.14, 0.002, "cb2")
        for s in (-1, 1):
            tb("RobotEye", (s * 0.065, 0.185, -0.14), (s * 0.065, 0.185, -0.1465), 0.035, "cb_ink", 26)
            hoop("RobotEyeRim", [(-0.152, 0.034), (-0.152, 0.044), (-0.1405, 0.044), (-0.1405, 0.034)], (s * 0.065, 0.185, 0), "z", "cb_foil", 26)
            tb("RobotEar", (s * 0.16, 0.15, 0), (s * 0.185, 0.15, 0), 0.032, "cb_foil", 22)
        rb("RobotMouth", -0.085, 0.085, 0.055, 0.105, -0.1465, -0.14, 0.003, "cb_ink")
        for k in range(5):
            rb("RobotTooth", -0.074 + k * 0.032, -0.054 + k * 0.032, 0.062, 0.098, -0.153, -0.1465, 0.002, "cb_foil")
        tb("RobotAntenna", (0.05, 0.272, 0.0), (0.075, 0.4, 0.01), 0.004, "cb_foil", 10)
        revolve("RobotBall", [(-0.02, 0.0), (-0.014, 0.014), (0.0, 0.02), (0.014, 0.014), (0.02, 0.0)], (0.077, 0.412, 0.011), "y", "cb_red", 18)
    # --- a sheet gone soggy under it all
    with sub((0.08, 0.0, 0.66), yaw=-25):
        cb_sheet("Sheet", -0.2, 0.2, -0.17, 0.17, 0.013, 0.007, "cb", 4, 0.005, "cb_damp")
    for (x, z, h, k) in ((-0.93, 0.25, 0.26, 1), (0.93, 0.36, 0.24, 2), (0.2, -0.42, 0.2, 3)):
        weeds((x, 0.0, z), 6, h, 7600 + k)
    col_parts([box_pts(-0.87, 0.17, 0.0, 0.23, -0.38, 0.38), box_pts(0.3, 0.96, 0.0, 0.5, -0.3, 0.36), box_pts(0.3, 0.8, 0.0, 0.27, 0.42, 0.82)])
