# The street props' hand-shaping tools (hand_py/handkit.py and what it stands on) for the building
# generators, plus facade pieces made from them. Exec'd by a *_detail.py after detail.py:
#   exec(open(ROOT + "assets/source/buildings/hand_py/bldkit.py", encoding="utf-8").read())
# The tools live in H (H.revolve, H.sweep_tube, H.rb, H.rust_on ...) so their names (slab, box, at)
# never replace the building generators' own; both build into the same scene with the same paints.
# Everything takes Godot world coordinates, as detail.py does. What H makes is marked "hand": the
# z-fight pass leaves it alone (it would bend smooth skins) and hand_flush() reports it instead.
import types as _types
if "b2g" not in globals():      # signs.py has no detail.py under it
    def b2g(v):
        ox, oy, oz = S["O"]
        return Vector((v[0] + ox, v[2] + oy, -v[1] + oz))
if "smooth_round" not in globals():
    smooth_round = lambda me: False


def _load_hand():
    ns = {"__name__": "__hand__"}
    exec(open(ROOT + "assets/source/street/hand_py/build.py", encoding="utf-8").read(), ns)
    for k, v in ns["COLORS"].items():
        COLORS.setdefault(k, v)
    for k in ("S", "COLORS", "EMIT", "EMIT_STRENGTH", "mat", "STYLE", "b2g", "g2b", "CITY"):
        if k in globals():
            ns[k] = globals()[k]
    made = ns["obj_from"]

    def obj_from(base, bm, mkeys, sharp=40.0):
        o = made(base, bm, mkeys, sharp)
        o["hand"] = 1
        return o
    ns["obj_from"] = obj_from
    for n in ("rb", "bx", "tb", "drum", "loft"):      # the simple ones build through lib.hull
        def wrap(f):
            def go(*a, **k):
                before = set(bpy.data.objects.keys())
                out = f(*a, **k)
                for q in bpy.data.objects.keys():
                    if q not in before:
                        bpy.data.objects[q]["hand"] = 1
                        smooth_round(bpy.data.objects[q].data)   # finish_detail leaves hand pieces alone
                return out
            return go
        ns[n] = wrap(ns[n])
    h = _types.SimpleNamespace()
    h.__dict__.update({k: v for k, v in ns.items() if not k.startswith("__")})
    h.ns = ns
    return h


H = _load_hand()
COLORS.update(roles({"hstain": "rust", "hrust": "soil", "hblack": "black", "hmastic": "wood_dk"}))
STYLE["SHADE_MIN"] = 0.47


def hand_flush(skip=()):
    """Prints every flush pair that has a hand-made piece in it (zfcheck.py's rule)."""
    obs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly") and len(o.data.polygons)]
    count = {}
    for o in obs:
        k = o.name.split(".")[0].rstrip("0123456789").rstrip("_")
        count[k] = count.get(k, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("HANDTRIS " + ", ".join("%s %d" % q for q in sorted(count.items(), key=lambda q: -q[1])[:34]))
    hits = H.zf_list(obs)
    n = 0
    for (a, b), (ar, p) in sorted(hits.items(), key=lambda q: -q[1][0]):
        n += 1
        print("HANDZF %s / %s %.1f cm2 at (%.2f, %.2f, %.2f)" % (a, b, ar * 1e4, p.x, p.y, p.z))
    return n


class Batch:
    """Many small plates and faces as one object: add() them, then done()."""

    def __init__(self, base, sharp=35.0):
        self.base, self.sharp = base, sharp
        self.bm, self.keys = bmesh.new(), []

    def k(self, mk):
        if mk not in self.keys:
            self.keys.append(mk)
        return self.keys.index(mk)

    def face(self, pts, mk, want=None):
        f = self.bm.faces.new([self.bm.verts.new(g2b(p)) for p in pts])
        f.material_index = self.k(mk)
        if want is not None:
            f.normal_update()
            w = Vector((want[0], -want[2], want[1]))
            if f.normal.dot(w) < 0:
                f.normal_flip()
        return f

    def plate(self, place, poly, w0, w1, mk, bevel=0.006, side=None):
        """A convex plate: poly [(u, v)] counterclockwise or not, from w0 up to w1 (its face), the
        edge rounded off by bevel. place(u, v, w) -> a Godot point. No back."""
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) < 0:
            poly = poly[::-1]
        inn = H.offset2d(poly, bevel) if bevel else poly     # offset2d goes inwards for a positive distance
        ux = Vector(place(1, 0, 0)) - Vector(place(0, 0, 0))
        uy = Vector(place(0, 1, 0)) - Vector(place(0, 0, 0))
        uz = Vector(place(0, 0, 1)) - Vector(place(0, 0, 0))
        flip = ux.cross(uy).dot(uz) < 0
        V = lambda P, w: [self.bm.verts.new(g2b(place(u, v, w))) for (u, v) in P]
        top, mid = V(inn, w1), V(poly, w1 - bevel)
        low = V(poly, w0)
        i, j, n = self.k(mk), self.k(side or mk), len(poly)

        def add(vs, m):
            f = self.bm.faces.new(vs[::-1] if flip else vs)
            f.material_index = m
        add(top, i)
        for a in range(n):
            b = (a + 1) % n
            if bevel:
                add([mid[a], mid[b], top[b], top[a]], i)
            add([low[a], low[b], mid[b], mid[a]], j)

    def done(self):
        if not self.bm.faces:
            self.bm.free()
            return None
        xf = H.ns["_XF"][0]      # inside an H.sub() frame, like everything H makes
        if xf:
            for v in self.bm.verts:
                v.co = g2b(xf[0] @ Vector(b2g(v.co)) + xf[1])
        self.bm.normal_update()
        return H.obj_from(self.base, self.bm, self.keys, self.sharp)


