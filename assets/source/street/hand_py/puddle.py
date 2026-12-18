# puddle: standing water in a muddy dip, sky showing in it, rings spreading from the last drip. The paper
# boat S.S. SOGGY is lost with all hands.
COLORS.update(roles({"pu_mud": "soil", "pu_mud2": "dirt", "pu_w": "navy", "pu_w2": "denim", "pu_w3": "steel_lt", "pu_boat": "paper", "pu_ink": "navy", "pu_red": "red_dk", "pu_la": "caramel", "pu_lb": "leaf", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "pu_stick": "wood"}))


def pu_water(base, c, rx, rz, seed, mk, y, rough, yaw, sides=90):
    """Still water: flat right to its wandering edge."""
    R = _rot(yaw)
    out = []
    for (f, h) in ((1.0, -0.006), (0.995, y - 0.0015), (0.985, y), (0.5, y)):
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            q = Vector((math.cos(a), math.sin(a), 0.0))
            w = 1 + rough * (noise.noise(q * 1.3 + Vector((seed, 0, 0))) + 0.5 * noise.noise(q * 3.1 + Vector((0, seed, 0))))
            p = R @ Vector((q.x * rx * w * f, 0.0, q.y * rz * w * f))
            ring.append((p.x + c[0], h, p.z + c[1]))
        out.append(ring)
    return loft_rings(base, out, mk, sharp=60)


def puddle():
    at()
    blot("Mud", (0, -0.004, 0), 0.97, 0.66, 12, "pu_mud2", 0.0115, 0.3, 110)
    blot("MudWet", (-0.02, -0.004, 0.0), 0.86, 0.56, 12, "pu_mud", 0.0225, 0.3, 110)
    pu_water("Water", (-0.03, 0.0), 0.74, 0.45, 12, "pu_w", 0.0275, 0.32, 0)
    pu_water("WaterSky", (-0.2, 0.06), 0.43, 0.2, 5, "pu_w2", 0.034, 0.5, -14, 70)
    pu_water("WaterSky", (0.36, -0.12), 0.2, 0.1, 8, "pu_w2", 0.034, 0.5, 18, 50)
    for (x, z, l, yw) in ((-0.32, 0.04, 0.17, -10), (-0.13, 0.12, 0.1, -16), (0.37, -0.12, 0.085, 16)):       # bright streaks of sky
        with sub((x, 0.0, z), yaw=yw):
            P = [(l * u, s * 0.011 * (1 - u * u) + 0.012 * math.sin(u * 2)) for (u, s) in [(i / 8 - 1, -1) for i in range(17)] + [(1 - i / 8, 1) for i in range(1, 16)]]
            loft_rings("WaterGlint", [[(a, y, b) for (a, b) in P] for y in (0.02, 0.0405)], "pu_w3", sharp=40)
    for r in (0.035, 0.075, 0.12):        # rings from a drip
        hoop("Ripple", [(0.022, r - 0.0055), (0.0338, r - 0.0025), (0.0338, r + 0.0025), (0.022, r + 0.0055)], (0.2, 0, 0.2), "y", "pu_w3" if r < 0.05 else "pu_w2", 44)
    with sub((0.1, 0.036, -0.14), yaw=28, roll=13, pitch=6):      # the boat, going down
        for sg in (-1, 1):      # two folded sides, upswept ends
            A = [(-0.1, -0.02, 0.0), (-0.17, 0.07, sg * 0.004), (0.0, 0.034, sg * 0.056), (0.17, 0.07, sg * 0.004), (0.1, -0.02, 0.0), (0.0, -0.02, sg * 0.034)]
            bm = bmesh.new()
            V = [bm.verts.new(V3(p)) for p in A]
            for t in ((0, 1, 2), (0, 2, 5), (5, 2, 4), (4, 2, 3)):
                bm.faces.new([V[i] for i in (t if sg > 0 else t[::-1])])
            thicken(obj_from("Boat", bm, ["pu_boat"], sharp=10), 0.0035)
        bm = bmesh.new()
        V = [bm.verts.new(V3(p)) for p in ((-0.085, 0.0, 0.0), (0.085, 0.0, 0.0), (0.0, 0.15, 0.0), (0.0, 0.0, 0.022), (0.0, 0.0, -0.022))]
        for t in ((0, 3, 2), (3, 1, 2), (1, 4, 2), (4, 0, 2), (0, 4, 1), (0, 1, 3)):
            bm.faces.new([V[i] for i in t])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        obj_from("BoatSail", bm, ["pu_boat"], sharp=10)
        tb("BoatMast", (0.0, 0.13, 0.0), (0.0, 0.215, 0.0), 0.0035, "pu_stick", 8)
        rb("BoatFlag", 0.002, 0.055, 0.175, 0.211, -0.0015, 0.0015, 0.0005, "pu_red")
        # lettered on the near side, which leans out: from (0, -0.02, -0.034) to (0, 0.034, -0.056)
        for (t_, u0) in (("S.S.", 0.045), ("SOGGY", -0.028)):
            yb = lambda x: 0.034 + 0.036 * abs(x) / 0.17
            text_mesh("BoatText", t_, 0.017, lambda u, v, w, u0=u0: (u0 - u, 0.0135 + v, -0.0474 + 0.0452 * abs(u0 - u) / 0.135 - (v + 0.0) * 0.4 - w), 0.0068, "pu_ink", bold=0.04, res=1)
    for k, (x, z, yw) in enumerate(((-0.35, -0.2, 20), (0.5, 0.06, 80), (-0.05, 0.3, 140), (0.38, 0.28, 200), (-0.6, 0.14, 300), (0.72, -0.2, 30), (-0.56, -0.06, 170))):
        leaf3("PuddleLeaf", (x, 0.038, z), yw, 3, 0.1, 0.06, ("pu_la", "pu_lb", "pu_la")[k % 3], 0.35, 0.35, n=4, t=0.003, wave=0.05)
    for k, (x, z, h) in enumerate(((-0.86, 0.12, 0.2), (0.8, 0.3, 0.22), (0.66, -0.46, 0.17), (-0.5, -0.5, 0.2))):
        weeds((x, 0.0, z), 8, h, 6810 + k, r=0.04)
    grit3("Pebble", (0, 0.008, 0), 0.85, 1.02, 20, 5, ("pu_mud2", "pu_mud"), 0.01, 0.024, 0.66)
