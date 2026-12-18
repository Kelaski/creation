# car_wreck_c: a tall 1980s hatchback that burned out where it stood, with something heavy dropped on
# its roof. The fire started under the hood, so the nose is bare ash and rust, the cabin is black and
# a little blue paint is left at the tail. The tires burned down to their wires, so it stands on its
# rims; lamps, grille and plastic bumpers melted and ran; the side windows are gone and show the
# bare seat frames; the windshield sagged in as one gray sheet. No lights. Soot-black walls between
# the seats keep it solid to look at. Uses the tools in car_wreck.py (w_...).
COLORS.update(roles({"wc_char": "trim_charcoal", "wc_soot": "black", "wc_ash": "concrete_dk", "wc_ash2": "stone_dk", "wc_rust": "rust", "wc_deep": "soil",
                     "wc_paint": "glass_paint", "wc_inner": "gunmetal", "wc_wire": "copper", "wc_steel": "steel_dk", "wc_lens": "stone_dk", "wc_red": "maroon",
                     "wc_plastic": "gunmetal", "wc_glass": "steel", "wc_crack": "steel_dk", "wc_heap": "concrete", "wc_heap2": "concrete_dk"}))

WC = Car(
    top=[(-2.1, 0.885), (-0.98, 1.0), (-0.45, 1.475), (-0.1, 1.512), (1.25, 1.5), (1.74, 1.03), (1.86, 0.985), (2.1, 0.975)],
    belt=[(-2.1, 0.845), (-0.9, 0.945), (1.6, 0.985), (2.1, 0.935)],
    hw=[(-2.1, 0.885), (-1.5, 0.925), (1.5, 0.925), (2.1, 0.88)], sill=[(-2.1, 0.36), (-1.85, 0.32), (1.85, 0.32), (2.1, 0.38)],
    crown=0.03, tum=0.24, rc=0.07, rs=0.035, tuck=0.06, yw=0.66, arch=0.395, flare=0.016, ripples=[(0.74, 0.013, 0.03)],
    rnose=0.05, rtail=0.05, front=(0.06, 0.08), rear=(0.05, -0.02))

WC_FACE = rrect(-0.775, 0.775, 0.6, 0.765, 0.025, n=4)
WC_WF = [(-0.66, 1.035), (-0.365, 1.355), (0.2, 1.374), (0.2, 1.035)]
WC_WR = [(0.335, 1.035), (0.335, 1.374), (1.13, 1.362), (1.41, 1.035)]
WC_DOOR = [(-0.79, 0.375), (-0.79, 0.95), (-0.39, 1.405), (0.262, 1.424), (0.262, 0.375)]
WC_HOOD = [(-0.745, -1.99), (0.745, -1.99), (0.755, -1.06), (-0.755, -1.06)]
WC_HATCH = [(-0.62, 1.262), (0.62, 1.262), (0.7, 1.925), (-0.7, 1.925)]
WC_SCREEN = [(-0.7, -0.895), (0.7, -0.895), (0.6, -0.485), (-0.6, -0.485)]


# ---- tools ------------------------------------------------------------------------------------------
def wc_crush(p):
    """The roof pressed in: deepest over the passenger, creased across, its pillars bowed."""
    if p.y < 1.0:
        return p
    k = min(1.0, (p.y - 1.0) / 0.42)
    d = 0.0
    for (x, z, rx, rz, dep) in ((0.14, -0.1, 1.05, 0.85, 0.25), (0.5, -0.4, 0.4, 0.42, 0.05), (-0.35, 0.6, 0.45, 0.4, 0.05)):
        q = math.hypot((p.x - x) / rx, (p.z - z) / rz)
        if q < 1:
            d += dep * (1 - q) ** 1.25 * (1 + 0.5 * q)
    bow = 0.35 * d * math.sin(math.pi * k)
    return Vector((p.x + math.copysign(bow, p.x) * min(1.0, abs(p.x) / 0.4) + 0.02 * k, p.y - d * k, p.z + 0.12 * d * k))


def wc_melt(base, us, top, bot, place, mk, t=0.02, back=-0.006, over=()):
    """Plastic or glass that ran: a skin between the lines top(u) and bot(u) with a fat, round lower
    lip. place(u, v, w) -> point, w outwards; back: how deep its rear side is bedded;
    over: heights where it has to follow a bend (a shoulder)."""
    rings = []
    for u in us:
        a, b = top(u), bot(u)
        h = max(0.004, a - b)
        lip = min(t, h * 0.5)
        n = len(over)
        mid = [(max(b + lip + 0.0006 * (n - i), min(a - 0.35 * h - 0.0006 * (i + 1), v)), 0.6 * t) for i, v in enumerate(over)]
        sec = [(a, back), (a, 0.45 * t), (a - 0.35 * h, 0.5 * t)] + mid + [(b + lip, 0.8 * t), (b + 0.45 * lip, 1.05 * t), (b, 0.7 * t), (b - 0.12 * lip, 0.25 * t), (b, back)]
        rings.append([tuple(place(u, v, w)) for (v, w) in sec])
    return loft_rings(base, rings, mk, sharp=60)


def wc_drips(y, runs):
    """bot(u) for wc_melt: the line y with round-ended drips [(u, length, half width)]."""
    def bot(u):
        d = 0.0
        for (c, L, w) in runs:
            q = abs(u - c) / w
            d = max(d, L - 1.4 * w + 1.4 * w * math.sqrt(max(0.0, 1 - q * q)) if q <= 1 else 0.45 * L * math.exp(-(q - 1) / 0.9))
        return y - d
    return bot


def wc_us(a, b, runs, n=10):
    """Where wc_melt needs its sections: evenly, and close together round every drip."""
    us = {round(u, 4) for u in wc_span(a, b, n)} | {round(c + w * k, 4) for (c, _, w) in runs for k in (-2.2, -1.5, -1.12, -0.98, -0.8, -0.4, 0.0, 0.4, 0.8, 0.98, 1.12, 1.5, 2.2)}
    out = []
    for u in sorted(u for u in us if a <= u <= b):
        if not out or u - out[-1] > 0.0012:
            out.append(u)
    return out


