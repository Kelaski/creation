# square_island: the roundabout's center island, a proud little memorial garden nobody has tended for
# years. Curb stones and flagstones each cut on their own, a scrolled cast-iron fence with gilded
# spear tips, dead candles and wreaths round the statue's spot, grass gone wild. A truck came over
# the south curb: one stone shoved in, slabs broken, its chevron board folded back on one clamp.
# 5.8 m across, walked over; fence bays GATE and DOWN are open, as in the old collision.
# Angles are degrees in (x, z): 0 = +x, 90 = +z (south).
COLORS.update(roles({"si_stone": "concrete_dk", "si_stone2": "steel_dk", "si_slab": "steel_dk", "si_slab2": "concrete_dk", "si_grime": "trim_charcoal", "si_soil": "soil", "si_moss": "moss", "si_grass": "leaf",
                     "si_grass2": "moss", "si_lt": "leaf_lt", "si_dry": "cardboard", "si_dirt": "dirt", "si_iron": "iron", "si_rust": "rust", "si_gold": "brass", "si_tire": "rubber", "si_curb": "amber",
                     "si_rim": "amber", "si_black": "black", "si_white": "white", "si_tin": "steel", "si_tin2": "steel_dk", "si_red": "red", "si_redd": "red_dk", "si_yel": "yellow", "si_pap": "paper", "si_lil": "lilac",
                     "si_wax": "wall_cream", "si_cup": "maroon", "si_cup2": "navy", "si_wood": "wood", "si_ivy": "green_dk", "si_dead": "wood", "si_dead2": "wood_dk", "si_sign": "green_deep", "si_card": "cardboard", "si_lens": "orange"}))
GATE, DOWN, FR = 2, 7, 1.57


def pol(r, a, y=0.0):
    return (r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a)))


def si_ys(r):
    """Top of the paving: the slope of the collision."""
    return 0.172 + (2.6 - r) * 0.03


def si_gy(x, z):
    """Top of the grass."""
    r = math.hypot(x, z)
    return 0.258 - 0.03 * r + 0.007 * noise.noise(Vector((x * 3.1, z * 3.1, 2.0))) - 0.35 * max(0.0, r - 1.40)


class Bag:
    """Many little closed pieces (leaves, petals, blades) in one mesh."""

    def __init__(s, mks):
        s.bm, s.mks = bmesh.new(), list(mks)

    def fan(s, ring, top, bot, mk):
        i = s.mks.index(mk)
        R = [s.bm.verts.new(V3(p)) for p in ring]
        t, b = s.bm.verts.new(V3(top)), s.bm.verts.new(V3(bot))
        for k in range(len(R)):
            a, c = R[k], R[(k + 1) % len(R)]
            s.bm.faces.new((a, c, t)).material_index = i
            s.bm.faces.new((c, a, b)).material_index = i

    def leaf(s, p, d, n, L, W, mk, cup=0.12, t=0.0035):
        """A pointed leaf or petal from p along d, its face towards n."""
        p, d = Vector(p), Vector(d).normalized()
        n = Vector(n)
        n = (n - d * n.dot(d)).normalized()
        u = d.cross(n)
        pt = lambda a, b, h: tuple(p + d * L * a + u * W * b + n * h)
        s.fan([pt(0, 0, 0), pt(0.45, 0.5, cup * W), pt(1, 0, 0), pt(0.45, -0.5, cup * W)], pt(0.5, 0, t), pt(0.5, 0, -t), mk)

    def ivy(s, p, d, n, L, mk):
        p, d = Vector(p), Vector(d).normalized()
        n = Vector(n)
        n = (n - d * n.dot(d)).normalized()
        u = d.cross(n)
        pt = lambda a, b, h: tuple(p + d * L * a + u * L * b + n * h)
        s.fan([pt(0, 0, 0), pt(0.08, 0.42, -0.004), pt(0.42, 0.34, 0), pt(1, 0, -0.008), pt(0.42, -0.34, 0), pt(0.08, -0.42, -0.004)], pt(0.35, 0, 0.007), pt(0.35, 0, -0.001), mk)

    def blade(s, p, a, h, out, w, mk, knee=0.62):
        """A blade of grass or a stem: three-sided, bent over once."""
        d = Vector((math.cos(a), 0, math.sin(a)))
        u = Vector((-d.z, 0, d.x))
        p = Vector(p)
        i = s.mks.index(mk)
        A = [s.bm.verts.new(V3(tuple(p + q + Vector((0, -0.012, 0))))) for q in (u * w, -u * w, d * w * 0.8)]
        c = p + d * out * 0.35 + Vector((0, h * knee, 0))
        B = [s.bm.verts.new(V3(tuple(c + q))) for q in (u * w * 0.8, -u * w * 0.8, d * w * 0.5)]
        t = s.bm.verts.new(V3(tuple(p + d * out + Vector((0, h, 0)))))
        s.bm.faces.new(A).material_index = i
        for k in range(3):
            j = (k + 1) % 3
            s.bm.faces.new((A[k], A[j], B[j], B[k])).material_index = i
            s.bm.faces.new((B[k], B[j], t)).material_index = i

    def done(s, base):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:])
        return obj_from(base, s.bm, s.mks, sharp=62)


# ---- stone ----------------------------------------------------------------------------------------
def si_arc(base, sec, a0, a1, steps, mk, seed, rough=0.006, shove=None):
    """One stone of a ring: its cross-section (r, y) run from a0 to a1, ends softened, faces worn."""
    cr, cy = sum(p[0] for p in sec) / len(sec), sum(p[1] for p in sec) / len(sec)
    d = 0.011 / cr * 57.3
    out = []
    for (a, k) in [(a0, 0.9)] + [(a0 + d + (a1 - a0 - 2 * d) * i / steps, 1.0) for i in range(steps + 1)] + [(a1, 0.9)]:
        ring = []
        for (r, y) in sec:
            p = Vector(pol(cr + (r - cr) * (0.5 + k / 2), a, y if y < 0.02 else cy + (y - cy) * k))
            w = noise.noise(p * 6.0 + Vector((seed * 3.7, 0, 0))) + 0.6 * noise.noise(p * 15.0 + Vector((0, seed, 0)))
            if y > 0.06:
                p -= Vector(pol(1.0, a)) * rough * max(0.0, w) * 1.6
                p.y -= rough * max(0.0, w + 0.15)
            if shove:
                p = shove(p)
            ring.append(tuple(p))
        out.append(ring)
    return obj_from(base, skin(out, closed=False, cap0=True, cap1=True), [mk], sharp=48)     # its bedded back and underside stay open


