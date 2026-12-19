# shelf_looted: a store gondola after everybody has been through it. Perforated steel back between slotted
# uprights, red price rails, one shelf hanging by its last bracket with the cans rolled down to its end;
# eggs in a jar, a box of SOUR FACE, a set mousetrap, and half a SALE sign under ALWAYS FRESH.
# 1.7 x 1.8 x 0.6 m, front to -z; its back is closed and perforated too, for aisles. The goods (sl_can,
# sl_box, sl_bag) also serve shelf_looted_b.
exec(open(ROOT + "assets/source/interior/hand_py/wardrobe.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"sl_pan": "wall_cream", "sl_back": "stone", "sl_dust": "stone_dk", "sl_hole": "gunmetal", "sl_red": "red_dk", "sl_up": "steel_dk", "sl_st": "steel", "sl_lt": "steel_lt", "sl_blk": "black", "sl_let": "wall_cream", "sl_ye": "yellow",
                     "sl_paper": "paper", "sl_navy": "navy", "sl_or": "orange", "sl_grn": "green_dk", "sl_lime": "leaf_lt", "sl_pink": "pink", "sl_teal": "teal", "sl_choc": "trim_brown", "sl_choc2": "wood", "sl_nut": "caramel", "sl_jar": "moss",
                     "sl_brass": "brass", "sl_wood": "wood_lt", "sl_rust": "rust", "sl_purple": "purple", "sl_card": "cardboard", "sl_cream": "wall_mustard"}))
FR = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a front: u to the reader's right


def circ(u, v, ru, rv=None, n=12, a0=0.0):
    return [(u + ru * math.cos(a), v + (rv or ru) * math.sin(a)) for a in [2 * math.pi * (i + a0) / n for i in range(n)]]


def quad(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def stroke(pts, h):
    """A pen line of half width h through 2D points."""
    P_, L, R = [Vector(p) for p in pts], [], []
    for i, p in enumerate(P_):
        d = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized()
        L.append(tuple(p + Vector((-d.y, d.x)) * h))
        R.append(tuple(p - Vector((-d.y, d.x)) * h))
    return R + L[::-1]


def turned(base, prof, keys, sides=20, sharp=40, dent=None):
    """A turned piece in the sub() frame: prof [(y, r)], a paint for every step."""
    put = lambda a, y, r: (r * math.cos(a), y, r * math.sin(a))
    R = [[put(2 * math.pi * (i + 0.5) / sides, y, max(r, 0.0004)) for i in range(sides)] for (y, r) in prof]
    if dent:
        R = [[dent(p) for p in r] for r in R]
    return bands(base, R, keys, sharp=sharp)


def printed(base, s, size, place, mk, res=1, bold=0.02):
    """Small lettering as print: its faces only, 3 mm proud (each far under what could flicker)."""
    o = text_mesh(base, s, size, place, 0.003, mk, bold, res=res)
    n = (Vector(V3(place(0, 0, 1))) - Vector(V3(place(0, 0, 0)))).normalized()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(n) < 0.35], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def sl_can(c, r=0.038, h=0.11, mk="sl_red", band="sl_ye", text=None, ink="sl_navy", size=0.019, dent=0.0, **turn):
    """A tin: rolled rims, a label with a band round it, its name on the front (-z)."""
    with sub(c, **turn):
        prof = [(0.003, r - 0.006), (0.0, r - 0.002), (0.002, r + 0.0015), (0.005, r + 0.0015), (0.009, r - 0.001), (h * 0.3, r - 0.001), (h * 0.7, r - 0.001), (h - 0.009, r - 0.001), (h - 0.005, r + 0.0015), (h - 0.002, r + 0.0015), (h, r - 0.002), (h - 0.005, r - 0.005)]
        f = (lambda p: (p[0], p[1], p[2] + dent * max(0.0, 1 - abs(p[1] - h * 0.55) / (h * 0.45)) * max(0.0, -p[2] / r) ** 2)) if dent else None
        turned("Can", prof, ["sl_lt"] * 4 + [mk, band, mk] + ["sl_lt"] * 4, 18, dent=f)
        if text:
            text_mesh("CanText", text, size, lambda u, v, w: (-(r - 0.0012 + w) * math.sin(u / r), h * 0.5 + v, -(r - 0.0012 + w) * math.cos(u / r)), 0.0035, ink, 0.02, res=1)