def wc_span(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


def wc_heap(x, z, rx, rz, h, seed, n=18):
    """A drift of ash on the floor at() is set to."""
    bm = bmesh.new()
    R = []
    for (f, hh) in ((1.0, 0.0), (0.78, 0.35), (0.5, 0.8), (0.2, 1.0)):
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            q = f * (1 + 0.3 * N3((math.cos(a), 0, math.sin(a)), 1.6, seed) + 0.06 * math.sin(4 * a + seed))
            y = h * hh * (1 + 0.3 * N3((f * math.cos(a), f, f * math.sin(a)), 2.5, seed + 2))
            ring.append(bm.verts.new(V3((x + rx * q * math.cos(a), y, z + rz * q * math.sin(a)))))
        R.append(ring)
    for a, b in zip(R, R[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    cap = bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    if b2g(cap.normal).y < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = obj_from("AshHeap", bm, ["wc_heap"], sharp=70)
    densify(o, 0.09)
    paint_rules(o, [("wc_heap2", lambda p, n_: N3(p, 8, seed) - 0.1, ["wc_heap"]), ("wc_char", lambda p, n_: N3(p, 8, seed) - 0.33, ["wc_heap2"])])


def wc_paint(o, seed):
    """Burned steel: black, gray ash where it lies flat, orange rust where the heat was worst (the
    nose, the lower sides), old paint at the tail."""
    def heat(p):   # most at the nose and low down, none left at the tail
        return 0.34 * N3(p, 1.5, 40 + seed) + 0.1 * N3(p, 5.0, 41) + 0.36 * max(0.0, min(1.0, (-p.z - 0.55) / 0.9)) + 0.42 * (0.6 - p.y) - 0.07 - 0.3 * max(0.0, min(1.0, (p.z - 0.5) / 0.9))

    def ash(p, n):
        return n.y - 0.86 + 0.42 * N3(p, 1.6, 11 + seed) + 0.1 * N3(p, 6.0, 12)

    def low(p, n):
        a = 0.42 + 0.06 * N3(p, 2.4, 3) + 0.03 * N3(p, 8.0, 4) - p.y
        if abs(p.x) > 0.6:
            a = max([a] + [0.035 + 0.07 * N3(p, 3.4, 6) - abs(math.hypot(p.y - AXY, p.z - zc) - WC.arch) for zc in (-AXZ, AXZ)])
        return a

    def left(p, n):   # what the fire did not reach: the tail's lower corner
        return 0.5 * (p.z - 1.5) + 0.5 * (0.72 - p.y) + 0.26 * (p.x - 0.15) + 0.12 * N3(p, 2.4, 21) + 0.05 * N3(p, 9.0, 22) - 0.2
    burnt = ["wc_deep", "wc_rust", "wc_ash", "wc_ash2"]
    paint_rules(o, [("wc_ash", ash, ["wc_char"]), ("wc_ash2", lambda p, n: ash(p, n) - 0.16, ["wc_ash"]),
                    ("wc_deep", lambda p, n: max(heat(p) + 0.035, low(p, n) + 0.03), ["wc_char", "wc_ash", "wc_ash2"]),
                    ("wc_rust", lambda p, n: max(heat(p), low(p, n)), ["wc_deep"]),
                    ("wc_deep", lambda p, n: 0.3 * N3(p, 2.3, 90) + 0.1 * N3(p, 8.0, 91) - 0.1, ["wc_rust"]),
                    ("wc_char", lambda p, n: left(p, n) + 0.05, burnt), ("wc_paint", left, ["wc_char"])], inner="wc_inner")


# ---- the car ----------------------------------------------------------------------------------------
def car_wreck_c():
    c = WC
    panes = wc_body(c)
    wc_hood(c, panes.pop("Hood"))
    wc_windows(c, panes)
    wc_face(c)
    wc_tail(c)
    wc_sides(c)
    wc_inside(c)
    for s in (-1, 1):
        for zc in (-AXZ, AXZ):
            arch_liner(c, zc, s, mk="wc_soot")
    floor_pan(c, y=0.325, mk="wc_soot")
    w_deform([o for o in w_meshes() if o.name not in ("Body", "Lid")], wc_crush)
    w_settle(w_meshes(), (0.0, 0.0, 0.0), roll=-1.1, pitch=-0.35, shift=(0.0, -0.055, 0.0))
    for (s, z, seed, lump) in ((-1, -AXZ, 1, False), (1, -AXZ, 2, True), (-1, AXZ, 13, False), (1, AXZ, 16, False)):
        wc_wheel(0.89, z, s, seed, lump)
    wc_ground()
    hull_contract()


def wc_body(c):
    bl = [(-0.54, 1.325), (0.54, 1.325), (0.635, 1.69), (-0.635, 1.69)]
    glass = {"Windshield": lambda p: sd_poly(p.x, p.z, WC_SCREEN, 0.035) if p.y > 0.8 else 1.0,
             "Backlight": lambda p: sd_poly(p.x, p.z, bl, 0.035) if p.y > 0.8 else 1.0,
             "Hood": lambda p: sd_poly(p.x, p.z, WC_HOOD, 0.02) if p.y > 0.75 else 1.0}
    grip = rrect(0.07, 0.21, 0.845, 0.885, 0.01, n=2)   # where the door handle melted out
    for s in (-1, 1):
        for (n, w) in (("WinF", WC_WF), ("WinR", WC_WR)):
            glass[n + "LR"[s > 0]] = lambda p, s=s, w=w: sd_poly(p.z, p.y, w, 0.03) if p.x * s > 0.4 else 1.0
        glass["Grip" + "LR"[s > 0]] = lambda p, s=s: sd_poly(p.z, p.y, grip) if p.x * s > 0.5 else 1.0
    gaps = [(lambda p: sd_poly(p.z, p.y, WC_DOOR, 0.015), lambda q, n: abs(n.x) > 0.35 and q.y < 1.44)]
    lid = lambda p: sd_poly(p.x, p.z, WC_HATCH, 0.025) if p.z > 1.2 and p.y > 0.8 else 1.0
    glass["Lid"] = lambda p: lid(p) + 0.004
    glass["LidRim"] = lambda p: lid(p) - 0.005
    dents = [((0.94, 0.7, -0.25), 0.42, 0.045), ((-0.94, 0.66, 0.72), 0.24, 0.025), ((-0.94, 0.6, 0.06), 0.24, 0.025), ((0.6, 0.8, -2.08), 0.34, 0.03)]
    rear = [rrect(*sorted((s * 0.5, s * 0.765)), 0.66, 0.845, 0.02, n=3) for s in (-1, 1)]
    body, panes, backs = car_skin(c, front=[WC_FACE], rear=rear, glass=glass, gaps=gaps, dents=dents, paint="wc_char", inner="wc_inner")
    panel_backs(backs, c.warp)
    for n in ("GripL", "GripR"):
        panes.pop(n).free()
    rim = panes.pop("LidRim")
    rim.normal_update()
    for v in rim.verts:
        v.co -= v.normal * 0.015
    obj_from("LidSeal", rim, ["gasket"])
    hatch = obj_from("Lid", panes.pop("Lid"), ["wc_char", "wc_inner", "gasket"], sharp=50)
    thicken(hatch, 0.012)
    w_deform([body, hatch], wc_crush)   # before its inside is simplified: a flat inner skin would poke out of the dent
    wc_paint(body, 5)
    wc_paint(hatch, 5)
    w_lighten(body, "wc_inner", 5.0, 4.0, keep=lambda p: p.y > 1.0)
    return panes


def wc_hood(c, bm):
    """Buckled by the heat: a ridge across it, one front corner curled up; a black bay below."""
    o = obj_from("Hood", bm, ["wc_char", "wc_inner", "wc_inner"], sharp=50)
    densify(o, 0.09)

    def bend(p):
        t = max(0.0, min(1.0, (-1.07 - p.z) / 0.9))
        ridge = 0.075 * math.exp(-((p.z + 1.46 + 0.16 * p.x) / 0.13) ** 2) * (1 - 0.35 * (p.x / 0.75) ** 2)
        curl = 0.09 * max(0.0, -p.x - 0.2) * t ** 2 + 0.02 * t
        return Vector((p.x, p.y + 0.004 + ridge + curl, p.z))
    w_deform([o], bend)
    thicken(o, 0.012)
    wc_paint(o, 9)
    out = [(x * 1.02, z + (0.02 if z > -1.5 else 0.0)) for (x, z) in ((-0.52, -1.92), (0.52, -1.92), (0.52, -1.06), (-0.52, -1.06))]
    pts = []
    for (a, b) in zip(out, out[1:] + out[:1]):
        pts += [tuple(Vector(a).lerp(Vector(b), k / 6)) for k in range(6)]
    w_tub("Bay", pts, 0.4, lambda x, z: w_deck_y(c, x, z) - 0.05, "wc_soot", place=c.warp)
    for s in (-1, 1):
        rb("InnerFender", *sorted((s * 0.525, s * 0.79)), 0.75, 0.765, -1.94, -1.03, 0.0, "wc_soot")
    rb("Block", -0.4, 0.1, 0.385, 0.78, -1.6, -1.3, 0.03, "wc_steel")   # what is left of the engine, seen under the ridge
    rb("Head", -0.42, 0.12, 0.77, 0.85, -1.57, -1.33, 0.025, "wc_rust")


def wc_skin(c, s, off=0.0):
    """place(u, v, w) on the side of the car, over the shoulder and up the window: u along z."""
    def lay(u, v, w):
        t = max(0.0, min(1.0, (0.97 - v) / 0.04))
        x = c.side(v, u) if v < 0.93 else c.cabin(max(v, 0.97), u) * (1 - t) + c.side(0.93, u) * t
        return (s * (x + w + off + 0.013 * math.sin(math.pi * t)), v, u)
    return lay


def wc_windows(c, panes):
    sh = panes.pop("Windshield")
    w_trim("GlassTrim", sh, 0.011, "wc_deep")
    o = pane_obj("Windshield", sh, "wc_glass", t=0.005, drop=0.011)   # laminated: it went soft and sagged onto the dash in one piece
    densify(o, 0.08)

    def sag(p):
        d = max(0.0, -sd_poly(p.x, p.z, WC_SCREEN, 0.035))
        f = 1 - math.exp(-((d / 0.1) ** 2))
        fold = 0.014 * math.sin(p.x * 13 + 9 * p.z) * f
        return Vector((p.x, p.y - 0.085 * f - fold, p.z + 0.045 * f))
    w_deform([o], sag)
    paint_rules(o, [("wc_ash", lambda p, n: N3(p, 4, 7) + 0.4 * N3(p, 11, 8) - 0.06, ["wc_glass"]),
                    ("wc_char", lambda p, n: N3(p, 3.2, 17) + 0.4 * N3(p, 9, 8) - 0.2 + 0.8 * (p.y - 1.28), ["wc_glass", "wc_ash"])])
    t = w_tree(o)
    w_star(t, (0.2, 1.7, -1.2), (0.0, -0.75, 0.6), 4, r=0.3, rays=13, mk="wc_crack")
    w_star(t, (-0.34, 1.7, -1.2), (0.0, -0.75, 0.6), 9, r=0.2, rays=9, mk="wc_crack")
    for name, bm in panes.items():   # blown out: scorched seals, a few runs of melted glass on the sills
        w_trim("GlassTrim", bm, 0.012, "wc_deep" if name in ("WinFR", "Backlight") else "wc_soot")
        bm.free()
    for (s, z0, z1, runs) in ((-1, -0.45, -0.12, [(-0.37, 0.05, 0.012), (-0.24, 0.13, 0.011)]), (-1, 0.72, 1.2, [(0.84, 0.1, 0.012), (0.96, 0.045, 0.014), (1.08, 0.16, 0.011)]),
                              (1, 0.55, 0.95, [(0.66, 0.12, 0.012), (0.82, 0.05, 0.014)])):
        ends = lambda u, z0=z0, z1=z1: max(0.0, 1 - ((u - (z0 + z1) / 2) / ((z1 - z0) / 2)) ** 4)
        bot = wc_drips(1.0, runs)
        wc_melt("GlassRun", wc_us(z0, z1, runs, 8), lambda u, e=ends: 1.0 + 0.028 * e(u), lambda u, e=ends, b=bot: 0.996 - (1.0 - b(u)) * e(u), wc_skin(c, s, 0.017), "wc_glass", t=0.013, back=-0.024, over=(0.975, 0.955, 0.935))


def wc_face(c):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z0 - w)))   # w outwards
    In = lambda u, v, w: W_(u, v, -w)
    slab("FaceBox", offset2d(WC_FACE, -0.012), In, 0.145, 0.165, "wc_soot")
    frame_ring("FaceFrame", WC_FACE, In, -0.008, 0.075, 0.01, "wc_rust", grip=0.008)
    rb("RadCore", -0.41, 0.41, 0.585, 0.78, -1.985, -1.935, 0.0, "wc_steel")   # the bare radiator
    for k in range(21):
        x = -0.39 + 0.039 * k
        rb("RadFin", x - 0.004, x + 0.004, 0.578, 0.788, -1.993, -1.982, 0.0, "wc_rust" if k % 5 == 2 else "wc_soot")
    for (y, sag, gone) in ((0.74, 0.02, None), (0.705, 0.045, None), (0.67, 0.05, 0.12), (0.635, 0.022, -0.2)):   # grille bars, sagged like wet rope
        for (a, b) in (((-0.425, 0.425),) if gone is None else ((-0.425, gone - 0.09), (gone + 0.07, 0.425))):
            def hang(x):
                if gone is None:
                    return sag * (1 - ((x - 0.06) / 0.49) ** 2)
                return 1.7 * sag * ((x - a) / (b - a) if a < -0.4 else (b - x) / (b - a)) ** 2
            rings = [[W_(x, y - hang(x) + dy, w) for (w, dy) in ((-0.03, -0.006), (-0.03, 0.007), (-0.012, 0.01), (0.0, 0.004), (0.0, -0.006), (-0.012, -0.011))] for x in wc_span(a, b, 14)]
            loft_rings("GrilleBar", rings, "wc_plastic", sharp=40)
    for s in (-1, 1):   # empty square lamp buckets; the lenses ran down over the bumper
        o = rrect(*sorted((s * 0.47, s * 0.75)), 0.618, 0.75, 0.02, n=3)
        frame_ring("LampBucket", o, In, 0.002, 0.085, 0.011, "wc_rust" if s > 0 else "wc_steel", grip=0.002)
        slab("LampBack", offset2d(o, 0.006), In, 0.076, 0.1, "wc_deep")
        revolve("BulbSeat", [(0.004, 0.032), (-0.014, 0.03), (-0.018, 0.02), (-0.03, 0.017), (-0.032, 0.0)], W_(s * 0.61, 0.69, -0.07), "z", "wc_steel", 14)
        q = W_(s * 0.445, 0.69, -0.03)
        rb("FacePost", q[0] - 0.012, q[0] + 0.012, 0.604, 0.761, q[2] - 0.016, q[2] + 0.03, 0.004, "wc_deep")
        runs = [(s * 0.52, 0.035, 0.012), (s * 0.6, 0.06, 0.013), (s * 0.665, 0.145, 0.012), (s * 0.71, 0.05, 0.01)] if s < 0 else [(s * 0.535, 0.115, 0.012), (s * 0.58, 0.04, 0.011), (s * 0.69, 0.05, 0.014)]
        u0, u1 = sorted((s * 0.482, s * 0.742))
        wc_melt("LensRun", wc_us(u0, u1, runs, 8), lambda u: 0.668 + 0.018 * N3((u, 0, 0), 14, 3 + s), wc_drips(0.645, runs), lambda u, v, w: W_(u, v, w + (0.0 if v > 0.612 else 0.011)), "wc_lens", t=0.016, back=-0.02)
    wc_bumper(c, -1)


