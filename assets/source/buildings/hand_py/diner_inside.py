# ROSIE'S DINER, inside (run after hand_py/diner.py, same frame and paints): the car's lining, the
# booths, counter, stools and back bar, the kitchen, the lamps.


def dn_lost(a0, a1, y0, y1, r, holes, n=6):
    """Glue dabs where a panel has come off."""
    return [(r.uniform(a0 + 0.1, a1 - 0.1), r.uniform(y0 + 0.1, y1 - 0.1), r.uniform(0.03, 0.055)) for _ in range(n)]


def dn_lining(W, a0, a1, holes, seed, lost=(), loose=(), quilt=None):
    """The dining car's wall: a rubber base, maroon ribbed laminate, a steel rail, mint laminate in
    steel battens up to the vault. quilt: (a0, a1, y0, y1) left to the back bar's steel."""
    r = rnd(seed)
    flat = lambda d: [(0.0, 0.0), (0.0, d), (1.0, d), (1.0, 0.0)]
    full = list(holes) + ([quilt] if quilt else [])
    doors = [(h[0] - 0.052, h[1] + 0.052, h[2], h[3]) if h[2] <= 0.0 and h[1] - h[0] > 0.5 else h for h in holes]      # up to the door trims
    for q in rect_minus(a0, a1, 0.002, 0.12, doors):
        q = (q[0] + (0.01 if q[0] < a0 + 0.02 else 0.0), q[1] - (0.01 if q[1] > a1 - 0.02 else 0.0), q[2], q[3])      # its ends clear of the floor tiles' edges
        sheet("RubberBase", W, [(q[2], -0.006), (q[2], 0.028), (q[2] + 0.02, 0.018), (q[3] - 0.005, 0.016), (q[3], -0.006)], q[0], q[1], "h", "n_gm")
    for q in rect_minus(a0, a1, 0.12, 0.88, holes):
        n = max(1, round((q[1] - q[0]) / 1.1))
        for i in range(n):
            u, v = q[0] + (q[1] - q[0]) * i / n + 0.002, q[0] + (q[1] - q[0]) * (i + 1) / n - 0.002
            if v - u > 0.04:
                o = sheet("Wainscot", W, flute(u, v, 0.1, 0.011, 0.007, 3), q[2], q[3], "v", "n_ma")
                if r.random() < 0.12:
                    H.rust_on(o, "n_ma", r.randint(0, 99), 0.55, k=2.4, L=0.3, stain="n_rd", rust="n_so")
    for q in rect_minus(a0, a1, 0.88, 0.93, holes):
        H.loft_rings("WallRail", [[W.P(a, 0.905 + 0.026 * _s(t), 0.003 + 0.027 * max(0.0, _c(t))) for t in arc(12, -_pi, _pi)] for a in (q[0], q[1])], "n_ch")
    n = max(1, round((a1 - a0) / 0.88))
    B, D = Batch("Laminate"), Batch("Mastic")
    for i in range(n):
        A0, A1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        for (x0, x1, v0, v1) in rect_minus(A0 + 0.003, A1 - 0.003, 0.935, 3.36, full):
            if x1 - x0 < 0.03 or v1 - v0 < 0.03:
                continue
            if i in lost and v1 - v0 > 1.0:
                for (u, v, s) in dn_lost(x0, x1, v0, v1, r, holes, 9):
                    D.plate(W.P, [(u + s * _c(t), v + s * 0.8 * _s(t)) for t in arc(9)], 0.0, 0.012, "hmastic", 0.004)
                continue
            if i in loose and v1 - v0 > 1.0:     # hangs by its top edge
                x0, x1, v0, v1 = x0 + 0.032, x1 - 0.032, v0 + 0.02, min(v1, 3.33)
                o = sheet("LaminateLoose", W, [(x0, 0.0), (x0, 0.012), (x1, 0.012), (x1, 0.0)], v0, v1, "v", "n_ml", 10,
                          lambda a, y, d, v0=v0: (a + 0.02 * max(0, 1.6 - (y - v0)), y, d + 0.13 * max(0.0, 1 - (y - v0) / 1.2) ** 2))
                H.thicken(o, 0.006)
                continue
            B.plate(W.P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, 0.012, "n_ml" if r.random() < 0.8 else "n_mt", 0.003)
        if i:
            for (x0, x1, v0, v1) in rect_minus(A0 - 0.016, A0 + 0.016, 0.935, 3.36, full):
                if x1 - x0 > 0.03 and v1 - v0 > 0.05:
                    H.loft_rings("WallBatten", [[W.P(A0 + 0.016 * _c(t), y, 0.002 + 0.02 * _s(t)) for t in arc(6, 0.0, _pi, True)] for y in (v0, v1)], "n_ch")
    B.done()
    D.done()
    for q in rect_minus(a0, a1, 3.34, 3.385, holes):
        H.loft_rings("WallRail", [[W.P(a, 3.362 + 0.024 * _s(t), 0.003 + 0.026 * max(0.0, _c(t))) for t in arc(12, -_pi, _pi)] for a in (q[0], q[1])], "n_ch")


def dn_vault():
    """The car's ceiling: enameled sheets on round steel ribs that turn down into both long walls
    in a cove; some sheets are gone, two hang."""
    y, R = ROOF - 0.3, 0.33
    xs = [T + (KX - T) * i / 5 for i in range(6)]
    cove = lambda x, s, rr=R: [(x, y - R + rr * _s(t) - 0.01, (T + R - rr * _c(t)) if s < 0 else (Z1 - T - R + rr * _c(t))) for t in arc(6, 0.0, _pi / 2, True)]
    B = Batch("VaultSheet")
    r = rnd(8301)
    for i, (u, v) in enumerate(zip(xs, xs[1:])):
        o = dn_grid("Cove", [cove(u + 0.003, -1), cove(v - 0.003, -1)], "n_cr", (0, -1, 1))
        if i in (1, 3):
            H.rust_on(o, "n_cr", i, 0.42, k=2.5, L=0.12, stain="n_tn", rust="n_wl")
        if i != 2:
            dn_grid("Cove", [cove(max(u, CAVE[1] + 0.06) + 0.003, 1), cove(v - 0.003, 1)], "n_cr", (0, -1, -1)) if v > CAVE[1] + 0.3 else None
        else:
            dn_grid("Cove", [cove(CAVE[1] + 0.06, 1), cove(v - 0.003, 1)], "n_cr", (0, -1, -1))
        zb = Z1 - T - R if u > CAVE[1] - 0.1 else CAVE[2] - 0.22
        za = T + R
        m = 3 if zb > 4.5 else 2
        for j in range(m):
            p, q = za + (zb - za) * j / m + 0.003, za + (zb - za) * (j + 1) / m - 0.003
            if (i, j) in ((3, 0), (1, 1)):
                continue
            mk = "n_cr" if r.random() < 0.7 else "n_pw"
            if (i, j) in ((0, 1), (4, 2)):       # sagging by one edge
                o = dn_grid("VaultLoose", [[(a, y - 0.012 - 0.42 * ((a - u) / (v - u)) ** 2, b) for a in [u + 0.003 + (v - u - 0.006) * k / 8 for k in range(9)]] for b in (p, q)], mk, (0, -1, 0))
                H.thicken(o, 0.006)
                continue
            B.plate(lambda a, b, d: (a, y - d, b), [(u + 0.003, p), (v - 0.003, p), (v - 0.003, q), (u + 0.003, q)], 0.0, 0.012, mk, 0.003)
    for (W, gaps) in ((WF_W.inner(T), _grow(BLOWN_W, 0.5)), (WK, [])):      # the two end walls, up into the vault
        for j in range(4):
            a = T + 0.34 + (Z1 - 2 * T - 0.68) * j / 4
            for q in rect_minus(a + 0.003, a + (Z1 - 2 * T - 0.68) / 4 - 0.003, 3.39, y - 0.013, gaps):
                if q[3] - q[2] > 0.03:
                    B.plate(W.P, [(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])], 0.0, 0.012, "n_cr", 0.003)
        for e in (T + 0.004, Z1 - T - 0.34):
            B.plate(W.P, [(e, 3.39), (e + 0.336, 3.39), (e + 0.336, y - 0.013), (e, y - 0.013)], 0.0, 0.012, "n_cr", 0.003)
    B.done()
    for i, x in enumerate(xs):
        x = min(max(x, T + 0.02), KX - 0.02)
        pts = [(x, 3.38, T + 0.012)] + cove(x, -1, R - 0.012)
        if x > CAVE[1] + 0.05:
            pts += cove(x, 1, R - 0.012)[::-1] + [(x, 3.38, Z1 - T - 0.012)]
        else:
            pts += [(x, y - 0.022, CAVE[2] - 0.25), (x, y - 0.1 - 0.05 * i, CAVE[2] + 0.05), (x + 0.05, y - 0.42 - 0.1 * i, CAVE[2] + 0.22)]     # bent down by the fall
        H.sweep_tube("VaultRib", pts, 0.02, "n_ch", 10)


