# hydrant_b: the same casting, painted by the town's school years ago as a little fire chief: black
# helmet with a badge, face and mustache, navy coat with gold buttons. The paint is peeling off him.
exec(open(ROOT + "assets/source/street/hand_py/hydrant.py", encoding="utf-8").read(), globals())


def hydrant_b():
    R = 0.107
    ell = lambda u, v, cu, cv, ru, rv: 1 - math.hypot((u - cu) / ru, (v - cv) / rv)

    def barrel(o):
        uv = lambda p: (R * math.atan2(p.x, -p.z), p.y)
        shapes = [lambda p: uv(p)[1] - 0.505 + 0.02 * math.cos(uv(p)[0] * 30)]
        densify(o, 0.045)
        fine(o, lambda p: min(abs(uv(p)[0]) - 0.085, 0.45 - p.y) if abs(uv(p)[0]) < 0.095 and p.y > 0.46 else 1.0, 0.0085, 0.2)
        fine(o, lambda p: p.y - 0.452 - 0.05 * abs(uv(p)[0]), 0.012, 0.01)

        def on(f):
            return lambda p, n: f(*uv(p)) if n.y < 0.7 else -1
        coat = on(lambda u, v: (0.458 - v) * 5)
        belt = on(lambda u, v: 0.012 - abs(v - 0.3015))
        hem = on(lambda u, v: 0.16 + 0.004 - v)
        split = on(lambda u, v: 0.0022 - abs(u) if 0.16 < v < 0.455 else -1)
        stache = on(lambda u, v: 0.0125 * (1 - (abs(u) / 0.05) ** 2) - abs(v - (0.511 - 1.2 * abs(u) ** 1.1 * 0.12 + 14 * max(0.0, abs(u) - 0.03) ** 2)) if abs(u) < 0.05 else -1)
        white = on(lambda u, v: max(ell(u, v, s * 0.029, 0.558, 0.0155, 0.0115) for s in (-1, 1)))
        pupil = on(lambda u, v: max(ell(u, v, s * 0.029 + 0.003, 0.556, 0.0068, 0.0072) for s in (-1, 1)))
        brow = on(lambda u, v: 0.0034 - abs(v - (0.579 - 0.25 * abs(abs(u) - 0.03))) if 0.013 < abs(u) < 0.049 else -1)
        hair = on(lambda u, v: min(abs(u) - 0.078, v - 0.5, 0.11 - abs(u)))
        nose = on(lambda u, v: ell(u, v, 0.0, 0.5365, 0.0085, 0.011))
        peel = lambda p, k: 1.2 * N3(p, 9, 33) + 0.5 * N3(p, 26, 8) - 0.42 + k - 1.2 * max(0.0, 0.07 - math.hypot(uv(p)[0], (p.y - 0.53))) / 0.07 + 0.5 * max(0.0, 1 - (p.y - 0.14) / 0.05)
        cols = ["hyb_body"]
        rules = [("hyb_skin", on(lambda u, v: (v - 0.452) * 5), list(cols))]
        cols.append("hyb_skin")
        for (mk, f) in (("hyb_coat", coat), ("hyb_red", hem), ("hyb_ink", split), ("hyb_gold", belt), ("hyb_ink", hair), ("hyb_red", nose), ("hyb_body", white), ("hyb_eye", pupil), ("hyb_ink", brow), ("hyb_ink", stache),
                        ("hy_old", lambda p, n: peel(p, 0.05)), ("rust", lambda p, n: peel(p, -0.1))):
            rules.append((mk, f, [c for c in cols if c != mk]))
            if mk not in cols:
                cols.append(mk)
        paint_rules(o, rules)

    def bonnet(o):
        densify(o, 0.045)
        bare = lambda p, k: 1.1 * N3(p, 10, 13) + 0.4 * N3(p, 27, 2) - 0.36 + k
        paint_rules(o, [("hy_old", lambda p, n: bare(p, 0.05), ["hyb_cap"]), ("rust", lambda p, n: bare(p, -0.08), ["hyb_cap", "hy_old"])])
    hy_make({"body": "hyb_body", "cap": "hyb_cap", "boot": "hyb_cap", "seed": 5, "paint": barrel, "bonnet": bonnet}, face=True)
    # the pumper cap, still on: his belly, painted like the coat, with a gold rim
    o = revolve("PumperCap", [(-0.143, 0.062), (-0.143, 0.071), (-0.147, 0.076), (-0.162, 0.076), (-0.166, 0.071), (-0.174, 0.065), (-0.178, 0.04), (-0.18, 0.0)], (0, 0.405, 0), "z", "hyb_coat", 64, mods=lambda i, k: 0.004 if k in (2, 3) and i % 8 < 4 else 0.0, sharp=35)
    rust_on(o, "hyb_coat", 71, 0.32, k=12, L=0.05)
    tb("CapNut", (0, 0.405, -0.178), (0, 0.405, -0.2), 0.02, "hyb_gold", 5, r1=0.017)
    # coat buttons, two rows, and the helmet's badge on the front of the dome
    for s in (-1, 1):
        for y in (0.272, 0.235, 0.198):
            a = s * 0.3
            d = Vector((math.sin(a), 0, -math.cos(a)))
            tb("Button", tuple(d * 0.084 + Vector((0, y, 0))), tuple(d * 0.0955 + Vector((0, y, 0))), 0.0085, "hyb_gold", 20, r1=0.0065)
    place = lambda u, v, w: (u, 0.69 + v * 0.93, -0.0925 - w + 0.42 * v + u * u * 4.5)
    crest = [(0.0, -0.034), (0.018, -0.024), (0.026, -0.004), (0.026, 0.02), (0.012, 0.017), (0.0, 0.028), (-0.012, 0.017), (-0.026, 0.02), (-0.026, -0.004), (-0.018, -0.024)]
    plate("Badge", crest, [], place, -0.012, 0.004, "hyb_gold")
    text_on("BadgeText", "7", 0.026, lambda u, v, w: place(-u, v - 0.003, w + 0.0038), 0.0025, "hyb_red", bold=0.02, L=0.01)