def wc_bumper(c, s):
    """The steel beam, bare; what is left of the plastic skin hangs off one corner, all runs."""
    y0, y1 = (0.425, 0.535) if s < 0 else (0.44, 0.555)
    Z = lambda x: s * (2.135 - 0.06 * (x / 0.85) ** 2)
    sec = [(0.0, y0), (0.03, y0 + 0.005), (0.03, y0 + 0.035), (0.012, y0 + 0.042), (0.012, y1 - 0.042), (0.03, y1 - 0.035), (0.03, y1 - 0.005), (0.0, y1)]
    o = loft_rings("CrashBeam", [[(x, y, Z(x) + s * w) for (w, y) in sec] for x in wc_span(-0.8, 0.8, 18)], "wc_rust", sharp=35)
    densify(o, 0.09)
    paint_rules(o, [("wc_deep", lambda p, n: N3(p, 4.5, 8 + s) + 0.3 * N3(p, 13, 2) - 0.02, ["wc_rust"]),
                    ("wc_char", lambda p, n: N3(p, 4.0, 28 + s) + 0.3 * N3(p, 13, 5) - 0.16, ["wc_rust", "wc_deep"])])
    for x in (-0.5, 0.5):
        rb("BeamIron", x - 0.035, x + 0.035, y0 + 0.025, y1 - 0.025, *sorted((s * 1.85, Z(x) + s * 0.006)), 0.006, "wc_deep")
        tb("BeamBolt", (x, (y0 + y1) / 2, Z(x) + s * 0.008), (x, (y0 + y1) / 2, Z(x) + s * 0.024), 0.014, "wc_steel", 6)
    path = [Vector(q) for q in bar_path(0.905, s * 2.185, -s * 0.38, 0.15, n=8)]
    if path[0].x > 0:
        path = path[::-1]
    run = [0.0]
    for a, b in zip(path, path[1:]):
        run.append(run[-1] + (b - a).length)

    def lay(u, v, w):
        i = max(k for k in range(len(run) - 1) if run[k] <= u + 1e-9)
        t = (path[i + 1] - path[i]).normalized()
        q = path[i] + t * (u - run[i])
        n = Vector((t.y, -t.x))
        if n.dot(q) < 0:
            n = -n
        q = q + n * (w - 0.2 * max(0.0, 0.46 - v) * (1 if u > 0.3 else 0.3))   # the runs hang back under the car
        return (q.x, v, q.y - s * 0.055 * (q.x / 0.9) ** 2 * (1 if abs(q.y) > 2.0 else 0.6))
    if s < 0:
        L, runs, top = 1.02, [(0.12, 0.05, 0.02), (0.34, 0.12, 0.018), (0.41, 0.05, 0.016), (0.63, 0.21, 0.018), (0.74, 0.08, 0.022), (0.9, 0.06, 0.016)], 0.56
    else:
        L, runs, top = 0.86, [(0.1, 0.05, 0.02), (0.3, 0.07, 0.02), (0.47, 0.2, 0.018), (0.55, 0.07, 0.016), (0.74, 0.1, 0.017)], 0.585
    edge = lambda u: max(0.0, 1 - max(0.0, (u - L + 0.3) / 0.3) ** 2.2)
    bot = wc_drips(0.4, runs)
    up = lambda u: (top - 0.02 * math.sin(u * 7)) * edge(u) + 0.43 * (1 - edge(u))
    wc_melt("BumperSkin", wc_us(0.0, L, runs, 22), up, lambda u: min(bot(u), up(u) - 0.03), lay, "wc_plastic", t=0.026, back=-0.004)


