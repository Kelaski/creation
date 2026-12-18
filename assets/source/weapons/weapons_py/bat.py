# The bat (keter, 2026-12-15: shape B, saw blade). A wooden bat somebody sawed a slot through and slid a
# circular saw blade into: it turns on a bolt between two bent steel cheeks, and a steel clamp at each
# end of the slot keeps the wood from splitting further. Where it split anyway, wire is wound round it.
# Leather strap on the handle, taped off, a few nails, a bottle cap and somebody's dog tag on the knob.
# References: creation-reference weapons/bat (bats, broken bats, trench clubs; none is copied).
# What the game relies on stays put: the hold at the origin, the tip (Muzzle), the bat along -z.
COLORS.update({
    "bt_wood": (0.56, 0.335, 0.145), "bt_wood_lt": (0.70, 0.47, 0.235), "bt_wood_dk": (0.33, 0.165, 0.06), "bt_grime": (0.16, 0.085, 0.04),
    "bt_split": (0.10, 0.05, 0.025), "bt_ring": (0.36, 0.19, 0.075), "bt_red": (0.60, 0.07, 0.045), "bt_red_dk": (0.36, 0.035, 0.025), "bt_cream": (0.74, 0.66, 0.48),
    "bt_blade": (0.20, 0.205, 0.22), "bt_shine": (0.42, 0.43, 0.45), "bt_iron": (0.125, 0.128, 0.142), "bt_band": (0.21, 0.215, 0.23), "bt_nail": (0.21, 0.205, 0.205),
    "bt_nut": (0.30, 0.305, 0.315), "bt_wire": (0.17, 0.155, 0.145), "bt_cap": (0.10, 0.22, 0.42), "bt_tag": (0.36, 0.37, 0.385), "bt_stamp": (0.10, 0.10, 0.105),
})
METAL |= {"bt_blade", "bt_shine", "bt_iron", "bt_band", "bt_nail", "bt_nut", "bt_wire", "bt_tag", "bt_stamp"}

BAT_BZ, BAT_R0, BAT_R1 = -0.655, 0.0945, 0.1120        # the blade's middle, the foot and the tip of its teeth
BAT_TEETH = 24
BAT_SLOT = (-0.7700, -0.5400)
BAT_WOOD = [(-0.790, 0.0470), (-0.700, 0.0480), (-0.560, 0.0480), (-0.500, 0.0455), (-0.400, 0.0345), (-0.280, 0.0250), (-0.160, 0.0208), (-0.020, 0.0200),
            (0.018, 0.0215), (0.032, 0.0270), (0.0385, 0.0322), (0.046, 0.0338), (0.0535, 0.0315), (0.058, 0.0240), (0.0595, 0.0120)]
BAT_NAILS = ((198, -0.512, 0.034, 0.0), (342, -0.498, 0.036, 6.0), (262, -0.478, 0.032, 0.0), (48, -0.462, 0.030, -5.0))


def bat_r(z):
    return pchip([a for a, _ in BAT_WOOD], [b for _, b in BAT_WOOD], z)


def _bat_hub(q):
    return math.hypot(q.p[1], q.p[2] - BAT_BZ)


def _bat_stripe(q, z0, z1):
    """Over 0 inside a hand-painted stripe, its edges a little uneven."""
    return (0.5 * (z1 - z0) - abs(q.p[2] - 0.5 * (z0 + z1)) + 0.0008 * grain(q.p, 90, 3)) * 120.0


def _bat_red(q):
    return max(_bat_stripe(q, -0.4300, -0.3780), _bat_stripe(q, -0.3600, -0.3480))


def _bat_iron(o, scuff=0.0, rust=0.0):
    """Painted-over scrap steel: rubbed along its edges, rust creeping out of corners and from bolts."""
    return [("sg_scuff", lambda q: q.edge * 1.1 + 0.45 * grain(q.p, 46, o, 24) - 0.62 + scuff), ("bt_shine", lambda q: q.edge * 1.5 + 0.4 * grain(q.p, 80, o + 9, 40) - 1.02 + scuff),
            ("sg_rust", lambda q: 1.0 * min(q.nook, 0.7) + 0.6 * grain(q.p, 34, o + 4, 20) - 0.62 + rust), ("sg_rust_dk", lambda q: 1.0 * min(q.nook, 0.7) + 0.6 * grain(q.p, 34, o + 4, 20) - 0.86 + rust)]