def chips(o, spots, keys, halo="hstain", core="hrust", L=0.03):
    """Chipped enamel: at each spot (Godot point, radius) the paint is gone to rusting iron, with a
    stain round it. spots are ragged circles, cut true into the mesh."""
    if o is None or not spots:
        return
    O = Vector((0, 0, 0))

    def f(p, n=None, k=1.0):
        best = -1.0
        for (c, r) in spots:
            dx = p[0] - c[0]
            if abs(dx) > 0.6:
                continue
            d = math.sqrt(dx * dx + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2)
            if d < r * 3:
                best = max(best, r * k * (1.0 + 0.55 * H.N3(p, 9.0, r * 50)) - d)
        return best
    H.fine(o, lambda p: f(p, None, 1.25), L, 0.03)
    H.paint_rules(o, [(halo, lambda p, n: f(p, n, 1.5), keys), (core, lambda p, n: f(p, n, 1.0), list(keys) + [halo])])


def enamel(W, a0, a1, y0, y1, holes, pw, ph, seed, pick, gone=0.05, hurt=0.25, t=0.022, g=0.012, missing=None, skew=0.05):
    """Porcelain enamel wall panels on face W: a grid of pw x ph sheets with open joints, some hurt
    (chips rusting at their edges and screws), some gone (the wall and its glue dabs show).
    pick(a, y, r) -> paint key. holes [(a0, a1, y0, y1)] are left out (window trim stands there)."""
    r = rnd(seed)
    na, ny = max(1, round((a1 - a0) / pw)), max(1, round((y1 - y0) / ph))
    good, bad, dabs = Batch("Enamel"), Batch("EnamelHurt"), Batch("Mastic")
    spots, badkeys = [], set()
    place = lambda a, y, d: W.P(a, y, d)
    for j in range(ny):
        for i in range(na):
            A0, A1 = a0 + (a1 - a0) * i / na + g / 2, a0 + (a1 - a0) * (i + 1) / na - g / 2
            Y0, Y1 = y0 + (y1 - y0) * j / ny + g / 2, y0 + (y1 - y0) * (j + 1) / ny - g / 2
            c = ((A0 + A1) / 2, (Y0 + Y1) / 2)
            mk = pick(c[0], c[1], r)
            q = r.random()
            if (missing and missing(*c)) or q < gone:
                for _ in range(5):
                    u, v, s = r.uniform(A0 + 0.1, A1 - 0.1), r.uniform(Y0 + 0.1, Y1 - 0.1), r.uniform(0.035, 0.06)
                    if any(h[0] - s < u < h[1] + s and h[2] - s < v < h[3] + s for h in holes):
                        continue
                    ph0 = r.uniform(0, 6)
                    dabs.plate(place, [(u + s * math.cos(ph0 + k * 0.7), v + s * 0.85 * math.sin(ph0 + k * 0.7)) for k in range(9)], 0.0, 0.012, "hmastic", 0.005)
                continue
            bent = q > 1 - hurt
            for (x0, x1, v0, v1) in rect_minus(A0, A1, Y0, Y1, holes):
                if x1 - x0 < 0.05 or v1 - v0 < 0.05:
                    continue
                B = bad if bent else good
                B.plate(place, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, t, mk, 0.005)
                if bent:
                    badkeys.add(mk)
                    for _ in range(r.randint(1, 3)):
                        e = r.random()
                        u = r.uniform(x0, x1) if e < 0.55 else r.choice((x0, x1))
                        v = r.choice((v0, v0, v1)) if e < 0.55 else r.uniform(v0, v1)
                        spots.append((W.P(u, v, t), r.uniform(0.025, 0.075)))
    good.done()
    dabs.done()
    o = bad.done()
    chips(o, spots, list(badkeys))