def sl_box(c, w, h, d, mk, shapes=(), texts=(), top=None, flaps=False, **turn):
    """A carton with its front printed: shapes are cut into it, texts [(words, size, u, v, key)] stand on it."""
    with sub(c, **turn):
        fr = FR(-d / 2)
        o = drawn("Carton", quad(-w / 2, w / 2, 0.0, h), fr, -d, 0.0, mk, shapes=shapes, b=0.003, back=True)
        if flaps:       # torn open: dark inside, the flaps standing
            o = facing(o, (0, 1, 0), "sl_blk")
            for s in (-1, 1):
                with sub((0, h - 0.002, s * (d / 2 - 0.002)), pitch=-s * (48 if s > 0 else 64)):
                    q = [(-w / 2 + 0.003, 0), (w / 2 - 0.003, 0), (w / 2 - 0.006, 0.028), (w * 0.2, 0.036), (w * 0.05, 0.03), (-w * 0.15, 0.038), (-w / 2 + 0.005, 0.03)]
                    slab("Flap", q, lambda u, v, t: (u, v, t), -0.0012, 0.0012, "sl_card")
        for (s, size, u, v, k) in texts:
            text_mesh("CartonText", s, size, lambda a, b_, t: fr(u + a, v + b_, t), 0.0065 if size > 0.025 else 0.0035, k, 0.02, res=1)


def sl_bag(c, w, h, mk, band, text, ink, size=0.03, **turn):
    """A pillow bag hanging from its crimped top edge at c."""
    with sub(c, **turn):
        n, R, K = 16, [], []
        Y = [0.0, 0.02, 0.026, 0.06, 0.1, h * 0.42, h * 0.62, h - 0.07, h - 0.03, h - 0.024, h]
        for i, y in enumerate(Y):
            t = 0.003 if y < 0.021 or y > h - 0.025 else 0.034 * math.sin(math.pi * min(1.0, max(0.0, (y - 0.02) / (h - 0.044)))) ** 0.6 + 0.003
            ww = w / 2 * (1 - 0.1 * (t / 0.037))
            R.append([(ww * math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)), -y, t * math.sin(a) * (1 + 0.1 * math.sin(a * 3 + i))) for a in [2 * math.pi * (k + 0.5) / n for k in range(n)]])
        K = ["sl_lt", mk, mk, mk, band, band, mk, mk, mk, "sl_lt"]
        bands("SnackBag", R, K, sharp=60)
        text_mesh("BagText", text, size, lambda u, v, q: (-u, -h * 0.5 + v, -0.0355 + 0.9 * u * u - q), 0.0072, ink, 0.02, res=1)