WEAR.update({
    "bt_wood": [
        ("bt_wood_lt", lambda q: 0.8 * grain(q.p, 62, 3, 5) - 0.16),
        ("bt_wood_dk", lambda q: 0.95 * grain(q.p, 85, 14, 5) - 0.38),
        # year rings in the cupped end
        ("bt_ring", lambda q: math.sin(math.hypot(q.p[0], q.p[1]) * 1250 + 0.9 * grain(q.p, 45, 2)) - 0.35 if q.p[2] < -0.779 and q.n[2] < -0.6 else -1.0),
        ("bt_red", lambda q: -1.0 if LITE else _bat_red(q)),
        ("bt_red_dk", lambda q: -1.0 if LITE else min(_bat_red(q), 0.8 * grain(q.p, 30, 5, 10) - 0.34)),
        ("bt_wood", lambda q: -1.0 if LITE else min(_bat_red(q), 0.85 * grain(q.p, 34, 23, 12) + 0.25 * grain(q.p, 110, 7) - 0.36)),
        ("bt_wood_lt", lambda q: q.edge * 1.2 + 0.5 * grain(q.p, 44, 9, 18) - 0.74),
        # dirt: by the clamps and the strap, and where a hand slides up
        ("bt_grime", lambda q: 0.55 * grain(q.p, 34, 19, 12) + 1.0 * min(q.nook, 0.7) - 0.60),
    ],
    "bt_red": [("bt_red_dk", lambda q: 0.8 * grain(q.p, 30, 5, 10) - 0.34), ("bt_wood", lambda q: 0.85 * grain(q.p, 34, 23, 12) - 0.46)],
    "bt_blade": [
        ("sg_rust", lambda q: 0.75 * grain(q.p, 30, 4) + 0.33 - abs(_bat_hub(q) - 0.068) * 18),
        ("sg_rust_dk", lambda q: 0.75 * grain(q.p, 30, 4) + 0.06 - abs(_bat_hub(q) - 0.064) * 17),
        ("bt_shine", lambda q: (_bat_hub(q) - 0.0975) * 60 + 0.35 * grain(q.p, 60, 8)),
    ],
    "bt_iron": _bat_iron(3.0),
    "bt_band": _bat_iron(21.0, scuff=-0.06, rust=0.04),
    "bt_nail": [("sg_rust", lambda q: 0.9 * grain(q.p, 50, 6) + 0.5 * min(q.nook, 0.7) - 0.34), ("bt_shine", lambda q: q.edge * 1.0 + 0.4 * grain(q.p, 70, 2) - 0.74)],
    "bt_nut": [("sg_rust", lambda q: 0.9 * min(q.nook, 0.7) + 0.6 * grain(q.p, 60, 6) - 0.50), ("bt_shine", lambda q: q.edge * 1.1 + 0.4 * grain(q.p, 70, 2) - 0.66)],
    "bt_wire": [("sg_rust", lambda q: 0.9 * grain(q.p, 50, 6) - 0.26)],
    "bt_cap": [("bt_cream", lambda q: 0.0058 * 260 - 260 * math.hypot(*_bat_cap(q))), ("sg_scuff", lambda q: q.edge * 1.0 + 0.5 * grain(q.p, 90, 4) - 0.50), ("sg_rust", lambda q: 0.9 * grain(q.p, 80, 9) + 0.4 * min(q.nook, 0.6) - 0.56)],
    "bt_tag": [("bt_stamp", lambda q: _bat_letters(q)), ("sg_scuff", lambda q: 0.8 * grain(q.p, 60, 6) - 0.42), ("sg_rust", lambda q: 0.8 * min(q.nook, 0.7) + 0.6 * grain(q.p, 60, 9) - 0.62)],
})