def dn_floor():
    """Cream and charcoal checks, scuffed, some of them kicked out of the mastic; quarry tiles in the kitchen."""
    r = rnd(8401)
    B = Batch("FloorTile")
    P = lambda u, v, w: (u, w, v)
    for (a, b, mk) in ((T, KX, "n_tn"), (KX + T, X1 - T, "n_cd")):      # the mastic
        B.plate(P, [(a + 0.02, T + 0.02), (b - 0.02, T + 0.02), (b - 0.02, Z1 - T - 0.02), (a + 0.02, Z1 - T - 0.02)], 0.0, 0.0075, mk, 0.0)
    n, m = 14, 15
    for i in range(n):
        for j in range(m):
            u0, u1 = T + (KX - T) * i / n, T + (KX - T) * (i + 1) / n
            v0, v1 = T + (Z1 - 2 * T) * j / m, T + (Z1 - 2 * T) * (j + 1) / m
            d = math.hypot((u0 - 1.0) / 1.2, (v0 - 3.2) / 1.0)
            if r.random() < (0.3 if d < 1 else 0.025):
                continue
            q = r.random()
            mk = ("n_cr" if q < 0.7 else "n_wh" if q < 0.85 else "n_tn") if (i + j) % 2 else ("n_gm" if q < 0.15 else "n_sd")
            e = 0.0025
            B.plate(P, [(u0 + e, v0 + e), (u1 - e, v0 + e), (u1 - e, v1 - e), (u0 + e, v1 - e)], 0.005, 0.015, mk, 0.0)
    n, m = 8, 19
    for i in range(n):
        for j in range(m):
            u0, u1 = KX + T + (X1 - 2 * T - KX) * i / n, KX + T + (X1 - 2 * T - KX) * (i + 1) / n
            v0, v1 = T + (Z1 - 2 * T) * j / m, T + (Z1 - 2 * T) * (j + 1) / m
            if r.random() < 0.03:
                continue
            q = r.random()
            v1 = min(v1, Z1 - T - 0.008)      # clear of the door trim's back
            B.plate(P, [(u0 + 0.004, v0 + 0.004), (u1 - 0.004, v0 + 0.004), (u1 - 0.004, v1 - 0.004), (u0 + 0.004, v1 - 0.004)], 0.005, 0.015, "n_ma" if q < 0.88 else "n_wd" if q < 0.94 else "n_rd", 0.0)
    B.done()
    for (a, b, c, d) in ((KX, KX + T, DOOR_KITCHEN[0], DOOR_KITCHEN[1]), (DOOR_FRONT[0], DOOR_FRONT[1], 0.02, T), (DOOR_BACK[0] - 0.01, DOOR_BACK[1] + 0.01, Z1 - T, Z1 - 0.02)):     # its ends in the jambs, off the leaf's
        box("Threshold", a, b, -0.01, 0.015, c, d, "n_st", collide=False)


def dn_kitchen_walls():
    """White glazed tile in running bond to head height, black bull-nose, cream board over it; it
    yellows and browns toward the range."""
    r = rnd(8501)
    B = Batch("WallTile")
    L, Hh, top = 0.36, 0.195, 1.965
    win = lambda side: [(c - WIN_W - 0.07, c + WIN_W + 0.07, WIN_Y[0] - 0.05, WIN_Y[1] + 0.07) for (s, f, c) in WIN_SLOTS if s == side]
    up = Batch("KitchenBoard")
    for (W, a0, a1, holes) in ((WF_F.inner(T), KX + T, X1 - T, win("F")), (WF_B.inner(T), KX + T, X1 - T, [(DOOR_BACK[0] - 0.1, DOOR_BACK[1] + 0.1, 0.0, 2.4)]),
                               (WF_E.inner(T), T, Z1 - T, win("E")), (WKi, T, Z1 - T, [(DOOR_KITCHEN[0] - 0.1, DOOR_KITCHEN[1] + 0.1, 0.0, 2.4), (HATCH[0] - 0.1, HATCH[1] + 0.1, 1.0, 2.2)])):
        gap = 0.001 if W.axis == "x" else 0.0175      # the side walls' tiles butt against the end walls'
        a0, a1 = a0 + gap, a1 - gap
        for j in range(10):
            y0 = 0.015 + j * Hh
            k = -1
            while a0 + k * L < a1:
                u0 = a0 + (k + (0.5 if j % 2 else 0.0)) * L
                u1 = u0 + L
                k += 1
                u0, u1 = max(u0, a0), min(u1, a1)
                if u1 - u0 < 0.02:
                    continue
                for (x0, x1, v0, v1) in rect_minus(u0 + 0.002, u1 - 0.002, y0 + (0.002 if j else 0.007), y0 + Hh - 0.002, holes):
                    p = W.P((x0 + x1) / 2, (v0 + v1) / 2, 0)
                    near = math.exp(-((p[0] - 6.45) ** 2 + (p[1] - 1.5) ** 2 + (p[2] - 0.5) ** 2) / 0.9)
                    if x1 - x0 < 0.015 or v1 - v0 < 0.015 or r.random() < 0.035:
                        continue
                    q = r.random()
                    mk = "n_wl" if q < near * 0.2 else "n_tn" if q < near * 1.2 else "n_wh" if r.random() < 0.6 else ("n_pw" if r.random() < 0.9 else "n_cr")
                    B.plate(W.P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, 0.016, mk, 0.0)
        for q in rect_minus(a0, a1, top, top + 0.05, holes):
            sheet("TileNose", W, [(top, 0.0), (top, 0.016), (top + 0.015, 0.024), (top + 0.035, 0.022), (top + 0.05, 0.0)], q[0], q[1], "h", "n_bk")
        n = max(1, round((a1 - a0) / 1.1))
        for i in range(n):
            for (x0, x1, v0, v1) in rect_minus(a0 + (a1 - a0) * i / n + 0.003, a0 + (a1 - a0) * (i + 1) / n - 0.003, top + 0.055, ROOF - 0.302, holes):
                up.plate(W.P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, 0.011, "n_cr" if r.random() < 0.8 else "n_pw", 0.003)
    B.done()
    up.done()
    C = Batch("KitchenCeil")
    for i in range(4):
        for j in range(9):
            if (i, j) in ((1, 5), (2, 5), (3, 8)):
                continue
            u0, u1 = KX + T + 0.6 * i, KX + T + 0.6 * (i + 1)
            v0, v1 = T + 5.6 * j / 9, T + 5.6 * (j + 1) / 9
            C.plate(lambda u, v, w: (u, ROOF - 0.3 - w, v), [(u0 + 0.004, v0 + 0.004), (u1 - 0.004, v0 + 0.004), (u1 - 0.004, v1 - 0.004), (u0 + 0.004, v1 - 0.004)], 0.0, 0.012, "n_pw" if r.random() < 0.6 else "n_cr" if r.random() < 0.8 else "n_tn", 0.004)
    C.done()


def dn_openings():
    """Steel linings round the windows inside, the kitchen doorway and the serving hatch with its ticket wheel."""
    for (W, L) in ((WF_F.inner(T), F_OPEN), (WF_E.inner(T), E_OPEN)):
        for (a0, a1, y0, y1) in L:
            H.frame_ring("WinInner", H.rrect(a0 - 0.065, a1 + 0.065, y0 - 0.065, y1 + 0.065, 0.085, 5), W.P, 0.0, 0.034, 0.066, "n_ch")
            H.loft_rings("WinShelf", [[W.P(a, y0 + y, d) for (y, d) in ((-0.079, 0.0), (-0.079, 0.05), (-0.062, 0.062), (-0.04, 0.055), (-0.03, 0.0))] for a in (a0 - 0.08, a1 + 0.08)], "n_ch")
    one = [(0.0, 0.03), (0.01, 0.04), (0.12, 0.04), (0.128, 0.03)]
    for W in (WK, WKi):
        u_trim("DoorTrim", W, DOOR_KITCHEN[0], DOOR_KITCHEN[1], 2.3, one, "n_ch", 0.05, y=0.0149)
        H.frame_ring("HatchTrim", H.rrect(HATCH[0] - 0.08, HATCH[1] + 0.08, HATCH[2] - 0.08, HATCH[3] + 0.08, 0.1, 5), W.P, 0.0, 0.036, 0.081, "n_ch")
    for (W, a, b) in ((WF_F.inner(T), DOOR_FRONT, 2.4), (WF_B.inner(T), DOOR_BACK, 2.3)):
        street = b > 2.35       # its right side runs on into the partition
        u_trim("DoorTrim", W, a[0], a[1], b, [(-0.006, 0.03)] + one[1:] if street else one, "n_ch", 0.05, y=0.01, bed=-0.012 if street else 0.0)
    H.rb("TrimBack", KX + 0.012, KX + 0.09, 2.38, 2.55, T - 0.02, T + 0.022, 0.002, "n_st")     # in the partition, behind the round corner
    H.rb("HatchLedge", KX - 0.17, KX + T + 0.17, 1.072, 1.108, HATCH[0] + 0.006, HATCH[1] - 0.006, 0.012, "n_ch")
    # the wheel: cooks spun it, tickets in its clips; nobody is coming back for them
    c = (KX + 0.04, 2.0, 2.4)
    H.tb("WheelPost", (c[0], 2.098, c[2]), (c[0], 1.82, c[2]), 0.012, "n_st", 10)
    H.revolve("WheelHub", [(-0.03, 0.0), (-0.03, 0.03), (0.02, 0.035), (0.03, 0.015), (0.03, 0.0)], (c[0], 1.86, c[2]), "y", "n_rd", 20)
    H.hoop("TicketWheel", [(-0.012, 0.15), (-0.012, 0.162), (0.012, 0.162), (0.012, 0.15)], (c[0], 1.86, c[2]), "y", "n_ch", 30)
    r = rnd(5401)
    for k, t in enumerate(arc(8)):
        p = (c[0] + 0.156 * _c(t), 1.86, c[2] + 0.156 * _s(t))
        H.tb("WheelSpoke", (c[0], 1.86, c[2]), p, 0.005, "n_ch", 6)
        if k in (1, 2, 4, 7):
            with H.sub(p, yaw=-math.degrees(t) + 90, pitch=r.uniform(-8, 8)):
                H.rb("Ticket", -0.04, 0.04, -0.2 - 0.02 * (k % 3), -0.014, -0.0025, 0.0025, 0.001, "n_pa" if k != 4 else "n_mu")
                H.rb("TicketClip", -0.016, 0.016, -0.032, 0.018, -0.0115, 0.0115, 0.004, "n_ch")


