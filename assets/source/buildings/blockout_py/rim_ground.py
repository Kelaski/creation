# Rim ground dressing (Task 7): the parking lot west of the corner store (Rim/LotW) and the two
# grass patches (Rim/GreenNE, Rim/GreenNW). Visual only, no collision: everything lies flat on the
# ground (the arena's CSG asphalt and grass, tops at y 0.011) or is lower than a step (wheel stops,
# a curb, pebbles: no step-up in the motor, the curb rule of task CC), or is thin (weeds, stems).
# Each set is exported as assets/models/buildings/rim_<name>.glb (building_post_import: shared city
# materials, flat colours as vertex colour) and instanced under its Rim node, origin = the node's.
# Ground layers, 8 mm apart where they overlap (zfight_check, R17): CSG top 0.011; patches and oil
# 0.017; bay paint 0.025; cracks 0.033; clover and leaves on the grass 0.017 / 0.025.
# Run: exec(open(".../rim_ground.py").read())   (ONLY = "lot" / "greens" to build one)
ONLY = globals().get("ONLY", None)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + "detail.py").read())
exec(open(PY + "rim_lib.py").read())
COLORS.update({
    "asphalt_patch": (0.20, 0.20, 0.22), "bay_paint": (0.86, 0.84, 0.70), "crack_dk": (0.07, 0.07, 0.08),
    "oil": (0.09, 0.09, 0.10), "curb": (0.66, 0.66, 0.63), "clover": (0.30, 0.52, 0.20), "flower_y": (0.98, 0.84, 0.20),
    "flower_w": (0.96, 0.95, 0.90), "flower_p": (0.80, 0.45, 0.85), "mushroom": (0.88, 0.80, 0.66), "leaf_dry": (0.62, 0.46, 0.22),
})
G = 0.011  # the CSG ground tops


def flat(base, x0, x1, z0, z1, y, mk, yaw=0.0, t=0.002):
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    return obox(base, (cx, y + t / 2, cz), ((x1 - x0) / 2, t / 2, (z1 - z0) / 2), mk, yaw=yaw)


def crack(base, p, ang, n, seed, y=0.033):
    """A zigzag crack from p: n segments, each a thin dark strip; weeds in some of its joints."""
    r = rnd(seed)
    pts = [p]
    for k in range(n):
        ang += r.uniform(-0.7, 0.7)
        L = r.uniform(0.25, 0.6)
        pts.append((pts[-1][0] + L * math.cos(ang), pts[-1][1] + L * math.sin(ang)))
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        yaw = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        obox(base, ((a[0] + b[0]) / 2, y + 0.001, (a[1] + b[1]) / 2), (L / 2 + 0.01, 0.001, r.uniform(0.012, 0.03)), "crack_dk", yaw=yaw)
    return pts


def lot():
    O = (-29.5, 0.0, -17.0)
    start(O, detail=True)
    X0, X1, Z0, Z1 = -32.0, -27.0, -20.0, -14.0
    r = rnd(1500)
    # Patches of newer asphalt and oil stains (one layer, kept apart, and out from under the wreck:
    # its glass grit lies at 1.7..2.1 cm).
    flat("Patch", -28.6, -27.4, -15.9, -14.9, 0.017, "asphalt_patch", yaw=4)
    flat("Patch", -31.4, -30.3, -19.7, -19.0, 0.017, "asphalt_patch", yaw=-3)
    for (x, z, s) in ((-28.3, -17.4, 0.45), (-28.0, -18.6, 0.3), (-27.8, -16.2, 0.35)):
        skin("Oil", (x, 0.017, z), (0, 1, 0), s, s * 0.7, 0.0, 0.002, "oil", spin=r.uniform(0, 90), jag=0.35, seed=1510 + int(s * 100))
    # Faded bay lines: the edges and the middle, worn away in runs.
    for x in (-31.85, -29.5, -27.15):
        z = Z0 + 0.4
        while z < Z1 - 0.3:
            L = r.uniform(0.4, 1.4)
            if r.random() < 0.7:
                flat("BayLine", x - 0.05, x + 0.05, z, min(z + L, Z1 - 0.3), 0.025, "bay_paint")
            z += L + r.uniform(0.05, 0.35)
    flat("BayLine", -31.85, -27.15, -19.65, -19.55, 0.025, "bay_paint")
    # Wheel stops at the bays' heads (12 cm: under a step, walk-through), one snapped and shoved.
    for (x, yaw) in ((-30.7, 0.0), (-28.3, 0.0)):
        if x > -29:
            obox("WheelStop", (x - 0.45, 0.06, -19.25), (0.4, 0.06, 0.08), "curb", yaw=12)
            obox("WheelStop", (x + 0.5, 0.06, -19.35), (0.32, 0.06, 0.08), "curb", yaw=-8)
            continue
        obox("WheelStop", (x, 0.06, -19.3), (0.8, 0.06, 0.08), "curb", yaw=yaw)
        for s in (-0.5, 0.5):
            hull("StopPin", cyl_pts(x + s, -19.3, 0.015, 0.12, 0.135, 6), "rust", collide=False)
    # A low curb along the lot's west edge (the rim), cracked through in two places.
    # 1 cm inside the asphalt's edges: flush, the curb's end and west faces lay on the CSG's sides.
    for (z0, z1) in ((-19.99, -18.3), (-18.2, -15.6), (-15.5, -14.01)):
        box("Curb", -31.99, -31.87, 0.0, 0.12, z0, z1, "curb", collide=False)
    # Cracks across the asphalt with weeds in them.
    for k, (p, ang) in enumerate((((-31.5, -14.4), -1.2), ((-27.3, -19.6), 2.2), ((-29.4, -15.2), -1.7),
                                  ((-28.0, -16.5), 2.8), ((-31.2, -18.8), 0.3), ((-29.8, -19.4), 1.3))):
        pts = crack("Crack", p, ang, r.randint(4, 7), 1520 + k)
        for q in pts[1::2]:
            if X0 + 0.1 < q[0] < X1 - 0.1 and Z0 + 0.1 < q[1] < Z1 - 0.1:
                tuft("Weeds", (q[0], G, q[1]), r.uniform(0.15, 0.4), r.randint(0, 99999))
    for k in range(14):  # weeds along the edges
        side = k % 4
        q = ((X0 + 0.15, r.uniform(Z0, Z1)), (X1 - 0.15, r.uniform(Z0, Z1)), (r.uniform(X0, X1), Z0 + 0.15), (r.uniform(X0, X1), Z1 - 0.15))[side]
        tuft("Weeds", (q[0], G, q[1]), r.uniform(0.2, 0.55), 1540 + k)
    # Litter: the wreck's hubcap, glass, flyers, a can.
    hull("Hubcap", cyl_pts(-28.6, -16.0, 0.17, 0.017, 0.035, 12), "chrome", collide=False)
    ground_litter((-29.3, 0.011, -17.5), 1.4, 1550, n=8)
    hull("Can", [(-28.2 + dx, 0.011 + 0.035 + dy, -15.4 + dz) for dx in (-0.06, 0.06) for dy in (-0.032, 0.032) for dz in (-0.03, 0.03)],
         "diner_red", collide=False)
    return finish_detail("rim_lot")


