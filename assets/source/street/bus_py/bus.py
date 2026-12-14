# The school bus wreck, rebuilt to the selfie statue's standard (keter 2026-12-11: "redo some
# existing models like the bus"). The body is one continuous skin, not piled boxes: a cross-section
# with the rub rails and drip rail rolled into it, swept front to back with rounded ends, the
# windows, door and wheel arches cut along rounded outlines, roof ribs and dents pressed in, then
# given thickness (the openings show a black rubber edge) and painted in regions whose edges follow
# curves: a sun-bleached roof with algae, rust running down from every window post, rust along the
# sills and round the arches, peeling patches. The hood, fenders and tires are smooth too.
# wrecks.py bus_wreck() execs this and meshkit.py; everything else (glass, seats, chassis) comes
# out of the usual hull helpers. Godot frame: front towards -z, door on +x.
W, YS, YF, Y0, Y1, YR = 1.22, 0.52, 0.98, 1.72, 2.26, 2.80
ZF, ZR = -2.35, 4.65              # cab front wall, rear wall
ZA, ZB, WR = -3.45, 2.7, 0.5      # front and rear axle, wheel radius
AY = 0.47                         # axle height (tires flat)
ZS = [-1.45 + k * 0.76 for k in range(9)]   # window posts, eight passenger bays a side
RAILS = [(0.70, 0.024, 0.042), (1.08, 0.022, 0.04), (1.36, 0.02, 0.034), (1.60, 0.02, 0.034)]   # (y, height, half width)
DRIP = (Y1 + 0.07, 0.013, 0.024)
RIBS = [ZF + 0.55 + k * 0.78 for k in range(9)]
RF, RRr, T = 0.06, 0.17, 0.035    # front and rear end rounding, shell thickness
ARCH_R = 0.6

COLORS.update(roles({"bus_fade": "yellow", "bus_stain": "caramel", "bus_inner": "stone",
                     "gasket": "rubber", "algae": "moss", "sash": "steel", "bus_plate": "yellow"}))


def _ridge(y, c, h, w):
    d = abs(y - c) / w
    return h * math.cos(d * math.pi / 2) ** 2 if d < 1 else 0.0


def profile():
    """The body's cross-section, right skirt over the roof to the left skirt: [(x, y)]."""
    ys = {YS + 0.04 + 0.11 * k for k in range(25) if YS + 0.04 + 0.11 * k < Y1 + 0.14}
    for (c, h, w) in RAILS + [DRIP]:
        ys |= {c + f * w for f in (-1, -0.55, 0, 0.55, 1)}
    ys |= {Y0, Y0 + 0.03, Y0 + 0.07, Y1, Y1 - 0.03, Y1 - 0.07, (Y0 + Y1) / 2, Y1 + 0.14}
    ys = sorted(y for y in ys if YS + 0.02 < y <= Y1 + 0.14)
    clean = []
    for y in ys:
        if not clean or y - clean[-1] > 0.008:
            clean.append(y)
    right = [(W, YS)]
    right += [(W + sum(_ridge(y, c, h, w) for (c, h, w) in RAILS + [DRIP]), y) for y in clean]
    cx, cy, rx, ry = W - 0.42, Y1 + 0.14, 0.42, YR - 0.015 - (Y1 + 0.14)
    right += [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in range(9, 91, 9)]
    right += [(x, YR - 0.015 * (x / cx) ** 2) for x in (0.6, 0.4, 0.2, 0.0)]
    return right + [(-x, y) for (x, y) in reversed(right[:-1])]


def normals2d(pr):
    """Outward normals of the profile with the rails smoothed out: the rounded ends step in along
    these, so the rails wrap round the corners instead of folding."""
    pr = [(math.copysign(W, x), y) if y <= Y1 + 0.14 + 1e-6 else (x, y) for (x, y) in pr]
    out = []
    for i in range(len(pr)):
        a, b = Vector(pr[max(i - 1, 0)]), Vector(pr[min(i + 1, len(pr) - 1)])
        t = (b - a).normalized()
        out.append(Vector((t.y, -t.x)))
    return out


def stations():
    zs = {ZF + RF + 0.21 * k for k in range(50)}
    for z in ZS:
        zs |= {z, z - 0.055, z + 0.055, z - 0.09, z + 0.09}
    zs |= {ZF + 0.07, ZF + 0.115, ZF + 0.16, ZS[0] - 0.06}
    for z in RIBS:
        zs |= {z - 0.035, z - 0.018, z, z + 0.018, z + 0.035}
    zs |= {ZB + d for d in (-0.6, -0.5, -0.4, -0.25, -0.1, 0.0, 0.1, 0.25, 0.4, 0.5, 0.6)}
    zs = sorted(z for z in zs if ZF + RF <= z <= ZR - RRr)
    out = []
    for z in zs:
        if not out or z - out[-1] > 0.008:
            out.append(z)
    return out


def openings(p):
    """Signed distance (negative inside) to the side openings: windows, door, wheel arches."""
    x, y, z = p
    if abs(x) < W - 0.3:
        return 1.0
    d = 9.0
    for k in range(8):
        d = min(d, sd_rrect(z, y, ZS[k] + 0.055, ZS[k + 1] - 0.055, Y0, Y1, 0.06))
    if x < 0:
        d = min(d, sd_rrect(z, y, ZF + 0.115, ZS[0] - 0.055, Y0, Y1, 0.06))
    else:
        d = min(d, sd_rrect(z, y, ZF + 0.07, ZS[0] - 0.06, YS - 0.4, Y1, 0.05))
    return min(d, math.hypot(y - (AY - 0.02), z - ZB) - ARCH_R)


FRONT_HOLES = [rrect(-W + 0.13, -0.06, Y0 + 0.02, Y1, 0.07), rrect(0.06, W - 0.13, Y0 + 0.02, Y1, 0.07)]
REAR_WIN = [(-W + 0.25, -0.42), (0.42, W - 0.25)]
REAR_DOOR = rrect(-0.34, 0.34, YF - 0.02, Y1 - 0.1, 0.06, rb=0.02)
REAR_HOLES = [rrect(a, b, Y0, Y1, 0.07) for (a, b) in REAR_WIN] + [REAR_DOOR]
DENTS = [((W, 1.25, 3.8), 0.3, 0.03), ((-W, 1.3, -0.25), 0.42, 0.03), ((0.3, YR, 1.4), 0.5, 0.026),
         ((-W, 1.3, 3.9), 0.22, 0.02), ((-0.6, 2.7, -1.6), 0.3, 0.02), ((W, 1.45, 0.7), 0.26, 0.02)]   # clear of the floor and joists


