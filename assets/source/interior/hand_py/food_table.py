# food_table: a round canteen table with its four stools on one steel spider: boomerang laminate worn
# through in the middle, a ribbed metal edge, spinning stool tops (one lost its seat), a lunch nobody
# came back to, a hand of cards left mid-game. Stools reach 0.72 m from the middle.
exec(open(ROOT + "assets/source/interior/hand_py/sofa.py", encoding="utf-8").read())      # puff() and piping()
COLORS.update(roles({"ft_top": "wall_cream", "ft_spot": "wall_sky", "ft_bare": "wood_lt", "ft_br": "wood", "ft_ch": "steel_lt", "ft_st": "steel", "ft_dk": "gunmetal", "ft_red": "red", "ft_redd": "red_dk", "ft_or": "orange", "ft_blue": "navy", "ft_pa": "paper",
                     "ft_bun": "caramel", "ft_pat": "wood_dk", "ft_let": "leaf_lt", "ft_che": "amber", "ft_fry": "wall_mustard", "ft_k": "black", "ft_foam": "wall_mustard", "ft_cola": "soil", "ft_card": "red_dk"}))


def ft_tray(c, yaw, mk):
    """A canteen tray: rounded, a raised lip, a hollow floor."""
    with sub(c, yaw=yaw):
        rr = []
        for (y, hx, hz, r_) in ((0.0, 0.17, 0.115, 0.03), (0.003, 0.178, 0.122, 0.034), (0.016, 0.196, 0.14, 0.04), (0.02, 0.2, 0.144, 0.042), (0.0215, 0.197, 0.141, 0.04), (0.0185, 0.191, 0.135, 0.038), (0.0085, 0.177, 0.121, 0.032), (0.0075, 0.17, 0.114, 0.028)):
            rr.append([(x, y, z) for (x, z) in dense_rrect(-hx, hx, -hz, hz, r_, 6, 2, 2)])
        o = loft_rings("Tray", rr, mk, sharp=50)


