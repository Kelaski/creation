# counter_b: the motel's front desk. Wine red vinyl buttoned in diamonds runs round its curved end, piped in
# brass, split open once and taped once; a walnut top with an inlaid line. On it a little roofed key board
# with most keys gone, the guest book with its pen on a chain, a bell, the phone off its hook and a card
# that lies about the vacancies. The clerk's side (+z): pigeonholes nobody empties, and behind the open
# bay's comic a baseball bat called DIPLOMACY. The small tools are counter.py's.
# 2.0 x 1.0 x 0.8 m, guests at -z.
exec(open(ROOT + "assets/source/interior/hand_py/counter.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"cb_v": "maroon", "cb_foam": "wall_mustard", "cb_tape": "steel_lt", "cb_w": "wood_dk", "cb_top": "wood", "cb_in": "cardboard", "cb_line": "wall_cream", "cb_hole": "soil", "cb_k": "black", "cb_br": "brass", "cb_pa": "paper",
                     "cb_dk": "gunmetal", "cb_red": "red", "cb_nv": "navy", "cb_gr": "green_deep", "cb_te": "bronze", "cb_or": "orange", "cb_ye": "amber", "cb_bat": "caramel", "cb_roof": "red_dk", "cb_ch": "steel_lt", "cb_sk": "sky",
                     "cb_pk": "pink", "cb_cr": "wall_cream", "cb_ring": "wood_dk"}))


