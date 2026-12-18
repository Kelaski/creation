# car_a: the red sedan, a big square 1980s four-door gone chalky in the sun. Own face: an egg-crate
# grille between paired square lamps, wrapped turn lamps, a chrome bumper with rubber strips.
# One rear window is smashed (you see the bench inside), a wheel cover is missing, a tire is down.
COLORS.update(roles({"a_paint": "red", "a_fade": "brick_dk", "a_fade2": "brick", "a_inner": "maroon", "a_seat": "maroon",
                     "a_molding": "gunmetal"}))

A = Car(
    top=[(-2.1, 0.865), (-0.86, 0.965), (-0.2, 1.44), (0.1, 1.468), (0.72, 1.45), (1.16, 1.0), (2.1, 0.955)],
    belt=[(-2.1, 0.825), (-0.8, 0.9), (1.15, 0.925), (2.1, 0.91)],
    hw=[(-2.1, 0.875), (-1.5, 0.905), (0.0, 0.915), (1.5, 0.905), (2.1, 0.875)],
    sill=[(-2.1, 0.33), (-1.85, 0.29), (1.8, 0.29), (2.1, 0.36)],
    crown=0.03, tum=0.27, rc=0.07, tuck=0.045, yw=0.64, flare=0.014,
    ripples=[(0.735, 0.007, 0.03)], front=(0.07, 0.05), rear=(0.05, -0.06))

A_WFRONT = [(-0.585, 0.985), (-0.155, 1.33), (0.17, 1.34), (0.17, 0.985)]
A_WREAR = [(0.31, 0.985), (0.31, 1.34), (0.625, 1.33), (0.84, 0.985)]
A_DOORS = [(-0.78, 0.345), (-0.78, 0.88), (-0.2, 1.375), (0.675, 1.375), (0.975, 0.93), (0.955, 0.62), (0.845, 0.345)]
A_GRILLE = rrect(-0.36, 0.36, 0.555, 0.775, 0.02)
A_LAMPS = {s: rrect(min(s * 0.43, s * 0.8), max(s * 0.43, s * 0.8), 0.575, 0.765, 0.025) for s in (-1, 1)}


