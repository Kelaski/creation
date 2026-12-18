# ROSIE'S DINER, the hand-shaped parts (run from blockout_py/diner_detail.py after bldkit.py): a
# 1940s rail-car diner, gone to ruin: fluted steel below, mint enamel sheets, a red lettered belt
# and a rolled maroon roof edge with round corners; the blast has peeled its skin off the planks.
# Inside: a cream vaulted car ceiling on steel ribs, laminate panels, a quilted steel back bar, a
# greasy white-tiled kitchen. Same collision as before. World coordinates, meters.
COLORS.update(roles({
    "n_ch": "steel_lt", "n_st": "steel", "n_sd": "steel_dk", "n_gm": "gunmetal", "n_rd": "red_dk", "n_rr": "red", "n_ma": "maroon",
    "n_mt": "patina", "n_ml": "patina_lt", "n_mg": "bronze", "n_cr": "wall_cream", "n_wh": "trim_white", "n_pw": "plaster_white", "n_gy": "concrete",
    "n_cd": "concrete_dk", "n_bk": "black", "n_ye": "amber", "n_mu": "yellow", "n_wd": "wood_dk", "n_wl": "wood", "n_gl": "glass_paint", "n_pa": "paper",
    "n_pie": "caramel", "n_br": "brass", "n_tn": "cardboard", "n_gn": "trim_green", "n_so": "soil", "n_cu": "copper"}))
_c, _s, _pi = math.cos, math.sin, math.pi
N_RUST = {"stain": "hstain", "rust": "hrust"}
READ = {("x", -1): -1, ("x", 1): 1, ("z", 1): -1, ("z", -1): 1}   # which way along a face its text runs


class Batch(Batch):
    """bldkit's Batch, but a plate's bevel draws its face in: offset2d() goes inwards for a positive
    distance, so the shared plate() flares and neighbouring panels overlap."""

    def plate(self, place, poly, w0, w1, mk, bevel=0.006, side=None):
        if not bevel:
            return super().plate(place, poly, w0, w1, mk, 0.0, side)
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) < 0:
            poly = poly[::-1]
        o, u, v, w = [Vector(place(*q)) for q in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))]
        flip = (u - o).cross(v - o).dot(w - o) < 0
        low, mid, top = [[self.bm.verts.new(g2b(place(a, b, d))) for (a, b) in P]
                         for (P, d) in ((poly, w0), (poly, w1 - bevel), (H.offset2d(poly, bevel), w1))]
        i, j, n = self.k(mk), self.k(side or mk), len(poly)
        quads = [(top, i)]
        for a in range(n):
            b = (a + 1) % n
            quads += [([mid[a], mid[b], top[b], top[a]], i), ([low[a], low[b], mid[b], mid[a]], j)]
        for (vs, m) in quads:
            self.bm.faces.new(vs[::-1] if flip else vs).material_index = m


def _tube(base, path, r, mk, sides=10, closed=False, r1=None):
    """H.sweep_tube with its ring carried along the path, so steep bends never pinch."""
    Q = [Vector(p) for p in path]
    m, rings, u = len(Q), [], None
    for k, c in enumerate(Q):
        a = Q[k - 1] if k or closed else c
        b = Q[(k + 1) % m] if k < m - 1 or closed else c
        t = (b - a).normalized()
        if u is None:
            n = sum(((Q[i] - Q[i - 1]).cross(Q[i + 1] - Q[i]) for i in range(1, m - 1)), Vector())
            u = n if n.length > 1e-6 else t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0)))
        u = (u - t * u.dot(t)).normalized()
        v, q = t.cross(u), r if r1 is None else r + (r1 - r) * k / (m - 1)
        rings.append([tuple(c + (u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides)) * q) for i in range(sides)])
    if closed:
        rings.append(rings[0])
    return H.loft_rings(base, rings, mk, cap=not closed)


def _lean_tools():
    """This building has some thousand small round and square parts: gives each only the sides its
    size can show, and no rounded edges to what is thinner than a finger."""
    rev, hp, tube, rbox_, rod = H.revolve, H.hoop, _tube, H.rb, H.tb
    ring = lambda R: 10 if R < 0.03 else 14 if R < 0.06 else 16 if R < 0.1 else 20 if R < 0.22 else 26

    def revolve(base, prof, origin, axis, mk, sides=24, *a, **k):
        return rev(base, prof, origin, axis, mk, min(sides, ring(max(r for (h, r) in prof))), *a, **k)

    def hoop(base, loop, origin, axis, mk, sides=36, *a, **k):
        return hp(base, loop, origin, axis, mk, min(sides, ring(max(r for (h, r) in loop))), *a, **k)

    def sweep_tube(base, path, r, mk, sides=10, *a, **k):
        return tube(base, path, r, mk, min(sides, 5 if r < 0.007 else 6 if r < 0.012 else 8 if r < 0.021 else 10 if r < 0.03 else 14), *a, **k)

    def rb(base, x0, x1, y0, y1, z0, z1, r, mk):
        e = sorted((x1 - x0, y1 - y0, z1 - z0))
        if e[0] < 0.026 or e[2] < 0.07 or r < 0.0035:
            return H.bx(base, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), mk)
        return rbox_(base, x0, x1, y0, y1, z0, z1, r, mk)

    def tb(base, a, b, r, mk, n=10, r1=None):
        return rod(base, a, b, r, mk, min(n, 6 if r < 0.013 else 8 if r < 0.018 else 12), r1)
    H.revolve, H.hoop, H.sweep_tube, H.rb, H.tb = revolve, hoop, sweep_tube, rb, tb


_lean_tools()


def arc(n, t0=0.0, t1=2 * math.pi, close=False):
    return [t0 + (t1 - t0) * q / n for q in range(n + (1 if close else 0))]