# ---------------------------------------------------------------- small table things
def dn_mug(x, y, z, mk="n_wh", yaw=0.0, full=True, saucer=True):
    with H.sub((x, y, z), yaw=yaw):
        h0 = 0.0
        if saucer:
            H.revolve("Saucer", [(0.0, 0.0), (0.0, 0.035), (0.012, 0.075), (0.016, 0.076), (0.008, 0.04), (0.008, 0.0)], (0, 0, 0), "y", mk, 20)
            h0 = 0.0075
        H.revolve("Mug", [(h0, 0.0), (h0, 0.028), (h0 + 0.02, 0.038), (h0 + 0.082, 0.04), (h0 + 0.086, 0.038), (h0 + 0.082, 0.035), (h0 + 0.03, 0.033), (h0 + 0.03, 0.0)], (0, 0, 0), "y", mk, 20)
        H.sweep_tube("MugEar", H.smooth_path([(0.036, h0 + 0.066, 0), (0.06, h0 + 0.066, 0), (0.064, h0 + 0.04, 0), (0.036, h0 + 0.025, 0)], 2), 0.0055, mk, 6)
        if full:
            H.revolve("Coffee", [(h0 + 0.05, 0.0), (h0 + 0.066, 0.0346), (h0 + 0.066, 0.0)], (0, 0, 0), "y", "n_bk", 18)


def dn_bottle(x, y, z, mk, cap="n_wh"):
    H.revolve("Sauce", [(0.0, 0.0), (0.0, 0.03), (0.006, 0.033), (0.09, 0.033), (0.12, 0.016), (0.132, 0.014), (0.132, 0.0)], (x, y, z), "y", mk, 16)
    H.revolve("SauceCap", [(0.13, 0.0), (0.13, 0.017), (0.146, 0.016), (0.172, 0.004), (0.172, 0.0)], (x, y, z), "y", cap, 12)


def dn_sugar(x, y, z):
    H.revolve("SugarGlass", [(0.0, 0.0), (0.0, 0.034), (0.1, 0.031), (0.1, 0.0)], (x, y, z), "y", "n_wh", 14)
    H.revolve("SugarCap", [(0.098, 0.0), (0.098, 0.035), (0.118, 0.03), (0.13, 0.012), (0.145, 0.009), (0.145, 0.0)], (x, y, z), "y", "n_ch", 14)


def dn_napkins(x, y, z, yaw=0.0):
    with H.sub((x, y, z), yaw=yaw):
        H.rb("NapkinBox", -0.055, 0.055, 0.0, 0.14, -0.045, 0.045, 0.014, "n_ch")
        for s in (-1, 1):
            H.rb("NapkinFace", -0.036, 0.036, 0.025, 0.115, s * 0.047 - 0.006, s * 0.047 + 0.006, 0.003, "n_wh")


def dn_selector(x, y, z):
    """The table's jukebox box, against the window wall: a round-topped steel case, its song cards, buttons; dead."""
    with H.sub((x, y, z)):
        out = [(-0.12, 0.0), (0.12, 0.0), (0.12, 0.13)] + [(0.12 * _c(t), 0.13 + 0.085 * _s(t)) for t in arc(12, 0.0, _pi, True)[1:-1]] + [(-0.12, 0.13)]
        Pi = H.offset2d(out, 0.012)
        H.loft_rings("SongBox", [[(u, v, w) for (u, v) in Q] for (Q, w) in ((out, 0.0), (out, 0.075), (Pi, 0.088))], "n_ch")
        F = lambda u, v, w: (u, v, 0.086 + w)
        B = Batch("SongFace")
        B.plate(F, [(0.092 * _c(t), 0.125 + 0.065 * _s(t)) for t in arc(12, 0.0, _pi, True)] + [(-0.092, 0.07), (0.092, 0.07)], 0.0, 0.009, "n_rd", 0.002)
        for s in (-1, 1):
            B.plate(F, [(s * 0.045 - 0.034, 0.078), (s * 0.045 + 0.034, 0.078), (s * 0.045 + 0.034, 0.145), (s * 0.045 - 0.034, 0.145)], 0.0, 0.016, "n_pa", 0.0)
        for k in range(8):
            B.plate(F, [(-0.088 + k * 0.023, 0.03), (-0.072 + k * 0.023, 0.03), (-0.072 + k * 0.023, 0.052), (-0.088 + k * 0.023, 0.052)], 0.0, 0.012, "n_cr" if k != 5 else "n_rr", 0.003)
        B.done()


# ---------------------------------------------------------------- booths
def dn_cushion(base, sec, z0, z1, mk, pleats, depth=0.011):
    """Upholstery: the section sec [(x, y)] run along z in round stuffed pleats."""
    rings, n = [], pleats * 3
    for j in range(n + 1):
        k = j / n
        f = abs(_s(_pi * pleats * k)) ** 0.6
        ins = depth * (1 - f) + (0.02 if j in (0, n) else 0.0)
        rings.append([(x, y, z0 + (z1 - z0) * k) for (x, y) in H.offset2d(sec, ins)])
    return H.loft_rings(base, rings, mk, sharp=70)


def dn_bench(x0, x1, facing, seed):
    z0, z1 = 0.335, 1.495
    f = facing
    bx0, bx1 = (x0 + 0.004, x0 + 0.15) if f > 0 else (x1 - 0.15, x1 - 0.004)
    H.rb("BoothToe", x0 + 0.05, x1 - 0.05, 0.015, 0.12, z0 + 0.02, z1 - 0.05, 0.01, "n_gm")
    H.rb("BoothBase", x0 + 0.015, x1 - 0.015, 0.11, 0.335, z0 + 0.005, z1 - 0.02, 0.015, "n_ma")
    fx = x1 - 0.015 if f > 0 else x0 + 0.015
    for y in (0.165, 0.285):
        H.tb("BoothStrip", (fx, y, z0 + 0.02), (fx, y, z1 - 0.03), 0.009, "n_ch", 8)
    sx0, sx1 = (bx1 - 0.03, x1) if f > 0 else (x0, bx0 + 0.03)
    o = dn_cushion("BoothSeat", H.rrect(sx0, sx1, 0.325, 0.482, 0.055, 2), z0, z1, "n_rr", 8)
    if seed in (1, 4):       # slashed: the foam has seen better days
        H.densify(o, 0.09)
        cx, cz = (sx0 + sx1) / 2, 0.7 if seed == 1 else 1.1
        d = lambda p: 0.13 - math.hypot((p.x - cx) * 1.0, (p.z - cz) * 0.8) + 0.07 * H.N3(p, 9.0, seed)
        H.paint_rules(o, [("n_rd", lambda p, n: d(p) + 0.022 if p.y > 0.4 else -1.0, ["n_rr"]), ("n_mu", lambda p, n: d(p) if p.y > 0.4 else -1.0, ["n_rr", "n_rd"])])
    if seed == 2:            # mended once, in silver tape
        for q in (-38, 42):
            H.bx("BoothTape", ((sx0 + sx1) / 2, 0.4855, 0.95), (0.024, 0.0055, 0.15), "n_st", yaw=q)
    dn_cushion("BoothBack", H.rrect(bx0, bx1, 0.44, 1.02, 0.05, 2), z0, z1, "n_rr", 8, 0.012)
    cx = (bx0 + bx1) / 2
    H.revolve("BoothRoll", [(z0, 0.0), (z0, 0.045), (z0 + 0.012, 0.062), (z1 - 0.012, 0.062), (z1, 0.045), (z1, 0.0)], (cx, 1.056, 0.0), "z", "n_cr", 18)
    H.hoop("BoothRollCap", [(0.0, 0.05), (0.006, 0.066), (0.016, 0.066), (0.016, 0.05)], (cx, 1.056, z1 - 0.018), "z", "n_ch", 18)
    with H.sub((cx, 0.0, z1 - 0.006)):     # the aisle end: a steel-edged panel
        P_ = H.rrect(-0.068, 0.068, 0.34, 1.0, 0.05, 3)
        H.frame_ring("BoothEnd", P_, lambda u, v, w: (u, v, w), -0.012, 0.0105, 0.014, "n_ch")