def counter_b():
    at()
    T, ZB, ZF = 0.94, 0.33, -0.335                            # the top, the clerk's face, the board under the padding
    XL, XR, R = 0.945, -0.935, 0.33                           # the straight end (guest's left), the curved one, its radius
    W = "cb_w"
    V_ = Vector
    # --- the way round: from the back of the curved end, round it, along the front to the square end --------------------
    seg0, seg1 = ZB - (ZF + R), math.pi / 2 * R
    LEN = seg0 + seg1 + (XL - (XR + R))

    def way(s):
        """The point s along the front, and the way out from it."""
        if s < seg0:
            return V_((XR, 0, ZB - s)), V_((-1, 0, 0))
        if s < seg0 + seg1:
            a = (s - seg0) / R
            return V_((XR + R - R * math.cos(a), 0, ZF + R - R * math.sin(a))), V_((-math.cos(a), 0, -math.sin(a)))
        return V_((XR + R + s - seg0 - seg1, 0, ZF)), V_((0, 0, -1))

    def on(s, y, w):
        p, n = way(s)
        return (p.x + n.x * w, y, p.z + n.z * w)
    stops = [0.0] + [seg0 + seg1 * i / 10 for i in range(11)] + [LEN]

    def run(base, sec, mk, sharp=40):
        """A molding all the way round: sec (out, y)."""
        return loft_rings(base, [[on(s, y, w) for (w, y) in sec] for s in stops], mk, sharp=sharp)
    # --- the carcass -------------------------------------------------------------------------------------------------------
    plan = [(way(s)[0].x, way(s)[0].z) for s in stops] + [(XL, ZB)]
    o = loft_rings("Cabinet", [[(x, y, z) for (x, z) in plan] for y in (0.02, 0.897)], W, cap=False, sharp=20)
    noback(o, (0, 0, 1))
    densify(o, 0.25)
    o = cn_spots(o, "cb_in", [W], [((XL, 0.3, ZF + 0.02), 0.05), ((XL, 0.74, 0.3), 0.035)], 6)
    run("Skirting", [(-0.004, 0.0), (0.012, 0.0), (0.012, 0.085), (0.0095, 0.094), (0.004, 0.1), (-0.004, 0.103)], W, 35)
    run("KickRail", [(0.009, 0.07), (0.0185, 0.0725), (0.0215, 0.079), (0.0185, 0.0855), (0.009, 0.088)], "cb_br", 60)
    run("Cornice", [(-0.004, 0.868), (0.02, 0.868), (0.03, 0.874), (0.036, 0.884), (0.038, 0.8965), (-0.004, 0.8965)], W, 35)

    # --- the padding: diamonds of vinyl, creases from button to button ---------------------------------------------------
    Y0, Y1, DY = 0.108, 0.864, 0.1512
    n = round(LEN / 0.186)
    DX = LEN / n
    nx, ny = n * 8, 20

    def pad(s, y):
        A, B = s / DX + (y - Y0) / (2 * DY), s / DX - (y - Y0) / (2 * DY)
        pf = (abs(math.sin(math.pi * A)) * abs(math.sin(math.pi * B))) ** 0.42
        e = min(s, LEN - s, y - Y0, Y1 - y)
        return 0.004 + 0.011 * min(1.0, e / 0.02) + 0.036 * pf * min(1.0, 0.35 + e / 0.085)
    bm = bmesh.new()
    G = [[bm.verts.new(V3(on(LEN * i / nx, Y0 + (Y1 - Y0) * j / ny, pad(LEN * i / nx, Y0 + (Y1 - Y0) * j / ny)))) for i in range(nx + 1)] for j in range(ny + 1)]
    H = [[pad(LEN * i / nx, Y0 + (Y1 - Y0) * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            q = (G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i])
            low = H[j][i] + H[j + 1][i + 1] < H[j][i + 1] + H[j + 1][i]      # the deeper diagonal is the crease
            for t in (((0, 1, 2), (0, 2, 3)) if low else ((0, 1, 3), (1, 2, 3))):
                bm.faces.new([q[k] for k in t])
    bm.normal_update()
    mid = bm.faces[:][len(bm.faces) // 2]
    if b2g(mid.normal).z > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from("Padding", bm, ["cb_v"], sharp=75)
    at_s = lambda x: seg0 + seg1 + (x - (XR + R))             # s of a place along the straight front
    tx, ty = 0.335, 0.5                                       # the split, and what is inside
    tear = lambda p, *_n: 1 - math.hypot((p.x - tx + (p.y - ty) * 0.55) / 0.04, (p.y - ty) / 0.12) + 0.45 * N3(p, 15, 3) if p.z < -0.3 else -1.0
    fine(o, lambda p: 0.05 * tear(p), 0.022, 0.012)
    paint_rules(o, [("cb_foam", tear, ["cb_v"])])
    for (dx, dy, r, sd) in ((0.0, 0.0, 0.03, 2), (-0.028, 0.045, 0.022, 5), (0.026, -0.05, 0.02, 9)):      # wadding on its way out
        revolve("Wadding", [(-0.6, 0.0), (-0.4, 0.75), (0.1, 1.0), (0.6, 0.7), (0.8, 0.0)], (0, 0, 0), "z", "cb_foam", 12, sharp=80,
                deform=lambda p, i, k, r=r, sd=sd, dx=dx, dy=dy: (tx + dx + p[0] * r * (1 + 0.4 * N3((p[0] + sd, p[1], p[2]), 1.5, 3)), ty + dy + p[1] * r * (1 + 0.4 * N3((p[0], p[1] + sd, p[2]), 1.5, 1)), ZF - 0.04 - p[2] * r * 0.6))
    for m in range(1, 5):                                       # the buttons
        for k in range(n + 1):
            s, y = (k + (0.5 if m % 2 else 0.0)) * DX, Y0 + m * DY
            if not 0.03 < s < LEN - 0.03:
                continue
            p = V_(on(s, y, 0.0))
            if math.hypot(p.x - tx, (p.y - ty) * 0.7) < 0.07 and p.z < -0.3:
                continue
            lost = (m, k) in ((3, 7), (1, 10), (2, 3))
            nrm = way(s)[1]
            with sub(tuple(p), yaw=math.degrees(math.atan2(-nrm.x, -nrm.z))):
                if lost:                                        # a thread, and the button gone
                    sweep_tube("Thread", [(0, 0.004, -0.013), (0.003, -0.006, -0.026), (-0.004, -0.022, -0.028), (0.001, -0.036, -0.033)], 0.0018, "cb_pa", 4)
                    continue
                revolve("Button", [(-0.0125, 0.0), (-0.0125, 0.0145), (-0.0205, 0.012), (-0.0245, 0.0)], (0, 0, 0), "z", "cb_br", 10, sharp=80)
    for y in (Y0 + 0.001, Y1 - 0.001):                          # piping along both edges and down the ends
        sweep_tube("Piping", [on(s, y, 0.0125) for s in stops], 0.0085, "cb_br", 6)
    for s in (0.004, LEN - 0.004):
        sweep_tube("Piping", [on(s, y, 0.0125) for y in (Y0, Y1)], 0.0085, "cb_br", 8)
    sx = at_s(-0.16)                                            # and where somebody did mend it
    for (rot, hl, h) in ((0.62, 0.095, 0.0), (-0.7, 0.085, 0.0065)):
        c_, s_ = math.cos(rot), math.sin(rot)

        def put(u, v, w, c_=c_, s_=s_, h=h):
            a, b = sx + u * c_ - v * s_, 0.39 + u * s_ + v * c_
            return on(a, b, max(pad(a, b), 0.046) + w + h)
        lay(slab("Tape", [(-hl, -0.021), (hl, -0.021), (hl - 0.006, -0.007), (hl + 0.002, 0.006), (hl - 0.004, 0.021), (-hl, 0.021), (-hl + 0.006, 0.009), (-hl - 0.002, -0.006)], lambda u, v, w: (u, v, w), -0.004, 0.0115, "cb_tape"), put, 0.045)
    # the square end: a framed walnut panel
    for (mk, st, cp) in ((W, ((0.0, 0.0), (0.011, 0.002), (0.0145, 0.009), (0.0125, 0.02), (0.0065, 0.026), (-0.002, 0.034)), False), ("cb_top", ((-0.001, 0.028), (0.0065, 0.033), (0.0065, 0.052), (0.0125, 0.066)), True)):
        o = loft_rings("EndPanel", [[(XL + w, v, u) for (u, v) in rrect(-0.27 + i, 0.28 - i, 0.15 + i, 0.835 - i, 0.004, 1)] for (w, i) in st], mk, cap=cp, sharp=14 if cp else 40)
        noback(o, (-1, 0, 0))
        densify(o, 0.22)

    # --- the top: walnut, its nose rounded all the way, a cream line let into it ------------------------------------------
    r2 = 0.385

    def ins(d):
        """The top's outline, d in from its edge (equal counts for every d)."""
        x0, x1, z0, z1, ra, rc = XR - 0.053 + d, 0.988 - d, -0.39 + d, 0.39 - d, r2 - d, max(0.004, 0.02 - d)
        return [(x0, z1)] + [(x0 + ra - ra * math.cos(a), z0 + ra - ra * math.sin(a)) for a in [math.pi / 2 * i / 16 for i in range(17)]] + [(x1 - rc + rc * math.sin(a), z0 + rc - rc * math.cos(a)) for a in [math.pi / 2 * i / 3 for i in range(4)]] + [(x1, z1)]
    o = loft_rings("Top", [[(x, y, z) for (x, z) in ins(d)] for (y, d) in ((0.8965, 0.012), (0.8965, -0.003), (0.9, -0.0075), (0.908, -0.01), (0.924, -0.01), (0.9335, -0.0065), (0.938, -0.001), (0.9398, 0.004), (T, 0.008))], "cb_top", cap=False, sharp=45)
    for (base, d0, d1, mk) in (("TopBoard", 0.008, 0.052, "cb_top"), ("TopInlay", 0.052, 0.062, "cb_line"), ("TopBoard", 0.062, None, "cb_top")):
        o = plate(base, ins(d0), [ins(d1)[::-1]] if d1 else [], lambda u, v, w: (u, w, v), T - 0.01, T, mk, sharp=45)
        bm = bmesh.new()                                        # only its face shows
        bm.from_mesh(o.data)
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if b2g(f.normal).y < 0.9], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        if mk == "cb_top":
            densify(o, 0.3)

    # --- the clerk's side: a back plate with pigeonholes and an open bay -------------------------------------------------------
    ZD = ZB + 0.0065
    bay, pig = rrect(-0.875, 0.06, 0.15, 0.84, 0.006, 1), rrect(0.14, 0.895, 0.43, 0.84, 0.006, 1)
    o = plate("BackPlate", rrect(XR + 0.007, XL - 0.007, 0.1, 0.893, 0.004, 1), [bay[::-1], pig[::-1]], CB(ZB), -0.004, 0.0065, W, sharp=15)
    noback(o, (0, 0, -1))
    cn_spots(o, "cb_in", [W], [((0.1, 0.5, ZD), 0.03), ((-0.9, 0.2, ZD), 0.028)], 3)
    cn_liner(bay, ZB - 0.0042, -0.04, "cb_in")
    cn_liner(pig, ZB - 0.0042, 0.06, "cb_hole")
    bx("Toe", (0.005, 0.05, 0.2), (0.925, 0.05, 0.1), "cb_dk")
    cn_drawer(0.14, 0.895, 0.14, 0.385, ZD, "cb_top")
    cn_text("LOST + LOST", 0.032, 0.355, 0.335, ZD + 0.0215, "cb_cr", 1, name="DrawerText")
    cx = [0.14 + 0.755 * k / 4 for k in range(5)]
    ry = [0.43 + 0.41 * k / 3 for k in range(4)]
    for x in cx[1:4]:
        rb("PigeonWall", x - 0.005, x + 0.005, 0.4305, 0.8395, 0.061, ZB + 0.004, 0.0, "cb_top")
    for y in ry[1:3]:
        for k in range(4):
            rb("PigeonShelf", cx[k] + (0.005 if k else 0.0005), cx[k + 1] - (0.005 if k < 3 else 0.0005), y - 0.005, y + 0.005, 0.061, ZB - 0.003, 0.0, "cb_top")
    rooms = (("101", "102", "103", "104"), ("201", "202", "203", "204"), ("205", "BOSS", "EX", "BILLS"))
    for j in range(3):
        for k in range(4):
            x, y = (cx[k] + cx[k + 1]) / 2, ry[3 - j] if j else 0.84
            rb("RoomPlate", x - 0.031, x + 0.031, y - 0.0125 + (0.0195 if j == 0 else 0.0), y + 0.0125 + (0.0195 if j == 0 else 0.0), ZB - 0.002, ZB + 0.013, 0.0, "cb_br")
            cn_text(rooms[j][k], 0.0145, x, y + (0.0195 if j == 0 else 0.0), ZB + 0.013, "cb_k", 1, name="RoomText")
    rnd = random.Random(11)

    def letters(k, j, m, mk="cb_pa", lean=-18):
        """Post leaning in pigeonhole column k, row j (from the top)."""
        y = ry[2 - j] + 0.0055
        for q in range(m):
            with sub((cx[k] + 0.052 + 0.0165 * q, y, 0.24 + rnd.uniform(-0.02, 0.03)), roll=lean + rnd.uniform(-3, 3)):
                h = rnd.uniform(0.075, 0.092)
                rb("Letter", -0.0034, 0.0034, 0.0, h, -0.075, 0.07, 0.0, (mk, "cb_pa", "cb_cr")[q % 3])
                if q == m - 1:
                    rb("Stamp", -0.0105, -0.003, h - 0.028, h - 0.008, 0.044, 0.063, 0.0, "cb_red")
    letters(0, 0, 3)
    letters(2, 0, 2, "cb_sk")
    letters(0, 1, 2, "cb_pk", -24)
    letters(3, 2, 6, "cb_ye", -9)                               # the bills
    letters(3, 1, 1)
    with sub(((cx[1] + cx[2]) / 2, ry[1] + 0.039, 0.2), yaw=6):     # a rolled paper in 202
        revolve("NewsRoll", [(-0.11, 0.0), (-0.11, 0.032), (0.145, 0.032), (0.145, 0.026), (0.139, 0.0)], (0, 0, 0), "z", "cb_cr", 16)
        revolve("NewsBand", [(0.06, 0.03), (0.06, 0.0385), (0.085, 0.0385), (0.085, 0.03)], (0, 0, 0), "z", "cb_red", 16)
    ht = [(0.0, 0.0), (0.03, 0.03), (0.046, 0.054), (0.046, 0.074), (0.034, 0.088), (0.017, 0.087), (0.004, 0.074)]       # the ex: a heart, in two halves
    zig = [(0.004, 0.074), (0.012, 0.058), (0.0, 0.043), (0.01, 0.026), (0.0, 0.0)]
    for sg, rl, x_, half in ((1, -24, 0.004, ht + zig[1:-1]), (-1, 14, -0.004, [(0.0, 0.0)] + [(-a, b) for (a, b) in ht[1:]] + [(a - 0.006, b) for (a, b) in zig[1:-1]])):
        with sub(((cx[2] + cx[3]) / 2 + x_, ry[0] + 0.0065, 0.255), roll=rl):
            slab("HalfHeart", half, lambda u, v, w: (u, v, w), -0.005, 0.005, "cb_red")
    with sub(((cx[1] + cx[2]) / 2, ry[0] + 0.0055, 0.25), yaw=20):    # the boss has a mug
        cb_mug((0, 0, 0), "cb_or")

    # the bay: one shelf, the bat on two pegs above it
    SH, FL = 0.452, 0.1505
    rb("BayShelf", -0.874, 0.059, 0.434, SH, -0.035, 0.29, 0.002, "cb_top")
    a, b = V_((-0.8, 0.615, 0.262)), V_((0.005, 0.7, 0.262))
    dirn = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
    with sub(tuple(a), roll=dirn):
        revolve("Bat", [(0.0, 0.0), (0.004, 0.018), (0.02, 0.0285), (0.06, 0.033), (0.2, 0.034), (0.34, 0.03), (0.48, 0.021), (0.58, 0.0155), (0.78, 0.0135), (0.792, 0.0135), (0.8, 0.022), (0.812, 0.0225), (0.818, 0.016), (0.819, 0.0)], (0, 0, 0), "x", "cb_bat", 18, sharp=50)
        revolve("GripTape", [(0.6, 0.0125)] + [(0.602 + 0.022 * k + d_, q) for k in range(8) for (d_, q) in ((0.0, 0.0182), (0.019, 0.0168))] + [(0.778, 0.0125)], (0, 0, 0), "x", "cb_k", 12)
        text_mesh("BatText", "DIPLOMACY", 0.031, lambda u, v, w: (0.2 + u, (0.0335 + w) * math.sin(v / 0.034), (0.0335 + w) * math.cos(v / 0.034)), 0.0062, "cb_w", 0.015, res=2)
        for (x, rr_) in ((0.1, 0.034), (0.55, 0.0175)):          # hung in two bent hooks from the back of the bay
            sweep_tube("BatHook", smooth_path([(x, -rr_ - 0.004, -0.3), (x, -rr_ - 0.0055, -0.05), (x, -rr_ - 0.0055, 0.0), (x, -rr_ * 0.75 - 0.004, rr_ * 0.8 + 0.004), (x, -0.002, rr_ + 0.0065)], 2), 0.0052, "cb_dk", 8)
    cb_comic(-0.6, SH, 0.18)
    with sub((-0.19, SH, 0.17), yaw=12):                         # a clock, stopped at nap time
        for s in (-1, 1):
            tb("ClockFoot", (s * 0.034, 0.0, 0.0), (s * 0.026, 0.024, 0.0), 0.006, "cb_br", 8)
            tb("ClockStem", (s * 0.024, 0.105, 0.0), (s * 0.036, 0.1185, 0.0), 0.004, "cb_br", 6)
            with sub((s * 0.033, 0.113, 0.0), roll=-s * 32):
                revolve("ClockBell", [(-0.004, 0.0), (-0.004, 0.021), (0.005, 0.02), (0.015, 0.012), (0.018, 0.0)], (0, 0, 0), "y", "cb_br", 16)
        revolve("Clock", [(-0.026, 0.0), (-0.026, 0.044), (-0.02, 0.051), (0.018, 0.051), (0.025, 0.049), (0.025, 0.043), (0.0145, 0.0425), (0.0145, 0.0)], (0, 0.063, 0), "z", "cb_te", 22)
        revolve("ClockFace", [(0.012, 0.0), (0.012, 0.0428), (0.0208, 0.0428), (0.0208, 0.0)], (0, 0.063, 0), "z", "cb_pa", 24)
        for (dx, dy, w_) in ((0.0, 0.028, 0.0025), (0.016, -0.011, 0.0035)):
            tb("ClockHand", (0, 0.063, 0.024), (dx, 0.063 + dy, 0.024), w_, "cb_k", 6)
    cb_mug((-0.02, SH, 0.2), "cb_nv", yaw=40)
    # slippers on the floor, a box of keys nobody brought back
    for (x, z, yw) in ((-0.75, 0.17, 8), (-0.62, 0.14, -14)):
        with sub((x, FL, z), yaw=yw):
            sole = [(0.045 * math.sin(q) * (1.0 + 0.1 * math.cos(q)), 0.125 * math.cos(q)) for q in [2 * math.pi * i / 22 for i in range(16)]]
            loft_rings("SlipperSole", [[(x_ * k, y, z_ * k) for (x_, z_) in sole] for (y, k) in ((0.0, 0.97), (0.004, 1.0), (0.014, 1.0), (0.018, 0.96))], "cb_in", sharp=40)
            rr = []
            for i in range(7):
                t = i / 6
                z_, wd, hh = -0.005 + 0.128 * t, 0.047 * math.sqrt(max(0.02, 1 - (0.95 * max(0, t - 0.2) / 0.8) ** 2)), 0.05 * math.sqrt(max(0.05, 1 - (0.97 * t) ** 2))
                rr.append([(wd * math.cos(math.pi * k / 8), 0.012 + hh * math.sin(math.pi * k / 8), z_) for k in range(9)])
            o = obj_from("Slipper", skin(rr, closed=False, cap1=False), ["cb_pk"], sharp=80)
            thicken(o, 0.005)
            ball3("Pompom", (0, 0.062, 0.05), 0.019, "cb_cr", 10, rings=6)
    with sub((-0.25, FL, 0.12), yaw=-7):
        rb("KeyBox", -0.13, 0.13, 0.0, 0.007, -0.1, 0.1, 0.0, "cb_in")
        for s in (-1, 1):
            rb("KeyBoxSide", -0.13, 0.13, 0.0, 0.13, s * 0.097 - 0.0035, s * 0.097 + 0.0035, 0.0, "cb_in")
            rb("KeyBoxSide", s * 0.1265 - 0.0035, s * 0.1265 + 0.0035, 0.0, 0.13, -0.094, 0.094, 0.0, "cb_in")
            bx("KeyBoxFlap", (0, 0.1095, s * 0.122), (0.128, 0.0033, 0.034), "cb_in", pitch=s * 38)
        rb("KeyBoxFill", -0.122, 0.122, 0.006, 0.085, -0.093, 0.093, 0.0, "cb_hole")
        for k in range(5):
            with sub((rnd.uniform(-0.08, 0.08), 0.093 + 0.004 * (k % 3), rnd.uniform(-0.055, 0.055)), yaw=rnd.uniform(0, 360), pitch=rnd.uniform(60, 100)):
                cb_fob(None, ("cb_te", "cb_red", "cb_gr")[k % 3])
        cn_text("KEYS: WHOSE?", 0.027, 0, 0.066, 0.1005, "cb_k", 1, name="BoxText")

    # --- on the top -------------------------------------------------------------------------------------------------------------
    cb_keyboard(0.585, T, 0.215)
    cb_book(0.13, T, -0.1)
    with sub((-0.19, T - 0.0005, -0.27)):
        cn_bell(0, 0, 0, 1.12)
    cb_phone(-0.56, T, -0.04)
    # the card: NO VACANCY, flat on its back, and somebody's opinion of it
    with sub((0.6, T, -0.2), yaw=9):
        for (y, mk, i) in ((0.0, "cb_gr", 0.0), (0.0065, "cb_pa", 0.009)):
            slab("VacancyCard", rrect(-0.15 + i, 0.15 - i, -0.085 + i, 0.085 - i, 0.01, 2), lambda u, v, w: (-u, w, v), y - 0.003 if i else 0.0002, y + 0.0065, mk)
        up = lambda dv: (lambda u, v, w: (-u, 0.0128 + w, dv + v))
        text_mesh("CardText", "NO VACANCY", 0.0265, up(0.026), 0.0062, "cb_gr", 0.02, res=2)
        text_mesh("CardText", "(LYING)", 0.029, up(-0.034), 0.0062, "cb_red", 0.0, res=2)
        sweep_tube("CardCord", smooth_path([(0.11, 0.009, 0.083), (0.08, 0.005, 0.12), (0.0, 0.005, 0.135), (-0.07, 0.005, 0.118), (-0.11, 0.009, 0.083)], 3), 0.003, "cb_in", 6)
    cn_cull((T, SH, FL, 0.0))
    colbox(0, -1.0, 1.0, 0.0, 0.94, -0.4, 0.4)


def cb_mug(c, mk, yaw=0.0):
    with sub(c, yaw=yaw):
        revolve("Mug", [(0.0, 0.0), (0.0, 0.033), (0.005, 0.037), (0.082, 0.039), (0.085, 0.0375), (0.085, 0.0345), (0.06, 0.033), (0.06, 0.0)], (0, 0, 0), "y", mk, 20)
        revolve("Coffee", [(0.055, 0.0), (0.055, 0.0325), (0.0665, 0.033), (0.0665, 0.0)], (0, 0, 0), "y", "cb_hole", 18)
        sweep_tube("MugEar", smooth_path([(0.036, 0.068, 0.0), (0.057, 0.068, 0.0), (0.065, 0.046, 0.0), (0.055, 0.023, 0.0), (0.035, 0.02, 0.0)], 2), 0.0055, mk, 7)


def cb_fob(word, mk):
    """A room key on its big diamond tag, hanging down -y from the ring, seen from -z."""
    d = [(0.0, -0.022), (0.0235, -0.056), (0.0, -0.098), (-0.0235, -0.056)]
    slab("KeyTag", d[::-1], lambda u, v, w: (u, v, -w), -0.0032, 0.0035, mk)
    hoop("KeyRing", [(0.0016 * math.sin(q), 0.0125 + 0.0016 * math.cos(q)) for q in [2 * math.pi * i / 3 for i in range(3)]], (0, -0.013, 0.0), "x", "cb_br", 10, sharp=70)
    with sub((0.006, -0.018, 0.0075), roll=9):
        loft_rings("RoomKey", [[(x, y, z) for (x, y) in ((-0.003, 0.0), (-0.003, -0.066), (0.009, -0.066), (0.009, -0.058), (0.003, -0.056), (0.008, -0.05), (0.003, -0.046), (0.003, 0.0))] for z in (-0.0016, 0.0016)], "cb_br", sharp=30)
        tb("KeyHead", (0, -0.001, -0.0017), (0, -0.001, 0.0017), 0.0115, "cb_br", 8)
    if word:
        cn_text(word, 0.0165, 0, -0.057, -0.0033, "cb_pa", -1, bold=0.02, name="TagText")


def cb_keyboard(x, y, z):
    """The key board under its own little roof, standing on the desk."""
    with sub((x, y, z)):
        W, H = 0.33, 0.292
        for k in range(4):                                        # boards, a hair apart
            a, b = 0.018 + (H - 0.018) * k / 4, 0.018 + (H - 0.018) * (k + 1) / 4
            rb("KeyBoard", -W + 0.004, W - 0.004, a, b, -0.008, 0.01 + 0.0065 * (k % 2), 0.0, "cb_in")
        for s in (-1, 1):
            rb("KeyPost", s * W - 0.0125, s * W + 0.0125, 0.0, 0.284, -0.021, 0.022, 0.003, "cb_w")
        rb("KeyFoot", -W - 0.02, W + 0.02, 0.0, 0.02, -0.035, 0.035, 0.004, "cb_w")
        # the roof: two slopes of shingles and a ridge
        ang = 33
        for s in (-1, 1):
            with sub((0, 0.318, 0), pitch=s * ang):
                for r_ in range(3):
                    for k in range(11):
                        w_ = (2 * W + 0.06) / 11
                        x0 = -W - 0.03 + w_ * k
                        if (s, r_, k) in ((-1, 2, 7), (1, 1, 3)):
                            continue
                        z0 = s * (0.004 + 0.0215 * r_)
                        z1 = z0 + s * 0.0275
                        t = 0.0035 + 0.0012 * ((k * 5 + r_ * 3) % 3)
                        q = [(x0 + 0.0012, z0), (x0 + w_ - 0.0012, z0), (x0 + w_ - 0.0012, z1 - s * 0.004), (x0 + w_ / 2, z1), (x0 + 0.0012, z1 - s * 0.004)]
                        rr = [[(px, (yy + (0.004 if abs(pz) > abs(z0) + 0.01 else 0.0)), pz) for (px, pz) in q] for yy in (-0.0035, t)]
                        noback(loft_rings("Shingle", rr, "cb_roof", sharp=25), tuple(_XF[0][0] @ Vector((0, -1, 0))))
                rb("RoofDeck", -W - 0.024, W + 0.024, -0.0115, -0.0028, min(s * 0.0115, s * 0.066), max(s * 0.0115, s * 0.066), 0.0, "cb_w")
        tb("RoofRidge", (-W - 0.036, 0.3205, 0), (W + 0.036, 0.3205, 0), 0.0085, "cb_w", 10)
        for s in (-1, 1):                                         # gables
            slab("Gable", [(-0.048, 0.25), (0.048, 0.25), (0.0, 0.312)], lambda u, v, w, s=s: (s * (W - 0.006 + w), v, u), 0.0, 0.0155, "cb_w")
        cn_text("KEYS", 0.03, 0, 0.253, -0.008, "cb_w", -1, bold=0.02, res=2, name="BoardText")
        tags = {(0, 0): ("101", "cb_te"), (2, 0): ("103", "cb_red"), (3, 1): ("204", "cb_te"), (0, 1): ("201", "cb_red")}
        for j in range(2):
            for k in range(4):
                hx, hy = (0.265, 0.195)[j] - 0.16 * k, (0.214, 0.131)[j]
                tb("HookPlate", (hx, hy, -0.006), (hx, hy, -0.0125), 0.0105, "cb_br", 10)
                sweep_tube("KeyHook", [(hx, hy, -0.01), (hx, hy - 0.001, -0.026), (hx, hy + 0.003, -0.034), (hx, hy + 0.012, -0.036)], 0.003, "cb_br", 6)
                if (k, j) in tags:
                    with sub((hx, hy + 0.0005, -0.028), roll=(4, 0, -5, 2)[k]):
                        cb_fob(*tags[(k, j)])
        # what the clerk sees: the planks' back, a note
        with sub((-0.13, 0.135, 0.0162), roll=4):
            rb("BackNote", -0.07, 0.07, -0.05, 0.05, -0.006, 0.0065, 0.0, "cb_ye")
            for (t_, sz, v) in (("RENT IS DUE", 0.0175, 0.022), ("(SINCE MAY)", 0.0145, -0.012)):
                cn_text(t_, sz, 0, v, 0.0065, "cb_k", 1, name="NoteText")


def cb_book(x, y, z):
    """The guest book, open toward the guest, with its pen on a chain."""
    with sub((x, y, z), yaw=-8):
        w, d = 0.165, 0.115
        sec = [(-w - 0.007, 0.0), (-w - 0.007, 0.0062), (-0.016, 0.0062), (0.0, 0.0085), (0.016, 0.0062), (w + 0.007, 0.0062), (w + 0.007, 0.0)]
        loft_rings("BookCover", [[(a, h, b) for (a, h) in sec] for b in (-d - 0.007, d + 0.007)], "cb_gr", sharp=30)
        for s in (-1, 1):
            pf = [(0.0015, 0.0105), (0.01, 0.0215), (0.03, 0.0275), (0.07, 0.0275), (0.12, 0.0235), (w, 0.0165), (w, 0.004), (0.0015, 0.004)]
            o = loft_rings("BookPages", [[(s * a, h, b) for (a, h) in pf] for b in (-d, d)], "cb_pa", sharp=40)
            top = lambda a: next(p0[1] + (p1[1] - p0[1]) * (a - p0[0]) / (p1[0] - p0[0]) for p0, p1 in zip(pf, pf[1:6]) if a <= p1[0] + 1e-6)
            # the guest reads it from -z: their left page is at +x
            f = lambda u, v, w_, s=s: (-u, top(min(abs(u), w)) + w_, v)
            c = -s * 0.083
            rows = ("J. DOE", "J. DOE", "ALSO J. DOE") if s > 0 else ("NOT J. DOE", "SMITH (DOE)")
            text_mesh("BookText", "GUESTS" if s > 0 else "LIARS", 0.0175, lambda u, v, w_, f=f, c=c: f(c + u, 0.088 + v, w_), 0.0062, "cb_red", 0.02, res=1)
            for k in range(4):
                v0 = 0.05 - 0.041 * k
                with world():
                    ln = slab("BookLine", [(-0.066, -0.0009), (0.066, -0.0009), (0.066, 0.0009), (-0.066, 0.0009)], lambda u, v, w_: (u, v, w_), -0.002, 0.0062, "cb_sk")
                lay(ln, lambda u, v, w_, f=f, c=c, v0=v0: f(c + u, v0 - 0.0155 + v, w_), 0.07)
                if k < len(rows):
                    text_mesh("BookText", rows[k], 0.0155, lambda u, v, w_, f=f, c=c, v0=v0: f(c + u, v0 + v, w_), 0.0062, "cb_nv", 0.0, res=1)
        # the pen, its ball chain, the post it is chained to
        px, pz = -0.235, 0.07
        revolve("PenPost", [(0.0, 0.0), (0.0, 0.022), (0.004, 0.022), (0.009, 0.012), (0.026, 0.0095), (0.03, 0.013), (0.036, 0.011), (0.04, 0.0)], (px, 0, pz), "y", "cb_br", 16)
        ch = smooth_path([(px, 0.03, pz - 0.012), (px - 0.002, 0.004, pz - 0.035), (px - 0.022, 0.004, pz - 0.08), (px + 0.012, 0.004, pz - 0.14), (-0.208, 0.0045, -0.125), (-0.18, 0.017, -0.108), (-0.155, 0.0265, -0.097), (-0.125, 0.032, -0.087), (-0.1, 0.036, -0.079)], 8)
        acc, last = 1.0, Vector(ch[0])
        for q in ch:
            q = Vector(q)
            acc += (q - last).length
            last = q
            if acc > 0.0105:
                acc = 0.0
                revolve("ChainBead", [(-0.0042, 0.0), (0.0, 0.0042), (0.0042, 0.0)], tuple(q), "y", "cb_br", 6, sharp=80)
        sweep_tube("ChainWire", [tuple(q) for q in ch[::4]] + [tuple(ch[-1])], 0.0014, "cb_br", 4)
        with sub((-0.1, 0.0335, -0.078), yaw=-155, roll=-3.5):
            revolve("Pen", [(0.0, 0.0), (0.0, 0.0045), (0.07, 0.0052), (0.1, 0.0052), (0.116, 0.002), (0.12, 0.0)], (0, 0, 0), "x", "cb_k", 10)
            revolve("PenBand", [(0.064, 0.0), (0.064, 0.0062), (0.07, 0.0062), (0.07, 0.0)], (0, 0, 0), "x", "cb_br", 10)


def cb_phone(x, y, z):
    """The rotary phone: a pressed steel pyramid, its dial, an empty cradle; the handset lies beside it."""
    with sub((x, y, z), yaw=24):
        rr = [[(a, h, b + dz) for (a, b) in rrect(-hx, hx, -hz, hz, r_, 4)] for (h, hx, hz, r_, dz) in ((0.004, 0.104, 0.098, 0.022, 0.0), (0.006, 0.108, 0.102, 0.024, 0.0), (0.02, 0.108, 0.102, 0.024, 0.0), (0.03, 0.1, 0.094, 0.026, 0.002), (0.06, 0.084, 0.074, 0.026, 0.012), (0.09, 0.072, 0.054, 0.024, 0.026), (0.104, 0.066, 0.044, 0.022, 0.031), (0.109, 0.058, 0.036, 0.018, 0.032))]
        loft_rings("PhoneBody", rr, "cb_k", sharp=45)
        for (a, b) in ((-0.08, -0.075), (0.08, -0.075), (-0.08, 0.075), (0.08, 0.075)):
            tb("PhoneFoot", (a, 0.0, b), (a, 0.007, b), 0.011, "cb_dk", 8)
        for s in (-1, 1):                                        # the cradle's horns and buttons
            loft_rings("Cradle", [[(s * (0.04 + a), h, 0.032 + b) for (a, b) in ((-0.012, -0.03 * k), (0.012, -0.03 * k), (0.012, 0.03 * k), (-0.012, 0.03 * k))] for (h, k) in ((0.104, 1.0), (0.118, 1.0))], "cb_k", sharp=30)
            for t in (-1, 1):
                loft_rings("CradleHorn", [[(s * (0.04 + a), h, 0.032 + t * (0.026 + o_ + b)) for (a, b) in ((-0.011 * k, -0.0065 * k), (0.011 * k, -0.0065 * k), (0.011 * k, 0.0065 * k), (-0.011 * k, 0.0065 * k))] for (h, o_, k) in ((0.11, 0.0, 1.0), (0.128, 0.003, 1.0), (0.142, 0.01, 0.8), (0.146, 0.0125, 0.5))], "cb_k", sharp=50)
            tb("CradleButton", (s * 0.04, 0.115, 0.032), (s * 0.04, 0.1275, 0.032), 0.0062, "cb_ch", 10)
        # the dial, square to the front slope
        tilt = -math.degrees(math.atan2(0.8, 0.6))
        with sub((0, 0.056, -0.052), pitch=tilt):
            revolve("DialPlate", [(-0.02, 0.0), (-0.02, 0.052), (0.004, 0.052), (0.008, 0.049), (0.008, 0.0)], (0, 0, 0), "y", "cb_ch", 28)
            hl = [2 * math.pi * k / 24 for k in range(24)]
            wheel = [(0.0445 * math.cos(q), 0.0445 * math.sin(q)) for q in hl]
            fingers = []
            for k in range(10):
                q = math.radians(-35 + 29.5 * k)
                fingers.append([(0.0325 * math.cos(q) + 0.0068 * math.cos(t), 0.0325 * math.sin(q) + 0.0068 * math.sin(t)) for t in [2 * math.pi * i / 8 for i in range(8)]][::-1])
            plate("DialWheel", wheel, fingers, lambda u, v, w: (u, w, v), 0.0085, 0.0165, "cb_k", sharp=40)
            revolve("DialHub", [(0.014, 0.0), (0.014, 0.017), (0.0235, 0.015), (0.0235, 0.0)], (0, 0, 0), "y", "cb_cr", 18)
            rb("FingerStop", 0.03, 0.052, 0.012, 0.021, 0.026, 0.0305, 0.0, "cb_ch")
    # the handset on its back, cord coiling home
    with sub((x + 0.205, y + 0.021, z - 0.06), yaw=68):
        path = [(-0.1, 0.012, 0.0), (-0.085, 0.004, 0.0), (-0.045, -0.004, 0.0), (0.045, -0.004, 0.0), (0.085, 0.004, 0.0), (0.1, 0.012, 0.0)]
        P_ = smooth_path(path, 2)
        loft_rings("Handset", [[(p[0], p[1] + 0.0125 * math.sin(q), 0.0165 * math.cos(q)) for q in [2 * math.pi * i / 12 for i in range(12)]] for p in P_], "cb_k", sharp=60)
        for s in (-1, 1):
            with sub((s * 0.09, 0.0, 0.0), roll=s * 14):
                revolve("HandsetCup", [(-0.0165, 0.0), (-0.0165, 0.021), (-0.004, 0.026), (0.018, 0.0305), (0.029, 0.0315), (0.032, 0.029), (0.0285, 0.026), (0.0285, 0.0)], (0, 0, 0), "y", "cb_k", 16)
                for k in range(6):
                    q = math.radians(60 * k)
                    tb("CupHole", (0.0135 * math.cos(q), 0.027, 0.0135 * math.sin(q)), (0.0135 * math.cos(q), 0.0347, 0.0135 * math.sin(q)), 0.0028, "cb_dk", 5)
    # axis of the curly cord, from the handset's end round to the body
    c = smooth_path([(x + 0.172, y + 0.022, z + 0.045), (x + 0.15, y + 0.0115, z + 0.1), (x + 0.08, y + 0.0115, z + 0.165), (x - 0.04, y + 0.0115, z + 0.19), (x - 0.13, y + 0.0115, z + 0.15), (x - 0.135, y + 0.0115, z + 0.06), (x - 0.09, y + 0.014, z + 0.035)], 12)
    c = [Vector(q) for q in c]
    out, ph = [], 0.0
    for a, b in zip(c, c[1:]):
        t = (b - a).normalized()
        side = t.cross(Vector((0, 1, 0))).normalized()
        upv = side.cross(t)
        st = max(1, round((b - a).length / 0.0027))
        for i in range(st):
            ph += (b - a).length / st / 0.0125 * 2 * math.pi
            out.append(tuple(a + (b - a) * (i / st) + side * 0.0068 * math.cos(ph) + upv * 0.0068 * math.sin(ph)))
    sweep_tube("PhoneCord", out, 0.0031, "cb_k", 3)


def cb_comic(x, y, z):
    """CAPTAIN NAP no. 1, face down on nothing: open on the shelf, its cover to the clerk."""
    with sub((x, y, z), yaw=-5):
        with sub((0, 0.0005, 0.0)):
            for (k, (w, h, mk)) in enumerate(((0.115, 0.0065, "cb_pa"), (0.112, 0.013, "cb_sk"))):
                rb("ComicPages", -w, w, 0.0065 * k, h, -0.083, 0.083, 0.0, mk)
            P0 = lambda dv: (lambda u, v, w: (u, 0.013 + w, -(dv + v)))
            slab("ComicStar", [(q * math.cos(math.pi * i / 9 + 0.2) * 0.07 + 0.045, q * math.sin(math.pi * i / 9 + 0.2) * 0.052 - 0.018) for i in range(18) for q in ((1.0 if i % 2 else 0.68),)], P0(0.0), 0.0, 0.0062, "cb_ye")
            text_mesh("ComicText", "CAPTAIN NAP", 0.0225, P0(0.056), 0.0064, "cb_red", 0.03, res=1)
            text_mesh("ComicText", "ZZZ!", 0.03, lambda u, v, w: P0(-0.018)(0.045 + u, v, w + 0.006), 0.0064, "cb_nv", 0.03, res=1)
            # the captain himself: a mask, a nightcap, a chin
            slab("ComicFace", [(-0.06 + 0.024 * math.cos(q), -0.03 + 0.028 * math.sin(q)) for q in [2 * math.pi * i / 16 for i in range(16)]], P0(0.0), 0.0, 0.0062, "cb_pk")
            slab("ComicMask", rrect(-0.085, -0.035, -0.032, -0.018, 0.006, 2), P0(0.0), 0.006, 0.0126, "cb_nv")
            slab("ComicCap", [(-0.087, -0.013), (-0.033, -0.013), (-0.045, 0.014), (-0.062, 0.028), (-0.09, 0.022), (-0.07, 0.012)], P0(0.0), 0.006, 0.0126, "cb_red")
