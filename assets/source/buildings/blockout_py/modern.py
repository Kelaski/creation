# Parts shared by the modern angular buildings (mall, nightclub, arcade_modern, parking_garage): run by
# their *_detail.py in the building's namespace, after detail.py. Visual only: none of it collides. The
# general parts (discs, lathes, exit signs, caved roofs, rubble) are roman.py's.
exec(open(PY + "roman.py").read())
CITY.update({
    "ceiling_tile": ("tile", 1.0, (0.95, 0.94, 0.90)), "tile_cream": ("tile", 1.0, (0.95, 0.92, 0.84)), "carpet_purple": ("plaster", 2.0, (0.42, 0.24, 0.58)),
    "plaster_yellow": ("plaster", 0.5, (0.96, 0.84, 0.50)), "plaster_blue": ("plaster", 0.5, (0.62, 0.76, 0.86)),
    "plaster_rose": ("plaster", 0.5, (0.92, 0.68, 0.66)),
})
EMIT.update(roles({
    "neon_red": "neon_red", "neon_yellow": "neon_yellow", "neon_green": "exit_green", "poster_lit": "paper",
}))
EMIT_STRENGTH.update({"neon_green": 1.3, "poster_lit": 0.7})


class PF:
    """A face in any plane, with WF's drawing calls: origin o, `u` along it, `v` up it (unit vectors at
    right angles); d goes out along u x v (flip=True: the other way)."""

    def __init__(self, o, u, v, flip=False):
        self.o, self.u, self.v = Vector(o), Vector(u).normalized(), Vector(v).normalized()
        self.n = self.u.cross(self.v) * (-1.0 if flip else 1.0)

    def P(self, a, y, d):
        return tuple(self.o + self.u * a + self.v * y + self.n * d)

    def pts(self, base, pts, mk):
        return _hull(base, [self.P(*p) for p in pts], mk, False)

    def box(self, base, a0, a1, y0, y1, d0, d1, mk):
        return self.pts(base, [(a, y, d) for a in (a0, a1) for y in (y0, y1) for d in (d0, d1)], mk)

    def tube(self, base, a, b, r, mk, sides=8):
        return tube(base, self.P(*a), self.P(*b), r, mk, sides)


def right_of(W):
    """Which way along W (+1 / -1) the right hand of someone facing it points."""
    return W.out if W.axis == "x" else -W.out


def sign_text(W, text, a, y, u, mk, d, t=0.02, base="SignLetter"):
    """Block letters on face W, t thick from d out, centered on (a, y), cells of u."""
    block_text(lambda a0, a1, y0, y1: W.box(base, a0, a1, y0, y1, d, d + t, mk), text, a, y, u, right_of(W))


# ---------------------------------------------------------------- outside
def cladding(W, a0, a1, y0, y1, holes, pick, seed, pw=2.4, ph=1.2, d=0.04, gap=0.025, gone=0.02):
    """Metal cassettes over a wall, open joints between them (the painted shell shows as the joint).
    pick(column, row, random) -> material; `gone`: the share that has fallen off, its rails left."""
    r = rnd(seed)
    nx, ny = max(1, int(round((a1 - a0) / pw))), max(1, int(round((y1 - y0) / ph)))
    w, h = (a1 - a0) / nx, (y1 - y0) / ny
    g = gap / 2
    for i in range(nx):
        for j in range(ny):
            p0, p1, q0, q1 = a0 + i * w + g, a0 + (i + 1) * w - g, y0 + j * h + g, y0 + (j + 1) * h - g
            cut = [c for c in holes if c[0] < p1 and c[1] > p0 and c[2] < q1 and c[3] > q0]
            mk = pick(i, j, r)
            if not cut and r.random() < gone:
                for k in (0.25, 0.75):
                    W.box("PanelRail", p0 + w * k - 0.03, p0 + w * k + 0.03, q0, q1, 0.0, 0.022, "steel")
                continue
            for (b0, b1, c0, c1) in rect_minus(p0, p1, q0, q1, cut):
                if b1 - b0 > 0.05 and c1 - c0 > 0.05:
                    W.box("Cassette", b0, b1, c0, c1, 0.0, d, mk)


