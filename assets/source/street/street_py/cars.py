# Street cars (Task 7 redo, ruling R14 detail bar): car_a (red sedan), car_b (blue wagon), car_c
# (yellow pickup) and car_wreck (the parking lot's wreck: a faded sedan on flat tires and bricks).
# The old cars were twelve-face boxes. Each car keeps the old collision's footprint: one convex
# body, the box x -0.95..0.95, y 0.25..1.25, z -2.2..2.2 with the cabin's roof on it (Q1: up to
# 1.47, where the roof is drawn) (Hull-convcolonly; street_post_import.gd puts it on
# L_WALL, mask 0, no_wallrun). Godot frame: origin at the base center, front towards -Z, +Y up.
# Flat painted colors (lib.py COLORS) merged into vertex color on one material (vcol_flat) and a
# few emissives; the pieces are joined into one mesh (one draw call per material) after the z-fight pass, saved as assets/source/street/<name>.blend
# and exported to assets/models/street/<name>.glb.
# Run: exec(open(".../cars.py").read()); build_all()   (or build("car_wreck"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
exec(open(ROOT + "assets/source/style/use_kit.py").read())  # palette names and painted shading
import os

COLORS.update(roles({
    "car_red": "red", "car_blue": "blue", "car_yellow": "yellow", "wreck_paint": "patina",
    "glass": "glass_paint", "chrome": "chrome", "rubber": "rubber", "trim": "trim_charcoal",
    "seat": "wood_dk", "plate": "trim_white", "dirt": "dirt", "tail": "red_dk", "head": "white",
    "rust_dk": "soil", "cinder": "concrete", "tag_pink": "pink", "orange": "orange", "blue": "blue",
    "tarp_blue": "denim",
}))
EMIT.update(roles({"hazard": "glow_amber"}))

WX, WY, WZ, WR = 0.785, 0.34, 1.4, 0.34  # wheel center x, y, z and radius


def rr_pts(hx, hz, y, rad, segs=3):
    """A rounded-rectangle outline (x half hx, z half hz, corner radius rad) at height y."""
    pts = []
    for (sx, sz) in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        cx, cz = sx * (hx - rad), sz * (hz - rad)
        a0 = math.atan2(sz, sx) - math.pi / 4
        for k in range(segs + 1):
            a = a0 + (math.pi / 2) * k / segs
            pts.append((cx + rad * math.cos(a), y, cz + rad * math.sin(a)))
    return pts


def slab(base, x0, x1, y0, y1, z0, z1, mk):
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
        return None
    return _hull(base, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], mk, False)  # emissives too


def pane(base, quad, inset, off, thick, mk, centre):
    """A window pane on the face through quad (4 Godot points, in order), shrunk by inset, off..off +
    thick out of it (away from centre)."""
    q = [Vector(p) for p in quad]
    m = sum(q, Vector()) / 4
    n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
    if n.dot(m - Vector(centre)) < 0:
        n = -n
    pts = []
    for p in q:
        s = p + (m - p).normalized() * inset
        for t in (off, off + thick):
            pts.append(tuple(s + n * t))
    return _hull(base, pts, mk, False)