def wc_tail(c):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z1 + w)))
    In = lambda u, v, w: W_(u, v, -w)
    for s in (-1, 1):
        o = rrect(*sorted((s * 0.5, s * 0.765)), 0.66, 0.845, 0.02, n=3)
        frame_ring("TailFrame", o, In, -0.008, 0.07, 0.009, "wc_deep", grip=0.007)
        slab("TailBack", offset2d(o, 0.004), In, 0.05, 0.085, "wc_steel")
        for (u, v) in ((0.565, 0.795), (0.565, 0.715), (0.69, 0.795)):
            revolve("TailSocket", [(-0.004, 0.028), (0.012, 0.028), (0.014, 0.018), (0.004, 0.015), (0.004, 0.0)], W_(s * u, v, -0.05), "z", "wc_rust" if s > 0 else "wc_soot", 14)
        rb("TailRib", *sorted((s * 0.625, s * 0.635)), 0.665, 0.84, W_(s * 0.63, 0.75, -0.055)[2], W_(s * 0.63, 0.75, -0.016)[2], 0.0, "wc_steel")
        runs = [(s * 0.56, 0.055, 0.012), (s * 0.69, 0.15, 0.012), (s * 0.73, 0.06, 0.01)] if s > 0 else [(s * 0.54, 0.13, 0.012), (s * 0.59, 0.05, 0.013), (s * 0.7, 0.045, 0.014)]
        u0, u1 = sorted((s * 0.51, s * 0.756))
        wc_melt("TailRun", wc_us(u0, u1, runs, 8), lambda u: 0.735 + 0.03 * math.sin(u * 19) if s > 0 else 0.71 + 0.02 * math.sin(u * 23), wc_drips(0.69, runs),
                lambda u, v, w: W_(u, v, w + (0.0 if v > 0.672 else 0.011)), "wc_red", t=0.015, back=-0.018)
    ca, sa = math.cos(math.radians(7)), math.sin(math.radians(7))   # a scorched plate, curled by the heat
    PL = lambda u, v, w: W_(u * ca - v * sa, 0.755 + u * sa + v * ca, 0.0115 + w + 0.9 * max(0.0, u - 0.03) ** 2 + 0.6 * max(0.0, -u - 0.08) ** 2)
    o = loft_rings("Plate", [[PL(u, v, w) for (v, w) in ((-0.055, -0.004), (0.055, -0.004), (0.055, 0.003), (-0.055, 0.003))] for u in wc_span(-0.16, 0.16, 12)], "wc_ash2", sharp=30)
    paint_rules(o, [("wc_char", lambda p, n: N3(p, 8, 3) + 2.0 * (p.x + 0.04), ["wc_ash2"])])
    tb("PlateScrew", PL(-0.06, 0.04, -0.03), PL(-0.06, 0.04, 0.008), 0.007, "wc_rust", 6)
    for x in (-0.3, 0.3):
        y = w_deck_y(c, x, 1.27)
        rb("HatchHinge", x - 0.04, x + 0.04, y - 0.01, y + 0.009, 1.245, 1.32, 0.006, "wc_deep")
    revolve("Lock", [(-0.01, 0.02), (0.007, 0.02), (0.01, 0.015), (0.004, 0.011), (0.004, 0.0)], W_(0.0, 0.87, 0.0), "z", "wc_steel", 14)
    sweep_tube("TailPipe", w_curve([(0.5, 0.27, 1.5), (0.5, 0.27, 1.9), (0.51, 0.24, 2.1)], 3), 0.026, "wc_rust", 12)
    wc_bumper(c, 1)