def clipped(W, a0, a1, y0, y1, edge, above, pick, pw=1.6, ph=1.2):
    """cladding() under (or above) a sloping line y = edge(a): each cassette is cut to it."""
    nx, ny = int(round((a1 - a0) / pw)), int(round((y1 - y0) / ph))
    w, h = (a1 - a0) / nx, (y1 - y0) / ny
    s = (lambda p: p[1] - edge(p[0])) if above else (lambda p: edge(p[0]) - p[1])
    for i in range(nx):
        for j in range(ny):
            p0, p1, q0, q1 = a0 + i * w + 0.0125, a0 + (i + 1) * w - 0.0125, y0 + j * h + 0.0125, y0 + (j + 1) * h - 0.0125
            poly, out = [(p0, q0), (p1, q0), (p1, q1), (p0, q1)], []
            for (p, q) in zip(poly, poly[1:] + poly[:1]):
                if s(p) >= 0.0:
                    out.append(p)
                if s(p) * s(q) < 0.0:
                    t = s(p) / (s(p) - s(q))
                    out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            if len(out) >= 3 and max(p[1] for p in out) - min(p[1] for p in out) > 0.14 and max(p[0] for p in out) - min(p[0] for p in out) > 0.14:
                W.pts("Cassette", [(a, y, d) for (a, y) in out for d in (0.0, 0.04)], pick(i, j, None))


def curtain(F, a0, a1, rows, nx, seed, d=0.0, frame="city_panel_white", deep=0.1, broken=0.08, dirty=0.3, boarded=0.0, w=0.06, spandrels=()):
    """A glass curtain wall on face F (WF or PF): mullions at nx bays, transoms at every height of
    `rows`, a real pane in each cell, some dirty, some broken to teeth, some boarded. The panes' outer
    face is at depth d. spandrels: the row numbers glazed with solid panels. Returns the cells with a
    whole pane, [(a0, a1, y0, y1)]."""
    r = rnd(seed)
    whole = []
    b = (a1 - a0) / nx
    for i in range(nx + 1):
        c = min(max(a0 + i * b, a0 + w / 2), a1 - w / 2)
        F.box("Mullion", c - w / 2, c + w / 2, rows[0], rows[-1], d - deep, d + 0.055, frame)
    for (k, y) in enumerate(rows):
        c = min(max(y, rows[0] + w / 2), rows[-1] - w / 2)
        for i in range(nx):
            F.box("Transom", a0 + i * b + w / 2, a0 + (i + 1) * b - w / 2, c - w / 2, c + w / 2, d - deep + 0.012, d + 0.037, frame)
    for (k, (y0, y1)) in enumerate(zip(rows, rows[1:])):
        for i in range(nx):
            p0, p1, q0, q1 = a0 + i * b + w / 2 - 0.012, a0 + (i + 1) * b - w / 2 + 0.012, y0 + w / 2 - 0.012, y1 - w / 2 + 0.012
            t = r.random()
            if k in spandrels:
                F.box("Spandrel", p0, p1, q0, q1, d - 0.045, d - 0.01, "city_panel_teal")
            elif t < broken:
                shards(F, p0 + 0.012, p1 - 0.012, q0 + 0.012, q1 - 0.012, d - 0.02, r.randint(0, 99999), n=3)
            elif t < broken + boarded:
                F.box("PaneBoard", p0, p1, q0, q1, d - 0.04, d - 0.012, "city_plywood")
            else:
                F.box("Pane", p0, p1, q0, q1, d - 0.022, d - 0.012, "city_glass_dirty" if t > 1.0 - dirty else "city_glass")
                whole.append((p0, p1, q0, q1))
    return whole


def slim_frame(W, a0, a1, y0, y1, t, mk="city_panel_white"):
    """A thin metal surround on both faces of an opening through a wall t thick, and its lining."""
    for (V, d) in ((W, 0.07), (W.inner(t), 0.03)):
        for (p0, p1, q0, q1) in ((a0 - 0.07, a0, y0 - 0.07, y1 + 0.07), (a1, a1 + 0.07, y0 - 0.07, y1 + 0.07), (a0, a1, y0 - 0.07, y0), (a0, a1, y1, y1 + 0.07)):
            V.box("SlimFrame", p0, p1, q0, q1, 0.0, d, mk)


