# selfie_statue: the figure is the one keter approved (selfie_py, untouched); this is its plinth. A
# molded stone pedestal with round columns at the corners, 1.76 m, gone to cracks, moss and rain
# streaks. The plaque counts his likes. Somebody still brings him things: candles burnt to stubs,
# dead phones, flowers in cans, a portrait. Nothing on it glows. The old collision.
COLORS.update(roles({"sp_stone": "stone", "sp_dk": "stone_dk", "sp_pale": "concrete", "sp_bronze": "bronze", "sp_hi": "brass", "sp_pat": "patina", "sp_ink": "black", "sp_paper": "paper", "sp_red": "red_dk", "sp_wax": "wall_cream",
                     "sp_wax2": "maroon", "sp_wax3": "navy", "sp_glass": "glass_paint", "sp_case": "pink", "sp_case2": "teal", "sp_can": "steel_dk", "sp_frame": "wood_dk", "sp_lime": "white", "sp_yel": "amber", "sp_crack": "iron"}))


def sp_ring(y, r, q=0.0):
    """The pedestal's outline at height y: a square r half wide, its corners rounded by q."""
    return [(x, y, z) for (x, z) in rrect(-r, r, -r, r, max(0.004, q), 5)]


def sp_wear(o, seed, low=0.3):
    run = lambda p: N3((p.x * 6, p.y * 0.9, p.z * 6), 1.0, seed)
    paint_rules(o, [("sp_dk", lambda p, n: run(p) + 0.35 * N3(p, 7, 2) - 0.2 - 0.25 * max(0.0, n.y), ["sp_stone"]),
                    ("moss", lambda p, n: 0.8 * N3(p, 4, seed + 4) + 0.3 * N3(p, 11, 1) - 0.62 + 0.16 * max(0.0, n.y) + 0.42 * max(0.0, 1 - p.y / max(low, 0.01)), ["sp_stone", "sp_dk"])])