def car_a():
    c = A
    side = lambda q, n: abs(n.x) > 0.35
    ws = [(-0.72, -0.78), (0.72, -0.78), (0.585, -0.255), (-0.585, -0.255)]   # windshield in (x, z)
    bl = [(-0.605, 0.785), (0.605, 0.785), (0.725, 1.105), (-0.725, 1.105)]
    glass = {
        "Windshield": lambda p: sd_poly(p.x, p.z, ws, 0.04) if p.y > 0.6 else 1.0,
        "Backlight": lambda p: sd_poly(p.x, p.z, bl, 0.04) if p.y > 0.6 else 1.0,
        "WinFR": lambda p: sd_poly(p.z, p.y, A_WFRONT, 0.038) if p.x > 0.4 else 1.0,
        "WinFL": lambda p: sd_poly(p.z, p.y, A_WFRONT, 0.038) if p.x < -0.4 else 1.0,
        "WinRR": lambda p: sd_poly(p.z, p.y, A_WREAR, 0.038) if p.x > 0.4 else 1.0,
        "WinRL": lambda p: sd_poly(p.z, p.y, A_WREAR, 0.038) if p.x < -0.4 else 1.0,
    }
    hood = [(-0.765, -2.2), (0.765, -2.2), (0.775, -0.885), (-0.775, -0.885)]
    trunk = [(-0.75, 1.235), (0.75, 1.235), (0.74, 2.3), (-0.74, 2.3)]
    gaps = [(lambda p: sd_poly(p.z, p.y, A_DOORS, 0.015), side),
            (lambda p: p.z - 0.24, lambda q, n: abs(n.x) > 0.35 and 0.335 < q.y < 1.38 and 0.1 < q.z < 0.38),
            (lambda p: sd_poly(p.x, p.z, hood, 0.02), lambda q, n: n.y > 0.45 and q.z < -0.7 and q.y < 1.02),
            (lambda p: sd_poly(p.x, p.z, trunk, 0.02), lambda q, n: n.y > 0.45 and q.z > 1.14 and q.y < 1.05)]
    tail = [rrect(min(s * 0.42, s * 0.83), max(s * 0.42, s * 0.83), 0.62, 0.8, 0.02) for s in (-1, 1)]
    dents = [((0.9, 0.66, 1.75), 0.28, 0.03), ((-0.9, 0.6, -0.3), 0.3, 0.022), ((0.25, 0.93, -1.55), 0.35, 0.014)]
    body, panes, backs = car_skin(c, front=[A_GRILLE, A_LAMPS[-1], A_LAMPS[1]], rear=tail, glass=glass, gaps=gaps, dents=dents, paint="a_paint", inner="a_inner")
    panel_backs(backs, c.warp)
    drips = [("r", -0.45, 0.955, 0.3, 0.02), ("r", 0.5, 0.955, 0.42, 0.026), ("l", 0.35, 0.955, 0.34, 0.022), ("l", -0.55, 0.955, 0.2, 0.018),
             ("r", -1.75, 0.72, 0.26, 0.02), ("b", -0.62, 0.62, 0.2, 0.018), ("f", 0.6, 0.57, 0.16, 0.018)]
    wear(body, "a_paint", fade=("a_fade", "a_fade2"), seed=3, sill=0.345, lips=[(-AXZ, 1.0), (AXZ, 1.25)], drips=drips, peel=0.5, c=c)
    # glass: the right rear window is smashed
    for name, bm in panes.items():
        trim_loop("GlassTrim", bm, 0.0085, "chrome" if name in ("Windshield", "Backlight") else "gasket")
        if name == "WinRR":
            bm.free()
            continue
        o = pane_obj(name, bm, "glass")
        glass_paint(o, seed=len(name), y0=0.965, slope=0.8, off=0.25 if name == "WinRL" else -0.1 if name == "Backlight" else 0.15)
    px = lambda z, y, w: (c.cabin(y, z) - w, y, z)
    for (a, b, h) in ((0.29, 0.46, 0.12), (0.4, 0.58, 0.05), (0.56, 0.86, 0.15)):   # teeth left in the frame
        slab("Shard", [(a, 0.96), (b, 0.96), (b - 0.02, 0.98 + h * 0.3), (a + (b - a) * 0.4, 0.97 + h)], lambda u, v, w: px(u, v, w), 0.006, 0.011, "glass")
    car_a_face(c)
    car_a_tail(c)
    # side trim: a rubber strip in chrome, handles, mirrors
    for s in (-1, 1):
        for (z0, z1) in ((-0.765, 0.225), (0.255, 0.93), (-1.97, -1.87), (1.87, 1.97)):
            zs = [z0 + (z1 - z0) * k / 10 for k in range(11)]
            wrap_side("Molding", c, s, zs, 0.585, [(-0.006, -0.02), (0.008, -0.02), (0.012, -0.012), (0.012, 0.012), (0.008, 0.02), (-0.006, 0.02)], "a_molding")
        for z in (0.08, 0.7):
            x = c.side(0.83, z)
            rb("HandlePocket", *sorted((s * (x - 0.02), s * (x + 0.004))), 0.805, 0.855, z - 0.075, z + 0.075, 0.01, "trim")
            rb("Handle", *sorted((s * (x - 0.002), s * (x + 0.018))), 0.825, 0.848, z - 0.065, z + 0.065, 0.008, "chrome")
        if s < 0:
            x = c.cabin(0.985, -0.66)
            rb("MirrorFoot", *sorted((s * (x - 0.012), s * (x + 0.012))), 0.955, 1.0, -0.69, -0.63, 0.01, "chrome")
            sweep_tube("MirrorArm", [(s * (x - 0.005), 0.978, -0.66), (s * (x + 0.035), 0.99, -0.63), (s * (x + 0.07), 1.01, -0.6)], 0.011, "chrome", 8)
            at((s * (x + 0.09), 1.025, -0.6), yaw=-s * 8)
            rb("Mirror", -0.085, 0.085, -0.05, 0.06, -0.04, 0.03, 0.03, "chrome")
            rb("MirrorGlass", -0.07, 0.07, -0.037, 0.047, 0.018, 0.0375, 0.005, "glass")
            at()
    x = c.cabin(0.985, -0.66)   # the other mirror snapped off at its foot: a stub on its plate
    rb("MirrorFoot", x - 0.012, x + 0.012, 0.955, 1.0, -0.69, -0.63, 0.01, "chrome")
    sweep_tube("MirrorStub", [(x - 0.005, 0.978, -0.66), (x + 0.03, 0.981, -0.665)], 0.011, "rust", 8, r1=0.007)
    for x0 in (-0.5, 0.12):   # wipers at rest on the windshield's foot
        pts = [(x0 + 0.46 * k / 6, 0.985 + 0.03 * k / 6, -0.835 + 0.028 * k / 6) for k in range(7)]
        sweep_tube("Wiper", pts, 0.007, "frame", 6)
        revolve("WiperPivot", [(-0.02, 0.016), (0.012, 0.016), (0.018, 0.0)], (x0, 0.975, -0.845), "y", "frame", 10)
    # wheels: wire covers, one gone (slotted steel under it), that tire flat
    car_wheel(0.885, -AXZ, 1, style="wire", white="a_white")
    car_wheel(0.885, -AXZ, -1, style="wire", white="a_white", yaw=0)
    car_wheel(0.885, AXZ, -1, style="wire", white="a_white")
    car_wheel(0.885, AXZ, 1, style="bare", flat=0.05, white="a_white")
    for s in (-1, 1):
        for zc in (-AXZ, AXZ):
            arch_liner(c, zc, s)
    floor_pan(c)
    # inside, seen through the smashed window
    rb("Floor", -0.82, 0.82, 0.33, 0.36, -0.75, 1.0, 0.01, "trim")
    for (x0, x1) in ((-0.76, -0.03), (0.03, 0.76)):
        bench(x0, x1, 0.33, -0.42, "a_seat", back=0.6)
    bench(-0.76, 0.76, 0.33, 0.28, "a_seat", back=0.5, torn=True)
    rb("Dash", -0.865, 0.865, 0.66, 0.9, -0.84, -0.6, 0.05, "trim")
    steering(-0.38, 0.9, -0.5, r=0.15)
    sweep_tube("Exhaust", [(-0.5, 0.25, 0.9), (-0.5, 0.25, 1.9), (-0.52, 0.24, 2.14)], 0.026, "rust", 12)
    tb("Antenna", (0.7, 0.9, -0.98), (0.72, 1.36, -0.9), 0.004, "steel", 6)
    revolve("AntennaBase", [(-0.02, 0.016), (0.01, 0.014), (0.02, 0.006), (0.022, 0.0)], (0.7, 0.9, -0.98), "y", "chrome", 10)
    hull_contract()