def slim_open(W, a0, a1, y0, y1, t, seed, nx=2, mk="city_panel_white"):
    """A smashed modern window (the wall really is open there): a surround, teeth of glass, the stubs
    of its mullions top and bottom."""
    S.setdefault("windows", []).append((W, a0, a1, y0, y1))
    glass_record(W, a0, a1, y0, y1, t, "open")
    slim_frame(W, a0, a1, y0, y1, t, mk)
    r = rnd(seed)
    shards(W, a0, a1, y0, y1, -t / 2, seed, n=4)
    for i in range(1, nx):
        a = a0 + (a1 - a0) * i / nx
        W.obox("MullionStub", a, y1 - 0.12, -t / 2, 0.025, 0.13, 0.035, mk, tilt=r.uniform(-9, 9))
        W.box("MullionStub", a - 0.025, a + 0.025, y0, y0 + r.uniform(0.05, 0.12), -t / 2 - 0.035, -t / 2 + 0.035, mk)


def glazed(W, a0, a1, y0, y1, t, nx, seed, rows=None, mk="city_panel_white", lining="city_panel_gray", dirty=0.3):
    """A whole modern window: cut through the painted wall (its collision stays, so the glass is
    solid), slim surround, curtain-wall bars, real panes."""
    S.setdefault("windows", []).append((W, a0, a1, y0, y1))
    open_shells(W, a0, a1, y0, y1, t, lining)
    glass_record(W, a0, a1, y0, y1, t, "glass")
    slim_frame(W, a0, a1, y0, y1, t, mk)
    curtain(W, a0, a1, rows or [y0, y1], nx, seed, d=-t / 2 + 0.03, broken=0.0, dirty=dirty, frame=mk)


def coping(W, a0, a1, top, t, mk="city_panel_white"):
    """The folded metal cap over a pent wall top, and a thin drip band under it."""
    saddle(W, a0, a1, top, -t - 0.02, 0.12, 0.0, mk)
    W.box("DripBand", a0, a1, top - 0.36, top - 0.28, 0.0, 0.065, "city_panel_orange")


# ---------------------------------------------------------------- inside
def linear_light(c, length, axis, drop=0.35, live=True, state="on", energy=1.5, rng=8.0, tilt=0.0):
    """A slim suspended light bar: c = the ceiling point over its middle. tilt: one wire has gone and
    that end hangs (degrees; dead fittings only)."""
    x, top, z = c
    y = top - drop
    X = (lambda s: (x + s, z)) if axis == "x" else (lambda s: (x, z + s))
    hx, hz = (length / 2, 0.06) if axis == "x" else (0.06, length / 2)
    e = length / 2 - 0.12
    piv = (X(-e)[0], y, X(-e)[1])
    kw = dict(roll=-tilt) if axis == "x" else dict(pitch=tilt)
    obox("BarBody", (x, y, z), (hx, 0.035, hz), "city_panel_white", pivot=piv, **kw)
    obox("BarLens", (x, y - 0.043, z), (hx - 0.02, 0.012, hz - 0.015), "tube" if live else "bulb_dead", pivot=piv, **kw)
    for s in ((-e,) if tilt else (-e, e)):
        tube("BarWire", (X(s)[0], top, X(s)[1]), (X(s)[0], y + 0.03, X(s)[1]), 0.006, "steel_dk", 6)
    if live:
        fixture_light("tube", (x, y - 0.16, z), state, energy=energy, rng=rng)


def downlight(x, top, z, live=True, r_=0.11, mk="bulb"):
    """A recessed can in a soffit at `top`: a thin ring and its lens (its light is the caller's)."""
    lathe("CanRing", x, z, [(top - 0.022, r_), (top, r_ + 0.02)], "city_panel_white", 14)
    lathe("CanLens", x, z, [(top - 0.034, r_ - 0.03), (top - 0.022, r_ - 0.025)], mk if live else "bulb_dead", 14)