def wc_sides(c):
    for s in (-1, 1):
        # the mirror's stump: its plastic slid down the door
        runs = [(-0.69, 0.07, 0.012), (-0.635, 0.21 if s < 0 else 0.12, 0.013)]
        ends = lambda u: max(0.0, 1 - ((u + 0.655) / 0.075) ** 4)
        bot = wc_drips(0.99, runs)
        wc_melt("MirrorRun", wc_us(-0.73, -0.58, runs, 12), lambda u: 0.985 + 0.06 * ends(u), lambda u: 0.98 - (0.99 - bot(u)) * ends(u), wc_skin(c, s, 0.015), "wc_plastic", t=0.028, back=-0.02, over=(0.965, 0.95, 0.932))
        # the bare rod inside the handle recess, the dark box behind it
        x = c.side(0.865, 0.14)
        rb("GripBox", *sorted((s * (x - 0.06), s * (x - 0.026))), 0.83, 0.9, 0.055, 0.225, 0.0, "wc_soot")
        tb("GripRod", (s * (x - 0.014), 0.865, 0.07), (s * (x - 0.014), 0.858, 0.21), 0.006, "wc_rust", 6)
        # scraps of the rubber side strip, curling off
        for (a, b, curl) in (((-0.72, -0.2, 0.05),) if s < 0 else ((0.34, 0.93, 0.04),)):
            off = lambda z: curl * max(0.0, (z - b + 0.16) / 0.16) ** 2
            rings = [[(s * (c.side(0.62 + dy, z) + o_ + off(z)), 0.62 + dy - 1.2 * off(z), z) for (o_, dy) in ((-0.008, -0.018), (0.007, -0.018), (0.011, 0.0), (0.007, 0.018), (-0.008, 0.018))] for z in wc_span(a, b, 14)]
            loft_rings("SideStrip", rings, "wc_plastic", sharp=35)
    z, y = 1.62, 0.86   # the fuel door popped open
    x = c.side(y, z)
    rb("FuelWell", x - 0.02, x + 0.007, y - 0.05, y + 0.05, z - 0.05, z + 0.05, 0.004, "wc_soot")
    revolve("FuelNeck", [(0.0, 0.026), (0.016, 0.026), (0.016, 0.018), (0.0095, 0.018), (0.0095, 0.0)], (x, y, z), "x", "wc_steel", 14)
    at((x + 0.001, y, z - 0.055), yaw=14)
    rb("FuelDoor", 0.0, 0.008, -0.055, 0.055, 0.0, 0.11, 0.003, "wc_rust")
    at()
    for (x0, x1) in ((-0.5, 0.02), (0.05, 0.52)):   # the wiper arms, dropped on the cowl
        a, b = Vector((x0, w_deck_y(c, x0, -1.0) + 0.012, -1.0)), Vector((x1, w_deck_y(c, x1, -0.975) + 0.014, -0.975))
        sweep_tube("WiperArm", [tuple(a), tuple(a.lerp(b, 0.5) + Vector((0, 0.008, 0))), tuple(b)], 0.006, "wc_deep", 5)
        revolve("WiperPivot", [(-0.02, 0.018), (0.014, 0.016), (0.02, 0.0)], tuple(a), "y", "wc_steel", 12)