def skin():
    pr = profile()
    nr = normals2d(pr)
    rings = []
    for k in range(4):   # the rounded front edge, ZF .. ZF + RF
        t = math.radians(90 - 22.5 * k)
        rings.append((ZF + RF * (1 - math.sin(t)), RF * (1 - math.cos(t))))
    rings += [(z, 0.0) for z in stations()]
    for k in range(1, 5):  # the rounded back edge
        t = math.radians(22.5 * k)
        rings.append((ZR - RRr + RRr * math.sin(t), RRr * (1 - math.cos(t))))
    bm = bmesh.new()
    R = []
    for (z, ins) in rings:
        R.append([bm.verts.new(V3((p[0] - n.x * ins, p[1] - n.y * ins, z))) for p, n in zip(pr, nr)])
    for a, b in zip(R, R[1:]):
        for j in range(len(pr) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    # the end walls, with the windshield, rear windows and emergency door cut out
    for (ring, (z, ins), holes) in ((R[0], rings[0], FRONT_HOLES), (R[-1], rings[-1], REAR_HOLES)):
        outline = [(p[0] - n.x * ins, p[1] - n.y * ins) for p, n in zip(pr, nr)]
        co, tris, src = cdt(outline, holes)
        vs = [ring[src[i]] if src[i] >= 0 else bm.verts.new(V3((c[0], c[1], z))) for i, c in enumerate(co)]
        for t in tris:
            try:
                bm.faces.new([vs[i] for i in t])
            except ValueError:
                pass
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    # side openings along their rounded outlines
    gone = isocut(bm, lambda p, n: -openings(p), lambda f: True)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # every face out from the body's axis
    bm.normal_update()
    for f in bm.faces:
        c = b2g(f.calc_center_median())
        nn = b2g(f.normal)
        if abs(nn.z) > 0.9 and (c.z < ZF + 0.01 or c.z > ZR - 0.01):
            out = nn.z * (c.z - 1.0)
        else:
            out = nn.x * c.x + nn.y * (c.y - 1.5)
        if out < 0:
            f.normal_flip()
    bm.normal_update()
    # roof ribs and dents, pressed along the normals
    for v in bm.verts:
        p = b2g(v.co)
        up = max(0.0, min(1.0, (p.y - (Y1 + 0.08)) / 0.12))
        d = sum(_ridge(p.z, zr, 0.011, 0.035) for zr in RIBS) * up
        for (c, r, depth) in DENTS:
            q = (p - Vector(c)).length / r
            if q < 1:
                d -= depth * (1 - q * q) ** 2
        if d:
            v.co += v.normal * d
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    o = obj_from("Body", bm, ["bus_yellow", "bus_inner", "gasket"], sharp=50)
    thicken(o, T, bevel=0.009)
    o["crisp"] = False
    return o


def _drips():
    rnd = random.Random(4130)
    out = []
    for sx in (-1, 1):
        for z in ZS[1:-1] + [ZS[0]] * (sx < 0) + [ZS[-1]]:
            if rnd.random() < 0.8:
                out.append(("s", sx, z + rnd.uniform(-0.02, 0.02), Y0 - 0.01, rnd.uniform(0.18, 0.6), rnd.uniform(0.022, 0.045)))
    for x in (-0.95, -0.44, 0.44, 0.95, -0.36, 0.36):
        out.append(("r", 0, x, Y0 - 0.01, rnd.uniform(0.2, 0.55), rnd.uniform(0.02, 0.04)))
    for x in (-0.72, 0.72, 0.9):
        out.append(("r", 0, x, 1.4, rnd.uniform(0.2, 0.4), rnd.uniform(0.02, 0.035)))
    return out


DRIPS = []


def drip_f(p, n, widen):
    best = -1.0
    for (kind, sx, c, top, L, w) in DRIPS:
        if kind == "s" and (abs(n.x) < 0.5 or p.x * sx < 0):
            continue
        if kind == "r" and n.z < 0.5:
            continue
        if p.y > top + 0.01 or p.y < top - L:
            continue
        along = p.z if kind == "s" else p.x
        ww = w * widen * (1 - (top - p.y) / L) ** 0.7
        best = max(best, ww - abs(along - c - 0.008 * math.sin(p.y * 31 + c * 7)))
    return best


def paint_body(o):
    DRIPS[:] = _drips()
    body = ["bus_yellow"]
    side = lambda n: n.y < 0.6

    def bleach(p, n):
        return n.y - 0.6 + 0.32 * N3(p, 1.3, 7)

    def rails(p, n):
        if not side(n) or p.y > Y0:
            return -1.0
        return max(0.9 * w - abs(p.y - c) for (c, h, w) in RAILS)

    def algae(p, n):
        if n.y < 0.75:
            return -1.0
        return N3(p, 2.4, 31) - 0.3 + 0.3 * max(0.0, min(1.0, (p.z - 1.5) / 2.5)) - 0.25 * (p.x > 0)

    def sill(p, n, more):
        if not side(n):
            return -1.0
        a = (0.6 + 0.11 * N3(p, 2.2, 1) + 0.04 * N3(p, 7, 3) + more) - p.y
        arch = (0.075 + 0.04 * N3(p, 6, 5) + more) - abs(math.hypot(p.y - (AY - 0.02), p.z - ZB) - ARCH_R) if abs(p.x) > W - 0.3 else -1.0
        peel = (N3(p, 3.0, 11) - 0.43 + more * 1.4) if (0.78 < p.y < Y0 - 0.05 and abs(n.x) > 0.5) else -1.0
        return max(a, arch, peel)

    def roof_rust(p, n, more):
        return (N3(p, 4.0, 21) - 0.5 + more) if n.y > 0.8 else -1.0

    def stain(p, n):
        return max(sill(p, n, 0.06), drip_f(p, n, 1.9), roof_rust(p, n, 0.07))

    def rust(p, n):
        return max(sill(p, n, 0.0), drip_f(p, n, 1.0), roof_rust(p, n, 0.0))

    paint_rules(o, [("bus_fade", bleach, body),
                    ("frame", rails, body + ["bus_fade"]),
                    ("algae", algae, body + ["bus_fade"]),
                    ("bus_stain", stain, body + ["bus_fade", "frame"]),
                    ("rust", rust, body + ["bus_fade", "frame", "bus_stain"])], inner="bus_inner")


def paint_panel(o, foot=0.0, seed=0):
    """The body's wear on a separate yellow panel: bleached where it faces up, rust peeling through
    in patches and along its lower edge, each with a stain round it."""
    yel = ["bus_yellow"]

    def peel(p, n, more):
        a = N3(p, 3.4, 40 + seed) - 0.47 + more * 1.4
        low = (foot + 0.08 + 0.06 * N3(p, 5, 50 + seed) + more) - p.y if foot else -1.0
        return max(a, low)
    paint_rules(o, [("bus_fade", lambda p, n: n.y - 0.6 + 0.32 * N3(p, 1.3, 7), yel),
                    ("bus_stain", lambda p, n: peel(p, n, 0.06), yel + ["bus_fade"]),
                    ("rust", lambda p, n: peel(p, n, 0.0), yel + ["bus_fade", "bus_stain"])])


# ---- the planes the flat parts sit in: place(u, v, w), w into the body ---------------------------
def side_plane(sx):
    return lambda u, v, w: (sx * (W - w), v, u)


def front_plane(u, v, w):
    return (u, v, ZF + w)


def rear_plane(u, v, w):
    return (u, v, ZR - w)


def window(sx, z0, z1, state):
    pl = side_plane(sx)
    out = rrect(z0, z1, Y0, Y1, 0.06, n=3)
    frame_ring("Sash", out, pl, 0.007, 0.028, 0.026, "sash")
    pane = offset2d(out, 0.02)
    ym = (Y0 + Y1) / 2
    if state == "gone":
        return
    bar = rrect(z0 + 0.024, z1 - 0.024, ym - 0.018, ym + 0.018, 0.012)
    if state == "whole":
        slab("Pane", pane, pl, 0.015, 0.021, "city_glass")
        slab("SashBar", bar, pl, 0.008, 0.028, "sash")
    elif state == "down":    # the upper sash dropped inside the lower: the top half open
        slab("Pane", [(u, min(v, ym)) for (u, v) in pane], pl, 0.015, 0.021, "city_glass")
        slab("SashBar", bar, pl, 0.008, 0.028, "sash")
        lo = rrect(z0 + 0.03, z1 - 0.03, Y0 + 0.03, ym + 0.02, 0.03)
        slab("PaneDown", lo, pl, 0.042, 0.047, "city_glass")
        slab("SashBarDown", rrect(z0 + 0.03, z1 - 0.03, ym, ym + 0.03, 0.01), pl, 0.036, 0.055, "sash")
    elif state == "smash":   # jagged teeth left in the lower frame
        for (f0, f1, h) in ((0.0, 0.42, 0.19), (0.36, 0.7, 0.1), (0.64, 1.0, 0.21)):
            za, zb = z0 + 0.02 + (z1 - z0 - 0.04) * f0, z0 + 0.02 + (z1 - z0 - 0.04) * f1
            slab("Shard", [(za, Y0 + 0.01), (zb, Y0 + 0.01), (zb, Y0 + 0.04 + h * 0.4), (za + (zb - za) * 0.3, Y0 + 0.04 + h)], pl, 0.015, 0.021, "city_glass")


def windows():
    for sx in (-1, 1):
        bays = [(ZS[k] + 0.055, ZS[k + 1] - 0.055, k) for k in range(8)] + ([(ZF + 0.115, ZS[0] - 0.055, 8)] if sx < 0 else [])
        for (z0, z1, k) in bays:
            window(sx, z0, z1, ("whole", "down", "smash", "gone", "whole", "smash", "down", "gone", "whole")[(k * 2 + (1 if sx > 0 else 0)) % 9])
    # windshield: the driver's pane cracked, the other smashed
    frame_ring("Gasket", FRONT_HOLES[0], front_plane, 0.007, 0.028, 0.018, "gasket")
    frame_ring("Gasket", FRONT_HOLES[1], front_plane, 0.007, 0.028, 0.018, "gasket")
    slab("Windshield", offset2d(FRONT_HOLES[0], 0.01), front_plane, 0.014, 0.02, "city_glass")
    for (x, y, rl, ln) in ((-0.75, 2.05, 35, 0.16), (-0.5, 1.98, -50, 0.14), (-0.62, 2.1, 80, 0.08), (-0.4, 2.08, 12, 0.1)):
        bx("Crack", (x, y, ZF + 0.0105), (ln, 0.006, 0.0025), "bus_roof", roll=rl)
    for (f0, f1, h) in ((0.0, 0.35, 0.3), (0.3, 0.62, 0.14), (0.58, 1.0, 0.22)):
        xa, xb = 0.08 + 1.0 * f0, 0.08 + 1.0 * f1
        slab("Shard", [(xa, Y0 + 0.03), (xb, Y0 + 0.03), (xb, Y0 + 0.04 + h * 0.4), (xa + (xb - xa) * 0.4, Y0 + 0.04 + h)], front_plane, 0.014, 0.02, "city_glass")
    for x in (-0.85, -0.3):
        tb("Wiper", (x, Y0 + 0.05, ZF - 0.03), (x + 0.3, Y0 + 0.42, ZF - 0.012), 0.012, "frame", 6)
        tb("WiperPivot", (x, Y0 + 0.05, ZF - 0.05), (x, Y0 + 0.05, ZF + 0.01), 0.03, "frame_hi", 8)
    # rear windows: one glass, one painted over from inside
    for k, (a, b) in enumerate(REAR_WIN):
        hole = REAR_HOLES[k]
        frame_ring("Gasket", hole, rear_plane, 0.007, 0.028, 0.02, "gasket")
        slab("RearPane", offset2d(hole, 0.012), rear_plane, 0.014, 0.02, "city_glass" if k == 0 else "oil")


def end_dress():
    """Signs, eight-way lamps in their hoods, tail lamps, the emergency door, plates."""
    for (pl, z, sgn) in ((front_plane, ZF, -1), (rear_plane, ZR, 1)):
        plate("SignBack", rrect(-0.56, 0.56, Y1 + 0.1, Y1 + 0.34, 0.05), [], pl, 0.006, -0.022, "frame")
        plate("SignFace", rrect(-0.53, 0.53, Y1 + 0.125, Y1 + 0.315, 0.035), [], pl, -0.016, -0.03, "bus_plate")
        flip = (lambda u, v, w: pl(-u, v, w)) if sgn < 0 else pl
        text_mesh("SignInk", "SCHOOL BUS", 0.105, lambda u, v, w: flip(u, Y1 + 0.22 + v, -0.03 - w), 0.007, "frame")
        for sx in (-1, 1):
            xa, xb = (0.6, 1.0) if sgn < 0 else (0.6, 0.97)
            pod = rrect(min(sx * xa, sx * xb), max(sx * xa, sx * xb), Y1 + 0.1, Y1 + 0.34, 0.09, rb=0.05)
            plate("LampHood", pod, [], pl, 0.006, -0.05, "frame")
            for (x, mk) in ((0.7, "tank_band"), (0.88, "stop_red")):
                lens = [(0.0, 0.07), (0.012, 0.068), (0.026, 0.05), (0.034, 0.0)]
                revolve("WarnLamp", [(sgn * (0.045 + h), r) for (h, r) in lens], (sx * x, Y1 + 0.22, z), "z", mk, 16)
    # tail lamps, backup lamps and reflectors on the rear wall
    for sx in (-1, 1):
        for (x, y, r, mk) in ((0.66, 1.48, 0.075, "stop_red"), (0.86, 1.48, 0.075, "tank_band"), (0.86, 1.22, 0.05, "bus_roof"), (0.88, 0.82, 0.045, "stop_red")):
            revolve("TailBezel", [(-0.004, r + 0.02), (0.022, r + 0.02), (0.03, r + 0.008)], (sx * x, y, ZR), "z", "frame", 16)
            revolve("TailLamp", [(0.02, r), (0.034, r * 0.9), (0.042, r * 0.5), (0.045, 0.0)], (sx * x, y, ZR), "z", mk, 16)
    # the emergency door, hinged on its left edge, swung out, two windows in it
    at((-0.34, 0.0, ZR), yaw=-38)
    d = [(u + 0.34, v) for (u, v) in REAR_DOOR]
    dh = [rrect(0.1, 0.58, 1.74, 2.05, 0.05), rrect(0.1, 0.58, 1.18, 1.5, 0.05)]
    plate("RearDoor", d, dh, lambda u, v, w: (u, v, -w), -0.012, T, "bus_yellow")
    for (k, h) in enumerate(dh):
        frame_ring("Gasket", h, lambda u, v, w: (u, v, -w), -0.019, T + 0.007, 0.012, "gasket")
        slab("RearDoorPane", offset2d(h, 0.008), lambda u, v, w: (u, v, -w), 0.005, 0.011, "city_glass" if k == 0 else "oil")
    text_mesh("DoorInk", "EMERGENCY DOOR", 0.032, lambda u, v, w: (0.34 + u, 2.105 + v, 0.012 + w), 0.007, "frame")
    revolve("RearHandle", [(0.012, 0.02), (0.07, 0.02), (0.075, 0.0)], (0.56, 1.62, 0.0), "z", "chrome", 8)
    tb("RearHandle", (0.56, 1.62, 0.075), (0.4, 1.62, 0.075), 0.015, "chrome", 8)
    for y in (1.2, 2.05):
        rb("RearHinge", -0.03, 0.05, y - 0.05, y + 0.05, -0.03, 0.02, 0.012, "frame")
    at()
    rb("RearSill", -0.36, 0.36, YF - 0.06, YF + 0.0, ZR - 0.12, ZR + 0.012, 0.01, "frame_hi")
    plate("Plate", rrect(-0.75, -0.45, 0.79, 0.93, 0.015), [], lambda u, v, w: (u, v, ZR + 0.004 + w), -0.006, 0.006, "bus_roof")
    text_mesh("PlateInk", "4100 SB", 0.06, lambda u, v, w: (-0.6 + u, 0.86 + v, ZR + 0.01 + w), 0.007, "frame")
    # the bumper: a channel bar with rounded ends
    rb("RearBumper", -W - 0.02, W + 0.02, 0.5, 0.72, ZR - 0.02, ZR + 0.18, 0.07, "frame")
    for sx in (-0.7, 0.7):
        rb("BumperIron", sx - 0.04, sx + 0.04, 0.56, 0.66, ZR - 0.3, ZR - 0.02, 0.012, "frame_hi")


def side_dress():
    """Lettering, marker lamps and reflectors, the stop arm, the folding door, the mirrors."""
    for sx in (-1, 1):
        text_mesh("Letter", "SOOTY SHORES SCHOOLS", 0.105, lambda u, v, w, sx=sx: (sx * (W + w), 1.48 + v, 1.45 - sx * u), 0.007, "frame")
        text_mesh("Letter", "07", 0.14, lambda u, v, w, sx=sx: (sx * (W + w), 1.21 + v, (-1.9 if sx > 0 else 3.9) - sx * u), 0.007, "frame")
        for z in (ZF + 0.5, 1.2, ZR - 0.5):
            p = (sx * (W - 0.025), Y1 + 0.27, z)
            revolve("MarkerLamp", [(-0.03, 0.035), (0.03, 0.035), (0.045, 0.02), (0.05, 0.0)], p, "x", "tank_band", 12,
                    deform=None) if sx > 0 else revolve("MarkerLamp", [(0.03, 0.035), (-0.03, 0.035), (-0.045, 0.02), (-0.05, 0.0)], p, "x", "tank_band", 12)
        for z in (ZF + 0.3, ZR - 0.5):
            revolve("Reflector", [(0.0, 0.05), (sx * 0.016, 0.05), (sx * 0.02, 0.0)], (sx * (W - 0.004), 0.86, z), "x", "tank_band", 12)
    # the folding door: two leaves swung out on their hinges, each a frame round two panes
    rb("DoorPost", W - 0.05, W + 0.012, YS + 0.02, Y1 + 0.03, ZF + 0.045, ZF + 0.1, 0.02, "sash")
    rb("DoorPost", W - 0.05, W + 0.012, YS + 0.02, Y1 + 0.03, ZS[0] - 0.09, ZS[0] - 0.035, 0.02, "sash")
    for (zh, yw) in ((ZF + 0.08, 72), (ZS[0] - 0.07, -64)):
        at((W, 0.0, zh), yaw=yw)
        s = 1 if yw > 0 else -1
        pl = (lambda u, v, w, s=s: (w, v, s * u))
        leaf = rrect(0.02, 0.4, YS + 0.08, Y1 - 0.03, 0.03)
        holes = [rrect(0.08, 0.34, 1.62, 2.16, 0.04), rrect(0.08, 0.34, 0.82, 1.5, 0.04)]
        plate("DoorLeaf", leaf, holes, pl, -0.02, 0.02, "bus_yellow")
        for (k, h) in enumerate(holes):
            frame_ring("Gasket", h, pl, -0.027, 0.027, 0.01, "gasket")
            slab("DoorLeafPane", offset2d(h, 0.006), pl, -0.004, 0.004, "city_glass" if (k == 0 or yw > 0) else "oil")
        plate("DoorLeafSeal", rrect(0.395, 0.43, YS + 0.1, Y1 - 0.05, 0.012), [], pl, -0.027, 0.027, "rubber")
        at()
    # the stop arm, swung out on the driver's side
    tb("StopArmPivot", (-W + 0.01, 1.48, ZF + 0.6), (-W - 0.06, 1.48, ZF + 0.6), 0.05, "frame", 10)
    rb("StopArmBar", -W - 0.29, -W - 0.04, 1.455, 1.505, ZF + 0.588, ZF + 0.612, 0.008, "frame")
    oct_ = lambda r: [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    cx, cy, cz = -W - 0.53, 1.48, ZF + 0.6
    sp = lambda u, v, w: (cx - u, cy + v, cz + w)
    plate("StopSign", oct_(0.25), [], sp, -0.012, 0.012, "bus_roof")
    plate("StopFace", oct_(0.225), [], sp, -0.019, 0.019, "stop_red")
    text_mesh("StopInk", "STOP", 0.1, lambda u, v, w: (cx - u, cy + v, cz - 0.019 - w), 0.007, "bus_roof")
    text_mesh("StopInk", "STOP", 0.1, lambda u, v, w: (cx + u, cy + v, cz + 0.019 + w), 0.007, "bus_roof")
    for y in (1.68, 1.28):
        revolve("StopLamp", [(-0.015, 0.035), (-0.032, 0.03), (-0.038, 0.0)], (cx, y, cz), "z", "tank_band", 12)
        revolve("StopLamp", [(0.015, 0.035), (0.032, 0.03), (0.038, 0.0)], (cx, y, cz), "z", "tank_band", 12)
    # the big mirrors on the cab corners, the cross-view mirrors on the fenders
    for sx in (-1, 1):
        sweep_tube("MirrorArm", [(sx * (W - 0.06), 2.3, ZF + 0.04), (sx * (W + 0.14), 2.32, ZF - 0.1), (sx * (W + 0.3), 2.3, ZF - 0.25)], 0.016, "frame", 8)
        sweep_tube("MirrorArm", [(sx * (W - 0.06), 1.75, ZF + 0.04), (sx * (W + 0.14), 1.77, ZF - 0.1), (sx * (W + 0.3), 1.8, ZF - 0.25)], 0.016, "frame", 8)
        tb("MirrorArm", (sx * (W + 0.3), 1.78, ZF - 0.25), (sx * (W + 0.3), 2.32, ZF - 0.25), 0.014, "frame", 8)
        if sx < 0:
            at((sx * (W + 0.3), 2.05, ZF - 0.27), yaw=sx * 12)
            plate("Mirror", rrect(-0.1, 0.1, -0.19, 0.19, 0.05), [], lambda u, v, w: (u, v, w), -0.022, 0.022, "frame")
            plate("MirrorGlass", rrect(-0.085, 0.085, -0.175, 0.175, 0.04), [], lambda u, v, w: (u, v, w), -0.03, -0.016, "chrome")
            at()
        for (deg, mid) in ((142, (1.15, 1.45, -4.18)), (102, (1.2, 1.6, -4.0))):   # rooted 2 cm into the fender top
            a = math.radians(deg)
            foot = (sx * 1.0, AY + (ARCH_R + 0.09) * math.sin(a), ZA + (ARCH_R + 0.09) * math.cos(a))
            sweep_tube("MirrorArm", [foot, (sx * mid[0], mid[1], mid[2]), (sx * 1.3, 1.9, -4.3)], 0.016, "frame", 8)
        revolve("CrossMirror", [(0.0, 0.13), (-0.03, 0.15), (-0.07, 0.12), (-0.085, 0.0)], (sx * 1.3, 1.9, -4.28), "z", "chrome", 18)
        revolve("CrossMirrorBack", [(0.0, 0.0), (0.0, 0.135), (0.02, 0.1), (0.03, 0.0)], (sx * 1.3, 1.9, -4.28), "z", "frame", 18)


# ---- hood, fenders, grille, bumper -----------------------------------------------------------------
HOOD = [(ZF + 0.012, 0.97, 1.74, 0.22), (-3.0, 0.95, 1.7, 0.22), (-3.6, 0.9, 1.62, 0.21), (-4.12, 0.82, 1.48, 0.2)]


def hood_ring(z, hw, y1, rt, ins=0.0, y0=0.9):
    pts = rrect(-hw + ins, hw - ins, y0 + ins, y1 - ins, max(0.01, rt - ins), n=6, rb=max(0.01, 0.04 - ins))
    return [(x, y + 0.026 * (1 - (x / hw) ** 2) * (y > y1 - rt * 0.4), z) for (x, y) in pts]


def hood_at(z):
    for a, b in zip(HOOD, HOOD[1:]):
        if b[0] <= z <= a[0]:
            t = (a[0] - z) / (a[0] - b[0])
            t = t * t * (3 - 2 * t)
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 4))
    return HOOD[-1][1:]


