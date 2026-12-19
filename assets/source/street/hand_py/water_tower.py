# water_tower: the town's water tower (rim landmark, 22 m), leaning 7 degrees because one footing gave up.
# A fat round-bottomed tank of riveted plates with a faded band, lettered for both towns that claim it, a
# catwalk with a stretch of rail gone, four braced legs on turnbuckled rods, a riser, a caged ladder, and a
# hole low in the tank that somebody has fixed with a bath plug. Seen from far below: chunky, readable.
# The map side is -z.
COLORS.update(roles({"wt_leg": "gunmetal", "wt_tank": "wall_sage", "wt_tank2": "stone_dk", "wt_band": "red_dk", "wt_wh": "paper", "wt_bowl": "steel_dk", "wt_roof": "red_dk", "wt_con": "concrete_dk", "wt_con2": "stone", "wt_st": "steel", "wt_deck": "steel_dk", "wt_moss": "moss", "wt_in": "black", "wt_wood": "wood", "wt_wood2": "wood_dk", "wt_tag": "purple", "wt_tag2": "orange", "wt_duck": "amber", "wt_beak": "orange", "wt_pink": "pink", "wt_stain": "leaf"}))
WT_R = 3.75
WT_LEGS = [(-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)]


def wt_lean():
    at((0.0, 0.0, 0.0), roll=-7.0, pitch=2.0)


def wt_on(a0, y0, r=WT_R):
    """Places (u, v, w) on the tank's round side: u along it (to the reader's right), v up, w out."""
    def f(u, v, w):
        a = math.radians(a0) + u / r
        return ((r + w) * math.cos(a), y0 + v, (r + w) * math.sin(a))
    return f


def wt_leg(p, y):
    """The leg's center at height y (they lean in towards the tank)."""
    f = 1.0 - 0.38 * (y - 0.3) / 12.9
    return (p[0] * f, y, p[1] * f)


def wt_text(s, size, a, y, mk, bold=0.03, d=0.035, roll=0.0):
    f = wt_on(a, y, WT_R)
    c, q = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    # reading from outside, the angle runs the other way than the letters do
    return text_on("Lettering", s, size, lambda u, v, w: f(-(u * c - v * q), u * q + v * c, w + 0.004), d, mk, bold, L=0.22)


def wt_rod(a, b, r, mk="wt_leg", slack=0.0):
    """A bracing rod with a turnbuckle at its middle."""
    a, b = Vector(a), Vector(b)
    if slack:
        sweep_tube("Rod", smooth_path([tuple(a), tuple((a + b) / 2 - Vector((0, slack, 0))), tuple(b)], 8), r, mk, 8)
        return
    tb("Rod", tuple(a), tuple(b), r, mk, 8)
    m, d = a.lerp(b, 0.36), (b - a).normalized()
    n = d.cross(Vector((0, 1, 0))).normalized()
    for s in (-1, 1):
        tb("Turnbuckle", tuple(m - d * 0.26 + n * s * 0.06), tuple(m + d * 0.26 + n * s * 0.06), 0.028, "rust", 8)
        tb("Turnbuckle", tuple(m + d * s * 0.21), tuple(m + d * s * 0.31), 0.085, "rust", 12)