def dn_text(W, s, size, a, y, d, mk, depth=0.009, bold=0.0, tilt=0.0):
    g, ct, st = READ[(W.axis, W.out)], _c(math.radians(tilt)), _s(math.radians(tilt))
    return H.text_mesh("Letters", s, size, lambda u, v, w: W.P(a + g * (u * ct - v * st), y + u * st + v * ct, d + w), depth, mk, bold=bold, res=4 if size > 0.14 else 2)


def dn_grid(base, rows, mk, want, sharp=40.0, ends=None):
    """A one-sided skin over rows of Godot points, facing `want`; mk a key or f(row, column) -> key.
    ends: two more point loops closed as flat ends."""
    bm = bmesh.new()
    keys = []

    def k(m):
        if m not in keys:
            keys.append(m)
        return keys.index(m)
    R = [[bm.verts.new(H.V3(p)) for p in row] for row in rows]
    for j, (a, b) in enumerate(zip(R, R[1:])):
        for i in range(len(a) - 1):
            f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            f.material_index = k(mk(j, i) if callable(mk) else mk)
    bm.normal_update()
    w = Vector(H.V3(want)) - Vector(H.V3((0, 0, 0)))
    if sum((f.normal.dot(w) * f.calc_area() for f in bm.faces), 0.0) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    mid = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    for loop in ends or ():
        f = bm.faces.new([bm.verts.new(H.V3(p)) for p in loop])
        f.material_index = 0
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - mid) < 0:
            f.normal_flip()
        bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP")
    bm.normal_update()
    return H.obj_from(base, bm, keys, sharp)


def flute(t0, t1, pitch, depth, d0=0.012, k=3):
    """A section of half-round flutes side by side from t0 to t1: [(t, d)]."""
    n = max(1, round((t1 - t0) / pitch))
    w = (t1 - t0) / n
    out = [(t0, 0.0)]
    for i in range(n):
        out += [(t0 + w * (i + 0.5 - 0.5 * _c(_pi * q / k)), d0 + depth * _s(_pi * q / k)) for q in range(k + 1)][0 if i == 0 else 1:]
    return out + [(t1, 0.0)]


def ribbed(t0, t1, gap=0.4, d0=0.018):
    """A flat pressed sheet with a round rib every `gap`."""
    n = max(1, round((t1 - t0) / gap))
    out = [(t0, 0.0), (t0, d0 - 0.004), (t0 + 0.004, d0)]
    for i in range(n):
        m = t0 + (t1 - t0) * (i + 0.5) / n
        if t1 - t0 > 0.12:
            out += [(m + 0.024 * x, d0 + 0.012 * h) for (x, h) in ((-1, 0), (-0.6, 0.75), (0, 1), (0.6, 0.75), (1, 0))]
    return out + [(t1 - 0.004, d0), (t1, d0 - 0.004), (t1, 0.0)]


def sheet(base, W, prof, u0, u1, way, mk, n=1, warp=None):
    """A wall sheet: its section prof [(t, d)] run from u0 to u1. way "h": along the wall (t is the
    height), "v": up it (t is along the wall). warp(a, y, d) -> (a, y, d) bends it."""
    def put(t, u, d):
        a, y = (u, t) if way == "h" else (t, u)
        if warp:
            a, y, d = warp(a, y, d)
        return W.P(a, y, d)
    rows = [[put(t, u0 + (u1 - u0) * j / n, d) for (t, d) in prof] for j in range(n + 1)]
    q = Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))
    return dn_grid(base, rows, mk, tuple(q), ends=(rows[0], rows[-1]))


def peel(edge, way, reach=0.42, out=0.2):
    """A warp: the sheet's end at `edge` (lying `way` of it) torn loose and curling off the wall."""
    def f(a, y, d):
        k = 1.0 - (a - edge) * way / reach
        if k <= 0:
            return a, y, d
        k = min(1.0, k)
        k = k * k * (0.7 + 0.3 * _s(y * 9.0 + edge))
        return a + way * 0.12 * k, y + 0.03 * k * _s(y * 5), d + out * k
    return f


def swapped(bases, fn, *a, **k):
    """Runs one of detail.py's builders for its records and openings, then takes away its plain
    box pieces named in bases."""
    before = set(bpy.data.objects.keys())
    out = fn(*a, **k)
    for q in [q for q in bpy.data.objects.keys() if q not in before and _base_of(q) in bases]:
        bpy.data.objects.remove(bpy.data.objects[q])
    return out


def u_trim(base, W, a0, a1, h, prof, mk, r=0.1, y=0.0, bed=0.0):
    """A trim running up one side of an opening, over it with round corners and down the other;
    prof [(e, d)]: e outwards from the opening's edge."""
    q6 = arc(6, 0.0, _pi / 2, True)
    path = [((a0, y), (-1, 0)), ((a0, h - r), (-1, 0))]
    path += [((a0 + r - r * _c(t), h - r + r * _s(t)), (-_c(t), _s(t))) for t in q6[1:]]
    path += [((a1 - r + r * _s(t), h - r + r * _c(t)), (_s(t), _c(t))) for t in q6]
    path += [((a1, y), (1, 0))]
    ring = [(prof[0][0], bed)] + list(prof) + [(prof[-1][0], bed)]
    return H.loft_rings(base, [[W.P(p[0] + n[0] * e, p[1] + n[1] * e, d) for (e, d) in ring] for (p, n) in path], mk)


