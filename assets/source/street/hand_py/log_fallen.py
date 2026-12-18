# log_fallen: a trunk down and sawn through, the saw still in the second cut. One length is hollow and lived in
# (a hedgehog), a frog in a paper crown holds the other, ferns and toadstools in their shelter.
COLORS.update(roles({"bark": "wood_dk", "lg_cut": "cardboard", "lg_ring": "wood", "lg_in": "soil", "lg_moss": "moss", "lg_fern": "green_dk", "lg_fern2": "leaf", "lg_saw": "steel", "lg_red": "red_dk", "lg_frog": "leaf_lt", "lg_belly": "wall_cream", "lg_ink": "black", "lg_crown": "amber", "lg_hog": "wood", "lg_spk": "soil", "lg_face": "cardboard",
                     "cream": "wall_cream", "beige": "red_dk", "lg_dot": "paper", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss"}))


def lg_length(L, r0, r1, seed, hollow=0.0):
    """One length along x from -L to L lying on the ground: ridged bark, two sawn faces (the -x one
    hollow if asked), moss along its back. Returns (centre height, radius) along x."""
    N, M = 44, 22

    def R(a, x):
        c, s = math.cos(a), math.sin(a)
        return (r0 + (r1 - r0) * (x + L) / (2 * L)) * (1 + 0.1 * N3((x * 1.2, c * 3.0, s * 3.0 + seed), 1.0, seed) + 0.06 * N3((x * 2.2, c * 7, s * 7), 1.0, seed + 2))
    cy = lambda x: (r0 + (r1 - r0) * (x + L) / (2 * L)) * 0.985
    ring = lambda x, f=1.0: [(x, max(-0.006, cy(x) + R(a, x) * f * math.cos(a)), R(a, x) * f * math.sin(a)) for a in [2 * math.pi * i / N for i in range(N)]]
    o = loft_rings("LogBark", [ring(-L + 2 * L * j / M) for j in range(M + 1)], "bark", cap=False, sharp=60)
    paint_rules(o, [("lg_moss", lambda p, n: 0.75 * n[1] + 0.7 * N3(p, 3.0, seed) + 0.25 * N3(p, 10.0, seed) - 0.62, ["bark"])])
    for s in (-1, 1):
        if hollow and s < 0:
            loft_rings("LogCut", [ring(-L, 1.0), ring(-L - 0.004, 0.97), ring(-L, hollow * 1.04), ring(-L + 0.05, hollow)], "lg_cut", cap=False, sharp=40)
            q = loft_rings("LogHollow", [ring(-L + 0.05, hollow), ring(-L + 0.55, hollow * 0.78), ring(-L + 0.6, 0.02)], "lg_in", cap=False, sharp=40)
            bm = bmesh.new()
            bm.from_mesh(q.data)
            mid = Vector(V3((-L + 0.3, cy(-L), 0)))
            for f in bm.faces:
                if f.normal.dot(mid - f.calc_center_median()) < 0:
                    f.normal_flip()
            bm.to_mesh(q.data)
            bm.free()
            continue
        x = s * L
        loft_rings("LogCut", [ring(x - s * 0.004, 1.0), ring(x + s * 0.006, 0.95), [(x + s * 0.007, cy(x), 0.0)] * N], "lg_cut", cap=False, sharp=40)
        for f in (0.78, 0.6, 0.42, 0.24, 0.1):
            A, B = ring(x, f), ring(x, f - 0.07)
            P = [[(x + s * 0.002, *A[i][1:]), (x + s * 0.0145, *A[i][1:]), (x + s * 0.0145, *B[i][1:]), (x + s * 0.002, *B[i][1:])] for i in range(0, N, 2)]
            loft_rings("LogRing", P + [P[0]], "lg_ring", cap=False, sharp=30)
    return cy


def lg_fern(c, seed, n=8, L=0.36):
    rnd = random.Random(seed)
    for k in range(n):
        a = 360 * k / n + rnd.uniform(-14, 14)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        l = L * rnd.uniform(0.75, 1.1)
        P = [Vector((c[0] + ca * l * t, c[1] + l * (1.05 * t - 0.85 * t * t), c[2] + sa * l * t)) for t in [i / 10 for i in range(11)]]
        sweep_tube("FernRib", [tuple(p) for p in P], 0.0042, "lg_fern", 6, r1=0.0015)
        for i in range(2, 11):
            w = 0.085 * math.sin(math.pi * (0.14 + 0.86 * (i / 10) ** 0.9)) ** 0.9 + 0.01
            for s in (-1, 1):
                leaf3("Frond", tuple(P[i]), -a * 1 + s * 66 if False else a + s * 66, 12, w, 0.026, "lg_fern2" if (i + k) % 3 else "lg_fern", 0.5, 0.25, n=3, t=0.0025)


def log_fallen():
    at()
    with sub((-0.925, 0.0, 0.0)):
        cy = lg_length(0.775, 0.25, 0.235, 3, hollow=0.76)
        with sub((-0.62, 0.07, 0.0), yaw=90):       # the hedgehog, at his door
            ball3("Hedgehog", (0, 0.06, 0), 0.085, "lg_hog", 20, 0.85)
            rnd = random.Random(2)
            for s in on_ball(90, 3, -0.15):
                if s.z < -0.55 and s.y < 0.55:
                    continue
                p = Vector((s.x * 0.08, 0.06 + s.y * 0.068, s.z * 0.08))
                tb("Spine", tuple(p), tuple(p + (s + Vector((0, 0.1, 0.5))).normalized() * 0.034), 0.0048, "lg_spk" if rnd.random() < 0.7 else "lg_face", 5, r1=0.0008)
            tb("HogFace", (0, 0.05, -0.05), (0, 0.04, -0.122), 0.05, "lg_face", 18, r1=0.014)
            ball3("HogNose", (0, 0.042, -0.126), 0.012, "lg_ink", 12)
            for s in (-1, 1):
                ball3("HogEye", (s * 0.026, 0.066, -0.092), 0.008, "lg_ink", 12)
                tb("HogEar", (s * 0.04, 0.09, -0.052), (s * 0.044, 0.094, -0.063), 0.015, "lg_hog", 12)
    with sub((0.825, 0.0, 0.25), yaw=9):
        lg_length(0.775, 0.22, 0.205, 7)
        # the cut nobody finished
        with sub((0.28, 0.43, 0.0), roll=0, pitch=7):
            n = 30
            P = [(-0.42 + 0.9 * i / n, -0.1 - (0.008 if i % 2 else 0.0)) for i in range(n + 1)]
            T = [(0.48, 0.02), (0.1, 0.055), (-0.42, 0.06)]
            loft_rings("SawBlade", [[(x, y, z) for (z, y) in P + T] for x in (-0.0025, 0.0025)], "lg_saw", sharp=30)
            loft_rings("SawGrip", [[(x, 0.0 + 0.085 * math.sin(t) * (1 + 0.12 * math.cos(2 * t)) - 0.015, -0.46 + 0.055 * math.cos(t)) for t in [2 * math.pi * i / 22 for i in range(22)]] for x in (-0.013, 0.013)], "lg_red", sharp=50)
            for s in (-1, 1):
                loft_rings("SawGripHole", [[(s * x, 0.046 * math.sin(t) - 0.015, -0.468 + 0.022 * math.cos(t)) for t in [2 * math.pi * i / 18 for i in range(18)]] for x in (0.006, 0.0195)], "lg_ink", sharp=50)
            rb("SawKerf", -0.0095, 0.0095, -0.13, -0.022, -0.16, 0.16, 0.001, "lg_ink")
    with sub((1.25, 0.435, 0.16), yaw=25):           # his majesty
        ball3("Frog", (0, 0.04, 0.0), 0.062, "lg_frog", 20, 0.8)
        ball3("FrogBelly", (0, 0.032, -0.02), 0.05, "lg_belly", 18, 0.78)
        ball3("FrogHead", (0, 0.088, -0.02), 0.047, "lg_frog", 20, 0.68)
        for s in (-1, 1):
            ball3("FrogEyeBump", (s * 0.028, 0.113, -0.03), 0.018, "lg_frog", 14)
            tb("FrogEye", (s * 0.028, 0.115, -0.036), (s * 0.03, 0.116, -0.0495), 0.0125, "lg_belly", 14)
            tb("FrogPupil", (s * 0.029, 0.1155, -0.044), (s * 0.0302, 0.116, -0.0565), 0.006, "lg_ink", 10)
            sweep_tube("FrogLeg", smooth_path([(s * 0.045, 0.045, 0.03), (s * 0.085, 0.05, 0.0), (s * 0.075, 0.01, 0.035), (s * 0.095, -0.004, -0.02)], 4), 0.016, "lg_frog", 10, r1=0.009)
            sweep_tube("FrogArm", [(s * 0.035, 0.055, -0.035), (s * 0.05, 0.025, -0.055), (s * 0.048, -0.004, -0.062)], 0.0105, "lg_frog", 10, r1=0.008)
            for k in (-1, 0, 1):
                tb("FrogToe", (s * 0.093, 0.0, -0.018), (s * 0.1 + k * 0.014, -0.003, -0.042), 0.005, "lg_frog", 7)
        sweep_tube("FrogMouth", [(0.041 * math.sin(t), 0.08 - 0.005 * math.cos(t * 2), -0.021 - 0.0475 * math.cos(t)) for t in [-1.0 + 2.0 * i / 12 for i in range(13)]], 0.0028, "lg_ink", 6)
        hoop("FrogCrown", [(0.0, 0.022), (0.0, 0.026), (0.018, 0.028), (0.018, 0.0245)], (0, 0.115, -0.004), "y", "lg_crown", 24)
        for k in range(6):
            a = k * math.pi / 3
            tb("FrogCrown", (0.0262 * math.cos(a), 0.13, -0.004 + 0.0262 * math.sin(a)), (0.031 * math.cos(a), 0.157, -0.004 + 0.031 * math.sin(a)), 0.011, "lg_crown", 8, r1=0.001)
    for (x, y, z, dx, dy, dz, r, sd) in ((-1.2, 0.4, 0.12, -0.04, 0.16, 0.13, 0.05, 1), (-0.5, 0.42, -0.1, 0.06, 0.18, -0.12, 0.045, 2), (0.45, 0.32, 0.3, 0.03, 0.22, 0.08, 0.04, 3)):     # stubs
        a, b = Vector((x, y, z)), Vector((x + dx, y + dy, z + dz))
        d = (b - a).normalized()
        limb3("LogStub", [tuple(a - d * 0.05), tuple(a.lerp(b, 0.5)), tuple(b)], r, r * 0.8, 70 + sd, sides=14)
        tb("StubCut", tuple(b - d * 0.01), tuple(b + d * 0.008), r * 0.7, "lg_cut", 16)
    for (x, z, sd) in ((-1.3, -0.42, 1), (0.95, 0.66, 2), (-0.2, -0.42, 3)):
        lg_fern((x, 0.0, z), sd)
    T = [(-0.95, 0.43, 0.1), (-0.85, 0.5, 0.075), (-0.68, 0.42, 0.12), (0.6, -0.14, 0.1), (0.7, -0.2, 0.07)]
    toadstools(T, 9)
    rnd = random.Random(3)
    for (x, z, h) in T:
        pass
    for k in range(40):
        x, z = 0.08 + 0.06 * 0 + rnd.gauss(0.0, 0.09), rnd.gauss(0.1, 0.16)
        leaf3("Chip", (x, 0.012, z), rnd.uniform(0, 360), rnd.uniform(0, 20), rnd.uniform(0.02, 0.045), 0.018, "lg_cut", 0.2, 0.1, n=2, t=0.004)
    for (x, z, h, k) in ((-1.6, 0.36, 0.28, 1), (0.2, 0.58, 0.26, 2), (1.5, -0.1, 0.24, 3)):
        weeds((x, -0.004, z), 8, h, 8030 + k, r=0.045)
    col_parts([box_pts(-1.7, -0.15, 0.0, 0.5, -0.25, 0.25), box_pts(0.05, 1.6, 0.0, 0.44, 0.0, 0.5)])
