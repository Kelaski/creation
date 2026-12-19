# fence_post: a pier of the border wall: the panel's painted plaster, fallen off its big bricks in places, a stepped concrete cap and a
# ball finial, with a blackened old gas lamp bracket and its iron ring. Footprint 0.42 m; inner face -z.
exec(open(ROOT + "assets/source/street/hand_py/fence_panel.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"po_iron": "gunmetal", "po_num": "paper", "po_pl": "navy"}))


def po_block(base, hw, y0, y1, r, mk, seed, moss=None, chip=0.02):
    """A cast block with worn arrises."""
    n = max(1, round((y1 - y0) / 0.1))
    P = dense_rrect(-hw, hw, -hw, hw, r, 3, 4, 4)
    R = [[(x * 0.94, y0, z * 0.94) for (x, z) in P]]
    for i in range(n + 1):
        y = y0 + 0.012 + (y1 - y0 - 0.024) * i / n
        R.append([(x, y, z) for (x, z) in P])
    R.append([(x * (1 - 0.014 / hw), y1, z * (1 - 0.014 / hw)) for (x, z) in P])
    o = loft_rings(base, R, mk, sharp=40)
    for v in o.data.vertices:
        p = b2g(v.co)
        e = max(0.0, min(abs(p.x), abs(p.z)) / hw - 0.8) * 5          # corners only
        c = chip * e * max(0.0, N3((p.x * 5, p.y * 7, p.z * 5 + seed), 1.0, seed))
        v.co = V3((p.x * (1 - c / hw), p.y, p.z * (1 - c / hw)))
    rules = [("fp_con2", lambda p, n_: N3(p, 3, 6 + seed) - 0.1, [mk])]
    if moss is not None:
        rules.append(("fp_moss", lambda p, n_: moss + 0.2 * N3(p, 5, 3 + seed) - p.y, [mk, "fp_con2"]))
    paint_rules(o, rules)
    return o


def fence_post():
    at()
    po_block("PierBase", 0.205, 0.0, 0.62, 0.03, "fp_con", 1, moss=0.12)
    rb("PierCore", -0.15, 0.15, 0.55, 5.97, -0.15, 0.15, 0.0, "fp_mort")

    def gone(x, y, z):       # one field round the whole pier, so a patch runs on round its corner
        return N3((x * 1.6, y * 0.8, z * 1.6), 1.0, 14) + 0.18 * N3((x * 5, y * 4, z * 5), 1.0, 2) - 0.4 - 1.5 * max(0.0, 0.4 - math.hypot(x, y - 1.4) if z < 0 else 0.0)
    h, s = 0.15, 0.183
    n = round((5.955 - 0.62) / h)
    h = (5.955 - 0.62) / n
    for side in (0, 1, 3):              # not the outside, never seen
        hole = fp_side("PierPlaster", (0, 0, 0), 90 * side, -s, s, 0.6, 5.955, s, gone, 20 + side)
        with sub((0, 0, 0), yaw=90 * side):
            w = 0.1675
            for j in range(n):          # courses, pinwheel bonded so the corners are real bricks
                y = 0.62 + j * h
                a = -w if (j + side) % 2 == 0 else -w + 0.02
                m = 0.02 if j % 2 else -0.05
                for (u0, u1, q) in ((a, m, 0), (m, w if (j + side) % 2 == 0 else w - 0.02, 1)):
                    if not any(hole(u, y + h * v) > -0.06 for u in (u0, (u0 + u1) / 2, u1) for v in (-0.2, 0.5, 1.2)):
                        continue
                    t = N3((u0 * 2 + side, y * 0.7, 5), 1.0, 4) + 0.3 * math.sin(j * 7.7 + side * 3 + q)
                    fp_brick("fp_br3" if t > 0.22 else ("fp_br2" if t < -0.34 else "fp_br"), u0 + 0.005, u1 - 0.005, y + 0.006, y + h - 0.006, -w, j * 9 + side * 2 + q, -0.147)
    po_block("PierCap", 0.19, 5.94, 5.99, 0.012, "fp_con", 3, chip=0.0)
    po_block("PierCap", 0.213, 5.985, 6.08, 0.02, "fp_con", 4)
    o = loft_rings("PierTop", [[(x * f, y, z * f) for (x, z) in dense_rrect(-0.2, 0.2, -0.2, 0.2, 0.02, 3, 3, 3)] for (f, y) in ((1.0, 6.07), (0.97, 6.085), (0.5, 6.185), (0.33, 6.215), (0.3, 6.24))], "fp_con", sharp=40)
    paint_rules(o, [("fp_moss", lambda p, n_: N3(p, 6, 3) - 0.02, ["fp_con"])])
    revolve("Finial", [(6.235, 0.0), (6.235, 0.04), (6.25, 0.047), (6.262, 0.036)] + [(6.33 + 0.072 * math.sin(a), 0.072 * math.cos(a)) for a in [math.radians(-62 + 152 * i / 12) for i in range(12)]] + [(6.402, 0.0)], (0, 0, 0), "y", "fp_con2", 28, sharp=50)
    # the tether ring: a plate, a staple and the ring hanging down the face
    noback(rb("RingPlate", -0.058, 0.058, 1.5, 1.64, -0.2, -0.17, 0.006, "po_iron"))
    for (x, y) in ((-0.033, 1.518), (0.033, 1.518), (-0.033, 1.622), (0.033, 1.622)):
        ball3("RingRivet", (x, y, -0.2), 0.008, "rust", 10, 0.7, rings=4)
    sweep_tube("RingStaple", smooth_path([(-0.014, 1.578, -0.195), (-0.012, 1.578, -0.213), (0.012, 1.578, -0.213), (0.014, 1.578, -0.195)], 4), 0.0055, "po_iron", 8)
    sweep_tube("Ring", [(0.052 * math.sin(a), 1.527 + 0.052 * math.cos(a), -0.2095 + 0.0035 * math.cos(a)) for a in [2 * math.pi * i / 28 for i in range(28)]], 0.0062, "rust", 9, closed=True)
    fp_stroke("RustRun", [(0.0, 1.48), (0.008, 1.2), (-0.004, 0.86)], 0.019, -0.1865, "fp_rust", taper=True)