# ---------------------------------------------------------------- the outside
def dn_wall(W, a0, a1, holes, front):
    """Bottom to top: a dark toe, steel flutes round a red belt, mint ribbed sheets (the front:
    steel flutes standing up between the windows), steel again, the upper belt, steel."""
    tag = {("x", -1): 0, ("x", 1): 1, ("z", -1): 2, ("z", 1): 3}[(W.axis, W.out)]
    r = rnd(8100 + tag)
    blast = W.axis == "z" and W.out < 0

    def run(base, y0, y1, prof, mk, length, gone=(), hurt=0.0):
        for q in rect_minus(a0 + 0.02, a1 - 0.02, y0, y1, holes):
            n = max(1, round((q[1] - q[0]) / length))
            for i in range(n):
                u, v = q[0] + (q[1] - q[0]) * i / n + 0.002, q[0] + (q[1] - q[0]) * (i + 1) / n - 0.002
                if any(u < g < v for g in gone):
                    continue
                w, m = None, 1
                if blast and abs(v - BLOWN_W[0][0]) < 0.75:
                    w, m = peel(v, -1), 8
                elif blast and abs(u - BLOWN_W[0][1]) < 0.75:
                    w, m = peel(u, 1), 8
                o = sheet(base, W, prof, u, v, "h", mk, m, w)
                if r.random() < hurt:
                    H.rust_on(o, mk, r.randint(0, 99), 0.55, k=2.6, L=0.32, **N_RUST)

    def belt(a, b):
        return [(a, 0.0), (a, 0.026), (a + 0.01, 0.036), (a + 0.03, 0.036), (a + 0.04, 0.024), (b - 0.04, 0.024), (b - 0.03, 0.036), (b - 0.01, 0.036), (b, 0.026), (b, 0.0)]
    run("Toe", 0.0, 0.13, [(-0.012, 0.0), (-0.012, 0.02), (0.125, 0.02), (0.13, 0.0)], "n_gm", 3.0)
    back_gone = (1.95,) if tag == 1 else ()
    run("SkirtFlute", 0.135, 0.495, flute(0.135, 0.495, 0.09, 0.026), "n_ch", 2.6, back_gone, 0.25)
    run("SkirtBelt", 0.5, 0.79, belt(0.5, 0.79), "n_rd", 2.2, back_gone, 0.5)
    run("SkirtFlute", 0.795, 0.895, flute(0.795, 0.895, 0.1, 0.028), "n_ch", 2.2, (), 0.2)
    run("HeadFlute", 2.745, 2.915, flute(2.745, 2.915, 0.085, 0.024), "n_ch", 2.2, (), 0.2)
    run("HeadBelt", 2.92, 3.17, belt(2.92, 3.17), "n_rd", 2.2, (), 0.5)
    run("HeadFlute", 3.175, 3.505, flute(3.175, 3.505, 0.0825, 0.024), "n_ch", 2.8, (), 0.2)
    if front:
        for q in rect_minus(a0 + 0.02, a1 - 0.02, 0.9, 2.74, holes):
            if q[3] - q[2] < 0.3 or q[1] - q[0] < 0.05:
                continue
            o = sheet("PierFlute", W, flute(q[0], q[1], 0.066, 0.024), q[2], q[3], "v", "n_ch")
            if r.random() < 0.5:
                H.rust_on(o, "n_ch", r.randint(0, 99), 0.56, low=0.95, k=2.8, L=0.32, **N_RUST)
        return
    n = round((a1 - a0) / 0.82)
    lost = {1: (2,), 2: (), 3: ()}[tag]
    for i in range(n):
        A0, A1 = a0 + 0.02 + (a1 - a0 - 0.04) * i / n + 0.003, a0 + 0.02 + (a1 - a0 - 0.04) * (i + 1) / n - 0.003
        for (x0, x1, v0, v1) in rect_minus(A0, A1, 0.9, 2.74, holes):
            if x1 - x0 < 0.05 or v1 - v0 < 0.06:
                continue
            w, m = None, 1
            if i in lost:        # fallen off: a torn strip still nailed at the top
                v0 = max(v0, 2.2)
                w, m = (lambda a, y, d, v0=v0: (a, y, d + 0.18 * max(0.0, 1 - (y - v0) / 0.4) ** 2)), 8
            mk = "n_mt" if r.random() < 0.8 else "n_ml"
            o = sheet("MintSheet", W, ribbed(x0, x1), v0, v1, "v", mk, m, w)
            if i not in lost and r.random() < 0.3:
                spots = [(W.P(r.uniform(x0, x1), r.choice((v0, v1, r.uniform(v0, v1))), 0.018), r.uniform(0.03, 0.08)) for _ in range(r.randint(1, 3))]
                chips(o, spots, [mk])
            if w is None and x1 - x0 > 0.2 and v1 - v0 > 0.3:
                for y in (v0 + 0.05, v1 - 0.05):
                    for a in (x0 + 0.05 if y < 1.5 else x1 - 0.05,):
                        H.tb("Screw", W.P(a, y, 0.014), W.P(a, y, 0.025), 0.011, "n_sd", 8)


EAVE_OUT = [(3.5, 0.1), (3.535, 0.145), (3.6, 0.16)] + [(3.62 + 0.994 * math.sin(t), 0.006 + 0.164 * math.cos(t)) for t in arc(8, 0.0, math.pi / 2, True)]
EAVE = [(3.5, -0.012)] + EAVE_OUT + [(4.613, -0.004), (4.62 - 0.3 * PENT_TAN, -0.3), (4.62 - 0.34 * PENT_TAN, -0.318), (3.98, -0.318), (3.98, -0.02)]


