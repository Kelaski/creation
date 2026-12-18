# crate_pile: a lost shipment. Four nailed crates; the open one is full of straw and rubber ducks, two
# of which got away. Stencils that disagree with each other, a crowbar on the job. The old collision.
COLORS.update(roles({"cr_w": "wood", "cr_f": "wood_dk", "cr_g": "stone_dk", "cr_in": "soil", "cr_ink": "black", "cr_red": "red_dk", "cr_str": "wall_mustard", "cr_str2": "caramel", "cr_dk": "amber",
                     "cr_bk": "orange", "cr_eye": "black", "cr_bar": "navy", "cr_pap": "paper"}))


def cr_crate(c, s, h, yaw, n, seed, top=True, brace=True, gone=None):
    """A crate s wide and h high: boards nailed inside a batten frame, dark between them."""
    with sub(c, yaw=yaw):
        b = s / 2 - 0.02       # outer face of the boards
        t = 0.014
        if top:
            rb("CrateDark", -b + t + 0.001, b - t - 0.001, 0.03, h - 0.04, -b + t + 0.001, b - t - 0.001, 0.002, "cr_in")
        for q in range(4):
            with sub((0, 0, 0), yaw=90 * q):
                e = b if q % 2 == 0 else b - t
                H = h - 0.018 if top else h
                for k in range(n):
                    if gone == (q, k):
                        continue
                    y = (k + 0.5) * H / n
                    board("Plank", (-e, y, -b + t / 2), (e, y, -b + t / 2), H / n - 0.005, t, (0, 0, -1), "cr_w", "cr_g", seed * 7 + q * 5 + k, 0.0, L=0.1, r=0.003)
                f = s / 2 if q % 2 == 0 else s / 2 - 0.02
                for sg in (-1, 1):
                    board("Batten", (sg * (f - 0.032), 0.0, -s / 2 + 0.01), (sg * (f - 0.032), H, -s / 2 + 0.01), 0.064, 0.02, (0, 0, -1), "cr_f", "cr_g", seed + q * 3 + sg, -0.1, r=0.003, nails=(0.05, H - 0.05))
                for y in (0.034, H - 0.034):
                    board("Rail", (-f + 0.066, y, -s / 2 + 0.01), (f - 0.066, y, -s / 2 + 0.01), 0.064, 0.0185, (0, 0, -1), "cr_f", "cr_g", seed + q * 3 + y * 9, -0.1, r=0.003)
                if brace and q % 2:
                    a = Vector((-f + 0.1, 0.1, -s / 2 + 0.0105))
                    d = Vector((f - 0.1, H - 0.1, -s / 2 + 0.0105))
                    board("Brace", tuple(a), tuple(d), 0.055, 0.0175, (0, 0, -1), "cr_f", "cr_g", seed + q, -0.1, r=0.003)
        if top:
            m = max(4, round(s / 0.12))
            for k in range(m):
                x = -s / 2 + (k + 0.5) * s / m
                board("LidPlank", (x, h - 0.009, -s / 2 - 0.008), (x, h - 0.009, s / 2 + 0.008), s / m - 0.006, 0.018, (0, 1, 0), "cr_w", "cr_g", seed * 5 + k, 0.05, r=0.003, nails=(0.03, s - 0.015))


def cr_text(s, size, x, y, z, mk="cr_ink"):
    text_mesh("Stencil", s, size, lambda u, v, w: (x - u, y + v, z - w), 0.0065, mk, bold=0.02, res=3)


def cr_arrow(x, y, z, k, up=1):
    weld(slab("Arrow", [(-0.012 * k, 0), (0.012 * k, 0), (0.012 * k, 0.05 * k * up), (0.032 * k, 0.05 * k * up), (0, 0.09 * k * up), (-0.032 * k, 0.05 * k * up), (-0.012 * k, 0.05 * k * up)], lambda u, v, w: (x + u, y + v, z - w), -0.001, 0.0065, "cr_ink"))