def hood():
    rings = []
    z = HOOD[0][0]
    zs = [HOOD[0][0] - k * (HOOD[0][0] - HOOD[-1][0]) / 22 for k in range(23)]
    for z in zs:
        hw, y1, rt = hood_at(z)
        rings.append(hood_ring(z, hw, y1, rt))
    hw, y1, rt = HOOD[-1][1:]
    for k in range(1, 5):   # the rounded nose
        t = math.radians(22.5 * k)
        rings.append(hood_ring(HOOD[-1][0] - 0.07 * math.sin(t), hw, y1, rt, 0.07 * (1 - math.cos(t))))
    paint_panel(loft_rings("Hood", rings, "bus_yellow"), foot=0.9, seed=1)
    # the rubber seal where the hood meets the cowl, following the hood's crown
    z = ZF - 0.07
    hw, y1, rt = hood_at(z)
    seal = [(x * 1.004, 0.9 + (y - 0.9) * 1.004, z) for (x, y, _) in hood_ring(z, hw, y1, rt) if y > 0.97]
    seal = sorted(seal, key=lambda q: math.atan2(q[1] - 1.2, q[0]))
    sweep_tube("HoodSeal", seal, 0.012, "gasket", 8)
    for sx in (-1, 1):   # hood latches
        hw, _, _ = hood_at(-3.9)
        rb("HoodLatch", min(sx * (hw - 0.01), sx * (hw + 0.025)), max(sx * (hw - 0.01), sx * (hw + 0.025)), 1.12, 1.2, -3.95, -3.85, 0.012, "chrome")
    for sx in (-1, 1):   # louvered vents in the hood sides
        hw, _, _ = hood_at(-2.9)
        rb("HoodVent", sx * hw - 0.03, sx * hw + 0.008, 1.3, 1.5, -3.2, -2.6, 0.015, "frame") if sx > 0 else rb("HoodVent", sx * hw - 0.008, sx * hw + 0.03, 1.3, 1.5, -3.2, -2.6, 0.015, "frame")
        for k in range(4):
            bx("VentSlat", (sx * (hw + 0.008), 1.33 + k * 0.048, -2.9), (0.008, 0.012, 0.27), "bus_yellow", roll=sx * 20, r=0.004)
    # the grille in its chrome surround, set into the nose
    zn = HOOD[-1][0] - 0.07
    rb("GrilleSurround", -0.6, 0.6, 0.97, 1.41, zn - 0.05, zn + 0.04, 0.05, "chrome")
    rb("Grille", -0.53, 0.53, 1.03, 1.35, zn - 0.065, zn - 0.02, 0.025, "oil")
    for k in range(6):
        rb("GrilleBar", -0.52, 0.52, 1.05 + k * 0.052, 1.068 + k * 0.052, zn - 0.075, zn - 0.04, 0.008, "chrome")
    plate("Badge", rrect(-0.14, 0.14, 1.405, 1.465, 0.025), [], lambda u, v, w: (u, v, zn - w), -0.06, 0.012, "chrome")
    # headlamps in pods on the nose corners, turn lamps above
    for sx in (-1, 1):
        rb("LampPod", sx * 0.8 - 0.16, sx * 0.8 + 0.16, 0.98, 1.27, zn - 0.02, zn + 0.3, 0.07, "bus_yellow")
        revolve("Headlamp", [(0.0, 0.115), (-0.03, 0.115), (-0.04, 0.1), (-0.045, 0.0)], (sx * 0.8, 1.12, zn - 0.01), "z", "chrome", 20)
        revolve("HeadlampGlass", [(-0.04, 0.09), (-0.052, 0.07), (-0.058, 0.0)], (sx * 0.8, 1.12, zn - 0.01), "z", "oil" if sx > 0 else "bus_roof", 20)
        rb("TurnLamp", sx * 0.8 - 0.07, sx * 0.8 + 0.07, 1.27, 1.33, zn + 0.0, zn + 0.12, 0.025, "tank_band")


