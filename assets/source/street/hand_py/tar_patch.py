# tar_patch: three generations of road repair on top of each other, rolled edges and sealed seams. Somebody
# walked across the last one while it was wet, and left a shoe in it.
COLORS.update(roles({"tp_old": "stone_dk", "tp_mid": "asphalt", "tp_new": "gunmetal", "tp_seal": "black", "tp_crk": "black", "tp_print": "black", "tp_grit": "stone_dk", "tp_shoe": "red", "tp_sole": "paper", "tp_lace": "paper", "tp_in": "wood_dk", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss"}))


def tp_patch(base, x0, x1, z0, z1, h, mk, seed, yaw=0.0):
    """A patch of asphalt rolled flat: rounded corners, a soft lumpy edge."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    P = rrect(-(x1 - x0) / 2, (x1 - x0) / 2, -(z1 - z0) / 2, (z1 - z0) / 2, 0.09, 5)
    Q = []
    for i in range(len(P)):
        a, b = Vector(P[i]), Vector(P[(i + 1) % len(P)])
        n = max(1, round((b - a).length / 0.07))
        Q += [a.lerp(b, j / n) for j in range(n)]
    with sub((cx, 0, cz), yaw=yaw):
        R = []
        for (off, y) in ((0.012, -0.006), (0.006, h * 0.55), (-0.012, h * 0.9), (-0.045, h)):
            ring = []
            for p in Q:
                d = Vector((p.x / max(abs(x1 - x0), 0.1), p.y / max(abs(z1 - z0), 0.1))).normalized()
                w = off + 0.016 * N3((p.x * 4 + seed, 0, p.y * 4), 1.0, seed) + 0.006 * N3((p.x * 15, 1, p.y * 15), 1.0, seed)
                ring.append((p.x + d.x * w, y, p.y + d.y * w))
            R.append(ring)
        return loft_rings(base, R, mk, sharp=60)


def tp_snake(P, w, seed, y, mk="tp_seal"):
    """A poured bead of sealer, fat and rounded."""
    S_ = smooth_path([(x, 0.0, z) for (x, z) in P], 9)
    R = []
    for i, p in enumerate(S_):
        p = Vector(p)
        d = (Vector(S_[min(len(S_) - 1, i + 1)]) - Vector(S_[max(0, i - 1)])).normalized()
        s = Vector((-d.z, 0, d.x))
        e = min(1.0, i / 2.5 + 0.25, (len(S_) - 1 - i) / 2.5 + 0.25)
        ww = w * e * (1 + 0.5 * N3((p.x * 5, 0, p.z * 5), 1.0, seed))
        R.append([tuple(p + s * ww * u + Vector((0, q, 0))) for (u, q) in ((-1.0, -0.006), (-0.93, y * 0.6), (-0.6, y * 0.93), (0, y), (0.6, y * 0.93), (0.93, y * 0.6), (1.0, -0.006))])
    loft_rings("Seal", R, mk, sharp=70)


TP_SOLE = [(0.0, -0.15), (0.034, -0.14), (0.052, -0.1), (0.051, -0.05), (0.04, 0.0), (0.035, 0.05), (0.038, 0.095), (0.028, 0.128), (0.0, 0.138), (-0.028, 0.128), (-0.036, 0.095), (-0.031, 0.05), (-0.033, 0.0), (-0.04, -0.05), (-0.039, -0.1), (-0.026, -0.14)]


def tp_outline(m=1, k=3):
    o = [(a * m, 0, b) for (a, b) in TP_SOLE]
    return [(p[0], p[2]) for p in smooth_path(o + o[:1], k)[:-1]]


def tp_print_(x, z, yaw, m, y):
    """A shoe print pressed into tar: its squeezed-up edge and the tread."""
    with sub((x, y, z), yaw=yaw):
        R = [[(a * f, h, b * f2) for (f, f2, h) in ((1.14, 1.05, -0.004), (1.1, 1.035, 0.0085), (0.94, 0.975, 0.0085), (0.88, 0.95, -0.004))] for (a, b) in tp_outline(m, 2)]
        loft_rings("Print", R + [R[0]], "tp_print", cap=False, sharp=40)
        for k in range(7):
            if k == 4:
                continue
            b = -0.11 + 0.033 * k
            w = 0.027 if k < 4 else 0.019
            rb("PrintTread", -w + 0.004 * m, w + 0.004 * m, -0.003, 0.0072, b - 0.006, b + 0.006, 0.001, "tp_print")


def tp_shoe():
    sole = tp_outline()
    dip = lambda b, z0, d: max(0.0, min(1.0, (z0 - b) / d))
    loft_rings("ShoeSole", [[(a * f, y, b * f) for (a, b) in sole] for (y, f) in ((-0.008, 0.97), (0.006, 1.0), (0.026, 1.0), (0.03, 0.975))], "tp_sole", sharp=45)
    loft_rings("ShoeUpper", [[(a * 0.96, 0.022, b * 0.965) for (a, b) in sole],
                             [(a * 0.96, 0.05 - 0.006 * dip(b, -0.04, 0.1), b * 0.955) for (a, b) in sole],
                             [(a * 0.9, 0.08 - 0.02 * dip(b, 0.0, 0.12), b * 0.9 + 0.006) for (a, b) in sole],
                             [(a * 0.8, 0.108 - 0.036 * dip(b, 0.03, 0.11), b * 0.74 + 0.026) for (a, b) in sole],
                             [(a * 0.74, 0.13 - 0.042 * dip(b, 0.05, 0.1), b * 0.53 + 0.054) for (a, b) in sole],
                             [(a * 0.63, 0.128 - 0.042 * dip(b, 0.05, 0.1), b * 0.46 + 0.056) for (a, b) in sole],
                             [(a * 0.62, 0.07, b * 0.44 + 0.056) for (a, b) in sole]], "tp_shoe", sharp=60)
    loft_rings("ShoeInside", [[(a * 0.6, y, b * 0.43 + 0.056) for (a, b) in sole] for y in (0.06, 0.077)], "tp_in", sharp=50)
    for k in range(4):
        z = -0.058 + 0.02 * k
        y = 0.0725 + 0.0085 * k
        for s in (-1, 1):
            tb("ShoeLace", (s * 0.026, y - 0.006, z), (-s * 0.024, y - 0.001, z + 0.016), 0.0046, "tp_lace", 8)
    for s in (-1, 1):
        sweep_tube("ShoeLace", smooth_path([(0, 0.098, 0.02), (s * 0.03, 0.112, 0.008), (s * 0.055, 0.08, -0.005), (s * 0.062, 0.04, -0.01), (s * 0.075, 0.004, -0.03)], 4), 0.0038, "tp_lace", 7)


def tar_patch():
    at()
    tp_patch("PatchOld", -1.46, 0.12, -1.16, 0.22, 0.012, "tp_old", 1, 1.5)
    tp_patch("PatchMid", -0.3, 1.46, -0.34, 1.16, 0.0235, "tp_mid", 2, -2)
    tp_patch("Trench", -1.34, 1.42, -0.76, -0.44, 0.037, "tp_new", 3, 1)
    for k, (P, w, y) in enumerate((([(-1.5, -1.12), (-0.95, -1.2), (-0.4, -1.14), (0.1, -1.2)], 0.036, 0.0215), ([(-1.5, -1.05), (-1.47, -0.9), (-1.44, -0.8)], 0.032, 0.0215), ([(-1.45, -0.36), (-1.5, -0.1), (-1.42, 0.24), (-1.0, 0.25), (-0.42, 0.2)], 0.034, 0.0215),
                                   ([(-0.32, 0.28), (-0.3, 0.75), (-0.26, 1.14), (0.35, 1.2), (0.95, 1.12), (1.45, 1.13)], 0.034, 0.033), ([(1.46, 1.0), (1.42, 0.5), (1.47, -0.05)], 0.032, 0.033))):
        tp_snake(P, w, k + 1, y)
    crack3("Crack", [(-1.3, 0.1), (-1.0, -0.1), (-0.85, -0.3), (-0.5, -0.42)], 0.014, 5, "tp_crk", h=0.02)
    crack3("Crack", [(-1.0, -0.1), (-0.7, -0.02), (-0.5, 0.12)], 0.01, 6, "tp_crk", h=0.02, taper=1)
    crack3("Crack", [(-1.2, -1.05), (-0.9, -0.92), (-0.6, -0.95), (-0.2, -0.85)], 0.013, 7, "tp_crk", h=0.02)
    for k in range(3):           # roller marks
        with sub((0.62, 0.0235, 0.02 + 0.95 * k / 2), yaw=-2):
            rb("RollerEdge", -0.72 + 0.06 * (k % 2), 0.7 - 0.09 * ((k + 1) % 2), -0.004, 0.0068, -0.0055, 0.0055, 0.002, "tp_new")
    # footprints: over the wet patch heading +x, the last one bare (a shoe's toe points to its own -z)
    for (x, z, m) in ((-0.1, 0.36, 1), (0.22, 0.64, -1), (0.52, 0.4, 1)):
        tp_print_(x, z, -88 - 4 * m, m, 0.0235)
    with sub((0.84, 0.0235, 0.68), yaw=-84, pitch=-6):
        tp_shoe()
    for k in range(10):          # strings of tar still holding it
        a = 2 * math.pi * k / 10
        p = Vector((0.155 * math.cos(a), 0.0, 0.065 * math.sin(a)))
        tb("TarString", (0.84 + p.x, 0.02, 0.68 + p.z), (0.84 + p.x * 0.78, 0.05, 0.68 + p.z * 0.6), 0.011, "tp_seal", 8, r1=0.004)
    with sub((1.18, 0.0235, 0.4), yaw=-86):
        blot("BareFoot", (0, -0.002, 0.035), 0.027, 0.06, 3, "tp_print", 0.0095, 0.1, 24)
        blot("BareFoot", (0.003, -0.002, -0.045), 0.037, 0.034, 5, "tp_print", 0.0095, 0.1, 24)
        for q in range(5):
            blot("BareToe", (-0.03 + 0.0155 * q, -0.002, -0.1 + 0.0034 * q * q), 0.0105 - 0.0011 * q, 0.0125 - 0.001 * q, q, "tp_print", 0.0095, 0.05, 14)
    for (x, z, h, k) in ((-1.38, 0.16, 0.2, 1), (-0.95, -0.14, 0.2, 2), (-0.5, -1.18, 0.18, 3), (1.46, -0.3, 0.22, 4)):
        weeds((x, 0.0, z), 7, h, 6410 + k, r=0.035)
    grit3("Crumb", (0.0, 0.0, 0.0), 1.2, 1.5, 22, 5, ("tp_grit", "tp_mid", "tp_new"), 0.01, 0.026, 0.8)