def light_ring(c, r_, sides, top, mk, turn=0.0, energy=2.0, rng=9.0, live=True):
    """A many-sided tube of light hung flat on wires: the modern buildings' chandelier."""
    P = [(c[0] + r_ * math.cos(turn + 2 * math.pi * i / sides), c[1], c[2] + r_ * math.sin(turn + 2 * math.pi * i / sides)) for i in range(sides)]
    for (k, (a, b)) in enumerate(zip(P, P[1:] + P[:1])):
        tube("RingBody", a, b, 0.05, "city_panel_white", 8)
        lo = lambda p, q: (p[0] + (q[0] - p[0]) * 0.03, p[1] - 0.052, p[2] + (q[2] - p[2]) * 0.03)  # stops short of the joints
        tube("RingGlow", lo(a, b), lo(b, a), 0.026, mk if live else "bulb_dead", 10)
    for p in P:
        ball("RingJoint", p, 0.062, "steel_dk", 5, 8)
        tube("RingWire", (p[0], top, p[2]), p, 0.007, "steel_dk", 6)
    if live:
        fixture_light("tube", (P[0][0], c[1] - 0.2, P[0][2]), energy=energy, rng=rng)


def rail_stubs(p, q, y, seed):
    """What is left of a glass balustrade along a floor's edge p -> q (x, z): its steel shoe and low
    teeth of glass (under 0.3 m: the edge stays open to jump from)."""
    r = rnd(seed)
    a, b = Vector((p[0], y, p[1])), Vector((q[0], y, q[1]))
    F = PF(a, b - a, (0, 1, 0))
    L = (b - a).length
    s = 0.04
    while s < L - 0.4:
        e = min(L - 0.04, s + r.uniform(1.2, 2.6))
        F.box("RailShoe", s, e, 0.0, 0.075, -0.035, 0.035, "steel")
        t = s + 0.03
        while t < e - 0.2:
            w = min(r.uniform(0.16, 0.44), e - 0.03 - t)
            if r.random() < 0.7 and w > 0.1:
                F.pts("RailGlass", [(t, 0.06, g) for g in (-0.006, 0.006)] + [(t + w, 0.06, g) for g in (-0.006, 0.006)]
                      + [(t + w * k, 0.06 + r.uniform(0.05, 0.22), g) for k in (0.15, 0.6, 0.95) for g in (-0.006, 0.006)], "city_glass")
            t += w + 0.02
        s = e + r.choice((0.03, 0.03, 0.5))


def edge_band(W, a0, a1, y, mk="city_panel_orange", glow=None):
    """The clad edge of a floor slab (top at y, 0.3 m thick) seen across a void; glow: a light strip."""
    W.box("SlabEdge", a0, a1, y - 0.36, y + 0.004, 0.0, 0.035, mk)
    if glow:
        W.box("SlabGlow", a0 + 0.05, a1 - 0.05, y - 0.31, y - 0.275, 0.035, 0.052, glow)