CURB = [(2.555, 0.125), (2.555, 0.15), (2.572, 0.166), (2.64, 0.168), (2.70, 0.162), (2.752, 0.147), (2.79, 0.12), (2.845, 0.06), (2.885, 0.022), (2.893, 0.0)]
KERB = [(1.482, 0.19), (1.482, 0.246), (1.496, 0.263), (1.52, 0.27), (1.615, 0.27), (1.64, 0.262), (1.655, 0.244), (1.66, 0.14)]


def si_track(p):
    """Two tire marks over the south curb (positive inside), broken by the tread."""
    c = 0.40 - 0.16 * (2.9 - p.z)
    g = 0.05 - abs(abs(p.x - c) - 0.075)
    return min(g, p.z - 1.95 + 0.1 * N3(p, 5, 3)) + 0.018 * N3(p, 14, 8)


def si_curbs():
    n = 22
    st = 360.0 / n
    a = 81.6 - st / 2
    for k in range(n):
        g = 0.14 + 0.06 * math.sin(k * 2.7)
        j0, j1 = 0.9 * math.sin(k * 1.9) if k > 1 else 0.0, 0.9 * math.sin((k + 1) * 1.9) if 0 < k < n - 1 else 0.0
        sh = None
        if k == 0:     # shoved in by the truck and turned a little
            c = Vector(pol(2.7, 81.6))
            R = _rot(5.0)
            sh = lambda p: R @ (p - c) + c - Vector(pol(0.03, 81.6)) - Vector((0, 0.006 if p.y > 0.05 else 0.0, 0))
        body = "si_stone2" if k % 7 == 3 else "si_stone"
        o = si_arc("CurbStone", CURB, a + k * st + j0 + g, a + (k + 1) * st + j1 - g, 4, body, k, 0.008, sh)
        mid = a + (k + 0.5) * st
        near = min(abs((mid - q + 180) % 360 - 180) for q in (0, 90, 180, 270))
        rules = []
        if near < 19:     # old yellow curb paint where the streets come in, worn off the edge and the foot
            densify(o, 0.25)
            rules.append(("si_curb", lambda p, nn, k=k: min(0.15 - p.y, p.y - 0.022) + 0.08 * N3(p, 4, 1) + 0.04 * N3(p, 13, 5) + 0.004, [body]))
        if k in (0, 21):
            densify(o, 0.07)
            rules.append(("si_tire", lambda p, nn: si_track(p), [body, "si_curb"]))
        if rules:
            paint_rules(o, rules)


def si_flag(a, rm, poly, mk, top, tu, tv, seed, thick=0.06, paint=()):
    """One flagstone: outline (u along the ring, v outwards) round (a, rm); top is how far it sits
    above the paving's slope, tu / tv its tilt."""
    n = []
    for i in range(len(poly)):     # long sides follow the ring
        p, q = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)])
        m = max(1, int((q - p).length / 0.22))
        n += [tuple(p + (q - p) * j / m) for j in range(m)]
    inn = offset2d(n, 0.012)

    def pt(u, v, y, flat):
        r = rm + v
        yy = si_ys(r) + top + tu * u + tv * v
        return pol(r, a + math.degrees(u / rm), yy + y + (0.0025 * noise.noise(Vector((u * 7, v * 7, seed * 1.3))) if flat else 0.0))
    o = obj_from("Slab", skin([[pt(u, v, -thick, 0) for (u, v) in n], [pt(u, v, -0.011, 0) for (u, v) in n], [pt(u, v, 0.0, 1) for (u, v) in inn]], cap1=True), [mk], sharp=50)
    if paint:
        densify(o, 0.2)
        paint_rules(o, [(m, f, [mk] + [q[0] for q in paint]) for (m, f) in paint])
    return o


def si_crack(hu, hv, cuts, g=0.006):
    """A slab 2hu x 2hv broken across: cuts are lists of (u at v, v) running from -hv to hv."""
    cuts = [[(-hu, -hv), (-hu, hv)]] + list(cuts) + [[(hu, -hv), (hu, hv)]]
    out = []
    for i in range(len(cuts) - 1):
        l = [(u + (g if i else 0), v) for (u, v) in cuts[i]]
        r = [(u - (g if i < len(cuts) - 2 else 0), v) for (u, v) in cuts[i + 1]]
        out.append(r + l[::-1])     # counter-clockwise
    return out


