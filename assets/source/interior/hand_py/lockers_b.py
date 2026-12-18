# lockers_b: the fire station's gear rack, four open bays of red tube and steel mesh: turnout coats
# with silver bands on their hooks, helmets on the shelf, boots with the trousers still around them.
# One bay is cleaned out but for a photo and a dead plant, one mesh wall is torn, one shelf hangs.
# 2.4 x 1.9 x 0.5 m (the old locker bank's box), front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/bed.py", encoding="utf-8").read())      # rubber_boot()
COLORS.update(roles({"lb_r": "red_dk", "lb_w": "steel", "lb_sh": "steel_dk", "lb_coat": "wood", "lb_coat2": "gunmetal", "lb_coat_d": "wood_dk", "lb_band": "amber", "lb_silver": "steel_lt", "lb_blk": "black", "lb_pa": "paper",
                     "lb_hy": "amber", "lb_hr": "red", "lb_hk": "gunmetal", "lb_br": "brass", "lb_tk": "green_dk", "lb_pot": "terracotta" if "terracotta" in COLORS else "brick", "lb_dead": "wood_lt", "lb_cone": "orange", "lb_in": "wall_mustard",
                     "lb_wood": "wood_lt", "lb_st": "steel_lt", "lb_sky": "sky"}))


def lb_helmet(c, yaw, mk, no, pitch=0.0, roll=0.0):
    """A leather-pattern fire helmet: ribbed dome, the brim long at the back, a numbered front shield."""
    with sub(c, yaw=yaw, pitch=pitch, roll=roll):
        dome = [(0.0, 0.118), (0.02, 0.121), (0.06, 0.115), (0.1, 0.094), (0.125, 0.064), (0.139, 0.03), (0.142, 0.0)]
        revolve("Dome", dome, (0, 0.012, 0), "y", mk, 26, deform=lambda p, i, k: (p[0] * 0.88, p[1], p[2] * 1.1), sharp=60)
        rr = []
        for (r, y) in ((0.104, 0.01), (0.118, 0.02), (0.14, 0.014), (0.165, 0.004), (0.17, -0.002), (0.163, -0.003), (0.138, 0.005), (0.104, 0.004)):
            ring = []
            for q in range(34):
                a = 2 * math.pi * q / 34
                back = max(0.0, math.cos(a)) ** 2
                ring.append((r * 0.9 * math.sin(a), y - 0.022 * back * (r > 0.13) + 0.006 * abs(math.sin(a)) * (r > 0.13) + 0.004, (r * 1.08 + (0.065 * back if r > 0.13 else 0.0)) * math.cos(a)))
            rr.append(ring)
        loft_rings("Brim", rr, mk, cap=False, sharp=60)
        for a in range(4):
            t = math.pi * a / 4
            sweep_tube("Rib", [(0.889 * r_ * math.sin(t) * s_, 0.0125 + y_, 1.111 * r_ * math.cos(t) * s_) for (y_, r_, s_) in [(d[0], d[1], 1) for d in dome[1:]] + [(d[0], d[1], -1) for d in dome[1:-1][::-1]]], 0.0045, mk, 6)
        slab("Shield", [(-0.036, 0.03), (0.0, 0.016), (0.036, 0.03), (0.043, 0.1), (0.024, 0.114), (0.0, 0.122), (-0.024, 0.114), (-0.043, 0.1)], lambda u, v, w: (-u, v, -0.139 - w), -0.003, 0.0065, "lb_blk" if mk != "lb_hk" else "lb_r")
        text_mesh("ShieldNo", no, 0.062, lambda u, v, w: (-u, 0.07 + v, -0.1453 - w), 0.0062, "lb_pa", bold=0.04)
        tb("ShieldArm", (0, 0.118, -0.137), (0, 0.139, -0.04), 0.0055, "lb_br", 8)
        ball3("ShieldKnob", (0, 0.124, -0.138), 0.0105, "lb_br", 12)


