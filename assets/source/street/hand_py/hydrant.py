# hydrant: a dry-barrel fire hydrant, yellow with a red bonnet, years past its last coat. Fluted
# cast barrel, bolted flanges, three outlets with caps on chains (the pumper cap is off and hangs,
# the bore stands open), drips of old paint and rust. hydrant_b is the one the town painted as a
# little fire chief. Walk-through clutter, 0.4 x 0.8 x 0.4 m, front (pumper outlet) to -z.
COLORS.update(roles({"hy_body": "amber", "hy_cap": "red_dk", "hy_nut": "iron", "hy_boot": "red_dk", "hy_conc": "concrete_dk", "hy_crack": "soil",
                     "hy_chain": "steel_dk", "hy_bore": "black", "hy_old": "stone", "hy_brass": "brass",
                     "hyb_body": "paper", "hyb_cap": "black", "hyb_skin": "caramel", "hyb_ink": "black", "hyb_coat": "navy", "hyb_red": "red_dk", "hyb_gold": "amber", "hyb_eye": "blue"}))


def hy_links(base, a, b, sag, n, mk="hy_chain", r=0.0034):
    """A hanging chain of real links, each turned a quarter from the last."""
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, k / n) - Vector((0, sag * 4 * (k / n) * (1 - k / n), 0)) for k in range(n + 1)]
    for k in range(n):
        d = pts[k + 1] - pts[k]
        L = d.length * 0.5 + r * 1.2
        d = d.normalized()
        u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
        if k % 2:
            u = d.cross(u)
        c = (pts[k] + pts[k + 1]) / 2
        w = r * 1.9
        loop = []
        for i in range(8):
            t = 2 * math.pi * (i + 0.5) / 8
            loop.append(tuple(c + d * (math.cos(t) * w + math.copysign(L - w, math.cos(t))) + u * math.sin(t) * w))
        sweep_tube(base, loop, r, mk, 4, closed=True)


def hy_cap(c, axis, sgn, r, mk, lugs, chain=True):
    """A hose cap: skirt, ribs round it, a dished face, the five-sided nut. axis 'x' or 'z'."""
    s = sgn
    prof = [(0.0, r * 0.86), (0.0, r), (s * 0.004, r * 1.05), (s * 0.016, r * 1.05), (s * 0.02, r), (s * 0.03, r * 0.96), (s * 0.034, r * 0.88), (s * 0.033, r * 0.5), (s * 0.036, r * 0.36), (s * 0.036, 0.0)]
    o = revolve("Cap", prof, c, axis, mk, 40, mods=lambda i, k: r * 0.09 * (1 if i % 5 < 2 else 0) if k in (2, 3) else 0.0, sharp=35)
    q = lambda h: (c[0] + h, c[1], c[2]) if axis == "x" else (c[0], c[1], c[2] + h)
    tb("CapNut", q(s * 0.034), q(s * 0.052), r * 0.3, "hy_nut", 5, r1=r * 0.26)
    return o