def si_paving():
    rnd = random.Random(8)
    b = Bag(["si_grass", "si_lt", "si_grass2"])

    def tuft_(c, n, h, r):
        for q in range(n):
            t = 2 * math.pi * (q + rnd.random() * 0.8) / n
            rr, hh = r * rnd.uniform(0.2, 0.8), h * rnd.uniform(0.55, 1.0)
            b.blade((c[0] + rr * math.cos(t), c[1], c[2] + rr * math.sin(t)), t, hh, hh * rnd.uniform(0.25, 0.6), 0.0075, b.mks[q % 3], 0.55)
    for (row, n, r0, r1, a0, gone, crack, lift) in ((0, 19, 2.128, 2.546, 3.0, (4, 10), {3: 3, 7: 2, 13: 2, 16: 2}, {5: (0.07, 0.02), 14: (-0.06, 0.03)}),
                                                  (1, 14, 1.674, 2.114, 11.0, (6,), {2: 3, 5: 2, 10: 2}, {3: (0.02, 0.07), 8: (-0.02, -0.05)})):
        rm = (r0 + r1) / 2
        js = [a0 + 360.0 * k / n + 2.2 * math.sin(k * 2.3 + row) for k in range(n)]
        js.append(js[0] + 360)
        for k in range(n):
            a, hu, hv = (js[k] + js[k + 1]) / 2, math.radians(js[k + 1] - js[k]) / 2 * rm - 0.008, (r1 - r0) / 2
            mk = "si_slab2" if (k * 5 + row) % 7 == 2 else "si_slab"
            if k in gone:     # only its bed is left, and a corner of it
                si_flag(a, rm, [(-hu, -hv), (-hu * 0.45, -hv), (-hu * 0.6, -hv * 0.2), (-hu * 0.8, hv * 0.25), (-hu, hv * 0.4)], mk, -0.012, 0.03, 0.0, k)
                for q in range(2):
                    tuft_(pol(rm + rnd.uniform(-0.12, 0.12), a + (q - 0.3) * 5.5, 0.15), 7, rnd.uniform(0.14, 0.26), 0.05)
                continue
            tu, tv = lift.get(k, (rnd.uniform(-0.008, 0.008), rnd.uniform(-0.012, 0.012)))
            up = 0.017 if k in lift else rnd.uniform(-0.004, 0.003)
            south = abs((a - 80 + 180) % 360 - 180) < 22
            paint = []
            if (k + row) % 5 == 2 and k not in crack:
                paint.append(("si_grime", lambda p, nn, k=k: N3(p, 2.6, k * 1.7) + 0.4 * N3(p, 8, k) - 0.12))
            if (k + row) % 4 == 1 and k not in crack:     # moss creeps in from the joints
                paint.append(("si_moss", lambda p, nn, k=k, a=a, rm=rm, hu=hu, hv=hv: max(abs(math.hypot(p.x, p.z) - rm) / hv, abs(((math.degrees(math.atan2(p.z, p.x)) - a + 180) % 360) - 180) / 57.3 * rm / hu) - 0.93 + 0.55 * N3(p, 4, k)))
            if south:
                paint.append(("si_tire", lambda p, nn: si_track(p)))
            if k in crack:
                m = crack[k]
                zig = lambda c, s: [(c + 0.05 * math.sin(s * 3 + q * 2.4), -hv + 2 * hv * q / 4) for q in range(5)]
                for (q, pc) in enumerate(si_crack(hu, hv, [zig(-hu + 2 * hu * (j + 1) / m + 0.03 * math.sin(k + j), k + j) for j in range(m - 1)])):
                    s = 1 if q % 2 else -1
                    si_flag(a, rm, pc, mk, up - 0.006 * (q % 2) - (0.017 if south else 0), tu + s * 0.018, tv + s * 0.015, k + q, paint=paint)
            else:
                si_flag(a, rm, rrect(-hu, hu, -hv, hv, 0.025, 2), mk, up, tu, tv, k, paint=paint)
            if (k * 7 + row * 3) % 6 == 0:
                tuft_(pol(r1 + 0.005 if row else r0 - 0.006, js[k] + 0.3, 0.16), 5, rnd.uniform(0.08, 0.17), 0.025)

    b.done("JointWeeds")


