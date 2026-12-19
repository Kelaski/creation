# The jackknifed fuel tanker (small map redo): the trailer rolled on its side, modeled upright in its
# own frame and laid over, its seam burst by the road; the long-nosed cab still on its wheels, folded
# round at 52 degrees, a door hanging open. Same size and collision as the model it replaces.
COLORS.update(roles({"t_white": "plaster_white", "t_white2": "wall_cream", "t_band": "copper", "t_band2": "orange", "t_ink": "red_dk",
                     "t_cab": "red_dk", "t_cab2": "brick_dk", "t_cream": "wall_cream", "t_steel": "steel", "t_alu": "steel_lt",
                     "t_frame": "iron", "t_frame2": "gunmetal", "t_oil": "black", "t_leak": "black", "t_mud": "dirt", "t_red": "red", "t_wht": "trim_white",
                     "t_seat": "wood_dk", "t_blue": "denim", "glass_lt": "glass_paint"}))
TY, TR = 1.22, 1.2


def t_wheel(x, z, sx, y=0.0, R=0.5, w=0.27, deep=True, yaw=0.0, rim="t_alu", bare=False):
    """A truck wheel with its outer face at x * sx: ribbed tire, ten-hole disc wheel, hub, nuts."""
    ctr = Vector((sx * x, y, z))
    rot = _rot(yaw)
    pose = lambda p, i=0, k=0: tuple(rot @ (Vector(p) - ctr) + ctr)
    rr = R * 0.6
    half = [(w / 2 - 0.01, rr - 0.004), (0.006, rr), (-0.002, rr + (R - rr) * 0.3), (-0.004, rr + (R - rr) * 0.6), (0.01, R - 0.03), (0.026, R - 0.006), (0.042, R)]
    for g in (0.092,):
        half += [(g - 0.006, R), (g - 0.003, R - 0.014), (g + 0.004, R - 0.014), (g + 0.007, R)]
    prof = half + [(w - h, r) for (h, r) in reversed(half)]
    lug = lambda p, i, k: pose(ctr + (Vector(p) - ctr) * (1.012 if i % 2 and (3 < k < 7 or 14 < k < 19) else 1.0))
    hoop("Tire", [(-sx * h, r) for (h, r) in prof], tuple(ctr), "x", "rubber", 40, deform=lug)
    d = -0.13 if deep else -0.02
    rp = [(-w + 0.03, 0.0), (-w + 0.03, rr - 0.03), (-0.03, rr - 0.006), (0.008, rr + 0.004), (0.012, rr - 0.008), (0.002, rr - 0.02), (min(-0.01, d + 0.02), rr - 0.03),
          (d - 0.01, rr - 0.045), (d, rr - 0.07), (d + 0.012, rr * 0.55), (d + 0.02, rr * 0.46), (d + 0.02, 0.0)]
    revolve("Rim", [(sx * h, r) for (h, r) in rp], tuple(ctr), "x", "stain" if bare else rim, 32, deform=pose)
    hub = [(d + 0.01, rr * 0.34), (d + 0.07, rr * 0.32), (d + 0.085, rr * 0.24), (d + 0.12, rr * 0.22), (d + 0.13, rr * 0.14), (d + 0.132, 0.0)]
    revolve("Hub", [(sx * h, r) for (h, r) in hub], tuple(ctr), "x", "t_frame2", 20, deform=pose)
    for k in range(10):
        a = math.radians(36 * k)
        for (r, l0, l1, rad, mk) in ((rr * 0.7, d - 0.03, d + 0.0155, 0.026, "t_oil"), (rr * 0.42, d, d + 0.05, 0.011, "t_frame2")):
            c = ctr + Vector((0, r * math.sin(a), r * math.cos(a)))
            tb("WheelDetail", pose(c + Vector((sx * l0, 0, 0))), pose(c + Vector((sx * l1, 0, 0))), rad, mk, 10 if rad > 0.02 else 5)


def t_leafspring(x, y, z0, z1, sag, mk="t_frame2"):
    for j in range(4):
        f = 1 - 0.2 * j
        zm, h = (z0 + z1) / 2, (z1 - z0) / 2 * f
        rings = []
        for k in range(13):
            t = -1 + 2 * k / 12
            yy = y - sag * (1 - (t * f) ** 2) - j * 0.015
            rings.append([(x + dx, yy + dy, zm + h * t) for (dx, dy) in ((-0.035 + 0.002 * j, -0.008), (0.035 - 0.002 * j, -0.008), (0.035 - 0.002 * j, 0.008), (-0.035 + 0.002 * j, 0.008))])
        loft_rings("Leaf", rings, mk, sharp=30)