def dn_table(x0, x1, laid):
    z0, z1 = 0.335, 1.45
    cx = (x0 + x1) / 2
    P_ = H.rrect(x0, x1, z0, z1, 0.09, 6)
    Pi = H.offset2d(P_, 0.006)
    o = H.loft_rings("BoothTable", [[(u, y, v) for (u, v) in Q] for (Q, y) in ((Pi, 0.724), (P_, 0.73), (P_, 0.762), (Pi, 0.77))], "n_pw")
    H.densify(o, 0.09)
    H.paint_rules(o, [("n_tn", lambda p, n: H.N3(p, 5.0, x0 * 7) - 0.36 if n.y > 0.9 else -1.0, ["n_pw"])])
    for y in (0.746,):
        H.sweep_tube("TableEdge", [(u, y, v) for (u, v) in P_], 0.0115, "n_ch", 6, closed=True)
    H.revolve("TableFoot", [(0.015, 0.0), (0.015, 0.2), (0.026, 0.2), (0.04, 0.17), (0.058, 0.09), (0.09, 0.05), (0.14, 0.04), (0.66, 0.04), (0.69, 0.06), (0.71, 0.13), (0.726, 0.14), (0.726, 0.0)], (cx, 0.0, 1.0), "y", "n_ch", 26)
    y = 0.7695
    dn_selector(cx, y, 0.35)
    dn_bottle(cx - 0.19, y, 0.42, "n_rr")
    dn_bottle(cx - 0.25, y, 0.5, "n_mu", "n_rr")
    dn_sugar(cx + 0.19, y, 0.42)
    dn_napkins(cx + 0.24, y, 0.53, 14)
    if laid:
        dn_mug(cx + 0.16, y, 0.9, yaw=200)
        H.revolve("Plate", [(0.0, 0.0), (0.0, 0.07), (0.014, 0.118), (0.018, 0.118), (0.009, 0.075), (0.009, 0.0)], (cx - 0.1, y, 1.2), "y", "n_wh", 28)
        H.sweep_tube("Fork", H.smooth_path([(cx - 0.26, y + 0.005, 1.12), (cx - 0.26, y + 0.008, 1.2), (cx - 0.255, y + 0.005, 1.3)], 3), 0.0045, "n_st", 6)
        for (u, v, q) in ((-0.13, 1.19, 0.02), (-0.08, 1.23, 0.015), (-0.09, 1.17, 0.012)):
            H.ball3("Crumb", (cx + u, y + 0.012, v), q, "n_pie", 8, 0.6, rings=4)
    else:
        H.revolve("MugTipped", [(0.0, 0.0), (0.0, 0.03), (0.08, 0.038), (0.084, 0.036), (0.08, 0.033), (0.02, 0.028), (0.02, 0.0)], (cx - 0.08, y + 0.038, 1.05), "x", "n_wh", 18)
        H.blot("Spill", (cx + 0.1, y - 0.0005, 1.06), 0.12, 0.08, 3, "n_wd", h=0.007, sides=30)
    with H.sub((cx - 0.04, y + 0.0035, 0.74 if laid else 1.28), yaw=24 if laid else -70):
        H.rb("Menu", -0.09, 0.09, -0.003, 0.005, -0.14, 0.14, 0.002, "n_rd")
        H.rb("MenuCard", -0.074, 0.074, 0.004, 0.011, -0.12, 0.12, 0.002, "n_pa")
        H.text_mesh("MenuText", "PIE", 0.06, lambda u, v, w: (-u, 0.0105 + w, v), 0.0065, "n_rd", bold=0.005)


def dn_booths():
    for k, (a0, a1, t0, t1, b0, b1) in enumerate(((0.45, 0.95, 1.05, 1.75, 1.85, 2.35), (2.4, 2.9, 3.0, 3.7, 3.8, 4.3))):
        with clutter("Booth", col=("fixed", (a0, b1, 0.3, 1.12, 0.32, 1.5)), separate=True):
            dn_bench(a0, a1, 1, k * 3 + 1)
            dn_table(t0, t1, k == 1)
            dn_bench(b0, b1, -1, k * 3 + 2)


# ---------------------------------------------------------------- counter, stools, back bar
def dn_stool(x, z):
    H.revolve("StoolFoot", [(0.015, 0.0), (0.015, 0.165), (0.028, 0.165), (0.042, 0.14), (0.06, 0.075), (0.1, 0.045), (0.16, 0.036), (0.6, 0.034), (0.63, 0.05), (0.645, 0.12), (0.65, 0.0)], (x, 0.0, z), "y", "n_ch", 24)
    dn_stool_seat(x, z)


def dn_stool_seat(x, z):
    H.revolve("StoolRing", [(0.642, 0.0), (0.642, 0.17), (0.65, 0.186), (0.66, 0.19), (0.668, 0.183), (0.674, 0.183), (0.684, 0.19), (0.692, 0.19), (0.7, 0.183), (0.708, 0.17), (0.708, 0.0)], (x, 0.0, z), "y", "n_ch", 30)
    H.revolve("StoolSeat", [(0.704, 0.0), (0.704, 0.172), (0.72, 0.182), (0.742, 0.178), (0.758, 0.155), (0.767, 0.09), (0.764, 0.03), (0.758, 0.0)], (x, 0.0, z), "y", "n_rr", 30)


def dn_counter():
    X0, X1_, Z0, Z1_ = 1.4, 5.2, 3.36, 3.9
    S_ = (1.75, 2.55, 3.35, 4.15, 4.9)
    xb = 1.95        # where the blast broke the top off
    with clutter("Counter", col=("fixed", (X0, X1_, 0.015, 1.0, 2.76, 3.9)), separate=True):
        H.rb("CounterToe", X0 + 0.06, X1_ - 0.06, 0.015, 0.13, Z0 + 0.06, Z1_ - 0.06, 0.008, "n_gm")
        H.rb("CounterCore", X0 + 0.02, X1_ - 0.02, 0.12, 0.985, Z0 + 0.02, Z1_ - 0.02, 0.01, "n_wl")
        F = WF("x", Z0 + 0.02, -1)
        for i, (u, v) in enumerate(((1.42, 2.3), (2.304, 3.25), (3.254, 4.2), (4.204, 5.18))):
            o = sheet("CounterFlute", F, flute(u, v, 0.079, 0.02, 0.008), 0.192, 0.908, "v", "n_mt", 1 if i else 8,
                      None if i else (lambda a, y, d: (a, y, d + 0.1 * max(0.0, 1 - (a - 1.42) / 0.5) ** 2 * (0.5 + 0.5 * _s(y * 5)))))
            if i in (0, 2):
                H.rust_on(o, "n_mt", 20 + i, 0.58, k=2.6, L=0.2, **N_RUST)
        for (y0, y1) in ((0.13, 0.2), (0.9, 0.965)):
            o = sheet("CounterBand", F, flute(y0, y1, 0.033, 0.012, 0.014, 3), xb - 0.2, 5.19, "h", "n_ch")
        E = WF("z", X1_ - 0.02, 1)
        sheet("CounterFlute", E, flute(Z0 + 0.02, Z1_ - 0.02, 0.1, 0.018, 0.001), 0.13, 0.965, "v", "n_mt")
        G = WF("x", Z1_ - 0.02, 1)          # the staff's side: sliding doors
        B = Batch("CounterDoor")
        for k in range(4):
            u = 1.52 + k * 0.9
            B.plate(G.P, H.rrect(u, u + 0.84, 0.2, 0.92, 0.02, 2), 0.0, 0.016, "n_cr" if k != 2 else "n_gy", 0.005)
            B.plate(G.P, H.rrect(u + 0.07, u + 0.11, 0.48, 0.68, 0.018, 3), 0.014, 0.0245, "n_gm", 0.002)
        B.done()
        P_ = [(xb, Z0 - 0.06), (5.14, Z0 - 0.06)] + [(5.14 + 0.1 * _s(t), Z0 + 0.04 - 0.1 * _c(t)) for t in arc(6, 0.0, _pi / 2, True)[1:]]
        P_ += [(5.24 - 0.1 + 0.1 * _c(t), Z1_ - 0.06 + 0.1 * _s(t)) for t in arc(6, 0.0, _pi / 2, True)] + [(xb - 0.12, Z1_ + 0.04), (xb - 0.02, 3.72), (xb - 0.16, 3.6), (xb + 0.04, 3.45)]
        o = H.loft_rings("CounterTop", [[(u, y, v) for (u, v) in H.offset2d(P_, e)] for (y, e) in ((0.985, 0.004), (0.99, 0.0), (1.05, 0.0), (1.06, 0.008))], "n_cr")
        H.densify(o, 0.12)
        H.paint_rules(o, [("n_tn", lambda p, n: H.N3(p, 3.4, 5) + 0.4 * H.N3(p, 9, 2) - 0.34 if n.y > 0.9 else -1.0, ["n_cr"]),
                          ("n_wl", lambda p, n: xb + 0.06 + 0.06 * H.N3(p, 8, 3) - p.x, ["n_cr", "n_tn"])])
        edge = [(u, v) for (u, v) in P_[0:14]]
        for y in (1.0, 1.02, 1.04):
            H.sweep_tube("CounterEdge", [(u, y, v) for (u, v) in H.offset2d(P_, -0.003)[0:14]], 0.0105, "n_ch", 8)
        H.broken_slab("CounterBit", [(-0.24, -0.26), (0.2, -0.24), (0.14, -0.05), (0.26, 0.08), (0.12, 0.27), (-0.22, 0.25)], 0.05, "n_cr", "n_wl", 4, (1.66, 0.985, 3.6), yaw=6, tip=7)
        for (x, y, z, L, q, p) in ((1.5, 1.0, 3.4, 0.3, 30, 12), (1.75, 0.99, 3.85, 0.34, -50, 16)):
            H.bx("CounterSplinter", (x, y, z), (L / 2, 0.012, 0.02), "n_wl", yaw=q, roll=p)
        H.tb("FootRail", (X0 + 0.25, 0.22, 3.2), (X1_ - 0.1, 0.22, 3.2), 0.02, "n_ch", 14)
        for x in (1.9, 2.95, 4.0, 5.0):
            H.sweep_tube("FootRailArm", H.smooth_path([(x, 0.22, 3.2), (x, 0.19, 3.28), (x, 0.24, 3.385)], 4), 0.013, "n_ch", 8)
        for x in S_[1:]:
            dn_stool(x, 2.95)
    # the first stool: its stump, and the rest of it by the hole
    H.revolve("StoolStump", [(0.015, 0.0), (0.015, 0.165), (0.028, 0.165), (0.042, 0.14), (0.06, 0.075), (0.1, 0.045), (0.16, 0.036), (0.24, 0.034), (0.215, 0.02), (0.15, 0.0)], (S_[0], 0.0, 2.95), "y", "n_ch", 24)
    with H.sub((1.28, 0.037, 2.6), yaw=38, roll=76):
        dn_stool_seat(0, 0)
        H.revolve("StoolPost", [(0.1, 0.0), (0.1, 0.02), (0.13, 0.034), (0.6, 0.034), (0.63, 0.05), (0.645, 0.12), (0.65, 0.0)], (0, 0, 0), "y", "n_ch", 20)
    dn_on_counter()