def car_a_face(c):
    W_ = lambda x, y, d: tuple(c.warp((x, y, c.z0 + d)))   # d: depth behind the nose's face
    place = lambda u, v, w: W_(u, v, w)
    # grille: a dark box with an egg-crate of chrome bars, its frame bedded in the opening
    slab("GrilleBox", offset2d(A_GRILLE, -0.012), place, 0.062, 0.1, "liner")
    frame_ring("GrilleFrame", A_GRILLE, place, -0.012, 0.05, 0.016, "chrome", grip=0.006)
    for k in range(1, 14):
        x = -0.36 + 0.72 * k / 14
        rb("GrilleV", x - 0.0045, x + 0.0045, 0.56, 0.77, c.z0 + 0.012 + 0.07 * (x / 0.9) ** 2, c.z0 + 0.075, 0.003, "chrome")
    for k in range(1, 5):
        y = 0.555 + 0.22 * k / 5
        wrap_bar("GrilleH", [(-0.352 + 0.704 * k2 / 10, 0.0) for k2 in range(11)], [(-0.016, y - 0.004), (-0.016, y + 0.004), (-0.06, y + 0.004), (-0.06, y - 0.004)], "chrome",
                 place=lambda p: c.warp((p.x, p.y, c.z0 - p.z * 1.0)) if False else c.warp((p.x, p.y, c.z0 + abs(p.z))))
    rb("GrilleBadge", -0.035, 0.035, 0.775, 0.82, c.z0 - 0.02, c.z0 + 0.02, 0.01, "chrome")
    # lamps: a paired square unit each side in its bezel, the turn lamp wrapping outwards
    for s in (-1, 1):
        hole = A_LAMPS[s]
        frame_ring("LampBezel", hole, place, -0.01, 0.05, 0.012, "chrome", grip=0.006)
        slab("LampBucket", offset2d(hole, -0.012), place, 0.072, 0.12, "liner")
        for k, (x0, x1) in enumerate(((0.445, 0.605), (0.62, 0.785))):
            a, b = sorted((s * x0, s * x1))
            if s > 0 and k == 1:   # smashed: the empty reflector shows
                frame_ring("LampRing", rrect(a, b, 0.59, 0.75, 0.02), place, 0.012, 0.083, 0.014, "chrome", grip=0.0)
                slab("LampBowl", rrect(a + 0.01, b - 0.01, 0.6, 0.74, 0.02), place, 0.05, 0.066, "steel")
                revolve("Bulb", [(-0.03, 0.0), (-0.028, 0.01), (-0.012, 0.014), (0.0, 0.01)], W_((a + b) / 2, 0.67, 0.05), "z", "lens_clear", 10)
                slab("LampShard", [(a + 0.012, 0.6), (a + 0.07, 0.6), (a + 0.03, 0.64), (a + 0.012, 0.67)], place, 0.022, 0.026, "lens_clear")
                continue
            frame_ring("LampRing", rrect(a, b, 0.59, 0.75, 0.02), place, 0.012, 0.083, 0.01, "chrome", grip=0.0)
            slab("Lens", rrect(a + 0.006, b - 0.006, 0.596, 0.744, 0.018), place, 0.02, 0.06, "lens_clear")
            for j in range(1, 6):   # the lens's flutes
                x = a + (b - a) * j / 6
                slab("LensRib", rrect(x - 0.003, x + 0.003, 0.606, 0.734, 0.002, n=1), place, 0.0125, 0.024, "reflector")
        # the turn lamp round the corner, in its own chrome surround
        sp = side_place(c, s)
        tl = rrect(c.z0 + 0.1, c.z0 + 0.27, 0.6, 0.745, 0.02)
        frame_ring("TurnTrim", offset2d(tl, -0.012), sp, -0.0075, 0.018, 0.012, "chrome", grip=0.0)
        slab("TurnLens", tl, sp, -0.0085, 0.0125, "lens_amber")
        for j in range(1, 5):
            v = 0.6 + 0.145 * j / 5
            slab("TurnRib", rrect(c.z0 + 0.115, c.z0 + 0.255, v - 0.003, v + 0.003, 0.002, n=1), sp, 0.0, 0.0195, "amber")


    bumper_a(c, -1)