def dn_eave():
    """The rolled roof edge round three sides and the front's two ends, its corners turned like a
    rail car's; one length is blown off over the hole."""
    lifted = []
    for i, b in enumerate(EAVE_OUT):
        a, c = EAVE_OUT[max(0, i - 1)], EAVE_OUT[min(len(EAVE_OUT) - 1, i + 1)]
        t = math.hypot(c[0] - a[0], c[1] - a[1])
        lifted.append((b[0] - (c[1] - a[1]) / t * 0.009, b[1] + (c[0] - a[0]) / t * 0.009))
    strip = lifted + [(y - (0.02 if y > 4.5 else 0.0), d - 0.02) for (y, d) in EAVE_OUT[::-1]]

    def seg(W, u, v, seed):
        u, v = u - 0.014, v + 0.014      # its ends run on inside the round corners
        n = max(1, round((v - u) / 1.45))
        for i in range(n):
            p, q = u + (v - u) * i / n, u + (v - u) * (i + 1) / n
            o = H.loft_rings("Eave", [[W.P(a, y - (0.012 if y == 3.98 and W.axis == "x" else 0.0), d) for (y, d) in EAVE] for a in (p, q - 0.004)], "n_ma")
            H.rust_on(o, "n_ma", seed + i, 0.62, k=2.0, L=0.24, **N_RUST)
            if i:
                H.loft_rings("EaveBatten", [[W.P(a, y, d) for (y, d) in strip] for a in (p - 0.03, p + 0.026)], "n_ch")
        H.sweep_tube("EaveBead", [W.P(u, 3.515, 0.15), W.P(v, 3.515, 0.15)], 0.024, "n_ch", 8)

    for (W, u, v, seed) in ((WF_F, 0.0, PED[0], 11), (WF_F, PED[1], X1, 14), (WF_B, 0.0, X1, 21), (WF_E, 0.0, Z1, 31), (WF_W, 0.0, 2.05, 41), (WF_W, 4.25, Z1, 44)):
        seg(W, u, v, seed)
    q8 = arc(8, 0.0, _pi / 2, True)
    for (c, n0, n1) in (((0.0, 0.0), (-1, 0), (0, -1)), ((X1, 0.0), (1, 0), (0, -1)), ((0.0, Z1), (-1, 0), (0, 1)), ((X1, Z1), (1, 0), (0, 1))):
        N = [(n0[0] * _c(t) + n1[0] * _s(t), n0[1] * _c(t) + n1[1] * _s(t)) for t in q8]
        o = dn_grid("EaveCorner", [[(c[0] + n[0] * d, y, c[1] + n[1] * d) for (y, d) in EAVE_OUT] for n in N], "n_ma", (n0[0] + n1[0], 0.6, n0[1] + n1[1]))
        H.rust_on(o, "n_ma", int(c[0] * 7 + c[1]), 0.56, k=2.6, L=0.12, **N_RUST)
        H.sweep_tube("EaveBead", [(c[0] + n[0] * 0.15, 3.515, c[1] + n[1] * 0.15) for n in N], 0.024, "n_ch", 8)
        H.revolve("CornerBead", [(-0.02, 0.0), (-0.02, 0.062), (3.505, 0.062), (3.505, 0.0)], (c[0], 0.0, c[1]), "y", "n_ch", 24)
    # the length that came off: its crumpled skin hangs by the last screws beside the hole
    rows = []
    for j in range(8):
        k = j / 7
        rows.append([WF_W.P(4.32 + 0.113 * i + 0.22 * k + 0.02 * _s(i * 1.3 + j), 3.82 - 1.05 * k - 0.03 * i * k, 0.185 + 0.12 * min(1.0, k * 2.5) + 0.035 * _s(k * 8 + i * 0.5) + 0.02 * _s(i * 1.1)) for i in range(7)])
    o = dn_grid("EaveTorn", rows, "n_ma", (-1, 0, 0), 60)
    H.thicken(o, 0.01)
    H.rust_on(o, "n_ma", 5, 0.5, k=3.0, L=0.2, **N_RUST)


def dn_pediment():
    """The sign's wall: mint flutes standing up behind it, a steel cap rolled over the top."""
    W = WF_F
    u, n = PED[0] + 0.005, 6
    w = (PED[1] - PED[0] - 0.01) / n
    for i in range(n):
        o = sheet("PedFlute", W, flute(u + w * i + 0.002, u + w * (i + 1) - 0.002, 0.116, 0.022), 3.51, 5.66, "v", "n_mt")
        if i in (0, 4):
            H.rust_on(o, "n_mt", 60 + i, 0.5, k=1.8, L=0.2, **N_RUST)
    top = PED[2]
    prof = [(top - 0.17, 0.0), (top - 0.17, 0.05), (top - 0.15, 0.066)] + [(top - 0.06 + 0.07 * _s(t), 0.006 + 0.064 * _c(t)) for t in arc(6, 0.0, _pi / 2, True)]
    prof += [(top + 0.011, -0.002), (top + 0.018 - 0.3 * PENT_TAN, -0.3), (top - 0.01 - 0.315 * PENT_TAN, -0.316), (top - 0.68, -0.316), (top - 0.68, -0.28)]
    L = PED[1] - PED[0]
    for i in range(5):
        p, q = PED[0] - 0.03 + (L + 0.06) * i / 5, PED[0] - 0.03 + (L + 0.06) * (i + 1) / 5 - 0.004
        o = H.loft_rings("PedCap", [[W.P(a, y, d) for (y, d) in prof] for a in (p, q)], "n_ch")
        H.rust_on(o, "n_ch", 70 + i, 0.5, k=2.2, L=0.2, **N_RUST)
    B = W.inner(T)
    for i in range(5):
        p = PED[0] + L * i / 5
        o = sheet("PedBack", B, ribbed(p + 0.003, p + L / 5 - 0.003, 0.35), 4.12, top - 0.69, "v", "n_st")
        if i in (1, 3):
            H.rust_on(o, "n_st", 80 + i, 0.4, k=1.8, L=0.2, **N_RUST)
    for (a, e) in ((PED[0], -1), (PED[1], 1)):      # its two narrow ends
        E_ = Batch("PedEnd")
        E_.plate(lambda z, y, d, a=a, e=e: (a + e * d, y, z), [(0.004, 4.6), (T - 0.004, 4.13), (T - 0.004, top - 0.56), (0.004, top - 0.08)], 0.0, 0.014, "n_ch", 0.004)
        E_.done()