# ---- the trailer ------------------------------------------------------------------------------------
def t_trailer():
    """In the trailer's own upright frame: y 0 is the tank's axis; laid over, its left side is up."""
    at((0.0, TY, 0.0), roll=-90)
    world = lambda q: Vector(P(q))
    cen = lambda f: b2g(f.calc_center_median())
    # the tank: one skin, domed ends, dents where it came down, the seam burst open
    dome = [(-1.9, 0.0), (-1.9, 0.22), (-1.89, 0.45), (-1.87, 0.66), (-1.835, 0.85), (-1.78, 1.0), (-1.7, 1.12), (-1.62, 1.18), (-1.54, TR)]
    prof = dome + [(-1.4 + 0.13 * k, TR) for k in range(46)] + [(3.0 - h, r) for (h, r) in reversed(dome)]
    rings = [[(max(r, 1e-4) * math.cos(2 * math.pi * (i + 0.5) / 72), max(r, 1e-4) * math.sin(2 * math.pi * (i + 0.5) / 72), h) for i in range(72)] for (h, r) in prof]
    bm = skin(rings)
    SZ = 2.35

    def burst(p):
        a = math.atan2(p.y - TY, p.x)
        u, v = p.z - SZ, (a + math.radians(33)) * TR
        rag = 0.05 * noise.noise(Vector((u * 7, v * 9, 3.3))) + 0.03 * noise.noise(Vector((u * 19, v * 17, 1.1)))
        return (math.hypot(u / 0.62, (v + 0.1 * u) / 0.13) - 1) * 0.11 + rag
    opening(bm, burst, lambda f: cen(f).x > 0.5 and cen(f).y < 1.1).free()
    dents = [((0.35, 2.3, -1.3), 0.8, 0.13), ((-0.9, 2.0, 1.75), 0.55, 0.07), ((0.75, 2.15, 3.2), 0.5, 0.06), ((0.75, 0.5, 4.95), 0.45, 0.1), ((1.15, 1.2, 0.5), 0.4, 0.04)]
    dent(bm, dents)
    move(bm, lambda p, n: p + n * 0.1 * math.exp(-max(0.0, burst(p)) / 0.045) * (0.65 + 0.9 * noise.noise(p * 6)) if p.x > 0.4 and p.y < 1.2 and abs(p.z - SZ) < 1 else p)
    tank = shell("Tank", bm, "t_white", "t_oil", 0.02, rim="t_steel")
    rib_z = (-1.46, -0.1, 1.3, 3.1, 4.44)

    def pressed(p, i=0, k=0):
        q = world(p)
        for (c, r, dep) in dents:
            f = (q - Vector(c)).length / r
            if f < 1:
                p = tuple(Vector(p) - Vector((p[0], p[1], 0)).normalized() * dep * (1 - f * f) ** 2)
        return p
    for rz in rib_z:
        o = hoop("Rib", [(-0.045, TR - 0.006), (-0.04, TR + 0.012), (-0.02, TR + 0.02), (0.02, TR + 0.02), (0.04, TR + 0.012), (0.045, TR - 0.006)], (0, 0, rz), "z", "t_alu", 72, deform=pressed)
        rust_on(o, "t_alu", rz, 0.28, L=0.14)
    # the livery: cream, a swept copper belly with a thin line over it; old runs straight down its own side
    swoosh = lambda p: -0.42 + 0.34 * math.tanh((p.z - 1.2) * 0.9)

    def run(p, w):
        v = -1.0
        for k, rz in enumerate(rib_z + (0.55, 2.2, 3.8)):
            ln = 0.5 + 0.5 * abs(math.sin(k * 5.1))
            d = (0.95 - 0.5 * abs(math.sin(k * 3.3))) - p.x
            if 0 < d < ln and p.y > TY:
                v = max(v, w * (1 - d / ln) ** 0.6 - abs(p.z - rz - 0.06 - 0.012 * math.sin(p.x * 17 + k)))
        return v

    def leaked(p, n):
        if p.x < 0.3 or p.y > 0.56:
            return -1.0
        return 0.16 + 0.13 * N3(p, 4, 5) - abs(p.z - SZ - 0.04) * 0.35 - 0.02 * math.sin(p.z * 31)
    fine(tank, lambda p: p.x - swoosh(p) - 0.13, 0.035, 0.05)
    fine(tank, lambda p: swoosh(p) - p.x, 0.05, 0.02)
    grime(tank, ["t_white"], seed=3, low=0.02, low_h=0.1, patch=0.52, k=2.2, L=0.11, inner="t_oil", dust=("t_mud", 0.2),
          extra=[("t_band", lambda p, n: swoosh(p) - p.x, ["t_white"]),
                 ("t_band2", lambda p, n: 0.035 - abs(p.x - swoosh(p) - 0.13), ["t_white"]),
                 ("t_white2", lambda p, n: 0.4 * N3(p, 1.1, 31) + 0.5 * (p.y - 2.0), ["t_white"]),
                 ("stain", lambda p, n: run(p, 0.03), ["t_white", "t_white2", "t_band", "t_band2"]),
                 ("t_leak", leaked, ["t_white", "t_white2"])])
    R_ = TR + 0.002
    wrap = lambda du, dv: (lambda u, v, w: (-(R_ + w) * math.cos((v + dv) / R_), (R_ + w) * math.sin((v + dv) / R_), du + u))
    text_on("Lettering", "SLOSH", 0.6, wrap(0.6, 0.2), 0.007, "t_ink", bold=0.03)
    text_on("Lettering", "FUEL & OIL CO.", 0.14, wrap(2.75, -0.02), 0.007, "t_ink", bold=0.012)
    # on top (it faces the road now): spill rails, manholes, treads, the vent line
    y0 = math.sqrt(TR ** 2 - 0.44 ** 2) - 0.03
    for sx in (-1, 1):
        kink = lambda u, v: 0.05 * math.exp(-((u - 2.6) / 0.35) ** 2) * (v - y0) / 0.25 if sx > 0 else 0.0
        slab("SpillRail", rrect(-1.3, 4.2, y0, TR + 0.17, 0.12, rb=0.02), lambda u, v, w: (sx * 0.44 + w + kink(u, v), v, u), -0.011, 0.011, "t_alu")
    for (mz, lid) in ((-0.75, 0), (1.45, 1), (3.55, 0)):
        hoop("ManNeck", [(1.1, 0.27), (1.27, 0.27), (1.27, 0.31), (1.1, 0.31)], (0, 0, mz), "y", "t_alu", 36)
        tb("ManDark", (0, 1.205, mz), (0, 1.231, mz), 0.272, "t_oil", 36)
        hoop("ManFlange", [(1.235, 0.305), (1.235, 0.345), (1.264, 0.345), (1.264, 0.305)], (0, 0, mz), "y", "t_steel", 36)
        for k in range(8):
            a = math.radians(45 * k + 12)
            tb("ManBolt", (0.327 * math.cos(a), 1.255, mz + 0.327 * math.sin(a)), (0.327 * math.cos(a), 1.285, mz + 0.327 * math.sin(a)), 0.012, "t_frame2", 6)
        keep = _XF[0]
        off = (0.0, 1.262, mz)
        if lid:   # sprung open: it hangs on its hinge
            _XF[0] = (keep[0] @ _rot(0, 112, 0), Vector(P((0, 1.275, mz + 0.33))))
            off = (0.0, 0.0, -0.33)
        o = revolve("ManLid", [(0.0, 0.0), (0.0, 0.3), (0.02, 0.314), (0.035, 0.31), (0.05, 0.28), (0.08, 0.2), (0.093, 0.0)], off, "y", "t_steel", 36)
        rust_on(o, "t_steel", mz, 0.2)
        tb("LidBar", (-0.36, off[1] + 0.09, off[2]), (0.36, off[1] + 0.09, off[2]), 0.018, "t_frame2", 10)
        revolve("LidCap", [(0.08, 0.06), (0.12, 0.055), (0.13, 0.04), (0.13, 0.0)], off, "y", "t_red", 20)
        _XF[0] = keep
        tb("LidHinge", (-0.09, 1.275, mz + 0.345), (0.09, 1.275, mz + 0.345), 0.018, "t_frame2", 10)
    for (z0, z1) in ((-0.25, 0.95), (1.98, 3.06)):
        holes = [rrect(u - 0.05, u + 0.05, v - 0.014, v + 0.014, 0.013, 3) for u in (-0.2, 0.0, 0.2) for v in [z0 + 0.1 + 0.1 * k for k in range(int((z1 - z0 - 0.12) / 0.1) + 1)]]
        plate("Tread", rrect(-0.3, 0.3, z0, z1, 0.03), holes, lambda u, v, w: (u, w, v), TR + 0.03, TR + 0.045, "t_steel")
        for u in (-0.265, 0.265):
            rb("TreadFoot", u - 0.015, u + 0.015, 1.14, TR + 0.036, z0 + 0.05, z1 - 0.05, 0.004, "t_frame2")
    sweep_tube("VentLine", [(0.375, 1.165, -1.15), (0.375, 1.165, 1.0), (0.375, 1.165, 4.0)], 0.028, "t_frame2", 12)
    # the rear ladder, bent at its foot, and the placard
    for sx in (-1, 1):
        x = sx * 0.2
        sweep_tube("LadderRail", [(x + 0.1, -1.5, 5.0), (x + 0.03, -1.28, 4.98), (x, -1.05, 4.955), (x, 0.0, 4.955), (x, 1.05, 4.955), (x, 1.28, 4.9), (x, 1.38, 4.75), (x, 1.38, 4.45), (x, 1.17, 4.35)], 0.019, "t_steel", 12)
        for (y, z) in ((-0.8, 4.8), (0.8, 4.8)):
            tb("LadderStay", (x, y, 4.955), (x, y, z), 0.014, "t_steel", 8)
    for k in range(8):
        y = -0.98 + 0.3 * k
        if k != 5:
            tb("Rung", (-0.2, y, 4.955), (0.2, y, 4.955), 0.014, "t_steel", 10)
    tb("Rung", (-0.2, 0.52, 4.955), (0.11, 0.4, 4.99), 0.014, "t_steel", 10)
    pz = 4.93
    pp = lambda u, v, w: (-0.62 + (u - v) * 0.707, -0.1 + (u + v) * 0.707, pz + w)
    tb("PlacardPost", (-0.62, -0.1, 4.8), (-0.62, -0.1, pz + 0.004), 0.03, "t_frame2", 10)
    slab("Placard", rrect(-0.18, 0.18, -0.18, 0.18, 0.025), pp, 0.0, 0.01, "t_red")
    frame_ring("PlacardEdge", rrect(-0.165, 0.165, -0.165, 0.165, 0.02), pp, 0.006, 0.017, 0.012, "t_wht")
    flame = [(-0.055, -0.05), (0.055, -0.05), (0.075, 0.0), (0.05, 0.055), (0.035, 0.02), (0.012, 0.11), (-0.02, 0.05), (-0.035, 0.075), (-0.07, 0.01)]
    slab("Flame", flame, lambda u, v, w: (-0.62 + u, -0.1 + v, pz + w), 0.006, 0.018, "t_wht")
    # underneath: rails, the spring bogie, landing legs, the valve box, the hose tube
    for sx in (-1, 1):
        slab("Rail", rrect(-1.45, 4.62, -1.4, -1.08, 0.03), lambda u, v, w: (sx * 0.44 + w, v, u), -0.03, 0.03, "t_frame")
        for y in (-1.39, -1.16):
            rb("RailFlange", sx * 0.44 - 0.07, sx * 0.44 + 0.07, y - 0.02, y + 0.012, -1.4, 4.58, 0.005, "t_frame2")
    for z in (-1.2, 0.0, 1.9, 2.2, 3.25, 4.3):
        rb("CrossMember", -0.42, 0.42, -1.36, -1.12, z - 0.035, z + 0.035, 0.01, "t_frame")
    for z in (2.72, 3.8):
        tb("Axle", (-0.82, -1.62, z), (0.82, -1.62, z), 0.062, "t_frame2", 16)
        for sx in (-1, 1):
            t_leafspring(sx * 0.44, -1.47, z - 0.45, z + 0.45, 0.06)
            for dz in (-0.45, 0.45):
                slab("Hanger", [(-0.07, -1.4), (0.07, -1.4), (0.035, -1.52), (-0.035, -1.52)][::-1], lambda u, v, w: (sx * 0.44 + w, v, z + dz + u), -0.05, 0.05, "t_frame2")
            for dz in (-0.05, 0.05):
                x = sx * 0.44
                sweep_tube("UBolt", [(x - 0.045, -1.5, z + dz), (x - 0.045, -1.68, z + dz), (x + 0.045, -1.68, z + dz), (x + 0.045, -1.5, z + dz)], 0.01, "t_steel", 8)
            revolve("BrakeDrum", [(sx * h, r) for (h, r) in ((0.5, 0.06), (0.5, 0.2), (0.63, 0.205), (0.64, 0.0))], (0, -1.62, z), "x", "stain", 28)
            drum("BrakeCan", (sx * 0.33, -1.5, z + 0.1), (sx * 0.33, -1.5, z + 0.26), 0.078, "t_frame2", 16, 0.05)
            t_wheel(0.9, z, sx, -1.62, deep=False, rim="t_steel")
            if sx > 0 or z > 3:
                t_wheel(1.2, z, sx, -1.62)
            else:   # one outer wheel gone: its studs show
                for k in range(10):
                    a = math.radians(36 * k)
                    q = (-1.62 + 0.126 * math.sin(a), z + 0.126 * math.cos(a))
                    tb("Stud", (-0.88, *q), (-1.0, *q), 0.018, "t_steel", 8)
    for sx in (-1, 1):
        rb("LegOuter", sx * 0.5 - 0.06, sx * 0.5 + 0.06, -1.78, -1.1, -0.76, -0.64, 0.012, "t_frame2")
        rb("LegInner", sx * 0.5 - 0.045, sx * 0.5 + 0.045, -2.06, -1.75, -0.745, -0.655, 0.008, "t_steel")
        rb("LegFoot", sx * 0.5 - 0.13, sx * 0.5 + 0.13, -2.09, -2.05, -0.82, -0.58, 0.012, "t_frame")
        tb("LegBrace", (sx * 0.5, -1.7, -0.7), (sx * 0.44, -1.36, -0.1), 0.022, "t_frame2", 10)
    tb("LegShaft", (-0.62, -1.5, -0.7), (0.5, -1.5, -0.7), 0.018, "t_steel", 10)
    sweep_tube("Crank", [(-0.6, -1.5, -0.7), (-0.68, -1.5, -0.7), (-0.7, -1.52, -0.7), (-0.7, -1.72, -0.66), (-0.72, -1.74, -0.655), (-0.82, -1.74, -0.655)], 0.013, "t_steel", 10)
    revolve("KingPlate", [(-1.46, 0.0), (-1.46, 0.46), (-1.43, 0.48), (-1.39, 0.48), (-1.39, 0.0)], (0, 0, -1.12), "y", "t_frame2", 36)
    revolve("Kingpin", [(-1.6, 0.0), (-1.6, 0.045), (-1.585, 0.05), (-1.56, 0.05), (-1.55, 0.036), (-1.5, 0.036), (-1.45, 0.06)], (0, 0, -1.12), "y", "t_steel", 20)
    rb("ValveBox", -0.36, 0.36, -1.66, -1.355, 0.45, 1.6, 0.03, "t_steel")
    for k in range(3):
        zc = 0.66 + 0.36 * k
        if k == 1:   # no cap on this one: the hose came off it
            hoop("Outlet", [(-0.34, 0.085), (-0.52, 0.085), (-0.52, 0.066), (-0.34, 0.066)], (0, -1.51, zc), "x", "t_alu", 24)
            tb("OutletDark", (-0.4, -1.51, zc), (-0.41, -1.51, zc), 0.07, "t_oil", 24)
        else:
            revolve("Outlet", [(-0.34, 0.08), (-0.46, 0.08), (-0.465, 0.0)], (0, -1.51, zc), "x", "t_alu", 24)
            revolve("OutletCap", [(-0.44, 0.1), (-0.5, 0.1), (-0.515, 0.085), (-0.515, 0.0)], (0, -1.51, zc), "x", "t_red" if k else "t_blue", 24)
            for sy in (-1, 1):
                tb("CapEar", (-0.48, -1.51 + sy * 0.09, zc), (-0.48, -1.51 + sy * 0.145, zc), 0.014, "t_frame2", 10)
        hoop("OutletFlange", [(-0.33, 0.05), (-0.33, 0.115), (-0.375, 0.115), (-0.375, 0.05)], (0, -1.51, zc), "x", "t_frame2", 24)
        sweep_tube("ValvePipe", [(0.0, -1.4, zc), (0.0, -1.16, zc)], 0.075, "t_frame2", 16)
    pipe("HoseTube", [(-0.78, -1.08, 4.3), (-0.78, -1.08, 3.0), (-0.78, -1.08, 1.75)], 0.13, "t_alu", start=True, depth=0.3, sides=24)
    for z in (2.1, 3.25, 4.1):
        rb("TubeSaddle", -0.82, -0.42, -1.22, -1.1, z - 0.03, z + 0.03, 0.008, "t_frame2")
    # the tail: bumper with its stripes, lamps, flaps
    for sx in (-1, 1):
        rb("BumperArm", sx * 0.44 - 0.035, sx * 0.44 + 0.035, -1.78, -1.12, 4.56, 4.64, 0.01, "t_frame")
        rb("LampBar", min(sx * 0.4, sx * 1.12), max(sx * 0.4, sx * 1.12), -1.58, -1.42, 4.6, 4.658, 0.015, "t_frame")
        for k, mk in enumerate(("lens_red", "lens_red", "t_wht")):
            q = (sx * (1.02 - 0.15 * k), -1.5, 4.655)
            revolve("TailRing", [(0.0, 0.0), (0.0, 0.062), (0.03, 0.062), (0.034, 0.055), (0.02, 0.05), (0.02, 0.0)], q, "z", "t_steel", 24)
            revolve("TailLens", [(0.01, 0.0), (0.01, 0.049), (0.028, 0.047), (0.04, 0.03), (0.043, 0.0)], q, "z", mk, 24)
        slab("Flap", rrect(-0.28, 0.28, -2.08, -1.6, 0.04), lambda u, v, w: (sx * 0.88 + u, v, 4.4 + w + 0.1 * ((v + 1.6) / 0.48) ** 2), -0.008, 0.008, "rubber")
        rb("FlapBar", sx * 0.88 - 0.3, sx * 0.88 + 0.3, -1.64, -1.58, 4.36, 4.44, 0.01, "t_frame2")
        rb("FlapArm", min(sx * 0.42, sx * 0.62), max(sx * 0.42, sx * 0.62), -1.63, -1.59, 4.38, 4.62, 0.008, "t_frame2")
    bar = [(1.15, 4.6), (1.14, 4.64), (1.1, 4.66)] + [(1.0 - 0.1 * k, 4.665) for k in range(21)] + [(-1.1, 4.66), (-1.14, 4.64), (-1.15, 4.6)]
    o = wrap_bar("Underrun", bar, [(-0.05, -1.82), (0.0, -1.82), (0.0, -1.7), (-0.05, -1.7)], "t_wht")
    densify(o, 0.05)
    paint_rules(o, [("t_red", lambda p, n: 0.055 - abs(((p.y - p.x) / 0.22) % 1 - 0.5) * 0.22, ["t_wht"])])
    at()
    # the hose out of its tube, down and across the ground
    path = [Vector(q) for q in ((-1.08, 2.0, 2.0), (-1.08, 2.0, 1.7), (-1.12, 1.9, 1.5), (-1.3, 1.3, 1.32), (-1.5, 0.6, 1.22), (-1.72, 0.18, 1.12), (-2.05, 0.075, 0.9), (-2.5, 0.07, 0.55), (-2.8, 0.07, 0.05), (-2.7, 0.07, -0.45), (-2.35, 0.07, -0.7))]
    for _ in range(3):
        path = [path[0]] + [q for a, b in zip(path, path[1:]) for q in (a.lerp(b, 0.25), a.lerp(b, 0.75))] + [path[-1]]
    path = path[:1] + [q for k, q in enumerate(path[1:-1]) if k % 2] + path[-1:]
    pipe("Hose", path, 0.062, "rubber", depth=0.12, sides=16)
    acc = 0.0
    for a, b in zip(path, path[1:]):
        acc += (b - a).length
        if acc > 0.075 and (a - path[-1]).length > 0.2:
            acc = 0.0
            tb("HoseRib", tuple(a), tuple(a + (b - a).normalized() * 0.018), 0.068, "t_frame", 16)
    d = (path[-1] - path[-2]).normalized()
    tb("HoseCollar", tuple(path[-1] - d * 0.13), tuple(path[-1] - d * 0.02), 0.0705, "t_alu", 20)