def wc_zigzag(a, b, up, w, n, r=0.0045, mk="wc_wire"):
    """A flat wave spring from a to b, w to either side along up."""
    a, b, up = Vector(a), Vector(b), Vector(up)
    pts = [a]
    for k in range(n):
        for t in (0.25, 0.75):
            pts.append(a.lerp(b, (k + t) / n) + up * w * (1 if k % 2 else -1))
    sweep_tube("SeatWire", [tuple(p) for p in pts + [b]], r, mk, 3)


def wc_seat(x, z, w, yf, h, lean, head=True, mk="wc_rust"):
    """A burnt seat: the tube frames of cushion and back with their wave springs, a headrest hoop."""
    hw = w / 2
    rise = lambda v: yf + 0.17 + 0.05 * max(0.0, 1 - v / 0.2)
    sweep_tube("SeatTube", [(x + u, rise(v), z + v) for (u, v) in rrect(-hw, hw, 0.0, 0.46, 0.06, n=2)], 0.013, mk, 6, closed=True)
    for (u, v) in ((-hw + 0.005, 0.07), (hw - 0.005, 0.07), (-hw + 0.005, 0.39), (hw - 0.005, 0.39)):
        tb("SeatLeg", (x + u, yf - 0.03, z + v), (x + u, rise(v) - 0.002, z + v), 0.011, mk, 6)
    for k in range(5):
        v = 0.07 + 0.08 * k
        wc_zigzag((x - hw, rise(v), z + v), (x + hw, rise(v), z + v), (0, 0, 1), 0.026, max(4, int(w / 0.09)))
    at((x, yf + 0.16, z + 0.47), pitch=lean)
    sweep_tube("SeatTube", [(u, v, 0.0) for (u, v) in rrect(-hw + 0.01, hw - 0.01, 0.0, h, 0.09, n=4)], 0.014, mk, 6, closed=True)
    for k in range(5):
        y = 0.09 + (h - 0.17) * k / 4
        wc_zigzag((-hw + 0.012, y, 0.0), (hw - 0.012, y, 0.0), (0, 1, 0), 0.024, max(4, int(w / 0.09)))
    if head:
        for u in (-0.06, 0.06):
            tb("HeadPost", (u, h - 0.01, 0.0), (u, h + 0.08, 0.0), 0.007, "wc_steel", 6)
        sweep_tube("HeadHoop", [(u, h + 0.08 + v, 0.0) for (u, v) in rrect(-0.11, 0.11, 0.0, 0.1, 0.04, n=3)], 0.008, mk, 5, closed=True)
    at()


def wc_wall(c, name, along):
    """A soot-black wall up to the roof (or the sagged windshield) along [(x, z, half width in x, in z)]."""
    rings = []
    for (x, z, dx, dz) in along:
        top = min(w_deck_y(c, x + a, z + b) for (a, b) in ((dx, dz), (-dx, -dz))) - 0.01 - 0.175 * max(0.0, min(1.0, (-0.36 - z) / 0.1))
        ys = [0.9 + (top - 0.9) * k / 5 for k in range(6)]
        rings.append([(x - dx, 0.37, z - dz), (x + dx, 0.37, z + dz)] + [(x + dx, y, z + dz) for y in ys] + [(x - dx, y, z - dz) for y in reversed(ys)])
    loft_rings(name, rings, "wc_soot", sharp=30)


def wc_curtain(c, z, side=0.013):
    """A soot-black wall right across the cabin, following its sides and roof."""
    low = [(0.8, 0.37), (0.8, 0.9)] if z < 1.0 else [(0.52, 0.37), (0.52, 0.765), (0.8, 0.765), (0.8, 0.9)]   # over the wheel wells
    sec = low + [(c.cabin(y, z) - side, y) for y in (0.99, 1.1, 1.2, 1.3, 1.4)]
    top = [(sec[-1][0] * f, 0.0) for f in (0.92, 0.75, 0.5, 0.25, 0.0)]
    half = sec + [(x, w_deck_y(c, x, z) - 0.01) for (x, _) in top]
    loop = half + [(-x, y) for (x, y) in reversed(half[:-1])]
    plate("SootCurtain", loop, [], lambda u, v, w: (u, v, z + w), -0.012, 0.012, "wc_soot")