def dn_window(W, a0, a1, y0, y1, open_):
    """A bus window: a pressed steel surround with round corners, a sash set in mid-wall."""
    e = 0.052 if open_ else 0.026
    H.frame_ring("WinTrim", H.rrect(a0 - 0.1, a1 + 0.1, y0 - 0.1, y1 + 0.1, 0.13, 6), W.P, 0.0, e, 0.102, "n_ch")
    H.sweep_tube("WinBead", [W.P(a, y, e - 0.003) for (a, y) in H.rrect(a0 - 0.052, a1 + 0.052, y0 - 0.052, y1 + 0.052, 0.085, 4)], 0.018, "n_st", 6, closed=True)
    H.loft_rings("WinDrip", [[W.P(a, y0 - 0.108 + y, d) for (y, d) in ((0.0, 0.0), (0.0, 0.075), (0.012, 0.082), (0.024, 0.075), (0.045, 0.0))] for a in (a0 - 0.13, a1 + 0.13)], "n_ch")
    B = Batch("WinHead")         # the plain strip between the surround and the steel above it
    B.plate(W.P, [(a0 - 0.137, y1 + 0.09), (a1 + 0.137, y1 + 0.09), (a1 + 0.137, y1 + 0.146), (a0 - 0.137, y1 + 0.146)], 0.0, 0.043, "n_st", 0.0)
    for (u, v) in ((a0 - 0.11, a0 - 0.04), (a1 + 0.04, a1 + 0.11)):      # and behind its round corners
        B.plate(W.P, [(u, y1 + 0.04), (v, y1 + 0.04), (v, y1 + 0.095), (u, y1 + 0.095)], 0.0, 0.0115, "n_st", 0.0)
    B.done()
    if open_:
        def P(a, y, d):
            return W.P(a, y, d - 0.17)
        H.frame_ring("Sash", H.rrect(a0, a1, y0, y1, 0.07, 5), P, -0.025, 0.025, 0.05, "n_st")
        H.frame_ring("SashSeal", H.rrect(a0 + 0.045, a1 - 0.045, y0 + 0.045, y1 - 0.045, 0.04, 4), P, 0.0, 0.006, 0.014, "n_gm")


def dn_hood():
    """Over the street door: a half-round red hood banded in steel, a milk glass lens under it."""
    W, cx = WF_F, 5.0
    out = [(cx + 0.82 * _c(t), 0.36 * abs(_s(t)) ** 0.8) for t in arc(20, 0.0, _pi, True)]
    ring = lambda y, k: [W.P(cx + (a - cx) * k, y, d * k - 0.012) for (a, d) in out]
    o = H.loft_rings("Hood", [ring(2.6, 0.93), ring(2.6, 0.985), ring(2.615, 1.0), ring(2.8, 1.0), ring(2.83, 0.97), ring(2.86, 0.8), ring(2.872, 0.5)], "n_rr")
    H.rust_on(o, "n_rr", 3, 0.5, k=3.0, L=0.12, **N_RUST)
    for y in (2.635, 2.705, 2.775):
        H.sweep_tube("HoodBand", [W.P(cx + (a - cx) * 1.004, y, d * 1.01) for (a, d) in out], 0.013, "n_ch", 8)
    H.revolve("HoodLensRim", [(0.004, 0.0), (0.004, 0.15), (-0.014, 0.15), (-0.02, 0.135), (-0.02, 0.0)], (cx, 2.6, -0.18), "y", "n_ch", 30)
    H.revolve("HoodLens", [(-0.016, 0.0), (-0.016, 0.125), (-0.04, 0.11), (-0.056, 0.07), (-0.06, 0.0)], (cx, 2.6, -0.18), "y", "sec_light", 28)


def dn_glass_door():
    """The street door swung right back on one hinge: steel stiles, cracked glass, a push bar."""
    w, h = 1.0, 2.25
    with H.sub((DOOR_FRONT[0] + 0.02, 0.02, -0.06), yaw=-95, roll=0):
        F = lambda u, v, d: (u, v, d)
        H.frame_ring("DoorStile", H.rrect(0.0, w, 0.0, h, 0.02, 3), F, -0.022, 0.022, 0.085, "n_ch", grip=0.0)
        H.rb("DoorKick", 0.08, w - 0.08, 0.08, 0.5, -0.014, 0.014, 0.006, "n_rd")
        H.rb("DoorKickRail", 0.08, w - 0.08, 0.48, 0.54, -0.021, 0.021, 0.008, "n_ch")
        for s in (-1, 1):
            H.sweep_tube("DoorPush", H.smooth_path([(0.06, 1.05, s * 0.018), (0.1, 1.05, s * 0.06), (w - 0.1, 1.12, s * 0.06), (w - 0.06, 1.12, s * 0.018)], 4), 0.014, "n_br", 10)
            B = Batch("DoorCard")
            B.plate(lambda u, v, d, s=s: (u, v, s * (0.0065 + d)), H.rrect(0.3, 0.7, 1.4, 1.64, 0.03, 3), 0.0, 0.008, "n_pa", 0.0)
            B.done()
            for (t, y, q) in (("OPEN", 1.56, 0.085), ("TO SUGGESTIONS", 1.455, 0.03)):
                H.text_mesh("DoorText", t, q, lambda u, v, d, s=s, y=y: (0.5 + s * u, y + v, s * (0.014 + d)), 0.007, "n_rd", bold=0.006, res=1)
        H.slab("DoorPane", [(0.075, 0.53), (w - 0.075, 0.53), (w - 0.075, h - 0.5), (0.72, h - 0.62), (0.55, h - 0.3), (0.3, h - 0.45), (0.075, h - 0.2)], F, -0.006, 0.006, "city_glass")