def sp_plinth():
    prof = [(0.0, 0.695, 0.03), (0.15, 0.695, 0.03), (0.18, 0.688, 0.035), (0.197, 0.668, 0.04), (0.2, 0.64, 0.04)]
    o = loft_rings("Step", [sp_ring(*p) for p in prof], "sp_stone", sharp=35)
    densify(o, 0.07)
    for v in o.data.vertices:         # a corner broken off the step, chips along its nose
        p = b2g(v.co)
        e = (p.x - 0.695) + (-p.z - 0.695)
        if p.y > 0.06 and e > -0.2:
            k = (e + 0.2) / 2
            v.co = V3(Vector((p.x - k, p.y - 0.02 * k, p.z + k)))
        elif p.y > 0.14 and max(abs(p.x), abs(p.z)) > 0.66 and N3(p, 6, 4) > 0.34:
            v.co = V3(Vector((p.x * 0.965, p.y - 0.016, p.z * 0.965)))
    sp_wear(o, 3)
    # base molding: torus, scotia, torus; then the die; then the cornice under its cap
    base = [(0.19, 0.5, 0.03), (0.2, 0.52, 0.04), (0.225, 0.533, 0.05), (0.25, 0.533, 0.05), (0.275, 0.52, 0.045), (0.285, 0.5, 0.04), (0.3, 0.478, 0.035), (0.325, 0.463, 0.03), (0.35, 0.465, 0.03), (0.36, 0.478, 0.03), (0.375, 0.482, 0.035), (0.392, 0.476, 0.03), (0.4, 0.455, 0.02), (0.41, 0.44, 0.01), (0.43, 0.43, 0.006), (1.49, 0.43, 0.006)]
    o = loft_rings("Die", [sp_ring(*p) for p in base], "sp_stone", sharp=35)
    densify(o, 0.09)
    sp_wear(o, 9, 0.5)
    top = [(1.47, 0.425, 0.006), (1.49, 0.445, 0.01), (1.505, 0.452, 0.015), (1.52, 0.455, 0.02), (1.535, 0.472, 0.02), (1.555, 0.5, 0.02), (1.572, 0.515, 0.02), (1.58, 0.53, 0.02), (1.6, 0.535, 0.025), (1.65, 0.535, 0.025), (1.672, 0.528, 0.025), (1.685, 0.51, 0.025), (1.69, 0.47, 0.03), (1.693, 0.45, 0.03), (1.74, 0.45, 0.03), (1.755, 0.443, 0.03), (1.76, 0.425, 0.03)]
    o = loft_rings("Cornice", [sp_ring(*p) for p in top], "sp_stone", sharp=35)
    densify(o, 0.07)
    for v in o.data.vertices:
        p = b2g(v.co)
        if 1.56 < p.y < 1.69 and N3(p, 5, 8) > 0.36 and max(abs(p.x), abs(p.z)) > 0.5:
            v.co = V3(Vector((p.x * 0.955, p.y, p.z * 0.955)))
    sp_wear(o, 14, 0.0)
    for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        c = (sx * 0.405, 0, sz * 0.405)
        o = revolve("Column", [(0.405, 0.0), (0.405, 0.074), (0.425, 0.08), (0.445, 0.076), (0.455, 0.066), (0.47, 0.064), (0.49, 0.058), (0.95, 0.0555), (1.36, 0.051), (1.37, 0.06), (1.385, 0.063), (1.4, 0.058), (1.41, 0.052), (1.43, 0.056), (1.455, 0.07), (1.475, 0.076), (1.5, 0.076), (1.5, 0.0)], c, "y", "sp_stone", 26)
        sp_wear(o, 20 + sx + 2 * sz, 0.55)
    # --- panels: the plaque in front, a carved wreath on each side, a panel at the back with a message -------------------
    for k, yaw in enumerate((0, 90, 180, 270)):
        with sub((0, 0, 0), yaw=yaw):
            frame_ring("Panel", rrect(-0.305, 0.305, 0.52, 1.35, 0.03, 4), lambda u, v, w: (-u, v, -0.43 - w), -0.004, 0.016, 0.035, "sp_pale")
            if k in (1, 3):
                for q in range(26):
                    a = 2 * math.pi * q / 26
                    r = 0.185 + 0.012 * (q % 2)
                    with sub((r * math.sin(a), 0.95 + r * math.cos(a), -0.436), roll=-math.degrees(a) + (65 if a < math.pi else 115) + (14 if q % 2 else -14)):
                        revolve("Laurel", [(-1.0, 0.0), (-0.7, 0.5), (-0.1, 1.0), (0.4, 0.75), (1.0, 0.0)], (0, 0, 0), "y", "sp_pale", 8, deform=lambda p, i=0, j=0: (p[0] * 0.021, p[1] * 0.052, p[2] * 0.017))
                with sub((0, 0.75, -0.436)):
                    for s in (-1, 1):
                        sweep_tube("Ribbon", smooth_path([(0, 0.01, 0), (s * 0.05, 0.035, -0.006), (s * 0.085, 0.01, -0.004), (s * 0.05, -0.015, -0.006), (0, 0.0, 0), (s * 0.04, -0.06, -0.004), (s * 0.1, -0.12, 0.0)], 4), 0.011, "sp_pale", 10)
                text_mesh("Initial", "#1", 0.15, lambda u, v, w: (-u, 0.95 + v, -0.43 - w), 0.012, "sp_pale", bold=0.03, res=5)
    out = rrect(-0.25, 0.25, 0.72, 1.24, 0.02, 4)
    o = slab("Plaque", out, lambda u, v, w: (-u, v, -0.43 - w), -0.004, 0.02, "sp_bronze")
    densify(o, 0.04)
    paint_rules(o, [("sp_pat", lambda p, n: N3((p.x * 9, p.y * 2.2, 0), 1.0, 5) + 0.4 * N3(p, 14, 2) - 0.2 + 0.4 * max(0.0, (0.84 - p.y) / 0.12), ["sp_bronze"])])
    frame_ring("PlaqueRim", rrect(-0.2575, 0.2575, 0.7125, 1.2475, 0.026, 4), lambda u, v, w: (-u, v, -0.45 - w), -0.004, 0.0075, 0.016, "sp_hi")
    T = lambda s, size, y, res=3: text_mesh("PlaqueText", s, size, lambda u, v, w: (-u, y + v, -0.45 - w), 0.0065, "sp_hi", bold=0.02, res=res)
    T("@nico_notsmart", 0.058, 1.15, 5)
    T("HE WAS HERE", 0.042, 1.045)
    T("(AND HERE, AND HERE)", 0.027, 0.985)
    T("14 LIKES", 0.06, 0.87, 4)
    for (x, y) in ((-0.225, 0.745), (0.225, 0.745), (0.225, 1.215)):
        revolve("PlaqueStud", [(0.44, 0.0), (0.44, 0.011), (0.4545, 0.011), (0.46, 0.006), (0.461, 0.0)], (x, y, 0), "z", "sp_hi", 14, deform=lambda p, i=0, k=0: (p[0], p[1], -p[2]))
    with sub((0.02, 0.79, -0.4505), roll=8):         # a heart, thumbed on in lipstick
        h = [(0.016 * 1.3 * math.sin(t) ** 3 * 1.6, (0.013 * math.cos(t) - 0.005 * math.cos(2 * t) - 0.002 * math.cos(3 * t) - 0.001 * math.cos(4 * t)) * 2.0) for t in [2 * math.pi * i / 36 for i in range(36)]]
        ar = sum(h[i][0] * h[(i + 1) % 36][1] - h[(i + 1) % 36][0] * h[i][1] for i in range(36))
        slab("Heart", h if ar > 0 else h[::-1], lambda u, v, w: (u, v, -w), -0.002, 0.0065, "sp_red")
    noback(text_mesh("BackTag", "NICE", 0.17, lambda u, v, w: (u, 1.06 + v, 0.43 + w), 0.0065, "sp_red", bold=0.02, res=4), (0, 0, -1))
    noback(text_mesh("BackTag", "BUTT", 0.17, lambda u, v, w: (u, 0.82 + v, 0.43 + w), 0.0065, "sp_red", bold=0.02, res=4), (0, 0, -1))