def water_tower():
    # --- footings -------------------------------------------------------------------------------------------------------
    at()
    for i, (x, z) in enumerate(WT_LEGS):
        heaved = i == 2
        with sub((x, -0.02 if heaved else 0.0, z), yaw=7 if heaved else 0, pitch=5 if heaved else 0, roll=-6 if heaved else 0):
            o = loft_rings("Footing", [[(a * f, y, b * f) for (a, b) in dense_rrect(-0.8, 0.8, -0.8, 0.8, 0.1, 4, 5, 5)] for (f, y) in ((1.0, -0.12 if heaved else 0.0), (1.0, 0.2), (1.0, 0.42), (0.97, 0.47), (0.72, 0.5), (0.7, 0.52), (0.68, 0.68), (0.64, 0.7))], "wt_con", sharp=40)
            for v in o.data.vertices:
                q = v.co
                q.x += 0.02 * N3((q.x * 3, q.y * 3, q.z * 3), 1.0, i)
            paint_rules(o, [("wt_con2", lambda p, n: N3(p, 1.6, 5 + i) - 0.12, ["wt_con"]), ("wt_moss", lambda p, n: 0.2 + 0.25 * N3(p, 2.2, 3 + i) - p.y, ["wt_con", "wt_con2"])])
    shards = random.Random(77)
    for k in range(9):                       # what the heaved one threw up
        a = 0.3 + k * 0.42
        with sub((3.4 + (1.05 + 0.35 * shards.random()) * math.cos(a), 0.0, 3.4 + (1.05 + 0.35 * shards.random()) * math.sin(a)), yaw=shards.uniform(0, 90), roll=shards.uniform(-9, 9)):
            s = shards.uniform(0.14, 0.34)
            rb("Rubble", -s, s, -0.06, s * 0.8, -s * 0.7, s * 0.7, 0.05, "wt_con" if k % 3 else "wt_con2")
    # --- legs: riveted box columns with girts and tension rods --------------------------------------------------------------
    wt_lean()
    for i, p in enumerate(WT_LEGS):
        a, b = Vector(wt_leg(p, 0.42)), Vector(wt_leg(p, 13.3))
        yaw = math.atan2(p[1], p[0])
        o = beam("Leg", tuple(a), tuple(b), i_poly(0.4, 0.4, 0.075), (math.cos(yaw), 0, math.sin(yaw)), "wt_leg", rust_=(20 + i, 0.16), L=0.42)
        with sub(tuple(a), yaw=-math.degrees(yaw)):
            rb("BasePlate", -0.36, 0.36, 0.0 - 0.02, 0.07, -0.36, 0.36, 0.015, "wt_deck")
        for y in (4.6, 9.0):                # gusset plates where the girts land
            c = Vector(wt_leg(p, y))
            for (dx, dz) in ((-math.copysign(1, p[0]), 0), (0, -math.copysign(1, p[1]))):
                d, n = Vector((dx, 0, dz)), Vector((dz, 0, dx))
                slab("Gusset", [(-0.16, -0.36), (0.42, -0.2), (0.42, 0.2), (-0.16, 0.36)], lambda u, v, w, c=c, d=d, n=n: tuple(c + d * u + Vector((0, v, 0)) + n * w), -0.165, 0.165, "wt_leg")
                for (u, v) in ((0.1, 0.2), (0.1, -0.2), (0.33, 0.1), (0.33, -0.1)):
                    for s in (-1, 1):
                        ball3("GussetRivet", tuple(c + d * u + Vector((0, v, 0)) + n * s * 0.167), 0.036, "rust" if (u > 0.2) else "wt_st", 10, 0.75, rings=3)
    for y in (4.6, 9.0):
        for k in range(4):
            a, b = wt_leg(WT_LEGS[k], y + 0.02 * (k % 2)), wt_leg(WT_LEGS[(k + 1) % 4], y + 0.02 * (k % 2))
            beam("Girt", a, b, i_poly(0.19, 0.24, 0.045), (0, 1, 0), "wt_leg", rust_=(40 + k + y, 0.14), L=0.8)
    lv = [0.75, 4.6, 9.0, 12.7]
    for j in range(3):
        for k in range(4):
            a, b = WT_LEGS[k], WT_LEGS[(k + 1) % 4]
            e0, e1 = (0.1, -0.3) if j == 0 else (0.25, -0.25 if j < 2 else -0.1)
            n = (Vector((a[0] + b[0], 0, a[1] + b[1]))).normalized() * 0.055
            for (q0, q1, s) in ((a, b, 1), (b, a, -1)):
                if s < 0 and (j + k) % 5 == 2:
                    q = Vector(wt_leg(q1, lv[j + 1] + e1)) + n * s       # this one snapped: it hangs
                    sweep_tube("RodSnapped", smooth_path([tuple(q), tuple(q + Vector((-q.x * 0.06, -0.9, -q.z * 0.06))), tuple(q + Vector((-q.x * 0.03, -2.1, -q.z * 0.1)))], 6), 0.042, "rust", 8)
                    continue
                wt_rod(tuple(Vector(wt_leg(q0, lv[j] + e0)) + n * s), tuple(Vector(wt_leg(q1, lv[j + 1] + e1)) + n * s), 0.042)
    # --- the riser and its valve -----------------------------------------------------------------------------------------------
    o = revolve("Riser", [(-0.25, 0.0), (-0.25, 0.55), (3.0, 0.55), (6.0, 0.55), (9.0, 0.55), (12.0, 0.6), (12.35, 0.9), (12.35, 0.0)], (0, 0, 0), "y", "wt_tank", 32, sharp=40)
    rust_on(o, "wt_tank", 61, 0.18, k=0.9, L=0.4)
    for y in (0.35, 3.05, 5.95, 8.95):
        revolve("RiserFlange", [(y, 0.5), (y, 0.7), (y + 0.02, 0.72), (y + 0.2, 0.72), (y + 0.22, 0.7), (y + 0.22, 0.5)], (0, 0, 0), "y", "wt_leg", 32, sharp=40)
        for k in range(10):
            a = 2 * math.pi * k / 10
            tb("FlangeBolt", (0.635 * math.cos(a), y - 0.045, 0.635 * math.sin(a)), (0.635 * math.cos(a), y + 0.265, 0.635 * math.sin(a)), 0.04, "rust", 6)
    tb("ValveStem", (0, 1.7, -0.5), (0, 1.7, -0.95), 0.07, "wt_leg", 12)
    tb("ValveBody", (0, 1.7, -0.5), (0, 1.7, -0.72), 0.17, "wt_leg", 16)
    sweep_tube("ValveWheel", [(0.34 * math.cos(a), 1.7 + 0.34 * math.sin(a), -0.9) for a in [2 * math.pi * i / 32 for i in range(32)]], 0.04, "wt_band", 10, closed=True)
    for k in range(5):
        a = 2 * math.pi * k / 5
        tb("ValveSpoke", (0, 1.7, -0.9), (0.34 * math.cos(a), 1.7 + 0.34 * math.sin(a), -0.9), 0.028, "wt_band", 8)
    # --- the tank: bowl, riveted shell, roof -----------------------------------------------------------------------------------------
    bowl = [(11.58, 0.0)] + [(13.95 - 2.37 * math.sin(a), WT_R * math.cos(a) ** 0.9) for a in [math.radians(84 - 84 * i / 11) for i in range(12)]]
    o = revolve("TankBowl", bowl, (0, 0, 0), "y", "wt_bowl", 88, sharp=40)
    densify(o, 0.45)
    paint_rules(o, [("stain", lambda p, n: N3(p, 0.8, 5) + 0.3 * N3(p, 2.4, 2) - 0.12, ["wt_bowl"]), ("rust", lambda p, n: N3(p, 0.8, 5) + 0.3 * N3(p, 2.4, 2) - 0.2, ["wt_bowl", "stain"])])
    o = revolve("TankShell", [(13.9, WT_R - 0.06), (13.95, WT_R), (15.2, WT_R), (16.9, WT_R), (18.25, WT_R), (18.28, WT_R - 0.06)], (0, 0, 0), "y", "wt_tank", 88, sharp=40)
    densify(o, 0.26)
    band = lambda p, n: 0.82 - abs(p.y - 16.05 + 0.02 * N3(p, 3, 8))
    run = lambda p: N3((math.atan2(p.z, p.x) * 5.2, p.y * 0.22, 3), 1.0, 7)
    wear = lambda p, n: N3(p, 0.75, 21) + 0.35 * N3(p, 2.6, 4) + 0.22 * max(0.0, run(p)) - 0.36 + 0.3 * max(0.0, 1 - (p.y - 13.9) / 0.7) + 0.2 * max(0.0, 1 - (18.3 - p.y) / 0.6)
    fine(o, lambda p: band(p, None), L=0.13, reach=0.05)
    paint_rules(o, [("wt_band", band, ["wt_tank"]), ("wt_tank2", lambda p, n: 0.25 * N3(p, 1.1, 14) + 0.3 * run(p) - 0.14, ["wt_tank"]),
                    ("stain", lambda p, n: wear(p, n) + 0.07, ["wt_tank", "wt_tank2", "wt_band"]), ("rust", wear, ["wt_tank", "wt_tank2", "wt_band", "stain"])])
    for y in (15.12, 16.98):                 # the lapped plate courses, riveted
        hoop("PlateLap", [(y - 0.07, WT_R - 0.05), (y - 0.07, WT_R + 0.022), (y - 0.055, WT_R + 0.03), (y + 0.055, WT_R + 0.03), (y + 0.07, WT_R + 0.022), (y + 0.07, WT_R - 0.05)], (0, 0, 0), "y", "wt_tank2", 88)
        for k in range(60):
            a = 2 * math.pi * (k + 0.5) / 60
            ball3("Rivet", ((WT_R + 0.03) * math.cos(a), y, (WT_R + 0.03) * math.sin(a)), 0.036, "wt_leg", 7, 0.75, rings=3)
    for (y0, y1, off) in ((13.98, 15.05, 0.0), (17.05, 18.2, 9.0)):
        for k in range(12):
            f = wt_on(off + k * 30 + 4, (y0 + y1) / 2)
            with world():
                o = rb("PlateSeam", -0.06, 0.06, -(y1 - y0) / 2, (y1 - y0) / 2, -0.04, 0.028, 0.008, "wt_tank2")
            lay(o, f, 0.6)
    hoop("BowlBelt", [(13.83, WT_R - 0.12), (13.83, WT_R + 0.09), (13.86, WT_R + 0.11), (13.98, WT_R + 0.11), (14.01, WT_R + 0.09), (14.01, WT_R - 0.12)], (0, 0, 0), "y", "wt_leg", 88)
    o = revolve("TankRoof", [(18.2, 0.0), (18.2, 3.96), (18.22, 4.0), (18.3, 4.02), (18.36, 3.98), (18.56, 3.3), (18.93, 2.3), (19.4, 1.2), (19.85, 0.42), (20.0, 0.3), (20.14, 0.0)], (0, 0, 0), "y", "wt_roof", 88, sharp=40)
    densify(o, 0.42)
    paint_rules(o, [("stain", lambda p, n: N3(p, 0.9, 31) + 0.3 * N3(p, 3, 2) - 0.1, ["wt_roof"]), ("rust", lambda p, n: N3(p, 0.9, 31) + 0.3 * N3(p, 3, 2) - 0.19, ["wt_roof", "stain"])])
    for k in range(16):                      # standing seams
        a = 2 * math.pi * (k + 0.5) / 16
        c, s_ = math.cos(a), math.sin(a)
        sweep_tube("RoofSeam", [(r * c, y + 0.012, r * s_) for (r, y) in ((3.99, 18.33), (3.3, 18.56), (2.3, 18.93), (1.2, 19.4), (0.44, 19.84))], 0.04, "wt_band", 6)
    revolve("VentCap", [(19.82, 0.0), (19.82, 0.34), (20.12, 0.34), (20.14, 0.5), (20.17, 0.5), (20.36, 0.2), (20.42, 0.0)], (0, 0, 0), "y", "wt_leg", 28, sharp=40)
    tb("Mast", (0, 20.3, 0), (0, 21.5, 0), 0.06, "wt_leg", 10, r1=0.04)
    with sub((0, 21.35, 0), yaw=200):        # a rubber duck for a finial: it is a water tower
        o = ball3("Duck", (0, 0.2, 0), 0.24, "wt_duck", 22, 0.8, rings=11)
        for v in o.data.vertices:
            p = b2g(v.co)
        ball3("Duck", (0, 0.47, -0.13), 0.155, "wt_duck", 20, 1.0, rings=10)
        tb("DuckTail", (0, 0.25, 0.16), (0, 0.42, 0.31), 0.085, "wt_duck", 12, r1=0.015)
        ball3("DuckBeak", (0, 0.45, -0.28), 0.07, "wt_beak", 14, 0.45, rings=7)
        for s in (-1, 1):
            ball3("DuckEye", (s * 0.075, 0.52, -0.245), 0.026, "wt_in", 10, 1.0, rings=6)
            o = ball3("DuckWing", (s * 0.2, 0.22, 0.03), 0.12, "wt_duck", 14, 0.7, rings=7)
    # --- lettering: two towns, one tank -----------------------------------------------------------------------------------------------------
    for a in (-62, 118):
        wt_text("SOOTY SHORES", 0.56, a, 16.2, "wt_wh", bold=0.02)
        wt_text("HOME OF THE 1961 TUG OF WAR", 0.23, a, 15.6, "wt_wh", bold=0.015)
    for a in (-150, 30):
        wt_text("POOPVILLE", 0.74, a, 16.05, "wt_tag", bold=0.05, roll=3)
        wt_text("(we won)", 0.46, a + 6, 14.6, "wt_tag2", bold=0.0, roll=-4)
    # --- the leak, and the fix --------------------------------------------------------------------------------------------------------------------
    f = wt_on(-78, 14.55)
    with world():
        o = loft_rings("LeakPatch", [[(x * k, y * k, w) for (x, y) in rrect(-0.42, 0.42, -0.3, 0.3, 0.05, 3)] for (k, w) in ((1.0, -0.03), (1.0, 0.03), (0.97, 0.042))], "wt_st", sharp=35)
    lay(o, f, 0.3)
    for (u, v) in ((-0.34, -0.22), (0.34, -0.22), (0.34, 0.22), (-0.34, 0.22)):
        ball3("LeakBolt", f(u, v, 0.04), 0.042, "rust", 10, 0.8, rings=4)
    tb("LeakPlug", f(0, 0, 0.02), f(0, 0, 0.2), 0.12, "wt_in", 20, r1=0.15)
    sweep_tube("PlugRing", [f(0.07 * math.cos(a), 0.07 * math.sin(a), 0.235 + 0.02 * math.sin(a)) for a in [2 * math.pi * i / 18 for i in range(18)]], 0.016, "wt_st", 8, closed=True)
    with world():                            # algae below it, where it wept for years
        P_ = [(-0.1, 0.0), (0.12, 0.0), (0.2, -0.12), (0.13, -0.28), (0.02, -0.24), (-0.07, -0.3), (-0.18, -0.16)]
        o = loft_rings("LeakStain", [[(x, y - 0.3, w) for (x, y) in P_] for w in (-0.03, 0.02)], "wt_stain", sharp=35)
    lay(o, f, 0.3)
    # --- catwalk ---------------------------------------------------------------------------------------------------------------------------------------------
    D0, D1 = WT_R + 0.1, 4.6
    n = 48
    for k in range(n):                      # planks round the tank, some gone
        if k in (11, 12, 30, 41):
            continue
        a0, a1 = 2 * math.pi * (k + 0.06) / n, 2 * math.pi * (k + 0.94) / n
        dr = 0.04 * math.sin(k * 5.1)
        C = [(D0 * math.cos(a0), D0 * math.sin(a0)), ((D1 + dr) * math.cos(a0), (D1 + dr) * math.sin(a0)), ((D1 + dr) * math.cos(a1), (D1 + dr) * math.sin(a1)), (D0 * math.cos(a1), D0 * math.sin(a1))]
        loft_rings("DeckPlank", [[(x, y, z) for (x, z) in C] for y in (13.79, 13.87 + 0.012 * (k % 3))], "wt_wood" if (k * 7) % 5 else "wt_wood2", sharp=30)
    for r in (D0 + 0.02, 4.5):
        hoop("DeckRing", [(13.62, r - 0.05), (13.62, r + 0.05), (13.795, r + 0.05), (13.795, r - 0.05)], (0, 0, 0), "y", "wt_leg", 72)
    for k in range(16):                     # brackets
        a = 2 * math.pi * (k + 0.5) / 16
        c, s_ = math.cos(a), math.sin(a)
        tb("Bracket", (4.48 * c, 13.66, 4.48 * s_), ((WT_R - 0.22) * c, 12.82, (WT_R - 0.22) * s_), 0.045, "wt_leg", 8)
    R = 4.5
    for k in range(24):
        a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        pt = lambda a, y, rr=R: (rr * math.cos(a), y, rr * math.sin(a))
        bent = k in (17, 18, 20)
        tb("RailPost", pt(a0, 13.7), pt(a0, 14.9, R + (0.3 if bent else 0.0)), 0.042, "wt_leg", 8)
        if k in (17, 18, 19):               # a stretch of rail gone, over the map side
            continue
        for (y, r) in ((14.9, 0.042), (14.4, 0.032)):
            sweep_tube("Rail", [pt(a0 + (a1 - a0) * i / 3, y, R + (0.3 * (1 - i / 3) * (y - 13.7) / 1.2 if bent else 0)) for i in range(4)], r, "wt_leg", 8)
    e = pt(2 * math.pi * 17 / 24, 14.9, R + 0.3)
    sweep_tube("RailHang", smooth_path([e, pt(2 * math.pi * 17.5 / 24, 14.55, R + 0.5), pt(2 * math.pi * 17.9 / 24, 13.2, R + 0.5), pt(2 * math.pi * 17.8 / 24, 12.2, R + 0.4)], 6), 0.042, "rust", 8)
    # somebody lives up there: a washing line, a deck chair, a fishing rod
    a = math.radians(-60)
    with sub((4.17 * math.cos(a), 13.895, 4.17 * math.sin(a)), yaw=-math.degrees(a) - 90):
        for s in (-1, 1):
            tb("ChairLeg", (s * 0.27, 0.0, -0.26), (s * 0.27, 0.98, 0.25), 0.024, "wt_st", 8)
            tb("ChairLeg", (s * 0.235, 0.0, 0.25), (s * 0.235, 0.5, -0.27), 0.024, "wt_st", 8)
        tb("ChairBar", (-0.28, 0.97, 0.245), (0.28, 0.97, 0.245), 0.024, "wt_st", 8)
        tb("ChairBar", (-0.25, 0.49, -0.265), (0.25, 0.49, -0.265), 0.024, "wt_st", 8)
        C_ = smooth_path([(0, 0.965, 0.245), (0, 0.6, 0.17), (0, 0.36, 0.04), (0, 0.38, -0.12), (0, 0.49, -0.265)], 4)
        o = loft_rings("ChairSeat", [[(-0.23, p[1], p[2]), (0.23, p[1], p[2]), (0.23, p[1] - 0.014, p[2] + 0.008), (-0.23, p[1] - 0.014, p[2] + 0.008)] for p in C_], "wt_pink", sharp=50)
    a = math.radians(-73)
    h = Vector(pt(a, 14.93))
    out = Vector((math.cos(a), 0, math.sin(a)))
    R_ = smooth_path([tuple(h - out * 0.5 + Vector((0, -0.2, 0))), tuple(h), tuple(h + out * 1.1 + Vector((0, 0.55, 0))), tuple(h + out * 1.9 + Vector((0, 0.5, 0)))], 5)
    sweep_tube("FishingRod", R_, 0.028, "wt_wood2", 8, r1=0.012)
    tip = Vector(R_[-1])
    down = Vector((-math.sin(math.radians(7)) * 0.0, -1, 0))
    tb("FishingLine", tuple(tip), tuple(tip + down * 3.2), 0.011, "wt_wh", 6)
    with sub(tuple(tip + down * 3.2)):      # he caught a boot
        loft_rings("CaughtBoot", [[(cx + w * math.cos(q), y, w2 * math.sin(q)) for q in [2 * math.pi * i / 16 for i in range(16)]] for (cx, w, w2, y) in ((0.0, 0.1, 0.085, 0.02), (0.0, 0.095, 0.08, -0.16), (0.03, 0.12, 0.08, -0.27), (0.09, 0.19, 0.08, -0.33), (0.1, 0.2, 0.08, -0.4))], "wt_wood2", sharp=60)
        loft_rings("CaughtBoot", [[(0.1 + 0.215 * math.cos(q), y, 0.092 * math.sin(q)) for q in [2 * math.pi * i / 16 for i in range(16)]] for y in (-0.43, -0.385)], "wt_in", sharp=40)
    # --- ladder: up the near left leg, through the deck, up the tank, caged -------------------------------------------------------------------------------------------
    p = WT_LEGS[0]
    A, B_ = Vector(wt_leg(p, 0.8)) + Vector((0, 0, -0.42)), Vector(wt_leg(p, 13.0)) + Vector((0, 0, -0.42))
    B_ = A + (B_ - A) * ((13.8 - A.y) / (B_.y - A.y))
    for s in (-0.27, 0.27):
        tb("LadderRail", tuple(A + Vector((s, 0, 0))), tuple(B_ + Vector((s, 0, 0))), 0.042, "wt_leg", 8)
    for k in range(27):
        if k in (9, 10, 19):
            continue
        q = A.lerp(B_, (k + 0.5) / 27)
        tb("Rung", tuple(q + Vector((-0.27, 0, 0))), tuple(q + Vector((0.27, 0, -0.0))), 0.026, "wt_leg", 8)
    for k in range(7):
        q = A.lerp(B_, (k + 0.4) / 7)
        for s in (-0.27, 0.27):
            tb("LadderTie", tuple(q + Vector((s, 0, 0))), tuple(q + Vector((s * 0.5, 0, 0.3))), 0.026, "wt_leg", 6)
    f = wt_on(-112, 0.0)
    for s in (-0.27, 0.27):
        tb("TankLadder", f(s, 13.86, 0.2), f(s, 18.75, 0.2), 0.038, "wt_leg", 8)
        for y in (14.3, 15.6, 16.6, 17.9):
            tb("TankLadder", f(s, y, 0.2), f(s, y, -0.02), 0.026, "wt_leg", 6)
    for k in range(13):
        tb("TankRung", f(-0.27, 14.1 + k * 0.36, 0.2), f(0.27, 14.1 + k * 0.36, 0.2), 0.024, "wt_leg", 8)
    # --- collision: as it always was --------------------------------------------------------------------------------------------------------------------------------------
    top = lambda q: (q[0] * 0.62, 13.2, q[1] * 0.62)
    col = [P(q) for q in cyl_pts(0.0, 0.0, 4.6, 11.6, 18.3, 10)] + [P((0.0, 20.2, 0.0))]
    legs = [[P((q[0] + dx, 0.3, q[1] + dz)) for dx in (-0.25, 0.25) for dz in (-0.25, 0.25)] + [P((top(q)[0] + dx, 13.2, top(q)[2] + dz)) for dx in (-0.25, 0.25) for dz in (-0.25, 0.25)] for q in WT_LEGS]
    at()
    for (x, z, sd) in ((-4.4, -3.0, 1), (4.5, -2.6, 2), (-2.8, 4.4, 3), (0.8, 0.9, 4), (4.9, 4.6, 5), (-3.4, -4.4, 6), (2.4, -3.7, 7)):
        weeds((x, 0.0, z), 11, 0.55, 4720 + sd, r=0.16)
    col_parts([col] + legs + [box_pts(x - 0.8, x + 0.8, 0.0, 0.7, z - 0.8, z + 0.8) for (x, z) in ((-3.4, -3.4), (3.4, -3.4), (-3.4, 3.4), (3.4, 3.4))])