def hy_make(P_, face=False):
    """P_: body, cap, boot colors; everything else is shared by the two hydrants."""
    body, cap, boot = P_["body"], P_["cap"], P_["boot"]
    at()
    # the collar it was set in: broken concrete, heaved, with a dirt-filled gap round the barrel
    def edge(p, i, k):
        a = math.atan2(p[2], p[0])
        f = 1 + (0.09 * N3((math.cos(a), 0, math.sin(a)), 1.7, P_["seed"]) + 0.03 * N3((math.cos(a), 0, math.sin(a)), 6, 2)) * (1 if k < 4 else 0)
        return (p[0] * f, p[1] + (0.004 * N3(p, 14, 3) if 1 < k < 5 else 0), p[2] * f)
    o = revolve("Collar", [(0.0, 0.0), (0.0, 0.186), (0.022, 0.184), (0.033, 0.17), (0.036, 0.125), (0.034, 0.108), (0.02, 0.1), (0.02, 0.0)], (0, 0, 0), "y", "hy_conc", 56, deform=edge, sharp=50)
    densify(o, 0.06)
    crk = lambda p, n: 0.0035 - abs((p.x * 0.8 - p.z * 0.6) + 0.03 * N3(p, 9, 4)) if p.x + p.z > 0.05 else -1
    fine(o, lambda p: (p.x * 0.8 - p.z * 0.6) + 0.03 * N3(p, 9, 4), 0.012, 0.01)
    paint_rules(o, [("stain", lambda p, n: 0.135 + 0.05 * N3(p, 9, 7) - math.hypot(p.x, p.z), ["hy_conc"]), ("hy_crack", crk, ["hy_conc", "stain"]), ("hy_crack", lambda p, n: 0.103 - math.hypot(p.x, p.z), ["hy_conc", "stain"])])
    # barrel: boot, breakaway flange, fluted column, band, upper barrel
    o = revolve("Boot", [(0.015, 0.0), (0.015, 0.084), (0.092, 0.084), (0.092, 0.0)], (0, 0, 0), "y", boot, 48)
    rust_on(o, boot, 21, 0.02, low=0.02, L=0.05)
    o = revolve("Flange", [(0.09, 0.0), (0.09, 0.118), (0.094, 0.126), (0.106, 0.126), (0.11, 0.121), (0.114, 0.121), (0.118, 0.126), (0.13, 0.126), (0.136, 0.118), (0.138, 0.096), (0.145, 0.09), (0.145, 0.0)], (0, 0, 0), "y", body, 64, sharp=35)
    rust_on(o, body, 4 + P_["seed"], 0.2, low=0.12, k=11, L=0.05)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        x, z = 0.107 * math.cos(a), 0.107 * math.sin(a)
        tb("Bolt", (x, 0.08, z), (x, 0.15, z), 0.0058, "rust", 8)
        tb("BoltHead", (x, 0.134, z), (x, 0.1445, z), 0.0115, "rust" if k % 3 else body, 6)
        tb("BoltHead", (x, 0.082, z), (x, 0.0925, z), 0.0115, "rust", 6)
    flute = lambda i, k: -0.0062 * max(0.0, math.cos(2 * math.pi * (i + 0.5) / 9 * 1.0)) ** 0.7 if k in (3, 4) else 0.0
    col = [(0.14, 0.0), (0.14, 0.097), (0.15, 0.092), (0.168, 0.0905), (0.268, 0.0905), (0.284, 0.0905), (0.29, 0.096), (0.297, 0.099), (0.306, 0.099), (0.313, 0.096), (0.319, 0.09), (0.4, 0.09), (0.43, 0.093),
           (0.452, 0.102), (0.47, 0.107), (0.575, 0.107), (0.598, 0.102), (0.606, 0.1), (0.606, 0.0)]
    o = revolve("Barrel", col, (0, 0, 0), "y", body, 72, mods=flute, sharp=45)
    P_["paint"](o)
    # bonnet flange, dome, weather cap, the five-sided operating nut
    o = revolve("BonnetFlange", [(0.604, 0.0), (0.604, 0.12), (0.608, 0.128), (0.619, 0.13), (0.6225, 0.125), (0.6265, 0.125), (0.63, 0.13), (0.641, 0.128), (0.645, 0.12), (0.645, 0.0)], (0, 0, 0), "y", cap, 64, sharp=35)
    rust_on(o, cap, 9 + P_["seed"], 0.32, k=11, L=0.05)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        x, z = 0.113 * math.cos(a), 0.113 * math.sin(a)
        tb("BoltHead", (x, 0.642, z), (x, 0.654, z), 0.0115, "rust" if k % 2 else cap, 6)
        tb("Bolt", (x, 0.65, z), (x, 0.66, z), 0.0058, "rust", 8)
        tb("BoltHead", (x, 0.593, z), (x, 0.606, z), 0.0115, "rust", 6)
    dome = [(0.643, 0.0), (0.643, 0.103), (0.652, 0.1), (0.664, 0.0985), (0.683, 0.0945), (0.7, 0.087), (0.716, 0.075), (0.728, 0.06), (0.735, 0.045), (0.738, 0.04), (0.738, 0.0)]
    rib = lambda i, k: 0.0035 if 2 <= k <= 6 and i % 12 < 3 else 0.0
    o = revolve("Bonnet", dome, (0, 0, 0), "y", cap, 72, mods=rib, sharp=40)
    P_["bonnet"](o)
    revolve("Weather", [(0.736, 0.0), (0.736, 0.047), (0.739, 0.05), (0.749, 0.05), (0.753, 0.046), (0.757, 0.034), (0.757, 0.0)], (0, 0, 0), "y", cap, 40)
    tb("OpNut", (0, 0.755, 0), (0, 0.8, 0), 0.0235, "hy_nut", 5, r1=0.02)
    # the two hose outlets along x, capped; the pumper outlet to the road, open
    for s in (-1, 1):
        o = revolve("HoseNeck", [(s * 0.08, 0.0), (s * 0.08, 0.062), (s * 0.104, 0.056), (s * 0.113, 0.0485), (s * 0.128, 0.0465), (s * 0.13, 0.05), (s * 0.136, 0.05), (s * 0.138, 0.04), (s * 0.152, 0.04), (s * 0.152, 0.0)], (0, 0.525, 0), "x", body, 48)
        rust_on(o, body, 31 + s, 0.3, k=12, L=0.05)
        o = hy_cap((s * 0.145, 0.525, 0.0), "x", s, 0.046, cap, 8)
        rust_on(o, cap, 41 + s, 0.34, k=12, L=0.05)
        with sub((s * 0.088, 0.436, -0.048)):
            sweep_tube("Eye", [(0.013 * math.cos(t * math.pi / 6), 0.013 * math.sin(t * math.pi / 6), 0) for t in range(12)], 0.0036, "hy_chain", 6, closed=True)
        hy_links("Link", (s * 0.156, 0.474, -0.012), (s * 0.095, 0.428, -0.049), 0.05, 9)
    o = revolve("PumperNeck", [(-0.07, 0.0), (-0.07, 0.083), (-0.104, 0.078), (-0.118, 0.068), (-0.132, 0.066), (-0.134, 0.071), (-0.142, 0.071), (-0.144, 0.058), (-0.15, 0.0595), (-0.153, 0.058), (-0.156, 0.0595), (-0.159, 0.058), (-0.162, 0.0595), (-0.166, 0.0575), (-0.166, 0.05), (-0.11, 0.05), (-0.11, 0.0)] if not face else
                [(-0.07, 0.0), (-0.07, 0.083), (-0.104, 0.078), (-0.118, 0.068), (-0.132, 0.066), (-0.134, 0.071), (-0.142, 0.071), (-0.144, 0.058), (-0.15, 0.058), (-0.15, 0.0)], (0, 0.5 if not face else 0.405, 0), "z", body, 56, sharp=40)
    if not face:
        paint_rules(o, [("hy_brass", lambda p, n: -0.143 - p.z, [body]), ("hy_bore", lambda p, n: 0.0496 - math.hypot(p.x, p.y - 0.5), [body, "hy_brass"])])
        rust_on(o, body, 51, 0.26, k=12, L=0.05)
        with sub((0.045, 0.232, -0.112), yaw=-18, pitch=-82, roll=14):   # its cap hangs on the chain against the barrel
            o = revolve("PumperCap", [(0.0, 0.056), (0.0, 0.066), (0.004, 0.07), (0.018, 0.07), (0.022, 0.066), (0.03, 0.06), (0.034, 0.03), (0.035, 0.0)][::1] + [], (0, 0, 0), "y", cap, 48, mods=lambda i, k: 0.005 if k in (2, 3) and i % 6 < 3 else 0.0)
            rust_on(o, cap, 61, 0.3, k=12, L=0.05)
            tb("CapNut", (0, 0.033, 0), (0, 0.05, 0), 0.021, "hy_nut", 5, r1=0.018)
        with sub((0.06, 0.43, -0.085)):
            sweep_tube("Eye", [(0.013 * math.cos(t * math.pi / 6), 0.013 * math.sin(t * math.pi / 6), 0) for t in range(12)], 0.0036, "hy_chain", 6, closed=True)
        hy_links("Link", (0.062, 0.421, -0.087), (0.047, 0.298, -0.119), 0.0, 9)
    # weeds in the gap, a torn scrap of caution tape on one
    for (x, z, h, sd) in ((0.118, 0.07, 0.16, 5001), (-0.12, -0.035, 0.12, 5002), (-0.07, 0.105, 0.1, 5003)):
        weeds((x, 0.015, z), 7, h * 1.15, sd, r=0.025)


