# news_box: a coin-operated newspaper box, its sheet body stamped in one piece with ribs, on a
# bolted post. The door's window is cracked, the last edition still on show and a few more inside;
# someone pried the coin head and it hangs open. 0.52 x 1.1 x 0.5 m, solid, front to -z.
COLORS.update(roles({"nb_paint": "navy", "nb_fade": "denim", "nb_dark": "black", "nb_iron": "iron", "nb_steel": "steel_dk", "nb_paper": "paper", "nb_news": "wall_cream", "nb_ink": "black",
                     "nb_gray": "stone_dk", "nb_red": "red_dk", "nb_yel": "amber", "nb_in": "gunmetal", "nb_lime": "white", "nb_photo": "stone", "nb_pink": "pink", "nb_glass": "glass_paint"}))


def news_box():
    at()
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a flat front: u to the reader's right
    B = lambda z0: (lambda u, v, w: (u, v, z0 + w))
    worn = lambda p, k, s=0: 1.15 * N3(p, 5, 3 + s) + 0.45 * N3(p, 15, 8) - 0.5 + k + 0.7 * max(0.0, 1 - (p.y - 0.37) / 0.12)

    def wear_(o, base="nb_paint", k=0.0, L=0.07, s=0, sun=True):
        densify(o, L)
        rules = [("nb_fade", lambda p, n: n.y - 0.7 + 0.5 * N3(p, 5, 9), [base])] if sun and base == "nb_paint" else []
        ok = [base, "nb_fade"]
        paint_rules(o, rules + [("stain", lambda p, n: worn(p, 0.1 + k, s), ok), ("rust", lambda p, n: worn(p, -0.03 + k, s), ok + ["stain"])])
        return o
    # --- foot plate, post, shelf -------------------------------------------------------------------------
    o = rb("FootPlate", -0.2, 0.2, 0.0, 0.014, -0.17, 0.17, 0.005, "nb_iron")
    for (x, z) in ((-0.165, -0.135), (0.165, -0.135), (-0.165, 0.135), (0.165, 0.135)):
        tb("BoltHead", (x, 0.012, z), (x, 0.024, z), 0.013, "rust", 6)
        tb("Bolt", (x, 0.02, z), (x, 0.032, z), 0.007, "rust", 10)
    o = loft_rings("Post", [[(u, y, v) for (u, v) in rrect(-r, r, -r, r, 0.016, 4)] for (y, r) in ((0.008, 0.07), (0.016, 0.062), (0.12, 0.06), (0.3, 0.06), (0.335, 0.066), (0.345, 0.075))], "nb_paint")
    densify(o, 0.06)
    paint_rules(o, [("stain", lambda p, n: 0.1 + 0.16 * N3(p, 9, 1) - p.y, ["nb_paint"]), ("rust", lambda p, n: 0.07 + 0.16 * N3(p, 9, 1) - p.y, ["nb_paint", "stain"])])
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        g = [(0.058, 0.012), (0.15, 0.012), (0.145, 0.022), (0.075, 0.12), (0.058, 0.125)]
        slab("Gusset", g, lambda u, v, w: (dx * u + dz * w, v, dz * u - dx * w), -0.004, 0.004, "nb_iron")
    o = rb("Shelf", -0.215, 0.215, 0.335, 0.366, -0.185, 0.185, 0.01, "nb_iron")
    # --- the body: a stamped shell, ribs pressed in its sides and back, the front open behind the door ----
    W, D, r = 0.245, 0.212, 0.034
    rib = lambda t: 0.5 + 0.5 * math.cos(2 * math.pi * max(-0.5, min(0.5, t)))

    def wall(u, y, v):
        """Presses the ribs: three uprights on each side, two across the back, a dent by the foot."""
        x, z = u, v
        ends = max(0.0, min(1.0, (y - 0.46) / 0.03)) * max(0.0, min(1.0, (0.94 - y) / 0.03))
        if abs(u) > W - 0.002:
            d = sum(rib((v - c) / 0.05) for c in (-0.1, 0.0, 0.1)) * 0.009 * ends
            x = u + math.copysign(d, u)
        if v > D - 0.002:
            z = v + 0.009 * rib((u - 0.0) / 0.34 * 0.98) ** 0.2 * ends if abs(u) < 0.17 else v
        q = Vector((x, y, z))
        k = 0.035 * math.exp(-((q - Vector((W, 0.5, -0.14))).length / 0.085) ** 2)
        return (q.x - k, q.y, q.z + k * 0.25)
    n_u = lambda: dense_rrect(-W, W, -D, D, r, 5, ku=12, kv=22)
    ys = [0.36, 0.364, 0.375, 0.42, 0.455, 0.465, 0.48, 0.5, 0.54, 0.6, 0.7, 0.8, 0.9, 0.925, 0.94, 0.95, 0.99, 1.0, 1.02]
    ins = [0.012, 0.004] + [0.0] * (len(ys) - 2)
    rings = [[wall(u * (1 - i / W), y, v * (1 - i / D)) for (u, v) in n_u()] for (y, i) in zip(ys, ins)]
    o = loft_rings("Body", rings, "nb_paint", sharp=45)
    # the window well: the body is cut open behind the door's glass
    bm = bmesh.new()
    bm.from_mesh(o.data)
    win = (-0.165, 0.165, 0.695, 0.955)
    cand = lambda f: f.normal.y > 0.8    # Blender +y is the front (-z)
    for (f) in ((lambda p, n: p.x - win[0]), (lambda p, n: win[1] - p.x), (lambda p, n: p.y - win[2]), (lambda p, n: win[3] - p.y)):
        isocut(bm, f, cand, raw=False)
    kill = [f for f in bm.faces if cand(f) and win[0] < b2g(f.calc_center_median()).x < win[1] and win[2] < b2g(f.calc_center_median()).y < win[3]]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    wear_(o)
    # the well itself: five sides, seen from the front
    z0, z1 = -0.204, -0.02
    c = [(win[0] - 0.004, win[2] - 0.004), (win[1] + 0.004, win[2] - 0.004), (win[1] + 0.004, win[3] + 0.004), (win[0] - 0.004, win[3] + 0.004)]
    t = 0.006
    rb("WellFloor", c[0][0] - t, c[1][0] + t, c[0][1] - t, c[0][1], z0, z1, 0.0, "nb_in")
    rb("WellTop", c[0][0] - t, c[1][0] + t, c[2][1], c[2][1] + t, z0, z1, 0.0, "nb_in")
    rb("WellSide", c[0][0] - t, c[0][0], c[0][1], c[2][1], z0, z1, 0.0, "nb_in")
    rb("WellSide", c[1][0], c[1][0] + t, c[0][1], c[2][1], z0, z1, 0.0, "nb_in")
    rb("WellBack", c[0][0] - t, c[1][0] + t, c[0][1] - t, c[2][1] + t, z1 - 0.002, z1 + t, 0.0, "nb_in")
    # the rest of the last print run, slumped on the floor of it
    for k in range(5):
        bx("Stack", (0.01 * math.sin(k * 2.1), 0.7 + 0.012 * k, -0.09 + 0.006 * math.cos(k * 1.7)), (0.135, 0.0068, 0.064), "nb_news" if k % 2 else "nb_paper", yaw=3 * math.sin(k * 5.0), r=0.005)
    # --- the lid: a folded cap with a rolled front lip and its hinge at the back --------------------------
    prof = [(-0.246, 1.004), (-0.25, 1.012), (-0.25, 1.042), (-0.242, 1.056), (-0.225, 1.063), (0.18, 1.092), (0.222, 1.094), (0.234, 1.086), (0.238, 1.07), (0.238, 1.006), (0.2, 1.0), (-0.2, 1.0)]
    rr_ = []
    for (x, i) in ((-0.2565, 0.018), (-0.2575, 0.008), (-0.253, 0.0), (-0.2, 0.0), (0.0, 0.0), (0.2, 0.0), (0.253, 0.0), (0.2575, 0.008), (0.2565, 0.018)):
        rr_.append([(x, max(1.0, y - (i if y > 1.03 else 0)), z * (1 - i * 1.2)) for (z, y) in prof])
    sagl = lambda p: (p[0], p[1] - 0.012 * math.exp(-(((p[0] + 0.06) / 0.12) ** 2 + ((p[2] - 0.02) / 0.1) ** 2)) if p[1] > 1.04 else p[1], p[2])
    o = loft_rings("Lid", rr_, "nb_paint", sharp=44)
    densify(o, 0.05)
    for v in o.data.vertices:
        v.co = V3(sagl(b2g(v.co)))
    lime = [(0.1, 0.05, 0.024), (0.13, 0.09, 0.013), (0.085, 0.1, 0.01), (-0.14, -0.08, 0.018), (-0.11, -0.1, 0.009)]
    wear_(o, k=-0.08, L=0.05, s=2)
    drop = lambda p: max(r_ - math.hypot(p.x - x, p.z - z) for (x, z, r_) in lime) + 0.007 * N3(p, 55, 1) if p.y > 1.04 else -1
    fine(o, drop, 0.009, 0.008)
    paint_rules(o, [("nb_lime", lambda p, n: max(r_ - math.hypot(p.x - x, p.z - z) for (x, z, r_) in lime) + 0.007 * N3(p, 55, 1) if n.y > 0.5 else -1, ["nb_paint", "nb_fade", "stain", "rust"])])
    for x in (-0.15, 0.15):
        tb("HingePin", (x - 0.05, 1.035, 0.243), (x + 0.05, 1.035, 0.243), 0.0085, "nb_steel", 16)
        rb("HingeLeaf", x - 0.04, x + 0.04, 0.965, 1.034, 0.209, 0.2465, 0.003, "nb_steel")
        for s in (-1, 1):
            tb("HingeScrew", (x + s * 0.025, 0.985, 0.245), (x + s * 0.025, 0.985, 0.2505), 0.006, "rust", 10)
    # --- the door: a pressed frame, rubber, cracked glass, the front page behind it -------------------------
    f0 = F(-0.21)
    dr = rrect(-0.212, 0.212, 0.606, 0.988, 0.02, 6)
    hole = rrect(-0.158, 0.158, 0.7, 0.952, 0.016, 5)
    o = plate("Door", dr, [hole[::-1]], f0, -0.004, 0.02, "nb_paint", sharp=44)
    wear_(o, s=4, k=-0.04)
    frame_ring("DoorRim", rrect(-0.218, 0.218, 0.6, 0.994, 0.024, 6), f0, 0.0, 0.028, 0.014, "nb_paint", grip=0.0062)
    frame_ring("Gasket", hole, f0, -0.014, 0.028, 0.01, "gasket", grip=0.006)
    # the glass went: a few panes' worth of shards still sit in the rubber
    for sh in ([(-0.152, 0.704), (-0.09, 0.704), (-0.118, 0.742), (-0.152, 0.8)], [(0.152, 0.946), (0.05, 0.946), (0.098, 0.915), (0.152, 0.868)], [(0.152, 0.704), (0.152, 0.76), (0.131, 0.728), (0.112, 0.704)], [(-0.152, 0.946), (-0.152, 0.89), (-0.12, 0.946)]):
        a = sum(sh[i][0] * sh[(i + 1) % len(sh)][1] - sh[(i + 1) % len(sh)][0] * sh[i][1] for i in range(len(sh)))
        slab("Shard", sh if a > 0 else sh[::-1], f0, 0.008, 0.012, "nb_glass")
    # the front page on its spring plate, one corner curled
    pg = lambda u, v, w: (-u, v, -0.188 - w - 0.028 * max(0.0, (u + (0.95 - v) * -1 + 0.0) / 0.14 - 0.35) ** 2 - 0.004 * math.sin(u * 30 + v * 8))
    with world():
        lay(slab("Page", rrect(-0.145, 0.145, 0.709, 0.94, 0.003, 2), lambda u, v, w: (u, v, w), -0.0045, 0.002, "nb_paper"), pg, 0.03)
    rb("SpringPlate", -0.15, 0.15, 0.693, 0.9, -0.177, -0.172, 0.001, "nb_steel")
    for x in (-0.1, 0.1):
        tb("SpringPost", (x, 0.8, -0.174), (x, 0.8, -0.018), 0.006, "nb_steel", 10)
    T = lambda du, dv, e=0.0: (lambda u, v, w: pg(u + du, v + dv, w + 0.0018 + e))
    text_on("PageText", "THE VALLEY HERALD", 0.0155, T(0, 0.921), 0.0016, "nb_ink", bold=0.01, L=0.03)
    for y in (0.9065, 0.852):
        with world():
            lay(slab("PageRule", rrect(-0.136, 0.136, y - 0.0009, y + 0.0009, 0.0005, 1), lambda u, v, w: (u, v, w), 0.0015, 0.0034, "nb_ink"), pg, 0.03)
    text_on("PageText", "EVERYONE LEAVES", 0.023, T(0, 0.879), 0.0016, "nb_ink", bold=0.03, L=0.03)
    with world():
        lay(slab("Photo", rrect(-0.134, 0.012, 0.742, 0.84, 0.002, 1), lambda u, v, w: (u, v, w), 0.0015, 0.0098, "nb_photo"), pg, 0.03)
        hill = [(-0.134, 0.742), (0.012, 0.742), (0.012, 0.772), (-0.02, 0.787), (-0.05, 0.775), (-0.09, 0.796), (-0.134, 0.776)]
        lay(slab("PhotoHill", hill, lambda u, v, w: (u, v, w), 0.0078, 0.0168, "nb_gray"), pg, 0.03)
        bus_ = [(-0.095, 0.752), (-0.035, 0.752), (-0.035, 0.77), (-0.048, 0.77), (-0.05, 0.783), (-0.095, 0.783)]
        lay(slab("PhotoBus", bus_, lambda u, v, w: (u, v, w), 0.0135, 0.0238, "nb_ink"), pg, 0.03)
        for k in range(9):
            lay(slab("PageLine", rrect(0.024, 0.134 - (0.03 if k in (3, 8) else 0), 0.832 - 0.0115 * k, 0.8365 - 0.0115 * k, 0.001, 1), lambda u, v, w: (u, v, w), 0.0015, 0.0034, "nb_gray"), pg, 0.03)
        for k in range(2):
            lay(slab("PageLine", rrect(-0.134, 0.012 - 0.05 * k, 0.73 - 0.01 * k, 0.734 - 0.01 * k, 0.001, 1), lambda u, v, w: (u, v, w), 0.0015, 0.0034, "nb_gray"), pg, 0.03)
    # the pull bar
    for s in (-1, 1):
        tb("HandleFoot", (s * 0.11, 0.645, -0.229), (s * 0.11, 0.645, -0.235), 0.015, "nb_steel", 20)
    sweep_tube("Handle", [(-0.11, 0.645, -0.23)] + [(0.11 * x, 0.645 - 0.004 * (1 - x * x), -0.2605 + 0.012 * abs(x) ** 8) for x in (-1, -0.97, -0.9, -0.5, 0.0, 0.5, 0.9, 0.97, 1)] + [(0.11, 0.645, -0.23)], 0.0085, "nb_steel", 14)
    # --- below: the coin head, pried open, and the paper's plate --------------------------------------------
    f1 = F(-0.205)
    o = slab("CoinBack", rrect(0.04, 0.21, 0.42, 0.578, 0.014, 5), f1, -0.004, 0.018, "nb_steel")
    slab("CoinHole", rrect(0.062, 0.19, 0.442, 0.556, 0.008, 4), f1, 0.017, 0.0245, "nb_dark")
    for k in range(3):    # what's left of the works
        tb("CoinRail", f1(0.075 + 0.04 * k, 0.45, 0.027), f1(0.085 + 0.035 * k, 0.55, 0.027), 0.004, "nb_yel" if k == 1 else "nb_steel", 8)
    tb("CoinWheel", f1(0.15, 0.48, 0.01), f1(0.15, 0.48, 0.036), 0.018, "nb_yel", 20)
    with sub((-0.208, 0.5, -0.2275), yaw=36):          # its cover, hanging on one hinge, bent
        G = lambda u, v, w: (u, v - 0.0 + 0.05 * u, -w + 1.2 * u * u)
        slab("CoinCover", rrect(0.0, 0.158, -0.076, 0.076, 0.014, 5), G, 0.0, 0.012, "nb_steel")
        slab("CoinSlot", rrect(0.04, 0.046, 0.01, 0.05, 0.002, 2), G, 0.011, 0.0155, "nb_dark")
        tb("CoinDial", G(0.1, 0.03, 0.01), G(0.1, 0.03, 0.022), 0.024, "nb_paper", 28, r1=0.022)
        tb("CoinHub", G(0.1, 0.03, 0.02), G(0.1, 0.03, 0.03), 0.008, "nb_red", 14)
        slab("ReturnCup", rrect(0.045, 0.125, -0.058, -0.02, 0.008, 4), G, 0.011, 0.02, "nb_iron")
        slab("ReturnHole", rrect(0.053, 0.117, -0.052, -0.026, 0.005, 3), G, 0.0195, 0.0265, "nb_dark")
        tb("CoverPin", (0, -0.06, 0.0), (0, 0.06, 0.0), 0.006, "rust", 12)
    o = slab("Brand", rrect(-0.212, 0.018, 0.43, 0.57, 0.012, 5), f1, -0.004, 0.016, "nb_red")
    rust_on(o, "nb_red", 22, 0.4, k=10, L=0.04)
    text_on("BrandText", "HERALD", 0.04, lambda u, v, w: f1(u - 0.097, 0.517 + v, w + 0.0157), 0.0068, "nb_paper", bold=0.02, L=0.05)
    text_on("BrandText", "GOOD NEWS DAILY 25¢", 0.0145, lambda u, v, w: f1(u - 0.097, 0.463 + v, w + 0.0157), 0.0068, "nb_yel", L=0.05)
    # --- sides and back: a big painted H, the maker's plate, a lost-cat notice -----------------------------
    b0 = B(0.2215)
    slab("MakerPlate", rrect(0.015, 0.165, 0.5, 0.555, 0.006, 3), b0, -0.008, 0.007, "nb_steel")
    text_mesh("MakerText", "PELLWOOD VENDING CO.", 0.0085, lambda u, v, w: b0(u + 0.09, 0.538 + v, w + 0.0067), 0.0025, "nb_ink")
    text_mesh("MakerText", "No. 0417", 0.0085, lambda u, v, w: b0(u + 0.09, 0.518 + v, w + 0.0067), 0.0025, "nb_ink")
    R4 = lambda u, v: (u * math.cos(0.07) - v * math.sin(0.07), u * math.sin(0.07) + v * math.cos(0.07))
    nt = lambda u, v, w: b0(R4(u, v)[0] - 0.07, R4(u, v)[1] + 0.77, w + 0.02 * max(0.0, (u - v) / 0.17 - 0.35) ** 2)
    with world():
        lay(slab("Notice", rrect(-0.075, 0.075, -0.1, 0.1, 0.002, 1), lambda u, v, w: (u, v, w), -0.002, 0.0065, "nb_news"), nt, 0.03)
        cat = [(-0.034, -0.03), (0.034, -0.03), (0.04, 0.0), (0.032, 0.02), (0.034, 0.048), (0.014, 0.03), (-0.014, 0.03), (-0.034, 0.048), (-0.032, 0.02), (-0.04, 0.0)]
        lay(slab("Cat", cat, lambda u, v, w: (u, v, w), 0.006, 0.0125, "nb_ink"), nt, 0.03)
        for s in (-1, 1):
            lay(slab("CatEye", [(s * 0.015 + 0.007 * math.cos(q * math.pi / 6), 0.004 + 0.005 * math.sin(q * math.pi / 6)) for q in range(12)], lambda u, v, w: (u, v, w), 0.012, 0.0148, "nb_yel"), nt, 0.03)
    text_on("NoticeText", "LOST", 0.024, lambda u, v, w: nt(u, v + 0.073, w + 0.0062), 0.0025, "nb_red", bold=0.02, L=0.03)
    text_on("NoticeText", "ANSWERS TO", 0.0115, lambda u, v, w: nt(u, v - 0.052, w + 0.0062), 0.0025, "nb_ink", L=0.03)
    text_on("NoticeText", "\"NO\"", 0.016, lambda u, v, w: nt(u, v - 0.076, w + 0.0062), 0.0025, "nb_ink", bold=0.01, L=0.03)
    slab("Tape", rrect(-0.1, -0.045, 0.858, 0.874, 0.001, 1), b0, -0.002, 0.0125, "nb_yel")
    # stickers on the ribbed sides are pressed into the ribs like the sheet
    for (sx, v, y, hw, hh, mk, txt) in ((1, -0.03, 0.82, 0.048, 0.048, "nb_yel", "HI"), (-1, 0.06, 0.8, 0.04, 0.05, "nb_pink", ""), (-1, -0.07, 0.66, 0.042, 0.026, "nb_paper", "ME 2")):
        pos = lambda a, b, w: (lambda q: (q[0] + sx * (w + 0.001), q[1], q[2]))(wall(sx * W, y + b, v - sx * a))
        shape = [(hw * math.cos(i * math.pi / 14), hh * math.sin(i * math.pi / 14)) for i in range(28)] if mk == "nb_yel" else rrect(-hw, hw, -hh, hh, 0.006, 2)
        with world():
            lay(slab("Sticker", shape, lambda u, w_, w: (u, w_, w), -0.002, 0.003, mk), pos, 0.014)
        if txt:
            text_on("StickerText", txt, 0.03 if txt == "HI" else 0.02, lambda a, b, w: pos(a, b, w + 0.0027), 0.0025, "nb_ink", bold=0.03, L=0.014)
        else:
            heart = [(0.018 * math.sin(t) ** 3 * 1.25, 0.0155 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 12) for t in [2 * math.pi * i / 28 for i in range(28)]][::-1]
            with world():
                lay(slab("Heart", heart, lambda u, w_, w: (u, w_, w), 0.0025, 0.005, "nb_red"), pos, 0.014)
    # --- the chain that tied it to a lamp, cut; the padlock still on it --------------------------------------
    ring_c = (0.262, 0.43, 0.1)
    sweep_tube("ChainEye", [(ring_c[0] + 0.016 * math.cos(t * math.pi / 6) - 0.006, ring_c[1] + 0.016 * math.sin(t * math.pi / 6), ring_c[2]) for t in range(12)], 0.004, "nb_steel", 8, closed=True)
    pth = [Vector(q) for q in ((0.268, 0.416, 0.1), (0.262, 0.2, 0.108), (0.25, 0.012, 0.118), (0.21, 0.01, 0.16), (0.16, 0.01, 0.2), (0.1, 0.01, 0.205), (0.06, 0.01, 0.235))]
    for (a, b) in zip(pth, pth[1:]):
        nb_links(a, b, max(1, round((b - a).length / 0.021)))
    with sub((0.268, 0.335, 0.103), yaw=30):
        slab("Padlock", rrect(-0.02, 0.02, -0.05, -0.012, 0.005, 3), lambda u, v, w: (u, v, w), -0.009, 0.009, "nb_yel")
        sweep_tube("Shackle", [(-0.013, -0.014, 0), (-0.013, 0.004, 0), (-0.009, 0.012, 0), (0, 0.016, 0), (0.009, 0.012, 0), (0.013, 0.004, 0), (0.013, -0.014, 0)], 0.0035, "nb_steel", 8)
    # a paper that never made it in, weeds round the plate
    crum = lambda p, i, k: (-0.17 + (p[0] + 0.17) * (0.8 + 0.5 * N3(p, 45, 1)), p[1] * (0.95 + 0.4 * N3(p, 40, 3)), -0.19 + (p[2] + 0.19) * (0.8 + 0.5 * N3(p, 45, 6)))
    revolve("PaperBall", [(0.0, 0.0), (0.0, 0.028), (0.02, 0.042), (0.04, 0.045), (0.062, 0.032), (0.074, 0.0)], (-0.17, 0.0, -0.19), "y", "nb_news", 14, deform=crum, sharp=15)
    weeds((0.205, 0.0, -0.1), 8, 0.14, 17, r=0.02)
    weeds((-0.205, 0.0, 0.06), 9, 0.18, 18, r=0.02)
    weeds((-0.04, 0.0, 0.18), 6, 0.13, 19, r=0.03)
    keep_collision("news_box")


def nb_links(a, b, n, r=0.0034):
    for k in range(n):
        p, q = a.lerp(b, k / n), a.lerp(b, (k + 1) / n)
        d = (q - p)
        L = d.length * 0.5 + r * 1.3
        d = d.normalized()
        u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
        if k % 2:
            u = (d.cross(u) + u * 0.35).normalized()
        else:
            u = (u + d.cross(u) * 0.35).normalized()
        c = (p + q) / 2
        loop = []
        for i in range(8):
            t = 2 * math.pi * (i + 0.5) / 8
            loop.append(tuple(c + d * (math.cos(t) * r * 2 + math.copysign(L - r * 2, math.cos(t))) + u * math.sin(t) * r * 2.1))
        sweep_tube("Link", loop, r, "nb_steel", 5, closed=True)