BUMP_SEC = [(-0.05, 0.405), (0.03, 0.4), (0.052, 0.412), (0.06, 0.435), (0.06, 0.505), (0.052, 0.528), (0.03, 0.54), (-0.05, 0.536)]


def bumper_a(c, s, droop=0.0):
    """The big chrome bumper: a pressed bar wrapping the corners, a rubber strip along it, two
    guards, the plate, its irons under the body."""
    hx, z = 0.885, s * 2.135
    path = bar_path(hx, z, -s * 0.3, 0.1)[::-1]   # turned round, so that wrap_bar's "out" is out
    bow = lambda p: Vector((p[0], p[1], p[2] - s * 0.05 * (p[0] / 0.9) ** 2))
    o = wrap_bar("Bumper", path, BUMP_SEC if s < 0 else [(o_, y + 0.02) for (o_, y) in BUMP_SEC], "chrome", place=bow)
    rusty(o, "chrome", 20 + s, level=0.42, low=0.4, k=3.2)
    dy = 0.0 if s < 0 else 0.02
    wrap_bar("BumperStrip", path[1:-1], [(0.05, 0.448 + dy), (0.0735, 0.453 + dy), (0.0765, 0.47 + dy), (0.0735, 0.487 + dy), (0.05, 0.492 + dy)], "rubber", place=bow)
    for x in (-0.34, 0.34):
        zf = z + s * 0.06 - s * 0.05 * (x / 0.9) ** 2
        rb("BumperGuard", x - 0.035, x + 0.035, 0.385 + dy, 0.56 + dy, *sorted((zf - s * 0.03, zf + s * 0.028)), 0.022, "chrome")
        rb("BumperGuardPad", x - 0.02, x + 0.02, 0.41 + dy, 0.535 + dy, *sorted((zf + s * 0.02, zf + s * 0.036)), 0.008, "rubber")
        rb("BumperIron", x - 0.03, x + 0.03, 0.43 + dy, 0.5 + dy, *sorted((z - s * 0.28, z - s * 0.0)), 0.01, "frame")
    v0 = 0.43 if s < 0 else 0.63
    return bow