def sp_candle(x, z, r, h, mk, y=0.2, lean=0):
    with sub((x, y, z), roll=lean):
        n = 22
        def put(p, i=0, k=0):
            a = math.atan2(p[2], p[0])
            f = 1 + (0.16 * N3((math.cos(a) * 2, p[1] * 9, math.sin(a) * 2), 1.0, x * 9) if p[1] < h * 0.9 else 0)
            return (p[0] * f, p[1], p[2] * f)
        revolve("Candle", [(-0.004, 0.0), (-0.004, r * 1.7), (0.004, r * 1.65), (0.012, r * 1.15), (0.03, r), (h * 0.8, r), (h * 0.97, r * 1.02), (h, r * 0.9), (h * 0.96, r * 0.7), (h * 0.9, 0.0)], (0, 0, 0), "y", mk, n, deform=put)
        sweep_tube("Wick", [(0, h * 0.88, 0), (0.001, h * 0.97, 0), (0.004, h + 0.008, 0.002)], 0.0022, "sp_ink", 6)


def sp_phone(c, yaw, pitch, mk, dead=1):
    """A phone leaning on its edge, its screen toward the viewer's side (-z), cracked."""
    with sub(c, yaw=yaw, pitch=pitch):
        slab("Phone", rrect(-0.037, 0.037, 0.0, 0.15, 0.011, 5), lambda u, v, w: (-u, v, -w), -0.0055, 0.0055, mk)
        slab("PhoneGlass", rrect(-0.0302, 0.0302, 0.0068, 0.1432, 0.007, 4), lambda u, v, w: (-u, v, -w), 0.001, 0.0125, "sp_ink")
        for k in range(5):
            a = 0.5 + k * 1.15
            p, q = (0.01, 0.1), (0.01 + 0.06 * math.cos(a), 0.1 + 0.06 * math.sin(a))
            q = (max(-0.028, min(0.028, q[0])), max(0.012, min(0.138, q[1])))
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            n = ((q[1] - p[1]) / L * 0.0011, -(q[0] - p[0]) / L * 0.0011)
            P_ = [(p[0] - n[0], p[1] - n[1]), (q[0], q[1]), (p[0] + n[0], p[1] + n[1])]
            slab("PhoneCrack", P_ if n[0] * (q[1] - p[1]) - n[1] * (q[0] - p[0]) > 0 else P_[::-1], lambda u, v, w: (-u, v, -w), 0.008, 0.0182, "sp_pale")