def greens():
    start((0.0, 0.0, 0.0), detail=True)
    r = rnd(1600)
    # (centre x, z, half x, half z, keep-outs: (x, z, r) of the props standing there)
    for (cx, cz, hx, hz, keep, seed) in ((29.5, 16.0, 4.5, 3.0, ((31.0, 16.5, 0.9), (27.0, 14.5, 0.9), (26.5, 17.5, 0.7), (33.0, 14.0, 0.7)), 1600),
                                         (-27.0, 20.75, 3.0, 2.25, ((-27.5, 21.25, 0.9), (-25.0, 19.55, 0.7), (-29.3, 22.4, 0.7)), 1700)):
        rr = rnd(seed)

        def spot(margin=0.15):
            for _ in range(40):
                x, z = rr.uniform(cx - hx + margin, cx + hx - margin), rr.uniform(cz - hz + margin, cz + hz - margin)
                if all(math.hypot(x - kx, z - kz) > kr for (kx, kz, kr) in keep):
                    return x, z
            return None
        for k in range(int(hx * hz * 2.2)):  # tall grass clumps
            p = spot()
            if p:
                tuft("Grass", (p[0], G, p[1]), rr.uniform(0.25, 0.6), rr.randint(0, 99999))
        for k in range(int(hx * hz * 0.9)):  # wildflowers on stems
            p = spot()
            if not p:
                continue
            h = rr.uniform(0.25, 0.5)
            tube("Stem", (p[0], G, p[1]), (p[0] + rr.uniform(-0.05, 0.05), h, p[1] + rr.uniform(-0.05, 0.05)), 0.008, "stem", 4)
            ball("Flower", (p[0], h + 0.01, p[1]), rr.uniform(0.03, 0.05), rr.choice(("flower_y", "flower_w", "flower_p")), 2, 6)
        for k in range(int(hx * hz * 0.5)):  # clover mats and fallen leaves
            p = spot(0.4)
            if p:
                skin("Clover", (p[0], 0.017, p[1]), (0, 1, 0), rr.uniform(0.2, 0.45), rr.uniform(0.15, 0.35), 0.0, 0.002, "clover",
                     spin=rr.uniform(0, 90), jag=0.35, seed=rr.randint(0, 99999))
        for k in range(int(hx * hz * 0.8)):
            p = spot()
            if p:
                obox("Leaf", (p[0], 0.026, p[1]), (0.04, 0.001, 0.025), rr.choice(("leaf_dry", "leaf", "rust")), yaw=rr.uniform(0, 180))
        for k in range(5):  # pebbles and a few mushrooms
            p = spot()
            if p:
                blob("Pebble", (p[0], G, p[1]), rr.uniform(0.05, 0.12), rr.choice(("stone", "stone_dk")), rr.randint(0, 99999), squash=0.5)
        for k in range(4):
            p = spot()
            if p:
                tube("MushStem", (p[0], G, p[1]), (p[0], 0.07, p[1]), 0.012, "mushroom", 5)
                hull("MushCap", cyl_pts(p[0], p[1], 0.04, 0.07, 0.085, 8) + [(p[0], 0.1, p[1])], "mushroom", collide=False)
        # A fallen branch (thin: walk-through).
        p = spot(0.8)
        if p:
            a = rr.uniform(0, math.pi)
            tube("Branch", (p[0] - 0.6 * math.cos(a), 0.04, p[1] - 0.6 * math.sin(a)), (p[0] + 0.6 * math.cos(a), 0.05, p[1] + 0.6 * math.sin(a)),
                 0.035, "wood_dk", 6)
            tube("Twig", (p[0], 0.045, p[1]), (p[0] + 0.3 * math.cos(a + 0.7), 0.07, p[1] + 0.3 * math.sin(a + 0.7)), 0.015, "wood_dk", 5)
    return finish_detail("rim_greens")


if ONLY in (None, "lot"):
    lot()
if ONLY in (None, "greens"):
    greens()