def wc_inside(c):
    o = rb("Floor", -0.78, 0.78, 0.35, 0.392, -0.85, 0.985, 0.01, "wc_deep")
    densify(o, 0.2)
    paint_rules(o, [("wc_ash", lambda p, n: N3(p, 2.6, 5) - 0.05, ["wc_deep"]), ("wc_heap", lambda p, n: N3(p, 2.6, 5) - 0.25, ["wc_ash"])])
    rb("RearFloor", -0.5, 0.5, 0.353, 0.381, 0.975, 1.25, 0.0, "wc_deep")
    for s in (-1, 1):   # bare inner door skins
        rings = [[(s * (c.side(y, z) - d), y, z) for (d, y) in ((0.07, 0.36), (0.075, 0.66), (0.07, 0.92), (0.11, 0.92), (0.11, 0.66), (0.11, 0.36))] for z in wc_span(-0.98, 0.98, 12)]
        o = loft_rings("DoorSkin", rings, "wc_char")
        paint_rules(o, [("wc_rust", lambda p, n: N3(p, 3.2, 9 + s) - 0.1, ["wc_char"])])
        rb("Pillar", *sorted((s * 0.7, s * 0.745)), 0.36, 0.95, 0.225, 0.31, 0.01, "wc_char")
        slab("SootCheek", [(1.25, 0.93), (1.5, 0.93), (1.5, 1.02), (1.25, 1.34)], lambda u, v, w, s=s: (s * (c.cabin(max(v, 0.99), u) - 0.03 - w), v, u), 0.0, 0.02, "wc_soot")   # shuts the corner behind the side window
    wc_wall(c, "SootWall", [(0.0, z, 0.02, 0.0) for z in wc_span(-0.74, 1.28, 22)])   # no window looks out through another
    wc_curtain(c, 0.36)
    wc_curtain(c, 1.27)
    rb("Cargo", -0.78, 0.78, 0.755, 0.795, 1.285, 1.95, 0.01, "wc_char")
    wc_seat(-0.4, -0.5, 0.48, 0.46, 0.66, 13)
    wc_seat(0.4, -0.52, 0.48, 0.46, 0.6, 24, mk="wc_steel")
    for x in (-0.36, 0.36):
        wc_seat(x, 0.5, 0.6, 0.46, 0.72, 14, head=False)
    # the dash: a rusty cross tube and brackets under a skin that slumped
    sweep_tube("DashTube", [(-0.78, 0.84, -0.76), (0.0, 0.85, -0.74), (0.78, 0.84, -0.76)], 0.022, "wc_rust", 8)
    for x in (-0.62, -0.18, 0.2, 0.6):
        rb("DashBracket", x - 0.015, x + 0.015, 0.36, 0.86, -0.79, -0.755, 0.004, "wc_steel")
    wc_melt("DashSkin", wc_us(-0.74, 0.74, [(-0.6, 0, 0.03), (-0.2, 0, 0.022), (-0.05, 0, 0.03), (0.25, 0, 0.025), (0.52, 0, 0.02)], 14), lambda u: 0.925 - 0.02 * math.sin(u * 5), wc_drips(0.83, [(-0.6, 0.08, 0.03), (-0.2, 0.2, 0.022), (-0.05, 0.1, 0.03), (0.25, 0.17, 0.025), (0.52, 0.24, 0.02)]),
            lambda u, v, w: (u, v, -0.73 + w + 0.12 * max(0.0, 0.9 - v)), "wc_soot", t=0.05, back=-0.09)
    C, t = Vector((-0.4, 0.93, -0.5)), math.radians(58)   # the steering wheel's bare core, bent
    v = Vector((0, math.sin(t), -math.cos(t)))
    n = Vector((1, 0, 0)).cross(v)
    rim = [C + Vector((1, 0, 0)) * 0.17 * math.cos(a) + v * 0.17 * math.sin(a) + n * 0.03 * math.sin(2 * a) for a in [2 * math.pi * k / 24 for k in range(24)]]
    sweep_tube("WheelCore", [tuple(p) for p in rim], 0.0075, "wc_wire", 5, closed=True)
    for k in (0, 12, 18):
        tb("WheelSpoke", tuple(C), tuple(rim[k]), 0.008, "wc_steel", 6)
    tb("SteerColumn", tuple(C), (-0.4, 0.8, -0.74), 0.02, "wc_steel", 10)
    at((0, 0.389, 0))
    for (x, z, rx, rz, h, seed) in ((-0.42, -0.1, 0.24, 0.3, 0.09, 3), (0.42, -0.05, 0.26, 0.32, 0.11, 6), (-0.4, 0.75, 0.28, 0.26, 0.1, 8), (0.4, 0.8, 0.28, 0.26, 0.08, 11)):
        wc_heap(x, z, rx, rz, h, seed)
    at((0, 0.792, 0))
    wc_heap(0.15, 1.6, 0.38, 0.2, 0.1, 14)
    at()