def dn_step(W, a0, a1, deep, seed):
    """A low cast step with round front corners, its nosing painted once."""
    R = 0.14
    q6 = arc(6, 0.0, _pi / 2, True)
    out = [(a0, 0.0), (a0, deep - R)] + [(a0 + R - R * _c(t), deep - R + R * _s(t)) for t in q6[1:]]
    out += [(a1 - R + R * _s(t), deep - R + R * _c(t)) for t in q6] + [(a1, 0.0)]
    o = H.loft_rings("StepSlab", [[W.P(a, y, d - k if d > 0 else -0.014) for (a, d) in out] for (y, k) in ((-0.03, 0.0), (0.045, 0.0), (0.058, 0.012))], "n_cd")
    H.densify(o, 0.2)

    def edge(p, n):
        d = abs((p.z if W.axis == "x" else p.x) - W.plane)
        return 0.06 - abs(deep - 0.05 - d) + 0.06 * H.N3(p, 6.0, seed) - 0.01
    H.paint_rules(o, [("n_ye", edge, ["n_cd"])])


def dn_doors():
    W = WF_F
    three = []
    for (e, d) in ((0.0, 0.07), (0.075, 0.056), (0.15, 0.042)):     # three round steps back from the opening
        three += [(e + 0.0375 - 0.0375 * _c(t), 0.01 + (d - 0.01) * _s(t)) for t in arc(8, 0.0, _pi, True)]
    u_trim("Portal", W, DOOR_FRONT[0], DOOR_FRONT[1], 2.4, three, "n_ch", 0.06, y=-0.045)
    dn_hood()
    dn_glass_door()
    dn_step(W, DOOR_FRONT[0] - 0.3, DOOR_FRONT[1] + 0.3, 0.6, 3)
    u_trim("BackTrim", WF_B, DOOR_BACK[0], DOOR_BACK[1], 2.3, [(0.0, 0.03), (0.01, 0.042), (0.125, 0.042), (0.135, 0.03)], "n_st", 0.04, y=-0.045)
    B = Batch("BackHead")       # steel behind the trim's round corners
    B.plate(WF_B.P, [(DOOR_BACK[0] - 0.14, 2.305), (DOOR_BACK[1] + 0.14, 2.305), (DOOR_BACK[1] + 0.14, 2.45), (DOOR_BACK[0] - 0.14, 2.45)], 0.0, 0.0115, "n_st", 0.0)
    B.plate(lambda u, v, w: (DOOR_BACK[1] - w, v, u), [(Z1 - T, 0.0), (Z1, 0.0), (Z1, DOOR_BACK[3]), (Z1 - T, DOOR_BACK[3])], 0.0, 0.007, "n_st", 0.0)     # the strike jamb, lined
    B.done()
    dn_step(WF_B, DOOR_BACK[0] - 0.3, DOOR_BACK[1] + 0.3, 0.5, 8)
    # over the back door: a bulkhead lamp, its glass jar in a wire cage
    W, a, y = WF_B, (DOOR_BACK[0] + DOOR_BACK[1]) / 2, 2.58
    H.revolve("JarBase", [(0.0, 0.0), (0.02, 0.085), (0.045, 0.085), (0.06, 0.06), (0.1, 0.055), (0.1, 0.0)], W.P(a, y, 0.0), "z", "n_gm", 24)
    H.revolve("JarLamp", [(0.095, 0.0), (0.095, 0.046), (0.15, 0.052), (0.2, 0.044), (0.222, 0.024), (0.228, 0.0)], W.P(a, y, 0.0), "z", "sec_light", 22)
    for t in arc(4):
        H.sweep_tube("JarCage", H.smooth_path([W.P(a + k * _c(t), y + k * _s(t), d) for (k, d) in ((0.055, 0.09), (0.066, 0.14), (0.062, 0.2), (0.034, 0.24), (0.004, 0.248))], 3), 0.0045, "n_sd", 6)
    H.hoop("JarCage", [(0.15 + 0.005 * _s(t), 0.066 + 0.005 * _c(t)) for t in arc(6)], W.P(a, y, 0.0), "z", "n_sd", 22)
    H.sweep_tube("JarConduit", H.smooth_path([W.P(a, y + 0.06, 0.03), W.P(a, y + 0.35, 0.05), W.P(a, 3.2, 0.05), W.P(a + 0.06, 3.46, 0.05)], 4), 0.014, "n_st", 10)