def food_table():
    at()
    R = 0.5
    T = 0.755
    # --- pedestal: a domed foot, the post, a spider under the top ---------------------------------------------------------------
    o = revolve("Foot", [(0.0, 0.0), (0.0, 0.3), (0.006, 0.305), (0.014, 0.3), (0.03, 0.22), (0.052, 0.11), (0.075, 0.062), (0.085, 0.056), (0.085, 0.0)], (0, 0, 0), "y", "ft_dk", 44)
    rust_on(o, "ft_dk", 5, 0.26, low=0.005, stain="soil", L=0.08)
    for k in range(4):
        a = math.pi / 2 * k
        hexbolt("FootBolt", (0.25 * math.cos(a), 0.0215, 0.25 * math.sin(a)), (0, 1, 0), 0.011, "rust")
    revolve("Post", [(0.08, 0.0), (0.08, 0.045), (0.69, 0.045), (0.69, 0.0)], (0, 0, 0), "y", "ft_ch", 26)
    revolve("Collar", [(0.17, 0.0), (0.17, 0.058), (0.175, 0.062), (0.225, 0.062), (0.23, 0.058), (0.23, 0.0)], (0, 0, 0), "y", "ft_dk", 28)
    revolve("TopPlate", [(0.68, 0.0), (0.68, 0.13), (0.69, 0.14), (0.718, 0.14), (0.718, 0.0)], (0, 0, 0), "y", "ft_dk", 30)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        beam("TopArm", (0.05 * math.cos(a), 0.7, 0.05 * math.sin(a)), (0.42 * math.cos(a), 0.7, 0.42 * math.sin(a)), [(-0.016, -0.017), (0.016, -0.017), (0.016, 0.017), (-0.016, 0.017)], (0, 1, 0), "ft_dk", v=None)
    # --- the top: ribbed metal band, laminate with boomerangs, worn bare where elbows were ------------------------------------------
    revolve("Underside", [(0.715, 0.0), (0.7155, R - 0.034), (0.722, R - 0.027), (0.74, R - 0.027), (0.74, 0.0)], (0, 0, 0), "y", "ft_br", 64)
    hoop("Edge", [(0.712, R - 0.016), (0.712, R - 0.004), (0.716, R), (0.7225, R), (0.7245, R - 0.0035), (0.728, R - 0.0035), (0.73, R), (0.7375, R), (0.7395, R - 0.0035), (0.743, R - 0.0035), (0.745, R), (0.752, R), (0.7575, R - 0.004), (0.759, R - 0.012), (0.757, R - 0.02), (0.745, R - 0.02)], (0, 0, 0), "y", "ft_ch", 64, sharp=45)
    top = revolve("Top", [(0.748, R - 0.016), (T, R - 0.016), (T, 0.0)], (0, 0, 0), "y", "ft_top", 64)
    densify(top, 0.045)
    r = rng(12)
    booms = []
    for k in range(26):                                          # boomerangs: two strokes off one elbow
        a, d = k * 2.39996, 0.47 * math.sqrt((k + 0.5) / 26)
        booms.append((d * math.cos(a), d * math.sin(a), r.uniform(0, 6.28)))

    def seg(px, pz, ax, az, bx_, bz):
        t = max(0.0, min(1.0, ((px - ax) * (bx_ - ax) + (pz - az) * (bz - az)) / ((bx_ - ax) ** 2 + (bz - az) ** 2)))
        return math.hypot(px - ax - t * (bx_ - ax), pz - az - t * (bz - az)), t

    def boom(p):
        best = -1.0
        for (x, z, a) in booms:
            if abs(p.x - x) > 0.06 or abs(p.z - z) > 0.06:
                continue
            for da in (0.95, -0.95):
                d, t = seg(p.x, p.z, x, z, x + 0.034 * math.cos(a + da), z + 0.034 * math.sin(a + da))
                best = max(best, 0.0095 * (1 - 0.55 * t) - d)
        return best
    fine(top, lambda p: -boom(p) if p.y > T - 0.001 else 9.0, 0.009, 0.006)
    wear_ = lambda p: 0.5 * N3(p, 5, 8) + 0.22 * N3(p, 14, 3) - 0.22 - 0.5 * abs(math.hypot(p.x, p.z) - 0.36)
    paint_rules(top, [("ft_br", lambda p, n: wear_(p) - 0.09, ["ft_top"]), ("ft_bare", lambda p, n: wear_(p), ["ft_top"]), ("ft_spot", lambda p, n: boom(p) if p.y > T - 0.001 else -1.0, ["ft_top"])])
    # --- four stools on their arms ---------------------------------------------------------------------------------------------------------
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        u = (math.cos(a), math.sin(a))
        X = lambda d, y: (d * u[0], y, d * u[1])
        o = sweep_tube("Arm", smooth_path([X(0.05, 0.2), X(0.3, 0.205), X(0.62, 0.2), X(0.7, 0.215), X(0.72, 0.26)], 4), 0.024, "ft_dk", 12)
        rust_on(o, "ft_dk", 30 + k, 0.3, stain="soil", L=0.1)
        c = (0.72 * u[0], 0.0, 0.72 * u[1])
        revolve("StoolPost", [(0.235, 0.0), (0.235, 0.0275), (0.3, 0.0275), (0.305, 0.0185), (0.4, 0.0185), (0.4, 0.0)], c, "y", "ft_ch", 18)
        if k == 2:                                                # the seat came off: its plate and a ring of rust
            revolve("StoolPlate", [(0.385, 0.0), (0.385, 0.062), (0.389, 0.065), (0.394, 0.062), (0.394, 0.0)], c, "y", "rust", 24)
            for j in range(4):
                b = a + math.pi / 2 * j + 0.3
                hexbolt("StoolScrew", (c[0] + 0.045 * math.cos(b), 0.393, c[2] + 0.045 * math.sin(b)), (0, 1, 0), 0.0065, "ft_st")
            continue
        tip = (3, 0, 0, -4)[k]
        with sub(c, pitch=tip if k else 0, roll=0 if k else tip):
            revolve("SeatPan", [(0.386, 0.0), (0.386, 0.07), (0.396, 0.14), (0.404, 0.158), (0.412, 0.163), (0.43, 0.163), (0.43, 0.0)], (0, 0, 0), "y", "ft_ch", 36)
            mk = "ft_red" if k % 2 else "ft_or"
            o = revolve("SeatPad", [(0.428, 0.0), (0.428, 0.158), (0.434, 0.167), (0.444, 0.169), (0.454, 0.162), (0.461, 0.145), (0.4635, 0.11), (0.46, 0.05), (0.457, 0.0)], (0, 0, 0), "y", mk, 36)
            densify(o, 0.05)
            ex = []
            if k == 1:                                            # split vinyl, foam coming up
                fine(o, lambda p, c=c: abs((p.x - c[0]) * 0.8 + (p.z - c[2]) * 0.6) - 0.02 if p.y > 0.45 else 9.0, 0.016, 0.02)
                ex = [("ft_foam", lambda p, n, c=c: 0.019 - abs((p.x - c[0]) * 0.8 + (p.z - c[2]) * 0.6 + 0.006 * math.sin(60 * (p.x - p.z))) - 0.3 * max(0.0, abs((p.z - c[2]) * 0.8 - (p.x - c[0]) * 0.6) - 0.06) if n.y > 0.5 else -1.0, [mk, "ft_redd"])]
            paint_rules(o, ex + [("ft_redd", lambda p, n, k=k: 0.6 * N3(p, 6, 50 + k) + 0.25 * N3(p, 18, 4) - 0.36, [mk])])
            for j in range(16):                                    # upholstery nails
                b = 2 * math.pi * j / 16
                ball3("SeatNail", (0.163 * math.cos(b), 0.42, 0.163 * math.sin(b)), 0.0058, "ft_ch", 6, 0.9, rings=3)
    # --- lunch: a burger, fries, a cup with its straw, the spill ----------------------------------------------------------------------------------
    ft_tray((-0.17, T - 0.0005, -0.13), 17, "ft_redd")
    ft_tray((0.2, T - 0.0005, 0.2), -38, "ft_blue")
    by = T + 0.0072
    b0 = (-0.235, by, -0.115)
    with sub(b0):
        revolve("Bun", [(0.0, 0.0), (0.0, 0.045), (0.006, 0.053), (0.018, 0.054), (0.022, 0.05), (0.022, 0.0)], (0, 0, 0), "y", "ft_bun", 26)
        revolve("Lettuce", [(0.02, 0.0), (0.02, 0.055), (0.0235, 0.061), (0.027, 0.055), (0.027, 0.0)], (0, 0, 0), "y", "ft_let", 40, deform=lambda p, i, k: (p[0], p[1] + 0.0035 * math.sin(math.atan2(p[2], p[0]) * 9) * (math.hypot(p[0], p[2]) > 0.05), p[2]))
        revolve("Patty", [(0.025, 0.0), (0.025, 0.05), (0.03, 0.056), (0.039, 0.056), (0.043, 0.05), (0.043, 0.0)], (0, 0, 0), "y", "ft_pat", 26)
        slab("Cheese", rrect(-0.047, 0.047, -0.047, 0.047, 0.004, 2), lambda u, v, w: (u, 0.0455 + w - 0.012 * max(0.0, max(abs(u), abs(v)) - 0.036) / 0.011, v), -0.002, 0.002, "ft_che")
        rr = [(0.046, 0.0), (0.046, 0.05), (0.051, 0.055), (0.061, 0.0535), (0.074, 0.043), (0.083, 0.025), (0.086, 0.0)]
        def bite(p, i, k):                                          # one honest bite out of the side
            d = math.hypot(p[0] - 0.058, p[2] + 0.02)
            if d < 0.026:
                q = (0.026 - d)
                return (p[0] - q, p[1], p[2] + q * 0.3)
            return p
        revolve("BunTop", rr, (0, 0, 0), "y", "ft_bun", 34, deform=bite)
        for j in range(12):
            t, d = j * 2.4, 0.034 * math.sqrt((j + 0.5) / 12)
            ball3("Sesame", (d * math.cos(t), 0.0855 - 0.0065 * (d / 0.034) ** 2, d * math.sin(t)), 0.0028, "ft_pa", 5, 0.6, rings=3)
    with sub((-0.08, by, -0.165), yaw=-12):                        # fry box: a real folded scoop
        rr = []
        for (y, hx, hz) in ((0.0075, 0.03, 0.017), (0.03, 0.035, 0.0195), (0.066, 0.041, 0.0235)):
            rr.append([(x, y + (0.02 * (1 - (x / 0.041) ** 2) * (z > 0) if y > 0.05 else 0.0), z) for (x, z) in dense_rrect(-hx, hx, -hz, hz, 0.008, 3, 4, 1)])
        o = obj_from("FryBox", skin(rr, closed=True, cap0=True), ["ft_red"], sharp=50)
        thicken(o, 0.0025)
        for j in range(15):
            x, z = -0.022 + 0.011 * (j % 5), -0.0085 + 0.0085 * (j // 5)
            beam("Fry", (x, 0.012, z), (x * 1.3 + r.uniform(-0.003, 0.003), 0.085 + r.uniform(-0.012, 0.022), z * 1.1), [(-0.0038, -0.0038), (0.0038, -0.0038), (0.0038, 0.0038), (-0.0038, 0.0038)], (1, 0, 0), "ft_fry")
    for (x, z, yw) in ((-0.15, -0.21, 30), (-0.02, -0.11, -20), (-0.135, -0.065, 75)):
        with sub((x, by, z), yaw=yw):
            rb("Fry", -0.03, 0.03, 0.0, 0.0078, -0.0039, 0.0039, 0.0005, "ft_fry")
    cp = (0.165, by, 0.235)
    with sub(cp):
        revolve("Cup", [(0.0, 0.0), (0.0, 0.031), (0.104, 0.0418), (0.104, 0.0)], (0, 0, 0), "y", "ft_pa", 28)
        revolve("CupStripe", [(0.035, 0.03), (0.035, 0.0415), (0.075, 0.0457), (0.075, 0.034)], (0, 0, 0), "y", "ft_red", 28)
        revolve("CupLid", [(0.104, 0.038), (0.103, 0.0485), (0.111, 0.05), (0.117, 0.047), (0.1175, 0.036), (0.113, 0.034), (0.113, 0.0)], (0, 0, 0), "y", "ft_ch", 28)
        sweep_tube("Straw", [(0.006, 0.03, 0.0), (0.004, 0.16, 0.0), (0.002, 0.166, 0.004), (-0.01, 0.185, 0.03)], 0.0038, "ft_red", 8)
    # a tipped cup and what ran out of it
    with sub((0.25, T + 0.0375, -0.14), yaw=-40, roll=87):
        revolve("Cup", [(-0.055, 0.0), (-0.055, 0.029), (0.055, 0.037), (0.055, 0.034), (-0.048, 0.026), (-0.048, 0.0)], (0, 0, 0), "y", "ft_or", 26)
    pts = []
    for j in range(40):
        t = 2 * math.pi * j / 40
        q = 1 + 0.2 * math.sin(3 * t + 1) + 0.12 * math.sin(5 * t)
        pts.append((0.135 + 0.085 * q * math.cos(t), -0.235 + 0.06 * q * math.sin(t)))
    rr = [[(0.135 + (x - 0.135) * k, T + y, -0.235 + (z + 0.235) * k) for (x, z) in pts] for (y, k) in ((-0.0003, 1.0), (0.005, 0.995), (0.0085, 0.96), (0.009, 0.8))]
    loft_rings("Spill", rr, "ft_cola", sharp=80)
    # the card game: a draw pile, four fans, one card on the floor
    with sub((-0.02, T, 0.07), yaw=11):
        for j in range(3):
            rb("Deck", -0.03, 0.03, 0.0 if j == 0 else 0.007 * j, 0.007 * (j + 1), -0.043 + 0.002 * (j % 2), 0.043 + 0.002 * (j % 2), 0.0005, "ft_card" if j == 2 else "ft_pa")
    for (cx, cz, yw, n, up) in ((-0.27, 0.16, 40, 4, False), (0.33, -0.02, -75, 3, True)):
        with sub((cx, T, cz), yaw=yw):
            for j in range(n):
                with sub((0.028 * (j - n / 2), 0.0065 * j, 0.004 * j), yaw=-13 * (j - n / 2)):
                    rb("Card", -0.03, 0.03, 0.0 if j == 0 else 0.0005, 0.0065, -0.043, 0.043, 0.0, "ft_pa" if up else "ft_card")
                    if up and j == n - 1:
                        slab("CardPip", [(0.0, -0.014), (0.011, 0.0), (0.0, 0.014), (-0.011, 0.0)], lambda u, v, w: (u, 0.0063 + w, v), 0.0, 0.0062, "ft_red")
    n = 12
    colhull(0, [(0.5 * math.cos(2 * math.pi * i / n), y, 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n) for y in (0.0, 0.76)])
    i = 1
    for k in (0, 1, 3):
        t = math.pi / 4 + math.pi / 2 * k
        x, z = 0.72 * math.cos(t), 0.72 * math.sin(t)
        colbox(i, x - 0.15, x + 0.15, 0.0, 0.46, z - 0.15, z + 0.15)
        i += 1
