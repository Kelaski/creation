# door.glb, every door leaf in the game (small-map asset redo): four styles, each leaf built to its
# real size. Replaces interior_py/kit.py's door() and door_set(). Build the buildings first (their
# proud/<building>.json "door_leaves" list [w, h, damage, style]), then
#   blender -b -P tools/blender/gen_here.py -- assets/source/interior/door_py/door_set.py "door_set()"
# Styles: 0 four raised panels; 1 five lying panels; 2 a steel service door: pressed skin, louver,
# wired window painted over, push plate; 3 a swing door with a brass porthole, painted over too
# (no leaf can be seen through). damage (a seed): a panel kicked out with splinters, knob or hinge
# gone, heavy chipping, a boot print. Frame: hinge edge on x = 0, leaf along +x, centered on z = 0,
# 4.5 cm thick; flat parts stay within DOOR_DEPTH (detail.py, 3.95 cm) of the middle.
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/interior/hand_py/build.py"), encoding="utf-8").read())
import json as _json
T = 0.0225
KEY_Y = 1.0      # the knob's height
COLORS.update(roles({"dl_paint": "wall_cream", "dl_wood": "wood_lt", "dl_prime": "stone", "dl_ply": "wood", "dl_steel": "steel", "dl_dk": "steel_dk", "dl_gm": "gunmetal",
                     "dl_brass": "brass", "dl_scuff": "rubber", "dl_black": "black", "dl_glass": "glass_paint", "dl_film": "denim", "dl_rust": "rust", "dl_soil": "soil", "dl_boot": "trim_charcoal"}))
SWAP = {"dl_paint": "city_doorpaint", "dl_wood": "city_oak"}     # the game's shared materials (Door repaints doorpaint)


def door_key(wmm, hmm, damage=0, style=0):
    return "Door_w%04d_h%04d" % (wmm, hmm) + ("_d%d" % damage if damage else "") + ("_s%d" % style if style else "")


def _variants():
    keys = {(1000, 2200, 0, 0)}
    for f in sorted(_glob.glob(ROOT + "assets/source/buildings/proud/*.json")):
        with open(f, encoding="utf-8") as fh:
            for q in _json.load(fh).get("door_leaves", []):
                keys.add((int(round(q[0] * 1000)), int(round(q[1] * 1000)), int(q[2]), int(q[3]) if len(q) > 3 else 0))
    return sorted(keys)


def _panels(w, h, style):
    """The openings between stiles and rails: (x0, x1, y0, y1)."""
    st = 0.115
    if style == 1:
        y0, y1, n, g = 0.27, h - 0.13, 5, 0.075
        H_ = (y1 - y0 - g * (n - 1)) / n
        return [(st, w - st, y0 + k * (H_ + g), y0 + k * (H_ + g) + H_) for k in range(n)]
    m = w * 0.5
    return [(st, m - 0.045, 1.18, h - 0.16), (m + 0.045, w - st, 1.18, h - 0.16), (st, m - 0.045, 0.3, 1.0), (m + 0.045, w - st, 0.3, 1.0)]