def car_a_tail(c):
    W_ = lambda u, v, w: tuple(c.warp((u, v, c.z1 - w)))
    for s in (-1, 1):
        a, b = sorted((s * 0.42, s * 0.83))
        hole = rrect(a, b, 0.62, 0.8, 0.02)
        frame_ring("TailBezel", hole, W_, -0.01, 0.06, 0.01, "chrome", grip=0.006)
        slab("TailBucket", offset2d(hole, -0.012), W_, 0.075, 0.12, "liner")
        xs = [0.432, 0.56, 0.69, 0.818]
        for k in range(3):   # two red chambers with the backup lamp between them
            u0, u1 = sorted((s * xs[k], s * xs[k + 1]))
            broken = s < 0 and k == 2
            if broken:
                slab("TailBowl", rrect(u0 + 0.003, u1 - 0.003, 0.634, 0.786, 0.01), W_, 0.05, 0.085, "steel")
                revolve("TailBulb", [(0.0, 0.01), (0.014, 0.014), (0.03, 0.01), (0.034, 0.0)], W_((u0 + u1) / 2, 0.71, 0.05), "z", "lens_clear", 10)
                slab("TailShard", [(u0 + 0.003, 0.634), (u1 - 0.003, 0.634), (u1 - 0.003, 0.65), (u0 + 0.06, 0.664), (u0 + 0.003, 0.70)], W_, 0.008, 0.014, "lens_red")
                continue
            slab("TailLens", rrect(u0 + 0.003, u1 - 0.003, 0.634, 0.786, 0.012), W_, 0.004, 0.085, "lens_clear" if k == 1 else "lens_red")
            for j in range(1, 5):
                v = 0.634 + 0.152 * j / 5
                slab("TailRib", rrect(u0 + 0.012, u1 - 0.012, v - 0.003, v + 0.003, 0.002, n=1), W_, -0.003, 0.0115, "chrome" if k == 1 else "red")
    plate("PlateRecess", rrect(-0.2, 0.2, 0.605, 0.785, 0.02), [], W_, 0.005, -0.0075, "a_molding")
    plate("Plate", rrect(-0.15, 0.15, 0.625, 0.765, 0.015), [], W_, -0.0035, -0.0145, "tag")
    text_mesh("PlateInk", "RED 084", 0.048, lambda u, v, w: W_(u, 0.69 + v, -0.0145 - w), 0.0065, "tag_ink")
    text_mesh("Badge", "Marmoset", 0.045, lambda u, v, w: W_(0.5 + u, 0.865 + v, -w), 0.006, "chrome")
    bumper_a(c, 1)


COLORS.update(roles({"a_white": "stone", "amber": "amber"}))