PART_INFO["bat"] = {
    "Blade": ((0.0, 0.0, BAT_BZ), "spins freely either way about its bolt (the x axis) in the slot", True),
    "Tag": ((0.0, 0.0, 0.0782), "swings about the eye screw in the knob (x and y axes, up to 60 degrees)", False),
    "Fixed_Wood": (None, "the bat itself: slotted barrel, crack, stripes, knob", False),
    "Fixed_Cage": (None, "the two steel cheeks with their bolts, the blade's axle and the two clamps", False),
    "Fixed_Nails": (None, "the nails hammered through behind the blade, and the bottle cap", False),
    "Fixed_Wire": (None, "the wire wound round the split", False),
    "Fixed_Grip": (None, "the leather strap, its tape and tacks", False),
    "Fixed_Eye": (None, "the eye screw in the knob that the tag hangs from", False),
}

BAT_CAP_AT, BAT_CAP_Z = math.radians(136), -0.325      # where the bottle cap sits


def _bat_cap(q):
    """Where q lies on the bottle cap's face: (round the bat, along it) from its middle."""
    n = Vector((math.cos(BAT_CAP_AT), math.sin(BAT_CAP_AT)))
    return (-q.p[0] * n.y + q.p[1] * n.x, q.p[2] - BAT_CAP_Z)


def _bat_letters(q):
    """Four rows of stamped marks on the tag."""
    row = (q.p[2] - 0.1090) / 0.0065
    if abs(q.n[0]) < 0.8 or row < 0 or row >= 4 or abs(q.p[1]) > 0.0085:
        return -1.0
    return min(0.22 - abs(row % 1.0 - 0.5), 0.30 - abs((q.p[1] / 0.0030 + 0.37 * int(row)) % 1.0 - 0.5)) * 4


# ---- pieces along any direction -------------------------------------------------------------------
def _bat_fr(d):
    d = Vector(d).normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    return d, u, d.cross(u)


def _bat_stud(c, d, prof, mk, sides=14, bend=0.0, from_h=0.05, fine=0.008, edge=0.45, **kw):
    """A turned part along any direction: prof [(h, r)] from c along d, curling toward z past from_h."""
    c = Vector(c)
    d, u, v = _bat_fr(d)
    crisp = sides <= 8
    sides = sides if crisp else few(sides, 5, 0.5)
    rings = []
    for (h, r) in prof:
        o = c + d * h + Vector((0, 0, 1)) * (bend * max(0.0, h - from_h) ** 2)
        rings.append([tuple(o + u * (max(r, 1e-4) * math.cos(2 * math.pi * i / sides)) + v * (max(r, 1e-4) * math.sin(2 * math.pi * i / sides))) for i in range(sides)])
    keep(loft_rings("Stud", rings, mk, sharp=30 if crisp else 180), fine=fine, edge=edge, **kw)


def _bat_nut(c, d, r, h, stud=0.0, mk="bt_nut", **kw):
    """A hex nut (or bolt head), its corners turned down, with the bolt's end showing."""
    d1 = Vector(d).normalized()
    _bat_stud(c, d, [(0, 0), (0, r * 0.93), (0.0007, r), (h - 0.0012, r), (h, r * 0.86), (h, 0)], mk, sides=6, edge=0.55, **kw)
    if stud:
        _bat_stud(tuple(Vector(c) + d1 * (h - 0.0008)), d, [(0, 0), (0, stud), (0.0042, stud), (0.0054, stud - 0.0011), (0.0054, 0)], "sg_scuff", sides=18, **kw)


def _bat_nail(ang, z, out, bend):
    """Hammered right through: the head flat on one side, the point out of the other."""
    t, R = math.radians(ang), bat_r(z)
    d, c = Vector((math.cos(t), math.sin(t), 0.06 * math.sin(ang))).normalized(), (0, 0, z)
    _bat_stud(c, d, [(-R - 0.0026, 0.0), (-R - 0.0026, 0.0062), (-R - 0.0019, 0.0075), (-R - 0.0006, 0.0078), (-R + 0.0016, 0.0074), (-R + 0.0016, 0.0)], "bt_nail", sides=20)
    n = few(9, 3, 0.4)
    _bat_stud(c, d, [(R - 0.006, 0.0), (R - 0.006, 0.0031)] + [(R - 0.006 + (out - 0.006) * k / n, 0.0031) for k in range(1, n + 1)] + [(R + out - 0.0060, 0.0026), (R + out, 0.0002)],
              "bt_nail", sides=16, bend=bend, from_h=R + 0.008)