def cr_duck(c, yaw=0, pitch=0, roll=0, k=1.0):
    with sub(c, yaw=yaw, pitch=pitch, roll=roll):
        def body(p, i=0, j=0):
            x, y, z = p
            tail = max(0.0, z / (0.062 * k))
            return (x * (1 - 0.35 * tail * tail), y + 0.03 * k * tail ** 2.5, z * 1.28)
        revolve("Duck", [(0.0, 0.0), (0.0, 0.03 * k), (0.008 * k, 0.046 * k), (0.026 * k, 0.054 * k), (0.044 * k, 0.047 * k), (0.056 * k, 0.03 * k), (0.061 * k, 0.0)], (0, 0, 0), "y", "cr_dk", 26, deform=body)
        hc = Vector((0, 0.083 * k, -0.032 * k))
        R = 0.036 * k
        revolve("DuckHead", [(-R + 2 * R * i / 10, R * math.sqrt(max(0.0, 1 - (-1 + i / 5) ** 2))) for i in range(11)], tuple(hc), "y", "cr_dk", 22)
        loft_rings("DuckBill", [[(w * math.cos(a), hc.y - 0.006 * k + h_ * math.sin(a) + dy, hc.z - z) for a in [2 * math.pi * i / 16 for i in range(16)]]
                                for (z, w, h_, dy) in ((0.026 * k, 0.015 * k, 0.009 * k, 0), (0.04 * k, 0.016 * k, 0.0065 * k, 0), (0.051 * k, 0.015 * k, 0.005 * k, 0.003 * k), (0.056 * k, 0.008 * k, 0.003 * k, 0.005 * k))], "cr_bk", sharp=70)
        for s in (-1, 1):
            n = Vector((s * 0.56, 0.28, -0.78)).normalized()
            tb("DuckEye", tuple(hc + n * R * 0.9), tuple(hc + n * (R + 0.003)), 0.0068 * k, "cr_eye", 14)


