# scrap_pile: three real car bodies built whole, then pressed flat. A blue wagon at the bottom, a
# red sedan on it, a teal coupe slid half off the top with its hood sprung; tires, an engine, a
# door, an oil drum full of pipes and loose parts round them. Same solid shapes as before.
STYLE["SHADE_MIN"] = 0.54   # its darkest teal is so dark that 8-bit rounding moves it off the palette
COLORS.update(roles({"s_blue": "navy", "s_blue2": "denim", "s_red": "maroon", "s_red2": "red_dk", "s_teal": "green_deep", "s_teal2": "patina",
                     "s_in": "wood_dk", "s_dark": "black", "s_steel": "steel_dk", "s_alu": "steel_lt", "s_iron": "gunmetal", "s_mark": "paper",
                     "s_foam": "cardboard", "s_seat": "wood_dk", "s_yel": "brass", "s_pipe": "gunmetal"}))

SA = Car(top=[(-2.1, 0.86), (-0.95, 0.95), (-0.35, 1.42), (0.0, 1.46), (1.7, 1.44), (1.95, 1.0), (2.1, 0.95)],
         belt=[(-2.1, 0.82), (-0.85, 0.9), (2.1, 0.93)], hw=[(-2.1, 0.86), (-1.5, 0.89), (1.5, 0.89), (2.1, 0.86)],
         sill=[(-2.1, 0.32), (-1.8, 0.29), (2.1, 0.32)], crown=0.025, tum=0.2, ripples=[(0.74, 0.008, 0.03), (0.5, 0.006, 0.02)])
SB = Car(top=[(-2.1, 0.84), (-0.8, 0.95), (-0.15, 1.42), (0.15, 1.45), (0.7, 1.43), (1.25, 1.0), (2.1, 0.93)],
         belt=[(-2.1, 0.8), (-0.8, 0.9), (1.2, 0.92), (2.1, 0.88)], hw=[(-2.1, 0.84), (-1.5, 0.89), (1.5, 0.89), (2.1, 0.83)],
         sill=[(-2.1, 0.32), (-1.8, 0.29), (2.1, 0.34)], crown=0.035, tum=0.26, rc=0.09, rs=0.06, ripples=[(0.7, 0.01, 0.05)])
SC = Car(top=[(-2.1, 0.8), (-0.6, 0.95), (0.1, 1.38), (0.4, 1.42), (0.75, 1.4), (1.75, 1.0), (2.1, 0.96)],
         belt=[(-2.1, 0.76), (-0.6, 0.9), (1.0, 0.95), (2.1, 0.92)], hw=[(-2.1, 0.82), (-1.4, 0.88), (1.4, 0.9), (2.1, 0.84)],
         sill=[(-2.1, 0.34), (-1.8, 0.29), (2.1, 0.36)], crown=0.05, tum=0.32, rc=0.12, rs=0.08, rnose=0.08, rtail=0.08)
S_PRESS = [(0.2, 0.0), (0.33, 0.035), (0.62, 0.18), (0.92, 0.34), (1.2, 0.41), (1.46, 0.52)]


def s_press(seed, pinch=0.0):
    """The scrapyard press: heights squeezed, the flanks folded outwards, the roof and lids
    buckled into creases. One map for the body and all that hangs on it, so nothing parts."""
    def f(p):
        y = lin(S_PRESS, p.y) if p.y > 0.2 else max(0.0, p.y - 0.2)
        up = max(0.0, min(1.0, (p.y - 0.45) / 0.4))
        roof = max(0.0, min(1.0, (p.y - 0.95) / 0.3))
        q = Vector((p.x, 0.35 * p.y, p.z))
        crease = abs(N3(q, 1.9, seed)) - 0.13
        y += up * (0.1 * crease + 0.03 * N3(q, 4.5, seed + 3)) - roof * 0.07 * math.exp(-((p.z - 0.4) / 0.35) ** 2) * (1 - (p.x / 0.9) ** 2)
        fold = math.sin(math.pi * max(0.0, min(1.0, (p.y - 0.3) / 0.62)))
        sx = max(-1.0, min(1.0, p.x / 0.5))
        x = p.x + sx * (0.045 * fold * (0.6 + 1.4 * N3((0.0, 0.0, p.z), 1.6, seed + 7)) + 0.035 * N3(p, 4.2, seed + 9) - 0.012)
        z = p.z * 0.975 + 0.03 * N3(p, 3.3, seed + 13) - pinch * math.copysign(1, p.z) * max(0.0, abs(p.z) - 1.6) * (1 - abs(p.x))
        return Vector((max(-0.955, min(0.955, x)), max(0.0, min(0.56, y)), max(-2.1, min(2.1, z))))
    return f