def wc_wheel(x, z, sx, seed, lump):
    """A rusted rim on the ground, round it the tire's steel belts and bead wires, sprung loose.
    lump: a charred heel of rubber still on the rim."""
    rnd = random.Random(seed)
    r, cy = 0.228, 0.24
    ctr = Vector((sx * x, cy, z))
    prof = [(-0.17, 0.0), (-0.17, r - 0.05), (-0.165, r), (-0.158, r + 0.006), (-0.15, r - 0.004), (-0.135, r - 0.022), (-0.09, r - 0.045), (-0.05, r - 0.03), (-0.018, r - 0.018), (-0.004, r - 0.002), (0.004, r + 0.006),
            (0.01, r - 0.002), (0.002, r - 0.016), (-0.02, r - 0.03), (-0.034, r - 0.045), (-0.022, r - 0.075), (-0.02, r - 0.1), (-0.04, r - 0.125), (-0.04, 0.0)]
    o = revolve("Rim", [(sx * h, q) for (h, q) in prof], tuple(ctr), "x", "wc_rust", 28)
    densify(o, 0.13)
    paint_rules(o, [("wc_deep", lambda p, n: N3(p, 5, seed) - 0.1, ["wc_rust"]), ("wc_ash", lambda p, n: N3(p, 5.5, seed + 20) - 0.26, ["wc_rust", "wc_deep"])])
    for k in range(8):
        a = math.radians(45 * k + 22.5 + seed * 9)
        q = ctr + Vector((sx * -0.0245, (r - 0.057) * math.sin(a), (r - 0.057) * math.cos(a)))
        t = Vector((0, math.cos(a), -math.sin(a)))
        tb("Slot", tuple(q - t * 0.018), tuple(q + t * 0.018), 0.011, "wc_soot", 6)
    revolve("Hub", [(sx * h, q) for (h, q) in ((-0.045, 0.038), (0.012, 0.036), (0.022, 0.026), (0.024, 0.0))], tuple(ctr), "x", "wc_steel", 14)
    for k in range(4):
        a = math.radians(90 * k + 10)
        q = ctr + Vector((sx * -0.042, 0.06 * math.sin(a), 0.06 * math.cos(a)))
        tb("Lug", tuple(q), tuple(q + Vector((sx * 0.02, 0, 0))), 0.0095, "wc_steel", 6)
    for k in range(8):   # the belts: loose hoops that lie flat where they meet the ground
        h = -0.168 + 0.024 * k
        R = r + 0.012 + (0.012 if k in (0, 7) else rnd.uniform(0.022, 0.066))
        ph, wob, dx = rnd.uniform(0, 6.28), rnd.uniform(0.004, 0.016), rnd.uniform(-0.012, 0.012)
        pts = []
        for i in range(26):
            a = 2 * math.pi * i / 26
            q = R + wob * math.sin(3 * a + ph) + 0.5 * wob * math.sin(5 * a)
            y = ctr.y + q * math.sin(a)
            side = sx * (h + dx * math.sin(2 * a + ph))
            fl = 0.005 + 0.0062 * k
            if y < fl:
                side += sx * 0.35 * (fl - y) * (1 if k > 3 else -1) * (0.5 + 0.1 * k)
                y = fl
            pts.append((ctr.x + side, y, ctr.z + q * math.cos(a)))
        sweep_tube("BeltWire", pts, 0.0042, "wc_wire" if k % 3 else "wc_steel", 3, closed=True)
    for k in range(4):   # broken ends
        a = rnd.uniform(0.3, 2.8)
        d = Vector((0, math.sin(a), math.cos(a)))
        p0 = ctr + d * (r - 0.004) + Vector((sx * rnd.choice((-0.156, 0.002)), 0, 0))
        d = (d + Vector((sx * rnd.uniform(0.0, 0.25), 0, 0))).normalized()
        e = Vector((0, math.cos(a), -math.sin(a))) * rnd.choice((-1, 1))
        sweep_tube("WireEnd", w_curve([p0, p0 + d * 0.035 + e * 0.03, p0 + d * 0.05 + e * 0.09, p0 + d * 0.035 + e * 0.14], 3), 0.0038, "wc_wire", 3)
    if lump:
        rings = []
        for i in range(17):
            a = math.radians(20 + 105 * i / 16)
            f = math.sin(math.pi * i / 16) ** 0.5 * (1 + 0.25 * N3((i * 0.4, 0, 0), 1.0, 5)) if 0 < i < 16 else 0.0
            sec = ((-0.15, r - 0.03), (-0.165, r + 0.03 * f), (-0.14, r + 0.06 * f + 0.004), (-0.05, r + 0.066 * f + 0.005), (-0.008, r + 0.05 * f + 0.003), (0.004, r + 0.01 + 0.015 * f), (-0.03, r - 0.026))
            rings.append([tuple(ctr + Vector((sx * h, q * math.sin(a), q * math.cos(a)))) for (h, q) in sec])
        loft_rings("TireHeel", rings, "wc_soot", sharp=50)
    wc_heap(sx * (x - 0.1), z, 0.14, 0.27, 0.04, seed + 30)


def wc_ground():
    for (x, z, rx, rz, seed) in ((-0.5, -2.02, 0.2, 0.1, 1), (-0.16, -2.06, 0.1, 0.06, 2), (0.62, -2.0, 0.12, 0.08, 4), (-0.62, 2.02, 0.16, 0.09, 5), (0.3, 1.98, 0.1, 0.07, 7)):   # puddles of set plastic
        bm = bmesh.new()
        R = []
        for (f, h) in ((1.0, 0.0), (1.0, 0.008), (0.88, 0.014), (0.4, 0.016)):
            R.append([bm.verts.new(V3((x + rx * f * (1 + 0.25 * math.sin(3 * a + seed)) * math.cos(a), h, z + rz * f * (1 + 0.2 * math.sin(2 * a + seed)) * math.sin(a)))) for a in [2 * math.pi * k / 20 for k in range(20)]])
        for a, b in zip(R, R[1:]):
            for k in range(20):
                bm.faces.new((a[k], a[(k + 1) % 20], b[(k + 1) % 20], b[k]))
        cap = bm.faces.new(R[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.normal_update()
        if b2g(cap.normal).y < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        obj_from("Puddle", bm, ["wc_plastic" if seed != 4 else "wc_lens"], sharp=60)
    wc_heap(-0.83, 0.25, 0.08, 0.3, 0.05, 21)
    wc_heap(0.83, -0.2, 0.09, 0.28, 0.045, 24)
    w_blades([(0.82, 0, 0.62, 0.2, 9), (-0.84, 0, -0.75, 0.16, 8), (0.82, 0, 1.94, 0.22, 9), (-0.3, 0, 2.02, 0.18, 8), (0.3, 0, -2.08, 0.15, 8)], 27)
    rnd = random.Random(31)
    up = Vector((0, 1, 0))
    pts = [(Vector((rnd.uniform(-0.85, 0.85), 0.002, rnd.choice((-1, 1)) * rnd.uniform(1.85, 2.1))), up) for _ in range(10)]
    pts += [(Vector((s * rnd.uniform(0.84, 0.92), 0.002, rnd.uniform(-0.9, 1.0))), up) for s in (-1, 1) for _ in range(6)]
    w_litter([q for i, q in enumerate(pts) if all((q[0] - o_[0]).length > 0.12 for o_ in pts[:i])], 33, mks=("wc_char", "wc_ash"), size=0.06)