# ---- the cab ----------------------------------------------------------------------------------------
def t_cab():
    O, YAW = Vector((-1.1, 0.0, -3.6)), 52.0
    at(tuple(O), yaw=YAW)
    Ri = _rot(YAW).transposed()
    L = lambda p: Ri @ (p - O)
    Lf = lambda x: L(b2g(x.calc_center_median()))
    W = lambda q: Vector(P(q))
    C = "t_cab"

    # the cab: one skin, windows and doors cut through it
    def plan(y):
        """(half width, front z) at height y."""
        return (1.07, -1.46) if y < 1.6 else (1.07 - 0.1 * (y - 1.6), -1.46 + 0.24 * max(0.0, y - 1.62))
    bk, cr = 0.16, 0.16
    rings = []
    for y in [0.7, 0.72, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.54, 1.58, 1.63, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.28]:
        w, f = plan(y)
        e = 0.014 * max(0.0, 1 - abs(y - 1.54) / 0.04)
        rings.append([(x, y, z) for (x, z) in dense_rrect(-w - e, w + e, f - e, bk + e, cr, 6, 16, 12)])
    w, f = plan(2.28)
    for a in (15, 30, 45, 60, 75, 90):
        t = math.radians(a)
        i = 0.16 * (1 - math.cos(t))
        rings.append([(x, 2.28 + 0.15 * math.sin(t), z) for (x, z) in dense_rrect(-w + i, w - i, f + i, bk - i, max(0.05, cr - i * 0.6), 6, 16, 12)])
    last, zm = rings[-1], (f + bk) / 2
    for (k, up) in ((0.75, 0.165), (0.5, 0.18), (0.25, 0.19)):
        rings.append([(x * k, 2.28 + up, (z - zm) * k + zm) for (x, y, z) in last])
    bm = skin(rings, cap1=True)
    front = lambda x: Lf(x).z < -1.1 and abs(Lf(x).x) < 1.0
    side = lambda s: (lambda x: Lf(x).x * s > 0.8)
    panes = {}
    for s in (-1, 1):
        u0, u1 = sorted((s * 0.045, s * 0.88))
        panes["Screen%d" % s] = opening(bm, lambda p: sd_rrect(L(p).x, L(p).y, u0, u1, 1.72, 2.24, 0.07), front)
        panes["Side%d" % s] = opening(bm, lambda p: sd_rrect(L(p).z, L(p).y, -1.2, -0.2, 1.68, 2.22, 0.09), side(s))
    doorf = lambda p: sd_rrect(L(p).z, L(p).y, -1.3, -0.1, 0.8, 2.3, 0.12)
    back = gap(bm, doorf, side(-1))
    door = opening(bm, doorf, side(1))
    dent(bm, [(W((-1.05, 2.2, 0.0)), 0.5, 0.12), (W((-1.0, 1.1, -1.35)), 0.4, 0.05)])
    cab = shell("Cab", bm, C, "inner", 0.03, rim="t_cab2")
    panel_backs([back], lambda p: p)
    streak = [(W((-1.07, 1.6, -0.9)), 0.5, 0.03), (W((-1.07, 1.5, -0.2)), 0.35, 0.025), (W((1.07, 1.45, -1.34)), 0.4, 0.03), (W((0.5, 1.68, -1.47)), 0.3, 0.03)]
    stripe = lambda p, n: 0.09 - abs(L(p).y - 1.36)
    pin = lambda p, n: 0.014 - abs(L(p).y - 1.215)
    worn = dict(fade="t_cab2", patch=0.46, L=0.055, inner="inner")
    livery = [("t_cream", stripe, [C]), ("t_cream", pin, [C, "t_cream"])]
    line = lambda p: L(p).y - 1.215
    fine(cab, line)
    grime(cab, [C], 5, low=0.7, low_h=0.17, streaks=streak, extra=livery, **dict(worn, inner=None))
    # the right door, cut from the same skin, hung open on two hinges, its window broken
    hx = W((1.075, 0.0, -1.3))
    RD = _rot(68)
    swing = lambda p: RD @ (p - hx) + hx
    unswing = lambda p: RD.transposed() @ (p - hx) + hx
    move(door, lambda p, n: swing(p))
    dd = shell("Door", door, C, "trim", 0.045, rim="t_cab2")
    fine(dd, lambda p: line(unswing(p)))
    grime(dd, [C], 9, low=0.8, low_h=0.16, extra=[(k, lambda p, n, f=f: f(unswing(p), n), a) for (k, f, a) in livery], fade="t_cab2", patch=0.46, L=0.055, inner="trim")
    keep = _XF[0]

    def handle(s, zc):
        rb("HandlePlate", *sorted((s * 1.062, s * 1.084)), 1.44, 1.51, zc - 0.09, zc + 0.09, 0.006, "chrome")
        sweep_tube("Handle", [(s * 1.07, 1.475, zc - 0.07), (s * 1.115, 1.475, zc - 0.06), (s * 1.125, 1.475, zc), (s * 1.115, 1.475, zc + 0.06), (s * 1.07, 1.475, zc + 0.07)], 0.012, "chrome", 10)
    _XF[0] = (RD @ keep[0], swing(keep[1]))
    rb("DoorCard", 1.0, 1.034, 0.86, 1.6, -1.22, -0.18, 0.014, "t_seat")
    rb("DoorArm", 0.92, 1.01, 1.2, 1.27, -0.95, -0.45, 0.03, "t_oil")
    rb("DoorPocket", 0.95, 1.01, 0.9, 1.08, -1.1, -0.4, 0.02, "trim")
    sweep_tube("DoorPull", [(1.0, 1.5, -0.36), (0.95, 1.48, -0.36), (0.95, 1.34, -0.36), (1.0, 1.32, -0.36)], 0.011, "chrome", 10)
    tb("Winder", (1.01, 1.42, -0.8), (0.965, 1.42, -0.8), 0.018, "chrome", 12)
    tb("WinderArm", (0.97, 1.42, -0.8), (0.965, 1.33, -0.74), 0.009, "chrome", 8)
    handle(1, -0.24)
    jag = [(-0.18, 1.64), (-0.18, 1.86), (-0.45, 1.95), (-0.62, 1.83), (-0.8, 2.02), (-1.0, 1.9), (-1.22, 2.1), (-1.22, 1.64)]
    slab("DoorGlass", jag, lambda u, v, w: (1.048 - 0.1 * max(0.0, v - 1.6) + w, v, u), -0.003, 0.003, "city_glass")
    _XF[0] = keep
    for y in (1.0, 2.05):
        x = 1.085 - 0.1 * max(0.0, y - 1.6)
        tb("Hinge", (x, y - 0.06, -1.315), (x, y + 0.06, -1.315), 0.022, "t_frame2", 12)
        rb("HingeLeaf", x - 0.03, x + 0.012, y - 0.045, y + 0.045, -1.4, -1.315, 0.006, "t_frame2")
    handle(-1, -0.24)
    hole = lambda p: math.hypot(L(p).x - 0.52, (L(p).y - 1.98) * 1.1) - 0.13 - 0.05 * math.sin(9 * math.atan2(L(p).y - 1.98, L(p).x - 0.52) + 1)
    for n, b in panes.items():
        if n == "Side1":
            b.free()
            continue
        with world():
            trim_loop("Gasket", b, 0.017, "rubber", sides=6)
        if n == "Screen1":   # something went through the driver's side
            opening(b, hole).free()
        pane_obj("Glass", b, "city_glass", t=0.006, drop=0.012)
    sz = lambda y: -1.46 + 0.24 * (y - 1.62)
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        r1 = (0.26, 0.34, 0.3)[k % 3]
        q = [(0.52 + r * math.cos(a + 0.3 * (r - 0.19)), 1.98 + r * math.sin(a) * 0.82) for r in (0.19, (0.19 + r1) / 2, r1)]
        if all(0.08 < u < 0.85 and 1.75 < v < 2.21 for (u, v) in q):
            sweep_tube("Crack", [(u, v, sz(v) + 0.011) for (u, v) in q], 0.004, "t_wht", 5)
    for s in (-1, 1):
        x = s * 0.42
        tb("WiperPivot", (x, 1.69, sz(1.69) + 0.02), (x, 1.69, sz(1.69) - 0.03), 0.018, "t_frame", 12)
        m = Vector((x - 0.2, 1.9, sz(1.9) - 0.022))
        tb("WiperArm", (x, 1.69, sz(1.69) - 0.022), tuple(m), 0.008, "t_frame", 8)
        t = Vector((0.14, 0.12, 0.12 * 0.24))
        tb("WiperBlade", tuple(m - t), tuple(m + t), 0.009, "rubber", 8)
    # the roof: visor, five lamps (one lens gone), two horns, the aerial
    vis = []
    for k in range(17):
        x = -0.98 + 1.96 * k / 16
        bow = 0.07 * (x / 0.98) ** 2
        vis.append([(x, 2.3 - 0.02 * (x / 0.98) ** 2 + dy, z + bow) for (dy, z) in ((0.03, -1.22), (-0.045, -1.5), (-0.062, -1.5), (-0.005, -1.22))])
    loft_rings("Visor", vis, "t_cab2", sharp=30)
    for k in range(5):
        x = -0.7 + 0.35 * k
        c = (x, 2.43 - 0.035 * abs(x), -1.1)
        revolve("MarkerBase", [(0.0, 0.0), (0.0, 0.046), (0.05, 0.044), (0.11, 0.034), (0.16, 0.015), (0.17, 0.0)], c, "z", "chrome", 20)
        if k != 3:
            revolve("MarkerLens", [(0.01, 0.0), (0.01, 0.041), (-0.02, 0.038), (-0.034, 0.024), (-0.04, 0.0)], c, "z", "lens_amber", 20)
        else:
            tb("MarkerDark", (x, c[1], c[2] + 0.01), (x, c[1], c[2] - 0.007), 0.034, "t_oil", 20)
    for (s, ln) in ((-1, 0.62), (1, 0.48)):
        prof = [(0.0, 0.0), (0.0, 0.03), (-0.05, 0.034), (-0.1, 0.022), (-ln * 0.6, 0.03), (-ln * 0.82, 0.044), (-ln * 0.95, 0.075), (-ln, 0.088), (-ln, 0.08), (-ln * 0.94, 0.066), (-ln * 0.8, 0.034), (-ln * 0.78, 0.0)]
        revolve("Horn", prof, (s * 0.42, 2.53, -0.2), "z", "chrome", 28)
        for z in (-0.24, -0.2 - ln * 0.6):
            rb("HornFoot", s * 0.42 - 0.018, s * 0.42 + 0.018, 2.42, 2.525, z - 0.02, z + 0.02, 0.006, "t_frame2")
    sweep_tube("Aerial", [(-0.95, 2.3, 0.05), (-1.0, 2.6, 0.08), (-1.02, 2.85, 0.14), (-0.98, 3.05, 0.24)], 0.007, "t_frame", 6)
    tb("AerialFoot", (-0.92, 2.28, 0.05), (-0.955, 2.36, 0.053), 0.02, "t_frame", 12)
    # inside: floor, tunnel, dash with its dials, wheel, seats, stick, pedals
    rb("CabFloor", -1.03, 1.03, 0.74, 0.8, -1.41, 0.12, 0.01, "t_oil")
    rb("Tunnel", -0.28, 0.28, 0.78, 1.16, -1.4, -0.55, 0.1, "t_frame")
    rb("Dash", -1.0, 1.0, 1.34, 1.64, -1.42, -1.1, 0.07, "trim")
    rb("DashFace", 0.2, 0.86, 1.38, 1.58, -1.12, -1.09, 0.012, "t_seat")
    for k in range(4):
        revolve("Dial", [(-0.01, 0.0), (-0.01, 0.045), (0.008, 0.045), (0.011, 0.036), (0.0065, 0.034), (0.0065, 0.0)], (0.31 + 0.15 * k, 1.49, -1.09), "z", "t_wht" if k % 2 else "t_alu", 20)
    steering(0.5, 1.58, -0.88, 0.23, 58)
    for s in (-1, 1):
        rb("SeatBox", s * 0.55 - 0.24, s * 0.55 + 0.24, 0.79, 1.07, -0.62, -0.1, 0.02, "t_frame")
        x0, x1 = s * 0.55 - 0.27, s * 0.55 + 0.27
        rb("SeatCushion", x0, x1, 1.05, 1.23, -0.7, -0.16, 0.06, "t_seat")
        with sub((0.0, 1.18, -0.2), pitch=10):
            rb("SeatBack", x0, x1, 0.0, 0.66, -0.06, 0.06, 0.05, "t_seat")
            rb("HeadRest", s * 0.55 - 0.15, s * 0.55 + 0.15, 0.62, 0.8, -0.05, 0.04, 0.04, "t_seat")
            for k in (-1, 0, 1):
                rb("Pleat", s * 0.55 + 0.13 * k - 0.006, s * 0.55 + 0.13 * k + 0.006, 0.07, 0.6, -0.067, -0.04, 0.005, "trim")
        if s > 0:
            bx("SeatFoam", (0.45, 1.232, -0.45), (0.1, 0.008, 0.06), "foam", yaw=25, r=0.006)
    tb("GearStick", (0.1, 1.1, -0.95), (0.18, 1.6, -0.82), 0.013, "chrome", 10)
    revolve("GearKnob", [(0.0, 0.0), (0.004, 0.02), (0.03, 0.032), (0.055, 0.022), (0.062, 0.0)], (0.18, 1.59, -0.82), "y", "t_red", 16)
    for k in range(3):
        tb("Pedal", (0.38 + 0.12 * k, 0.8, -1.2), (0.38 + 0.12 * k, 1.0, -1.16), 0.028, "t_frame2", 8)

    # the sleeper: a rounded box of its own, a hatch each side, a vent, a rubber boot to the cab
    def box_rings(x, z0, z1, y0, y1, r, rt):
        out = [[(u, y, v) for (u, v) in dense_rrect(-x, x, z0, z1, r, 6, 18, 5)] for y in [y0 + (y1 - rt - y0) * k / 12 for k in range(13)]]
        for a in (18, 36, 54, 72, 90):
            t = math.radians(a)
            i = rt * (1 - math.cos(t))
            out.append([(u, y1 - rt + rt * math.sin(t), v) for (u, v) in dense_rrect(-x + i, x - i, z0 + i * 0.9, z1 - i * 0.9, max(0.04, r - i * 0.5), 6, 18, 5)])
        return out
    bm = skin(box_rings(1.07, 0.22, 0.78, 0.72, 2.4, 0.13, 0.11), cap0=True, cap1=True)
    hatch = [gap(bm, lambda p: sd_rrect(L(p).z, L(p).y, 0.34, 0.68, 0.9, 1.3, 0.06), side(s)) for s in (-1, 1)]
    dent(bm, [(W((1.0, 2.2, 0.7)), 0.5, 0.13)])
    sl = shell("Sleeper", bm, C, "inner", 0.02, rim="t_cab2")
    panel_backs(hatch, lambda p: p)
    fine(sl, line)
    grime(sl, [C], 13, low=0.72, low_h=0.17, extra=livery, **worn)
    boot = [[(u, y, v) for (u, y) in rrect(-1.0 - 0.02 * (k % 2), 1.0 + 0.02 * (k % 2), 0.8, 2.3, 0.14, 6)] for k, v in enumerate((0.145, 0.16, 0.175, 0.2, 0.22, 0.25))]
    loft_rings("Boot", boot, "rubber", sharp=25)
    for s in (-1, 1):
        vp = lambda u, v, w: (s * (1.07 + w), v, 0.51 + u)
        frame_ring("VentFrame", rrect(-0.12, 0.12, 1.66, 1.98, 0.03), vp, -0.005, 0.016, 0.02, "chrome")
        slab("VentBack", rrect(-0.11, 0.11, 1.67, 1.97, 0.02), vp, -0.012, 0.0065, "t_oil")
        for k in range(6):
            bx("VentSlat", (s * 1.08, 1.7 + 0.048 * k, 0.51), (0.004, 0.016, 0.1), "t_steel", roll=s * 35)
        tb("HatchLock", (s * 1.06, 1.1, 0.64), (s * 1.082, 1.1, 0.64), 0.018, "chrome", 16)

    # the hood: one long skin with a ridge, its corner pushed in; louvers, latches
    hw = lambda z: 0.5 + 0.2 * (z + 2.72) / 1.3

    def hood_sec(z):
        w, top = hw(z), 1.5 + 0.12 * (z + 2.72) / 1.3
        pts = [(w + 0.012 * math.sin(math.pi * k / 7), 0.98 + (top - 0.17 - 0.98) * k / 7) for k in range(8)]
        for a in range(15, 91, 15):
            r = math.radians(a)
            pts.append((w - 0.16 + 0.16 * math.cos(r), top - 0.17 + 0.1 * math.sin(r)))
        for k in range(1, 9):
            u = k / 8
            pts.append(((w - 0.16) * (1 - u), top - 0.07 + 0.06 * math.sin(u * math.pi / 2) + 0.018 * max(0.0, 1 - (1 - u) * (w - 0.16) / 0.05)))
        return [(x, y, z) for (x, y) in pts] + [(-x, y, z) for (x, y) in pts[:-1][::-1]]
    bm = skin([hood_sec(-2.72 + 1.3 * k / 22) for k in range(23)], closed=False)
    hgap = [gap(bm, lambda p: L(p).y - 1.36, lambda x: Lf(x).x * s > 0.3) for s in (-1, 1)]
    dent(bm, [(W((-0.5, 1.45, -2.6)), 0.42, 0.15), (W((0.2, 1.58, -2.0)), 0.4, 0.05)])
    hood = shell("Hood", bm, C, "inner", 0.02, rim="t_cab2")
    panel_backs(hgap, lambda p: p)
    grime(hood, [C], 21, low=0.98, low_h=0.1, fade_at=0.6, **worn)
    for s in (-1, 1):
        for k in range(9):
            z = -2.42 + 0.105 * k
            w = hw(z) + 0.008
            loft_rings("Louver", [[(s * (w + q * d), y, z + dz) for (d, dz) in ((-0.01, -0.03), (0.016, 0.018), (0.016, 0.026), (-0.01, 0.026))] for (y, q) in ((1.04, 0.0), (1.06, 0.8), (1.1, 1.0), (1.22, 1.0), (1.26, 0.8), (1.28, 0.0))], "t_cab2", sharp=30)
            tb("LouverSlot", (s * (w + 0.004), 1.07, z + 0.026), (s * (w + 0.004), 1.25, z + 0.026), 0.0075, "t_oil", 6)
        for z in (-2.5, -1.62):
            rb("Latch", *sorted((s * (hw(z) - 0.01), s * (hw(z) + 0.03))), 1.31, 1.41, z - 0.018, z + 0.018, 0.006, "chrome")
    rb("Engine", -0.4, 0.4, 0.62, 1.3, -2.6, -1.45, 0.08, "t_frame")
    for s in (-1, 1):
        rb("InnerWing", *sorted((s * 0.42, s * 0.72)), 0.72, 1.02, -2.66, -1.45, 0.03, "t_oil")
    rb("Cowl", -0.8, 0.8, 0.98, 1.64, -1.5, -1.4, 0.04, "t_cab2")
    # the grille: a tall shell, its bars kicked in on one side, the maker's badge
    GP = lambda u, v, w: (u, v, -2.72 - w)
    shape = rrect(-0.54, 0.54, 0.72, 1.6, 0.13, 8)
    frame_ring("GrilleShell", shape, GP, -0.06, 0.12, 0.07, "chrome", grip=0.0)
    slab("GrilleBack", offset2d(shape, 0.06), GP, -0.04, 0.03, "t_oil")
    for k in range(17):
        x = -0.44 + 0.055 * k
        top = 1.54 - max(0.0, abs(x) - 0.38) * 1.2
        pts = [(x, 0.78 + (top - 0.78) * j / 6, -2.8) for j in range(7)]
        if k in (4, 5, 6):
            pts = [(px + 0.02 * (k - 5) * math.sin(math.pi * j / 6), py, pz + 0.03 * math.sin(math.pi * j / 6)) for j, (px, py, pz) in enumerate(pts)]
        sweep_tube("GrilleBar", pts, 0.011, "chrome", 8)
    rb("GrilleSpine", -0.02, 0.02, 0.78, 1.54, -2.835, -2.79, 0.01, "chrome")
    revolve("Badge", [(0.01, 0.0), (0.01, 0.07), (-0.012, 0.066), (-0.018, 0.05), (-0.018, 0.0)], (0.0, 1.5, -2.83), "z", "t_red", 28, deform=lambda p, i, k: (p[0] * 1.5, p[1], p[2]))
    text_mesh("BadgeText", "MULE", 0.05, lambda u, v, w: (-u, 1.5 + v, -2.848 - w), 0.006, "t_wht", bold=0.02)
    sweep_tube("Ornament", [(0, 1.58, -2.78), (0, 1.66, -2.76), (0, 1.7, -2.68), (0, 1.69, -2.56)], 0.022, "chrome", 12, r1=0.006)

    # fenders, wheels, lamps (one smashed), the bumper hanging at one end
    def fender(s, zc, yc, x0, x1, r, a0, a1, mk, n):
        rows = []
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            pr = [(x0, 0.0), (x0 + (x1 - x0) * 0.3, 0.012), (x0 + (x1 - x0) * 0.6, 0.014), (x0 + (x1 - x0) * 0.82, 0.004), (x1 - 0.02, -0.022), (x1, -0.06), (x1 - 0.004, -0.1)]
            loop = pr + [(x - 0.018 if i > 3 else x, d - 0.018) for i, (x, d) in reversed(list(enumerate(pr)))]
            rows.append([(s * x, yc + (r + d) * math.sin(a), zc + (r + d) * math.cos(a) * (1.06 if math.cos(a) < 0 else 1.0)) for (x, d) in loop])
        return loft_rings("Fender", rows, mk, sharp=45)
    for s in (-1, 1):
        o = fender(s, -2.1, 0.48, 0.46, 1.13, 0.68, 2, 172, C, 30)
        grime(o, [C], 30 + s, low=0.46, low_h=0.2, fade="t_cab2", patch=0.42, L=0.12)
        t_wheel(1.06, -2.1, s, 0.48, R=0.47, deep=False, yaw=10)
        o = fender(s, 1.2, 0.48, 0.42, 1.12, 0.6, 22, 158, "t_steel", 20)
        rust_on(o, "t_steel", 40 + s, 0.22, L=0.12)
        rb("RearFenderStay", *sorted((s * 0.4, s * 0.47)), 0.62, 1.07, 1.16, 1.24, 0.01, "t_frame")
        t_wheel(1.11, 1.2, s, 0.48, R=0.48, w=0.26, bare=s > 0)
        t_wheel(0.8, 1.2, s, 0.48, R=0.48, w=0.26, deep=False, rim="t_steel")
        c = (s * 0.79, 1.3, -2.52)
        revolve("LampPod", [(0.0, 0.0), (0.0, 0.135), (0.04, 0.135), (0.1, 0.12), (0.2, 0.07), (0.24, 0.0)], c, "z", "chrome", 32)
        hoop("LampBezel", [(-0.03, 0.125), (-0.03, 0.145), (-0.01, 0.152), (0.012, 0.145), (0.012, 0.11), (-0.012, 0.11)], c, "z", "chrome", 32)
        if s > 0:
            revolve("LampLens", [(0.004, 0.0), (0.004, 0.118), (-0.016, 0.1), (-0.034, 0.06), (-0.04, 0.0)], c, "z", "t_wht", 32)
        else:
            tb("LampBowl", (c[0], c[1], c[2] + 0.004), (c[0], c[1], c[2] - 0.0065), 0.118, "t_frame2", 32)
            tb("LampBulb", (c[0], c[1], c[2] - 0.004), (c[0], c[1], c[2] - 0.03), 0.018, "t_steel", 12)
            for (a0, a1) in ((200, 290), (330, 372)):
                rows = []
                for k in range(7):
                    a = math.radians(a0 + (a1 - a0) * k / 6)
                    ri = 0.094 - 0.05 * (k % 2)
                    rows.append([(c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] - d) for (r, d) in ((0.116, 0.008), (ri, 0.014), (ri, 0.019), (0.116, 0.013))])
                loft_rings("LampShard", rows, "t_wht", sharp=20)
        tb("LampStalk", (s * 0.79, 1.2, -2.42), (s * 0.72, 1.04, -2.36), 0.03, "t_frame2", 12)
        revolve("TurnLamp", [(0.0, 0.0), (0.0, 0.045), (0.03, 0.044), (0.055, 0.028), (0.062, 0.0)], (s * 0.86, 1.165, -2.1), "y", "lens_amber", 20)
    hang = _rot(5, 0, -7)
    piv = Vector((0.5, 0.56, -2.95))
    bend = lambda p: hang @ (Vector(p) - piv) + piv + Vector((0, 0, 0.07 * max(0.0, -p[0] - 0.4) ** 1.5))
    sec = [(-0.02, 0.4), (0.0, 0.385), (0.018, 0.4), (0.03, 0.44), (0.03, 0.66), (0.018, 0.7), (0.0, 0.715), (-0.02, 0.7)]
    o = wrap_bar("Bumper", bar_path(1.13, -2.97, 0.34, 0.16, 8), sec, "chrome", place=bend)
    rust_on(o, "chrome", 51, 0.3, low=0.42)
    BP = lambda u, v, w: tuple(bend((u, 0.55 + v, -3.0 - w)))
    slab("PlateBack", rrect(-0.2, 0.2, -0.085, 0.085, 0.02), BP, -0.005, 0.009, "t_wht")
    text_mesh("PlateText", "SLO 5H", 0.085, lambda u, v, w: BP(-u, v, 0.009 + w), 0.006, "t_blue", bold=0.012)
    for s in (-1, 1):
        rb("BumperArm", s * 0.44 - 0.04, s * 0.44 + 0.04, 0.52, 0.66, -2.98, -2.6, 0.012, "t_frame")
        hoop("TowEye", [(-0.015, 0.03), (0.015, 0.03), (0.015, 0.055), (-0.015, 0.055)], (s * 0.44, 0.5, -3.03), "x", "t_frame2", 20)
    # the frame: rails, axles on springs, tanks with straps and steps, the fifth wheel, the tail
    for s in (-1, 1):
        rb("ChassisRail", s * 0.42 - 0.04, s * 0.42 + 0.04, 0.5, 0.712, -2.75, 1.76, 0.012, "t_frame")
        t_leafspring(s * 0.42, 0.489, -2.5, -1.7, 0.05)
        t_leafspring(s * 0.42, 0.489, 0.72, 1.68, 0.03)
    for z in (-2.5, -0.9, 0.5, 1.72):
        rb("CrossMember", -0.42, 0.42, 0.55, 0.7, z - 0.04, z + 0.04, 0.012, "t_frame")
    tb("FrontAxle", (-0.78, 0.46, -2.1), (0.78, 0.46, -2.1), 0.05, "t_frame2", 14)
    tb("RearAxle", (-0.7, 0.48, 1.2), (0.7, 0.48, 1.2), 0.075, "t_frame2", 16)
    revolve("Diff", [(-0.2, 0.0), (-0.19, 0.08), (-0.1, 0.16), (0.06, 0.18), (0.16, 0.12), (0.2, 0.0)], (0.0, 0.48, 1.2), "z", "t_frame2", 24)
    tb("DriveShaft", (0.0, 0.6, -0.7), (0.0, 0.5, 1.05), 0.045, "t_steel", 14)
    for s in (-1, 1):
        o = revolve("FuelTank", [(-1.26, 0.0), (-1.255, 0.2), (-1.235, 0.275), (-1.2, 0.295), (-0.98, 0.295), (-0.7, 0.295), (-0.4, 0.295), (-0.1, 0.295), (0.02, 0.295), (0.055, 0.275), (0.075, 0.2), (0.08, 0.0)], (s * 0.84, 0.62, 0.0), "z", "t_alu", 40)
        rust_on(o, "t_alu", 60 + s, 0.34, L=0.11)
        for z in (-0.98, -0.2):
            hoop("TankStrap", [(-0.028, 0.29), (-0.028, 0.304), (0.028, 0.304), (0.028, 0.29)], (s * 0.84, 0.62, z), "z", "t_frame2", 40)
            rb("TankBracket", *sorted((s * 0.44, s * 0.66)), 0.36, 0.5, z - 0.03, z + 0.03, 0.008, "t_frame2")
        revolve("TankCap", [(-0.02, 0.0), (-0.02, 0.05), (0.03, 0.05), (0.04, 0.04), (0.04, 0.0)], (s * 0.96, 0.89, -0.05), "y", "t_frame2", 20)
        holes = [rrect(u - 0.035, u + 0.035, v - 0.011, v + 0.011, 0.01, 3) for u in (-0.07, 0.07) for v in [-0.33 + 0.06 * k for k in range(12)]]
        plate("StepTread", rrect(-0.13, 0.13, -0.4, 0.4, 0.02), holes, lambda u, v, w: (s * (1.03 + u), w, -0.6 + v), 0.94, 0.955, "t_steel")
        for z in (-0.96, -0.24):
            rb("StepLeg", s * 1.03 - 0.12, s * 1.03 + 0.12, 0.79, 0.943, z - 0.012, z + 0.012, 0.004, "t_frame2")
    fw = [(-0.42, 0.3), (-0.4, 0.0), (-0.3, -0.36), (0.3, -0.36), (0.4, 0.0), (0.42, 0.3), (0.28, 0.5), (0.07, 0.5), (0.05, 0.12), (0.0, 0.06), (-0.05, 0.12), (-0.07, 0.5), (-0.28, 0.5)]
    plate("FifthWheel", fw, [], lambda u, v, w: (u, 0.85 + w - 0.12 * v, 1.22 + v), -0.03, 0.02, "t_frame2")
    rb("FifthBase", -0.36, 0.36, 0.72, 0.84, 1.1, 1.34, 0.02, "t_frame2")
    for s in (-1, 1):
        rb("FlapBar", *sorted((s * 0.4, s * 1.12)), 0.7, 0.74, 1.74, 1.8, 0.008, "t_frame2")
        slab("Mudflap", rrect(-0.29, 0.29, 0.12, 0.72, 0.03), lambda u, v, w: (s * 0.82 + u, v, 1.812 + w + 0.05 * ((0.72 - v) / 0.6) ** 2), -0.016, 0.002, "rubber")
        q = (s * 0.28, 0.63, 1.755)
        revolve("TailRing", [(0.0, 0.0), (0.0, 0.056), (0.03, 0.056), (0.034, 0.05), (0.02, 0.045), (0.02, 0.0)], q, "z", "t_steel", 24)
        revolve("TailLens", [(0.01, 0.0), (0.01, 0.044), (0.028, 0.042), (0.04, 0.026), (0.042, 0.0)], q, "z", "lens_red", 24)
    # stacks: one whole, one snapped off (both really hollow), their shields, the coiled air lines
    for s in (-1, 1):
        x, top = s * 0.97, 2.86 if s < 0 else 1.86
        path = [(s * 0.46, 0.66, 0.9), (s * 0.8, 0.68, 0.9), (s * 0.93, 0.74, 0.9), (x, 0.88, 0.9), (x, 1.2, 0.9), (x, 1.6, 0.9), (x, top - 0.12, 0.9)]
        path += [(x, top - 0.04, 0.905), (x, top + 0.04, 0.93), (x, top + 0.1, 0.98), (x, top + 0.13, 1.05)] if s < 0 else [(x + 0.005, top - 0.03, 0.91), (x + 0.02, top + 0.02, 0.93)]
        o = pipe("Stack", path, 0.06, "t_alu", t=0.013, depth=0.12 if s > 0 else 0.04, sides=20)
        rust_on(o, "t_alu", 70 + s, 0.25)
        hoop("Shield", [(1.0, 0.085), (1.0, 0.092), (1.78, 0.092), (1.78, 0.085)], (x, 0.0, 0.9), "y", "t_steel", 28)
        for r in range(9):
            for k in range(7):
                a = math.radians(51.4 * k + 25 * (r % 2))
                d_ = Vector((math.cos(a), 0, math.sin(a)))
                c = Vector((x, 1.08 + 0.078 * r, 0.9)) + d_ * 0.087
                tb("ShieldHole", tuple(c - d_ * 0.01), tuple(c + d_ * 0.0115), 0.014, "t_oil", 6)
        for y in (1.15, 1.62):
            rb("StackClamp", x - 0.04, x + 0.04, y - 0.02, y + 0.02, 0.745, 0.83, 0.0, "t_frame2")
    for (s, mk, e) in ((-1, "t_red", (-0.32, 0.9, 1.05)), (1, "t_blue", (0.5, 0.55, 1.45))):
        a, b = Vector((s * 0.2, 1.5, 0.79)), Vector(e)
        pts = [(s * 0.2, 1.5, 0.76), (s * 0.2, 1.5, 0.82)]
        for k in range(111):
            t = k / 110
            c = a.lerp(b, t) + Vector((0, -0.7 * t * (1 - t), 0.1 * math.sin(math.pi * t) + 0.06))
            pts.append(tuple(c + Vector((math.cos(22 * math.pi * t), 0.0, math.sin(22 * math.pi * t))) * 0.035))
        sweep_tube("AirLine", pts, 0.008, mk, 6)
        tb("AirGland", (s * 0.2, 1.5, 0.77), (s * 0.2, 1.5, 0.81), 0.026, "t_alu", 16)
    for s in (-1, 1):   # air cleaners beside the cowl
        prof = [(1.06, 0.0), (1.07, 0.06), (1.12, 0.125), (1.2, 0.13), (1.26, 0.13), (1.265, 0.136), (1.285, 0.136), (1.29, 0.13), (1.56, 0.13), (1.565, 0.136), (1.585, 0.136), (1.59, 0.13), (1.68, 0.125), (1.7, 0.09), (1.72, 0.09), (1.73, 0.15), (1.78, 0.15), (1.82, 0.1), (1.83, 0.0)]
        o = revolve("AirCleaner", prof, (s * 0.94, 0.0, -1.62), "y", "t_alu", 32)
        rust_on(o, "t_alu", 80 + s, 0.36)
        sweep_tube("AirDuct", [(s * 0.86, 1.43, -1.66), (s * 0.78, 1.43, -1.74), (s * 0.66, 1.43, -1.78), (s * 0.5, 1.43, -1.78)], 0.06, "rubber", 16)
        rb("CleanerStay", *sorted((s * 0.84, s * 0.98)), 1.46, 1.5, -1.54, -1.42, 0.006, "t_frame2")
    x = -1.05
    for (y, y2) in ((1.7, 1.78), (2.24, 2.18)):
        sweep_tube("MirrorArm", [(x + 0.04, y, -1.3), (x - 0.14, y2, -1.4), (x - 0.3, y2, -1.44)], 0.012, "chrome", 10)
    sweep_tube("MirrorBar", [(x - 0.3, 1.77, -1.44), (x - 0.3, 2.19, -1.44)], 0.012, "chrome", 10)
    slab("Mirror", rrect(-0.095, 0.095, 1.76, 2.2, 0.03), lambda u, v, w: (x - 0.3 + u, v, -1.448 + w), -0.03, 0.0, "chrome")
    for (v0, v1) in ((1.775, 2.185),):
        slab("MirrorGlass", rrect(-0.08, 0.08, v0, v1, 0.022), lambda u, v, w: (x - 0.3 + u, v, -1.448 + w), -0.004, 0.0075, "glass_lt")
    at()