def selfie_statue():
    at()
    sp_plinth()
    y0 = 1.76
    ns = {}
    exec(open(ROOT + "assets/source/street/selfie_py/selfie_statue.py", encoding="utf-8").read(), ns)
    fig, foot = ns["build_figure"](ROOT, STYLE["SWATCH"], S["coll"])
    # his front (Blender -Y) to the prop's front (Godot -Z, Blender +Y), soles bedded in the cap,
    # the feet's middle over the plinth's
    low = [v.co for v in fig.data.vertices if v.co.z < foot + 0.05]
    mid = [(min(p[i] for p in low) + max(p[i] for p in low)) / 2 for i in (0, 1)]
    fig.data.transform(Matrix.Translation((0.0, 0.0, y0 - 0.004)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(1.1, 4) @ Matrix.Translation((-mid[0], -mid[1], -foot)))
    READY.append(fig)
    for (x, z, r_) in ((-0.31, 0.31, 0.04), (0.34, 0.3, 0.03), (0.3, -0.36, 0.026)):
        blot("Lime", (x, y0, z), r_, r_ * 0.8, x * 9, "sp_lime", 0.0085, 0.5, 18)
    # --- what people left him
    for (x, z, r, h, mk) in ((-0.5, -0.61, 0.024, 0.1, "sp_wax"), (-0.425, -0.625, 0.019, 0.05, "sp_wax2"), (-0.57, -0.585, 0.017, 0.07, "sp_wax"), (0.5, -0.6, 0.022, 0.055, "sp_wax3"), (0.02, -0.62, 0.02, 0.075, "sp_wax"), (-0.615, 0.1, 0.02, 0.08, "sp_wax2")):
        sp_candle(x, z, r, h, mk)
    sp_phone((-0.23, 0.201, -0.6), -14, 24, "sp_case")
    sp_phone((0.185, 0.201, -0.605), 11, 22, "sp_case2")
    sp_phone((0.3, 0.2, -0.6), 4, 24, "sp_lime")
    with sub((0.4, 0.2, -0.545), yaw=8, pitch=0):          # flowers in a can, long dry
        hoop("Can", [(-0.003, 0.0), (-0.003, 0.034), (0.004, 0.036), (0.01, 0.034), (0.096, 0.034), (0.102, 0.0365), (0.106, 0.034), (0.102, 0.031), (0.02, 0.031), (0.018, 0.0)], (0, 0, 0), "y", "sp_can", 26)
        hoop("CanLabel", [(0.022, 0.0372), (0.022, 0.0412), (0.084, 0.0412), (0.084, 0.0372)], (0, 0, 0), "y", "sp_red", 26)
        for k in range(5):
            a = k * 1.256 + 0.3
            tip = (0.05 * math.cos(a), 0.2 + 0.02 * (k % 3), 0.05 * math.sin(a))
            droop = (0.085 * math.cos(a), 0.185 + 0.02 * (k % 3), 0.085 * math.sin(a))
            sweep_tube("DryStem", smooth_path([(0.008 * math.cos(a), 0.015, 0.008 * math.sin(a)), (0.025 * math.cos(a), 0.11, 0.025 * math.sin(a)), tip, droop], 3), 0.003, "moss", 6)
            revolve("DryFlower", [(-0.02, 0.0), (-0.012, 0.016), (0.0, 0.02), (0.012, 0.013), (0.016, 0.0)], droop, "y", ("sp_wax2", "sp_yel", "sp_wax2", "rust", "sp_yel")[k], 12)
    with sub((0.59, 0.2, 0.18), yaw=96, pitch=16):
        # his portrait
        frame_ring("Portrait", rrect(-0.09, 0.09, 0.0, 0.24, 0.004, 2), lambda u, v, w: (-u, v, -w), -0.01, 0.012, 0.02, "sp_frame")
        slab("PortraitPic", rrect(-0.075, 0.075, 0.015, 0.225, 0.002, 2), lambda u, v, w: (-u, v, -w), -0.004, 0.002, "sp_case2")
        E_ = lambda cx, cy, rx, ry, m=26: [(cx + rx * math.cos(2 * math.pi * i / m), cy + ry * math.sin(2 * math.pi * i / m)) for i in range(m)]
        slab("PortraitPic", E_(0, 0.135, 0.035, 0.045), lambda u, v, w: (-u, v, -w), 0.0018, 0.0155, "wood_lt")
        slab("PortraitPic", [(-0.06, 0.0206), (0.06, 0.0206), (0.052, 0.07), (0.02, 0.087), (-0.02, 0.087), (-0.052, 0.07)], lambda u, v, w: (-u, v, -w), 0.0078, 0.0088, "sp_lime")
        slab("PortraitPic", [(-0.042, 0.145), (0.055, 0.14), (0.04, 0.155), (0.03, 0.185), (0, 0.195), (-0.03, 0.185)], lambda u, v, w: (-u, v, -w), 0.0105, 0.022, "sp_red")
    for (x, z, h, n) in ((0.72, 0.3, 0.22, 7), (-0.3, 0.72, 0.2, 7), (-0.715, -0.3, 0.16, 6), (0.62, -0.69, 0.24, 8)):
        weeds((x, 0.0, z), n, h, 691 + int(x * 10))
    weeds((-0.55, 0.197, 0.52), 5, 0.11, 694)
    col_parts([box_pts(-0.7, 0.7, 0.0, 0.2, -0.7, 0.7), box_pts(-0.47, 0.47, 0.2, 1.76, -0.47, 0.47),
               box_pts(-0.42, 0.42, 1.76, 1.8, -0.42, 0.42) + [(0.0, y0 + 2.1, 0.0)]])