def dn_on_counter():
    y = 1.0595
    # the pie stand: half a pie, petrified, under a glass dome
    c = (4.6, y, 3.62)
    H.revolve("PieStand", [(0.0, 0.0), (0.0, 0.075), (0.01, 0.07), (0.03, 0.02), (0.09, 0.016), (0.1, 0.05), (0.105, 0.18), (0.115, 0.185), (0.118, 0.175), (0.112, 0.0)], c, "y", "n_ch", 30)
    cut = lambda R, e: [(0.0, 0.0)] + [(R * _c(t), R * _s(t)) for t in arc(16, 0.9 + e, 5.6 - e, True)]
    for (R, a, b, mk, e) in ((0.125, 0.111, 0.15, "n_pie", 0.0), (0.112, 0.14, 0.158, "n_rd", 0.1)):
        H.slab("Pie", cut(R, e), lambda u, v, w: (c[0] + u, y + w, c[2] + v), a, b, mk)
    H.sweep_tube("PieCrust", [(c[0] + 0.122 * _c(t), y + 0.153, c[2] + 0.122 * _s(t)) for t in arc(20, 0.95, 5.55, True)], 0.011, "n_pie", 8)
    for q in (-0.05, 0.0, 0.05):
        L = math.sqrt(0.112 ** 2 - q * q)
        H.rb("PieLattice", c[0] - L, c[0] + (0.0 if abs(q) < 0.06 else L), y + 0.154, y + 0.1655, c[2] + q - 0.008, c[2] + q + 0.008, 0.003, "n_pie")
    H.hoop("PieDome", [(0.117, 0.165), (0.2, 0.163), (0.26, 0.135), (0.295, 0.08), (0.307, 0.01), (0.303, 0.01), (0.291, 0.078), (0.257, 0.132), (0.199, 0.159), (0.117, 0.161)], c, "y", "city_glass", 24)
    H.revolve("PieKnob", [(0.303, 0.0), (0.303, 0.012), (0.318, 0.01), (0.33, 0.018), (0.345, 0.0)], c, "y", "n_ch", 16)
    # the till: pressed brass and black, its flag up
    with H.sub((3.72, y, 3.66), yaw=180):      # its keys face the staff
        prof = [(-0.16, 0.0), (0.16, 0.0), (0.16, 0.3), (0.1, 0.35), (0.02, 0.34), (-0.05, 0.2), (-0.15, 0.13)]
        H.loft_rings("Till", [[(x, b, a) for (a, b) in H.offset2d(prof, e)] for (x, e) in ((-0.19, 0.012), (-0.18, 0.0), (0.18, 0.0), (0.19, 0.012))], "n_gn")
        for s in (-1, 1):
            H.sweep_tube("TillTrim", [(s * 0.186, b, a) for (a, b) in H.offset2d(prof, 0.008)], 0.0098, "n_br", 6, closed=True)
        F = lambda u, v, w: (u, 0.165 + v * 0.573 + w * 0.82, -0.1 + v * 0.82 - w * 0.573)
        for j in range(4):
            for i in range(6):
                p, q = F(-0.125 + i * 0.05, -0.04 + j * 0.03, -0.002), F(-0.125 + i * 0.05, -0.04 + j * 0.03, 0.02)
                H.tb("TillKey", p, q, 0.0105, "n_cr" if i < 5 else "n_rr", 10)
        H.rb("TillDrawer", -0.17, 0.17, 0.02, 0.1, -0.27, -0.14, 0.008, "n_gn")
        H.rb("TillWell", -0.155, 0.155, 0.075, 0.106, -0.255, -0.155, 0.004, "n_bk")
        H.ball3("TillKnob", (0, 0.06, -0.28), 0.014, "n_br", 12, rings=6)
        for s in (-1, 1):
            G = lambda u, v, w, s=s: (s * u, v, 0.06 + s * w)
            B = Batch("TillFlag")
            B.plate(G, H.rrect(-0.1, 0.1, 0.34, 0.42, 0.015, 3), 0.0, 0.008, "n_pa", 0.0)
            B.done()
            H.text_mesh("TillText", "NO SALE", 0.034, lambda u, v, w, G=G: G(u, 0.385 + v, 0.0075 + w), 0.007, "n_rd", bold=0.004)
    # a malt mixer, its cup still on
    with H.sub((2.75, y, 3.72), yaw=170):
        H.loft_rings("MixerFoot", [[(u, q, v) for (u, v) in H.rrect(-a, a, -a * 1.15, a * 1.15, 0.05, 4)] for (q, a) in ((0.0, 0.085), (0.02, 0.085), (0.032, 0.07))], "n_mt")
        H.sweep_tube("MixerNeck", H.smooth_path([(0, 0.02, 0.055), (0, 0.2, 0.06), (0, 0.36, 0.055), (0, 0.42, 0.01)], 5), 0.026, "n_ch", 14)
        H.revolve("MixerHead", [(0.35, 0.0), (0.35, 0.03), (0.37, 0.052), (0.43, 0.058), (0.47, 0.045), (0.49, 0.015), (0.49, 0.0)], (0, 0, -0.03), "y", "n_mt", 22)
        H.revolve("MixerCup", [(0.06, 0.0), (0.06, 0.036), (0.23, 0.05), (0.234, 0.052), (0.236, 0.048), (0.08, 0.034), (0.08, 0.0)], (0, 0, -0.03), "y", "n_ch", 22)
        H.tb("MixerRod", (0, 0.36, -0.03), (0, 0.1, -0.03), 0.005, "n_st", 8)
    dn_mug(2.25, y, 3.5, yaw=30)
    dn_mug(3.1, y, 3.48, "n_ml", 110)
    dn_mug(4.2, y, 3.5, yaw=250, full=False)
    dn_napkins(2.5, y, 3.46)
    dn_napkins(3.4, y, 3.45, 8)
    dn_bottle(3.26, y, 3.5, "n_rr")
    dn_bottle(2.38, y, 3.54, "n_mu", "n_rr")
    dn_sugar(4.36, y, 3.45)
    for k in range(5):
        H.revolve("PlateStack", [(0.0, 0.0), (0.0, 0.065), (0.012, 0.11), (0.016, 0.11), (0.011, 0.0)], (5.0 + 0.004 * (k % 3), y + 0.0135 * k, 3.6 - 0.004 * (k % 2)), "y", "n_wh" if k != 3 else "n_ml", 26)
    H.revolve("Bell", [(0.0, 0.0), (0.0, 0.045), (0.01, 0.045), (0.014, 0.036), (0.03, 0.033), (0.046, 0.018), (0.05, 0.006), (0.06, 0.006), (0.06, 0.0)], (KX - 0.1, 1.1075, 3.05), "y", "n_br", 20)