def _bat_wrap(z0, z1, mk, pitch, up, under=0.0010, lean=1, fine=0.009, edge=0.6):
    """Strap or tape wound round the handle, each turn lapping over the last."""
    n, sides = few(int((z1 - z0) / 0.0017), 6, 0.34), few(56, 12, 0.36)
    rings = []
    for k in range(n + 1):
        z = z0 + (z1 - z0) * k / n
        e = min(1.0, min(k, n - k) / 2.0)
        rg = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            t = ((z + lean * pitch * a / (2 * math.pi)) / pitch) % 1.0
            r = bat_r(z) - 0.0004 + (under + 0.0004) * e + up * min(t / 0.86, (1 - t) / 0.14) * e
            rg.append((r * math.cos(a), r * math.sin(a), z))
        rings.append(rg)
    keep(loft_rings("Wrap", rings, mk, sharp=180), fine=fine, edge=edge)


def _bat_clamp(z, w=0.0085, t=0.0024, mk="bt_band"):
    """A steel band pulled tight round the barrel by a bolt through its two ears."""
    R0, R = min(bat_r(z - w), bat_r(z + w)) - 0.0006, max(bat_r(z - w), bat_r(z + w))
    keep(ring([(z - w, R0)] + lip(z - w, z + w, R + t, 0.0009, 3) + [(z + w, R0), (z - w, R0)], (0, 0, 0), mk, sides=72), fine=0.009, edge=0.4)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.0018, s * 0.0044))
        poly = fillet([(z - w + 0.0004, R - 0.001), (z + w - 0.0004, R - 0.001), (z + w - 0.0004, R + 0.0150), (z - w + 0.0004, R + 0.0150)], [0, 0, 0.0055, 0.0055], 6)
        keep(side_plate(poly, x0, x1, mk), bevel=0.0008, seg=2, fine=0.006, edge=0.4)
    shim = fillet([(z - w + 0.0008, R + 0.0010), (z + w - 0.0008, R + 0.0010), (z + w - 0.0008, R + 0.0146), (z - w + 0.0008, R + 0.0146)], [0, 0, 0.0050, 0.0050], 6)
    keep(side_plate(shim, -0.0020, 0.0020, "sg_rubber"), fine=0.02, edge=0.2)       # a strip of tire between the ears
    y = R + 0.0063
    _bat_nut((0.0042, y, z), (1, 0, 0), 0.0058, 0.0048, stud=0.0030)
    _bat_nut((-0.0042, y, z), (-1, 0, 0), 0.0058, 0.0042)
    _bat_stud((-0.0060, y, z), (1, 0, 0), [(0, 0), (0, 0.0030), (0.0120, 0.0030), (0.0120, 0)], "sg_scuff", sides=16, own=True)


def _bat_body():
    """The turned wood: a cupped end like a real bat's, the barrel, the handle and its knob."""
    z0, r0 = BAT_WOOD[0]
    e, rc, dc = 0.0065, 0.0290, 0.0095
    m, c, n = few(18, 5, 0.3), few(8, 3, 0.4), few(84, 22, 0.3)
    prof = [(z0 + dc * (1 - (k / m) ** 2) ** 1.5, rc * k / m) for k in range(m)] + [(z0 + 0.0002, rc + 0.0012), (z0, rc + 0.0040)]
    prof += [(z0 + e * (1 - math.cos(math.pi / 2 * k / c)), r0 - e * (1 - math.sin(math.pi / 2 * k / c))) for k in range(c + 1)]
    zs = [z0 + e + (0.020 - z0 - e) * k / n for k in range(1, n + 1)] + [0.020 + 0.0395 * k / few(20, 8, 0.5) for k in range(1, few(20, 8, 0.5) + 1)]
    prof += [(z, bat_r(z)) for z in zs]
    body = turned(prof + [(0.0597, 0.0)], (0, 0, 0), "bt_wood", sides=76)
    cuts = [obox("Cut", (0, 0, sum(BAT_SLOT) / 2), (0.0030, 0.08, (BAT_SLOT[1] - BAT_SLOT[0]) / 2), "bt_split")]
    if not LITE:
        cuts += [_bat_crack(-0.5445, -0.4340, 90, 0.0024, 0.014, 3.0), _bat_crack(-0.5000, -0.4080, 236, 0.0016, 0.007, 7.0), _bat_crack(0.024, 0.0570, 20, 0.0009, 0.006, 5.0)]
    return carve(body, cuts)