def wheel(x, z, flat=False, gone=False):
    sx = 1 if x > 0 else -1
    if gone:
        # Bricks under the hub instead: two cinder blocks stacked, the bare brake drum on top.
        for k, y in enumerate((0.0, 0.2)):
            slab("Cinder", x - 0.14 - 0.02 * k, x + 0.12, y, y + 0.19, z - 0.2 + 0.03 * k, z + 0.2, "cinder")
        tube("Hub", (x - sx * 0.2, 0.48, z), (x + sx * 0.04, 0.48, z), 0.13, "rust", 10)
        for k in range(5):
            t = 2 * math.pi * k / 5
            tube("Stud", (x + sx * 0.04, 0.48 + 0.07 * math.sin(t), z + 0.07 * math.cos(t)), (x + sx * 0.075, 0.48 + 0.07 * math.sin(t), z + 0.07 * math.cos(t)), 0.009, "trim", 4)
        return
    # A flat tire: the hub drops 10 cm, the tire's lower half squashed onto the ground and bulging.
    # The tread is 16 cm wide with rounded shoulders out to the 22 cm sidewalls.
    r, y = WR, (WY - 0.1 if flat else WY)
    pts = []
    for (e, rr) in ((x - 0.11, r - 0.035), (x - 0.08, r), (x + 0.08, r), (x + 0.11, r - 0.035)):
        for k in range(18):
            t = 2 * math.pi * k / 18
            yy, zz = y + rr * math.sin(t), z + rr * math.cos(t)
            if flat and math.sin(t) < 0:
                yy, zz = y + y * math.sin(t) * rr / r, z + rr * math.cos(t) * 1.12
            pts.append((e, max(yy, 0.0), zz))
    hl = _hull("Tyre", pts, "rubber", False)
    hy = y
    tube("Rim", (x + sx * 0.085, hy, z), (x + sx * 0.112, hy, z), 0.215, "chrome", 14)
    tube("RimDish", (x + sx * 0.112, hy, z), (x + sx * 0.12, hy, z), 0.17, "trim", 12)
    for k in range(8):   # the vent slots round the dish
        t = 2 * math.pi * (k + 0.5) / 8
        ball("RimSlot", (x + sx * 0.113, hy + 0.19 * math.sin(t), z + 0.19 * math.cos(t)), 0.018, "trim", 3, 5)
    tube("Hubcap", (x + sx * 0.12, hy, z), (x + sx * 0.135, hy, z), 0.1, "chrome", 10)
    tube("HubNut", (x + sx * 0.135, hy, z), (x + sx * 0.15, hy, z), 0.04, "trim", 6)
    for k in range(5):
        t = 2 * math.pi * k / 5
        tube("Bolt", (x + sx * 0.12, hy + 0.135 * math.sin(t), z + 0.135 * math.cos(t)), (x + sx * 0.132, hy + 0.135 * math.sin(t), z + 0.135 * math.cos(t)), 0.014, "chrome", 5)
    # the brake drum and the stub axle run in to the body, so no wheel hangs in its well
    tube("Drum", (x - sx * 0.1, hy, z), (x - sx * 0.16, hy, z), 0.15, "trim", 10)
    tube("Axle", (x - sx * 0.16, hy, z), (x - sx * (abs(x) - 0.6), hy, z), 0.045, "trim", 6)
    return hl


AR = 0.43     # wheel arch radius (the tire is 0.34)
BX = 0.9      # the body's half width
TOPY = 0.81   # the side panels' top, 1 cm inside the deck


def _arch(zc, sx, n=8):
    """The fender over one wheel: panel segments that follow the arch's circle exactly up to the
    panels' top, a black lip on the opening's edge, a dark liner inside. Every segment abuts its
    neighbors and the door and end panels (z zc +- AR), so nothing shows between wheel and body."""
    a = [(WY + AR * math.sin(math.pi * k / n), zc + AR * math.cos(math.pi * k / n)) for k in range(n + 1)]
    lp = [(WY + (AR + 0.04) * math.sin(math.pi * k / n), zc + (AR + 0.04) * math.cos(math.pi * k / n)) for k in range(n + 1)]
    for k in range(n):
        (y0, z0), (y1, z1) = a[k], a[k + 1]
        x0, x1 = sorted((sx * 0.7, sx * BX))
        hull("Fender", [(x, y, z) for x in (x0, x1) for (y, z) in ((y0, z0), (y1, z1), (TOPY, z0), (TOPY, z1))], PAINT, collide=False)
        (u0, w0), (u1, w1) = lp[k], lp[k + 1]
        x0, x1 = sorted((sx * (BX - 0.012), sx * (BX + 0.016)))
        hull("ArchLip", [(x, y, z) for x in (x0, x1) for (y, z) in ((max(y0, 0.3), z0), (max(y1, 0.3), z1), (max(u0, 0.3), w0), (max(u1, 0.3), w1))], "trim", collide=False)
    x0, x1 = sorted((sx * 0.58, sx * 0.712))
    slab("WellLiner", x0, x1, 0.3, TOPY - 0.03, zc - AR + 0.01, zc + AR - 0.01, "dark")


def _post(sx, lo, hi, zf, zh, wz, wx=0.065):
    """A roof pillar from the belt (x lo, z zf..zf + wz) up to the roof (x hi, z zh..zh + wz)."""
    pts = []
    for (hw, y, z) in ((lo, 0.86, zf), (hi, 1.4, zh)):
        for x in (sx * hw, sx * (hw - wx)):
            for dz in (0.0, wz):
                pts.append((x, y, z + dz))
    return hull("Pillar", pts, PAINT, collide=False)