def shopfront(W, a0, a1, y, name, seed, kind="shutter", fascia="city_panel_gray", glow="neon_pink", u=0.065, head=2.65):
    """A dead shop's front, flat against an inner wall W from floor y: posts, a fascia with its name in
    neon, and between them a roller shutter, a row of lit posters, or sheets of plywood."""
    r = rnd(seed)
    for a in (a0, a1 - 0.14):
        W.box("ShopPost", a, a + 0.14, y, y + head, 0.0, 0.06, "city_panel_white")
    W.box("ShopFascia", a0 - 0.04, a1 + 0.04, y + head, y + head + 0.62, 0.0, 0.13, fascia)
    W.box("ShopFasciaRim", a0 - 0.06, a1 + 0.06, y + head - 0.045, y + head, 0.0, 0.15, "city_panel_white")
    sign_text(W, name, (a0 + a1) / 2, y + head + 0.31, u, glow, 0.13, 0.025, "NeonLetter")
    b0, b1 = a0 + 0.14, a1 - 0.14
    if kind == "shutter":
        n = 20
        h = (head - 0.045) / n
        for k in range(n):
            W.pts("ShutterSlat", [(a, y + h * k + q, d) for a in (b0, b1) for (q, d) in ((0.0, 0.0), (h, 0.0), (0.012, 0.042), (h * 0.62, 0.03))], "city_panel_gray" if k % 7 else "steel")
        W.box("ShutterLock", (b0 + b1) / 2 - 0.09, (b0 + b1) / 2 + 0.09, y + 0.1, y + 0.2, 0.0, 0.058, "brass")
    elif kind == "poster":
        n = max(1, int((b1 - b0) / 1.15))
        w = (b1 - b0) / n
        W.box("ShopRiser", b0, b1, y, y + 0.42, 0.0, 0.05, "city_tile_teal")
        for k in range(n):
            c = b0 + (k + 0.5) * w
            W.box("PosterCase", c - w / 2 + 0.05, c + w / 2 - 0.05, y + 0.5, y + head - 0.1, 0.0, 0.045, "steel_dk")
            W.box("PosterLit", c - w / 2 + 0.1, c + w / 2 - 0.1, y + 0.55, y + head - 0.15, 0.045, 0.055, "poster_lit" if (seed + k) % 4 else "cream")
            col = r.choice(("poster1", "poster2", "poster3", "orange", "purple"))
            m = y + 1.55
            if (seed + k) % 3 == 0:  # a shirt
                W.pts("PosterArt", [(c + p, m + q, d) for (p, q) in ((-0.17, -0.42), (0.17, -0.42), (0.2, 0.22), (-0.2, 0.22)) for d in (0.055, 0.063)], col)
                for s in (-1, 1):
                    W.pts("PosterSleeve", [(c + s * p, m + q, d) for (p, q) in ((0.2, 0.22), (0.17, 0.0), (0.36, -0.1), (0.4, 0.02)) for d in (0.055, 0.062)], col)
            elif (seed + k) % 3 == 1:  # a big spot and a bar
                disc(W, c, m + 0.05, 0.28, 0.055, 0.063, col, "PosterArt", 18)
                W.box("PosterBar", c - 0.3, c + 0.3, m - 0.48, m - 0.38, 0.055, 0.063, "black")
            else:
                W.box("PosterArt", c - 0.36, c + 0.36, m - 0.14, m + 0.2, 0.055, 0.063, col)
                sign_text(W, "SALE", c, m + 0.03, 0.04, "cream", 0.063, 0.008, "PosterLetter")
    else:
        a = b0
        while a < b1 - 0.02:
            e = min(b1, a + 1.22)
            e = b1 if b1 - e < 0.3 else e
            W.box("ShopBoard", a + 0.008, e - 0.008, y + 0.02, y + head - 0.06, 0.0, 0.03 if int((a - b0) / 1.2) % 2 else 0.04, "city_plywood")
            a = e
        W.box("Batten", b0, b1, y + 1.2, y + 1.32, 0.04, 0.06, "city_wood_dark")
        sign_text(W, "CLOSED", (b0 + b1) / 2, y + 1.75, 0.05, "red", 0.04, 0.01, "PaintLetter")