def crate_pile():
    at()
    # the big one, its arrow pointing the wrong way
    with sub((-0.35, 0, 0), yaw=6):
        cr_crate((0, 0, 0), 0.8, 0.62, 0, 4, 1)
        cr_text("FRAGILE", 0.085, 0.0, 0.335, -0.38, "cr_red")
        cr_text("(PROBABLY)", 0.045, 0.0, 0.26, -0.38)
        cr_text("THIS END UP", 0.045, 0.0, 0.175, -0.38)
        for x in (-0.235, 0.255):
            cr_arrow(x, 0.31, -0.38, 1.5, -1)
        with sub((0, 0, 0), yaw=180):
            cr_text("4,000", 0.1, 0.0, 0.33, -0.38)
            cr_text("RUBBER DUCKS", 0.052, 0.0, 0.23, -0.38)
    with sub((-0.4, 0.62, 0.05), yaw=-14):
        cr_crate((0, 0, 0), 0.46, 0.3, 0, 2, 2, brace=False)
        cr_text("MORE", 0.05, 0.0, 0.158, -0.21, "cr_red")
        cr_text("DUCKS", 0.05, 0.0, 0.088, -0.21, "cr_red")
    # the open one
    with sub((0.55, 0, -0.25), yaw=-8):
        cr_crate((0, 0, 0), 0.6, 0.5, 0, 4, 3, top=False, gone=(0, 3))
        rb("CrateFloor", -0.264, 0.264, 0.006, 0.03, -0.264, 0.264, 0.002, "cr_f")
        cr_text("DUCKS", 0.09, 0.0, 0.2, -0.28)
        o = revolve("StrawHeap", [(0.03, 0.0), (0.03, 0.2), (0.28, 0.258), (0.36, 0.25), (0.4, 0.2), (0.43, 0.1), (0.435, 0.0)], (0, 0, 0), "y", "cr_str", 32,
                    deform=lambda p, i=0, k=0: (max(-0.255, min(0.255, p[0] * 1.35)), p[1] + 0.05 * N3((p[0] * 9, 0, p[2] * 9), 1.0, 4), max(-0.255, min(0.255, p[2] * 1.35))), sharp=70)
        rnd = random.Random(7401)
        for k in range(64):
            a, q = rnd.uniform(0, 6.28), rnd.uniform(0.02, 0.2)
            x, z = q * math.cos(a), q * math.sin(a)
            y = 0.435 - 0.6 * q * q / 0.28 * 0.28
            b = rnd.uniform(0, 6.28)
            l = rnd.uniform(0.06, 0.11)
            sweep_tube("Straw", [(x, y - 0.05, z), (x + l * 0.5 * math.cos(b), y + 0.015, z + l * 0.5 * math.sin(b)), (x + l * math.cos(b), y + rnd.uniform(-0.01, 0.045), z + l * math.sin(b))], 0.0032, rnd.choice(("cr_str", "cr_str2")), 5)
        for (x, y, z, yw, pt, rl, k) in ((-0.13, 0.415, -0.13, 20, 0, 6, 1.15), (0.08, 0.425, -0.15, -25, -6, -8, 1.15), (-0.02, 0.435, 0.02, 5, 0, 0, 1.25), (0.16, 0.41, 0.04, -60, 12, 0, 1.1), (-0.16, 0.41, 0.1, 80, 0, 14, 1.1), (0.06, 0.41, 0.17, 160, 0, 0, 1.15)):
            cr_duck((x, y, z), yw, pt, rl, k)
        # straw hanging out where the top board is gone
        for k in range(12):
            x = -0.2 + k * 0.036 + rnd.uniform(-0.01, 0.01)
            sweep_tube("Straw", [(x, 0.385, -0.22), (x + 0.01, 0.395, -0.29), (x + rnd.uniform(-0.02, 0.02), 0.37 - rnd.uniform(0, 0.05), -0.325)], 0.0032, rnd.choice(("cr_str", "cr_str2")), 5)
    # the one being opened: lid pried up, crowbar in the gap
    with sub((0.55, 0, 0.52), yaw=24):
        cr_crate((0, 0, 0), 0.5, 0.4, 0, 3, 4, brace=False)
        with sub((0, 0, 0), yaw=180):
            cr_text("NOT", 0.055, 0.0, 0.235, -0.23, "cr_red")
            cr_text("DUCKS", 0.055, 0.0, 0.165, -0.23, "cr_red")
        sweep_tube("Crowbar", smooth_path([(0.05, 0.409, -0.2), (0.05, 0.409, 0.1), (0.05, 0.409, 0.2), (0.05, 0.425, 0.228), (0.05, 0.455, 0.23), (0.05, 0.47, 0.205)], 4), 0.009, "cr_bar", 10)
    # two that got away, and the missing board
    cr_duck((0.12, 0.0, -0.62), 35, 0, 0, 1.15)
    cr_duck((-0.02, 0.0, -0.72), 60, 0, 0, 1.15)
    with sub((0.75, 0, -0.69), yaw=78):
        board("Loose", (0, 0.007, -0.2), (0, 0.007, 0.2), 0.11, 0.014, (0, 1, 0), "cr_w", "cr_g", 91, 0.05, nails=(0.03, 0.37))
    for (x, z, h, k) in ((-0.88, 0.3, 0.28, 1), (0.1, 0.66, 0.26, 2), (-0.85, -0.35, 0.2, 3)):
        weeds((x, 0.0, z), 6, h, 7410 + k)
    col_parts([box_pts(-0.78, 0.08, 0.0, 0.64, -0.43, 0.43), box_pts(-0.65, -0.15, 0.64, 0.95, -0.2, 0.3),
               box_pts(0.23, 0.87, 0.0, 0.5, -0.57, 0.07), box_pts(0.28, 0.82, 0.0, 0.44, 0.25, 0.79)])