def _bat_crack(z0, z1, ang, w, deep, seed):
    """A zigzag split following the grain, from the slot's end toward the handle."""
    n, t = 12, math.radians(ang)
    up, dn = [], []
    for k in range(n + 1):
        z, h = z0 + (z1 - z0) * k / n, w * (math.sin(math.pi * (0.12 + 0.88 * k / n)) if k < n else 0.0) + 0.00015
        m = 0.0060 * noise.noise(Vector((k * 0.8, seed, 0))) * min(1.0, k / 3)
        up.append((z, m + h))
        dn.append((z, m - h))
    N, T = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0))
    R = min(bat_r(z0), bat_r(z1))
    return plate("Cut", up + dn[::-1], [], lambda u, v, ww: tuple(N * ww + T * v + Vector((0, 0, u))), R - deep, R + 0.03, "bt_split")


def _bat_blade():
    """The saw blade: hooked teeth with rounded gullets, relief cuts ending in drilled holes."""
    poly, rad = [], []
    st = 2 * math.pi / BAT_TEETH
    for k in range(BAT_TEETH):
        short = {5: 0.45, 17: 0.65}.get(k, 1.0)       # two teeth broken off short
        tip = BAT_R0 + (BAT_R1 - BAT_R0) * short
        for (f, r, rr) in ((0.00, tip, 0.0), (0.11, tip - 0.0010, 0.0006), (0.50, BAT_R0 + 0.0045 * short, 0.004), (0.74, BAT_R0 - 0.0040, 0.0038), (0.93, BAT_R0 - 0.0015, 0.0030)):
            a = st * (k + f)
            poly.append((BAT_BZ + r * math.cos(a), r * math.sin(a)))
            rad.append(rr)
    holes = [circle((BAT_BZ, 0.0), 0.0079, 24)]
    for k in range(6):                                   # relief cuts: a drilled hole opening into a slot
        a = st * (4 * k + 2.2)
        w = 0.0017                                       # half the slot's width
        a0 = math.degrees(math.asin(w / 0.0052))
        key = circle((0.0, 0.0), 0.0052, 22, a0, 360.0 - a0) + [(0.0120, -w), (0.0190, -w), (0.0203, -w * 0.6), (0.0203, w * 0.6), (0.0190, w), (0.0120, w)]
        holes.append([(BAT_BZ + (0.0660 + u) * math.cos(a) - v * math.sin(a), (0.0660 + u) * math.sin(a) + v * math.cos(a)) for (u, v) in key])
    keep(side_plate(fillet(poly, rad, 4), -0.0021, 0.0021, "bt_blade", holes=[] if LITE else holes), bevel=0.0005, seg=1, fine=0.0056, edge=0.42)


def _bat_cage():
    for s in (0, 180):
        sg = 1 if s == 0 else -1
        z0, z1 = -0.7480, -0.5620
        keep(arc_shell((0, 0), 0.0476, 0.0518, s - 52, s + 52, z0, z1, "bt_iron", n=56), bevel=0.0013, seg=2, fine=0.0092, edge=0.42)
        # the axle: a turned boss welded on, washer, nut
        bx_ = (0, 0, BAT_BZ)
        _bat_stud(bx_, (sg, 0, 0), [(0.034, 0), (0.034, 0.0275), (0.0530, 0.0275), (0.0545, 0.0268), (0.0552, 0.0255), (0.0552, 0)], "bt_iron", sides=48)
        _bat_stud(bx_, (sg, 0, 0), [(0.0546, 0), (0.0546, 0.0215), (0.0574, 0.0215), (0.0580, 0.0208), (0.0580, 0)], "bt_band", sides=44)
        _bat_nut((sg * 0.0576, 0, BAT_BZ), (sg, 0, 0), 0.0165, 0.0105, stud=0.0080)
        for z in (-0.7315, -0.5785):
            for y in (-34, 34):
                a = math.radians(s + y)
                n = (math.cos(a), math.sin(a), 0)
                _bat_stud((0, 0, z), n, [(0.0500, 0), (0.0500, 0.0086), (0.0524, 0.0086), (0.0529, 0.0080), (0.0529, 0)], "bt_band", sides=24)
                _bat_nut((0.0526 * n[0], 0.0526 * n[1], z), n, 0.0062, 0.0046)
    _bat_stud((-0.050, 0, BAT_BZ), (1, 0, 0), [(0, 0), (0, 0.0080), (0.100, 0.0080), (0.100, 0)], "bt_nut", sides=24, own=True)
    _bat_clamp(-0.7735)
    _bat_clamp(-0.5370)