def fenders():
    for sx in (-1, 1):
        sec = rrect(0.72, 1.2, ARCH_R + 0.0, ARCH_R + 0.11, 0.05, n=3, rb=0.02)
        rings = []
        for k in range(23):
            a = math.radians(-12 + 204 * k / 22)
            rings.append([(sx * u, AY + v * math.sin(a), ZA + v * math.cos(a)) for (u, v) in sec])
        paint_panel(loft_rings("Fender", rings, "bus_yellow"), foot=0.45, seed=2 + sx)
        path = [(sx * 1.19, AY + (ARCH_R + 0.005) * math.sin(math.radians(a)), ZA + (ARCH_R + 0.005) * math.cos(math.radians(a))) for a in range(-10, 191, 8)]
        sweep_tube("FenderLip", path, 0.016, "frame", 8)
        # the step plate between the fender and the cab
        rb("FenderStep", min(sx * 0.95, sx * 1.2), max(sx * 0.95, sx * 1.2), 0.58, 0.64, ZA + 0.62, ZF + 0.015, 0.02, "frame_hi")
    # the front bumper, one end dropped
    bx("Bumper", (0.04, 0.6, -4.42), (1.2, 0.12, 0.065), "frame", yaw=4, roll=7, r=0.055)
    for (sx, y) in ((-1, 0.69), (1, 0.52)):
        bx("BumperIron", (sx * 0.5, y + 0.03, -4.26), (0.035, 0.04, 0.17), "frame_hi", r=0.01)
        sweep_tube("TowHook", [(sx * 0.5, y + 0.02, -4.43), (sx * 0.5, y - 0.1, -4.52), (sx * 0.5, y - 0.12, -4.42)], 0.025, "frame_hi", 8)
    plate("FrontPlate", rrect(-0.15, 0.15, -0.07, 0.07, 0.015), [], lambda u, v, w: (0.04 - u, 0.6 + v, -4.49 - w), -0.01, 0.006, "bus_roof")