def dn_signs():
    """The belt's lettering on the street side and the back's painted board."""
    for (t, a, g) in (("BOOTHS", 3.35, 0.15), ("STOOLS", 1.4, 0.15), ("EXITS", 7.1, 0.15)):
        dn_text(WF_F, t, g, a, 0.645, 0.0235, "n_cr", 0.011, 0.006)
    for (t, a) in (("PIE", 7.25), ("COFFEE", 3.6), ("REGRETS", 1.35)):
        dn_text(WF_F, t, 0.115, a, 3.045, 0.0235, "n_cr", 0.011, 0.005)
    W, d0 = WF_B, 0.034
    P_ = H.rrect(2.75, 5.85, 1.12, 2.6, 0.1, 6)
    B = Batch("AdBoard")
    B.plate(W.P, H.offset2d(P_, 0.012), 0.0, d0, "n_cr", 0.008)
    H.rust_on(B.done(), "n_cr", 17, 0.62, k=1.8, L=0.2, **N_RUST)
    H.frame_ring("AdRim", P_, W.P, 0.0, d0 + 0.014, 0.05, "n_rd")
    dn_text(W, "COFFEE", 0.38, 4.7, 2.2, d0 - 0.001, "n_rd", 0.01, 0.012)
    dn_text(W, "BLACK AS", 0.19, 4.7, 1.79, d0 - 0.001, "n_mg", 0.01, 0.008)
    dn_text(W, "THE FUTURE", 0.19, 4.7, 1.5, d0 - 0.001, "n_mg", 0.01, 0.008)
    M = Batch("AdCup")       # a fat cup on its saucer, curls of steam
    cx, cy = 3.3, 1.72
    M.plate(W.P, [(cx + 0.34 * _c(t), cy - 0.26 + 0.05 * _s(t)) for t in arc(24)], d0 - 0.004, d0 + 0.008, "n_mg", 0.0)
    M.plate(W.P, [(cx - 0.24, cy + 0.14), (cx - 0.21, cy - 0.08), (cx - 0.13, cy - 0.22), (cx + 0.13, cy - 0.22), (cx + 0.21, cy - 0.08), (cx + 0.24, cy + 0.14)], d0 - 0.004, d0 + 0.015, "n_rd", 0.004)
    M.plate(W.P, [(cx + 0.21 * _c(t), cy + 0.14 + 0.035 * _s(t)) for t in arc(20)], d0, d0 + 0.023, "n_bk", 0.002)
    M.done()
    H.sweep_tube("AdCupEar", H.smooth_path([W.P(cx + 0.2, cy + 0.08, d0 + 0.004), W.P(cx + 0.34, cy + 0.06, d0 + 0.004), W.P(cx + 0.32, cy - 0.08, d0 + 0.004), W.P(cx + 0.17, cy - 0.13, d0 + 0.004)], 5), 0.018, "n_rd", 8)
    for q in (-1, 0, 1):
        H.sweep_tube("AdSteam", H.smooth_path([W.P(cx + q * 0.12 + 0.03 * (1 if k % 2 else -1), cy + 0.24 + 0.1 * k, d0) for k in range(5)], 3), 0.013, "n_mg", 6)


def dn_back():
    """What the street never sees: an extractor, pipes, a delivery plate, a meter."""
    W = WF_B
    a, y = 6.35, 1.95
    H.frame_ring("FanBox", H.rrect(a - 0.25, a + 0.25, y - 0.25, y + 0.25, 0.04, 4), W.P, 0.0, 0.09, 0.035, "n_st")
    B = Batch("FanDark")
    B.plate(W.P, H.rrect(a - 0.23, a + 0.23, y - 0.23, y + 0.23, 0.02, 2), 0.0, 0.038, "n_bk", 0.0)
    B.done()
    for k in range(5):
        with frame_of(W, a, y - 0.17 + 0.085 * k, 0.062):
            H.bx("FanSlat", (0, 0, 0), (0.22, 0.034, 0.004), "n_st" if k != 3 else "n_ch", pitch=-38 if k != 3 else -70)
    for x in (0.42, 6.78):       # downpipes out of the rolled edge
        H.loft_rings("Hopper", [[W.P(x + u, y, 0.1 + v) for (u, v) in H.rrect(-s * 1.3, s * 1.3, -s, s, 0.03, 4)] for (y, s) in ((3.1, 0.045), (3.2, 0.07), (3.4, 0.075), (3.42, 0.084), (3.5, 0.084))], "n_st")
        o = H.sweep_tube("Pipe", H.smooth_path([W.P(x, 3.12, 0.1), W.P(x, 1.8, 0.1), W.P(x, 0.4, 0.1), W.P(x, 0.22, 0.14), W.P(x, 0.1, 0.26)], 4), 0.045, "n_st", 12)
        H.rust_on(o, "n_st", int(x), 0.56, k=3.0, L=0.3, **N_RUST)
        for y in (0.65, 1.8, 2.83):
            H.hoop("PipeStrap", [(-0.014, 0.044), (-0.014, 0.057), (0.014, 0.057), (0.014, 0.044)], W.P(x, y, 0.1), "y", "n_gm", 18)
            H.rb("PipeStrap", x - 0.07, x + 0.07, y - 0.013, y + 0.013, Z1 + 0.012, Z1 + 0.06, 0.004, "n_gm")
    W = WF_E
    B = Batch("GoodsPlate")
    B.plate(W.P, H.rrect(2.75, 3.75, 1.45, 2.1, 0.05, 4), 0.0, 0.034, "n_cr", 0.006)
    B.plate(W.P, [(3.0, 1.59), (3.5, 1.59), (3.5, 1.63), (3.0, 1.63)], 0.03, 0.044, "n_rd", 0.0)
    B.plate(W.P, [(3.66, 1.61), (3.5, 1.69), (3.5, 1.53)], 0.03, 0.044, "n_rd", 0.0)
    B.done()
    dn_text(W, "DELIVERIES", 0.12, 3.25, 1.98, 0.0335, "n_rd", 0.009, 0.004)
    dn_text(W, "AND REMORSE", 0.09, 3.25, 1.81, 0.0335, "n_mg", 0.009, 0.003)
    H.rb("MeterBox", X1 + 0.018, X1 + 0.13, 1.5, 1.95, 0.62, 0.92, 0.015, "n_st")
    H.revolve("MeterGlass", [(0.0, 0.105), (0.02, 0.105), (0.06, 0.09), (0.085, 0.05), (0.09, 0.0)], (X1 + 0.128, 1.78, 0.77), "x", "n_ch", 28)
    H.sweep_tube("Conduit", [(X1 + 0.072, 1.94, 0.77), (X1 + 0.072, 3.5, 0.77)], 0.02, "n_st", 12)
    H.sweep_tube("Conduit", [(X1 + 0.06, 1.51, 0.77), (X1 + 0.06, 0.0, 0.77)], 0.018, "n_st", 12)
    for y in (0.35, 1.2, 2.3, 2.83):
        H.rb("ConduitClip", X1 + 0.015, X1 + 0.1, y - 0.012, y + 0.012, 0.735, 0.805, 0.005, "n_gm")