def dn_backbar():
    X0, X1_, Z0 = 2.9, 5.4, 5.3
    W = WF_B.inner(T)
    with clutter("BackBar", col=("fixed", (X0, X1_, 0.015, 0.9, Z0, Z1 - T)), separate=True):
        H.rb("BackBarBody", X0 + 0.01, X1_ - 0.01, 0.1, 0.9, Z0 + 0.02, Z1 - T - 0.03, 0.01, "n_ma")
        H.rb("BackBarToe", X0 + 0.04, X1_ - 0.04, 0.015, 0.11, Z0 + 0.07, Z1 - T - 0.04, 0.006, "n_gm")
        F = WF("x", Z0 + 0.02, -1)
        for k in range(4):
            u = X0 + 0.04 + k * 0.608
            if k == 1:         # one door hangs open, its shelf empty
                B = Batch("BackBarHole")
                B.plate(F.P, [(u, 0.14), (u + 0.58, 0.14), (u + 0.58, 0.84), (u, 0.84)], 0.0, 0.0075, "n_bk", 0.0)
                B.plate(F.P, [(u + 0.01, 0.47), (u + 0.57, 0.47), (u + 0.57, 0.5), (u + 0.01, 0.5)], 0.0, 0.0145, "n_st", 0.0)
                B.done()
                with H.sub((u + 0.58, 0.14, Z0 + 0.004), yaw=-62):
                    H.rb("BackBarDoor", -0.58, 0.0, 0.0, 0.7, -0.018, 0.0, 0.008, "n_ml")
                continue
            B = Batch("BackBarDoor")
            B.plate(F.P, H.rrect(u, u + 0.58, 0.14, 0.84, 0.025, 3), 0.0, 0.018, "n_ml", 0.006)
            B.done()
            H.sweep_tube("BackBarPull", H.smooth_path([F.P(u + 0.5, 0.62, 0.015), F.P(u + 0.5, 0.63, 0.045), F.P(u + 0.5, 0.75, 0.045), F.P(u + 0.5, 0.76, 0.015)], 4), 0.008, "n_ch", 8)
        o = H.rb("BackBarTop", X0 - 0.03, X1_ + 0.03, 0.895, 0.94, Z0 - 0.03, Z1 - T - 0.024, 0.014, "n_ch")
    # quilted steel behind it: diamonds stamped in sheets, a screw at every crossing
    h, cols, rows_, x0, y0 = 0.1, 25, 12, X0 - 0.02, 0.945
    Q = Batch("Quilt", 4.0)
    out = Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))
    for i in range(cols + 1):
        for j in range(rows_ + 1):
            if (i + j) % 2 == 0:
                continue
            ring = [(min(cols, i + 1), j), (i, min(rows_, j + 1)), (max(0, i - 1), j), (i, max(0, j - 1))]
            ring = [p for p in ring if p != (i, j)]
            if len(ring) < 3:
                continue        # a corner: nothing but an edge seen twice
            cu, cv = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
            g = 0.95        # each diamond stands on its own, a dark groove round it
            ring = [(cu + (p[0] - cu) * g, cv + (p[1] - cv) * g) for p in ring]
            for k in range(len(ring)):
                a, b = ring[k], ring[(k + 1) % len(ring)]
                Q.face([W.P(x0 + a[0] * h, y0 + a[1] * h, 0.011), W.P(x0 + b[0] * h, y0 + b[1] * h, 0.011), W.P(x0 + cu * h, y0 + cv * h, 0.03)], "n_ch" if k % 2 else "n_st", tuple(out))
    Q.plate(W.P, [(x0, y0), (x0 + cols * h, y0), (x0 + cols * h, y0 + rows_ * h), (x0, y0 + rows_ * h)], 0.0, 0.0105, "n_sd", 0.0)
    Q.done()
    for a in (x0, x0 + cols * h):
        H.loft_rings("QuiltEdge", [[W.P(a + 0.014 * _c(t), y, 0.006 + 0.016 * max(0.0, _s(t))) for t in arc(10)] for y in (0.94, y0 + rows_ * h)], "n_ch")
    yt = y0 + rows_ * h
    H.loft_rings("QuiltEdge", [[W.P(a, yt + 0.014 * _c(t), 0.006 + 0.016 * max(0.0, _s(t))) for t in arc(10)] for a in (x0 - 0.01, x0 + cols * h + 0.01)], "n_ch")
    # two coffee urns, gauges and taps
    H.rb("UrnTray", 4.36, 5.2, 0.9385, 0.97, 5.36, 5.8, 0.01, "n_st")
    for (x, hh) in ((4.57, 0.6), (4.98, 0.6)):
        o = H.revolve("Urn", [(0.965, 0.0), (0.965, 0.15), (0.985, 0.165), (1.0, 0.165), (1.01, 0.158), (1.36, 0.158), (1.37, 0.166), (1.39, 0.166), (1.4, 0.155), (1.44, 0.12), (1.465, 0.05), (1.48, 0.02), (1.5, 0.024), (1.51, 0.0)], (x, 0.0, 5.6), "y", "n_ch", 32)
        if x > 4.8:
            H.rust_on(o, "n_ch", 12, 0.55, k=4.0, L=0.12, **N_RUST)
        H.revolve("UrnTap", [(-0.005, 0.0), (-0.005, 0.02), (-0.05, 0.014), (-0.075, 0.014), (-0.075, 0.0)], (x, 1.04, 5.445), "z", "n_br", 12)
        H.tb("UrnSpout", (x, 1.045, 5.385), (x, 1.0, 5.385), 0.009, "n_br", 10)
        H.tb("UrnLever", (x, 1.04, 5.385), (x + 0.02, 1.1, 5.375), 0.006, "n_bk", 8)
        H.revolve("UrnGauge", [(0.0, 0.04), (-0.018, 0.04), (-0.022, 0.034), (-0.022, 0.0)], (x, 1.24, 5.447), "z", "n_br", 20)
        H.revolve("UrnDial", [(-0.02, 0.031), (-0.0285, 0.031), (-0.0285, 0.0)], (x, 1.24, 5.447), "z", "n_pa", 18)
        H.bx("UrnNeedle", (x + 0.008, 1.246, 5.4165), (0.003, 0.017, 0.0035), "n_rd", roll=-40)
    # the pie case: round-shouldered, its front glass out
    px0, px1, pz0, pz1 = 3.02, 3.86, 5.4, 5.82
    for (x, z) in ((px0, pz0), (px1, pz0), (px0, pz1), (px1, pz1)):
        H.rb("CasePost", x - 0.012, x + 0.012, 0.938, 1.4, z - 0.012, z + 0.012, 0.004, "n_ch")
    H.rb("CaseTop", px0 - 0.02, px1 + 0.02, 1.395, 1.43, pz0 - 0.02, pz1 + 0.02, 0.014, "n_ch")
    H.rb("CaseBack", px0, px1, 0.946, 1.39, pz1 - 0.006, pz1 + 0.006, 0.003, "n_st")
    for (k, y) in enumerate((0.955, 1.17)):
        H.rb("CaseShelf", px0 + 0.014, px1 - 0.014, y - 0.008, y + 0.004, pz0 - 0.004, pz1 - 0.016, 0.003, "n_ch")
        for x in (px0 + 0.012, px1 - 0.012) if k else ():      # its rails, post to post
            H.rb("CaseRail", x - 0.009, x + 0.009, y - 0.026, y - 0.006, pz0 + 0.002, pz1 - 0.002, 0.003, "n_st")
        for (j, x) in enumerate((3.2, 3.48, 3.7)):
            if (k, j) in ((0, 1), (1, 2)):
                continue
            H.revolve("CasePie", [(0.0, 0.0), (0.0, 0.085), (0.03, 0.112), (0.036, 0.112), (0.034, 0.098), (0.05, 0.06), (0.056, 0.0)], (x, y + 0.004, 5.6), "y", ("n_pie", "n_tn", "n_cu")[(j + k) % 3], 24)
    for x in (px0, px1):
        H.slab("CaseGlass", [(pz0, 0.965), (pz1 - 0.012, 0.965), (pz1 - 0.012, 1.39), (pz0, 1.39)], lambda u, v, w, x=x: (x + w, v, u), -0.003, 0.003, "city_glass")
    for (a, sh) in ((3.15, 0.14), (3.5, 0.08), (3.74, 0.17)):
        H.slab("CaseGlass", [(a - 0.07, 0.962), (a + 0.08, 0.962), (a + 0.02, 0.962 + sh)], lambda u, v, w: (u, v, pz0 + w), -0.003, 0.003, "city_glass")
    # mugs on a glass-rail shelf, some on their hooks, the menu over it
    H.rb("MugShelf", 3.0, 4.42, 1.6, 1.625, 5.68, 5.9, 0.008, "n_ch")
    for x in (3.1, 3.7, 4.32):
        H.sweep_tube("ShelfArm", H.smooth_path([(x, 1.5, 5.885), (x, 1.5, 5.82), (x, 1.6, 5.72)], 4), 0.009, "n_ch", 8)
    for k in range(7):
        if k not in (2, 5):
            dn_mug(3.1 + 0.2 * k, 1.6245, 5.79, ("n_wh", "n_wh", "n_ml", "n_wh")[k % 4], 40 * k, False, False)
    P_ = H.rrect(3.0, 5.35, 2.22, 3.2, 0.12, 6)
    B = Batch("MenuBoard")
    B.plate(W.P, H.offset2d(P_, 0.012), 0.0, 0.03, "n_gm", 0.004)
    B.done()
    H.frame_ring("MenuRim", P_, W.P, 0.03, 0.052, 0.05, "n_rr")
    H.sweep_tube("MenuBead", [W.P(a, y, 0.05) for (a, y) in H.offset2d(P_, 0.025)], 0.011, "n_ch", 8, closed=True)
    dn_text(W, "TODAY'S MENU", 0.15, 4.15, 3.04, 0.0295, "n_mu", 0.009, 0.008)
    for k, (a, b) in enumerate((("COFFEE", "1 BULLET"), ("PIE", "2 BULLETS"), ("EGGS", "DON'T ASK"), ("SOUP", "SEE FLOOR"))):
        y = 2.84 - 0.145 * k
        for (t, right) in ((a, False), (b, True)):
            o = dn_text(W, t, 0.088, 4.15, y, 0.0295, "n_wh", 0.009, 0.004)
            xs = [b2g(v.co).x for v in o.data.vertices]
            sh = (5.2 - max(xs)) if not right else (3.1 - min(xs))     # the reader's left is +x here
            o.data.transform(Matrix.Translation((sh, 0, 0)))


def dn_clock():
    """The car's clock on the kitchen wall, stopped; its neon ring is dead glass."""
    W, a, y = WK, 3.65, 2.8
    H.revolve("ClockCase", [(0.0, 0.0), (0.0, 0.235), (-0.03, 0.24), (-0.045, 0.228), (-0.045, 0.2), (-0.03, 0.194), (-0.03, 0.0)], W.P(a, y, 0.0), "x", "n_ch", 36)
    H.revolve("ClockFace", [(-0.028, 0.196), (-0.0365, 0.196), (-0.0365, 0.0)], W.P(a, y, 0.0), "x", "n_pa", 36)
    H.hoop("ClockNeon", [(-0.054 + 0.008 * _s(t), 0.214 + 0.008 * _c(t)) for t in arc(8)], W.P(a, y, 0.0), "x", "bulb_dead", 36)
    B = Batch("ClockMarks")
    for k, t in enumerate(arc(12)):
        e = 0.05 if k % 3 == 0 else 0.028
        c, s = _c(t), _s(t)
        B.plate(W.P, [(a + (0.175 - e) * c - 0.007 * s, y + (0.175 - e) * s + 0.007 * c), (a + (0.175 - e) * c + 0.007 * s, y + (0.175 - e) * s - 0.007 * c),
                      (a + 0.175 * c + 0.007 * s, y + 0.175 * s - 0.007 * c), (a + 0.175 * c - 0.007 * s, y + 0.175 * s + 0.007 * c)], 0.035, 0.0445, "n_rd", 0.0)
    for (t, L, d) in ((2.2, 0.1, 0.0), (0.6, 0.15, 0.0075)):
        c, s = _c(t), _s(t)
        B.plate(W.P, [(a - 0.02 * c - 0.007 * s, y - 0.02 * s + 0.007 * c), (a - 0.02 * c + 0.007 * s, y - 0.02 * s - 0.007 * c), (a + L * c, y + L * s)], 0.036 + d, 0.0525 + d, "n_bk", 0.0)
    B.done()
    H.tb("ClockPin", W.P(a, y, 0.036), W.P(a, y, 0.066), 0.012, "n_br", 12)
    # the way out, in green, over the street door
    W = WF_F.inner(T)
    H.rb("ExitBox", 4.72, 5.28, 2.6, 2.84, T + 0.005, T + 0.085, 0.014, "n_gm")
    B = Batch("ExitSign")
    B.plate(W.P, H.rrect(4.75, 5.25, 2.63, 2.81, 0.015, 2), 0.08, 0.092, "exit", 0.0)
    B.done()
    dn_text(W, "EXIT", 0.11, 5.0, 2.72, 0.0915, "n_gn", 0.008, 0.01)