def lb_coat(cx, mk, seed, name, lean=0.0, hem=0.86, dirt=0.3):
    """A turnout coat on its hook: shoulders, two sleeves hanging, bands of yellow and silver, a name on the tail."""
    z0, top = 0.045, 1.5
    f = lambda y: (top - y) / (top - hem)
    secs = []
    n = 40
    for (y, hx, hz) in ((1.515, 0.052, 0.05), (1.5, 0.075, 0.062), (1.475, 0.125, 0.07), (1.44, 0.168, 0.078), (1.38, 0.182, 0.085), (1.28, 0.172, 0.086), (1.18, 0.172, 0.084), (1.08, 0.178, 0.086), (0.98, 0.185, 0.09), (hem + 0.012, 0.19, 0.095), (hem, 0.188, 0.093), (hem + 0.012, 0.176, 0.081), (hem + 0.12, 0.16, 0.07)):
        ring = []
        fold = 0.011 * max(0.0, (1.42 - y) / 0.55)
        for q in range(n):
            a = 2 * math.pi * q / n
            c_, s_ = math.cos(a), math.sin(a)
            e = 1 + fold / hz * (math.sin(5 * a + seed) + 0.7 * math.sin(9 * a + 2 * seed))
            p = 0.75
            ring.append((cx + lean * f(y) + hx * math.copysign(abs(c_) ** p, c_), y + 0.008 * math.sin(3 * a + seed) * (y < hem + 0.05), z0 + hz * e * math.copysign(abs(s_) ** p, s_)))
        secs.append(ring)
    bands = [("lb_band", 1.005, 0.026), ("lb_band", 1.24, 0.026)]

    def pain(o, rules):
        densify(o, 0.05)
        for (bk, y, h) in bands:
            fine(o, lambda p, y=y, h=h: abs(abs(p.y - y) - h) - 0.002, 0.03, 0.0)
        paint_rules(o, rules + [("lb_silver", lambda p, n: 0.011 - abs(p.y - 1.005), [mk]), ("lb_silver", lambda p, n: 0.011 - abs(p.y - 1.24), [mk]),
                                ("lb_band", lambda p, n: 0.026 - abs(p.y - 1.005), [mk]), ("lb_band", lambda p, n: 0.026 - abs(p.y - 1.24), [mk]),
                                ("lb_coat_d" if mk == "lb_coat" else "lb_blk", lambda p, n: 0.5 * N3(p, 5, seed) + 0.25 * N3(p, 16, seed + 3) - dirt - 0.5 * (p.y - hem), [mk])])
    pain(loft_rings("Coat", secs, mk, sharp=70), [])
    for s in (-1, 1):
        P_ = [(cx + s * 0.135, 1.452, z0), (cx + s * 0.178, 1.41, z0 - 0.005), (cx + s * 0.2, 1.33, z0 - 0.012), (cx + s * 0.207 + lean * 0.4, 1.2, z0 - 0.028), (cx + s * 0.205 + lean * 0.6, 1.06, z0 - 0.05), (cx + s * 0.2 + lean * 0.7, 0.94, z0 - 0.066)]
        P_ = smooth_path(P_, 3)
        rr = []
        for i, p in enumerate(P_):
            t = i / (len(P_) - 1)
            r = 0.05 + 0.012 * math.sin(math.pi * min(1, t * 1.6)) - 0.002 * math.cos(i * 1.7) * 2
            rr.append([(p[0] + r * 0.82 * math.cos(b), p[1] + 0.2 * r * math.cos(b) * s * (1 - t), p[2] + r * 1.1 * math.sin(b) * (1 + 0.06 * math.sin(3 * b + i))) for b in [2 * math.pi * q / 16 for q in range(16)]])
        e = P_[-1]
        for (dy, r) in ((-0.006, 0.043), (0.004, 0.034), (0.05, 0.03)):
            rr.append([(e[0] + r * 0.82 * math.cos(b), e[1] + dy, e[2] + r * 1.1 * math.sin(b)) for b in [2 * math.pi * q / 16 for q in range(16)]])
        pain(loft_rings("Sleeve", rr, mk, sharp=70), [])
    # collar, storm flap with its clasps, the loop on the hook
    sweep_tube("Collar", smooth_path([(cx - 0.072, 1.488, z0 - 0.045), (cx - 0.078, 1.515, z0 + 0.02), (cx, 1.527, z0 + 0.062), (cx + 0.078, 1.515, z0 + 0.02), (cx + 0.072, 1.488, z0 - 0.045)], 4), 0.014, "lb_coat_d" if mk == "lb_coat" else "lb_blk", 8)
    for k in range(4):
        y = 1.36 - 0.115 * k
        with sub((cx + lean * f(y), y, z0 - 0.088 - 0.004 * k)):
            rb("Clasp", -0.032, 0.032, -0.008, 0.008, -0.012, 0.016, 0.002, "lb_st")
            rb("ClaspHook", -0.012, 0.012, -0.011, 0.011, -0.0195, -0.004, 0.002, "lb_blk")
    sweep_tube("Loop", smooth_path([(cx - 0.02, 1.515, z0 + 0.055), (cx - 0.012, 1.548, z0 + 0.06), (cx, 1.556, z0 + 0.06), (cx + 0.012, 1.548, z0 + 0.06), (cx + 0.02, 1.515, z0 + 0.055)], 3), 0.0045, "lb_blk", 6)