def body(paint, style, rnd_seed, wreck=False):
    global PAINT
    PAINT = paint
    r = random.Random(rnd_seed)
    # ---- the lower body: a dark core (floor pan, well walls), painted panels round it
    hull("Core", rr_pts(0.7, 2.1, 0.3, 0.1) + rr_pts(0.7, 2.1, 0.79, 0.1), "trim", collide=False)
    slab("Doors", -BX, BX, 0.3, TOPY, -(WZ - AR), WZ - AR, paint)
    for s in (-1, 1):
        z0, top = s * (WZ + AR), (0.79 if s < 0 else TOPY)
        pts = [(x, y, z) for x in (-BX, BX) for z in (z0, s * 2.0) for y in (0.3, TOPY)]
        pts += [(x, y, s * 2.17) for x in (-0.78, 0.78) for y in (0.34, top)]
        hull("End", pts, paint, collide=False)
        for sx in (-1, 1):
            _arch(s * WZ, sx)
    # The deck over them: hood, cowl and trunk in one crowned slab, chamfered in to the shoulder
    # line, the nose falling 5 cm (a wreck's stays level under its sprung hood).
    if style == "pickup":
        z0, z1, t0, t1, zr = -0.9, 0.35, -0.4, 0.3, 0.38
    elif style == "wagon":
        z0, z1, t0, t1, zr = -0.9, 2.05, -0.35, 1.95, 2.08
    else:
        z0, z1, t0, t1, zr = -0.9, 1.3, -0.35, 0.95, 1.9
    nose = 0.86 if wreck else 0.812
    deck = [(x, 0.8, z) for x in (-BX, BX) for z in (-2.0, 2.0)] + [(x, 0.8, z) for x in (-0.78, 0.78) for z in (-2.17, 2.17)]
    deck += [(x, 0.86, z) for x in (-0.84, 0.84) for z in (-1.0, zr)] + [(x, nose, -2.1) for x in (-0.74, 0.74)]
    deck += [(x, 0.835 if style == "pickup" else 0.845, 2.1) for x in (-0.76, 0.76)]
    if style == "pickup":
        deck += [(x, 0.835, zr + 0.04) for x in (-0.84, 0.84)]
    if not wreck:
        deck += [(0.0, 0.874, -1.75), (0.0, nose + 0.018, -2.1)]
    hull("Deck", deck, paint, collide=False)
    slab("Cowl", -0.62, 0.62, 0.855, 0.872, -1.0, -0.925, "trim")
    for k in range(9):
        slab("CowlSlat", -0.56 + 0.13 * k, -0.48 + 0.13 * k, 0.86, 0.882, -0.99, -0.935, "chrome")
    # Hood and trunk lines, door seams, handles, side trim strip, sills.
    # Layers on the door sides (|x| from the body's 0.9), 1 cm apart so no two same-facing faces
    # share a plane where they cross; every piece starts inside the body (each at its own depth,
    # so the hidden backs never share a plane either) and ends at its
    # layer; dirt, rust and tags are thin skins: dirt 0.907, rust 0.914, tags 0.921, the sill and the seams 0.928, the side strip and the
    # handle cups 0.935 (they never cross), rust holes 0.942, handles 0.96: 7 mm steps, clear of
    # the z-fight pass's 6 mm.
    for sx in (-1, 1):
        def side(base, d0, d1, y0, y1, z0_, z1_, mk):
            a, b = sx * d0, sx * d1
            slab(base, min(a, b), max(a, b), y0, y1, z0_, z1_, mk)
        side("Seam", 0.852, 0.928, 0.345, 0.8, -0.02, 0.0, "trim")
        side("Seam", 0.852, 0.928, 0.345, 0.8, -0.94, -0.92, "trim")
        if style != "pickup":
            side("Seam", 0.852, 0.928, 0.345, 0.8, 0.92, 0.94, "trim")
        for z in (-0.25, 0.7):
            if style == "pickup" and z > 0:
                continue
            side("HandleCup", 0.828, 0.935, 0.685, 0.755, z - 0.11, z + 0.11, "trim")
            side("Handle", 0.93, 0.96, 0.7, 0.74, z - 0.09, z + 0.09, "chrome")
        side("SideStrip", 0.84, 0.935, 0.55, 0.59, -0.92, 0.92, "chrome")
        side("Sill", 0.86, 0.928, 0.28, 0.34, -(WZ - AR), WZ - AR, "trim")
        tube("FuelCap", (sx * 0.89, 0.66, 1.98), (sx * 0.912, 0.66, 1.98), 0.06, "trim", 8) if sx < 0 else None
    # ---- the cabin: a real glasshouse. Corner and door pillars carry the roof, the panes sit
    # between them (build() lays them), and the seats, dash and wheel are inside.
    lo, hi = 0.82, 0.7
    hull("Headliner", [(x, y, z) for x in (-hi, hi) for y in (1.38, 1.43) for z in (t0, t1)], paint, collide=False)
    hull("Roof", [(x, 1.42, z) for x in (-0.66, 0.66) for z in (t0 + 0.04, t1 - 0.04)] +
         [(x, 1.47, z) for x in (-0.6, 0.6) for z in (t0 + 0.1, t1 - 0.1)], paint, collide=False)
    mids = [] if style == "pickup" else ([0.05] if style == "sedan" else [0.05, 1.05])
    out = {}
    ctr = (0.0, 1.1, (z0 + z1) / 2)
    for sx in (-1, 1):
        _post(sx, lo, hi, z0, t0, 0.09)
        _post(sx, lo, hi, z1 - 0.09, t1 - 0.09, 0.09)
        edges = [(z0 + 0.08, t0 + 0.08)]
        for zb in mids:
            _post(sx, lo, hi, zb - 0.045, zb - 0.045, 0.09, wx=0.05)
            edges += [(zb - 0.035, zb - 0.035), (zb + 0.035, zb + 0.035)]
        edges.append((z1 - 0.08, t1 - 0.08))
        for k in range(0, len(edges), 2):
            (a0, b0), (a1, b1) = edges[k], edges[k + 1]
            out["Side%d_%d" % (sx, k // 2)] = ([(sx * lo, 0.86, a0), (sx * lo, 0.86, a1), (sx * hi, 1.4, b1), (sx * hi, 1.4, b0)], ctr)
        # the drip rail along the roof's edge, the belt molding under the glass
        tube("DripRail", (sx * (hi + 0.012), 1.405, t0 + 0.02), (sx * (hi + 0.012), 1.405, t1 - 0.02), 0.014, "chrome", 5)
        slab("Belt", min(sx * 0.8, sx * 0.845), max(sx * 0.8, sx * 0.845), 0.852, 0.878, z0 + 0.02, z1 - 0.02, "chrome")
    out["Windscreen"] = ([(-lo + 0.055, 0.86, z0), (lo - 0.055, 0.86, z0), (hi - 0.055, 1.4, t0), (-hi + 0.055, 1.4, t0)], ctr)
    out["RearWindow"] = ([(-lo + 0.055, 0.86, z1), (lo - 0.055, 0.86, z1), (hi - 0.055, 1.4, t1), (-hi + 0.055, 1.4, t1)], ctr)
    # dash, instrument hood, steering column and wheel (left-hand drive), rear-view mirror
    hull("Dash", [(x, 0.85, z) for x in (-0.76, 0.76) for z in (z0 + 0.04, z0 + 0.44)] + [(x, 1.0, z) for x in (-0.73, 0.73) for z in (z0 + 0.2, z0 + 0.44)], "trim", collide=False)
    hull("Binnacle", [(x, y, z) for x in (-0.56, -0.2) for (y, z) in ((0.99, z0 + 0.24), (0.99, z0 + 0.44), (1.05, z0 + 0.3), (1.05, z0 + 0.44))], "trim", collide=False)
    slab("GloveBox", 0.18, 0.6, 0.89, 0.97, z0 + 0.43, z0 + 0.448, "seat")
    c0, c1 = Vector((-0.38, 0.97, z0 + 0.42)), Vector((-0.38, 1.07, z0 + 0.6))
    tube("SteerColumn", tuple(c0), tuple(c1), 0.022, "trim", 6)
    ax = (c1 - c0).normalized()
    u, v = Vector((1, 0, 0)), ax.cross(Vector((1, 0, 0))).normalized()
    ring = [c1 + (u * math.cos(2 * math.pi * k / 10) + v * math.sin(2 * math.pi * k / 10)) * 0.15 for k in range(10)]
    for k in range(10):
        tube("SteerWheel", tuple(ring[k]), tuple(ring[(k + 1) % 10]), 0.014, "trim", 5)
    for k in (0, 5):
        tube("SteerSpoke", tuple(c1), tuple(ring[k]), 0.011, "chrome", 4)
    tube("SteerHub", tuple(c1 - ax * 0.01), tuple(c1 + ax * 0.02), 0.04, "trim", 8)
    slab("RearView", -0.1, 0.1, 1.27, 1.33, t0 - 0.05, t0 - 0.03, "trim")
    tube("RearViewStalk", (0.0, 1.32, t0 - 0.04), (0.0, 1.39, t0 + 0.03), 0.01, "trim", 4)
    # seats: two in front with headrests, a bench behind (sedan, wagon)
    zs = -0.2 if style == "pickup" else 0.0
    for sx in (-0.38, 0.38):
        slab("SeatCushion", sx - 0.25, sx + 0.25, 0.85, 0.97, zs - 0.27, zs + 0.24, "seat")
        hull("SeatBack", [(x, 0.95, z) for x in (sx - 0.23, sx + 0.23) for z in (zs + 0.16, zs + 0.28)]
             + [(x, 1.24, z) for x in (sx - 0.21, sx + 0.21) for z in (zs + 0.27, zs + 0.36)], "seat", collide=False)
        for hx in (sx - 0.07, sx + 0.07):
            tube("HeadrestStem", (hx, 1.23, zs + 0.31), (hx, 1.28, zs + 0.325), 0.008, "chrome", 4)
        hull("Headrest", [(x, y, z) for x in (sx - 0.12, sx + 0.12) for (y, z) in ((1.27, zs + 0.29), (1.27, zs + 0.36), (1.355, zs + 0.31), (1.355, zs + 0.37))], "seat", collide=False)
    slab("Console", -0.07, 0.07, 0.85, 0.95, z0 + 0.44, zs + 0.2, "trim")
    tube("Shifter", (0.0, 0.94, zs - 0.12), (0.02, 1.06, zs - 0.16), 0.012, "chrome", 5)
    ball("ShifterKnob", (0.02, 1.075, zs - 0.165), 0.025, "trim", 3, 6)
    if style != "pickup":
        slab("BenchCushion", -0.66, 0.66, 0.85, 0.96, 0.52, 0.98, "seat")
        hull("BenchBack", [(x, 0.94, z) for x in (-0.66, 0.66) for z in (0.9, 1.02)] + [(x, 1.16, z) for x in (-0.62, 0.62) for z in (0.96, 1.05)], "seat", collide=False)
        if style == "sedan":
            slab("ParcelShelf", -0.7, 0.7, 0.85, 0.875, 1.0, z1 - 0.02, "trim")
    # Nose: grille, headlights, indicators, bumper, plate; tail: lights, bumper, plate, exhaust.
    slab("Grille", -0.46, 0.46, 0.46, 0.7, -2.2, -2.15, "trim")
    slab("GrilleFrame", -0.5, 0.5, 0.44, 0.72, -2.19, -2.15, "chrome")
    for k in range(5):
        slab("GrilleBar", -0.44, 0.44, 0.48 + k * 0.045, 0.495 + k * 0.045, -2.215, -2.2, "chrome")
    slab("Badge", -0.05, 0.05, 0.73, 0.77, -2.185, -2.15, "chrome")
    for sx in (-1, 1):
        tube("HeadRim", (sx * 0.64, 0.6, -2.16), (sx * 0.64, 0.6, -2.2), 0.12, "chrome", 12)
        tube("Headlight", (sx * 0.64, 0.6, -2.2), (sx * 0.64, 0.6, -2.215), 0.095, "dark" if wreck and sx > 0 else "head", 12)
        slab("Indicator", sx * 0.64 - 0.08, sx * 0.64 + 0.08, 0.42, 0.47, -2.19, -2.15, "hazard" if wreck else "orange")
        slab("TailBezel", sx * 0.62 - 0.19, sx * 0.62 + 0.19, 0.48, 0.76, 2.15, 2.185, "chrome")
        slab("Taillight", sx * 0.62 - 0.17, sx * 0.62 + 0.17, 0.56, 0.74, 2.16, 2.2, "tail")
        slab("TailIndicator", sx * 0.62 - 0.17, sx * 0.62 + 0.17, 0.5, 0.56, 2.16, 2.2, "hazard" if wreck else "orange")
        slab("MudFlap", sx * 0.8 - 0.14, sx * 0.8 + 0.14, 0.08, 0.32, WZ + AR + 0.02, WZ + AR + 0.035, "rubber")
        # Mirrors on little arms by the windscreen's foot.
        tube("MirrorArm", (sx * 0.8, 0.9, z0 + 0.15), (sx * 0.96, 0.95, z0 + 0.15), 0.015, "trim", 5)
        obox("Mirror", (sx * 1.0, 0.97, z0 + 0.15), (0.05, 0.06, 0.035), "trim", yaw=sx * 10)
        obox("MirrorGlass", (sx * 1.0, 0.97, z0 + 0.19), (0.04, 0.05, 0.004), "chrome", yaw=sx * 10, pivot=(sx * 1.0, 0.97, z0 + 0.15))
    slab("TrunkLock", -0.03, 0.03, 0.66, 0.7, 2.165, 2.185, "chrome")
    # underneath: the rear axle's differential, the prop shaft, the muffler on the exhaust
    ball("Diff", (0.0, WY, WZ), 0.13, "trim", 4, 8)
    tube("RearAxle", (-0.6, WY, WZ), (0.6, WY, WZ), 0.04, "trim", 6)
    tube("PropShaft", (0.0, WY, WZ), (0.0, 0.31, -0.4), 0.03, "trim", 6)
    tube("Muffler", (-0.5, 0.26, 0.9), (-0.5, 0.26, 1.5), 0.075, "rust_dk", 8)
    tube("ExhaustPipe", (-0.5, 0.26, 0.2), (-0.5, 0.26, 1.95), 0.03, "rust_dk", 6)
    return out


def bumper(z, mk="chrome", droop=0.0):
    """A wrap-round chrome bumper: a bar with its ends swept back to the body, a rubber strip
    along its face, two over-riders and the brackets that carry it."""
    s = -1 if z < 0 else 1
    def dr(x):
        return droop if x > 0 else 0.0
    pts = [(x, y - dr(x), z + dz) for x in (-0.86, 0.86) for y in (0.3, 0.46) for dz in (-0.07, 0.07)]
    pts += [(x, y - dr(x), z - s * dz) for x in (-0.96, 0.96) for y in (0.32, 0.44) for dz in (0.02, 0.2)]
    ob = _hull("Bumper", pts, mk, False)
    _hull("BumperStrip", [(x, y - dr(x) * abs(x) / 0.8, z + s * dz) for x in (-0.8, 0.8) for y in (0.36, 0.4) for dz in (0.06, 0.085)], "rubber", False)
    for x in (-0.42, 0.42):
        _hull("OverRider", [(x + dx, y - dr(x) * 0.5, z + s * dz) for dx in (-0.035, 0.035) for (y, dz) in ((0.28, 0.05), (0.5, 0.05), (0.3, 0.11), (0.47, 0.11))], mk, False)
        slab("BumperBracket", x - 0.03, x + 0.03, 0.34, 0.4, min(z - s * 0.2, z - s * 0.05), max(z - s * 0.2, z - s * 0.05), "trim")
    return ob


def plate(z, s):
    slab("Plate", -0.2, 0.2, 0.32, 0.43, z + s * 0.07, z + s * 0.08, "plate")
    for k in range(4):
        slab("PlateText", -0.15 + k * 0.08, -0.1 + k * 0.08, 0.35, 0.4, z + s * 0.08, z + s * 0.086, "trim")


def dirt(seed, n=8, wreck=False):
    r = random.Random(seed)
    for k in range(n):
        sx = r.choice((-1, 1))
        z = r.uniform(-2.0, 2.0)
        if abs(abs(z) - WZ) < 0.5:
            continue
        mk = "rust" if wreck and k % 2 else "dirt"
        d = 0.909 if mk == "rust" else 0.902  # one depth per material (overlapping pieces)
        y0 = r.uniform(0.32, 0.4)
        za, zb = z - r.uniform(0.1, 0.3), z + r.uniform(0.1, 0.3)
        for wz in (-WZ, WZ):   # stop short of the wheel arches' lips
            if za < wz:
                zb = min(zb, wz - AR - 0.06)
            else:
                za = max(za, wz + AR + 0.06)
        slab("Dirt", min(sx * d, sx * (d + 0.005)), max(sx * d, sx * (d + 0.005)), y0, y0 + r.uniform(0.08, 0.2 if not wreck else 0.35), za, zb, mk)


def build(name):
    start((0.0, 0.0, 0.0))
    style = {"car_a": "sedan", "car_b": "wagon", "car_c": "pickup", "car_wreck": "sedan"}[name]
    paint = {"car_a": "car_red", "car_b": "car_blue", "car_c": "car_yellow", "car_wreck": "wreck_paint"}[name]
    wreck = name == "car_wreck"
    seed = sum(map(ord, name))
    # The proven collision box (its roof raised to the cabin's below).
    ob = box("Hull", -0.95, 0.95, 0.25, 1.25, -2.2, 2.2, "trim")
    ob.name = "Hull-convcolonly"
    ob.data.materials.clear()
    panes = body(paint, style, seed, wreck)
    # The box stops at 1.25, under the cabin's roof (1.42..1.47): you stood 22 cm deep in a roof
    # that reads as solid (Q1 solid_look). The one convex body now takes the roof's top too: the
    # box's corners plus the Roof piece's vertices (same footprint, no new bodies).
    roof = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] == "Roof"]
    pts = [(x, y, z) for x in (-0.95, 0.95) for y in (0.25, 1.25) for z in (-2.2, 2.2)]
    for o in roof:
        pts += [(w.x, w.z, -w.y) for w in (o.matrix_world @ v.co for v in o.data.vertices)]
    bpy.data.objects.remove(ob)
    ob = hull("Hull", pts, "trim", collide=False)
    ob.name = "Hull-convcolonly"
    ob.data.materials.clear()
    bumper(-2.2)
    bumper(2.2, droop=0.22 if wreck else 0.0)
    plate(-2.2, -1)
    if not wreck:
        plate(2.2, 1)
    tube("Exhaust", (-0.5, 0.26, 1.9), (-0.5, 0.26, 2.26), 0.035, "steel_dk", 8)
    tube("Antenna", (0.62, 0.84, 1.85 if style != "pickup" else 0.0), (0.66, 1.5, 1.95 if style != "pickup" else 0.1), 0.006, "trim", 4)
    # Wipers on the windscreen's foot.
    for sx in (-0.3, 0.25):
        obox("Wiper", (sx, 0.87, -0.86), (0.25, 0.01, 0.012), "trim", roll=8, pitch=-48)
    for sx in (-1, 1):
        for sz in (-1, 1):
            flat = wreck and (sx, sz) in ((1, -1), (-1, -1))
            gone = wreck and (sx, sz) == (1, 1)
            wheel(sx * WX, sz * WZ, flat=flat, gone=gone)
    if style == "wagon":
        for sx in (-0.55, 0.55):
            tube("RoofRail", (sx, 1.5, -0.1), (sx, 1.5, 1.75), 0.022, "chrome", 6)
            for z in (-0.05, 1.7):
                slab("RailFoot", sx - 0.03, sx + 0.03, 1.44, 1.5, z - 0.04, z + 0.04, "trim")
        for z in (0.35, 1.25):
            tube("RoofBar", (-0.6, 1.53, z), (0.6, 1.53, z), 0.018, "trim", 5)
        # A suitcase strapped on the rack, resting on the front bar (Q1 grounding: it spanned the
        # gap between the bars, on nothing).
        slab("Suitcase", -0.3, 0.25, 1.548, 1.768, 0.3, 0.85, "seat")
        tube("Strap", (-0.35, 1.778, 0.58), (0.3, 1.778, 0.58), 0.012, "rubber", 4)
    if style == "pickup":
        # The bed: low walls round an open box, a tailgate, a spare tire and a tarp-wrapped load.
        slab("BedFloor", -0.82, 0.82, 0.84, 0.86, 0.4, 2.12, "trim")
        for sx in (-1, 1):
            slab("BedWall", sx * 0.9 - 0.04, sx * 0.9 + 0.04, 0.84, 1.12, 0.4, 2.12, paint)
            slab("BedRail", sx * 0.9 - 0.05, sx * 0.9 + 0.05, 1.12, 1.15, 0.38, 2.14, "chrome")
        slab("BedFront", -0.86, 0.86, 0.84, 1.12, 0.38, 0.44, paint)
        slab("Tailgate", -0.86, 0.86, 0.84, 1.12, 2.08, 2.15, paint)
        tube("Spare", (0.0, 0.88, 1.6), (0.0, 1.06, 1.6), 0.32, "rubber", 12)
        obox("Load", (-0.35, 1.0, 1.0), (0.3, 0.14, 0.35), "tarp_blue" if "tarp_blue" in COLORS else "blue", yaw=8)
    if wreck:
        r = random.Random(seed)
        # The hood popped and bent up at the front, the engine bay dark under it.
        slab("EngineBay", -0.6, 0.6, 0.85, 0.872, -2.05, -1.45, "dark")
        for (x0, x1, z0_, z1_, mk) in ((-0.3, 0.3, -1.95, -1.55, "rust_dk"), (-0.5, -0.36, -1.9, -1.6, "trim"), (0.36, 0.52, -1.75, -1.5, "trim")):
            slab("EnginePart", x0, x1, 0.86, 0.93 if mk == "rust_dk" else 0.9, z0_, z1_, mk)
        tube("AirCleaner", (0.0, 0.92, -1.75), (0.0, 0.97, -1.75), 0.16, "chrome", 12)
        obox("Hood", (0.0, 0.98, -1.75), (0.66, 0.02, 0.36), paint, pitch=-22, pivot=(0.0, 0.86, -1.4))
        obox("HoodRust", (0.18, 1.001, -1.8), (0.25, 0.006, 0.18), "rust", pitch=-22, pivot=(0.0, 0.862, -1.4))
        # The trunk lid sprung, rust holes in the sills and doors, a tag on the side.
        obox("TrunkLid", (0.0, 0.9, 1.85), (0.64, 0.02, 0.3), paint, pitch=10, pivot=(0.0, 0.86, 1.56))
        dirt(seed, n=14, wreck=True)
        # Rust eating through the roof and the trunk, bird mess on the roof.
        slab("RoofRust", -0.45, 0.2, 1.47, 1.476, 0.0, 0.5, "rust")
        slab("RoofRust", 0.1, 0.4, 1.47, 1.476, -0.15, 0.1, "rust_dk")
        for k in range(5):
            slab("Dropping", -0.3 + 0.13 * k - 0.03, -0.3 + 0.13 * k + 0.03, 1.47, 1.474, 0.6 - 0.1 * k, 0.65 - 0.1 * k, "dropping")
        for k in range(4):
            sx, z = r.choice((-1, 1)), r.uniform(-0.8, 0.8)
            slab("RustHole", min(sx * 0.816, sx * 0.942), max(sx * 0.816, sx * 0.942), 0.36, 0.46, z - 0.08, z + 0.1, "dark")
        for k in range(4):
            slab("Tag", -0.921, -0.916, 0.45 + k * 0.08, 0.5 + k * 0.08, -0.6 + 0.1 * k, 0.1 + 0.12 * k, "tag_pink")
        # The door on the driver's side ajar a hand's width (inside the old collision).
        obox("DoorAjar", (-0.93, 0.56, -0.47), (0.02, 0.26, 0.42), paint, yaw=-6, pivot=(-0.9, 0.56, -0.92))
        # Weeds through the floor pan and round the wheels, broken glass under the side windows.
        for k in range(6):
            tuft("Weeds", (r.uniform(-0.75, 0.75), 0.0, r.uniform(-2.0, 2.0)), r.uniform(0.2, 0.45), seed + k)
        for k in range(14):
            # 1.7..2.1 cm up: clear of the lot's asphalt top (1.1 cm) by more than the zf plane.
            obox("Glass", (r.choice((-1, 1)) * r.uniform(0.4, 0.88), 0.019, r.uniform(-1.0, 1.0)), (0.03, 0.002, 0.02), "glass",
                 yaw=r.uniform(0, 180))
        # Panes: the windscreen crazed (kept, with cracks), the side windows smashed out (teeth).
        for nm, (q, ctr) in panes.items():
            if nm.startswith("Side"):   # smashed out: teeth of glass along the sill, the cab open behind
                for k in range(3):
                    p0 = Vector(q[0]).lerp(Vector(q[1]), 0.15 + 0.3 * k)
                    p1 = p0 + (Vector(q[3]) - Vector(q[0])) * r.uniform(0.15, 0.3)
                    obox("Shard", tuple(p0.lerp(p1, 0.5)), (0.006, (p1 - p0).length / 2, 0.05), "glass")
                continue
            pane(nm, q, 0.0, -0.022, 0.01, "glass", ctr)
            if nm == "Windscreen":
                m = sum((Vector(p) for p in q), Vector()) / 4 + Vector((0.2, -0.05, 0.0))
                for k in range(7):
                    t = 2 * math.pi * k / 7
                    d = Vector((math.cos(t) * 0.25, math.sin(t) * 0.15, -math.sin(t) * 0.15 * 0.55))
                    tube("Crack", tuple(m + Vector((0, 0.01, -0.015))), tuple(m + d + Vector((0, 0.01, -0.015))), 0.005, "white", 3)
    else:
        dirt(seed, n=6)
        for nm, (q, ctr) in panes.items():
            pane(nm, q, 0.0, -0.022, 0.01, "glass", ctr)
    return finish_car(name)