def sl_pan(L, zf, zb, seed, rings=(), chips=()):
    """One pressed shelf in its sub() frame: x from 0 to -L, its top at y 0, front edge at zf; the price rail
    clipped to its nose; pale rings in the dust where the goods stood."""
    flat = lambda u, v, w: (u, w, v)
    q = [(-L + 0.02, zf + 0.03), (-0.03, zf + 0.026), (-0.02, zb - 0.02), (-L * 0.5, zb - 0.05), (-L + 0.03, zb - 0.015)]
    sh = [("sl_dust", q)] + [("sl_pan", circ(x, z, r, r, 14)) for (x, z, r) in rings] + [("sl_rust", blob(x, z, a, b, seed + i)) for i, (x, z, a, b) in enumerate(chips)]
    drawn("Pan", quad(-L, 0.0, zf, zb), flat, -0.012, 0.0, "sl_pan", shapes=sh, b=0.003, back=True)
    loft_rings("PanNose", [[(x, y, z) for (z, y) in ((zf + 0.002, -0.006), (zf + 0.014, -0.006), (zf + 0.014, -0.042), (zf + 0.002, -0.042))] for x in (-0.001, -L + 0.001)], "sl_pan", sharp=30)
    sec = [(zf + 0.004, -0.0445), (zf - 0.008, -0.0465), (zf - 0.014, -0.043), (zf - 0.014, -0.0385), (zf - 0.0064, -0.0365), (zf - 0.0064, -0.0065), (zf - 0.014, -0.0045), (zf - 0.014, 0.0), (zf - 0.008, 0.0035), (zf + 0.004, 0.0015)]
    loft_rings("PriceRail", [[(x, y, z) for (z, y) in sec] for x in (0.002, -L - 0.002)], "sl_red", sharp=30)


def sl_tag(u, y, z, text=None, mk="sl_ye", roll=0.0, w=0.07, size=0.017):
    """A price card in the rail (u: to the reader's right of the frame's x 0)."""
    with sub((-u, y, z), roll=roll):
        f = FR(0.0)
        sh = [] if text else [("sl_navy", quad(-w * 0.36, w * 0.1, 0.003, 0.0065)), ("sl_navy", quad(-w * 0.36, w * 0.34, -0.006, -0.003))]
        drawn("Tag", quad(-w / 2, w / 2, -0.0135, 0.0135), f, -0.003, 0.0064, mk, shapes=sh, b=0.0006, back=True)
        if text:
            text_mesh("TagText", text, size, lambda a, b, t: f(a, b, 0.0062 + t), 0.0035, "sl_red", 0.02, res=1)


def sl_bracket(x, zf, zb, y):
    """The pressed arm under a shelf's end."""
    q = [(zb + 0.012, -0.013), (zb + 0.012, -0.1), (zb - 0.02, -0.1), (zb - 0.08, -0.072), (zf + 0.05, -0.036), (zf + 0.03, -0.013)]
    drawn("Bracket", q, lambda u, v, w: (x + w, y + v, u), -0.0025, 0.0025, "sl_st", holes=[circ(zb - 0.045, -0.045, 0.014, n=10)[::-1]], b=0.0008, back=True)