def _box(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def _round_edges(o, r, seg=2):
    """Rounds every square edge: the door's own arris and the molding round each opening."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    E = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 1.0]
    bmesh.ops.bevel(bm, geom=E, offset=r, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(o.data)
    bm.free()
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(35.0))


def _worn(o, w, h, seed, heavy, keys=("dl_paint",), core="dl_wood", halo="dl_prime"):
    """Paint gone where hands, boots and keys work: round the knob, along the latch edge, the foot."""
    r = __import__("random").Random(seed)
    spots = []
    n = 12 if heavy else 7
    for k in range(n):
        e = r.random()
        if e < 0.4:
            x, y = w - r.uniform(0.0, 0.05), KEY_Y + r.gauss(0.05, 0.3)
        elif e < 0.7:
            x, y = r.uniform(0.05, w - 0.05), r.uniform(0.0, 0.03)
        else:
            x, y = r.choice((r.uniform(0.0, 0.02), r.uniform(0.1, w - 0.1))), r.uniform(0.25, h - 0.05)
        spots.append((x, min(max(y, 0.0), h), r.choice((-T, T)), r.uniform(0.012, 0.03) * (1.7 if heavy else 1.0)))

    def f(p, k):
        best = -1.0
        for (x, y, z, q) in spots:
            d2 = (p[0] - x) ** 2 + ((p[1] - y) * 0.7) ** 2 + (p[2] - z) ** 2
            if d2 < 0.02:
                best = max(best, q * k * (1.0 + 0.6 * N3(p, 14.0, q * 90)) - math.sqrt(d2))
        return best
    densify(o, 0.12)      # dissolved back to big faces by paint_rules, but for the chips
    fine(o, lambda p: f(p, 1.2), 0.024 if heavy else 0.02, 0.02)
    paint_rules(o, [(halo, lambda p, n: f(p, 1.35), keys), (core, lambda p, n: f(p, 0.95), list(keys) + [halo])])
    for v in o.data.vertices:
        v.co.x = min(w, max(0.0, v.co.x))


def _hinges(h, seed, skip=None):
    """Three sprung hinges: plates on both faces, a barrel at each corner the leaf turns on."""
    for k, y in enumerate((0.25, h * 0.5, h - 0.25)):
        if k == skip:       # torn off
            continue
        for s in (-1, 1):
            rb("HingePlate", 0.0005, 0.052, y - 0.05, y + 0.05, min(s * 0.019, s * (T + 0.007)), max(s * 0.019, s * (T + 0.007)), 0.002, "dl_steel")
            for j in range(3):
                a = y - 0.054 + j * 0.037
                revolve("HingeBarrel", [(0.0, 0.0), (0.0, 0.0066), (0.0012, 0.0078), (0.0328, 0.0078), (0.034, 0.0066), (0.034, 0.0)], (0.0065, a, s * (T + 0.0075)), "y", "dl_steel", 12)
            for dy in (-0.032, 0.0, 0.032):
                revolve("HingeScrew", [(0.0, 0.006), (s * 0.0022, 0.004), (s * 0.0022, 0.0)], (0.034, y + dy, s * (T + 0.0069)), "z", "dl_gm", 8)


def _knob(w, gone, mk="dl_brass"):
    kx = w - 0.07
    for s in (-1, 1):
        revolve("Rose", [(s * a, b) for (a, b) in ((-0.003, 0.0), (-0.003, 0.034), (0.004, 0.034), (0.0075, 0.03), (0.009, 0.022), (0.012, 0.019), (0.012, 0.0))], (kx, KEY_Y, s * T), "z", mk if not gone else "dl_gm", 32)
        if gone:
            revolve("KnobHole", [(s * a, b) for (a, b) in ((0.004, 0.0), (0.004, 0.0105), (0.0185, 0.0105), (0.0185, 0.0))], (kx, KEY_Y, s * T), "z", "dl_black", 16)
        else:
            prof = [(0.008, 0.0), (0.008, 0.0135), (0.026, 0.0115), (0.034, 0.0155), (0.039, 0.024), (0.047, 0.0295), (0.056, 0.0298), (0.064, 0.026), (0.069, 0.018), (0.0705, 0.008), (0.0705, 0.0)]
            revolve("Knob", [(s * a, b) for (a, b) in prof], (kx, KEY_Y, s * T), "z", mk, 32)
        F = lambda u, v, d, s=s: (kx + u, KEY_Y - 0.115 + v, s * (T + d))
        slot = [(0.0055 * math.cos(t), 0.006 + 0.0055 * math.sin(t)) for t in [-0.9 + (math.pi + 1.8) * k / 12 for k in range(13)]] + [(-0.0045, -0.014), (0.0045, -0.014)]
        E_ = [(0.0155 * math.cos(t), 0.03 * math.sin(t)) for t in [2 * math.pi * k / 28 for k in range(28)]]
        plate("KeyPlate", E_, [slot], F, -0.003, 0.0125, mk)
        plate("KeyHole", [(a * 1.3, b * 1.3) for (a, b) in slot], [], F, -0.003, 0.0065, "dl_black")


def _kick(w, seed, y1=0.2):
    """A brushed steel kick plate each side: dented, scuffed by boots, screwed at its corners."""
    r = __import__("random").Random(seed)
    for s in (-1, 1):
        P_ = rrect(0.045, w - 0.045, 0.018, y1, 0.012, 4)
        F = lambda u, v, d, s=s: (u, v, s * (T + d))
        o = loft_rings("KickPlate", [[F(u, v, d) for (u, v) in q] for (q, d) in ((P_, -0.004), (P_, 0.0062), (offset2d(P_, 0.0025), 0.0085))], "dl_steel")
        spots = [(r.uniform(0.12, w - 0.12), r.uniform(0.04, y1 - 0.02), r.uniform(0.25, 0.9), r.uniform(0.04, 0.09)) for _ in range(4)]

        def f(p, n):      # boot scuffs: short leaning strokes
            b = -1.0
            for (x, y, t, L) in spots:
                dx, dy = p[0] - x, p[1] - y
                u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
                b = max(b, 0.0085 * (1 - (u / L) ** 2) - abs(v + 0.12 * u * u / L) + 0.003 * N3(p, 30, 3))
            return b
        fine(o, lambda p: f(p, None), 0.016, 0.02)
        paint_rules(o, [("dl_scuff", f, ["dl_steel"])])
        for x in (0.07, w * 0.5, w - 0.07):
            for y in (0.04, y1 - 0.022):
                revolve("KickScrew", [(0.0, 0.0062), (s * 0.002, 0.005), (s * 0.0028, 0.0)], (x, y, s * (T + 0.0082)), "z", "dl_gm", 10)


def _raised(x0, x1, y0, y1, s, style):
    """One panel's face: a flat margin, a wide chamfer, a raised field."""
    Q = _box(x0 - 0.006, x1 + 0.006, y0 - 0.006, y1 + 0.006)
    g, c = 0.018, 0.034 if style else 0.045     # margin, a little step, the wide slope, a step up to the field
    rings = [(Q, 0.0), (Q, 0.009), (offset2d(Q, g), 0.009), (offset2d(Q, g + 0.0012), 0.0122), (offset2d(Q, g + c), 0.0168), (offset2d(Q, g + c + 0.0012), 0.0192)]
    return loft_rings("Panel", [[(u, v, s * d) for (u, v) in q] for (q, d) in rings], "dl_paint", sharp=12.0)


def _ring_mold(base, ring, prof, F, mk):
    """A molding with section prof [(inwards, height)] run round a closed outline, true at its corners."""
    bm = bmesh.new()
    loops = [[bm.verts.new(V3(F(u, v, d))) for (u, v) in offset2d(ring, q)] for (q, d) in prof]
    n = len(ring)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    z = F(0, 0, 1)[2]
    top = max(bm.faces, key=lambda f: -f.calc_center_median().y * z)
    if -top.normal.y * z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return obj_from(base, bm, [mk], 60.0)


def _kicked_out(x0, x1, y0, y1, r):
    """What a boot left of a panel: a jagged rim of thin ply, long splinters along the grain."""
    cx, cy = (x0 + x1) / 2 + r.uniform(-0.02, 0.02), (y0 + y1) / 2 + r.uniform(-0.05, 0.05)
    a, b = (x1 - x0) / 2, (y1 - y0) / 2
    hole, n = [], 30
    for k in range(n):
        t = 2 * math.pi * k / n
        c, q = math.cos(t), math.sin(t)
        edge = min(a / max(abs(c), 1e-3), b / max(abs(q), 1e-3))
        f = (r.uniform(0.8, 0.93) if k % 2 else r.uniform(0.5, 0.76)) if abs(q) > 0.55 else (r.uniform(0.84, 0.93) if k % 2 else r.uniform(0.66, 0.82))
        hole.append((cx + c * edge * f * 0.96, cy + q * edge * f * 0.96))
    o = plate("PanelLeft", _box(x0 - 0.006, x1 + 0.006, y0 - 0.006, y1 + 0.006), [hole], lambda u, v, d: (u, v, d), -0.0065, 0.0065, "dl_paint")
    segs = list(zip(hole, hole[1:] + hole[:1]))

    def E(p):       # how far p is from the broken edge
        best = 9.0
        for ((ax, ay), (bx_, by)) in segs:
            dx, dy = bx_ - ax, by - ay
            t = min(1.0, max(0.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy))
        return best
    densify(o, 0.08)
    fine(o, lambda p: 0.008 - E(p), 0.022, 0.015)
    paint_rules(o, [("dl_wood", lambda p, n: 0.007 + 0.006 * N3(p, 20, 1) - E(p) if abs(n[2]) > 0.5 else 1.0, ["dl_paint"])])


def _wood_leaf(w, h, damage, style, seed):
    r = __import__("random").Random(1000 + damage) if damage else None
    P_ = _panels(w, h, style)
    kicked, gone, torn = [], False, None
    if damage:
        kicked = [r.choice((2, 3)) if style == 0 else r.choice((1, 2))]
        if r.random() < 0.35:
            kicked.append(0 if style == 0 else 4)
        gone = damage % 2 == 1      # odd seeds lose the knob; a leaf lying flat rests on it (even)
        torn = r.choice((0, 2)) if r.random() < 0.6 else None
    o = plate("Leaf", _box(0, w, 0, h), [_box(*q) for q in P_], lambda u, v, d: (u, v, d), -T, T, "dl_paint")
    _round_edges(o, 0.004)
    _worn(o, w, h, seed, bool(damage))
    for k, q in enumerate(P_):
        if k in kicked:
            _kicked_out(*q, r)
            continue
        for s in (-1, 1):
            _raised(*q, s, style)
    if damage:      # a boot print on a panel still there
        k = next(k for k in range(len(P_) - 1, -1, -1) if k not in kicked)
        x0, x1, y0, y1 = P_[k]
        c, a = ((x0 + x1) / 2, (y0 + y1) / 2), math.radians(r.uniform(-20, 20) + (70 if style else 0))
        F = lambda u, v, d: (c[0] + u * math.cos(a) - v * math.sin(a), c[1] + u * math.sin(a) + v * math.cos(a), d)
        for (yy, L) in ((0.085, 0.034), (0.066, 0.041), (0.047, 0.043), (0.028, 0.041), (0.009, 0.036), (-0.06, 0.03), (-0.079, 0.032), (-0.098, 0.028)):
            plate("BootPrint", [(-L, yy - 0.006), (L, yy - 0.006), (L * 0.95, yy + 0.006), (-L * 0.95, yy + 0.006)], [], F, 0.0165, 0.0255, "dl_boot")
    _kick(w, seed + 5)
    _knob(w, gone)
    _hinges(h, seed, torn)


def _steel_leaf(w, h, damage, seed):
    """Folded steel skins with two pressed fields, a louver low down, a small wired window someone
    painted over, a push plate and a pull."""
    r = __import__("random").Random(seed)
    m = 0.14
    lou, win = (w * 0.5 - 0.24, w * 0.5 + 0.24, 0.32, 0.62), (w * 0.5 - 0.11, w * 0.5 + 0.11, h - 0.88, h - 0.42)
    o = plate("Leaf", _box(0, w, 0, h), [_box(*lou), _box(*win)], lambda u, v, d: (u, v, d), -T, T, "dl_paint")
    _round_edges(o, 0.0035)
    _worn(o, w, h, seed, bool(damage), core="dl_rust", halo="dl_prime")
    for s in (-1, 1):
        F = lambda u, v, d, s=s: (u, v, s * d)
        for (a, b, c, d) in ((m, w - m, 0.72, h - 1.02),):      # a pressed field: a soft bead standing out
            ring = rrect(a, b, c, d, 0.05, 6)
            prof = [(0.0085 * math.cos(t), 0.0085 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]
            _ring_mold("Bead", ring, [(q, T - 0.0025 + e) for (q, e) in prof], F, "dl_paint")
        # the louver: a steel surround and nine blades, light-tight
        frame_ring("LouverRim", rrect(*lou, 0.012, 3), F, T - 0.012, T + 0.0085, 0.022, "dl_steel")
        n = 8
        for k in range(n):
            y = lou[2] + 0.03 + (lou[3] - lou[2] - 0.06) * k / (n - 1)
            bx("LouverBlade", (w * 0.5, y, s * 0.0125), (0.225, 0.0018, 0.0215), "dl_dk" if k % 3 == 1 else "dl_steel", pitch=s * 42)
        for (x, y) in ((lou[0] - 0.0, lou[2]), (lou[1], lou[2]), (lou[0], lou[3]), (lou[1], lou[3])):
            sx, sy = (1 if x < w / 2 else -1), (1 if y < 0.5 else -1)
            revolve("RimScrew", [(0.0, 0.005), (s * 0.0018, 0.004), (s * 0.0024, 0.0)], (x + sx * 0.011, y + sy * 0.011, s * (T + 0.0083)), "z", "dl_gm", 10)
        # the window: wired glass under a coat of somebody's leftover paint, scratched at one corner
        frame_ring("WindowRim", rrect(*win, 0.02, 4), F, T - 0.0165, T + 0.0095, 0.02, "dl_steel")
        g = plate("WindowGlass", _box(win[0] - 0.012, win[1] + 0.012, win[2] - 0.012, win[3] + 0.012), [], F, 0.0, 0.0125, "dl_film")
        q = (win[0] + 0.05, win[2] + 0.06)
        f = lambda p, n: 0.035 + 0.03 * N3(p, 26, 4) - math.hypot(p[0] - q[0], (p[1] - q[1]) * 0.6)
        fine(g, lambda p: f(p, None), 0.012, 0.02)
        paint_rules(g, [("dl_glass", f, ["dl_film"])])
        # push plate and pull
        kx = w - 0.075
        pp = rrect(kx - 0.04, kx + 0.04, KEY_Y - 0.17, KEY_Y + 0.17, 0.012, 4)
        loft_rings("PushPlate", [[F(u, v, d) for (u, v) in k] for (k, d) in ((pp, T - 0.004), (pp, T + 0.0065), (offset2d(pp, 0.002), T + 0.0085))], "dl_steel")
        sweep_tube("Pull", smooth_path([(kx, KEY_Y - 0.105, s * (T + 0.006)), (kx, KEY_Y - 0.1, s * (T + 0.04)), (kx, KEY_Y - 0.06, s * (T + 0.055)), (kx, KEY_Y + 0.06, s * (T + 0.055)), (kx, KEY_Y + 0.1, s * (T + 0.04)), (kx, KEY_Y + 0.105, s * (T + 0.006))], 5), 0.0095, "dl_steel", 14)
        for y in (-0.105, 0.105):
            revolve("PullFoot", [(s * a, b) for (a, b) in ((0.006, 0.0), (0.006, 0.018), (0.011, 0.0165), (0.013, 0.0))], (kx, KEY_Y + y, s * T), "z", "dl_steel", 20)
    _kick(w, seed + 5, 0.24)
    _hinges(h, seed)


def _porthole_leaf(w, h, damage, seed):
    """A swing door: a brass porthole painted over from inside, two long studded bands, push plates."""
    c, R = (w * 0.5, 1.56), 0.17
    circ = lambda q, n=48: [(c[0] + q * math.cos(2 * math.pi * k / n), c[1] + q * math.sin(2 * math.pi * k / n)) for k in range(n)]
    lo = (0.115, w - 0.115, 0.34, 0.86)
    o = plate("Leaf", _box(0, w, 0, h), [circ(R), _box(*lo)], lambda u, v, d: (u, v, d), -T, T, "dl_paint")
    _round_edges(o, 0.004)
    _worn(o, w, h, seed, bool(damage))
    for s in (-1, 1):
        F = lambda u, v, d, s=s: (u, v, s * d)
        n = 7       # the lower field: upright boards
        for k in range(n):
            a, b = lo[0] - 0.005 + (lo[1] - lo[0] + 0.01) * k / n, lo[0] - 0.005 + (lo[1] - lo[0] + 0.01) * (k + 1) / n
            q = _box(a + 0.0008, b - 0.0008, lo[2] - 0.005, lo[3] + 0.005)
            loft_rings("Board", [[F(u, v, d) for (u, v) in e] for (e, d) in ((q, 0.0), (q, 0.0095), (offset2d(q, 0.004), 0.0135))], "dl_paint", sharp=25.0)
        revolve("PortRim", [(s * a, b) for (a, b) in ((T - 0.0152, R - 0.004), (T - 0.0152, R + 0.012), (T + 0.004, R + 0.034), (T + 0.011, R + 0.031), (T + 0.0155, R + 0.016), (T + 0.0135, R - 0.002), (T + 0.002, R - 0.014), (T - 0.0152, R - 0.014))] + [(s * (T - 0.0152), R - 0.004)], (c[0], c[1], 0.0), "z", "dl_brass", 64)
        g = revolve("PortGlass", [(s * 0.001, 0.0), (s * 0.001, R - 0.002), (s * 0.0135, R - 0.002), (s * 0.0135, 0.0)], (c[0], c[1], 0.0), "z", "dl_film", 48)
        f = lambda p, n: 0.03 + 0.03 * N3(p, 22, 9) - math.hypot((p[0] - c[0] + 0.05) * 0.8, p[1] - c[1] - 0.03)
        fine(g, lambda p: f(p, None), 0.014, 0.02)
        paint_rules(g, [("dl_glass", f, ["dl_film"])])
        for k in range(8):
            t = 2 * math.pi * (k + 0.5) / 8
            revolve("PortBolt", [(s * a, b) for (a, b) in ((0.0, 0.0085), (0.004, 0.008), (0.0065, 0.005), (0.0075, 0.0))], (c[0] + (R + 0.019) * math.cos(t), c[1] + (R + 0.019) * math.sin(t), s * (T + 0.0118)), "z", "dl_gm", 12)
        kx = w - 0.075
        pp = rrect(kx - 0.042, kx + 0.042, KEY_Y - 0.02, KEY_Y + 0.3, 0.02, 5)
        loft_rings("PushPlate", [[F(u, v, d) for (u, v) in k] for (k, d) in ((pp, T - 0.004), (pp, T + 0.0065), (offset2d(pp, 0.002), T + 0.0085))], "dl_brass")
        for (x, y) in ((-0.028, 0.0), (0.028, 0.0), (-0.028, 0.28), (0.028, 0.28)):
            revolve("PlateScrew", [(0.0, 0.0058), (s * 0.002, 0.0045), (s * 0.0026, 0.0)], (kx + x, KEY_Y + y, s * (T + 0.0083)), "z", "dl_gm", 10)
    _kick(w, seed + 5, 0.28)
    _hinges(h, seed)


def leaf(w, h, damage=0, style=0):
    seed = int(w * 983 + h * 337) + 33 * damage
    if style == 2 and not damage:
        _steel_leaf(w, h, damage, seed)
    elif style == 3 and not damage:
        _porthole_leaf(w, h, damage, seed)
    else:
        _wood_leaf(w, h, damage, 1 if style == 1 else 0, seed)


def door_set(only=None, out=None):
    """door.glb: one mesh per leaf (door_key), each with its origin on its hinge, 3 m apart in the blend."""
    start((0.0, 0.0, 0.0))
    groups = []
    for k, (wmm, hmm, d, st) in enumerate(only or _variants()):
        before = set(bpy.data.objects)
        leaf(wmm / 1000.0, hmm / 1000.0, d, st)
        objs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        for o in objs:      # round parts smooth, the panels' and boards' slopes crisp
            if not o.name.startswith(("Panel", "Board")):
                o.data.shade_smooth()
                o.data.set_sharp_from_angle(angle=math.radians(65.0 if o.name.startswith("Leaf") else 40.0))
        tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
        if _os.environ.get("TRIS"):     # where the triangles go
            by = {}
            for o in objs:
                q = o.name.split("_")[0].split(".")[0]
                by[q] = by.get(q, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
            print("TRIS", door_key(wmm, hmm, d, st), sorted(by.items(), key=lambda q: -q[1])[:8])
        hits = zf_list(objs)
        for (a, b), (ar, p) in hits.items():
            if ar * 1e4 > 0.8:
                print("FLUSH %s %s / %s %.1f cm2 at (%.3f, %.3f, %.3f)" % (door_key(wmm, hmm, d, st), a, b, ar * 1e4, p.x, p.y, p.z))
        win = bpy.context.window_manager.windows[0]
        area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
        with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
        o = objs[0]
        for i, m in enumerate(o.data.materials):
            if m.name[3:] in SWAP:
                o.data.materials[i] = mat(SWAP[m.name[3:]])
        o.name = o.data.name = door_key(wmm, hmm, d, st)
        flatten_colors(o)
        _door_uvs(o)
        m = o.modifiers.new("wn", "WEIGHTED_NORMAL")    # big flat faces stay flat beside their rounded edges
        m.mode, m.weight, m.keep_sharp = "FACE_AREA", 100, True
        apply_mods(o)
        o.location = (3.0 * k, 0.0, 0.0)
        groups.append(o.name)
        lo = [min(v.co[i] for v in o.data.vertices) for i in range(3)]
        hi = [max(v.co[i] for v in o.data.vertices) for i in range(3)]
        print("LEAF %s %d tris x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (o.name, tris, lo[0], hi[0], lo[2], hi[2], -hi[1], -lo[1]))
    blend = out or ROOT + "assets/source/interior/door.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if _os.path.exists(blend + "1"):
        _os.remove(blend + "1")
    if out:
        return
    import logging
    logging.disable(logging.WARNING)
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/interior/door.glb", export_format="GLB", use_selection=False, export_yup=True, export_apply=True,
                                  export_extras=True, export_image_format="NONE", export_vertex_color="ACTIVE")
    check_glb(ROOT + "assets/models/interior/door.glb")
    print("door: %d leaves" % len(groups))


def _door_uvs(o):
    """Per-face box UVs, 1 = 1 m (for tangents: the shared materials are triplanar)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [i for i in range(3) if i != ax]
        for l in f.loops:
            l[uv].uv = (l.vert.co[a], l.vert.co[b])
    bm.to_mesh(o.data)
    bm.free()