# flatten_colors (use_kit.py): a car drew 12 to 19 materials; now vcol_flat (swapped at import by
# street_post_import.gd for res://assets/materials/buildings/vcol_flat.tres) plus its emissives.
def finish_car(name):
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]
    for o in vis:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
    zf_delete_ground_faces(vis)
    pushed = zf_resolve(vis, passes=20, split_materials=True, joined=True)
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]
    smooth_pieces(vis)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=vis[0],
                                   selected_editable_objects=vis, selected_objects=vis):
        bpy.ops.object.join()
    o = vis[0]
    o.name = o.data.name = "SM_" + name
    flatten_colors(o)
    col = bpy.data.objects["Hull-convcolonly"]
    col.display_type = "WIRE"
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    blend = ROOT + "assets/source/street/%s.blend" % name
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    import logging
    logging.disable(logging.WARNING)
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/street/%s.glb" % name, export_format="GLB",
                                  use_selection=False, export_yup=True, export_apply=True, export_extras=True,
                                  export_image_format="NONE", export_vertex_color="ACTIVE")
    check_glb(ROOT + "assets/models/street/%s.glb" % name)
    print("%s: %d tris, %d materials, %d z-fight pushes" % (name, tris, len(o.data.materials), pushed))
    return tris


def build_all():
    return {n: build(n) for n in ("car_a", "car_b", "car_c", "car_wreck")}