def lb_boots(cx, z, yaw, mk):
    """Trousers rolled down over the boots, ready to step into."""
    with sub((cx, 0.1195, z), yaw=yaw):
        for s in (-1, 1):
            rubber_boot((s * 0.075, 0.0, 0.01), 4 * s)
        rr = []
        for (y, hx, hz, w) in ((0.115, 0.15, 0.078, 0.2), (0.11, 0.163, 0.09, 1), (0.14, 0.172, 0.1, 1), (0.18, 0.165, 0.094, 1), (0.2, 0.172, 0.098, 1), (0.235, 0.166, 0.095, 1), (0.262, 0.152, 0.083, 1), (0.258, 0.138, 0.07, 0.6), (0.22, 0.13, 0.062, 0.3)):
            rr.append([(hx * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)) * (1 + 0.035 * w * math.sin(5 * a + y * 30)), y + 0.01 * w * math.sin(3 * a + 1), hz * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)) * (1 + 0.05 * w * math.sin(7 * a + y * 40)) + 0.005) for a in [2 * math.pi * q / 34 for q in range(34)]])
        o = loft_rings("Trousers", rr, mk, sharp=70, cap=True)
        densify(o, 0.04)
        paint_rules(o, [("lb_band", lambda p, n: 0.012 - abs(p.y - (0.1195 + 0.145)), [mk]), ("lb_coat_d" if mk == "lb_coat" else "lb_blk", lambda p, n: N3(p, 7, 4) - 0.34, [mk])])
        for s in (-1, 1):
            sweep_tube("Brace", smooth_path([(s * 0.07, 0.36 - 0.12, 0.05), (s * 0.085, 0.285, 0.02), (s * 0.12, 0.272, -0.05), (s * 0.135, 0.22, -0.098), (s * 0.13, 0.1, -0.112)], 4), 0.0075, "lb_hr", 6)