# ---------------------------------------------------------------- the kitchen
def dn_kitchen():
    x0, x1, z0, z1 = 6.0, 6.9, 0.34, 1.0
    with clutter("Range", col=("fixed", (x0, x1, 0.015, 0.9, z0, z1)), separate=True):
        o = H.rb("RangeBody", x0, x1, 0.11, 0.9, z0, z1 - 0.02, 0.014, "n_st")
        H.rust_on(o, "n_st", 33, 0.55, low=0.12, k=3.2, L=0.15, stain="n_wd", rust="n_so")
        for x in (x0 + 0.06, x1 - 0.06):
            for z in (z0 + 0.06, z1 - 0.1):
                H.tb("RangeLeg", (x, 0.015, z), (x, 0.12, z), 0.024, "n_gm", 12, 0.03)
        F = WF("x", z1 - 0.02, 1)
        for k in range(2):
            u = x0 + 0.03 + k * 0.425
            B = Batch("OvenDoor")
            B.plate(F.P, H.rrect(u, u + 0.415, 0.15, 0.68, 0.025, 3), 0.0, 0.02, "n_sd", 0.006)
            B.done()
            H.frame_ring("OvenGlass", H.rrect(u + 0.08, u + 0.335, 0.28, 0.5, 0.03, 3), F.P, 0.0, 0.037, 0.02, "n_ch")
            B = Batch("OvenPane")
            B.plate(F.P, H.rrect(u + 0.088, u + 0.327, 0.288, 0.492, 0.02, 3), 0.012, 0.0285, "n_bk", 0.0)
            B.done()
            H.sweep_tube("OvenPull", H.smooth_path([F.P(u + 0.05, 0.62, 0.015), F.P(u + 0.06, 0.62, 0.05), F.P(u + 0.355, 0.62, 0.05), F.P(u + 0.365, 0.62, 0.015)], 4), 0.011, "n_ch", 10)
        for k in range(6):
            u = x0 + 0.09 + k * 0.144
            H.revolve("RangeKnob", [(0.0, 0.0), (0.0, 0.03), (0.01, 0.03), (0.014, 0.022), (0.034, 0.019), (0.036, 0.0)], F.P(u, 0.785, 0.0), "z", "n_bk" if k != 4 else "n_rd", 16)
        H.rb("RangeTop", x0 - 0.004, x1 + 0.004, 0.895, 0.925, z0, z1 + 0.004, 0.01, "n_gm")
        for (x, z) in ((6.16, 0.52), (6.44, 0.52), (6.16, 0.82), (6.44, 0.82)):     # four gas rings under iron grates
            H.hoop("Burner", [(0.914, 0.03), (0.936, 0.034), (0.938, 0.05), (0.914, 0.054)], (x, 0.0, z), "y", "n_cu", 18)
            for e in (-0.125, 0.0, 0.125):
                H.rb("Grate", x + e - 0.006, x + e + 0.006, 0.924, 0.957, z - 0.135, z + 0.135, 0.004, "n_bk")
            for e in (-0.13, 0.13):
                H.rb("Grate", x - 0.13, x + 0.13, 0.924, 0.95, z + e - 0.006, z + e + 0.006, 0.004, "n_bk")
        H.rb("Griddle", 6.6, 6.88, 0.922, 0.945, 0.38, 0.97, 0.008, "n_sd")
        H.rb("GriddleLip", 6.59, 6.89, 0.932, 0.985, 0.365, 0.385, 0.006, "n_st")
    # on it: a skillet with the last egg, a dented stock pot
    with H.sub((6.44, 0.957, 0.82), yaw=-25):
        H.revolve("Skillet", [(0.0, 0.0), (0.0, 0.1), (0.035, 0.125), (0.04, 0.125), (0.04, 0.118), (0.012, 0.098), (0.012, 0.0)], (0, 0, 0), "y", "n_gm", 28)
        H.sweep_tube("SkilletGrip", H.smooth_path([(0.118, 0.028, 0), (0.18, 0.04, 0), (0.3, 0.045, 0)], 3), 0.011, "n_gm", 8)
        H.blot("Egg", (0, 0.0115, 0), 0.062, 0.05, 4, "n_pa", h=0.008, sides=26)
        H.revolve("Yolk", [(0.017, 0.0), (0.017, 0.022), (0.026, 0.015), (0.029, 0.0)], (0.01, 0, 0.005), "y", "n_gn", 16)
    H.revolve("StockPot", [(0.0, 0.0), (0.0, 0.12), (0.01, 0.125), (0.19, 0.125), (0.196, 0.131), (0.202, 0.126), (0.198, 0.119), (0.05, 0.118), (0.05, 0.0)], (6.16, 0.957, 0.52), "y", "n_st", 30)
    for s in (-1, 1):
        H.sweep_tube("PotEar", H.smooth_path([(6.16 + s * 0.12, 1.09, 0.49), (6.16 + s * 0.16, 1.1, 0.49), (6.16 + s * 0.16, 1.1, 0.55), (6.16 + s * 0.12, 1.09, 0.55)], 3), 0.008, "n_st", 8)
    # the hood: a folded steel canopy, open underneath, filters in it, grease on its lip
    rect = lambda a, b, c, d, y: [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]
    sub4 = lambda R: [tuple(Vector(R[i]).lerp(Vector(R[(i + 1) % 4]), k / 3)) for i in range(4) for k in range(3)]
    o = H.loft_rings("Hood", [sub4(q) for q in (rect(6.3, 6.6, 0.36, 0.6, 2.28), rect(5.99, 6.91, 0.35, 1.06, 2.08), rect(5.97, 6.93, 0.33, 1.08, 2.06), rect(5.95, 6.95, 0.315, 1.1, 2.08), rect(5.95, 6.95, 0.315, 1.1, 2.17), rect(6.22, 6.68, 0.315, 0.7, 2.62), rect(6.24, 6.66, 0.315, 0.69, ROOF - 0.31))], "n_ch", sharp=25)
    H.rust_on(o, "n_ch", 41, 0.56, low=2.08, k=3.2, L=0.15, stain="n_wd", rust="n_so")
    for k in range(4):
        with H.sub((6.17 + 0.19 * k, 2.15, 0.72), pitch=-14):
            H.rb("HoodFilter", -0.088, 0.088, -0.01, 0.01, -0.26, 0.26, 0.004, "n_sd")
            for j in range(5):
                H.rb("HoodSlat", -0.08, 0.08, -0.022, -0.008, -0.21 + j * 0.1, -0.17 + j * 0.1, 0.003, "n_wd")
    for y in (3.05, 3.4):
        H.frame_ring("DuctStrap", [(6.235, 0.31), (6.665, 0.31), (6.665, 0.697), (6.235, 0.697)], lambda u, v, w, y=y: (u, y + w, v), -0.014, 0.014, 0.03, "n_sd", grip=0.02)
    # the pass table under the hatch
    with clutter("PrepTable", col=("fixed", (5.93, 6.5, 0.84, 0.9, 1.55, 3.25)), separate=True):
        o = H.rb("PrepTop", 5.93, 6.5, 0.855, 0.9, 1.55, 3.25, 0.012, "n_ch")
        H.rust_on(o, "n_ch", 51, 0.58, k=3.0, L=0.15, **N_RUST)
        for k in range(7):
            H.rb("PrepShelf", 5.965 + k * 0.073, 6.03 + k * 0.073, 0.25, 0.272, 1.6, 3.2, 0.005, "n_st")
        for z in (1.63, 3.17):
            H.rb("PrepBar", 5.96, 6.47, 0.222, 0.252, z - 0.016, z + 0.016, 0.005, "n_st")
        for x in (5.975, 6.455):
            for z in (1.6, 3.2):
                H.tb("PrepLeg", (x, 0.04, z), (x, 0.858, z), 0.02, "n_st", 14)
                H.tb("PrepFoot", (x, 0.015, z), (x, 0.05, z), 0.028, "n_gm", 14, 0.022)
    y = 0.8995
    H.rb("CutBoard", 6.02, 6.42, y, y + 0.03, 2.55, 3.05, 0.01, "n_tn")
    with H.sub((6.24, y + 0.026, 2.78), yaw=70, roll=14):        # the cleaver, where it was left
        H.slab("Cleaver", [(-0.11, 0.0), (0.09, 0.0), (0.09, 0.1), (-0.1, 0.11)], lambda u, v, w: (u, v, w), -0.003, 0.003, "n_ch")
        H.rb("CleaverGrip", 0.08, 0.22, 0.066, 0.098, -0.012, 0.012, 0.008, "n_wd")
    H.revolve("MixBowl", [(0.0, 0.0), (0.0, 0.06), (0.03, 0.12), (0.09, 0.165), (0.1, 0.172), (0.104, 0.166), (0.09, 0.158), (0.035, 0.113), (0.012, 0.05), (0.012, 0.0)], (6.2, y, 2.05), "y", "n_ml", 30)
    H.tb("BowlSpoon", (6.2, y + 0.03, 2.1), (6.12, y + 0.25, 1.86), 0.01, "n_wl", 8)
    H.revolve("PlateStack", [(0.0, 0.0), (0.0, 0.07), (0.012, 0.11), (0.016, 0.11), (0.011, 0.0)], (6.16, y, 1.7), "y", "n_wh", 26)
    H.revolve("PlateStack", [(0.0, 0.0), (0.0, 0.07), (0.012, 0.11), (0.016, 0.11), (0.011, 0.0)], (6.165, y + 0.0135, 1.704), "y", "n_wh", 26)
    for (z, R, hh, mk) in ((2.85, 0.15, 0.2, "n_st"), (2.42, 0.13, 0.26, "n_ch"), (1.9, 0.12, 0.16, "n_rd")):
        H.revolve("ShelfPot", [(0.0, 0.0), (0.0, R - 0.005), (0.01, R), (hh, R), (hh + 0.008, R + 0.006), (hh + 0.012, R), (hh + 0.02, R * 0.9), (hh + 0.035, 0.02), (hh + 0.05, 0.025), (hh + 0.06, 0.0)], (6.22, 0.2715, z), "y", mk, 26)
    # pans, a colander and a ladle along the rail on the end wall
    W = WF_E.inner(T)
    H.tb("PanRail", W.P(0.7, 1.9, 0.06), W.P(3.3, 1.9, 0.06), 0.011, "n_ch", 12)
    for a in (0.72, 2.0, 3.28):
        H.sweep_tube("PanRailArm", H.smooth_path([W.P(a, 1.94, 0.004), W.P(a, 1.94, 0.045), W.P(a, 1.9, 0.06)], 3), 0.008, "n_ch", 8)
    for (a, R, kind) in ((0.98, 0.15, 0), (1.42, 0.12, 0), (1.8, 0.0, 1), (2.22, 0.17, 2), (2.68, 0.13, 0), (3.05, 0.0, 1)):
        H.sweep_tube("PanHook", H.smooth_path([W.P(a, 1.86, 0.06), W.P(a, 1.9, 0.076), W.P(a, 1.915, 0.06), W.P(a, 1.9, 0.046)], 3), 0.005, "n_st", 6)
        if kind == 1:
            H.tb("LadleRod", W.P(a, 1.87, 0.055), W.P(a, 1.56, 0.055), 0.0065, "n_ch", 8)
            H.revolve("LadleCup", [(0.0, 0.0), (0.005, 0.03), (0.035, 0.048), (0.04, 0.045), (0.012, 0.027), (0.008, 0.0)], W.P(a, 1.525, 0.055), "y", "n_ch", 18)
            continue
        yc = 1.86 - 0.19 - R
        x = X1 - T
        H.revolve("HungPan", [(-0.028, 0.0), (-0.028, R - 0.02), (-0.066, R), (-0.07, R - 0.003), (-0.034, R - 0.028), (-0.034, 0.0)], (x, yc, a), "x", "n_gm" if kind == 0 else "n_ml", 30)
        H.bx("HungPanGrip", W.P(a, yc + R + 0.09, 0.056), (0.005, 0.11, 0.014), "n_gm" if kind == 0 else "n_ml")