def escalator(x0, x1, z0, z1, y1):
    """A dead escalator over a walkable ramp (x0..x1 across, from z0 at y 0 to z1 at y1): ribbed
    steps with yellow edges, comb plates, low skirts, clad flanks with a light line."""
    n = int(round(y1 / 0.2))
    sg = 1.0 if z1 > z0 else -1.0
    stairs("z", x0 + 0.2, x1 - 0.2, z0, z1, 0.0, y1, mk="steel_dk", nose="yellow")
    for k in range(n):
        za, top = z0 + (z1 - z0) * (k + 0.5) / n, y1 * (k + 0.5) / n
        for i in range(8):
            x = x0 + 0.32 + i * (x1 - x0 - 0.64) / 7
            p0, p1 = sorted((za - 0.05 * sg, za + 0.11 * sg))
            box("StepRib", x - 0.02, x + 0.02, top - 0.01, top + 0.01, p0, p1, "steel", collide=False)
    s = y1 / (z1 - z0)
    for (a, b) in ((x0, x0 + 0.2), (x1 - 0.2, x1)):  # the skirts, where the balustrades stood
        _hull("Skirt", [(x, y0_ + e, z) for x in (a, b) for (y0_, z) in ((0.0, z0), (y1, z1)) for e in (0.0, 0.13)] + [(x, 0.0, z1) for x in (a, b)], "city_panel_gray", False)
        _hull("SkirtRubber", [(x, y0_ + e, z) for x in (a + 0.05, b - 0.05) for (y0_, z) in ((0.13, z0), (y1 + 0.13, z1)) for e in (0.0, 0.03)], "rubber", False)
    for (x, o) in ((x0, -1), (x1, 1)):
        _hull("Flank", [(x + d, y, z) for d in (0.0, o * 0.03) for (y, z) in ((0.0, z0 + 0.2 * sg), (0.0, z1), (y1 - 0.2, z1))], "city_panel_orange", False)
        _hull("FlankGlow", [(x + d, s * (z - z0) - 0.34 + e, z) for d in (o * 0.03, o * 0.045) for z in (z0 + 0.8 * sg, z1 - 0.1 * sg) for e in (0.0, 0.04)], "neon_cyan", False)
    p0, p1 = sorted((z0 - 0.42 * sg, z0 - 0.02 * sg))
    box("CombPlate", x0 + 0.1, x1 - 0.1, 0.0, 0.03, p0, p1, "steel", collide=False)
    box("CombLine", x0 + 0.14, x1 - 0.14, 0.03, 0.036, p0 + 0.04, p0 + 0.09, "yellow", collide=False)
    B = WF("x", z1, 1 if sg > 0 else -1)  # the back under the top landing: a service hatch, a vent, a warning
    B.box("BackPanel", x0 + 0.02, x1 - 0.02, 0.02, y1 - 0.38, 0.0, 0.03, "city_panel_orange")
    xm = (x0 + x1) / 2
    B.box("Hatch", xm - 0.62, xm + 0.62, 0.12, 2.0, 0.03, 0.055, "city_panel_gray")
    B.box("HatchSeam", xm - 0.008, xm + 0.008, 0.14, 1.98, 0.055, 0.06, "black")
    for s_ in (-1, 1):
        B.box("HatchPull", xm + s_ * 0.1 - 0.015, xm + s_ * 0.1 + 0.015, 0.95, 1.15, 0.055, 0.09, "chrome")
        for k in range(5):
            B.box("HatchVent", xm + s_ * 0.34 - 0.18, xm + s_ * 0.34 + 0.18, 0.3 + 0.07 * k, 0.335 + 0.07 * k, 0.055, 0.065, "black")
    B.box("DeadSign", xm - 0.72, xm + 0.72, 2.35, 3.1, 0.03, 0.06, "yellow")
    sign_text(B, "OUT OF", xm, 2.9, 0.045, "black", 0.06, 0.008)
    sign_text(B, "ORDER", xm, 2.56, 0.045, "black", 0.06, 0.008)


def directory(W, a, y, seed, here):
    """The mall's floor guide: a lit board in a slim frame, 1.5 x 2 m, its middle over a from floor y."""
    r = rnd(seed)
    W.box("GuideFrame", a - 0.75, a + 0.75, y + 0.7, y + 2.75, 0.0, 0.07, "city_panel_orange")
    W.box("GuideLit", a - 0.68, a + 0.68, y + 0.77, y + 2.36, 0.07, 0.08, "poster_lit")
    sign_text(W, "GUIDE", a, y + 2.55, 0.05, "cream", 0.07, 0.012)
    for k in range(4):  # a plan of each floor: the halls, the shops round them
        b = y + 0.84 + 0.38 * k
        W.box("GuidePlan", a - 0.6, a + 0.1, b, b + 0.3, 0.08, 0.087, ("orange", "blue", "pink", "purple")[k])
        W.box("GuideVoid", a - 0.4, a - 0.1, b + 0.08, b + 0.22, 0.087, 0.093, "cream")
        for q in range(4):
            W.box("GuideLine", a + 0.18, a + 0.6 - r.uniform(0.0, 0.2), b + 0.02 + 0.075 * q, b + 0.05 + 0.075 * q, 0.08, 0.086, "black")
    disc(W, a - 0.5, y + 0.84 + 0.38 * here + 0.15, 0.045, 0.087, 0.096, "red", "GuideHere", 12)
