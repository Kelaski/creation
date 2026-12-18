# rock: a boulder split by frost, its beds of stone stepping back like a stack of books, moss on the weather
# side, lichen on the dry one. Somebody has given it a face and a collar, and chained it up.
COLORS.update(roles({"rk": "stone_dk", "rk_lt": "stone", "rk_dk": "concrete_dk", "rk_moss": "moss", "rk_li": "wall_mustard", "rk_ink": "black", "rk_wh": "paper", "rk_col": "red_dk", "rk_tag": "brass", "rk_ch": "steel", "rk_st": "rust", "rk_w": "wood_lt", "rk_bowl": "blue", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss"}))
RK_HULL = [(-0.8, 0.086, -0.087), (-0.651, 0.803, 0.344), (-0.649, 0.802, -0.517), (-0.242, 0.061, 0.647), (-0.195, 0.128, -0.694), (0.033, 0.0, -0.087), (0.033, 1.2, -0.087), (0.262, 0.76, -0.7), (0.327, 0.85, 0.7), (0.689, 0.723, -0.087), (0.769, 0.053, 0.377), (0.8, 0.036, -0.571)]


def rock():
    at()
    hb = bmesh.new()
    for p in RK_HULL:
        hb.verts.new(p)
    bmesh.ops.convex_hull(hb, input=hb.verts[:])
    T = mathutils.bvhtree.BVHTree.FromBMesh(hb)
    hb.free()
    AX, AZ = 0.033, -0.087

    def reach(a, y):
        """How far the collision reaches from the axis, at angle a and height y."""
        hit = T.ray_cast(Vector((AX, y, AZ)), Vector((math.cos(a), 0, math.sin(a))))
        return hit[3] if hit[0] is not None else 0.0

    def rad(a, y):
        yy = min(1.17, max(0.22, y))
        r = sum(reach(a + da, min(1.18, max(0.2, yy + dy))) * w for (da, dy, w) in ((0, 0, 4), (0.2, 0, 2), (-0.2, 0, 2), (0.42, 0, 1), (-0.42, 0, 1), (0, 0.05, 1), (0, -0.05, 1))) / 12
        c, s = math.cos(a), math.sin(a)
        bed = (y + 0.07 * c + 0.05 * s + 0.03 * N3((c, s, 0), 1.0, 4)) / 0.21        # tilted beds, each stepping back
        f = bed - math.floor(bed)
        step = 0.045 * (N3((c * 1.5 + math.floor(bed) * 3.1, s * 1.5, 0), 1.0, 9)) - 0.03 * max(0.0, 1 - min(f, 1 - f) / 0.09)
        facet = 0.06 * abs(N3((c * 2.2, y * 1.6, s * 2.2), 1.0, 12))
        cut = 0.09 * math.exp(-((((a - 1.15 - 0.22 * math.sin(y * 4) + math.pi) % (2 * math.pi)) - math.pi) / 0.05) ** 2)       # the split
        return max(0.0, r * 1.03 + step - facet - cut)
    ns, ys = 96, [-0.012, 0.03, 0.08] + [0.13 + 0.032 * i for i in range(33)]
    rings = []
    for y in ys:
        rings.append([(AX + rad(2 * math.pi * i / ns, y) * math.cos(2 * math.pi * i / ns), y, AZ + rad(2 * math.pi * i / ns, y) * math.sin(2 * math.pi * i / ns)) for i in range(ns)])
    top = rings[-1]
    for (f, h) in ((0.7, 0.014), (0.35, 0.02)):
        rings.append([(AX + (p[0] - AX) * f, p[1] + h, AZ + (p[2] - AZ) * f) for p in top])
    o = loft_rings("Boulder", rings, "rk", sharp=38)
    paint_rules(o, [("rk_lt", lambda p, *_n: N3((p.x * 1.2, p.y * 7 + p.x * 0.6, p.z * 1.2), 1.0, 3) - 0.2, ["rk"]), ("rk_dk", lambda p, *_n: N3((p.x * 1.4, p.y * 6 + p.x * 0.5, p.z * 1.4), 1.0, 21) - 0.3, ["rk", "rk_lt"]),
                    ("rk_moss", lambda p, n: 1.1 * n[1] + 0.8 * N3(p, 3.0, 5) + 0.25 * N3(p, 11, 6) - 0.75 + 0.35 * (p.z + p.x), ["rk", "rk_lt", "rk_dk"])])

    def at_rock(a, y, w=0.0):
        r = rad(a, y) + w
        return Vector((AX + r * math.cos(a), y, AZ + r * math.sin(a)))
    for k, (a, y, r) in enumerate(((3.6, 0.62, 0.055), (3.85, 0.72, 0.035), (3.45, 0.76, 0.028), (2.7, 0.4, 0.05), (2.95, 0.32, 0.03), (5.7, 0.4, 0.04), (0.4, 0.5, 0.045))):      # lichen rosettes
        c, e = at_rock(a, y), 0.03
        n = (at_rock(a + e, y) - at_rock(a - e, y)).cross(at_rock(a, y + e) - at_rock(a, y - e)).normalized()
        n = n if n.dot(c - Vector((AX, y, AZ))) > 0 else -n
        u = n.cross(Vector((0, 1, 0))).normalized()
        v = n.cross(u)
        rr = [[tuple(c + (u * math.cos(t) + v * math.sin(t)) * r * f * (1 + 0.22 * math.sin(t * 5 + k) + 0.1 * math.sin(t * 9)) + n * h) for t in [2 * math.pi * i / 30 for i in range(30)]] for (f, h) in ((1.0, -0.012), (0.95, 0.0065), (0.5, 0.009))]
        loft_rings("Lichen", rr, "rk_li", sharp=60)
    # the face, looking down the street (-z)
    F = -math.pi / 2 + 0.12
    for s in (-1, 1):
        c = at_rock(F + s * 0.2, 0.74)
        d = Vector((math.cos(F + s * 0.1), 0.08, math.sin(F + s * 0.1))).normalized()
        r = 0.082 if s < 0 else 0.068
        tb("RockEye", tuple(c - d * 0.05), tuple(c + d * 0.022), r, "rk_wh", 28, r1=r * 0.86)
        tb("RockPupil", tuple(c + d * 0.01 + Vector((s * -0.02, -0.018, 0))), tuple(c + d * 0.039 + Vector((s * -0.02, -0.018, 0))), r * 0.4, "rk_ink", 20)
    sweep_tube("RockSmile", [tuple(at_rock(F + 0.3 * q, 0.555 - 0.05 * (1 - q * q) + 0.012 * q, 0.004)) for q in [i / 10 - 1 for i in range(21)]], 0.012, "rk_ink", 10)
    # collar, tag, chain, stake
    Y = 0.36
    R = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        w = sum(rad(a + j * 0.09, Y) for j in range(-3, 4)) / 7
        w = max(w, rad(a, Y) - 0.01)
        R.append([(AX + (w + q) * math.cos(a), Y + h, AZ + (w + q) * math.sin(a)) for (q, h) in ((-0.05, -0.034), (0.02, -0.036), (0.027, -0.028), (0.027, 0.028), (0.02, 0.036), (-0.05, 0.034))])
    loft_rings("Collar", R + [R[0]], "rk_col", cap=False, sharp=50)
    for k in range(18):
        a = F + 0.32 + (2 * math.pi - 0.64) * k / 17
        w = sum(rad(a + j * 0.09, Y) for j in range(-3, 4)) / 7
        w = max(w, rad(a, Y) - 0.01)
        tb("CollarStud", (AX + (w + 0.02) * math.cos(a), Y, AZ + (w + 0.02) * math.sin(a)), (AX + (w + 0.04) * math.cos(a), Y, AZ + (w + 0.04) * math.sin(a)), 0.016, "rk_ch", 14, r1=0.009)
    w = max(sum(rad(F + j * 0.09, Y) for j in range(-3, 4)) / 7, rad(F, Y) - 0.01) + 0.03
    with sub((AX + w * math.cos(F), Y - 0.02, AZ + w * math.sin(F)), yaw=-math.degrees(F) - 90):
        sweep_tube("TagRing", [(0, 0.004 + 0.02 * math.cos(t), -0.006 + 0.02 * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]], 0.005, "rk_ch", 8, closed=True)
        tb("Tag", (0, -0.066, -0.016), (0, -0.066, -0.002), 0.055, "rk_tag", 30)
        text_mesh("TagText", "ROCKY", 0.028, lambda u, v, w_: (-u, -0.066 + v, -0.016 - w_), 0.0065, "rk_ink", bold=0.06, res=2)
    a = 0.1
    s0 = at_rock(a, Y, 0.03)
    e = Vector((0.9, 0.05, 0.22))
    for k in range(13):
        q = k / 12
        p = s0.lerp(e, q)
        p.y = max(0.016, s0.y + (0.05 - s0.y) * q - 0.5 * math.sin(math.pi * q) * 0.36)
        with sub(tuple(p), yaw=-25, roll=90 * (k % 2) * 0 - 30 + 30 * q):
            P = [((0.026 * math.cos(t)), 0.015 * math.sin(t) * (k % 2), 0.015 * math.sin(t) * (1 - k % 2)) for t in [2 * math.pi * i / 14 for i in range(14)]]
            sweep_tube("Chain", P, 0.0055, "rk_ch", 8, closed=True)
    tb("Stake", (0.89, 0.12, 0.215), (0.915, -0.012, 0.225), 0.0135, "rk_st", 12)
    sweep_tube("StakeEye", [(0.89 + 0.02 * math.cos(t), 0.135 + 0.02 * math.sin(t), 0.215) for t in [2 * math.pi * i / 14 for i in range(14)]], 0.0065, "rk_st", 8, closed=True)
    with sub((0.3, 0.0, -0.8)):     # his dinner: gravel
        revolve("Bowl", [(0.0, 0.0), (0.0, 0.1), (0.055, 0.085), (0.06, 0.08), (0.056, 0.072), (0.025, 0.066), (0.025, 0.0)], (0, 0, 0), "y", "rk_bowl", 30)
        rnd = random.Random(4)
        for k in range(16):
            q, t = 0.055 * math.sqrt(rnd.random()), rnd.uniform(0, 6.28)
            ball3("Gravel", (q * math.cos(t), 0.034 + 0.012 * (k % 2), q * math.sin(t)), rnd.uniform(0.012, 0.019), "rk_lt" if k % 3 else "rk_dk", 8, 0.8, rings=4)
    for (x, z, r, k) in ((-0.78, -0.42, 0.11, 1), (-0.6, 0.62, 0.085, 2), (0.62, 0.62, 0.1, 3), (-0.8, -0.2, 0.06, 4), (0.8, -0.35, 0.07, 5)):    # what has come off it
        with sub((x, r * 0.5, z), yaw=k * 50):
            revolve("Chunk", [(-r * 0.62 * math.cos(math.pi * i / 6), r * math.sin(math.pi * i / 6) if 0 < i < 6 else 0.0) for i in range(7)], (0, 0, 0), "y", "rk" if k % 2 else "rk_lt", 12, deform=lambda p, *_a: tuple(Vector(p) * (1 + 0.5 * N3((p[0] * 9 + k, p[1] * 9, p[2] * 9), 1.0, k))), sharp=35)
    for (x, z, h, k) in ((-0.75, 0.3, 0.26, 1), (0.1, 0.72, 0.3, 2), (-0.45, -0.72, 0.28, 3), (0.72, 0.1, 0.22, 4)):
        weeds((x, -0.004, z), 9, h, 990 + k, r=0.05)
    col_parts([RK_HULL])