# ---------------------------------------------------------------- lamps
def dn_pendant(x, z, drop, state="on", **kw):
    """A spun shade on a steel rod, red outside and white within, its bulb in the mouth."""
    y = ROOF - 0.312
    c = (x, ROOF - 0.3 - drop - 0.13, z)
    H.revolve("PendantRose", [(0.002, 0.0), (0.002, 0.055), (-0.012, 0.055), (-0.03, 0.02), (-0.03, 0.0)], (x, y, z), "y", "n_ch", 20)
    H.tb("PendantRod", (x, y, z), (x, c[1] + 0.12, z), 0.009, "n_ch", 10)
    H.revolve("PendantNeck", [(0.13, 0.0), (0.13, 0.022), (0.1, 0.032), (0.06, 0.036), (0.05, 0.05), (0.05, 0.0)], c, "y", "n_ch", 24)
    out = [(0.056, 0.03), (0.047, 0.07), (0.015, 0.13), (-0.045, 0.188), (-0.062, 0.205), (-0.07, 0.205)]
    H.hoop("PendantShade", out + [(-0.07, 0.196), (-0.045, 0.179), (0.007, 0.124), (0.038, 0.066), (0.048, 0.03)], c, "y", "n_rr", 32)
    H.hoop("PendantWhite", [(0.046, 0.02), (0.03, 0.065), (-0.001, 0.121), (-0.052, 0.173), (-0.052, 0.167), (-0.005, 0.115), (0.025, 0.06), (0.04, 0.02)], c, "y", "n_wh", 32)
    H.revolve("PendantSocket", [(0.05, 0.0), (0.05, 0.022), (0.005, 0.022), (0.005, 0.0)], c, "y", "n_br", 16)
    H.revolve("PendantBulb", [(0.01, 0.0), (0.01, 0.015), (-0.01, 0.02), (-0.035, 0.04), (-0.062, 0.042), (-0.085, 0.028), (-0.095, 0.0)], c, "y", "bulb_dead" if state == "dead" else "lit", 20)
    if state != "dead":
        fixture_light("bulb", (x, c[1] - 0.06, z), state, **kw)


def dn_tube(x, z, axis, live=True, state="on", **kw):
    """The kitchen's twin-tube tray: an enamel pan, its tubes in sockets."""
    y = ROOF - 0.312
    with H.sub((x, 0.0, z), yaw=90 if axis == "z" else 0):
        out, inn = H.rrect(-0.62, 0.62, -0.14, 0.14, 0.04, 4), H.rrect(-0.59, 0.59, -0.11, 0.11, 0.025, 4)
        H.loft_rings("TubeTray", [[(u, yy, v) for (u, v) in P_] for (P_, yy) in ((out, y + 0.002), (out, y - 0.08), (inn, y - 0.08), (inn, y - 0.025))], "n_wh")
        for (q, dz) in enumerate((-0.052, 0.052)):
            if not live and q == 1:
                continue
            for e in (-0.545, 0.545):
                H.rb("TubeSocket", e - 0.02, e + 0.02, y - 0.084, y - 0.02, dz - 0.022, dz + 0.022, 0.006, "n_gm")
            H.tb("TubeLamp", (-0.53, y - 0.06, dz), (0.53, y - 0.06, dz), 0.017, "tube" if live else "bulb_dead", 14)
    if live:
        fixture_light("tube", (x, y - 0.1, z), state, **kw)


def dn_lamps():
    dn_pendant(2.15, 3.4, 1.0, "on", rng=5.0)
    dn_pendant(3.35, 3.4, 1.0, "flicker", rng=5.0)
    dn_pendant(4.55, 3.4, 1.0, "on", rng=5.0, shadow=True)
    dn_pendant(1.4, 0.95, 1.1, "dead")
    dn_pendant(3.35, 0.95, 1.1, "on", rng=4.5)
    dn_tube(7.1, 2.6, "z", True, rng=6.0)
    dn_tube(7.4, 5.0, "x", False)


# ---------------------------------------------------------------- what the blast left
def dn_wreck():
    """The piece of roof down in the corner: felt over boards over joists, its steel rib bent under
    it; the car's lining and splinters about."""
    with clutter("FallenRoof", col=("hull", ("FallenRoof",)), separate=True):
        obox("FallenRoof", (1.5, 1.05, 5.25), (0.85, 0.09, 0.75), "city_wood_dark", pitch=-52, yaw=8)
        with H.sub((1.5, 1.05, 5.25), yaw=8, pitch=-52):
            B = Batch("FallenFelt")
            r = rnd(8601)
            for (u0, u1) in ((-0.87, -0.3), (-0.29, 0.31), (0.32, 0.87)):
                z = 0.76 - r.uniform(0.0, 0.12)
                B.plate(lambda u, v, w: (u, 0.088 + w, v), [(u0, -0.76), (u1, -0.76), (u1, z), ((u0 + u1) / 2 + 0.05, z - 0.07), (u0, z - 0.02)], 0.0, 0.014, "n_gm" if u0 != -0.29 else "n_sd", 0.004)
            B.done()
            for u in (-0.6, 0.0, 0.6):
                H.rb("FallenJoist", u - 0.03, u + 0.03, -0.2, -0.085, -0.72 + 0.1 * abs(u), 0.7, 0.008, "n_wl")
    H.sweep_tube("VaultRibBent", H.smooth_path([(2.35, 0.03, 4.2), (2.28, 0.2, 4.5), (2.42, 0.6, 4.9), (2.5, 1.3, 5.3), (2.46, 1.9, 5.7)], 5), 0.02, "n_ch", 10)
    r = rnd(8602)
    for (x, z, s, mk, y) in ((0.75, 3.75, 0.2, "n_cr", 0.02), (2.0, 4.1, 0.24, "n_cr", 0.02), (-0.75, 2.3, 0.2, "n_mt", 0.01), (-1.0, 4.0, 0.16, "n_ma", 0.01), (0.8, 2.75, 0.13, "n_ml", 0.02)):
        H.broken_slab("SheetBit", H.shatter(s, int(x * 90 + z * 7) + 400), 0.012, mk, "n_st", 3, (x, y + 0.012, z), yaw=x * 70, tip=3)
    for k in range(13):
        x, z = r.uniform(-1.3, 1.3), r.uniform(2.1, 4.3)
        H.bx("Splinter", (x, 0.043 if x > 0.0 else 0.02, z), (r.uniform(0.1, 0.28), 0.011, r.uniform(0.014, 0.03)), "n_wl" if k % 3 else "n_wd", yaw=r.uniform(0, 180), roll=r.uniform(-2, 2))
    for o in [o for o in bpy.data.objects if _base_of(o.name) == "Rubble"]:       # a wooden car: no brick in its heaps
        for i, m in enumerate(o.data.materials):
            if m and m.name.startswith("bk_brick"):
                o.data.materials[i] = mat("concrete_dk")
