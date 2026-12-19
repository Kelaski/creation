# sofa_b: the motel's couch, a 1962 lounge piece: a walnut slab frame on splayed legs, turquoise vinyl
# cushions welted in cream, cracked and patched with duct tape; a coin-operated massage box on the arm
# (OUT OF ORDER), one leg replaced by a stack of old guidebooks. 2 x 0.85 x 0.88 m, front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/sofa.py", encoding="utf-8").read())      # puff() and piping(), the cushion tools
COLORS.update(roles({"sb_v": "patina", "sb_lt": "patina_lt", "sb_dk": "green_deep", "sb_w": "caramel", "sb_wd": "wood_dk", "sb_cream": "wall_cream", "sb_tape": "steel_lt", "sb_foam": "wall_mustard", "sb_ch": "chrome",
                     "sb_br": "brass", "sb_blk": "black", "sb_red": "red_dk", "sb_paper": "paper", "sb_navy": "navy", "sb_grn": "green_dk", "sb_burn": "soil", "sb_st": "steel"}))


def sofa_b():
    at()
    v, lt, dk = "sb_v", "sb_lt", "sb_dk"

    def grain(o, seed):
        densify(o, 0.09)
        paint_rules(o, [("sb_wd", lambda p, n: math.sin(p.y * 95 + p.z * 60 + 7 * N3((p.x * 0.7, p.y * 4, p.z * 4), 1.3, seed)) - 0.84 + 0.3 * N3(p, 3, seed + 1), ["sb_w"])])
        return o

    def vinyl(o, seed, extra=(), L=0.06):
        """Sun-bleached on the top, cracked dark where it folds."""
        densify(o, L)
        paint_rules(o, list(extra) + [(lt, lambda p, n: N3(p, 3.0, seed) - 0.34 + 0.2 * max(0.0, n.y - 0.5), [v]),
                                      (dk, lambda p, n: 0.5 * N3(p, 5, seed + 4) + 0.3 * N3(p, 17, seed + 2) - 0.47, [v])])
        return o
    # --- the frame: two long rails, cross bars, slab arms on splayed, brass-shod legs ------------------------------------
    for (z, y) in ((-0.36, 0.225), (0.3, 0.205)):
        grain(rb("Rail", -0.9, 0.9, y - 0.04, y + 0.04, z - 0.0175, z + 0.0175, 0.008, "sb_w"), 3)
    for x in (-0.6, 0.0, 0.6):
        rb("Cross", x - 0.025, x + 0.025, 0.2, 0.235, -0.345, 0.285, 0.003, "sb_wd")
    for s in (-1, 1):
        # an arm: front and back posts lean, a paddle-shaped rest lies on both
        for (z0, z1, zt, broke) in ((-0.405, -0.36, -0.34, s > 0), (0.4, 0.31, 0.3, False)):
            y0 = 0.135 if broke else 0.045
            P = [(s * 0.945, y0, z0 + (z1 - z0) * (y0 / 0.3)), (s * 0.925, 0.3, z1), (s * 0.925, 0.585, zt)]
            rr = []
            for (p, hx, hz) in ((P[0], 0.014 + (0.006 if broke else 0), 0.016), (P[1], 0.022, 0.034), (P[2], 0.019, 0.024)):
                rr.append([(p[0] + a, p[1], p[2] + b) for (a, b) in dense_rrect(-hx, hx, -hz, hz, 0.011, 4, 1, 1)])
            o = loft_rings("Post", rr, "sb_w", sharp=45)
            if broke:
                with sub((P[0][0], 0.13, P[0][2])):          # the splintered stump
                    for k in range(7):
                        a = k * 0.9
                        tb("Splinter", (0.009 * math.cos(a), 0.012, 0.009 * math.sin(a)), (0.011 * math.cos(a), -0.012 - 0.007 * (k % 3), 0.011 * math.sin(a)), 0.0055, "sb_cream", 5, r1=0.0012)
            else:
                d = (Vector(P[0]) - Vector(P[1])).normalized()
                q = Vector(P[0])
                tb("Shoe", tuple(q - d * 0.03), tuple(q + d * 0.032), 0.023, "sb_br", 20, r1=0.0165)
                revolve("Glide", [(0, 0), (0, 0.016), (0.004, 0.018), (0.012, 0.016), (0.0165, 0.0)], (tuple(q + d * 0.032)[0], 0.0, tuple(q + d * 0.032)[2]), "y", "sb_blk", 16)
        out = [(-0.43, 0.03), (-0.415, 0.044), (-0.36, 0.052), (-0.2, 0.052), (0.05, 0.045), (0.28, 0.035), (0.4, 0.028), (0.425, 0.018)]
        rr = []
        for (z, w) in out:
            y = 0.59 + 0.03 * ((0.1 - z) / 0.53) ** 2 * (1 if z < 0.1 else 0.3)
            rr.append([(s * 0.925 + a, y + b, z) for (a, b) in dense_rrect(-w, w, -0.0135, 0.0135, 0.0105, 4, 1, 1)])
        grain(obj_from("ArmRest", skin(rr, closed=True, cap0=True, cap1=True), ["sb_w"], sharp=50), 8 + s)
        rb("ArmBar", s * 0.925 - 0.014, s * 0.925 + 0.014, 0.2, 0.24, -0.35, 0.31, 0.005, "sb_w")
    # the books under the broken leg
    y = 0.0
    for k, (w, d, h, mk, yw) in enumerate(((0.07, 0.095, 0.034, "sb_red", 8), (0.064, 0.088, 0.04, "sb_navy", -14), (0.06, 0.09, 0.027, "sb_grn", 20), (0.05, 0.075, 0.023, "sb_red", -5))):
        with sub((0.91, y, -0.362), yaw=yw):
            for (a, b) in ((0.0, 0.0075), (h - 0.0075, h)):
                rb("BookCover", -w, w, a, b, -d, d, 0.001, mk)
            rb("BookPages", -w + 0.004, w - 0.002, 0.0068, h - 0.0068, -d + 0.005, d - 0.005, 0.0, "sb_paper")
            rb("BookSpine", -w - 0.0065, -w + 0.0045, 0.0005, h - 0.0005, -d + 0.0005, d - 0.0005, 0.0012, mk)
        y += h
    # --- slats behind, then the cushions ---------------------------------------------------------------------------------
    for k in range(11):
        x = -0.8 + 0.16 * k
        if k == 7:
            continue
        tb("Slat", (x, 0.21, 0.3), (x, 0.79, 0.405), 0.011, "sb_w", 10)
    with sub((0.0, 0.795, 0.4065)):
        rr = [[(x, b * (1 - 0.25 * abs(x / 0.9) ** 3), c) for (b, c) in dense_rrect(-0.035, 0.035, -0.0135, 0.0135, 0.01, 4, 1, 1)] for x in (-0.905, -0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9, 0.905)]
        grain(obj_from("TopRail", skin(rr, closed=True, cap0=True, cap1=True), ["sb_w"], sharp=50), 5)
    for s in (-1, 1):                                        # ties the top rail to the arms
        tb("BackPost", (s * 0.885, 0.21, 0.303), (s * 0.885, 0.79, 0.4065), 0.0145, "sb_w", 14)
    dip = lambda x, z: 0.03 * math.exp(-((x / 0.14) ** 2 + (z / 0.15) ** 2))
    for k in range(3):
        c = (-0.578 + 0.578 * k, 0.323, -0.085)
        tilt = (0.0, 0.0, -1.4)[k]

        def put(p, c=c, t=math.radians(tilt)):
            return (p[0], p[1] + (p[0] - c[0]) * math.sin(t) - 0.02 * (p[2] + 0.085) / 0.33, p[2])
        ex = []
        if k == 0:                                           # a cigarette burn or three
            ex = [("sb_burn", lambda p, n, bx=bx, bz=bz, r=r: r - math.hypot(p.x - bx, p.z - bz) if n.y > 0.5 else -1.0, [v, lt, dk]) for (bx, bz, r) in ((-0.7, -0.22, 0.014), (-0.66, -0.26, 0.011), (-0.42, -0.3, 0.013))]
        o = puff("Seat", c, 0.283, 0.078, 0.325, 0.022, v, 31 + k, 0.016, dip if k != 1 else None, 7, put, 0.004, 60)
        if k == 0:
            for (bx, bz) in ((-0.68, -0.24), (-0.42, -0.3)):
                fine(o, lambda p, bx=bx, bz=bz: math.hypot(p.x - bx, p.z - bz) - 0.012 + (0.0 if p.y > 0.36 else 9.0), 0.012, 0.03)
        vinyl(o, 40 + 3 * k, ex)
        for y_ in (0.056, -0.056):
            piping("Welt", c, 0.2865, 0.3285, y_, "sb_cream", put, 0.0085, 0.06, 4)
    for k in range(3):                                       # the back cushions lean on the slats, channeled
        x0 = -0.578 + 0.578 * k
        ln = math.radians((10.3, 10.3, 14.5)[k])

        def lean(p, x0=x0, ln=ln, k=k):
            y_, w = p[1], p[2]
            return (x0 + p[0] + (0.03 * (y_ - 0.2) if k == 1 else 0.0), 0.398 + y_ * math.cos(ln) - w * math.sin(ln), 0.222 + w * math.cos(ln) + y_ * math.sin(ln) - (0.028 if k == 2 else 0.0))
        rings = []
        H = 0.4
        for (w, i) in ((0.062, 0.035), (0.06, 0.012), (0.045, 0.0), (0.0, -0.003), (-0.045, 0.0), (-0.06, 0.012)):
            rings.append([lean((a, b, w)) for (a, b) in dense_rrect(-0.283 + i, 0.283 - i, i, H - i, 0.045, 4, 14, 6)])
        for i in (0.03, 0.075, 0.125, 0.16):
            rr = []
            for (a, b) in dense_rrect(-0.283 + i, 0.283 - i, i, H - i, max(0.012, 0.045 - i), 4, 14, 6):
                e = (1 - (abs(a) / 0.283) ** 3) * (1 - (abs(b - H / 2) / (H / 2)) ** 3)
                ch = abs(math.sin((a + 0.283) / 0.0943 * math.pi / 1.0)) ** 0.5      # six upright channels
                rr.append(lean((a, b, -0.06 - 0.02 * e - 0.014 * ch * min(1, i / 0.06))))
            rings.append(rr)
        o = obj_from("BackCushion", skin(rings, closed=True, cap0=True, cap1=True), [v], sharp=62)
        ex = []
        if k == 2:                                           # torn: yellow foam shows through a three-cornered rip
            ex = [("sb_foam", lambda p, n: 0.05 - abs(p.x - 0.66) * 0.75 - abs(p.y - 0.66) * (0.9 if p.y < 0.66 else 1.8) + 0.02 * N3(p, 25, 2) if n.z < -0.3 else -1.0, [v, lt, dk])]
        vinyl(o, 60 + 5 * k, ex, 0.05)
        P = [lean((a, b, -0.053)) for (a, b) in dense_rrect(-0.286, 0.286, -0.003, H + 0.003, 0.048, 4, 4, 3)]
        sweep_tube("Welt", P, 0.0068, "sb_cream", 6, closed=True)
    # duct tape across the middle seat: two strips, pressed to its crown
    seat_y = lambda x, z: 0.323 + 0.078 + 0.016 * (1 - min(1, abs(x) / 0.283) ** 2.6) * (1 - min(1, abs(z + 0.085) / 0.325) ** 2.6) - 0.02 * (z + 0.085) / 0.33
    for (cx, cz, rot, hl, h) in ((0.03, -0.12, 0.5, 0.14, 0.0), (0.02, -0.1, -0.55, 0.11, 0.0065)):
        c_, s_ = math.cos(rot), math.sin(rot)
        lay(slab("Tape", [(-hl, -0.024), (hl, -0.024), (hl - 0.006, -0.008), (hl + 0.002, 0.006), (hl - 0.004, 0.024), (-hl, 0.024), (-hl + 0.006, 0.01), (-hl - 0.002, -0.006)], lambda u, v_, w: (u, v_, w), -0.004, 0.0085 + h, "sb_tape"),
            lambda u, v_, w, cx=cx, cz=cz, c_=c_, s_=s_: (cx + u * c_ - v_ * s_, seat_y(cx + u * c_ - v_ * s_, cz - (u * s_ + v_ * c_)) + w, cz - (u * s_ + v_ * c_)), 0.025)
    # --- the massage box on the left arm: coin slot, dial, a cord down the back --------------------------------------------
    with sub((-0.925, 0.6195, -0.2), yaw=0):
        rr = [[(a, y_, z) for (a, z) in rrect(-0.05 + i, 0.05 - i, -0.075 + i, 0.075 - i, 0.014, 5)] for (y_, i) in ((-0.006, 0.0), (0.052, 0.0), (0.06, 0.004), (0.063, 0.012))]
        loft_rings("CoinBox", rr, "sb_ch", sharp=40)
        slab("CoinPlate", rrect(-0.04, 0.04, 0.007, 0.05, 0.004, 3), lambda u, v_, w: (-u, v_, -0.075 - w), -0.003, 0.0065, "sb_red")
        text_mesh("CoinText", "MAGIC", 0.0135, lambda u, v_, w: (-u, 0.038 + v_, -0.0812 - w), 0.003, "sb_paper", bold=0.02)
        text_mesh("CoinText", "JIGGLES 5c", 0.0115, lambda u, v_, w: (-u, 0.02 + v_, -0.0812 - w), 0.003, "sb_paper", bold=0.02)
        rb("CoinSlot", -0.016, 0.016, 0.06, 0.0705, -0.036, -0.026, 0.002, "sb_blk")
        revolve("CoinKnob", [(0.055, 0.0), (0.055, 0.016), (0.072, 0.0145), (0.076, 0.011), (0.076, 0.0)], (0, 0, 0.022), "y", "sb_blk", 20)
        rb("KnobMark", -0.0015, 0.0015, 0.074, 0.0785, 0.01, 0.022, 0.0, "sb_paper")
    with sub((-0.925, 0.6245, -0.342), yaw=9, pitch=-5):       # the note lies in front of it
        rb("OutNote", -0.047, 0.047, -0.004, 0.0035, -0.03, 0.032, 0.0005, "sb_foam")
        for (t_, z_) in (("OUT OF", -0.004), ("JIGGLES", 0.0175)):
            text_mesh("OutText", t_, 0.0175, lambda u, v_, w, z_=z_: (-u, 0.0034 + w, -z_ + v_ ), 0.003, "sb_blk", bold=0.02)
        rb("NoteTape", -0.02, 0.024, -0.0115, 0.0105, 0.022, 0.044, 0.001, "sb_tape")
    sweep_tube("Cord", smooth_path([(-0.925, 0.63, -0.13), (-0.93, 0.615, -0.1), (-0.977, 0.6, -0.06), (-0.968, 0.5, 0.04), (-0.96, 0.3, 0.14), (-0.965, 0.1, 0.25), (-0.95, 0.011, 0.31), (-0.8, 0.0075, 0.36), (-0.62, 0.0075, 0.31), (-0.5, 0.0075, 0.37)], 5), 0.0055, "sb_blk", 7)
    rb("Plug", -0.5, -0.462, 0.0, 0.026, 0.357, 0.387, 0.005, "sb_blk")
    for q in (-1, 1):
        rb("PlugPin", -0.464, -0.44, 0.009, 0.0165, 0.372 + q * 0.007 - 0.0012, 0.372 + q * 0.007 + 0.0012, 0.0, "sb_br")
    colbox(0, -0.98, 0.98, 0.0, 0.88, -0.44, 0.44)