def frame_of(W, a, y, d=0.0):
    """H.sub frame standing on face W at (a, y): local x along the wall, y up, -z out of the wall."""
    yaw = {("x", -1): 0.0, ("x", 1): 180.0, ("z", -1): 90.0, ("z", 1): -90.0}[(W.axis, W.out)]
    return H.sub(W.P(a, y, d), yaw=yaw)


def sign_join(name="SignBody"):
    """The last line of a sign_<style>(): all its pieces but the Paint* ones become one mesh (one
    sign was 70 draw calls). Shading is settled first: the pieces keep their own hard edges."""
    objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Paint") and "col" not in o.name.rsplit("-", 1)[-1]]
    for o in objs:
        if "hand" not in o.keys():
            smooth_round(o.data)
    if len(objs) > 1:
        win = bpy.context.window_manager.windows[0]
        area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
        with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    objs[0]["hand"] = objs[0]["crisp"] = 1
    return objs[0]


COLORS.update(roles({"plank_a": "wood_lt", "plank_b": "wood_dk", "plank_c": "stone_dk"}))


def nailed_plank(W, a, y, d, half, hh, u, seed):
    """One board over a window (detail.py's window_boarded calls this): a solid weathered plank whose
    grain runs along it, its ends sawn or snapped. u: its direction in (a, y)."""
    r = rnd(seed * 13 + 5)
    v = (-u[1], u[0])
    at = lambda s, t: (a + s * u[0] + t * v[0], y + s * u[1] + t * v[1])
    ends = []
    for e in (1, -1):
        if r.random() < 0.45:         # snapped
            ends.append([at(e * (half - r.uniform(0.0, 0.05)), e * t * hh) for t in (-1.0, -0.45, 0.1, 0.5, 1.0)])
        else:
            k = r.uniform(-0.015, 0.015)
            ends.append([at(e * half - e * 0.01 + k * t, e * t * hh) for t in (-1.0, 1.0)])
    B = Batch("Plank")
    B.plate(W.P, ends[0] + ends[1], d, d + 0.0275, "plank_a" if r.random() < 0.6 else "plank_b", 0.004)
    o = B.done()
    H.densify(o, 0.11)
    along = lambda p: ((p.x if W.axis == "x" else p.z) - a) * u[0] + (p.y - y) * u[1]
    over = lambda p: ((p.x if W.axis == "x" else p.z) - a) * v[0] + (p.y - y) * v[1]
    grain = lambda p, k, s: H.N3((along(p) * 1.6 + seed, over(p) * k, 0.0), 1.0, s)
    H.paint_rules(o, [("plank_c", lambda p, n: grain(p, 26.0, seed) - 0.16, ["plank_a"]), ("plank_c", lambda p, n: grain(p, 22.0, seed + 3) - 0.3, ["plank_b"])])


def stair_skirt(W, s0, s1, y0, y1, mk):
    """The sloped board that closes the joint between a flight's steps and the wall W beside it;
    s0 is the foot (height y0), s1 the top."""
    g = 1 if s1 > s0 else -1
    B = Batch("StairSkirt")
    B.plate(W.P, [(s0 - g * 0.1, y0 + 0.012), (s0 + g * 0.08, y0 + 0.014), (s1, y1 - 0.05), (s1, y1 + 0.3), (s0 - g * 0.1, y0 + 0.22)], 0.0, 0.046, mk, 0.006)
    return B.done()