# ---- the fence --------------------------------------------------------------------------------------
def si_turn(base, place, s0, prof, mks, sides=6, flat=1.0, lean=0.0):
    """A turned upright at s0 along a bay: prof [(h, r, color up to the next)], flattened by flat."""
    bm = bmesh.new()
    R = [[bm.verts.new(V3(place(s0 + lean * (h - prof[0][0]) + r * math.cos(2 * math.pi * i / sides), h, r * (flat if r > 0.012 else 1.0) * math.sin(2 * math.pi * i / sides)))) for i in range(sides)] for (h, r, _) in prof]
    for k in range(len(R) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((R[k][i], R[k][j], R[k + 1][j], R[k + 1][i])).material_index = mks.index(prof[k][2])
    for (r, c) in ((R[0], prof[0][2]), (R[-1], prof[-2][2])):
        bm.faces.new(r).material_index = mks.index(c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from(base, bm, mks, sharp=40)


def si_spline(pts, n):
    q = [Vector(p) for p in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * q[i]) + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return out + [q[-2]]


def si_strap(base, place, path, w, t, mk, t1=None):
    """A flat iron strap along a curve (s, h) in the bay: w through the fence, t thick."""
    path = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        e = Vector((-d.y, d.x)) * (t + ((t1 or t) - t) * i / (len(path) - 1)) / 2
        rings.append([place(p.x + e.x * a, p.y + e.y * a, w / 2 * b) for (a, b) in ((1, 1), (1, -1), (-1, -1), (-1, 1))])
    return loft_rings(base, rings, mk, sharp=48)


def si_curl(c, r0, r1, a0, a1, n):
    return [(c[0] + (r0 + (r1 - r0) * k / n) * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + (r0 + (r1 - r0) * k / n) * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def si_bay(L, place, seed, lost=(), bent=None, scrolls=True, s0=0.0):
    """One cast section L long: two rails, five spears, a lyre of scrolls round the middle one."""
    rnd = random.Random(seed)
    c = L / 2
    rst = "si_rust" if seed % 3 == 0 else "si_iron"
    for (h, mk) in ((0.12, rst), (0.52, "si_iron")):
        si_strap("FenceRail", place, [(s0 + (L - s0) * k / 3, h) for k in range(4)], 0.034, 0.016, mk)
    for q in range(5):
        s = L * (q + 1) / 6
        tip = "si_gold" if rnd.random() > 0.35 else "si_rust"
        foot = "si_rust" if rnd.random() > 0.65 else "si_iron"
        P_ = [(0.04, 0.0095, foot), (0.112, 0.0095, "si_iron")][:2 if foot == "si_rust" else 1]
        if q in lost:     # snapped off over the rail
            P_ += [(0.545, 0.0095, "si_rust"), (0.56, 0.005, "si_rust")]
        else:
            P_ += [(0.548, 0.0095, "si_iron"), (0.562, 0.0185, "si_iron"), (0.578, 0.0095, tip), (0.612, 0.025, tip), (0.69, 0.0015, tip)]
        si_turn("FencePicket", place, s, P_, ["si_iron", "si_rust", "si_gold"], 6, 0.5, (bent or {}).get(q, 0.0))
    if not scrolls:
        return
    for m in (-1, 1):
        big = si_spline([(c + m * 0.004, 0.14), (c + m * 0.035, 0.2), (c + m * 0.098, 0.255)], 2)[:-1] + si_curl((c + m * 0.062, 0.335), 0.066, 0.016, -48 if m > 0 else 228, 290 if m > 0 else -110, 9)
        si_strap("FenceScroll", place, big, 0.015, 0.0105, "si_iron", 0.007)
        if seed in (9, 12):     # the gate and the flattened bay have lost theirs
            continue
        sm = [(c + m * (c - 0.02), 0.5), (c + m * (c - 0.03), 0.44)] + si_curl((c + m * (c - 0.075), 0.425), 0.043, 0.014, 0 if m > 0 else 180, -250 if m > 0 else 430, 5)
        si_strap("FenceCurl", place, sm, 0.015, 0.0095, rst, 0.007)
    si_turn("FenceBoss", place, c, [(0.235, 0.008, "si_gold"), (0.265, 0.03, "si_gold"), (0.295, 0.008, "si_gold")], ["si_gold"], 8, 0.6)


def si_post(k, lean=(0.0, 0.0), ball_on=True):
    x, _, z = pol(FR, 30 * k + 15)
    pr = [(0.262, 0.056), (0.28, 0.056), (0.296, 0.044), (0.316, 0.0275), (0.94, 0.0235), (0.952, 0.036), (0.972, 0.036), (0.984, 0.02)]
    pr += [(1.018, 0.036), (1.042, 0.042), (1.066, 0.033), (1.08, 0.014), (1.095, 0.004)] if ball_on else [(0.99, 0.008)]
    pl = lambda s, h, o: (x + s + lean[0] * (h - 0.27), h, z + o + lean[1] * (h - 0.27))
    cols = lambda h: "si_rust" if h < 0.31 and k % 4 != 1 else ("si_gold" if 0.984 <= h and k % 5 != 2 else "si_iron")
    si_turn("FencePost", pl, 0.0, [(h, r, cols(h)) for (h, r) in pr], ["si_iron", "si_rust", "si_gold"], 10)


def si_place(p0, p1, y, f=None):
    p0, p1 = Vector((p0[0], 0, p0[1])), Vector((p1[0], 0, p1[1]))
    d = (p1 - p0).normalized()
    n = Vector((-d.z, 0, d.x))
    n = n if n.dot(p0) > 0 else -n

    def place(s, h, o):
        if f:
            s, h, o = f(s, h, o)
        q = p0 + d * s + n * o
        return (q.x, y + h, q.z)
    return (p1 - p0).length, place


def si_corner(k):
    p = pol(FR, 30 * k + 15)
    return (p[0], p[2])


def si_fence():
    for k in range(12):
        si_post(k, {7: (0.02, 0.012), 8: (-0.03, -0.02)}.get(k, (0.0, 0.0)), k != 7)
        p0, p1 = si_corner(k), si_corner(k + 1)
        if k == GATE:     # hinged on p0, swung in, dropped on its hinges
            g1 = (p0[0] * 0.62 + 0.18, p0[1] * 0.62 - 0.1)
            L, pl = si_place(p0, g1, 0.275, lambda s, h, o: (s + 0.035 * (h - 0.1), h - 0.03 * s, o))
            si_bay(L, pl, 9, s0=0.024)
            si_turn("GateStile", pl, L, [(0.03, 0.015, "si_iron"), (0.62, 0.015, "si_iron"), (0.635, 0.022, "si_iron"), (0.65, 0.022, "si_iron"), (0.665, 0.006, "si_iron")], ["si_iron"], 10)
            si_strap("GateLatch", pl, [(L - 0.05, 0.4), (L, 0.4), (L + 0.05, 0.4), (L + 0.062, 0.375)], 0.012, 0.018, "si_rust")
            for h in (0.12, 0.52):
                si_turn("GateHinge", pl, 0.0, [(h - 0.03, 0.036, "si_rust"), (h + 0.03, 0.036, "si_rust")], ["si_rust"], 12)
            continue
        if k == DOWN:     # torn out and flattened on the apron, spears pointing at the road
            a = 30 * k + 30
            R = _rot(7.0)
            c, o2, t2 = Vector(pol(1.735, a)), R @ Vector(pol(1.0, a)), R @ Vector(pol(1.0, a + 90))

            def flat(s, h, o):
                q = c + t2 * (s - 0.4) + o2 * h
                return (q.x, si_ys(math.hypot(q.x, q.z)) + 0.012 + o * 0.8 + 0.03 * max(0.0, (s - 0.55) / 0.25) ** 2 * (0.4 + h), q.z)
            si_bay(0.8, flat, 12, lost=(1,), bent={0: 0.06})
            continue
        bow = {3: 0.05, 8: -0.06, 0: 0.02}.get(k, 0.0)
        L, pl = si_place(p0, p1, 0.272, (lambda s, h, o, b=bow: (s, h, o + b * math.sin(math.pi * s / 0.813) * h * 1.6)) if bow else None)
        si_bay(L, pl, k, lost={4: (3,), 8: (0, 1), 11: (2,)}.get(k, ()), bent={3: {0: 0.05}, 8: {4: 0.09}, 6: {4: 0.07}}.get(k))


# ---- the garden ------------------------------------------------------------------------------------
def si_free(r, a):
    """Is this spot clear of the plinth (1.44 m, turned 20 degrees)?"""
    x, _, z = pol(r, a + 20)
    return max(abs(x), abs(z)) > 0.79


def si_path(r, a):
    """The trodden way in from the gate (positive on it)."""
    x, _, z = pol(r, a)
    return 0.2 - abs(x + 0.02 - 0.25 * (1.5 - z)) if z > 0 else -1.0


def si_bare(p):
    """Where the grass has worn or died away (nothing under the statue's plinth: nobody sees it)."""
    if not si_free(math.hypot(p.x, p.z) + 0.16, math.degrees(math.atan2(p.z, p.x))):
        return -0.3
    return max(si_path(math.hypot(p.x, p.z), math.degrees(math.atan2(p.z, p.x))) * 0.8, N3(p, 2.6, 4) - 0.42) + 0.13 * N3(p, 7, 2)


def si_garden():
    rings = []
    for r in (1.5, 1.49, 1.42, 1.28, 1.12, 0.96, 0.8, 0.64):
        ring = [pol(r, 7.5 * i) for i in range(48)]
        rings.append([(x, si_gy(x, z) if r < 1.495 else 0.12, z) for (x, _, z) in ring])
    o = loft_rings("Lawn", rings, "si_grass", sharp=70)
    fine(o, si_bare, 0.17, 0.05)
    paint_rules(o, [("si_soil", lambda p, n: si_bare(p), ["si_grass"]),
                    ("si_dirt", lambda p, n: si_bare(p) + 0.06, ["si_grass"]),
                    ("si_grass2", lambda p, n: N3(p, 2.1, 9) + 0.3 * N3(p, 6, 1) - 0.08 - (0.0 if math.hypot(p.x, p.z) > 0.75 else 1.0), ["si_grass"])])
    rnd = random.Random(31)
    b = Bag(["si_grass", "si_grass2", "si_lt", "si_dry"])
    n = 0
    while n < 54:     # short rough grass, in clumps
        r, a = math.sqrt(rnd.uniform(0.6, 2.13)), rnd.uniform(0, 360)
        if not si_free(r, a) or si_path(r, a) > -0.03 or rnd.random() > 0.55 + 0.7 * noise.noise(Vector(pol(r * 2.4, a))):
            continue
        n += 1
        x, _, z = pol(r, a)
        h = rnd.uniform(0.07, 0.13) * (1.25 if r > 1.3 else 1.0)
        for q in range(5):
            t = rnd.uniform(0, 6.28)
            xx, zz = x + 0.035 * math.cos(t), z + 0.035 * math.sin(t)
            b.blade((xx, si_gy(xx, zz), zz), t, h * rnd.uniform(0.6, 1.1), h * rnd.uniform(0.2, 0.7), rnd.uniform(0.005, 0.008), ("si_grass2", "si_grass", "si_lt", "si_grass2", "si_dry" if n % 4 == 0 else "si_grass")[q])
    b.done("Blades")
    for (a, r, nn, h) in ((20, 1.4, 6, 0.34), (38, 1.36, 5, 0.28), (55, 1.4, 6, 0.36), (131, 1.4, 5, 0.28), (150, 1.38, 7, 0.38), (203, 1.36, 6, 0.36), (262, 1.38, 7, 0.4),
                       (306, 1.36, 6, 0.36), (331, 1.4, 6, 0.3), (115, 1.24, 4, 0.22), (218, 1.13, 4, 0.2), (297, 1.13, 4, 0.22)):
        x, _, z = pol(r, a)
        weeds((x, si_gy(x, z) - 0.004, z), nn - 1 - (nn > 5), h, int(a), r=0.05, mks=("si_grass", "si_lt", "si_grass2", "si_dry"))


FLOWERS = {"poppy": ("si_red", 5, 0.036, 0.042, 0.55, "si_black"), "daisy": ("si_pap", 6, 0.034, 0.018, 0.1, "si_yel"), "bell": ("si_lil", 5, 0.03, 0.02, 0.9, "si_yel"), "dandy": ("si_yel", 6, 0.024, 0.02, 0.35, "si_yel")}


def si_flowers():
    rnd = random.Random(5)
    b = Bag(["si_grass", "si_red", "si_redd", "si_yel", "si_pap", "si_lil", "si_black", "si_lt"])
    for (a0, r0, kind, n) in ((33, 1.22, "poppy", 6), (143, 1.2, "daisy", 5), (187, 1.22, "bell", 3), (213, 1.3, "poppy", 3), (272, 1.2, "daisy", 4), (314, 1.24, "dandy", 3), (8, 1.25, "bell", 3), (108, 1.38, "dandy", 2), (160, 1.36, "poppy", 2)):
        mk, np, L, W, rise, eye = FLOWERS[kind]
        for _ in range(n):
            a, r = a0 + rnd.uniform(-9, 9), min(1.43, r0 + rnd.uniform(-0.13, 0.13))
            x, _, z = pol(r, a)
            h, t = rnd.uniform(0.17, 0.34), rnd.uniform(0, 6.28)
            d = Vector((math.cos(t), 0, math.sin(t)))
            base = Vector((x, si_gy(x, z), z))
            b.blade(base, t, h + 0.004, h * 0.22, 0.0042, "si_grass")
            head = base + d * h * 0.22 + Vector((0, h, 0))
            b.leaf(base + d * h * 0.02 + Vector((0, h * 0.2, 0)), d + Vector((0, 0.8, 0)), (0, 1, 0), 0.06, 0.02, "si_lt")
            up = (d * 0.45 + Vector((0, 1, 0))).normalized()
            u = up.cross(Vector((1, 0, 0.3))).normalized()
            v = up.cross(u)
            for q in range(np):
                t = 2 * math.pi * q / np
                o = u * math.cos(t) + v * math.sin(t)
                b.leaf(head, o + up * rise, up - o * rise, L, W, "si_redd" if kind == "poppy" and q % 3 == 2 else mk)
            b.fan([tuple(head + (u * math.cos(math.pi * q / 3) + v * math.sin(math.pi * q / 3)) * 0.011 + up * 0.004) for q in range(6)], tuple(head + up * 0.013), tuple(head - up * 0.008), eye)
    b.done("Wildflower")


def si_wreath(R, seed, mks, fl, gap_=0.0, n=32, core="si_sign"):
    """A wreath in the local x, y plane, face to -z, its center at the frame's origin."""
    rnd = random.Random(seed)
    hoop("WreathCore", [(0.02 * math.cos(q * math.pi / 3), R + 0.026 * math.sin(q * math.pi / 3)) for q in range(6)], (0, 0, 0), "z", core, 15)
    b = Bag(list(mks) + [m for m in dict.fromkeys(fl) if m not in mks])
    for i in range(n):
        t = 2 * math.pi * i / n + rnd.uniform(-0.05, 0.05)
        o, tg = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0))
        s = (-1, 0, 1)[i % 3]
        p = o * (R + 0.014 * s) + Vector((0, 0, -0.012 - 0.008 * (s == 0)))
        b.leaf(p, tg + o * 0.75 * s + Vector((0, 0, -0.3)), Vector((0, 0, -1)) + o * 0.5 * s, rnd.uniform(0.055, 0.075), 0.028, mks[i % len(mks)])
    for (j, mk) in enumerate(fl):
        t = 0.6 + j * 2 * math.pi / len(fl) * (1 - gap_)
        c = Vector((R * math.cos(t), R * math.sin(t), -0.034))
        for (rr, np, k) in ((0.030, 6, 0.35), (0.018, 5, 1.1)):
            for q in range(np):
                a = 2 * math.pi * q / np + rr * 40
                o = Vector((math.cos(a), math.sin(a), 0))
                b.leaf(c + Vector((0, 0, 0.006)), o + Vector((0, 0, -k)), Vector((0, 0, -1)) - o * k, rr * 1.15, rr * 1.1, mk)
    b.done("Wreath")


def si_tributes():
    # on a wire easel, facing the east street; its ribbon still says it
    a = 340
    x, _, z = pol(1.13, a)
    gy = si_gy(x, z)
    fy = -90 - a     # the local front (-z) turned to point outwards
    at((x, gy, z), yaw=fy)
    for s in (-1, 1):
        sweep_tube("Easel", [(s * 0.15, -0.02, -0.05), (s * 0.02, 0.5, 0.035)], 0.005, "si_rust", 8)
    sweep_tube("Easel", [(0.0, -0.02, 0.17), (0.0, 0.49, 0.035)], 0.005, "si_rust", 8)
    sweep_tube("Easel", [(-0.13, 0.085, -0.04), (0.13, 0.085, -0.04)], 0.005, "si_rust", 8)
    at((x, gy + 0.29, z), yaw=fy, pitch=9.0)
    si_wreath(0.165, 4, ("si_ivy", "si_grass", "si_sign"), ("si_red", "si_pap", "si_red", "si_pap", "si_red"))
    rib = lambda u, v, w: (-u, v + u * 0.45, -0.062 - w + 1.1 * u * u)
    with world():
        o = slab("Ribbon", rrect(-0.2, 0.2, -0.024, 0.024, 0.004, 1), lambda u, v, w: (u, v, w), -0.002, 0.003, "si_gold")
    lay(o, rib, 0.06)
    text_mesh("RibbonText", "SO BRAVE. SO BLURRY.", 0.019, rib, 0.0095, "si_redd", bold=0.01, res=1)
    # one left flat in the grass, gone brown
    x, _, z = pol(1.1, 243)
    at((x, si_gy(x, z) + 0.026, z), yaw=20, pitch=86.0)
    si_wreath(0.155, 9, ("si_dead", "si_dead2", "si_dry"), ("si_redd", "si_dead"), 0.4, 30, "si_dead2")
    # one leaning on the foot of the statue
    x, _, z = pol(0.845, 160)
    at((x, si_gy(x, z) + 0.185, z), yaw=-90 - 160, pitch=18.0)
    si_wreath(0.155, 14, ("si_grass2", "si_ivy", "si_dead"), ("si_lil", "si_pap", "si_lil", "si_pap"), 0.1, 30)
    at()
    # burnt-out candles where the path ends
    for (i, (r, a, kind, h, rr)) in enumerate(((0.93, 84, "cup", 0.075, 0.03), (1.0, 89, "wax", 0.10, 0.03), (0.92, 93, "wax", 0.15, 0.036), (1.03, 96, "cup2", 0.07, 0.03), (0.98, 101, "wax", 0.05, 0.034), (1.08, 91, "cup", 0.07, 0.029))):
        x, _, z = pol(r, a)
        y = si_gy(x, z) - 0.006
        if kind == "wax":     # melted down to one side, a black wick in its hollow
            sl = lambda p, i_, k, x=x, z=z, h=h, y=y, i=i: (p[0], p[1] - (0.28 * (p[0] - x) + 0.004 * math.sin(3 * math.atan2(p[2] - z, p[0] - x) + i)) * (1 if p[1] > y + h * 0.6 else 0), p[2])
            revolve("Candle", [(0.0, rr * 1.5), (0.008, rr * 1.35), (0.016, rr * 1.05), (h * 0.5, rr), (h, rr), (h + 0.004, rr * 0.82), (h - 0.012, rr * 0.6), (h - 0.016, 0.0)], (x, y, z), "y", "si_wax", 12, deform=sl)
            sweep_tube("Wick", [(x, y + h - 0.024, z), (x, y + h - 0.002, z), (x + 0.006, y + h + 0.01, z)], 0.0028, "si_black", 6)
        else:
            mk = "si_cup" if kind == "cup" else "si_cup2"
            if i == 5:     # tipped over
                at((x, y + rr + 0.004, z), yaw=35, pitch=90)
                y, x, z = -h / 2, 0.0, 0.0
            hoop("VotiveCup", [(0.0, 0.004), (0.0, rr * 0.8), (h * 0.5, rr), (h, rr * 1.06), (h + 0.002, rr * 0.96), (0.03, rr * 0.82), (0.026, 0.004)], (x, y, z), "y", mk, 14)
            revolve("VotiveWax", [(0.012, rr * 0.7), (0.034, rr * 0.86), (0.036, rr * 0.5), (0.033, 0.0)], (x, y, z), "y", "si_wax", 12)
            tb("Wick", (x, y + 0.03, z), (x + 0.004, y + 0.047, z), 0.0026, "si_black", 6)
            at()
    # the sign nobody minded, right by the trodden path
    x, _, z = pol(1.22, 121)
    at((x, si_gy(x, z), z), yaw=172, roll=-7.0, pitch=-5.0)
    rb("Stake", -0.02, 0.02, -0.04, 0.36, 0.0, 0.022, 0.005, "si_wood")
    out = [(-0.17, -0.085), (0.17, -0.085)] + [(0.17 * math.cos(t), 0.055 + 0.06 * math.sin(t)) for t in [math.pi * q / 12 for q in range(13)]]
    pl = lambda u, v, w: (-u, 0.31 + v, -w)
    slab("SignPlate", out, pl, -0.002, 0.012, "si_sign")
    slab("SignFace", offset2d(out, 0.012), pl, 0.010, 0.0185, "si_wax")
    text_mesh("SignText", "KEEP OFF", 0.046, lambda u, v, w: pl(u, v + 0.045, w + 0.018), 0.0065, "si_sign", bold=0.015, res=1)
    text_mesh("SignText", "THE GRASS", 0.037, lambda u, v, w: pl(u, v - 0.012, w + 0.018), 0.0065, "si_sign", bold=0.012, res=1)
    text_mesh("SignText", "IT IS ALL WE HAVE", 0.0165, lambda u, v, w: pl(u, v - 0.056, w + 0.018), 0.0065, "si_redd", res=1)
    at()


def si_ivy():
    """Ivy has taken the north-east bay and its post."""
    rnd = random.Random(17)
    L, pl = si_place(si_corner(9), si_corner(10), 0.272)
    b = Bag(["si_ivy", "si_lt", "si_grass"])
    for (s0, pts) in enumerate(([(0.02, -0.03), (0.0, 0.2), (0.05, 0.42), (0.02, 0.6), (-0.01, 0.74)], [(0.1, -0.02), (0.2, 0.13), (0.32, 0.3), (0.5, 0.5), (0.68, 0.53)], [(0.3, -0.02), (0.26, 0.2), (0.2, 0.5), (0.36, 0.56)], [(0.6, -0.02), (0.58, 0.12), (0.74, 0.3), (0.8, 0.55)])):
        path = si_spline(pts, 3)
        for side in (1, -1):
            if side < 0 and s0 in (0, 3):
                continue
            v = [pl(p.x, p.y, side * (0.018 if s0 else 0.032)) for p in path]
            sweep_tube("IvyStem", v, 0.006, "si_dead2", 4, r1=0.003)
            n = Vector(pl(0.4, 0, side)) - Vector(pl(0.4, 0, 0))
            tg = Vector(pl(1, 0, 0)) - Vector(pl(0, 0, 0))
            for i in range(1, len(v)):
                for q in range(2 if side > 0 else 1):
                    p = Vector(v[i]).lerp(Vector(v[i - 1]), rnd.random())
                    d = tg * rnd.uniform(-1, 1) + Vector((0, rnd.uniform(-1.0, 0.3), 0)) + n * 0.35
                    b.ivy(p, d, n + Vector((0, 0.35, 0)), rnd.uniform(0.06, 0.09), ("si_ivy", "si_grass", "si_ivy", "si_lt")[rnd.randrange(4)])
    b.done("IvyLeaves")


# ---- the chevron boards ----------------------------------------------------------------------------
def si_knee(x, y, z, th=27.0, y0=0.13, y1=0.21):
    """The truck folded the whole sign back at its knees: bent by th between the heights y0 and y1."""
    if y <= y0:
        return (x, y, z)
    th = math.radians(th)
    R = (y1 - y0) / th
    t = th * min(1.0, (y - y0) / (y1 - y0))
    over = max(0.0, y - y1)
    return (x, y0 + R * math.sin(t) + over * math.cos(t) - z * math.sin(t), R * (1 - math.cos(t)) + over * math.sin(t) + z * math.cos(t))


def si_boards():
    for (k, a) in enumerate((0, 180, 90, 270)):
        hit = k == 2
        x, _, z = pol(2.28, a)
        at((x, si_ys(2.3), z), yaw=-90 - a)
        T = si_knee if hit else (lambda x, y, z: (x, y, z))
        for sx in (-0.4, 0.4):
            T = (lambda x, y, z: si_knee(x, y, z, 47.0)) if hit and sx < 0 else (si_knee if hit else T)     # the loose post went further over
            sweep_tube("ChevronPost", [T(sx, y, 0.0) for y in ([-0.03, 0.13, 0.15, 0.17, 0.19, 0.21, 0.92] if hit else [-0.03, 0.92])], 0.024, "si_tin", 12)
            tb("ChevronCap", T(sx, 0.91, 0), T(sx, 0.93, 0), 0.028, "si_tin2", 12)
            revolve("ChevronFoot", [(-0.015, 0.062), (0.01, 0.062), (0.013, 0.034), (0.04, 0.031), (0.04, 0.0)], (sx, 0.0, 0.0), "y", "si_rust" if (k + (sx > 0)) % 3 == 0 else "si_tin2", 12)
            for q in range(3):
                t = 2 * math.pi * q / 3 + k
                tb("FootBolt", (sx + 0.046 * math.cos(t), 0.008, 0.046 * math.sin(t)), (sx + 0.046 * math.cos(t), 0.022, 0.046 * math.sin(t)), 0.0085, "si_rust", 6)
        ang = math.radians(-13.0)

        def B(u, v, w):
            """Board space: u to the driver's right, v up, w towards the driver."""
            if hit:     # it hangs on its left clamp, the far corner curled back
                c = max(0.0, u + v * 0.5 - 0.3)
                w -= 0.75 * c * c
                du, dv = u + 0.4, v - 0.1
                u, v = -0.4 + du * math.cos(ang) - dv * math.sin(ang), 0.1 + du * math.sin(ang) + dv * math.cos(ang)
            return T(-u, 0.72 + v, -0.024 - w)

        def plate_(base, poly, w0, w1, mk, L=0.17):
            if not hit:
                return slab(base, poly, B, w0, w1, mk)
            with world():
                o = slab(base, poly, lambda u, v, w: (u, v, w), w0, w1, mk)
            return lay(o, B, L)
        plate_("ChevronRim", rrect(-0.6, 0.6, -0.22, 0.22, 0.04, 3), 0.014, 0.021, "si_rim")
        o = plate_("ChevronPanel", rrect(-0.578, 0.578, -0.198, 0.198, 0.024, 3), 0.0205, 0.0295, "si_black", 0.11)
        if hit:     # scraped to the metal along the truck's side
            paint_rules(o, [("si_tin", lambda p, n: 0.013 - abs(abs(p.y - 0.60 - 0.25 * p.x) - 0.03) + 0.03 * N3(p, 9, 3), ["si_black"])])
        for j in range(3):
            c = -0.36 + 0.36 * j
            plate_("ChevronArrow", [(c + u, v) for (u, v) in ((-0.115, 0.155), (-0.022, 0.0), (-0.115, -0.155), (-0.02, -0.155), (0.095, 0.0), (-0.02, 0.155))], 0.027, 0.0385, "si_white", 0.11)
        for v in (-0.11, 0.11):     # stiffeners across the back, clamped round the posts
            plate_("ChevronBrace", [(-0.52, v - 0.015), (0.52, v - 0.015), (0.52, v + 0.015), (-0.52, v + 0.015)], 0.0, 0.0135, "si_tin2", 0.17)
            for u in (-0.4, 0.4):
                if hit and u > 0:
                    continue
                tb("ChevronClamp", T(-u, 0.72 + v - 0.022, 0), T(-u, 0.72 + v + 0.022, 0), 0.031, "si_rust" if hit or (k + (v > 0)) % 2 else "si_tin2", 10)
                tb("ChevronBolt", B(u, v, 0.026), B(u, v, 0.0365), 0.0085, "si_rust", 8)
        at()
    # what the truck left behind: a mirror and its lamp's orange splinters
    c = pol(2.4, 107.5)
    at((c[0], si_ys(2.4) + 0.03, c[2]), yaw=33, pitch=78)
    loft_rings("MirrorShell", [[(x * s, y * s, z) for (x, y) in rrect(-0.06, 0.06, -0.1, 0.1, 0.03, 4)] for (s, z) in ((0.45, 0.045), (0.8, 0.035), (1.0, 0.01), (1.0, -0.018), (0.9, -0.018), (0.88, -0.008))], "si_iron")
    slab("MirrorGlass", rrect(-0.052, 0.052, -0.09, 0.09, 0.024, 4), lambda u, v, w: (u, v, -w), 0.007, 0.0145, "si_tin")
    sweep_tube("MirrorArm", [(0.0, -0.06, 0.02), (0.0, -0.14, 0.03), (0.02, -0.2, 0.01)], 0.011, "si_tin2", 10)
    at()
    b = Bag(["si_lens", "si_redd"])
    rnd = random.Random(3)
    for i in range(11):
        r, a, t = 2.2 + rnd.uniform(0, 0.3), rnd.uniform(68, 98), rnd.uniform(0, 6)
        b.leaf(pol(r, a, si_ys(r) + 0.004), (math.cos(t), 0.12, math.sin(t)), (0, 1, 0), rnd.uniform(0.025, 0.05), rnd.uniform(0.02, 0.035), "si_lens" if i % 4 else "si_redd", 0.2, 0.006)
    b.done("LensShards")
    # somebody was sorry: a piece of cardboard wired to the gate post
    x, _, z = pol(FR, 105)
    at((x, 0.66, z), yaw=192, roll=6.0)
    pl = lambda u, v, w: (-u, v, -0.027 - w)
    slab("Note", [(-0.125, -0.07), (0.12, -0.075), (0.125, 0.03), (0.1, 0.07), (-0.12, 0.066)], pl, 0.0, 0.007, "si_card")
    text_mesh("NoteText", "SORRY ABOUT", 0.025, lambda u, v, w: pl(u, v + 0.026, w + 0.0065), 0.0068, "si_black", bold=0.01, res=1)
    text_mesh("NoteText", "THE SIGN", 0.032, lambda u, v, w: pl(u, v - 0.028, w + 0.0065), 0.0068, "si_black", bold=0.01, res=1)
    hoop("NoteWire", [(0.045, 0.027), (0.045, 0.031), (0.049, 0.031), (0.049, 0.027)], (0, 0, 0), "y", "si_rust", 14)
    at()


def si_collision():
    """The old model's, unchanged: the walkable mound and the ten solid bays."""
    R, n = 2.9, 12
    post = lambda k: (FR * math.cos(2 * math.pi * (k + 0.5) / n), FR * math.sin(2 * math.pi * (k + 0.5) / n))
    col_parts([[(r * math.cos(2 * math.pi * i / 16), y, r * math.sin(2 * math.pi * i / 16)) for (r, y) in ((R, 0.0), (R - 0.3, 0.17), (1.5, 0.21)) for i in range(16)] + [(0.0, 0.26, 0.0)]]
              + [[(px * f, y, pz * f) for (px, pz) in (post(k), post((k + 1) % n)) for f in (0.985, 1.015) for y in (0.2, 1.0)]
                 for k in range(n) if k not in (GATE, DOWN)])


def si_bed():
    revolve("Bedding", [(0.0, 2.80), (0.125, 2.70), (0.15, 2.55), (0.152, 1.45), (0.152, 0.0)], (0, 0, 0), "y", "si_soil", 48)


def si_kerbs():
    for k in range(12):
        o = si_arc("KerbStone", KERB, 30 * k + 0.35, 30 * (k + 1) - 0.35, 4, "si_stone", 40 + k, 0.005)
        if k % 4 == 1:
            paint_rules(o, [("si_moss", lambda p, n, k=k: N3(p, 4, k) - 0.1, ["si_stone"])])


def square_island():
    at()
    si_bed()
    si_curbs()
    si_paving()
    si_kerbs()
    si_fence()
    si_garden()
    si_flowers()
    si_tributes()
    si_ivy()
    si_boards()
    si_collision()
