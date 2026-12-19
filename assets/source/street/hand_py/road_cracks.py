# road_cracks: a run of cracked road. One long crack and its branches, black tar snakes from the last time
# anybody cared, two patches broken up like crocodile skin, weeds, and a hopscotch court that ends in it.
COLORS.update(roles({"rc_crk": "black", "rc_tar": "gunmetal", "rc_bed": "stone_dk", "rc_pl": "asphalt", "rc_pl2": "concrete_dk", "rc_side": "gunmetal", "rc_ch": "paper", "rc_chp": "pink", "rc_grit": "stone_dk", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "rc_ant": "black", "rc_st": "stone"}))


def rc_gator(cx, cz, rx, rz, seed):
    """A patch broken into close-fitting plates: jittered cells, each shrunk from its neighbors."""
    rnd = random.Random(seed)
    blot("GatorBed", (cx, -0.004, cz), rx, rz, seed, "rc_bed", 0.0115, 0.18, 84)
    s = 0.185
    nx, nz = int(rx / s) + 1, int(rz / s) + 1
    J = {(i, j): (cx + (i + (0.5 if j % 2 else 0)) * s + rnd.uniform(-0.3, 0.3) * s, cz + j * s + rnd.uniform(-0.28, 0.28) * s) for i in range(-nx - 1, nx + 2) for j in range(-nz - 1, nz + 2)}
    for i in range(-nx - 1, nx + 1):
        for j in range(-nz - 1, nz + 1):
            P = [J[(i, j)], J[(i + 1, j)], J[(i + 1, j + 1)], J[(i, j + 1)]]
            m = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4)
            d = math.hypot((m[0] - cx) / rx, (m[1] - cz) / rz)
            if d > 0.86 or rnd.random() < 0.1 + 0.15 * (d > 0.6):
                continue
            Q = [(m[0] + (p[0] - m[0]) * 0.89, m[1] + (p[1] - m[1]) * 0.89) for p in P]
            if rnd.random() < 0.4:
                Q = Q[:3] if rnd.random() < 0.5 else Q
            broken_slab("Plate", Q[::-1], 0.022 + rnd.uniform(0, 0.012), "rc_pl" if rnd.random() < 0.8 else "rc_pl2", "rc_side", seed + i * 7 + j, (0, -0.002, 0), tip=0, lean=0, edge=0.007)