def hydrant():
    def barrel(o):
        densify(o, 0.045)
        drip = ((0.3, 0.17, 0.009), (1.15, 0.1, 0.007), (2.2, 0.14, 0.01), (3.3, 0.2, 0.008), (4.35, 0.1, 0.007), (5.4, 0.17, 0.01))

        def runs(p, n):   # rust weeping from under the bonnet flange
            a = math.atan2(p.z, p.x) % (2 * math.pi)
            return max(w * (1 - (0.6 - p.y) / ln) ** 0.5 - 0.1 * abs(a - t) if 0.6 - ln < p.y else -1 for (t, ln, w) in drip)
        worn = lambda p, k: 1.25 * N3(p, 9, 3) + 0.45 * N3(p, 25, 8) - 0.5 + k + 0.5 * max(0.0, 1 - (p.y - 0.14) / 0.05)
        paint_rules(o, [("hy_old", lambda p, n: worn(p, 0.12), ["hy_body"]), ("stain", lambda p, n: max(runs(p, n), 0.1 * worn(p, 0.04)), ["hy_body", "hy_old"]), ("rust", lambda p, n: worn(p, -0.07), ["hy_body", "hy_old", "stain"])])

    def bonnet(o):   # half-scraped red over the old white coat
        densify(o, 0.045)
        bare = lambda p, k: 1.1 * N3(p, 10, 13) + 0.4 * N3(p, 27, 2) - 0.2 + k + 1.6 * (p.x - 0.03)
        paint_rules(o, [("hy_old", lambda p, n: bare(p, 0.0), ["hy_cap"]), ("rust", lambda p, n: bare(p, -0.3), ["hy_cap", "hy_old"])])
    hy_make({"body": "hy_body", "cap": "hy_cap", "boot": "hy_boot", "seed": 1, "paint": barrel, "bonnet": bonnet})
    # the foundry's cast lettering round the back of the barrel
    for (s, y, sz) in (("DRUMMLE", 0.375, 0.024), ("IRON WORKS", 0.348, 0.013)):
        text_on("CastText", s, sz, lambda u, v, w, y=y: ((0.0895 + w) * math.sin(u / 0.09), y + v, (0.0895 + w) * math.cos(u / 0.09)), 0.0035, "hy_body", L=0.012)