def s_car(c, pose, seed, paint, fade, glass, front, rear, build, gaps, drips=(), peel=0.42):
    """One whole body (skin, seams, floor, wheel wells, what's left inside), then the press."""
    had = set(bpy.data.objects)
    at()
    body, panes, backs = car_skin(c, front=front, rear=rear, glass=glass, gaps=gaps, paint=paint, inner="s_in")
    for b in panes.values():
        b.free()
    panel_backs(backs, c.warp, "s_dark")
    wear(body, paint, fade=fade, seed=seed, sill=0.36, lips=[(-AXZ, 1.2), (AXZ, 1.0)], drips=drips, peel=peel, top=0.5, c=c, grime=0.09)
    # the inner skin set back, so that no fold of it can come through the outer one
    me = body.data
    ii = [m.name[3:] for m in me.materials].index("s_in")
    inner = {i for q in me.polygons if q.material_index == ii for i in q.vertices} - {i for q in me.polygons if q.material_index != ii for i in q.vertices}
    nr = [vn.vector.copy() for vn in me.vertex_normals]
    for i in inner:
        me.vertices[i].co += nr[i] * 0.013
    floor_pan(c, mk="s_iron")
    for zc in (-AXZ, AXZ):
        for sx in (-1, 1):
            arch_liner(c, zc, sx, mk="s_iron")
            hub = (sx * 0.66, 0.445, zc)   # the wheels are gone: drum, stub, studs
            revolve("BrakeDrum", [(-sx * 0.12, 0.0), (-sx * 0.12, 0.13), (0.0, 0.14), (sx * 0.03, 0.135), (sx * 0.035, 0.06), (sx * 0.07, 0.055), (sx * 0.075, 0.0)], hub, "x", "rust", 24)
            for k in range(5):
                a = math.radians(72 * k)
                tb("Stud", (hub[0] + sx * 0.02, hub[1] + 0.095 * math.sin(a), zc + 0.095 * math.cos(a)), (hub[0] + sx * 0.07, hub[1] + 0.095 * math.sin(a), zc + 0.095 * math.cos(a)), 0.011, "s_steel", 6)
    build(c)
    new = [o for o in bpy.data.objects if o not in had and o.type == "MESH"]
    f = s_press(seed)
    at(pose[0], yaw=pose[1], roll=pose[2])
    for o in new:
        densify(o, 0.16 if o.name.startswith(("Body", "Bumper")) else 0.4)
        deep = 0.012 if o.name.startswith("SeamBack") else 0.0   # the press must not squeeze a seam's backing out
        nr = [vn.vector.copy() for vn in o.data.vertex_normals]
        for v, n in zip(o.data.vertices, nr):
            v.co = V3(f(b2g(v.co - n * deep)))
        if o.name.startswith("Body"):
            m = o.modifiers.new("d", "DECIMATE")
            m.ratio, m.delimit = 0.48, {"MATERIAL"}
            apply_mods(o)
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(38))
    pts = hull_col(box_pts(-0.9, 0.9, 0.0, 0.56, -2.05, 2.05))
    at()
    return pts


def s_sides(polys):
    """Side windows cut through both flanks."""
    out = {}
    for k, poly in enumerate(polys):
        for sx in (-1, 1):
            out["W%d%d" % (k, sx)] = lambda p, poly=poly, sx=sx: sd_poly(p.z, p.y, poly, 0.035) if p.x * sx > 0.4 else 1.0
    return out


def s_lid(poly):
    return lambda p: sd_poly(p.x, p.z, poly, 0.035) if p.y > 0.6 else 1.0