def _bat_tube(path, r, mk, sides, closed=False):
    """A wire along a path, its section carried along without ever turning (sweep_tube() pinches where
    the path runs up)."""
    pts = [Vector(q) for q in path]
    n, sides = len(pts), few(sides, 5)
    at = lambda k: (pts[(k + 1) % n] - pts[k - 1]) if closed else (pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)])
    t = at(0).normalized()
    u = t.cross(Vector((0.31, 0.52, 0.79))).normalized()
    rings = []
    for k in range(n):
        w = at(k).normalized()
        u = t.rotation_difference(w) @ u
        u = (u - w * u.dot(w)).normalized()
        t, v = w, w.cross(u)
        rings.append([pts[k] + u * (r * math.cos(2 * math.pi * i / sides)) + v * (r * math.sin(2 * math.pi * i / sides)) for i in range(sides)])
    ob = loft_rings("Wire", rings + ([rings[0]] if closed else []), mk, cap=not closed, sharp=180)
    if closed:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(ob.data)
        bm.free()
    return ob


def _bat_wire():
    """Baling wire pulled round the split, its ends twisted together."""
    z0, pitch, turns, r = -0.4905, 0.0032, 7, 0.0017
    n = few(40, 14, 0.4)
    P_ = []
    for k in range(int(n * turns) + 1):
        a = 2 * math.pi * k / n + 2.2
        z = z0 + pitch * k / n
        R = bat_r(z) + r * 0.35 + 0.0004 * math.sin(a * 1.7)
        P_.append((R * math.cos(a), R * math.sin(a), z))
    keep(_bat_tube(P_, r, "bt_wire", 10), fine=0.02, edge=0.3)
    N, T = Vector((math.cos(2.2), math.sin(2.2), 0)), Vector((-math.sin(2.2), math.cos(2.2), 0))
    for ph in (0.0, math.pi):
        zc = z0 + (0.0 if ph == 0.0 else pitch * turns)
        tw = [tuple(N * (bat_r(zc) + r * 0.7) + Vector((0, 0, zc)))]
        for k in range(few(26, 10, 0.4) + 1):
            f = k / few(26, 10, 0.4)
            a = ph + f * 11.0
            c = N * (bat_r(-0.478) + 0.0030 + 0.0045 * math.sin(f * 2.4)) + T * (0.003 + 0.024 * f) + Vector((0, 0, z0 + pitch * turns / 2))
            tw.append(tuple(c + N * (0.0016 * math.cos(a)) + Vector((0, 0, 0.0016 * math.sin(a)))))
        keep(_bat_tube(tw, r, "bt_wire", 10), fine=0.02, edge=0.3)


def _bat_ringof(c, r, w, plane, n=36):
    """A closed wire ring round c in the 'yz' or 'xz' plane."""
    n = few(n, 10, 0.4)
    f = {"yz": lambda a: (c[0], c[1] + r * math.cos(a), c[2] + r * math.sin(a)), "xz": lambda a: (c[0] + r * math.cos(a), c[1], c[2] + r * math.sin(a))}[plane]
    return _bat_tube([f(2 * math.pi * k / n) for k in range(n)], w, "bt_nut", 12, closed=True)