def road_cracks():
    at()
    crack3("Crack", [(-3.5, -0.3), (-2.6, -0.02), (-1.9, -0.12), (-1.1, 0.16), (-0.4, 0.08), (0.5, 0.3), (1.5, 0.24), (2.3, 0.5), (3.5, 0.42)], 0.034, 1, "rc_crk", h=0.0075)
    for k, (P, w) in enumerate((([(-1.9, -0.12), (-2.2, -0.6), (-2.1, -1.0), (-2.7, -1.5)], 0.022), ([(-0.4, 0.08), (-0.1, 0.5), (0.25, 0.8), (0.5, 1.55)], 0.022), ([(1.5, 0.24), (1.9, -0.2), (2.05, -0.6), (2.6, -0.95)], 0.02), ([(2.3, 0.5), (2.6, 0.8), (3.1, 1.4)], 0.018),
                                 ([(-2.2, -0.6), (-1.8, -0.85), (-1.5, -1.3)], 0.013), ([(0.25, 0.8), (0.75, 0.85), (1.1, 1.15)], 0.013), ([(-2.6, -0.02), (-2.75, 0.35), (-3.1, 0.6)], 0.014), ([(0.5, 0.3), (0.65, -0.15), (0.5, -0.5)], 0.013))):
        crack3("Branch", P, w, 10 + k, "rc_crk", h=0.0075, taper=1)
    # tar snakes: poured, glossy fat, overlapping the crack they were meant to close
    for k, P in enumerate(([(-3.35, -0.62), (-2.9, -0.5), (-2.5, -0.66), (-2.0, -0.42), (-1.5, -0.5), (-1.0, -0.28), (-0.55, -0.34)], [(0.95, -0.75), (1.25, -0.5), (1.6, -0.62), (1.95, -1.2)], [(-1.75, 1.25), (-1.3, 1.05), (-0.85, 1.22), (-0.45, 1.4)])):
        S_ = smooth_path([(x, 0.0, z) for (x, z) in P], 9)
        R = []
        for i, p in enumerate(S_):
            p = Vector(p)
            d = (Vector(S_[min(len(S_) - 1, i + 1)]) - Vector(S_[max(0, i - 1)])).normalized()
            s = Vector((-d.z, 0, d.x))
            e = min(1.0, i / 2.5 + 0.25, (len(S_) - 1 - i) / 2.5 + 0.25)
            w = 0.05 * e * (1 + 0.3 * math.sin(i * 1.1 + k) * 0.6 + 0.25 * N3((p.x * 5, 0, p.z * 5), 1.0, k))
            R.append([tuple(p + s * w * u + Vector((0, y, 0))) for (u, y) in ((-1.0, -0.006), (-0.92, 0.008), (-0.6, 0.0148), (0, 0.0165), (0.6, 0.0148), (0.92, 0.008), (1.0, -0.006))])
        loft_rings("TarSnake", R, "rc_tar", sharp=70)
    rc_gator(-0.95, 0.72, 0.5, 0.36, 5)
    rc_gator(2.3, -0.02 + 0.02, 0.5, 0.4, 6)
    # hopscotch, seven squares and a splash
    def chalk(P, seed, w=0.017, mk="rc_ch"):
        rnd = random.Random(seed)
        n = max(3, int((Vector(P[1]) - Vector(P[0])).length / 0.05))
        a, b = Vector(P[0]), Vector(P[1])
        d = (b - a).normalized()
        s = Vector((-d.y, d.x))
        R = []
        for i in range(n + 1):
            p = a.lerp(b, i / n) + s * 0.006 * N3((i * 0.4, seed, 0), 1.0, seed)
            q0, q1 = w * rnd.uniform(0.55, 1.0), w * rnd.uniform(0.55, 1.0)
            R.append([(p.x - s.x * q0, -0.004, p.y - s.y * q0), (p.x - s.x * q0 * 0.9, 0.0068, p.y - s.y * q0 * 0.9), (p.x + s.x * q1 * 0.9, 0.0068, p.y + s.y * q1 * 0.9), (p.x + s.x * q1, -0.004, p.y + s.y * q1)])
        loft_rings("Chalk", R, mk, sharp=40)
    with sub((0.1, 0.0, -0.55), yaw=0):
        c = 0.34
        sq = [(0, 0), (1, 0), (2, -0.5), (2, 0.5), (3, 0)]
        sd = 0
        for q, (i, j) in enumerate(sq):
            x0, x1, z0, z1 = -1.02 + i * c, -1.02 + (i + 1) * c, -0.62 + (j - 0.5) * c, -0.62 + (j + 0.5) * c
            for E in (((x0, z0), (x0, z1)), ((x1, z0), (x1, z1)), ((x0, z0), (x1, z0)), ((x0, z1), (x1, z1))):
                sd += 1
                if sd in (5, 13, 14, 17, 10):       # shared edges
                    continue
                d = (Vector(E[1]) - Vector(E[0])) * 0.03
                chalk((tuple(Vector(E[0]) + d), tuple(Vector(E[1]) - d)), sd)
            text_mesh("ChalkNumber", str(q + 1), 0.19, lambda u, v, w, x=(x0 + x1) / 2, z=(z0 + z1) / 2: (x - v, 0.0 + w, z - u), 0.007, "rc_chp" if q % 2 else "rc_ch", bold=0.02, res=4)
    with sub((-0.74 + 0.02, 0.0, -1.19), yaw=20):        # the marker stone
        revolve("MarkerStone", [(-0.004, 0.0), (0.0, 0.028), (0.01, 0.033), (0.019, 0.024), (0.021, 0.0)], (0, 0, 0), "y", "rc_st", 14, deform=lambda p, i=0, k=0: (p[0] * 1.25, p[1], p[2] * (1 + 0.1 * math.sin(i))))
    with sub((0.72, 0.0, -1.18), yaw=62):        # chalk left behind
        tb("ChalkStick", (-0.035, 0.0115, 0), (0.035, 0.0115, 0), 0.0115, "rc_chp", 14)
        tb("ChalkStick", (0.0, 0.0115, 0.06), (0.04, 0.0115, 0.075), 0.0115, "rc_ch", 14)
    for k, (x, z, h) in enumerate(((-3.0, -0.14, 0.24), (-1.5, 0.04, 0.2), (0.05, 0.2, 0.27), (1.1, 0.28, 0.2), (3.0, 0.46, 0.26), (-2.15, -0.8, 0.22), (0.33, 1.05, 0.22), (2.0, -0.45, 0.18), (2.85, 1.1, 0.2), (-0.7, 0.85, 0.18), (2.45, 0.1, 0.22))):
        weeds((x, 0.0, z), 8, h, 6310 + k, r=0.04)
    for k, (x, z) in enumerate(((-1.2, 0.5), (2.6, 0.2), (-2.4, -1.2), (0.6, 0.6))):
        grit3("Crumb", (x, 0.0, z), 0.05, 0.4, 9, 70 + k, ("rc_side", "rc_grit", "rc_pl"), 0.01, 0.026)