def s_bumper(c, s, y, mk="s_alu", x0=0.875, r=0.12):
    path = bar_path(x0, s * 2.12, -s * 0.26, r, 7)[::-1]
    o = wrap_bar("Bumper", path, [(-0.04, y - 0.06), (0.025, y - 0.065), (0.045, y - 0.04), (0.05, y), (0.045, y + 0.04), (0.025, y + 0.065), (-0.04, y + 0.06)], mk)
    rust_on(o, mk, 12 + s + y, 0.2, L=0.08)
    for x in (-0.45, 0.45):
        rb("BumperIron", x - 0.03, x + 0.03, y - 0.03, y + 0.03, min(s * 1.9, s * 2.12), max(s * 1.9, s * 2.12), 0.004, "s_iron")


def s_socket(c, hole, s, mk="s_alu", lens=None):
    """What is left of a lamp: its ring, the bucket behind it, perhaps the lens."""
    place = lambda u, v, w: c.warp((u, v, s * (2.08 + w)))
    frame_ring("LampRing", hole, place, -0.03, 0.028, 0.012, mk, grip=0.004)
    slab("LampBucket", offset2d(hole, -0.006), place, -0.1, -0.055, "s_dark")
    if lens:
        slab("Lens", offset2d(hole, 0.009), place, -0.06, 0.0, lens)


def s_bench(z, torn, w=0.66):
    car_bench(-w, w, 0.62, z, mk="s_seat", torn=torn)
    rb("SeatBase", -w + 0.04, w - 0.04, 0.27, 0.68, z - 0.2, z + 0.26, 0.01, "s_iron")
    rb("SeatStuff", -w + 0.1, w - 0.1, 0.5, 0.95, z + 0.02, z + 0.3, 0.05, "s_dark")


def s_tire(c, yaw=0.0, pitch=0.0, roll=0.0, R=0.4, w=0.25, rim=None):
    """A bare tire lying on its side, really open in the middle; or still on its rim."""
    at(c, yaw=yaw, pitch=pitch, roll=roll)
    wall = 0.15
    prof = tire_prof(R, w, wall)
    inn = [(w - 0.03, R - wall + 0.012), (w - 0.045, R - 0.04), (0.045, R - 0.04), (0.03, R - wall + 0.012)]
    hoop("Tire", prof + inn, (0, 0, 0), "y", "rubber", 40, deform=lambda p, i, k: tuple(Vector((p[0], p[1], p[2])) * (1.0 if k not in (6, 7, 10, 11, 14, 15) or i % 2 else 0.985)))
    if rim:
        rr = R - wall + 0.006
        revolve("Rim", [(w * 0.45, 0.0), (w * 0.45, rr * 0.4), (w * 0.6, rr * 0.5), (w * 0.55, rr * 0.8), (w - 0.026, rr - 0.012), (w - 0.012, rr - 0.002), (w - 0.016, rr - 0.001),
                        (w - 0.05, rr - 0.03), (0.05, rr - 0.03), (0.016, rr - 0.001), (0.026, rr - 0.012), (w * 0.4, rr * 0.8), (w * 0.4, 0.0)], (0, 0, 0), "y", rim, 32)
    at()