def bat():
    section("Fixed_Wood")
    keep(_bat_body(), fine=0.0094)
    if LITE:            # too few points on the far one's wood to paint the stripes onto it
        for (z0, z1) in ((-0.4300, -0.3780), (-0.3600, -0.3480)):
            keep(turned([(z0, 0.0), (z0, bat_r(z0) - 0.001)] + [(z0 + (z1 - z0) * k / 3, bat_r(z0 + (z1 - z0) * k / 3) + 0.0007) for k in range(4)] + [(z1, bat_r(z1) - 0.001), (z1, 0.0)], (0, 0, 0), "bt_red", sides=76), fine=0.02, edge=0.2)
    section("Blade")
    _bat_blade()
    section("Fixed_Cage")
    _bat_cage()
    section("Fixed_Nails")
    for nl in BAT_NAILS:
        _bat_nail(*nl)
    # a bottle cap nailed on: 21 crimps, like a real one
    n = Vector((math.cos(BAT_CAP_AT), math.sin(BAT_CAP_AT), 0))
    R, sides = bat_r(BAT_CAP_Z), 21 * (2 if LITE else 6)
    d, u, v = _bat_fr(n)
    rings = []
    for (h, r, crimp) in ((-0.0075, 0.0148, 1.0), (0.0005, 0.0146, 1.0), (0.0020, 0.0138, 0.5), (0.0032, 0.0126, 0.0), (0.0037, 0.0110, 0.0), (0.0037, 0.0020, 0.0)):
        rings.append([tuple(Vector((0, 0, BAT_CAP_Z)) + d * (R + h) + (u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides)) * (r + crimp * 0.0007 * math.cos(21 * 2 * math.pi * i / sides))) for i in range(sides)])
    keep(loft_rings("Cap", rings, "bt_cap", sharp=180), fine=0.0035, edge=0.5)
    _bat_stud(tuple(Vector((0, 0, BAT_CAP_Z)) + d * (R + 0.0030)), n, [(0, 0), (0, 0.0030), (0.0013, 0.0030), (0.0018, 0.0022), (0.0018, 0)], "bt_nail", sides=16)
    section("Fixed_Wire")
    _bat_wire()
    section("Fixed_Grip")
    _bat_wrap(-0.2620, 0.0215, "sg_leather", 0.0190, 0.0030, edge=1.1, fine=0.011)
    _bat_wrap(-0.2900, -0.2500, "sg_tape", 0.0300, 0.0010, under=0.0042, lean=-1)
    for (a, z) in ((70, 0.0120), (205, 0.0120)):
        t = math.radians(a)
        _bat_stud((0, 0, z), (math.cos(t), math.sin(t), 0), [(bat_r(z) - 0.002, 0), (bat_r(z) - 0.002, 0.0046), (bat_r(z) + 0.0034, 0.0046), (bat_r(z) + 0.0046, 0.0034), (bat_r(z) + 0.0051, 0.0014), (bat_r(z) + 0.0051, 0)], "sg_brass", sides=18)
    section("Fixed_Eye")
    _bat_stud((0, 0, 0.0588), (0, 0, 1), [(0, 0), (0, 0.0062), (0.0018, 0.0062), (0.0026, 0.0052), (0.0026, 0.0024), (0.0050, 0.0022), (0.0050, 0)], "bt_nut", sides=20)
    keep(_bat_ringof((0, 0, 0.0710), 0.0075, 0.0018, "yz"), fine=0.02, edge=0.3)
    section("Tag")
    keep(_bat_ringof((0, 0, 0.0877), 0.0120, 0.0014, "xz", 44), fine=0.02, edge=0.3)
    out = fillet([(0.0952, -0.0135), (0.1420, -0.0135), (0.1420, 0.0135), (0.0952, 0.0135)], 0.0115, 9)
    inn = fillet([(0.0972, -0.0115), (0.1400, -0.0115), (0.1400, 0.0115), (0.0972, 0.0115)], 0.0098, 9)
    hole = circle((0.1013, 0.0), 0.0028, 18)
    mid = fillet([(0.0958, -0.0129), (0.1414, -0.0129), (0.1414, 0.0129), (0.0958, 0.0129)], 0.0110, 9)
    keep(side_plate(mid, -0.0006, 0.0006, "bt_tag", holes=[hole]), fine=0.0027, edge=0.2)
    keep(side_plate(out, -0.0013, 0.0013, "bt_nut", holes=[inn]), bevel=0.0005, seg=2, fine=0.008, edge=0.3)
    muzzle(-0.8, 0.0)
    return pivots_of("bat")