def lockers_b():
    at()
    W, D = 1.185, 0.235
    red = "lb_r"
    T = 0.015
    r = rng(31)

    def bar(a, b, n="Tube", rad=T, mk=red, lv=0.3):
        o = tb(n, a, b, rad, mk, 9)
        if mk == red:
            rust_on(o, red, int(abs(a[0] * 100) + a[1] * 50 + abs(a[2]) * 30) % 97, lv, stain="wood_dk", L=0.34)
        return o
    xs = [-W, -0.592, 0.0, 0.592, W]
    # --- frame: five tube ladders, rails along top, shelf and floor ----------------------------------------------------------
    for i, x in enumerate(xs):
        for z in (-D, D):
            bar((x, 0.028, z), (x, 1.872, z), "Post")
            revolve("FootCup", [(0.0, 0.0), (0.0, 0.024), (0.006, 0.027), (0.03, 0.022), (0.034, 0.014)], (x, 0, z), "y", "lb_blk", 16)
            ball3("Knuckle", (x, 1.872, z), 0.0215, red, 12, rings=5)
        for y in (0.1, 1.872, 1.6):
            bar((x, y, -D), (x, y, D), "Rung", 0.0115)
    for y in (0.1, 1.872, 1.6):
        for z in (-D, D):
            for a, b in zip(xs[:-1], xs[1:]):
                if y == 1.6 and a == 0.592 and z < 0:
                    continue                                    # that shelf lost its front rail
                bar((a, y, z), (b, y, z), "Rail", 0.0125)
    # --- mesh walls: real crossed wire, one torn and curled ---------------------------------------------------------------------------
    for i, x in enumerate(xs):
        torn = i == 3
        for k in range(1, 8):
            z = -D + 2 * D * k / 8
            lo = 0.1
            if torn and 2 <= k <= 6:
                yb = (0, 0, 0.82, 0.95, 0.98, 0.9, 0.78)[k]
                tb("Wire", (x, yb, z), (x, 1.6, z), 0.0028, "lb_w", 5)
                yt = (0, 0, 0.5, 0.42, 0.4, 0.46, 0.55)[k]
                sweep_tube("Wire", [(x, 0.1, z), (x, yt - 0.1, z), (x + 0.012, yt - 0.04, z - 0.004), (x + 0.05, yt, z - 0.01)], 0.0028, "lb_w", 5)
            else:
                tb("Wire", (x, lo, z), (x, 1.6, z), 0.0028, "lb_w", 5)
        for k in range(1, 19):
            y = 0.1 + 1.5 * k / 19
            if torn and 0.45 < y < 0.93:
                tb("Wire", (x + 0.0045, y, -D), (x + 0.0045, y, -D + 0.07 + 0.03 * math.sin(k * 3)), 0.0028, "lb_w", 5)
                tb("Wire", (x + 0.0045, y, D), (x + 0.0045, y, D - 0.05 - 0.02 * math.sin(k * 2)), 0.0028, "lb_w", 5)
            else:
                tb("Wire", (x + 0.0045, y, -D), (x + 0.0045, y, D), 0.0028, "lb_w", 5)
    for i in range(4):                                          # back sheets, sagging rust
        o = rb("BackSheet", xs[i] + 0.012, xs[i + 1] - 0.012, 0.11, 1.862, D - 0.004, D + 0.006, 0.0, "lb_sh")
        rust_on(o, "lb_sh", 40 + i, 0.34, low=0.5, stain="gunmetal", L=0.16)
    # --- floors and shelves: pressed pans with a lip ------------------------------------------------------------------------------------------
    for i in range(4):
        a, b = xs[i] + 0.004, xs[i + 1] - 0.004
        o = rb("FloorPan", a, b, 0.1, 0.1195, -D + 0.002, D - 0.0045, 0.003, "lb_sh")
        rust_on(o, "lb_sh", 60 + i, 0.2, stain="gunmetal", L=0.16)
        with sub((0, 1.6, D - 0.02)):
            tip = math.tan(math.radians(11)) if i == 3 else 0.0
            rr = []
            for x in (a, a + 0.004, b - 0.004, b):
                rr.append([(x, y - tip * (-z) * (0.35 + 0.65 * (x - a) / (b - a)), z) for (y, z) in ((0.005, 0.014), (0.0195, 0.014), (0.0195, -0.448), (0.005, -0.448))])
            o = obj_from("Shelf", skin(rr, closed=True, cap0=True, cap1=True), ["lb_sh"], sharp=40)
            rust_on(o, "lb_sh", 70 + i, 0.24, stain="gunmetal", L=0.16)
    for i in range(4):                                          # hook strip and double hooks
        cx = (xs[i] + xs[i + 1]) / 2
        rb("HookRail", xs[i] + 0.01, xs[i + 1] - 0.01, 1.515, 1.555, D - 0.022, D - 0.001, 0.003, "lb_wood")
        for dx in ((-0.17, 0.0, 0.17)):
            x = cx + dx
            sweep_tube("Hook", smooth_path([(x, 1.545, D - 0.018), (x, 1.556, D - 0.06), (x, 1.55, D - 0.11 if dx == 0 else D - 0.075), (x, 1.572, D - 0.15 if dx == 0 else D - 0.095)], 4), 0.0048, "lb_br", 8)
            ball3("HookTip", (x, 1.573, D - 0.15 if dx == 0 else D - 0.095), 0.0078, "lb_br", 10)
        if i != 3:                                              # name plates on the front rail
            with sub((cx, 1.6, -D - 0.014), roll=(0, -7, 3, 0)[i]):
                rb("NamePlate", -0.12, 0.12, -0.034, 0.028, -0.0085, 0.004, 0.002, "lb_br" if i != 1 else "lb_pa")
                text_mesh("Name", ("GUS", "ROOKIE", "BIG DOT")[i], 0.04, lambda u, v, w: (-u, -0.003 + v, -0.0083 - w), 0.0062, "lb_blk", bold=0.02)
    # --- bay 1: complete, as Gus left it --------------------------------------------------------------------------------------------------------
    c = [(xs[i] + xs[i + 1]) / 2 for i in range(4)]
    lb_coat(c[0], "lb_coat", 1.0, "GUS")
    lb_helmet((c[0] + 0.03, 1.628, -0.01), 14, "lb_hk", "7")
    lb_boots(c[0] - 0.05, -0.05, 12, "lb_coat")
    # --- bay 2: the rookie never came back: a photo, a dead plant, one glove --------------------------------------------------------------------------
    with sub((c[1], 1.15, D - 0.0105), roll=-6):
        rb("Photo", -0.075, 0.075, -0.06, 0.06, -0.0045, 0.006, 0.0005, "lb_pa")
        rb("PhotoSky", -0.064, 0.064, -0.03, 0.044, -0.0108, -0.001, 0.0, "lb_sky")
        rb("PhotoTruck", -0.045, 0.035, -0.022, 0.01, -0.017, -0.0125, 0.0, "lb_hr")
        rb("PhotoCab", 0.012, 0.035, 0.0085, 0.024, -0.017, -0.0125, 0.0, "lb_hr")
        for x in (-0.028, 0.018):
            tb("PhotoWheel", (x, -0.022, -0.012), (x, -0.022, -0.0235), 0.0095, "lb_blk", 14)
        rb("PhotoTape", -0.022, 0.03, 0.048, 0.072, -0.0175, 0.0, 0.0005, "lb_band")
    revolve("Pot", [(0.0, 0.0), (0.0, 0.05), (0.09, 0.064), (0.092, 0.073), (0.118, 0.075), (0.118, 0.063), (0.1, 0.06), (0.1, 0.0)], (c[1] + 0.12, 0.1195, -0.06), "y", "lb_pot", 26)
    for k in range(7):
        a = k * 0.9 + 0.3
        ex, ez = math.cos(a), math.sin(a)
        h = 0.16 + 0.04 * (k % 3)
        q = smooth_path([(c[1] + 0.12 + 0.01 * ex, 0.215, -0.06 + 0.01 * ez), (c[1] + 0.12 + 0.03 * ex, 0.215 + h, -0.06 + 0.03 * ez), (c[1] + 0.12 + 0.085 * ex, 0.215 + h * 1.05, -0.06 + 0.085 * ez), (c[1] + 0.12 + 0.12 * ex, 0.215 + h * 0.6, -0.06 + 0.115 * ez)], 3)
        sweep_tube("Stalk", q, 0.0035, "lb_dead", 5)
        leaf3("Leaf", q[-1], math.degrees(math.atan2(ex, ez)) , -62, 0.1, 0.03, "lb_dead", droop=0.5)
    # --- bay 3: Dot's, the big one: dark coat, yellow helmet, an axe, air bottle on the floor ----------------------------------------------------------------
    lb_coat(c[2] - 0.01, "lb_coat2", 2.6, "DOT", lean=0.015, hem=0.8)
    lb_helmet((c[2] - 0.04, 1.628, -0.005), -22, "lb_hy", "3")
    lb_boots(c[2] - 0.1, -0.07, -10, "lb_coat2")
    ax = c[2] + 0.215                                           # the axe stands in the corner
    rr = []
    A0, A1 = Vector((ax - 0.0, 0.1195, -0.17)), Vector((ax + 0.02, 0.98, 0.16))
    for (t, w) in ((0.0, 0.02), (0.03, 0.023), (0.1, 0.017), (0.5, 0.0165), (0.8, 0.0175), (1.0, 0.018)):
        q = A0.lerp(A1, t)
        rr.append([(q.x + 0.65 * w * math.cos(b), q.y, q.z + w * math.sin(b)) for b in [2 * math.pi * j / 14 for j in range(14)]])
    o = loft_rings("AxeHelve", rr, "lb_wood", sharp=50)
    with sub((ax + 0.0185, 0.935, 0.142), pitch=-20):
        hd = [(-0.155, -0.075), (-0.163, -0.01), (-0.158, 0.06), (-0.06, 0.03), (0.04, 0.026), (0.07, 0.016), (0.072, -0.016), (0.04, -0.026), (-0.06, -0.03)]
        rr = []
        for (x, k) in ((-0.016, 0.0), (0.0, 1.0), (0.016, 0.0)):
            rr.append([(x * (1.0 if z > -0.1 else 0.15), y, z) for (z, y) in hd])
        o = obj_from("AxeHead", skin([rr[0], rr[2]], closed=True, cap0=True, cap1=True), ["lb_hr"], sharp=30)
        densify(o, 0.03)
        paint_rules(o, [("lb_st", lambda p, n: 0.026 - p.z, ["lb_hr"])])
    tank = (c[2] + 0.17, 0.1195, -0.125)
    revolve("Bottle", [(0.0, 0.0), (0.0, 0.058), (0.012, 0.068), (0.36, 0.068), (0.4, 0.056), (0.425, 0.03), (0.43, 0.018), (0.45, 0.018), (0.45, 0.0)], tank, "y", "lb_hy", 28)
    revolve("BottleBand", [(0.1, 0.066), (0.1, 0.0745), (0.14, 0.0745), (0.14, 0.066)], tank, "y", "lb_blk", 28)
    revolve("BottleBand", [(0.3, 0.066), (0.3, 0.0745), (0.335, 0.0745), (0.335, 0.066)], tank, "y", "lb_blk", 28)
    tb("Valve", (tank[0], 0.58, tank[2] - 0.0), (tank[0], 0.585, tank[2] - 0.055), 0.011, "lb_br", 12)
    revolve("ValveKnob", [(0.0, 0.0), (0.0, 0.02), (0.006, 0.024), (0.02, 0.024), (0.025, 0.018), (0.025, 0.0)], (tank[0], 0.568, tank[2]), "y", "lb_blk", 16)
    # --- bay 4: the dumping ground under the fallen shelf: hose roll, cone, a jacketless hanger ----------------------------------------------------------------------
    hx, hz = c[3] - 0.08, -0.03
    path = []
    for k in range(5 * 28 + 1):                                  # rolled hose standing on edge
        a = 2 * math.pi * k / 28
        path.append((hx + (0.035 + 0.0255 * k / 28) * math.cos(a), 0.1195 + 0.175 + (0.035 + 0.0255 * k / 28) * math.sin(a)))
    rr = []
    for k, (x, y) in enumerate(path):
        x1, y1 = path[min(k + 1, len(path) - 1)]
        x0, y0 = path[max(k - 1, 0)]
        d = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        rr.append([(x + nx * a, y + ny * a, hz + b) for (a, b) in ((-0.0105, -0.034), (0.0, -0.042), (0.0105, -0.034), (0.0105, 0.034), (0.0, 0.042), (-0.0105, 0.034))])
    obj_from("Hose", skin(rr, closed=True, cap0=True, cap1=True), ["lb_pa"], sharp=50)
    e = path[-1]
    tb("HoseBrass", (e[0], e[1] - 0.012, hz), (e[0], e[1] + 0.07, hz), 0.027, "lb_br", 20)
    revolve("HoseRing", [(0.02, 0.026), (0.02, 0.034), (0.045, 0.034), (0.045, 0.026)], (e[0], e[1], hz), "y", "lb_br", 20)
    cone = (c[3] + 0.16, 0.1195, -0.08)
    with sub(cone, yaw=9):
        rb("ConeFoot", -0.1, 0.1, 0.0, 0.022, -0.1, 0.1, 0.005, "lb_blk")
        revolve("Cone", [(0.02, 0.08), (0.03, 0.076), (0.12, 0.058), (0.3, 0.026), (0.315, 0.018), (0.315, 0.012), (0.2, 0.012), (0.2, 0.0)], (0, 0, 0), "y", "lb_cone", 26)
        revolve("ConeBand", [(0.13, 0.05), (0.128, 0.0625), (0.2, 0.0505), (0.2, 0.04)], (0, 0, 0), "y", "lb_pa", 26)
    sweep_tube("Hanger", [(c[3] + 0.17, 1.553, D - 0.07), (c[3] + 0.17, 1.563, D - 0.082), (c[3] + 0.17, 1.55, D - 0.09), (c[3] + 0.17, 1.515, D - 0.083), (c[3] + 0.0, 1.44, D - 0.083), (c[3] + 0.345 - 0.06, 1.43, D - 0.083), (c[3] + 0.172, 1.512, D - 0.079)], 0.0028, "lb_st", 6)
    colbox(0, -1.2, 1.2, 0.0, 1.9, -0.25, 0.25)