def s_engine(c, yaw):
    """An inline four out of its car: block, head, cover, manifold, pulleys, fan, flywheel."""
    at(c, yaw=yaw)
    sec = [(-0.15, 0.0), (0.15, 0.0), (0.17, 0.03), (0.17, 0.13), (0.215, 0.17), (0.215, 0.23), (0.16, 0.27), (0.15, 0.44), (-0.15, 0.44), (-0.16, 0.27), (-0.215, 0.23), (-0.215, 0.17), (-0.17, 0.13), (-0.17, 0.03)]
    o = loft_rings("EngineBlock", [[(x, y, z) for (x, y) in sec] for z in (-0.29, -0.28, -0.14, 0.0, 0.14, 0.28, 0.29)], "s_iron", sharp=30)
    rust_on(o, "s_iron", 5, 0.42, L=0.07)
    rb("EngineHead", -0.13, 0.13, 0.435, 0.52, -0.285, 0.285, 0.012, "s_steel")
    o = rb("RockerCover", -0.085, 0.085, 0.515, 0.585, -0.265, 0.265, 0.028, "s_red2")
    tb("OilCap", (0.0, 0.58, 0.16), (0.0, 0.61, 0.16), 0.032, "s_dark", 16)
    for k in range(4):
        z = -0.2 + 0.133 * k
        sweep_tube("Manifold", [(0.12, 0.47, z), (0.2, 0.465, z), (0.245, 0.42, z * 0.85), (0.25, 0.33, z * 0.5)], 0.028, "rust", 12)
        tb("SparkPlug", (-0.12, 0.49, z), (-0.17, 0.515, z), 0.011, "s_mark", 8)
        sweep_tube("Lead", [(-0.165, 0.513, z), (-0.21, 0.52, z), (-0.215, 0.44, z * 0.8), (-0.19, 0.35, 0.02 + z * 0.15)], 0.007, "s_dark", 6)
    pipe("Downpipe", [(0.25, 0.38, 0.0), (0.25, 0.28, 0.0), (0.245, 0.12, 0.03), (0.24, 0.06, 0.1)], 0.036, "rust", t=0.006, depth=0.05, sides=16)
    tb("Distributor", (-0.155, 0.3, 0.02), (-0.21, 0.36, 0.02), 0.04, "s_dark", 16)
    tb("OilFilter", (-0.16, 0.13, -0.15), (-0.28, 0.1, -0.15), 0.045, "s_yel", 20)
    revolve("Flywheel", [(0.28, 0.0), (0.28, 0.185), (0.285, 0.2), (0.31, 0.2), (0.315, 0.185), (0.315, 0.12), (0.305, 0.11), (0.305, 0.05), (0.325, 0.045), (0.325, 0.0)], (0, 0.215, 0), "z", "s_steel", 72,
            mods=lambda i, k: 0.006 if k in (2, 3) and i % 2 else 0.0)
    for k in range(6):
        a = math.radians(60 * k)
        tb("FlyBolt", (0.08 * math.cos(a), 0.215 + 0.08 * math.sin(a), 0.3), (0.08 * math.cos(a), 0.215 + 0.08 * math.sin(a), 0.316), 0.012, "rust", 6)
    for (y, r) in ((0.12, 0.075), (0.36, 0.06)):
        revolve("Pulley", [(-0.28, 0.0), (-0.28, 0.03), (-0.31, 0.03), (-0.31, r), (-0.322, r), (-0.33, r - 0.016), (-0.338, r), (-0.35, r), (-0.35, 0.0)], (0, y, 0), "z", "s_steel", 28)
    for k in range(4):   # the fan, one blade gone
        a = math.radians(90 * k + 20)
        if k == 2:
            continue
        with sub((0, 0.36, -0.365), roll=math.degrees(a)):
            plate("FanBlade", rrect(0.02, 0.19, -0.032, 0.032, 0.02, 4), [], lambda u, v, w: (u, v, w + v * 0.35), -0.002, 0.002, "s_yel")
    tb("FanHub", (0, 0.36, -0.345), (0, 0.36, -0.375), 0.03, "s_steel", 16)
    at()


def s_door(c, yaw, lean):
    """The sedan's door leaned on the stack: pressed skin, window frame, glass gone, the bare inside."""
    at(c, yaw=yaw, roll=lean)
    bend = lambda v: -0.035 * ((v - 0.42) / 0.45) ** 2
    out = [(-0.5, 0.06), (-0.44, 0.0), (0.4, 0.0), (0.5, 0.12), (0.53, 0.6), (0.36, 0.98), (0.3, 1.0), (-0.22, 1.0), (-0.28, 0.98), (-0.53, 0.62)]
    win = [(-0.46, 0.64), (0.46, 0.64), (0.32, 0.94), (-0.22, 0.94)]
    place = lambda u, v, w: (-w - bend(v), v, u)
    o = plate("Door", out, [win], place, -0.012, 0.022, "s_red")
    rust_on(o, "s_red", 77, 0.36, low=0.06, L=0.07)
    holes = [rrect(-0.3, -0.02, 0.2, 0.48, 0.05), rrect(0.08, 0.34, 0.16, 0.46, 0.05)]
    plate("DoorInner", [(-0.46, 0.04), (0.38, 0.04), (0.46, 0.14), (0.48, 0.6), (-0.48, 0.6)], holes, place, -0.055, -0.04, "s_steel")
    frame_ring("DoorEdge", [(-0.48, 0.03), (0.39, 0.03), (0.48, 0.14), (0.5, 0.61), (-0.5, 0.61)], place, -0.066, -0.004, 0.012, "s_red2", grip=0.0)
    slab("DoorDark", [(-0.45, 0.06), (0.37, 0.06), (0.45, 0.15), (0.47, 0.58), (-0.47, 0.58)], place, -0.03, -0.022, "s_dark")
    rb("DoorHandle", -0.05, -0.018, 0.49, 0.52, -0.42, -0.26, 0.008, "s_alu")
    tb("DoorCrank", (0.05, 0.42, 0.22), (0.1, 0.42, 0.22), 0.013, "s_alu", 10)
    tb("DoorCrankArm", (0.095, 0.42, 0.22), (0.095, 0.33, 0.26), 0.009, "s_alu", 8)
    at()