def dn_ac():
    """The old cooler through the kitchen wall: a round-edged case, slats, bent brackets."""
    with clutter("WindowAC", col=("fixed", (8.6, 9.12, 2.3, 2.76, 1.64, 2.36)), separate=False):
        o = H.rb("ACCase", 8.58, 9.1, 2.3, 2.76, 1.64, 2.36, 0.035, "n_pw")
    H.rust_on(o, "n_pw", 9, 0.36, low=2.31, k=3.4, L=0.13, **N_RUST)
    F = lambda u, v, w: (9.098 + w, v, u)
    H.frame_ring("ACFrame", H.rrect(1.69, 2.31, 2.35, 2.71, 0.03, 4), F, 0.0, 0.02, 0.03, "n_st")
    B = Batch("ACDark")
    B.plate(F, H.rrect(1.71, 2.29, 2.37, 2.69, 0.02, 2), 0.0, 0.0085, "n_bk", 0.0)
    B.done()
    for k in range(7):
        H.bx("ACSlat", (9.112, 2.405 + k * 0.042, 2.0), (0.012, 0.004, 0.29), "n_st", roll=-35)
    for z in (1.74, 2.26):
        H.beam("ACBracket", (8.6, 2.28, z), (9.06, 2.28, z), H.l_poly(0.03, 0.03, 0.005), (0, 0, 1), "n_sd", v=(0, 1, 0))
        H.tb("ACBracket", (8.61, 1.98, z), (9.0, 2.28, z), 0.011, "n_sd", 8)
    H.sweep_tube("ACDrain", H.smooth_path([(8.9, 2.31, 2.1), (8.9, 2.2, 2.1), (8.72, 2.1, 2.12), (8.655, 1.6, 2.12), (8.655, 0.9, 2.12)], 5), 0.009, "n_gm", 8)


def dn_roof():
    with clutter("HoodStack", col=("hull", ("HoodStack", "HoodStackCap")), separate=True):   # solid, like it looks
        rbox("HoodStack", 6.25, 6.65, ROOF, ROOF + 0.4, 0.34, 0.68, 0.03, "n_st")
        hull("HoodStackCap", [(x, ROOF + 0.42, z) for x in (6.17, 6.73) for z in (0.26, 0.76)] + [(6.45, ROOF + 0.62, 0.51)], "n_sd", collide=False)
    H.loft_rings("StackFlash", [[(6.45 + u, y, 0.51 + v) for (u, v) in H.rrect(-a, a, -a * 0.85, a * 0.85, 0.04, 4)] for (y, a) in ((ROOF - 0.004, 0.3), (ROOF + 0.012, 0.3), (ROOF + 0.03, 0.235), (ROOF + 0.1, 0.215))], "n_gm", cap=False)
    for s in (-1, 1):
        for k in range(3):
            H.bx("StackSlat", (6.45 + s * 0.2, ROOF + 0.2 + 0.07 * k, 0.51), (0.012, 0.02, 0.13), "n_gm", roll=s * -30)
    for (x, z, h) in ((4.0, 4.6, 0.3), (7.6, 2.6, 0.26)):
        o = H.revolve("Vent", [(-0.004, 0.2), (0.012, 0.2), (0.03, 0.12), (0.07, 0.09), (0.09, 0.08), (h, 0.08), (h, 0.07), (h - 0.1, 0.07), (h - 0.1, 0.0)], (x, ROOF, z), "y", "n_st", 24)
        for a in (0.4, 2.5, 4.6):
            H.tb("VentLeg", (x + 0.083 * _c(a), ROOF + h - 0.05, z + 0.083 * _s(a)), (x + 0.1 * _c(a), ROOF + h + 0.075, z + 0.1 * _s(a)), 0.006, "n_gm", 6)
        H.revolve("VentHat", [(0.06, 0.16), (0.066, 0.165), (0.12, 0.05), (0.125, 0.0), (0.115, 0.0), (0.11, 0.045), (0.058, 0.155)][::-1], (x, ROOF + h, z), "y", "n_ch", 24)
    for (x, z) in ((0.8, 0.8), (7.8, 5.4)):
        H.revolve("Drain", [(-0.004, 0.16), (0.014, 0.16), (0.02, 0.15), (0.02, 0.1), (0.008, 0.095), (0.008, 0.0)], (x, ROOF, z), "y", "n_gm", 24)
        for a in arc(4, 0.0, _pi):
            H.sweep_tube("DrainCage", [(x + 0.085 * _c(t) * _c(a), ROOF + 0.008 + 0.07 * _s(t), z + 0.085 * _c(t) * _s(a)) for t in arc(6, 0.0, _pi, True)], 0.006, "n_gm", 5)
    B = Batch("FeltPatch")       # patches of newer felt, tarred down
    for (x, z, a, b, t) in ((4.2, 3.0, 0.9, 0.55, 0.2), (5.6, 4.9, 0.6, 0.5, -0.3), (1.6, 1.7, 0.5, 0.45, 0.1)):
        B.plate(lambda u, v, w, x=x, z=z, t=t: (x + u * _c(t) - v * _s(t), ROOF + w, z + u * _s(t) + v * _c(t)), H.rrect(-a, a, -b, b, 0.06, 3), 0.0, 0.0105, "n_gm", 0.003)
    B.done()