# ---- wheels ----------------------------------------------------------------------------------------
TIRE = [(0.0, 0.27), (0.0, 0.4), (0.014, 0.46), (0.045, 0.495), (0.09, 0.5), (0.125, 0.5), (0.13, 0.486), (0.15, 0.486),
        (0.155, 0.5), (0.19, 0.5), (0.235, 0.495), (0.266, 0.46), (0.28, 0.4), (0.28, 0.27)]
TREAD = {k for k, (h, r) in enumerate(TIRE) if r >= 0.5}


def wheel(base, x, z, w, flat=True):
    """A flat truck tire on an axle along x (x .. x + w), squashed and bulging where it meets
    the ground; a white steel rim, a hub and lug nuts on its outer face."""
    s = math.copysign(1.0, w)
    xm = x + w / 2

    def squash(p, i, k):
        if not flat or p[1] > 0.17:
            return p
        f = (0.17 - p[1]) / (0.17 - (AY - WR))
        return (p[0] + (0.05 * f if p[0] > xm else -0.05 * f) * (abs(p[0] - xm) > 0.06), 0.17 - (0.17 - p[1]) * 0.83, p[2])
    prof = [(s * h * abs(w) / 0.28, r) for (h, r) in TIRE]
    revolve(base, prof, (x, AY, z), "x", "rubber", 32, deform=squash, mods=lambda i, k: (0.012 if (i // 2) % 2 and k in TREAD else 0.0))
    xo = x + w
    rim = [(-0.25, 0.0), (-0.25, 0.3), (-0.02, 0.3), (0.0, 0.315), (0.012, 0.305), (0.004, 0.285), (-0.035, 0.24), (-0.04, 0.16), (-0.03, 0.13), (-0.03, 0.0)]
    revolve(base + "Rim", [(s * h, r) for (h, r) in rim], (xo, AY, z), "x", "bus_roof", 32)
    revolve(base + "Hub", [(s * h, r) for (h, r) in ((-0.035, 0.0), (-0.035, 0.12), (0.03, 0.11), (0.06, 0.08), (0.075, 0.0))], (xo, AY, z), "x", "frame_hi", 20)
    for i in range(8):
        t = math.radians(i * 45 + 22.5)
        cy, cz = AY + 0.185 * math.sin(t), z + 0.185 * math.cos(t)
        revolve(base + "Lug", [(s * h, r) for (h, r) in ((-0.04, 0.0), (-0.04, 0.022), (-0.012, 0.022), (-0.004, 0.012), (0.0, 0.0))], (xo, cy, cz), "x", "chrome", 6)


def wheels():
    wheel("WheelFL", -0.82, ZA, -0.3)
    for sx in (-1, 1):
        wheel("WheelRO", sx * 0.86, ZB, sx * 0.28)
        wheel("WheelRI", sx * 0.52, ZB, sx * 0.28)
    # the front right corner on cinder blocks: brake drum and hub, the tire lying by
    revolve("BrakeDrum", [(0.0, 0.0), (0.0, 0.21), (0.12, 0.21), (0.14, 0.18), (0.14, 0.0)], (0.86, AY, ZA), "x", "rust", 20)
    revolve("HubStub", [(0.0, 0.0), (0.0, 0.1), (0.07, 0.09), (0.09, 0.0)], (1.0, AY, ZA), "x", "frame_hi", 14)
    for i in range(8):
        t = math.radians(i * 45)
        tb("Stud", (1.0, AY + 0.15 * math.sin(t), ZA + 0.15 * math.cos(t)), (1.05, AY + 0.15 * math.sin(t), ZA + 0.15 * math.cos(t)), 0.012, "chrome", 6)
    for (y, yw) in ((0.07, 8), (0.21, -84)):
        for dz in (-0.11, 0.11):
            bx("Cinder", (0.5 + (0.0 if yw > 0 else dz), y, ZA + (dz if yw > 0 else 0.0)), (0.2, 0.07, 0.1), "deck", yaw=yw, r=0.015)
    bx("CinderPost", (0.5, 0.33, ZA), (0.1, 0.05, 0.1), "card", yaw=20, r=0.012)
    revolve("TireLoose", [(h, r) for (h, r) in TIRE], (1.85, 0.0, -3.2), "y", "rubber", 32, mods=lambda i, k: (0.012 if (i // 2) % 2 and k in TREAD else 0.0))
    revolve("TireLooseRim", [(0.03, 0.0), (0.03, 0.3), (0.255, 0.3), (0.27, 0.315), (0.285, 0.3), (0.27, 0.24), (0.27, 0.0)], (1.85, 0.0, -3.2), "y", "bus_roof", 32)
    revolve("TireLooseHub", [(0.27, 0.0), (0.27, 0.12), (0.31, 0.1), (0.33, 0.0)], (1.85, 0.0, -3.2), "y", "frame_hi", 16)


# ---- inside and underneath -------------------------------------------------------------------------
def interior():
    rb("FloorPan", -W + 0.015, W - 0.015, YF - 0.07, YF, ZF + 0.03, ZR - 0.02, 0.01, "frame_hi")
    rb("AisleMat", -0.2, 0.2, YF - 0.005, YF + 0.012, ZF + 0.5, ZR - 0.15, 0.004, "rubber")
    for sx in (-1, 1):   # the wheel houses: humps in the floor under the rear benches
        x0, x1 = (0.46, W - 0.028) if sx > 0 else (-W + 0.028, -0.46)
        arc = [(ZB + (ARCH_R + 0.04) * math.cos(math.radians(a)), AY - 0.02 + (ARCH_R + 0.04) * math.sin(math.radians(a))) for a in range(0, 181, 15)]
        inner = [(ZB + (ARCH_R - 0.01) * math.cos(math.radians(a)), AY - 0.02 + (ARCH_R - 0.01) * math.sin(math.radians(a))) for a in range(180, -1, -15)]
        c_ = [(u, max(v, YS + 0.05)) for (u, v) in arc + inner]
        plate("WheelHouse", c_, [], lambda u, v, w: (w, v, u), x0, x1, "oil")
        end = [(ZB + (ARCH_R + 0.06) * math.cos(math.radians(a)), max(YS + 0.03, AY - 0.02 + (ARCH_R + 0.06) * math.sin(math.radians(a)))) for a in range(0, 181, 15)]
        xe = x0 if sx > 0 else x1
        plate("WheelHouseEnd", end, [], lambda u, v, w: (w, v, u), xe - 0.03 * sx, xe + 0.005 * sx, "oil")
    for k in range(8):
        z = -1.07 + k * 0.76
        for sx in (-1, 1):
            if sx > 0 and k == 0:
                continue
            x0, x1 = (0.24, W - 0.09) if sx > 0 else (-W + 0.09, -0.24)
            torn = (k, sx) in ((2, 1), (5, -1))
            rb("SeatCushion", x0, x1, YF + 0.36, YF + 0.5, z - 0.4, z + 0.02, 0.06, "seat_green")
            bx("SeatBack", ((x0 + x1) / 2, YF + 0.78, z + 0.08), ((x1 - x0) / 2, 0.36, 0.055), "seat_green", pitch=5, r=0.05)
            bx("SeatBackPan", ((x0 + x1) / 2, YF + 0.74, z + 0.137), ((x1 - x0) / 2 - 0.03, 0.3, 0.008), "frame_hi", pitch=5, r=0.004)
            for x in (x0 + 0.06, x1 - 0.06):
                tb("SeatLeg", (x, YF - 0.01, z - 0.2), (x, YF + 0.37, z - 0.2), 0.02, "frame", 8)
            tb("SeatRail", (x0 + 0.06, YF + 0.3, z - 0.2), (x1 - 0.06, YF + 0.3, z - 0.2), 0.016, "frame", 8)
            if torn:
                bx("SeatFoam", ((x0 + x1) / 2 + 0.1, YF + 0.505, z - 0.2), (0.16, 0.012, 0.1), "card", yaw=20, r=0.008)
    rb("DriverBase", -0.86, -0.42, YF - 0.01, YF + 0.34, ZF + 0.72, ZF + 1.12, 0.03, "frame")
    rb("DriverCushion", -0.9, -0.38, YF + 0.34, YF + 0.47, ZF + 0.62, ZF + 1.14, 0.06, "seat_green")
    bx("DriverBack", (-0.64, YF + 0.86, ZF + 1.16), (0.25, 0.42, 0.055), "seat_green", pitch=8, r=0.05)
    rb("Dash", -W + 0.03, 0.1, Y0 - 0.34, Y0 - 0.04, ZF + 0.02, ZF + 0.42, 0.06, "frame")
    rb("DashCluster", -0.86, -0.42, Y0 - 0.06, Y0 + 0.05, ZF + 0.2, ZF + 0.4, 0.03, "frame_hi")
    tb("SteerColumn", (-0.64, Y0 - 0.2, ZF + 0.36), (-0.64, Y0 + 0.02, ZF + 0.6), 0.03, "frame", 10)
    ring = [(-0.64 + 0.22 * math.cos(math.radians(a)), Y0 + 0.02 + 0.22 * math.sin(math.radians(a)) * 0.75, ZF + 0.6 - 0.22 * math.sin(math.radians(a)) * 0.66) for a in range(0, 360, 20)]
    sweep_tube("SteerRim", ring, 0.018, "frame", 8, closed=True)
    for t in (math.radians(90), math.radians(210), math.radians(330)):
        tb("SteerSpoke", (-0.64, Y0 + 0.02, ZF + 0.6), (-0.64 + 0.22 * math.cos(t), Y0 + 0.02 + 0.22 * math.sin(t) * 0.75, ZF + 0.6 - 0.22 * math.sin(t) * 0.66), 0.012, "frame_hi", 8)
    tb("GearStick", (-0.25, YF, ZF + 0.6), (-0.2, YF + 0.55, ZF + 0.52), 0.014, "frame", 8)
    revolve("GearKnob", [(0.0, 0.0), (0.0, 0.025), (0.03, 0.032), (0.055, 0.0)], (-0.2, YF + 0.54, ZF + 0.52), "y", "frame_hi", 12)
    tb("Stanchion", (0.32, YF, ZS[0] + 0.02), (0.32, Y1 + 0.42, ZS[0] + 0.02), 0.02, "chrome", 10)
    tb("GrabRail", (0.32, YF + 0.95, ZS[0] + 0.02), (W - 0.02, YF + 0.95, ZS[0] + 0.02), 0.018, "chrome", 10)
    rb("DoorWell", 0.34, W - 0.02, YS + 0.02, YF - 0.02, ZF + 0.07, ZS[0] - 0.06, 0.02, "frame_hi")
    for k in range(2):
        e = 0.03 * k
        rb("Step", 0.36 + 0.3 * k, W - 0.03 - e, YS + 0.04, YS + 0.2 + 0.2 * k, ZF + 0.09 + e, ZS[0] - 0.08 - e, 0.02, "frame")
        rb("StepTread", 0.39 + 0.3 * k, W - 0.06 - e, YS + 0.195 + 0.2 * k, YS + 0.21 + 0.2 * k, ZF + 0.14 + e, ZS[0] - 0.13 - e, 0.006, "rubber")


def underneath():
    for sx in (-0.45, 0.45):
        rb("FrameRail", sx - 0.05, sx + 0.05, 0.62, 0.84, -4.3, ZR - 0.05, 0.02, "frame")
        for (zc, ln) in ((ZA, 0.6), (ZB, 0.75)):
            bx("LeafSpring", (sx * 1.35, AY + 0.1, zc), (0.04, 0.035, ln), "frame_hi", r=0.012)
            for dz in (-ln + 0.05, ln - 0.05):
                bx("SpringHanger", (sx * 1.35, 0.62, zc + dz), (0.03, 0.09, 0.04), "frame", r=0.008)
            rb("SpringPad", sx * 1.35 - 0.06, sx * 1.35 + 0.06, AY + 0.0, AY + 0.07, zc - 0.09, zc + 0.09, 0.012, "frame")
    for z in (-3.9, -2.6, -0.8, 1.0, 3.7):
        rb("CrossMember", -0.46, 0.46, 0.66, 0.78, z - 0.04, z + 0.04, 0.012, "frame_hi")
    for z in (-1.6, 0.2, 1.8, 3.6):
        rb("FloorJoist", -W + 0.04, W - 0.04, 0.84, 0.925, z - 0.03, z + 0.03, 0.012, "frame")
    revolve("AxleFront", [(0.0, 0.0), (0.0, 0.06), (1.86, 0.06), (1.86, 0.0)], (-1.0, AY, ZA), "x", "frame", 12)
    revolve("AxleRear", [(0.0, 0.0), (0.0, 0.075), (1.48, 0.075), (1.48, 0.0)], (-0.74, AY, ZB), "x", "frame", 12)
    revolve("Diff", [(-0.26, 0.0), (-0.26, 0.12), (-0.05, 0.19), (0.12, 0.2), (0.22, 0.14), (0.24, 0.0)], (0.0, AY, ZB), "z", "frame_hi", 16)
    tb("DriveShaft", (0.0, 0.62, -2.2), (0.0, AY + 0.02, ZB - 0.26), 0.04, "frame_hi", 10)
    rb("Gearbox", -0.2, 0.2, 0.5, 0.86, -2.9, -2.2, 0.07, "frame_hi")
    rb("OilPan", -0.24, 0.24, 0.44, 0.9, -4.0, -2.9, 0.08, "frame")
    drum("FuelTank", (-0.86, 0.66, 0.2), (-0.86, 0.66, 1.5), 0.2, "frame_hi", n=16, dome=0.08)
    for z in (0.45, 1.25):
        tb("TankStrap", (-0.86, 0.87, z), (-0.86, 0.455, z), 0.025, "frame", 6)
    sweep_tube("Exhaust", [(0.3, 0.6, -2.8), (0.3, 0.58, 0.3)], 0.045, "rust", 10)
    drum("Muffler", (0.3, 0.58, 0.3), (0.3, 0.58, 1.3), 0.11, "rust", n=14, dome=0.06)
    sweep_tube("Exhaust", [(0.3, 0.58, 1.3), (0.32, 0.58, 1.6), (0.75, 0.6, 3.6), (0.78, 0.56, ZR + 0.1)], 0.045, "rust", 10)
    rb("BatteryBox", 0.62, W - 0.06, 0.56, 0.92, -1.2, -0.5, 0.03, "frame")
    for sx in (-1, 1):
        bx("Mudflap", (sx * 0.92, 0.42, ZB + 0.72), (0.2, 0.26, 0.012), "rubber", pitch=4, r=0.008)
        bx("MudflapBar", (sx * 0.92, 0.7, ZB + 0.72), (0.21, 0.025, 0.02), "frame", r=0.008)
    for (z, open_) in ((-0.4, True), (2.9, False)):   # roof hatches
        rb("HatchCurb", -0.36, 0.36, YR - 0.022, YR + 0.06, z - 0.36, z + 0.36, 0.03, "frame_hi")
        if open_:
            bx("HatchLid", (0.0, YR + 0.2, z + 0.16), (0.37, 0.024, 0.37), "bus_roof", pitch=-32, r=0.022)
            tb("HatchStay", (0.3, YR + 0.05, z - 0.2), (0.3, YR + 0.33, z - 0.12), 0.012, "frame", 6)
        else:
            rb("HatchLid", -0.39, 0.39, YR + 0.05, YR + 0.1, z - 0.39, z + 0.39, 0.022, "bus_roof")


# ---- ivy over the back corner ----------------------------------------------------------------------
def ivy(body):
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(body, dg)
    rnd = random.Random(4110)
    bms = {k: bmesh.new() for k in ("leaf_dk", "leaf", "leaf_lt")}

    bad = {i for i, m in enumerate(body.data.materials) if m.name in ("bk_gasket", "bk_bus_inner")}

    def snap(p):
        loc, nrm, i, _ = tree.find_nearest(g2b(p))
        if loc is None or body.data.polygons[i].material_index in bad:   # not on the rubber of an opening
            return (None, None)
        return (b2g(loc), b2g(nrm).normalized())

    def leaf(p, n, size):
        t1 = n.cross(Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))).normalized()
        t2 = n.cross(t1)
        a = rnd.uniform(0, 2 * math.pi)
        u = t1 * math.cos(a) + t2 * math.sin(a)
        v = n.cross(u)
        lift = math.radians(rnd.uniform(15, 35))
        fwd = (u * math.cos(lift) + n * math.sin(lift))
        out = []
        for (s, q) in ((0.0, 0.0), (0.35, 0.42), (0.55, 0.62), (0.75, 0.35), (1.0, 0.0)):   # a lobed blade, tip at s = 1
            out.append((s, q))
        pts = [(s, q) for (s, q) in out] + [(s, -q) for (s, q) in reversed(out[1:-1])]
        bm = bms[rnd.choice(("leaf_dk", "leaf", "leaf", "leaf_lt"))]
        base = p + n * 0.004 - fwd * size * 0.12
        top = [bm.verts.new(g2b(base + fwd * s * size + v * q * size * 0.7 + n * (0.004 + 0.01 * math.sin(math.pi * s)))) for (s, q) in pts]
        bot = [bm.verts.new(g2b(base + fwd * s * size + v * q * size * 0.7 - n * 0.002)) for (s, q) in pts]
        bm.faces.new(top)
        bm.faces.new(bot[::-1])
        for (i, j) in ((0, 1), (len(pts) - 1, 0)):   # a closed edge at the stem; the blade's rim is paper thin
            bm.faces.new((top[i], bot[i], bot[j], top[j]))

    starts = [((-W - 0.02, 0.0, 4.35), (0.0, 1.0, 0.06), 30), ((-W - 0.02, 0.0, 3.55), (0.0, 1.0, 0.25), 24),
              ((-0.95, 0.0, ZR + 0.02), (0.15, 1.0, 0.0), 22), ((-0.55, 0.0, ZR + 0.02), (-0.2, 1.0, 0.0), 16)]
    for (s, d, n_) in starts:
        h0, n0 = snap(Vector((s[0], YS + 0.08, s[2])))
        if h0 is None:
            continue
        p = h0 + n0 * 0.014
        d = Vector(d).normalized()
        path = [Vector((p.x, 0.0, p.z)), Vector((p.x, (YS + 0.08) * 0.5, p.z)), p.copy()]
        for y in (0.12, 0.3, 0.45):   # leaves on the hanging stem
            for sg in (-1, 1):
                leaf(Vector((p.x, y + 0.03 * sg, p.z)), n0, rnd.uniform(0.06, 0.09))   # based on the stem itself
        for k in range(n_):
            q = p + d * 0.085 + Vector((rnd.uniform(-0.03, 0.03), 0.0, rnd.uniform(-0.03, 0.03)))
            hit, nrm = snap(q)
            if hit is None or hit.y > YR + 0.05:
                break
            p = hit + nrm * 0.014
            if p.y < 0.03:
                p.y = 0.03
            path.append(p.copy())
            if p.y > Y1 + 0.2:   # over the shoulder: on across the roof
                d = Vector((0.6, 0.15, 0.4)).normalized()
            for _ in range(2 + (k % 2)):
                o_ = p + Vector((rnd.uniform(-0.07, 0.07), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.07, 0.07)))
                h2, n2 = snap(o_)
                if h2 is not None and h2.y > 0.05:
                    leaf(h2, n2, rnd.uniform(0.07, 0.11))
        if len(path) > 2:
            sweep_tube("IvyVine", path, 0.011, "root", 6, r1=0.006)
    for k, bm in bms.items():
        if bm.faces:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            obj_from("LeafIvy", bm, [k], sharp=25)
        else:
            bm.free()


def ground():
    rnd = random.Random(4100)
    for (x, z, sd) in ((-1.4, 2.6, 1), (1.36, 3.4, 2), (-1.4, -3.3, 3), (0.4, -4.75, 4), (1.5, -0.4, 5), (-1.36, 0.6, 6), (0.9, 4.95, 7), (0.2, 1.2, 8)):
        tuft("Weeds", (x, 0.0, z), 0.34, 4120 + sd)
    for k in range(14):
        ob("GlassBit", (rnd.choice((-1.5, 1.55)) + rnd.uniform(-0.2, 0.2), 0.02, rnd.uniform(-2.2, 4.0)), (rnd.uniform(0.02, 0.05), 0.02, rnd.uniform(0.015, 0.04)), "city_glass", yaw=rnd.uniform(0, 180))


def build_bus():
    body = skin()
    paint_body(body)
    windows()
    end_dress()
    side_dress()
    hood()
    fenders()
    wheels()
    interior()
    underneath()
    ivy(body)
    ground()
    col_parts([box_pts(-W, W, 0.3, YR, ZF, ZR + 0.1), box_pts(-1.0, 1.0, 0.3, 1.72, -4.5, ZF),
               box_pts(-1.15, 1.15, 0.0, 0.5, ZB - 0.5, ZB + 0.5), box_pts(-1.15, 1.15, 0.0, 0.5, ZA - 0.5, ZA + 0.5)])