def scrap_pile():
    side = lambda q, n: abs(n.x) > 0.35
    lidc = lambda z0, z1, y1: (lambda q, n: n.y > 0.4 and z0 < q.z < z1 and q.y < y1)

    # --- the bottom one: a wagon, windows gone, grille stove in -------------------------------------
    def wagon(c):
        s_bumper(c, 1, 0.47)
        for s in (-1, 1):
            s_socket(c, rrect(min(s * 0.48, s * 0.72), max(s * 0.48, s * 0.72), 0.56, 0.74, 0.08, 8), -1, lens="lens_clear" if s > 0 else None)
            s_socket(c, rrect(min(s * 0.62, s * 0.8), max(s * 0.62, s * 0.8), 0.56, 0.84, 0.02), 1, lens="lens_red")
        place = lambda u, v, w: c.warp((u, v, -(2.08 + w)))
        for k in range(6):
            slab("GrilleBar", rrect(-0.41, 0.41, 0.585 + 0.028 * k, 0.597 + 0.028 * k, 0.004, 2), place, -0.03, 0.006, "s_alu")
        slab("GrilleBack", rrect(-0.42, 0.42, 0.56, 0.76, 0.02), place, -0.12, -0.08, "s_dark")
        rb("GrilleStay", -0.43, 0.43, 0.5, 0.57, -2.02, -1.9, 0.004, "s_iron")
        frame_ring("GrilleRing", rrect(-0.42, 0.42, 0.56, 0.76, 0.02), place, -0.04, 0.028, 0.012, "s_alu", grip=0.004)
        s_bench(-0.1, False)
        s_bench(0.85, True)
        for sx in (-1, 1):
            wrap_side("SideTrim", c, sx, [-0.95 + 0.1 * k for k in range(20)], 0.6, [(-0.004, -0.014), (0.01, -0.01), (0.01, 0.01), (-0.004, 0.014)], "s_alu")

    wdoor = [(-0.82, 0.36), (-0.82, 0.88), (-0.36, 1.36), (0.98, 1.36), (0.98, 0.7), (0.92, 0.36)]
    glass = s_sides([[(-0.66, 0.98), (-0.26, 1.33), (0.1, 1.33), (0.1, 0.98)], [(0.22, 0.98), (0.22, 1.33), (0.9, 1.33), (0.9, 0.98)], [(1.04, 0.98), (1.04, 1.32), (1.66, 1.32), (1.72, 0.98)]])
    glass["Front"] = s_lid([(-0.7, -0.86), (0.7, -0.86), (0.6, -0.42), (-0.6, -0.42)])
    glass["Back"] = s_lid([(-0.6, 1.77), (0.6, 1.77), (0.68, 1.91), (-0.68, 1.91)])
    cols = [s_car(SA, ((0.0, 0.0, 0.0), 4, 0), 4.1, "s_blue", ("s_blue2",), glass,
                  [rrect(-0.42, 0.42, 0.56, 0.76, 0.02)] + [rrect(min(s * 0.48, s * 0.72), max(s * 0.48, s * 0.72), 0.56, 0.74, 0.08, 8) for s in (-1, 1)],
                  [rrect(min(s * 0.62, s * 0.8), max(s * 0.62, s * 0.8), 0.56, 0.84, 0.02) for s in (-1, 1)], wagon,
                  [(lambda p: sd_poly(p.z, p.y, wdoor, 0.015), side), (lambda p: p.z - 0.16, lambda q, n: abs(n.x) > 0.35 and 0.35 < q.y < 1.37 and 0.05 < q.z < 0.28),
                   (lambda p: sd_poly(p.x, p.z, [(-0.74, -2.2), (0.74, -2.2), (0.76, -0.98), (-0.76, -0.98)], 0.02), lidc(-3, -0.8, 1.0))])]

    # --- the middle one: a sedan with a yard mark on its doors --------------------------------------
    def sedan(c):
        s_bumper(c, -1, 0.46)
        s_bumper(c, 1, 0.47)
        for s in (-1, 1):
            s_socket(c, rrect(min(s * 0.42, s * 0.76), max(s * 0.42, s * 0.76), 0.58, 0.73, 0.02), -1, lens="lens_clear" if s < 0 else None)
            s_socket(c, rrect(min(s * 0.36, s * 0.76), max(s * 0.36, s * 0.76), 0.62, 0.76, 0.03), 1, lens="lens_red" if s > 0 else None)
        place = lambda u, v, w: c.warp((u, v, -(2.08 + w)))
        for k in range(13):
            slab("GrilleBar", rrect(-0.345 + 0.056 * k, -0.327 + 0.056 * k, 0.565, 0.745, 0.004, 2), place, -0.03, 0.006, "s_alu")
        slab("GrilleBack", rrect(-0.37, 0.37, 0.56, 0.75, 0.02), place, -0.12, -0.08, "s_dark")
        rb("GrilleStay", -0.38, 0.38, 0.5, 0.57, -2.02, -1.9, 0.004, "s_iron")
        frame_ring("GrilleRing", rrect(-0.37, 0.37, 0.56, 0.75, 0.02), place, -0.04, 0.028, 0.012, "s_alu", grip=0.004)
        s_bench(0.0, True)
        s_bench(0.75, False, 0.6)
        for sx in (-1, 1):
            text_on("YardMark", "LOT 13", 0.3, lambda u, v, w, sx=sx: (sx * (c.side(0.63 + v, 0.1 - sx * u) + w), 0.63 + v, 0.1 - sx * u), 0.012, "s_mark", bold=0.02, L=0.04)

    bdoor = [(-0.74, 0.36), (-0.74, 0.87), (-0.15, 1.35), (0.66, 1.35), (1.0, 0.92), (0.96, 0.62), (0.86, 0.36)]
    glass = s_sides([[(-0.55, 0.98), (-0.1, 1.31), (0.2, 1.31), (0.2, 0.98)], [(0.32, 0.98), (0.32, 1.31), (0.62, 1.31), (0.86, 0.98)]])
    glass["Front"] = s_lid([(-0.68, -0.73), (0.68, -0.73), (0.56, -0.22), (-0.56, -0.22)])
    glass["Back"] = s_lid([(-0.56, 0.78), (0.56, 0.78), (0.68, 1.17), (-0.68, 1.17)])
    cols.append(s_car(SB, ((0.08, 0.545, 0.0), -7, 0), 9.7, "s_red", ("s_red2",), glass,
                      [rrect(-0.37, 0.37, 0.56, 0.75, 0.02)] + [rrect(min(s * 0.42, s * 0.76), max(s * 0.42, s * 0.76), 0.58, 0.73, 0.02) for s in (-1, 1)],
                      [rrect(min(s * 0.36, s * 0.76), max(s * 0.36, s * 0.76), 0.62, 0.76, 0.03) for s in (-1, 1)], sedan,
                      [(lambda p: sd_poly(p.z, p.y, bdoor, 0.015), side), (lambda p: p.z - 0.26, lambda q, n: abs(n.x) > 0.35 and 0.35 < q.y < 1.36 and 0.14 < q.z < 0.4),
                       (lambda p: sd_poly(p.x, p.z, [(-0.72, -2.2), (0.72, -2.2), (0.74, -0.86), (-0.74, -0.86)], 0.02), lidc(-3, -0.7, 1.0)),
                       (lambda p: sd_poly(p.x, p.z, [(-0.7, 1.3), (0.7, 1.3), (0.68, 2.3), (-0.68, 2.3)], 0.02), lidc(1.15, 3, 1.0))]))

    # --- the top one: a fastback with its hood torn off, the engine bay bare ------------------------
    def coupe(c):
        s_bumper(c, 1, 0.48, x0=0.855)
        for s in (-1, 1):
            s_socket(c, rrect(min(s * 0.5, s * 0.72), max(s * 0.5, s * 0.72), 0.52, 0.7, 0.087, 8), -1)
            for j in range(3):
                s_socket(c, rrect(min(s * (0.26 + 0.17 * j), s * (0.4 + 0.17 * j)), max(s * (0.26 + 0.17 * j), s * (0.4 + 0.17 * j)), 0.64, 0.78, 0.065, 7), 1, lens="lens_red" if (j + s) % 3 else None)
        s_bench(0.2, True, 0.6)
        rb("BayFloor", -0.62, 0.62, 0.4, 0.46, -1.95, -0.72, 0.01, "s_dark")
        rb("BayBattery", 0.4, 0.6, 0.45, 0.72, -1.05, -0.8, 0.015, "s_dark")
        rb("BayBlock", -0.2, 0.16, 0.45, 0.76, -1.62, -0.95, 0.04, "s_iron")
        for sx in (-1, 1):
            rb("BayRocker", sx * 0.13 - 0.06 - 0.02, sx * 0.13 + 0.06 - 0.02, 0.74, 0.84, -1.58, -0.99, 0.03, "s_red2")
        revolve("AirFilter", [(0.0, 0.0), (0.0, 0.17), (0.012, 0.19), (0.07, 0.19), (0.08, 0.2), (0.1, 0.195), (0.115, 0.15), (0.11, 0.05), (0.13, 0.03), (0.14, 0.0)], (-0.02, 0.82, -1.3), "y", "s_steel", 32)
        for k in range(8):
            sweep_tube("BayLead", [(0.08 * (1 if k % 2 else -1) * 2, 0.8, -1.5 + 0.13 * (k // 2)), (0.3 * (1 if k % 2 else -1), 0.83, -1.4 + 0.1 * (k // 2)), (0.12 * (1 if k % 2 else -1), 0.86, -0.92)], 0.01, "s_dark", 6)
        rb("Radiator", -0.4, 0.4, 0.45, 0.76, -1.95, -1.9, 0.01, "s_steel")
        sweep_tube("BayHose", [(0.3, 0.72, -1.88), (0.3, 0.8, -1.75), (0.2, 0.8, -1.6), (0.1, 0.78, -1.5)], 0.028, "s_dark", 12)

    cdoor = [(-0.5, 0.36), (-0.5, 0.88), (0.12, 1.3), (0.66, 1.32), (0.74, 0.94), (0.72, 0.36)]
    glass = s_sides([[(-0.28, 0.98), (0.14, 1.27), (0.58, 1.28), (0.62, 0.98)], [(0.78, 1.02), (0.76, 1.26), (1.2, 1.1), (1.3, 1.02)]])
    glass["Front"] = s_lid([(-0.66, -0.5), (0.66, -0.5), (0.52, 0.05), (-0.52, 0.05)])
    glass["Back"] = s_lid([(-0.5, 0.95), (0.5, 0.95), (0.6, 1.6), (-0.6, 1.6)])
    glass["Bay"] = s_lid([(-0.62, -1.9), (0.62, -1.9), (0.66, -0.78), (-0.66, -0.78)])
    cols.append(s_car(SC, ((-0.3, 1.2, 0.2), 10, 24), 15.3, "s_teal", ("s_teal2",), glass,
                      [rrect(min(s * 0.5, s * 0.72), max(s * 0.5, s * 0.72), 0.52, 0.7, 0.087, 8) for s in (-1, 1)],
                      [rrect(min(s * (0.26 + 0.17 * j), s * (0.4 + 0.17 * j)), max(s * (0.26 + 0.17 * j), s * (0.4 + 0.17 * j)), 0.64, 0.78, 0.065, 7) for s in (-1, 1) for j in range(3)], coupe,
                      [(lambda p: sd_poly(p.z, p.y, cdoor, 0.015), side)]))
    for (c_, h, y_) in (((0.55, 1.12, 0.2), (0.12, 0.08, 0.6), 10), ((0.57, 1.245, 0.22), (0.1, 0.045, 0.5), 4)):   # old timbers hold its high side
        bx("Chock", c_, h, "s_seat", yaw=y_, r=0.014)

    # --- round them ----------------------------------------------------------------------------------
    s_tire((1.75, 0.0, -0.9), yaw=10)
    s_tire((1.83, 0.25, -0.78), yaw=50, rim="rust")
    s_tire((1.72, 0.5, -0.93), yaw=80)
    s_tire((1.8, 0.0, 0.3), yaw=30, rim="s_steel")
    s_tire((1.73, 0.25, 0.43), yaw=15)
    s_engine((-1.45, 0.0, 1.27), 4)
    s_door((-1.22, 0.0, -0.75), 4, -14)
    o = hoop("Drum", [(0.0, 0.2), (0.0, 0.285), (0.02, 0.295), (0.29, 0.287), (0.3, 0.3), (0.315, 0.3), (0.325, 0.287), (0.57, 0.287), (0.58, 0.3), (0.595, 0.3), (0.605, 0.287), (0.86, 0.287), (0.875, 0.297), (0.885, 0.29),
                        (0.875, 0.277), (0.65, 0.274), (0.64, 0.2)], (-1.5, 0, -1.9), "y", "s_yel", 40,
             deform=lambda p, i, k: tuple(Vector(p) - Vector((0.6, 0, -0.8)) * 0.05 * max(0.0, 1 - ((p[1] - 0.45) / 0.22) ** 2) * max(0.0, (p[0] + 1.5) * 0.6 - (p[2] + 1.9) * 0.8) / 0.3))
    rust_on(o, "s_yel", 31, 0.32, low=0.05, L=0.07)
    revolve("DrumJunk", [(0.66, 0.0), (0.74, 0.0), (0.7, 0.262), (0.66, 0.262)], (-1.5, 0, -1.9), "y", "s_dark", 24)
    pipe("DrumPipe", [(-1.43, 0.69, -1.85), (-1.36, 0.95, -1.8), (-1.3, 1.22, -1.76)], 0.03, "rust", t=0.006, depth=0.1, sides=14)
    pipe("DrumPipe", [(-1.56, 0.69, -1.96), (-1.6, 0.9, -2.02), (-1.62, 1.08, -2.05)], 0.022, "s_steel", t=0.005, depth=0.1, sides=12)
    rb("DrumBar", -1.52, -1.49, 0.69, 1.02, -1.8, -1.74, 0.004, "s_iron")
    blot("Puddle", (-1.42, 0.0, -1.4), 0.55, 0.42, 3.3, "s_dark", 0.03, 0.3)
    # loose: an exhaust with its muffler, a coil spring, hubcaps, a steering wheel
    pipe("Exhaust", [(0.1, 0.07, 2.3), (0.5, 0.06, 2.36), (0.95, 0.05, 2.34)], 0.03, "rust", t=0.006, depth=0.08, sides=14)
    revolve("Muffler", [(-0.28, 0.0), (-0.28, 0.05), (-0.26, 0.082), (0.26, 0.082), (0.28, 0.05), (0.28, 0.0)], (-0.15, 0.08, 2.27), "x", "rust", 28)
    coil = [(1.45 + 0.07 * math.cos(math.radians(30 * k)), 0.016 + 0.0038 * k, 1.75 + 0.07 * math.sin(math.radians(30 * k))) for k in range(61)]
    sweep_tube("CoilSpring", coil, 0.012, "s_iron", 8)
    for (x, z, ya) in ((1.25, -1.75, 0), (1.95, 1.15, 40)):
        revolve("HubCap", [(0.0, 0.17), (0.012, 0.175), (0.03, 0.15), (0.034, 0.1), (0.055, 0.07), (0.062, 0.0)], (x, 0.0, z), "y", "s_alu", 36)
    for (x, z, sd) in ((1.3, -2.2, 1), (-1.2, 2.2, 2), (2.2, 1.0, 3), (-1.95, 0.2, 4), (0.4, 2.45, 5), (-0.8, -2.4, 6)):
        tuft("Weeds", (x, 0.0, z), 0.34, 4520 + sd)
    col_parts(cols + [cyl_pts(1.78, -0.85, 0.42, 0.0, 0.8, 8), cyl_pts(1.76, 0.38, 0.42, 0.0, 0.53, 8), box_pts(-1.75, -1.15, 0.0, 0.58, 0.9, 1.66), cyl_pts(-1.5, -1.9, 0.3, 0.0, 0.9, 8)])