def shelf_looted():
    at()
    ZP, ZB = 0.222, 0.268                     # the perforated panel's face; the rear skin
    # --- base: a red kick box with a deck on it --------------------------------------------------------------
    kick = rust_blob(-0.8, 0.03, 0.05, 0.035, 3, mid="sl_st") + rust_blob(0.7, 0.022, 0.09, 0.02, 5, mid="sl_st") + rust_blob(0.1, 0.125, 0.045, 0.012, 8, mid="sl_st")
    kick += [("sl_blk", stroke([(-0.45, 0.07), (-0.3, 0.085), (-0.12, 0.078)], 0.004)), ("sl_blk", stroke([(-0.38, 0.055), (-0.26, 0.063)], 0.003))]
    drawn("Kick", quad(-0.836, 0.836, 0.0, 0.134), FR(-0.272), -0.53, 0.0, "sl_red", shapes=[s for s in kick], b=0.005, back=True)
    ring = lambda i, y: [(x, y, z) for (x, z) in rrect(-0.846 + i, 0.846 - i, -0.296 + i, 0.275 - i, 0.012, 2)]
    bands("Deck", [ring(0.01, 0.126), ring(0.0, 0.13), ring(0.0, 0.152), ring(0.004, 0.157)], ["sl_up"] * 3, sharp=35)
    deck = [("sl_dust", [(-0.8, -0.26), (0.79, -0.265), (0.8, 0.2), (0.1, 0.17), (-0.79, 0.2)])] + [("sl_pan", q) for q in (quad(-0.75, -0.56, -0.2, -0.02), quad(-0.53, -0.34, -0.2, -0.02), circ(0.66, -0.16, 0.05, n=14), circ(0.55, -0.16, 0.05, n=14), circ(0.6, -0.04, 0.05, n=14))]
    drawn("DeckTop", quad(-0.83, 0.83, -0.281, 0.22), lambda u, v, w: (-u, 0.1565 + w, v), -0.002, 0.0065, "sl_pan", shapes=deck, b=0.002)
    D = 0.163
    # --- uprights and the perforated back --------------------------------------------------------------------
    for s in (-1, 1):
        slots = [("sl_hole", quad(s * 0.82 - 0.0055, s * 0.82 + 0.0055, y, y + 0.03)) for y in [0.2 + 0.0555 * i for i in range(28)]]
        drawn("Upright", quad(s * 0.82 - 0.024, s * 0.82 + 0.024, 0.15, 1.765), FR(0.205), -0.066, 0.0, "sl_up", shapes=slots, b=0.004, back=True)
        bands("UprightCap", [[(s * 0.82 + x, y, 0.238 + z) for (x, z) in rrect(-0.031 + i, 0.031 - i, -0.041 + i, 0.041 - i, 0.008, 2)] for (i, y) in ((0.0, 1.758), (0.0, 1.772), (0.008, 1.782))], ["sl_blk"] * 2)
    hx = lambda u, v, r: circ(u, v, r, n=6, a0=0.5)
    perf = []
    for j in range(17):
        for i in range(19 if j % 2 else 20):
            u, v = -0.76 + 0.08 * (i + (0.5 if j % 2 else 0.0)), 0.215 + 0.0815 * j
            if 0.53 < v < 0.585 or 1.32 < v < 1.375 or (v > 1.56 and abs(u) < 0.66):
                continue
            perf.append(("sl_hole", hx(u, v, 0.0105)))
    grime_ = [("sl_dust", [(-0.79, 0.16), (0.79, 0.16)] + [(0.79 - 1.58 * i / 24, 0.212 + 0.016 * math.sin(i * 0.9) + 0.012 * math.sin(i * 0.37 + 1)) for i in range(25)])]
    drawn("PerfPanel", quad(-0.798, 0.798, 0.155, 1.745), FR(ZP), -0.012, 0.0, "sl_back", shapes=grime_ + perf, b=0.003)
    rear = [("sl_hole", hx(-0.72 + 0.16 * i + (0.08 if j % 2 else 0), 0.22 + 0.16 * j, 0.0115)) for j in range(10) for i in range(9 if j % 2 else 10)]
    drawn("PerfPanel", quad(-0.798, 0.798, 0.14, 1.745), lambda u, v, w: (u, v, ZB - 0.008 + w), -0.012, 0.0, "sl_back", shapes=rear, b=0.003)
    loft_rings("TopRail", [[(x, y, z) for (z, y) in ((0.212, 1.735), (0.212, 1.752), (0.22, 1.76), (0.258, 1.76), (0.266, 1.752), (0.266, 1.735))] for x in (-0.797, 0.797)], "sl_up", sharp=35)
    # --- the header: ALWAYS FRESH --------------------------------------------------------------------------------
    hz = 0.168
    hp = [(-0.68, 1.6), (0.68, 1.6)] + [(0.68 + 0.05 * math.cos(a), 1.65 + 0.05 * math.sin(a)) for a in (-0.8, 0.0, 0.8)] + [(0.68, 1.72)] + [(0.66 * math.cos(a), 1.715 + 0.075 * math.sin(a)) for a in [math.pi * i / 22 for i in range(1, 22)]] + [(-0.68, 1.72)] + [(-0.68 - 0.05 * math.cos(a), 1.65 + 0.05 * math.sin(a)) for a in (0.8, 0.0, -0.8)]
    inner = offset2d(hp, 0.013)
    drawn("Header", hp, FR(hz), -0.024, 0.0, "sl_let", shapes=[("sl_red", inner)] + rust_blob(0.6, 1.62, 0.035, 0.016, 7, mid="sl_st") + [("sl_let", stroke([(-0.6, 1.71), (-0.52, 1.735), (-0.43, 1.72)], 0.003))], b=0.004, back=True)
    text_mesh("HeaderText", "ALWAYS", 0.09, lambda u, v, w: FR(hz)(-0.3 + u, 1.684 + v, w), 0.0075, "sl_let", 0.025, res=2)
    text_mesh("HeaderText", "FRE", 0.09, lambda u, v, w: FR(hz)(0.23 + u, 1.684 + v, w), 0.0075, "sl_ye", 0.025, res=2)
    text_mesh("HeaderText", "H", 0.09, lambda u, v, w: FR(hz)(0.5 + u, 1.684 + v, w), 0.0075, "sl_ye", 0.025, res=2)
    ca, sa = math.cos(0.42), math.sin(0.42)                      # the S has lost a screw
    text_mesh("HeaderText", "S", 0.09, lambda u, v, w: FR(hz)(0.403 + u * ca + v * sa, 1.664 - u * sa + v * ca, w), 0.0105, "sl_ye", 0.025, res=2)
    for s in (-1, 1):
        for y in (1.625, 1.7):
            tb("HeaderArm", (s * 0.45, y, 0.19), (s * 0.45, y, 0.214), 0.012, "sl_up", 8)
    # --- the shelves ----------------------------------------------------------------------------------------------
    for (y, zf, rg, ch) in ((0.565, -0.2, ((-0.95, -0.1, 0.04), (-0.84, -0.08, 0.04), (-0.9, 0.03, 0.04)), ((-0.04, -0.17, 0.05, 0.025),)),
                            (1.365, -0.13, ((-0.62, -0.04, 0.045), (-0.74, -0.03, 0.045), (-1.46, -0.05, 0.04)), ((-1.57, -0.1, 0.04, 0.03),))):
        with sub((0.795, y, 0)):
            sl_pan(1.59, zf, ZP - 0.003, int(y * 10), rg, ch)
        for s in (-1, 1):
            sl_bracket(s * 0.782, zf, 0.215, y)
    sl_tag(-0.6, 0.544, -0.2064, "99c")
    sl_tag(-0.22, 0.544, -0.2064)
    sl_tag(0.3, 0.544, -0.2064, "$2", mk="sl_paper")
    sl_tag(0.62, 0.517, -0.2135, roll=-62)
    sl_tag(-0.46, 1.344, -0.1364, "FREE", mk="sl_paper")
    sl_tag(-0.06, 1.344, -0.1364, "99c")
    sl_tag(0.7, 1.344, -0.1364)
    # the one that hangs: its right arm tore out, its end lies on the shelf below
    sl_bracket(0.782, -0.135, 0.215, 0.955)
    with sub((-0.782, 0.93, 0.19), roll=-7, pitch=-58):
        sl_bracket(0.0, -0.13, 0.0, 0.0)
    with sub((0.79, 0.957, 0), roll=13.1):
        sl_pan(1.585, -0.135, ZP - 0.006, 4, ((-0.3, -0.02, 0.04), (-0.42, 0.0, 0.04), (-0.36, 0.1, 0.04)), ((-0.8, -0.1, 0.06, 0.02),))
        rb("PanStop", -1.586, -1.576, -0.004, 0.03, -0.128, 0.2, 0.0, "sl_pan")
        x = -1.576
        for (r, h, mk, bd, z, tw) in ((0.038, 0.11, "sl_grn", "sl_ye", -0.095, 20), (0.038, 0.11, "sl_red", "sl_let", -0.07, 75), (0.045, 0.13, "sl_navy", "sl_or", -0.1, 130), (0.038, 0.11, "sl_grn", "sl_ye", -0.05, 200)):
            x += r + 0.002
            with sub((x, r + 0.0022, z), roll=tw):
                sl_can((0, 0, 0), r, h, mk, bd, pitch=90)
            x += r
        sl_tag(0.3, -0.021, -0.1414, "99c")
        sl_tag(0.75, -0.021, -0.1414, mk="sl_paper")
        sl_tag(1.3, -0.021, -0.1414)
    # --- what nobody wanted -----------------------------------------------------------------------------------------
    for (u, y, z, yw) in ((-0.68, 0.5655, -0.1, 8), (-0.592, 0.5655, -0.11, -12), (-0.638, 0.676, -0.104, 4)):
        sl_can((-u, y, z), 0.04, 0.11, "sl_nut", "sl_cream", "BEANISH", "sl_red", 0.0125, dent=0.014 if yw == -12 else 0.0, yaw=yw)
    face = [("sl_pink", circ(0, 0.082, 0.083, 0.07, 18)), ("sl_lime", circ(0, 0.078, 0.06, 0.054, 18)), ("sl_blk", stroke([(-0.042, 0.103), (-0.012, 0.094), (-0.04, 0.088)], 0.0035)), ("sl_blk", stroke([(0.042, 0.103), (0.012, 0.094), (0.04, 0.088)], 0.0035)),
            ("sl_red", circ(0.002, 0.056, 0.017, 0.013, 10)), ("sl_blk", circ(0.002, 0.056, 0.008, 0.006, 8))]
    sl_box((0.33, 0.5655, -0.12), 0.17, 0.2, 0.05, "sl_grn", face, (("SOUR FACE", 0.022, 0, 0.174, "sl_ye"),), yaw=-9)
    sl_box((-0.1, 1.3655, -0.02), 0.15, 0.2, 0.05, "sl_navy", [("sl_or", blob(0, 0.07, 0.056, 0.05, 2, 14, 0.12)), ("sl_nut", circ(-0.016, 0.07, 0.021, 0.028, 12)), ("sl_nut", circ(0.013, 0.07, 0.023, 0.025, 12))],
           (("NUT", 0.032, 0, 0.17, "sl_ye"), ("BUDGET", 0.02, 0, 0.135, "sl_let"), ("ONE NUT", 0.011, 0, 0.014, "sl_let")), yaw=10)
    with sub((0.44, 1.3655, -0.03)):           # pickled eggs, last of their kind
        turned("Jar", [(0.0, 0.052), (0.006, 0.058), (0.115, 0.058), (0.135, 0.046), (0.15, 0.046)], ["sl_jar"] * 4, 22)
        turned("JarLid", [(0.146, 0.051), (0.15, 0.053), (0.166, 0.053), (0.171, 0.049), (0.172, 0.02)], ["sl_red"] * 4, 22)
        for (a, y) in ((205, 0.03), (322, 0.034), (252, 0.092), (300, 0.098), (200, 0.085), (345, 0.087)):
            a = math.radians(a)
            ball3("Egg", (0.043 * math.cos(a), y, 0.043 * math.sin(a)), 0.0195, "sl_paper", 10, 1.15, rings=6)
        lb = lambda u, v, w: (-(0.058 + w) * math.sin(u / 0.058), 0.06 + v, -(0.058 + w) * math.cos(u / 0.058))
        bands("JarLabel", [[lb(q, v, w) for (v, w) in ((-0.02, -0.002), (-0.02, 0.0065), (0.02, 0.0065), (0.02, -0.002))] for q in [-0.042 + 0.012 * i for i in range(8)]], ["sl_paper"] * 7, sharp=50)
        text_mesh("JarText", "EGGS?", 0.02, lambda u, v, w: lb(u, v, 0.006 + w), 0.0035, "sl_red", 0.02, res=1)
    with sub((-0.6, 1.3655 + 0.0395, 0.02), roll=30, yaw=18):
        sl_can((0, 0, 0.05), 0.038, 0.11, "sl_red", "sl_let", pitch=-90)
    # one bag left on its hook
    sweep_tube("PegHook", [(0.02, 1.262, 0.224), (0.02, 1.262, -0.03), (0.02, 1.268, -0.045), (0.02, 1.28, -0.05)], 0.0042, "sl_lt", 6)
    for u in (0.42, 0.5):
        sweep_tube("PegHook", [(-u, 1.262, 0.224), (-u, 1.262, 0.06), (-u, 1.268, 0.045), (-u, 1.28, 0.04)], 0.0042, "sl_lt", 6)
    sl_bag((0.02, 1.27, 0.05), 0.17, 0.235, "sl_purple", "sl_ye", "AIR", "sl_purple", 0.045, roll=-3)
    # --- half a SALE sign, the other half on the deck ------------------------------------------------------------------
    star = [((0.2 if i % 2 else 0.16) * math.cos(a), (0.145 if i % 2 else 0.112) * math.sin(a)) for i, a in enumerate([2 * math.pi * k / 32 for k in range(32)])]
    rip = [(0.073, 0.2), (0.09, 0.11), (0.066, 0.07), (0.088, 0.03), (0.068, -0.01), (0.093, -0.05), (0.07, -0.09), (0.085, -0.2)]
    cutx = lambda v: next(a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) for a, b in zip(rip, rip[1:]) if b[1] <= v <= a[1])
    left = [p for p in star if p[0] < cutx(p[1])]
    k0 = next(i for i in range(len(star)) if star[i - 1][0] >= cutx(star[i - 1][1]) and star[i][0] < cutx(star[i][1]))
    left = [star[(k0 + i) % 32] for i in range(len(left))]
    right = [star[(k0 + len(left) + i) % 32] for i in range(32 - len(left))]
    with sub((-0.35, 1.152, -0.1485), roll=9):
        f = FR(0.0)
        drawn("SaleSign", left + rip[1:-1][::-1], f, -0.002, 0.002, "sl_ye", shapes=[("sl_let", stroke([(x - 0.0012, y) for (x, y) in rip[1:-1]], 0.0035))], b=0.0006, back=True)
        text_mesh("SaleText", "SAL", 0.088, lambda u, v, w: f(-0.05 + u, v, 0.0015 + w), 0.0068, "sl_red", 0.03, res=2)
        sweep_tube("SignWire", [(0.1, 0.1, 0.004), (0.1, 0.135, 0.0), (0.098, 0.18, -0.002), (0.098, 0.186, 0.012)], 0.003, "sl_lt", 5)
    with sub((0.02, D + 0.003, -0.2), yaw=25, pitch=0):
        fl = lambda u, v, w: (-u + 0.12, w, v)
        drawn("SaleSign", right + rip[1:-1], lambda u, v, w: fl(u, -v, w), -0.001, 0.003, "sl_ye", b=0.0006)
        text_mesh("SaleText", "E", 0.088, lambda u, v, w: fl(0.122 + u, -v, 0.0025 + w), 0.0068, "sl_red", 0.03, res=2)
    # --- on the deck: a mousetrap, spilled CHOC ROCKS, gum -------------------------------------------------------------
    with sub((0.52, D, -0.13), yaw=-24):
        rb("TrapWood", -0.1, 0.1, -0.001, 0.016, -0.05, 0.05, 0.003, "sl_wood")
        coil3("TrapSpring", (0.0, 0.023, -0.03), (0.0, 0.023, 0.03), 0.0085, 6, 0.0026, "sl_lt", 4, 8)
        sweep_tube("TrapBail", [(0.0, 0.023, -0.034), (0.07, 0.034, -0.042), (0.076, 0.034, -0.036), (0.076, 0.034, 0.036), (0.07, 0.034, 0.042), (0.0, 0.023, 0.034)], 0.0032, "sl_lt", 5)
        sweep_tube("TrapArm", [(0.092, 0.015, 0.0), (0.088, 0.04, 0.0), (0.04, 0.04, 0.002), (-0.03, 0.028, 0.004)], 0.0024, "sl_lt", 4)
        rb("TrapPlate", -0.072, -0.028, 0.0155, 0.023, -0.018, 0.018, 0.002, "sl_brass")
        ch = [(-0.076, 0.022), (-0.02, 0.022), (-0.02, 0.054)]
        drawn("Cheese", ch, lambda u, v, w: (u, v, w), -0.014, 0.014, "sl_ye", shapes=[("sl_or", circ(-0.034, 0.033, 0.005, n=8)), ("sl_or", circ(-0.05, 0.028, 0.0035, n=7))], b=0.0015, back=True)
    with sub((-0.52, D + 0.0755, -0.06), yaw=-14):
        with sub((0, 0, 0), roll=90):          # reader's left is its bottom
            sp = [("sl_choc", blob(0.0, 0.105, 0.052, 0.05, 6, 9, 0.2)), ("sl_choc2", blob(0.012, 0.118, 0.02, 0.018, 8, 7, 0.2)), ("sl_choc2", blob(-0.022, 0.088, 0.014, 0.012, 9, 7, 0.2))]
            sl_box((0, -0.12, 0), 0.15, 0.22, 0.055, "sl_or", sp, (("CHOC", 0.034, 0, 0.19, "sl_choc"), ("ROCKS", 0.03, 0, 0.032, "sl_choc")), flaps=True)
    rnd = random.Random(5)
    for (u, z, r) in ((0.665, -0.09, 0.019), (0.69, -0.15, 0.015), (0.715, -0.045, 0.017), (0.64, -0.175, 0.016), (0.745, -0.12, 0.018), (0.6, -0.215, 0.014), (0.77, -0.19, 0.013)):
        with sub((-u, D + r * 0.62, z), yaw=rnd.uniform(0, 360)):
            revolve("ChocRock", [(-r * 0.72, 0), (-r * 0.6, r * 0.6), (-r * 0.1, r), (r * 0.5, r * 0.68), (r * 0.72, 0)], (0, 0, 0), "y", "sl_choc" if r > 0.0155 else "sl_choc2", 7, deform=lambda p, i, k: tuple(c * (1 + 0.28 * N3(p, 45, r * 900)) for c in p), sharp=25)
    sl_can((-0.02, D + 0.0395, 0.07), 0.038, 0.11, "sl_teal", "sl_pink", "GOO", "sl_pink", 0.03, roll=-90, yaw=-12)
    for i, (u, z) in enumerate(((0.09, 0.02), (0.13, 0.09), (0.155, -0.01), (0.11, -0.06), (0.2, 0.06), (0.22, -0.07), (0.06, -0.035), (0.27, 0.03), (0.17, 0.14), (0.3, -0.16))):
        ball3("Gumball", (-u, D + 0.0125, z), 0.013, ("sl_pink", "sl_teal", "sl_ye", "sl_red")[i % 4], 8, rings=5)
    # somebody's chewed gum under nothing in particular, and the store's sticker on the kick
    drawn("Sticker", circ(-0.6, 0.07, 0.042, 0.042, 18), FR(-0.272), -0.001, 0.006, "sl_ye", shapes=[("sl_red", circ(-0.6, 0.07, 0.034, 0.034, 18))], b=0.0006)
    text_mesh("StickerText", "50%", 0.018, lambda u, v, w: FR(-0.278)(-0.6 + u, 0.077 + v, w), 0.0035, "sl_let", 0.02, res=1)
    text_mesh("StickerText", "MORE", 0.012, lambda u, v, w: FR(-0.278)(-0.6 + u, 0.055 + v, w), 0.0035, "sl_let", 0.02, res=1)
    colbox(0, -0.85, 0.85, 0.0, 1.8, -0.3, 0.3)