def tanker_wreck():
    t_trailer()
    t_cab()
    # on the ground: the spill, the snapped stack, the lost wheel, weeds
    blot("Spill", (1.75, 0.0, 2.6), 1.15, 0.85, 1.7, "t_oil", 0.03, 0.5)
    blot("Spill", (2.95, 0.0, 3.55), 0.42, 0.3, 5.1, "t_oil", 0.03, 0.4)
    blot("Spill", (-2.3, 0.0, -0.95), 0.34, 0.22, 8.4, "t_oil", 0.03, 0.4)
    o = pipe("StackEnd", [(1.75, 0.062, -1.75), (2.2, 0.062, -1.58), (2.62, 0.062, -1.42), (2.7, 0.075, -1.385), (2.77, 0.11, -1.35)], 0.06, "t_alu", t=0.013, depth=0.055, sides=20, start=True)
    rust_on(o, "t_alu", 90, 0.22)
    at((-3.05, 0.0, 1.5), yaw=20, roll=90)
    t_wheel(0.274, 0.0, 1, 0.0)
    at()
    for (x, z, sd) in ((1.4, -1.1, 1), (-2.35, 2.05, 2), (1.5, 4.7, 3), (-2.4, 4.6, 4), (0.5, -6.0, 5), (-3.3, -2.7, 6), (0.1, -2.1, 8)):
        tuft("Weeds", (x, 0.0, z), 0.3, 4220 + sd)
    # collision: the old one, part for part
    at((-1.1, 0.0, -3.6), yaw=52.0)
    cab_col = hull_col(box_pts(-1.15, 1.15, 0.0, 2.5, -1.6, 0.75)) + hull_col(box_pts(-0.95, 0.95, 0.0, 1.55, -2.9, -1.5))
    cab_tail = hull_col(box_pts(-0.75, 0.75, 0.0, 0.95, 0.75, 1.75))
    at()
    tank_col = ring_pts((0.0, TY, -1.9), (0.0, TY, 4.9), TR, TR, 12)
    col_parts([tank_col, cab_col, cab_tail, box_pts(-TR - 0.95, -TR, 0.0, 2.45, 2.2, 4.3), box_pts(-TR - 0.9, -TR, 0.7, 1.75, -1.75, -0.55)])
